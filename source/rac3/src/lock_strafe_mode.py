"""python3 lock_strafe_mode.py: Up Your Arsenal's symbol of the lock-strafe mode, redrawn sharp: ../lock-strafe-mode.svg.

Measured on the game's own 32 by 32 picture point by point (its units; a point's middle is at x + 0.5). What it shows: the figure that the third-person mode's symbol has
too, and on either side of it an arrow that points outwards: stepping sideways while one looks ahead.

  the figure   upright, full strength, in three parts with a gap of 1 between them: a HEAD, wide and flat on top, whose sides curve in like a bowl's to a short neck;
               a thin RING as wide as the neck; a tall BODY with its two lower corners rounded
  the arrows   two weaker triangles, 6 long and 12 high, each other's mirror image about the figure's middle line, 3 away from the body, at the body's half height

Two strengths of the one colour: 1, and 0.596 for the arrows.
Drawn otherwise than measured, on purpose:
  the body     its lower corners: the game leaves out one whole point at each. A round corner of radius 2.15 takes away as much, and the head's sides, which the game
               has with half covered points, curve just as round; a step of one point would be a staircase taken literally
  the arrows   the game's edges are stairs of whole points (1, 3, 5 ... 11 high); the straight triangle through them covers exactly as much"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
FULL, WEAK = 1.0, 0.596                                 # the strengths: the figure's, and what is beside it (152 of 255 on every wholly covered point)
TOP = 3.0                                               # where the figure's top stands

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

ARROW_GAP, ARROW_LONG, ARROW_HALF = 3.0, 6.0, 6.0       # from the body to an arrow's back; from its back to its point; half its height
ARROWS_AT = TOP + (BODY_FROM + BODY_ENDS) / 2           # the height of their points: the body's middle


def arrow(side: int) -> str:
    """The arrow on the left (SIDE -1) or the right (1) of the figure."""
    back = AXIS + side * (BODY + ARROW_GAP)
    return (f'<path d="M{n(back)} {n(ARROWS_AT - ARROW_HALF)}L{n(back + side * ARROW_LONG)} {n(ARROWS_AT)}L{n(back)} {n(ARROWS_AT + ARROW_HALF)}Z" fill="{grey(WEAK)}"/>')


def draw(name: str) -> None:
    # One mask says how strong the colour is at each place, so no strength is ever laid on another.
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{arrow(-1)}\n{arrow(1)}\n{figure(TOP)}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("lock-strafe-mode")
