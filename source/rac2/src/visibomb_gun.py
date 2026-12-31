"""python3 visibomb_gun.py: Going Commando's symbol of the Visibomb Gun, redrawn sharp: ../visibomb-gun.svg.

Measured on the game's own 32 by 32 picture point by point (these are its units; a point's middle is at x + 0.5). What it shows: a MISSILE that flies to the right and is
at the same time an EYE, for the weapon's missile is steered by sight. The same above and below one level line (AXIS). From the outside in:

  the body     an almond between two arcs of one large circle, one above and one below; in front they run into a small round nose
  the fins     two, swept back, solid and one with the body: a level outer edge, a straight front that runs into the body's arc, a straight back that leans forward
  the nozzle   the body's own back end between the fins: a short block with a slightly bowed back, that reaches as far back as the fins' tips
  the dark     the eye's opening, also between two large arcs (a little flatter than the body's), closed at either end by a bowed end with rounded corners. So the body's
               line is thin above and below (1.05 at the middle, 0.9 towards the nose), and the body thick at the nose (4.9) and at the back (4.1)
  the pupil    a solid disc in the middle of the dark, touching nothing

One strength, full. The flat insides are 240 of 255 and a rim one point wide is 255: the picture's sharpening, not a part of the drawing.

The picture is not squeezed and nothing is cut: it fills its square's width only (27.5 wide, 19.1 high), the nose is round of itself (a pointed one fits half as badly
again), and the pupil measures within 3 in a hundred of round.

Drawn otherwise than measured, on purpose:
  the halves   the lower is the upper one's exact mirror picture about y 16 (the game's differ by 0.017 in the mean)
  the pupil    a true circle; it measures 4.56 by 4.43 (by half: width, height)
  the dark     its two ends are alike and its highest place is the body's, x 16.5 (they measure 16.5 to 16.6). How round its corners are cannot be told from the points: sharp
               ones and ones of radius 3 fit equally well. Round ones are drawn, for an eye"""
from math import hypot, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
AXIS = 16.0                                             # the level line that the sign is mirrored about: all heights below are distances from it

CREST = 16.5                                            # the x where the body and the dark are highest
BODY = (6.82, 19.2)                                     # the body's arcs: how high at the crest, their radius
NOSE = 3.3                                              # the radius of the round nose
DARK = (5.76, 22.5)                                     # the dark's long arcs: how high at the crest, their radius
DARK_ENDS = (6.75, 24.87)                               # the dark's two bowed ends: x at the axis
END_BOW, CORNER = 12.0, 2.5                             # the radius of both ends' arcs, and of the four rounded corners
PUPIL = (15.9, 4.5)                                     # x of its middle, its radius

FIN_TOP = 9.54                                          # how high the fins' level edge lies
FIN_FROM, FIN_TO = 2.3, 10.45                           # that edge's two ends
FRONT_LEAN, BACK_LEAN = 1.06, 0.33                      # how far the fin's front and back go forward for each step towards the axis
NOZZLE = (2.63, 3.2, 19.0)                              # the nozzle: x of its back at the axis, half its height, the radius of its bow


def number(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".") if abs(v) >= 0.0005 else "0"


def crossing(a, ra: float, b, rb: float, side: int):
    """Where the circle about A with radius RA crosses the one about B with RB: of the two places the one further to the left (SIDE -1) or to the right (1)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    far = hypot(dx, dy)
    along = (ra * ra - rb * rb + far * far) / (2 * far)
    aside = sqrt(ra * ra - along * along)
    return max(((a[0] + (dx * along - s * dy * aside) / far, a[1] + (dy * along + s * dx * aside) / far) for s in (1, -1)), key=lambda place: side * place[0])


def touch(middle, inner):
    """Where a circle about INNER that lies inside a larger one about MIDDLE touches it: the larger one's radius is the last value of MIDDLE."""
    x, y, radius = middle
    far = hypot(inner[0] - x, inner[1] - y)
    return x + (inner[0] - x) * radius / far, y + (inner[1] - y) * radius / far


def outline(upper) -> str:
    """A closed outline from its UPPER half: places (x, height) clockwise from the axis at the back to the axis in front, each with the radius of the arc that leads to
    it, or None for a straight line. The lower half is its mirror picture."""
    d = f"M{number(upper[0][0])} {number(AXIS)}"
    back = [(upper[k - 1][0], -upper[k - 1][1], upper[k][2]) for k in range(len(upper) - 1, 0, -1)]
    for x, height, radius in upper[1:] + back:
        d += (f"A{number(radius)} {number(radius)} 0 0 1 " if radius else "L") + f"{number(x)} {number(AXIS - height)}"
    return d + "Z"


def missile() -> str:
    top, radius = BODY
    middle = (CREST, top - radius, radius)
    nose = (CREST + sqrt((radius - NOSE) ** 2 - middle[1] ** 2), 0.0)       # the round nose's middle: on the axis, its circle inside both arcs
    x, high, bow = NOZZLE
    corner = x + bow - sqrt(bow * bow - high * high)
    # Where the fin's front meets the body's arc: on its way down it comes to the arc from outside.
    outside, inside = 0.0, FIN_TOP
    for _ in range(50):
        down = (outside + inside) / 2
        if hypot(FIN_TO + down * FRONT_LEAN - middle[0], FIN_TOP - down - middle[1]) > radius: outside = down
        else: inside = down
    return outline([(x, 0.0, None), (corner, high, bow), (FIN_FROM + (FIN_TOP - high) * BACK_LEAN, high, None), (FIN_FROM, FIN_TOP, None), (FIN_TO, FIN_TOP, None),
                    (FIN_TO + outside * FRONT_LEAN, FIN_TOP - outside, None), (*touch(middle, nose), radius), (nose[0] + NOSE, 0.0, NOSE)])


def dark() -> str:
    top, radius = DARK
    middle = (CREST, top - radius, radius)
    corners = []
    for x, side in zip(DARK_ENDS, (-1, 1)):
        end = (x - side * END_BOW, 0.0, END_BOW)
        inner = crossing(middle, radius - CORNER, end, END_BOW - CORNER, side)
        corners.append((touch(end, inner), touch(middle, inner)))
    (back_low, back_high), (front_low, front_high) = corners
    return outline([(DARK_ENDS[0], 0.0, None), (*back_low, END_BOW), (*back_high, CORNER), (*front_high, radius), (*front_low, CORNER), (DARK_ENDS[1], 0.0, END_BOW)])


def draw(name: str) -> None:
    n = number
    parts = "\n".join([f'<path d="{missile()}" fill="#fff"/>', f'<path d="{dark()}" fill="#000"/>',
                       f'<circle cx="{n(PUPIL[0])}" cy="{n(AXIS)}" r="{n(PUPIL[1])}" fill="#fff"/>'])
    # One mask says how strong the colour is at each place, as in the other glyphs: here full or nothing.
    (HERE.parent / f"{name}.svg").write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">
<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">
{parts}
</mask>
<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>
</svg>
""")


if __name__ == "__main__":
    draw("visibomb-gun")
