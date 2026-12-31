"""python3 shield_charger.py: Going Commando's symbol of the Shield Charger, redrawn sharp: ../shield-charger.svg.

Measured on the game's own 32 by 32 picture, point by point; the units are that picture's, a point's middle at x + 0.5. What it shows: the HERO INSIDE
HIS SHIELD. A little figure stands with its arms held out level and its legs apart, in a thin round ring that has sixteen short thick pieces on its outside. The figure is
read as Ratchet, by the two pointed ears at the corners of a wide head: the Decoy Glove's symbol of this game shows the same figure (ears, a low crown between them, a
thin neck, level arms with a thumb on each hand), there on a stand, as a dummy. Everything has ONE strength, full: the game's has no other on any wholly covered point.

  the ring     a true circle about (16, 16), one thin line all round, nowhere broken. The picture is not squeezed: it is 28 wide and 28 high, and the pieces that
               stand to both sides of a diagonal are mirror pictures of each other
  the teeth    sixteen short thick pieces of the ring, outwards only (its inner edge runs through), evenly round it, a sixteenth of a turn apart; none stands straight
               up, down, left or right: each of those places lies midway between two
  the head     wide above, narrowing to a blunt chin: a low round crown in the middle, a sharp dip beside it, and from the dip a straight edge up and out to the ear's
               tip at the head's outer corner; the ear's outer edge upright, then a round cheek and a straight jaw slanting in to the chin; under it a thin neck
  the arms     level, to both sides: a slim upper arm that tapers a little towards the elbow, and beyond a step a thicker GLOVE with a round end (the fist), a thumb
               on its top (a fin: rising slowly from the cuff, falling steeply towards the fist) and a shallow round hollow in its underside under the thumb (the
               wrist, between cuff and fist). The gloves end a point short of the ring
  the body     slim, with a waist: its side is one bow from the armpit down into the leg's outer edge
  the legs     apart, each leaning out by 30 degrees; their outer edges straight, the gap between them one round arch from heel to heel
  the boots    pointing out: a blunt end, the top rising a little towards it, the sole level under the heel and bowing up to the toe

Drawn otherwise than measured, on purpose:
  the head     measures 0.2 of a point to the right of the line that the ring, the arms, the body and the legs are mirrored about (x 16.0); here it stands on that line
               (that costs 0.0017 of the mean difference)
  the teeth    the game's sixteen differ from each other by up to 0.3 of a point in place, and in size too (the upper two stand 0.16 to the left); here all are alike
               and evenly placed, at the mean of the sixteen
  the ring     its radius and width are taken from how much of it there is in all (the nearest fit point by point is a line of 1.1 at 12.67: the game's picture is a
               little soft, and that makes a thin line seem wider)
  the gloves   the right one measures 0.15 higher than the left one, the two thumbs differ in strength (0.64 and 0.89 of a point); here both are the mean, mirrored.
               The thumb's tip is rounded a little
  the body     between y 17.5 and 18.9 the game's is nearly a straight stem with a soft corner below; here one bow, so that the outline flows. The legs' lean measures
               29.9 degrees; here 30
  leftovers    three faint points (0.09 to 0.19) outside the ring at (8, 3) and (23, 3) and above the right thumb at (23, 11) are left out"""
from dataclasses import dataclass
from math import cos, hypot, pi, sin, tan
from pathlib import Path

HERE = Path(__file__).resolve().parent
MIDDLE = (16.0, 16.0)                                       # the ring's middle; the figure is mirrored about its x

# The shield.
RING, RING_WIDE = 12.63, 1.05                               # the radius of the ring's middle line; how wide the line is
TEETH = 16                                                  # the thick pieces, evenly round the ring; the first stands half a step from straight up
TOOTH_OUT, TOOTH_LONG = 14.15, 9.4                          # how far from the middle a piece's outer edge is; how long it is along the ring, in degrees

# The figure. Everything below is its RIGHT half's; a place is (how far from the mirror line, y).
CROWN = 7.3                                                 # the head's top in the middle, a low round rise between the ears
DIP = (2.3, 8.25)                                           # the lowest place between the crown and an ear
EAR_TIP = (6.05, 6.3)                                       # the ear's tip, the head's upper outer corner
JAW, JAW_SOFT = (6.05, 8.45), 0.85                          # where the ear's outer edge turns in towards the chin; how far before the corner the bend begins
CHIN = (2.3, 12.5)                                          # where the jaw's line ends, beside the neck
NECK = (0.65, 13.0)                                         # half the neck's width; where the neck leaves the chin

ARM_TOP = 14.0                                              # the upper arm's level top
ARMPIT = (2.1, 16.0)                                        # where the upper arm's underside leaves the body
ELBOW = 15.25                                               # the underside's outer end, at the glove's cuff
GLOVE = (4.1, 10.85, 13.4, 16.2)                            # the glove: from, to (from the mirror line); its top and its underside
FIST = 1.05                                                 # the radius of the bends at the glove's outer end
THUMB = ((5.9, 7.85, 8.15), 11.9)                           # the thumb, a fin on the glove's top: where it begins, its tip, its outer foot; the tip's y
THUMB_SOFT = 0.3                                            # how far before its tip the thumb's round end begins
WRIST = (5.7, 8.3, 0.45)                                    # a hollow in the glove's underside: from, to, how deep (0: none)

LEG_LEAN = 30.0                                             # the leg's outer edge, a straight line up from ANKLE: how many degrees it leans out from upright
WAIST, HIP = 17.8, 19.6                                     # the body's side is ONE bow from the armpit to the leg's edge at HIP, pulled by that edge's place at WAIST
ANKLE = (4.2, 24.05)                                        # where the leg's outer edge meets the boot's top
TOE_TOP, TOE_LOW = (7.0, 23.65), (7.0, 24.75)               # the boot's blunt end
SOLE = (4.45, 26.47)                                        # the place that pulls the sole's bow down
HEEL = (2.2, 26.47)                                         # the boot's inner lower corner
FORK = 21.0                                                 # the top of the gap between the legs: ONE round arch (a parabola) from heel to heel


