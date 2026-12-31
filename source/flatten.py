#!/usr/bin/env python3
"""Flatten a glyph (an SVG with masks, clips, strokes) into plain paths, one for each strength.

    flatten.py IN.svg OUT.svg
    flatten.py --all IN_DIR OUT_DIR

The result holds only <path fill="currentColor" fill-rule="evenodd" fill-opacity="..."> elements, for
readers as small as nanosvg. Standard library only.

How: every outline (fills, strokes, clips, masks, steps of a gradient) is cut into short pieces that
remember their curve, and the pieces are split where they cross, on a whole-number grid. On both sides of
each piece the drawing's own painting order is worked out, which gives the strength there. A piece with
the same strength on both sides is no edge; the others are joined to loops, and pieces of one curve
become that curve again. So curves stay curves, and neighbours share the very same edge.

Known besides plain shapes: every path command, all stroke joins and ends, <use>, style="...", opacity
anywhere, masks on groups or in masks, linear and radial gradients (as steps). What is not known (text,
pictures, style sheets, filters, patterns, dashes) is an error, never left out in silence.
"""
import argparse
import math
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

PICTURE = 32.0         # The size that the lengths below are meant for; other view boxes scale them.
GRID = 1 << 16         # Grid points in one unit.
FLATNESS = 0.001       # How far a short piece may lie from its curve. (Decides crossings, not the look.)
PIECE = 0.5            # The longest short piece, and the side of a search cell.
THINNEST = 0.002       # A loop narrower than this on average is a leftover of rounding.
UNDERLAP = 0.05        # How far a weaker area runs under a neighbour of full strength.
GRADIENT_STEPS = 8
INHERITED = ("fill", "stroke", "stroke-width", "stroke-linejoin", "stroke-linecap", "stroke-miterlimit", "fill-rule",
             "clip-rule", "fill-opacity", "stroke-opacity")
KNOWN = set(INHERITED) | {"d", "transform", "clip-path", "mask", "opacity", "id", "x", "y", "width", "height", "rx", "ry",
                          "cx", "cy", "r", "x1", "y1", "x2", "y2", "points", "href"}
HOLDER = set(INHERITED) | {"id", "x", "y", "width", "height"}
SVG, LINK = "{http://www.w3.org/2000/svg}", "{http://www.w3.org/1999/xlink}href"
SILENT = {"defs", "title", "desc", "metadata", "mask", "clipPath", "linearGradient", "radialGradient"}
NAMED = {"black": "#000", "white": "#fff", "gray": "#808080", "grey": "#808080", "silver": "#c0c0c0",
         "dimgray": "#696969", "darkgray": "#a9a9a9", "lightgray": "#d3d3d3"}


# ---------------------------------------------------------------- transforms and curves

def multiply(m, n):
    """The transform that does n first, then m."""
    a, b, c, d, e, f = m
    g, h, i, j, k, l = n
    return (a * g + c * h, b * g + d * h, a * i + c * j, b * i + d * j, a * k + c * l + e, b * k + d * l + f)


def apply(m, p):
    return (m[0] * p[0] + m[2] * p[1] + m[4], m[1] * p[0] + m[3] * p[1] + m[5])


def parse_transform(text):
    result = (1, 0, 0, 1, 0, 0)
    for name, inside in re.findall(r"(\w+)\s*\(([^)]*)\)", text or ""):
        v = [float(x) for x in re.split(r"[\s,]+", inside.strip())]
        if name == "matrix":
            step = tuple(v)
        elif name == "translate":
            step = (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0)
        elif name == "scale":
            step = (v[0], 0, 0, v[-1], 0, 0)
        elif name == "rotate":
            c, s = math.cos(math.radians(v[0])), math.sin(math.radians(v[0]))
            x, y = v[1:] if len(v) == 3 else (0, 0)
            step = (c, s, -s, c, x - c * x + s * y, y - s * x - c * y)
        elif name == "skewX":
            step = (1, 0, math.tan(math.radians(v[0])), 1, 0, 0)
        elif name == "skewY":
            step = (1, math.tan(math.radians(v[0])), 0, 1, 0, 0)
        else:
            raise ValueError(f"transform {name}")
        result = multiply(result, step)
    return result


