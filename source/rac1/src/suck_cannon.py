"""python3 suck_cannon.py: the first Ratchet & Clank's symbol of the Suck Cannon (item 9), redrawn sharp: ../suck-cannon.svg and suck-cannon-as-the-game.svg (beside this file).

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows the cannon's mouth at the
left, seen aslant, and a thick arrow that points into it. One strength only, the full one; every weaker point lies on an edge.

  the mouth  ONE straight-edged plate, a rectangle in perspective: its right edge is upright and further away, so the plate narrows to the right. Near its top a slot is cut
             right through it (the tile's own colour stands in it), a rectangle in the same perspective, with a narrow bar of the plate left at its right end
  the arrow  a straight-sided head with an upright back, and a shaft that widens evenly towards its square, finished end

Fitted with every edge free, the plate and the slot miss the game's points by 0.720 (the sum of the squares); with all four sloping edges running to ONE vanishing point on the
arrow's own level, by 0.727. So they are drawn that way. The arrow is mirrored about the same level.

Drawn otherwise than measured, on purpose:
  the left end   the tile's edge cuts the plate: 0.57 is left of the bar beside the slot, where the further bar is 1.01 wide and the nearer one must be the wider. The whole plate has
                 a left bar that is wider than the right one by as much as the slot is higher at that end: 1.39, which puts its left edge at x -0.82
  the size       that plate is wider than the picture, so everything stands SMALLER about the picture's middle, all proportions kept
suck-cannon-as-the-game.svg has the plate cut where the tile cuts it, in the game's own size and place."""
from pathlib import Path

HERE = Path(__file__).resolve().parent

AXIS = 15.9                                 # the y of the level line about which the plate and the arrow are mirrored
MIDDLE = 16.0                               # the picture's middle

# The mouth. Heights are half heights at x 0; they shrink evenly to nothing at the vanishing point.
VANISH = 28.13                              # the x, on the axis, where the plate's and the slot's sloping edges meet
PLATE_HALF = 15.01
PLATE_RIGHT = 9.18
SLOT_TOP, SLOT_FOOT = 11.05, 7.96           # how far above the axis the slot's two long edges lie at x 0
SLOT_LEFT, SLOT_RIGHT = 0.57, 8.17

# The arrow.
TIP = 11.3
BACK, BACK_HALF = 19.7, 6.85                # the head's upright back: its x, and half its height
SHAFT_NEAR_HALF, SHAFT_END_HALF = 2.52, 3.68    # half the shaft's width at the head's back and at its end
END = 30.75

SMALLER = 0.97                              # the whole one's size beside the game's


def nearness(x) -> float: return (VANISH - x) / VANISH


def whole_left() -> float:
    """The x of the plate's left edge: the bar left of the slot is wider than the one right of it as the slot's left end is higher than its right end."""
    return SLOT_LEFT - (PLATE_RIGHT - SLOT_RIGHT) * nearness(SLOT_LEFT) / nearness(SLOT_RIGHT)


def receding(left, right, above, below) -> list:
    """A rectangle in the plate's perspective; above and below are signed heights over the axis at x 0."""
    return [(x, AXIS - h * nearness(x)) for x, h in ((left, above), (right, above), (right, below), (left, below))]


def arrow() -> list:
    upper = [(TIP, 0), (BACK, BACK_HALF), (BACK, SHAFT_NEAR_HALF), (END, SHAFT_END_HALF)]
    return [(x, AXIS - h) for x, h in upper] + [(x, AXIS + h) for x, h in reversed(upper[1:])]


def draw(name: str, left: float, size: float) -> None:
    centre = (left + END) / 2 if size != 1 else MIDDLE
    level = AXIS if size == 1 else MIDDLE
    place = lambda corners: "M" + "L".join(f"{MIDDLE + (x - centre) * size:.2f} {level + (y - AXIS) * size:.2f}" for x, y in corners) + "Z"
    mouth = place(receding(left, PLATE_RIGHT, PLATE_HALF, -PLATE_HALF)) + place(receding(SLOT_LEFT, SLOT_RIGHT, SLOT_TOP, SLOT_FOOT))
    # White in the mask is full strength.
    mask = (f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n'
            f'<path d="{mouth}" fill="#fff" fill-rule="evenodd"/>\n<path d="{place(arrow())}" fill="#fff"/>\n</mask>')
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("suck-cannon", whole_left(), SMALLER)
    draw("suck-cannon-as-the-game", 0, 1)
