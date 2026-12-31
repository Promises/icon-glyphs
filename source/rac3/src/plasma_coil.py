"""python3 plasma_coil.py: Up Your Arsenal's symbol of the Plasma Coil, redrawn sharp: ../plasma-coil.svg.

Measured on the game's own 32 by 32 picture, point by point; the units are that picture's, a point's middle at x + 0.5. What it shows: the slow
ball of plasma that the weapon fires, and what whirls round it. From the middle outwards:

  the disc     round, weak: the ball's inside
  the glow     a full-strength crescent in the disc's upper right, thick there and with two horns: its outer edge has the ball's own middle, its inner edge is a
               smaller circle that lies towards the lower left
  the slit     a small empty drop in the glow, bent along with the ball: a round head at the top, a long point to the right
  the shell    a second, stronger band round the disc, without a gap between it and the rim
  the rim      a full-strength ring. Disc, glow, shell and rim all have ONE middle (fitted freely, they agree within 0.05)
  the loops    behind the ball, weak: two broad ones, up over the upper left and down below the lower right, and two smaller ones, to the right and to the lower
               left. Each is a closed loop that comes out from behind the ball as a broad band, turns, and goes back behind it as a thin line. A broad one has a tail
               besides: its outer edge runs on past the turn as a horn and ends free
  the sparks   two short thin horns, as weak as the loops, that leave the ball beside the small loops and end free

Loops and sparks are the same after a half turn. The broad loops stand across the small ones: a quarter turn apart, but the small ones are flatter.

Four strengths of the one colour: 1 (rim, glow), 0.706 (the shell: 180 of 255), 0.424 (loops and sparks: 108 of 255), 0.306 (the disc: 78 of 255); the slit is empty.

The parts lie where the game has them, moved and shortened just enough to be whole inside the picture: its edge had cut the small loops' ends (by 0.3) and the lower
broad one's (by 0.1). Ball, broad loops and small loops each have a middle of their own, up to 1.3 apart (measured: 1.1).

Drawn otherwise than measured: a loop, a spark and their partners across the ball are exactly equal; the ends of tails and sparks are round, about 0.15 wide."""
from dataclasses import dataclass
from math import atan2, cos, degrees, hypot, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
FULL, SHELL_STRENGTH, LOOP_STRENGTH, DISC_STRENGTH = 1.0, 0.706, 0.424, 0.306

Circle = tuple[float, float, float]                     # x, y of the middle, measured from the ball's own; radius

RIM, SHELL, DISC = 9.38, 8.05, 7.02                     # the outer radii of the ball's three parts, each painted over the one before
GLOW: tuple[Circle, Circle] = ((0, 0, 6.33), (-1.5, 1.57, 4.9))             # a crescent: a circle, and the circle taken out of it
SLIT_OUT, SLIT_HEAD = 4.72, 0.98                        # how far out the slit's middle line runs, and the radius of its round head
SLIT_FROM, SLIT_TO = 0.0, 52.0                          # where the head's middle and the point are, degrees clockwise from the top

# Outlines behind the ball, each a list of runs of smooth bends; between two runs the outline is straight, hidden behind the ball.
# A bend's knot: x, y (from the loops' own middle), and the way it heads there (degrees, clockwise from the right).
Knot = tuple[float, float, float]
# The broad loop, upper left. First its outside, from behind the ball over the turn to the tail's end, and back along the tail's inside, round the wedge between it and
# the thin line, down that line's outer side; then the hole's edge, from the thin line's inner side round to the broad band.
BROAD: list[list[Knot]] = [
    [(4.6, -6.9, -118), (-0.6, -14.0, -141), (-4.9, -15.67, 180), (-9.2, -12.0, 116), (-10.6, -6.4, 95), (-10.53, -3.35, 87), (-10.37, -3.35, -87), (-8.72, -9.0, -64),
     (-8.05, -9.45, 0), (-7.55, -8.7, 90), (-7.4, -3.6, 87)],
    [(-6.65, -3.6, -93), (-6.85, -9.0, -90), (-5.05, -11.19, 0), (-1.5, -9.77, 43), (0.4, -7.2, 63)]]
# The small loop, right: the band's lower side from behind the ball out to the turn, and back along the thin line's upper side; then the hole's edge.
SMALL: list[list[Knot]] = [
    [(8.3, 1.75, -37), (11.8, -1.0, -41), (15.0, -4.1, -48), (16.25, -6.2, -88), (14.75, -7.67, 180), (10.7, -7.0, 164), (6.4, -5.32, 154)],
    [(6.4, -5.05, -22), (10.8, -6.34, -8), (12.42, -5.3, 98), (11.3, -3.05, 127), (8.5, -0.1, 138)]]
SPARK: list[list[Knot]] = [
    [(4.8, -7.55, -46), (7.35, -9.25, -27), (9.98, -10.13, -14), (10.02, -9.97, 166), (7.55, -8.8, 150), (5.3, -7.1, 134)]]


