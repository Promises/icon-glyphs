"""python3 ry3no.py: Up Your Arsenal's symbol of the RY3NO, redrawn sharp: ../ry3no.svg.

Measured on the game's own 32 by 32 picture point by point (these are its units, 0 to 32; a point's middle is at x + 0.5). What it shows (a
reading): the mushroom cloud of a great explosion, lit from the right. Its parts, each a named number below:

  the cap      a wide oval, 22.8 by 20, a little fuller at its lower right, where it curls under
  its shadow   an oval inside it, off its middle: what is left of the cap round it is a rim, 1.25 wide on the left and 3 on top
  the ball     a true circle at full strength in front of the shadow; to its right the cap is all lit
  the puffs    under the cap: on the right two lit ones; on the left three with a shadow side of their own inside a rim
  the stem     the shadow runs down into it and ends in a narrow slit, a lit rim on either side; its foot spreads into the dust
  the dust     flat on top, round clouds below, arched up under the stem; at full strength, its ends weaker
  the debris   eight splinters

Three strengths of the one colour, as the game's has here where a point is wholly covered: 1, 0.60 (every shadow), 0.50 (the dust's ends).

Why not a skull over bones: nothing stands where its eyes would be (the shadow is one crescent with a true circle for its inner edge), and the shadow runs without a
break from the cap down into the stem, which a cloud's does and a jaw's does not.

Drawn otherwise than measured, on purpose:
  the puffs    the game's left ones are a few points each (rims of 0.7 to 1 at x 5 to 14, y 15 to 22); that they are three round puffs is a reading of them
  the stem     in the game's row 23 rim and slit run together at 0.74 to 0.82; here the slit goes on through it
  the dust     the game's ends are streaky (0.38 to 0.68), with one stronger streak at x 8, y 30 (0.75); here they are even and end round
  the debris   the game's are single points at 0.4 to 0.87, blurred; here at full strength, and angular, so that they are not taken for small puffs. Left out:
               the faint points at x 25, y 23 (0.44) and x 8 to 10, y 23 (0.27 to 0.49)"""
from pathlib import Path

HERE = Path(__file__).resolve().parent

FULL, SHADE, HAZE = 1.0, 0.60, 0.50                     # the lit cloud and all rims; the cloud's shadow side; the dust's thin ends

# Every body is an oval: x, y of its middle, half its width, half its height (one number: a true circle).
SHADOW = (13.65, 10.5, 7.9, 7.5)                        # the shadow side of the cap: what it leaves of the cap on the left is the rim
LIT = (18.65, 10.1, 6.15)                               # the lit ball in front of the shadow

# The cap, one smooth outline: a wide oval, fuller at its lower right, where it curls under with SHOULDER (x, y, radius).
SHOULDER = (24.15, 11.6, 3.3)
CAP_LEFT, CAP_TOP, CAP_FOOT = (4.5, 10.0), (15.9, 0.05), (15.9, 20.1)
CAP_FULLER = 0.62                                       # how full the cap's upper right quarter is (a true oval: 0.5523)

# The puffs under the cap. A left one is its body with its shadow side laid in it, off its middle; the topmost is lit again on its right.
RIGHT_PUFF, RIGHT_SMALL = (22.8, 17.75, 3.2, 3.4), (20.35, 19.6, 1.85)
LEFT_PUFF, LEFT_LOW, LEFT_SMALL = (7.3, 17.3, 2.35), (9.2, 20.4, 2.8, 3.0), (13.1, 20.3, 2.15)
LEFT_LOW_SHADE, LEFT_SMALL_SHADE = (9.75, 19.5, 2.2), (12.6, 19.4, 1.7)
LEFT_PUFF_SHADE, LEFT_PUFF_LIT = (6.95, 17.4, 1.15), (8.2, 17.0, 1.05)

# The stem and the lit dust, one outline: down the left side, out to the dust's left end, back underneath to its right end, up the right side.
STEM = ("M12 19L13.2 21.8C14.2 22.9 14.9 23.8 14.85 24.7C14.7 26.2 12.4 27 9 27H8C6.9 27 6.2 27.3 6.2 27.9C6.2 28.7 7.1 29.2 8 29.2C8.5 29.2 8.9 29.1 9.2 28.9C9.6 29.7 10.3 30.1 11 30.1"
        "C11.8 30.1 12.5 29.75 13 29.1C14.4 28.65 15.8 28.5 17.2 28.5C18.6 28.5 20 28.65 21.4 29.1C21.9 29.75 22.6 30.1 23.5 30.1C24.4 30.1 25.1 29.7 25.5 28.9"
        "C25.8 29.1 26.1 29.2 26.6 29.2C27.4 29.2 28 28.7 28 27.9C28 27.3 27.3 27 26.2 27H25.2C21.8 27 19.7 26.2 19.6 24.7C19.55 23.6 19.8 22.6 20.6 21L20 17Z")
