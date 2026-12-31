"""python3 drone_device.py: the first Ratchet & Clank's symbol of the Drone Device (item 24), redrawn sharp: ../drone-device.svg (beside this file).

Measured on the game's own 32 by 32 picture off its tile, point by point; the units are that picture's, a point's middle at x + 0.5. What it shows:
a guard's badge, a dark coat of arms of ONE strength, and cut out of it, light, the grinning face of the little robot of the Glove of Doom (item 20, there dark on light).

  the shield    mirrored: upright sides that bend into a blunt point along ONE circle each, a level top, and a peak between two hollow arcs. All of it lies
                within the picture, nothing is cut
  the face      THE GLOVE OF DOOM'S OWN, taken from glove_of_doom.py, so that a change there is a change here. That it is that face was tested: laid on
                the points it fits at 0.70 of its size, not squeezed, leaning two to three degrees to the left. Only its place, size and lean are this symbol's own, and how
                wide its thinnest lines are, which would close at small sizes

Drawn otherwise than measured, on purpose:
  the face      this picture's grin stands a little lower than the Glove of Doom's, and its eyes are cut off upright at a nose bar: here both are as there
  the aerial    the points show its knob, the light spot in the peak, but no stem: all is dark there. Here it has its stem, so that the knob is told as an aerial's
  the peak      its tip leans a third of a point to the left in the game; here it stands on the shield's middle"""
from math import sqrt
from pathlib import Path

from glove_of_doom import FULL, HEAD, HEAD_ROUND, NONE, SIZE, face, n

HERE = Path(__file__).resolve().parent

# The shield, mirrored about MIDDLE. Heights are y, half widths are counted from MIDDLE.
MIDDLE = 15.95
HALF, SHOULDER = 13.72, 7.05                                # its upright sides, its straight top
PEAK_ROUND, PEAK_ENDS = 11.0, 10.1                          # the hollow curve of the peak: its circle's radius, and how far out it runs level into the top
SIDE_ROUND, SIDE_ENDS = 16.1, 16.0                          # the bend of the sides: its circle's radius, and the height at which it begins

# The face: where the middle of its head stands, how large its head is, and how far it leans to the picture's left, in degrees.
FACE, FACE_ROUND, TILT = (16.0, 18.1), 9.3, 3.0
PART_WIDE, STEM_WIDE = 1.4, 0.95                            # the lines between the teeth, and the aerial's stem, in the picture's units


def shield() -> str:
    peak = SHOULDER - PEAK_ROUND + sqrt(PEAK_ROUND ** 2 - PEAK_ENDS ** 2)
    point = SIDE_ENDS + sqrt(SIDE_ROUND ** 2 - (SIDE_ROUND - HALF) ** 2)
    at = lambda half, y: f"{n(MIDDLE + half)} {n(y)}"
    hollow, bend = f"A{n(PEAK_ROUND)} {n(PEAK_ROUND)} 0 0 0 ", f"A{n(SIDE_ROUND)} {n(SIDE_ROUND)} 0 0 1 "
    return (f"M{at(0, peak)}{hollow}{at(PEAK_ENDS, SHOULDER)}L{at(HALF, SHOULDER)}L{at(HALF, SIDE_ENDS)}{bend}{at(0, point)}"
            f"{bend}{at(-HALF, SIDE_ENDS)}L{at(-HALF, SHOULDER)}L{at(-PEAK_ENDS, SHOULDER)}{hollow}{at(0, peak)}Z")


def draw(name: str) -> None:
    scale = FACE_ROUND / HEAD_ROUND
    place = f"translate({n(FACE[0])} {n(FACE[1])}) rotate({n(-TILT)}) scale({n(scale)}) translate({n(-HEAD[0])} {n(-HEAD[1])})"
    layers = [f'<path d="{shield()}" fill="{FULL}"/>', f'<g transform="{place}">', *face(NONE, FULL, PART_WIDE / scale, STEM_WIDE / scale), "</g>"]
    (HERE.parent / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="512" height="512">\n'
        f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="{SIZE}" height="{SIZE}">\n' + "\n".join(layers) +
        f'\n</mask>\n<rect width="{SIZE}" height="{SIZE}" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__": draw("drone-device")
