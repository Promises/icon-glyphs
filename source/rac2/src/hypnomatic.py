"""python3 hypnomatic.py: Going Commando's symbol of the Hypnomatic (a gadget), redrawn sharp: ../hypnomatic.svg.

Measured on the game's own 32 by 32 picture, point by point; the units are that picture's, a point's middle at x + 0.5. What it shows: a sender seen
from the side, pointing to the right, everything on one level line (the AXIS) and the same above and below it:

  the dish   a tall solid crescent. Its back is a piece of an upright oval, its hollow side a piece of a large circle; its tips are the corners where the two meet
  the shaft  begins in the dish's hollow, parted from the dish by a dark gap (1.2), and gets thinner piece by piece: a thick block (4.1 high), a short piece (2.8),
             a rod (2.0) that ends in the ball
  the plates two thin upright plates with round ends, a tall and a low one, seen edge on. The shaft does not touch them: a narrow dark gap lies on either side of each
  the ball   round and solid

One strength, full: every wholly covered point is 255 of 255; all weaker ones lie on an edge or beside a gap.
Not squeezed: fitted as an oval, the ball comes out 3.51 across and 3.50 down. Nothing is cut: ball and dish just touch the box's sides.

Drawn otherwise than measured, on purpose:
  the plates  the tall one stands 0.2 lower in the game and the low one 0.2 higher, and the tall one's lower half is 0.3 thicker; here both stand on the axis and have
              one width (measured 1.70 and 1.76 to 1.80)
  the gaps    beside the plates measured 0.50 to 0.55, here all four are GAP, so that they stay dark at a small size; the shaft's pieces are that much shorter
  the rod     the game's has a faint nick below, just before the ball (0.1 and 0.2 deep); here it is straight"""
from math import sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
AXIS = 16.0                                             # the level line that the sign is mirrored about

BACK = (11.11, 9.16, 13.73)                             # the dish's back, an upright oval: x of its middle (on the axis), half its width, half its height
HOLLOW = (8.39, 39.25)                                  # its hollow side, a circle: where it crosses the axis, its radius (its middle lies to the right)

PLATE = 1.7                                             # how thick a plate is; its ends are half circles
PLATES = [(12.78, 6.6), (17.0, 4.2)]                    # each plate: its left side, half its height
GAP = 0.65                                              # the dark between a plate and the shaft on either side
SHAFT_FROM = 9.62                                       # where the shaft begins, in the dish's hollow
SHAFT = [2.05, 1.4, 1.0]                                # half the height of its three pieces: before, between and behind the plates
BALL = (26.51, 3.5)                                     # x of its middle (on the axis), its radius


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".") if abs(v) >= 0.0005 else "0"


def tip() -> tuple[float, float]:
    """The dish's upper tip: x, and how far above the axis. There the back's oval meets the hollow's circle."""
    middle, wide, high = BACK
    start, radius = HOLLOW
    back = lambda up: middle - wide * sqrt(1 - (up / high) ** 2)
    hollow = lambda up: start + radius - sqrt(radius * radius - up * up)
    low, top = 0.0, high                                # at the axis the back lies left of the hollow, at the oval's top right of it
    for _ in range(50):
        up = (low + top) / 2
        if back(up) < hollow(up): low = up
        else: top = up
    return hollow(low), low


def dish() -> str:
    x, up = tip()
    _, wide, high = BACK
    radius = HOLLOW[1]
    return (f'<path d="M{n(x)} {n(AXIS - up)}A{n(wide)} {n(high)} 0 0 0 {n(x)} {n(AXIS + up)}'
            f'A{n(radius)} {n(radius)} 0 0 1 {n(x)} {n(AXIS - up)}Z"/>')


def box(left: float, right: float, half: float, corner: float = 0) -> str:
    """An upright box on the axis, HALF as high to either side of it."""
    return (f'<rect x="{n(left)}" y="{n(AXIS - half)}" width="{n(right - left)}" height="{n(2 * half)}"' + (f' rx="{n(corner)}"' if corner else "") + "/>")


def draw(name: str) -> None:
    starts = [SHAFT_FROM] + [left + PLATE + GAP for left, _ in PLATES]
    ends = [left - GAP for left, _ in PLATES] + [BALL[0]]
    parts = "\n".join([dish()] + [box(*piece) for piece in zip(starts, ends, SHAFT)] + [box(left, left + PLATE, half, PLATE / 2) for left, half in PLATES]
                      + [f'<circle cx="{n(BALL[0])}" cy="{n(AXIS)}" r="{n(BALL[1])}"/>'])
    # One mask says how strong the colour is at each place, as in the other glyphs: here full or nothing.
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n<g fill="#fff">\n{parts}\n</g>\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("hypnomatic")
