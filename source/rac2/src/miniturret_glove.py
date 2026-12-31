"""python3 miniturret_glove.py: Going Commando's symbol of the Miniturret Glove, redrawn sharp: ../miniturret-glove.svg (beside this file).

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows the small turret
that the glove throws, straight from the side, on its post, shooting to the right. One strength only, the full one: every weaker point of the game's is a half-covered
one, or a thin dark line that takes a part of it.

  the drum     a large upright rectangle at the right; pierced by eight equal round holes in three staggered rows (three, two, three), none cut by an edge; the solid
               band under them is nearly twice the one above
  the neck     a short bar from the head to the drum, across the dark gap between them; its top is the top of the gun's middle
  the head     a ball on the post: ONE circle, which would just touch the drum and the post's top, cut off straight where the gap to the drum is and where the thin dark
               line over the post is. Two level slits of one width part it into the dome's cap, the gun's middle and the lower shell. Neither crosses the upright band
               in the ball's middle, which reaches further to the right of the post than to its left
  the plate    the gun's middle (what lies between the two slits) ends square at the left, a little outside the ball: the counterweight's first plate
  the stub     a smaller block on that plate: the counterweight's end
  the post     under the ball after a thin dark line, in two pieces with a thin dark line (the joint) between them; each piece is of one width, the lower one a little
               thinner. No taper

Read, not measured:
  the slits    are dark lines. The lower one is that by its points (0.88 and 0.58 of the full strength in two rows), as the joint and the line over the post are, with
               the same two values. The upper one has 0.455 in both of its rows: a dark line that lies evenly on two rows; a plate of a second, weaker strength two rows
               high would give the same points

Drawn otherwise than measured, on purpose:
  the front    of the drum is straight, at 29.86. In the game's it is bowed: 29.68 at its two corners, 29.98 in its middle; 29.86 is the mean over its twelve rows
  the slits    are equally wide, 0.75 both, each about its own measured middle. Measured: the upper one 1.12 wide (5.42 to 6.54), the lower one 0.57 (10.88 to 11.45).
               The gun's middle and the plate, which lie between them, by that begin 0.19 and end 0.09 further up than measured (6.355 to 10.79 for 6.54 to
               10.88), and the cap's right end, which lay on the circle, now meets the cut to the drum's gap and is blunt there by 0.19
  the neck     has no step where it meets the gun's middle: its top is that one's top (6.355). Measured, the neck's top lies at 6.83, 0.29 under the measured top of the
               gun's middle

Drawn otherwise than measured, on purpose:
  the holes    in the game's they are blots of three by three points, which equal circles fit as well as squares do (a little better); as blots they differ: the lower row's
               are smaller (as circles 1.15 against 1.28), the last of the upper row lies 0.05 further left and the last of the lower row 0.3 further right. Here all
               eight are one circle on one regular grid
  the ball     and the post have one middle here (10.5, the post's); the ball's own fits best at 10.4. The game's ball is a little flatter at its right than a circle
  leftovers    removed: a trace (0.08) left of the drum's upper corner, and one in the row under the drum, which is its lower edge, blurred"""
from math import sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent

# The drum: its left, upper, right and lower edge; the right one is its front.
DRUM = dict(left=17.03, top=2.06, right=29.86, foot=14.02)
# Its holes: three rows, HOLE_ROW apart; the outer rows have three holes, HOLE_STEP apart, the row between has two, set off by half a step.
HOLE = 1.25                                 # a hole's radius
HOLE_X, HOLE_STEP = 19.30, 4.0              # the middle of an outer row's first hole, and from one hole to the next
HOLE_Y, HOLE_ROW = 4.52, 3.10               # the middle of the upper row, and from one row to the next
HOLES = (3, 2, 3)                           # how many holes each row has, from the top

NECK_FOOT = 9.56                            # the neck's lower edge; its upper one is that of the gun's middle. It runs from the head into the drum

