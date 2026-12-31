"""python3 decoy_glove.py: Going Commando's symbol of the Decoy Glove, redrawn sharp: ../decoy-glove.svg.

Measured on the game's own 32 by 32 picture, point by point; the units are that picture's, a point's middle at x + 0.5. What it shows: the DUMMY OF
RATCHET that the glove throws out, on its stand, seen from the front, its arms held out level. It is the figure of the Shield Charger's symbol, larger, and with a body
and a base in the place of the legs. Everything has ONE strength, full: the wholly covered points are 0.94, and 1.0 along the outline of every part alike
(the picture's sharpening, not a rim: the difference is too small to be seen as one). The left and the right half are one drawing, mirrored.

  the head     a low round crown; a sharp dip on each side of it, and from there a straight edge up and out to the ear's tip, the head's upper outer corner; the ear's
               outer edge nearly upright, then a bend and a straight lower edge in to the cheek; from there the face, round and broad, down to the chin; under it a
               thin neck
  the arms     a slim upper arm, level above, its underside rising towards the elbow; beyond a step on both sides the thicker GLOVE with a round end (the fist), the
               thumb on its top (a fin: rising from the cuff's side, falling steeper towards the fist) and a round hollow in its underside (the wrist). The marks under
               the arms are what this hollow and the narrow elbow leave of the glove's lower edge: the cuff inside, the fist outside; there are no separate parts
  the body     slim under the arms, a belly, and narrowing again down to the base: one flowing line
  the base     a flat slab with slanting ends, wider below. Its weaker first and last rows are half-covered edges

The picture is not squeezed as far as it can tell: it has no part that must be round, it is 27.5 wide and 26.5 high, and nothing is cut at its edges.

Drawn otherwise than measured, on purpose:
  the line     the arms are mirrored about x 16.0, but the head measures 0.4 of a point to the right of that and the body and the base 0.15; here all stand on 16.0 (that
               is a quarter of the mean difference)
  the thumbs   the game's two differ: the left one weaker (0.31 and 0.94 of a point above each other, the right 0.65 and 1.0) and narrower;
               here both are the mean. The cuff's side is the slower one on both; that it is ONE straight slope is read from the Shield Charger's symbol
  leftovers    faint points (0.07 to 0.18) along the gloves' tops and beside the body are the picture's softness and are left out"""
from dataclasses import dataclass
from math import hypot
from pathlib import Path

HERE = Path(__file__).resolve().parent
MIRROR = 16.0                                               # the line that everything is mirrored about
# Everything below is the RIGHT half's; a place is (how far from the mirror line, y).

# The head.
CROWN = 4.5                                                 # its top in the middle, a low round rise between the ears
DIP = (2.95, 5.6)                                           # the lowest place between the crown and an ear
EAR_TIP = (7.95, 3.1)                                       # the ear's tip, the head's upper outer corner
EAR_LOW, EAR_SOFT = (7.65, 5.6), 0.9                       # where the ear's outer edge turns in towards the cheek; how far before the corner the bend begins
CHEEK = (4.6, 8.75)                                         # where the ear's lower edge meets the round face
FACE = (3.75, 11.25)                                         # the place that pulls the face's round side
CHIN = (0.95, 11.25)                                        # where the face ends, beside the neck
NECK = 0.95                                                 # half the neck's width

# The arms, with their gloves.
ARM_TOP = 12.65                                             # the upper arm's level top
ELBOW = 14.4                                                # the upper arm's underside, at the glove's cuff
ARMPIT = (2.4, 15.3)                                        # where the upper arm's underside meets the body's side
GLOVE = (5.5, 13.74, 12.0, 15.5)                           # the glove: from, to; its top and its underside
FIST = 0.9                                                  # the radius of the bends at the glove's outer end
THUMB = ((7.6, 9.5, 10.25), 9.95)                          # the thumb, a fin on the glove's top: where it begins, its tip, its outer foot; the tip's y
THUMB_SOFT = 0.3                                            # how far before its tip the thumb's round end begins
WRIST = (7.2, 10.5, 0.75)                                   # a round hollow in the glove's underside: from, to, how deep

# The body on its stand.
SIDE = (1.55, 16.6)                                         # the body's side where it is slimmest, under the arms
BELLY = (2.4, 20.3)                                         # where it is widest
FOOT = 1.05                                                 # half its width where it meets the base
BASE = ((4.95, 25.55), (6.55, 29.6))                         # the base's side, from its top to its bottom


@dataclass(frozen=True)
class Bow:
    """A flowing bend to the place TO, pulled towards the place BY (a quadratic curve)."""
    by: tuple[float, float]
    to: tuple[float, float]