# The shadow under the cap: down between the puffs to the slit in the stem.
STEM_SHADE = "M9 17L14.2 21.2C15.6 22.4 16.6 23.8 16.95 25.8A0.3 0.3 0 0 0 17.55 25.8C17.6 23.5 17.8 21.5 18.8 19.4L20.9 15.9Z"

# The dust's weaker ends, left and right, behind the lit part.
HAZES = ("M12 27H4C2.5 27 1.6 27.5 1.6 28.4C1.6 29.5 2.8 30.1 4.2 30.1C5 30.1 5.6 29.9 6.1 29.6C6.7 30.4 7.6 30.8 8.6 30.8C9.7 30.8 10.6 30.3 11.2 29.4Z",
         "M22 27H28.8C30.2 27 31 27.5 31 28.3C31 29.4 30.1 30 29 30C28.4 30 28 29.8 27.7 29.6C27.3 30.4 26.7 30.8 25.8 30.8C24.8 30.8 23.9 30.3 23.4 29.4Z")

# The debris: four-cornered chips: x, y of the middle, half the length, half the width, how the length is turned (degrees, clockwise from the right).
CHIPS = [(6.6, 25.1, 1.0, 0.7, 60), (9.8, 25.2, 1.25, 0.7, 45), (4.5, 23.5, 0.6, 0.45, 30),
         (24.2, 25.2, 1.0, 0.65, -25), (26.7, 24.3, 1.0, 0.7, -10), (27.7, 26.05, 0.8, 0.6, -50), (29.4, 25.1, 1.0, 0.7, -60), (29.5, 21.5, 0.6, 0.45, -30)]


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def grey(strength: float) -> str: return "#" + f"{round(strength * 255):02x}" * 3


def oval(body, strength: float) -> str:
    x, y, rx, ry = body if len(body) == 4 else (*body, body[2])
    return f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(rx)}" ry="{n(ry)}" fill="{grey(strength)}"/>'


def shape(d: str, strength: float) -> str: return f'<path d="{d}" fill="{grey(strength)}"/>'


def cap() -> str:
    """The cap: three quarters of an oval, and at the upper right a fuller one that runs into the shoulder's circle where that is widest."""
    k = 0.5523                                          # how far a curve's handles stand out for a quarter of an oval
    (lx, ly), (tx, ty), (fx, fy), (sx, sy, r) = CAP_LEFT, CAP_TOP, CAP_FOOT, SHOULDER
    curve = lambda ax, ay, bx, by, cx, cy: f"C{n(ax)} {n(ay)} {n(bx)} {n(by)} {n(cx)} {n(cy)}"
    return (f"M{n(lx)} {n(ly)}" + curve(lx, ly - k * (ly - ty), tx - k * (tx - lx), ty, tx, ty)
            + curve(tx + CAP_FULLER * (sx + r - tx), ty, sx + r, sy - CAP_FULLER * (sy - ty), sx + r, sy)
            + f"A{n(r)} {n(r)} 0 0 1 {n(sx)} {n(sy + r)}L{n(fx)} {n(fy)}" + curve(fx - k * (fx - lx), fy, lx, ly + k * (fy - ly), lx, ly) + "Z")


def chip(x, y, long, wide, turned) -> str:
    """A splinter: four corners, none opposite another, so that it looks broken and not like a diamond."""
    corners = ((-long, -0.35 * wide), (0.25 * long, -wide), (long, 0.25 * wide), (-0.35 * long, wide))
    return (f'<path d="M' + "L".join(f"{n(px)} {n(py)}" for px, py in corners) + f'Z" transform="translate({n(x)} {n(y)}) rotate({n(turned)})" fill="{grey(FULL)}"/>')


def draw(name: str) -> None:
    many = lambda bodies, strength: [oval(b, strength) for b in bodies]
    parts = [shape(d, HAZE) for d in HAZES] + [shape(STEM, FULL)]
    parts += [shape(cap(), FULL), oval(SHADOW, SHADE), shape(STEM_SHADE, SHADE)]
    parts += many((LEFT_LOW, LEFT_SMALL), FULL) + many((LEFT_LOW_SHADE, LEFT_SMALL_SHADE), SHADE)
    parts += [oval(LEFT_PUFF, FULL), oval(LEFT_PUFF_SHADE, SHADE)] + many((LEFT_PUFF_LIT, LIT, RIGHT_PUFF, RIGHT_SMALL), FULL)
    parts += [chip(*c) for c in CHIPS]
    mask = '<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n' + "\n".join(parts) + "\n</mask>"
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("ry3no")
