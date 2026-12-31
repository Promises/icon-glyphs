"""python3 annihilator.py: Up Your Arsenal's symbol of the Annihilator, redrawn sharp: ../annihilator.svg.

Measured on the game's own 32 by 32 picture point by point (these are its units, 0 to 32; a point's middle is at x + 0.5). What it shows: a ROCKET that lies on
the picture's diagonal, its nose at the lower right, its fins at the upper left. Not a fireball: every line that crosses it (the nose's joint, both edges of the
bar, the ends of the groove and of the window) stands at right angles to the diagonal, as only a made thing's do, and its side fins are each other's mirror image
in the diagonal, point for point.

  the hull      full strength; its outline runs from a shoulder at the tail along the right side, round the nose and back along the lower left to the other shoulder
  the side fins full; two hooked blades, their tips at the picture's upper and left edge; a seam of the weaker strength parts each from the hull
  the mid fin   full; between the two shoulders, in a notch of the hull, with an empty slit on both its sides
  the gap       empty, a crescent along the right side: outside it the hull is left as a thin rim. A bar crosses it; what is beyond the bar is the window
  the groove    the same crescent on the lower left, but narrower, filled with the weaker strength and with no bar
  the joint     an empty straight slit across the whole nose

Two strengths, as the game's has where a point is wholly covered: 1 and 0.42."""
from math import hypot
from pathlib import Path

HERE = Path(__file__).resolve().parent
FULL, WEAK, NONE = 1.0, 0.42, 0.0

# Outlines are runs of points; a smooth line goes through each run, and there is a corner only where one run ends and the next begins.
SHOULDER, SHOULDER_LEFT, ROOT = (9.0, 5.0), (5.0, 9.0), (13.85, 13.85)           # the hull's two pointed shoulders; the notch's inner corner
HULL = [SHOULDER, (12.5, 4.95), (16.5, 5.45), (20.5, 6.23), (24.5, 7.65), (28.1, 9.8), (30.55, 12.95), (31.65, 16.5), (31.98, 20.5),
        (31.5, 24.4), (29.15, 29.15), (24.4, 31.5), (20.5, 31.95), (16.6, 31.55), (12.8, 30.2), (9.6, 27.45), (7.4, 23.6), (6.15, 20.0),
        (5.3, 16.5), (4.95, 12.5), SHOULDER_LEFT]
NOTCH = [SHOULDER, (10.75, 7.1), (12.35, 9.2), (13.4, 11.5), ROOT]                 # round the mid fin, on its upper side
NOTCH_LEFT = [SHOULDER_LEFT, (6.9, 10.3), (9.0, 11.9), (11.4, 13.2), ROOT]       # ... and on its lower side: not quite the mirror image, in the game's too

# The mid fin: its tip, its root, and its two sides between them, which keep the slit's width from the notch.
TIP, TIP_ROOT = (5.4, 5.45), (12.7, 12.7)
MID_FIN = [TIP, (8.2, 6.2), (10.35, 8.1), (11.85, 10.4), TIP_ROOT]
MID_FIN_LEFT = [TIP, (6.2, 7.9), (7.85, 9.8), (10.3, 11.5), TIP_ROOT]

# The side fin at the top; the one at the left is its mirror image. Its tip, the point it trails off in, and its heel at the seam.
HOOK, TRAIL, HEEL = (8.9, 0.0), (20.3, 5.15), (10.55, 4.0)
FIN = [[HOOK, (12.3, 0.62), (16.3, 2.33), TRAIL], [TRAIL, (17.4, 4.62), (14.2, 4.03), HEEL], [HEEL, (10.3, 2.0), HOOK]]
SEAM_OUT = (21.3, 6.5)                                 # where the seam comes out at the hull's side, under the fin's trailing point

# Lines across the rocket, at right angles to it: each is where x + y is the number.
BAR, BAR_IN = (43.95, 46.55), (5.0, 15.0)               # the bar's two edges; and from where to where it goes (x - y): both its ends lie inside the hull
JOINT = 51.57, 52.43
ENDS = 49.05                                    # the window and the groove both end here

GAP_TIP, GAP_RIM_END, GAP_BODY_END = (17.0, 7.65), 30.2, 26.3                     # the last two: the x at which the rim and the body meet the line at ENDS
GAP_RIM = [GAP_TIP, (20.5, 8.0), (24.3, 9.35), (27.5, 11.5), (29.3, 14.8), (GAP_RIM_END, ENDS - GAP_RIM_END)]
GAP_BODY = [GAP_TIP, (20.4, 9.38), (23.4, 11.72), (25.5, 15.0), (26.25, 18.9), (GAP_BODY_END, ENDS - GAP_BODY_END)]
GROOVE_TIP, GROOVE_RIM_END, GROOVE_BODY_END = (7.7, 17.0), 19.05, 21.3
GROOVE_RIM = [GROOVE_TIP, (8.3, 20.6), (9.75, 24.8), (12.6, 28.05), (15.9, 29.58), (GROOVE_RIM_END, ENDS - GROOVE_RIM_END)]
GROOVE_BODY = [GROOVE_TIP, (9.35, 20.4), (11.75, 24.05), (14.8, 26.55), (18.0, 27.55), (GROOVE_BODY_END, ENDS - GROOVE_BODY_END)]


def number(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def spot(p) -> str: return f"{number(p[0])} {number(p[1])}"


def grey(strength: float) -> str: return "#" + f"{round(strength * 255):02x}" * 3


def mirror(points): return [(y, x) for x, y in points]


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


def across(edges, between, strength: float) -> str:
    """A straight band at right angles to the rocket: x + y between the two EDGES, x - y BETWEEN the two others."""
    corners = [((s + d) / 2, (s - d) / 2) for s, d in ((edges[0], between[0]), (edges[0], between[1]), (edges[1], between[1]), (edges[1], between[0]))]
    return f'<path d="M{"L".join(spot(c) for c in corners)}Z" fill="{grey(strength)}"/>'


def seam(flip) -> str:
    """The weaker strip between a side fin and the hull, laid under both: what they leave of it is seen, from the fin's heel and the shoulder to its way out."""
    under = [HEEL, (14.0, 3.6), (17.4, 4.1), TRAIL, SEAM_OUT, (16.5, 6.2), (12.5, 5.6), (SHOULDER[0] + 0.6, SHOULDER[1] + 0.05)]
    return f'<path d="M{"L".join(spot(p) for p in flip(under))}Z" fill="{grey(WEAK)}"/>'


def draw(name: str) -> None:
    same = lambda points: points
    parts = [seam(same), seam(mirror),
             shape([HULL, NOTCH_LEFT, NOTCH[::-1]], FULL),
             shape([GAP_BODY, GAP_RIM[::-1]], NONE), across(BAR, BAR_IN, FULL),
             shape([GROOVE_BODY, GROOVE_RIM[::-1]], WEAK),
             across(JOINT, (-32, 32), NONE),
             *(shape([flip(run) for run in FIN], FULL) for flip in (same, mirror)),
             shape([MID_FIN, MID_FIN_LEFT[::-1]], FULL)]
    # One mask says how strong the colour is at each place, so no strength is ever laid on another.
    mask = '<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n' + "\n".join(parts) + "\n</mask>"
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("annihilator")
