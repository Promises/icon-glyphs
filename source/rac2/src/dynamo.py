"""python3 dynamo.py: Going Commando's symbol of the Dynamo, redrawn sharp: ../dynamo.svg (and dynamo-as-the-game.svg, see below).

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows the gadget's shot:
a charge leaps out of a muzzle as a jagged bolt and bursts where it strikes. One strength only, the full one: every weaker point of the game's is a half-covered one.

  the muzzle   a blunt cone that comes in from outside at the lower right corner, its narrow end towards the shot; the same on both sides of its axis
  the bolt     ONE line of even width that turns five times, with sharp corners: out of the ball, a short bend, and then four spikes that point lower left, upper right,
               lower left and upper right, before it goes into the muzzle
  the ball     a true circle
  the rays     twelve about the ball, a long and a short one in turn, all of one width, cut straight. Ten follow one another in even steps of 25 degrees, from the upper right
               over the top and the left to below; two stand on their own at the right. The bolt has the wide gap at the lower right to itself

Between the first of the ten and the pair (at about 30 degrees) the game's points are empty: two long ones are neighbours there, with a wider gap, and none is added.

dynamo.svg is a mix: the rays evened and whole, the muzzle cut straight at the corner as in the game. Drawn otherwise than measured in it, on purpose:
  the rays     stand in even steps (measured: up to 4 degrees from there, and 8.5 for the long one at the upper left), point at the ball's middle (the game's two at the
               upper left lie flatter and miss it by about 2), and have two lengths and one width
               (measured: long ones 5.1 to 6.1 out to 11.2 to 11.7, short ones 4.8 to 5.7 out to 7.8 to 8.5; 0.7 to 1.5 wide)
  the cut      the game's picture ends at y 2, x 30 and y 30. It cut the topmost ray (9.9 instead of 11.3 long) and the tip of the bolt's last spike: both are whole here.
               The muzzle runs on past x 30 and y 30 to the glyph's own edge and is cut there: cut at 30 it is a small block with five corners that stands by itself
  the joint    the muzzle's narrow end leans by 2 degrees, to meet the bolt in one clean corner (as measured, the two leave a kink a third of a point long)

dynamo-as-the-game.svg has the same parts, all of them cut where the game's picture ends, and the rays at the angles where its points have them."""
from math import cos, hypot, radians, sin, tan
from pathlib import Path

HERE = Path(__file__).resolve().parent
Point = tuple[float, float]
Field = tuple[float, float, float, float]               # left, top, how wide, how high

WHOLE: Field = (0, 0, 32, 32)                           # the glyph's own field
GAME: Field = (2, 2, 28, 28)                            # what the game's picture fills of it
BALL, BALL_R = (13.1, 12.0), 3.5
RAY_FROM = 5.4                                          # how far from the ball's middle every ray begins
RAY_WIDE = 1.15
LONG, SHORT = 11.3, 8.15                                # how far out they end
# A ray: which way it points (degrees from the right, counter-clockwise), how far out it ends.
STEP = 25.0                                             # degrees between two neighbours
ROW_FROM, ROW = 50.5, 10                                # ten rays in even steps: where the first one points, a long one
PAIR_FROM = -12.0                                       # and two on their own to the right, above the bolt: the short one; the long one is a step on
EVEN = [(ROW_FROM + STEP * k, SHORT if k % 2 else LONG) for k in range(ROW)] + [(PAIR_FROM, SHORT), (PAIR_FROM + STEP, LONG)]
MEASURED = [(50.6, LONG), (76.4, SHORT), (99.3, LONG), (128.1, SHORT), (159.0, LONG), (174.2, SHORT), (196.9, LONG), (222.2, SHORT), (246.8, LONG), (275.8, SHORT),
            (-9.8, SHORT), (11.3, LONG)]                # the same twelve where the game's points have them
# The bolt's middle line, from inside the ball to inside the muzzle. A sharp corner's tip lies up to 3.7 further out.
BOLT = [(14.3, 12.7), (18.2, 17.37), (17.49, 20.24), (22.48, 17.78), (18.3, 25.4), (27.45, 19.88), (24.8, 25.4)]
BOLT_WIDE = 1.92
NOSE, NOSE_WIDE = (23.87, 24.08), 3.7                   # the muzzle's narrow end: its middle, its width
JOINT = (25.5, 21.98)                                   # inside the bolt: the narrow end runs on to here, so that it meets the bolt's inner corner without a kink
AXIS, FLARE = 40.5, 15.0                                # which way it runs on from there (degrees, clockwise from the right), how much each side opens
MUZZLE_LONG = hypot(28, 28)                             # far past the corner: the field's edge cuts it


def number(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def line(points: list[Point]) -> str: return "M" + "L".join(f"{number(x)} {number(y)}" for x, y in points)


def rays(turns: list[tuple[float, float]]) -> str:
    place = lambda turn, far: (BALL[0] + far * cos(radians(turn)), BALL[1] - far * sin(radians(turn)))
    return "".join(line([place(turn, RAY_FROM), place(turn, end)]) for turn, end in turns)


def muzzle(joint: list[Point]) -> str:
    along, across = (cos(radians(AXIS)), sin(radians(AXIS))), (sin(radians(AXIS)), -cos(radians(AXIS)))
    place = lambda far, side: (NOSE[0] + far * along[0] + side * across[0], NOSE[1] + far * along[1] + side * across[1])
    near, wide = NOSE_WIDE / 2, NOSE_WIDE / 2 + MUZZLE_LONG * tan(radians(FLARE))
    return line([place(0, -near), *joint, place(0, near), place(MUZZLE_LONG, wide), place(MUZZLE_LONG, -wide)]) + "Z"


def draw(name: str, turns: list[tuple[float, float]], joint: list[Point], field: Field) -> None:
    n = number
    left, top, wide, high = field
    parts = "\n".join([
        f'<path d="{rays(turns)}" fill="none" stroke="#fff" stroke-width="{n(RAY_WIDE)}"/>',
        f'<circle cx="{n(BALL[0])}" cy="{n(BALL[1])}" r="{n(BALL_R)}" fill="#fff"/>',
        f'<path d="{line(BOLT)}" fill="none" stroke="#fff" stroke-width="{n(BOLT_WIDE)}" stroke-linejoin="miter" stroke-miterlimit="12"/>',
        f'<path d="{muzzle(joint)}" fill="#fff"/>'])
    # One mask says how strong the colour is at each place, so no strength is ever laid on another.
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect x="{n(left)}" y="{n(top)}" width="{n(wide)}" height="{n(high)}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("dynamo", EVEN, [JOINT], WHOLE)
    draw("dynamo-as-the-game", MEASURED, [], GAME)