@dataclass(frozen=True)
class Place:
    """How the symbol lies in the picture."""
    ball: tuple[float, float]                           # the ball's middle
    broad: tuple[float, float]                          # the broad loops' middle
    small: tuple[float, float]                          # the small loops' and the sparks'
    broad_tall: float                                   # how much lower the broad loops are than measured (1: not at all)
    small_wide: float                                   # how much shorter the small loops and the sparks are


WHOLE = Place((16.25, 17.2), (15.8, 16.27), (16.04, 17.53), 1.0, 0.975)      # measured: broad loops' middle 0.2 lower, small loops not shortened


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".") if abs(v) >= 0.0005 else "0"


def spot(x: float, y: float) -> str: return f"{n(x)} {n(y)}"


def grey(v: float) -> str: return "#" + f"{round(v * 255):02x}" * 3


def disc(radius: float, strength: float) -> str: return f'<circle r="{n(radius)}" fill="{grey(strength)}"/>'


def crossings(a: Circle, b: Circle) -> tuple[tuple[float, float], tuple[float, float]]:
    """The two points where the circles A and B cross: first the one that lies clockwise from the line between their middles, seen from A's."""
    apart = hypot(b[0] - a[0], b[1] - a[1])
    along = (apart * apart + a[2] ** 2 - b[2] ** 2) / (2 * apart)
    across = sqrt(a[2] ** 2 - along * along)
    ux, uy = (b[0] - a[0]) / apart, (b[1] - a[1]) / apart
    return tuple((a[0] + ux * along - uy * side * across, a[1] + uy * along + ux * side * across) for side in (1, -1))


def arc(circle: Circle, start, end, clockwise: bool) -> str:
    """The arc of CIRCLE from START to END, as a piece of a path that stands at START."""
    about = lambda p: degrees(atan2(p[1] - circle[1], p[0] - circle[0]))
    span = (about(end) - about(start)) % 360
    if not clockwise: span = 360 - span
    return f"A{n(circle[2])} {n(circle[2])} 0 {int(span > 180)} {int(clockwise)} {spot(*end)}"


def crescent(shape: tuple[Circle, Circle], strength: float) -> str:
    """The first circle of SHAPE less the second: round the first from horn to horn on its far side, and back along the second."""
    whole, out = shape
    first, last = crossings(whole, out)
    return f'<path d="M{spot(*first)}{arc(whole, first, last, True)}{arc(out, last, first, False)}Z" fill="{grey(strength)}"/>'


def bends(run: list[Knot]) -> str:
    """The way through the knots of RUN, from the first, in the heading that each has: no kinks. Between two knots that lie on a circle it is that circle's arc."""
    d = ""
    for (ax, ay, a), (bx, by, b) in zip(run, run[1:]):
        turn = radians((b - a + 180) % 360 - 180)
        handle = 2 / 3 * hypot(bx - ax, by - ay) / (1 + cos(turn / 2))
        d += f"C{spot(ax + handle * cos(radians(a)), ay + handle * sin(radians(a)))} {spot(bx - handle * cos(radians(b)), by - handle * sin(radians(b)))} {spot(bx, by)}"
    return d


def outline(runs: list[list[Knot]]) -> str: return "".join(("L" if i else "M") + spot(*run[0][:2]) + bends(run) for i, run in enumerate(runs)) + "Z"


def slit() -> list[list[Knot]]:
    """The drop in the glow: from its point along the inner side, round the head, and back to the point along the outer side."""
    def at(turn: float, out: float, heading: float) -> Knot: return out * sin(radians(turn)), -out * cos(radians(turn)), turn + heading
    lean = degrees(SLIT_HEAD / (SLIT_OUT * radians(SLIT_TO - SLIT_FROM)))           # how much the two sides close in on each other towards the point
    return [[at(SLIT_TO, SLIT_OUT, 180 - lean), at(SLIT_FROM, SLIT_OUT - SLIT_HEAD, 180), at(SLIT_FROM, SLIT_OUT + SLIT_HEAD, 0), at(SLIT_TO, SLIT_OUT, lean)]]


def draw(name: str, place: Place) -> None:
    # One mask says how strong the colour is at each place, each part painted over the one before it, so no strength is ever laid on another.
    def pair(runs: list[list[Knot]], middle: tuple[float, float], wide: float, tall: float) -> str:
        return "\n".join(f'<path transform="translate({spot(*middle)}) scale({n(half * wide)} {n(half * tall)})" d="{outline(runs)}" fill="{grey(LOOP_STRENGTH)}"/>'
                         for half in (1, -1))
    behind = "\n".join([pair(BROAD, place.broad, 1, place.broad_tall), pair(SMALL, place.small, place.small_wide, 1), pair(SPARK, place.small, place.small_wide, 1)])
    ball = "\n".join([disc(RIM, FULL), disc(SHELL, SHELL_STRENGTH), disc(DISC, DISC_STRENGTH), crescent(GLOW, FULL), f'<path d="{outline(slit())}" fill="{grey(0)}"/>'])
    mask = (f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n{behind}\n'
            f'<g transform="translate({spot(*place.ball)})">\n{ball}\n</g>\n</mask>')
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("plasma-coil", WHOLE)
