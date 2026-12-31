"""python3 infector.py: Up Your Arsenal's symbol of the Infector, redrawn sharp: ../infector.svg.

Measured on the game's own 32 by 32 picture point by point (these are its units, 0 to 32; a point's middle is at x + 0.5). What it shows: a germ, as under
a microscope. Its parts, each a named number below:

  the field    a thin true circle round the whole picture, at the weaker strength; nowhere broken, the bodies lie over it
  the cell     a large disc in the field's middle
  the bud      a smaller disc on the cell's right, grown on to it by a short neck; it reaches the field's circle
  the ball     a middle-sized disc at the lower left, grown on to the cell by a short neck; the field's circle runs under it
  the spore    a small disc ON the field's circle at the upper right, held to the cell by a thin stalk that widens towards the cell
  the glints   a weak window in the upper part of the cell, of the bud and of the ball, each under a rim of the body's full strength

Three strengths of the one colour, as the game's has here: 1 (the bodies), 0.60 (the field), 0.31 (the glints). They are not the 0.75 and 0.45 of the Shock Blaster:
in this picture the field's points stand at 0.60 where they are wholly covered, and the glints' at 0.31.

Drawn otherwise than measured, on purpose:
  the field    the game's has its middle line at about 15.6 and is about 1.1 wide, so the picture's four edges cut it flat; here it is 15.5 and 1.0, whole
  the bodies   the bud and the ball are a little fuller at their shoulders than a circle (by 0.2 to 0.3 of a point) and a little wider than high; here true circles
  the glint    the cell's has one full point in its right edge (x 19, y 11), a waist over the part that hangs down; here its edge runs straight past it"""
from math import cos, hypot, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent

FIELD_STRENGTH, GLINT_STRENGTH = 0.60, 0.31             # against the bodies' 1

FIELD = (16.0, 16.0, 15.5)                              # the field's circle: x, y of its middle, the radius of its middle line
FIELD_WIDE = 1.0                                        # how wide its line is

# The bodies: x, y of the middle, radius.
CELL = (16.12, 15.76, 8.08)
BUD = (28.1, 13.75, 3.4)
BALL = (6.6, 25.52, 4.36)
SPORE = (24.2, 3.2, 2.55)

# A neck between the cell and a body that does not reach it: on each side the outline swings in with a circle that touches both; its radius on the upper side,
# then on the lower. A larger radius makes that side of the neck stand further out (a thicker neck); too small a one cannot reach both and is refused.
BUD_NECK, BALL_NECK = (0.5, 0.5), (1.1, 1.0)

# The stalk from the spore to the cell: where it aims in the cell, how wide it is where it leaves the spore and where it reaches the cell (it widens evenly), and
# the radius with which each side runs out into the cell's outline: on the side of the cell's glint, then on the bud's side.
STALK_AIMS, STALK_WIDE, STALK_ROOT = (16.5, 14.3), (0.6, 1.5), (1.8, 0.8)

# The cell's glint: the rim over it is CELL_RIM wide, so its upper edge is a circle about the cell's middle, from the first to the second of CELL_GLINT_TOP
# (degrees about the cell's middle, clockwise from the right). The rest of its outline is a smooth line through CELL_GLINT, clockwise: down its right side, round
# the part that hangs down on the right, up along its lower edge to the left, up its left side.
CELL_RIM = 0.45
CELL_GLINT_TOP = (-117.0, -71.0)
CELL_GLINT = [(19.6, 9.8), (19.35, 11.2), (19.1, 12.4), (18.4, 13.2), (17.5, 13.3), (16.7, 12.7), (15.6, 12.05), (14.0, 11.6), (12.75, 11.1), (12.3, 10.2)]

# The small glints, each an oval: x, y of its middle, half its length, half its height, how far it is turned (degrees, clockwise).
BUD_GLINT = (28.2, 11.75, 1.35, 0.85, 0.0)
BALL_GLINT = (5.75, 23.3, 1.9, 1.2, -6.0)