def mix(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


def point(curve, t):
    while len(curve) > 1:
        curve = [mix(p, q, t) for p, q in zip(curve, curve[1:])]
    return curve[0]


def section(curve, t0, t1):
    """The part of a line (2 points) or cubic (4 points) from t0 to t1."""
    if len(curve) == 2:
        return (point(curve, t0), point(curve, t1))

    def blossom(*ts):
        pts = curve
        for t in ts:
            pts = [mix(p, q, t) for p, q in zip(pts, pts[1:])]
        return pts[0]

    return (blossom(t0, t0, t0), blossom(t0, t0, t1), blossom(t0, t1, t1), blossom(t1, t1, t1))


def direction(curve, end):
    """The unit direction at the start (end=0) or the end (end=1)."""
    pts = curve if end == 0 else curve[::-1]
    for q in pts[1:]:
        dx, dy = q[0] - pts[0][0], q[1] - pts[0][1]
        n = math.hypot(dx, dy)
        if n > 1e-9:
            return (dx / n, dy / n) if end == 0 else (-dx / n, -dy / n)
    return None


def arc(p, rx, ry, turn, large, sweep, q):
    """An SVG arc as cubics of at most 45 degrees (off by less than 1/100000 of the radius)."""
    if p == q:
        return []
    rx, ry = abs(rx), abs(ry)
    if rx == 0 or ry == 0:
        return [(p, q)]
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    hx, hy = (p[0] - q[0]) / 2, (p[1] - q[1]) / 2
    x, y = c * hx + s * hy, -s * hx + c * hy
    grow = math.sqrt(max(1.0, (x / rx) ** 2 + (y / ry) ** 2))
    rx, ry = rx * grow, ry * grow
    below = (rx * y) ** 2 + (ry * x) ** 2
    k = math.sqrt(max(0.0, (rx * ry) ** 2 - below) / below) * (-1 if large == sweep else 1)
    cx, cy = k * rx * y / ry, -k * ry * x / rx
    start = math.atan2((y - cy) / ry, (x - cx) / rx)
    span = math.atan2((-y - cy) / ry, (-x - cx) / rx) - start
    if sweep and span < 0:
        span += 2 * math.pi
    if not sweep and span > 0:
        span -= 2 * math.pi
    place = (c * rx, s * rx, -s * ry, c * ry, c * cx - s * cy + (p[0] + q[0]) / 2, s * cx + c * cy + (p[1] + q[1]) / 2)
    n = max(1, math.ceil(abs(span) / (math.pi / 4) - 1e-9))
    step = span / n
    h = 4 / 3 * math.tan(step / 4)
    curves = []
    for i in range(n):
        a, b = start + i * step, start + (i + 1) * step
        ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
        curves.append(tuple(apply(place, v) for v in ((ca, sa), (ca - h * sa, sa + h * ca), (cb + h * sb, sb - h * cb), (cb, sb))))
    curves[0] = (p,) + curves[0][1:]
    curves[-1] = curves[-1][:3] + (q,)
    return curves


def parse_path(text):
    """The path's subpaths: a list of (curves, closed)."""
    token = re.compile(r"\s*,?\s*(?:([A-Za-z])|([+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?))")
    at, command = 0, None
    here = first = (0.0, 0.0)
    subpaths, curves = [], []
    bend = None  # The last control point and its kind, for S and T.
    drawn = False  # Whether the subpath has a command, though perhaps no length.

    def finish(closed):
        if curves or drawn:
            subpaths.append((curves or [(here, here)], closed))

    def letter():
        nonlocal at
        m = token.match(text, at)
        if m and m[1]:
            at = m.end()
            return m[1]
        return None

    def number(flag=False):
        nonlocal at
        m = re.compile(r"\s*,?\s*([01])").match(text, at) if flag else token.match(text, at)
        if not m or not m[m.lastindex] or (not flag and m[1]):
            raise ValueError(f"path data at {at}")
        at = m.end()
        return float(m[m.lastindex])

    while text[at:].strip():
        command = letter() or {"M": "L", "m": "l"}.get(command, command)
        kind, relative = command.upper(), command.islower()
        ox, oy = here if relative else (0, 0)

        def pair():
            x = number()
            return (x + ox, number() + oy)

        if kind == "M":
            finish(False)
            curves, here, bend, drawn = [], pair(), None, False
            first = here
            continue
        if kind == "Z":
            drawn = True
            if math.dist(here, first) > 1e-9:
                curves.append((here, first))
            elif curves:
                curves[-1] = curves[-1][:-1] + (first,)
            finish(True)
            curves, here, bend, drawn = [], first, None, False
            continue
        drawn, was, bend = True, bend, None
        if kind == "L":
            new = [(here, pair())]
        elif kind == "H":
            new = [(here, (number() + ox, here[1]))]
        elif kind == "V":
            new = [(here, (here[0], number() + oy))]
        elif kind == "C":
            new = [(here, pair(), pair(), pair())]
            bend = ("C", new[0][2])
        elif kind == "S":
            new = [(here, mix(was[1], here, 2) if was and was[0] == "C" else here, pair(), pair())]
            bend = ("C", new[0][2])
        elif kind in "QT":
            if kind == "Q":
                q = pair()
            else:
                q = mix(was[1], here, 2) if was and was[0] == "Q" else here
            end, bend = pair(), ("Q", q)
            new = [(here, mix(here, q, 2 / 3), mix(end, q, 2 / 3), end)]
        elif kind == "A":
            rx, ry, turn, large, sweep = number(), number(), number(), number(True), number(True)
            end = pair()
            new = arc(here, rx, ry, turn, large, sweep, end)
            here = end
        else:
            raise ValueError(f"path command {command}")
        curves += [c for c in new if any(math.dist(p, c[0]) > 1e-9 for p in c)]
        here = new[-1][-1] if new else here
    finish(False)
    return subpaths


def ellipse(cx, cy, rx, ry):
    right, left = (cx + rx, cy), (cx - rx, cy)
    return [(arc(right, rx, ry, 0, 0, 1, left) + arc(left, rx, ry, 0, 0, 1, right), True)]


def rectangle(x, y, w, h, rx=0.0, ry=0.0):
    if not rx or not ry:
        return parse_path(f"M{x} {y}h{w}v{h}h{-w}z")
    rx, ry = min(rx, w / 2), min(ry, h / 2)
    corner = f"a{rx} {ry} 0 0 1 "
    return parse_path(f"M{x + rx} {y}h{w - 2 * rx}{corner}{rx} {ry}v{h - 2 * ry}{corner}{-rx} {ry}"
                      f"h{2 * rx - w}{corner}{-rx} {-ry}v{2 * ry - h}{corner}{rx} {-ry}z")


# ---------------------------------------------------------------- strokes

def offset(curve, d):
    """The curve moved sideways by d, as one curve: right for a line or a short arc."""
    a, b = direction(curve, 0), direction(curve, 1)
    p, q = curve[0], curve[-1]
    p2, q2 = (p[0] - a[1] * d, p[1] + a[0] * d), (q[0] - b[1] * d, q[1] + b[0] * d)
    if len(curve) == 2:
        return (p2, q2)
    cx, cy = q[0] - p[0], q[1] - p[1]
    k = ((q2[0] - p2[0]) * cx + (q2[1] - p2[1]) * cy) / max(cx * cx + cy * cy, 1e-18)
    return (p2, (p2[0] + (curve[1][0] - p[0]) * k, p2[1] + (curve[1][1] - p[1]) * k),
            (q2[0] + (curve[2][0] - q[0]) * k, q2[1] + (curve[2][1] - q[1]) * k), q2)


def stroke_curve(curve, half, near, depth=0):
    """Closed shapes that together cover the stroke of one curve, without its ends."""
    sides = [offset(curve, half), offset(curve, -half)]
    if len(curve) == 4 and depth < 6:
        middle, along = point(curve, 0.5), direction(section(curve, 0.5, 1), 0)
        for side, d in zip(sides, (half, -half)):
            m = point(side, 0.5)
            if abs((m[0] - middle[0]) * -along[1] + (m[1] - middle[1]) * along[0] - d) > near:
                return [s for t in (0, 0.5) for s in stroke_curve(section(curve, t, t + 0.5), half, near, depth + 1)]
    left, right = sides[0], sides[1][::-1]
    return [[left, (left[-1], right[0]), right, (right[-1], left[0])]]


def polygon(*points):
    return list(zip(points, points[1:] + points[:1]))


def corner(p, a, b, half, limit):
    """What fills a corner at p from direction a to b: up to the mitre's tip, or cut off beyond the limit."""
    side = -half if a[0] * b[1] - a[1] * b[0] > 0 else half
    one, two = ((p[0] - v[1] * side, p[1] + v[0] * side) for v in (a, b))
    along = 1 + a[0] * b[0] + a[1] * b[1]
    if along * limit * limit < 2:
        return polygon(p, one, two)
    return polygon(p, one, (p[0] - (a[1] + b[1]) * side / along, p[1] + (a[0] + b[0]) * side / along), two)


def stroke(subpaths, width, join, cap, limit, near):
    """A stroke as closed shapes; what any of them covers is covered."""
    if join not in ("miter", "round", "bevel") or cap not in ("butt", "round", "square"):
        raise ValueError(f"stroke with {join} corners and {cap} ends")
    half, shapes = width / 2, []
    if half <= 0:
        return shapes

    def disc(p):
        shapes.append(ellipse(p[0], p[1], half, half)[0][0])

    def end(p, way):
        """The end at p of a line that leaves it in direction `way`."""
        if cap == "round":
            disc(p)
        elif cap == "square":
            x, y = way[0] * half, way[1] * half
            shapes.append(polygon((p[0] - y, p[1] + x), (p[0] - y + x, p[1] + x + y), (p[0] + y + x, p[1] - x + y), (p[0] + y, p[1] - x)))

    for curves, closed in subpaths:
        if not curves:
            continue
        if direction(curves[0], 0) is None:  # A line without length is a dot, if its ends are not butt.
            end(curves[0][0], (1, 0))
            if cap == "square":
                end(curves[0][0], (-1, 0))
            continue
        for curve in curves:
            shapes += stroke_curve(curve, half, near)
        for before, after in list(zip(curves, curves[1:])) + ([(curves[-1], curves[0])] if closed else []):
            a, b = direction(before, 1), direction(after, 0)
            if abs(a[0] * b[1] - a[1] * b[0]) > 1e-4 or a[0] * b[0] + a[1] * b[1] < 0:
                if join == "round":
                    disc(before[-1])
                else:
                    shapes.append(corner(before[-1], a, b, half, limit if join == "miter" else 0))
        if not closed:
            back, on = direction(curves[0], 0), direction(curves[-1], 1)
            end(curves[0][0], (-back[0], -back[1]))
            end(curves[-1][-1], on)
    return shapes


# ---------------------------------------------------------------- the drawing as a list of paints

class Part:
    """A closed outline with its own fill rule."""

    def __init__(self, curves, rule="nonzero"):
        self.curves, self.rule = curves, rule

    def holds(self, winding):
        return winding % 2 == 1 if self.rule == "evenodd" else winding != 0


class Paint:
    """One colour where any of `parts` lies and, for every one of `clips`, any of its parts."""

    def __init__(self, parts, clips, light, alpha):
        self.parts, self.clips, self.light, self.alpha = parts, clips, light, alpha

    def used(self):
        return self.parts + [p for clip in self.clips for p in clip]

    def look(self, inside):
        """Its opacity, and its light times that."""
        if any(p in inside for p in self.parts) and all(any(p in inside for p in clip) for clip in self.clips):
            return self.alpha, self.light * self.alpha
        return 0.0, 0.0


class Layer:
    """Paints drawn together (the last on top), then made weaker by an opacity and a mask's paints."""

    def __init__(self, paints, opacity, mask):
        self.paints, self.opacity, self.mask = paints, opacity, mask

    def used(self):
        return [part for paint in self.paints + (self.mask or []) for part in paint.used()]

    def look(self, inside):
        alpha, light = pile(self.paints, inside)
        k = self.opacity * (1 if self.mask is None else pile(self.mask, inside)[1])
        return alpha * k, light * k


def pile(paints, inside):
    """Opacity, and light times that, of paints over each other."""
    alpha = light = 0.0
    for paint in paints:
        a, l = paint.look(inside)
        alpha, light = a + alpha * (1 - a), l + light * (1 - a)
    return alpha, light


def grey(colour):
    """A mask colour's strength: its luminance."""
    colour = NAMED.get(colour.strip().lower(), colour.strip())
    m = re.fullmatch(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})", colour)
    levels = re.fullmatch(r"rgb\(\s*(\d+)[\s,]+(\d+)[\s,]+(\d+)\s*\)", colour)
    if m:
        h = m[1] if len(m[1]) == 6 else "".join(c * 2 for c in m[1])
        parts = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    elif levels:
        parts = [min(255, int(v)) for v in levels.groups()]
    else:
        raise ValueError(f"colour {colour} in a mask")
    return sum(k * v / 255 for k, v in zip((0.2125, 0.7154, 0.0721), parts))


