"""python3 thermanator.py: Going Commando's symbol of the Thermanator (it freezes and heats water), redrawn sharp: ../thermanator.svg, and thermanator-as-the-game.svg.

Measured on the game's own 32 by 32 picture point by point (its units, 0 to 32; a point's middle is at x + 0.5). What it shows: an upright THERMOMETER. Its parts:

  the glass     one outline: a tube with a half-round top that runs into a round bulb with a plain corner on both sides; hollow, and open from tube to bulb
  the liquid    a solid ball in the bulb, with an even dark gap round it, and a column from it up the middle of the tube, dark on both sides, that ends flat
  the scale     five marks on the tube's left wall, a little longer than half the tube's hollow. The lowest one lies at the liquid's level and touches the column

One strength of the one colour, 1; everything else is half-covered edge.

How it was measured: these shapes, box-sampled to 32 by 32, fitted to all points at once. The picture is SQUEEZED in height to 0.90, to fill the game's square of
28: the bulb's outside, its inside, the ball and the tube's top are all lower than wide, and one squeeze for all of them fits nearly as well (squared error 1.72)
as each left free (1.60); true circles, the bulb cut off at the square's edge, are far worse (4.35). Of the four marks above the column the highest and the lowest
are sharp in the picture (rows 7 and 12), the two between them are blurred into one grey patch (rows 8 to 11) that holds as much colour as two marks: evenly spaced
ones 1.65 apart fit it (1.82); one mark more is worse (2.61).

thermanator.svg              round, all of it on one axis, x 16. Unsqueezed it is 31.1 high at the game's width; here it is 30 high, from 1 to 31, one more than the game's
                             square at either end, and the bulb 17.6 wide for the game's 18
thermanator-as-the-game.svg  squeezed and placed as the game has it, with the game's own widths

Drawn otherwise than measured, on purpose, in thermanator.svg:
  one line      the game's bulb has a thicker line (2.75) than its tube (2.1). Here both are 2.2, and so is the column
  one axis      the game's tube stands at x 15.75, the bulb at 16.1, the ball at 16.2
  the marks     as thick as the gaps between them (0.95 each); measured, the marks are thicker (1.0) than the gaps (0.65), and so run together when small. The scale is
                0.5 longer for it than the unsqueezed measure at this size"""
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent


class Thermometer(NamedTuple):
    """One drawing of it, upright, in round measures (a circle is a circle); SQUEEZE then lowers its height from TOP down."""
    tube: tuple[float, float]           # the tube: its middle line, half its outer width (its round top has that radius)
    tube_line: float                    # how wide the line of the tube is
    top: float                          # where the tube's top lies
    bulb: tuple[float, float, float]    # the bulb's outer circle: middle x, y, radius
    bulb_line: float                    # how wide the bulb's line is
    ball: tuple[float, float, float]    # the liquid in the bulb: middle x, y, radius
    column: tuple[float, float]         # the liquid in the tube: its middle line, its width
    level: float                        # how high it stands; the lowest mark's upper edge lies there too
    marks: int                          # how many marks, that one included
    mark: tuple[float, float]           # how thick a mark is, how far it reaches into the tube from the wall
    pitch: float                        # from one mark to the next
    squeeze: float = 1.0                # height against width


SIGN = Thermometer(tube=(16, 4.3), tube_line=2.2, top=1, bulb=(16, 22.2, 8.8), bulb_line=2.2, ball=(16, 22.2, 4.8), column=(16, 2.2), level=13.4,
                   marks=5, mark=(0.95, 2.3), pitch=1.9)
GAME = Thermometer(tube=(15.75, 4.3), tube_line=2.1, top=2, bulb=(16.1, 24.15, 9.0), bulb_line=2.75, ball=(16.2, 24.1, 4.75), column=(15.75, 2.5), level=15.06,
                   marks=5, mark=(1.1, 2.4), pitch=1.875, squeeze=0.9)


def number(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def tube(x: float, half: float, top: float, bottom: float) -> str:
    """A tube with a round top, open downwards: from its top to BOTTOM."""
    n = number
    return f"M{n(x - half)} {n(bottom)}V{n(top + half)}A{n(half)} {n(half)} 0 0 1 {n(x + half)} {n(top + half)}V{n(bottom)}Z"


def draw(name: str, t: Thermometer) -> None:
    n = number
    circle = lambda x, y, r, fill: f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{fill}"/>'
    box = lambda x, y, wide, high: f"M{n(x)} {n(y)}h{n(wide)}v{n(high)}h{n(-wide)}z"
    (x, half), (bx, by, br), wall = t.tube, t.bulb, t.tube[0] - t.tube[1] + t.tube_line
    # Column and marks are one path, so that no seam shows where they touch; each mark begins half way in the wall for the same reason.
    column = box(t.column[0] - t.column[1] / 2, t.level, t.column[1], t.ball[1] - t.level)
    marks = "".join(box(wall - t.tube_line / 2, t.level - i * t.pitch, t.mark[1] + t.tube_line / 2, t.mark[0]) for i in range(t.marks))
    parts = [f'<path d="{tube(x, half, t.top, by)}" fill="#fff"/>', circle(bx, by, br, "#fff"),                                               # the glass
             f'<path d="{tube(x, half - t.tube_line, t.top + t.tube_line, by)}" fill="#000"/>', circle(bx, by, br - t.bulb_line, "#000"),     # hollowed out
             circle(*t.ball, "#fff"), f'<path d="{column}{marks}" fill="#fff"/>']                                                             # the liquid, the scale
    turn = f' transform="translate(0 {n(t.top * (1 - t.squeeze))}) scale(1 {n(t.squeeze)})"' if t.squeeze != 1 else ""
    shapes = "\n".join(parts)
    # One mask says how strong the colour is at each place, so no strength is ever laid on another.
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n<g{turn}>\n{shapes}\n</g>\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("thermanator", SIGN)
    draw("thermanator-as-the-game", GAME)
