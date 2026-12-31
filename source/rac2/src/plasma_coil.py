"""python3 plasma_coil.py: Going Commando's symbol of the Plasma Coil, redrawn sharp: ../plasma-coil.svg (and plasma-coil-as-the-game.svg, see below).

Measured on the game's own 32 by 32 picture, point by point; the units are that picture's, a point's middle at x + 0.5, y downwards. What it shows:
a HOLDER like a horseshoe, open above, and PLASMA crackling between its two points.

  the holder   a broad U. Each arm is a HORN: its outer side stands upright in the middle and leans in above and below as a circle's piece; the hollow's side is a
               circle's piece too, and where the two meet the horn ends in a sharp point. So an arm is slim above and broad below. The hollow between the arms is a
               deep bowl with a level floor. The foot is level, and the outer sides meet it in a corner
  the holes    three in each arm, one above the other, each larger than the one above it, following the hollow's bend inwards; flat ovals, 1.2 times as wide as high
  the plasma   ONE loose shape, high up between the horns' points: a band of tongues with sharp points. Five point up (the three in the middle far over the horns),
               four hang down into the bowl (the second the longest, a blade with a straight back), and its right end is a short barb. The hollows between the
               tongues are round. It touches neither the horns (a gap of 1.6 at the left, 0.8 at the right) nor the floor: the bowl under it is empty

It is NOT a flame that rises from the floor's middle: below row 20 there is nothing between the arms, and every tongue's foot lies in rows 6 to 11.

One strength, full. The holder's wholly covered points are 255 of 255. The plasma's are all 240 or 224 (38 points, none 255), while the holder's strips of the same
width reach 255: so the game's plasma is one step of the picture's sixteen weaker (0.94). The same step counts as the picture's storing in the other symbols of this
game, and it is not seen; PLASMA_STRENGTH is the one number for it.

Mirror pictures: the holder's two halves are, but about x 16.2, not 16.0 (about 16.0 the difference from the game's is 0.013 more), and the game's right arm is
0.35 slimmer on its outer side: the square's edge at x 30 cuts it. The plasma is not mirrored, and is kept as it is.
Squeezed? Nothing here is known to be round but the holes, and they are wider than high in different degrees (1.14 to 1.30 fitted one by one); round ones are
0.0034 further from the game's. They are drawn as ovals of ONE shape, 1.2; HOLE_WIDE = 1 makes them round.

plasma-coil.svg              whole and on the picture's middle: the mirror line moved from 16.2 to 16.0, the right arm as broad as the left one (it reaches 0.15 over
                             the game's square), and the three tongues that the square's upper edge cuts made whole (they end 0.8 to 1.3 above it)
plasma-coil-as-the-game.svg  at the game's place and cut as the game's: dead straight at y 2 and at x 30

Drawn otherwise than measured, on purpose:
  the tongues  the game's end blunt, one point wide (the long blade at y 20.2, the leaf beside it at 16.2); here each ends in a sharp point 0.3 to 0.7 further on.
               Their edges are single bends; the game's waver by a quarter of a point
  the tops     the left and the right one of the three tall tongues are 1.0 and 1.2 wide where the square cuts them, and nearly parallel there; their whole points are
               closed within the picture's field, so they are slimmer in rows 2 and 3 than the game's. The middle one already narrows there: its point lies just above
  the horns    the game's end 1.2 wide with a slanting top at y 6.6; here the two bows run on until they meet, half a point higher
  the sides    one radius (15) for the outer side's upper and lower bow; fitted apart they are 15.2 and 13.8
  the foot     the outer sides run into the level foot at an angle, as if the square's lower edge cut a deeper holder off. What would be below cannot be known, and a
               deeper holder would not fit the picture; the foot is drawn as the game has it. (Round corners of 3.5 there are further from the points.)
"""
from dataclasses import dataclass
from math import cos, hypot, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
FULL, NONE = "#fff", "#000"
BOX = (2.0, 30.0)                                           # the square that the game's picture fills, and at whose sides it is cut: from, to (both ways)

# ---- the holder: its LEFT half; the right one is its mirror picture about MIDDLE
MIDDLE = 16.2                                               # in the game's picture; the whole one is moved so that this line lies on SIZE / 2
SIDE = 2.05                                                 # the outer side where it stands upright
FOOT = 30.0                                                 # the level underside
SIDE_BOW = 15.0                                             # above and below its upright piece the outer side leans in, as a circle's piece of this radius:
UPPER_FROM, LOWER_FROM = 18.0, 23.0                         # ... above this height up to the horn's point, and below that one down to the foot
HOLLOW_OUT, HOLLOW_AT, HOLLOW_BOW = 7.8, 12.9, 17.5         # the hollow's side: a circle's piece about a middle this far beyond MIDDLE, at this height, of this radius
FLOOR, FLOOR_BEND = 26.3, 6.4                               # the hollow's level floor, and the radius of the bend between side and floor
HOLES = [(4.3, 17.0, 1.4), (4.85, 21.1, 1.55), (7.0, 26.3, 2.3)]     # each hole's middle, and the radius of a circle as large as it
HOLE_WIDE = 1.2                                             # how many times as wide as high every hole is


