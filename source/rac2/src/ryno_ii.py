"""python3 ryno_ii.py: Going Commando's symbol of the RYNO II, redrawn sharp: ../ryno-ii.svg (and ryno-ii-as-the-game.svg, see below).

Measured on the game's own 32 by 32 picture point by point (these are its units, 0 to 32; a point's middle is at x + 0.5, y downwards). What it shows: the MUSHROOM
CLOUD of a great blast, as a flat sign. Its parts, each a named number below:

  the cap      ONE oval, 28 wide, 7.5 above its widest place and 7.35 below it; a little leaner beside its two ends than a true oval and a little fuller beside its
               top. Its underside is hollowed out: a flat roof that bends down by 18 degrees to both sides, into a pocket with a round end. What is left of the
               oval under the pockets are the two CURLS: horns that roll under and end blunt, 1.6 short of the stem
  its inside   everything in the cap that lies more than 2 from its edge (the hollow's edge too) is a little weaker than the rim: 0.935 against 1
  the stem     a head with a domed top in the hollow, 1.4 clear of the roof; a neck; a shaft that narrows a little downwards
  its foot     flares out like a bell, is cut off flat underneath, and has a pointed arch cut into it from below, so that it stands on two toes
  the bar      a flat line through the foot, from wall to wall, as thick as the ground line: the top of the blast along the ground
  the walls    at each end of the bar a ragged wall down to the ground. On the left: a splinter that stands up through the bar's end, one long spike outwards,
               level on top, and a post. On the right: a spike that stands on the bar, a second one at the bar's end, two teeth outwards, one inwards and one
               under the bar. Bar, walls and ground close round an EMPTY field: the blast at the ground is drawn as its outline, as the Blitz Gun's bang is
  the ground   a thin straight line; it runs on a point further than the left wall's foot and half a point further than the right one's
  the chips    six loose ones: three outside on the left, one outside on the right, two in the field (the large one of these is what looks like a low rise
               under the stem; it does not touch the ground line)

Two strengths: 1, and 0.935 for the cap's inside. The inside's points are 238 and 240 of 255, in rings one point wide that differ by ONE step of the game's own 128:
that is what a shrinking leaves, not a pattern. The rim is real and regular: 2 wide all round, with a hard step. CAP_INSIDE = 1 leaves the inside out; it shows on
the enlarged picture and hardly at a symbol's size in the game.

What was tested:
  mirrored     the cap is: about x 16.0, rows 2 to 10 differ by 0.3 hundredths of what is there; with the curls by 1.2. The stem's shaft is, about 15.85 (0.05 either
               way, row by row). The foot is in itself, but about 16.9 to 17.0: it stands a point to the right of its shaft. The walls and chips are not (rows 18 to 28: 39 hundredths):
               they answer one another (a spike up, a tooth out at y 25, a chip far out at y 23.8), none has its twin
  squeezed     nothing in the picture has to be round, so there is little to hold on to; the cap's rim is as wide on top as at its ends (2.0), which speaks against
               it. The picture does fill the 28 by 28 square to all four sides, and nothing is cut at them: the cap's ends and top are whole

ryno-ii.svg              cap, stem and foot all on x 16, so that the sign's body is the same left and right
ryno-ii-as-the-game.svg  the shaft on 15.85 and the foot on 16.95, as the game has them: the stem sways to the right at its foot

Drawn otherwise than measured, on purpose:
  the middles  see above: in ryno-ii.svg the foot stands 0.95 left of the game's and the shaft 0.15 right; this alone is a third of the difference that is left
               (0.023 against 0.015)
  the curls    the left one ends at x 11.6, rounded; the right one at x 20.0, cut straight. Here both end 4.25 from the middle, blunt and round. The game's left
               curl is a little leaner along its outside than the right one; here both follow the one oval
  the stem     one point in its head (x 16, y 14) has the cap's weaker strength; left out. The right toe is a third of a point wider than the left one; here the same
  the walls    straight sides and sharp points for what is blurred steps of one or two points; the left wall's post is 1.35 wide and the right wall 2 to 2.5, as
               measured. Under the bar's right end the game's has a square notch (the bar runs on a point past the wall); here it is a plain angle. The long
               spike's dip (x 7, y 25: 0.79 between 1 and 0.95) is left out
  the chips    the game's are one or two points each, blurred; here angular and at full strength, as large as their points' sum. Left out: the faint trail under
               the small chip on the left (x 5 to 6, y 23 to 24: 0.07 to 0.14)"""
from math import cos, hypot, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent

MIDDLE = 16.0                                           # the line that cap and stem are mirrored about
SHAFT_AS_THE_GAME, FOOT_AS_THE_GAME = 15.85, 16.95      # where the game's picture has the middle of the stem's shaft, and of its foot

