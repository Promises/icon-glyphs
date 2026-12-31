"""python3 lava_gun.py: Going Commando's symbol of the Lava Gun, redrawn sharp: ../lava-gun.svg, and lava-gun-as-the-game.svg (beside this file).

Measured on the game's own 32 by 32 picture point by point; the numbers are in its units (0 to 32, a point's middle at x + 0.5, y downwards). It shows a VOLCANO as a flat sign.
One strength only, the full one: every weaker point of the game's is a half-covered one (its row 27 at 0.82 and row 28 at 0.08 are the foot's edge at y 27.9, not a line under it;
its row 13 at 0.2 is the smoke's lower end at y 13.2, not a rim).

  the mountain  mirrored about x 17.05: a straight foot, two sharp corners, and sides that are slightly hollow (0.5 in 14.6 of height), up to two lips beside the crater
  the lava      dark, taken out of the mountain: the crater between the lips, open to the sky, and three streams of ONE width that leave it straight down:
                the left one turns and runs down along the left side; the middle one is short and turns to the right; the right one runs along the right side and
                FORKS low down into a short arm and a long one that turns back along the side. Between the streams stand two tongues of rock with round tops
  the smoke     one shape of round puffs, parted from the mountain by the dark crater: it stands over the crater, hangs over to the left with a dark hook
                under it, and streams away to the upper left, four puffs along its upper edge and four along its lower one

Drawn otherwise than measured, on purpose:
  the lips      the game's crater stands 0.4 to the right of the mountain's axis, so its left lip is thick (1.4 at y 14.5) and its right one thin (0.6). Here the crater stands on the
                axis and both lips are 1.2; the three streams' upper ends move 0.4 to 0.6 to the left with it, their lower courses stay where the game has them
  the streams   the game's are 1.5 wide at the crater and about 1.0 lower down, and the link from the fork to the long arm is only 0.45; here all are 1.2, the link too
  the puffs     the game's bulges are squarer than circles (flat under sides, a square shoulder over the crater); they are drawn round. Faint wiggles along the under side
                (0.2 of a point) are taken for two puffs
  the top       the game's picture ends dead straight at y 2 over ten columns of full strength and cuts the smoke's upper edge off. The two puffs there are made whole and round,
                to y 0.5; how high they really stood cannot be known. The left end is NOT cut: its points fit a whole circle that touches x 2
  the right corner of the foot is cut at x 30 by the game's picture; it is made whole as the left one's mirror image, to x 31.0
  the smoke's foot stands 0.1 to 0.25 further left than the game's, to keep a gap to the right lip that has come nearer

lava-gun-as-the-game.svg keeps the crater and the smoke's foot where the game has them (lips 1.5 and 0.8) and is cut at the game's own box (2 to 30)."""
from math import atan2, cos, hypot, radians, sin, tan, tau
from pathlib import Path

HERE = Path(__file__).resolve().parent

# THE MOUNTAIN, mirrored about AXIS. Each side is one hollow curve (a parabola's piece) from the lip down to the foot's corner.
AXIS = 17.05
LIP_Y, FOOT_Y = 13.30, 27.90
LIP_HALF, BEND_HALF, FOOT_HALF = 4.21, 7.24, 13.97      # half the width at the lips, at the curve's handle (half way down), and at the foot

# THE LAVA, dark: the crater between the two lips, and three streams of one width that leave it straight down and then go their ways.
CRATER_HALF = 3.50                                      # from the axis to a lip's inner edge: both lips are equally thick
AS_THE_GAME = (0.385, 3.565, (15.05, 20.45))            # the game's own crater: how far it stands to the right of the axis, and its half width; and its smoke's foot
STREAM = 1.20                                           # a stream's width
TONGUE_Y = 15.10                                        # the round tops of the two tongues of rock between the streams
# A stream's way: straight down from the crater, then straight from corner to corner; each corner (x, y, the radius of its bend). None: under the stream's own place in the crater.
LEFT = [(None, 18.50, 2.2), (12.00, 19.90, 5.0), (9.50, 23.90, 0)]
MIDDLE = [(None, 16.90, 3.0), (18.55, 19.85, 0)]
RIGHT = [(None, 16.30, 2.0), (22.25, 19.50, 3.5), (22.40, 22.20, 0)]      # ... as far as the FORK, where it parts into two arms
SHORT_ARM = [(21.30, 23.15, 0)]
LONG_ARM = [(25.00, 22.75, 2.4), (26.55, 25.15, 0)]
FORK_BENDS = (1.2, 1.5)                                 # how round the short and the long arm leave the stream

