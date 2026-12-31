"""python3 infiltrator.py: Going Commando's symbol of the Infiltrator, redrawn sharp: ../infiltrator.svg.

Measured on the game's own 32 by 32 picture, point by point; the units are that picture's, a point's middle at x + 0.5. What it shows: a key, lying level.
Everything has ONE strength, full. From left to right:

  the bow      an upright rectangle with round corners, drawn as a thick frame round an empty opening
  the shank    a broad level bar from the bow to the key's end
  the bit      hangs under the shank's end by a neck: a level bar with a tooth down at each end, like a table. Left and right of the neck a slot parts it from the shank

infiltrator.svg              the key whole and regular. Drawn otherwise than measured, on purpose:
  the frame    the game's is 2.4 wide at the left, 2.9 at the right, 3.4 above and 3.0 below; here it is 3.0 all round the opening, which stays where it was measured
               (its top a quarter of a point higher). So the bow's left side lies at 1.4, outside the square of 2 to 30 that the game's symbols are kept in
  the end      that square cuts the right tooth at 30.0: 3.1 wide, the left one 3.7. The neck and the gap have their middle at 25.1, and the left tooth's outside mirrored in
               it lies at 30.45. So both teeth are alike here, and the shank ends flush with the right one. The key's middle is then the picture's, 15.9
  the corners  the shank's end is a little rounder in the game's (about 1), the teeth's feet are square; here all outer corners of shank and bit have the same small bend
infiltrator-as-the-game.svg  the same with the frame and the right end as measured"""
from dataclasses import dataclass
from math import hypot
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
FULL, NONE = "#fff", "#000"


@dataclass(frozen=True)
class Box:
    left: float
    top: float
    right: float
    foot: float

    def grown(self, by: float) -> "Box": return Box(self.left - by, self.top - by, self.right + by, self.foot + by)


@dataclass(frozen=True)
class Key:
    bow: Box                                                        # the bow's outline
    opening: Box
    end: float                                                      # where shank and bit end at the right


FRAME = 3.0                                                         # the frame's width, the same all round
BOW_BEND, OPENING_BEND = 2.7, 1.2                                   # the corners' radii, outside and inside
SHANK_TOP, SHANK_FOOT = 12.22, 18.15
BIT_MIDDLE = 25.1                                                   # the neck, the teeth and the gap are the same to both sides of it
NECK, GAP, BIT = 4.5, 3.5, 10.7                                     # widths: the neck, the gap between the teeth, the whole bit
BIT_TOP, GAP_TOP, BIT_FOOT = 19.55, 21.72, 26.53
BEND = 0.6                                                          # the outer corners of shank and bit

OPENING = Box(4.4, 9.6, 12.15, 21.8)
WHOLE = Key(OPENING.grown(FRAME), OPENING, BIT_MIDDLE + BIT / 2)
AS_THE_GAME = Key(Box(2.0, 6.45, 15.1, 24.8), Box(4.38, 9.85, 12.18, 21.78), 30.0)

Corner = tuple[float, float, float]                                 # x, y and the radius of the bend there


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def outline(corners: list[Corner]) -> str:
    """A closed outline of level and upright lines through CORNERS, each with its bend."""
    d = ""
    for i, (x, y, bend) in enumerate(corners):
        (ax, ay, _), (bx, by, _) = corners[i - 1], corners[(i + 1) % len(corners)]
        to_a, to_b = hypot(ax - x, ay - y), hypot(bx - x, by - y)
        sx, sy = x + (ax - x) / to_a * bend, y + (ay - y) / to_a * bend
        ex, ey = x + (bx - x) / to_b * bend, y + (by - y) / to_b * bend
        d += f"{'L' if d else 'M'}{n(sx)} {n(sy)}"
        if bend:
            clockwise = (x - ax) * (by - y) - (y - ay) * (bx - x) > 0
            d += f"A{n(bend)} {n(bend)} 0 0 {int(clockwise)} {n(ex)} {n(ey)}"
    return d + "Z"


def rectangle(box: Box, bend: float, fill: str) -> str:
    return f'<rect x="{n(box.left)}" y="{n(box.top)}" width="{n(box.right - box.left)}" height="{n(box.foot - box.top)}" rx="{n(bend)}" fill="{fill}"/>'


def shank_and_bit(key: Key) -> str:
    """One outline, clockwise from the shank's upper left; it begins inside the bow's frame."""
    start = (key.opening.right + key.bow.right) / 2
    left, right = BIT_MIDDLE - BIT / 2, key.end
    neck_left, neck_right = BIT_MIDDLE - NECK / 2, BIT_MIDDLE + NECK / 2
    gap_left, gap_right = BIT_MIDDLE - GAP / 2, BIT_MIDDLE + GAP / 2
    d = outline([(start, SHANK_TOP, 0), (right, SHANK_TOP, BEND), (right, SHANK_FOOT, BEND), (neck_right, SHANK_FOOT, 0),
                 (neck_right, BIT_TOP, 0), (right, BIT_TOP, BEND), (right, BIT_FOOT, BEND), (gap_right, BIT_FOOT, BEND),
                 (gap_right, GAP_TOP, 0), (gap_left, GAP_TOP, 0), (gap_left, BIT_FOOT, BEND), (left, BIT_FOOT, BEND),
                 (left, BIT_TOP, BEND), (neck_left, BIT_TOP, 0), (neck_left, SHANK_FOOT, 0), (start, SHANK_FOOT, 0)])
    return f'<path d="{d}" fill="{FULL}"/>'


def draw(name: str, key: Key) -> None:
    # One mask says where there is colour, each layer over the one before.
    layers = "\n".join((rectangle(key.bow, BOW_BEND, FULL), rectangle(key.opening, OPENING_BEND, NONE), shank_and_bit(key)))
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n{layers}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("infiltrator", WHOLE)
    draw("infiltrator-as-the-game", AS_THE_GAME)
