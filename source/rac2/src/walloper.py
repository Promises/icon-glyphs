"""python3 walloper.py: Going Commando's symbol of the Walloper, redrawn sharp: ../walloper.svg (beside this file).

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows a boxing glove
from the side, punching to the right. One strength only, the full one: of the 237 points that lie wholly inside, 199 have 255 of 255 and 38, strewn without any order,
have 238 (the picture's sharpening); every weaker point lies on an edge.

  the fist     nearly a ball: three circles that run into each other, the back (upper left), the knuckles (right) and the heel of the hand (below)
  the crease   a dark band of one width that comes in from the lower right, bends round the thumb and ends inside the fist, with a round end. It is open at the lower
               right, so the fist's outline ends there in the fingers' blunt, rounded end
  the thumb    what lies under the crease: the heel's outline goes on round its round tip and back along the crease. It is grown on to the fist at the left
  the cuff     a bowed left edge, a rim that stands out as a soft roll at the top and at the bottom, then a short level sleeve that runs into the fist without a gap.
               It is symmetrical about a level line
  the opening  a dark window in the cuff between two bows of the same curve as the cuff's left edge; its upper and lower edge draw together to the right. It lies high in
               the cuff: the wall above it is about 1.8 thick, the one below it about 5

The picture is neither squeezed (an oval through the whole fist, heel included, comes out 11.3 wide by 11.4 high) nor cut: it reaches from 2.2 to 29.8 across, from
4.8 to 27.4 down, and is round at all four sides.

Read, not measured: that the dark window is the cuff's opening for the arm. The points give only its outline.

Drawn otherwise than measured, on purpose:
  the thumb    its tip is rounder than the best fit (radius 3.8 for 3.35) and the fingers' end blunter (1.0 for 0.72), so that no bend looks like a corner
  the crease   its inner end is round; the game's is a little fuller there, nearly square
  the cuff     its lower half mirrors the upper one; measured they differ by less than 0.2
  the window   its corners are rounded by 0.4, which is less than the points can tell"""
from math import atan2, cos, degrees, hypot, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent

# The fist's outline: three circles, each of the smaller ones touching the large one from within, so that the outline goes from one to the next without a bend.
BACK = (19.12, 16.53, 11.70)                # the upper left one, the largest: x, y of its middle, radius
KNUCKLES, KNUCKLES_AT = 10.01, -64.4        # the right one: radius, and the direction (degrees, clockwise from the right) in which it touches the large one
HEEL, HEEL_AT = 10.20, 149.5                # the lower one, that ends in the thumb: the same two numbers

# The thumb: a round tip that touches the lower circle from within, and a flatter back, a larger circle round the tip that touches it.
TIP, TIP_AT = 3.80, 71.3                    # radius, and where it touches the lower circle
THUMB, THUMB_AT = 6.20, -62.6               # the back's radius, and where the tip touches it

CREASE = 1.55                               # how wide the dark crease round the thumb is
CREASE_END = 15.9                           # the x of its inner end, which is round
FINGERS = 1.0                               # the radius of the rounding at the fingers' end, between the crease and the outline

# The cuff: symmetrical about CUFF_Y.
CUFF_Y = 16.47
BOW = 11.9                                  # the radius of the three bows: the cuff's left edge, and the opening's left and right edge
CUFF = 2.2                                  # the cuff's leftmost x
ROLL, ROLL_HALF = 1.52, 7.22                # the rim's roll: its radius, and how far its outer edge is from CUFF_Y; the left bow runs into it
SLEEVE_HALF = 6.44                          # how far the sleeve's edge, between the roll and the fist, is from CUFF_Y
SOFT = 0.8                                  # the radius of the rounding between the roll and the sleeve
OPEN_Y = 15.87                              # the height at which the opening's bows are leftmost
OPEN = (3.94, 8.62)                         # the leftmost x of its left and of its right edge
OPEN_TOP = (10.98, 12.11)                   # its upper edge's y at x = 4 and at x = 9
OPEN_FOOT = (18.52, 17.92)                  # its lower edge's y at x = 4 and at x = 9
OPEN_SOFT = 0.4                             # the radius of its corners


def at(circle, degree) -> tuple:
    x, y, r = circle
    return x + r * cos(radians(degree)), y + r * sin(radians(degree))


def within(circle, r, degree) -> tuple:
    """The circle of radius r that touches `circle` from within in that direction."""
    return (*at((*circle[:2], circle[2] - r), degree), r)


def meet(a, b, right) -> tuple:
    """Where two circles cross: the one of the two points that is further right, or further left."""
    (ax, ay, ar), (bx, by, br) = a, b
    d = hypot(bx - ax, by - ay)
    along = (d * d + ar * ar - br * br) / (2 * d)
    off = sqrt(ar * ar - along * along)
    mx, my, ux, uy = ax + along * (bx - ax) / d, ay + along * (by - ay) / d, (bx - ax) / d, (by - ay) / d
    return (max if right else min)((mx - off * uy, my + off * ux), (mx + off * uy, my - off * ux))


def direction(circle, point) -> float: return degrees(atan2(point[1] - circle[1], point[0] - circle[0]))