@dataclass(frozen=True)
class Bow:
    """A flowing bend to the place TO, pulled towards the place BY (a quadratic curve)."""
    by: tuple[float, float]
    to: tuple[float, float]


@dataclass(frozen=True)
class Round:
    """A circle's piece to the place TO, with RADIUS; RIGHT: turning to the right on the way."""
    radius: float
    to: tuple[float, float]
    right: bool = True


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def soft(before: tuple, corner: tuple, after: tuple, back: float) -> list:
    """The way round CORNER as a bend that begins BACK before it and ends BACK after it."""
    def towards(p: tuple) -> tuple:
        far = hypot(p[0] - corner[0], p[1] - corner[1])
        return corner[0] + (p[0] - corner[0]) * back / far, corner[1] + (p[1] - corner[1]) * back / far
    return [towards(before), Bow(corner, towards(after))]


def head() -> list:
    """From the crown's middle out over the ear and down the jaw and the neck, to the mirror line under the arms' top."""
    return [(0, CROWN), Bow((DIP[0] * 0.55, CROWN), DIP), EAR_TIP, *soft(EAR_TIP, JAW, CHIN, JAW_SOFT), CHIN,
            NECK, (NECK[0], ARM_TOP + 0.6), (0, ARM_TOP + 0.6)]


def arm() -> list:
    """From the mirror line along the arm's top, over the thumb, round the fist and back along the underside."""
    start, end, top, under = GLOVE
    (begin, tip, foot), high = THUMB
    left, right, deep = WRIST
    wrist = [(right, under), Bow(((left + right) / 2, under - 2 * deep), (left, under))] if deep else []
    return [(0, ARM_TOP), (start, ARM_TOP), (start, top), (begin, top), *soft((begin, top), (tip, high), (foot, top), THUMB_SOFT), (foot, top), (end - FIST, top), Round(FIST, (end, top + FIST)),
            (end, under - FIST), Round(FIST, (end - FIST, under)), *wrist, (start, under), (start, ELBOW), ARMPIT, (0, ARMPIT[1])]


def body() -> list:
    """From the mirror line under the arms' top out to the armpit, down the stem, the leg's outer edge, round the boot, and up the leg's inner edge to the top of the gap."""
    leg = lambda y: (ANKLE[0] - (ANKLE[1] - y) * tan(LEG_LEAN * pi / 180), y)
    return [(0, ARM_TOP + 0.6), (ARMPIT[0], ARM_TOP + 0.6), ARMPIT, Bow(leg(WAIST), leg(HIP)), ANKLE, TOE_TOP, TOE_LOW, Bow(SOLE, HEEL), Bow((HEEL[0] / 2, FORK), (0, FORK))]


def mirrored(half: list) -> list:
    """A right half, from the mirror line to the mirror line, as places in the picture, and its mirror picture after it, back to where it began."""
    place = lambda p, side: (MIDDLE[0] + side * p[0], p[1])
    whole = [place(half[0], 1)]
    for part in half[1:]:
        whole.append(Bow(place(part.by, 1), place(part.to, 1)) if isinstance(part, Bow) else Round(part.radius, place(part.to, 1), part.right) if isinstance(part, Round) else place(part, 1))
    for i in range(len(half) - 1, 0, -1):
        part, before = half[i], half[i - 1]
        to = place(before.to if isinstance(before, (Bow, Round)) else before, -1)
        whole.append(Bow(place(part.by, -1), to) if isinstance(part, Bow) else Round(part.radius, to, part.right) if isinstance(part, Round) else to)
    return whole


def path(whole: list) -> str:
    words = [f"M{n(whole[0][0])} {n(whole[0][1])}"]
    for part in whole[1:]:
        if isinstance(part, Bow): words.append(f"Q{n(part.by[0])} {n(part.by[1])} {n(part.to[0])} {n(part.to[1])}")
        elif isinstance(part, Round): words.append(f"A{n(part.radius)} {n(part.radius)} 0 0 {int(part.right)} {n(part.to[0])} {n(part.to[1])}")
        else: words.append(f"L{n(part[0])} {n(part[1])}")
    return "".join(words) + "Z"


def tooth(turn: float) -> str:
    """One thick piece of the ring, its middle TURN degrees from straight up: from the ring's middle line out to TOOTH_OUT."""
    at = lambda radius, degrees: f"{n(MIDDLE[0] + radius * sin(degrees * pi / 180))} {n(MIDDLE[1] - radius * cos(degrees * pi / 180))}"
    a, b = turn - TOOTH_LONG / 2, turn + TOOTH_LONG / 2
    return f"M{at(RING, a)}L{at(TOOTH_OUT, a)}A{n(TOOTH_OUT)} {n(TOOTH_OUT)} 0 0 1 {at(TOOTH_OUT, b)}L{at(RING, b)}Z"


def draw(name: str) -> None:
    step = 360 / TEETH
    parts = "\n".join([
        f'<circle cx="{n(MIDDLE[0])}" cy="{n(MIDDLE[1])}" r="{n(RING)}" fill="none" stroke="#fff" stroke-width="{n(RING_WIDE)}"/>',
        f'<path d="{"".join(tooth((i + 0.5) * step) for i in range(TEETH))}" fill="#fff"/>',
        *(f'<path d="{path(mirrored(half))}" fill="#fff"/>' for half in (head(), arm(), body()))])
    # One mask says how strong the colour is at each place, so no strength is ever laid on another.
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("shield-charger")
