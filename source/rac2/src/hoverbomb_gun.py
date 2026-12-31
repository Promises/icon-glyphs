"""python3 hoverbomb_gun.py: Going Commando's symbol of the Hoverbomb Gun, redrawn sharp: ../hoverbomb-gun.svg, and hoverbomb-gun-as-the-game.svg.

Measured on the game's own 32 by 32 picture point by point (these are its units, 0 to 32; a point's middle is at x + 0.5). What it shows: the sign of an ATOM, a
round nucleus with three orbits round it. Its parts, each a named number below:

  the orbits    ONE oval, drawn three times about the common middle, a sixth of a turn apart: one upright, two slanting. A true ellipse, a little more than
                twice as high as wide, in a line of one even width. Where two cross they simply merge: no line passes over another, and there is no gap
  the nucleus   a solid round disc in the middle

There is nothing else. The six-sided star of lines round the nucleus is the orbits themselves: each is so wide that its two long sides pass the nucleus closely,
and the six sides of the three make the star; the twelve crossings lie on two rings, six near (6.7 from the middle) and six far (9.4). No ring of its own is there.

One strength of the one colour, 1: 195 of the picture's 408 points are full, all others are half-covered edges.

How it was measured: three stroked ovals and a disc, box-sampled to 32 by 32, fitted to all points at once. Each oval left free on its own gave the turns 0.1,
60.2 and 120.0 degrees, the long half axes 13.20, 13.17 and 13.16, the short ones 5.95 three times, the widths 1.54, 1.59 and 1.58: the same oval. The picture is
not squeezed: a stretch across was fitted too and came out at 1.00 (0.99 and 1.01 are both clearly worse), as three equal ovals a sixth of a turn apart must
show it. Top to bottom the picture mirrors itself about y 16 nearly point for point. The numbers below are those after a second round with the true drawing
shrunk to 32 by 32 (short half axis 6.0 for 5.95; between 5.95 and 6.0, 13.2 and 13.25, 1.55 and 1.6 nothing changes that can be told).

Drawn otherwise than measured, on purpose, in hoverbomb-gun.svg (hoverbomb-gun-as-the-game.svg has both as the game has them; at a large size the two are not
told apart, the difference is a quarter of a point):
  the middle    measures (15.75, 16.0): the sign is 28 high and 25.2 wide and stands a quarter of a point left of the picture's middle. Here it stands on
                (16, 16), as far from the left edge as from the right
  the nucleus   measures a quarter of a point above the orbits' middle (15.74, 15.76); here it stands in it, where an atom's nucleus is"""
from pathlib import Path

HERE = Path(__file__).resolve().parent

MIDDLE = (16.0, 16.0)                   # the common middle of orbits and nucleus
GAME_MIDDLE, GAME_NUCLEUS = (15.75, 16.0), (15.75, 15.76)       # where the game's picture has the orbits' middle, and the nucleus'
ORBIT = (6.0, 13.2)                     # the upright oval: half its width, half its height, both to the line's middle
ORBIT_WIDE = 1.6                        # how wide its line is
TURNS = (0, 60, 120)                    # the three orbits: that oval turned by so many degrees about MIDDLE
NUCLEUS = 3.75                          # the disc's radius


def number(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def draw(name: str, middle: tuple[float, float], nucleus: tuple[float, float]) -> None:
    """The sign with its orbits about MIDDLE and its disc about NUCLEUS."""
    n, (x, y) = number, middle
    orbits = [f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(ORBIT[0])}" ry="{n(ORBIT[1])}" fill="none" stroke="#fff" stroke-width="{n(ORBIT_WIDE)}"'
              + (f' transform="rotate({n(turn)} {n(x)} {n(y)})"' if turn else "") + "/>" for turn in TURNS]
    parts = "\n".join(orbits + [f'<circle cx="{n(nucleus[0])}" cy="{n(nucleus[1])}" r="{n(NUCLEUS)}" fill="#fff"/>'])
    # One mask says how strong the colour is at each place, so no strength is ever laid on another: where orbits cross, the colour is there once.
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("hoverbomb-gun", MIDDLE, MIDDLE)
    draw("hoverbomb-gun-as-the-game", GAME_MIDDLE, GAME_NUCLEUS)
