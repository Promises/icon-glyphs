"""python3 spiderbot_glove.py: Going Commando's symbol of the Spiderbot Glove, redrawn sharp: ../spiderbot-glove.svg.

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows the small robot
spider that the glove throws, from above, its abdomen at the top and its head at the foot of the picture: it walks down the picture. Left and right are mirrors about
x = 15.5 (the middle of column 15, not 16.0): no point of the game's differs from its mirror by more than 0.35, all of them together by two points' worth of 339.
One strength only, the full one: 217 points are wholly covered; every weaker one lies on an edge, between two legs or in the eye.

  the abdomen  an egg with its NARROW end up, widest at 10.5 (9.6 across), its flanks nearly straight; from 3.9 down into the head
  the waist    a short neck, 2.6 across, between abdomen and head; a dark notch at each side of it parts it from the legs
  the head     an oval, wider than high (7.8 by 6.3), about 20.5
  the eye      a round hole in the head, 2.6 across, a little under its middle
  the fangs    two, under the head: each comes out at a lower flank of the head, bends inwards in one bow and ends in a blunt point; the two points leave a gap
  the legs     four a side. Each is two stretches with a sharp knee between, and is widest AT THE KNEE:
               first    up beside the abdomen: from the head's shoulder steeply up and out to a knee at (7.4, 9.0), then up and IN to a foot above the abdomen
               second   outside the first: it runs into the first leg shortly before the head, from a knee at (4.1, 10.5); from there nearly straight up
               third    out and a little up from the head's flank to a pointed knee at (5.45, 15.35), then down in a bow that bulges outwards
               fourth   level out of the head to a knee at (8.4, 20.05), there square down, then bowing in under the animal to the foot of the picture

The picture is not in this game's usual square of 28 by 28: it fills columns 2 to 28 and ALL rows. The feet of the first and the fourth leg are cut by the box, flat,
at 0.95 and at 31.09 (the rows 1 and 30 are covered as widely as the leg is, the rows 0 and 31 hardly at all); the two other feet end free and blunt.
No ring is in the head and no second eye: the dark marks in it are the one eye, and under it the gap between the head and the two fangs.

Shrunk to 32 by 32 this drawing differs from the game's by 0.039 of the full strength on the average; 0.035 with the two feet cut as the box cuts them.

The choice of two: the legs thickest at the knee, as measured. The other drawing had every leg 1.5 wide all along, in the manner of this game's
other signs (0.046); it is not drawn here.

Drawn otherwise than measured, and why:
  the widths   one rule for all four legs: 1.2 at the root, 1.8 at the knee, 1.3 at the foot; the second leg thins to 0.5 where it runs into the first. Fitted each on
               its own, the legs have: roots 1.23, 0.48, 1.01, 1.26; knees 1.70, 1.68, 1.81, 2.11; feet 1.47, 1.06, 1.45, 1.15. That all four are thickest at the knee
               is measured; a round joint there (a disc) on thin even legs was tried and fits worse (0.043 against 0.035, the feet cut), and an even width of 1.5
               without it reaches 0.040 at its best
  the feet     the two that the box cut are whole: they reach 0.55 further and end round, as the two free ones do, 0.4 inside the picture's edge
  the mirror   is exact. The game's abdomen leans 0.15 to the right at its top, and its eye lies 0.1 to the left
  the fourth   leg leaves level and turns square down at its knee. Fitted freely it rises by 0.5 on its 4.7 towards the knee
  the bows     of the third and the fourth leg are one bend each. The game's fourth leg bends more in its rows 24 to 26 and is straighter before and after
  the head     is an oval and the eye a circle. The game's head is 0.25 deeper in the middle of its foot (one point), and its eye 0.3 wider than high. Where the
               legs' roots lie inside the head cannot be seen: the picture is solid there
  the fangs    are one bow each, growing thinner. The game's turn more tightly, nearly square, at their lowest place
  the knees    are sharp. The corner point of the fourth leg's knee is half covered in the game's, which a sharp corner and a slightly round one both give
  the gap      between the second and the third leg ends blunt, on a short piece (1.2) of the first leg's own edge: the second leg runs into the first where it
               was measured to, and the third leg's edge reaches the first one further down"""
