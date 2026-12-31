"""python3 minirocket_tube.py: Going Commando's symbol of the Minirocket Tube, redrawn sharp: ../minirocket-tube.svg.

Measured on the game's own 32 by 32 picture, point by point; the units are that picture's, a point's middle at x + 0.5. What it shows: a ROCKET
standing upright on its three fins, seen from the side, as a flat sign. The game's left and right are exact mirror pictures about x 16.0, point for point; only in the
slot (the middle fin's two columns and the one on either side of them) do they differ. So one half is drawn and mirrored. Everything has ONE strength, full;
the game's has no other on any wholly covered point.

  the nose      a cone with bowed sides (a circle's piece) and a ROUND tip, not a pointed one: the top row holds half of what a point would fill. Its base is level,
                its two lower corners sharp
  the parting   ONE dark line of 1.08 points between nose and body, level. The game's row 9 is the nose's last tenth and its row 10 the body's first four fifths:
                two edges that fall inside a row, not a line and a weaker band
  the body      broad and bulging: widest a quarter of its height down, rounder above that (a circle's piece of 11.5) than below (one of 24), and from 22.8 on
                straight, leaning in, down to a level foot with sharp corners. Nose and body read as one outline that the line cuts: the nose's lower corners lie
                within a tenth of a point of the body's upper bow carried on
  the slot      the dark opening in the body's foot, in the middle: straight sides, and above them two SLANTING shoulders up to a short level end. Measured so: a
                round arch of that width would darken the points beside its top by a sixth to a third more than the game does
  the mid fin   the third fin, seen edge on: a bright bar in the slot, with a dark line of about 1.15 on both its sides and along the shoulders, and two points of
                dark above it. It ends a third of a point below the body's foot, beside the side fins' lower tips
  the side fins two blades. A fin's inner edge is straight and runs beside the body's straight side, 1.25 from it (the dark gap, which opens to about 1.5 at the fin's
                upper tip, where the body bulges away). Its outer edge is one bow from the sharp upper tip to the outer corner, its widest place; from there a straight
                edge runs in and down to a sharp lower tip, and a slightly hollow one back up to the inner corner

Drawn otherwise than measured, on purpose:
  the mid fin   the game's lies 0.04 to the left of the middle, and its upper end is 0.17 higher in its left column than in its right; here it stands in the middle.
                Its upper end is drawn ROUND: that is a reading. The points say only where it ends (a level end at 20.38 gives the same); MID_BEND = 0 makes it level
  the parting   in the game the body's two upper corner points are a tenth fuller than the rest of their row, as if the line narrowed at its ends; here it is even
  the sides     the game's body and fin edges waver by up to a sixth of a point from row to row (the body a little slimmer beside the fins' tips, a little broader
                below; the fin's inner edge a little hollow); here each is one flowing line
  the bends     the slot's four corners (0.4) and a fin's outer corner (0.3) are bent a little so that they do not read as kinks; the points cannot tell these from sharp
                ones. Every tip that the game has stays sharp
  the feet      a fin's lower tip is drawn whole and sharp, a tenth of a point below the game's lowest row, where the game's own is blunt (cut at the picture's box)

Whether the picture was squeezed to fit its box cannot be decided here: there is no circle in it, and a nose cone or a fin may have any proportion. It is 26.9 wide and
27 high, fills neither direction of the 28 by 28 box exactly, and nothing in it is cut blunt but those two lowest tips. It is drawn as the game has it."""
from dataclasses import dataclass
from math import atan2, hypot, pi, sqrt, tan
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
MIDDLE = 16.0                                               # the line that the sign is mirrored about
FULL = "#fff"                                               # the one strength

# Everything below is the LEFT half's; a place is (x, y); a HALF is a distance from MIDDLE.
NOSE_TOP, NOSE_TIP = 2.2, 1.3                               # the nose's highest place, and the radius of its round tip
NOSE_BASE, NOSE_HALF = 9.1, 6.7                             # its level base, and how far out the base's corner lies
NOSE_ROUND = 17.5                                           # the radius of its side's bow

BODY_TOP = 10.18                                            # the body's level upper edge: the parting line lies between NOSE_BASE and this
WIDEST, BODY_HALF = 14.9, 8.17                              # the height at which the body is widest, and how wide
SHOULDER_ROUND = 11.5                                       # the radius of its side above WIDEST
FLANK_ROUND, FLANK_LEAN = 24.0, 0.35                        # ... and below it, down to where the side goes in by FLANK_LEAN with each point down: from there it is straight
FOOT = 28.65                                                # the body's level foot

SLOT_HALF = 1.97                                            # the dark slot in the foot: its straight sides
SLOT_TOP, SLOT_TOP_HALF = 18.09, 1.0                        # its level upper end, and how far out that goes
SLOT_SHOULDER = 20.55                                       # the height at which its slanting shoulders reach the sides
SLOT_BEND = 0.4                                             # the bends' radius at the shoulders' two ends

MID_HALF = 0.83                                             # the middle fin, seen edge on: a bar
MID_TOP, MID_FOOT = 20.2, 29.0                              # its upper end's highest place, and its level foot
MID_BEND = MID_HALF                                         # the bends' radius at its upper corners: MID_HALF makes the end round, nothing makes it level

