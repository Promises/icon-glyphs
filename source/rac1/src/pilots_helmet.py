"""python3 pilots_helmet.py: the first game's symbol of the Pilot's Helmet (item 7), redrawn sharp: ../pilots-helmet.svg (beside this file).

Measured on the game's own 32 by 32 picture point by point (these are its units, 0 to 32; a point's middle is at x + 0.5). What it shows: a space pilot's round
glass helmet from the front, on the suit it belongs to, and nobody in it. Its parts, all in the one full strength, each a named number below:

  the bowl        a thin line all round, equally thick everywhere (0.8 to 1.2 round the picture, 1.05 on the whole). By the points it is an OVAL, 12.7 to the side by 11.2 up
  the shine       two dark spots high at the right, inside the glass: two pieces of ONE bent reflection. Their outer edges run round with the glass (at 0.70 and 0.73
                  of its radius); the upper one is a short block with rounded corners, the lower one narrows downwards to a blunt point
  the earpieces   a full block at each side, 7 high, on the bowl's middle and a little under it, grown together with the line; the tile cuts their outer ends
  the neck        an OPEN tube: two short upright walls, a little thicker than the bowl's line, empty between them. It has no ring of its own: above it closes
                  with the bowl's line, below with the suit, whose edge sags a little between the walls
  the shoulders   one full shape, grown together with the neck's walls (no gap), falling straight and slowly to both sides, then round the corner and upright down into
                  the tile's lower edge, which cuts it

Drawn as the game has it: the oval bowl, and its middle, the neck's and the shoulders', which are not quite on one line. Otherwise than measured only
  the ends        the earpieces end just inside the picture instead of in the tile's edge
  the two sides   alike in themselves"""
from math import cos, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent

LINE = 1.05                             # the bowl's line
WALL = 1.4                              # the neck's two walls
# The two reflections, measured from the bowl's middle: (angle in degrees from level, share of the bowl's radius) for the corners outside at the upper end, outside at
# the lower end, inside at the lower end, inside at the upper end; and how round the corners are
SHINE = (((78, 0.65), (55, 0.65), (56, 0.53), (76, 0.53)), 0.6), (((30, 0.69), (-2, 0.69), (2, 0.67), (23, 0.57)), 0.5)

BOWL = (16.17, 14.03, 12.7, 11.2)       # middle, radius to the side and up
EAR = (12.0, 18.95, 0.4, 31.6)          # its top, its bottom, its outer ends left and right
NECK = (15.7, 4.0)                      # its middle, half its width (to the walls' middle)
SHOULDERS = (16, 13.5, 27.45, 29.05, 28.7, 32.4)    # their middle, half their width, height at the neck, at the corner, inside the neck, and their lower end


def draw(name: str) -> None:
    x, y, wide, high = BOWL
    at = lambda angle, share: f"{x + wide * share * cos(radians(angle)):.2f} {y - high * share * sin(radians(angle)):.2f}"
    # White in the mask is full strength.
    parts = []
    top, bottom, left, right = EAR
    for end, side in ((left, 1), (right, -1)):          # from the outer end to the bowl's line, where the empty glass cuts it
        inner = x - side * (wide - 3)
        parts.append(f'<path d="M{inner:.2f} {top}H{end + side * 0.5:.2f}Q{end} {top} {end} {top + 0.5}V{bottom - 0.5:.2f}Q{end} {bottom} {end + side * 0.5:.2f} {bottom}H{inner:.2f}Z" fill="#fff"/>')
    parts.append(f'<ellipse cx="{x}" cy="{y}" rx="{wide - LINE / 2:.2f}" ry="{high - LINE / 2:.2f}" fill="#000"/>')         # the glass is empty
    parts.append(f'<ellipse cx="{x}" cy="{y}" rx="{wide}" ry="{high}" fill="none" stroke="#fff" stroke-width="{LINE}"/>')
    for (a, b, c, d), rounding in SHINE:
        out, inside = (a[1] + b[1]) / 2, (c[1] + d[1]) / 2
        parts.append(f'<path d="M{at(*a)}A{wide * out:.2f} {high * out:.2f} 0 0 1 {at(*b)}L{at(*c)}A{wide * inside:.2f} {high * inside:.2f} 0 0 0 {at(*d)}Z" fill="#fff" '
                     f'stroke="#fff" stroke-width="{2 * rounding}" stroke-linejoin="round"/>')
    middle, half = NECK
    foot = y + high                                     # where the walls begin: in the bowl's line
    broad, reach, high_up, corner, sag, end = SHOULDERS
    outer, inner = half + WALL / 2, half - WALL / 2
    s = [f"M{middle - outer:.2f} {foot - 0.6:.2f}V{high_up - 0.7:.2f}Q{middle - outer:.2f} {high_up:.2f} {middle - outer - 0.9:.2f} {high_up + 0.15:.2f}",
         f"L{broad - reach + 1.6:.2f} {corner - 0.2:.2f}Q{broad - reach:.2f} {corner + 0.1:.2f} {broad - reach:.2f} {corner + 1.5:.2f}V{end}H{broad + reach:.2f}V{corner + 1.5:.2f}",
         f"Q{broad + reach:.2f} {corner + 0.1:.2f} {broad + reach - 1.6:.2f} {corner - 0.2:.2f}L{middle + outer + 0.9:.2f} {high_up + 0.15:.2f}",
         f"Q{middle + outer:.2f} {high_up:.2f} {middle + outer:.2f} {high_up - 0.7:.2f}V{foot - 0.6:.2f}H{middle + inner:.2f}V{sag - 0.7:.2f}",
         f"Q{middle:.2f} {sag + 0.7:.2f} {middle - inner:.2f} {sag - 0.7:.2f}V{foot - 0.6:.2f}Z"]
    parts.append(f'<path d="{"".join(s)}" fill="#fff"/>')
    mask = '<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n' + "\n".join(parts) + "\n</mask>"
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__": draw("pilots-helmet")
