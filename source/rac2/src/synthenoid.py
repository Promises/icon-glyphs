"""python3 synthenoid.py: Going Commando's symbol of the Synthenoid, redrawn sharp: ../synthenoid.svg.

Measured on the game's own 32 by 32 picture, point by point; the units are that picture's, a point's middle at x + 0.5. What it shows: a little robot's
HEAD seen from the front, as a flat sign: a horned mask with a wide open grin. The game's left and right are exact mirror pictures about x 16.0, point for point, so one
half is drawn and mirrored. Everything has ONE strength, full; the game's has no other on any wholly covered point.

  the aerials  two horns at the far left and right, cut flat and level at the picture's top, leaning out a little. A horn's outer edge is ONE straight line from its tip
               down to the cheek's lower corner. Its inner edge is a flat bow: the horn is one width in its upper half and broadens towards its foot, where it runs
               into the brow in a tight crook
  the brow     the head's upper part, a solid band from side to side: its top a flat bow (a circle's piece), its underside straight and level. Its two lower ends are
               cut slanting, with a round shoulder below
  the cheeks   the head's sides, which hang down from the brow outside the grin; each ends below in a short edge that slants in and down to the jaw: the head is wider
               than its jaw, and there is a step between them
  the jaw      a bowl under the grin: slim beside it, deep under it; its sides lean in, bend, and run slanting to a blunt chin that is level below
  the grin     the ONE dark opening: level above (the brow's underside), a round bowl below (a circle's piece), its sides straight and leaning out upwards. Between
               the brow's slanting ends and the cheeks it runs up at both corners into a slim slot with a round end: the corners of a grin, pulled up

Drawn otherwise than measured, on purpose:
  the edges    the game's outer edges waver by about a tenth of a point from row to row (a horn's tip leans a little more than its foot); here each is one straight line
  the brow     its underside measures a twentieth of a point lower in the middle than at its ends (one step of the picture's sixteen strengths); here it is level
  the jaw      its two bends are rounder (3.5 and 2) than the nearest fit (2.2 and 0.7), so that the outline flows; that costs 0.0002 of the mean difference
  the hollows  the game's picture is a little soft: a point beside an edge is often not quite full, and the points in a hollow corner (the crook, the slots' ends)
               are weaker than a sharp shape gives them. That is read as what the shrinking left, not as a second strength and not as deeper corners"""
from dataclasses import dataclass
from math import atan2, hypot, pi, sqrt, tan
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
MIDDLE = 16.0                                               # the line that the sign is mirrored about
FULL, NONE = "#fff", "#000"

# Everything below is the LEFT half's; a place is (x, y).
TIP = 2.48                                                  # the aerials' flat upper ends
AERIAL_OUT = 2.2                                            # the aerial's outer edge at the tip; from there it runs straight to CHEEK
AERIAL_WIDE = 1.9                                           # the aerial's width at the tip
AERIAL_SPREAD, AERIAL_ROUND = 0.1, 39.0                     # its inner edge: how far it goes in with each point down, at the tip; and the radius of its bow
CROOK = 0.3                                                 # the bend's radius where the aerial's inner edge runs into the brow

BROW_TOP, BROW_ROUND = 7.56, 20.5                           # the brow's highest place (in the middle), and the radius of its bow
BROW_UNDER = 16.5                                           # its underside: the grin's upper edge
BROW_END, BROW_CUT = 9.5, 0.63                              # where its slanting end leaves the underside, and how far that end goes out with each point up
BROW_CORNER = 1.4                                           # the bend's radius at that corner

CHEEK = (3.95, 18.2)                                        # the cheek's lower outer corner
STEP = (6.32, 18.67)                                        # the inner end of the cheek's lower edge, where the jaw's side begins
CHEEK_BEND, STEP_BEND = 0.35, 0.25                          # the bends' radii at those two