from math import hypot
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
AXIS = 15.5                                 # the mirror line: the middle of column 15

# The abdomen, an egg with its narrow end up: the y of its top, of its widest place and of its end (which lies in the head); half its width; and how far its outline is
# drawn out level at the top, upright above and below the widest place, and level at the end.
ABDOMEN = dict(top=3.9, widest=10.5, end=17.8, half=4.8, pulls=(2.1, 1.7, 1.2, 1.65))
NECK = (1.3, 15.0, 18.6)                    # the waist: half its width, from, to (it begins in the abdomen and ends in the head)
HEAD = (20.5, 3.9, 3.15)                    # an oval: the y of its middle, half its width, half its height
EYE = (21.1, 1.3)                           # the round hole in the head: the y of its middle, its radius

# The legs of the left half, from the front one (which reaches up beside the abdomen) to the hind one. Each: its places from the body outwards (root, knee, foot), and for
# its two stretches the place that bows it (None: straight). A root lies inside the head.
LEGS = dict(
    first=dict(places=((13.0, 19.1), (7.4, 9.0), (11.4, 1.0)), bows=(None, None)),
    second=dict(places=(None, (4.1, 10.5), (3.25, 4.2)), bows=(None, None)),                # its root: see SECOND_LEAVES
    third=dict(places=((13.0, 19.4), (5.45, 15.35), (6.15, 26.85)), bows=(None, (3.6, 20.1))),
    fourth=dict(places=((13.0, 20.05), (8.4, 20.05), (11.85, 31.05)), bows=(None, (8.4, 25.6))),
)
WIDTHS = (1.2, 1.8, 1.3)                    # how wide a leg is at its root, at its knee and at its foot
SECOND_LEAVES, SECOND_ENDS = 0.82, 0.5      # the second leg runs into the first one, this share of the way from the first one's knee to its root, and is this wide there

FANG = dict(places=((13.6, 22.4), (14.75, 25.8)), bows=((11.8, 25.35),), widths=(1.9, 0.7))


def number(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".") if abs(v) >= 0.0005 else "0"


def unit(v):
    long = hypot(*v)
    return v[0] / long, v[1] / long


def meet(a, da, b, db):
    """Where the line through A along DA meets the one through B along DB; None if they run alike."""
    cross = da[0] * db[1] - da[1] * db[0]
    if abs(cross) < 1e-6 * hypot(*da) * hypot(*db): return None
    t = ((b[0] - a[0]) * db[1] - (b[1] - a[1]) * db[0]) / cross
    return a[0] + da[0] * t, a[1] + da[1] * t


def egg(top, widest, end, half, pulls):
    """A closed outline, the same left and right of the axis: steps of ("M", place), ("C", pull, pull, place), ("Z",)."""
    at_top, above, below, at_end = pulls
    side = lambda s: [(AXIS + s * at_top, top), (AXIS + s * half, widest - above), (AXIS + s * half, widest), (AXIS + s * half, widest + below),
                      (AXIS + s * at_end, end), (AXIS, end)]
    l, r = side(-1), side(1)
    return [("M", (AXIS, top)), ("C", *l[0:3]), ("C", *l[3:6]), ("C", r[4], r[3], r[2]), ("C", r[1], r[0], (AXIS, top)), ("Z",)]


