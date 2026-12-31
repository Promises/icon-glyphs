"""python3 morph_o_ray.py: the first Ratchet & Clank's symbol of the Morph-o-Ray (item 21), redrawn sharp: ../morph-o-ray.svg (beside this file).

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows a HEN from the side,
looking left, on one leg. One strength only, the full one; every weaker point lies on an edge.

  the head     one piece with the beak: the beak's upper edge lies flatter than the forehead and bends into it at x 3.3; no mouth, no wattle
  the comb     two lobes at the BACK of the head, with a notch between them two points high: the crown runs over into the upper one
  the eye      an empty circle, close behind the beak
  the body     an upright breast, a deep round belly, a level back, a tail that rises to one sharp point
  the opening  one egg-shaped hole in the body, fuller above than below at the right. An upright bar cuts off the breast (at the left); two level bars cut the rest into
               three stripes, the wing's feathers
  the foot     one short leg, wider at both ends, on a flat block that reaches further forward than back. It ends just above the tile's lower edge: it is whole

Drawn otherwise than measured, on purpose:
  the bars     straight, level and of one width; the game's swell and thin along their length (the lower one is nearly gone at its right end)
  the beak     its point ends inside the picture; the game's runs about 0.3 out of the tile
  the notch    a round scoop that ends in a sharp crease; in the game's few points only its height and depth can be read
  the foot     its two ends lean alike"""
from math import cos, pi, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent

# A line is a run of knots, clockwise; between two of them it is one curve. A knot: x, y, the line's heading as it arrives (degrees, clockwise from the right), how far it
# keeps to that before the knot, the heading as it leaves, how far it keeps to that. The two headings differ at a corner. A pull of 0 on both sides of a stretch: straight.
HEN = {
    "beak": (0.05, 8.45, 198, 0.6, 326, 1.2),
    "bill": (3.3, 6.52, 318, 0.9, 318, 0.9),
    "brow": (5.9, 3.55, 316, 1.4, 316, 2.6),
    "crown": (12.3, 0.17, 0, 2.7, 0, 2.05),
    "lobe one": (16.0, 1.95, 90, 0.9, 90, 0),
    "its corner": (16.0, 3.05, 90, 0, 180, 0.9),
    "notch": (14.45, 4.3, 90, 0.75, 20, 0.7),
    "lobe two": (16.0, 6.3, 90, 0.9, 90, 1.2),
    "nape": (13.0, 9.5, 90, 0.7, 90, 0.6),
    "back": (18.1, 12.88, 0, 1.8, 0, 5.2),
    "tail": (30.45, 8.05, 314, 4.5, 74, 7.0),
    "belly behind": (21.3, 26.7, 174, 6.1, 174, 0.9),
    "leg behind": (19.75, 28.2, 90, 0.7, 90, 0.7),
    "heel": (20.6, 29.75, 0, 0.4, 0, 0),
    "heel's corner": (21.8, 29.75, 0, 0, 90, 0),
    "sole behind": (22.25, 31.8, 90, 0, 180, 0),
    "sole before": (11.3, 31.8, 180, 0, 270, 0),
    "toe's corner": (11.75, 29.75, 270, 0, 0, 0),
    "instep": (15.6, 29.75, 0, 0, 0, 0.4),
    "leg before": (16.45, 28.2, 270, 0.7, 270, 0.7),
    "belly before": (14.9, 26.9, 187, 0.9, 187, 5.7),
    "breast": (5.45, 14.7, 270, 6.6, 270, 2.0),
    "throat": (5.35, 10.9, 262, 0.9, 208, 0.7),
}
EYE = (6.94, 6.44, 1.4)                     # the middle, the radius

OPENING = {                                 # the hole in the body, before the bars cross it
    "top": (16.8, 14.87, 0, 3.35, 0, 4.7),
    "right": (24.8, 19.35, 90, 3.8, 90, 2.3),
    "bottom": (17.1, 24.4, 180, 3.5, 180, 3.8),
    "left": (10.4, 19.4, 270, 3.35, 270, 3.35),
}
POST = (14.85, 16.25)                       # the upright bar between breast and wing: x from, to
BARS = ((17.2, 18.4), (20.9, 22.1))        # the level bars between the feathers: y from, to


def ahead(p, heading, far): return p[0] + cos(radians(heading)) * far, p[1] + sin(radians(heading)) * far


def ring(knots) -> list:
    """The closed line through KNOTS, as curves of four points each."""
    k = list(knots.values())
    return [(a[:2], ahead(a, a[4], a[5]), ahead(b, b[2], -b[3]), b[:2]) for a, b in zip(k, k[1:] + k[:1])]


def spot(p) -> str: return " ".join(f"{v:.3f}".rstrip("0").rstrip(".") for v in p)


def path(curves) -> str:
    d = "M" + spot(curves[0][0])
    for a, b, c, e in curves:
        d += "L" + spot(e) if a == b and c == e else "C" + " ".join(map(spot, (b, c, e)))
    return d + "Z"


def draw(name: str) -> None:
    # White in the mask is full strength, black is nothing.
    x, y, r = EYE
    middle = (POST[0] + POST[1]) / 2
    bars = f'<rect x="{POST[0]}" y="14" width="{POST[1] - POST[0]:.3f}" height="11" fill="#fff"/>\n' + "\n".join(
        f'<rect x="{middle:.3f}" y="{a}" width="{26 - middle:.3f}" height="{b - a:.3f}" fill="#fff"/>' for a, b in BARS)
    mask = (f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n<path d="{path(ring(HEN))}" fill="#fff"/>\n'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="#000"/>\n<path d="{path(ring(OPENING))}" fill="#000"/>\n{bars}\n</mask>')
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("morph-o-ray")