JAW_KNEE, JAW_BEND = (7.59, 24.65), 3.5                     # where the jaw's side and its slanting underside would meet, and the bend's radius there
CHIN, CHIN_HALF, CHIN_BEND = 29.31, 2.19, 2.0               # the chin's level underside, how far from MIDDLE the slanting underside would meet it, and the bend there

GRIN_SIDE, GRIN_LEAN = (6.56, 14.5), 0.3                    # a place on the grin's straight side, and how far that side goes in with each point down
GRIN_LOW, GRIN_ROUND = 23.46, 10.15                         # the grin's lowest place (in the middle), and the radius of its bowl
GRIN_BEND = 4.5                                             # the bend's radius between side and bowl
SLOT = 0.66                                                 # the radius of the slot's round end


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
    """The way from A towards C round the corner B, bent with RADIUS: the place where the bend begins, and the bend."""
    (ux, uy), (vx, vy) = towards(b, a), towards(b, c)
    half = (pi - abs(atan2(ux * vy - uy * vx, ux * vx + uy * vy))) / 2                  # half of how far the way turns
    back = radius * tan(half)
    out = hypot(radius, back)
    mx, my = towards((0, 0), (ux + vx, uy + vy))
    return [(b[0] + ux * back, b[1] + uy * back), Arc((b[0] + vx * back, b[1] + vy * back), (b[0] + mx * out, b[1] + my * out))]


def meet(a: tuple, b: tuple, c: tuple, d: tuple) -> tuple[float, float]:
    """Where the line through A and B meets the one through C and D."""
    (ux, uy), (vx, vy) = towards(a, b), towards(c, d)
    t = ((c[0] - a[0]) * vy - (c[1] - a[1]) * vx) / (ux * vy - uy * vx)
    return a[0] + t * ux, a[1] + t * uy


def blend(a: tuple, b: tuple, centre: tuple, round_: float, radius: float, within: bool, low: bool) -> tuple[tuple, tuple, tuple]:
    """A bend of RADIUS between the line through A and B and the circle ROUND_ about CENTRE: the bend's middle, where it touches the line, where it touches the circle.
    The bend lies on the left of the way from A to B; WITHIN: inside the circle; LOW: of the two possible ones, the further along from A to B."""
    ux, uy = towards(a, b)
    px, py = a[0] + uy * radius - centre[0], a[1] - ux * radius - centre[1]             # a place on the bend's middle line, seen from the circle's middle
    far = round_ - radius if within else round_ + radius
    along, off = px * ux + py * uy, px * px + py * py - far * far
    t = -along + (1 if low else -1) * sqrt(along * along - off)
    mx, my = centre[0] + px + t * ux, centre[1] + py + t * uy
    share = round_ / far
    return (mx, my), (a[0] + t * ux, a[1] + t * uy), (centre[0] + (mx - centre[0]) * share, centre[1] + (my - centre[1]) * share)


def touch(one: tuple, one_round: float, two: tuple, two_round: float, radius: float) -> tuple[tuple, tuple, tuple]:
    """A bend of RADIUS in the corner between two circles, inside the circle about ONE and outside the one about TWO: the bend's middle (of the two possible, the one on the right of the way
    from ONE to TWO), where it touches the first circle, where it touches the second."""
    near, far = one_round - radius, two_round + radius
    apart = hypot(two[0] - one[0], two[1] - one[1])
    ux, uy = towards(one, two)
    along = (near * near - far * far + apart * apart) / (2 * apart)
    off = sqrt(near * near - along * along)
    mx, my = one[0] + along * ux - off * uy, one[1] + along * uy + off * ux
    return ((mx, my), (one[0] + (mx - one[0]) * one_round / near, one[1] + (my - one[1]) * one_round / near),
            (two[0] + (mx - two[0]) * two_round / far, two[1] + (my - two[1]) * two_round / far))


