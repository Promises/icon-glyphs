"""python3 bolt_grabber.py: the first Ratchet & Clank's symbol of the Bolt Grabber (picture 60105_2), redrawn sharp: ../bolt-grabber.svg and bolt-grabber-as-the-game.svg (beside this file).

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows a horseshoe magnet that lies
on its side, open to the right, and a BOLT, the game's money, that flies into it head first. One strength only, the full one; every weaker point lies on an edge.

  the magnet     a thick ring that is open at the right: outside a circle of radius 13.7, inside one of 5.66, about one middle. From the middle on to the right the inner edge bends
                 less than the circle: the arms run out nearly level. The ends are cut aslant, the outer corner 2 to 3 further out than the inner one
  the pole ends  from the ring's middle on they are open, with an outline of about 1.2 all round; the edge between the full and the open part is upright
  the bolt       a head 4 thick with a slot that narrows inwards; behind it, over a gap of 1.05, the stem, cut by two slanted gaps of 1.65: first piece, middle piece, and the left corner
                 of a third one at the tile's right edge. The same game's large bolt (30010) has the same three pieces, the last one the first turned half round

Drawn otherwise than measured, on purpose, in both:
  mirrored       the game's upper end reaches 1.1 further right at its outer corner than the lower one: here both have the mean of the two. The slot stands in the middle of the head
in bolt-grabber.svg only:
  whole          the tile cuts the magnet's back by 3.85 and the bolt's end: here both are finished. That is 39 wide, so everything stands smaller, 0.84 of the game's size
  the axis       magnet and bolt on one line, the picture's middle; the game's bolt lies 0.45 lower
  the gaps       none under 1.25: the head's gap, the thread's gaps and the outline do not shrink with the rest. For that the bolt is 1.2 further into the
                 opening (1.45 from the magnet's ends) and the stem's pieces are a little shorter"""
from math import hypot, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent

# magnet: the middle; the outer and inner radius; the radius of the inner edge's flatter bend along the arms; two points on the upper end's slanted edge; the outline's width.
# head:   the slot is half its width at the mouth, at its floor, and its depth.
# stem:   first is the first piece's length above and below, middle the middle piece's; gap and lengths are measured along the stem.
WHOLE = dict(
    magnet=dict(middle=(11.9, 16), outer=11.5, inner=4.75, arm=8, end=((17.7, 6.75), (16.05, 10.95)), line=1.25),
    head=dict(axis=16, left=17.45, right=20.8, half=4.5, slot=(1.1, 0.6, 1.65)),
    stem=dict(axis=16, half=2.4, left=22.05, first=(1.5, 2.75), middle=2.65, gap=1.35))

AS_THE_GAME = dict(
    magnet=dict(middle=(9.85, 15.95), outer=13.7, inner=5.66, arm=9.5, end=((16.9, 5), (14.95, 10)), line=1.2),
    head=dict(axis=16.45, left=17.5, right=21.5, half=5.3, slot=(1.25, 0.65, 1.9)),
    stem=dict(axis=16.5, half=2.8, left=22.55, first=(1.95, 3.4), middle=3.25, gap=1.65))


def shape(points) -> str: return '<path d="M' + "L".join(f"{x:.2f} {y:.2f}" for x, y in points) + 'Z" fill="#fff"/>'


def meet(middle, radius, a, b):
    """Where the line through a and b meets a circle: the upper one of the two places."""
    ax, ay = a[0] - middle[0], a[1] - middle[1]
    dx, dy = b[0] - a[0], b[1] - a[1]
    long = hypot(dx, dy)
    dx, dy = dx / long, dy / long
    along = ax * dx + ay * dy
    way = sqrt(radius ** 2 - ax ** 2 - ay ** 2 + along ** 2)
    return min(((a[0] + t * dx, a[1] + t * dy) for t in (-along - way, -along + way)), key=lambda p: p[1])


def magnet(middle, outer, inner, arm, end, line) -> list[str]:
    cx, cy = middle
    below = (cx, cy - inner + arm)                          # the middle of the flatter bend, straight under the ring's
    a, b = end
    long = hypot(b[0] - a[0], b[1] - a[1])
    inwards = (-line * (b[1] - a[1]) / long, line * (b[0] - a[0]) / long)
    a_in, b_in = [(p[0] + inwards[0], p[1] + inwards[1]) for p in end]
    at = lambda p, side=1: f"{p[0]:.2f} {cy + side * (p[1] - cy):.2f}"      # side -1: its mirror below the middle
    arc = lambda radius, large, sweep, to, side=1: f"A{radius:.2f} {radius:.2f} 0 {large} {sweep} {at(to, side)}"

    tip, corner, top = meet(middle, outer, a, b), meet(below, arm, a, b), (cx, cy - inner)
    parts = [f'<path d="M{at(tip)}{arc(outer, 1, 0, tip, -1)}L{at(corner, -1)}{arc(arm, 0, 1, top, -1)}{arc(inner, 0, 1, top)}{arc(arm, 0, 1, corner)}Z" fill="#fff"/>']
    # the open pole ends
    big, small = outer - line, arm + line
    p, q = meet(middle, big, a_in, b_in), meet(below, small, a_in, b_in)
    for side, one, other in ((1, 1, 0), (-1, 0, 1)):
        parts.append(f'<path d="M{at((cx, cy - big), side)}{arc(big, 0, one, p, side)}L{at(q, side)}{arc(small, 0, other, (cx, cy - inner - line), side)}Z" fill="#000"/>')
    return parts


def head(axis, left, right, half, slot) -> list[str]:
    mouth, floor, deep = slot
    lower = [(left + deep, axis + floor), (left, axis + mouth), (left, axis + half), (right, axis + half)]
    return [shape(lower + [(x, 2 * axis - y) for x, y in reversed(lower)])]


def stem(axis, half, left, first, middle, gap) -> list[str]:
    above, under = first
    top, bottom = axis - half, axis + half
    right = left + above + under + middle + 2 * gap         # the last piece is the first one turned half round
    a, b = left + above + gap, left + under + gap
    return [shape([(left, top), (left + above, top), (left + under, bottom), (left, bottom)]),
            shape([(a, top), (a + middle, top), (b + middle, bottom), (b, bottom)]),
            shape([(right - under, top), (right, top), (right, bottom), (right - above, bottom)])]


def draw(name: str, parts: dict) -> None:
    # White in the mask is full strength, black is open. What reaches beyond the picture is cut by its edge.
    shapes = [s for build in (magnet, head, stem) for s in build(**parts[build.__name__])]
    mask = '<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n' + "\n".join(shapes) + "\n</mask>"
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("bolt-grabber", WHOLE)
    draw("bolt-grabber-as-the-game", AS_THE_GAME)
