"""python3 hydrodisplacer.py: the first Ratchet & Clank's symbol of the Hydrodisplacer (item 22), redrawn sharp: ../hydrodisplacer.svg, and hydrodisplacer-as-the-game.svg (beside
this file).

Measured on the game's own 32 by 32 picture row by row (where each edge crosses the row, from how much of the edge's points is covered); the numbers are in its units (0 to 32,
a point's middle at x + 0.5, y downwards). It shows one heavy drop of water with a highlight: the gadget sucks water up and lets it out again. One strength only, the full one.

  the drop       19.8 wide at the height of 22.5 to 24.5, its bottom at 30.75. The belly is no circle: it is the lower half of an oval, 10 to the side and nearly 8 down. The flanks
                 are hollow under the tip, straight at about 13 to 17 and then bulge. The tip stands at 15.6, left of the belly's middle, and the right side is widest a little
                 higher than the left one: a mirrored drop that leans by a little more than a degree, tip to the left
  the highlight  a slanted oval, a gap, 3.5 wide and 6.8 long, its upper end to the left, about along the right flank

The flank goes over into the belly with the same bend on both sides, and the belly's two quarters are one oval: so there is no kink, no flat place and no sudden change of bend.

Drawn otherwise than measured, on purpose:
  the sides  at the height of 15 to 18 the game's drop sits about 0.3 further right than a mirrored one: right flank fuller, left one leaner; here both are alike. hydrodisplacer-as-the-game.svg keeps the difference
  the tip    the game's ends blunt, about 0.7 wide, at the height of 1, where its picture is cut; here its sides run on until they meet, at 0.25"""
from math import cos, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROUND = 0.5523                      # a quarter of a circle or an oval as one cubic curve: its handles' share of the radius

# The drop, upright: its middle line and the bottom's height, the tip's height, the belly's half width and the height where it is widest.
MIDDLE, BOTTOM, TIP, HALF, WIDEST = 16.45, 30.77, 0.25, 9.95, 22.80
# The flank: where its curve is heading at the tip, from the tip (sideways, down).
FLANK = (3.50, 14.00)
# How far the drop leans, its tip to the left, about its bottom (degrees).
LEAN = 1.25
# The same as the game has it, not mirrored: the tip, two handles, the left side's furthest place, two handles, the bottom, and so on round to the tip.
AS_THE_GAME = [(15.65, 0.25), (12.85, 14.40), (6.08, 18.60), (6.08, 23.20), (6.08, 26.75), (10.15, 30.78), (16.30, 30.78), (21.10, 30.78), (25.97, 28.40), (25.97, 22.90),
               (25.97, 16.15), (18.65, 13.10), (15.65, 0.25)]
# The highlight: an oval's middle, its half width and half length, and how far its upper end leans to the left (degrees).
SHINE = (20.82, 18.75, 1.75, 3.38, 28.0)


def drop(middle: float, lean: float) -> list:
    """The outline from the tip down the right side, round the belly and up the left: a tip, then curves of two handles and an end each."""
    deep = BOTTOM - WIDEST
    side, foot = ROUND * deep, ROUND * HALF
    # The flank arrives at the belly's widest place with the belly's own bend there (an oval's: deep * deep / HALF is its radius), so nothing shows where they meet.
    flank = sqrt(2 / 3 * (HALF - FLANK[0]) * deep * deep / HALF)
    right = [(0, TIP), (FLANK[0], TIP + FLANK[1]), (HALF, WIDEST - flank), (HALF, WIDEST), (HALF, WIDEST + side), (foot, BOTTOM), (0, BOTTOM)]
    points = right + [(-x, y) for x, y in reversed(right[:-1])]
    c, s = cos(radians(lean)), sin(radians(lean))
    return [(middle + x * c + (y - BOTTOM) * s, BOTTOM - x * s + (y - BOTTOM) * c) for x, y in points]


def outline(points) -> str:
    (x, y), rest = points[0], points[1:]
    return f"M{x:.2f} {y:.2f}" + "".join("C" + " ".join(f"{x:.2f} {y:.2f}" for x, y in rest[i:i + 3]) for i in range(0, len(rest), 3)) + "Z"


def draw(name: str, points) -> None:
    # White in the mask is full strength, black is a gap.
    x, y, wide, long, lean = SHINE
    parts = (f'<path d="{outline(points)}" fill="#fff"/>\n'
             f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{wide:.2f}" ry="{long:.2f}" transform="rotate({-lean:.1f} {x:.2f} {y:.2f})" fill="#000"/>')
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("hydrodisplacer", drop(MIDDLE, LEAN))
    draw("hydrodisplacer-as-the-game", AS_THE_GAME)
