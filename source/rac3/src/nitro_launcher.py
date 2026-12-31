"""python3 nitro_launcher.py: Up Your Arsenal's symbol of the Nitro Launcher, redrawn sharp: ../nitro-launcher.svg.

Measured on the game's own 32 by 32 picture, point by point; the units are that picture's, a point's middle at x + 0.5. What the picture holds:
an outer ring at full strength; inside it, across an empty gap, a plate at 0.56 with a round hole in its middle; four cracks, straight and widening outwards, that
begin a little outside that hole (so a whole collar of plate stays round it) and run out through the plate AND through the ring; and in the hole a ball at full
strength with a wedge cut out of its upper left, an arm over it and a slot under the arm. Two strengths only: this symbol has no third.
Chosen: the ball as the game's points have it (wedge, arm and slot) and not as one round hollow; the faint bits outside the ring's breaks
left out; the lower right crack off the middle, as the game's is.

Everything below is a named number. To move a crack, change the two points of one of its edges; to close the ring again, empty RING_BROKEN_BY."""
from math import cos, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
MID = (16.0, 16.0)                                      # the middle of ring, plate and hole (measured: the picture is the same left and right, above and below, there)
FULL, PLATE = 1.0, 0.56                                 # the two strengths

RING_IN, RING_OUT = 13.9, 16.2                          # the outer ring; it runs a little over the picture's edge on all four sides, as the game's does
PLATE_IN, PLATE_OUT = 5.32, 12.0                        # the plate: from the hole round the ball to its outer edge
COLLAR = 6.45                                           # the cracks begin here: between PLATE_IN and this the plate is whole all the way round

# The four cracks. Each has two straight edges, each edge given by two measured points on it, the inner one first. The edges are drawn on past both points:
# inwards until COLLAR stops them, outwards past the ring. None is quite on a line through the middle, and "right" least of all: that is the game's own.
CRACKS = {
    "top":    (((13.23, 9.50), (11.09, 1.50)), ((14.46, 9.50), (14.00, 1.50))),
    "right":  (((21.50, 19.85), (30.50, 22.41)), ((21.50, 21.05), (28.50, 24.55))),
    "bottom": (((19.84, 22.50), (22.84, 29.50)), ((18.45, 22.50), (20.08, 29.50))),
    "left":   (((9.50, 19.18), (1.50, 22.70)), ((9.50, 17.86), (1.50, 19.76))),
}
RING_BROKEN_BY = ("top", "right", "bottom", "left")     # which cracks also break the ring (in the game's: all four)

# Across each break of the ring, on its outside, the game's picture has something faint at the picture's very edge: about a point wide and at about the
# plate's strength (0.47 where it fills a point). These are left out: BOWS is empty. Drawn, each is one round bow (a piece of a circle) through three
# points, one inside the ring's one broken end, a point halfway, one inside the other end; as they were measured:
# "top": ((10.9, 0.85), (12.5, -0.7), (14.3, 0.4)), "right": ((30.5, 22.0), (31.55, 23.5), (29.4, 25.5)),
# "bottom": ((20.4, 31.25), (22.2, 31.6), (23.5, 30.2)), "left": ((0.35, 19.8), (0.4, 21.7), (1.45, 23.15)).
BOWS = {}
BOW, BOWS_STRENGTH = 0.9, PLATE                         # how thick a bow is, and how strong

HUB = (15.95, 16.2, 4.0)                                # the ball in the middle: x, y, radius
# Its hollow, as the game's points have it (the other reading, not chosen, was one round hollow at 13.8, 14.8 of radius 1.9): a wedge cut out of the ball's
# upper left, between a WALL that stands upright and a floor that falls from the ball's left side (FLOOR_AT, a point on it) to the foot of the wall (FOOT).
# Over it, along the ball's own edge, an arm of ARM's thickness reaches from the ball's right half to ARM_ENDS (degrees, clockwise from the right as on the
# screen); under the arm the hollow runs on to the right as a slot with a round end (SLOT: the two ends of its middle line and its height). The arm thins
# towards its end: its underside is a circle moved ARM_THINS to the left of the ball's own.
WALL, FOOT, FLOOR_AT = 15.5, (15.5, 16.85), (12.0, 16.1)
ARM, ARM_ENDS, ARM_THINS = 0.85, 241.0, 0.5
SLOT = ((15.3, 13.55), (16.6, 13.55), 1.1)


def n(v: float) -> str: return f"{v:.2f}".rstrip("0").rstrip(".")


def disc(x, y, r, fill) -> str: return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{fill}"/>'


def band(inner, outer, fill) -> str:
    """A ring round MID between two radii, as one circle's line."""
    return f'<circle cx="{n(MID[0])}" cy="{n(MID[1])}" r="{n((inner + outer) / 2)}" fill="none" stroke="{fill}" stroke-width="{n(outer - inner)}"/>'


def shape(points, fill) -> str: return f'<path d="M{"L".join(f"{n(x)} {n(y)}" for x, y in points)}Z" fill="{fill}"/>'


