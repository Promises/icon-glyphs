"""python3 bouncer.py: Up Your Arsenal's symbol of the Bouncer, redrawn sharp: ../bouncer.svg.

Measured on the game's own 32 by 32 picture, point by point; the units are that picture's, a point's middle at x + 0.5. What it shows: the big
bomb and the eight small ones that it bursts into. Everything has ONE middle, MID:

  the big bomb     a round body with eight shallow hollows in its edge, one for each small bomb: each hollow follows its small bomb at an even gap all the way
  the small bombs  eight of one size and shape, lying across the line from the middle, an eighth of a turn apart: ovals pushed towards a rounded rectangle, with
                   flatter sides and full shoulders, but curved all round. The four straight above, right, below and left are at full strength, the four between
                   them weak
  the middle       a dark ring with nothing in it, round a disc at full strength (the disc has no hole)
  the windows      two weak openings in the body, the one at the lower right the other's image after half a turn: outside an arc about MID, a straight, level base,
                   inside a round bite, so that they run out to a tip along the body's edge

Three strengths of the one colour: 1; 0.424 for the four weak bombs (108 of 255 on every wholly covered point); 0.18 for the windows (44 to 46 of 255).
How blunt the small bombs are was chosen from samples (2026-12-30); the four weak ones, which the picture's edge does not touch, show in the game's picture that
they are blunter than an ellipse.
Drawn otherwise than measured, on purpose:
  - the small bombs' middles lie 13.93 out in the game's, and the picture's edge shaves the four straight ones; here all eight are at 13.7, and just touch the edge, whole
  - the middle's ring and disc lie 0.27 to the right of the body's middle in the game's; here they are in it, as everything else is
  - the corners of the windows are a little rounded (WINDOW_BEND); at 32 points that cannot be seen either way

Everything below is a named number."""
from math import cos, hypot, pi, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
FULL, WEAK_BOMB, WINDOW, NOTHING = 1.0, 0.424, 0.18, 0.0    # the strengths
MID = (16.0, 16.0)

EIGHTHS = 8                                             # the small bombs: number 0 straight above, then clockwise; the even ones full, the odd ones weak
BOMBS = 13.7                                            # how far out their middles lie
BOMB_LONG, BOMB_DEEP = 3.12, 2.27                       # half a small bomb's length (across the line from the middle) and half its depth (along it)
BOMB_BLUNT = 0.79                                       # how blunt it is: 0.552 is an ellipse, 1 a rectangle with sharp corners

BODY = 11.63                                            # the big bomb's radius
GAP = 1.2                                               # between a small bomb and its hollow

DISC, RING = 2.96, 4.17                                 # the middle: the disc's radius, and the dark ring's outer one

WINDOW_OUT = 9.03                                       # a window's outer arc, about MID
WINDOW_BASE = 5.19                                      # its base: this far above MID
WINDOW_BITE = (1.54, 4.9, 3.8)                          # the round bite on its inner side: its middle (right of MID, above MID) and its radius
WINDOW_BEND = 0.2                                       # the radius of its corners


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def grey(v: float) -> str: return "#" + f"{round(v * 255):02x}" * 3


def spot(p) -> str: return f"{n(p[0])} {n(p[1])}"


def arc(r: float, to, clockwise: bool = True) -> str: return f"A{n(r)} {n(r)} 0 0 {int(clockwise)} {spot(to)}"


def turned(p, eighths: int):
    """A place reckoned from MID with y upwards, as if its bomb stood straight above; turned clockwise to where it belongs, in the picture's units."""
    a = 2 * pi * eighths / EIGHTHS
    return MID[0] + p[0] * cos(a) + p[1] * sin(a), MID[1] + p[0] * sin(a) - p[1] * cos(a)


def disc(r: float, strength: float) -> str: return f'<circle cx="{n(MID[0])}" cy="{n(MID[1])}" r="{n(r)}" fill="{grey(strength)}"/>'


def crossing(a, ra: float, b, rb: float):
    """Where the circles about A and B cross: the crossing to the left as one looks from A to B. In a frame with y upwards."""
    d = hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d
    along = (d * d + ra * ra - rb * rb) / (2 * d)
    aside = sqrt(ra * ra - along * along)
    return a[0] + ux * along - uy * aside, a[1] + uy * along + ux * aside


def small_bomb(which: int, strength: float, wider: float = 0) -> str:
    """One small bomb; WIDER: with so much more all round it, evenly."""
    a, b, ka, kb = BOMB_LONG, BOMB_DEEP, BOMB_LONG * BOMB_BLUNT, BOMB_DEEP * BOMB_BLUNT
    quarters = [((-a, kb), (-ka, b), (0, b)), ((ka, b), (a, kb), (a, 0)), ((a, -kb), (ka, -b), (0, -b)), ((-ka, -b), (-a, -kb), (-a, 0))]
    place = lambda p: spot(turned((p[0], BOMBS + p[1]), which))
    d = f"M{place((-a, 0))}" + "".join("C" + " ".join(map(place, quarter)) for quarter in quarters) + "Z"
    line = f' stroke="{grey(strength)}" stroke-width="{n(2 * wider)}" stroke-linejoin="round"' if wider else ""
    return f'<path d="{d}" fill="{grey(strength)}"{line}/>'


def window(half_turned: bool) -> str:
    """Its outline is drawn WINDOW_BEND inside the true one and carries a line twice as wide, whose round joins make the corners round."""
    out, base = WINDOW_OUT - WINDOW_BEND, WINDOW_BASE + WINDOW_BEND
    x, y, r = WINDOW_BITE[0], WINDOW_BITE[1], WINDOW_BITE[2] + WINDOW_BEND
    left = (-sqrt(out * out - base * base), base)
    right = (x - sqrt(r * r - (base - y) ** 2), base)
    tip = crossing((0, 0), out, (x, y), r)
    a, b, c = (turned(p, EIGHTHS // 2 if half_turned else 0) for p in (left, tip, right))
    return (f'<path d="M{spot(a)}{arc(out, b)}{arc(r, c, False)}Z" fill="{grey(WINDOW)}" stroke="{grey(WINDOW)}" stroke-width="{n(2 * WINDOW_BEND)}" '
            f'stroke-linejoin="round"/>')


def draw(name: str) -> None:
    # One mask says how strong the colour is at each place, each part over the ones before. So no strength is ever laid on another.
    eight = range(EIGHTHS)
    parts = [disc(BODY, FULL), window(False), window(True), disc(RING, NOTHING), disc(DISC, FULL),
             *(small_bomb(which, NOTHING, GAP) for which in eight),              # the hollows
             *(small_bomb(which, WEAK_BOMB if which % 2 else FULL) for which in eight)]
    layers = "\n".join(parts)
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n{layers}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("bouncer")