def share(text):
    """An opacity or a stop's place: a number or a percentage, from 0 to 1."""
    text = text.strip()
    return min(1.0, max(0.0, float(text[:-1]) / 100 if text.endswith("%") else float(text)))


class Drawing:
    def __init__(self, text):
        self.root = ET.fromstring(text)
        if any(self.tag(e) == "style" for e in self.root.iter()):
            raise ValueError("a style sheet")
        extra = {"viewBox", "width", "height", "version", "preserveAspectRatio", "color", "baseProfile"}
        look = self.attributes(self.root, set(INHERITED) | {"id"} | extra)
        box = look.get("viewBox") or f"0 0 {look['width']} {look['height']}".replace("px", "")
        self.box = [float(v) for v in re.split(r"[\s,]+", box.strip())]
        self.unit = max(self.box[2:]) / PICTURE
        self.by_id = {e.get("id"): e for e in self.root.iter() if e.get("id")}
        room = [self.part(rectangle(*self.box), (1, 0, 0, 1, 0, 0))]
        self.paints = []
        look = {k: v for k, v in look.items() if k in INHERITED}
        for child in self.root:
            self.walk(child, (1, 0, 0, 1, 0, 0), look, [room], self.paints, None)

    def attributes(self, element, known=frozenset(KNOWN)):
        """The element's attributes, with those of its style; what is not known is an error."""
        found = {("href" if k == LINK else k): v for k, v in element.items()
                 if (k == LINK or not k.startswith("{")) and not k.startswith(("data-", "aria-")) and k != "role"}
        for rule in found.pop("style", "").split(";"):
            if rule.strip():
                name, _, value = rule.partition(":")
                found[name.strip()] = value.strip()
        unknown = set(found) - known
        if unknown:
            raise ValueError(f"{self.tag(element)} with {', '.join(sorted(unknown))}")
        return found

    def length(self, found, name, default="0"):
        text = str(found.get(name, default)).strip()
        if text.endswith("%"):
            wide, high = self.box[2:]
            whole = {"x": wide, "w": wide, "y": high, "h": high}.get(name.replace("c", "").replace("r", "")[:1])
            return float(text[:-1]) / 100 * (whole or math.hypot(wide, high) / math.sqrt(2))
        return float(text.removesuffix("px"))

    @staticmethod
    def tag(element):
        return element.tag.split("}")[-1]

    def part(self, subpaths, place, rule="nonzero"):
        curves = []
        for piece, closed in subpaths:
            curves += piece
            if not closed and piece[-1][-1] != piece[0][0]:
                curves.append((piece[-1][-1], piece[0][0]))
        return Part([tuple(apply(place, p) for p in c) for c in curves], rule)

    def linked(self, reference, tag):
        m = re.fullmatch(r"url\(#(.+)\)", reference)
        element = self.by_id.get(m[1]) if m else None
        if element is None or self.tag(element) != tag:
            raise ValueError(f"no {tag} {reference}")
        return element

    def outline(self, element, found):
        kind = self.tag(element)

        def get(name):
            return self.length(found, name)

        if kind == "path":
            return parse_path(found.get("d", ""))
        if kind in ("polygon", "polyline"):
            return parse_path("M" + found["points"] + ("Z" if kind == "polygon" else "")) if found.get("points", "").strip() else []
        if kind == "circle":
            return ellipse(get("cx"), get("cy"), get("r"), get("r"))
        if kind == "ellipse":
            return ellipse(get("cx"), get("cy"), get("rx"), get("ry"))
        if kind == "line":
            return parse_path(f"M{get('x1')} {get('y1')}L{get('x2')} {get('y2')}")
        if kind == "rect":
            rx = self.length(found, "rx", found.get("ry", 0))
            return rectangle(get("x"), get("y"), get("width"), get("height"), rx, self.length(found, "ry", found.get("rx", 0)))
        raise ValueError(f"element {kind}")

    def clip_parts(self, reference, place):
        holder = self.linked(reference, "clipPath")
        look = self.attributes(holder, set(INHERITED) | {"id", "clipPathUnits", "transform"})
        if look.get("clipPathUnits", "userSpaceOnUse") != "userSpaceOnUse":
            raise ValueError("a clip in other units")
        place, parts = multiply(place, parse_transform(look.get("transform"))), []
        for child in holder:
            found = self.attributes(child)
            if found.get("clip-path"):
                raise ValueError("a clip inside a clip")
            parts.append(self.part(self.outline(child, found), multiply(place, parse_transform(found.get("transform"))),
                                   found.get("clip-rule", look.get("clip-rule", "nonzero"))))
        return parts

    def mask_paints(self, reference, place, outline):
        holder = self.linked(reference, "mask")
        look = self.attributes(holder, HOLDER | {"maskUnits", "maskContentUnits"})
        if look.get("maskContentUnits", "userSpaceOnUse") != "userSpaceOnUse":
            raise ValueError("a mask in other units")
        frame = place
        if look.get("maskUnits", "objectBoundingBox") == "userSpaceOnUse":
            room = [self.length(look, k, d) for k, d in (("x", "-10%"), ("y", "-10%"), ("width", "120%"), ("height", "120%"))]
        else:
            room = [float(v[:-1]) / 100 if v.endswith("%") else float(v)
                    for v in (look.get(k, d) for k, d in (("x", "-0.1"), ("y", "-0.1"), ("width", "1.2"), ("height", "1.2")))]
            frame = multiply(place, self.frame(outline))
        edge, paints = [self.part(rectangle(*room), frame)], []
        look = {k: v for k, v in look.items() if k in INHERITED}
        for child in holder:
            self.walk(child, place, look, [edge], paints, True)
        return paints

    @staticmethod
    def frame(outline):
        """The transform from the unit square to the box round an outline."""
        if outline is None:
            raise ValueError("a mask on a group without maskUnits=\"userSpaceOnUse\"")
        points = [point(c, i / 64) for curves, _ in outline for c in curves for i in range(65)]
        xs, ys = zip(*points)
        return (max(xs) - min(xs), 0, 0, max(ys) - min(ys), min(xs), min(ys))

    def walk(self, element, place, inherited, clips, paints, in_mask):
        """Add the element's paints, in painting order: greys in a mask, else the one colour."""
        kind = self.tag(element)
        if kind in SILENT or not element.tag.startswith(SVG):
            return
        found = self.attributes(element)
        place = multiply(place, parse_transform(found.get("transform")))
        look = {**inherited, **{k: found[k] for k in INHERITED if k in found and found[k] != "inherit"}}
        if found.get("clip-path", "none") != "none":
            clips = clips + [self.clip_parts(found["clip-path"], place)]
        own, outline = [], None
        if kind == "g":
            for child in element:
                self.walk(child, place, look, clips, own, in_mask)
        elif kind == "use":
            target = self.by_id.get(found.get("href", "")[1:])
            if target is None:
                raise ValueError(f"use of {found.get('href')}")
            if self.tag(target) in SILENT:
                raise ValueError(f"use of a {self.tag(target)}")
            moved = multiply(place, (1, 0, 0, 1, self.length(found, "x"), self.length(found, "y")))
            self.walk(target, moved, look, clips, own, in_mask)
        else:
            outline = self.outline(element, found)
            fill, line = look.get("fill", "#000000"), look.get("stroke", "none")
            if fill != "none" and kind != "line":
                parts = [self.part(outline, place, look.get("fill-rule", "nonzero"))]
                own += self.coloured(parts, clips, fill, share(look.get("fill-opacity", "1")), place, outline, in_mask)
            if line != "none":
                shapes = stroke(outline, self.length(look, "stroke-width", "1"), look.get("stroke-linejoin", "miter"),
                                look.get("stroke-linecap", "butt"), float(look.get("stroke-miterlimit", 4)), 1e-4 * self.unit)
                parts = [self.part([(shape, True)], place) for shape in shapes]
                own += self.coloured(parts, clips, line, share(look.get("stroke-opacity", "1")), place, outline, in_mask)
        opacity, mask = share(found.get("opacity", "1")), found.get("mask", "none")
        if opacity == 1 and mask == "none":
            paints += own
        else:
            paints.append(Layer(own, opacity, None if mask == "none" else self.mask_paints(mask, place, outline)))

    def coloured(self, parts, clips, colour, alpha, place, outline, in_mask):
        """The parts as paints of a colour or of a gradient's steps."""
        if colour.startswith("url("):
            return [Paint(parts, clips + [[band]], light, a * alpha) for band, light, a in self.steps(colour, place, outline, in_mask)]
        return [Paint(parts, clips, self.light(colour, in_mask), alpha)]

    @staticmethod
    def light(colour, in_mask):
        if in_mask:
            return grey(colour)
        if colour != "currentColor":
            raise ValueError(f"colour {colour} outside a mask")
        return 1.0

    def steps(self, reference, place, outline, in_mask):
        """A gradient as bands across its axis: (part, light, opacity), each the same step in strength."""
        m = re.fullmatch(r"url\(#(.+)\)", reference)
        gradient = self.by_id.get(m[1]) if m else None
        kind = self.tag(gradient) if gradient is not None else None
        if kind not in ("linearGradient", "radialGradient"):
            raise ValueError(f"no gradient {reference}")
        found = self.attributes(gradient, {"id", "gradientUnits", "gradientTransform", "x1", "y1", "x2", "y2", "cx", "cy", "r"})
        if found.get("gradientUnits", "objectBoundingBox") == "userSpaceOnUse":
            def get(name, default):
                return self.length(found, name, default)
        else:
            place = multiply(place, self.frame(outline))

            def get(name, default):
                text = found.get(name, default)
                return float(text[:-1]) / 100 if text.endswith("%") else float(text)
        place = multiply(place, parse_transform(found.get("gradientTransform")))
        stops = []
        for stop in gradient:
            s = self.attributes(stop, {"id", "offset", "stop-color", "stop-opacity"})
            stops.append((max([share(s.get("offset", "0"))] + [o for o, _, _ in stops[-1:]]),
                          self.light(s.get("stop-color", "#000000"), in_mask), share(s.get("stop-opacity", "1"))))
        walked = [0.0]
        for (_, l0, a0), (_, l1, a1) in zip(stops, stops[1:]):
            walked.append(walked[-1] + abs(l1 - l0) + abs(a1 - a0))

        def at(way):
            for s0, s1, w0, w1 in zip(stops, stops[1:], walked, walked[1:]):
                if w1 > w0 and way <= w1 + 1e-12:
                    k = (way - w0) / (w1 - w0)
                    return tuple(u + (v - u) * k for u, v in zip(s0, s1))
            return stops[-1]

        if kind == "linearGradient":
            x1, y1, x2, y2 = (get(k, d) for k, d in (("x1", "0%"), ("y1", "0%"), ("x2", "100%"), ("y2", "0%")))
            size = math.hypot(x2 - x1, y2 - y1)
            axis = (x2 - x1, y2 - y1, y1 - y2, x2 - x1, x1, y1)
        else:
            size = get("r", "50%")
            axis = (size, 0, 0, size, get("cx", "50%"), get("cy", "50%"))
        place = multiply(place, axis)
        if not stops or not size:
            raise ValueError("an empty gradient")
        # Far enough to cover the picture, wherever the gradient lies and however it is turned.
        a, b, c, d, e, f = place
        corners = [(x - e, y - f) for x in (self.box[0], self.box[0] + self.box[2]) for y in (self.box[1], self.box[1] + self.box[3])]
        far = 1.1 + max(math.hypot(d * x - c * y, a * y - b * x) for x, y in corners) / abs(a * d - b * c)
        each = walked[-1] / GRADIENT_STEPS
        bands = []
        for i in range(GRADIENT_STEPS):
            first, last = i == 0, i == GRADIENT_STEPS - 1
            low, high = 0 if first else at(i * each)[0], far if last else at((i + 1) * each)[0]
            if kind == "linearGradient":
                low = -far if first else low
                band = self.part(rectangle(low, -far, high - low, 2 * far), place)
            else:
                band = self.part(ellipse(0, 0, high, high) + (ellipse(0, 0, low, low) if low else []), place, "evenodd")
            bands.append((band, *at((i + 0.5) * each)[1:]))
        return bands


