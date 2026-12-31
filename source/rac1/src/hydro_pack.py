"""python3 hydro_pack.py: the first Ratchet & Clank's symbol of the Hydro-Pack (item 4), redrawn sharp: ../hydro-pack.svg (beside this file).

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows Clank's underwater
jet: its nozzle from the side, at the left, and the bubbles that it blows to the right. One strength only, the full one; every weaker point lies on an edge.

  the nozzle   TWO upright plates with a clear gap between them, as in the Taunter's symbol: a narrow one at the tile's left edge and a broad, higher one. Both grow
               towards the mouth, and their ends rise by the same slant
  the bubbles  FIVE full discs, no light spot in any, each of another size: radius 3.4, 2.8, 2.2, 1.5 and 1.0. Middles and sizes are each bubble's own, from a fit

Drawn otherwise than measured, on purpose:
  the place    everything stands SHIFT further right, so that the narrow plate's back is a clean edge inside the picture; the tile's edge cuts it there, and how far it was
               meant to go on cannot be known
  the plates   mirrored about one level line, with one slant for all four ends. Fitted one by one, the large plate's upper end rises by 0.25 for each unit and its lower one
               falls by 0.36, the small plate's by 0.37 and 0.39
  the bubbles  true circles; the game's top one is about 0.4 higher than wide, the big one a little angular"""
from pathlib import Path

HERE = Path(__file__).resolve().parent

SHIFT = 0.25                                # how far everything stands to the right of where the game has it
AXIS = 16.85                                # the y of the level line about which the plates are mirrored

# The plates: the x of the left and of the right edge, and half the height in the middle between them.
SMALL = (0.0, 2.95, 10.3)
LARGE = (5.44, 12.36, 12.78)
SLOPE = 0.32                                # how much further a plate reaches, up and down, for each unit to the right: the same for both

# The bubbles, each in its own place and size: the middle and the radius.
BUBBLES = ((17.50, 17.00, 3.41),            # the big one, before the nozzle
           (28.12, 14.21, 2.78),            # at the right
           (27.31, 4.52, 2.19),             # at the top
           (21.72, 11.17, 1.49),            # the small one between those three
           (24.55, 21.68, 1.04))            # the tiny one, below


def plate(left, right, half) -> list:
    low, high = half - SLOPE * (right - left) / 2, half + SLOPE * (right - left) / 2
    left, right = left + SHIFT, right + SHIFT
    return [(left, AXIS - low), (right, AXIS - high), (right, AXIS + high), (left, AXIS + low)]


def outline(corners) -> str: return "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in corners) + "Z"


def draw(name: str) -> None:
    # White in the mask is full strength.
    parts = "\n".join([f'<path d="{outline(plate(*p))}" fill="#fff"/>' for p in (SMALL, LARGE)] +
                      [f'<circle cx="{x + SHIFT:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="#fff"/>' for x, y, r in BUBBLES])
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("hydro-pack")
