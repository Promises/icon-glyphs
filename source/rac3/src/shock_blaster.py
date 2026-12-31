"""python3 shock_blaster.py: Up Your Arsenal's symbol of the Shock Blaster (the Shock Cannon), redrawn sharp: ../shock-blaster.svg.

Measured on the game's own 32 by 32 picture point by point (these are its units, 0 to 32; a point's middle is at x + 0.5). What it shows: the muzzle of a
three-barrelled gun from the front. Its parts, each a named number below:

  the plate    a triangle standing on its point, with round corners: two wide shoulders and a round foot
  the block    on the plate's top, a little wider below than above; the picture's upper edge cuts it
  the holes    three muzzles, open: two above, one below. They stand further apart across than down: the triangle of their middles is not an even one
  the rims     a weaker ring round each hole; the two upper ones run together across the gap between them, both run into the lower one, and a small
               triangle of the body is left between the three
  the grooves  outside each hole a crescent: a plain circle, set outwards from the hole, less the rim
  the bars     one across the middle of each groove, as strong as the rims

Three strengths of the one colour, as the game's: 1 (the plate and its block), 0.75 (rims and bars), 0.49 (the grooves).
The same left and right about X, which lies left of the picture's middle, as the game's does.

Drawn otherwise than measured, on purpose:
  the block    the game's stands 0.1 of a point left of the plate's middle line; here on it
  the rims     fitted alone they end at 5.47, which would leave a hair of the body, a tenth of a point wide, between the upper two; the points there are wholly the rims'
               (0.75), so here they meet, and the body ends round above and below where they do, not in needles
  the foot     the game's goes 0.1 of a point below the picture; here it ends at the edge
  the seams    just outside the two upper rims ten of the grooves' points are weaker still (0.36 to 0.46): leftovers of how the game's was drawn, left out"""
from math import acos, atan2, cos, hypot, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent

GROOVE_STRENGTH, RIM_STRENGTH = 0.49, 0.75              # against the body's 1

X = 15.73                                               # the middle line of the whole

# The plate: the outline runs round three circles. Each shoulder's: how far its middle lies from X, its radius; the foot's: its radius.
PLATE_TOP, PLATE_FOOT = 3.27, 32.0
SHOULDER_OUT, SHOULDER_R = 6.58, 8.75
FOOT_R = 8.95

BLOCK_TOP, BLOCK_BELOW = 1.8, 2.54                      # the block's half width at the picture's upper edge and where it stands on the plate

HOLE_R, RIM_R = 3.71, 5.53                              # a hole, and where the rim round it ends
WEB_R = 0.2                                             # the body's round ends between the two upper rims, above and below where these meet
UPPER_OUT, UPPER_Y, LOWER_Y = 5.51, 14.13, 21.94        # the holes' middles: the upper two so far from X and at this height, the lower one on X

GROOVE_R = 6.03                                         # the circle of a groove; its middle lies outwards from its hole's middle:
UPPER_GROOVE, LOWER_GROOVE = (1.47, 1.44), 1.44         # the upper ones' so far out and up, the lower one's so far down

BAR_WIDE = 1.65
BAR_LEAN = 38.3                                         # how steeply the upper bars rise outwards (degrees); each points at its hole's middle


