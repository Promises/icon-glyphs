"""python3 the_hacker.py: Up Your Arsenal's symbol of the Hacker, redrawn sharp: ../the-hacker.svg (beside this file).

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows a CUBE THAT
BREAKS IN TWO, seen from above one of its corners. One strength only, the full one: every weaker point of the game's is a half-covered one.

  the upper right half   still stands upright: the back of the top face ("top") and most of the right face ("right"), a crack in each
  the lower left half    has broken off and turned by TURN: the whole left face ("plate"), the left corner of the top face ("corner"), and the front of the right face
                         ("front"). Turned back by those 18 degrees its edges have the upper half's directions, each within about 2 degrees, and the two make one cube
  the cube's own edges   are drawn as gaps between its faces, 1 to 1.2 wide, not as cracks: they are straight and even
  the chips              six, where the cube came apart

So the directions of the cube's edges are given once, and each piece is what its lines enclose; only the breaks are free points.

Drawn otherwise than measured, on purpose:
  cut by the game        the game's picture ends dead straight at x 2 and at y 2. The cube's back corner and three chips are cut off there: they are made whole here (the corner
                         by its two edges, the chips' hidden sides guessed after the chips that are whole)
  the chips' corners     a chip is 2 to 4 points in the game's; where it lies and how big it is is measured, its corners are a reading
  the plate's foot       in the game's its right end hangs about 0.35 lower than its line; here the line goes straight on
  one faint point        at x 4, y 4 (0.14) is taken for the tip of the longest chip"""
from math import cos, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent
# The cube's edges on the picture, in degrees, clockwise from the right as on the screen (all measured on the upper right half, which still stands upright).
RIGHT_TOP, RIGHT_FOOT = -22.9, -28.0        # the right face's upper and lower edge, going back to the right
LEFT_TOP, LEFT_FOOT = 20.6, 23.6            # the left face's, coming forward to the right
UPRIGHT = 90.0
TURN = -18.2                                # the lower left half has turned by this much as it broke off; every edge on it with it


def edge(x, y, angle): return (x, y), (x + cos(radians(angle)), y + sin(radians(angle)))


# The upper right half: a point on each of the cube's edges.
BACK = edge(23.5, 3.80, LEFT_TOP)                       # the top face's back edge
BACK_LEFT = edge(14.7, 2.05, RIGHT_TOP)                 # ... and its other one, at the back corner
TOP_FRONT = edge(23.5, 8.32, RIGHT_TOP)                 # the top face's edge towards the right face ...
RIGHT_UPPER = edge(23.5, 9.66, RIGHT_TOP)               # ... and the right face's towards the top: between them the gap of the cube's edge
RIGHT_SIDE = edge(29.34, 14.0, UPRIGHT)
RIGHT_LOWER = edge(26.5, 23.42, RIGHT_FOOT)
# The lower left half, turned.
CORNER_BACK = edge(4.5, 13.40, RIGHT_TOP + TURN)        # the top face's left corner: its outer edge ...
CORNER_FRONT = edge(7.5, 15.09, LEFT_TOP + TURN)        # ... and its edge towards the left face
PLATE_TOP = edge(7.5, 16.36, LEFT_TOP + TURN)
PLATE_LEFT = edge(4.24, 22.5, UPRIGHT + TURN)
PLATE_RIGHT = edge(16.90, 23.5, UPRIGHT + TURN)
PLATE_FOOT = edge(12.5, 29.06, LEFT_FOOT + TURN)
FRONT_LEFT = edge(18.25, 24.5, UPRIGHT + TURN)          # the right face's front edge, across the gap from the plate
FRONT_FOOT = edge(22.2, 27.5, RIGHT_FOOT + TURN)


def cross(one, two):
    """Where two lines meet."""
    ((ax, ay), (bx, by)), ((cx, cy), (dx, dy)) = one, two
    t = ((cx - ax) * (dy - cy) - (cy - ay) * (dx - cx)) / ((bx - ax) * (dy - cy) - (by - ay) * (dx - cx))
    return ax + (bx - ax) * t, ay + (by - ay) * t


def at(line, x):
    """The point of a line at this x."""
    return cross(line, ((x, 0), (x, 1)))


# The big pieces, clockwise. cross(): a corner of the cube; at(): where a break begins on one of its edges; a pair of numbers: a corner of the break itself.
PIECES = {
    "top": [at(BACK_LEFT, 14.65), cross(BACK_LEFT, BACK), cross(BACK, TOP_FRONT), at(TOP_FRONT, 18.95),
            (16.95, 10.8), (16.0, 7.6), (19.15, 5.3), (18.6, 2.6), (17.4, 5.6), (14.65, 3.75)],
    "right": [at(RIGHT_UPPER, 18.85), cross(RIGHT_UPPER, RIGHT_SIDE), cross(RIGHT_SIDE, RIGHT_LOWER), at(RIGHT_LOWER, 24.6), (24.05, 18.15), (25.05, 17.7), (27.1, 14.0), (26.2, 13.65),
              (24.7, 16.65), (21.3, 16.5), (18.95, 12.5)],
    "corner": [cross(CORNER_FRONT, CORNER_BACK), at(CORNER_BACK, 7.2), (10.9, 11.95), at(CORNER_FRONT, 12.15)],
    "plate": [cross(PLATE_LEFT, PLATE_TOP), at(PLATE_TOP, 13.65), at(PLATE_RIGHT, 15.3), cross(PLATE_RIGHT, PLATE_FOOT), cross(PLATE_FOOT, PLATE_LEFT)],
    "front": [at(FRONT_LEFT, 16.15), (19.15, 20.75), (21.35, 20.4), at(FRONT_FOOT, 23.75), cross(FRONT_FOOT, FRONT_LEFT)],
}
# The chips, four or five corners each; the ones the game's picture cuts off are marked.
CHIPS = [
    [(2.2, 6.5), (4.35, 4.5), (8.0, 8.7), (6.3, 9.55)],
    [(1.4, 7.75), (3.05, 8.4), (3.4, 10.0), (1.6, 10.0)],                              # cut at the left
    [(10.9, 1.1), (12.95, 1.8), (13.05, 4.3), (11.0, 3.75)],                         # cut at the top
    [(9.8, 7.85), (11.4, 8.5), (11.7, 10.0), (9.8, 10.2)],
    [(15.9, 11.8), (17.5, 12.45), (17.85, 13.95), (15.9, 14.15)],
    [(2.4, 21.85), (4.1, 24.2), (3.9, 25.8), (2.3, 26.6), (0.95, 24.1)],               # cut at the left
]


def shape(points) -> str: return f'<path d="M{"L".join(f"{x:.2f} {y:.2f}" for x, y in points)}Z" fill="#fff"/>'               # white in the mask: full strength


def draw(name: str) -> None:
    parts = "\n".join(shape(p) for p in [*PIECES.values(), *CHIPS])
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("the-hacker")
