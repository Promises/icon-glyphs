"""python3 shield_charger.py: Up Your Arsenal's symbol of the Shield Charger, redrawn sharp: ../shield-charger.svg.

Measured on the game's own 32 by 32 picture, point by point; the units are that picture's, a point's middle at x + 0.5. What it shows: a ball of
energy with three bands in orbit round it, as in the sign for an atom:

  the outline  a round ring, full strength, about the picture's middle
  the glass    the disc inside it, weak
  the shade    an empty crescent in the glass, open to the lower right: 2.7 wide at the upper left, and there it leaves a weak rim between itself and the outline
  the orbits   three closed bands, full strength. Each passes in FRONT of the ball on one side, over the outline and unbroken, and turns outside the ball at both
               ends; what lies behind the ball is hidden, not seen through it.
                 STEEP    upright, in front on the right, from the top edge of the picture to its bottom edge
                 FALLING  from the upper left to the lower right, in front above the middle; broad at the upper left, thin at the lower right
                 RISING   from the lower left to the upper right, in front below the middle; broad at the upper right, thin at the lower left
               STEEP and RISING cross without a seam. FALLING goes under RISING, with a narrow strip of glass left free before it

Two strengths of the one colour, and empty: 1 (outline, orbits), 0.178 (the glass: 44 to 46 of 255 on every wholly covered point), 0 (the shade).

The orbits are NOT one oval turned three ways: their axes do stand about a sixth of a turn apart (57, 59 and 65 degrees), but they are not equally fat (they bulge to the
front by about 8.9, 2.8 and 6.4 from the ball's middle) nor equally broad. One oval for all three lies two and a half to three times as far
from the game's points as three of their own.

The strip before RISING: four weaker points of the game's have it (x 21 to 23, y 16 to 18), and it was chosen.

Drawn otherwise than measured, on purpose:
  the ends     every orbit is closed: its hidden side comes out from behind the ball as a thin band. The game's picture has these thin ends too, but some of them
               fade before they reach the outline (at the top left, bottom left and lower left)
  RISING       its upper right end is rounder and about one point lower than the game's, which stands up like a horn"""
from dataclasses import dataclass
from math import cos, hypot, pi, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
FULL, GLASS, EMPTY = 1.0, 0.178, 0.0

Circle = tuple[float, float, float]                     # x, y of the middle; radius
SPHERE: Circle = (15.85, 15.87, 12.64)                  # the middle of the outline's stroke
OUTLINE = 1.12                                          # how wide the outline is
SHADE: tuple[Circle, Circle] = ((-0.48, -0.48, 10.17), (1.23, 1.23, 9.9))    # a crescent: a circle, and the circle taken out of it, from the sphere's middle


PIECES = 24                                             # Bezier pieces for one edge of a band


@dataclass(frozen=True)
class Orbit:
    """A band that runs round the sphere in a closed oval. The oval's long axis points at its near end, where the band is widest."""
    heading: float                                      # where the near end lies: degrees clockwise from the right
    middle: tuple[float, float]                         # the oval's middle from the sphere's: along the long axis, and across it towards the side that passes in front
    long: float                                         # half the oval's long axis (to the band's middle line, as the two below)
    bulge: tuple[float, float]                          # how far the oval bulges from its long axis: in front of the sphere, and behind it
    near: float                                         # how wide the band is at the near end,
    far: float                                          # at the far end,
    front: float                                        # half way along the side in front of the sphere,
    back: float                                         # and half way along the side behind it (hidden there: it says how the turning ends run out)
    swell: float                                        # how much wider still it is between the near end and the front; between the front and the far end so much narrower

    def line(self, t: float):
        """The band's middle line at T: 0 the near end, a quarter of a turn on the side in front, half a turn the far end."""
        b = (self.bulge[0] + self.bulge[1]) / 2 + (self.bulge[0] - self.bulge[1]) / 2 * sin(t)
        return self.middle[0] + self.long * cos(t), self.middle[1] + b * sin(t)

    def wide(self, t: float) -> float:
        """How wide the band is at T: a wave through the four widths."""
        ends, sides = self.near + self.far, self.front + self.back
        return (ends + sides) / 4 + (self.near - self.far) / 2 * cos(t) + (self.front - self.back) / 2 * sin(t) + (ends - sides) / 4 * cos(2 * t) + self.swell * sin(2 * t)


