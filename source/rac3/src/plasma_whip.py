"""python3 plasma_whip.py: Up Your Arsenal's symbol of the Plasma Whip, redrawn sharp: ../plasma-whip.svg.

The cord, the loop and the handle are plasma_whip_cord.py's. The lash's end is plasma, a flame: the cord runs on in it as a bright core that narrows, the flame
round it is weaker and has its tongues on the inner, upper side, where the game's own picture bulges (near x 9, 13 and 20 to 24 of 32); beyond its point three small loose
licks go up the right, where the game's has loose points. This one was chosen of three, with the loop's turns round."""
from math import atan2, degrees, hypot
from pathlib import Path

from plasma_whip_cord import FADE_FROM, FADE_MID, FADE_TO, FADES_BELOW, HANDLE, LOOP_ENDS, MAIN, TAIL, TAIL_LINE, TIP, TIP_FROM, WHIP, along

HERE = Path(__file__).resolve().parent
LEAN = 1.25                                             # how far a tongue hangs forward, for each unit that it stands out
SOFT, ROUND = 0.0, 9                                    # how far a tongue's point is rounded off (in parts of the lash), and over how many places a bend's edge is
# The tongues on the inner side: where its point is (the nearest place on the lash is taken), how far it stands out, how long its back is (in parts of the lash).
TONGUES = [(8.6, 27.6, 1.5, 0.16), (12.8, 29.4, 1.25, 0.13), (17.6, 30.0, 1.0, 0.12), (22.6, 28.6, 1.35, 0.14), (25.9, 26.6, 0.9, 0.09)]
# The loose licks of flame beyond its end: x, y of its round end, its radius, which way it flies (degrees, clockwise from the right), how strong.
LICKS = [(27.35, 25.75, 0.78, -57, TAIL), (28.75, 23.45, 0.56, -66, TIP + 0.02), (29.4, 21.0, 0.46, -83, TIP + 0.1)]
SHEATH, SHEATH_END = 0.55, 0.40                         # with a core: how strong the flame round it is


STEPS = 24
WHOLE = MAIN + TAIL_LINE[1:]                            # the cord and its lash as one line, so that there is no join
LASH_FROM = STEPS * (len(MAIN) - 1)                     # where on it the lash begins


def flame(tongues, until=1.0, core=False) -> str:
    """The outline of the whole whip, its lash a flame: as wide as its line says, with TONGUES standing out on the lash's inner side, and running out in a point.
    Only as far as UNTIL of the lash, where it is cut straight. CORE: no tongues, and the lash narrows evenly to nothing at UNTIL."""
    line = along(WHOLE, STEPS)
    lash = len(line) - 1 - LASH_FROM
    last = LASH_FROM + int(lash * until)
    peaks = [(min(range(LASH_FROM, len(line)), key=lambda i: hypot(line[i][0] - x, line[i][1] - y)), high, back * lash) for x, y, high, back in tongues]
    saw = [0.0 if core else max((high * ((i - (at - back)) / back) ** 1.6 for at, high, back in peaks if max(at - back, LASH_FROM) <= i <= at), default=0.0) for i in range(len(line))]
    stands = mean(mean(saw, int(SOFT * lash)), int(SOFT * lash)) if SOFT else saw       # SOFT: the tongues with their points rounded
    outer, inner = [], []
    for i, (x, y, wide) in enumerate(line[:last + 1]):
        (ax, ay, _), (bx, by, _) = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
        n = hypot(bx - ax, by - ay)
        tx, ty = (bx - ax) / n, (by - ay) / n
        on = max(i - LASH_FROM, 0) / lash                       # how far along the lash
        if core: wide *= max(1 - on / until, 0.0) ** 0.8
        elif until >= 1.0: wide *= min((1 - on) / 0.14, 1.0) ** 0.7
        more = stands[i]
        outer.append((x - ty * wide / 2, y + tx * wide / 2))
        inner.append((x + ty * (wide / 2 + more) + tx * more * LEAN, y - tx * (wide / 2 + more) + ty * more * LEAN))
    outer, inner = rounded(outer, LASH_FROM), rounded(inner, LASH_FROM)        # the cord's bends, not the flame
    return "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in outer + inner[::-1]) + "Z"


def mean(values, half):
    """Each value as the mean of those within HALF places of it."""
    return [sum(values[max(i - half, 0):i + half + 1]) / len(values[max(i - half, 0):i + half + 1]) for i in range(len(values))]


