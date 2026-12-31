"""python3 sheepinator.py: Going Commando's symbol of the Sheepinator, redrawn sharp: ../sheepinator.svg and sheepinator-as-the-game.svg beside this file.

Measured on the game's own 32 by 32 picture, point by point; the units are that picture's, a point's middle at x + 0.5. What it shows: a SHEEP, its body
from the side and its face turned halfway to us, so that BOTH eyes and BOTH ears are seen. Everything has ONE strength, full. Up Your Arsenal's picture 60023 is the same, point for point.

  the wool     an outline round an empty body, one width (1.9) all round, in round puffs that meet in creases. Five run from the forehead over the back to the rump; as circles
               with one line's width they are within 0.02 of the game's points
  the head     solid, before the wool: a flat round crown, a broad face that tapers down to a blunt chin; it hides the wool's line at the chest
  the ears     both hang: the far one short at the left, the near one at the right, long, with a crease where it leaves the crown and a straight underside
  the eyes     two holes: the near one large and round, the far one small and narrow. No nostril and no mouth: the far eye is what looks like a muzzle's mark in the small picture
  the legs     four bars, cut level by the picture's foot, where hooves would be level too; the outer two lean in a little

The picture is not squeezed: the near eye measures as wide as high, and the puffs fit circles. Nothing but the feet touches the picture's edge.

Drawn otherwise than measured, on purpose:
  the rump     its lowest puff is smaller than the nearest fit (radius 2.9 for 4.4), so that its crease stands over the hind leg, where the game has a small dark pocket
  the belly    in the game its line is nearly level, and over the outer fore leg and hind leg lie two short lines inside the wool, blurred, with loose ends. Read as the CREASES of the wool's
               underside and drawn as such: three more puffs (chest, belly, rump) that meet over those two legs. sheepinator-as-the-game.svg keeps the level belly and the two lines
               (mean difference 0.028; the creases 0.037)
  the legs     one width (2.6) for all; the game's are 2.4 to 3.0
  the edges    the head's outline is one flowing line; its steps in the points are the shrinking's"""
from math import cos, hypot, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 32
FULL, NONE = "#fff", "#000"

# The wool. A puff: its middle's x and y, and the radius of its line's middle.
LINE = 1.9                                                  # the line's width
BACK = ((9.8, 12.75, 5.4), (14.3, 7.8, 4.9), (21.1, 9.37, 4.88), (23.6, 15.2, 5.9))      # from the forehead over the back to the rear
RUMP, BELLY, CHEST = (25.3, 20.95, 2.9), (18.6, 17.75, 7.73), (10.0, 16.6, 6.85)
CHEST_FROM, CHEST_TO = 8.2, 14.5                            # the chest's line is seen from the chin to the outer fore leg only: from this x to this

# The legs: each one's left edge and height at its upper end (hidden in the wool's line), and how far it leans to the right on its way down to FOOT.
FOOT = 30.0
LEG = 2.6                                                   # a leg's width
LEGS = ((8.0, 23.0, 0.6), (12.25, 23.9, 0), (18.75, 25.0, 0), (22.65, 24.0, -0.6))

# The head's outline clockwise: x, y, the heading there in degrees (0 right, 90 down), and where it is a corner the heading that it goes on with.
HEAD = ((5.0, 11.9, -22), (9.3, 10.65, 0),                                                                  # out of the wool's line, over the crown
        (12.15, 11.95, 48, 6), (15.2, 12.65, 33), (17.6, 15.1, 57), (18.2, 16.75, 86), (17.35, 17.35, 202),  # the near ear: its crease, its back, its tip
        (14.3, 16.13, 202), (13.98, 16.35, 92),                                                             # its underside, and the notch between ear and cheek
        (13.0, 19.4, 120), (10.2, 22.05, 142), (10.3, 22.52, -3, 150), (8.4, 23.6, 150, 214),            # the cheek, the small round where it meets the chest's line, the chin (hidden in the leg)
        (6.6, 22.3, 214), (4.5, 19.8, 248),                                                                 # the far cheek
        (4.0, 17.45, 270), (3.75, 17.3, 160), (2.35, 18.15, 158), (1.32, 17.4, 270), (2.3, 14.7, -60), (3.45, 12.4, -78),      # the notch, the far ear
        (5.0, 11.9, 0, -22))
EYES = ((6.13, 16.05, 0.8, 1.15), (10.2, 15.7, 1.83, 1.83))                                                 # the far one, the near one: middle, half width, half height

