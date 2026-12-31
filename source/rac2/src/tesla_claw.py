"""python3 tesla_claw.py: Going Commando's symbol of the Tesla Claw, redrawn sharp: ../tesla-claw.svg.

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows ONE BOLT OF LIGHTNING,
from a broad head at the upper left to a fine point at the lower right, in three pieces, each set off to the upper right of the one before. One strength only, the full one:

  two blades   the broad head's and the middle one. Each narrows downwards; the lower left edges of the two are parallel (45 degrees), and so are their upper right ones (61.5)
  the tail     a wedge that runs out to the point; its two edges are a little steeper than the blades' (48 and 67.5)
  the steps    five short edges, all in ONE direction (37 degrees, rising to the right): the head's blunt end, and both sides of the two places where a piece ends and the next begins

Irregular in the game's, and kept: the pieces are not one piece shrunk and moved. Their lower left edges get shorter (13.4, 10.6, 9.6), their upper right ones longer (7.8, 10.6, 15.5).
The picture's box cuts nothing: the bolt's outermost corners lie at x 2.4, y 2.2 and x 30.1, y 29.2, as sharp as the others.

Drawn otherwise than measured, on purpose:
  one strength   the game's picture has a rim of full strength, about one point wide, all round an inside of 0.93 (238 of 255). It is taken for the picture's sharpening and not for
                 a part of the sign: the Bomb Glove, the Visibomb Gun and the Decoy Glove have the same ring round their parts, however thin. Drawn with the rim and drawn flat,
                 the flat one was chosen
  the parallels  no corner is moved by more than a third of a point: with all eleven corners free, the three lower left edges stand at 43.8, 45.8 and 47.8 degrees, the blades' upper
                 right ones at 59.3 and 62.3, and the four short edges at the steps at 43 to 45 where the head's stands at 37 (they are short: 2.5 to 3.2). What is so nearly
                 parallel is parallel here"""
from math import cos, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent

HEAD_LEFT = (2.39, 8.49)                    # the head's left corner, where both walks along the edge begin
STEP = -37.0                                # the direction of the five short edges, in degrees (0 to the right, 90 down)
BLADE_LOW, BLADE_HIGH = 45.0, 61.5          # the direction of the blades' lower left and upper right edges
TAIL_LOW, TAIL_HIGH = 48.0, 67.5            # and of the tail's; its point is where these two meet

# The edges' lengths, from the head's left corner to where the tail begins.
LOW_SIDE = [(BLADE_LOW, 13.36), (STEP, 3.02), (BLADE_LOW, 10.56), (STEP, 2.45)]
HIGH_SIDE = [(STEP, 10.46), (BLADE_HIGH, 7.84), (STEP, 3.23), (BLADE_HIGH, 10.59), (STEP, 2.54)]


def walk(start, steps):
    """The corners reached from START by going so far in each direction."""
    corners = [start]
    for direction, length in steps:
        x, y = corners[-1]
        corners.append((x + length * cos(radians(direction)), y + length * sin(radians(direction))))
    return corners


def meet(a, along_a, b, along_b):
    """Where the line through A and the line through B meet."""
    k = ((b[0] - a[0]) * along_b[1] - (b[1] - a[1]) * along_b[0]) / (along_a[0] * along_b[1] - along_a[1] * along_b[0])
    return a[0] + k * along_a[0], a[1] + k * along_a[1]


def bolt():
    """The bolt's corners, clockwise from the head's left one."""
    way = lambda direction: (cos(radians(direction)), sin(radians(direction)))
    high, low = walk(HEAD_LEFT, HIGH_SIDE), walk(HEAD_LEFT, LOW_SIDE)
    return high + [meet(high[-1], way(TAIL_HIGH), low[-1], way(TAIL_LOW))] + low[:0:-1]


def draw(name: str) -> None:
    outline = "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in bolt()) + "Z"
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n<path d="{outline}" fill="#ffffff"/>\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("tesla-claw")
