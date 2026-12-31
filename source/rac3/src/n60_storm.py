"""python3 n60_storm.py: Up Your Arsenal's symbol of the N60 Storm, redrawn sharp: ../n60-storm.svg.

Measured on the game's own 32 by 32 picture point by point, and what is blurred there read with two pictures of the gun. All numbers are in the
symbol's units (0 to 32, a point's middle at x + 0.5, y downwards). It shows the gun's two barrels, side by side, pointing up and to the right, a collar at the
root of each, and behind them the body with the round ring at its back and the grip under it. Three strengths of the one colour, as the game's has them here:
FULL, MID (a barrel's lit side, its collar, the ring's inner wall) and WEAK (a barrel's dark side).

How it is built. One long BAR runs down to the right (x - y = BAR), the rim at the barrels' wide ends. A barrel is a four-cornered plate above it: L and E on the
bar, T and R on a line parallel to it (x - y = TOP), nearer to each other, as the barrel narrows. Its edges T-L and R-E are FULL lines; with the bar they frame it.
From the point C inside the plate three lines go out and part it in three faces: to the frame's inner corner at T, to its inner corner at R, and along the barrel
down to the bar. The face on the left is WEAK, the one below is MID, the wedge at the far end is FULL, as in the game's. Below the bar is the MID collar, framed all
round: the bar, a FULL left edge down from L, the body, and a level FULL RIM from the body to the corner where the bar meets the edge R-E, which runs on as far as
the rim's lower side. The second barrel begins where the first one ends (its L lies just above the first one's E), so the slit between them closes on the bar.

Painted in this order, so that nothing weak shows through anything stronger: WEAK, MID, FULL. No masks: the ring's opening is cut out of the body by walking it the
other way round; apart from that a weaker part only ever lies under FULL ones."""
from math import cos, hypot, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
FULL, MID, WEAK = 1.0, 0.50, 0.30           # the game's own strengths in this symbol (its points read 0.99, 0.50 to 0.51, 0.30)

BAR, TOP = 2.8, 17.5                        # x - y of the bar's middle line, and of the line the barrels end on at the upper right
BAR_WIDE, EDGE_WIDE, RIM_WIDE = 1.4, 1.2, 0.8     # how wide the bar is, a barrel's edges, and a collar's rim
LEAN = 0.30                                 # how far a barrel's left edge goes to the left for each unit down

# A barrel. L, E: the y of its two corners on the bar. T, R: the y of its two corners on the top line. C: where its three faces meet.
# EDGE: the x of its left edge's outer side at the height of L, and how far down that edge is drawn (the body hides its end).
# COLLAR: the body's edge under its collar is one straight line from this point (under the left edge) to where the collar's rim begins. RIM: the x of that place.
BARRELS = [
    dict(L=6.61, E=14.6, T=0.63, R=6.2, C=(17.6, 6.65), EDGE=(9.2, 14.0), COLLAR=(8.4, 12.6), RIM=11.4),
    dict(L=14.5, E=22.25, T=7.97, R=13.6, C=(24.9, 13.65), EDGE=(17.15, 21.6), COLLAR=(16.2, 20.1), RIM=18.9),
]

# The body, clockwise. NUB: the nub at the back and the step up to the barrels. The front is two straight edges: the gun's underside, from the lower side of the
# second collar's rim (it lies on the line through these two points) back to the grip, and the grip's front, upright. GRIP_FOOT: the foot's other corner.
NUB = [(0.87, 14.67), (1.95, 14.67), (2.25, 15.2), (4.1, 15.2), (5.05, 13.4), (7.3, 13.4)]
UNDERSIDE = [(20.5, 23.77), (16.7, 26.55)]
GRIP_FRONT, GRIP_FOOT = (16.7, 30.9), (12.5, 30.52)
# ... and the grip's back, one round bend from its foot up to the body's straight back, where it arrives upright: a smooth line through these.
BACK = [GRIP_FOOT, (9.6, 29.4), (6.5, 27.5), (4.0, 25.0), (2.5, 22.5), (1.5, 20.0), (0.88, 17.3)]
# The round ring at the gun's back, seen at a slant: its opening is one oval (its middle, its half axes, how far it is turned), fitted to the points. The second
# barrel's left edge lies over its right end. WALL: the ring's inner wall shows (MID) along the top: what the same oval, moved by this much, leaves of it.
EYE, EYE_HALF, EYE_TURN, WALL = (13.0, 18.88), (5.28, 3.0), -37.5, (-0.4, 0.75)


