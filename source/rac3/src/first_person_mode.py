"""python3 first_person_mode.py: Up Your Arsenal's symbol of the first-person mode, redrawn sharp: ../first-person-mode.svg.

Measured on the game's own 32 by 32 picture point by point (its units; a point's middle is at x + 0.5). What it shows: a CAMERA
LENS, for the camera that sees through the hero's own eyes; it looks like an eye under a heavy lid, and its parts are named so here. Drawn as with ink: outline, lid and pupil are full strength, the iris is weaker, the white of the eye and the glint are empty.

  the eye      a ring: outer and inner circle have ONE middle, the picture's own
  the lid      everything in the ring above ONE straight line, which rises to the right at 19 degrees and runs into the ring at both ends
  the iris     a disc round the pupil's middle, a little left of and above the eye's; the lid covers its top
  the sheen    where the iris is fainter, to the left and to the right of the pupil, at the height of its middle
  the pupil    a full-strength disc that just reaches the lid
  the glint    an EMPTY disc, as large as the pupil, up and to the left of it at 45 degrees; it takes its piece out of pupil and iris alike, and the lid covers its top.
               That is why the pupil looks like a crescent

Three strengths of the one colour: 1, 0.435 (the iris: 108 to 116 of 255 where a point is wholly covered), 0.17 (the sheen: 42 to 50).

Drawn otherwise than measured, on purpose:
  the middles  pupil and iris measure (15.5, 15.5) and (15.65, 15.6); here they have one
  the glint    measures 4.6 in radius against the pupil's 4.45; here both are 4.55, and pupil, glint and lid meet in one point
               (within a tenth), where the measured numbers leave a stub of iris 0.2 wide
  the sheen    its edges are blurred in the game. About 2 above and below the middle is measured; whether the edges are level or run out from the middle is not to be told from
               the points (both fit equally well). Here they run out from the middle (the choice of two)"""
from math import hypot, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
FULL, IRIS_STRENGTH, SHEEN_STRENGTH, EMPTY = 1.0, 0.435, 0.17, 0.0

Circle = tuple[float, float, float]                     # x, y of the middle; radius
EYE, WHITE = (16.0, 16.0, 14.98), (16.0, 16.0, 12.7)    # the ring's outer and inner circle
LID = ((4.5, 14.77), (24.5, 7.8))                       # two points on the lid's lower edge
IRIS, PUPIL = (15.5, 15.42, 7.7), (15.5, 15.42, 4.55)
GLINT = (11.32, 11.24, 4.55)
SHEEN_OPEN = 19.0                                       # how far the sheen's edges stand from the level, in degrees, as seen from the iris's middle


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def grey(strength: float) -> str: return "#" + f"{round(strength * 255):02x}" * 3


def disc(circle: Circle, strength: float) -> str: return f'<circle cx="{n(circle[0])}" cy="{n(circle[1])}" r="{n(circle[2])}" fill="{grey(strength)}"/>'


def lid() -> str:
    """The piece of the eye's outer circle above the lid's line."""
    (px, py), (qx, qy) = LID
    x, y, r = EYE
    long = hypot(qx - px, qy - py)
    ux, uy = (qx - px) / long, (qy - py) / long
    along = (x - px) * ux + (y - py) * uy                                       # to the point of the line that is nearest to the eye's middle
    half = sqrt(r * r - (x - px - along * ux) ** 2 - (y - py - along * uy) ** 2)
    (lx, ly), (rx, ry) = [(px + t * ux, py + t * uy) for t in (along - half, along + half)]
    return f'<path d="M{n(lx)} {n(ly)}A{n(r)} {n(r)} 0 0 1 {n(rx)} {n(ry)}Z" fill="{grey(FULL)}"/>'


def iris() -> str:
    """The iris: a disc as faint as the sheen, and over it the two stronger pieces, above and below. The pupil is painted over their inner ends."""
    x, y, r = IRIS
    high = r * sin(radians(SHEEN_OPEN))
    wide = sqrt(r * r - high * high)
    pieces = "".join(f'M{n(x)} {n(y)}L{n(x + side * wide)} {n(y + side * high)}A{n(r)} {n(r)} 0 0 1 {n(x - side * wide)} {n(y + side * high)}Z' for side in (-1, 1))
    return disc(IRIS, SHEEN_STRENGTH) + f'<path d="{pieces}" fill="{grey(IRIS_STRENGTH)}"/>'


def draw(name: str) -> None:
    # One mask says how strong the colour is at each place, each part painted over the one before it, so no strength is ever laid on another.
    parts = "\n".join([disc(EYE, FULL), disc(WHITE, EMPTY), iris(), disc(PUPIL, FULL), disc(GLINT, EMPTY), lid()])
    (HERE.parent / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n'
        f'<defs><mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n{parts}\n</mask></defs>\n'
        f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("first-person-mode")
