"""python3 metal_detector.py: the first game's symbol of the Metal Detector (item 27), redrawn sharp: ../metal-detector.svg, and metal-detector-as-the-game.svg.

Measured on the game's own 32 by 32 picture point by point (these are its units, 0 to 32; a point's middle is at x + 0.5). What it shows: the detector's head hangs over the
ground, three flashes strike down from it, and below them stands a BOLT, the game's money. Its parts, all in the one full strength, each a set of named numbers below:

  the head     two plates that widen downwards. Their sides lie on one cone (0.47 across for 1 down; each by itself came out at 0.45 to 0.55), with a gap of 2.4 between them. The tile cuts the upper one
  the flashes  the outer two are mirrored: two strokes with a step between them, both ends cut blunt. Their short edges (ends and steps) all lean alike (0.2), and each stroke's
               long edges are parallel. The middle one is slimmer, runs out to a point above and below, and is the same turned half round
  the bolt     a broad head, flat above, with a slot that narrows downwards; under it, over a gap, the stem: the thread is a slanted gap through it, rising to the right.
               The tile cuts the stem just under that gap. The large bolt of the same game (30010) has the same parts: slotted head, gap, stem in slanted pieces

Drawn otherwise than measured, on purpose, in metal-detector.svg (metal-detector-as-the-game.svg has the game's places, and its cuts above and below):
  the axis     the game's parts stand on 16.05 (plates), 16.4 (bolt) and 16.75 (flashes): here all on 16, the picture's own middle
  whole        the upper plate is closed inside the picture, and the stem ends in a second piece, the first one turned half round. The room for it: the upper plate is 3.1 high,
               the lower one 5.2 for 5.65, the gap between them 2.1 for 2.4, and all below stands about 0.9 higher
  the gaps     none under 1.2, also where the game's are narrower (about 0.9 to 1 under the bolt's head and in the thread). For that the middle flash is a little shorter (6.5 for 7.3)
  the flashes  the lower stroke is 1.7 broad for 1.5, so that it holds at small sizes"""
from pathlib import Path

HERE = Path(__file__).resolve().parent

LEAN = 0.47                             # how far the plates' sides go outwards for 1 down
STEP = 0.2                              # how far the flashes' short edges go down for 1 inwards

WHOLE = dict(
    plates=dict(axis=16, half=15.1, rows=[(0.4, 3.5), (5.6, 10.8)]),            # half the width at the lowest edge; each plate from, to
    outer=dict(axis=16, start=(8.25, 12.25), upper=(4.1, 3.0), step=2.9, lower=(2.75, 3.15), broad=(1.9, 1.7), inner=0.6),
    middle=dict(axis=16, y=15.25, point=(0.85, 3.25), notch=(0.1, 0.7), tip=2.4),
    head=dict(axis=16, half=6.9, top=19.7, bottom=25.2, slot=(1.1, 0.6, 2.5)),  # the slot: half its width above, below, its depth
    stem=dict(axis=16, half=2.9, top=26.4, bottom=31.6, first=(2.575, 1.375), gap=1.25))         # the first piece's height at the left and at the right; the gap straight down

AS_THE_GAME = dict(
    plates=dict(axis=16.05, half=15.1, rows=[(-1, 3.8), (6.2, 11.85)]),
    outer=dict(axis=16.75, start=(8.25, 13.4), upper=(4.13, 3.07), step=2.88, lower=(2.85, 3.16), broad=(1.83, 1.47), inner=0.61),
    middle=dict(axis=16.8, y=16.1, point=(0.7, 3.65), notch=(0.05, 0.75), tip=2.3),
    head=dict(axis=16.4, half=6.9, top=20.6, bottom=26.3, slot=(1.1, 0.5, 2.4)),
    stem=dict(axis=16.4, half=2.95, top=27.25, bottom=33, first=(3.0, 1.8), gap=0.9))


def shape(points) -> str: return '<path d="M' + "L".join(f"{x:.2f} {y:.2f}" for x, y in points) + 'Z" fill="#fff"/>'


def go(point, direction, times=1.0): return point[0] + times * direction[0], point[1] + times * direction[1]


def plates(axis, half, rows) -> list[str]:
    side = lambda y: half - (rows[-1][1] - y) * LEAN
    return [shape([(axis - side(a), a), (axis + side(a), a), (axis + side(b), b), (axis - side(b), b)]) for a, b in rows]


def outer(axis, start, upper, step, lower, broad, inner) -> list[str]:
    """The right flash from its upper outer corner (measured from the axis), round by the outer side, back by the inner one; and its mirror."""
    inwards = (-1, STEP)
    tip = go(start, upper)
    waist = go(tip, inwards, step)
    foot = go(waist, lower)
    foot_in, start_in = go(foot, inwards, broad[1]), go(start, inwards, broad[0])
    corner = go(start_in, upper, inner)
    # the inner tip: where the short edge from that corner meets the lower stroke's inner edge
    dx, dy = foot_in[0] - corner[0], foot_in[1] - corner[1]
    tip_in = go(corner, inwards, (dy * lower[0] - dx * lower[1]) / (lower[1] + STEP * lower[0]))
    right = [start, tip, waist, foot, foot_in, tip_in, corner, start_in]
    return [shape([(axis + side * x, y) for x, y in right]) for side in (-1, 1)]


def middle(axis, y, point, notch, tip) -> list[str]:
    half = [(point[0], -point[1]), (notch[0], -notch[1]), (tip, -notch[1] + (tip - notch[0]) * STEP)]
    return [shape([(axis + s * dx, y + s * dy) for s in (1, -1) for dx, dy in half])]


def head(axis, half, top, bottom, slot) -> list[str]:
    above, below, deep = slot
    right = [(below, top + deep), (above, top), (half, top), (half, bottom)]
    return [shape([(axis + x, y) for x, y in right] + [(axis - x, y) for x, y in reversed(right)])]


def stem(axis, half, top, bottom, first, gap) -> list[str]:
    left, right = axis - half, axis + half
    a, b = top + first[0], top + first[1]
    return [shape([(left, top), (right, top), (right, b), (left, a)]), shape([(left, a + gap), (right, b + gap), (right, bottom), (left, bottom)])]


def draw(name: str, parts: dict) -> None:
    # White in the mask is full strength.
    shapes = [s for build in (plates, outer, middle, head, stem) for s in build(**parts[build.__name__])]
    mask = '<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n' + "\n".join(shapes) + "\n</mask>"
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("metal-detector", WHOLE)
    draw("metal-detector-as-the-game", AS_THE_GAME)
