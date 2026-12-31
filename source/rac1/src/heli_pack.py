"""python3 heli_pack.py: the first Ratchet & Clank's symbol of the Heli-Pack, redrawn sharp: ../heli-pack.svg (and heli-pack-as-the-game.svg, see below).

Measured on the game's own 32 by 32 picture point by point (these are its units; a point's middle is at x + 0.5). What it shows: the PROPELLER of Clank's rotor pack, seen
from the front:

  the hub      a round ring, 6.2 outside and 3.15 inside, with a round, empty hole
  the blades   three, one straight down and two up to the sides. Each is even about its own middle line: a round end, and from it two straight sides that run together
               towards the hub, 15 degrees each; no side bulges more than the other
  the corners  between a blade and the hub, a little round

One strength, full: the points inside are 91 to 100 of 100, the rest of that is the picture's packing; all weaker points lie on an edge.

The game's three blades are one shape, but not equally long: the upper two reach 17.7 and 18 from the hub's middle and the lower one 15.2, and the upper two are lifted by 3 and
5.5 degrees, so that the propeller fills the tile. It is no squeeze: hub and hole are round.

heli-pack.svg              the three blades the same, a third of a turn apart, as a thing that spins must be; its surface as large as the game's, in the height that the game's takes
heli-pack-as-the-game.svg  the blades as long and as lifted as the game has them, each for itself"""
from math import cos, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32

HUB, HOLE = 6.2, 3.15                                   # the ring's outer and inner radius
TAPER = 15.4                                            # how much each side of a blade leans towards its middle line, in degrees
CORNER = 1.2                                            # the radius of the corner between a blade and the hub

# A blade: its direction, clockwise from straight up; how far out its round end's middle lies, and how far beside the line through the hub's middle; the end's radius.
REGULAR = [(turn, 12.95, 0.0, 4.05) for turn in (60, 180, 300)]
AS_THE_GAME = [(57.9, 13.89, -0.23, 4.09), (181.2, 11.36, -0.13, 3.84), (302.65, 13.46, 0.66, 4.24)]


def number(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".") if abs(v) >= 0.0005 else "0"


def blade(direction: float, out: float, beside: float, end: float):
    """One blade's six places in the picture's directions (right and down from the hub's middle), clockwise: where the first corner touches the hub's rim and the blade's
    side, where that side touches the round end, and the same three on the way back."""
    a, lean = radians(direction), radians(TAPER)
    halves = []
    for side in (-1, 1):                                # seen outwards along the blade: its left side, its right side
        normal, along = (-sin(lean), side * cos(lean)), (cos(lean), side * sin(lean))
        far = out * normal[0] + beside * normal[1] + end            # the side's distance from the hub's middle
        run = sqrt((HUB + CORNER) ** 2 - (far + CORNER) ** 2)       # how far along the side the corner's middle lies
        middle = [(far + CORNER) * n + run * t for n, t in zip(normal, along)]
        halves.append([[v * HUB / (HUB + CORNER) for v in middle],
                       [far * n + run * t for n, t in zip(normal, along)],
                       [out + end * normal[0], beside + end * normal[1]]])
    left, right = halves
    return [(u * sin(a) + v * cos(a), -u * cos(a) + v * sin(a)) for u, v in left + right[::-1]]


def outline(blades) -> str:
    d, first = "", ""
    for one in blades:
        rim, side, end, end_back, side_back, rim_back = (" ".join(map(number, p)) for p in blade(*one))
        corner, tip = f"A{number(CORNER)} {number(CORNER)} 0 0 0 ", f"A{number(one[3])} {number(one[3])} 0 1 1 "
        d += f"A{number(HUB)} {number(HUB)} 0 0 1 {rim}" if d else f"M{rim}"
        first = first or rim
        d += f"{corner}{side}L{end}{tip}{end_back}L{side_back}{corner}{rim_back}"
    return f"{d}A{number(HUB)} {number(HUB)} 0 0 1 {first}Z"


def draw(name: str, middle, blades) -> None:
    # One mask says how strong the colour is at each place, as in the other glyphs: here full or nothing.
    mask = (f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n'
            f'<g transform="translate({number(middle[0])} {number(middle[1])})">\n'
            f'<path d="{outline(blades)}" fill="#ffffff"/>\n<circle r="{number(HOLE)}" fill="#000000"/>\n</g>\n</mask>')
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("heli-pack", (16, 13.45), REGULAR)
    draw("heli-pack-as-the-game", (15.51, 15.3), AS_THE_GAME)
