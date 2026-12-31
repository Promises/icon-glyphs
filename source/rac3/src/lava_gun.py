"""python3 lava_gun.py: Up Your Arsenal's symbol of the Lava Gun, redrawn sharp: ../lava-gun.svg.
(The Liquid Nitrogen Gun, its highest level, has the same symbol.)

Measured on the game's own 32 by 32 picture point by point (these are its units, 0 to 32; a point's middle is at x + 0.5). What it shows: a VOLCANO that erupts.

  the mountain  full strength; two sides down to a broad foot, the left corner a little lower than the right one; the underside is a piece of one true circle
  the rim       full strength; the mountain's top, an oval seen a little from above, and in it the crater's mouth, a smaller one. Its near edge shows on top of the two humps
                that stand between the streams, a broad one and a narrow one
  the lava      the weakest strength; it fills the mouth and runs over the near edge in three streams. The left one bends out along the mountain's side; the middle one is a short
                spike; the right one is wide at the top, narrow half way down, broad again below and runs out along the side
  the smoke     the middle strength, the same everywhere: one solid column out of the middle of the mouth, so that lava shows on both sides of it, and over it five round puffs
                that run together towards the upper left
  the drops     full strength; seven drops of lava, three thrown out to the left and four to the right, their tails towards the crater

Three strengths, as the game's has where a point is wholly covered: 1, 0.60 and 0.31.

THE CRATER'S ROUND RIM IS HENNING'S CHOICE (2026-12-30, one of three) and is not in the game's points: there the mountain is seen flat from the side, with two pointed lips, and
the smoke ends on a level line just above the lava.

Drawn otherwise than measured besides, on purpose:
  the column    the game's has blurred points (0.3 to 0.5) at its left, between the puffs and the crater's left lip, as of a thin wisp beside it; here it is one, and they are left out
  the sides     the game's are straight (0.63 of a point outwards for each point down, on both sides); here they hang in by 0.12 in the middle, which is hardly seen
  the drops     the game's are blots of one to four points without a shape: their places and sizes are measured, that they are drops is a reading
  the streams   their edges are drawn flowing and their ends round; the right one's broad part reaches 0.5 less far to the left than the game's, and the narrow hump beside it
                stands about a point higher, up to the rim"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
FULL, SMOKE, LAVA = 1.0, 0.60, 0.31

# The mountain. Its underside is a true circle; a side runs from the rim, which it touches, down to that circle, hanging in by SIDE_BENDS in its middle.
UNDERSIDE = (16.0, 16.8, 15.2)                          # x, y of the circle's middle, its radius
FOOT_LEFT, FOOT_RIGHT = (4.35, 26.35), (28.95, 24.9)    # where a side aims: about where it meets the circle
SIDE_BENDS = 0.12
FOOT_ROUND = 0.7                                        # how far from the corner the foot's rounding begins

# The rim and the crater's mouth in it, each an oval: x, y of its middle, half its length, half its height.
RIM, MOUTH = (17.2, 14.95, 5.55, 1.4), (17.3, 15.0, 4.55, 0.92)

# The streams, each as its left edge downwards and its right edge upwards. Both begin inside the mouth or on its edge; an arc goes round the stream's end.
LEFT_STREAM = ([(12.79, 15.13), (13.1, 15.75), (13.38, 16.6), (13.45, 17.4), (13.15, 18.9), (12.35, 20.2), (11.2, 21.5), (10.2, 22.6), (9.25, 23.75)],
               [(9.6, 24.2), (10.9, 23.35), (12.2, 22.35), (13.25, 21.2), (14.0, 19.9), (14.4, 18.5), (14.6, 17.0), (14.8, 16.2), (15.3, 15.6)])
MID_STREAM = ([(16.4, 15.6), (16.85, 16.4), (17.13, 19.8), (17.15, 21.3)],
              [(17.62, 21.35), (17.95, 20.2), (18.4, 19.0), (18.9, 17.6), (19.2, 16.5), (19.45, 15.5)])
RIGHT_STREAM = ([(19.7, 15.5), (20.2, 17.1), (21.0, 18.95), (21.85, 20.35), (22.25, 21.7), (22.2, 22.9), (22.35, 23.9), (23.0, 24.85), (24.1, 25.75), (25.35, 26.7)],
                [(25.85, 26.3), (25.3, 25.2), (24.65, 24.0), (24.0, 22.6), (23.45, 21.05), (23.05, 19.4), (22.7, 17.8), (22.25, 16.5), (21.95, 15.6), (21.85, 15.0)])

# The smoke: round puffs that run together (x, y, radius), and the column under them: down its right side, round its foot in the mouth and up its left side.
PUFFS = [(8.42, 5.41, 3.88), (9.88, 3.12, 2.61), (13.74, 6.16, 3.37), (19.08, 8.18, 2.84), (12.89, 8.82, 2.4)]
COLUMN = [(21.26, 10.0), (20.55, 11.0), (20.1, 12.2), (20.0, 13.4), (20.1, 14.4), (19.75, 14.77), (18.7, 14.98), (17.15, 15.05), (15.6, 14.98), (14.55, 14.77),
          (14.2, 14.4), (14.2, 13.6), (13.75, 12.6), (12.85, 11.65), (11.69, 10.9)]
COLUMN_TO = 8.4                                         # how far up it goes among the puffs

# What is thrown out: drops of lava. x, y of the round head, its radius, which way it flies (degrees, clockwise from the right): the higher the steeper.
DROPS = [(10.4, 12.1, 0.85, -125), (6.15, 13.35, 1.17, -162), (8.35, 15.75, 0.88, 180),
         (23.2, 9.0, 1.17, -62), (24.15, 11.9, 1.08, -32), (27.4, 13.15, 1.17, -25), (26.65, 15.7, 0.88, 0)]
DROP_LONG = 1.8                                         # from the head's middle to the tail's point, in radii


def number(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def spot(p) -> str: return f"{number(p[0])} {number(p[1])}"


def grey(strength: float) -> str: return "#" + f"{round(strength * 255):02x}" * 3


def smooth(points) -> str:
    """The line through POINTS that bends most evenly (a cubic spline over the distance between them), as curves, for a path that stands at the first of them."""
    n = len(points)
    reach = [hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(points, points[1:])]
    slopes = []
    for k in (0, 1):                                        # its direction at each point, for x and for y: three neighbours in each row, solved from the top down
        step = [(b[k] - a[k]) / r for a, b, r in zip(points, points[1:], reach)]
        rows = [(0.0, 2.0, 1.0, 3 * step[0])]
        rows += [(reach[i], 2 * (reach[i - 1] + reach[i]), reach[i - 1], 3 * (reach[i] * step[i - 1] + reach[i - 1] * step[i])) for i in range(1, n - 1)]
        rows += [(1.0, 2.0, 0.0, 3 * step[-1])]
        after, value = [], []
        for before, here, then, total in rows:
            left = here - before * after[-1] if after else here
            value.append((total - (before * value[-1] if value else 0.0)) / left)
            after.append(then / left)
        for i in range(n - 2, -1, -1): value[i] -= after[i] * value[i + 1]
        slopes.append(value)
    out = ""
    for i, r in enumerate(reach):
        (ax, ay), (bx, by) = points[i], points[i + 1]
        out += (f"C{spot((ax + slopes[0][i] * r / 3, ay + slopes[1][i] * r / 3))} "
                f"{spot((bx - slopes[0][i + 1] * r / 3, by - slopes[1][i + 1] * r / 3))} {spot((bx, by))}")
    return out


def shape(runs, strength: float) -> str:
    """A closed shape round RUNS, each a list of points; a straight line joins one run's end to the next one's start where they are apart."""
    outline = "".join(f"L{spot(run[0])}" * (n > 0 and run[0] != runs[n - 1][-1]) + smooth(run) for n, run in enumerate(runs))
    return f'<path d="M{spot(runs[0][0])}{outline}Z" fill="{grey(strength)}"/>'


def disc(x: float, y: float, r: float, strength: float) -> str:
    return f'<circle cx="{number(x)}" cy="{number(y)}" r="{number(r)}" fill="{grey(strength)}"/>'


def oval(place, strength: float) -> str:
    x, y, a, b = map(number, place)
    return f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{grey(strength)}"/>'


def stream(down, up) -> str:
    """Down one edge of a stream, round its end with an arc that carries both edges on, and up the other."""
    (ax, ay), (bx, by) = down[-1], up[0]
    ways = [atan2(q[1] - p[1], q[0] - p[0]) for p, q in (down[-2:], up[:2])]
    turns = (ways[0] - ways[1]) % (2 * pi)                                          # how far the outline turns round the end: less than half round, as the edges draw together
    r = number(hypot(bx - ax, by - ay) / 2 / sin(turns / 2))
    return f'<path d="M{spot(down[0])}{smooth(down)}A{r} {r} 0 0 0 {spot(up[0])}{smooth(up)}Z" fill="{grey(LAVA)}"/>'


def touching(place, p) -> tuple[float, float]:
    """The upper one of the two places where a line from P touches the oval at PLACE."""
    x, y, a, b = place
    u, v = (p[0] - x) / a, (p[1] - y) / b                                           # the oval made a circle of radius 1
    d = u * u + v * v
    return min(((x + a * (u - s * v) / d, y + b * (v + s * u) / d) for s in (-sqrt(d - 1), sqrt(d - 1))), key=lambda q: q[1])


def mountain() -> str:
    """Up the left side, along the far side of the rim, down the right side, round the foot and back along the underside."""
    cx, cy, r = UNDERSIDE
    corners = []
    for foot, inwards in ((FOOT_LEFT, 1), (FOOT_RIGHT, -1)):
        top = touching(RIM, foot)
        d = hypot(top[0] - foot[0], top[1] - foot[1])
        ux, uy = (top[0] - foot[0]) / d, (top[1] - foot[1]) / d
        bend = ((foot[0] + top[0]) / 2 - uy * inwards * 2 * SIDE_BENDS, (foot[1] + top[1]) / 2 + ux * inwards * 2 * SIDE_BENDS)
        side = foot[0] + ux * FOOT_ROUND, foot[1] + uy * FOOT_ROUND                 # where the rounding leaves the side
        x = foot[0] + inwards * FOOT_ROUND
        nx, ny = (x - cx) / r, ((r * r - (x - cx) ** 2) ** 0.5) / r                 # ... and where it comes into the underside
        d = hypot(bend[0] - side[0], bend[1] - side[1])
        sx, sy = (bend[0] - side[0]) / d, (bend[1] - side[1]) / d                   # the side's own direction there
        far = (r - (side[0] - cx) * nx - (side[1] - cy) * ny) / (sx * nx + sy * ny)  # its line, run on until it meets the circle's tangent
        corners.append((top, side, bend, (side[0] + sx * far, side[1] + sy * far), (cx + nx * r, cy + ny * r)))
    (left_top, left, left_bend, left_foot, under_left), (right_top, right, right_bend, right_foot, under_right) = corners
    return (f'<path d="M{spot(left)}Q{spot(left_bend)} {spot(left_top)}A{number(RIM[2])} {number(RIM[3])} 0 0 1 {spot(right_top)}Q{spot(right_bend)} {spot(right)}'
            f'Q{spot(right_foot)} {spot(under_right)}A{number(r)} {number(r)} 0 0 1 {spot(under_left)}Q{spot(left_foot)} {spot(left)}Z" fill="{grey(FULL)}"/>')


def drop(x: float, y: float, r: float, way: float) -> str:
    """A drop that flies WAY: a round head in front, its sides drawn together behind it to a point."""
    f, s, t = cos(radians(way)), sin(radians(way)), 0.35
    at = lambda along, across: (x + (along * f - across * s) * r, y + (along * s + across * f) * r)
    return (f'<path d="M{spot(at(-t, -0.937))}A{number(r)} {number(r)} 0 1 1 {spot(at(-t, 0.937))}Q{spot(at(-1.3, 0.55))} {spot(at(-DROP_LONG, 0))}'
            f'Q{spot(at(-1.3, -0.55))} {spot(at(-t, -0.937))}Z" fill="{grey(FULL)}"/>')


def draw(name: str) -> None:
    column = shape([COLUMN, [(COLUMN[-1][0], COLUMN_TO), (COLUMN[0][0], COLUMN_TO)]], SMOKE)
    parts = [mountain(), oval(MOUTH, LAVA), *(stream(*edges) for edges in (LEFT_STREAM, MID_STREAM, RIGHT_STREAM)),
             *(disc(*puff, SMOKE) for puff in PUFFS), column, *(drop(*d) for d in DROPS)]
    # One mask says how strong the colour is at each place, so no strength is ever laid on another.
    mask = '<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n' + "\n".join(parts) + "\n</mask>"
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("lava-gun")
