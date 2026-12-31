"""python3 glove_of_doom.py: the first Ratchet & Clank's symbol of the Glove of Doom (item 20), redrawn sharp: ../glove-of-doom.svg (beside this file).

Measured on the game's own 32 by 32 picture off its tile, point by point; the units are that picture's, a point's middle at x + 0.5. What it shows:
the head of an AGENT OF DOOM, the little robots that the glove throws, a flat dark sign of ONE strength with its eyes and teeth cut out of it. The game has the same face
once more, smaller, whole and in white (picture 59901, 0.87 of the size): what the tile cuts off here was read there.

  the head      a circle
  the ears      an upright plate at each side, standing out three points, with bent corners
  the aerial    a thin upright stem with a round knob, a little left of the head's middle
  the cheek     a dark band of even width that bends as a circle does and rises to the right: the eyes keep off the grin by it, the grin begins at its outer edge
  the eyes      light, a small one on the left and a big one on the right, under straight brows that slant down to the nose from both sides, a V. The game cuts both off
                upright at a dark nose bar, which drawn sharp looks chopped off. Here they are leaning ovals, about as long as the game's eyes, and the brow cuts
                across them, as in the face of Clank's order "attack" in Size Matters; the corners slightly bent
  the grin      what lies between the cheek's circle and the lip's: a sickle that rises higher on the right. Three dark lines part it into ONE row of FOUR
                light teeth: a small fang, two broad ones, a long one. There is no line between an upper and a lower row

Drawn otherwise than measured, on purpose:
  the whole     the tile cuts the knob in half and shaves the ears and the chin. Here the face stands at WHOLE's size, with all of it inside the picture
  the last tooth  the game's is cut off below, nearly level, at 25.5. Here its parting and the lip run on until they meet, as at the small fang: a choice
  the partings  the points hold the third one upright as far as the last tooth goes and let it widen to the right below; here it leans evenly, as the first one does to the left
  the corners   of the teeth: that they are bent is not measured, the bend is chosen.

The Drone Device (item 24) wears this very face on its shield: drone_device.py takes it from here (`face`), so a change here changes it there too. Redraw both."""
from dataclasses import dataclass
from math import cos, hypot, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
FULL, NONE = "#fff", "#000"                                 # the one strength, and where there is none

# How the face stands in the picture: (scale, moved right, moved down).
WHOLE = (0.93, 1.13, 1.78)

HEAD, HEAD_ROUND = (16.0, 18.85), 13.25                     # the head's circle
EAR_OUT, EAR_TOP, EAR_END, EAR_BEND = 16.2, 14.7, 21.6, 1.3 # how far out from the head's middle the ears' outer edge lies, their height, their corners' bend
KNOB, KNOB_ROUND = (15.6, 0.35), 1.95                       # the aerial's knob
STEM_WIDE = 0.95                                            # the aerial

CHEEK, CHEEK_ROUND = (14.95, 7.85), 16.4                    # the cheek line: the grin's upper edge is this circle's, the eyes keep about 2.1 off it
LIP, LIP_ROUND = (16.15, 16.9), 12.1                        # the grin's lower edge

# THE EYES, in the head's own measure: from the head's middle, 100 is the head's radius; right and down count up. For another head: the grin's upper edge is the circle round
# (-7.9, -83.0) with the radius 123.8, and the cheek line's inner edge the same with 107.9.
# An eye is an oval (MIDDLE, half its LENGTH, half its BREADTH, how far it is TURNED in degrees with the clock), of which stays what lies under the straight BROW, the line through
# a place at its inner and one at its outer end; the two corners are bent with BEND.
LEFT = dict(middle=(-47.2, -9.1), length=35.5, breadth=24.2, turned=32, brow=((-18.1, 7.2), (-72.5, -29.8)), bend=3.8)
RIGHT = dict(middle=(34.3, -23.4), length=44.9, breadth=33.6, turned=-42, brow=((0.8, -0.4), (57.4, -59.2)), bend=3.8)