def number(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def spot(p) -> str: return f"{number(p[0])} {number(p[1])}"


def disc(body, fill: str) -> str: return f'<circle cx="{number(body[0])}" cy="{number(body[1])}" r="{number(body[2])}" fill="{fill}"/>'


def arc(r: float, centre, start, end) -> str:
    """The shorter arc of radius R about CENTRE from START to END, as a piece of a path that stands at START."""
    turns = (start[0] - centre[0]) * (end[1] - centre[1]) - (start[1] - centre[1]) * (end[0] - centre[0])
    return f"A{number(r)} {number(r)} 0 0 {1 if turns > 0 else 0} {spot(end)}"


def towards(body, p) -> tuple[float, float]:
    """The place on BODY's outline that lies towards P."""
    d = hypot(p[0] - body[0], p[1] - body[1])
    return body[0] + (p[0] - body[0]) * body[2] / d, body[1] + (p[1] - body[1]) * body[2] / d


def neck(a, b, radii, fill: str) -> str:
    """What joins two discs that do not touch: on each side a circle touches both from outside, and the outline follows it from the one to the other.
    RADII: that circle's radius on the upper side, then on the lower."""
    d = hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d
    upper = -1 if ux > 0 else 1                                                 # which way across the line from a to b is up the picture
    touching = []
    for side, r in zip((upper, -upper), radii):
        far = ((a[2] + r) ** 2 - (b[2] + r) ** 2 + d * d) / (2 * d)             # how far along from a's middle the touching circle's middle lies
        if (a[2] + r) ** 2 <= far * far: raise ValueError(f"a circle of radius {r} is too small to touch both discs: no neck")
        out = sqrt((a[2] + r) ** 2 - far * far) * side
        touching.append(((a[0] + ux * far - uy * out, a[1] + uy * far + ux * out), r))
    (one, r1), (other, r2) = touching
    return (f'<path d="M{spot(towards(a, one))}{arc(r1, one, towards(a, one), towards(b, one))}L{spot(b)}L{spot(towards(b, other))}'
            f'{arc(r2, other, towards(b, other), towards(a, other))}L{spot(a)}Z" fill="{fill}"/>')


def stalk(start, body, aims, wide, roots, fill: str) -> str:
    """A band from disc START towards AIMS in disc BODY, WIDE[0] where it leaves START and WIDE[1] where its middle line reaches BODY's outline. Where a side of it
    meets BODY's outline, a circle touches both, and the outline follows it: so the stalk runs out into the body with no corner.
    ROOTS: that circle's radius on the stalk's right side as one looks along it from START, then on its left."""
    d = hypot(aims[0] - start[0], aims[1] - start[1])
    ux, uy = (aims[0] - start[0]) / d, (aims[1] - start[1]) / d
    ox, oy = start[0] - body[0], start[1] - body[1]
    half = ox * ux + oy * uy
    reaches = -half - sqrt(half * half - (ox * ox + oy * oy - body[2] ** 2))    # how far from START's middle the middle line reaches BODY's outline
    width = lambda far: wide[0] + (wide[1] - wide[0]) * (far - start[2]) / (reaches - start[2])
    sides = []
    for side, r in zip((-1, 1), roots):
        at = lambda far: (start[0] + ux * far + uy * side * width(far) / 2, start[1] + uy * far - ux * side * width(far) / 2)
        first, (px, py) = at(start[2] * 0.7), at(reaches)                       # this side's line: from inside START to where the stalk reaches BODY
        length = hypot(px - first[0], py - first[1])
        sx, sy = (px - first[0]) / length, (py - first[1]) / length
        nx, ny = sy * side, -sx * side                                          # outwards from the stalk on this side
        qx, qy = first[0] + nx * r - body[0], first[1] + ny * r - body[1]
        half = qx * sx + qy * sy
        t = -half - sqrt(half * half - (qx * qx + qy * qy - (body[2] + r) ** 2))  # how far down this side the touching circle's middle lies
        middle = (body[0] + qx + sx * t, body[1] + qy + sy * t)
        sides.append((first, (first[0] + sx * t, first[1] + sy * t), middle, towards(body, middle), r))
    (a0, a1, am, a2, ar), (b0, b1, bm, b2, br) = sides
    return (f'<path d="M{spot(start)}L{spot(a0)}L{spot(a1)}{arc(ar, am, a1, a2)}L{spot(body)}L{spot(b2)}{arc(br, bm, b2, b1)}L{spot(b0)}Z" fill="{fill}"/>')


def smooth(points, fill: str) -> str:
    """A closed smooth line through POINTS (Catmull and Rom's, the centripetal kind: it makes no bulge where the points lie unevenly), as curves."""
    n = len(points)
    step = lambda p, q: max(hypot(q[0] - p[0], q[1] - p[1]), 1e-9) ** 0.5
    d = f"M{spot(points[0])}"
    for i in range(n):
        a, b, c, e = points[i - 1], points[i], points[(i + 1) % n], points[(i + 2) % n]
        d1, d2, d3 = step(a, b), step(b, c), step(c, e)
        first = [(d1 * d1 * c[k] - d2 * d2 * a[k] + (2 * d1 * d1 + 3 * d1 * d2 + d2 * d2) * b[k]) / (3 * d1 * (d1 + d2)) for k in (0, 1)]
        second = [(d3 * d3 * b[k] - d2 * d2 * e[k] + (2 * d3 * d3 + 3 * d3 * d2 + d2 * d2) * c[k]) / (3 * d3 * (d3 + d2)) for k in (0, 1)]
        d += f"C{spot(first)} {spot(second)} {spot(c)}"
    return f'<path d="{d}Z" fill="{fill}"/>'


def oval(glint, fill: str) -> str:
    x, y, rx, ry, turned = glint
    return f'<ellipse cx="{number(x)}" cy="{number(y)}" rx="{number(rx)}" ry="{number(ry)}" transform="rotate({number(turned)} {number(x)} {number(y)})" fill="{fill}"/>'


def cell_glint(fill: str) -> str:
    """The cell's glint: along under the rim from the left to the right, then round through CELL_GLINT."""
    first, last = CELL_GLINT_TOP
    under = [(CELL[0] + (CELL[2] - CELL_RIM) * cos(radians(a)), CELL[1] + (CELL[2] - CELL_RIM) * sin(radians(a)))
             for a in (first + (last - first) * n / 6 for n in range(7))]
    return smooth(under + CELL_GLINT, fill)


def draw(name: str) -> None:
    grey = lambda v: "#" + f"{round(v * 255):02x}" * 3
    white = "#fff"
    field = (f'<circle cx="{number(FIELD[0])}" cy="{number(FIELD[1])}" r="{number(FIELD[2])}" fill="none" stroke="{grey(FIELD_STRENGTH)}" '
             f'stroke-width="{number(FIELD_WIDE)}"/>')
    bodies = (disc(CELL, white) + disc(BUD, white) + disc(BALL, white) + disc(SPORE, white) + neck(CELL, BUD, BUD_NECK, white) + neck(CELL, BALL, BALL_NECK, white)
              + stalk(SPORE, CELL, STALK_AIMS, STALK_WIDE, STALK_ROOT, white))
    glints = cell_glint(grey(GLINT_STRENGTH)) + oval(BUD_GLINT, grey(GLINT_STRENGTH)) + oval(BALL_GLINT, grey(GLINT_STRENGTH))
    # One mask says how strong the colour is at each place: the field first, the bodies over it, the glints over the bodies. So no strength is ever laid on another.
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{field}\n{bodies}\n{glints}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("infector")