# The cap: one oval. Its underside is hollowed out, so that its two ends are left as curls that roll under.
CAP_Y, CAP_HALF, CAP_HIGH, CAP_LOW = 9.5, 14.0, 7.5, 7.35  # y of its widest place; half its width; how far it reaches above that place, and how far its curls would below it
CAP_FULL = (0.50, 0.575)                                # how full the oval is: its curves' handles beside the two ends, and beside top and foot (a true oval: 0.5523 for both)
CAP_INSIDE, RIM = 0.935, 2.0                            # the cap's inside against the rim's 1 (1 leaves it out); how wide the rim is
UNDER = 11.0                                            # y of the flat underside, the hollow's roof
# The hollow under a curl is a wedge that closes outwards, with a round end: the roof bends down by WEDGE degrees, the curl's inner side rises by as much.
WEDGE, POCKET, POCKET_ROUND = 18.0, (6.55, 12.72), 0.85  # the round end's middle (how far from MIDDLE, y) and its radius
ROOF_BEND = 1.2                                         # how far to both sides the roof's bend is rounded
CURL, CURL_ROUND = 4.85, 0.8                            # where a curl's sides end, from MIDDLE; how far its blunt end bulges beyond (as the handles' length)

# The stem: a head with a domed top under the cap, a neck, a shaft that narrows a little down to the waist, and a foot that flares out like a bell.
HEAD_TOP, HEAD_Y, HEAD = 12.4, 13.5, 3.45               # y of the dome's top, y of the widest place, half its width there
NECK_Y, NECK = 16.6, 2.55                               # where the head has drawn in to the shaft
WAIST_Y, WAIST = 20.3, 2.26                             # y of the narrowest place, half its width there
HEAD_HANDLES = (0.6, 2.2)                               # how the side leaves the head, and how it arrives at the neck (handles' lengths)

# The foot: the bell, cut off flat underneath, with a pointed arch cut into it from below.
BELL, BELL_FOOT = 4.85, 24.95                           # how far from the foot's middle the bell's rim stands; y of its flat underside
BELL_HANDLES = (0.7, (1.8, 3.0))                        # the flare's handles: on along the shaft, and back from the rim (in, up)
ARCH, ARCH_TOP = 3.1, 22.15                             # half the arch's width at the underside; y of its point
ARCH_HANDLES = ((0.1, 1.5), (1.1, 0.4))                 # from the underside (in, up), and back from the point (out, down)

GROUND = (4.29, 27.47, 28.9, 30.0)                      # the ground line: its left and right end, its upper and lower edge
BAR_TOP, BAR_FOOT, BAR_INTO = 22.95, 24.0, 3.3          # the bar through the foot: its upper and lower edge; how far from the foot's middle its two halves end, inside the bell

# The ragged walls with their half of the bar: corners, clockwise, from the bar's upper edge at the bell; each ends inside the ground line.
LEFT_WALL = [(10.3, 22.48), (9.3, 21.25), (8.1, 20.7),                  # up the splinter that stands through the bar's end, and over its slanting top
             (9.05, 23.4), (9.0, 24.95), (4.6, 24.95),                 # down its outer side; out along the long spike to its point
             (6.35, 26.4), (6.8, 27.6), (5.4, 28.95), (5.4, 29.5),      # back under it, down the post, out along its foot
             (8.05, 29.5), (8.05, 27.0), (9.75, 26.5), (10.45, 24.0)]   # up the post's inner side, to the splinter's lower end, up to the bar's lower edge
RIGHT_WALL = [(21.1, 22.95), (22.75, 19.6), (23.0, 23.12),              # the spike that stands on the bar
              (24.5, 23.12), (26.9, 22.15), (25.2, 24.5),              # the spike at the bar's end, up and out
              (27.7, 25.4), (25.8, 26.45), (28.45, 27.4),               # the two teeth outwards
              (27.0, 28.95), (27.0, 29.5), (24.5, 29.5), (24.5, 28.1),  # down to the ground, and up the inner side
              (23.45, 27.55), (24.0, 25.1), (21.9, 24.0)]              # the tooth inwards; the tooth under the bar

# The loose chips: x, y of the middle, half the length, half the width, how the length is turned (degrees, clockwise from the right).
CHIPS = [(7.22, 19.4, 1.1, 0.84, 80), (3.05, 23.8, 0.9, 0.65, 45), (5.45, 22.5, 0.7, 0.52, 80),    # left: above the splinter; far out; the small one between them
         (28.4, 23.9, 0.9, 0.65, -50),                                                              # right: far out
         (16.8, 27.3, 1.15, 0.95, 10), (19.5, 26.5, 0.65, 0.5, -30)]                                # in the field: the large one over the ground, a small one


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def at(x: float, y: float) -> str: return f"{n(x)} {n(y)}"


