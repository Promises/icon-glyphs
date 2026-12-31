"""python3 swingshot.py: Going Commando's symbol of the Swingshot, redrawn sharp: ../swingshot.svg (and swingshot-as-the-game.svg, see below).

Measured on the game's own 32 by 32 picture point by point (these are its units; a point's middle is at x + 0.5). What it shows: the grappling HOOK that the gadget
shoots, on its chain, which runs to the lower right:

  the hook     open at the lower left. A crescent: each side is a large circle on the left that goes over into a smaller one on the right (outside 11.7 and 8.5 points,
               inside 5 and opening out towards the point), set off against each other: a sharp point on the left, thickest (6.5 points) over the top on the
               right, 4 at the neck
  the sleeve   that holds it: a broad piece on a slant of 45 degrees, 8.2 points wide at the hook and 5.7 at the chain, both ends cut square, the corners round. The
               hook's inner side runs straight out into the sleeve's upper end; at its back there is a corner, the neck. One piece with the hook, no gap between them
  the chain    links on the same axis: bars 6.7 long and 3.1 wide with round corners, 1.8 apart. The game shows one whole and the corner of the next, which its picture
               cuts off. The gap between the sleeve and the first is narrower, 1.1

One strength, full. Inside, the game's points have 240 of 255 and along the edge a rim of 255, one point wide: that is the picture's sharpening and no second part.
The picture is not squeezed: the slant is 45 degrees, and round shapes lie on the points as well as any squeezed ones
(3 per cent narrower fits the same, 3 per cent wider or 6 narrower fits worse).

swingshot.svg              with the second link whole; all of it smaller for that, so that it stands inside the picture, on its middle
swingshot-as-the-game.svg  the game's size and place; the picture's edge cuts the second link
The whole one was chosen when the set was seen together: both are kept.

Drawn otherwise than measured: the point is sharp and about one point longer (the game's ends blunt, about one point wide, but too soft to say); the edges are soft in the game,
over two to three points, and are drawn where they have half their strength. Read and not measured: that the second link is as long as the first."""
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32

GAME = dict(
    # The hook. Each side is a row of circles that touch each other from inside, so that one goes over into the next: the first one's middle and radius, then for each
    # further one the place where it touches the one before (degrees from the right, upwards) and its radius.
    back=(15.06, 14.24, 11.65), back_bends=((124, 10.0), (105.5, 8.45)),              # the outer side, from the point to the neck
    throat=(12.17, 14.02, 5.06), throat_bends=((133, 7.0), (148, 17.0)),              # the inner side, from the sleeve to the point
    # The sleeve, on the slant of 45 degrees that the chain has too: how far their axis lies to the lower left of the picture's diagonal; the sleeve's end along it; half
    # its width at the hook and at the chain; its corners' radius
    axis=0.61, sleeve=34.3, half=(4.11, 2.83), corner=1.2,
    neck=1.0,                                                                      # the round corner between the hook's back and the sleeve
    links=(35.35, 6.7, 1.81), link_half=1.57, link_corner=0.85,                      # where the first link begins, a link's length, the gap to the next; half its width
)
LINKS = 2                                               # the picture's corner cuts the second one
MARGIN = 1.0                                            # how near the whole one comes to the picture's sides


def number(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".") if abs(v) >= 0.0005 else "0"


def slant(along: float, across: float):
    """A place on the chain's slant: how far along it from the picture's upper left corner, how far to the lower left of the diagonal."""
    return (along - across) / sqrt(2), (along + across) / sqrt(2)


def on(circle, angle: float): return circle[0] + circle[2] * cos(angle), circle[1] + circle[2] * sin(angle)


def towards(circle, p) -> float: return atan2(p[1] - circle[1], p[0] - circle[0])


def inside(circle, degrees: float, radius: float):
    """The circle of RADIUS that touches CIRCLE from inside (or, if it is the larger one, from outside) at the place that lies DEGREES from the right, upwards."""
    a = -radians(degrees)
    return circle[0] + (circle[2] - radius) * cos(a), circle[1] + (circle[2] - radius) * sin(a), radius


