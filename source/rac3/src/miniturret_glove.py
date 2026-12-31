"""python3 miniturret_glove.py: Up Your Arsenal's symbol of the Miniturret Glove, redrawn sharp: ../miniturret-glove.svg.

Measured on the game's own 32 by 32 picture point by point (its units, 0 to 32; a point's middle is at x + 0.5), and what is blurred there read with pictures
of the turret. It shows the small gun that the glove throws, from the side, on its stand, shooting to the upper right. Turned back by 24 degrees nearly every edge of it
lies level or upright, so the gun and its post are drawn level and turned as one. Its parts, from the back to the front:

  the plates   full strength: the counterweight, three plates of different height side by side. The hindmost is a wedge, its back leans
  the barrel   full: the gun's middle, straight from the plates to the drum
  the clamp    full, under the barrel, a slit between it and the drum
  the drum     full: large and square in this view; its back part is solid, its front part pierced by two rows of round holes that run all the way round it, the second
               set off by half a step against the first, and a solid band in front of them. Seen from the side the holes are the flatter the nearer they lie to the
               drum's edge, and the outermost two are cut by it
  the muzzle   weak: narrower than the drum, with a slightly curved front
  the dome     weak, on the gun right above the post; a thin gap keeps the two apart
  the shell    weak, the dome's mirror image under the gun, on the post
  the post     full, at right angles to the barrel, down into the base
  the base     full: a piece of a circle, cut level

Two strengths of the one colour: 1, and 0.424 (108 of 255 on every wholly covered weak point); the holes are empty.

Drawn otherwise than measured, on purpose:
  the holes    all round the drum they are a choice, after a picture of the turret, and not in the game's points: those have only a few blurred blots, weak and
               empty, in the drum's lower half (about u 14 to 21, v 17.5 to 24, see TILT), and its upper half is solid
  the gaps     over the barrel the game's is 1.4 wide, under it 1.7; here both are GAP, so that dome and shell sit on the gun
  the barrel   its upper edge has a small step before the drum in the game's; here it is straight
  the clamp    its back slants in the game's; here it is square, as on the turret
  the muzzle   its lowest corner is cut by the picture's edge in the game's; here it is whole, and just inside"""
from math import cos, pi, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
FULL, WEAK, NOTHING = 1.0, 0.424, 0.0                   # the strengths
OVER = 0.3                                              # how far a hole that the drum's edge cuts runs on over that edge, so that no hairline is left there

# The gun and the stand lie on one slanting axis. In their own units u runs along the gun to its front (up to the right in the picture), v across it, downwards; both
# are counted from the picture's upper left corner. TILT: how far u rises, in degrees. AXIS: the v of the middle of barrel and plates.
TILT, AXIS = 24.0, 17.8

BACK = (-6.1, -5.5)                                     # the u of the hindmost plate's upper and lower corner
PLATES = [(-2.9, 3.85), (-0.4, 4.5), (0.9, 3.65)]       # each plate's front (u), and half its height; from the back to the front
BARREL_HALF = 2.75                                      # half the barrel's height
CLAMP = dict(back=9.4, front=11.7, bottom=23.0)         # from its back to the slit, and how far down it goes
SLIT_TOP = 21.2
DRUM = dict(back=12.45, under=13.45, front=22.05, top=12.8, bottom=25.15)     # UNDER: its back below the barrel, where the slit is
MUZZLE = dict(corners=24.7, bulge=0.6, top=15.1, bottom=23.0)     # the u of its corners, and how far the front stands out between them

# The holes in the drum: rows round it, each set off by half a step against the one before; the first row has a hole at the middle of the drum's height. ROWS: the u of
# each row's middle. ROUND: how many holes a row has all the way round. HOLE: a hole's radius, on the drum's skin.
ROWS, ROUND, HOLE = (17.65, 19.7), 7, 1.3
CORNERS = 72                                            # how many points a hole's edge is reckoned at
NEAR = radians(5)                                       # a hole that comes nearer to the drum's edge than this is taken as cut by it

# The stand, and the dome, all about one u.
PIVOT, GAP = 4.9, 0.7                                   # GAP: between the barrel and the dome, and between the barrel and the shell
SHELL, DOME_MID, SHELL_MID = 3.3, 13.7, 22.05           # the radius of both, and the v of their circles' middles; from there to the gap their sides are straight
POST = dict(top=25.0, half=1.42)                        # it runs on under the base

# The base, level: a circle (x, y, radius) cut off at a height.
BASE, BASE_TOP = (16.28, 13.4, 16.65), 24.82


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def grey(v: float) -> str: return "#" + f"{round(v * 255):02x}" * 3


def fill(d: str, strength: float) -> str: return f'<path d="{d}" fill="{grey(strength)}"/>'