def on_bar(y): return (y + BAR, y)
def on_top(y): return (y + TOP, y)
def level(y): return ((0, y), (1, y))


def cross(a, b, c, d):
    """Where the line through A and B meets the line through C and D."""
    (ax, ay), (bx, by), (cx, cy), (dx, dy) = a, b, c, d
    t = ((cx - ax) * (dy - cy) - (cy - ay) * (dx - cx)) / ((bx - ax) * (dy - cy) - (by - ay) * (dx - cx))
    return (ax + (bx - ax) * t, ay + (by - ay) * t)


def moved(a, b, by):
    """The line from A to B moved BY to its right hand side as one walks it on the screen (the inside of a shape that is walked clockwise)."""
    n = hypot(b[0] - a[0], b[1] - a[1])
    nx, ny = -(b[1] - a[1]) / n * by, (b[0] - a[0]) / n * by
    return (a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny)


def left_edge(one):
    """A barrel's left edge: its outer side, as two points."""
    x, to = one["EDGE"]
    return (x, one["L"]), (x - LEAN * (to - one["L"]), to)


def rim(one):
    """The upper and the lower side (y) of a collar's rim: its upper side is level with where the bar's lower side meets the edge R-E's inner side."""
    l, e, r = on_bar(one["L"]), on_bar(one["E"]), on_top(one["R"])
    y = cross(*moved(l, e, BAR_WIDE / 2), *moved(r, e, EDGE_WIDE))[1]
    return y, y + RIM_WIDE


def barrel(one):
    """One barrel's parts, its collar with them: lists of polygons, weak, mid and full."""
    l, e, t, r, c = on_bar(one["L"]), on_bar(one["E"]), on_top(one["T"]), on_top(one["R"]), one["C"]
    bar, top, half = (l, e), (t, r), EDGE_WIDE / 2
    left_mid, left_in = moved(l, t, half), moved(l, t, EDGE_WIDE)                       # the edge T-L: its middle line and its inner side
    right_mid, right_in = moved(r, e, half), moved(r, e, EDGE_WIDE)                     # the edge R-E, the same
    t_in, r_in = cross(*left_in, *top), cross(*right_in, *top)                          # the frame's inner corners at T and at R
    m = cross(c, (c[0] - 1, c[1] + 1), *bar)                                            # where the line from C along the barrel reaches the bar
    edge = left_edge(one)
    edge_mid, edge_in = moved(edge[1], edge[0], half), moved(edge[1], edge[0], EDGE_WIDE)
    corner = cross(*edge, l, t)                                                         # the outer corner at L, where the left edge meets the edge T-L
    upper, lower = rim(one)
    middle = level((upper + lower) / 2)

    weak = [[cross(*left_mid, *bar), cross(*left_mid, *top), t_in, c, m]]                                       # the face on the left
    mid = [[m, c, t_in, r_in, cross(*right_mid, *bar)],                                                         # the face below
           [cross(*edge_mid, *bar), cross(*right_mid, *bar), cross(*right_mid, *middle), cross(*edge_mid, *middle)]]                            # the collar
    full = [[t_in, r_in, c],                                                                                    # the wedge at the far end
            [corner, t, t_in, cross(*left_in, *bar)],                                                           # the edge T-L
            [r, cross(r, e, *level(lower)), cross(*right_in, *level(lower)), r_in],                             # the edge R-E
            [corner, cross(*edge_in, *bar), edge_in[0], edge[1]],                                               # the left edge, from the edge T-L down
            [(one["RIM"], upper), cross(*right_mid, *level(upper)), cross(*right_mid, *level(lower)), (one["RIM"], lower)]]                     # the collar's rim
    return weak, mid, full


def the_bar():
    """The bar, from the first barrel's L to the last one's E: cut at the first by the edges that meet it there, ending at the last under the edge R-E."""
    first, last = BARRELS[0], BARRELS[-1]
    l, e = on_bar(first["L"]), on_bar(last["E"])
    upper, lower = moved(e, l, BAR_WIDE / 2), moved(l, e, BAR_WIDE / 2)
    end = moved(on_top(last["R"]), e, EDGE_WIDE / 2)
    return [cross(*upper, l, on_top(first["T"])), cross(*upper, *end), cross(*lower, *end), cross(*lower, *left_edge(first))]