PART_WIDE = 1.0                                             # the lines that part the teeth
PART_ONE = ((9.55, 23.0), (8.2, 26.0))                      # their middle lines: two places on each
PART_TWO = ((15.52, 23.0), (15.52, 29.0))
PART_THREE = ((22.25, 23.0), (22.8, 27.0))
BEND = 0.28                                                 # the bend of the teeth's corners


@dataclass(frozen=True)
class Circle:
    middle: tuple[float, float]
    radius: float
    turn: int                                               # which way the outline follows it: 1 with the clock


@dataclass(frozen=True)
class Line:
    a: tuple[float, float]
    b: tuple[float, float]


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".").replace("-0", "0") if abs(v) < 0.0005 else f"{v:.3f}".rstrip("0").rstrip(".")


def aside(line: tuple, far: float) -> Line:
    """The line moved sideways by FAR: to the left hand of one who looks from its first place to its second on the screen."""
    (ax, ay), (bx, by) = line
    long = hypot(bx - ax, by - ay)
    dx, dy = (by - ay) / long * far, -(bx - ax) / long * far
    return Line((ax + dx, ay + dy), (bx + dx, by + dy))


def meet(one, two, near: tuple[float, float]) -> tuple[float, float]:
    """Where two edges meet; of two such places the one nearer to NEAR."""
    if isinstance(one, Circle) and isinstance(two, Line): one, two = two, one
    if isinstance(two, Line):
        (ax, ay), (bx, by), (cx, cy), (dx, dy) = one.a, one.b, two.a, two.b
        t = ((cx - ax) * (dy - cy) - (cy - ay) * (dx - cx)) / ((bx - ax) * (dy - cy) - (by - ay) * (dx - cx))
        return ax + (bx - ax) * t, ay + (by - ay) * t
    (px, py), r = two.middle, two.radius
    if isinstance(one, Line):
        long = hypot(one.b[0] - one.a[0], one.b[1] - one.a[1])
        ux, uy = (one.b[0] - one.a[0]) / long, (one.b[1] - one.a[1]) / long
        along = (px - one.a[0]) * ux + (py - one.a[1]) * uy
        fx, fy = one.a[0] + ux * along, one.a[1] + uy * along
        half = sqrt(r * r - (fx - px) ** 2 - (fy - py) ** 2)
    else:
        (qx, qy), s = one.middle, one.radius
        far = hypot(px - qx, py - qy)
        along = (far * far + s * s - r * r) / (2 * far)
        half = sqrt(s * s - along * along)
        fx, fy = qx + (px - qx) / far * along, qy + (py - qy) / far * along
        ux, uy = -(py - qy) / far, (px - qx) / far
    return min(((fx + ux * h, fy + uy * h) for h in (half, -half)), key=lambda p: hypot(p[0] - near[0], p[1] - near[1]))


def outline(edges: list, corners: list) -> str:
    """The closed shape within EDGES; corner I, near CORNERS[I], lies where edge I - 1 meets edge I."""
    at = [meet(edges[i - 1], edges[i], near) for i, near in enumerate(corners)]
    words = f"M{n(at[0][0])} {n(at[0][1])}"
    for edge, (x, y) in zip(edges, at[1:] + at[:1]):
        words += f"A{n(edge.radius)} {n(edge.radius)} 0 0 {int(edge.turn > 0)} {n(x)} {n(y)}" if isinstance(edge, Circle) else f"L{n(x)} {n(y)}"
    return words + "Z"


def teeth(part_wide: float) -> list[str]:
    """The four light teeth. Each is drawn smaller by BEND all round and then given an edge of that width with round corners."""
    bend, half = BEND, part_wide / 2 + BEND
    above, below = Circle(CHEEK, CHEEK_ROUND + bend, -1), Circle(LIP, LIP_ROUND - bend, 1)
    # A parting's left-hand side, looking down it, is the picture's right.
    left, right = (lambda part: aside(part, -half)), (lambda part: aside(part, half))
    return [outline([above, left(PART_ONE), below], [(4.7, 20.5), (9, 23), (7.6, 25.6)]),
            outline([above, left(PART_TWO), below, right(PART_ONE)], [(10, 23.5), (15, 24), (15, 29), (8.6, 26.5)]),
            outline([above, left(PART_THREE), below, right(PART_TWO)], [(16, 24), (21.9, 22.7), (21.9, 27.6), (16, 29)]),
            outline([above, below, right(PART_THREE)], [(22.9, 22.3), (28.3, 17), (23.3, 26.5)])]