# As the game has the wool's underside: the rump's nearest fit; the belly's level line; the two short lines over the outer legs. A bow: its start, its pull, its end.
GAME_RUMP = (23.6, 20.12, 4.38)
GAME_BELLY = ((13.5, 25.4), (18.0, 25.55), (23.0, 24.7))
GAME_SHORT = 1.45                                           # the short lines' width
GAME_SHORTS = (((9.2, 23.45), (13.2, 21.9), (16.2, 23.45)), ((21.7, 22.2), (23.8, 22.1), (25.6, 21.1)))
GAME_TOPS = (23.0, 22.8, 25.0, 21.9)                         # the legs' upper ends: the outer fore leg and hind leg reach up to the short lines
GAME_INSIDE = ((23.0, 24.7), (13.5, 25.4), (8.0, 22.0))     # the wool's empty inside reaches down to here


def n(v: float) -> str: return f"{v:.3f}".rstrip("0").rstrip(".")


def disc(x: float, y: float, r: float, colour: str) -> str: return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{colour}"/>'


def area(places: list | tuple, colour: str) -> str: return f'<path d="M{"L".join(f"{n(x)} {n(y)}" for x, y in places)}Z" fill="{colour}"/>'


def bow(way: tuple, width: float) -> str:
    (ax, ay), (bx, by), (cx, cy) = way
    return f'<path d="M{n(ax)} {n(ay)}Q{n(bx)} {n(by)} {n(cx)} {n(cy)}" fill="none" stroke="{FULL}" stroke-width="{n(width)}" stroke-linecap="round"/>'


def flowing(nodes: tuple) -> str:
    """The closed way through NODES that has each one's heading there, as an SVG path's words."""
    d = f"M{n(nodes[0][0])} {n(nodes[0][1])}"
    for a, b in zip(nodes, nodes[1:]):
        out, into = radians(a[-1]), radians(b[2])
        turn = abs((b[2] - a[-1] + 180) % 360 - 180)
        reach = hypot(b[0] - a[0], b[1] - a[1]) * 2 / (3 * (1 + cos(radians(turn / 2))))            # makes a circle's piece where the two headings allow one
        d += f"C{n(a[0] + reach * cos(out))} {n(a[1] + reach * sin(out))} {n(b[0] - reach * cos(into))} {n(b[1] - reach * sin(into))} {n(b[0])} {n(b[1])}"
    return d + "Z"


def wool(puffs: tuple, inside: tuple = ()) -> list[str]:
    """The line round PUFFS: every puff's outer disc, and out of them all the inner discs and what lies between their middles (and INSIDE)."""
    return ([disc(x, y, r + LINE / 2, FULL) for x, y, r in puffs] + [disc(x, y, r - LINE / 2, NONE) for x, y, r in puffs]
            + [area([(x, y) for x, y, _ in puffs] + list(inside), NONE)])


def chest() -> str:
    """The chest's outer disc, only the piece of it that is seen: the rest would stand out beyond the face."""
    x, y, r = CHEST
    out = r + LINE / 2
    rim = lambda px: f"{n(px)} {n(y + sqrt(out * out - (px - x) ** 2))}"
    return f'<path d="M{rim(CHEST_FROM)}A{n(out)} {n(out)} 0 0 0 {rim(CHEST_TO)}L{n(x)} {n(y)}Z" fill="{FULL}"/>'


def draw(name: str, as_the_game: bool) -> None:
    # One mask says where there is colour: the wool's line, the legs, the head over them, and the eyes taken out of it.
    if as_the_game:
        layers = wool(BACK + (GAME_RUMP,), GAME_INSIDE) + [bow(GAME_BELLY, LINE)] + [bow(way, GAME_SHORT) for way in GAME_SHORTS]
    else:
        x, y, r = CHEST
        layers = [chest()] + wool(BACK + (RUMP, BELLY), ((x, y),)) + [disc(x, y, r - LINE / 2, NONE)]
    for i, (x, top, lean) in enumerate(LEGS):
        high = GAME_TOPS[i] if as_the_game else top
        at = x + lean * (high - top) / (FOOT - top)                                                 # the same leg, drawn on upwards
        layers.append(area(((at, high), (at + LEG, high), (x + LEG + lean, FOOT), (x + lean, FOOT)), FULL))
    layers.append(f'<path d="{flowing(HEAD)}" fill="{FULL}"/>')
    layers += [f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(rx)}" ry="{n(ry)}" fill="{NONE}"/>' for x, y, rx, ry in EYES]
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n' + "\n".join(layers) + "\n</mask>"
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("sheepinator", as_the_game=False)
    draw("sheepinator-as-the-game", as_the_game=True)
