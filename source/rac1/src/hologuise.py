"""python3 hologuise.py: the first Ratchet & Clank's symbol of the Hologuise (item 31), redrawn sharp: ../hologuise.svg (beside this file).

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows the old joke disguise:
heavy spectacles with a big nose and a moustache, all in one piece. One strength only, the full one; every weaker point lies on an edge.

  the bar      a straight, thick bar on top, square at its ends, which reach past the rims and hang down a little beside them (the hinges)
  the glasses  two openings with square corners at the bar and a half circle below, each in a rim of even width
  the nose     an OUTLINE and not full: its light is a drop, narrow between the glasses, where it reaches up to the bar, and round and wide below. The rims' inner sides are
               the nose's own sides; below the rims it stands free for a short way
  the moustache  full; it leaves the nose at a corner on either side, falls outwards over a round shoulder and ends in sharp corners on a straight lower edge

The game has the sign once more, in white and a little smaller (59903): the same parts, and the bar whole with ground at both its ends. So the tile's edge cuts nothing here.

Drawn otherwise than measured, on purpose:
  mirrored     in the game the spectacles' middle lies at about x 16.0, the nose's and the moustache's 0.4 further left, and the right glass is half a unit wider than the
               left one. Here all is mirrored about 16
  the edges    the moustache's inside is a few hundredths weaker than the bar; that is the picture's own grey and not a second strength

  parted       the moustache's lower edge is parted in the middle; the game's is straight, and at small sizes it can be taken for a cup's foot"""
from pathlib import Path

HERE = Path(__file__).resolve().parent

AXIS = 16.0                                 # the x of the upright line about which all is mirrored; every x below is a distance from it

# The spectacles: the bar on top, and under it a rim about each glass.
BAR = (15.72, 2.36, 5.45)                   # half its length, its upper and its lower edge
END = (7.2, 8.3)                            # how far down its ends hang: at their outer edge, and where they meet the rim
RIM = (8.1, 10.75, 6.25)                    # the round half of a rim's outer edge: its middle and how far it reaches
GLASS = (7.87, 10.3, 4.6)                   # the same of the glass in it: a half circle below, square corners at the bar

# The nose: its light is a drop, narrow between the glasses and round below. Corner points and the two handles of each curve.
DROP = [(0.95, 5.45), (0.95, 9.8), (1.55, 12.7), (2.75, 14.9), (3.65, 16.55), (4.9, 17.65), (4.9, 19.7), (4.9, 21.9), (2.6, 23.35), (0, 23.35)]
SIDE = 7.18                                 # the outer edge of the nose, where it stands free between a rim and the moustache

# The moustache: where it leaves the nose, the curve's two handles, and its sharp lower corner.
MOUSTACHE = [(SIDE, 20.65), (9.4, 22.6), (11.3, 24.3), (12.43, 29.2)]

# Its lower edge, from that corner to the middle, where it is parted, so that it is told as hair.
PARTED = [(9.0, 29.2), (3.6, 29.9), (0, 26.1)]


def both(steps) -> str:
    """A closed outline from its right half, which begins and ends on the axis or at a gap over it: [(letter, points...)], every point's x a distance from the axis."""
    right = [steps[0][1]]
    out = [f"M{AXIS + right[0][0]:.2f} {right[0][1]:.2f}"]
    back = []
    for letter, *points in steps[1:]:
        out.append(letter + " ".join(f"{AXIS + x:.2f} {y:.2f}" for x, y in points))
        back.append((letter, [*points[-2::-1], right[-1]]))
        right.append(points[-1])
    if right[-1][0]: out.append(f"L{AXIS - right[-1][0]:.2f} {right[-1][1]:.2f}")
    out += [letter + " ".join(f"{AXIS - x:.2f} {y:.2f}" for x, y in points) for letter, points in reversed(back)]
    return "".join(out) + "Z"


def quarter(middle, reach) -> list:
    """The curve from the outer side of a circle down to its lowest point."""
    k = 0.5523 * reach
    x, y = middle
    return [(x + reach, y + k), (x + k, y + reach), (x, y + reach)]


def glass(side: int) -> str:
    x, y, reach = GLASS
    x = AXIS + side * x
    return f"M{x - reach:.2f} {BAR[2]:.2f}H{x + reach:.2f}V{y:.2f}A{reach} {reach} 0 0 1 {x - reach:.2f} {y:.2f}Z"


def draw(name: str) -> None:
    half, top, under = BAR
    x, y, reach = RIM
    whole = both([("M", (0, top)), ("L", (half, top)), ("L", (half, END[0])), ("L", (x + reach, END[1])), ("L", (x + reach, y)), ("C", *quarter((x, y), reach)),
                  ("L", (SIDE, y + reach)), ("L", MOUSTACHE[0]), ("C", *MOUSTACHE[1:]), ("C", *PARTED)])
    drop = both([("M", DROP[0]), ("C", *DROP[1:4]), ("C", *DROP[4:7]), ("C", *DROP[7:])])
    # White in the mask is full strength; what is black in it is cut out.
    parts = f'<path d="{whole}" fill="#fff"/>\n<path d="{glass(-1)}{glass(1)}{drop}" fill="#000"/>'
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__": draw("hologuise")
