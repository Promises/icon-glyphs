"""python3 clank_zapper.py: Going Commando's symbol of the Clank Zapper, redrawn sharp: ../clank-zapper.svg.

Measured on the game's own 32 by 32 picture, point by point; the units are that picture's, a point's middle at x + 0.5. What it shows: the HEAD of the
little robot Clank from the front, a trifle turned, with a scowl. The marks in his eyes are no lightning: they are his EYELIDS. Each eye is a dark oval with an upper and a
lower lid in it, and the open eye between them is a dark slit that is wide outside and runs down and narrower towards the nose. Everything has ONE strength, full.

  the aerial   a rod one point wide on the head's middle line, and on it a round ring with a real hole
  the dome     half a circle on straight upright sides
  the eyes     ONE oval, higher than wide, with an even dark rim round its lids: the right one is the left one's mirror picture, EYE_GROWS times as big. The lids'
               edges are measured in each eye by itself: the right eye is opened wider
  the line     a thin level gap between head and jaw. It ends short of the dome's sides, so head and jaw hang together at both ends
  the jaw      half an oval, level above. Its middle lies further right than the head's: it stands out by a point and a half at the right and by less than half of one at the left
               (the choice of two: as the game has it, and not set on the head's middle line)

Drawn otherwise than measured, on purpose:
  the middle   the dome's top measures 16.5, its sides 16.7, the aerial 16.5, the line 16.65; here all four stand on 16.65
  the ring     it measures about a sixth lower than wide, which at four points across is no more than the blur; here it is round
  the lids     their pointed ends are rounded a little, so that they do not end in needles
  the strength the picture was sharpened when it was shrunk: 0.89 all along under the line, and 0.85 to 0.95 above the eyes, stand beside dark places only. That is no second
               strength"""
from dataclasses import dataclass
from math import hypot
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
FULL, NONE = "#fff", "#000"
MIDDLE = 16.65                                              # the line that the aerial, the dome and the gap above the jaw are mirrored about

RING_Y, RING_OUT, RING_HOLE = 3.6, 1.92, 0.82               # the aerial's ring: its middle's height, its outer radius, its hole's
ROD = 1.0                                                   # the aerial's width

DOME_ROUND, DOME_Y = 10.3, 18.95                            # the dome's radius, and the height of its middle: from there down the sides are upright

JAW_X, JAW_TOP, JAW_Y = 17.23, 23.0, 23.42                  # the jaw's middle line, its level upper edge, and the height where its oval begins
JAW_WIDE, JAW_DEEP = 11.28, 6.59                            # half the oval's width, and its depth
JAW_BEND = 0.3                                              # the bend's radius at its two upper corners

GAP_TOP, GAP_LOW, GAP_HALF = 23.45, 24.08, 9.65             # the gap between head and jaw: its edges, and how far it runs to either side of MIDDLE

EYE_WIDE, EYE_HIGH = 3.62, 4.4                              # half the left eye's width and height
EYE_RIM = 1.0                                               # the dark rim round its lids
EYE_GROWS = 1.21                                            # how many times as big the right eye is
LID_ROUND = 0.2                                             # the radius of the lids' pointed ends


@dataclass(frozen=True)
class Edge:
    """A lid's edge, a flat bow: how far below the eye's middle it lies at DX beside it."""
    at: float
    slope: float
    bow: float

    def y(self, dx: float) -> float: return self.at + self.slope * dx + self.bow * dx * dx


@dataclass(frozen=True)
class Eye:
    x: float
    y: float
    size: float
    upper: Edge
    lower: Edge


EYES = (Eye(11.26, 18.2, 1.0, Edge(-0.78, 0.48, 0.03), Edge(1.4, 0.08, -0.03)),
        Eye(20.72, 17.11, EYE_GROWS, Edge(-2.01, -0.57, 0.07), Edge(1.19, -0.17, 0.06)))


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def cross(edge: Edge, wide: float, high: float, side: int) -> float:
    """How far beside the eye's middle EDGE meets the oval of half axes WIDE and HIGH, on SIDE (-1 left, 1 right)."""
    inside, outside = 0.0, side * wide
    for _ in range(50):
        dx = (inside + outside) / 2
        if (dx / wide) ** 2 + (edge.y(dx) / high) ** 2 < 1: inside = dx
        else: outside = dx
    return inside


