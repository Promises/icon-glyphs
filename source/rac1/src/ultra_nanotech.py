"""python3 ultra_nanotech.py: the first Ratchet & Clank's symbol of the Ultra Nanotech (picture 60105_4), redrawn sharp: ../ultra-nanotech.svg (beside this file).

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows the can of premium_nanotech.py with
thin walls and a tall window, in the window a dark burst with ten points, and a 2 cut out of the burst. One strength only, the full one.

  the can      19.9 wide and 29.9 high, square above, its two lower corners well rounded; a small groove in each side parts the lid from the body
  the window   17.3 wide; the walls are 1.3 thick, the floor 1.2, the lid 3.5
  the burst    ten points: one up, one down, one towards each corner of the window, and two to each side that run into the wall. Not turned in even steps: a round star of this height would be
               too wide for the window, so its side points are pulled in
  the 2        a heavy one with a level top, a square hook, a slanting stroke and a thin foot whose right end is raised

Drawn otherwise than measured, on purpose:
  the burst    mirrored left to right and top to bottom about the window's middle; the game's points and valleys lie up to 0.7 beside that,
               the two valleys beside the lowest point 1.35 nearer to it
  the band     under the 2 the game's points (y 23 to 25) have only three quarters of the full strength. It is a part of the burst, fully dark above and below it, and the
               first game's signs are of one strength: drawn full
  the can      the numbers are those of premium_nanotech.py; here the game's body is 0.2 narrower than its lid on either side
  the 2        moved by 0.15 into the burst's middle, so that as much of the burst is left on both sides of it (1.35 where it is thinnest)"""
from math import acos, hypot, tan
from pathlib import Path

HERE = Path(__file__).resolve().parent

MIDDLE = 16.0

# The can, as in premium_nanotech.py.
HALF_WIDTH, TOP, BOTTOM = 9.95, 1.0, 30.9
FOOT_BEND = 3.0
GROOVE_Y, GROOVE_DEEP, GROOVE_HALF = 5.4, 0.7, 1.35
GROOVE_BENDS = (0.9, 0.35)                  # where the lid and the shoulders turn into the groove, and its bottom

WINDOW_HALF, WINDOW_TOP, WINDOW_BOTTOM = 8.65, 4.5, 29.7
WINDOW_BEND = 2.4

# The burst stands in the window's middle and is mirrored both ways: a quarter of its outline, points and valleys in turn, as distances from its middle.
BURST = [(0, 11.5), (4.75, 8.05), (7.4, 9.7), (6.4, 6.1), (9.0, 3.35), (6.4, 0)]

# The 2, as a band whose edges are named by where they lie.
TWO_LEFT, TWO_RIGHT, TWO_TOP, TWO_BOTTOM = 10.95, 21.05, 11.45, 23.25
UPRIGHT = 2.95                              # how wide its hook, its right side and its foot's raised end are
LEVEL = 2.25                                # how thick it is on top
FOOT = 1.45                                 # and at its foot
HOOK_BOTTOM = 15.95
RISE_TOP = 19.6                             # the foot's raised end
OUTER_BEND, INNER_BEND, ELBOW_BEND = 3.4, 0.6, 2.0
SLANT_RIGHT = ((TWO_RIGHT, 16.25), (14.6, 20.05))       # the slanting stroke's lower edge
SLANT_LEFT = ((TWO_RIGHT - UPRIGHT, 15.85), (TWO_LEFT, 20.3))   # and its upper one
SLANT_ENDS = 13.9                           # where the lower edge meets the foot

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


def burst() -> str:
    y0 = (WINDOW_TOP + WINDOW_BOTTOM) / 2
    right = [(x, -y) for x, y in BURST] + [(x, y) for x, y in BURST[-2::-1]]
    return outline([(MIDDLE + x, y0 + y, 0) for x, y in right] + [(MIDDLE - x, y0 + y, 0) for x, y in right[-2:0:-1]])


def two() -> str:
    left, right, inner_left, inner_right = TWO_LEFT, TWO_RIGHT, TWO_LEFT + UPRIGHT, TWO_RIGHT - UPRIGHT
    under, foot = TWO_TOP + LEVEL, TWO_BOTTOM - FOOT
    return outline([(left, HOOK_BOTTOM, 0), (left, TWO_TOP, OUTER_BEND), (right, TWO_TOP, OUTER_BEND), (*SLANT_RIGHT[0], ELBOW_BEND), (*SLANT_RIGHT[1], 0), (SLANT_ENDS, foot, 0),
                    (inner_right, foot, 0), (inner_right, RISE_TOP, 0), (right, RISE_TOP, 0), (right, TWO_BOTTOM, 0), (left, TWO_BOTTOM, 0), (*SLANT_LEFT[1], ELBOW_BEND),
                    (*SLANT_LEFT[0], INNER_BEND), (inner_right, under, INNER_BEND), (inner_left, under, INNER_BEND), (inner_left, HOOK_BOTTOM, 0)])


def draw(name: str) -> None:
    # White in the mask is full strength, black is cut out.
    parts = "\n".join(f'<path d="{path}" fill="{shade}"/>' for path, shade in ((can(), "#fff"), (window(), "#000"), (burst(), "#fff"), (two(), "#000")))
    (HERE.parent / f"{name}.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n'
                                      f'<defs><mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask></defs>\n'
                                      '<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("ultra-nanotech")
