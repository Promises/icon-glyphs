"""python3 qwack_o_ray.py: Up Your Arsenal's symbol of the Qwack-O-Ray, redrawn sharp: ../qwack-o-ray.svg.

Measured on the game's own 32 by 32 picture point by point (these are its units, 0 to 32; a point's middle is at x + 0.5). What it shows: a RUBBER DUCK from the
side, looking left. One strength only, 1: every weaker point lies on an edge. Its parts, each a named number below:

  the head    a true circle; it runs in a scoop into the bill in front, and meets the back at its widest place, in a sharp corner, the nape
  the bill    blunt and round in front, reaching the picture's left edge; its underside meets the breast in a sharp crease
  the mouth   an empty hole inside the bill, closed in front (the points at the bill's tip are full): it starts pointed, arches up, falls steeply and runs out
              pointed into the cheek. It is what tells the bill's upper half from its lower one
  the eye     an empty circle
  the body    one flowing line: a back that sinks to a hollow, a short round tail turned up, the right side at the picture's edge, a broad belly, a full breast

Drawn otherwise than measured, on purpose:
  the eye     the game's is a little squarer than a circle (its four corner points are a third empty, a circle's are a fifth); here a true circle of the same area
  the head    the game's is flat over three points at the top; here the circle goes on, up to 0.2 of a point above them
  the mouth   in the game's the lower half's edge hangs over a little at x 4, and the hole's upper corner there is nearly square: steps of its few points; here two
              flowing edges"""
from math import cos, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent

HEAD = (10.48, 9.43, 7.61)                              # the head's circle: x, y of its middle, its radius
EYE = (8.0, 8.0, 1.9)                                   # the eye's, the same way
BROW, NAPE = 190.0, 0.0                                 # where the head's circle takes over from the bill and where it meets the back: degrees about
                                                        # its middle, clockwise from the right

# A line is a run of knots, clockwise; between two of them it is one curve. A knot: x, y, the line's heading there (degrees, clockwise from the right), and how far
# the line keeps to that heading before the knot and after it: more makes that side of the knot straighter and fuller.
OUTLINE = {
    "hollow": (26.2, 10.87, 0.0, 1.5, 1.3),             # the back's lowest place, before the tail
    "tail": (28.95, 9.98, 0.0, 1.35, 3.0),              # the tail's top
    "side": (32.0, 16.3, 90.0, 3.6, 7.0),               # where the body reaches the picture's right edge
    "belly": (16.6, 29.05, 180.0, 10.1, 7.6),           # the lowest place
    "breast": (1.82, 20.16, 270.0, 7.24, 2.0),          # its foremost place
    "crease": (4.26, 14.33, 318.0, 2.41, 1.37),         # a corner: here the breast's line ends; the bill's leaves it with CREASE_OUT
    "tip": (0.0, 10.4, 270.0, 3.0, 2.1),                # the bill's front, on the picture's left edge
}
NAPE_OUT = (3.0, 6.5)                                   # the back leaves the nape with this heading, and keeps to it this far
CREASE_OUT = 192.0                                      # the heading with which the bill's underside leaves the crease
BROW_PULL = 1.4                                         # how wide the scoop between bill and head is

MOUTH = {
    "front": (0.9, 10.7, 185.0, 4.8, 0.85),             # a corner: its pointed end in the bill's front
    "crest": (3.05, 9.8, 0.0, 1.05, 1.6),               # its highest place
    "corner": (7.05, 13.2, 28.0, 3.0, 5.2),             # a corner: its pointed end in the cheek
}
FRONT_OUT, CORNER_OUT = 318.0, 180.0                    # the headings with which its upper edge leaves the front, and its lower edge the corner


def number(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def spot(p) -> str: return f"{number(p[0])} {number(p[1])}"


def ahead(p, heading: float, far: float): return p[0] + cos(radians(heading)) * far, p[1] + sin(radians(heading)) * far


def curve(a, heading_a, pull_a, b, heading_b, pull_b):
    """The four points of one curve from A to B."""
    return a, ahead(a, heading_a, pull_a), ahead(b, heading_b, -pull_b), b


def ring(knots, out):
    """The closed line through KNOTS, as curves. OUT: the headings with which it leaves those knots that are corners."""
    names = list(knots)
    curves = []
    for one, two in zip(names, names[1:] + names[:1]):
        a, b = knots[one], knots[two]
        curves.append(curve(a[:2], out.get(one, a[2]), a[4], b[:2], b[2], b[3]))
    return curves


def outline():
    """The duck's outline from the nape round to the brow; the head's circle, which closes it, is not in it."""
    brow, nape = ahead(HEAD, BROW, HEAD[2]), ahead(HEAD, NAPE, HEAD[2])
    knots = {"nape": (*nape, NAPE_OUT[0], 0, NAPE_OUT[1]), **OUTLINE, "brow": (*brow, BROW + 90, BROW_PULL, 0)}
    return ring(knots, {"crease": CREASE_OUT})[:-1]


def mouth(): return ring(MOUTH, {"front": FRONT_OUT, "corner": CORNER_OUT})


def bends(curves) -> str: return "".join(f"C{spot(b)} {spot(c)} {spot(d)}" for _, b, c, d in curves)


def draw(name: str) -> None:
    body = outline()
    r = number(HEAD[2])
    head = f"A{r} {r} 0 {1 if (NAPE - BROW) % 360 > 180 else 0} 1 {spot(body[0][0])}"
    hole = mouth()
    # One mask says how strong the colour is at each place: the duck, and the two holes in it.
    parts = [f'<path d="M{spot(body[0][0])}{bends(body)}{head}Z" fill="#fff"/>',
             f'<circle cx="{number(EYE[0])}" cy="{number(EYE[1])}" r="{number(EYE[2])}" fill="#000"/>',
             f'<path d="M{spot(hole[0][0])}{bends(hole)}Z" fill="#000"/>']
    mask = '<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n' + "\n".join(parts) + "\n</mask>"
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("qwack-o-ray")