# The head: a circle, cut off at the right (the gap to the drum) and at the foot (the thin line over the post).
BALL_X, BALL_Y, BALL = 10.5, 8.84, 6.58     # the ball's middle, and its radius
BALL_RIGHT, BALL_FOOT = 16.12, 14.88
SLIT = 0.75                                 # how wide each of the two slits is
UPPER_SLIT, LOWER_SLIT = 5.98, 11.165       # the y of the middle of each
BAND = (7.95, 13.45)                        # the left and right edge of the upright band that the slits do not cross

PLATE = 3.70                                # the plate's left edge; it is as high as the gun's middle, from slit to slit
STUB = (2.0, 7.10, 9.50)                    # its left, upper and lower edge

# The post: two pieces, (half the width, from, to); what lies between them is the joint.
POST_X = 10.5                               # the x of its middle
POST = [(2.01, 15.42, 20.88), (1.81, 21.42, 29.94)]


def box(left, top, right, foot) -> str:
    return f'<rect x="{left:.2f}" y="{top:.2f}" width="{right - left:.2f}" height="{foot - top:.2f}" fill="#fff"/>'


def head() -> str:
    """The ball with its two slits, the plate and the stub at its left and the neck at its right: ONE outline, so that no edge of it is laid on another."""
    wide = lambda y: sqrt(BALL ** 2 - (y - BALL_Y) ** 2)        # half the ball's width at a height
    cut = sqrt(BALL ** 2 - (BALL_RIGHT - BALL_X) ** 2)          # how far under its middle the right cut leaves the circle
    cap, gun, gun_foot, shell = UPPER_SLIT - SLIT / 2, UPPER_SLIT + SLIT / 2, LOWER_SLIT - SLIT / 2, LOWER_SLIT + SLIT / 2      # the slits' edges, downwards
    band_left, band_right = BAND
    stub_left, stub_top, stub_foot = STUB
    # The gun's middle and the shell end at the cut; the neck ends within the gun's middle. The cap's right end lies on the circle, or at the cut if the circle reaches it there.
    assert BALL_RIGHT <= BALL_X + min(wide(gun), wide(shell)) and gun < NECK_FOOT <= gun_foot and shell < BALL_Y + cut < BALL_FOOT
    arc = f"A{BALL} {BALL} 0 0 1 "
    cap_end = f"{BALL_X + wide(cap):.3f} {cap:.3f}" if BALL_X + wide(cap) <= BALL_RIGHT else f"{BALL_RIGHT} {BALL_Y - cut:.3f}V{cap:.3f}"
    steps = [f"M{BALL_X - wide(cap):.3f} {cap:.3f}", f"{arc}{cap_end}",                                                 # over the dome
             f"H{band_right}V{gun:.3f}H{DRUM['left'] + 1}V{NECK_FOOT}H{BALL_RIGHT}V{gun_foot:.3f}",                     # the upper slit, the neck
             f"H{band_right}V{shell:.3f}H{BALL_RIGHT}V{BALL_Y + cut:.3f}",                                              # the lower slit
             f"{arc}{BALL_X + wide(BALL_FOOT):.3f} {BALL_FOOT}H{BALL_X - wide(BALL_FOOT):.3f}",                         # round the shell to the foot
             f"{arc}{BALL_X - wide(shell):.3f} {shell:.3f}H{band_left}V{gun_foot:.3f}",                                 # ... and up to the lower slit
             f"H{PLATE}V{stub_foot}H{stub_left}V{stub_top}H{PLATE}V{gun:.3f}H{band_left}V{cap:.3f}Z"]                   # the plate, the stub, the upper slit
    return f'<path d="{"".join(steps)}" fill="#fff"/>'


def holes() -> str:
    out = []
    for row, count in enumerate(HOLES):
        first = HOLE_X + (max(HOLES) - count) * HOLE_STEP / 2
        out += [f'<circle cx="{first + k * HOLE_STEP:.2f}" cy="{HOLE_Y + row * HOLE_ROW:.2f}" r="{HOLE}" fill="#000"/>' for k in range(count)]
    return "\n".join(out)


def draw(name: str) -> None:
    # White in the mask is full strength, black nothing. The head, each piece of the post and the drum are outlines of their own; only the neck's end lies in the drum.
    parts = "\n".join([head(), *(box(POST_X - half, top, POST_X + half, foot) for half, top, foot in POST), box(**DRUM), holes()])
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("miniturret-glove")
