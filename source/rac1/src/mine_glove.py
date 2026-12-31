"""python3 mine_glove.py: the first game's symbol of the Mine Glove (item 17), redrawn sharp: ../mine-glove.svg, and ../mine-glove-as-the-game.svg.

Measured on the game's own 32 by 32 picture point by point (these are its units, 0 to 32; a point's middle is at x + 0.5). What it shows: a MINE seen from above.
Its parts, all in the one full strength, each a named number below:

  the disc    a solid round disc in the middle. It is round (a free oval came out 6.47 by 6.54)
  the ring    a thin round line about it, with a wide gap between (a free oval: 11.81 by 11.72). Its thickness wavers in the picture from 0.8 to 1.7, thinnest at
              the right and below it, 1.35 on the whole circle: here it is 1.4 everywhere
  the claws   four three-cornered plates, one in each corner, pointing outwards. The two outer edges are straight and lean inwards from the tile's edges by about
              14 degrees; the inner edge is hollow and follows the ring at an even gap: it is a circle about the ring's middle (left free it came out at 14.5
              to 14.9 for all four). The tile does not cut them: their corners are blunt, and end just inside it

Drawn otherwise than measured, on purpose, in mine-glove.svg (mine-glove-as-the-game.svg has all of it as the game has it):
  the middle  the disc's measures (16.7, 16.05), the ring's (16.45, 16.15): here both are the picture's own, (16, 16)
  the claws   the game's four are not alike turned by 90 degrees, only roughly mirrored: they sit about 3 degrees nearer to top and bottom than the diagonals, so that
              the gaps between them are 13.7 wide above and below and 16 at the sides, and the two lower ones stand in from the sides by half a point to a point.
              Here it is one claw, the four's mean, even about its diagonal, four times
  its points  POINTED claws were chosen, for the round ones that this regular mine had first: all three corners are real points, 66 degrees at the
              outer corner, 38 at the side tips. A sharp corner reaches farther out, so it is drawn in by 0.35 and the outer edges lean 12 degrees for 14: the claw covers as much as before"""
from math import cos, hypot, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent

MIDDLE = (16.0, 16.0)                   # of disc, ring and claws
DISC = 6.5                              # its radius
RING, LINE = 11.8, 1.4                  # the radius of the ring's middle line, and its thickness
HOLLOW = 14.65                          # the claws' inner edge: a circle round the same middle
CORNER, LEAN = 1.1, 0.21                # the claws' outer corner, from both edges of the picture; how far the outer edges lean from level and upright (radians)
BLUNT, TIP = 0.9, 0.6                   # as the game has them: how round the outer corner is, and the two side tips

# As the game has them: disc's and ring's own middles, and each claw (corner from its own corner of the picture, lean of the level and of the upright edge, hollow)
GAME_DISC, GAME_RING = (16.7, 16.05), (16.45, 16.15)
GAME_CLAWS = {(1, 1): ((0.73, 0.49), (0.25, 0.29), 14.5), (-1, 1): ((0.88, -0.22), (0.29, 0.19), 14.55),
              (1, -1): ((1.92, -0.39), (0.32, 0.15), 14.9), (-1, -1): ((1.49, 0.19), (0.23, 0.18), 14.7)}


def claw() -> str:
    """The top left claw, even about its diagonal: three points, the inner edge on the circle HOLLOW."""
    along = (cos(LEAN), sin(LEAN))
    ox, oy = (CORNER - m for m in MIDDLE)
    b = ox * along[0] + oy * along[1]
    far = -b - sqrt(b * b - ox * ox - oy * oy + HOLLOW ** 2)            # along the level edge to where the hollow begins
    tip = [CORNER + far * a for a in along]
    return f"M{CORNER} {CORNER}L{tip[0]:.2f} {tip[1]:.2f}A{HOLLOW} {HOLLOW} 0 0 0 {tip[1]:.2f} {tip[0]:.2f}Z"


def games_claw(middle, corner, lean, hollow, side) -> str:
    """One claw of the game's, reckoned as the top left one and mirrored to its side of the picture."""
    cx, cy = (m if s > 0 else 32 - m for m, s in zip(middle, side))
    edges = []                          # the level edge, then the upright one: (its direction from the corner, its normal into the claw)
    for along, inward in (((cos(lean[0]), sin(lean[0])), (-sin(lean[0]), cos(lean[0]))), ((sin(lean[1]), cos(lean[1])), (cos(lean[1]), -sin(lean[1])))):
        # the side tip's little circle touches this edge and the hollow from inside the claw
        ox, oy = corner[0] + TIP * inward[0] - cx, corner[1] + TIP * inward[1] - cy
        b = ox * along[0] + oy * along[1]
        far = -b - sqrt(b * b - ox * ox - oy * oy + (hollow + TIP) ** 2)
        centre = (ox + far * along[0], oy + far * along[1])
        on_hollow = [c * hollow / hypot(*centre) + m for c, m in zip(centre, (cx, cy))]
        on_edge = [corner[i] + far * along[i] for i in (0, 1)]
        edges.append((along, on_edge, on_hollow))
    (u, u_edge, u_hollow), (v, v_edge, v_hollow) = edges
    cut = BLUNT * sqrt((1 + u[0] * v[0] + u[1] * v[1]) / (1 - u[0] * v[0] - u[1] * v[1]))
    at = lambda p: " ".join(f"{q if s > 0 else 32 - q:.2f}" for q, s in zip(p, side))
    turn = int(side[0] * side[1] > 0)
    start, end = ([c + cut * d for c, d in zip(corner, along)] for along in (u, v))
    return (f"M{at(start)}L{at(u_edge)}A{TIP} {TIP} 0 0 {turn} {at(u_hollow)}A{hollow} {hollow} 0 0 {1 - turn} {at(v_hollow)}"
            f"A{TIP} {TIP} 0 0 {turn} {at(v_edge)}L{at(end)}A{BLUNT} {BLUNT} 0 0 {turn} {at(start)}Z")


def draw(name: str, disc, ring, claws: list[str]) -> None:
    # White in the mask is full strength.
    parts = [f'<circle cx="{disc[0]}" cy="{disc[1]}" r="{DISC}" fill="#fff"/>', f'<circle cx="{ring[0]}" cy="{ring[1]}" r="{RING}" fill="none" stroke="#fff" stroke-width="{LINE}"/>', *claws]
    mask = '<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n' + "\n".join(parts) + "\n</mask>"
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    x, y = MIDDLE
    draw("mine-glove", MIDDLE, MIDDLE, [f'<path d="{claw()}" fill="#fff" transform="rotate({turn} {x} {y})"/>' for turn in (0, 90, 180, 270)])
    draw("mine-glove-as-the-game", GAME_DISC, GAME_RING, [f'<path d="{games_claw(GAME_RING, *shape, side)}" fill="#fff"/>' for side, shape in GAME_CLAWS.items()])