def rounded(edge, until):
    """An edge with its sharp bends rounded as far as place UNTIL: each point as the mean of its neighbours, fewer of them towards the two ends, which stay."""
    out = []
    for i in range(len(edge)):
        half = max(min(ROUND, i, until - i), 0)
        near = edge[i - half:i + half + 1]
        out.append((sum(q[0] for q in near) / len(near), sum(q[1] for q in near) / len(near)))
    return out


def lick(x, y, r, way, strength) -> str:
    """A small loose flame that flies WAY: round behind, drawn out in front to a point that bends to its left, as the tongues on the lash do."""
    return (f'<path transform="translate({x} {y}) rotate({way})" d="M0 {r}C{r * 1.3:.2f} {r} {r * 2.3:.2f} {r * 0.2:.2f} {r * 3.0:.2f} {-r * 0.9:.2f}'
            f'C{r * 2.0:.2f} {-r * 0.75:.2f} {r * 1.2:.2f} {-r} 0 {-r}A{r} {r} 0 0 0 0 {r}Z" fill="currentColor" opacity="{strength}"/>')


def torn(points, parts):
    """Loose tongues along POINTS: each (from, to) of its length, a drop as long as that."""
    line = along(points, STEPS)
    out = []
    for first, to in parts:
        (ax, ay, aw), (bx, by, bw) = line[int((len(line) - 1) * first)], line[int((len(line) - 1) * to)]
        r = max(aw, bw) / 2 * 0.95
        out.append((ax + (bx - ax) * 0.18, ay + (by - ay) * 0.18, r, degrees(atan2(by - ay, bx - ax)) + 180, hypot(bx - ax, by - ay)))
    return out


def draw(name: str, core: bool = False, torn_from: float = 1.0) -> None:
    grey = lambda v: "#" + f"{round(v * 255):02x}" * 3
    first, last = (SHEATH, SHEATH_END) if core else (WHIP, TIP)
    lash = TAIL_LINE
    cord = flame([], 0.86, core=True) if core else ""
    defs = (f'<linearGradient id="weaker" gradientUnits="userSpaceOnUse" x1="{FADE_FROM}" y1="0" x2="{FADE_TO}" y2="0">'
            f'<stop offset="0" stop-color="{grey(first)}"/><stop offset="{(FADE_MID - FADE_FROM) / (FADE_TO - FADE_FROM):.3f}" stop-color="{grey((first + last) / 2 + 0.03)}"/>'
            f'<stop offset="1" stop-color="{grey(last)}"/></linearGradient>'
            f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32"><rect width="32" height="32" fill="url(#weaker)"/>'
            + (f'<path d="{cord}" fill="#000" fill-rule="nonzero"/>' if core else f'<rect width="{TIP_FROM}" height="{FADES_BELOW}" fill="{grey(WHIP)}"/>'
               f'<rect width="32" height="{LOOP_ENDS}" fill="{grey(WHIP)}"/>') + "</mask>")
    tongues = TONGUES
    whole = f'<path d="{flame(tongues, torn_from)}" fill="currentColor" fill-rule="nonzero" mask="url(#strength)"/>'      # it weakens along the lash
    body = whole + (f'<path d="{cord}" fill="currentColor" fill-rule="nonzero" opacity="{WHIP}"/>' if core else "")     # the cord, running on as a core in the flame
    if torn_from < 1.0:
        steps = [(torn_from + 0.03, torn_from + 0.14), (torn_from + 0.17, torn_from + 0.26), (torn_from + 0.29, min(torn_from + 0.36, 1.0))]
        for n, (x, y, r, way, length) in enumerate(torn(lash, steps)):
            body += (f'<path transform="translate({x:.2f} {y:.2f}) rotate({way:.1f})" d="M{r:.2f} 0A{r:.2f} {r:.2f} 0 0 0 0 {-r:.2f}L{-length:.2f} {r * 0.5:.2f}L0 {r:.2f}A{r:.2f} {r:.2f} 0 0 0 {r:.2f} 0Z" '
                     f'fill="currentColor" opacity="{TAIL - 0.04 * n}"/>')
    body += "".join(lick(*d) for d in LICKS) + f'<path d="{HANDLE}" fill="currentColor" fill-rule="nonzero"/>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{defs}</defs>\n{body}\n</svg>\n')


if __name__ == "__main__":
    draw("plasma-whip", core=True)