# ---------------------------------------------------------------- the plane cut along all outlines

class Edge:
    """A short piece from grid point a to b (a < b): the windings it adds, and its place on a curve."""
    __slots__ = ("turns", "curve", "ta", "tb")

    def __init__(self, turns, curve, ta, tb):
        self.turns, self.curve, self.ta, self.tb = turns, curve, ta, tb


class Plane:
    """All outlines of `parts`, split where they meet, with the parts that hold each side of each piece."""

    def __init__(self, parts, unit):
        self.scale = GRID / unit
        self.parts, self.curves, self.edges = parts, [], {}
        for number, part in enumerate(parts):
            for curve in part.curves:
                self.add_curve(number, curve, unit)
        self.split()
        self.sides = self.find_sides()

    def add_curve(self, number, curve, unit):
        length = sum(math.dist(p, q) for p, q in zip(curve, curve[1:]))
        count = length / (PIECE * unit)
        if len(curve) == 4:
            bend = max(math.dist(mix(a, c, 0.5), b) * 2 for a, b, c in zip(curve, curve[1:], curve[2:]))
            count = max(count, math.sqrt(0.75 * bend / (FLATNESS * unit)))
        count = max(1, math.ceil(count))
        self.curves.append(curve)
        before = self.snap(curve[0])
        for i in range(count):
            after = self.snap(curve[-1] if i == count - 1 else point(curve, (i + 1) / count))
            self.put(before, after, {number: 1}, len(self.curves) - 1, i / count, (i + 1) / count)
            before = after

    def snap(self, p):
        return (round(p[0] * self.scale), round(p[1] * self.scale))

    def put(self, a, b, turns, curve, ta, tb):
        if a == b:
            return
        if a > b:
            a, b, ta, tb = b, a, tb, ta
            turns = {k: -v for k, v in turns.items()}
        old = self.edges.get((a, b))
        if old is None:
            self.edges[a, b] = Edge(dict(turns), curve, ta, tb)
            return
        for k, v in turns.items():
            old.turns[k] = old.turns.get(k, 0) + v
        if curve < old.curve:
            old.curve, old.ta, old.tb = curve, ta, tb

    def split(self):
        """Split at crossings, again and again: rounding a crossing to the grid may make a new one."""
        fresh = set(self.edges)
        for _ in range(30):
            cuts = self.crossings(fresh)
            if not cuts:
                return
            before = set(self.edges)
            for (a, b), points in cuts.items():
                edge = self.edges.pop((a, b))
                before.discard((a, b))
                dx, dy = b[0] - a[0], b[1] - a[1]
                whole = dx * dx + dy * dy
                stops = sorted((((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / whole, p) for p in points)
                last, t_last = a, edge.ta
                for k, p in stops + [(1.0, b)]:
                    t = edge.ta + (edge.tb - edge.ta) * min(1.0, max(0.0, k))
                    self.put(last, p, edge.turns, edge.curve, t_last, t)
                    last, t_last = p, t
            fresh = set(self.edges) - before
        raise ValueError("the outlines could not be split")

    def crossings(self, fresh):
        """The points at which edges must be split; only pairs with a fresh edge can have new ones."""
        cell = int(PIECE * GRID)
        cells = defaultdict(list)
        for e in self.edges:
            (ax, ay), (bx, by) = e
            for cx in range(ax // cell, bx // cell + 1):
                for cy in range(min(ay, by) // cell, max(ay, by) // cell + 1):
                    cells[cx, cy].append(e)
        cuts, seen = defaultdict(set), set()
        for group in cells.values():
            for i, e in enumerate(group):
                (ax, ay), (bx, by) = e
                low, high = (ay, by) if ay < by else (by, ay)
                e_fresh = e in fresh
                for f in group[i + 1:]:
                    (cx, cy), (dx, dy) = f
                    if cx > bx or dx < ax or (cy > high and dy > high) or (cy < low and dy < low):
                        continue
                    if not (e_fresh or f in fresh) or (e, f) in seen:
                        continue
                    seen.add((e, f))
                    ux, uy, vx, vy = bx - ax, by - ay, dx - cx, dy - cy
                    c = ux * (cy - ay) - uy * (cx - ax)
                    d = ux * (dy - ay) - uy * (dx - ax)
                    a = vx * (ay - cy) - vy * (ax - cx)
                    b = vx * (by - cy) - vy * (bx - cx)
                    # An end within 0.7 of a grid step of the other edge counts as on it: edges that run side by
                    # side then become one, where rounding would else make crossing after crossing.
                    e_long, f_long = ux * ux + uy * uy, vx * vx + vy * vy
                    met = False
                    for side, p, line, long in ((c, f[0], e, e_long), (d, f[1], e, e_long), (a, e[0], f, f_long), (b, e[1], f, f_long)):
                        if 2 * side * side < long and p not in line:
                            (px, py), (qx, qy) = line
                            if 0 < (p[0] - px) * (qx - px) + (p[1] - py) * (qy - py) < long:
                                cuts[line].add(p)
                                met = True
                    if not met and ((c > 0 > d) or (c < 0 < d)) and ((a > 0 > b) or (a < 0 < b)):
                        k = a / (a - b)
                        p = (round(ax + ux * k), round(ay + uy * k))
                        if p not in e:
                            cuts[e].add(p)
                        if p not in f:
                            cuts[f].add(p)
        return cuts

    def find_sides(self):
        """For each edge a -> b: the parts that hold its left and its right (left: 90 degrees from x to y)."""
        cell = int(PIECE * GRID) // 4
        rows, columns = defaultdict(list), defaultdict(list)
        for (a, b), edge in self.edges.items():
            for lines, k in ((rows, 1), (columns, 0)):
                low, high = sorted((a[k], b[k]))
                if low != high:
                    for i in range(low // cell, high // cell + 1):
                        lines[i].append((low, high, a, b, edge.turns, max(a[1 - k], b[1 - k])))
        sides = {}
        for (a, b), edge in self.edges.items():
            # A ray from the middle, along x or for a level edge along y; all doubled, to stay whole.
            k = 1 if a[1] != b[1] else 0
            lines = rows if k == 1 else columns
            mx, my = a[0] + b[0], a[1] + b[1]
            across, along = (my, mx) if k == 1 else (mx, my)
            near = defaultdict(int)
            for low, high, c, d, turns, reach in lines[(across // 2) // cell]:
                if not 2 * low <= across < 2 * high or 2 * reach < along or (c, d) == (a, b):
                    continue
                turn = (d[0] - c[0]) * (my - 2 * c[1]) - (d[1] - c[1]) * (mx - 2 * c[0])
                rising = d[k] > c[k]
                if (turn > 0) == (rising if k == 1 else not rising):
                    sign = 1 if rising == (k == 1) else -1
                    for part, w in turns.items():
                        near[part] += sign * w
            far = dict(near)
            sign = 1 if (b[k] > a[k]) == (k == 1) else -1
            for part, w in edge.turns.items():
                far[part] = far.get(part, 0) + sign * w
            near_set, far_set = (frozenset(p for p, w in s.items() if w and self.parts[p].holds(w)) for s in (near, far))
            near_is_left = (b[1] < a[1]) if k == 1 else (b[0] > a[0])
            sides[a, b] = (near_set, far_set) if near_is_left else (far_set, near_set)
        return sides

    def regions(self, names):
        """Loops of curves round each region; names(parts that hold a place) gives the regions it is in."""
        known = {}

        def of(numbers):
            if numbers not in known:
                known[numbers] = frozenset(names({self.parts[n] for n in numbers}))
            return known[numbers]

        out = defaultdict(lambda: defaultdict(list))
        for (a, b), (left, right) in self.sides.items():
            left, right = of(left), of(right)
            for name in left - right:
                out[name][a].append(b)
            for name in right - left:
                out[name][b].append(a)
        return {name: self.loops(ways) for name, ways in out.items()}

    def loops(self, ways):
        loops = []
        for start in list(ways):
            while ways[start]:
                loop, here, came = [], start, None
                while True:
                    choices = ways[here]
                    if came is not None and len(choices) > 1:
                        back = math.atan2(came[1] - here[1], came[0] - here[0])
                        choices.sort(key=lambda p: (back - math.atan2(p[1] - here[1], p[0] - here[0])) % (2 * math.pi), reverse=True)
                    after = choices.pop()
                    loop.append((here, after))
                    came, here = here, after
                    if here == start:
                        break
                area = sum(a[0] * b[1] - a[1] * b[0] for a, b in loop) / 2 / GRID ** 2
                around = sum(math.dist(a, b) for a, b in loop) / GRID
                if abs(area) > THINNEST * around / 2:
                    loops.append(self.join(loop))
        return loops

    def join(self, loop):
        """The loop's short pieces as long pieces of their curves."""
        runs = []
        for a, b in loop:
            edge = self.edges[(a, b) if a < b else (b, a)]
            t0, t1 = (edge.ta, edge.tb) if a < b else (edge.tb, edge.ta)
            runs.append([edge.curve, t0, t1, a, b])
        joined = []
        for run in runs + [None]:
            last = joined[-1] if joined else None
            if run is None:
                if len(joined) > 1 and self.follows(joined[-1], joined[0]):
                    tail = joined.pop()
                    joined[0][1], joined[0][3] = tail[1], tail[3]
            elif last and self.follows(last, run):
                last[2], last[4] = run[2], run[4]
            else:
                joined.append(run)
        curves = []
        for number, t0, t1, a, b in joined:
            piece = section(self.curves[number], t0, t1)
            a, b = (tuple(v / self.scale for v in p) for p in (a, b))
            if len(piece) == 2:
                curves.append((a, b))
            else:
                shift = [(e[0] - p[0], e[1] - p[1]) for e, p in ((a, piece[0]), (b, piece[3]))]
                curves.append((a,) + tuple((p[0] + s[0], p[1] + s[1]) for p, s in zip(piece[1:3], shift)) + (b,))
        return curves

    @staticmethod
    def follows(one, two):
        return one[0] == two[0] and abs(one[2] - two[1]) < 1e-9 and (one[2] > one[1]) == (two[2] > two[1]) and one[4] == two[3]


# ---------------------------------------------------------------- from drawing to flat file

def flatten(drawing, underlap=UNDERLAP):
    """The drawing's strengths, each with the loops round its area: {strength: loops}."""
    parts = list(dict.fromkeys(part for paint in drawing.paints for part in paint.used()))

    def strength(inside):
        value = round(pile(drawing.paints, inside)[0], 3)
        return {value} if value > 0 else set()

    regions = Plane(parts, drawing.unit).regions(strength)
    return lap_under(regions, drawing.unit, underlap) if underlap else regions


def lap_under(regions, unit, underlap):
    """Run each weaker area a hair under its neighbours of full strength.

    Two smooth edges side by side let a hairline through. Full strength hides what is under it, so there
    the hair costs nothing; under anything weaker it would show, so there it is left out.
    """
    full = regions.get(1.0)
    if not full or len(regions) == 1:
        return regions
    areas = {value: Part([c for loop in loops for c in loop], "evenodd") for value, loops in regions.items()}
    hairs = {value: [Part(shape) for loop in loops for curve in loop for shape in stroke_curve(curve, underlap * unit, 1e-3 * unit)]
             for value, loops in regions.items() if value != 1.0}
    owner = {part: value for value, parts in hairs.items() for part in parts}

    def names(inside):
        found = {value for value, area in areas.items() if area in inside}
        if 1.0 in found:
            found |= {owner[p] for p in inside if p in owner}
        return found

    return Plane(list(areas.values()) + list(owner), unit).regions(names)


def write(drawing, regions):
    digits = max(0, 4 - round(math.log10(drawing.unit)))

    def number(v):
        text = f"{v:.{digits}f}".rstrip("0").rstrip(".")
        return "0" if text in ("-0", "") else text

    def pairs(points):
        return " ".join(number(v) for p in points for v in p)

    lines = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="%s">' % " ".join(f"{v:g}" for v in drawing.box)]
    for value in sorted(regions):
        data = ""
        for loop in regions[value]:
            data += "M" + pairs(loop[0][:1])
            for i, curve in enumerate(loop):
                if len(curve) == 4:
                    data += "C" + pairs(curve[1:])
                elif i < len(loop) - 1:
                    data += "L" + pairs(curve[1:])
            data += "Z"
        if data:
            weak = "" if value == 1.0 else f' fill-opacity="{value:g}"'
            lines.append(f'<path fill="currentColor" fill-rule="evenodd"{weak} d="{data}"/>')
    return "\n".join(lines + ["</svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--all", action="store_true", help="every .svg of a folder")
    parser.add_argument("--underlap", type=float, default=UNDERLAP,
                        help="how far weaker areas run under full strength, in a 32-point picture (%(default)s)")
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    jobs = [(args.source, args.target)]
    if args.all:
        args.target.mkdir(parents=True, exist_ok=True)
        jobs = [(f, args.target / f.name) for f in sorted(args.source.glob("*.svg"))]
    failed = 0
    for source, target in jobs:
        try:
            if source.resolve() == target.resolve():
                raise ValueError("the source would be overwritten")
            drawing = Drawing(source.read_text(encoding="utf-8"))
            regions = flatten(drawing, args.underlap)
            text = write(drawing, regions)
            target.write_text(text, encoding="utf-8")
            print(f"{source.stem}: {len(text)} bytes, strengths {', '.join(f'{v:g}' for v in sorted(regions))}")
        except (ValueError, KeyError, RecursionError, ET.ParseError) as error:
            failed += 1
            print(f"{source.stem}: NOT flattened: {error}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