def corners(points) -> str: return "M" + "L".join(f"{n(x)} {n(y)}" for x, y in points) + "Z"


def body() -> str:
    """Plates, barrel, clamp and drum as one outline, clockwise from the back."""
    d, c = DRUM, CLAMP
    top, bottom = AXIS - BARREL_HALF, AXIS + BARREL_HALF
    upper, lower, back = [], [], BACK
    for front, half in PLATES:
        upper += [(back[0], AXIS - half), (front, AXIS - half)]
        lower += [(back[1], AXIS + half), (front, AXIS + half)]
        back = (front, front)
    end = PLATES[-1][0]
    return corners(upper + [(end, top), (d["back"], top), (d["back"], d["top"]), (d["front"], d["top"]), (d["front"], d["bottom"]), (d["under"], d["bottom"]),
                            (d["under"], SLIT_TOP), (c["front"], SLIT_TOP), (c["front"], c["bottom"]), (c["back"], c["bottom"]), (c["back"], bottom), (end, bottom)] + lower[::-1])


def muzzle() -> str:
    m, inside = MUZZLE, DRUM["front"] - 1                                       # it begins under the drum
    half = (m["bottom"] - m["top"]) / 2
    r = (half ** 2 + m["bulge"] ** 2) / (2 * m["bulge"])
    return f'M{n(inside)} {n(m["top"])}H{n(m["corners"])}A{n(r)} {n(r)} 0 0 1 {n(m["corners"])} {n(m["bottom"])}H{n(inside)}Z'


def shell(middle: float, flat: float) -> str:
    """Half a disc about PIVOT whose sides go on straight from its MIDDLE to its FLAT edge."""
    left, right = PIVOT - SHELL, PIVOT + SHELL
    return f'M{n(left)} {n(flat)}V{n(middle)}A{n(SHELL)} {n(SHELL)} 0 0 {int(flat > middle)} {n(right)} {n(middle)}V{n(flat)}Z'


def holes() -> str:
    """The drum's holes, each reckoned as a circle on the drum's skin and seen from the side: full and round at the middle of its height, flatter towards its upper and
    lower edge. One that reaches the edge is cut there: it is drawn as half an oval standing on the edge, as deep as the hole would reach in. (Its true outline would run
    into the edge at so flat an angle that needles of the drum were left at both ends.) Those
    behind the edge are not seen."""
    middle, radius, step, r, out = (DRUM["top"] + DRUM["bottom"]) / 2, (DRUM["bottom"] - DRUM["top"]) / 2, 360 / ROUND, HOLE, []
    for row, u in enumerate(ROWS):
        for i in range(ROUND):
            down = radians((step * (i + row / 2) + 180) % 360 - 180)                    # the hole's middle, as an angle below the drum's
            nearest, side = abs(down) - r / radius, 1 if down > 0 else -1                # where it begins on the drum's middle side; below or above
            if nearest >= pi / 2: continue
            if abs(down) + r / radius > pi / 2 - NEAR:
                line, deep = middle + side * radius, radius * (1 - sin(nearest))
                out.append(fill(f'M{n(u - r)} {n(line + side * OVER)}V{n(line)}A{n(r)} {n(deep)} 0 0 {int(side > 0)} {n(u + r)} {n(line)}V{n(line + side * OVER)}Z', NOTHING))
            else:
                turns = [2 * pi * k / CORNERS for k in range(CORNERS)]
                out.append(fill(corners([(u + r * cos(t), middle + radius * sin(down + r / radius * sin(t))) for t in turns]), NOTHING))
    return "\n".join(out)


def base() -> str:
    x, y, r = BASE
    half = sqrt(r * r - (BASE_TOP - y) ** 2)
    return f'M{n(x - half)} {n(BASE_TOP)}H{n(x + half)}A{n(r)} {n(r)} 0 0 1 {n(x - half)} {n(BASE_TOP)}Z'


def draw(name: str) -> None:
    # One mask says how strong the colour is at each place, each part painted over those behind it. So no strength is ever laid on another.
    left, right, foot = PIVOT - POST["half"], PIVOT + POST["half"], POST["top"] + 6
    gun = "\n".join([fill(muzzle(), WEAK), fill(shell(DOME_MID, AXIS - BARREL_HALF - GAP), WEAK), fill(shell(SHELL_MID, AXIS + BARREL_HALF + GAP), WEAK),
                     fill(corners([(left, POST["top"]), (right, POST["top"]), (right, foot), (left, foot)]), FULL), fill(body(), FULL), holes()])
    (HERE.parent / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs><mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" '
        f'width="{SIZE}" height="{SIZE}">\n<g transform="rotate({n(-TILT)})">{gun}</g>\n{fill(base(), FULL)}\n</mask></defs>\n'
        f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("miniturret-glove")
