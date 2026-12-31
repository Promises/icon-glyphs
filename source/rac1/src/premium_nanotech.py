"""python3 premium_nanotech.py: the first Ratchet & Clank's symbol of the Premium Nanotech (picture 60105_3), redrawn sharp: ../premium-nanotech.svg (beside this file).

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows a can of nanotech from the front
with a window in it, and a dark 1 in the window. One strength only, the full one; every weaker point lies on an edge.

  the can      an upright block, 19.9 wide and 29.9 high, square above, its two lower corners well rounded. A small groove in each side, 4.4 below the top, parts the lid from the body
  the window   13.5 wide, with rounded corners; the walls beside it are 3.2 thick, the floor 4.45, the lid and what is under it 6.6
  the 1        a stem 3 wide with no foot and one flag to the left, level, 1.5 thick; it bends into the stem: rounded outside and inside

The can's outline has the same numbers as in ultra_nanotech.py: measured one by one, the two pictures' outlines agree to about 0.2.

Fitted edge by edge; the numbers below are that fit's, slightly rounded. Drawn otherwise than measured, on purpose:
  the window   its sides are straight; the game's waver by up to 0.3 half way down
  the middle   can and window stand on one middle line (measured 0.05 apart)"""
from math import acos, hypot, tan
from pathlib import Path

HERE = Path(__file__).resolve().parent

MIDDLE = 16.0

# The can, as in ultra_nanotech.py.
HALF_WIDTH, TOP, BOTTOM = 9.95, 1.0, 30.9
FOOT_BEND = 3.0
GROOVE_Y, GROOVE_DEEP, GROOVE_HALF = 5.4, 0.7, 1.35
GROOVE_BENDS = (0.9, 0.35)                  # where the lid and the shoulders turn into the groove, and its bottom

WINDOW_HALF, WINDOW_TOP, WINDOW_BOTTOM = 6.75, 7.6, 26.45
WINDOW_BEND = 1.7

STEM_LEFT, STEM_RIGHT = 15.5, 18.5
ONE_TOP, ONE_BOTTOM = 10.75, 23.1
ONE_BEND, ONE_INNER_BEND = 1.6, 1.3         # the upper right corner, and where flag and stem meet underneath
FLAG_LEFT, FLAG_THICK = 12.45, 1.5

Corner = tuple[float, float, float]


def outline(corners: list[Corner]) -> str:
    """A closed path through (x, y, bend): straight sides, each corner rounded with its bend."""
    steps = []
    for i, (x, y, bend) in enumerate(corners):
        if not bend:
            steps.append(f"L{x:.2f} {y:.2f}")
            continue
        (px, py, _), (nx, ny, _) = corners[i - 1], corners[(i + 1) % len(corners)]
        before, after = hypot(px - x, py - y), hypot(nx - x, ny - y)
        ax, ay, bx, by = (px - x) / before, (py - y) / before, (nx - x) / after, (ny - y) / after
        back = bend / tan(acos(ax * bx + ay * by) / 2)
        steps.append(f"L{x + ax * back:.2f} {y + ay * back:.2f}A{bend:g} {bend:g} 0 0 {int(ay * bx - ax * by > 0)} {x + bx * back:.2f} {y + by * back:.2f}")
    return "M" + "".join(steps)[1:] + "Z"


def can() -> str:
    right = [(HALF_WIDTH, TOP, 0), (HALF_WIDTH, GROOVE_Y - GROOVE_HALF, GROOVE_BENDS[0]), (HALF_WIDTH - GROOVE_DEEP, GROOVE_Y, GROOVE_BENDS[1]),
             (HALF_WIDTH, GROOVE_Y + GROOVE_HALF, GROOVE_BENDS[0]), (HALF_WIDTH, BOTTOM, FOOT_BEND)]
    return outline([(MIDDLE + x, y, bend) for x, y, bend in right] + [(MIDDLE - x, y, bend) for x, y, bend in reversed(right)])


def window() -> str:
    left, right = MIDDLE - WINDOW_HALF, MIDDLE + WINDOW_HALF
    return outline([(x, y, WINDOW_BEND) for x, y in ((left, WINDOW_TOP), (right, WINDOW_TOP), (right, WINDOW_BOTTOM), (left, WINDOW_BOTTOM))])


def one() -> str:
    under = ONE_TOP + FLAG_THICK
    return outline([(FLAG_LEFT, ONE_TOP, 0), (STEM_RIGHT, ONE_TOP, ONE_BEND), (STEM_RIGHT, ONE_BOTTOM, 0), (STEM_LEFT, ONE_BOTTOM, 0), (STEM_LEFT, under, ONE_INNER_BEND), (FLAG_LEFT, under, 0)])


def draw(name: str) -> None:
    # White in the mask is full strength, black is cut out.
    parts = "\n".join(f'<path d="{path}" fill="{shade}"/>' for path, shade in ((can(), "#fff"), (window(), "#000"), (one(), "#fff")))
    (HERE.parent / f"{name}.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n'
                                      f'<defs><mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask></defs>\n'
                                      '<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("premium-nanotech")
