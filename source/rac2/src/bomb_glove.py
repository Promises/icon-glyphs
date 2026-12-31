"""python3 bomb_glove.py: Going Commando's symbol of the Bomb Glove, redrawn sharp: ../bomb-glove.svg.

Measured on the game's own 32 by 32 picture point by point (these are its units, 0 to 32; a point's middle is at x + 0.5). What it shows: a round cartoon bomb with a
burning fuse. Its parts, each a named number below:

  the ball     a true circle, full
  the neck     a short upright block on top of it, one piece with the ball
  the fuse     a line of one width, from the neck's top up and over to the left and down into the spark
  the spark    four short rays about an empty middle, a cross leaning a little to the left; each a little narrower at its outer end, cut straight.
               The fuse comes in between the upper and the right one
  the glint    two dark windows in the ball. A round one at the upper right, and under it a curved blade: its right side runs along the ball's edge (a circle about
               the ball's middle), its upper left side along the round window (a circle about that one's middle), its lower left side hollow

One strength of the one colour: 1 (the game's flat places hold 240 of 255, its edges 255, which is what sharpening leaves). The picture is not squeezed: the ball measures
22.1 wide and 21.8 high.

Drawn otherwise than measured, on purpose:
  the neck     its middle measures x 17.5, the ball's 17.8; here it stands on the ball's middle
  the window   measures 5.2 wide and 4.8 high; here a true circle
  the fuse     in the game its end and the two rays beside it run into one another; here it stops short of them, with a gap that is still seen small"""
from math import cos, hypot, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
Point = tuple[float, float]

BALL, BALL_R = (17.8, 19.0), 11.0                        # its middle, its radius
NECK_WIDE, NECK_TOP = 7.8, 5.7                          # how wide it is, the y of its upper edge
FUSE_END, FUSE_AIM = 2.7, 2.7                           # its burning end: how far from the spark's middle; how far on it still heads straight away from there
FUSE_BEND, FUSE_FOOT = (15.0, 0.9), (18.2, 6.4)         # the curve's second handle, and its other end, inside the neck
FUSE_WIDE = 1.35
SPARK, SPARK_LEAN = (7.0, 7.1), -9.0                    # its middle; how far the cross is turned, degrees (below 0: to the left at the top)
RAY = (1.35, 3.95)                                      # how far from the middle a ray begins and ends
RAY_WIDE = (1.7, 1.5)                                   # how wide it is there
WINDOW, WINDOW_R = (20.05, 14.42), 2.5                  # the round window: its middle, its radius
BLADE_EDGE = 7.46                                       # the blade's right side: how far from the ball's middle
BLADE_TOP = 5.08                                        # its upper left side: how far from the window's middle
BLADE_HOLLOW, BLADE_HOLLOW_R = (14.3, 22.75), 8.0      # its lower left side: the middle and the radius of the circle that it runs along


def number(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def at(p: Point) -> str: return f"{number(p[0])} {number(p[1])}"


def meet(a: Point, ra: float, b: Point, rb: float) -> list[Point]:
    """The two places where the circles about A and B meet."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    apart = hypot(dx, dy)
    along = (apart ** 2 + ra ** 2 - rb ** 2) / (2 * apart)
    off = sqrt(ra ** 2 - along ** 2)
    x, y = a[0] + along * dx / apart, a[1] + along * dy / apart
    return [(x - off * dy / apart, y + off * dx / apart), (x + off * dy / apart, y - off * dx / apart)]


def blade() -> str:
    top = max(meet(BALL, BLADE_EDGE, WINDOW, BLADE_TOP))                        # the one further right
    foot = max(meet(BALL, BLADE_EDGE, BLADE_HOLLOW, BLADE_HOLLOW_R), key=lambda p: p[1])        # the lower one
    left = max(meet(WINDOW, BLADE_TOP, BLADE_HOLLOW, BLADE_HOLLOW_R))
    arc = lambda r, sweep, to: f"A{number(r)} {number(r)} 0 0 {sweep} {at(to)}"
    return f"M{at(top)}{arc(BLADE_EDGE, 1, foot)}{arc(BLADE_HOLLOW_R, 0, left)}{arc(BLADE_TOP, 0, top)}Z"


def fuse() -> str:
    turn = radians(SPARK_LEAN - 45)                     # midway between the upper and the right ray
    away = lambda far: at((SPARK[0] + far * cos(turn), SPARK[1] + far * sin(turn)))
    return f"M{away(FUSE_END)}C{away(FUSE_END + FUSE_AIM)} {at(FUSE_BEND)} {at(FUSE_FOOT)}"


def rays() -> str:
    out = []
    for quarter in range(4):
        turn = radians(SPARK_LEAN + 90 * quarter)
        place = lambda far, side: at((SPARK[0] + far * cos(turn) - side * sin(turn), SPARK[1] + far * sin(turn) + side * cos(turn)))
        (near, far), (wide, narrow) = RAY, RAY_WIDE
        out.append(f"M{place(near, -wide / 2)}L{place(far, -narrow / 2)}L{place(far, narrow / 2)}L{place(near, wide / 2)}Z")
    return "".join(out)


def draw(name: str) -> None:
    n = number
    parts = "\n".join([
        f'<circle cx="{n(BALL[0])}" cy="{n(BALL[1])}" r="{n(BALL_R)}" fill="#fff"/>',
        f'<rect x="{n(BALL[0] - NECK_WIDE / 2)}" y="{n(NECK_TOP)}" width="{n(NECK_WIDE)}" height="{n(BALL[1] - NECK_TOP)}" fill="#fff"/>',
        f'<path d="{fuse()}" fill="none" stroke="#fff" stroke-width="{n(FUSE_WIDE)}"/>',
        f'<path d="{rays()}" fill="#fff"/>',
        f'<circle cx="{n(WINDOW[0])}" cy="{n(WINDOW[1])}" r="{n(WINDOW_R)}" fill="#000"/>',
        f'<path d="{blade()}" fill="#000"/>'])
    # One mask says how strong the colour is at each place, so no strength is ever laid on another.
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("bomb-glove")
