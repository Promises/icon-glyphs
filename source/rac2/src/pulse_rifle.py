"""python3 pulse_rifle.py: Going Commando's symbol of the Pulse Rifle, redrawn sharp: ../pulse-rifle.svg (and pulse-rifle-as-the-game.svg, see below).

Measured on the game's own 32 by 32 picture, point by point; the units are that picture's, a point's middle at x + 0.5. What it shows: the view
through a sniper rifle's telescopic sight. Everything has ONE strength, full, and one middle. From the outside in:

  the posts    three short broad blocks on the OUTSIDE of the outer ring: left, right and below, none above (a sniper's sight has its three heavy posts so). The
               one below is broader than the two at the sides. The picture's edge cuts all three straight
  the outer    a thin closed ring
  the gap      nothing
  the inner    a broader closed ring; nothing inside it
  the bars     four, straight above, below, left and right: each ONE straight bar of one width with square ends, that crosses the inner ring. It stands further
               out of the ring into the gap than into the hole, and ends well short of the outer ring. The inner ring is whole beside them: no notch, no break

Drawn otherwise than measured, on purpose (pulse-rifle.svg):
  the rings    the game's are not quite round: the outer ring's outside measures 12.94 wide by 13.38 high (by half), its inside 11.29 by 11.62, the inner ring's
               outside 8.42 by 8.85, and only its hole is round (6.17 by 6.23). So the inner ring is 2.25 thick at its sides and 2.6 above and below. A sight's
               rings are round and even: here each edge is a circle of the mean of its two measures
  the posts    in the game's they end where its picture ends, at different lengths: 14.25 from the middle at the left, 13.7 at the right and below. Here
               all three reach as far as the longest (POST_REACH), each stands square on the middle line (the game's side ones lie 0.1 higher, the lower one
               0.2 to the right), and the side ones are one width (4.53 and 4.6 measured)
  the bars     three begin 4.23 from the middle and the left one 3.83, and they end 10.1 to 10.17 out; here the four are alike

pulse-rifle-as-the-game.svg keeps the rings oval, the posts cut where the game's picture cuts them and lying where they lie, and the left bar longer."""
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
MIDDLE = (16.3, 16.3)                                       # of both rings and of the four bars
FULL, NONE = "#fff", "#000"

BAR = 1.6                                                   # a bar's width
BAR_ENDS = (4.2, 10.15)                                     # how far from the middle a regular one begins and ends
POST_SIDE, POST_BELOW = 4.55, 7.6                           # how broad the posts are
POST_REACH = 14.25                                          # how far from the middle the regular ones end


@dataclass(frozen=True)
class Ring:
    """A ring's two edges, each by half its width and half its height."""
    out: tuple[float, float]
    hole: tuple[float, float]


@dataclass(frozen=True)
class Post:
    reach: float                                            # how far from the middle it ends
    broad: float
    off: float = 0.0                                        # how far its middle line lies beside the sign's (to the right, or down)


@dataclass(frozen=True)
class Sign:
    outer: Ring
    inner: Ring
    left: Post
    right: Post
    below: Post
    bars: tuple[tuple[float, float], ...]                   # above, right, below, left: how far from the middle each begins and ends


REGULAR = Sign(Ring((13.16, 13.16), (11.45, 11.45)), Ring((8.64, 8.64), (6.2, 6.2)),
               Post(POST_REACH, POST_SIDE), Post(POST_REACH, POST_SIDE), Post(POST_REACH, POST_BELOW), (BAR_ENDS,) * 4)
AS_THE_GAME = Sign(Ring((12.94, 13.38), (11.29, 11.62)), Ring((8.42, 8.85), (6.17, 6.23)),
                   Post(14.25, 4.53, -0.11), Post(13.7, 4.6, -0.1), Post(13.7, 7.59, 0.22), ((4.24, 10.17), (4.23, 10.1), (4.23, 10.11), (3.83, 10.16)))


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def oval(half: tuple[float, float], fill: str) -> str:
    if half[0] == half[1]: return f'<circle cx="{n(MIDDLE[0])}" cy="{n(MIDDLE[1])}" r="{n(half[0])}" fill="{fill}"/>'
    return f'<ellipse cx="{n(MIDDLE[0])}" cy="{n(MIDDLE[1])}" rx="{n(half[0])}" ry="{n(half[1])}" fill="{fill}"/>'


def block(right: float, down: float, near: float, far: float, broad: float, off: float = 0.0) -> str:
    """A straight block that points away from the middle in the direction (RIGHT, DOWN), from NEAR to FAR, BROAD across and OFF beside the middle line."""
    x = sorted((MIDDLE[0] + right * near + abs(down) * (off - broad / 2), MIDDLE[0] + right * far + abs(down) * (off + broad / 2)))
    y = sorted((MIDDLE[1] + down * near + abs(right) * (off - broad / 2), MIDDLE[1] + down * far + abs(right) * (off + broad / 2)))
    return f'<rect x="{n(x[0])}" y="{n(y[0])}" width="{n(x[1] - x[0])}" height="{n(y[1] - y[0])}" fill="{FULL}"/>'


def draw(name: str, sign: Sign) -> None:
    under = (min(sign.outer.out) + min(sign.outer.hole)) / 2                # a post begins under the outer ring
    posts = [block(-1, 0, under, sign.left.reach, sign.left.broad, sign.left.off), block(1, 0, under, sign.right.reach, sign.right.broad, sign.right.off),
             block(0, 1, under, sign.below.reach, sign.below.broad, sign.below.off)]
    bars = [block(right, down, near, far, BAR) for (right, down), (near, far) in zip(((0, -1), (1, 0), (0, 1), (-1, 0)), sign.bars)]
    # One mask says where there is colour, each layer over the one before.
    layers = "\n".join((*posts, oval(sign.outer.out, FULL), oval(sign.outer.hole, NONE), oval(sign.inner.out, FULL), oval(sign.inner.hole, NONE), *bars))
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n{layers}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("pulse-rifle", REGULAR)
    draw("pulse-rifle-as-the-game", AS_THE_GAME)
