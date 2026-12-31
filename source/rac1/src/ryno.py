"""python3 ryno.py: the first Ratchet & Clank's symbol of the R.Y.N.O. (item 23), redrawn sharp: ../ryno.svg (beside this file).

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows the mushroom cloud of a great
explosion, from the side. One strength only, the full one (the game's covered points stand at 238 of 255); every weaker point lies on an edge.

  the cap      a wide flat dome, whole inside the picture. Its underside is hollowed right across, over the stem's head; at both sides it curls in under the hollow and ends in a lip
               that is cut off steeply beside the stem, with a corner above and a corner below
  the stem     free of the cap all round: a clear gap over its head and one at each side. The head is lightly domed, 7.7 wide, with two sharp corners; under it the stem narrows quickly
               and then slowly, to 4.0 at the ground. It does not widen again at its foot
  the ground   one piece with the stem: a flat line, and three pointed spikes to each side: one steep, one flatter and longer, one that lies on the ground

Drawn otherwise than measured, on purpose:
  the cap and the stem   mirrored about one upright line. In the game the cap's widest place lies about 0.15 further right and its underside 0.3 further left, and the right lip's upper
                         corner stands about 0.5 higher than the left one's: too little and too blurred to mean anything
  the spikes             straight sides and sharp points. They are NOT mirrored, for the game's are not: mirrored, they fit its points almost three times worse (sum of squares)
  the ground line        level; the game's lowest row is uneven, between about 31.15 and 31.75"""
from pathlib import Path

HERE = Path(__file__).resolve().parent

AXIS = 15.4                                 # the x of the upright line about which the cap and the stem are mirrored

# The cap. Its left half, from the crown round the outside to the lip, and back through the hollow to the middle.
CROWN = 0.2                                 # the y of its top
CAP_LEFT, CAP_WIDEST = 0.2, 9.0             # the x of its left end and the y at which it is widest
ROUND_TOP, ROUND_UP, ROUND_DOWN = 10.0, 3.8, 4.3    # how far the outline's curves reach from the crown, and up and down from the widest place
LIP_FROM = (5.1, 15.85)                     # where the underside's curve comes from
LIP_FOOT, LIP_HEAD = (10.3, 16.35), (10.05, 13.4)   # the lip's lower and upper corner, beside the stem
BAY_LEFT, BAY_AT = 7.3, 11.85               # the hollow's left end
BAY_LIP, BAY_DOWN, BAY_UP, BAY_ROOF = 1.75, 1.0, 1.35, 5.2    # how far its curves reach: along the lip, down and up at its end, along its roof
ROOF = 10.0                                 # the y of the hollow's roof

# The stem, its left side: from a lightly domed head with two sharp corners down to the ground.
HEAD = 12.0                                 # the y of the dome's top
HEAD_CORNER = (11.55, 12.75)
STEM_BEND, STEM_LOW = (12.4, 14.2), (13.2, 22.5)
STEM_FOOT = 13.4                            # the x of its left side at the ground

# The ground: a flat line and three spikes to each side; the two sides are not the same. The corners from the stem's foot outwards.
GROUND = 31.5
LEFT = [(STEM_FOOT, 26.9), (7.85, 23.5), (9.7, 28.25), (3.05, 25.75), (6.05, 29.9), (1.5, GROUND)]
RIGHT = [(2 * AXIS - STEM_FOOT, 27.6), (23.45, 23.6), (21.6, 28.35), (29.0, 25.75), (25.4, 29.3), (28.95, GROUND)]


def at(*points) -> str: return " ".join(f"{x:.2f} {y:.2f}" for x, y in points)


def turn(p) -> tuple: return 2 * AXIS - p[0], p[1]


def mirrored(start, curves) -> str:
    """A closed outline: from START, on the axis, along CURVES (each its last point, or two handles and its last point), and the same back on the axis's other side."""
    out = f"M{at(start)}" + "".join(("L" if len(c) == 1 else "C") + at(*c) for c in curves)
    stops = [start] + [c[-1] for c in curves]
    for c, before in zip(reversed(curves), reversed(stops[:-1])): out += ("L" if len(c) == 1 else "C") + at(*map(turn, (*reversed(c[:-1]), before)))
    return out + "Z"


def cap() -> str:
    return mirrored((AXIS, CROWN), [
        ((AXIS - ROUND_TOP, CROWN), (CAP_LEFT, CAP_WIDEST - ROUND_UP), (CAP_LEFT, CAP_WIDEST)),
        ((CAP_LEFT, CAP_WIDEST + ROUND_DOWN), LIP_FROM, LIP_FOOT),
        (LIP_HEAD,),
        ((LIP_HEAD[0] - BAY_LIP, LIP_HEAD[1]), (BAY_LEFT, BAY_AT + BAY_DOWN), (BAY_LEFT, BAY_AT)),
        ((BAY_LEFT, BAY_AT - BAY_UP), (AXIS - BAY_ROOF, ROOF), (AXIS, ROOF))])


def stem_and_ground() -> str:
    dome = (HEAD_CORNER[0] + 1.2, HEAD + 0.3), (AXIS - 1.3, HEAD)
    return (f"M{at(HEAD_CORNER)}C{at(*dome, (AXIS, HEAD))}C{at(turn(dome[1]), turn(dome[0]), turn(HEAD_CORNER))}"
            f"C{at(turn(STEM_BEND), turn(STEM_LOW), RIGHT[0])}L{at(*RIGHT[1:], *reversed(LEFT))}C{at(STEM_LOW, STEM_BEND, HEAD_CORNER)}Z")


def draw(name: str) -> None:
    # White in the mask is full strength.
    parts = "\n".join(f'<path d="{d}" fill="#fff"/>' for d in (cap(), stem_and_ground()))
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("ryno")
