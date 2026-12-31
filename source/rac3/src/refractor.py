"""python3 refractor.py: Up Your Arsenal's symbol of the Refractor (a gadget), redrawn sharp: ../refractor.svg.

Measured on the game's own 32 by 32 picture, point by point; the units are that picture's, a point's middle at x + 0.5. What it shows: a
three-spoked wheel, the round shield, in the middle of three broad blades that stand about it as in the sign for radiation. Everything is about ONE middle, MID,
and comes three times, a third of a turn apart:

  the blades   pieces of one broad ring, sharp-cornered: straight below, upper left, upper right. Their straight sides do not point to the middle: each lies
               BLADE_WIDER outside the line that does, along it, so the upper two end below in a level edge
  the hub      a round disc with a round hole, empty, through its middle
  the windows  three in the hub, weak: above, lower left, lower right, that is between the blades. What is left between them is an outer ring, an inner ring round
               the hole, and three straight spokes of one width, each in line with a blade
  the glow     three weak pieces of a thin ring close round the hub, one in front of each blade and nothing between them; a dark even gap parts it from the blade

The glow's pieces are as measured (the choice of two): a little narrower than the blades, at both ends (the upper two and the lower one, measured
apart, say the same).

Two strengths of the one colour: 1, and 0.306 for windows and glow (78 of 255 on every wholly covered point).

Drawn otherwise than measured, on purpose: one middle for all (one by one the hub's is at y 15.41, the blades' at 15.23); the three blades exactly alike (the lower one's
inner edge lies 0.35 further out in the game's); the blades' outer edge at 16, where it just touches the picture's left and right edge (measured 16.1).

Everything below is a named number: a distance from MID, unless it says otherwise."""
from math import cos, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
FULL, WEAK, NOTHING = 1.0, 0.306, 0.0                   # the strengths
MID = (16.0, 15.3)
THIRDS = 3

HOLE = 1.8
WINDOW_IN, WINDOW_OUT = 3.22, 5.02
HUB = 7.1
GLOW = 8.6                                              # the glow's outer edge; it begins at the hub's
BLADE_IN, BLADE_OUT = 9.8, 16.0
SPOKE = 3.04                                            # how wide a spoke is
BLADE_WIDER = 1.36                                      # how far a blade's straight side lies outside the line from MID that it runs along
GLOW_WIDER = 0.73                                       # the same for the glow, as measured
UNDER = 0.5                                             # how far the glow runs in under the hub, so that no hairline shows between them


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".") if abs(v) >= 0.0005 else "0"


def grey(v: float) -> str: return "#" + f"{round(v * 255):02x}" * 3


def disc(r, strength) -> str: return f'<circle r="{n(r)}" fill="{grey(strength)}"/>'


def pieces(inner, outer, half, wider, first, strength) -> str:
    """Three equal pieces of the ring from INNER to OUTER, the first one's middle FIRST degrees clockwise from straight below. A piece's two sides are straight and run
    along the lines HALF degrees to either side of its middle, WIDER outside them (less than 0: inside)."""
    a = radians(half)

    def corner(r, side) -> str:                         # where the side, right (1) or left (-1), meets the circle of radius r; the piece straight below
        along = sqrt(r * r - wider * wider)
        return f"{n(side * (along * sin(a) + wider * cos(a)))} {n(along * cos(a) - wider * sin(a))}"

    shape = (f'M{corner(outer, 1)}A{n(outer)} {n(outer)} 0 0 1 {corner(outer, -1)}'
             f'L{corner(inner, -1)}A{n(inner)} {n(inner)} 0 0 0 {corner(inner, 1)}Z')
    return "\n".join(f'<path d="{shape}" transform="rotate({n(first + i * 360 / THIRDS)})" fill="{grey(strength)}"/>' for i in range(THIRDS))


def draw(name: str) -> None:
    # One mask says how strong the colour is at each place, each part over the ones before. So no strength is ever laid on another.
    parts = [
        pieces(BLADE_IN, BLADE_OUT, 30, BLADE_WIDER, 0, FULL),
        pieces(HUB - UNDER, GLOW, 30, GLOW_WIDER, 0, WEAK),
        disc(HUB, FULL),
        pieces(WINDOW_IN, WINDOW_OUT, 60, -SPOKE / 2, 180, WEAK),
        disc(HOLE, NOTHING),
    ]
    layers = "\n".join(parts)
    mask = (f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n'
            f'<g transform="translate({n(MID[0])} {n(MID[1])})">\n{layers}\n</g>\n</mask>')
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("refractor")
