"""python3 thruster_pack.py: the first Ratchet & Clank's symbol of the Thruster-Pack (item 3), redrawn sharp: ../thruster-pack.svg (beside this file).

Measured on the game's own 32 by 32 picture (its units, 0 to 32; a point's middle is at x + 0.5): where each edge crosses the rows and the columns, from how much of the edge's
points is covered. It shows a jet nozzle that points down, with its flame, Clank's jet pack. One strength only, the full one; every weaker point lies on an edge. Three parts:

  the plate   one, at the top: level above and below, its sides slanted, 17 to 18.5 broad. It touches the tile's upper edge
  the bell    21.3 broad above and 24 below, level above; its lower edge hangs down in the middle by about 1.3, the round mouth seen a little from below. 2.75 below the plate
  the flame   2.4 below the bell. Its root is 7 broad; broadest (9.5) at a third of its length, the left side
              furthest out at 19.9, the right one lower, at 21.2. The right side bulges all the way down, the left one turns hollow at 25.7, so the tip bends to the lower left

Plate and bell are mirrored about one middle line, and their sides lie on ONE circle, very large, so that they are two pieces of one round nozzle.

Drawn otherwise than measured, on purpose:
  the axis    the game's plate stands on 15.95, the bell on 16.1: here both on 16, the picture's own middle
  the plate   closed 0.3 inside the picture; its lower edge 0.2 lower, so that it keeps its height. The gap under it is 2.6 for 2.75
  the sides   up to 0.25 from the game's, which are straighter on the bell and steeper on the plate
  the root    level; the game's is a little hollow (0.3), which drawn sharp and large looks like a tooth
  the mouth   one even arc; the game's edge is level in the middle and falls off to the sides in a slant, at most 0.3 beside this arc"""
from pathlib import Path

HERE = Path(__file__).resolve().parent

AXIS = 16.0                             # the nozzle's middle line
SIDE = [(0.5, 8.6), (6.3, 10.65), (12.3, 12.05)]     # three places on the nozzle's side: how far down, how far out from the middle line
PLATE = (0.3, 3.1)                      # the upper piece: from, to
BELL = (5.72, 12.35)                    # the bell: from, to (at its corners)
BULGE = 1.4                             # how much lower the bell's edge hangs in the middle

# The flame's outline, clockwise from its tip: a place, then two handles and the next place, line by line.
FLAME = [(15.0, 31.35),
         (15.0, 28.75), (14.62, 27.47), (13.52, 25.7),
         (12.42, 23.93), (11.3, 22.35), (11.3, 19.9),
         (11.3, 18.4), (11.75, 17.2), (12.45, 16.05),
         (12.63, 15.77), (12.86, 15.7), (13.25, 15.7),
         (15.1, 15.7), (17.1, 15.7), (19.05, 15.7),
         (19.44, 15.7), (19.67, 15.77), (19.85, 16.05),
         (20.55, 17.3), (20.95, 19.3), (20.95, 21.2),
         (20.95, 25.4), (18.8, 28.6), (15.0, 31.35)]


def circle(points):
    """The middle and radius of the circle through three points (down, out from the axis)."""
    (a, p), (b, q), (c, r) = points
    d = 2 * (a * (q - r) + b * (r - p) + c * (p - q))
    s, t, u = a * a + p * p, b * b + q * q, c * c + r * r
    x, y = (s * (q - r) + t * (r - p) + u * (p - q)) / d, (s * (c - b) + t * (a - c) + u * (b - a)) / d
    return x, y, ((a - x) ** 2 + (p - y) ** 2) ** 0.5


DOWN, OUT, RADIUS = circle(SIDE)


def half(y: float) -> float: return OUT + (RADIUS ** 2 - (y - DOWN) ** 2) ** 0.5


def piece(top: float, bottom: float, bulge: float = 0) -> str:
    """A piece of the nozzle between two heights; its lower edge is an arc that hangs down by `bulge` in the middle."""
    a, b = half(top), half(bottom)
    side = f"A{RADIUS:.2f} {RADIUS:.2f} 0 0 1 "
    rim = (b * b + bulge * bulge) / (2 * bulge) if bulge else 0
    low = f"A{rim:.2f} {rim:.2f} 0 0 1 " if bulge else "L"
    return (f"M{AXIS - a:.2f} {top:.2f}L{AXIS + a:.2f} {top:.2f}{side}{AXIS + b:.2f} {bottom:.2f}"
            f"{low}{AXIS - b:.2f} {bottom:.2f}{side}{AXIS - a:.2f} {top:.2f}Z")


def flame() -> str:
    return "M{:.2f} {:.2f}".format(*FLAME[0]) + "".join(
        "C" + " ".join(f"{x:.2f} {y:.2f}" for x, y in FLAME[i:i + 3]) for i in range(1, len(FLAME), 3)) + "Z"


def draw(name: str) -> None:
    # White in the mask is full strength.
    parts = "\n".join(f'<path d="{d}" fill="#fff"/>' for d in (piece(*PLATE), piece(*BELL, BULGE), flame()))
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__": draw("thruster-pack")
