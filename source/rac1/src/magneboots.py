"""python3 magneboots.py: the first Ratchet & Clank's symbol of the Magneboots (item 28), redrawn sharp: ../magneboots.svg.

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows a boot from the side that
hangs upside down under a level metal path, its toe to the left. One strength only, the full one; every weaker point lies on an edge.

  the path     a level bar from edge to edge, 5.5 thick; under it a gap of 2.5 before the boot
  the sole     a plate that stands out beyond the boot by about 3 at the toe and at the heel; its side towards the path is a tread: four teeth with three hollows between them, 1.65 deep
  the boot     a round toe, the instep curving down to the leg, the leg level with the heel's back
  the leg      an upright bar of 8, cut straight at 30.45, inside the picture: it ends there as the game has it

Drawn otherwise than measured, on purpose:
  the tread    level, with even hollows at even distances. The game's teeth fall by about 0.6 from toe to heel, and its hollows' middles lie at 6.5, 15.9 and 23.4, not at 7.0, 15.0 and 23.0
  the plate    both ends grow thinner outwards by the same slope; the heel's is a little blunter in the game
  the path     ends 0.2 inside the picture on both sides; the game's at about 0.2 and 31.6"""
from pathlib import Path

HERE = Path(__file__).resolve().parent

# The metal path: left, top, right, bottom.
BAR = (0.2, 1.9, 31.8, 7.4)

# The sole, a plate that stands out beyond the boot at both ends: where it begins and ends, how high its teeth reach, how deep the hollows between them go.
SOLE = (1.65, 27.2)
TREAD, HOLLOW = 9.95, 11.6
TOE_TOOTH, TOOTH, HEEL_TOOTH = 2.35, 2.1, 1.25     # how wide the first tooth is, the two in the middle, the last one
BLUNT = 0.45                                # how much the plate's corners are bent
LIP = 13.9                                  # where the plate's outstanding ends meet the boot,
SLOPE = 0.2                                 # and how much thinner they grow for each unit outwards

# The boot: the x of its toe, the instep's curve down to the leg, the leg's two sides and its end.
TOE = 4.5
INSTEP = 22.85
CURVE = ((TOE, 19.6), (9.5, 22.35))
LEG = (16.05, 24.0)
END = 30.45


def tread() -> str:
    """From the plate's lower corner at the toe up, along the teeth and hollows, down to its lower corner at the heel; ends where the heel's lower side begins to run back."""
    left, right = SOLE
    chord = (right - left - TOE_TOOTH - HEEL_TOOTH - 2 * TOOTH) / 3
    depth = HOLLOW - TREAD
    radius = (chord ** 2 / 4 + depth ** 2) / (2 * depth)
    # A tooth's corner is bent over BLUNT on both sides; so a hollow's arc begins this much lower.
    begin = TREAD + (radius ** 2 - (chord / 2 - BLUNT) ** 2) ** 0.5 - (radius - depth)
    toe_low, heel_low = LIP - SLOPE * (TOE - left), LIP - SLOPE * (right - LEG[1])
    out = (f"M{left + BLUNT:.2f} {toe_low + SLOPE * BLUNT:.2f}Q{left:.2f} {toe_low:.2f} {left:.2f} {toe_low - BLUNT:.2f}"
           f"V{TREAD + BLUNT:.2f}Q{left:.2f} {TREAD:.2f} {left + BLUNT:.2f} {TREAD:.2f}")
    x = left + TOE_TOOTH
    for _ in range(3):
        end = x + chord
        out += (f"H{x - BLUNT:.2f}Q{x:.2f} {TREAD:.2f} {x + BLUNT:.2f} {begin:.2f}A{radius:.2f} {radius:.2f} 0 0 0 {end - BLUNT:.2f} {begin:.2f}"
                f"Q{end:.2f} {TREAD:.2f} {end + BLUNT:.2f} {TREAD:.2f}")
        x = end + TOOTH
    return (out + f"H{right - BLUNT:.2f}Q{right:.2f} {TREAD:.2f} {right:.2f} {TREAD + BLUNT:.2f}V{heel_low - BLUNT:.2f}"
            f"Q{right:.2f} {heel_low:.2f} {right - BLUNT:.2f} {heel_low + SLOPE * BLUNT:.2f}")


def leg() -> str:
    """Down the heel and the leg, along the leg's end, up again and round the instep to the toe."""
    (ax, ay), (bx, by) = CURVE
    return f"L{LEG[1]:.2f} {LIP:.2f}V{END:.2f}H{LEG[0]:.2f}V{INSTEP:.2f}C{bx:.2f} {by:.2f} {ax:.2f} {ay:.2f} {TOE:.2f} {LIP:.2f}Z"


def draw(name: str) -> None:
    left, top, right, bottom = BAR
    outlines = (f"M{left} {top}H{right}V{bottom}H{left}Z", tread() + leg())
    # White in the mask is full strength.
    parts = "\n".join(f'<path d="{outline}" fill="#fff"/>' for outline in outlines)
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__": draw("magneboots")
