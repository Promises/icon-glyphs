"""python3 pyrocitor.py: the first Ratchet & Clank's symbol of the Pyrocitor (item 16), redrawn sharp: ../pyrocitor.svg (beside this file).

Measured on the game's own 32 by 32 picture row by row (where each edge crosses the row, from how much of the edge's points is covered); the numbers are in its units (0 to 32,
a point's middle at x + 0.5, y downwards). It shows a flame, the Pyrocitor being a flamethrower. One strength only, the full one; every weaker point lies on an edge.

  the left tongue   the taller one. Its point is at the top, bent a little to the left; the outer edge is hollow under the point and bulges below, the other edge bulges to a
                    round shoulder and turns under it into the gap. It ends in a sharp foot at the lower left
  the right tongue  its point is at the right, just below the left one's shoulder; the outer edge bulges and is nearly straight down to the foot, the inner one follows
                    the gap and ends in a round belly. Its foot is the flame's foot, a point as wide as a right angle
  the gap           S-shaped, from the upper right to the lower left, 2.6 to 2.8 wide all along, a little narrower (2.3) at the right tongue's point

Each of the four edges is two cubic curves that meet where the edge is furthest out, with an upright tangent and the same bend on both sides: so there is no kink and no
sudden change of bend. The curves were fitted to the measured crossings (0.05 to 0.2 away on average), with a price on changes of bend, then set by eye.

Drawn otherwise than measured, on purpose:
  the ends      the game's flame touches the tile's upper and lower edge, its point and foot just run out of it (about 0.3); here they end 0.25 inside
  the shoulder  a little rounder than the game's, by 0.1 to 0.2"""
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Each tongue's two edges, from one sharp end to the other: an end, two handles, the place where the edge is furthest out, two handles, the other end.
LEFT_OUTER = [(12.90, 0.25), (15.33, 8.41), (7.26, 11.42), (7.26, 19.46), (7.26, 21.18), (7.64, 23.19), (8.60, 26.60)]
LEFT_INNER = [(8.60, 26.60), (9.00, 19.00), (19.55, 14.30), (19.55, 10.00), (19.55, 7.20), (15.10, 2.15), (12.90, 0.25)]
RIGHT_OUTER = [(21.45, 11.90), (23.00, 15.20), (23.80, 17.27), (23.80, 19.35), (23.80, 24.84), (18.24, 27.31), (14.20, 31.75)]
RIGHT_INNER = [(14.20, 31.75), (12.50, 30.35), (11.32, 29.32), (11.32, 26.95), (11.32, 20.45), (20.21, 17.89), (21.45, 11.90)]


def outline(outer, inner) -> str:
    curves = outer[1:] + inner[1:]
    return f"M{outer[0][0]:.2f} {outer[0][1]:.2f}" + "".join(
        "C" + " ".join(f"{x:.2f} {y:.2f}" for x, y in curves[i:i + 3]) for i in range(0, len(curves), 3)) + "Z"


def draw(name: str) -> None:
    # White in the mask is full strength.
    parts = "\n".join(f'<path d="{outline(*tongue)}" fill="#fff"/>' for tongue in ((LEFT_OUTER, LEFT_INNER), (RIGHT_OUTER, RIGHT_INNER)))
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__": draw("pyrocitor")
