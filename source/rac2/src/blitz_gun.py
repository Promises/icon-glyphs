"""python3 blitz_gun.py: Going Commando's symbol of the Blitz Gun, redrawn sharp: ../blitz-gun.svg (beside this file).

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows a shotgun's
BLAST from the side, a comic-book bang out of a wide muzzle. One strength only, the full one: every weaker point of the game's is a half-covered one.

  the muzzle   an upright bar at the left
  the bang     ONE closed line of even width: an upright side close to the muzzle, and from its two ends a zigzag of seven spikes that fan out to the right
  the burst    a solid one with five spikes inside the bang; it grows out of the line's upright side, with a deep notch between its second and third spike

What looks like a thin plate of a second strength beside the muzzle (columns 8 and 9: 0.73 and 0.38) is the bang's own line, 1.1 wide, that falls between two columns.
The lower half is NOT the upper one's mirror image (mirrored, the points differ by nearly three quarters of what is there): the spikes answer one another, but none has its twin.
The irregularity belongs to a bang and is kept.

Drawn otherwise than measured, on purpose:
  the tips     the game's picture ends dead straight at y 2, x 30 and y 30 and cuts all seven of the bang's spikes off blunt. They are made whole: the line's own edges run on until they
               meet. The four that point right would run on as far as x 32 to 35; they are opened a little (the topmost and the lowest of them most), so that they end inside the glyph's field, near x 31.4
  the last spike (at the foot) is so blunt in the game's that it could have been cut square; it is taken for a sharp one like the others"""
from pathlib import Path

HERE = Path(__file__).resolve().parent

MUZZLE = (2.0, 4.6, 6.85, 27.85)            # its left, upper, right and lower edge

LINE_WIDE = 1.10                            # how wide the bang's line is
SIDE = 8.86                                 # the x of the middle of its upright side
SIDE_FROM, SIDE_TO = 6.28, 26.63            # ... and that side's upper and lower end
# The bang's zigzag, the line's MIDDLE, clockwise from the upright side's upper end: a spike's turn, then the valley after it. The sharp tip itself lies 1 to 2.4 further out.
ZIGZAG = [(15.25, 2.11), (14.02, 6.27),
          (27.95, 2.35), (20.70, 9.05),
          (29.20, 10.35), (17.40, 14.38),
          (29.40, 17.03), (23.35, 19.13),
          (29.45, 21.21), (20.65, 23.42),
          (29.20, 29.13), (17.30, 27.45),
          (19.30, 30.30)]

# The burst's edge, clockwise: a spike's tip, then the valley after it. It begins and ends on the bang's upright side, at these heights.
BURST_FROM, BURST_TO = 10.76, 22.78
BURST = [(13.86, 8.84), (10.49, 11.70),
         (16.26, 11.23), (9.41, 15.25),     # the deep notch: its point touches the inner side of the line
         (17.20, 16.90), (12.06, 17.97),
         (18.76, 20.29), (11.50, 20.75),
         (15.61, 24.28)]


def outline(points) -> str: return "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in points) + "Z"


def draw(name: str) -> None:
    left, top, right, foot = MUZZLE
    bang = outline([(SIDE, SIDE_FROM), *ZIGZAG, (SIDE, SIDE_TO)])
    burst = outline([(SIDE, BURST_FROM), *BURST, (SIDE, BURST_TO)])
    # White in the mask is full strength; the corners of the bang's line are mitred, however narrow the spike.
    parts = "\n".join([f'<rect x="{left}" y="{top}" width="{right - left:.2f}" height="{foot - top:.2f}" fill="#fff"/>',
                       f'<path d="{bang}" fill="none" stroke="#fff" stroke-width="{LINE_WIDE}" stroke-linejoin="miter" stroke-miterlimit="12"/>',
                       f'<path d="{burst}" fill="#fff"/>'])
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("blitz-gun")