FIN_GAP = 1.25                                              # a side fin's inner edge is straight and runs beside the body's straight side, this far from it
FIN_TIP, FIN_HEEL = 19.03, 26.38                            # the heights of its upper tip and of its inner corner, both on that edge
FIN_OUT = (2.41, 26.46)                                     # its outer corner
FIN_FOOT = (4.6, 29.1)                                      # its lower tip, on which the rocket stands
FIN_BOW = 14.7                                              # the radius of its outer edge's bow, from the tip to the outer corner
FIN_OUT_BEND = 0.3                                          # the bend's radius at the outer corner
FIN_HOLLOW = 15.0                                           # the radius of its lower inner edge's hollow, from the lower tip to the inner corner


@dataclass(frozen=True)
class Arc:
    """A circle's piece (less than half of it) to the place TO."""
    to: tuple[float, float]
    centre: tuple[float, float]


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def towards(a: tuple, b: tuple) -> tuple[float, float]:
    """The direction from A to B, one long."""
    length = hypot(b[0] - a[0], b[1] - a[1])
    return (b[0] - a[0]) / length, (b[1] - a[1]) / length


def corner(a: tuple, b: tuple, c: tuple, radius: float) -> list:
    """The way from A towards C round the corner B, bent with RADIUS: the place where the bend begins, and the bend. With no RADIUS, the corner itself."""
    if radius <= 0: return [b]
    (ux, uy), (vx, vy) = towards(b, a), towards(b, c)
    half = (pi - abs(atan2(ux * vy - uy * vx, ux * vx + uy * vy))) / 2                  # half of how far the way turns
    back = radius * tan(half)
    out = hypot(radius, back)
    mx, my = towards((0, 0), (ux + vx, uy + vy))
    return [(b[0] + ux * back, b[1] + uy * back), Arc((b[0] + vx * back, b[1] + vy * back), (b[0] + mx * out, b[1] + my * out))]


def middle_of(a: tuple, b: tuple, radius: float, left: bool) -> tuple[float, float]:
    """The middle of the circle of RADIUS through A and B, of the two the one on the left (or right) of the way from A to B."""
    half = hypot(b[0] - a[0], b[1] - a[1]) / 2
    ux, uy = towards(a, b)
    off = sqrt(radius * radius - half * half) * (1 if left else -1)
    return (a[0] + b[0]) / 2 + uy * off, (a[1] + b[1]) / 2 - ux * off


def bend_in(centre: tuple, round_: float, a: tuple, b: tuple, radius: float) -> tuple[tuple, tuple, tuple]:
    """A bend of RADIUS in the corner at A between the circle ROUND_ about CENTRE (which goes through A) and the line from A to B, inside the circle and on the same
    side of the line as CENTRE: the bend's middle, where it touches the circle, where it touches the line."""
    ux, uy = towards(a, b)
    side = 1 if (centre[0] - a[0]) * -uy + (centre[1] - a[1]) * ux > 0 else -1
    nx, ny = -uy * side, ux * side                                                      # from the line towards the circle's middle
    px, py = a[0] + nx * radius - centre[0], a[1] + ny * radius - centre[1]
    far = round_ - radius
    along, off = px * ux + py * uy, px * px + py * py - far * far
    t = min(-along + sqrt(along * along - off), -along - sqrt(along * along - off), key=abs)                # of the two possible, the one at A
    mx, my = centre[0] + px + t * ux, centre[1] + py + t * uy
    share = round_ / far
    return (mx, my), (centre[0] + (mx - centre[0]) * share, centre[1] + (my - centre[1]) * share), (a[0] + t * ux, a[1] + t * uy)


def nose() -> list:
    """The left half of the nose, from its highest place round the tip, down the bowed side to the base's corner, and in along the base."""
    base = (MIDDLE - NOSE_HALF, NOSE_BASE)
    tip = (MIDDLE, NOSE_TOP + NOSE_TIP)                                                 # the round tip's middle
    # The side's circle goes through the base's corner and touches the tip's circle from outside it: its middle is NOSE_ROUND from the one, NOSE_ROUND - NOSE_TIP from the other.
    near, apart = NOSE_ROUND - NOSE_TIP, hypot(base[0] - tip[0], base[1] - tip[1])
    ux, uy = towards(tip, base)
    along = (near * near - NOSE_ROUND * NOSE_ROUND + apart * apart) / (2 * apart)
    off = sqrt(near * near - along * along)
    side = (tip[0] + along * ux + off * -uy, tip[1] + along * uy + off * ux)
    if side[0] < MIDDLE: side = (tip[0] + along * ux - off * -uy, tip[1] + along * uy - off * ux)
    touch = (side[0] + (tip[0] - side[0]) * NOSE_ROUND / near, side[1] + (tip[1] - side[1]) * NOSE_ROUND / near)
    return [(MIDDLE, NOSE_TOP), Arc(touch, tip), Arc(base, side), (MIDDLE, NOSE_BASE)]