def smooth(points, after) -> str:
    """A smooth line through POINTS (Catmull and Rom's), as the curves of an SVG path that goes on from the first of them. It leaves the first point straight
    towards the second, and arrives at the last as if AFTER were the next."""
    p = [points[0]] + list(points) + [after]
    out = ""
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
        out += f"C{b[0] + (c[0] - a[0]) / 6:.3f} {b[1] + (c[1] - a[1]) / 6:.3f} {c[0] - (d[0] - b[0]) / 6:.3f} {c[1] - (d[1] - b[1]) / 6:.3f} {c[0]:.3f} {c[1]:.3f}"
    return out


def path(polygons) -> str:
    """The polygons as one SVG path, each walked clockwise, so that where two lie over each other they add up and do not cancel."""
    clockwise = lambda q: q if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) > 0 else q[::-1]
    return "".join("M" + "L".join(f"{x:.3f} {y:.3f}" for x, y in clockwise(polygon)) + "Z" for polygon in polygons)


def oval(middle, line, clockwise: bool) -> str:
    """The ring's opening round MIDDLE as a path of its own, cut off straight at LINE (walked downwards; what lies left of it stays), walked either way."""
    (x, y), (a, b), turn = middle, EYE_HALF, radians(EYE_TURN)
    flat = [((px - x) * cos(turn) + (py - y) * sin(turn), (py - y) * cos(turn) - (px - x) * sin(turn)) for px, py in line]     # the line, as the oval lies
    (ux, uy), (vx, vy) = (flat[0][0] / a, flat[0][1] / b), ((flat[1][0] - flat[0][0]) / a, (flat[1][1] - flat[0][1]) / b)       # ... and with the oval a circle of 1
    p, q = (ux * vx + uy * vy) / (vx * vx + vy * vy), (ux * ux + uy * uy - 1) / (vx * vx + vy * vy)
    upper, lower = [(line[0][0] + t * (line[1][0] - line[0][0]), line[0][1] + t * (line[1][1] - line[0][1])) for t in (-p - sqrt(p * p - q), -p + sqrt(p * p - q))]
    first, last = (lower, upper) if clockwise else (upper, lower)
    return f"M{first[0]:.3f} {first[1]:.3f}A{a} {b} {EYE_TURN} 1 {int(clockwise)} {last[0]:.3f} {last[1]:.3f}Z"


def body() -> tuple[str, str]:
    """The body with the ring's opening cut out (walked the other way round, so that it cancels), and the ring's inner wall."""
    first, second = BARRELS
    middle = moved(*left_edge(second), -EDGE_WIDE / 2)                                  # the second barrel's left edge: body and opening end under it
    (upper, lower), (upper_2, lower_2) = rim(first), rim(second)
    under = (upper + lower) / 2                                                         # the body ends under the first collar's rim
    corners = (NUB + [first["COLLAR"], (first["RIM"], upper), (first["RIM"], under), cross(*middle, *level(under)), second["COLLAR"], (second["RIM"], upper_2),
                      (second["RIM"], lower_2), cross(*UNDERSIDE, *level(lower_2)), UNDERSIDE[1], GRIP_FRONT, GRIP_FOOT])
    upright = (BACK[-2][0], 2 * BACK[-1][1] - BACK[-2][1])                              # the point before the last, mirrored: so the bend arrives upright
    outline = "M" + "L".join(f"{x:.3f} {y:.3f}" for x, y in corners) + smooth(BACK, upright) + "Z"
    # What the moved oval has outside the first one is filled too, but lies under the body.
    return outline + oval(EYE, middle, False), oval(EYE, middle, True) + oval((EYE[0] + WALL[0], EYE[1] + WALL[1]), middle, False)


def draw(name: str) -> None:
    weak, mid, full = [], [], [the_bar()]
    for one in BARRELS:
        w, m, f = barrel(one)
        weak += w; mid += m; full += f
    gun, wall = body()
    layer = lambda d, strength: f'<path d="{d}" fill="currentColor" fill-rule="nonzero"' + (f' opacity="{strength}"' if strength < 1 else "") + "/>"
    # Each strength is one path, so that where two of its parts lie over each other it is not doubled.
    parts = [layer(path(weak), WEAK), layer(path(mid) + wall, MID), layer(path(full) + gun, FULL)]
    (HERE.parent / f"{name}.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n' + "\n".join(parts) + "\n</svg>\n")


if __name__ == "__main__":
    draw("n60-storm")