def lid(eye: Eye, edge: Edge, up: bool) -> str:
    """A lid: the piece of the oval within the rim that lies above (UP) or below EDGE. It is drawn smaller by LID_ROUND and then given a line of twice that width with
    round joins, which brings its sides back to their places and leaves its ends round."""
    wide, high = (half * eye.size - EYE_RIM * eye.size - LID_ROUND for half in (EYE_WIDE, EYE_HIGH))
    away = LID_ROUND * hypot(1, edge.slope) * (-1 if up else 1)
    edge = Edge(edge.at + away, edge.slope, edge.bow)
    a, b = cross(edge, wide, high, -1), cross(edge, wide, high, 1)
    bend = edge.y(b) + (edge.slope + 2 * edge.bow * b) * (a - b) / 2                    # a flat bow of this kind is exactly one quadratic curve
    large = int((edge.y(0) > 0) == up)                                                  # more than half of the oval?
    return (f'<path d="M{n(eye.x + a)} {n(eye.y + edge.y(a))}A{n(wide)} {n(high)} 0 {large} {int(up)} {n(eye.x + b)} {n(eye.y + edge.y(b))}'
            f'Q{n(eye.x + (a + b) / 2)} {n(eye.y + bend)} {n(eye.x + a)} {n(eye.y + edge.y(a))}Z" fill="{FULL}" stroke="{FULL}" stroke-width="{n(2 * LID_ROUND)}" stroke-linejoin="round"/>')


def dome() -> str:
    r = n(DOME_ROUND)
    return f"M{n(MIDDLE - DOME_ROUND)} {n(GAP_LOW)}V{n(DOME_Y)}A{r} {r} 0 0 1 {n(MIDDLE + DOME_ROUND)} {n(DOME_Y)}V{n(GAP_LOW)}Z"


def jaw() -> str:
    left, right, b = JAW_X - JAW_WIDE, JAW_X + JAW_WIDE, n(JAW_BEND)
    return (f"M{n(left)} {n(JAW_Y)}V{n(JAW_TOP + JAW_BEND)}A{b} {b} 0 0 1 {n(left + JAW_BEND)} {n(JAW_TOP)}H{n(right - JAW_BEND)}"
            f"A{b} {b} 0 0 1 {n(right)} {n(JAW_TOP + JAW_BEND)}V{n(JAW_Y)}A{n(JAW_WIDE)} {n(JAW_DEEP)} 0 0 1 {n(left)} {n(JAW_Y)}Z")


def draw(name: str) -> None:
    # One mask says where there is colour: the head's parts, the dark places taken out of them, and the lids put back into the eyes.
    layers = [f'<path d="{dome()}{jaw()}" fill="{FULL}"/>',
              f'<rect x="{n(MIDDLE - ROD / 2)}" y="{n(RING_Y + RING_HOLE)}" width="{n(ROD)}" height="{n(DOME_Y - RING_Y - RING_HOLE)}" fill="{FULL}"/>',
              f'<circle cx="{n(MIDDLE)}" cy="{n(RING_Y)}" r="{n((RING_OUT + RING_HOLE) / 2)}" fill="{NONE}" stroke="{FULL}" stroke-width="{n(RING_OUT - RING_HOLE)}"/>',
              f'<rect x="{n(MIDDLE - GAP_HALF)}" y="{n(GAP_TOP)}" width="{n(2 * GAP_HALF)}" height="{n(GAP_LOW - GAP_TOP)}" rx="{n((GAP_LOW - GAP_TOP) / 2)}" fill="{NONE}"/>']
    for eye in EYES:
        layers += [f'<ellipse cx="{n(eye.x)}" cy="{n(eye.y)}" rx="{n(EYE_WIDE * eye.size)}" ry="{n(EYE_HIGH * eye.size)}" fill="{NONE}"/>',
                   lid(eye, eye.upper, True), lid(eye, eye.lower, False)]
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n' + "\n".join(layers) + "\n</mask>"
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("clank-zapper")
