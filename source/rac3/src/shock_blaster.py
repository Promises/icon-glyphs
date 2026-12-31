"""python3 shock_blaster.py: Up Your Arsenal's symbol of the Shock Blaster, redrawn sharp: ../shock-blaster.svg.

Measured on an enlargement of the game's own 32 by 32 picture (512 by 512: these are its units): circles and straight lines were fitted to its parts, and it
was made the same left and right. Three strengths of the one colour, as the game's: the body, the rims round the muzzles with the bars across the grooves, the grooves.
This one was chosen of four: rims and bars at the same weaker strength."""
from math import cos, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent
X = 256.0                                               # the middle
GROOVE, FACE = 0.45, 0.75                               # how strong the weaker parts are against the body
HOLE, RIM = 68.2, 80.0                                  # a muzzle's hole, and where the rim round it ends
APART = 84.2                                            # each muzzle's middle from the middle of the three, which is at (X, 250.2)
# A groove's outer edge is two bows that meet in a slight point at its far end: each a circle of GROOVE_R whose middle lies GROOVE_OUT along the groove's
# axis from the muzzle's middle and GROOVE_SIDE to the other side of it. The upper two grooves lean upwards by LEAN from straight outwards, their bars with them.
GROOVE_R, GROOVE_SIDE, GROOVE_OUT_UPPER, GROOVE_OUT_LOWER, LEAN = 105.0, 10.0, 34.7, 27.5, 7.5
SPOKE = 20.0                                            # how wide the bar across each groove is
# Each muzzle: x, y, which way its groove and bar run (degrees, clockwise from the right as on the screen), and how far out its groove's bows are centred.
MUZZLES = [(X - APART * cos(radians(30)), 250.2 - APART * sin(radians(30)), -150.0 + LEAN, GROOVE_OUT_UPPER),
           (X + APART * cos(radians(30)), 250.2 - APART * sin(radians(30)), -30.0 - LEAN, GROOVE_OUT_UPPER), (X, 250.2 + APART, 90.0, GROOVE_OUT_LOWER)]

SHIELD = (f"M{X - 27} 0L{X + 27} 0L{X + 51.7} 47L{X + 121.5} 47A125 125 0 0 1 {X + 230.6} 233.1L{X + 107.3} 449.1A123 123 0 0 1 {X - 107.3} 449.1"
          f"L{X - 230.6} 233.1A125 125 0 0 1 {X - 121.5} 47L{X - 51.7} 47Z")


def disc(x, y, r, fill) -> str: return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}"/>'


def bars(fill) -> str:
    return "".join(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x + 150 * cos(radians(a)):.1f}" y2="{y + 150 * sin(radians(a)):.1f}" stroke="{fill}" stroke-width="{SPOKE}"/>' for x, y, a, _ in MUZZLES)


def bow(x, y, a, out, side) -> tuple[float, float]:
    return x + out * cos(radians(a)) - side * sin(radians(a)), y + out * sin(radians(a)) + side * cos(radians(a))


def grooves(fill) -> str:
    """Each groove: what two discs share (the one drawn, clipped by the other)."""
    return "".join(f'<g clip-path="url(#bow{n})">' + disc(*bow(x, y, a, out, GROOVE_SIDE), GROOVE_R, fill) + "</g>" for n, (x, y, a, out) in enumerate(MUZZLES))


def clips() -> str:
    return "".join(f'<clipPath id="wob{n}">' + disc(*bow(x, y, a, out, GROOVE_SIDE), GROOVE_R, "#000") + "</clipPath>" for n, (x, y, a, out) in enumerate(MUZZLES)) + "".join(f'<clipPath id="bow{n}">' + disc(*bow(x, y, a, out, -GROOVE_SIDE), GROOVE_R, "#000") + "</clipPath>" for n, (x, y, a, out) in enumerate(MUZZLES))


def mask(name, inner) -> str: return f'<mask id="{name}" maskUnits="userSpaceOnUse" x="0" y="0" width="512" height="512">{inner}</mask>'


def bars_in_grooves(fill) -> str:
    """The bars, only where they cross their own groove."""
    one = lambda n, x, y, a: (f'<g clip-path="url(#bow{n})"><g clip-path="url(#wob{n})"><line x1="{x:.1f}" y1="{y:.1f}" x2="{x + 150 * cos(radians(a)):.1f}" '
                              f'y2="{y + 150 * sin(radians(a)):.1f}" stroke="{fill}" stroke-width="{SPOKE}"/></g></g>')
    return "".join(one(n, x, y, a) for n, (x, y, a, _) in enumerate(MUZZLES))


def brow(fill) -> str:
    """What lies between the two upper grooves, from their tops down to where the two rims meet (the grooves are laid over it afterwards)."""
    (lx, ly, la, lo), (rx, ry, ra, ro) = MUZZLES[0], MUZZLES[1]
    top = min(bow(lx, ly, la, lo, s)[1] for s in (GROOVE_SIDE, -GROOVE_SIDE)) - GROOVE_R + 2 * GROOVE_SIDE      # near enough the grooves' highest line
    return f'<path d="M{lx:.1f} {top + 14:.1f}L{rx:.1f} {top + 14:.1f}L{X} {ly:.1f}Z" fill="{fill}"/>'


def draw(name: str, faces: bool, bars_too: bool = False, brow_too: bool = False) -> None:
    rims = "".join(disc(x, y, RIM, "COLOUR") for x, y, _, _ in MUZZLES)
    holes = "".join(disc(x, y, HOLE, "#000") for x, y, _, _ in MUZZLES)
    w, k = "#fff", "#000"
    defs = (clips() + mask("body", f'<path d="{SHIELD}" fill="{w}"/>' + (brow(k) if brow_too else "") + grooves(k) + ("" if bars_too else bars(w)) + rims.replace("COLOUR", k if faces else w) + holes)
            + mask("groove", grooves(w) + bars(k) + rims.replace("COLOUR", k))
            + mask("face", (brow(w) if brow_too else "") + (grooves(k) if brow_too else "") + (bars_in_grooves(w) if bars_too else "") + rims.replace("COLOUR", w) + holes))
    whole = '<rect width="512" height="512" fill="currentColor" mask="url(#{0})" opacity="{1}"/>'
    body = whole.format("body", 1) + whole.format("groove", GROOVE) + (whole.format("face", FACE) if faces else "")
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">\n<defs>{defs}</defs>\n{body}\n</svg>\n')


if __name__ == "__main__":
    draw("shock-blaster", True, bars_too=True)
