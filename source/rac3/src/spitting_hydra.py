"""python3 spitting_hydra.py: Up Your Arsenal's symbol of the Spitting Hydra, redrawn sharp: ../spitting-hydra.svg (and ../spitting-hydra-as-the-game.svg, see below).

Measured on the game's own 32 by 32 picture, point by point; the units are that picture's, a point's middle at x + 0.5. What it shows:
a sun with a star on top and a hole in the middle. Drawn in that order, each layer over the one before:

  the sun      a round disc, weak, with a stronger rim round it; and small round dots about it, one in each space BETWEEN the star's points
  the star     eight straight, tapering points on a round body, at full strength; they run over the disc and its rim without a break and out past the dots' middles
  the hole     round, through star and sun

Three strengths of the one colour: 1 (star), 0.60 (rim and dots: 152 of 255 on every wholly covered point), 0.26 (the disc: 66 of 255).
All of it is exactly symmetric by eighths, but the game's picture has it a little TALL (by 1.085) and lower than the middle, so that the eighth dot, the one
straight below, would fall outside the picture: the game shows seven.

spitting-hydra.svg              the one that is used: made round and set in the middle, where the eighth dot has its place
spitting-hydra-as-the-game.svg  the same numbers as the game has them: tall, seven dots

Everything below is a named number, measured before the stretch: a distance from the middle, as it is found straight to the left and right."""
from dataclasses import dataclass
from math import atan2, cos, hypot, pi, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
STAR_STRENGTH, RIM_STRENGTH, DOT_STRENGTH, DISC_STRENGTH = 1.0, 0.60, 0.60, 0.26

EIGHTHS = 8
HOLE = 3.99                                             # the hole's radius
BODY = 6.39                                             # the star's round body: from the hole to here
POINT_AT_BODY, POINT_AT_RIM = 1.46, 0.70                # half a point's width at BODY and at RIM_OUT; its sides are straight, and run on to the end
POINT_REACH = 14.55                                     # how far a point reaches (the lowest two then just end inside the picture); its end is a small half circle, as wide as the point is there
BEND = 0.5                                              # the radius of the bend where a point's side runs into the body
RIM_IN, RIM_OUT = 9.43, 11.08                           # the sun's rim; inside it the disc
DOTS, DOT = 14.1, 1.9                                   # the dots: how far out their middles lie, and their radius. Measured 14.3, where the picture's edge would
                                                        # shave the left and the right one flat; at 14.1 they just touch it, whole


@dataclass(frozen=True)
class Place:
    """How the symbol lies in the picture."""
    middle: tuple[float, float]
    tall: float                                         # how much higher than wide
    dots_tall: float                                    # the same for the ring the dots stand on (they themselves stay round)
    dots: tuple[int, ...]                               # which dots are there: 0 straight above, then clockwise


AS_THE_GAME = Place((16.0, 17.39), 1.085, 1.1, (0, 1, 2, 3, 5, 6, 7))
WHOLE = Place((16.0, 16.0), 1.0, 1.0, tuple(range(EIGHTHS)))


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def grey(v: float) -> str: return "#" + f"{round(v * 255):02x}" * 3


def disc(x, y, r, fill) -> str: return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{fill}"/>'


def star(fill: str) -> str:
    """The star's outline without its hole, round (0, 0), clockwise from the first point right of straight above. Each point is reckoned as if it stood upright:
    `out` along its middle line, `half` sideways from it."""
    slope = (POINT_AT_RIM - POINT_AT_BODY) / (RIM_OUT - BODY)
    lean = sqrt(1 + slope * slope)
    half = lambda out: POINT_AT_BODY + slope * (out - BODY)
    low, high = 0.0, RIM_OUT                            # the bend's middle: BEND from the point's side and BEND from the body's circle
    for _ in range(50):
        out = (low + high) / 2
        low, high = (out, high) if hypot(half(out) + BEND * lean, out) < BODY + BEND else (low, out)
    across = half(out) + BEND * lean
    if atan2(across, out) > pi / EIGHTHS: raise ValueError("BEND is too large: two bends would meet between the points")
    leaves = (across - BEND / lean, out + BEND * slope / lean)                                      # where the bend leaves the point's side
    lands = (across * BODY / (BODY + BEND), out * BODY / (BODY + BEND))                             # and where it lands on the body
    tip = half(POINT_REACH) / (1 + slope)               # the half circle's radius: half the point's width where it begins
    end = (tip, POINT_REACH - tip)
    d = ""
    for i in range(EIGHTHS):
        a = (2 * i + 1) * pi / EIGHTHS
        put = lambda p, side: f"{n(side * p[0] * cos(a) + p[1] * sin(a))} {n(side * p[0] * sin(a) - p[1] * cos(a))}"
        arc = lambda r, turn, p, side: f"A{n(r)} {n(r)} 0 0 {turn} {put(p, side)}"
        d += (arc(BODY, 1, lands, -1) if d else f"M{put(lands, -1)}") + arc(BEND, 0, leaves, -1) + f"L{put(end, -1)}"
        d += arc(tip, 1, end, 1) + f"L{put(leaves, 1)}" + arc(BEND, 0, lands, 1)
        if i == 0: first = arc(BODY, 1, lands, -1)
    return f'<path d="{d}{first}Z" fill="{fill}"/>'


def draw(name: str, place: Place) -> None:
    x, y = place.middle
    dots = "".join(disc(x + DOTS * sin(i * 2 * pi / EIGHTHS), y - DOTS * place.dots_tall * cos(i * 2 * pi / EIGHTHS), DOT, grey(DOT_STRENGTH)) for i in place.dots)
    sun = disc(0, 0, RIM_OUT, grey(RIM_STRENGTH)) + disc(0, 0, RIM_IN, grey(DISC_STRENGTH))
    # One mask says how strong the colour is at each place: the sun, the star over it, the hole through both. So no strength is ever laid on another.
    # The dots stand outside the stretched group: in the game's picture they are round although the ring they stand on is tall.
    layers = f'{sun}\n{star(grey(STAR_STRENGTH))}\n{disc(0, 0, HOLE, "#000")}'
    mask = (f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n{dots}\n'
            f'<g transform="translate({n(x)} {n(y)}) scale(1 {n(place.tall)})">\n{layers}\n</g>\n</mask>')
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("spitting-hydra", WHOLE)
    draw("spitting-hydra-as-the-game", AS_THE_GAME)
