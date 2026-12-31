"""python3 pda.py: the first Ratchet & Clank's symbol of the PDA (item 32), redrawn sharp: ../pda.svg (beside this file).

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows a fat dollar sign.
One strength only, the full one; every weaker point lies on an edge.

  the S      a band that is heavy where it goes up and down (6.25) and thin where it goes level (2.55: top, middle and bottom alike); its two ends are cut off level.
             Its six outer corners are clipped, and its inner ones too, by less
  the bar    one straight upright bar (5.6) laid over the S, the whole way through and out of it above and below (2.7). It is one with the S's level parts; between it and the
             uprights stay four narrow slots, two of them closed, two open to the side. They are clipped on the S's side and square against the bar

Nothing is cut by the tile: the bar ends at y 0.65 and 30.85, inside the picture.

Fitted edge by edge; the numbers below are that fit's, slightly rounded. Drawn otherwise than measured, on purpose:
  the halves   the lower half is the upper one turned by 180 degrees (measured one by one, their parts agree to about 0.5: the left upright is 6.5 wide, the right 6.0)
  the bar      in the S's middle; the game's stands about 0.25 further right
  the corners  whether they are round or clipped cannot be told from the points (squared difference 2.54 and 2.49): clipped, chosen by eye, like a sign cut out of metal"""
from pathlib import Path

HERE = Path(__file__).resolve().parent

MIDDLE = (15.25, 15.75)

# Everything below is a distance from the middle; the lower half is the upper one turned by 180 degrees.
HALF_WIDTH = 11.8
HALF_HEIGHT = 12.4
UPRIGHT = 6.25                              # how wide the S is where it goes up and down
LEVEL = 2.55                                # how high it is where it goes level: top, middle and bottom
END = 8.0                                   # how far the S's two ends reach, from its top and from its bottom

BAR = 5.6                                   # how wide the upright bar is; what is left between it and the uprights are the slots
STANDS_OUT = 2.7                            # above the S and below it

# How far a corner is taken off along each of its sides: the S's six outer corners, and those of the slots' closed ends.
CLIP, SLOT_CLIP = 2.45, 1.2


def outline(corners: list[tuple[float, float, float]]) -> str:
    """A closed path through (x, y, clip); every side is level or upright."""
    x0, y0 = MIDDLE
    steps = []
    for i, (x, y, clip) in enumerate(corners):
        (px, py, _), (nx, ny, _) = corners[i - 1], corners[(i + 1) % len(corners)]
        if not clip:
            steps.append(f"L{x0 + x:.2f} {y0 + y:.2f}")
            continue
        before, after = ((x + clip * ((qx > x) - (qx < x)), y + clip * ((qy > y) - (qy < y))) for qx, qy in ((px, py), (nx, ny)))
        steps.append(f"L{x0 + before[0]:.2f} {y0 + before[1]:.2f}L{x0 + after[0]:.2f} {y0 + after[1]:.2f}")
    return "M" + "".join(steps)[1:] + "Z"


def dollar() -> str:
    w, h, level, bar = HALF_WIDTH, HALF_HEIGHT, LEVEL / 2, BAR / 2
    inner, top, under = w - UPRIGHT, h + STANDS_OUT, h - LEVEL
    # The upper half of the outline, clockwise from the lower left to where the lower half begins.
    half = [(-bar, level, 0), (-w, level, CLIP), (-w, -h, CLIP), (-bar, -h, 0), (-bar, -top, 0), (bar, -top, 0), (bar, -h, 0), (w, -h, CLIP), (w, END - h, 0), (inner, END - h, 0),
            (inner, -under, SLOT_CLIP), (bar, -under, 0)]
    slot = [(-inner, -under, SLOT_CLIP), (-inner, -level, SLOT_CLIP), (-bar, -level, 0), (-bar, -under, 0)]
    turned = [[(-x, -y, clip) for x, y, clip in part] for part in (half, slot)]
    return "".join(outline(part) for part in (half + turned[0], slot, turned[1]))


def draw(name: str) -> None:
    # White in the mask is full strength.
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n<path d="{dollar()}" fill="#fff"/>\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__": draw("pda")
