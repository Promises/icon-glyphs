"""python3 disc_blade_gun.py: Up Your Arsenal's symbol of the Disc Blade Gun, redrawn sharp: ../disc-blade-gun.svg.

This form was chosen from three. Measured on the game's own 32 by 32 picture point by point (these are its units, 0 to 32; a point's middle is at x + 0.5).
What it shows: a SAW DISC seen from the front, with four blades that reach into the picture's four corners. The whole is one quarter turned round the picture's middle: the
game's picture laid on itself after a quarter turn differs by 0.02 only, mirrored by 0.29. All its teeth are cut for a disc that turns clockwise. From the outside in:

  the rim      full strength; a thin closed ring, 1.15 wide
  the blades   full; four, each grown out of the rim. Its back leaves the rim straight above the middle, runs level along the picture's edge and sweeps up into the corner; its
               face, which cuts, comes back from the corner to the rim, slightly hollow and leaning forward, so that the tip hangs over it; a small round gullet at the face's
               foot runs smoothly into the rim
  the gap      empty, a true ring of 1.2
  the ring     full; round outside, with four teeth inside, cut in the same manner: a face, a round gullet, and one sweeping back to the next tip
  the hub      weaker, a round disc with a round hole; nothing touches it

Two strengths, as the game's has where a point is wholly covered: 1 and 0.565 (144 of 255). There are no weaker lines beside the gap: those points are the rim's, half covered.

Drawn otherwise than measured, on purpose:
  the faces    hooked, with round gullets: a choice, so that it reads more as a saw blade, and NOT in the game's points. There the blades' faces are straight and lie on the
               picture's diagonals, and so do the inner teeth's, as far as points so blurred can show it. Shrunk to 32 by 32 this drawing is 0.032 from the game's points (with straight
               faces 0.025), and most of what that adds is along the blades' faces
  the backs    a blade's measures level at 14.75 from the middle and the rim's outside at 14.6 to 14.7; here both are 14.7, so that the back leaves the rim without a kink.
               An inner tooth's is one smooth sweep, close to the measured inner edge of the ring"""
from dataclasses import dataclass
from math import cos, hypot, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE, MIDDLE, QUARTERS = 32, 16.0, 4
FULL, WEAK, NONE = 1.0, 0.565, 0.0
DIAGONAL = 45.0                                             # where the tips stand: degrees clockwise from straight above

RIM_OUT, RIM_IN = 14.7, 13.55
RING_OUT = 12.35
HUB, HOLE = 6.57, 2.0


@dataclass(frozen=True)
class Hook:
    """A tooth's face and gullet."""
    gullet: float                                           # the gullet's radius
    past: float                                             # how many degrees behind the tip's diagonal the gullet's middle lies; the less, the more the tip hangs over
    face: float                                             # the radius of the hollow face; the smaller, the hollower


BLADE = Hook(1.1, 3.2, 40.0)
BLADE_LEVEL = 8.0                                           # how far a blade's back runs level, from straight above the middle to the right, before it sweeps up into the corner
BLADE_SWEEP = 12.2                                          # where that sweep is drawn towards: how far right, at the back's level

TOOTH = Hook(0.75, 4.2, 12.0)
TOOTH_TIP, TOOTH_FOOT = 8.35, 10.6                          # how far out an inner tooth's tip lies, and how far out its gullet reaches
BACK_LEAVES, BACK_FIRST = 15.0, 6.3                         # how much its back leans inward where it leaves the gullet (degrees from the ring's round), and how far it keeps that direction
BACK_LAST = 5.6                                             # over how long it comes to the next tip, there along the ring's round


