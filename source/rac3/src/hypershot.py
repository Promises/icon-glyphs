"""python3 hypershot.py: Up Your Arsenal's symbol of the Hypershot (a gadget), redrawn sharp: ../hypershot.svg.

Measured on the game's own 32 by 32 picture point by point (these are its units, 0 to 32; a point's middle is at x + 0.5). What it shows, by our reading:
the Hypershot's grapple, a ball with an eye on a short rod, swinging, with a sweep on either side. All but the ball's two holes and the glass in the eye is its own mirror
image across ONE slanting line, from the lower left to the upper right corner (x + y = 32): the ball, the rod and the eye lie on that line, and the sweeps are each
other's image across it (not each other's half turn). Its parts:

  the ball     a large disc, full strength, with two round holes right through it (nothing in them), a large one and a small one
  the foot     a block as wide as the bar, grown out of the ball where the rod leaves it
  the rod      a thin straight rod along the slanting line, from the foot to the eye
  the bar      a short thick bar across the rod, half way
  the eye      a thin ring on the rod's end
  the glass    a weaker disc in the eye, moved to the lower right and running under the ring there, so that a dark crescent stays open at the upper left
  the sweeps   two weaker horned shapes: a round outer edge, a round inner one, and where they would reach the ball an even dark gap about it

Two strengths of the one colour: 1 (ball, foot, rod, bar, ring) and 0.70 (glass, sweeps: 178 of 255 on every wholly covered point).

Drawn otherwise than measured, on purpose:
  the sweeps   the game's reach about 0.2 past the picture's edges and are cut flat there; here they are moved in and whole. Their ends at the ball, which the picture
               shows blunt, run out to a point as at the other end
  the eye      the game's is flattened by about 0.2 at its top and its right side; here it is a true circle
  the bar      block and bar are equally wide with equal bends at their corners, and the rod shows equally long on both sides of the bar (measured: within 0.2)"""
from math import atan2, degrees, hypot, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
WEAK = 0.70                                             # glass and sweeps, against 1

Circle = tuple[float, float, float]                     # x, y of the middle, radius

BALL: Circle = (11.0, 21.0, 7.6)
HOLES: tuple[Circle, ...] = ((11.55, 17.45, 2.5), (7.0, 18.37, 1.16))

# Along the slanting line, measured from the ball's middle towards the upper right.
FOOT_ENDS = 10.05                                       # how far the block reaches
BAR = (11.7, 13.9)                                      # where the bar begins and ends
EYE = 18.9                                              # the ring's middle
ACROSS = 6.0                                            # how wide block and bar are, across the line
CORNER = 0.75                                           # the radius of their corners
ROD_WIDE = 1.9

RING, RING_WIDE = 3.5, 0.9                              # the eye's outer radius, and how wide its line is
GLASS, GLASS_MOVED = 2.5, (0.62, 0.62)                  # the glass's radius, and how far its middle lies from the ring's

# The left sweep; the other is its image across the slanting line.
OUTER: Circle = (15.0, 15.05, 15.0)
INNER: Circle = (17.26, 8.74, 8.5)
GAP = 1.9                                               # how wide the dark gap about the ball is


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".") if abs(v) >= 0.0005 else "0"


def spot(p) -> str: return f"{n(p[0])} {n(p[1])}"


def disc(c: Circle, fill: str) -> str: return f'<circle cx="{n(c[0])}" cy="{n(c[1])}" r="{n(c[2])}" fill="{fill}"/>'


def crossings(a: Circle, b: Circle) -> tuple[tuple[float, float], tuple[float, float]]:
    """The two points where the circles A and B cross."""
    apart = hypot(b[0] - a[0], b[1] - a[1])
    along = (apart * apart + a[2] ** 2 - b[2] ** 2) / (2 * apart)
    across = sqrt(a[2] ** 2 - along * along)
    ux, uy = (b[0] - a[0]) / apart, (b[1] - a[1]) / apart
    return tuple((a[0] + ux * along - uy * side * across, a[1] + uy * along + ux * side * across) for side in (1, -1))


def arc(circle: Circle, start, end, clockwise: bool) -> str:
    """The arc of CIRCLE from START to END, as a piece of a path that stands at START."""
    about = lambda p: degrees(atan2(p[1] - circle[1], p[0] - circle[0]))
    span = (about(end) - about(start)) % 360
    if not clockwise: span = 360 - span
    return f"A{n(circle[2])} {n(circle[2])} 0 {int(span > 180)} {int(clockwise)} {spot(end)}"


def sweep(fill: str) -> str:
    """The left sweep: up its outer edge from the end at the ball to the horn at the top, back down its inner edge, and along the gap about the ball."""
    gap = (BALL[0], BALL[1], BALL[2] + GAP)
    low = min(crossings(OUTER, gap))                    # of each two crossings: the one further left, the higher one, the higher one
    horn = min(crossings(OUTER, INNER), key=lambda p: p[1])
    corner = min(crossings(INNER, gap), key=lambda p: p[1] + p[0])
    return f'<path d="M{spot(low)}{arc(OUTER, low, horn, True)}{arc(INNER, horn, corner, False)}{arc(gap, corner, low, False)}Z" fill="{fill}"/>'


def draw(name: str) -> None:
    white, weak = "#fff", "#" + f"{round(WEAK * 255):02x}" * 3
    # The rod and what sits on it are drawn lying down, from the ball's middle to the right, and turned up on to the slanting line.
    block = lambda start, end: f'<rect x="{n(start)}" y="{n(-ACROSS / 2)}" width="{n(end - start)}" height="{n(ACROSS)}" rx="{n(CORNER)}" fill="{white}"/>'
    rod = f'<rect x="0" y="{n(-ROD_WIDE / 2)}" width="{n(EYE - RING + RING_WIDE / 2)}" height="{n(ROD_WIDE)}" fill="{white}"/>'
    head = f'<g transform="translate({n(BALL[0])} {n(BALL[1])}) rotate(-45)">{block(0, FOOT_ENDS)}{rod}{block(*BAR)}</g>'
    eye = (BALL[0] + EYE * sqrt(0.5), BALL[1] - EYE * sqrt(0.5))
    glass = disc((eye[0] + GLASS_MOVED[0], eye[1] + GLASS_MOVED[1], GLASS), weak)
    ring = f'<circle cx="{n(eye[0])}" cy="{n(eye[1])}" r="{n(RING - RING_WIDE / 2)}" fill="none" stroke="{white}" stroke-width="{n(RING_WIDE)}"/>'
    # One mask says how strong the colour is at each place, each part painted over the one before it, so no strength is ever laid on another.
    parts = [sweep(weak), f'<g transform="matrix(0 -1 -1 0 {SIZE} {SIZE})">{sweep(weak)}</g>', disc(BALL, white), head, glass, ring, *(disc(h, "#000") for h in HOLES)]
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n' + "\n".join(parts) + "\n</mask>"
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("hypershot")