# ---- the plasma: ONE outline, clockwise from its left end. Angles in degrees, 0 to the right, 90 downwards.
PLASMA_STRENGTH = 1.0                                       # the game's own measures 0.94 against the holder's 1 (see above)


@dataclass(frozen=True)
class Tip:
    """A sharp point. AXIS: the way from the point into its tongue; HALF: half of the angle between its two edges; REACH: how far the arriving and the leaving edge
    keep that direction (the lengths of Bezier's handles)."""
    x: float
    y: float
    axis: float
    half: float
    reach: tuple[float, float]


@dataclass(frozen=True)
class Hollow:
    """A round hollow between two tongues: the outline passes its deepest place in the direction TURN; REACH: the handles back and onwards (the larger, the wider the hollow)."""
    x: float
    y: float
    turn: float
    reach: tuple[float, float]


class Shoulder(Hollow):
    """A place where an edge bends without a corner (the same numbers as a hollow's)."""


PLASMA = [
    Tip(8.75, 14.45, -84, 21, (2.15, 2.75)),        # the left end: the first tongue down, a short one that leans out
    Tip(9.8, 5.4, 90, 22, (2.4, 1.3)),              # the first tongue up, a leaf: one bow from here down to the left end
    Hollow(12.15, 10.6, -17, (0.35, 0.8)),
    Tip(13.05, 0.7, 91, 21, (2.7, 1.95)),           # the second up: slim and upright; the square cuts it
    Hollow(14.95, 6.85, 0, (0.45, 0.35)),           # a slot between the two slim ones
    Tip(16.25, 1.2, 94, 27, (3.3, 3.5)),            # the third up, slim too; it narrows under the square's edge already
    Hollow(17.65, 9.55, 11, (0.9, 0.85)),
    Tip(21.75, 0.7, 115, 19, (3.05, 3.05)),         # the fourth up: broad at its foot, leaning in from the right; the square cuts it
    Hollow(23.05, 8.45, -22, (0.9, 0.35)),
    Tip(23.55, 6.3, 89, 21, (1.35, 1.05)),          # the fifth up, a short thorn beside the right horn's point
    Tip(24.7, 9.3, 163, 21, (0.6, 0.6)),            # the right end, a barb
    Tip(21.35, 13.0, -86, 27, (0.6, 2.9)),          # the fourth down: upright at the left, slanting at the right
    Hollow(20.05, 6.8, 180, (0.7, 0.7)),
    Tip(16.9, 16.85, -81, 27, (4.0, 3.0)),          # the third down, a leaf
    Hollow(15.45, 7.8, 180, (0.45, 0.7)),
    Shoulder(13.7, 11.6, 105, (1.3, 1.2)),          # where the web between the tongues runs into the long blade's back
    Tip(13.65, 20.9, -107, 17, (5.0, 3.0)),         # the second down, the long blade: its back straight and upright, its edge a bow
    Hollow(10.15, 10.4, 181, (0.9, 0.85)),
]


@dataclass(frozen=True)
class Arc:
    """A circle's piece (less than half of it) to the place TO."""
    to: tuple[float, float]
    centre: tuple[float, float]


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def crossing(one: tuple, one_round: float, two: tuple, two_round: float) -> tuple[float, float]:
    """The upper one of the two places where two circles cross."""
    apart = hypot(two[0] - one[0], two[1] - one[1])
    along = (one_round * one_round - two_round * two_round + apart * apart) / (2 * apart)
    off = sqrt(one_round * one_round - along * along)
    ux, uy = (two[0] - one[0]) / apart, (two[1] - one[1]) / apart
    return min(((one[0] + along * ux + s * off * uy, one[1] + along * uy - s * off * ux) for s in (1, -1)), key=lambda place: place[1])


def holder_half() -> list:
    """The left half's outline, from the foot's middle out, up the outer side to the horn's point, and down the hollow to the floor's middle."""
    upper, lower, hollow = (SIDE + SIDE_BOW, UPPER_FROM), (SIDE + SIDE_BOW, LOWER_FROM), (MIDDLE + HOLLOW_OUT, HOLLOW_AT)
    corner = (lower[0] - sqrt(SIDE_BOW ** 2 - (FOOT - LOWER_FROM) ** 2), FOOT)             # where the lower bow is cut by the foot
    point = crossing(upper, SIDE_BOW, hollow, HOLLOW_BOW)                                  # the horn's point: where the outer bow and the hollow's meet
    bend_y = FLOOR - FLOOR_BEND
    bend = (hollow[0] - sqrt((HOLLOW_BOW - FLOOR_BEND) ** 2 - (bend_y - hollow[1]) ** 2), bend_y)   # the middle of the bend between the hollow's side and its floor
    share = HOLLOW_BOW / (HOLLOW_BOW - FLOOR_BEND)
    on_side = (hollow[0] + (bend[0] - hollow[0]) * share, hollow[1] + (bend[1] - hollow[1]) * share)
    return [(MIDDLE, FOOT), corner, Arc((SIDE, LOWER_FROM), lower), (SIDE, UPPER_FROM), Arc(point, upper), Arc(on_side, hollow), Arc((bend[0], FLOOR), bend), (MIDDLE, FLOOR)]


