"""python3 gravity_bomb.py: Going Commando's symbol of the Gravity Bomb, redrawn sharp: ../gravity-bomb.svg.

Measured on the game's own 32 by 32 picture point by point (these are its units, 0 to 32; a point's middle is at x + 0.5). What it shows: a round ball with a FACE,
a smile under one upright eye. Its parts, each a named number below:

  the ring     the ball's outline, a true circle, one width all round
  the eye      a full upright oval in the upper middle, nearly twice as high as wide
  the smile    the lower half of a wide oval and a little more, one width all along; it does not thin towards its ends
  the cheeks   a short straight stroke across each end of the smile, slanting down and out, as a drawn smile has them; its lower end stops just short of the ring
  the ground   everything inside the ring, at a very weak strength, the same between smile and ring as over the smile

Two strengths of the one colour, as the game's has here where a point is wholly covered: 1 (all the lines and the eye) and 0.08 (the ground: 20 of 255, everywhere).

Drawn otherwise than measured, on purpose:
  the middle   the ring's middle measures (16.15, 16.15), the smile's x 16.05 and the eye's x 15.9; here all three stand on x 16 and the ring on (16, 16), so that
               the sign is the same left and right and as far from all four edges. The two cheeks measure the same within 0.3 of a point; here they are mirrored
  the ground   the game's has a dark hem, a point wide, beside every line and round the eye; it is read as what the shrinking of a larger picture leaves beside
               a hard edge, and not as a part of the thing. Here the ground runs up to the lines"""
from math import cos, pi, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent

MIDDLE = 16.0                                           # the line that the sign is mirrored about
GROUND_STRENGTH = 0.08                                  # against the lines' 1; 0 leaves the ground out

RING, RING_WIDE = (16.0, 13.35), 1.5                    # y of its middle, the radius of its middle line; how wide the line is
EYE = (11.13, 2.08, 3.83)                               # y of its middle, half its width, half its height
SMILE, SMILE_WIDE = (14.78, 10.32, 8.45), 1.05          # y of its oval's middle, half that oval's width and height (to the line's middle); how wide the line is

# The right cheek's stroke (the left is its mirror picture): its upper end and its lower end, each as how far from MIDDLE and at what y; its width. Round ends.
CHEEK, CHEEK_WIDE = ((9.0, 12.65), (11.5, 15.35)), 0.8


def number(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def smile_end(wide: float, high: float) -> tuple[float, float]:
    """Where the oval about the smile's middle, WIDE and HIGH by half, meets the right cheek's middle line: how far from MIDDLE, and y."""
    (ax, ay), (bx, by) = CHEEK
    beyond = lambda turn: (wide * cos(turn) - ax) * (by - ay) - (SMILE[0] + high * sin(turn) - ay) * (bx - ax)      # above 0 on the ring's side of that line
    inside, outside = pi / 2, -pi / 4                   # the smile's lowest place, and one well above the cheek
    for _ in range(50):
        half = (inside + outside) / 2
        if beyond(half) < 0: inside = half
        else: outside = half
    return wide * cos(inside), SMILE[0] + high * sin(inside)


def smile() -> str:
    """The smile's outline: along its outer side from the left cheek to the right one, and back along its inner side. It ends under the cheeks' strokes, cut along
    their middle lines, so that no corner of it stands out over them."""
    def side(out: float, sweep: int) -> tuple[str, str, str]:
        wide, high = SMILE[1] + out, SMILE[2] + out
        x, y = smile_end(wide, high)
        return f"{number(MIDDLE - x)} {number(y)}", f"{number(MIDDLE + x)} {number(y)}", f"A{number(wide)} {number(high)} 0 {int(y < SMILE[0])} {sweep} "
    left, right, along = side(SMILE_WIDE / 2, 0)
    left_in, right_in, back = side(-SMILE_WIDE / 2, 1)
    return f"M{left}{along}{right}L{right_in}{back}{left_in}Z"


def draw(name: str) -> None:
    n, m = number, MIDDLE
    grey = "#" + f"{round(GROUND_STRENGTH * 255):02x}" * 3
    cheeks = "".join(f"M{n(m + side * CHEEK[0][0])} {n(CHEEK[0][1])}L{n(m + side * CHEEK[1][0])} {n(CHEEK[1][1])}" for side in (-1, 1))
    parts = "\n".join([
        f'<circle cx="{n(m)}" cy="{n(RING[0])}" r="{n(RING[1])}" fill="{grey}" stroke="#fff" stroke-width="{n(RING_WIDE)}"/>',
        f'<ellipse cx="{n(m)}" cy="{n(EYE[0])}" rx="{n(EYE[1])}" ry="{n(EYE[2])}" fill="#fff"/>',
        f'<path d="{smile()}" fill="#fff"/>',
        f'<path d="{cheeks}" stroke="#fff" stroke-width="{n(CHEEK_WIDE)}" stroke-linecap="round"/>'])
    # One mask says how strong the colour is at each place, so no strength is ever laid on another.
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("gravity-bomb")