def fist() -> list:
    """The outline, clockwise from the left: (circle, from, to) in degrees, falling where the outline turns the other way."""
    knuckles, heel = within(BACK, KNUCKLES, KNUCKLES_AT), within(BACK, HEEL, HEEL_AT)
    tip = within(heel, TIP, TIP_AT)
    back = (tip[0] - (THUMB - TIP) * cos(radians(THUMB_AT)), tip[1] - (THUMB - TIP) * sin(radians(THUMB_AT)), THUMB)
    beyond_tip, beyond_back = (*tip[:2], TIP + CREASE), (*back[:2], THUMB + CREASE)
    end = (*meet((*knuckles[:2], KNUCKLES - FINGERS), (*tip[:2], TIP + CREASE + FINGERS), True), FINGERS)
    half = CREASE / 2
    x = CREASE_END + half
    inner = (x, back[1] - sqrt((THUMB + half) ** 2 - (x - back[0]) ** 2), half)
    a = direction(back, inner)
    return [(BACK, HEEL_AT - 360, KNUCKLES_AT), (knuckles, KNUCKLES_AT, direction(knuckles, end)), (end, direction(knuckles, end), direction(end, tip)),
            (beyond_tip, direction(tip, end), THUMB_AT), (beyond_back, THUMB_AT, a), (inner, a, a - 180), (back, a, THUMB_AT), (tip, THUMB_AT, TIP_AT), (heel, TIP_AT, HEEL_AT)]


def cuff() -> list:
    """The cuff without its opening, clockwise from the lower left; its right end lies in the fist."""
    bow = (CUFF + BOW, CUFF_Y, BOW)
    y = CUFF_Y - ROLL_HALF + ROLL
    roll = (bow[0] - sqrt((BOW - ROLL) ** 2 - (y - CUFF_Y) ** 2), y, ROLL)            # it touches the bow from within
    soft_y = CUFF_Y - SLEEVE_HALF - SOFT
    soft = (roll[0] + sqrt((ROLL + SOFT) ** 2 - (soft_y - y) ** 2), soft_y, SOFT)
    a, b = direction(bow, roll) % 360, direction(roll, soft)
    upper = [(roll, a - 360, b), (soft, b + 180, 90)]
    flip = lambda part: ((part[0][0], 2 * CUFF_Y - part[0][1], part[0][2]), -part[2], -part[1])
    edge = CUFF_Y - SLEEVE_HALF
    return [(bow, 360 - a, a)] + upper + [(11.0, edge), (11.0, 2 * CUFF_Y - edge)] + [flip(p) for p in reversed(upper)]


def opening() -> list:
    """Its four corners, before they are rounded: lower left, upper left, upper right, lower right."""
    line = lambda ends, x: ends[0] + (ends[1] - ends[0]) * (x - 4) / 5
    side = lambda left, y: left + BOW - sqrt(BOW ** 2 - (y - OPEN_Y) ** 2)
    def corner(ends, left):
        x = left
        for _ in range(20): x = side(left, line(ends, x))
        return x, line(ends, x)
    return [corner(OPEN_FOOT, OPEN[0]), corner(OPEN_TOP, OPEN[0]), corner(OPEN_TOP, OPEN[1]), corner(OPEN_FOOT, OPEN[1])]


def outline(parts) -> str:
    """A closed path through arcs (circle, from, to) and corners (x, y); an arc that begins where the last one ended needs no line to it."""
    out, here = [], None
    for part in parts:
        if len(part) == 2: out.append(f"L{part[0]:.3f} {part[1]:.3f}"); continue
        circle, a, b = part
        (x, y), (u, v) = (tuple(round(n, 3) for n in at(circle, degree)) for degree in (a, b))
        start = "" if (x, y) == here else f"{'L' if out else 'M'}{x:.3f} {y:.3f}"
        out.append(f"{start}A{circle[2]:.3f} {circle[2]:.3f} 0 {int(abs(b - a) > 180)} {int(b > a)} {u:.3f} {v:.3f}")
        here = u, v
    return "".join(out) + "Z"


def draw(name: str) -> None:
    ll, ul, ur, lr = opening()
    s = OPEN_SOFT
    # White in the mask is full strength, black nothing. The opening's corners are rounded by drawing it smaller by OPEN_SOFT, with a round-jointed line of twice that width round it
    p = lambda q, dx, dy: f"{q[0] + dx * s:.3f} {q[1] + dy * s:.3f}"
    left, right = f"{BOW - s:.2f}", f"{BOW + s:.2f}"
    hole = f'M{p(ll, 1, -1)}A{left} {left} 0 0 1 {p(ul, 1, 1)}L{p(ur, -1, 1)}A{right} {right} 0 0 0 {p(lr, -1, -1)}Z'
    parts = (f'<path d="{outline(cuff())}" fill="#fff"/>\n<path d="{outline(fist())}" fill="#fff"/>\n'
             f'<path d="{hole}" fill="#000" stroke="#000" stroke-width="{2 * s}" stroke-linejoin="round"/>')
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("walloper")
