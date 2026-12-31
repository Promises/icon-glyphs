"""python3 devastator.py: the first Ratchet & Clank's symbol of the Devastator (item 11), redrawn sharp: ../devastator.svg.

Measured on the game's own 32 by 32 picture off its tile, point by point; the units are that picture's, a point's middle at x + 0.5. What it shows: a
fat, sturdy ROCKET standing upright on its fins, seen from the side, as a flat black sign of ONE strength. It is meant as mirrored about its middle line (x 15.55); the
game's two halves differ by up to half a point (its left fin's corner sits lower and its left tip is longer than the right's), and here both are their mean.

  the nose      a blunt cone: a round tip and bowed sides in one flowing curve, a level base with sharp corners. It touches the picture's upper edge but is not cut by it: its rows
                widen as a round end does, not as a cut one
  the parting   one light line, two points wide, level
  the body      broadest just below the parting, a little broader than the nose, and drawn in to a WAIST; from there the fins sweep out
  the fins      one piece with the body, no line between: a straight leading edge, a bent corner, a nearly upright outer edge, a sharp tip on the ground. Below, a
                slanting edge runs in from the tip to a small hollow, and the body's level foot hangs a point below that hollow
  the slot      ONE upright light bar in the body's middle, from just below the waist to the body's foot
  the mid foot  a short dark stub right under the slot, a little broader than it, with a round lower end, as low as the fins' tips. Slot and stub together
                are read as the THIRD FIN seen edge on: light where it lies over the dark body, dark where it stands out below it

Drawn otherwise than measured, on purpose:
  the halves    made alike, as said
  the slot      the game's drifts a quarter of a point to the right on its way down; here it is upright. Both its ends are drawn round: the points beside its ends
                are darker than a square end leaves them, more than that they do not tell. It keeps the stub joined to the body by half a point on both sides
  the bends     at the waist, the fin's corner and the hollow: the points show that they are not sharp, their radii are chosen"""
from dataclasses import dataclass
from math import atan2, hypot, pi, sqrt, tan
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
MIDDLE = 15.55                                              # the line that the sign is mirrored about
FULL = "#fff"                                               # the one strength

# Everything below is ONE half's, a place is (how far out from MIDDLE, y).
NOSE_TOP = 0.2                                              # the nose's highest place
NOSE_BASE, NOSE_HALF = 8.7, 6.65                            # its level base, and how far out the base's corner lies
NOSE_TIP, NOSE_SIDE = 2.5, (5.3, 3.4)                       # its side is ONE curve: how far out it is held level at the top, and the place that its lower end comes from

BODY_TOP = 10.7                                             # the body's level upper edge: the parting lies between NOSE_BASE and this
WIDEST, BODY_HALF = 12.0, 7.2                               # the height at which the body is widest, and how wide
BODY_ROUND = 17.0                                           # the radius of its side's bow
WAIST_ROUND = 2.8                                           # the radius of the hollow bend from the body's side into the fin

FIN_EDGE = (7.55, 19.5)                                     # a place on the fin's straight leading edge
FIN_OUT, FIN_OUT_BEND = (11.95, 23.55), 0.9                 # its outer corner, and the bend there
FIN_TIP = (11.65, 31.8)                                     # its lower tip, on which the rocket stands
HOLLOW, HOLLOW_BEND = (5.7, 28.2), 0.9                     # the corner between fin and body underneath, and the bend there
FOOT, FOOT_HALF = 29.75, 4.0                                # the body's level foot, and how far out it goes

SLOT_HALF, SLOT_TOP, SLOT_END = 1.18, 18.1, 29.9            # the light slot: half its width, its ends' highest and lowest places
MID_HALF, MID_END = 1.36, 31.85                             # the stub under it: half its width, and the lowest place of its round end


@dataclass(frozen=True)
class Arc:
    """A circle's piece (less than half of it) to the place TO."""
    to: tuple[float, float]
    centre: tuple[float, float]


@dataclass(frozen=True)
class Curve:
    """A flowing curve to the place TO: it leaves towards ONE and arrives from TWO."""
    to: tuple[float, float]
    one: tuple[float, float]
    two: tuple[float, float]


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def towards(a: tuple, b: tuple) -> tuple[float, float]:
    """The direction from A to B, one long."""
    length = hypot(b[0] - a[0], b[1] - a[1])
    return (b[0] - a[0]) / length, (b[1] - a[1]) / length


def corner(a: tuple, b: tuple, c: tuple, radius: float) -> list:
    """The way from A towards C round the corner B, bent with RADIUS: the place where the bend begins, and the bend."""
    (ux, uy), (vx, vy) = towards(b, a), towards(b, c)
    half = (pi - abs(atan2(ux * vy - uy * vx, ux * vx + uy * vy))) / 2                  # half of how far the way turns
    back, out = radius * tan(half), radius * hypot(1, tan(half))
    mx, my = towards((0, 0), (ux + vx, uy + vy))
    return [(b[0] + ux * back, b[1] + uy * back), Arc((b[0] + vx * back, b[1] + vy * back), (b[0] + mx * out, b[1] + my * out))]


