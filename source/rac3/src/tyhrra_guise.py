"""python3 tyhrra_guise.py: Up Your Arsenal's symbol of the Tyhrra-Guise, redrawn sharp: ../tyhrra-guise.svg.

Measured on the game's own 32 by 32 picture, point by point; the units are that picture's, a point's middle at x + 0.5. What it shows: a big round eye
on a stalk, the mark of the Tyhrranoids that the disguise turns its wearer into. What is inside the ring is the same figure as in the first-person mode's symbol
(which reads as a camera's lens) and is built the same way. Its parts:

  the ring     full strength, a true circle, 1.95 wide; empty inside
  the iris     a disc in the middle strength; its middle lies 0.3 to the left of the ring's and 0.3 above it, much as in the first-person mode's
  the sheen    where the iris is fainter: a piece to the left and one to the right of the pupil, whose edges run out from its middle, 19 degrees up and down from the level
  the pupil    a full-strength disc about the iris' own middle
  the glint    an EMPTY disc, as large as the pupil, up and to the left of it at 45 degrees; it takes its piece out of pupil and iris alike
  the stalk    full strength: a neck that comes out of the ring in a small bend, is narrowest right under it, and flares out into a wide foot with a round underside

Three strengths of the one colour: 1, 0.596 (the iris: 152 of 255), 0.306 (the sheen: 78 of 255).

Drawn otherwise than measured, on purpose:
  the axis     ring and stalk stand on one upright line (measured: 0.2 apart), and the stalk's two sides are mirror images (measured: they are, within 0.1)
  the foot     its underside is a little flatter than measured, so that it is whole inside the picture, whose lower edge had cut it by about 0.5; its two corners are rounded"""
from math import cos, hypot, radians, sin, tan
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
FULL, IRIS_STRENGTH, SHEEN_STRENGTH, EMPTY = 1.0, 0.596, 0.306, 0.0

AXIS = 16.27                                            # the upright line that ring and stalk stand on
RING_Y, RING, HOLLOW = 11.35, 10.73, 8.78               # the ring's middle, its outer and its inner radius
IRIS_OFF = 0.3                                          # how far the iris' middle lies to the left of the ring's, and as far above it
IRIS, PUPIL = 5.45, 3.19                                # radii about the iris' middle
GLINT_OFF = 2.96                                        # how far the glint's middle lies to the left of the pupil's, and as far above it; its radius is the pupil's
SHEEN_OPEN = 19.0                                       # how far the sheen's edges stand from the level, in degrees, as seen from the iris' middle

# The stalk's right side, from the ring down to the corner, then the foot's underside to its lowest point; the left side is its mirror image.
# A bend's knot: x (from the axis), y, and the way the outline heads there (degrees, clockwise from the right).
Knot = tuple[float, float, float]
LEAVES_RING = 20.0                                      # where the neck's bend leaves the ring: degrees from the ring's lowest point
NARROWEST: Knot = (2.88, 22.6, 90)
FLARE = 2.4, 4.8                                        # the one bend from there to the foot's corner: how far its two handles reach
CORNER, CORNER_ROUND = (9.55, 29.5), 0.25               # the foot's corner before it is rounded, and the rounding's radius
CORNER_ABOVE, CORNER_BELOW = 18.0, 140.0                # how the outline heads into the corner and out of it
LOWEST: Knot = (0, 32.0, 180)


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".") if abs(v) >= 0.0005 else "0"


def spot(x: float, y: float) -> str: return f"{n(x)} {n(y)}"


def grey(strength: float) -> str: return "#" + f"{round(strength * 255):02x}" * 3


def disc(x: float, y: float, radius: float, strength: float) -> str: return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(radius)}" fill="{grey(strength)}"/>'


def bend(start: Knot, end: Knot, reach: tuple[float, float] | None = None) -> list[tuple[float, float]]:
    """A curve from START to END in the heading that each has: its two handles and its end. REACH: how long the handles are; left out, they are such that
    between two knots of a circle it is that circle's arc."""
    (ax, ay, a), (bx, by, b) = start, end
    if reach is None: reach = (2 / 3 * hypot(bx - ax, by - ay) / (1 + cos(radians((b - a + 180) % 360 - 180) / 2)),) * 2
    return [(ax + reach[0] * cos(radians(a)), ay + reach[0] * sin(radians(a))), (bx - reach[1] * cos(radians(b)), by - reach[1] * sin(radians(b))), (bx, by)]


def stalk() -> str:
    """The stalk, from the ring down its right side, round the foot and up its left side; the ring is painted over its top."""
    turn = radians(LEAVES_RING)
    start = (RING * sin(turn), RING_Y + RING * cos(turn), 180 - LEAVES_RING)
    back = CORNER_ROUND * tan(radians((CORNER_BELOW - CORNER_ABOVE) / 2))              # how far before and after the corner its rounding begins and ends
    into, out = ((CORNER[0] + along * cos(radians(heading)), CORNER[1] + along * sin(radians(heading)), heading)
                 for heading, along in ((CORNER_ABOVE, -back), (CORNER_BELOW, back)))
    right = [start[:2], *bend(start, NARROWEST), *bend(NARROWEST, into, FLARE), *bend(into, out), *bend(out, LOWEST)]
    points = right + [(-x, y) for x, y in reversed(right)][1:]                         # the left side: the mirror image, gone along the other way
    curves = "".join("C" + " ".join(spot(*q) for q in points[i:i + 3]) for i in range(1, len(points), 3))
    return f'<path transform="translate({n(AXIS)})" d="M{spot(*points[0])}{curves}Z" fill="{grey(FULL)}"/>'


def sheen(x: float, y: float) -> str:
    """The iris' two fainter pieces, as one shape through its middle; the pupil is painted over their inner ends."""
    wide, high = IRIS * cos(radians(SHEEN_OPEN)), IRIS * sin(radians(SHEEN_OPEN))
    piece = lambda side: f"M{spot(x, y)}L{spot(x + side * wide, y - high)}A{n(IRIS)} {n(IRIS)} 0 0 {int(side > 0)} {spot(x + side * wide, y + high)}Z"
    return f'<path d="{piece(-1)}{piece(1)}" fill="{grey(SHEEN_STRENGTH)}"/>'


def draw(name: str) -> None:
    x, y = AXIS - IRIS_OFF, RING_Y - IRIS_OFF
    parts = [stalk(), disc(AXIS, RING_Y, RING, FULL), disc(AXIS, RING_Y, HOLLOW, EMPTY),
             disc(x, y, IRIS, IRIS_STRENGTH), sheen(x, y), disc(x, y, PUPIL, FULL), disc(x - GLINT_OFF, y - GLINT_OFF, PUPIL, EMPTY)]
    # One mask says how strong the colour is at each place, each part painted over the one before it, so no strength is ever laid on another.
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n' + "\n".join(parts) + "\n</mask>"
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("tyhrra-guise")
