"""python3 hoverboard.py: the first Ratchet & Clank's symbol of the Hoverboard (item 30), redrawn sharp: ../hoverboard.svg.

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). One strength only, the full one; every weaker
point lies on an edge. The whole is mirrored about the picture's falling diagonal, from the upper left corner to the lower right one: that line is the thing's length. Read as the hoverboard
from above, flying to the upper left:

  the pads     two true discs of the same size on the diagonal, as far from the picture's middle as each other: the hover units at the board's two ends
  the board    a straight bar on the diagonal between them, its ends cut square, a gap of 2 before each pad
  the wings    a piece on each side of the board, one the other's mirror image. Its inner side runs along the board at 1.75, its rear side level (upright on the other one) past the rear pad; it ends in a
               block that stands square to the board

That they are pads, board and wings is a reading; the shapes and their places are measured.

Drawn otherwise than measured, on purpose:
  the board    lies midway between the pads. In the game it is 0.25 nearer to the rear one: gaps of 2.3 and 1.8 instead of 2.0 and 2.0
  one width    for the board and the wings' blocks, 4.6; the game's are 4.5 and 4.7
  the wings    end 0.25 inside the picture, the game's at about 0.1
  the mirror   exact. The game's two wings differ by less than a point's edge; the numbers are of their mean"""
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Places along and across the diagonal are given as x + y ("along", 0 at the upper left corner, 32 in the picture's middle) and x - y ("across", 0 on the diagonal).
MIDDLE = 32.0
PAD, RADIUS = 9.0, 5.97         # how far each pad's middle lies from the picture's, in x and in y; the pads' radius
BOARD = 6.7                     # half the board's length, along
HALF = 3.25                     # half the width of the board and of a wing's block

# The wing at the upper right; the other one is its mirror image.
INNER = 5.7                     # across: its side towards the board
REAR = 16.92                    # y: its level side towards the rear pad
FRONT = (18.0, 12.08, 0.15)     # its front side: passes through this x and y, and falls by this much for each unit to the right
BLOCK = 45.58                   # along: the block's rear side
TIP = 17.9                      # across: the block's end


def place(along: float, across: float) -> tuple[float, float]: return (along + across) / 2, (along - across) / 2


def outline(corners: list[tuple[float, float]]) -> str: return "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in corners) + "Z"


def board() -> str:
    front, rear = MIDDLE - BOARD, MIDDLE + BOARD
    return outline([place(front, HALF), place(rear, HALF), place(rear, -HALF), place(front, -HALF)])


def wing() -> list[tuple[float, float]]:
    x, y, fall = FRONT
    block_front = BLOCK - 2 * HALF
    # Where the front side meets the side towards the board, and where it meets the block.
    point = (y - fall * x + INNER) / (1 - fall)
    corner = (block_front - y + fall * x) / (1 + fall)
    return [(point, point - INNER), (corner, block_front - corner), place(block_front, TIP), place(BLOCK, TIP), (BLOCK - REAR, REAR), (REAR + INNER, REAR)]


def draw(name: str) -> None:
    right = wing()
    # White in the mask is full strength.
    parts = [f'<circle cx="{at:g}" cy="{at:g}" r="{RADIUS}" fill="#fff"/>' for at in (MIDDLE / 2 - PAD, MIDDLE / 2 + PAD)]
    parts += [f'<path d="{shape}" fill="#fff"/>' for shape in (board(), outline(right), outline([(y, x) for x, y in right]))]
    mask = '<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n' + "\n".join(parts) + "\n</mask>"
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__": draw("hoverboard")
