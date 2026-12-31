"""python3 codebot.py: the first Ratchet & Clank's symbol of the Codebot (picture 60104_2), redrawn sharp: ../codebot.svg, and codebot-as-the-game.svg (beside this file).

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows a small robot from the front, made
of plain blocks. One strength only, the full one; every edge of a block lies exactly on a whole point, and only the eyes have weaker points, on their rims.

  the blocks  three on top, standing free, 1 above the head: the outer two 4 high, the middle one wider and only 3 high
  the head    28 wide, 8 high, with two eyes cut right through it
  the body    20 wide, 16 high, 1 under the head

Head, body and the row of the three blocks as a whole (7 to 25) are mirrored about x = 16. Only what would have needed half a point is not: the outer blocks are 4 and 3 wide, the middle
block and both eyes stand 0.5 too far right. Drawn mirrored and then rounded up to whole points, each of them comes out exactly so. codebot.svg therefore has them where they were meant:
outer blocks 3.5 wide, middle block and eyes about x = 16; the gaps between the blocks (3) and the row's ends are the game's. codebot-as-the-game.svg keeps the game's whole points.

The eyes are true circles (as wide as high to 0.05); their middle, 0.5 under the head's, is kept in both versions."""
from pathlib import Path

HERE = Path(__file__).resolve().parent

MIDDLE = 16

HEAD = (28, 6, 14)                          # how wide, its top, its bottom
BODY = (20, 15, 31)

# The three blocks on top.
ROW = 18                                    # from the left one's outer edge to the right one's
MIDDLE_BLOCK = 5                            # how wide the middle one is
GAP = 3                                     # between two of them
OUTER_TOP, MIDDLE_TOP, BLOCKS_BOTTOM = 1, 2, 5

EYE = 2.45                                  # the radius
EYE_ASIDE = 5                               # from the middle line to an eye's middle
EYE_Y = 10.5

ROUNDED_UP = 0.5                            # what the game's whole points add to an edge or a middle that would lie between two


def block(left: float, top: float, right: float, bottom: float) -> str:
    return f"M{left:g} {top:g}H{right:g}V{bottom:g}H{left:g}Z"


def eye(x: float) -> str:
    """A whole circle, run against the blocks' way, so that it is a hole."""
    return f"M{x - EYE:g} {EYE_Y:g}a{EYE:g} {EYE:g} 0 1 0 {2 * EYE:g} 0a{EYE:g} {EYE:g} 0 1 0 {-2 * EYE:g} 0Z"


def robot(shift: float) -> str:
    left, right, half = MIDDLE - ROW / 2, MIDDLE + ROW / 2, MIDDLE_BLOCK / 2
    blocks = [(left, OUTER_TOP, MIDDLE - half - GAP + shift, BLOCKS_BOTTOM),
              (MIDDLE - half + shift, MIDDLE_TOP, MIDDLE + half + shift, BLOCKS_BOTTOM),
              (MIDDLE + half + GAP + shift, OUTER_TOP, right, BLOCKS_BOTTOM)]
    blocks += [(MIDDLE - wide / 2, top, MIDDLE + wide / 2, bottom) for wide, top, bottom in (HEAD, BODY)]
    return "".join(block(*b) for b in blocks) + "".join(eye(MIDDLE + side * EYE_ASIDE + shift) for side in (-1, 1))


def draw(name: str, shift: float = 0) -> None:
    # White in the mask is full strength.
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n<path d="{robot(shift)}" fill="#fff"/>\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("codebot")
    draw("codebot-as-the-game", ROUNDED_UP)
