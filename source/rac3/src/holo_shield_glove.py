"""python3 holo_shield_glove.py: Up Your Arsenal's symbol of the Holo Shield Glove, redrawn sharp: ../holo-shield-glove.svg.

Measured on the game's own 32 by 32 picture point by point (these are its units, 0 to 32; a point's middle is at x + 0.5). What it shows: the glove's round shield
of energy, seen at a slant. From the outside in, all round the picture's own middle and with the long axis from the upper left to the lower right, at 45 degrees:

  the rim      an oval ring, at full strength, equally wide all round; it touches the picture's four edges
  the gap      empty
  the disc     an oval, weak
  the whirl    eight arms round a body, at full strength. With the slant undone (a circle seen 0.72 times as high as it is wide) they stand evenly, an eighth apart
               (measured one by one: within 2.5 degrees), are equally long (within 6 in 100) and all follow ONE spiral. They are of two kinds in turn: four BLADES,
               which leave the body with a neck, swell to a belly half way out and run out into a hair; and four WISPS, which only taper

Two strengths of the one colour, as the game has them on wholly covered points: 1 (255 of 255) and 0.306 (78 of 255). The strengths between them, along the thin
arms, are no third one: a line thinner than a point covers a point only in part, and a full-strength line that tapers gives the game's own values.

The whirl is given as seen straight on, with the slant laid over it: distances from the middle, and degrees clockwise from the oval's long axis.

Drawn otherwise than measured, on purpose:
  the whirl    exactly regular; the game's points scatter round it as a picture of 32 by 32 must
  the blades   a softer belly than the nearest fit has (it swells more suddenly, with shoulders), so that their sides flow
  the gaps     round at their inner ends; the points show how far in they reach, not the shape of their ends"""
from math import cos, exp, hypot, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent
MIDDLE = (16.0, 16.0)
TILT = 45.0                                             # degrees the oval's long axis is turned clockwise from level
SLANT = 0.72                                            # how high a circle is seen that lies in the shield: for the disc and the whirl
RIM_STRENGTH, DISC_STRENGTH, WHIRL_STRENGTH = 1.0, 0.306, 1.0

RIM_OUT, RIM_WIDE = (18.32, 13.27), 1.83                # the rim's outer edge, half its long and half its short axis; and how wide the rim is
DISC = 13.92                                            # the disc's radius

ARMS = 8                                                # blades and wisps in turn
SPIRAL = (22.0, 6.62)                                   # the middle line of a blade: where it stands 9 points out, and how many degrees it goes on per point outwards.
                                                        # A wisp's is the same, an eighth further round
REACH = 12.8                                            # how far out the arms end
TIP = 0.09                                              # half an arm's width at its end, which is round
WISP = (0.75, 1.65)                                     # half a wisp's width at ROOT, over TIP; and how it tapers: 1 straight, more: sooner thin
HAIR = 0.4                                              # half a blade's width at ROOT without its belly, over TIP; tapers straight
BELLY_TRAIL = (1.43, 6.86, 2.2, 1.7)                    # a blade's belly on the side that trails: how much it adds, how far out it is largest, how softly it falls off
BELLY_LEAD = (1.5, 6.74, 1.6, 1.7)                      # towards the body and towards the end. And on the side that leads
BODY = (3.0, 6)                                          # how far out the arms have widened into the body, and how suddenly they do
GAP_END = {"blade": 0.36, "wisp": 0.55}                 # the radius of the round inner end of the gap that follows a blade, a wisp
ROOT = 5.0                                              # where an arm's width is given
PIECES = 10                                             # Bezier pieces for one side of an arm


def left(r): return max(0.0, (REACH - r) / (REACH - ROOT))


def flare(r): return exp(-(r / BODY[0]) ** BODY[1])


def bump(r, h, at, inwards, outwards): return h * exp(-((r - at) / (inwards if r < at else outwards)) ** 2)


def blade_trail(r): return -(TIP + HAIR * left(r) + bump(r, *BELLY_TRAIL) + flare(r))


def blade_lead(r): return TIP + HAIR * left(r) + bump(r, *BELLY_LEAD) + flare(r)


def wisp_trail(r): return -(TIP + WISP[0] * left(r) ** WISP[1] + flare(r))


def wisp_lead(r): return -wisp_trail(r)


def edge(half, turn, r):
    """The point of an arm's side at R out along its middle line; HALF: how far the side lies from that line there (below 0 on the trailing side)."""
    a = SPIRAL[0] + SPIRAL[1] * (r - 9) + turn
    across = radians(SPIRAL[1]) * r                                         # how far the line goes sideways for one point outwards
    h = half(r) / hypot(1, across)
    c, s = cos(radians(a)), sin(radians(a))
    return r * c - h * (s + across * c), r * s + h * (c - across * s)


def heading(curve, r):
    (ax, ay), (bx, by) = curve(r - 1e-4), curve(r + 1e-4)
    return (bx - ax) / 2e-4, (by - ay) / 2e-4


