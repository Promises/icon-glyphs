"""python3 seeker_gun.py: Going Commando's symbol of the Seeker Gun, redrawn sharp: ../seeker-gun.svg.

Measured on the game's own 32 by 32 picture point by point (these are its units; a point's middle is at x + 0.5). What it shows: a thing that points to the right,
the same above and below one level line (the AXIS): a head with an eye, a claw above it and one below, a block behind it and a rod with a ball before it.

  the claws    two crescents, one above and one below, each joined to the head by a neck. A crescent lies between two circles: a small one outside (radius 18)
               and a very large one inside (radius 55). Behind, its point is where the two circles cross. In front, the outer edge leaves its circle and runs
               straight on until it meets the inner one: a longer, slimmer point
  the necks    4.2 wide at their slimmest; each comes up into its claw in a hollow on either side: a long shallow one in front, a short deep bite behind
  the head     six-sided: a flat upright back, a flat upright front (the nose), and between them sides that slant towards the nose; the corners at the back round,
               the nose's two corners sharp
  the eye      a hole right through the head, an upright oval (5.3 wide, 5.9 high), nearer the head's back than its nose
  the block    behind the head and parted from it by a dark gap: ONE upright block, a little higher than wide
  the rod      a thin straight rod before the nose, parted from it by a dark gap, that ends in
  the ball     a round ball

One strength, full: every wholly covered point is 255 of 255 (a few 240, one step of the picture's sixteen: its storing, not a second strength). All weaker points
lie on an edge and are partly covered. The rod is such a line too: 0.87 wide across two rows of points (80 and 130 of 255), not two lines and not a weaker shade.

The picture is not squeezed: the ball measures round (an oval as upright as the eye fits it twice as badly), and the picture fills its square's width only (28 wide,
26 high). The eye is upright of itself.

Drawn otherwise than measured, on purpose:
  the halves   the lower half is the upper one's mirror picture exactly, about y 16.2 (the game's picture is most nearly its own mirror picture there, and not
               about 16). The game's halves differ in two places: its upper claw's outer edge stands up to 0.5 further out than the lower one's between x 10
               and 17, and its lower claw's front lies about 0.2 further out than the upper one's between x 20 and 23. Here both claws have the mean
  the claws    the game's square cuts their back points off at x 2, where they are still 0.4 high; here they run out to where the circles cross, at x 1.3.
               Two true circles stand for edges that measure within 0.15 of them
  the ball     the game's square cuts 0.1 off its right side; here it is whole
  the rod      its middle measures 0.1 above the axis; here it lies on it"""
from math import hypot, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
AXIS = 16.2                                             # the level line that the sign is mirrored about: all that follows is given as x and how far ABOVE this line

# A claw is a crescent between two circles; each is given as x of its middle, how far BELOW the axis its middle lies, and its radius.
OUTER_CIRCLE = (14.0, 5.1, 18.0)
INNER_CIRCLE = (15.7, 45.4, 55.0)
OUTER_LEAVES = 23.25                                    # from here forward the outer edge leaves its circle and runs straight on, to the inner circle: the front point
INNER_FROM, INNER_TO = 4.5, 22.5                        # between these the inner edge leaves its circle: there the neck comes up into the claw

NOSE = (18.7, 2.1)                                      # the upper corner of the head's flat front
# A smooth line goes through these places. From the nose's corner back along the head's slanting side, round the neck's front hollow and out to the inner circle.
HOLLOW_FRONT = [(15.2, 3.75), (12.95, 4.65), (12.55, 5.75), (12.65, 6.85), (13.65, 7.85), (15.5, 8.6), (17.6, 9.0), (20.0, 9.18)]
# ... and from the inner circle round the neck's back hollow and down the head's back; the last place is where that back has become upright.
HOLLOW_BACK = [(5.5, 8.3), (6.5, 7.8), (7.65, 6.7), (8.4, 5.4), (7.65, 4.2), (6.3, 3.3), (5.75, 2.3), (5.68, 1.2)]

EYE = (10.05, 2.65, 2.95)                               # the hole in the head: x of its middle (on the axis), half its width, half its height
BLOCK = (2.05, 4.9, 1.72)                               # the block behind the head: from x, to x, half its height
ROD = (20.2, 0.87)                                      # the rod before the nose: where it begins, how wide it is; it ends in the ball
BALL = (28.35, 1.75)                                    # x of its middle (on the axis), its radius


def number(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".") if abs(v) >= 0.0005 else "0"


def spot(p) -> str: return f"{number(p[0])} {number(p[1])}"


def above(points): return [(x, AXIS - up) for x, up in points]


def below(points): return [(x, AXIS + up) for x, up in points]