def in_picture(x: float, y: float) -> tuple[float, float]: return HEAD[0] + x * HEAD_ROUND / 100, HEAD[1] + y * HEAD_ROUND / 100


def cut_oval(colour: str, middle: tuple, length: float, breadth: float, turned: float, brow: tuple, bend: float) -> str:
    """An oval eye under its brow. It is drawn smaller by BEND all round and then given an edge of that width with round corners."""
    unit = HEAD_ROUND / 100
    (cx, cy), inner, outer, bend = in_picture(*middle), in_picture(*brow[0]), in_picture(*brow[1]), bend * unit
    along, across = length * unit - bend, breadth * unit - bend
    side = 1 if outer[0] > inner[0] else -1                                             # which way the eye looks away from the nose
    line = aside((inner, outer), -side * bend)                                          # the brow, moved down into the eye
    # The line in the measure in which the oval is a circle of the radius 1.
    c, s = cos(radians(turned)), sin(radians(turned))
    (ax, ay), (bx, by) = (((x - cx) * c + (y - cy) * s, (y - cy) * c - (x - cx) * s) for x, y in (line.a, line.b))
    ax, ay, bx, by = ax / along, ay / across, bx / along, by / across
    dx, dy = bx - ax, by - ay
    half, whole = ax * dx + ay * dy, dx * dx + dy * dy
    root = sqrt(half * half - whole * (ax * ax + ay * ay - 1))
    (ix, iy), (ox, oy) = ((line.a[0] + (line.b[0] - line.a[0]) * t, line.a[1] + (line.b[1] - line.a[1]) * t) for t in ((-half - root) / whole, (-half + root) / whole))
    more = side * ((line.b[0] - line.a[0]) * (cy - line.a[1]) - (line.b[1] - line.a[1]) * (cx - line.a[0])) > 0      # whether more than half of the oval stays
    return (f'<path d="M{n(ox)} {n(oy)}A{n(along)} {n(across)} {n(turned)} {int(more)} {int(side > 0)} {n(ix)} {n(iy)}Z" fill="{colour}" stroke="{colour}" stroke-width="{n(2 * bend)}" '
            f'stroke-linejoin="round"/>')


def face(solid: str, holes: str, part_wide: float = PART_WIDE, stem_wide: float = STEM_WIDE) -> list[str]:
    """The whole face in the game's own measure, as layers for a mask: SOLID the strength of head, ears and aerial, HOLES that of eyes and teeth."""
    box = lambda x, y, wide, high, bend=0.0: f'<rect x="{n(x)}" y="{n(y)}" width="{n(wide)}" height="{n(high)}"' + (f' rx="{n(bend)}"' if bend else "") + f' fill="{solid}"/>'
    disc = lambda middle, radius: f'<circle cx="{n(middle[0])}" cy="{n(middle[1])}" r="{n(radius)}" fill="{solid}"/>'
    head = [box(HEAD[0] - EAR_OUT, EAR_TOP, 2 * EAR_OUT, EAR_END - EAR_TOP, EAR_BEND), disc(KNOB, KNOB_ROUND),
            box(KNOB[0] - stem_wide / 2, KNOB[1], stem_wide, HEAD[1] - HEAD_ROUND + 1 - KNOB[1]), disc(HEAD, HEAD_ROUND)]
    grin = [f'<path d="{shape}"/>' for shape in teeth(part_wide)]
    return [*head, cut_oval(holes, **LEFT), cut_oval(holes, **RIGHT), f'<g fill="{holes}" stroke="{holes}" stroke-width="{n(2 * BEND)}" stroke-linejoin="round">', *grin, "</g>"]


def draw(name: str) -> None:
    scale, right, down = WHOLE
    layers = "\n".join(face(FULL, NONE))
    mask = (f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n'
            f'<g transform="translate({n(right)} {n(down)}) scale({n(scale)})">\n{layers}\n</g>\n</mask>')
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n{mask}\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__": draw("glove-of-doom")
