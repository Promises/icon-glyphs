"""python3 bouncer.py: Going Commando's symbol of the Bouncer, redrawn sharp: ../bouncer.svg.

Measured on the game's own 32 by 32 picture point by point (these are its units, 0 to 32; a point's middle is at x + 0.5). What it shows: the Bouncer's big bomb
with the EIGHT SMALL BOMBS that it bursts into round it. A flat sign in ONE strength: 268 points are wholly covered and every one of them is at 255; whatever is
weaker is an edge. The game's is the same left and right and up and down (but for one point, by 14 of 255) and nearly the same after a quarter turn; here it is
exactly so: one eighth, drawn eight times about (16, 16). Its parts, each a named number below:

  the body     a disc about the middle with four round hollows bitten out of it on the diagonals: that leaves a core and four arms, up, down, left and right,
               whose ends lie on the disc's line. Each arm's end is wider than the hollows would leave it: a cap, a point and a half long, with a small step
  the blocks   beyond each arm's end, parted from it by a dark gap of 1.35 points: a block three points long that narrows outwards (5.9 wide to 3.8). Its outer
               end lies flat on the edge of the square that the picture fills. NOT a ball that the square has cut: its width grows faster and faster inwards,
               where a ball's would grow slower
  the bombs    in each hollow, about the hollow's middle: a blunt oval that points outwards and narrows outwards (5 wide near its inner end, 4.3 near its
               outer one, 6.35 long), with 1.3 to 1.4 points of dark between its inner end and the hollow's wall. NOT a round ball: a circle misses the points by
               up to 0.44 of a point's strength, this shape by 0.17 at most
  the holes    a round hole in each bomb near its outer end, 0.7 of a point from the tip

Drawn otherwise than measured, on purpose:
  the quarter turn   the game's upright arms are 4.9 points wide at their neck and its level ones 5.4, and its bombs reach a quarter of a point further down
                     than sideways. The outer blocks are the same to the last number both ways and both arms are as long, so the picture is NOT squeezed:
                     it is unevenness of the drawing. Here all four arms are 5.0 at their thinnest
  the leftovers      faint points (18 to 36 of 255) are left out: two in the dark gap between each block and its cap, one beside a cap's corner, one between
                     a bomb and an upright arm. Those in the gap are no bars that join block and arm: a bar there would be a tenth of a point wide
  the bombs' sides   the game's bombs are fuller at the two places where they come nearest to the arms (0.17 of a point's strength at each): an oval with such
                     shoulders would be a worse shape and no better a sign
  the corners        the blocks' corners and the caps' are a little round (BLOCK_ROUND, CAP_ROUND). The points say that they are sharp or nearly so, and no
                     more than that: up to about half a point fits them as well"""
from math import atan2, cos, hypot, pi, sin, sqrt, tan
from pathlib import Path

HERE = Path(__file__).resolve().parent

MIDDLE = 16.0                                           # the sign's middle, both ways; everything below is counted from it

BODY_RADIUS = 9.65                                      # the disc that the body is cut from: the arms' ends lie on it
HOLLOW, HOLLOW_RADIUS = 7.0, 4.5                        # a hollow's middle lies this far right and this far down of the sign's middle (and mirrored); its radius
CAP_FROM, CAP_HALF = 8.0, 3.1                           # from this far out along an arm its end is a cap: half the cap's width
CAP_ROUND = 0.3                                         # the radius of the cap's four outer corners; 0 leaves them sharp

BLOCK = (11.0, 14.0)                                    # a straight block: from how far out to how far out along its arm's line
BLOCK_HALF = (2.95, 1.9)                                # half its width at its inner end and at its outer end
BLOCK_ROUND = 0.3                                       # the radius of its corners; 0 leaves them sharp

# A diagonal bomb, measured along its diagonal from the hollow's middle (outwards is more) and across it: a four-cornered figure grown by BOMB_ROUND all round.
BOMB_INNER = (-1.1, 0.5)                                # that figure's inner end: where along the diagonal, half its width
BOMB_OUTER = (1.25, 0.15)                               # its outer end
BOMB_ROUND = 2.0                                        # so the bomb is 6.35 long, 5 wide at its inner end and 4.3 at its outer
HOLE, HOLE_RADIUS = 1.74, 0.81                          # the hole: where along the diagonal its middle is; its radius


def number(v: float) -> str: return f"{round(v, 3) + 0.0:.3f}".rstrip("0").rstrip(".")


def placed(turn: float, along: float, across: float) -> tuple[float, float]:
    """A place given along and across a line that leaves the middle at TURN (0 to the right, a quarter of a circle is pi / 2, turning clockwise on the screen)."""
    return MIDDLE + along * cos(turn) - across * sin(turn), MIDDLE + along * sin(turn) + across * cos(turn)


def at(turn: float, along: float, across: float) -> str: return " ".join(map(number, placed(turn, along, across)))