def number(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def spot(p) -> str: return f"{number(p[0])} {number(p[1])}"


def grey(strength: float) -> str: return "#" + f"{round(strength * 255):02x}" * 3


def disc(radius: float, strength: float) -> str: return f'<circle cx="{number(MIDDLE)}" cy="{number(MIDDLE)}" r="{number(radius)}" fill="{grey(strength)}"/>'


def arc(radius: float, clockwise: bool, end: str) -> str: return f"A{number(radius)} {number(radius)} 0 0 {int(clockwise)} {end}"


def place(right: float, up: float, quarter: int):
    """A place given from the middle, turned clockwise by so many quarters, in the picture's own units."""
    for _ in range(quarter): right, up = up, -right
    return MIDDLE + right, MIDDLE - up


def away(turn: float, out: float):
    """The place OUT from the middle, TURN degrees clockwise from straight above: right and up."""
    return out * sin(radians(turn)), out * cos(radians(turn))


def bite(tip, hollow, hook: Hook):
    """Where the face, a hollow arc from TIP, runs into the gullet round HOLLOW: both circles touch there."""
    # The face's middle lies hook.face from the tip and hook.face - hook.gullet from the gullet's middle, on the side the tooth cuts towards.
    dx, dy = hollow[0] - tip[0], hollow[1] - tip[1]
    apart, near, far = hypot(dx, dy), hook.face, hook.face - hook.gullet
    along = (near ** 2 - far ** 2 + apart ** 2) / (2 * apart)
    across = sqrt(near ** 2 - along ** 2)
    sides = [(tip[0] + (dx * along - side * dy * across) / apart, tip[1] + (dy * along + side * dx * across) / apart) for side in (1, -1)]
    middle = max(sides, key=lambda p: p[0] - p[1])          # clockwise of the diagonal at the upper right
    return tuple(m + (h - m) * near / far for m, h in zip(middle, hollow))


def blades() -> str:
    """The rim's outside and the four blades in one outline, clockwise from straight above: a blade's back, its face, its gullet, then the rim as far as the next blade."""
    turn, tip = DIAGONAL + BLADE.past, (SIZE / 2, SIZE / 2)
    foot = bite(tip, away(turn, RIM_OUT + BLADE.gullet), BLADE)
    d = f"M{spot(place(0, RIM_OUT, 0))}"
    for quarter in range(QUARTERS):
        at = lambda p: spot(place(*p, quarter))
        d += (f"L{at((BLADE_LEVEL, RIM_OUT))}Q{at((BLADE_SWEEP, RIM_OUT))} {at(tip)}" + arc(BLADE.face, False, at(foot))
              + arc(BLADE.gullet, False, at(away(turn, RIM_OUT))) + arc(RIM_OUT, True, at((RIM_OUT, 0))))
    return f'<path d="{d}Z" fill="{grey(FULL)}"/>'


def ring_hole() -> str:
    """What is empty inside the ring, clockwise from the gullet at the upper right: a back, the tip it ends in, that tooth's face and gullet, and so on round."""
    turn = DIAGONAL + TOOTH.past
    tip, hollow = away(DIAGONAL, TOOTH_TIP), away(turn, TOOTH_FOOT - TOOTH.gullet)
    foot, lean = bite(tip, hollow, TOOTH), turn + BACK_LEAVES
    start = tuple(a + b for a, b in zip(hollow, away(lean, TOOTH.gullet)))
    leaves = tuple(a + b for a, b in zip(start, away(lean + 90, BACK_FIRST)))
    comes = tuple(a - b for a, b in zip(tip, away(DIAGONAL + 90, BACK_LAST)))
    d = f"M{spot(place(*start, 0))}"
    for quarter in range(QUARTERS):
        here, after = (lambda p: spot(place(*p, quarter))), (lambda p: spot(place(*p, quarter + 1)))
        d += f"C{here(leaves)} {after(comes)} {after(tip)}" + arc(TOOTH.face, True, after(foot)) + arc(TOOTH.gullet, True, after(start))
    return f'<path d="{d}Z" fill="{grey(NONE)}"/>'


def draw(name: str) -> None:
    parts = [blades(), disc(RIM_IN, NONE), disc(RING_OUT, FULL), ring_hole(), disc(HUB, WEAK), disc(HOLE, NONE)]
    # One mask says how strong the colour is at each place, so no strength is ever laid on another.
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n' + "\n".join(parts) + "\n</mask>"
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("disc-blade-gun")