def mirrored(half: list) -> list:
    """A half that begins and ends on MIDDLE with a level piece, and its mirror picture after it, back to where it began."""
    over = lambda place: (2 * MIDDLE - place[0], place[1])
    whole = list(half[:-1])
    for i in range(len(half) - 1, 0, -1):
        before = half[i - 1].to if isinstance(half[i - 1], Arc) else half[i - 1]
        whole.append(Arc(over(before), over(half[i].centre)) if isinstance(half[i], Arc) else over(before))
    return whole[:-1]


def holes() -> list[tuple[float, float, float, float]]:
    """All six: middle, half width, half height."""
    wide = sqrt(HOLE_WIDE)
    left = [(x, y, r * wide, r / wide) for x, y, r in HOLES]
    return left + [(2 * MIDDLE - x, y, rx, ry) for x, y, rx, ry in left]


def handles(node) -> tuple[tuple[float, float], tuple[float, float]]:
    """Where the handle of the edge that arrives at a node ends, and that of the edge that leaves it."""
    if isinstance(node, Tip): back, on, sign = radians(node.axis + node.half), radians(node.axis - node.half), 1
    else: back = on = radians(node.turn); sign = -1
    return ((node.x + sign * node.reach[0] * cos(back), node.y + sign * node.reach[0] * sin(back)), (node.x + node.reach[1] * cos(on), node.y + node.reach[1] * sin(on)))


def plasma(nodes: list = PLASMA) -> list[tuple]:
    """The outline as Bezier curves: (from, handle, handle, to), one from each node to the next."""
    after = nodes[1:] + nodes[:1]
    return [((a.x, a.y), handles(a)[1], handles(b)[0], (b.x, b.y)) for a, b in zip(nodes, after)]


def path(way: list, right: float) -> str:
    """A closed way of straight pieces and circles' pieces as an SVG path's words, moved RIGHT."""
    place = lambda p: f"{n(p[0] + right)} {n(p[1])}"
    d, at = "M" + place(way[0]), way[0]
    for step in way[1:]:
        if isinstance(step, Arc):
            radius = hypot(at[0] - step.centre[0], at[1] - step.centre[1])
            turn = (at[0] - step.centre[0]) * (step.to[1] - step.centre[1]) - (at[1] - step.centre[1]) * (step.to[0] - step.centre[0])
            d, at = d + f"A{n(radius)} {n(radius)} 0 0 {int(turn > 0)} {place(step.to)}", step.to
        else:
            d, at = d + "L" + place(step), step
    return d + "Z"


def curves(pieces: list[tuple], right: float) -> str:
    """A closed way of Bezier curves as an SVG path's words, moved RIGHT."""
    place = lambda p: f"{n(p[0] + right)} {n(p[1])}"
    return "M" + place(pieces[0][0]) + "".join(f"C{place(a)} {place(b)} {place(to)}" for _, a, b, to in pieces) + "Z"


def draw(name: str, as_the_game: bool) -> None:
    # The whole one has its mirror line on the picture's middle; the other stands at the game's place.
    right = 0.0 if as_the_game else SIZE / 2 - MIDDLE
    # One mask says how strong the colour is at each place: the holder, the holes taken out of it, the plasma (which touches nothing).
    grey = "#" + f"{round(PLASMA_STRENGTH * 255):02x}" * 3
    layers = [f'<path d="{path(mirrored(holder_half()), right)}" fill="{FULL}"/>',
              *(f'<ellipse cx="{n(x + right)}" cy="{n(y)}" rx="{n(rx)}" ry="{n(ry)}" fill="{NONE}"/>' for x, y, rx, ry in holes()),
              f'<path d="{curves(plasma(), right)}" fill="{grey}"/>']
    if as_the_game:                                         # cut where the game's square cuts it: above, and at the right
        layers += [f'<rect x="0" y="0" width="{SIZE}" height="{n(BOX[0])}" fill="{NONE}"/>', f'<rect x="{n(BOX[1])}" y="0" width="{n(SIZE - BOX[1])}" height="{SIZE}" fill="{NONE}"/>']
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n' + "\n".join(layers) + "\n</mask>"
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("plasma-coil", as_the_game=False)
    draw("plasma-coil-as-the-game", as_the_game=True)