def beside(curve, r, far):
    """The point FAR to the left of CURVE at R, looking outwards."""
    (x, y), (dx, dy) = curve(r), heading(curve, r)
    d = hypot(dx, dy)
    return x - dy / d * far, y + dx / d * far


def gap_end(lower, upper, size):
    """Where a circle of radius SIZE lies in the gap between the sides LOWER and UPPER so that it touches both: how far out along each it touches."""
    p, q = 4.6, 4.6
    for _ in range(40):                                                     # Newton's way: the circle's middle, found from either side, is to be the same
        def off(p, q): a, b = beside(lower, p, size), beside(upper, q, -size); return a[0] - b[0], a[1] - b[1]
        x, y = off(p, q)
        (px, py), (qx, qy) = off(p + 1e-4, q), off(p, q + 1e-4)
        a, c, b, d = (px - x) / 1e-4, (py - y) / 1e-4, (qx - x) / 1e-4, (qy - y) / 1e-4
        det = a * d - b * c
        if abs(det) < 1e-9: raise ValueError("no place for the gap's end")
        step = lambda v: max(-0.3, min(0.3, v))
        p, q = p - step((x * d - b * y) / det), q - step((a * y - c * x) / det)
        if not (2 < p < 9 and 2 < q < 9): raise ValueError("no place for the gap's end")
    if hypot(*off(p, q)) > 1e-3: raise ValueError("no place for the gap's end")
    return p, q


def along(curve, start, end):
    """CURVE from START to END as Bezier pieces that have its own headings, so it has no kink."""
    out, long = [], (end - start) / PIECES
    for i in range(PIECES):
        r, t = start + long * i, start + long * (i + 1)
        (ax, ay), (bx, by), (cx, cy), (dx, dy) = curve(r), heading(curve, r), heading(curve, t), curve(t)
        out.append(((ax, ay), (ax + bx * long / 3, ay + by * long / 3), (dx - cx * long / 3, dy - cy * long / 3), (dx, dy)))
    return out


def turned(p, a): return p[0] * cos(radians(a)) - p[1] * sin(radians(a)), p[0] * sin(radians(a)) + p[1] * cos(radians(a))


def gaps():
    """The whirl's outline as its eight gaps, each: in along the leading side of one arm, and out along the trailing side of the next. Between
    the two an arc whose radius is the gap's third entry, and from gap to gap an arc of TIP round an arm's end."""
    eighth = 360 / ARMS
    out = []
    for kind, low, high in (("blade", blade_lead, wisp_trail), ("wisp", wisp_lead, blade_trail)):
        lower, upper = (lambda r, half=low: edge(half, 0, r)), (lambda r, half=high: edge(half, eighth, r))
        p, q = gap_end(lower, upper, GAP_END[kind])
        out.append((along(lower, REACH, p), along(upper, q, REACH), GAP_END[kind]))
    round_by = lambda run, a: [tuple(turned(p, a) for p in piece) for piece in run]
    return [(round_by(out[k][0], eighth * (2 * i + k)), round_by(out[k][1], eighth * (2 * i + k)), out[k][2]) for i in range(ARMS // 2) for k in (0, 1)]


def n(v): return f"{v:.3f}".rstrip("0").rstrip(".")


def spot(p): return f"{n(p[0])} {n(p[1])}"


def grey(v): return "#" + f"{round(v * 255):02x}" * 3


def oval(half, strength): return f'<ellipse rx="{n(half[0])}" ry="{n(half[1])}" fill="{grey(strength)}"/>'


def draw(name):
    whole = gaps()
    bends = lambda pieces: "".join(f"C{spot(p)} {spot(q)} {spot(r)}" for _, p, q, r in pieces)
    arc = lambda r, turn, to: f"A{n(r)} {n(r)} 0 0 {turn} {spot(to)}"
    d = f"M{spot(whole[0][0][0][0])}"
    for i, (inwards, outwards, size) in enumerate(whole):
        d += bends(inwards) + arc(size, 0, outwards[0][0]) + bends(outwards) + arc(TIP, 1, whole[(i + 1) % ARMS][0][0][0])
    d += "Z"
    layers = "\n".join([oval(RIM_OUT, RIM_STRENGTH), oval((RIM_OUT[0] - RIM_WIDE, RIM_OUT[1] - RIM_WIDE), 0), oval((DISC, DISC * SLANT), DISC_STRENGTH),
                        f'<path transform="scale(1 {n(SLANT)})" d="{d}" fill="{grey(WHIRL_STRENGTH)}"/>'])
    # One mask says how strong the colour is at each place, so no strength is ever laid on another.
    mask = (f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n'
            f'<g transform="translate({spot(MIDDLE)}) rotate({n(TILT)})">\n{layers}\n</g>\n</mask>')
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("holo-shield-glove")
