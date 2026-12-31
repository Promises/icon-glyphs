"""python3 o2_mask.py: the first Ratchet & Clank's symbol of the O2 Mask (item 6), redrawn sharp: ../o2-mask.svg.

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows a breathing mask from the
front, all in one piece and in one strength, the full one; every weaker point lies on an edge or in the valve's blur.

  the glass    ONE glass and not two: wide and round at both ends, narrow over the nose (from y 7.2 to 11.5), in a rim about 2.5 wide
  the muzzle   full; its top is the hump that pushes up into the glass, and it goes down to the valve
  the straps   the mask's outer sides, from a small corner under the glass inwards to the valve
  the cheeks   an open space on either side between strap and muzzle: a straight top, a blunt end below
  the valve    an oval rim, wider than high, open inside, with three separate marks in it: one above, two below

The valve's marks are a blur of some 12 by 7 points. That there are three, and where, is measured: the game has the symbol twice more, grey (60006_2, the same picture without the
bluish points that lie in the first one's valve) and white (60006_1, shrunk once more from a larger drawing), and all three have one mark above and two below with light between
them. What shape they have is a reading: three equal holes, seen from above as the oval valve is. The white picture's fat pieces
would also allow one disc parted by three slits; the light in the middle of the other two speaks against it.

Drawn otherwise than measured, on purpose:
  mirrored     in the game the left end of the glass lies about 0.4 lower than the right one and the lower half leans about half a unit to the left. Here all is mirrored about 16
  the valve    the marks are clean and equal, at least 1.2 from each other and from the rim; the smear from the lower left one to the rim is left out
The tile's edge cuts nothing: the glass's rim ends half a unit inside it on both sides."""
from pathlib import Path

HERE = Path(__file__).resolve().parent

AXIS = 16.0                                 # the x of the upright line about which all is mirrored; every x below is a distance from it

# The mask's outer edge, its right half from the dip over the nose down to where the strap meets the valve's rim.
OUTER = [("M", (0, 4.85)), ("C", (2.9, 4.85), (5.0, 2.5), (9.0, 2.5)), ("C", (12.6, 2.5), (15.6, 5.4), (15.6, 9.3)), ("C", (15.6, 11.7), (14.6, 13.4), (13.35, 15.0)),
         ("C", (13.05, 18.8), (11.4, 22.6), (7.5, 25.7))]
# The one glass, wide at both ends and narrow over the nose.
GLASS = [("M", (0, 7.25)), ("C", (2.9, 7.25), (4.4, 5.1), (8.5, 5.1)), ("C", (11.2, 5.1), (13.1, 6.8), (13.1, 9.3)), ("C", (13.1, 12.2), (11.4, 14.5), (8.6, 14.5)),
         ("C", (4.6, 14.5), (3.0, 11.5), (0, 11.5))]
# The open space at a cheek: a straight top, the muzzle's side, a blunt end below, and an outer side that keeps the strap's width.
CHEEK = [("M", (5.35, 17.2)), ("L", (9.75, 17.2)), ("C", (10.1, 17.2), (10.2, 17.4), (10.13, 17.75)), ("C", (9.7, 19.5), (8.85, 21.0), (7.6, 22.6)),
         ("C", (7.2, 23.1), (6.6, 22.95), (6.45, 22.3)), ("L", (4.98, 17.7)), ("C", (4.88, 17.4), (5.0, 17.2), (5.35, 17.2))]

VALVE = (25.7, 7.5, 5.2)                    # the valve's rim: the height of its middle, half its width, half its height
OPEN = (25.72, 6.1, 3.75)                    # the same of the light inside it
HOLES = [(0, 24.12), (2.8, 26.55), (-2.8, 26.55)]
HOLE = (1.5, 0.95)                         # half a hole's width and height: a circle seen from above, as the valve is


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


def beside(steps, side: int) -> str:
    """A closed outline on one side of the axis."""
    return "".join(letter + " ".join(f"{AXIS + side * x:.2f} {y:.2f}" for x, y in points) for letter, *points in steps) + "Z"


def oval(middle, reach, fill: str) -> str:
    return f'<ellipse cx="{AXIS + middle[0]:.2f}" cy="{middle[1]:.2f}" rx="{reach[0]}" ry="{reach[1]}" fill="{fill}"/>'


def draw(name: str) -> None:
    # White in the mask is full strength; what is black in it is cut out.
    parts = "\n".join([f'<path d="{both(OUTER)}" fill="#fff"/>', oval((0, VALVE[0]), VALVE[1:], "#fff"),
                       f'<path d="{both(GLASS)}{beside(CHEEK, 1)}{beside(CHEEK, -1)}" fill="#000"/>', oval((0, OPEN[0]), OPEN[1:], "#000"), *(oval(at, HOLE, "#fff") for at in HOLES)])
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__": draw("o2-mask")
