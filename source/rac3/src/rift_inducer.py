"""python3 rift_inducer.py: Up Your Arsenal's symbol of the Rift Inducer, redrawn sharp: ../rift-inducer.svg (and rift-inducer-as-the-game.svg, see below).

Measured on the game's own 32 by 32 picture, point by point; the units are that picture's, a point's middle at x + 0.5. What it shows: the
black hole that the weapon opens, with matter whirling into it. Every edge in it is a piece of a circle:

  the body     a round ring, full strength
  the hole     a round disc in its middle, weaker, with the same middle as the body
  the glow     a full-strength crescent in the hole's upper right. Where it is thick it runs into the body without a seam, so that the ring looks thicker there;
               its two thin horns stand free in the hole, one at the upper left and one at the lower right, with the hole's own strength on both sides
  the arms     three equal ones, a third of a turn apart: each leaves the body as a thick band, swings out against the clock with a dark gap between it and the
               body, and thins to a point. An arm does not fade: it is at full strength all along and only gets narrower
  the wakes    three equal weak crescents, one along each arm's outer edge near its point, running on beyond it: a set of their own, not the arms' fading ends

Three strengths of the one colour: 1 (body, glow, arms), 0.51 (the hole: 130 of 255 on every wholly covered point), 0.306 (the wakes: 78 of 255 on the left edge).

rift-inducer.svg              made regular: round, everything about one middle, and moved so that all three arms are whole inside the picture
rift-inducer-as-the-game.svg  the same numbers as the game has them: the arms 5 per cent taller than wide and 0.33 lower than body and hole, so that the picture's
                              edges cut the arms at the top, right and bottom

Drawn otherwise than measured: the arms are exactly equal (measured one by one they lie within 1 degree of a third of a turn, but the right one lies about one point
nearer to the middle than the other two); the corner where an arm's outer edge leaves the body is a round bend (in
rift-inducer.svg only)."""
from dataclasses import dataclass
from math import atan2, cos, degrees, hypot, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
FULL, HOLE_STRENGTH, WAKE_STRENGTH = 1.0, 0.51, 0.306

Circle = tuple[float, float, float]                     # x, y of the middle, measured from the symbol's own middle; radius

BODY: Circle = (0, 0, 11.15)
HOLE: Circle = (0, 0, 8.08)
GLOW: tuple[Circle, Circle] = ((1.91, -1.91, 7.35), (0, 0, 6.15))           # a crescent: a circle, and the circle taken out of it
ARMS = 3
ARM: tuple[Circle, Circle] = ((7.0, -0.98, 9.35), (6.2, -2.4, 8.13))        # the right-hand one; the others are this one turned
WAKE: tuple[Circle, Circle] = ((6.06, -2.98, 9.94), (3.26, -1.72, 11.29))
BEND = 4.0                                              # the radius of the bend between the body and an arm's outer edge
UNDER = 0.6                                             # how far that bend's piece reaches in under both, so that no seam shows


@dataclass(frozen=True)
class Place:
    """How the symbol lies in the picture."""
    middle: tuple[float, float]                         # the body's and the hole's middle
    arms_lower: float                                   # how much lower the arms' middle is
    arms_tall: float                                    # how much higher than wide the arms are
    bends: bool                                         # whether the arms leave the body in a bend: it fits only while both are round and about one middle


WHOLE = Place((15.6, 15.12), 0.0, 1.0, True)
AS_THE_GAME = Place((15.73, 15.21), 0.33, 1.049, False)


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".") if abs(v) >= 0.0005 else "0"


def spot(p) -> str: return f"{n(p[0])} {n(p[1])}"


def grey(v: float) -> str: return "#" + f"{round(v * 255):02x}" * 3


def disc(c: Circle, fill: str) -> str: return f'<circle cx="{n(c[0])}" cy="{n(c[1])}" r="{n(c[2])}" fill="{fill}"/>'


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
    return f"A{n(circle[2])} {n(circle[2])} 0 {int(span > 180)} {int(clockwise)} {spot(end)}"


def crescent(shape: tuple[Circle, Circle], fill: str) -> str:
    """The first circle of SHAPE less the second: round the first from horn to horn on its far side, and back along the second."""
    whole, out = shape
    first, last = crossings(whole, out)
    return f'<path d="M{spot(first)}{arc(whole, first, last, True)}{arc(out, last, first, False)}Z" fill="{fill}"/>'


def bend(fill: str) -> str:
    """The small piece between the body and the arm's outer edge that makes their corner a bend: a circle of radius BEND that touches both from outside."""
    arm = ARM[0]
    grown = lambda c: (c[0], c[1], c[2] + BEND)
    x, y = crossings(grown(BODY), grown(arm))[0]
    towards = lambda c, r: (c[0] + (x - c[0]) * r / (c[2] + BEND), c[1] + (y - c[1]) * r / (c[2] + BEND))         # from C's middle towards the bend's, R far
    on_body, on_arm = towards(BODY, BODY[2]), towards(arm, arm[2])
    under_body, under_arm = towards(BODY, BODY[2] - UNDER), towards(arm, arm[2] - UNDER)
    return f'<path d="M{spot(on_body)}{arc((x, y, BEND), on_body, on_arm, True)}L{spot(under_arm)}L{spot(under_body)}Z" fill="{fill}"/>'


def draw(name: str, place: Place) -> None:
    turned = lambda part: "\n".join(f'<g transform="rotate({n(i * 360 / ARMS)})">{part}</g>' for i in range(ARMS))
    # One mask says how strong the colour is at each place, each part painted over the one before it, so no strength is ever laid on another.
    arms = f"{turned(crescent(WAKE, grey(WAKE_STRENGTH)))}\n{turned(crescent(ARM, grey(FULL)) + (bend(grey(FULL)) if place.bends else ''))}"
    middle = f"{disc(BODY, grey(FULL))}\n{disc(HOLE, grey(HOLE_STRENGTH))}\n{crescent(GLOW, grey(FULL))}"
    mask = (f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n'
            f'<g transform="translate({spot(place.middle)})">\n'
            f'<g transform="translate(0 {n(place.arms_lower)}) scale(1 {n(place.arms_tall)})">\n{arms}\n</g>\n{middle}\n</g>\n</mask>')
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("rift-inducer", WHOLE)
    draw("rift-inducer-as-the-game", AS_THE_GAME)
