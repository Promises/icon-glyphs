"""python3 third_person_mode.py: Up Your Arsenal's symbol of the third-person mode, redrawn sharp: ../third-person-mode.svg.

Measured on the game's own 32 by 32 picture point by point (its units; a point's middle is at x + 0.5). What it shows: the figure that the lock-strafe mode's symbol has
too, and round it an arrow in a circle: the camera that goes round it.

  the figure   upright, full strength, in three parts with a gap of 1 between them: a HEAD, wide and flat on top, whose sides curve in like a bowl's to a short neck;
               a thin RING as wide as the neck; a tall BODY with its two lower corners rounded
  the arrow    weaker: ONE ring, a true circle of one width and one strength all along (it neither narrows nor fades), whose middle is on the figure's middle line
               (within a tenth) and a little below the body's own middle. It is broken where the figure stands (both ends there are cut upright; the game leaves
               a gap of 2 to the body on the left and of 3 on the right, kept) and at the lower left. The left piece runs down into the ARROWHEAD, the right one
               down and round under the body, where it ends square to itself
  its head     points straight down, since the ring does so at the height of its own middle, where the head begins; two barbs swept back, sides curved in a little

Two strengths of the one colour: 1, and 0.596 for the arrow. The half strengths at the ring's edges and ends are only half covered points.
Drawn otherwise than measured, on purpose:
  the body     its lower corners: the game leaves out one whole point at each. A round corner of radius 2.15 takes away as much, and the head's sides, which the game
               has with half covered points, curve just as round; a step of one point would be a staircase taken literally
  the ring     its middle and radius measure (16.58, 18.97) and 13.38; here (16.6, 18.9) and 13.3, so that the lower end is whole where the picture's edge
               shaved it
  the head     its middle line measures x 4.62; here it is the ring's own (4.625), and both sides are alike (the game's left barb is a little blunter)"""
from math import cos, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
FULL, WEAK = 1.0, 0.596                                 # the strengths: the figure's, and what is beside it (152 of 255 on every wholly covered point)
TOP = 2.0                                               # where the figure's top stands

# --- the figure: the same, word for word, in third_person_mode.py and lock_strafe_mode.py; only where its top stands (TOP, above) is each picture's own ---
AXIS = 16.5                                             # the figure's middle line; it is the same on both sides of it
HEAD, NECK, BODY = 5.5, 3.5, 4.5                        # half of how wide: the head at its top, the neck (the ring and the head's foot too), the body
BOWL = 2.2                                              # how far down the head's sides curve in to the neck: a quarter of an oval
HEAD_ENDS, RING_FROM, RING_TO, BODY_FROM, BODY_ENDS = 3.0, 4.0, 5.0, 6.0, 25.0        # downwards from TOP
CORNER = 2.15                                           # how round the body's two lower corners are


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def grey(v: float) -> str: return "#" + f"{round(v * 255):02x}" * 3


def figure(top: float) -> str:
    """The upright figure with its TOP there: the head, the ring under it, the body."""
    left, right, y = (lambda half: n(AXIS - half)), (lambda half: n(AXIS + half)), (lambda down: n(top + down))
    curve, corner = f"A{n(HEAD - NECK)} {n(BOWL)} 0 0 1", f"A{n(CORNER)} {n(CORNER)} 0 0 1"
    head = f"M{left(HEAD)} {y(0)}H{right(HEAD)}{curve} {right(NECK)} {y(BOWL)}V{y(HEAD_ENDS)}H{left(NECK)}V{y(BOWL)}{curve} {left(HEAD)} {y(0)}Z"
    ring = f"M{left(NECK)} {y(RING_FROM)}H{right(NECK)}V{y(RING_TO)}H{left(NECK)}Z"
    body = (f"M{left(BODY)} {y(BODY_FROM)}H{right(BODY)}V{y(BODY_ENDS - CORNER)}{corner} {right(BODY - CORNER)} {y(BODY_ENDS)}"
            f"H{left(BODY - CORNER)}{corner} {left(BODY)} {y(BODY_ENDS - CORNER)}Z")
    return f'<path d="{head}{ring}{body}" fill="{grey(FULL)}"/>'
# --- the figure ends ---

RING_X, RING_AT, RING_OUT, RING_IN = 16.6, 18.9, 13.3, 10.65                          # the ring's middle, its two radii
LEFT_CUT, RIGHT_CUT = 10.0, 24.0                        # where its two upper ends are cut upright
LOWER_END = 80.0                                        # where it ends below: degrees about its middle, clockwise from the right
TIP, BARBS_AT, BARB_OUT = 28.2, 17.25, 4.5              # the arrowhead: how low its point is, how high its barbs' points are, how far those stand out from its middle line
BACK = 19.9                                             # where the lines along the backs of its barbs would meet on its middle line
HOLLOW = 0.25                                           # how far its sides curve in from straight, at their middle


def ring_y(x: float, r: float) -> float: return RING_AT - sqrt(r * r - (x - RING_X) ** 2)        # the height of the ring's upper half there


def left_piece() -> str:
    """The ring from its upper left end down to its own middle's height, and from there the arrowhead: one outline."""
    outer, inner = RING_X - RING_OUT, RING_X - RING_IN
    middle, half = (outer + inner) / 2, (inner - outer) / 2
    barb = BARBS_AT + (BACK - BARBS_AT) * (1 - half / BARB_OUT)         # how high the barbs' backs meet the ring's edges
    def side(way: int) -> tuple[float, float]:                          # what a side is bent towards, so that it lies HOLLOW inside the straight line
        dx, dy = BARB_OUT, TIP - BARBS_AT
        length = sqrt(dx * dx + dy * dy)
        return middle + way * (dx / 2 - 2 * HOLLOW * dy / length), (TIP + BARBS_AT) / 2 - 2 * HOLLOW * dx / length
    (lx, ly), (rx, ry) = side(-1), side(1)
    return (f'<path d="M{n(LEFT_CUT)} {n(ring_y(LEFT_CUT, RING_OUT))}A{n(RING_OUT)} {n(RING_OUT)} 0 0 0 {n(outer)} {n(RING_AT)}V{n(barb)}'
            f'L{n(middle - BARB_OUT)} {n(BARBS_AT)}Q{n(lx)} {n(ly)} {n(middle)} {n(TIP)}Q{n(rx)} {n(ry)} {n(middle + BARB_OUT)} {n(BARBS_AT)}'
            f'L{n(inner)} {n(barb)}V{n(RING_AT)}A{n(RING_IN)} {n(RING_IN)} 0 0 1 {n(LEFT_CUT)} {n(ring_y(LEFT_CUT, RING_IN))}Z" fill="{grey(WEAK)}"/>')


def right_piece() -> str:
    """The ring from its upper right end round under the body."""
    end = lambda r: f"{n(RING_X + r * cos(radians(LOWER_END)))} {n(RING_AT + r * sin(radians(LOWER_END)))}"
    return (f'<path d="M{n(RIGHT_CUT)} {n(ring_y(RIGHT_CUT, RING_OUT))}A{n(RING_OUT)} {n(RING_OUT)} 0 0 1 {end(RING_OUT)}L{end(RING_IN)}'
            f'A{n(RING_IN)} {n(RING_IN)} 0 0 0 {n(RIGHT_CUT)} {n(ring_y(RIGHT_CUT, RING_IN))}Z" fill="{grey(WEAK)}"/>')


def draw(name: str) -> None:
    # One mask says how strong the colour is at each place, so no strength is ever laid on another.
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{left_piece()}\n{right_piece()}\n{figure(TOP)}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("third-person-mode")