def flank() -> tuple[tuple, tuple, tuple, tuple]:
    """The body's side below its widest place: the middle of its bow, where the bow ends and the straight piece begins, the foot's corner; and the body's outermost place."""
    out = (MIDDLE - BODY_HALF, WIDEST)
    middle = (out[0] + FLANK_ROUND, WIDEST)
    slant = hypot(FLANK_LEAN, 1)
    straight = (middle[0] - FLANK_ROUND / slant, WIDEST + FLANK_ROUND * FLANK_LEAN / slant)
    return middle, straight, (straight[0] + (FOOT - straight[1]) * FLANK_LEAN, FOOT), out


def body() -> list:
    """The left half of the body, from the middle of its upper edge out, down its side, in along the foot, and up round the slot."""
    shoulder = (MIDDLE - BODY_HALF + SHOULDER_ROUND, WIDEST)
    top = (shoulder[0] - sqrt(SHOULDER_ROUND ** 2 - (WIDEST - BODY_TOP) ** 2), BODY_TOP)
    middle, straight, foot, out = flank()
    slot_foot, low, high = (MIDDLE - SLOT_HALF, FOOT), (MIDDLE - SLOT_HALF, SLOT_SHOULDER), (MIDDLE - SLOT_TOP_HALF, SLOT_TOP)
    return [(MIDDLE, BODY_TOP), top, Arc(out, shoulder), Arc(straight, middle), foot, slot_foot, *corner(slot_foot, low, high, SLOT_BEND),
            *corner(low, high, (MIDDLE, SLOT_TOP), SLOT_BEND), (MIDDLE, SLOT_TOP)]


def mid_fin() -> list:
    """The left half of the middle fin: a bar, from the middle of its upper end out, down its side and in along its foot."""
    top, foot = (MIDDLE - MID_HALF, MID_TOP), (MIDDLE - MID_HALF, MID_FOOT)
    return [(MIDDLE, MID_TOP), *corner((MIDDLE, MID_TOP), top, foot, MID_BEND), foot, (MIDDLE, MID_FOOT)]


def fin() -> list:
    """The left fin, a closed way: from its upper tip down the bowed outer edge, round the outer corner, to the lower tip, up the hollow edge to the inner corner, and
    straight back along the gap."""
    _, _, foot, _ = flank()
    beside = lambda y: (foot[0] - (FOOT - y) * FLANK_LEAN - FIN_GAP * hypot(FLANK_LEAN, 1), y)       # the inner edge's place at a height
    tip, heel = beside(FIN_TIP), beside(FIN_HEEL)
    bow = middle_of(tip, FIN_OUT, FIN_BOW, left=True)
    bend, on_bow, on_line = bend_in(bow, FIN_BOW, FIN_OUT, FIN_FOOT, FIN_OUT_BEND)
    return [tip, Arc(on_bow, bow), Arc(on_line, bend), FIN_FOOT, Arc(heel, middle_of(FIN_FOOT, heel, FIN_HOLLOW, left=False))]


def over(place: tuple) -> tuple[float, float]: return 2 * MIDDLE - place[0], place[1]


def mirrored(half: list) -> list:
    """A half that begins and ends on MIDDLE, and its mirror picture after it, back to where it began. Where the half ends in a straight piece, that piece runs
    on into its mirror picture, so its end on MIDDLE is left out."""
    whole = list(half) if isinstance(half[-1], Arc) else list(half[:-1])
    for i in range(len(half) - 1, 0, -1):
        before = half[i - 1].to if isinstance(half[i - 1], Arc) else half[i - 1]
        whole.append(Arc(over(before), over(half[i].centre)) if isinstance(half[i], Arc) else over(before))
    return whole


def other(way: list) -> list:
    """A closed way's mirror picture."""
    return [Arc(over(step.to), over(step.centre)) if isinstance(step, Arc) else over(step) for step in way]


def path(way: list) -> str:
    """A closed way as an SVG path's words."""
    d, at = f"M{n(way[0][0])} {n(way[0][1])}", way[0]
    for step in way[1:]:
        if isinstance(step, Arc):
            radius = hypot(at[0] - step.centre[0], at[1] - step.centre[1])
            turn = (at[0] - step.centre[0]) * (step.to[1] - step.centre[1]) - (at[1] - step.centre[1]) * (step.to[0] - step.centre[0])
            d, at = d + f"A{n(radius)} {n(radius)} 0 0 {int(turn > 0)} {n(step.to[0])} {n(step.to[1])}", step.to
        elif hypot(step[0] - at[0], step[1] - at[1]) > 1e-6:
            d, at = d + f"L{n(step[0])} {n(step[1])}", step
    return d + "Z"


def ways() -> list[list]:
    """All the sign's parts as closed ways; none lies on another."""
    return [mirrored(nose()), mirrored(body()), mirrored(mid_fin()), fin(), other(fin())]


def draw(name: str) -> None:
    # One mask says where there is colour: the parts lie side by side, all of them full.
    layers = "\n".join(f'<path d="{path(way)}" fill="{FULL}"/>' for way in ways())
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n{layers}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("minirocket-tube")
