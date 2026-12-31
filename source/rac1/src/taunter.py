"""python3 taunter.py: the first Ratchet & Clank's symbol of the Taunter (item 14), redrawn sharp: ../taunter.svg (beside this file).

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows a loudspeaker from the
side, at the left, that sounds to the right. One strength only, the full one; every weaker point lies on an edge.

  the speaker  TWO upright plates of the same width with a clear gap between them. The small one's ends rise gently towards the mouth, the large one's steeply, up to a
               sharp corner at the mouth's edge
  the rays     three straight bars of one width with square ends: one level, one rising and one falling by the same angle. Their middle lines meet in one point on the
               speaker's axis, just behind the small plate's back; they begin on one circle about that point and end on another

Fitted one by one, the upper and the lower ray meet at x -1.2, y 15.9, the level one lies at y 15.9, and the angles are 25.4 and 26.3 degrees: so the whole is mirrored about
a level line, and was fitted once more as such. The numbers below are that fit's, slightly rounded.

The small plate is hardly cut: its left edge lies at x -0.04, on the tile's edge itself, and it is then exactly as wide as the large one. So nothing is missing at the left.

Drawn otherwise than measured, on purpose:
  the place    everything stands SHIFT further right, so that the small plate's back is a clean edge inside the picture
  the rays     one width and one angle, their ends on two circles; the game's level ray reaches about 0.3 further right, and has a small bump on its upper edge there
  the axis     16.0, the picture's middle; the parts one by one lie at 15.6 to 16.0"""
from math import cos, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent

SHIFT = 0.25                                # how far everything stands to the right of where the game has it
AXIS = 16.0                                 # the y of the level line about which all is mirrored

# The plates: the x of the left edge, half the height at the left edge, half the height at the right edge.
PLATE = 4.25                                # how wide each is
SMALL = (-0.04, 7.87, 9.0)
LARGE = (7.02, 9.98, 13.73)

# The rays.
MEET = -0.88                                # the x, on the axis, of the point where their middle lines meet
SPREAD = 26.0                               # how far the upper and the lower one are turned from the level one, in degrees
NEAR, FAR = 16.95, 31.4                     # how far from that point they begin and end
WIDE = 2.25


def plate(left, half_left, half_right) -> list:
    x = left + SHIFT
    return [(x, AXIS - half_left), (x + PLATE, AXIS - half_right), (x + PLATE, AXIS + half_right), (x, AXIS + half_left)]


def ray(degree) -> list:
    c, s = cos(radians(degree)), sin(radians(degree))
    return [(MEET + SHIFT + along * c - off * s, AXIS + along * s + off * c)
            for along, off in ((NEAR, -WIDE / 2), (FAR, -WIDE / 2), (FAR, WIDE / 2), (NEAR, WIDE / 2))]


def outline(corners) -> str: return "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in corners) + "Z"


def draw(name: str) -> None:
    # White in the mask is full strength.
    parts = "\n".join(f'<path d="{outline(p)}" fill="#fff"/>' for p in (plate(*SMALL), plate(*LARGE), ray(-SPREAD), ray(0), ray(SPREAD)))
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("taunter")
