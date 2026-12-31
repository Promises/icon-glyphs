"""python3 sonic_summoner.py: the first Ratchet & Clank's symbol of the Sonic Summoner (item 5), redrawn sharp: ../sonic-summoner.svg (beside this file).

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows two joined music notes,
a pair of quavers. One strength only, the full one; every weaker point lies on an edge.

  the heads    two heavy ovals, leaning up to the right. Fitted one by one they are 5.86 by 4.03 at 22.5 degrees and 5.80 by 3.78 at 19.5 degrees (half lengths): one shape
  the stems    two upright bars, 2.95 and 3.12 wide; each stands on the right side of its head, its right edge flush with the head's outermost point
  the beam     one thick bar that rises to the right from stem to stem, ending on their outer edges. Its upper and lower edges are parallel (they rise 0.328 and 0.323 for
               each unit), 3.3 high measured upright, so 3.1 thick: as thick as the stems are wide

The tile's edges cut nothing: the left head's foot ends at y 31.6, the beam's upper corner at y 0.5.

Drawn otherwise than measured, on purpose:
  the pair     both heads one shape, both stems one width
  the beam     its upper edge is straight to its left end; the game's levels out over the left stem and stands up to 0.35 higher there"""
from math import cos, hypot, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent

# The heads: half the length, half the thickness, how far they lean, and the y of each one's middle.
LONG, THICK, LEAN = 5.8, 3.92, 21.0
LEFT_HEAD, RIGHT_HEAD = 27.4, 23.32

# The stems: how wide, and the x of each one's right edge.
WIDE = 3.04
LEFT_STEM, RIGHT_STEM = 13.7, 28.12

# The beam: the y of its upper edge at the picture's x = 20, how much it rises for each unit to the right, how high it is measured upright.
BEAM_AT, RISE, HIGH = 3.18, 0.326, 3.33


def upper(x) -> float: return BEAM_AT - RISE * (x - 20)


def head(stem, y) -> str:
    """The oval that reaches just as far to the right as the stem's right edge."""
    reach = hypot(LONG * cos(radians(LEAN)), THICK * sin(radians(LEAN)))
    x = stem - reach
    return f'<ellipse cx="{x:.3f}" cy="{y:.3f}" rx="{LONG}" ry="{THICK}" transform="rotate({-LEAN} {x:.3f} {y:.3f})" fill="#fff"/>'


def foot(y) -> float:
    """The height at which the oval touches the stem's right edge: there the stem ends."""
    c, s = cos(radians(LEAN)), sin(radians(LEAN))
    return y - (LONG ** 2 - THICK ** 2) * s * c / hypot(LONG * c, THICK * s)


def outline(corners) -> str: return '<path d="M' + "L".join(f"{x:.3f} {y:.3f}" for x, y in corners) + 'Z" fill="#fff"/>'


def bars() -> str:
    """Stems and beam in one outline, so that no seam shows between them."""
    left, right = LEFT_STEM - WIDE, RIGHT_STEM - WIDE
    return outline([(left, upper(left)), (RIGHT_STEM, upper(RIGHT_STEM)), (RIGHT_STEM, foot(RIGHT_HEAD)), (right, foot(RIGHT_HEAD)), (right, upper(right) + HIGH),
                    (LEFT_STEM, upper(LEFT_STEM) + HIGH), (LEFT_STEM, foot(LEFT_HEAD)), (left, foot(LEFT_HEAD))])


def draw(name: str) -> None:
    # White in the mask is full strength.
    parts = "\n".join((head(LEFT_STEM, LEFT_HEAD), head(RIGHT_STEM, RIGHT_HEAD), bars()))
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("sonic-summoner")