# THE SMOKE: round puffs (x, y, radius). Between two neighbours the edge turns the other way, with the radius that stands behind the first of them.
END_PUFF = (4.35, 2.85, 2.28)
OVER = [(END_PUFF, 3.0), ((9.35, 2.85, 2.35), 0.50), ((14.00, 5.70, 2.20), 2.5), ((19.60, 7.90, 1.65), None)]                    # from the left end to the one over the crater
UNDER = [((17.00, 5.60, 3.40), 0.25), ((14.00, 8.45, 1.20), 0.30), ((11.30, 6.65, 1.95), 1.2), ((8.30, 6.35, 2.00), 0.7), (END_PUFF, None)]   # and back under it
NECK_Y, NECK = 13.20, (14.95, 20.20)                    # where the smoke stands over the crater: its foot's height, left and right end
RIGHT_EDGE = ((21.25, 11.30), (-0.15, 10.60))           # the handles of the neck's right edge, from the last puff down to the crater; the second one's x counted from the foot's end
LEFT_EDGE = ((0.25, 11.30), 2.3)                        # ... and of its left edge up to the hook: the first handle, likewise, and the length of the second
HOOK_AT, HOOK_ROUND, HOOK_TURN = 5, 0.25, 29            # the dark hook between the neck and the puffs: where on the first puff of UNDER, how round, and how the neck's edge comes in


def n(*values) -> str: return " ".join(f"{v:.2f}" for v in values)


def aim(degrees): return sin(radians(degrees)), cos(radians(degrees))


def way(corners) -> str:
    """Straight from corner to corner (x, y, radius), each corner rounded with its radius."""
    out = [f"M{n(*corners[0][:2])}"]
    for (ax, ay, _), (bx, by, r), (cx, cy, _) in zip(corners, corners[1:], corners[2:]):
        (ux, uy), (vx, vy) = ((bx - ax) / hypot(bx - ax, by - ay), (by - ay) / hypot(bx - ax, by - ay)), ((cx - bx) / hypot(cx - bx, cy - by), (cy - by) / hypot(cx - bx, cy - by))
        turn = atan2(ux * vy - uy * vx, ux * vx + uy * vy)
        reach = r * abs(tan(turn / 2))
        out.append(f"L{n(bx - ux * reach, by - uy * reach)}A{n(r, r)} 0 0 {int(turn > 0)} {n(bx + vx * reach, by + vy * reach)}")
    return "".join(out) + f"L{n(*corners[-1][:2])}"


def hollow(a, b, r):
    """The two points where a hollow of radius r touches the puffs a and b, on the left of the way from a to b (y downwards)."""
    (ax, ay, ar), (bx, by, br) = a, b
    far = hypot(bx - ax, by - ay)
    along = (far * far + (ar + r) ** 2 - (br + r) ** 2) / (2 * far)
    out = ((ar + r) ** 2 - along ** 2) ** 0.5
    ux, uy = (bx - ax) / far, (by - ay) / far
    x, y = ax + ux * along + uy * out, ay + uy * along - ux * out
    return (ax + (x - ax) * ar / (ar + r), ay + (y - ay) * ar / (ar + r)), (bx + (x - bx) * br / (br + r), by + (y - by) * br / (br + r))


def arc(puff, start, end) -> str:
    """Clockwise round a puff from start to end."""
    x, y, r = puff
    turn = (atan2(end[1] - y, end[0] - x) - atan2(start[1] - y, start[0] - x)) % tau
    return f"A{n(r, r)} 0 {int(turn > tau / 2)} 1 {n(*end)}"


def billows(puffs, start):
    """The edge along a row of puffs, clockwise, from `start` on the first one; gives the path and the point where the last puff is reached."""
    out, last = [], start
    for (a, r), (b, _) in zip(puffs, puffs[1:]):
        p, q = hollow(a, b, r)
        out.append(arc(a, last, p) + f"A{n(r, r)} 0 0 0 {n(*q)}")
        last = q
    return "".join(out), last


