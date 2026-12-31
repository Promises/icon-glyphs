"""python3 warp_pad.py: Up Your Arsenal's symbol of the Warp Pad (a gadget), redrawn sharp: ../warp-pad.svg.
The game's Star Map and Master Plan show the same picture.

Measured on the game's own 32 by 32 picture, point by point; the units are that picture's, a point's middle at x + 0.5. What it shows: a round
plate that lies on the ground, seen from above, with three arms that hold it. All its circles are true circles about ONE middle, MID. From the middle outwards:

  the hub      a round disc, weak, inside a broad full-strength ring
  the plate    a stronger round band, one, between two dark grooves as weak as the hub
  the rim      a full-strength ring
  the arms     three straight bars of one width, at full strength, from the hub's ring across the plate and the rim and out: one straight up, two down to the sides.
               All three point to MID
  the collars  a short crosspiece on each arm, between the rim and the eye
  the eyes     a small ring with an empty round hole at each arm's end

Three strengths of the one colour: 1, 0.706 (the plate's band: 180 to 190 of 255 where it covers a point wholly) and 0.306 (the hub: 78 of 255 on every wholly
covered point). No groove covers a point wholly; the hub's strength fits them.

The arms are NOT a third of a turn apart in the game's: the lower two slope down by 35 degrees (measured 35.6 and 34.7), where thirds would have 30.
They stay so (the choice of two).

Drawn otherwise than measured, on purpose: the three arms exactly alike (the game's eyes stand 15.7, 15.8 and 16.2 from the middle, its collars 12.2, 11.4 and 11.7); the
eyes whole, which the picture's edge had shaved by up to 0.2 (they are 0.07 smaller and stand 0.1 further in); the plate in the middle from left to right (measured 15.9);
the two grooves equally wide (measured 0.8 and 0.65).

Everything below is a named number: a distance from MID, unless it says otherwise."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
FULL, BAND, WEAK, NOTHING = 1.0, 0.706, 0.306, 0.0      # the strengths

HUB, HUB_RING = 2.67, 4.72                              # outer radii, from the middle outwards: the hub's disc, its ring,
GROOVE_IN, BAND_OUT = 5.42, 7.14                        # the inner groove, the band,
GROOVE_OUT, RIM = 7.84, 9.9                             # the outer groove, the rim

ARM = 2.1                                               # how wide an arm is
COLLAR = 11.6                                           # where a collar's middle lies
COLLAR_LONG, COLLAR_THICK, COLLAR_BEND = 4.9, 1.0, 0.25 # its size across the arm and along it, and the radius of its corners
EYE = 15.6                                              # where an eye's middle lies
EYE_HOLE, EYE_OUT = 1.05, 3.0                           # its radii, from its own middle


MID = (16.0, 18.6)
SLOPE = 35                                              # how far the lower two arms point down from level, in degrees


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".") if abs(v) >= 0.0005 else "0"


def grey(v: float) -> str: return "#" + f"{round(v * 255):02x}" * 3


def disc(r: float, strength: float, up: float = 0) -> str:
    """A round disc about MID, or UP above it."""
    return f'<circle{f" cy={chr(34)}{n(-up)}{chr(34)}" if up else ""} r="{n(r)}" fill="{grey(strength)}"/>'


def bar(wide: float, start: float, end: float, bend: float = 0) -> str:
    """A full-strength bar on the upright arm, from START to END above MID, with corners of the radius BEND."""
    corners = f' rx="{n(bend)}"' if bend else ""
    return f'<rect x="{n(-wide / 2)}" y="{n(-end)}" width="{n(wide)}" height="{n(end - start)}"{corners} fill="{grey(FULL)}"/>'


def arm(turn: float) -> str:
    """One arm with its collar and its eye, drawn upright and turned clockwise by TURN degrees. It begins under the hub's ring, so that no hairline shows between them."""
    shapes = [bar(ARM, (HUB + HUB_RING) / 2, EYE), bar(COLLAR_LONG, COLLAR - COLLAR_THICK / 2, COLLAR + COLLAR_THICK / 2, COLLAR_BEND),
              disc(EYE_OUT, FULL, EYE), disc(EYE_HOLE, NOTHING, EYE)]
    return f'<g transform="rotate({n(turn)})">\n' + "\n".join(shapes) + "\n</g>"


def draw(name: str) -> None:
    # One mask says how strong the colour is at each place, each part painted over the ones before. So no strength is ever laid on another.
    parts = [disc(RIM, FULL), disc(GROOVE_OUT, WEAK), disc(BAND_OUT, BAND), disc(GROOVE_IN, WEAK)]
    parts += [arm(turn) for turn in (0, 90 + SLOPE, -90 - SLOPE)]
    parts += [disc(HUB_RING, FULL), disc(HUB, WEAK)]
    layers = "\n".join(parts)
    mask = (f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n'
            f'<g transform="translate({n(MID[0])} {n(MID[1])})">\n{layers}\n</g>\n</mask>')
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("warp-pad")