def number(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def spot(x: float, y: float) -> str: return f"{number(x)} {number(y)}"


def disc(x: float, y: float, r: float, fill: str) -> str: return f'<circle cx="{number(x)}" cy="{number(y)}" r="{number(r)}" fill="{fill}"/>'


def plate(fill: str) -> str:
    """The plate and its block in one outline, clockwise from the block's upper left corner."""
    shoulder, foot = PLATE_TOP + SHOULDER_R, PLATE_FOOT - FOOT_R
    # The straight side touches the shoulder's circle and the foot's: the direction from both their middles to where it does.
    out = atan2(shoulder - foot, SHOULDER_OUT) + acos((FOOT_R - SHOULDER_R) / hypot(SHOULDER_OUT, shoulder - foot))
    side_x, side_y = SHOULDER_OUT + SHOULDER_R * cos(out), shoulder + SHOULDER_R * sin(out)
    foot_x, foot_y = FOOT_R * cos(out), foot + FOOT_R * sin(out)
    round_shoulder, round_foot = (f"A{number(r)} {number(r)} 0 0 1 " for r in (SHOULDER_R, FOOT_R))
    return (f'<path d="M{spot(X - BLOCK_TOP, 0)}L{spot(X + BLOCK_TOP, 0)}L{spot(X + BLOCK_BELOW, PLATE_TOP)}L{spot(X + SHOULDER_OUT, PLATE_TOP)}'
            f'{round_shoulder}{spot(X + side_x, side_y)}L{spot(X + foot_x, foot_y)}{round_foot}{spot(X - foot_x, foot_y)}L{spot(X - side_x, side_y)}'
            f'{round_shoulder}{spot(X - SHOULDER_OUT, PLATE_TOP)}L{spot(X - BLOCK_BELOW, PLATE_TOP)}Z" fill="{fill}"/>')


def bar(hole, groove, along, fill: str) -> str:
    """The bar from the middle of HOLE in the direction ALONG, as far as the circle of GROOVE, whose arc ends it."""
    ux, uy = along
    ends = []
    for side in (-BAR_WIDE / 2, BAR_WIDE / 2):
        x, y = hole[0] - uy * side, hole[1] + ux * side
        ox, oy = x - groove[0], y - groove[1]
        half = ox * ux + oy * uy
        far = -half + sqrt(half * half - (ox * ox + oy * oy - GROOVE_R ** 2))
        ends.append(((x, y), (x + ux * far, y + uy * far)))
    (a, b), (d, c) = ends
    return f'<path d="M{spot(*a)}L{spot(*b)}A{number(GROOVE_R)} {number(GROOVE_R)} 0 0 1 {spot(*c)}L{spot(*d)}Z" fill="{fill}"/>'


def web(fill: str) -> str:
    """What fills the narrow gap between the two upper rims about the place where they meet: above and below it ends in a circle that touches both rims."""
    away = sqrt((RIM_R + WEB_R) ** 2 - UPPER_OUT ** 2)                          # that circle's middle lies on X, so far above (and below) the rims' middles
    out, down = UPPER_OUT * WEB_R / (RIM_R + WEB_R), away * WEB_R / (RIM_R + WEB_R)    # from its middle to where it touches a rim
    left, right, top, foot = X - out, X + out, UPPER_Y - away + down, UPPER_Y + away - down
    bend = f"A{number(WEB_R)} {number(WEB_R)} 0 0 "
    return f'<path d="M{spot(left, top)}{bend}0 {spot(right, top)}L{spot(right, foot)}{bend}0 {spot(left, foot)}Z" fill="{fill}"/>'


def draw(name: str) -> None:
    grey = lambda v: "#" + f"{round(v * 255):02x}" * 3
    rise = radians(BAR_LEAN)
    muzzles = [((X + side * UPPER_OUT, UPPER_Y), (X + side * (UPPER_OUT + UPPER_GROOVE[0]), UPPER_Y - UPPER_GROOVE[1]), (side * cos(rise), -sin(rise))) for side in (-1, 1)]
    muzzles.append(((X, LOWER_Y), (X, LOWER_Y + LOWER_GROOVE), (0.0, 1.0)))
    # One mask says how strong the colour is at each place: the plate, the grooves in it, the bars over them, the rims over all these, the holes last.
    layers = [plate(grey(1)),
              "".join(disc(*groove, GROOVE_R, grey(GROOVE_STRENGTH)) for _, groove, _ in muzzles),
              "".join(bar(hole, groove, along, grey(RIM_STRENGTH)) for hole, groove, along in muzzles),
              "".join(disc(*hole, RIM_R, grey(RIM_STRENGTH)) for hole, _, _ in muzzles) + web(grey(RIM_STRENGTH)),
              "".join(disc(*hole, HOLE_R, grey(0)) for hole, _, _ in muzzles)]
    mask = '<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n' + "\n".join(layers) + "\n</mask>"
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("shock-blaster")
