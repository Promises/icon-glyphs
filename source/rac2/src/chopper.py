"""python3 chopper.py: Going Commando's symbol of the Chopper, redrawn sharp: ../chopper.svg (and chopper-as-the-game.svg, see below).

Measured on the game's own 32 by 32 picture point by point (these are its units; a point's middle is at x + 0.5). What it shows: the THROWING STAR that the weapon
throws, seen from the front. One blade, five times, a fifth of a turn apart:

  the hub      a round disc; its rim shows between the blades
  the blades   five, all bent the same way, with the clock. The BACK leaves the hub almost straight outwards and bows over to the point; the EDGE runs back from the
               point in one hollow curve to a HEEL, a corner that stands out over the hub; from the heel a short straight side goes down to the hub
  the holes    five, empty, on one circle in the hub; ovals, twice as long round the hub as they are wide. The hub is solid inside them

One strength, full: every wholly covered point is 255 of 255; all weaker points lie on an edge or in a hole and are half covered.

The game's star is squeezed: 0.923 times as wide as a round one, so that it fills a square of 28 by 28 to all four sides (a round five-pointed star is wider than
high). With that undone, the five blades lie on each other: the difference is half of what it is without.

chopper.svg              round, as a thing that spins must be; its surface as large as the game's, and the star's outermost points equally far from the picture's sides
chopper-as-the-game.svg  the same star squeezed and placed as the game has it

Drawn otherwise than measured: the points and heels are sharp and the two corners where a blade meets the hub are a little round; the picture is too coarse to say.
The game's points end blunter, one to two points wide. The holes lie exactly along their circle (the nearest fit turns them by 8 degrees)."""
from math import cos, hypot, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE, BLADES = 32, 5

# The star before it is placed: right and up from its middle, for the blade that points up; angles clockwise from straight up.
HUB = 6.58                                              # the hub's radius
BACK_FROM, SIDE_TO = -31.9, 0.4                         # where on the hub's rim the blade's back begins, and where the heel's side ends
POINT, HEEL = (0.28, 15.97), (1.61, 9.25)
BACK_BEND = ((-3.71, 10.76), (-3.67, 14.9))             # the two places that the back is drawn towards
EDGE_BEND = (-1.16, 11.34)                              # the one place that the hollow edge is drawn towards
BACK_CORNER, HEEL_CORNER = 1.4, 0.4                     # the radii of the two corners between a blade and the hub: at its back, and under its heel
HOLES_OUT, HOLES_AT = 3.52, 23.0                        # how far out the holes' middles lie, and how far round from the blade's own direction
HOLE = (1.6, 0.81)                                      # half a hole's length, round the hub, and half its width

SQUEEZE, GAME_MIDDLE = 0.923, (15.72, 17.17)            # the game's star: its width against its height, and where its middle lies


def number(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".") if abs(v) >= 0.0005 else "0"


def turned(p, blade: int):
    """A place of the upward blade, on another blade and in the picture's directions: right and down."""
    a = radians(360 / BLADES * blade)
    return p[0] * cos(a) + p[1] * sin(a), p[0] * sin(a) - p[1] * cos(a)


def on_rim(angle: float): return HUB * sin(radians(angle)), HUB * cos(radians(angle))


def mix(a, b, t: float): return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t


def rest_of(curve, t: float):
    """The Bezier curve from T on, and the direction it has there."""
    a, b, c, d = curve
    ab, bc, cd = mix(a, b, t), mix(b, c, t), mix(c, d, t)
    abc, bcd = mix(ab, bc, t), mix(bc, cd, t)
    long = hypot(bcd[0] - abc[0], bcd[1] - abc[1])
    return (mix(abc, bcd, t), bcd, cd, d), ((bcd[0] - abc[0]) / long, (bcd[1] - abc[1]) / long)


def corner(curve, side: int, radius: float):
    """The round corner between the hub and a curve that leaves its rim, on the curve's left (SIDE -1) or right (1): where it touches the rim, and the curve from where
    it touches that."""
    low, high = 0.0, 0.7
    for _ in range(50):
        t = (low + high) / 2
        rest, along = rest_of(curve, t)
        middle = rest[0][0] + side * along[1] * radius, rest[0][1] - side * along[0] * radius
        low, high = (t, high) if hypot(*middle) < HUB + radius else (low, t)
    return tuple(v * HUB / (HUB + radius) for v in middle), rest


def blade():
    """One blade: where its back's corner touches the hub's rim, the back, the edge (one bend given as Bezier's two), the heel's side seen from the hub, that one's corner."""
    back_foot, back = corner((on_rim(BACK_FROM), *BACK_BEND, POINT), -1, BACK_CORNER)
    edge = POINT, mix(POINT, EDGE_BEND, 2 / 3), mix(HEEL, EDGE_BEND, 2 / 3), HEEL
    start = on_rim(SIDE_TO)
    side_foot, side = corner((start, mix(start, HEEL, 1 / 3), mix(start, HEEL, 2 / 3), HEEL), 1, HEEL_CORNER)
    return back_foot, back, edge, side[0], side_foot


def outline() -> str:
    """The whole star's outline, clockwise."""
    d = ""
    for k in range(BLADES):
        at = lambda p: " ".join(map(number, turned(p, k)))
        arc = lambda radius, clockwise, to: f"A{number(radius)} {number(radius)} 0 0 {clockwise} {at(to)}"
        back_foot, back, edge, side_start, side_foot = blade()
        d += (f"{arc(HUB, 1, back_foot) if d else 'M' + at(back_foot)}{arc(BACK_CORNER, 0, back[0])}C{at(back[1])} {at(back[2])} {at(back[3])}"
              f"C{at(edge[1])} {at(edge[2])} {at(edge[3])}L{at(side_start)}{arc(HEEL_CORNER, 0, side_foot)}")
    first = " ".join(map(number, turned(blade()[0], 0)))
    return d + f"A{number(HUB)} {number(HUB)} 0 0 1 {first}Z"


def holes() -> str:
    one = f'<ellipse cy="{number(-HOLES_OUT)}" rx="{HOLE[0]}" ry="{HOLE[1]}" transform="rotate(%s)"/>'
    return "\n".join(one % number(HOLES_AT + 360 / BLADES * k) for k in range(BLADES))


def round_place():
    """The middle and the size of the round star: as large a surface as the game's, its outermost points equally far from the picture's sides."""
    size = sqrt(SQUEEZE)
    points = []
    for k in range(BLADES):
        _, back, *_ = blade()
        points += [turned(rest_of(back, t / 100)[0][0], k) for t in range(101)]
    middle = tuple(SIZE / 2 - size * (min(p[i] for p in points) + max(p[i] for p in points)) / 2 for i in (0, 1))
    return middle, (size, size)


def draw(name: str, middle, scale) -> None:
    # One mask says how strong the colour is at each place, as in the other glyphs: here full or nothing.
    mask = (f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n'
            f'<g transform="translate({number(middle[0])} {number(middle[1])}) scale({number(scale[0])} {number(scale[1])})">\n'
            f'<path d="{outline()}" fill="#ffffff"/>\n<g fill="#000000">\n{holes()}\n</g>\n</g>\n</mask>')
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("chopper", *round_place())
    draw("chopper-as-the-game", GAME_MIDDLE, (SQUEEZE, 1.0))
