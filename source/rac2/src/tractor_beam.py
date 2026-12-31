"""python3 tractor_beam.py: Going Commando's symbol of the Tractor Beam (a gadget), redrawn sharp: ../tractor-beam.svg (and tractor-beam-as-the-game.svg).

Measured on the game's own 32 by 32 picture, point by point; the units are that picture's, a point's middle at x + 0.5. What it shows: a source of
waves seen from the front. Everything has ONE strength, full, and everything is a true circle or a piece of one about one middle:

  the ball   round and solid, in the middle (its radius measured 5.64 across and 5.65 down: not squeezed)
  the waves  four pairs of bars, straight above, right, below and left, the same quarter turned: an inner and an outer one, pieces of two rings, with round ends.
             The diagonals are free

Drawn otherwise than measured, on purpose:
  the gaps   ball to inner bar 1.5 and inner to outer bar 1.65 as measured; here both are GAP. The bars 2.9 and 2.75 to 2.9 thick; here both are BAR
  the ends   the bars reach 31 to 35 degrees to either side, the upper and lower ones a little further than the others; here all eight end on the same rays from the middle, REACH
  the edge   the game's outer bars are cut straight where its picture's box ends (most below, about 0.6). In tractor-beam.svg they are round and whole, and stand on the picture's middle

tractor-beam-as-the-game.svg   the same at the game's own place, its outer bars a little further out (OUT_AS_THE_GAME) and cut at that box"""
from dataclasses import dataclass
from math import asin, cos, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
FULL = "#fff"
QUARTERS = 4

BALL = 5.6                                                  # the ball's radius
GAP = 1.6                                                   # the dark between ball, inner bar and outer bar
BAR = 2.8                                                   # how thick a bar is
REACH = 33.3                                                # degrees from a bar's middle to the ray that its round end touches
OUT_AS_THE_GAME = 14.55                                     # how far out the game's outer bars would reach if nothing cut them


@dataclass(frozen=True)
class Place:
    """Where the symbol stands, how far out it reaches, and the box that cuts it: left, top, right, bottom."""
    middle: tuple[float, float]
    out: float
    box: tuple[float, float, float, float] = (0, 0, SIZE, SIZE)


WHOLE = Place((16, 16), BALL + 2 * (GAP + BAR))
AS_THE_GAME = Place((15.87, 16.02), OUT_AS_THE_GAME, (1.5, 1.9, 29.95, 29.95))


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".") if abs(v) >= 0.0005 else "0"


def bar(inner: float, outer: float) -> str:
    """The piece of the ring from INNER to OUTER straight above the middle, its ends round: a stroke along the ring's middle line."""
    thick, line = outer - inner, (inner + outer) / 2
    half = radians(REACH) - asin(thick / 2 / line)          # the round end lies beyond the line's end and touches the ray
    x, y = line * sin(half), -line * cos(half)
    return f'<path d="M{n(-x)} {n(y)}A{n(line)} {n(line)} 0 0 1 {n(x)} {n(y)}" stroke-width="{n(thick)}"/>'


def draw(name: str, place: Place) -> None:
    inner = BALL + GAP
    pair = bar(inner, inner + BAR) + bar(inner + BAR + GAP, place.out)
    waves = "\n".join(f'<g transform="rotate({n(i * 360 / QUARTERS)})">{pair}</g>' for i in range(QUARTERS))
    left, top, right, bottom = place.box                    # only what lies in it is painted: that cuts the outer bars
    mask = (f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n'
            f'<g transform="translate({n(place.middle[0])} {n(place.middle[1])})" fill="none" stroke="{FULL}" stroke-linecap="round">\n'
            f'<circle r="{n(BALL)}" fill="{FULL}" stroke="none"/>\n{waves}\n</g>\n</mask>')
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect x="{n(left)}" y="{n(top)}" width="{n(right - left)}" height="{n(bottom - top)}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("tractor-beam", WHOLE)
    draw("tractor-beam-as-the-game", AS_THE_GAME)
