"""python3 electrolyzer.py: Going Commando's symbol of the Electrolyzer redrawn sharp: ../electrolyzer.svg.
The gadget closes the circuits of electric locks.

Measured on the game's own 32 by 32 picture point by point; the units are that picture's, a point's middle at x + 0.5. What it shows: a piece of a
CIRCUIT BOARD in a round window. Everything has ONE strength, full, and lies on level and upright directions only: there is no slanting line. The map:

  the ring      a true circle (half its width 14.07, half its height 14.12: not squeezed), the window's edge
  first line    from the ring at the left, level, up at a square corner, to a round dot
  second line   from the ring at the left, level, down, level, up into a longish pad (upright, as wide as a dot is), on up out of the pad, and level to a round dot
  third line    a short one from the ring below, up to a round dot
  fourth line   from the ring at the lower right straight up; it ends square, without a dot, a little below the second line's dot
  two chips     solid pieces with one square corner that run out under the ring: a big one at the upper right, a small one at the upper left

How it was measured: these parts, box-sampled to 32 by 32, fitted to all points at once. The lines came out 1.3 to 2.0 wide (level ones 1.8 to 2.0, upright ones 1.3 to
1.8), the ring 1.8 to 2.1, the dots' radii 2.0, 2.2 and 1.8, the pad's half width 1.85. The corners are sharp: their points are as full as a square corner makes them.

Drawn otherwise than measured, on purpose:
  one width     every line and the ring are LINE wide, every dot has the radius DOT, and the pad is as wide as a dot
  the ring      its middle measures (16.2, 16.0), its radius 14.1; here the picture's middle and 14 (which is 0.006 of the mean difference, 0.044)
  the last run  of the second line measures at row 13.2 and its dot at 12.8; here the line runs into the dot's middle
  the third dot measures at row 24.2, where a dot of the common size all but touches the ring and its neck is a blur; here it stands a little higher, so
                that there is an open gap beside it and a neck that can be seen
  left out      two faint points (a quarter) between the second line's dot and the ring: too weak for a line, a blur between two edges that stand close

The pad has round ends and straight sides, as a board's long solder pads have; the points would allow a plain oval as well."""
from math import sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32

MIDDLE, RADIUS = (16.0, 16.0), 14.0                         # the ring: its middle, its outside
LINE = 1.8                                                  # how wide every line is, the ring too
DOT = 1.9                                                   # every dot's radius, and half the pad's width
EDGE = RADIUS - LINE / 2                                    # the ring's middle line: whatever comes out of the ring begins there

FIRST_ROW, FIRST_DOT = 15.4, (12.9, 9.5)
SECOND_ROW, SECOND_DOWN, SECOND_LOW, SECOND_UP, SECOND_DOT = 20.15, 15.2, 24.6, 19.95, (24.2, 13.0)
PAD_ROW, PAD_HALF = 18.5, 2.8                               # the pad on the second line's last upright: its middle's row, half its height
THIRD_DOT = (10.95, 24.0)
FOURTH_COLUMN, FOURTH_TOP = 25.55, 16.8
CHIP_RIGHT, CHIP_LEFT = (17.1, 8.6), (8.6, 10.4)            # each chip's one corner


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def on_ring(x: float | None = None, y: float | None = None, side: int = 1) -> tuple[float, float]:
    """Where the column X or the row Y meets the ring's middle line; SIDE says at which end: 1 below or right, -1 above or left."""
    if y is None: return x, MIDDLE[1] + side * sqrt(EDGE ** 2 - (x - MIDDLE[0]) ** 2)
    return MIDDLE[0] + side * sqrt(EDGE ** 2 - (y - MIDDLE[1]) ** 2), y


def line(*nodes: tuple[float, float]) -> str:
    return f'<polyline points="{" ".join(f"{n(x)},{n(y)}" for x, y in nodes)}" fill="none" stroke="#fff" stroke-width="{n(LINE)}" stroke-linejoin="miter"/>'


def dot(at: tuple[float, float]) -> str: return f'<circle cx="{n(at[0])}" cy="{n(at[1])}" r="{n(DOT)}" fill="#fff"/>'


def pad() -> str:
    return f'<rect x="{n(SECOND_UP - DOT)}" y="{n(PAD_ROW - PAD_HALF)}" width="{n(2 * DOT)}" height="{n(2 * PAD_HALF)}" rx="{n(DOT)}" fill="#fff"/>'


def chip(corner: tuple[float, float], side: int) -> str:
    """A solid piece above CORNER and to its SIDE (1 right, -1 left), out to the ring."""
    above, beside = on_ring(x=corner[0], side=-1), on_ring(y=corner[1], side=side)
    return (f'<path d="M{n(corner[0])},{n(corner[1])}L{n(above[0])},{n(above[1])}A{n(EDGE)},{n(EDGE)} 0 0 {int(side > 0)} {n(beside[0])},{n(beside[1])}Z" fill="#fff"/>')


def draw(name: str) -> None:
    parts = (
        f'<circle cx="{n(MIDDLE[0])}" cy="{n(MIDDLE[1])}" r="{n(EDGE)}" fill="none" stroke="#fff" stroke-width="{n(LINE)}"/>',
        chip(CHIP_RIGHT, 1), chip(CHIP_LEFT, -1),
        line(on_ring(y=FIRST_ROW, side=-1), (FIRST_DOT[0], FIRST_ROW), FIRST_DOT), dot(FIRST_DOT),
        line(on_ring(y=SECOND_ROW, side=-1), (SECOND_DOWN, SECOND_ROW), (SECOND_DOWN, SECOND_LOW), (SECOND_UP, SECOND_LOW), (SECOND_UP, SECOND_DOT[1]), SECOND_DOT),
        pad(), dot(SECOND_DOT),
        line(on_ring(x=THIRD_DOT[0]), THIRD_DOT), dot(THIRD_DOT),
        line(on_ring(x=FOURTH_COLUMN), (FOURTH_COLUMN, FOURTH_TOP)))
    # One mask says where there is colour, so that nothing is laid on another.
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n' + "\n".join(parts) + "\n</mask>"
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("electrolyzer")