def on(circle, x: float) -> float:
    """How far above the axis CIRCLE's upper side is at X."""
    return sqrt(circle[2] ** 2 - (x - circle[0]) ** 2) - circle[1]


def along(circle, start: float, end: float, step: float):
    """Places on CIRCLE from x START to x END, both included, about STEP apart."""
    count = max(1, round(abs(end - start) / step))
    return [(x, on(circle, x)) for x in (start + (end - start) * k / count for k in range(count + 1))]


def crossing(higher, lower, inside: float, outside: float) -> tuple[float, float]:
    """Where the line HIGHER (how far above the axis it is at x), which is the higher of the two at x INSIDE, comes down on the circle LOWER, towards x OUTSIDE."""
    for _ in range(50):
        x = (inside + outside) / 2
        if higher(x) > on(lower, x): inside = x
        else: outside = x
    return inside, on(lower, inside)


def back_point() -> tuple[float, float]:
    """The claw's back point: where its two circles cross."""
    return crossing(lambda x: on(OUTER_CIRCLE, x), INNER_CIRCLE, INNER_FROM, OUTER_CIRCLE[0] - OUTER_CIRCLE[2] + 0.001)


def front_point() -> tuple[float, float]:
    """The claw's front point: where the straight line that the outer edge runs out in meets the inner circle."""
    x, radius = OUTER_LEAVES - OUTER_CIRCLE[0], OUTER_CIRCLE[2]
    start, fall = on(OUTER_CIRCLE, OUTER_LEAVES), x / sqrt(radius * radius - x * x)
    return crossing(lambda x: start - fall * (x - OUTER_LEAVES), INNER_CIRCLE, OUTER_LEAVES, INNER_CIRCLE[0] + INNER_CIRCLE[2] - 0.001)


def bends(points):
    """The line through POINTS that bends most evenly (a cubic spline over the distance between them), as Bezier curves: four places each."""
    n = len(points)
    reach = [hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(points, points[1:])]
    slopes = []
    for k in (0, 1):                                    # its direction at each point, for x and for y: three neighbours in each row, solved from the top down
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
    return [((ax, ay), (ax + slopes[0][i] * r / 3, ay + slopes[1][i] * r / 3), (bx - slopes[0][i + 1] * r / 3, by - slopes[1][i + 1] * r / 3), (bx, by))
            for i, (r, (ax, ay), (bx, by)) in enumerate(zip(reach, points, points[1:]))]


def pieces():
    """The large shape's outline, clockwise from the nose's upper corner: runs of places, each with the radius of the circle that it lies on, or with none for a
    smooth line through its places. Straight lines join runs that do not meet (the front point's outer side) and close the shape (the flat nose)."""
    front, back = front_point(), back_point()
    inner_front = [NOSE] + HOLLOW_FRONT + along(INNER_CIRCLE, INNER_TO, front[0], 2.0)
    outer = along(OUTER_CIRCLE, OUTER_LEAVES, back[0], 0.5)[:-1] + [back]
    inner_back = along(INNER_CIRCLE, back[0], INNER_FROM, 2.0) + HOLLOW_BACK
    return [(above(inner_front), None), (above(outer), OUTER_CIRCLE[2]), (above(inner_back) + below(inner_back)[::-1], None),
            (below(outer)[::-1], OUTER_CIRCLE[2]), (below(inner_front)[::-1], None)]


def outline() -> str:
    d, at = "", None
    for run, radius in pieces():
        if spot(run[0]) != at: d += ("L" if d else "M") + spot(run[0])
        at = spot(run[-1])
        if radius: d += f"A{number(radius)} {number(radius)} 0 0 0 {spot(run[-1])}"
        else: d += "".join(f"C{spot(b)} {spot(c)} {spot(e)}" for _, b, c, e in bends(run))
    return d + "Z"


def draw(name: str) -> None:
    n = number
    parts = "\n".join([
        f'<path d="{outline()}" fill="#fff"/>',
        f'<ellipse cx="{n(EYE[0])}" cy="{n(AXIS)}" rx="{n(EYE[1])}" ry="{n(EYE[2])}" fill="#000"/>',
        f'<rect x="{n(BLOCK[0])}" y="{n(AXIS - BLOCK[2])}" width="{n(BLOCK[1] - BLOCK[0])}" height="{n(2 * BLOCK[2])}" fill="#fff"/>',
        f'<rect x="{n(ROD[0])}" y="{n(AXIS - ROD[1] / 2)}" width="{n(BALL[0] - ROD[0])}" height="{n(ROD[1])}" fill="#fff"/>',
        f'<circle cx="{n(BALL[0])}" cy="{n(AXIS)}" r="{n(BALL[1])}" fill="#fff"/>'])
    # One mask says how strong the colour is at each place, as in the other glyphs: here full or nothing.
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("seeker-gun")
