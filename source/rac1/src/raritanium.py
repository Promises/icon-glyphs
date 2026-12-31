"""python3 raritanium.py: the first Ratchet & Clank's symbol of raritanium (picture 60104_1), redrawn sharp: ../raritanium.svg, and raritanium-as-the-game.svg (beside this file).

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows the sign of an element:
a fat capital R in an upright oval ring, and at each side four dots, its electrons. One strength only, the full one; every weaker point lies on an edge.

  the ring   an oval of 10.55 by 13.6 to the middle of its line, drawn with one even line of 2.18 (its outer and its inner edge, fitted each for itself, give the same line)
  the R      13 high, on the ring's middle in height. Stem 4 wide, top bar 3, middle bar 2.5, all of them level and upright with square corners. The bowl is round outside, its opening
             is a small D. The leg is straight, as thick as the stem (3.8 across), leaves the bowl in a notch and is cut off level at the foot
  the dots   round, two sizes (1.9 and 1.41 in radius): the large ones above and below, nearer to the middle, the small ones between them and further out, so that they follow the ring's bend

Nothing is cut by the tile. Drawn otherwise than measured, on purpose:
  the dots   mirrored about the ring's middle, left and right, above and below. In the game all eight stand 1 lower than that, and the lower right one 1 too far to the left as well:
  the R      0.4 further left, so that its stem and bowl stand on the ring's middle and the leg's foot is clear of the ring (0.6 between them in the game, too little to stay open small)
raritanium-as-the-game.svg has both where the game has them"""
from pathlib import Path

HERE = Path(__file__).resolve().parent

MIDDLE = (16.5, 15.5)

RING = (10.55, 13.6)                        # its half axes, to the middle of the line
LINE = 2.18

# How far the dots stand from the middle, to the side and up or down, and how large they are (radius).
LARGE, SMALL = (12.5, 12.5, 1.9), (14.0, 6.0, 1.41)
GAME_LOWER = 1.0                            # as the game has it: all of them lower by this,
GAME_NEARER = 1.0                           # and the lower right one nearer by this

# The R, in the picture's own places, and how far to the left it is moved from there.
MOVED = 0.4
LEFT, TOP, FOOT = 11.0, 9.0, 22.0
STEM = 4.0
OPENING = (12.0, 14.5)                      # the bowl's opening, from the top bar's lower edge to the middle bar's upper one
OPENING_BEND = (17.3, 1.45)                 # where its right side begins to bend, and how far it goes on from there
BAR_FOOT = 17.0                             # the middle bar's lower edge, where the leg comes out
BOWL = (18.95, 3.86, 16.45)                 # where the bowl begins to bend, how far it goes on from there, and how low it would come
LEG = ((16.26, 20.6), (19.33, 23.85))       # the leg's left and right edge: at the middle bar's lower edge, and at the foot


def notch() -> tuple[float, float]:
    """Where the leg's right edge comes out of the bowl."""
    start, reach, low = BOWL
    middle, half = (TOP + low) / 2, (low - TOP) / 2
    edge = lambda y: LEG[0][1] + (LEG[1][1] - LEG[0][1]) * (y - BAR_FOOT) / (FOOT - BAR_FOOT)
    inside, outside = middle, low
    for _ in range(40):
        y = (inside + outside) / 2
        inside, outside = (y, outside) if ((edge(y) - start) / reach) ** 2 + ((y - middle) / half) ** 2 < 1 else (inside, y)
    return edge(inside), inside


def letter() -> str:
    start, reach, low = BOWL
    x, y = notch()
    (hip_left, _), (foot_left, foot_right) = LEG
    stem, (over, under), (bend, further) = LEFT + STEM, OPENING, OPENING_BEND
    return (f"M{LEFT} {TOP}H{start}A{reach} {(low - TOP) / 2:.3f} 0 0 1 {x:.2f} {y:.2f}L{foot_right} {FOOT}H{foot_left}L{hip_left} {BAR_FOOT}H{stem}V{FOOT}H{LEFT}Z"
            f"M{stem} {over}V{under}H{bend}A{further} {(under - over) / 2} 0 0 0 {bend} {over}Z")


def dots(as_the_game: bool) -> str:
    lower = GAME_LOWER if as_the_game else 0
    parts = []
    for side, height, radius in (LARGE, SMALL):
        for across in (-1, 1):
            for down in (-1, 1):
                nearer = GAME_NEARER if as_the_game and radius == LARGE[2] and across == down == 1 else 0
                parts.append(f'<circle cx="{MIDDLE[0] + across * side - nearer:g}" cy="{MIDDLE[1] + down * height + lower:g}" r="{radius}" fill="#fff"/>')
    return "\n".join(parts)


def draw(name: str, as_the_game: bool = False) -> None:
    moved = "" if as_the_game else f' transform="translate({-MOVED} 0)"'
    # White in the mask is full strength.
    mask = (f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n'
            f'<ellipse cx="{MIDDLE[0]}" cy="{MIDDLE[1]}" rx="{RING[0]}" ry="{RING[1]}" fill="none" stroke="#fff" stroke-width="{LINE}"/>\n'
            f'<path{moved} d="{letter()}" fill="#fff" fill-rule="evenodd"/>\n{dots(as_the_game)}\n</mask>')
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("raritanium")
    draw("raritanium-as-the-game", as_the_game=True)