def smoke(neck) -> str:
    begin = (END_PUFF[0] - END_PUFF[2], END_PUFF[1])
    over, reached = billows(OVER, begin)
    last = OVER[-1][0]
    right = (last[0] + last[2], last[1])
    # the hook: a small round between the neck's left edge and the first puff of the under side
    fx, fy, fr = UNDER[0][0]
    hx, hy = aim(HOOK_AT)
    touch = (fx + hx * fr, fy + hy * fr)
    tx, ty = aim(HOOK_TURN)
    enter = (fx + hx * (fr + HOOK_ROUND) + tx * HOOK_ROUND, fy + hy * (fr + HOOK_ROUND) + ty * HOOK_ROUND)
    under, reached_under = billows(UNDER, touch)
    return (f"M{n(*begin)}" + over + arc(last, reached, right)
            + f"C{n(*RIGHT_EDGE[0], neck[1] + RIGHT_EDGE[1][0], RIGHT_EDGE[1][1], neck[1], NECK_Y)}L{n(neck[0], NECK_Y)}"
            + f"C{n(neck[0] + LEFT_EDGE[0][0], LEFT_EDGE[0][1], enter[0] - ty * LEFT_EDGE[1], enter[1] + tx * LEFT_EDGE[1], *enter)}"
            + f"A{n(HOOK_ROUND, HOOK_ROUND)} 0 0 0 {n(*touch)}" + under + arc(END_PUFF, reached_under, begin) + "Z")


def mountain() -> str:
    return (f"M{n(AXIS - LIP_HALF, LIP_Y)}Q{n(AXIS - BEND_HALF, (LIP_Y + FOOT_Y) / 2, AXIS - FOOT_HALF, FOOT_Y)}"
            f"L{n(AXIS + FOOT_HALF, FOOT_Y)}Q{n(AXIS + BEND_HALF, (LIP_Y + FOOT_Y) / 2, AXIS + LIP_HALF, LIP_Y)}Z")


def lava(shift: float, crater_half: float) -> str:
    middle = AXIS + shift
    tops = [middle - crater_half + STREAM / 2, middle, middle + crater_half - STREAM / 2]
    tongue = (tops[1] - tops[0] - STREAM) / 2                                    # a tongue's half width, and the radius of its round top
    # the crater's dark begins above the lips, so that no hair of the mountain's upper edge is left
    crater = f'<rect x="{middle - crater_half:.2f}" y="{LIP_Y - 2:.2f}" width="{2 * crater_half:.2f}" height="{TONGUE_Y + tongue - LIP_Y + 2:.2f}" fill="#000"/>'
    tongues = "".join(f'<circle cx="{(a + b) / 2:.2f}" cy="{TONGUE_Y + tongue:.2f}" r="{tongue:.2f}" fill="#fff"/>' for a, b in zip(tops, tops[1:]))
    under = lambda x, corners: [(x, LIP_Y, 0)] + [(x if cx is None else cx, cy, r) for cx, cy, r in corners]
    trunk = under(tops[2], RIGHT)
    fork = lambda r: [trunk[-1][:2] + (r,)]
    half = [((trunk[-2][0] + trunk[-1][0]) / 2, (trunk[-2][1] + trunk[-1][1]) / 2, 0)]     # the long arm's line begins half way down the stream's last straight piece
    ways = [way(under(tops[0], LEFT)), way(under(tops[1], MIDDLE)), way(trunk[:-1] + fork(FORK_BENDS[0]) + SHORT_ARM), way(half + fork(FORK_BENDS[1]) + LONG_ARM)]
    streams = "".join(f'<path d="{d}" fill="none" stroke="#000" stroke-width="{STREAM}" stroke-linecap="round" stroke-linejoin="round"/>' for d in ways)
    return f"{crater}\n{tongues}\n{streams}"


def draw(name: str, shift: float = 0.0, crater_half: float = CRATER_HALF, neck=NECK, box: bool = False) -> None:
    # White in the mask is full strength; the lava is taken out of the mountain, the smoke stands above it.
    cut = ' clip-path="url(#box)"' if box else ""
    clip = '<clipPath id="box"><rect x="2" y="2" width="28" height="28"/></clipPath>\n' if box else ""
    parts = f'<g{cut}>\n<path d="{mountain()}" fill="#fff"/>\n{lava(shift, crater_half)}\n<path d="{smoke(neck)}" fill="#fff"/>\n</g>'
    mask = f'<mask id="strength" maskUnits="userSpaceOnUse" x="0" y="0" width="32" height="32">\n{parts}\n</mask>'
    (HERE.parent / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="512" height="512">\n<defs>{clip}{mask}</defs>\n'
                                      f'<rect width="32" height="32" fill="currentColor" mask="url(#strength)"/>\n</svg>\n')


if __name__ == "__main__":
    draw("lava-gun")
    draw("lava-gun-as-the-game", *AS_THE_GAME, box=True)