def rounded(corners: list[tuple[float, float]], radius: float, turn: float) -> str:
    """The outline through CORNERS (each along, across; going round clockwise on the screen), every corner rounded with RADIUS."""
    out = []
    for n, (x, y) in enumerate(corners):
        (px, py), (nx, ny) = corners[n - 1], corners[(n + 1) % len(corners)]
        to_before, to_after = hypot(px - x, py - y), hypot(nx - x, ny - y)
        bx, by, ax, ay = (px - x) / to_before, (py - y) / to_before, (nx - x) / to_after, (ny - y) / to_after
        inner = atan2(ax * by - ay * bx, bx * ax + by * ay) % (2 * pi)             # the corner's angle inside the outline
        back = radius / tan(inner / 2) if radius else 0.0
        out.append(f"{'L' if out else 'M'}{at(turn, x + bx * back, y + by * back)}")
        if radius: out.append(f"A{number(radius)} {number(radius)} 0 0 1 {at(turn, x + ax * back, y + ay * back)}")
    return "".join(out) + "Z"


def body() -> str:
    """The body's outline, one arm after the other clockwise: up the cap's side, round the arm's end along the disc, down the cap's other side, and through the hollow
    to the next arm."""
    neck = HOLLOW - sqrt(HOLLOW_RADIUS ** 2 - (CAP_FROM - HOLLOW) ** 2)            # half the arm's width where its cap begins
    end = sqrt(BODY_RADIUS ** 2 - CAP_HALF ** 2)                                  # how far out the cap's side meets the disc
    r, R, h = CAP_ROUND, BODY_RADIUS, HOLLOW_RADIUS
    # The cap's outer corner, rounded: a small circle inside the disc and inside the cap's side, touching both.
    corner_along = sqrt((R - r) ** 2 - (CAP_HALF - r) ** 2)
    on_disc = (corner_along * R / (R - r), (CAP_HALF - r) * R / (R - r)) if r else (end, CAP_HALF)
    out = []
    for quarter in range(4):
        t = quarter * pi / 2
        out.append(f"{'' if out else 'M' + at(t, CAP_FROM, -neck)}L{at(t, CAP_FROM, -CAP_HALF + r)}")
        if r: out.append(f"A{number(r)} {number(r)} 0 0 1 {at(t, CAP_FROM + r, -CAP_HALF)}")
        out.append(f"L{at(t, corner_along if r else end, -CAP_HALF)}")
        if r: out.append(f"A{number(r)} {number(r)} 0 0 1 {at(t, on_disc[0], -on_disc[1])}")
        out.append(f"A{number(R)} {number(R)} 0 0 1 {at(t, on_disc[0], on_disc[1])}")
        if r: out.append(f"A{number(r)} {number(r)} 0 0 1 {at(t, corner_along, CAP_HALF)}")
        out.append(f"L{at(t, CAP_FROM + r, CAP_HALF)}")
        if r: out.append(f"A{number(r)} {number(r)} 0 0 1 {at(t, CAP_FROM, CAP_HALF - r)}")
        out.append(f"L{at(t, CAP_FROM, neck)}A{number(h)} {number(h)} 0 0 0 {at(t, neck, CAP_FROM)}")
    return "".join(out) + "Z"


def block(turn: float) -> str:
    (start, stop), (wide, narrow) = BLOCK, BLOCK_HALF
    return rounded([(start, -wide), (stop, -narrow), (stop, narrow), (start, wide)], BLOCK_ROUND, turn)


def bomb(turn: float) -> str:
    """A diagonal bomb's outline: its flat inner face, a round corner, the flank, a round corner, its flat outer face, and back the same way on the other side."""
    middle = HOLLOW * sqrt(2)
    (a, wa), (b, wb), r = BOMB_INNER, BOMB_OUTER, BOMB_ROUND
    long = hypot(b - a, wb - wa)
    lean, out = -(wb - wa) / long * r, (b - a) / long * r                           # the flank lies this far from the corners' middles: along, across
    p = lambda along, across: at(turn, middle + along, across)
    arc = f"A{number(r)} {number(r)} 0 0 0 "
    return (f"M{p(a - r, -wa)}L{p(a - r, wa)}{arc}{p(a + lean, wa + out)}L{p(b + lean, wb + out)}{arc}{p(b + r, wb)}"
            f"L{p(b + r, -wb)}{arc}{p(b + lean, -wb - out)}L{p(a + lean, -wa - out)}{arc}{p(a - r, -wa)}Z")


def draw(name: str) -> None:
    straight, diagonal = [n * pi / 2 for n in range(4)], [pi / 4 + n * pi / 2 for n in range(4)]
    holes = "".join('<circle cx="{}" cy="{}" r="{}"/>'.format(*map(number, (*placed(t, HOLLOW * sqrt(2) + HOLE, 0), HOLE_RADIUS))) for t in diagonal)
    # White in the mask is full strength, black nothing: the sign has one strength only. No part lies on another but the holes in their bombs.
    parts = "\n".join([f'<path d="{body()}" fill="#fff"/>',
                       f'<path d="{"".join(block(t) for t in straight)}" fill="#fff"/>',
                       f'<path d="{"".join(bomb(t) for t in diagonal)}" fill="#fff"/>',
                       f'<g fill="#000">{holes}</g>'])
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("bouncer")
