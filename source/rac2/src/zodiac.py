"""python3 zodiac.py: Going Commando's symbol of the Zodiac, redrawn sharp: ../zodiac.svg (and zodiac-as-the-game.svg, see below).

Measured on the game's own 32 by 32 picture point by point; the units are that picture's, a point's middle at x + 0.5. What it shows: a SIGN, a star of three points
round an eye, such as stands for a star sign or on a seal; not the weapon and not its shot. It is one third, three times, turned round one middle, and each third is
its own mirror, so ONE half of ONE point with ONE stud is the whole of it:

  the eye      a round disc in a round ring, a gap between them
  the points   three, a third of a turn apart, one straight up. Each is a slim triangle with straight sides (28 degrees between them), its foot hollowed round the ring
               with the same gap again, and it is BROKEN near its end: a straight cut across, a narrow gap, and a loose tip beyond it that carries the two sides on
  the studs    six small plates, two at the foot of each point, one on each side. Longer than wide, their long sides along the point's middle line; the two corners
               that face the point are cut off straight, the two that face away are square

One strength, full: all 155 wholly covered points of the game's picture are 255 of 255; every weaker point lies on an edge or in a gap narrower than a point.

How sure: fitted by coverage as one sixth (the picture is the same after a third of a turn, and not squeezed: its ring is round), and then each point and each stud
again on its own. The three points have the same measures; the six studs have the same size, the same place beside their point and their cut corners towards it.

Drawn otherwise than measured, on purpose:
  the thirds   the game's three are only nearly a third apart: the upper point leans half a degree to the right (0.2 at its end), the lower right one hangs a degree
               and a half too low (0.4 at its end), the lower left one a degree (0.25). Here all three are one shape on one middle, and left is right's mirror
  the tips     the game's picture ends dead straight at columns 2 and 29, and there it cuts the two lower tips upright. Here they are whole, as long as the upper one:
               they reach 0.9 further to the sides than the game's
  the ends     each tip ends blunt, cut across, as the upper one does at the picture's upper edge (row 2). Carried on to a sharp end the sides would meet 2.7 further
               out, above the picture; whether the sign once had sharp ends the points cannot say
  the studs    their two corners towards the point are cut STRAIGHT, as all the sign's other corners are. That is the choice of two: the game's points fit
               round corners there (a radius of 1.45) equally well

zodiac.svg              the sign whole and regular, as above
zodiac-as-the-game.svg  the same with the two lower tips cut upright where the game's picture ends"""
from math import cos, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE, THIRDS = 32, 3
MIDDLE = (15.875, 18.9)
FULL, NONE = "#fff", "#000"

DISC = 2.13                                             # the eye's disc
RING_IN, RING_OUT = 3.4, 5.18                           # its ring

# One point, the one that stands straight up: ACROSS from its middle line, and OUT from the sign's middle along it.
FOOT = 6.5                                              # the hollow foot: a circle round the middle
MEET, SPREAD = 19.4, 0.25                               # how far out the two sides would meet, and how much each leaves the middle line for one step towards the middle
BREAK = (14.12, 14.9)                                   # where the point is cut across, and where its loose tip begins
END = 16.7                                              # where the tip ends

# A stud, the one on that point's right; its mirror is the one on the left.
STUD_NEAR, STUD_FAR = 4.05, 6.5                         # its side towards the point and its side away from it, across from the point's middle line
STUD_LOW, STUD_HIGH = 5.3, 8.95                         # its end towards the eye and its outer end, out from the middle
STUD_CUT = 1.0                                          # how much of each side the cut takes at the two corners that face the point

EDGE = (2.0, 30.0)                                      # the columns' edges where the game's picture ends: for zodiac-as-the-game.svg


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".") if abs(v) >= 0.0005 else "0"


def half(out: float) -> float:
    """Half a point's width, OUT from the middle."""
    return SPREAD * (MEET - out)


def placed(across: float, out: float, third: int) -> str:
    """A place of the upward point, on the point THIRD thirds of a turn on with the clock, in the picture's directions: right and down."""
    a = radians(360 / THIRDS * third)
    return f"{n(MIDDLE[0] + across * cos(a) + out * sin(a))} {n(MIDDLE[1] + across * sin(a) - out * cos(a))}"


def foot_corner() -> tuple[float, float]:
    """Where a point's right side meets its hollow foot: on the side's line and on the foot's circle."""
    a, b, c = 1 + SPREAD ** 2, -2 * SPREAD ** 2 * MEET, (SPREAD * MEET) ** 2 - FOOT ** 2
    out = (-b + sqrt(b * b - 4 * a * c)) / (2 * a)                                      # the outer of the two places: the other lies behind the middle
    return half(out), out


def point(third: int) -> str:
    """A point's body, from its foot to the cut, and its loose tip."""
    at = lambda across, out: placed(across, out, third)
    across, out = foot_corner()
    cut, tip = BREAK
    body = f"M{at(across, out)}A{n(FOOT)} {n(FOOT)} 0 0 0 {at(-across, out)}L{at(-half(cut), cut)}L{at(half(cut), cut)}Z"
    loose = f"M{at(half(tip), tip)}L{at(-half(tip), tip)}L{at(-half(END), END)}L{at(half(END), END)}Z"
    return body + loose


def stud(side: int, third: int) -> str:
    """One stud, on the point's right (SIDE 1) or left (-1); its outline runs from the far low corner round by the two cut corners that face the point."""
    at = lambda across, out: placed(side * across, out, third)
    return (f"M{at(STUD_FAR, STUD_LOW)}L{at(STUD_NEAR + STUD_CUT, STUD_LOW)}L{at(STUD_NEAR, STUD_LOW + STUD_CUT)}"
            f"L{at(STUD_NEAR, STUD_HIGH - STUD_CUT)}L{at(STUD_NEAR + STUD_CUT, STUD_HIGH)}L{at(STUD_FAR, STUD_HIGH)}Z")


def circle(radius: float, fill: str) -> str: return f'<circle cx="{n(MIDDLE[0])}" cy="{n(MIDDLE[1])}" r="{n(radius)}" fill="{fill}"/>'


def draw(name: str, cut_at_edge: bool = False) -> None:
    star = "".join(point(k) + stud(1, k) + stud(-1, k) for k in range(THIRDS))
    parts = [circle(RING_OUT, FULL), circle(RING_IN, NONE), circle(DISC, FULL), f'<path d="{star}" fill="{FULL}"/>']
    if cut_at_edge:
        parts += [f'<rect x="0" y="0" width="{n(EDGE[0])}" height="{SIZE}" fill="{NONE}"/>',
                  f'<rect x="{n(EDGE[1])}" y="0" width="{n(SIZE - EDGE[1])}" height="{SIZE}" fill="{NONE}"/>']
    # One mask says how strong the colour is at each place, as in the other glyphs: here full or nothing.
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n' + "\n".join(parts) + "\n</mask>"
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("zodiac")
    draw("zodiac-as-the-game", cut_at_edge=True)
