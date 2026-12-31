"""python3 agents_of_doom.py: Up Your Arsenal's symbol of the Agents of Doom, redrawn sharp: ../agents-of-doom.svg.

Measured on the game's own 32 by 32 picture point by point (these are its units, 0 to 32; a point's middle is at x + 0.5). What it shows:
"a robot face", "with one big and one small eye". Its parts, each a named number below:

  the skull    a half circle on straight sides; its lower edge is the upper row of teeth
  the teeth    even and pointed, each side at 45 degrees: three whole ones, and at either end the half that the skull's side leaves
  the jaw      the lower jaw, whole and with no teeth of its own: a circle about the same height as the skull's but larger, cut level
  the eyes     each a true disc with a rim; the big one stands out over the skull's edge at the upper right
  the sockets  round each eye a band in which the skull is weak; only as far as the skull goes, so the big eye has none outside it
  the glass    in each rim, cut by one straight line: weak below it, stronger above it. Both lines fall towards the space between the eyes, as lids of an angry
               look do

Four strengths of the one colour, as the game's has here where a point is wholly covered: 1 (skull, jaw, rims), 0.79 (the small eye's upper glass), 0.70 (the big
eye's), 0.31 (the lower glass of both, and the sockets).

The rims are not of one width, by the points: each eye's glass sits lower than its rim's outer circle, so the rim is thickest above (the small eye's
1.95 above and 0.9 below, the big eye's 2.3 and 1.8).

Drawn otherwise than measured, on purpose:
  the teeth    the game's are steps of whole points, two points wide at the end; here they come to a point, which those steps allow
  the sides    the game's skull is up to a quarter of a point wider and narrower from row to row, and its corner at the far right ends in one whole point
               (x 28, y 20); here the sides are straight
  the socket   the big eye's runs on to the skull's edge at the lower right as it does at the top; in the game's it stops about a point short of it there (x 27, y 15)
  the rim      the small eye's has two weaker points on its right side (x 12, y 10 and 11: 0.79); here the rim is whole
  the jaw      the game's stands an eighth of a point over the picture's lower edge and is cut flat by it; here it is whole"""
from math import ceil, floor, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32

FULL, WEAK = 1.0, 0.31                                  # skull, jaw and rims; sockets and lower glass (the upper glass: see the eyes)

SKULL = (15.36, 17.0, 13.2)                             # x, y of the half circle's middle, its radius; below its middle the sides run straight down
JAW, JAW_TOP = (15.67, 16.75, 15.25), 23.0              # the jaw's circle, and the height at which it is cut level

# The teeth: a zigzag of even steps. NOTCH is the top of one notch between two teeth, TOOTH_WIDE how far it is from one notch to the next, TOOTH_LONG how far
# the points stand below the notches (half of TOOTH_WIDE: sides at 45 degrees).
NOTCH, TOOTH_WIDE, TOOTH_LONG = (5.5, 18.85), 7.0, 3.5

# An eye: the rim's outer circle, the glass's circle, the socket's circle (each x, y, radius); the upper glass's strength; two points on the line that cuts the glass.
BIG = {"rim": (22.02, 8.93, 7.80), "glass": (22.17, 9.17, 5.75), "socket": (22.03, 8.90, 9.12), "upper": 0.70, "line": ((17.5, 10.5), (24.95, 5.5))}
SMALL = {"rim": (9.85, 11.90, 3.85), "glass": (9.45, 12.43, 2.43), "socket": (9.80, 11.86, 5.00), "upper": 0.79, "line": ((8.5, 12.15), (10.5, 13.05))}


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def grey(strength: float) -> str: return "#" + f"{round(strength * 255):02x}" * 3


def disc(circle, strength: float) -> str: return f'<circle cx="{n(circle[0])}" cy="{n(circle[1])}" r="{n(circle[2])}" fill="{grey(strength)}"/>'


def outline(points) -> str: return "L".join(f"{n(x)} {n(y)}" for x, y in points)


def teeth(left: float, right: float) -> list[tuple[float, float]]:
    """The skull's lower edge from its right side to its left: the zigzag, cut off by the skull's sides."""
    half = TOOTH_WIDE / 2
    height = lambda x: NOTCH[1] + abs((x - NOTCH[0] + half) % TOOTH_WIDE - half) / half * TOOTH_LONG
    first, last = ceil((left - NOTCH[0]) / half), floor((right - NOTCH[0]) / half)
    corners = [NOTCH[0] + half * i for i in range(last, first - 1, -1)]
    return [(x, height(x)) for x in (right, *corners, left)]


def skull() -> str:
    x, y, r = SKULL
    return f'M{n(x - r)} {n(y)}A{n(r)} {n(r)} 0 0 1 {n(x + r)} {n(y)}L{outline(teeth(x - r, x + r))}Z'


def jaw() -> str:
    x, y, r = JAW
    half = sqrt(r * r - (JAW_TOP - y) ** 2)
    return f'M{n(x - half)} {n(JAW_TOP)}H{n(x + half)}A{n(r)} {n(r)} 0 0 1 {n(x - half)} {n(JAW_TOP)}Z'


def lower_glass(eye) -> str:
    """The part of the eye's glass below its line, as a piece of a circle."""
    (px, py), (qx, qy) = eye["line"]
    x, y, r = eye["glass"]
    dx, dy = qx - px, qy - py
    a, b, c = dx * dx + dy * dy, 2 * (dx * (px - x) + dy * (py - y)), (px - x) ** 2 + (py - y) ** 2 - r * r
    root = sqrt(b * b - 4 * a * c)
    (lx, ly), (rx, ry) = [(px + t * dx, py + t * dy) for t in ((-b - root) / (2 * a), (-b + root) / (2 * a))]
    larger = int((x - px) * -dy + (y - py) * dx > 0)                            # the circle's middle lies below the line: more than half is left
    return f'<path d="M{n(lx)} {n(ly)}L{n(rx)} {n(ry)}A{n(r)} {n(r)} 0 {larger} 1 {n(lx)} {n(ly)}Z" fill="{grey(WEAK)}"/>'


def eye_parts(eye) -> str: return disc(eye["rim"], FULL) + disc(eye["glass"], eye["upper"]) + lower_glass(eye)


def draw(name: str) -> None:
    # One mask says how strong the colour is at each place, each part painted over those behind it. So no strength is ever laid on another.
    behind = f'<path d="{skull()}" fill="{grey(FULL)}"/><path d="{jaw()}" fill="{grey(FULL)}"/>'
    sockets = f'<g clip-path="url(#skull)">{disc(SMALL["socket"], WEAK)}{disc(BIG["socket"], WEAK)}</g>'
    mask = (f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n{behind}\n{sockets}\n{eye_parts(SMALL)}\n{eye_parts(BIG)}\n</mask>')
    (HERE.parent / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs><clipPath id="skull"><path d="{skull()}"/></clipPath>\n'
        f'{mask}</defs>\n<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("agents-of-doom")