def meet(a, b, lower: bool):
    """Where two circles cross: the lower or the upper place."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = hypot(dx, dy)
    k = (d * d + a[2] ** 2 - b[2] ** 2) / (2 * d)
    h = sqrt(a[2] ** 2 - k * k)
    places = [(a[0] + (k * dx + s * h * dy) / d, a[1] + (k * dy - s * h * dx) / d) for s in (1, -1)]
    return (max if lower else min)(places, key=lambda p: p[1])


def arc(circle, start: float, end: float, clockwise: bool = True):
    turn = (end - start) % (2 * pi) if clockwise else -((start - end) % (2 * pi))
    return circle, start, turn


def corner(before, p, after, radius: float):
    """The round corner at P, clockwise."""
    unit = lambda q: ((q[0] - p[0]) / hypot(q[0] - p[0], q[1] - p[1]), (q[1] - p[1]) / hypot(q[0] - p[0], q[1] - p[1]))
    (ax, ay), (bx, by) = unit(before), unit(after)
    half = atan2(abs(ax * by - ay * bx), ax * bx + ay * by) / 2
    mx, my = (ax + bx) / hypot(ax + bx, ay + by), (ay + by) / hypot(ax + bx, ay + by)
    circle = p[0] + mx * radius / sin(half), p[1] + my * radius / sin(half), radius
    return arc(circle, atan2(ax, -ay), atan2(-bx, by))


def hook(m) -> list:
    """The hook with its sleeve, one outline, clockwise from the point: arcs, with straight lines between them."""
    back, throat = [m["back"]], [m["throat"]]
    for row, bends in (back, m["back_bends"]), (throat, m["throat_bends"]):
        for degrees, radius in bends: row.append(inside(row[-1], degrees, radius))
    point, last = meet(back[0], throat[-1], True), back[-1]
    # The sleeve begins at the straight line that the throat runs out into, on the slant: it touches the small circle there.
    begin = (throat[0][0] + throat[0][1]) / sqrt(2) + throat[0][2]
    axis, end, (wide, narrow) = m["axis"], m["sleeve"], m["half"]
    corners = [slant(begin, axis - wide), slant(end, axis - narrow), slant(end, axis + narrow), slant(begin, axis + wide)]
    # The round corner at the neck touches the hook's back and the sleeve's upper side from outside.
    (px, py), (qx, qy), r = corners[0], corners[1], m["neck"]
    long = hypot(qx - px, qy - py)
    ux, uy = (qx - px) / long, (qy - py) / long
    fx, fy = px + uy * r - last[0], py - ux * r - last[1]
    b = fx * ux + fy * uy
    t = -b + sqrt(b * b - (fx * fx + fy * fy - (last[2] + r) ** 2))
    neck = last[0] + fx + t * ux, last[1] + fy + t * uy, r
    outer = [towards(back[0], point), *(-radians(a) for a, _ in m["back_bends"]), towards(last, neck)]
    inner = [pi / 4, *(-radians(a) for a, _ in m["throat_bends"]), towards(throat[-1], point)]
    return [*map(arc, back, outer, outer[1:]), arc(neck, towards(neck, last), atan2(ux, -uy), False),
            *(corner(corners[i - 1], corners[i], corners[(i + 1) % 4], m["corner"]) for i in (1, 2, 3)),
            *(arc(c, a, b, False) for c, a, b in zip(throat, inner, inner[1:]))]


def link(m, n: int) -> list:
    start, long, gap = m["links"]
    a, h, axis = start + n * (long + gap), m["link_half"], m["axis"]
    corners = [slant(a, axis - h), slant(a + long, axis - h), slant(a + long, axis + h), slant(a, axis + h)]
    return [corner(corners[i - 1], corners[i], corners[(i + 1) % 4], m["link_corner"]) for i in range(4)]


def path(arcs) -> str:
    d, last = "", None
    for circle, start, turn in arcs:
        at = lambda a: " ".join(map(number, on(circle, a)))
        if at(start) != last: d += ("L" if d else "M") + at(start)
        last, r = at(start + turn), number(circle[2])
        d += f"A{r} {r} 0 {int(abs(turn) > pi)} {int(turn > 0)} {last}"
    return d + "Z"


def write(name: str, m, links: int, place=(1, 0, 0)) -> None:
    k, dx, dy = place
    # One mask says how strong the colour is at each place, as in the other glyphs: here full or nothing.
    shapes = "\n".join(f'<path d="{path(s)}"/>' for s in [hook(m)] + [link(m, n) for n in range(links)])
    mask = (f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n'
            f'<g fill="#ffffff" transform="translate({number(dx)} {number(dy)}) scale({number(k)})">\n{shapes}\n</g>\n</mask>')
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


def whole_place(m, links: int):
    """The size and shift that bring the hook and all its links into the picture, MARGIN from its sides, on the picture's middle."""
    places = [on(c, a + turn * i / 60) for s in [hook(m)] + [link(m, n) for n in range(links)] for c, a, turn in s for i in range(61)]
    low, high = zip(*((min(v), max(v)) for v in zip(*places)))
    k = (SIZE - 2 * MARGIN) / max(h - l for l, h in zip(low, high))
    return k, *(SIZE / 2 - k * (l + h) / 2 for l, h in zip(low, high))


if __name__ == "__main__":
    write("swingshot", GAME, LINKS, whole_place(GAME, LINKS))
    write("swingshot-as-the-game", GAME, LINKS)
