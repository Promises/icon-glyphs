"""python3 lancer.py: Going Commando's symbol of the Lancer, redrawn sharp: ../lancer.svg.

Measured on the game's own 32 by 32 picture, point by point; the units are that picture's, a point's middle at x + 0.5. What it shows: a muzzle seen
straight from the front, or a cut gem. Everything has ONE strength, full, and everything is the same eighth turned round one middle. From the outside in:

  the ring     round, thin and closed
  the spokes   eight, straight above and every 45 degrees from there; each runs from the ring to a corner of the web
  the web      an eight sided plate, its corners on the spokes and its sides bowed out a little, with an eight pointed star cut out of it. The star's points lie on the spokes
               too and reach almost to the plate's corners, so what is left of the plate is eight darts, thick in the middle, that meet at the spokes' feet. A dart's inner
               end, its nose, between two of the star's points, is round
  the disc     round and solid, in the middle of the star; nothing touches it

This form was chosen from two: the darts' noses ROUND, as the game's points have them (they are blunt there), and not cut straight like a gem's faces.

Drawn otherwise than measured, on purpose:
  the eighths  the game's picture is only nearly regular: its spokes measure 1.7 to 2.1 wide, its ring is thicker in places, and the ring has a small lump outside, at the upper
               right. Here all eight are alike and the ring is even
  the points   the star's reach 9.97 as measured; here 9.8, so that what is left between a point and the plate's corners is about as wide as the ring
  the middle   the ring's and the web's measure 0.16 apart in height; here they are one
  the noses    the points show them blunt; that they are round, with one even bend, is a reading of points so blurred, and the one chosen"""
from math import asin, cos, hypot, pi, sin, tan
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
MIDDLE = (16.18, 16.08)
EIGHTHS = 8
EIGHTH, HALF = 2 * pi / EIGHTHS, pi / EIGHTHS               # the angle from spoke to spoke, and from a spoke to the middle of a dart
FULL, NONE = "#fff", "#000"

RING_OUT, RING_IN = 14.08, 13.0                             # the ring's outside and inside
SPOKE = 1.8                                                 # a spoke's width
CORNER, SIDE = 10.1, 9.45                                   # the web: how far out its corners lie, and the middles of its sides (9.33 if they were straight)
STAR_POINT = 9.8                                            # how far out the star's points lie
STAR_HOLLOW = 5.68                                          # how far out the straight sides of two points would meet between them, without the bend
BEND = 1.2                                                  # the radius of the bend there: a dart's nose
DISC = 4.85


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def at(turn: float, out: float) -> str:
    """The place OUT from the middle, TURN clockwise from straight above."""
    return f"{n(MIDDLE[0] + out * sin(turn))} {n(MIDDLE[1] - out * cos(turn))}"


def disc(radius: float, fill: str) -> str: return f'<circle cx="{n(MIDDLE[0])}" cy="{n(MIDDLE[1])}" r="{n(radius)}" fill="{fill}"/>'


def spokes() -> str:
    """Four bars from ring to ring; the web and its star are laid over their middles."""
    out = (RING_OUT + RING_IN) / 2
    d = "".join(f"M{at(i * EIGHTH, out)}L{at(i * EIGHTH + pi, out)}" for i in range(EIGHTHS // 2))
    return f'<path d="{d}" stroke="{FULL}" stroke-width="{n(SPOKE)}"/>'


def web() -> str:
    """The plate without its star: an arc from corner to corner, eight times."""
    half, high = CORNER * sin(HALF), SIDE - CORNER * cos(HALF)
    radius = (half ** 2 + high ** 2) / (2 * high)
    d = f"M{at(0, CORNER)}" + "".join(f"A{n(radius)} {n(radius)} 0 0 1 {at(i * EIGHTH, CORNER)}" for i in range(1, EIGHTHS + 1))
    return f'<path d="{d}Z" fill="{FULL}"/>'


def star() -> str:
    """What is cut out of the plate: straight from a point towards the hollow, round the dart's nose, straight to the next point."""
    along, across = STAR_POINT * cos(HALF) - STAR_HOLLOW, STAR_POINT * sin(HALF)        # from the hollow to a point, seen from the middle of a dart
    slant = asin(across / hypot(along, across))                                         # half the angle of the dart's nose
    leaves = BEND / tan(slant)                                                          # how far from the hollow the straight sides end
    x, y = STAR_HOLLOW + leaves * cos(slant), leaves * sin(slant)
    turn, out = asin(y / hypot(x, y)), hypot(x, y)                                      # where they end, seen from the middle of a dart: to either side, and how far out
    d = ""
    for i in range(EIGHTHS):
        dart = i * EIGHTH + HALF
        d += f"{'L' if d else 'M'}{at(i * EIGHTH, STAR_POINT)}L{at(dart - turn, out)}A{n(BEND)} {n(BEND)} 0 0 0 {at(dart + turn, out)}"
    return f'<path d="{d}Z" fill="{NONE}"/>'


def draw(name: str) -> None:
    # One mask says where there is colour, each layer over the one before.
    layers = "\n".join((disc(RING_OUT, FULL), disc(RING_IN, NONE), spokes(), web(), star(), disc(DISC, FULL)))
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n{layers}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("lancer")