def grey(strength: float) -> str: return "#" + f"{round(strength * 255):02x}" * 3


def outline(start, pieces) -> str:
    """A closed outline: a line ("L", end), a curve ("C", handle, handle, end) or part of an oval ("A", half width, half height, turning clockwise or not, end)."""
    words = ["M" + at(*start)]
    for piece in pieces:
        if piece[0] == "L": words.append("L" + at(*piece[1]))
        elif piece[0] == "C": words.append("C" + " ".join(at(*p) for p in piece[1:]))
        else: words.append(f"A{n(piece[1])} {n(piece[2])} 0 0 {piece[3]} " + at(*piece[4]))
    return "".join(words) + "Z"


def back(start, pieces):
    """The same pieces walked from their end to their start."""
    ends = [start] + [piece[-1] for piece in pieces]
    turned = []
    for i in range(len(pieces) - 1, -1, -1):
        piece = pieces[i]
        if piece[0] == "L": turned.append(("L", ends[i]))
        elif piece[0] == "C": turned.append(("C", piece[2], piece[1], ends[i]))
        else: turned.append(("A", piece[1], piece[2], 1 - piece[3], ends[i]))
    return turned


def both_sides(start, side) -> str:
    """An outline from one half: down the left side from START, and back up the right side."""
    return outline(start, side(-1) + back(start, side(+1)))


def cut(curve, where):
    """The first part of a curve of four points, up to the place where WHERE(point) turns from above 0 to below; and the way it runs on there."""
    between = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    def parts(t):
        a, b, c = (between(curve[i], curve[i + 1], t) for i in range(3))
        ab, bc = between(a, b, t), between(b, c, t)
        return a, ab, between(ab, bc, t), bc
    low, high = 0.0, 1.0
    for _ in range(50):
        half = (low + high) / 2
        if where(parts(half)[2]) > 0: low = half
        else: high = half
    a, ab, end, bc = parts(low)
    onward = (bc[0] - ab[0], bc[1] - ab[1])
    return (a, ab, end), (onward[0] / hypot(*onward), onward[1] / hypot(*onward))


def oval(s: int, inside: float):
    """Half the cap's oval, INSIDE smaller all round: its upper quarter from the top's middle to its widest place, and the four points of its lower quarter."""
    x = lambda out: MIDDLE + s * out
    half, high, low = CAP_HALF - inside, CAP_HIGH - inside, CAP_LOW - inside
    beside_end, beside_top = CAP_FULL
    wide = (x(half), CAP_Y)
    return (("C", (x(beside_top * half), CAP_Y - high), (x(half), CAP_Y - beside_end * high), wide),
            (wide, (x(half), CAP_Y + beside_end * low), (x(beside_top * half), CAP_Y + low), (MIDDLE, CAP_Y + low)))


def hollow(s: int, wider: float):
    """Half the hollow, WIDER all round: where its round end begins (below) and ends (above), that end's middle and radius, and its roof from the slope to the middle."""
    lean = radians(WEDGE)
    (out, y), r, roof = POCKET, POCKET_ROUND + wider, UNDER - wider
    middle = (MIDDLE + s * out, y)
    below, above = (middle[0] + r * s * sin(lean), y + r * cos(lean)), (middle[0] + r * s * sin(lean), y - r * cos(lean))
    up_the_slope = (-s * cos(lean), -sin(lean))                                 # along the roof's slope, towards the middle
    far = (above[1] - roof) / sin(lean)
    bend = (above[0] + far * up_the_slope[0], roof)                             # where the roof would bend, were the bend sharp
    before, after = (bend[0] - ROOF_BEND * up_the_slope[0], bend[1] - ROOF_BEND * up_the_slope[1]), (bend[0] - s * ROOF_BEND, roof)
    towards = lambda a, b: (a[0] + (b[0] - a[0]) * 2 / 3, a[1] + (b[1] - a[1]) * 2 / 3)
    return below, above, middle, r, [("L", before), ("C", towards(before, bend), towards(after, bend), after), ("L", (MIDDLE, roof))]


