"""python3 trespasser.py: the first Ratchet & Clank's symbol of the Trespasser (item 26), redrawn sharp: ../trespasser.svg (beside this file).

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows a key that lies level,
its bit hanging down. One strength only, the full one; every weaker point lies on an edge.

  the grip     a tall upright block with bent corners, wholly full: it has no hole
  the shaft    one straight bar from the grip to the right
  the bit      from left to right: a neck under the shaft's right half; it stands on a wide foot, that reaches further out than the neck on both sides, so that a slot stays
               open between shaft and foot at the left and at the right; under the foot two teeth with a square gap between them, their outer sides in one line with the foot's ends

Nothing is cut by the tile: the grip's left edge lies at x 0.5, the shaft's end at 31.45 and the bit's at 31.7, all inside the picture. So the key is whole as the game has it.

Fitted edge by edge; the numbers below are that fit's, slightly rounded. Drawn otherwise than measured, on purpose:
  the grip     upright (the game's leans by about 0.3 over its height), with one radius for its four corners (the fit: 3.0 at the top, 2.0 at the bottom)
  the bit      mirrored about one upright line (the middles of neck, gap and foot, one by one, lie at 22.2, 22.5 and 22.45); foot and teeth equally high (3.95 and 4.05)
  the ends     shaft and bit end in one line
  the corners  all but the grip's are sharp; the game's outer corners of the bit are slightly blunter than a blur alone makes them, too little to be a drawn bend"""
from pathlib import Path

HERE = Path(__file__).resolve().parent

# The grip: left, top, right, bottom, and the radius of its corners.
GRIP = (0.5, 3.2, 8.8, 23.1)
BEND = 2.5

# The shaft: its upper and its lower edge, and where it ends.
SHAFT = (11.8, 15.9)
END = 31.6

# The bit, mirrored about MIDDLE; half of what each part is wide.
MIDDLE = 22.4
NECK = 3.92
GAP = 2.85
FOOT = END - MIDDLE
STEP = 4.0                                  # how high the foot is, and the teeth under it
FOOT_TOP = 19.25


def grip() -> str:
    left, top, right, bottom = GRIP
    corner = f"A{BEND} {BEND} 0 0 1"
    return (f"M{left + BEND:.2f} {top:.2f}H{right - BEND:.2f}{corner} {right:.2f} {top + BEND:.2f}V{bottom - BEND:.2f}{corner} {right - BEND:.2f} {bottom:.2f}"
            f"H{left + BEND:.2f}{corner} {left:.2f} {bottom - BEND:.2f}V{top + BEND:.2f}{corner} {left + BEND:.2f} {top:.2f}Z")


def shaft_and_bit() -> str:
    """One outline, clockwise, from inside the grip."""
    inside = (GRIP[0] + GRIP[2]) / 2
    upper, lower = SHAFT
    foot_bottom = FOOT_TOP + STEP
    tip = foot_bottom + STEP
    corners = [(inside, upper), (END, upper), (END, lower), (MIDDLE + NECK, lower), (MIDDLE + NECK, FOOT_TOP), (MIDDLE + FOOT, FOOT_TOP), (MIDDLE + FOOT, tip), (MIDDLE + GAP, tip),
               (MIDDLE + GAP, foot_bottom), (MIDDLE - GAP, foot_bottom), (MIDDLE - GAP, tip), (MIDDLE - FOOT, tip), (MIDDLE - FOOT, FOOT_TOP), (MIDDLE - NECK, FOOT_TOP),
               (MIDDLE - NECK, lower), (inside, lower)]
    return "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in corners) + "Z"


def draw(name: str) -> None:
    # White in the mask is full strength.
    parts = "\n".join(f'<path d="{outline}" fill="#fff"/>' for outline in (grip(), shaft_and_bit()))
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("trespasser")