def bar(p, q, thick, fill, cap="butt") -> str:
    return f'<line x1="{n(p[0])}" y1="{n(p[1])}" x2="{n(q[0])}" y2="{n(q[1])}" stroke="{fill}" stroke-width="{n(thick)}" stroke-linecap="{cap}"/>'


def at_radius(p, q, r) -> tuple[float, float]:
    """Where the line from p through q leaves the circle of radius r round MID."""
    dx, dy, fx, fy = q[0] - p[0], q[1] - p[1], p[0] - MID[0], p[1] - MID[1]
    a, b, c = dx * dx + dy * dy, 2 * (fx * dx + fy * dy), fx * fx + fy * fy - r * r
    t = (-b + sqrt(b * b - 4 * a * c)) / (2 * a)
    return p[0] + t * dx, p[1] + t * dy


def crack(name, fill) -> str:
    """One crack as a four-cornered shape: from inside COLLAR to far outside the picture."""
    one, two = CRACKS[name]
    return shape([at_radius(*one, COLLAR - 0.6), at_radius(*one, 2 * SIZE), at_radius(*two, 2 * SIZE), at_radius(*two, COLLAR - 0.6)], fill)


def bow(a, m, b, fill) -> str:
    """The piece of the circle through a, m and b that runs from a over m to b, as a line of BOW's thickness."""
    turn = (m[0] - a[0]) * (b[1] - a[1]) - (m[1] - a[1]) * (b[0] - a[0])                            # above 0: clockwise as on the screen
    d = 2 * (a[0] * (m[1] - b[1]) + m[0] * (b[1] - a[1]) + b[0] * (a[1] - m[1]))
    sq = lambda q: q[0] * q[0] + q[1] * q[1]
    cx = (sq(a) * (m[1] - b[1]) + sq(m) * (b[1] - a[1]) + sq(b) * (a[1] - m[1])) / d
    cy = (sq(a) * (b[0] - m[0]) + sq(m) * (a[0] - b[0]) + sq(b) * (m[0] - a[0])) / d
    r = sqrt((a[0] - cx) ** 2 + (a[1] - cy) ** 2)
    more_than_half = ((cx - a[0]) * (b[1] - a[1]) - (cy - a[1]) * (b[0] - a[0])) * turn > 0         # the circle's middle lies on the bow's side of the line a to b
    return (f'<path d="M{n(a[0])} {n(a[1])}A{n(r)} {n(r)} 0 {int(more_than_half)} {int(turn > 0)} {n(b[0])} {n(b[1])}" fill="none" stroke="{fill}" '
            f'stroke-width="{n(BOW)}"/>')


def bows(fill) -> str: return "".join(bow(*three, fill) for three in BOWS.values())


def hub(w="#fff", k="#000") -> tuple[str, str]:
    """The ball in the middle, white where it is and black where its hollow is; and the clips that needs."""
    x, y, r = HUB
    slope = (FOOT[1] - FLOOR_AT[1]) / (FOOT[0] - FLOOR_AT[0])
    room = shape([(0, FOOT[1] - slope * FOOT[0]), FOOT, (WALL, 0), (0, 0)], k)                      # above the floor and left of the wall
    far = lambda a: (x + 3 * r * cos(radians(a)), y + 3 * r * sin(radians(a)))
    past_the_arm = shape([(x, y), far(ARM_ENDS - 90), far(ARM_ENDS - 45), far(ARM_ENDS)], k)        # where the arm has ended, the hollow is open to the outside
    under = disc(x - ARM_THINS, y, r - ARM, k)
    clips = f'<clipPath id="room">{room}</clipPath><clipPath id="under-arm">{under}</clipPath>'
    return clips, (disc(x, y, r, w) + f'<g clip-path="url(#room)">{under}{past_the_arm}</g>'
                   + f'<g clip-path="url(#under-arm)">{bar(*SLOT, k, "round")}</g>')


def mask(name, inner) -> str: return f'<mask id="{name}" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">{inner}</mask>'


def draw(name: str) -> None:
    w, k = "#fff", "#000"
    plate = disc(*MID, PLATE_OUT, w) + "".join(crack(c, k) for c in CRACKS) + disc(*MID, COLLAR, w) + disc(*MID, PLATE_IN, k)
    ring = band(RING_IN, RING_OUT, w) + "".join(crack(c, k) for c in RING_BROKEN_BY)
    clips, ball = hub()
    defs = clips + mask("plate", plate) + mask("bows", bows(w)) + mask("ring", ring) + mask("hub", ball)
    whole = '<rect width="{2}" height="{2}" fill="currentColor" mask="url(#{0})" opacity="{1}"/>'
    body = "\n".join(whole.format(part, strength, SIZE) for part, strength in (("plate", PLATE), ("bows", BOWS_STRENGTH), ("ring", FULL), ("hub", FULL)))
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{defs}</defs>\n{body}\n</svg>\n')


if __name__ == "__main__":
    draw("nitro-launcher")
