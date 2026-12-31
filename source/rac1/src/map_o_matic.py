"""python3 map_o_matic.py: the first game's symbol of the Map-O-Matic (60105_1), redrawn sharp: ../map-o-matic.svg, and map-o-matic-as-the-game.svg.

Measured on the game's own 32 by 32 picture point by point (these are its units, 0 to 32; a point's middle is at x + 0.5). What it shows: a treasure map's trail. A fat X marks
the place, and seven thick strokes lead to it along one winding line. All in the one full strength:

  the X        two bars that cross at right angles, their ends square. Measured each by itself: middles (20.55, 7.83) and (20.85, 8.23), 49.6 and -43.5 degrees, 13.2 and 13.7 long,
               3.9 and 3.5 broad
  the trail    from the X: over the top to the left, down the left side, and to the right in a wave (a trough, then a hump), out at the lower right. Six strokes are whole in the game's
               picture, 4.0 to 5.0 long and 1.85 to 2.2 broad, their middles 8 to 9 apart along the line; of the seventh only the beginning is there (2.3 long)

Drawn otherwise than measured, on purpose:
  regular      the X's bars are equal and stand at 45 degrees. All strokes have one length, one breadth and one distance, and lie on ONE line, bent as it is (the points are too few
               to say whether the game's are bent or straight). That line is given by how much it bends at each stroke's middle and halfway to the next, evenly changing between, so
               that it has no kink anywhere. The price: the stroke at the far left leans about 12 degrees, the game's stands upright
  whole        in map-o-matic.svg the seventh stroke is whole and ends inside the picture. The room for it: the strokes are 8.39 apart for 8.54, and the last bend is a little tighter.
               map-o-matic-as-the-game.svg has the game's distance, and only the beginning of the seventh"""
from math import cos, radians, sin, tan
from pathlib import Path

HERE = Path(__file__).resolve().parent

CROSS = dict(middle=(20.9, 7.95), long=12.9, broad=3.8)
STROKE = dict(long=4.6, broad=2.05)
STROKES = 7
# start: the middle of the stroke next to the X, and the line's direction there (degrees, 90 is down); apart: from one stroke's middle to the next, along the line;
# bends: how far the line turns for each unit of its length (degrees; below 0 to the left as one walks away from the X), at the strokes' middles and halfway between them;
# last: how much of the seventh stroke is there
WHOLE = dict(start=(12.18, 7.78), direction=177.3, apart=8.39, bends=(-3.4, -4.8, -6.0, -7.2, -8.9, -8.3, -5.2, -2.2, 0.4, 3.2, 5.8, 7.2, 7.2), last=4.6)
AS_THE_GAME = dict(start=(12.21, 7.73), direction=179.0, apart=8.54, bends=(-3.7, -4.9, -5.9, -7.1, -8.8, -8.4, -5.2, -1.9, 0.8, 3.3, 4.9, 5.1, 4.4), last=2.3)
FINE = 0.01                             # the step in which the line is walked


def cross(middle, long, broad) -> str:
    """One outline round both bars: the four ends, and the four corners between them."""
    x, y = middle
    out, side, inner = long / 2 / 2 ** 0.5, broad / 2 / 2 ** 0.5, broad / 2 ** 0.5
    arm = [(0, -inner), (out - side, -out - side), (out + side, -out + side)]          # the corner above, and the upper right arm's end
    points = []
    for _ in range(4):
        points += arm
        arm = [(-b, a) for a, b in arm]                         # a quarter turn on
    return '<path d="M' + "L".join(f"{x + a:.2f} {y + b:.2f}" for a, b in points) + 'Z" fill="#fff"/>'


def line(start, direction, apart, bends):
    """The trail's line as a function of the way along it (0 at the first stroke's middle): place and direction."""
    def bend(way):
        n = min(max(2 * way / apart, 0), len(bends) - 1)
        i = min(int(n), len(bends) - 2)
        return radians(bends[i] + (bends[i + 1] - bends[i]) * (n - i))

    def walk(way):
        x, y, a, at = *start, radians(direction), 0.0
        steps = max(1, round(abs(way) / FINE))
        step = way / steps
        for _ in range(steps):
            turn = bend(at + step / 2) * step
            x, y = x + step * cos(a + turn / 2), y + step * sin(a + turn / 2)
            a, at = a + turn, at + step
        return x, y, a
    return walk


def stroke(walk, begin, long) -> str:
    """The piece of the line from one place on, as one curve that has the line's own direction at both ends."""
    (x0, y0, a0), (x1, y1, a1) = walk(begin), walk(begin + long)
    turn = a1 - a0
    handle = 4 / 3 * tan(turn / 4) * long / turn if abs(turn) > 1e-6 else long / 3
    return f"M{x0:.2f} {y0:.2f}C{x0 + handle * cos(a0):.2f} {y0 + handle * sin(a0):.2f} {x1 - handle * cos(a1):.2f} {y1 - handle * sin(a1):.2f} {x1:.2f} {y1:.2f}"


def draw(name: str, last: float, **trail) -> None:
    walk = line(**trail)
    d = "".join(stroke(walk, i * trail["apart"] - STROKE["long"] / 2, STROKE["long"] if i < STROKES - 1 else last) for i in range(STROKES))
    # White in the mask is full strength.
    shapes = [cross(**CROSS), f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{STROKE["broad"]}"/>']
    mask = '<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n' + "\n".join(shapes) + "\n</mask>"
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("map-o-matic", **WHOLE)
    draw("map-o-matic-as-the-game", **AS_THE_GAME)