STEEP = Orbit(-90.0, (-0.13, 0.92), 15.47, (8.0, 8.0), 1.05, 0.75, 1.75, 0.55, 0.0)
FALLING = Orbit(-147.5, (0.95, -1.05), 15.7, (3.8, 4.9), 1.8, 0.75, 1.75, 0.6, 0.45)
RISING = Orbit(-32.5, (0.75, 0.3), 15.65, (6.05, 4.1), 1.9, 0.8, 2.4, 0.6, 0.35)
GAP = 0.6                                               # how wide a strip of glass is left free where FALLING goes under RISING
CROSSING: Circle = (22.0, 17.6, 2.6)                    # where that is


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".") if abs(v) >= 0.0005 else "0"


def spot(p) -> str: return f"{n(p[0])} {n(p[1])}"


def grey(v: float) -> str: return "#" + f"{round(v * 255):02x}" * 3


def loop(edge) -> str:
    """The closed curve EDGE (a point for every T of a turn) as Bezier pieces that have its own headings, so it has no kink."""
    step, tiny = 2 * pi / PIECES, 1e-4
    way = lambda t: tuple((b - a) / (2 * tiny) * step / 3 for a, b in zip(edge(t - tiny), edge(t + tiny)))
    out = f"M{spot(edge(0))}"
    for i in range(PIECES):
        (ax, ay), (bx, by), (cx, cy), end = edge(i * step), way(i * step), way((i + 1) * step), edge((i + 1) * step)
        out += f"C{spot((ax + bx, ay + by))} {spot((end[0] - cx, end[1] - cy))} {spot(end)}"
    return out + "Z"


def ring(o: Orbit, wider: float = 0) -> str:
    """O's two edges in its own axes, about the sphere's middle; WIDER: grown by so much to both sides."""
    def edge(side: int, t: float):
        (x, y), (ax, ay), (bx, by) = o.line(t), o.line(t - 1e-4), o.line(t + 1e-4)
        far = side * (o.wide(t) / 2 + wider) / hypot(bx - ax, by - ay)
        return x + (by - ay) * far, y - (bx - ax) * far
    return loop(lambda t: edge(1, t)) + loop(lambda t: edge(-1, t))


def round_path(r: float) -> str: return f"M{n(-r)} 0A{n(r)} {n(r)} 0 1 0 {n(r)} 0A{n(r)} {n(r)} 0 1 0 {n(-r)} 0Z"


def crescent(whole: Circle, out: Circle, fill: str) -> str:
    """WHOLE less OUT, from horn to horn."""
    apart = hypot(out[0] - whole[0], out[1] - whole[1])
    along = (apart * apart + whole[2] ** 2 - out[2] ** 2) / (2 * apart)
    across = sqrt(whole[2] ** 2 - along * along)
    ux, uy = (out[0] - whole[0]) / apart, (out[1] - whole[1]) / apart
    a, b = ((whole[0] + ux * along - uy * s * across, whole[1] + uy * along + ux * s * across) for s in (1, -1))
    large = lambda far: int(far > 0)
    return (f'<path d="M{spot(a)}A{n(whole[2])} {n(whole[2])} 0 {large(along)} 1 {spot(b)}'
            f'A{n(out[2])} {n(out[2])} 0 {large(along - apart)} 0 {spot(a)}Z" fill="{fill}"/>')


def band(o: Orbit) -> str:
    """O without what the sphere hides of it: shown on the side in front, and outside the sphere all round."""
    return f'<g transform="rotate({n(o.heading)})"><path d="{ring(o)}" fill="{grey(FULL)}" fill-rule="evenodd" clip-path="url(#seen)"/></g>'


def draw(name: str) -> None:
    r = SPHERE[2]
    seen = (f'<clipPath id="seen"><path d="M-30 0H30V30H-30Z"/><path d="M-30 -30H30V30H-30Z{round_path(r)}" clip-rule="evenodd"/></clipPath>\n'
            f'<clipPath id="crossing"><circle cx="{n(CROSSING[0] - SPHERE[0])}" cy="{n(CROSSING[1] - SPHERE[1])}" r="{n(CROSSING[2])}"/></clipPath>')
    under = (f'<g clip-path="url(#crossing)"><path transform="rotate({n(RISING.heading)})" d="{ring(RISING, GAP)}" fill="{grey(GLASS)}" fill-rule="evenodd"/></g>\n')
    parts = (f'<circle r="{n(r)}" fill="{grey(GLASS)}"/>\n{crescent(*SHADE, grey(EMPTY))}\n{band(FALLING)}\n{under}{band(STEEP)}\n{band(RISING)}\n'
             f'<circle r="{n(r)}" fill="none" stroke="{grey(FULL)}" stroke-width="{n(OUTLINE)}"/>')
    # One mask says how strong the colour is at each place, each part painted over the one before it, so no strength is ever laid on another.
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n<g transform="translate({spot(SPHERE)})">\n{parts}\n</g>\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{seen}\n{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("shield-charger")