def between(a: tuple, b: tuple, share: float) -> tuple[float, float]: return a[0] + (b[0] - a[0]) * share, a[1] + (b[1] - a[1]) * share


def nose() -> list:
    """Half the nose: from its highest place down the side to the base's corner, and in along the base."""
    return [(0, NOSE_TOP), Curve((NOSE_HALF, NOSE_BASE), (NOSE_TIP, NOSE_TOP), NOSE_SIDE), (0, NOSE_BASE)]


def body() -> list:
    """Half the body with its fin and the stub: from the middle of its upper edge out, down the side, round the waist, round the fin, in along the foot."""
    side = (BODY_HALF - BODY_ROUND, WIDEST)                                             # the middle of the side's bow
    top = (side[0] + sqrt(BODY_ROUND ** 2 - (WIDEST - BODY_TOP) ** 2), BODY_TOP)
    # The waist's circle lies outside the body: WAIST_ROUND from the leading edge's line, BODY_ROUND + WAIST_ROUND from the middle of the side's bow.
    ux, uy = towards(FIN_EDGE, FIN_OUT)
    px, py = FIN_EDGE[0] + uy * WAIST_ROUND - side[0], FIN_EDGE[1] - ux * WAIST_ROUND - side[1]
    far = BODY_ROUND + WAIST_ROUND
    along = px * ux + py * uy
    t = -along + sqrt(along * along - px * px - py * py + far * far)
    waist = (side[0] + px + t * ux, side[1] + py + t * uy)
    leaves = (waist[0] - uy * WAIST_ROUND, waist[1] + ux * WAIST_ROUND)
    foot, stub, end = (FOOT_HALF, FOOT), (MID_HALF, FOOT), (MID_HALF, MID_END)
    return [(0, BODY_TOP), top, Arc(between(side, waist, BODY_ROUND / far), side), Arc(leaves, waist), *corner(leaves, FIN_OUT, FIN_TIP, FIN_OUT_BEND), FIN_TIP,
            *corner(FIN_TIP, HOLLOW, foot, HOLLOW_BEND), foot, stub, *corner(stub, end, (0, MID_END), MID_HALF)]


def slot() -> list:
    """Half the slot: from its highest place round the upper end, down the side, round the lower end."""
    high, low = SLOT_TOP + SLOT_HALF, SLOT_END - SLOT_HALF
    return [(0, SLOT_TOP), Arc((SLOT_HALF, high), (0, high)), (SLOT_HALF, low), Arc((0, SLOT_END), (0, low))]


def whole(half: list) -> list:
    """A half that begins and ends on the middle line, and its mirror picture after it, back to where it began, as places in the picture."""
    left, right = (lambda p: (MIDDLE - p[0], p[1])), (lambda p: (MIDDLE + p[0], p[1]))

    def step_to(step, to: tuple, side, back: bool = False):
        if isinstance(step, Arc): return Arc(side(to), side(step.centre))
        if isinstance(step, Curve): return Curve(side(to), *map(side, (step.two, step.one) if back else (step.one, step.two)))
        return side(to)

    place = lambda step: step if isinstance(step, tuple) else step.to
    return [step_to(step, place(step), right) for step in half] + [step_to(step, place(before), left, back=True) for before, step in zip(half[-2::-1], half[:0:-1])]


def path(way: list) -> str:
    """A closed way as an SVG path's words."""
    d, at = f"M{n(way[0][0])} {n(way[0][1])}", way[0]
    for step in way[1:]:
        if isinstance(step, Arc):
            radius = hypot(at[0] - step.centre[0], at[1] - step.centre[1])
            turn = (at[0] - step.centre[0]) * (step.to[1] - step.centre[1]) - (at[1] - step.centre[1]) * (step.to[0] - step.centre[0])
            d, at = d + f"A{n(radius)} {n(radius)} 0 0 {int(turn > 0)} {n(step.to[0])} {n(step.to[1])}", step.to
        elif isinstance(step, Curve):
            d, at = d + "C" + " ".join(f"{n(x)} {n(y)}" for x, y in (step.one, step.two, step.to)), step.to
        else:
            d, at = d + f"L{n(step[0])} {n(step[1])}", step
    return d + "Z"


def draw(name: str) -> None:
    # One mask says where there is colour: the nose and the body full, the slot taken out of the body.
    layers = "\n".join(f'<path d="{path(whole(half))}" fill="{fill}"/>' for half, fill in ((nose(), FULL), (body(), FULL), (slot(), "#000")))
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n{layers}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n{mask}\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("devastator")
