"""Up Your Arsenal's symbol of the Plasma Whip, its cord and its handle: measured on the game's own 32 by 32 picture point by point (these are its units, 0 to 32).
plasma_whip.py draws the whole symbol with these; draw() here draws it with a plain end, which was not chosen."""
from math import hypot
from pathlib import Path

HERE = Path(__file__).resolve().parent
WHIP, TAIL, TIP = 0.76, 0.60, 0.42          # how strong the whip is, and its end under the handle and at its tip: it weakens evenly from the left to the right there
FADES_BELOW, FADE_FROM, FADE_MID, FADE_TO = 23.3, 3.0, 20.0, 30.0
LOOP_ENDS, TIP_FROM = 13.0, 27.0             # the tip comes up again on the right, beside the handle and under the loop: it stays weak there

# The whip's middle line with how wide it is there: up from the handle, round the loop (which leans: its top lies to the left, its right side runs outwards
# going down, its lower right corner is full), across itself to the left, down the left side.
MAIN = [(14.6, 15.2, 3.7), (14.6, 11, 3.7), (14.6, 7.6, 3.7), (14.95, 5.3, 3.6), (15.9, 3.55, 3.4), (17.5, 2.35, 3.3), (19.5, 1.8, 3.2), (21.5, 1.95, 3.2),
        (23.3, 2.75, 3.2), (24.8, 4.1, 3.3), (25.8, 5.8, 3.3), (26.15, 7.5, 3.4), (25.75, 9.0, 3.3), (24.6, 10.2, 3.2), (22.8, 10.85, 3.0), (20.5, 11.1, 3.0),
        (15, 11.4, 3.3), (11, 11.7, 3.6), (7.8, 12.2, 3.7), (5.3, 13.6, 3.6), (3.8, 15.8, 3.3), (3.1, 18.2, 3.2), (2.95, 21, 3.2), (3.3, 23.3, 3.3)]
# ... and on round under the handle and up the right, thinner as it goes; it touches the picture's lower edge under the handle.
TAIL_LINE = [(3.3, 23.3, 3.3), (4.3, 25.1, 3.9), (5.8, 27.0, 3.7), (7.9, 28.7, 3.3), (10.6, 29.9, 2.8), (13.8, 30.75, 2.2), (16.6, 31.0, 2.0), (19.4, 30.55, 2.0),
             (21.8, 29.7, 2.0), (23.9, 28.7, 2.0), (25.5, 27.5, 2.0), (26.3, 26.3, 1.7)]
TIP_LINE = [(26.3, 26.3, 1.7), (27.4, 25.2, 1.6), (28.3, 23.9, 1.4), (29.0, 22.3, 1.1), (29.45, 20.5, 0.9), (29.6, 19.2, 0.4)]
DROPS = [(28.05, 24.85, 0.95, TAIL), (29.2, 23.1, 0.7, TIP - 0.1), (29.5, 20.2, 0.6, TIP + 0.1)]
HANDLE = ("M10.8 14.45L19.2 14.45L19.2 15L10.8 15Z"                                                                    # the thin plate on top
          "M12 15L18 15L18 16L19.5 16L19.5 17L10.3 17L10.3 16L12 16Z"                                                 # the cap
          "M12 17L13 17L13 19L12 19ZM14 17L16 17L16 19L14 19ZM17 17L18 17L18 19L17 19Z"                               # its three teeth
          "M13 19L17 19L17 26L13 26Z"                                                                               # the shaft
          "M13 27L17 27L17 28L13 28Z")                                                                               # the bar under the shaft


def along(points, steps=10):
    """Points on a smooth line through POINTS (Catmull and Rom's), each with its width."""
    p = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
        for n in range(steps + (i == len(p) - 3)):
            t = n / steps
            out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - 3 * c[k] + d[k] - a[k]) * t ** 3) for k in range(3)))
    return out


def band(points) -> str:
    """The outline of a band along POINTS, as wide at each as it says."""
    line = along(points)
    left, right = [], []
    for i, (x, y, wide) in enumerate(line):
        (ax, ay, _), (bx, by, _) = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
        n = hypot(bx - ax, by - ay)
        nx, ny = -(by - ay) / n * wide / 2, (bx - ax) / n * wide / 2
        left.append((x + nx, y + ny)); right.append((x - nx, y - ny))
    return "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in left + right[::-1]) + "Z"


def draw(name: str, drops: bool) -> None:
    line = MAIN + TAIL_LINE[1:] + ([] if drops else TIP_LINE[1:])
    grey = lambda v: "#" + f"{round(v * 255):02x}" * 3
    defs = (f'<linearGradient id="weaker" gradientUnits="userSpaceOnUse" x1="{FADE_FROM}" y1="0" x2="{FADE_TO}" y2="0">'
            f'<stop offset="0" stop-color="{grey(WHIP)}"/><stop offset="{(FADE_MID - FADE_FROM) / (FADE_TO - FADE_FROM):.3f}" stop-color="{grey(TAIL)}"/>'
            f'<stop offset="1" stop-color="{grey(TIP)}"/></linearGradient>'
            f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32"><rect width="32" height="32" fill="url(#weaker)"/>'
            f'<path d="M0 0L32 0L32 {LOOP_ENDS}L{TIP_FROM} {LOOP_ENDS}L{TIP_FROM} {FADES_BELOW}L0 {FADES_BELOW}Z" fill="{grey(WHIP)}"/></mask>')
    end = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="currentColor" opacity="{o}"/>' for x, y, r, o in DROPS) if drops else ""
    body = (f'<path d="{band(line)}" fill="currentColor" fill-rule="nonzero" mask="url(#strength)"/>' + end
            + f'<path d="{HANDLE}" fill="currentColor" fill-rule="nonzero"/>')
    (HERE / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{defs}</defs>\n{body}\n</svg>\n')
