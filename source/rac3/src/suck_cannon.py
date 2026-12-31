"""python3 suck_cannon.py: Up Your Arsenal's symbol of the Suck Cannon, redrawn sharp: ../suck-cannon.svg.

Measured on the game's own 32 by 32 picture point by point (these are its units, 0 to 32; a point's middle is at x + 0.5). What it shows: a whirl seen down its
throat. Not one band that winds, but FOUR CRESCENTS, one inside the other, each stronger than the one round it, each turned another way, with a dark gap
of 1 to 2.5 points between each two; none touches another:

  the sweep    the largest and weakest: it fills the picture's circle and is thickest at the upper left; its horns end at the right edge and at the lower edge
  the mouth    the second: thickest at the upper right, its horns end at the left and at the lower right
  the throat   the third: thickest at the lower left, a thin horn runs up the right and another over the top
  the eye      the smallest and strongest, nearly a closed ring: thickest at the upper right, its horns nearly meet at the lower left; what is in it is empty

Every one of them is a true circle (its disc) with a smaller true circle taken out of it off its middle (its hole): eight circles in all. Shrunk to 32 by 32 the
four lie at a mean difference of 0.012 from the game's points, no point is further off than 0.16, and no part of the game's picture is left over. Ovals in place
of the circles were tried and come no nearer (their two radii stay the same within 0.15): so the game's are circles, seen straight on and not at a slant.

Four strengths of the one colour, as the game's has here where a point is wholly covered: 0.31 (the sweep), 0.60 (the mouth), 0.925 (the throat), 1 (the eye).

A crescent is given by its disc and by how thick it is, which is easier to change than the hole: see CRESCENTS.

Drawn otherwise than measured, on purpose:
  the sweep    its disc's middle measures (15.95, 15.95); here (16, 16), the picture's own middle, so that it is as far from all four edges
  the horns    a horn ends in a point, as a circle taken out of a circle leaves it. The game's three horns at the lower right (the mouth's, the throat's, the eye's)
               are fuller than that by 0.1 to 0.15 of a point; here they are left as the circles make them
  the eye      its top edge is held at y 15.9 (the game's row 16 is full and its row 15 empty); the nearest fit had it at 15.85"""
from math import atan2, cos, degrees, hypot, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent

# A crescent: its name; how strong; x, y of its disc's middle and the disc's radius; how thick it is where it is thickest; where that is (degrees about the disc's
# middle, clockwise from the right: 0 right, 90 down, 180 left, 270 up); how thick it is opposite. Thinnest below 0: the crescent is open there, and the further
# below, the earlier its horns end (the shorter they are); above 0 it is a closed ring.
CRESCENTS = [
    ("sweep", 0.31, (16.0, 16.0, 15.75), 5.75, 225.0, -1.1),
    ("mouth", 0.60, (18.65, 18.8, 11.45), 4.2, 303.0, -0.95),
    ("throat", 0.925, (16.7, 21.25, 8.1), 3.3, 156.0, -0.25),
    ("eye", 1.0, (18.75, 20.7, 4.8), 2.05, 303.0, -0.1),
]


def number(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def spot(p) -> str: return f"{number(p[0])} {number(p[1])}"


def hole(disc, thickest: float, where: float, thinnest: float):
    """The circle taken out of DISC so that what is left is THICKEST wide at WHERE and THINNEST wide opposite: x, y, radius."""
    off = (thickest - thinnest) / 2
    return disc[0] - off * cos(radians(where)), disc[1] - off * sin(radians(where)), disc[2] - (thickest + thinnest) / 2


def arc(circle, start, end, through: float) -> str:
    """The arc of CIRCLE from START to END that passes the direction THROUGH (degrees about its middle), as a piece of a path that stands at START."""
    about = lambda p: degrees(atan2(p[1] - circle[1], p[0] - circle[0]))
    span = (about(end) - about(start)) % 360                                # going clockwise from START
    clockwise = (through - about(start)) % 360 < span
    if not clockwise: span = 360 - span
    return f"A{number(circle[2])} {number(circle[2])} 0 {1 if span > 180 else 0} {1 if clockwise else 0} {spot(end)}"


def crescent(disc, thickest: float, where: float, thinnest: float, fill: str) -> str:
    """DISC less its hole. Open: one outline, round the disc from horn to horn and back along the hole. Closed: the two circles, filled even-odd."""
    out = hole(disc, thickest, where, thinnest)
    ring = lambda c: (f"M{spot((c[0] - c[2], c[1]))}A{number(c[2])} {number(c[2])} 0 1 0 {spot((c[0] + c[2], c[1]))}"
                      f"A{number(c[2])} {number(c[2])} 0 1 0 {spot((c[0] - c[2], c[1]))}Z")
    if thinnest >= 0: return f'<path d="{ring(disc)}{ring(out)}" fill="{fill}" fill-rule="evenodd"/>'
    apart = hypot(out[0] - disc[0], out[1] - disc[1])
    along = (apart * apart + disc[2] ** 2 - out[2] ** 2) / (2 * apart)      # from the disc's middle towards the hole's: where the line between the horns crosses
    across = sqrt(disc[2] ** 2 - along * along)
    ux, uy = (out[0] - disc[0]) / apart, (out[1] - disc[1]) / apart
    horns = [(disc[0] + ux * along - uy * side * across, disc[1] + uy * along + ux * side * across) for side in (1, -1)]
    return f'<path d="M{spot(horns[0])}{arc(disc, horns[0], horns[1], where)}{arc(out, horns[1], horns[0], where)}Z" fill="{fill}"/>'


def draw(name: str) -> None:
    grey = lambda v: "#" + f"{round(v * 255):02x}" * 3
    parts = "\n".join(crescent(disc, thickest, where, thinnest, grey(strength)) for _, strength, disc, thickest, where, thinnest in CRESCENTS)
    # One mask says how strong the colour is at each place, so no strength is ever laid on another.
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("suck-cannon")
