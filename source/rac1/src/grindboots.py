"""python3 grindboots.py: the first Ratchet & Clank's symbol of the Grindboots (item 29), redrawn sharp: ../grindboots.svg (beside this file).

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows a boot from the side, toe to
the left, over a rail that climbs to the right. One strength only, the full one; every weaker point lies on an edge. Nothing else is there: no sparks, no lines of speed.

It is the Magneboots' boot (item 28), stood on its feet: that outline mirrored top to bottom, 0.94 as wide, 0.82 as high, and slanted, not turned: every upright line stays upright and
only what was level climbs, by the rail's own slope. The rail is that symbol's path, made the same way (5.5 thick there, 4.55 here: 0.83).

  the rail     a straight bar of 4.55 (measured straight down), climbing 0.267 for each unit; its ends are upright, just inside the picture
  the boot     the instep's curve from the toe up to a sharp corner at the leg, as the Magneboots have it
  the sole     a plate that stands out beyond the boot at the toe and at the heel. Under it three steps, level underneath, each a step higher than the last, and a short tooth at the toe
  the leg      an upright bar of 7.6. It is longer than the Magneboots' and reaches the picture's upper edge, where it is cut level

Drawn otherwise than measured, on purpose:
  the steps    all three alike and at even distances, their inner corners bent rounder than the outer ones; the plate's corners a little bent
  the leg      ends at 0.33, where the weak uppermost row puts it; no end of a shaft is added

The Magneboots' sole has round hollows between studs instead of steps. The points here speak plainly for the steps (the sum of squared differences over the boot is nearly three
times as large with hollows), and they were chosen."""
from pathlib import Path

HERE = Path(__file__).resolve().parent

# The rail: where it begins and ends, the height of its upper edge at x = 0, its thickness straight down, how much it climbs for each unit to the right.
RAIL = (0.64, 31.45)
RAIL_TOP, RAIL_THICK = 27.1, 4.55
SLOPE = 0.267

# The sole's plate: its two ends, where its upper side begins at the toe's end and at the heel's.
SOLE = (3.5, 27.2)
LIP_TOE, LIP_HEEL = 21.05, 14.4
BLUNT = 0.45                                # how much its outer corners are bent
HOLLOW = 0.8                                # and the inner corners of the steps

# The steps: how deep the tooth at the toe reaches and where its slanted side begins; from one step to the next, how much higher each is, how far its slanted side runs.
TREAD, FIRST = 23.9, 4.05
STEP, RISE, RUN = 7.2, 2.25, 2.8

# The boot: where its curve leaves the plate, the curve up to the instep, the instep's corner, the leg's two sides and its end, where the heel's plate leaves the leg.
TOE = (5.9, 19.5)
CURVE = ((6.9, 14.6), (11.3, 11.3))
INSTEP = 9.25
LEG = (16.8, 24.4)
END = 0.33
HEEL = 14.65

Corner = tuple[float, float, float]         # x, y, and over which length it is bent (0: sharp)


def bent(corners: list[Corner]) -> str:
    """Straight lines from corner to corner, each corner bent over its own length. The first and the last must be sharp."""
    out = f"M{corners[0][0]:.2f} {corners[0][1]:.2f}"
    for (ax, ay, _), (x, y, bend), (bx, by, _) in zip(corners, corners[1:], corners[2:]):
        if not bend:
            out += f"L{x:.2f} {y:.2f}"
            continue
        a, b = bend / ((ax - x) ** 2 + (ay - y) ** 2) ** 0.5, bend / ((bx - x) ** 2 + (by - y) ** 2) ** 0.5
        out += f"L{x + a * (ax - x):.2f} {y + a * (ay - y):.2f}Q{x:.2f} {y:.2f} {x + b * (bx - x):.2f} {y + b * (by - y):.2f}"
    return out + f"L{corners[-1][0]:.2f} {corners[-1][1]:.2f}"


def upper() -> str:
    """From the heel's plate up the leg, along its end, down to the instep and round it to the toe."""
    (ax, ay), (bx, by) = CURVE
    return f"V{END:.2f}H{LEG[0]:.2f}V{INSTEP:.2f}C{bx:.2f} {by:.2f} {ax:.2f} {ay:.2f} {TOE[0]:.2f} {TOE[1]:.2f}Z"


def boot() -> str:
    left, right = SOLE
    corners = [(*TOE, 0), (left, LIP_TOE, BLUNT), (left, TREAD, BLUNT / 2)]
    for step in range(3):
        x, y = FIRST + step * STEP, TREAD - step * RISE
        corners += [(x, y, BLUNT if step else BLUNT / 2), (x + RUN, y - RISE, HOLLOW)]
    corners += [(right, TREAD - 3 * RISE, BLUNT), (right, LIP_HEEL, BLUNT), (LEG[1], HEEL, 0)]
    return bent(corners) + upper()


def rail() -> str:
    (left, right), top = RAIL, lambda x: RAIL_TOP - SLOPE * x
    return f"M{left:.2f} {top(left):.2f}L{right:.2f} {top(right):.2f}V{top(right) + RAIL_THICK:.2f}L{left:.2f} {top(left) + RAIL_THICK:.2f}Z"


def draw(name: str) -> None:
    # White in the mask is full strength.
    parts = "\n".join(f'<path d="{outline}" fill="#fff"/>' for outline in (rail(), boot()))
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__": draw("grindboots")
