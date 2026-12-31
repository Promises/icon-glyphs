"""python3 blaster.py: the first game's symbol of the Blaster (item 15), redrawn sharp: ../blaster.svg (beside this file).

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows a gunsight: a
heavy ring with four short bars standing out from it, at the top, right, bottom and left. One strength only, the full one: every weaker point lies on an edge.

  the ring   round (fitted as an oval it is 21.6 wide by 21.1 high, its hole 14.9 by 14.8), about 3.3 thick
  the bars   2.1 wide, square at their ends, about 4 long outside the ring. They end AT the ring: not one point inside it is covered, so nothing goes through it
  the ends   at 1 and 31 across, at 2 and 31 down: they stop short of the picture's edge, which cuts nothing

The light rim on the tile (outside the ring at its upper left, inside it at its lower right, and above the level bars) is no part of the sign. Read, not measured: the
drawing is pressed into the tile, and the light falls on that edge. It is probably also why the ring measures about 3.1 thick on its left half and 3.5 on its right.

Drawn otherwise than measured, on purpose:
  the middle   everything has one, the picture's own. In the game the bars lie on the picture's middle lines (x 16, y 16.06), but the ring's middle is 0.2 to the
               right of them and 0.6 below, so its level bars stand visibly too high on it. The ring is moved, not the bars: so the four bars also come out alike at
               every size (with the middle at y 16.5 the level ones were blurred at 24 and 40 points and the upright ones sharp)
  the ring     of one thickness all the way round
  the bars     all four alike and equally long"""
from pathlib import Path

HERE = Path(__file__).resolve().parent

MIDDLE = (16, 16)               # of the ring and of the cross that the bars make
OUTER, INNER = 10.75, 7.45      # the ring's two radii
REACH = 14.75                   # how far from the middle the bars end
BAR = 2.1                       # how wide a bar is


def svg() -> str:
    x, y = MIDDLE
    band = OUTER - INNER
    root = OUTER - band / 2     # a bar begins in the middle of the ring's band, so that no seam shows
    half, long = BAR / 2, REACH - root
    bars = [(x - half, y - REACH, BAR, long), (x + root, y - half, long, BAR), (x - half, y + root, BAR, long), (x - REACH, y - half, long, BAR)]
    rects = "\n".join('<rect x="{:g}" y="{:g}" width="{:g}" height="{:g}" fill="#fff"/>'.format(*(round(v, 3) for v in bar)) for bar in bars)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">
<defs><mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">
<circle cx="{x:g}" cy="{y:g}" r="{root:g}" fill="none" stroke="#fff" stroke-width="{band:g}"/>
{rects}
</mask></defs>
<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>
</svg>
"""


if __name__ == "__main__":
    name = "blaster"
    (HERE.parent / f"{name}.svg").write_text(svg())
