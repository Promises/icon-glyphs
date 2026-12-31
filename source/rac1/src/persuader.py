"""python3 persuader.py: the first Ratchet & Clank's symbol of the Persuader (picture 60105), a hypnotist's spiral, redrawn sharp: ../persuader.svg (whole) and persuader-as-the-game.svg (cut by the tile, as the game has it).

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, y downwards). One dark band on the tile, one strength, the full one. From the middle
outwards it turns against the clock; the picture shows about three and a third turns of it, the last of them only in the corners.

  the law      the distance from the centre grows by the same FACTOR each turn (2.27), not by even steps: both edges of the band follow r = first * GROWTH ** turns about one centre, so
               the band and the light between the turns grow alike, and the band is always 1.53 times as far out at its outer edge as at its inner one, the light 1.48 times. Fitted to 374
               points of the two edges, the law is 0.34 of a point off on the average (root of the mean square); even steps are 1.0 off, a power of the angle 0.53, a square 0.45
  the middle   the band begins with a round knob; there it is thicker than the law, and the light ends beside the knob in a narrow hook

Drawn otherwise than measured, on purpose:
  the wobble   the game's band wavers by up to about half a point about the law, now in and now out, by no rule; it is drawn by the law
  the end      the game's band has no outer end, the tile cuts it. In the whole one the outer edge runs into a circle that fills the picture, so the band narrows by itself over the last
               half turn; its tip is rounded. The pieces in the two upper corners, which belong to the next turn, are gone
  the place    the whole one stands 0.7 further right and 1.6 higher than the game's, so that the picture is filled evenly; its size is the game's"""
from math import atan2, cos, degrees, exp, hypot, log, pi, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent

# The law: at the turn t (1 = once round, against the clock, from the right) the band reaches from INNER * GROWTH**t to INNER * BAND * GROWTH**t from the centre.
GAME_CENTRE = (16.54, 16.61)
CENTRE = (17.2, 15.0)                       # of the whole one
GROWTH = 2.27
BAND = 1.535
INNER = 1.41

# The knob in the middle: a disc that touches the band's outer edge from inside.
KNOB_AT = 0.175
KNOB = 1.66
THICK_TO = 1.20                             # up to this turn the band is thicker than the law, on its inner side
THICK = 4.0                                 # by how much: THICK * (THICK_TO - t)**2
LIGHT_END = 0.38                            # the half width of the round end of the light, which touches the knob and the band's inner edge

# The outer end of the whole one.
DISC = (16.0, 16.0, 15.6)                   # the circle that the outer edge runs into: its middle and its half width
EASE = 16                                   # how sharply it does: the higher, the shorter the bend
TIP = 0.45                                  # half the band's width where it is rounded off
STEP = 1 / 8                                # one cubic piece for each eighth of a turn


def polar(r, t) -> tuple: return (r * cos(2 * pi * t), -r * sin(2 * pi * t))


def law(first, thick=0) -> callable:
    """An edge: the turn -> the point and its change per turn."""
    def edge(t):
        early = max(THICK_TO - t, 0)
        r = first * GROWTH ** t - thick * early ** 2
        k = (log(GROWTH) * first * GROWTH ** t + 2 * thick * early) / r
        (x, y), (u, v) = polar(r, t), polar(r, t + 0.25)
        return (x, y), (k * x + 2 * pi * u, k * y + 2 * pi * v)
    return edge


def eased(first) -> callable:
    """The same edge, run into the circle DISC."""
    mx, my = DISC[0] - CENTRE[0], DISC[1] - CENTRE[1]

    def far(t):
        r = first * GROWTH ** t; x, y = polar(1, t); m = mx * x + my * y
        rim = m + (DISC[2] ** 2 - mx * mx - my * my + m * m) ** 0.5
        return (r ** -EASE + rim ** -EASE) ** (-1 / EASE)

    def edge(t):
        r, k = far(t), (far(t + 1e-5) - far(t - 1e-5)) / 2e-5
        (x, y), (u, v) = polar(1, t), polar(1, t + 0.25)
        return (r * x, r * y), (k * x + 2 * pi * r * u, k * y + 2 * pi * r * v)
    return edge


def along(edge, a, b) -> list:
    """Cubic pieces that follow an edge from the turn a to the turn b (either way round)."""
    n = max(1, round(abs(b - a) / STEP)); h = (b - a) / n; out = []
    for i in range(n):
        (p, d), (q, e) = edge(a + i * h), edge(a + (i + 1) * h)
        out.append((p, (p[0] + d[0] * h / 3, p[1] + d[1] * h / 3), (q[0] - e[0] * h / 3, q[1] - e[1] * h / 3), q))
    return out


