"""python3 zoomerator.py: the first Ratchet & Clank's symbol of the Zoomerator (picture 60104), redrawn sharp: ../zoomerator.svg and zoomerator-as-the-game.svg (beside this file).

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows one fat arrow bent into a Z.
One strength only, the full one; every weaker point lies on an edge.

  the Z      two level bars, equally thick, and a slanting one between them that is thicker (6.7 against 5.45). Its outer edges start where the bars' inner edges end, so that both outer
             corners of the Z are cut upright through the bar's whole thickness and then turn into the slant. The Z is the same when turned half round
  the head   at the upper bar's left end: straight-sided, with an upright back, its barbs standing out from the bar by 3.3 on both sides
  the tail   at the lower bar's right end: two feathers, wider than the bar by 1.8 on both sides, their front edges and the notch between them leaning back in parallel, like an arrow's flight

Fitted with all 25 numbers free, the outline misses the game's points by 0.24 (the sum of the squares; a mean difference of 0.005); with the 13 below, all regular, by 0.85 (0.009).

Drawn otherwise than measured, on purpose:
  the ends   the tile's edge just cuts the head's tip (at x -0.25) and the upper feather's (32.07). The whole arrow stands inside the picture, a little SMALLER about its own middle, all proportions kept
zoomerator-as-the-game.svg has it in the game's own size and place, cut where the tile cuts it."""
from pathlib import Path

HERE = Path(__file__).resolve().parent

# The Z, about its own middle.
CENTRE = (15.43, 16.15)
HALF_WIDE, HALF_HIGH = 11.9, 12.86
BAR = 5.45                                  # how thick the two level bars are
INNER = 2.58                                # how far the two inner corners lie from the middle, sideways

# The head, mirrored about the upper bar's middle line.
TIP = -0.25
BACK, BACK_HALF = 10.03, 6.02               # its upright back: its x, and half its height

# The tail, mirrored about the lower bar's middle line.
FEATHER = 22.93                             # the x where the feathers leave the bar
FEATHER_HALF = 4.52                         # half the tail's height
NOTCH = 28.68                               # the x of the notch's bottom
LEAN = 0.75                                 # how far the feathers lean back for each unit outwards

SMALLER = 0.97                              # the whole one's size beside the game's


def arrow() -> list:
    """The outline, clockwise from the head's tip."""
    x, y = CENTRE
    half = BAR / 2
    upper, lower = y - HALF_HIGH + half, y + HALF_HIGH - half       # the bars' middle lines
    feather_front = FEATHER + LEAN * (FEATHER_HALF - half)
    feather_end = NOTCH + LEAN * FEATHER_HALF
    return [(TIP, upper), (BACK, upper - BACK_HALF), (BACK, upper - half), (x + HALF_WIDE, upper - half), (x + HALF_WIDE, upper + half), (x - INNER, lower - half),
            (FEATHER, lower - half), (feather_front, lower - FEATHER_HALF), (feather_end, lower - FEATHER_HALF), (NOTCH, lower),
            (feather_end, lower + FEATHER_HALF), (feather_front, lower + FEATHER_HALF), (FEATHER, lower + half),
            (x - HALF_WIDE, lower + half), (x - HALF_WIDE, lower - half), (x + INNER, upper + half), (BACK, upper + half), (BACK, upper + BACK_HALF)]


def fitted_inside(corners: list) -> list:
    """Smaller, about its own middle, so that it stays where the game has it."""
    middles = [(min(side) + max(side)) / 2 for side in zip(*corners)]
    return [tuple(middle + (value - middle) * SMALLER for value, middle in zip(corner, middles)) for corner in corners]


def draw(name: str, corners: list) -> None:
    outline = "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in corners) + "Z"
    # White in the mask is full strength.
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n<path d="{outline}" fill="#fff"/>\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("zoomerator", fitted_inside(arrow()))
    draw("zoomerator-as-the-game", arrow())
