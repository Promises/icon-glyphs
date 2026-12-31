"""python3 flux_rifle.py: Up Your Arsenal's symbol of the Flux Rifle, redrawn sharp: ../flux-rifle.svg.

Measured on the game's own 32 by 32 picture, point by point; the units are that picture's, a point's middle at x + 0.5. What it shows: the round
sight of a sniper rifle, and a small ball beside it. All its circles have ONE middle, MID, and the ball stands on the slanting line through it:

  the glass    a round disc, weak, inside the outer ring
  the rim      the outer ring; round the ball a round bite is taken out of its outside (BITE), so that an even gap stays between the two
  the bar      straight, at 45 degrees, of one width from end to end: from the rim at the lower left through the middle to the rim at the upper right
  the collar   the inner ring
  the eye      a smaller ring inside the collar, across a gap with nothing in it (no glass either); the bar and, square to it, a narrower crosspiece
               hold it, so that the gap is four windows: above, right, below, left. The crosspiece ends at the collar
  the hole     round, through the middle, empty
  the ball     round, at the upper right

Two strengths of the one colour: 1, and 0.306 for the glass (78 of 255 on every wholly covered point).
Drawn otherwise than measured, on purpose: the rim's outer edge is 15.76 in the game's, so that the picture's left and lower edge shave it a little; here it is whole.

Everything below is a named number."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
FULL, GLASS, NOTHING = 1.0, 0.306, 0.0                  # the strengths
MID = (15.65, 16.35)                                    # the middle of every ring, of the bar and of the crosspiece

RIM_IN, RIM_OUT = 12.94, 15.65
COLLAR_IN, COLLAR_OUT = 5.15, 6.92
HOLE, EYE_OUT = 1.92, 3.69                              # the eye: from the hole's edge to its own outer edge
BAR, CROSSPIECE = 2.8, 1.9                              # how wide they are
BALL = (28.33, 3.67)                                    # its middle
BALL_RADIUS, BITE = 1.89, 3.72                          # the ball, and the bite round it (both about BALL)


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def grey(v: float) -> str: return "#" + f"{round(v * 255):02x}" * 3


def disc(middle, r, strength) -> str: return f'<circle cx="{n(middle[0])}" cy="{n(middle[1])}" r="{n(r)}" fill="{grey(strength)}"/>'


def band(inner, outer, strength) -> str:
    """A ring round MID between two radii, as one circle's line."""
    return f'<circle cx="{n(MID[0])}" cy="{n(MID[1])}" r="{n((inner + outer) / 2)}" fill="none" stroke="{grey(strength)}" stroke-width="{n(outer - inner)}"/>'


def across(reach, wide, rises, strength) -> str:
    """A straight line through MID at 45 degrees, REACH long to either side; RISES: up to the right, otherwise down to the right."""
    x, y = MID
    a = reach / 2 ** 0.5
    b = -a if rises else a
    return f'<line x1="{n(x - a)}" y1="{n(y - b)}" x2="{n(x + a)}" y2="{n(y + b)}" stroke="{grey(strength)}" stroke-width="{n(wide)}"/>'


def draw(name: str) -> None:
    # One mask says how strong the colour is at each place, each part over the ones before. So no strength is ever laid on another.
    parts = [
        disc(MID, RIM_IN + (RIM_OUT - RIM_IN) / 2, GLASS),                      # runs on under the rim, so that no hairline shows between them
        disc(MID, COLLAR_OUT - (COLLAR_OUT - COLLAR_IN) / 2, NOTHING),
        across((COLLAR_IN + COLLAR_OUT) / 2, CROSSPIECE, False, FULL),
        across((RIM_IN + RIM_OUT) / 2, BAR, True, FULL),
        band(RIM_IN, RIM_OUT, FULL),
        band(COLLAR_IN, COLLAR_OUT, FULL),
        disc(MID, EYE_OUT, FULL),
        disc(MID, HOLE, NOTHING),
        disc(BALL, BITE, NOTHING),
        disc(BALL, BALL_RADIUS, FULL),
    ]
    layers = "\n".join(parts)
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n{layers}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("flux-rifle")