def arc(centre, r, a, b) -> list:
    """Cubic pieces round a circle, from the angle a to b in degrees against the clock."""
    n = max(1, round(abs(b - a) / 60)); h = radians(b - a) / n; k = 4 / 3 * sin(h / 4) / cos(h / 4) * r; out = []
    for i in range(n):
        s, z = radians(a) + i * h, radians(a) + (i + 1) * h
        p, q = ((centre[0] + r * cos(w), centre[1] - r * sin(w)) for w in (s, z))
        out.append((p, (p[0] - k * sin(s), p[1] - k * cos(s)), (q[0] + k * sin(z), q[1] + k * cos(z)), q))
    return out


def shape(whole) -> list:
    """The band as one closed row of cubic pieces about its centre: out along the outer edge, back along the inner one, round the knob."""
    inner, outer = law(INNER, THICK), eased(INNER * BAND) if whole else law(INNER * BAND)
    if whole:
        a, b = 2.0, 3.4
        for _ in range(40):                 # where the band has grown as narrow as the tip
            m = (a + b) / 2; (p, _), (q, _) = inner(m), outer(m)
            a, b = (m, b) if hypot(*q) - hypot(*p) > 2 * TIP else (a, m)
        end = a
    else: end = 3.75                        # outside the picture
    (p, d), (q, e) = outer(end), inner(end)
    # The tip: an arc that goes on from the outer edge and into the inner one.
    tip = arc_between(p, d, q, e) if whole else [(p, p, q, q)]
    (o, d) = outer(KNOB_AT); n = hypot(*d); normal = (-d[1] / n, d[0] / n)
    if normal[0] * o[0] + normal[1] * o[1] > 0: normal = (-normal[0], -normal[1])
    c = (o[0] + normal[0] * KNOB, o[1] + normal[1] * KNOB)
    touch = degrees(atan2(c[1] - o[1], o[0] - c[0]))
    # The light's end: a small circle that touches the knob from outside and the inner edge from the light's side; sought along the edge, inwards from where it is too far from the knob.
    def end_at(t):
        (x, y), (u, v) = inner(t); n = hypot(u, v); side = (v / n, -u / n)
        if side[0] * x + side[1] * y > 0: side = (-side[0], -side[1])
        return (x + side[0] * LIGHT_END, y + side[1] * LIGHT_END), (x, y)

    gap = lambda t: hypot(end_at(t)[0][0] - c[0], end_at(t)[0][1] - c[1]) - KNOB - LIGHT_END
    last_turn = 1.0                         # well before the light's end
    while gap(last_turn) > 0: last_turn -= 0.002
    h, low = end_at(last_turn)
    angle = lambda p, m: degrees(atan2(m[1] - p[1], p[0] - m[0]))
    first, last, leave = angle(low, h), angle(c, h), angle(h, c)
    return (along(outer, KNOB_AT, end) + tip + along(inner, end, last_turn) + arc(h, LIGHT_END, first, last - 360 if last > first else last) + arc(c, KNOB, leave, touch))


def arc_between(p, d, q, e) -> list:
    """A round end from p, going the way d, to q, from where the edge e is followed back."""
    turn = pi - abs(atan2(d[0] * e[1] - d[1] * e[0], d[0] * e[0] + d[1] * e[1]))
    r = hypot(q[0] - p[0], q[1] - p[1]) / 2 / sin(turn / 2); k = 4 / 3 * sin(turn / 8) / cos(turn / 8) * r
    middle = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    f = (d[0] / hypot(*d) + e[0] / hypot(*e), d[1] / hypot(*d) + e[1] / hypot(*e)); n = hypot(*f); f = (f[0] / n, f[1] / n)
    high = r - r * cos(turn / 2); top = (middle[0] + f[0] * high, middle[1] + f[1] * high)
    side = (q[0] - p[0], q[1] - p[1]); n = hypot(*side); side = (side[0] / n, side[1] / n)
    u, v = (d[0] / hypot(*d), d[1] / hypot(*d)), (e[0] / hypot(*e), e[1] / hypot(*e))
    return [(p, (p[0] + u[0] * k, p[1] + u[1] * k), (top[0] - side[0] * k, top[1] - side[1] * k), top),
            (top, (top[0] + side[0] * k, top[1] + side[1] * k), (q[0] + v[0] * k, q[1] + v[1] * k), q)]


def outline(pieces, centre) -> str:
    at = lambda p: f"{centre[0] + p[0]:.3f} {centre[1] + p[1]:.3f}"
    return f"M{at(pieces[0][0])}" + "".join(f"C{at(b)} {at(c)} {at(d)}" for _, b, c, d in pieces) + "Z"


def draw(name: str, whole: bool) -> None:
    # White in the mask is full strength.
    band = f'<path d="{outline(shape(whole), CENTRE if whole else GAME_CENTRE)}" fill="#fff"/>'
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{band}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("persuader", True)
    draw("persuader-as-the-game", False)
