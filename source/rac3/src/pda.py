"""python3 pda.py: Up Your Arsenal's symbol of the PDA (a gadget), redrawn sharp: ../pda.svg.

Measured on the game's own 32 by 32 picture point by point (its units, 0 to 32; a point's middle is at x + 0.5), and what is blurred there read with a picture of the
PDA's model (by its name the first game's). It shows a hand-held device, something between a Game Boy and an old mobile phone, seen in perspective: its face
and its right side show, its far end is at the upper right. Its parts:

  the case     full strength: a box, its face and its side parted by a thin empty groove along their whole length. The side's far corner is cut off upright
  the screen   weak, near the face's far end, in a full frame
  two bars     full, on the screen's nearer half, whole and free at both ends: the stripes across the model's screen
  the slot     empty, across the face under the screen's frame, ending short of the groove: on the model the edge between the screen's part and the sunk lower one
  the button   an oval hole near the near end: one of the model's round buttons, seen at a slant
  the battery  full, against the side's outer edge, a thin empty line between: what the model carries on its side, a battery or handle. The places agree: there it goes
               from 47 to 93 hundredths of the side's length, in the symbol from about 50 to 90
  the antenna  full: on the case's far end, tapering, a thin empty line under its foot; after an empty gap its knob

Two strengths of the one colour: 1, and 0.306 (78 of 255 on every wholly covered weak point); groove, slot, button, gap and lines are empty.

The view. Whatever runs across the face (the screen's far edge, both bars, the screen's near edge, the slot) was fitted freely at first, and those five lines met nearly in
one point: so they are drawn as rays from it (EYE). The long edges run together only a little, by some 7 degrees, towards the near end. The near end itself is no
ray: it is drawn as measured.

Drawn otherwise than measured, on purpose:
  the battery  its straight outer side, parallel to the case's, comes from the picture of the model and not from the game's points: those have a round outline there
  the lines    in the game's points case, battery and antenna are one full patch, with no line between them
  the groove   seen there only from the near end to about the middle; and 0.36 wide instead of 0.30, so that it holds at small sizes
  the screen   its right edge bends in by up to 0.8 in the points, beside the battery; here it is straight
  the bars     both begin and end equally far from the screen's edges, their ends parallel to these; the fit found the two distances alike (0.92 and 0.95)
  the slot     0.95 wide instead of 1.04, so that the frame between it and the screen does not thin to a needle at its far left end"""
from math import atan2, cos, degrees, hypot, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
FULL, WEAK, NOTHING = 1.0, 0.306, 0.0                   # the strengths

# The case. FAR_EDGE: a second point on the face's far edge, which runs on from FAR_LEFT to the groove. OUTER_EDGE: the same on the side's outer edge, from NEAR_RIGHT.
FAR_LEFT, FAR_EDGE, OUTER_EDGE, NEAR_RIGHT, NEAR_LEFT = (14.18, 5.1), (24.04, 9.7), (26.05, 14.6), (10.95, 31.4), (6.97, 31.4)
CORNER_LEFT = (4.28, 19.53)                             # where the near end meets the face's left edge
SIDE_END, SIDE_CUT = (26.6, 10.5), 26.55                # the side's far end: its corner under the antenna, and the x where the outer edge is cut off upright
PART = 0.36                                             # how wide the empty lines round the case are: under the battery and under the antenna

# What runs across the face lies on rays from one point, as the face is seen in perspective: their angles, in degrees below level.
EYE = (4.7, 2.25)
SCREEN_FAR, BAR_1, BAR_2, SCREEN_NEAR, SLOT = 25.7, 46.3, 56.2, 68.0, 73.0
EDGE = 0.85                                             # how wide the frame is on the left, measured square to the case's left edge
BAR_WIDE, SLOT_WIDE = 1.25, 0.95
MARGIN = 0.93                                           # from the screen's left and right edge to the bars' ends
SLOT_END = 1.15                                         # from the slot's near end to the groove

# The groove between face and side: a point on its middle line, its angle, its width; and how far from its middle the screen's right edge lies.
GROOVE, GROOVE_TILT, GROOVE_WIDE, SCREEN_RIGHT = (13.08, 23.96), 128.7, 0.36, 1.1

BUTTON = (8.53, 25.34, 1.57, 0.91)                      # the oval hole: its middle, half its length (along the case's left edge) and half its width
BATTERY = [(26.6, 12.4), (28.35, 17.25), (24.62, 21.4), (18.0, 21.4)]     # its corners, the last one under the case
BATTERY_ROUND = (0, 1.1, 1.1, 0)                        # ... and how far each is rounded off
TIP, FOOT_LEFT, FOOT_RIGHT = ((25.2, 6.0), (27.1, 6.0)), (22.45, 11.5), (26.6, 10.0)     # the antenna: its tip, and where its two sides aim at
KNOB = (27.72, 2.95, 2.1, 1.7, -64.0)                   # its middle, half its length (along the antenna) and half its width, its turn in degrees


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def grey(v: float) -> str: return "#" + f"{round(v * 255):02x}" * 3


# A line is a point and a direction.
def line(at, tilt): return at, (cos(radians(tilt)), sin(radians(tilt)))