def limb(places, bows, widths, onto=None):
    """The outline of a limb that is WIDTHS wide at its PLACES, with a sharp corner at each place between and a round end: steps as egg() gives them, and ("L", place),
    ("Q", pull, place). ONTO, two places: the limb does not end square at its root but on the line through them (the middle line of the limb that it leaves), so that
    no corner of it shows."""
    def edge(side):
        """One edge, from the root to the end: for each stretch where it begins, the place that bows it or None, and where it ends."""
        stretches = []
        for k, bow in enumerate(bows):
            p, q = places[k], places[k + 1]
            t0, t1 = (unit((bow[0] - p[0], bow[1] - p[1])), unit((q[0] - bow[0], q[1] - bow[1]))) if bow else (unit((q[0] - p[0], q[1] - p[1])),) * 2
            a = p[0] + side * t0[1] * widths[k] / 2, p[1] - side * t0[0] * widths[k] / 2
            b = q[0] + side * t1[1] * widths[k + 1] / 2, q[1] - side * t1[0] * widths[k + 1] / 2
            straight = b[0] - a[0], b[1] - a[1]                  # a straight stretch that grows thinner: its edge does not run quite as its middle does
            stretches.append([a, b, t0, t1] if bow else [a, b, straight, straight])
        for one, two in zip(stretches, stretches[1:]):          # the corner between two stretches: where their edges meet
            one[1] = two[0] = meet(one[1], one[3], two[0], two[2]) or one[1]
        if onto:
            first = stretches[0]
            first[0] = meet(first[0], first[2], onto[0], (onto[1][0] - onto[0][0], onto[1][1] - onto[0][1])) or first[0]
        return [(a, meet(a, d0, b, d1) if bow else None, b) for (a, b, d0, d1), bow in zip(stretches, bows)]

    left, right = edge(1), edge(-1)
    reach = widths[-1] / 2 * 4 / 3                              # one curve drawn out this far is half a circle, nearly
    steps = [("M", left[0][0])]
    for a, pull, b in left: steps.append(("Q", pull, b) if pull else ("L", b))
    ends = []                                                   # the round end goes on as each edge arrives, so that a limb that grows thinner has no knob
    for a, pull, b in (left[-1], right[-1]):
        along = unit((b[0] - (pull or a)[0], b[1] - (pull or a)[1]))
        ends.append((b[0] + along[0] * reach, b[1] + along[1] * reach))
    steps.append(("C", *ends, right[-1][2]))
    for a, pull, b in reversed(right): steps.append(("Q", pull, a) if pull else ("L", a))
    return steps + [("Z",)]


def half():
    """The limbs of the left half: the four legs and the fang."""
    root, knee = LEGS["first"]["places"][:2]
    leaves = knee[0] + SECOND_LEAVES * (root[0] - knee[0]), knee[1] + SECOND_LEAVES * (root[1] - knee[1])
    out = []
    for name, leg in LEGS.items():
        second = name == "second"
        widths = (SECOND_ENDS, *WIDTHS[1:]) if second else WIDTHS
        out.append(limb((leaves, *leg["places"][1:]) if second else leg["places"], leg["bows"], widths, onto=(knee, root) if second else None))
    return out + [limb(**FANG)]


def whole():
    """What lies on the axis: the abdomen and the neck, as outlines; the head and the eye are an oval and a circle."""
    wide, start, stop = NECK
    return [egg(**ABDOMEN), [("M", (AXIS - wide, start)), ("L", (AXIS + wide, start)), ("L", (AXIS + wide, stop)), ("L", (AXIS - wide, stop)), ("Z",)]]


def d(steps) -> str:
    return "".join(step[0] + " ".join(f"{number(p[0])} {number(p[1])}" for p in step[1:]) for step in steps)


def draw(name: str) -> None:
    # One mask says how strong the colour is at each place: here full (white) or nothing (black). The limbs' roots lie inside the head, so no end of theirs shows.
    limbs = "\n".join(f'<path d="{d(steps)}"/>' for steps in half())
    middle = "\n".join(f'<path d="{d(steps)}"/>' for steps in whole())
    mask = (f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n<g fill="#fff">\n{middle}\n'
            f'<ellipse cx="{number(AXIS)}" cy="{number(HEAD[0])}" rx="{number(HEAD[1])}" ry="{number(HEAD[2])}"/>\n<g>\n{limbs}\n</g>\n'
            f'<g transform="translate({number(2 * AXIS)} 0) scale(-1 1)">\n{limbs}\n</g>\n</g>\n'
            f'<circle cx="{number(AXIS)}" cy="{number(EYE[0])}" r="{number(EYE[1])}" fill="#000"/>\n</mask>')
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("spiderbot-glove")