def cap_side(s: int):
    """Half the cap, from the top's middle: over the outside to the curl's end, round it, along the curl's inner side, round the hollow's end and along the roof to its middle."""
    upper, quarter = oval(s, 0)
    (handle, handle_2, under), onward = cut(quarter, lambda point: abs(point[0] - MIDDLE) - CURL)
    below, above, _, r, roof = hollow(s, 0)
    lean = radians(WEDGE)
    down_the_curl = (-s * cos(lean), sin(lean))                                 # along the curl's inner side, towards the middle
    far = (abs(below[0] - MIDDLE) - CURL) / cos(lean)
    inner = (below[0] + far * down_the_curl[0], below[1] + far * down_the_curl[1])
    return [upper, ("C", handle, handle_2, under),
            ("C", (under[0] + CURL_ROUND * onward[0], under[1] + CURL_ROUND * onward[1]), (inner[0] + CURL_ROUND * down_the_curl[0], inner[1] + CURL_ROUND * down_the_curl[1]), inner),
            ("L", below), ("A", r, r, int(s < 0), above)] + roof


def inside_side(s: int):
    """Half the cap's inside: the oval and the hollow's edge, each RIM further in. It runs out to a point in the root of the curl, where the two meet."""
    upper, quarter = oval(s, RIM)
    _, above, middle, r, roof = hollow(s, RIM)
    (handle, handle_2, meet), _ = cut(quarter, lambda point: hypot(point[0] - middle[0], point[1] - middle[1]) - r)
    return [upper, ("C", handle, handle_2, meet), ("A", r, r, int(s < 0), above)] + roof


def stem_side(s: int, shaft_x: float, foot_x: float):
    """Half the stem, from the dome's top: round the head, in to the neck, down the shaft, out along the bell to its rim, along the underside and up the arch to its point."""
    x, foot = (lambda out: shaft_x + s * out), (lambda out: foot_x + s * out)
    leave, arrive = HEAD_HANDLES
    on, (back_in, back_up) = BELL_HANDLES
    (arch_in, arch_up), (point_out, point_down) = ARCH_HANDLES
    narrows = (WAIST - NECK) / (WAIST_Y - NECK_Y)                               # how much the shaft narrows for each unit down
    return [("A", HEAD, HEAD_Y - HEAD_TOP, int(s > 0), (x(HEAD), HEAD_Y)),
            ("C", (x(HEAD), HEAD_Y + leave), (x(NECK - narrows * arrive), NECK_Y - arrive), (x(NECK), NECK_Y)),
            ("L", (x(WAIST), WAIST_Y)),
            ("C", (x(WAIST + narrows * on), WAIST_Y + on), (foot(BELL - back_in), BELL_FOOT - back_up), (foot(BELL), BELL_FOOT)),
            ("L", (foot(ARCH), BELL_FOOT)),
            ("C", (foot(ARCH - arch_in), BELL_FOOT - arch_up), (foot(point_out), ARCH_TOP + point_down), (foot_x, ARCH_TOP))]


def corners(points) -> str: return "M" + "L".join(at(*p) for p in points) + "Z"


def chip(x, y, long, wide, turned) -> str:
    """A chip: four corners, none opposite another, so that it looks broken and not like a diamond."""
    return (f'<path d="{corners(((-long, -0.35 * wide), (0.25 * long, -wide), (long, 0.25 * wide), (-0.35 * long, wide)))}" '
            f'transform="translate({n(x)} {n(y)}) rotate({n(turned)})" fill="#fff"/>')


def draw(name: str, shaft_x: float = MIDDLE, foot_x: float = MIDDLE) -> None:
    shape = lambda d, strength=1.0: f'<path d="{d}" fill="{grey(strength)}"/>'
    left, right, top, foot = GROUND
    walls = [[(foot_x - BAR_INTO, BAR_TOP)] + LEFT_WALL + [(foot_x - BAR_INTO, BAR_FOOT)], [(foot_x + BAR_INTO, BAR_TOP)] + RIGHT_WALL + [(foot_x + BAR_INTO, BAR_FOOT)]]
    stem = outline((shaft_x, HEAD_TOP), stem_side(-1, shaft_x, foot_x) + back((shaft_x, HEAD_TOP), stem_side(+1, shaft_x, foot_x)))
    parts = [shape(both_sides((MIDDLE, CAP_Y - CAP_HIGH), cap_side))]
    if CAP_INSIDE < 1: parts.append(shape(both_sides((MIDDLE, CAP_Y - CAP_HIGH + RIM), inside_side), CAP_INSIDE))
    parts += [shape(stem)] + [shape(corners(p)) for p in walls]
    parts += [f'<rect x="{n(left)}" y="{n(top)}" width="{n(right - left)}" height="{n(foot - top)}" fill="#fff"/>']
    parts += [chip(*c) for c in CHIPS]
    mask = '<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n' + "\n".join(parts) + "\n</mask>"
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("ryno-ii")
    draw("ryno-ii-as-the-game", SHAFT_AS_THE_GAME, FOOT_AS_THE_GAME)