def through(a, b): return a, (b[0] - a[0], b[1] - a[1])


def cross(one, other):
    """Where two lines meet."""
    ((ax, ay), (ux, uy)), ((bx, by), (vx, vy)) = one, other
    t = ((bx - ax) * vy - (by - ay) * vx) / (ux * vy - uy * vx)
    return ax + ux * t, ay + uy * t


def beside(one, by):
    """The line moved BY to the right hand side as one looks along it on the screen."""
    (x, y), (u, v) = one
    long = hypot(u, v)
    return (x - v / long * by, y + u / long * by), (u, v)


def rounded(points, radii) -> str:
    """A polygon as a path, each corner rounded: the curve begins and ends RADIUS before and after it."""
    out = []
    for i, ((x, y), r) in enumerate(zip(points, radii)):
        ends = []
        for ox, oy in (points[i - 1], points[(i + 1) % len(points)]):
            long = hypot(ox - x, oy - y)
            ends.append(f"{n(x + (ox - x) / long * r)} {n(y + (oy - y) / long * r)}")
        out.append(f"{ends[0]}Q{n(x)} {n(y)} {ends[1]}" if r else f"{n(x)} {n(y)}")
    return f'M{"L".join(out)}Z'


def polygon(points) -> str: return rounded(points, [0] * len(points))


def oval(x, y, a, b, turn) -> str:
    dx, dy = line((0, 0), turn)[1]
    p, q = (x - a * dx, y - a * dy), (x + a * dx, y + a * dy)
    arc = lambda to: f"A{n(a)} {n(b)} {n(turn)} 0 1 {n(to[0])} {n(to[1])}"
    return f"M{n(p[0])} {n(p[1])}{arc(q)}{arc(p)}Z"


def across(middle, wide, begin, end) -> str:
    """A band WIDE about its MIDDLE line, from the line BEGIN to the line END."""
    upper, lower = beside(middle, -wide / 2), beside(middle, wide / 2)
    return polygon([cross(upper, begin), cross(upper, end), cross(lower, end), cross(lower, begin)])


def shapes():
    """The parts in the order in which they are painted: a strength and a path."""
    left = through(CORNER_LEFT, FAR_LEFT)                                       # the case's edges: the face's left one, walked to the far end,
    far = through(FAR_LEFT, FAR_EDGE)                                           # the face's far one, walked to the right,
    outer = through(NEAR_RIGHT, OUTER_EDGE)                                     # the side's outer one, walked to the far end,
    groove = line(GROOVE, GROOVE_TILT - 180)                                    # and the groove's middle, the same way
    corner = cross(groove, far)                                                 # where face, side and far end meet
    case = [FAR_LEFT, corner, SIDE_END, cross(outer, ((SIDE_CUT, 0), (0, 1))), NEAR_RIGHT, NEAR_LEFT, CORNER_LEFT]

    # All that lies on the case's side of the line along its outer edge, that line with it: the battery is cut off there.
    (px, py), (pu, pv) = beside(outer, PART)
    inside = [(px - pu * 2, py - pv * 2), (px + pu * 2, py + pv * 2), (px + pu * 2 - SIZE, py + pv * 2), (px - pu * 2 - SIZE, py - pv * 2)]

    sides = [through(a, b) for a, b in zip(TIP, (FOOT_LEFT, FOOT_RIGHT))]
    foot, foot_face = beside(through(corner, SIDE_END), -PART), beside(far, -PART)      # the antenna's foot: over the side, and over the face
    antenna = [*TIP, cross(sides[1], foot), cross(foot, foot_face), cross(sides[0], foot_face)]

    ray = lambda tilt: line(EYE, tilt)
    screen_left, screen_right = beside(left, EDGE), beside(groove, -SCREEN_RIGHT)
    screen = [cross(ray(SCREEN_FAR), screen_left), cross(ray(SCREEN_FAR), screen_right), cross(ray(SCREEN_NEAR), screen_right), cross(ray(SCREEN_NEAR), screen_left)]
    bar = lambda tilt: across(ray(tilt), BAR_WIDE, beside(screen_left, MARGIN), beside(screen_right, -MARGIN))
    return [
        (FULL, rounded(BATTERY, BATTERY_ROUND)), (NOTHING, polygon(inside)),
        (FULL, polygon(case)),
        (FULL, polygon(antenna)),
        (WEAK, polygon(screen)), (FULL, bar(BAR_1)), (FULL, bar(BAR_2)),
        (NOTHING, across(ray(SLOT), SLOT_WIDE, screen_left, beside(groove, -SLOT_END))),
        (NOTHING, across(groove, GROOVE_WIDE, line((0, SIZE), 0), foot_face)),
        (NOTHING, oval(*BUTTON, degrees(atan2(left[1][1], left[1][0])))),
        (FULL, oval(*KNOB)),
    ]


def draw(name: str) -> None:
    # One mask says how strong the colour is at each place, each part painted over those before it. So no strength is ever laid on another.
    parts = "\n".join(f'<path d="{d}" fill="{grey(strength)}"/>' for strength, d in shapes())
    (HERE.parent / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs><mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" '
        f'width="{SIZE}" height="{SIZE}">\n{parts}\n</mask></defs>\n<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("pda")