def outline() -> list:
    """The left half's outside, from the brow's highest place out and down to the chin's middle."""
    brow = (MIDDLE, BROW_TOP + BROW_ROUND)
    inner_tip = (AERIAL_OUT + AERIAL_WIDE, TIP)
    slant = hypot(AERIAL_SPREAD, 1)
    horn = (inner_tip[0] + AERIAL_ROUND / slant, inner_tip[1] - AERIAL_ROUND * AERIAL_SPREAD / slant)     # the middle of the inner edge's bow, far to the right
    crook, on_aerial, on_brow = touch(horn, AERIAL_ROUND, brow, BROW_ROUND, CROOK)
    chin_corner = (MIDDLE - CHIN_HALF, CHIN)
    return [(MIDDLE, BROW_TOP), Arc(on_brow, brow), Arc(on_aerial, crook), Arc(inner_tip, horn), (AERIAL_OUT, TIP),
            *corner((AERIAL_OUT, TIP), CHEEK, STEP, CHEEK_BEND), *corner(CHEEK, STEP, JAW_KNEE, STEP_BEND),
            *corner(STEP, JAW_KNEE, chin_corner, JAW_BEND), *corner(JAW_KNEE, chin_corner, (MIDDLE, CHIN), CHIN_BEND), (MIDDLE, CHIN)]


def grin() -> list:
    """The left half of the opening, from the middle of its upper edge out, up into the slot, and down round the bowl to its lowest place."""
    bowl = (MIDDLE, GRIN_LOW - GRIN_ROUND)
    brow_end = (BROW_END, BROW_UNDER)
    cut_up = (BROW_END - BROW_CUT, BROW_UNDER - 1)
    side_down = (GRIN_SIDE[0] + GRIN_LEAN, GRIN_SIDE[1] + 1)
    slot = meet(brow_end, cut_up, GRIN_SIDE, side_down)                                 # where the brow's slanting end and the grin's side would meet, far above
    bend, on_side, on_bowl = blend(GRIN_SIDE, side_down, bowl, GRIN_ROUND, GRIN_BEND, within=True, low=True)
    return [(MIDDLE, BROW_UNDER), *corner((MIDDLE, BROW_UNDER), brow_end, slot, BROW_CORNER), *corner(brow_end, slot, side_down, SLOT),
            on_side, Arc(on_bowl, bend), Arc((MIDDLE, GRIN_LOW), bowl)]


def mirrored(half: list) -> list:
    """A half that begins and ends on MIDDLE, and its mirror picture after it, back to where it began. Where the half ends in a straight piece, that piece runs
    on into its mirror picture, so its end on MIDDLE is left out."""
    over = lambda place: (2 * MIDDLE - place[0], place[1])
    whole = list(half) if isinstance(half[-1], Arc) else list(half[:-1])
    for i in range(len(half) - 1, 0, -1):
        before = half[i - 1].to if isinstance(half[i - 1], Arc) else half[i - 1]
        whole.append(Arc(over(before), over(half[i].centre)) if isinstance(half[i], Arc) else over(before))
    return whole


def path(way: list) -> str:
    """A closed way as an SVG path's words."""
    d, at = f"M{n(way[0][0])} {n(way[0][1])}", way[0]
    for step in way[1:]:
        if isinstance(step, Arc):
            radius = hypot(at[0] - step.centre[0], at[1] - step.centre[1])
            turn = (at[0] - step.centre[0]) * (step.to[1] - step.centre[1]) - (at[1] - step.centre[1]) * (step.to[0] - step.centre[0])
            d, at = d + f"A{n(radius)} {n(radius)} 0 0 {int(turn > 0)} {n(step.to[0])} {n(step.to[1])}", step.to
        else:
            d, at = d + f"L{n(step[0])} {n(step[1])}", step
    return d + "Z"


def draw(name: str) -> None:
    # One mask says where there is colour: the head, and the grin taken out of it.
    layers = f'<path d="{path(mirrored(outline()))}" fill="{FULL}"/>\n<path d="{path(mirrored(grin()))}" fill="{NONE}"/>'
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n{layers}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("synthenoid")