@dataclass(frozen=True)
class Swing:
    """A flowing bend to the place TO that leaves towards FIRST and arrives from SECOND (a cubic curve)."""
    first: tuple[float, float]
    second: tuple[float, float]
    to: tuple[float, float]


@dataclass(frozen=True)
class Round:
    """A circle's piece to the place TO, with RADIUS, turning to the right on the way."""
    radius: float
    to: tuple[float, float]


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def soft(before: tuple, corner: tuple, after: tuple, back: float) -> list:
    """The way round CORNER as a bend that begins BACK before it and ends BACK after it."""
    def towards(p: tuple) -> tuple:
        far = hypot(p[0] - corner[0], p[1] - corner[1])
        return corner[0] + (p[0] - corner[0]) * back / far, corner[1] + (p[1] - corner[1]) * back / far
    return [towards(before), Bow(corner, towards(after))]


def head() -> list:
    """From the crown's middle out over the ear, round the face and down the neck, to the mirror line inside the arms."""
    inside = (ARM_TOP + ELBOW) / 2
    return [(0, CROWN), Bow((DIP[0] * 0.55, CROWN), DIP), EAR_TIP, *soft(EAR_TIP, EAR_LOW, CHEEK, EAR_SOFT), CHEEK, Bow(FACE, CHIN), (NECK, CHIN[1]), (NECK, inside), (0, inside)]


def arm() -> list:
    """From the mirror line along the arm's top, over the thumb, round the fist and back along the underside."""
    start, end, top, under = GLOVE
    (begin, tip, foot), high = THUMB
    left, right, deep = WRIST
    return [(0, ARM_TOP), (start, ARM_TOP), (start, top), (begin, top), *soft((begin, top), (tip, high), (foot, top), THUMB_SOFT), (foot, top),
            (end - FIST, top), Round(FIST, (end, top + FIST)), (end, under - FIST), Round(FIST, (end - FIST, under)),
            (right, under), Bow(((left + right) / 2, under - 2 * deep), (left, under)), (start, under), (start, ELBOW), ARMPIT, (0, ARMPIT[1])]


def body() -> list:
    """From the mirror line inside the arms out to the armpit, down the body's side over the belly to the base, and round the base."""
    inside, (top, bottom) = (ARM_TOP + ELBOW) / 2, BASE
    down = (BELLY[1] - SIDE[1]) * 0.36
    return [(0, inside), (ARMPIT[0], inside), ARMPIT, Bow((SIDE[0], ARMPIT[1] + 0.35), SIDE),
            Swing((SIDE[0], SIDE[1] + down), (BELLY[0], BELLY[1] - down), BELLY), Swing((BELLY[0], BELLY[1] + 1.9), (FOOT, top[1] - 2), (FOOT, top[1])), top, bottom, (0, bottom[1])]


def mirrored(half: list) -> list:
    """A right half, from the mirror line to the mirror line, as places in the picture, and its mirror picture after it, back to where it began."""
    place = lambda p, side: (MIRROR + side * p[0], p[1])
    def moved(part, side: int, to: tuple):
        if isinstance(part, Bow): return Bow(place(part.by, side), to)
        if isinstance(part, Swing): return Swing(*(place(p, side) for p in ((part.first, part.second) if side > 0 else (part.second, part.first))), to)
        if isinstance(part, Round): return Round(part.radius, to)
        return to
    end = lambda part: part if isinstance(part, tuple) else part.to
    return ([place(half[0], 1)] + [moved(part, 1, place(end(part), 1)) for part in half[1:]]
            + [moved(half[i], -1, place(end(half[i - 1]), -1)) for i in range(len(half) - 1, 0, -1)])


def path(whole: list) -> str:
    words = [f"M{n(whole[0][0])} {n(whole[0][1])}"]
    for part in whole[1:]:
        if isinstance(part, Bow): words.append(f"Q{n(part.by[0])} {n(part.by[1])} {n(part.to[0])} {n(part.to[1])}")
        elif isinstance(part, Swing): words.append("C" + " ".join(f"{n(x)} {n(y)}" for x, y in (part.first, part.second, part.to)))
        elif isinstance(part, Round): words.append(f"A{n(part.radius)} {n(part.radius)} 0 0 1 {n(part.to[0])} {n(part.to[1])}")
        else: words.append(f"L{n(part[0])} {n(part[1])}")
    return "".join(words) + "Z"


def draw(name: str) -> None:
    parts = "\n".join(f'<path d="{path(mirrored(half))}" fill="#fff"/>' for half in (head(), arm(), body()))
    # One mask says how strong the colour is at each place, so no strength is ever laid on another.
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("decoy-glove")
