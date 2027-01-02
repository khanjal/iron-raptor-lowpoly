"""Places to play in a city park, far pieces: a climbing tower, swings, a corner for small children, ball courts, a dog run, chess tables.

Run:  blender --python art/scripts/park_play.py
Sizes and parts are in docs/assets/briefs/park.md. Front -Y, origin in the middle on the ground, one mesh each, nothing moves, nobody on them.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from park_kit import BLUE, GREY, LEAF, RED, SIDES, STONE, TEAL, WHITE, WOOD, YELLOW, bench, box, fence, lines, pair, plate

PIECES, piece = lib.registry()
MAT, CHIPS, DARK, SAND, ORANGE = "fabric_blue", "tan", "metal_dark", "straw", "food_orange"
TOP = 0.05                                                                    # the upper side of the ground plates


# ===== For children ===============================================================================================

def tower(p, x, paint, roof):
    """A deck 1.5 m square on four posts, 1.5 m up, and a pointed roof if it has a color for one."""
    high = 3.1 if roof else 2.4
    for s in SIDES:
        for t in SIDES:
            box(p, paint, sorted((x + s * 0.67, x + s * 0.79)), pair(t, 0.67, 0.79), (TOP - 0.01, high))
    box(p, WOOD, (x - 0.75, x + 0.75), (-0.75, 0.75), (1.4, 1.5))
    if roof:
        lib.skin(p, roof, [[(x + a * h, b * h, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for h, z in ((1.0, 3.0), (1.0, 3.1), (0.04, 4.1))])


def guard(p, colour, x, side, gap=0.0):
    """Boards round an open side of a deck, 75 cm high; `gap` m in the middle stay open."""
    spans = [(-0.68, 0.68)] if not gap else [(-0.68, -gap / 2), (gap / 2, 0.68)]
    for a, b in spans:
        if side in "fb":
            box(p, colour, (x + a, x + b), pair(-1 if side == "f" else 1, 0.68, 0.74), (1.49, 2.25))
        else:
            box(p, colour, pair(1, x + (0.68 if side == "r" else -0.74), x + (0.74 if side == "r" else -0.68)), (a, b), (1.49, 2.25))


@piece("PlayTower")
def play_tower():
    """A climbing frame on a soft mat: two decks with a bridge, a roof on one of them, a slide to the front, steps at the back, a climbing wall and a pole."""
    p = lib.Prop("GR_PlayTowerFar_01")
    plate(p, MAT, (5.4, 5.2))
    left, right = -1.9, 1.7
    tower(p, left, LEAF, RED)
    tower(p, right, LEAF, None)
    box(p, WOOD, (left + 0.74, right - 0.74), (-0.45, 0.45), (1.42, 1.5))     # the bridge
    for s in SIDES:
        for z in (1.85, 2.2):
            lib.rod(p, YELLOW, (left + 0.72, s * 0.44, z), (right - 0.72, s * 0.44, z), 0.03, n=3)
        for x in (left + 1.3, right - 1.3):
            lib.rod(p, YELLOW, (x, s * 0.44, 1.45), (x, s * 0.44, 2.22), 0.03, n=3)
    for side, gap in (("l", 0), ("f", 0.6), ("b", 0.66), ("r", 0.9)):
        guard(p, YELLOW, left, side, gap)
    for side, gap in (("b", 0), ("f", 0.7), ("r", 0.9), ("l", 0.9)):
        guard(p, BLUE, right, side, gap)
    chute = [(-0.72, 1.5), (-3.0, 0.38), (-3.5, 0.34)]                       # the slide: its line as (y, z)
    for a, b, low, high in ((-0.27, 0.27, -0.07, 0.0), (-0.31, -0.26, -0.08, 0.2), (0.26, 0.31, -0.08, 0.2)):
        ring = [(y, z + low) for y, z in chute] + [(y, z + high) for y, z in reversed(chute)]
        lib.skin(p, ORANGE, [[(left + x, y, z) for y, z in ring] for x in (a, b)])
    box(p, DARK, (left - 0.05, left + 0.05), (-3.2, -3.1), (TOP - 0.01, 0.32))
    for k in range(5):                                                        # steps at the back
        z = 1.5 - 0.25 * (k + 1)
        box(p, WOOD, (left - 0.3, left + 0.3), (0.76 + 0.24 * k, 1.04 + 0.24 * k), (z - 0.05, z))
    for s in SIDES:
        lib.skin(p, LEAF, [[(left + s * d, y, z) for y, z in ((0.74, 1.24), (2.08, 0.02), (2.26, 0.02), (0.74, 1.46))] for d in (0.29, 0.35)])
        lib.rod(p, YELLOW, (left + s * 0.36, 0.76, 2.2), (left + s * 0.36, 2.14, 0.95), 0.03, n=3)
        lib.rod(p, YELLOW, (left + s * 0.36, 2.13, 0.97), (left + s * 0.36, 2.13, TOP - 0.01), 0.03, n=3)
    lib.skin(p, TEAL, [[(right + x, y, z) for x, z in ((0.74, 1.49), (1.55, TOP - 0.01), (1.67, TOP - 0.01), (0.86, 1.49))] for y in (-0.6, 0.6)])
    slope = (1.49 - TOP) / 0.81
    for k, colour in enumerate((YELLOW, RED, WHITE, RED, YELLOW, WHITE, RED)):   # holds on the climbing wall
        y, z = (-0.35 + 0.35 * (k * 2 % 3), 0.35 + 0.16 * k)
        x = right + 0.86 + (1.49 - z) / slope
        box(p, colour, (x - 0.06, x + 0.07), (y - 0.07, y + 0.07), (z - 0.05, z + 0.05))
    lib.rod(p, YELLOW, (right, -1.2, TOP - 0.01), (right, -1.2, 2.6), 0.03, n=4)
    lib.rod(p, YELLOW, (right - 0.68, -0.72, 2.36), (right, -1.2, 2.56), 0.03, n=3)
    lib.rod(p, YELLOW, (right + 0.68, -0.72, 2.36), (right, -1.2, 2.56), 0.03, n=3)
    return p


def swing(p, x, seat):
    """The two chains of a swing, from the beam down to its seat."""
    for s in SIDES:
        lib.rod(p, GREY, (x + s * 0.2, 0.0, seat), (x + s * 0.2, 0.0, 2.45), 0.018, n=3)


@piece("SwingSet")
def swing_set():
    """Four swings on one frame of two bays, 2.4 m high, on a mat: two with flat seats, two with a closed seat for small children."""
    p = lib.Prop("GR_SwingSetFar_01")
    plate(p, MAT, (4.0, 4.4))
    bay, high = 3.2, 2.45
    lib.rod(p, RED, (-bay - 0.15, 0.0, high), (bay + 0.15, 0.0, high), 0.06, n=5)
    for x in (-bay, 0.0, bay):
        for s in SIDES:
            lib.rod(p, BLUE, (x, s * 1.15, TOP - 0.01), (x, 0.0, high), 0.05, n=4)
        lib.rod(p, BLUE, (x, -0.68, 1.0), (x, 0.68, 1.0), 0.03, n=3)
    for x in (-2.2, -1.0):
        swing(p, x, 0.45)
        box(p, DARK, (x - 0.23, x + 0.23), (-0.1, 0.1), (0.42, 0.46))
    for x in (1.0, 2.2):                                                      # seats closed all round, for small children
        swing(p, x, 0.55)
        box(p, ORANGE, (x - 0.21, x + 0.21), (-0.16, 0.16), (0.5, 0.55))
        for t in SIDES:
            box(p, ORANGE, (x - 0.2, x + 0.2), pair(t, 0.11, 0.16), (0.53, 0.81))
            box(p, ORANGE, sorted((x + t * 0.17, x + t * 0.22)), (-0.16, 0.16), (0.53, 0.81))
    return p


RIDERS = ((RED, (-2.9, -1.9)), (YELLOW, (-1.5, -2.1)))                        # color and place of the two animals on springs


def rider(p, colour, at):
    """A little horse on a spring, looking to the front."""
    x, y = at
    lib.lathe(p, DARK, [(TOP - 0.01, 0.14), (0.2, 0.1), (0.36, 0.14)], centre=at, n=5)
    shape = [(0.38, 0.34), (-0.22, 0.34), (-0.34, 0.55), (-0.56, 0.72), (-0.52, 0.86), (-0.28, 1.0), (-0.12, 0.62), (0.34, 0.6), (0.44, 0.66)]
    lib.skin(p, colour, [[(x + d, y + a, z) for a, z in shape] for d in (-0.09, 0.09)])
    lib.rod(p, DARK, (x - 0.24, y - 0.24, 0.72), (x + 0.24, y - 0.24, 0.72), 0.025, n=3)


@piece("PlayCorner")
def play_corner():
    """A corner for small children on wood chips: a sandbox with a heap of sand and a bucket, a seesaw, two animals on springs, and a roundabout with bars to hold."""
    p = lib.Prop("GR_PlayCornerFar_01")
    plate(p, CHIPS, (4.6, 3.9))
    x0, x1, y0, y1 = 0.6, 4.0, 0.2, 3.4                                       # the sandbox
    for a, b in ((y0, y0 + 0.3), (y1 - 0.3, y1)):
        box(p, WOOD, (x0, x1), (a, b), (TOP - 0.01, 0.35))
    for a, b in ((x0, x0 + 0.3), (x1 - 0.3, x1)):
        box(p, WOOD, (a, b), (y0 + 0.3, y1 - 0.3), (TOP - 0.01, 0.35))
    box(p, SAND, (x0 + 0.3, x1 - 0.3), (y0 + 0.3, y1 - 0.3), (TOP - 0.01, 0.2))
    lib.lathe(p, SAND, [(0.19, 0.6), (0.36, 0.32), (0.44, 0.06)], centre=(2.8, 2.3), n=7)
    lib.lathe(p, RED, [(0.19, 0.1), (0.42, 0.14)], centre=(1.7, 1.3), n=6)
    tip, mid, half = 0.225, (-2.3, 1.9), 1.7                                   # the seesaw, one end down

    def at(out, across, up):
        return (mid[0] + across, mid[1] + out * cos(tip) - up * sin(tip), 0.48 + out * sin(tip) + up * cos(tip))

    def beam(colour, out, across, up):
        lib.skin(p, colour, [[at(a, c, z) for c, z in ((across[0], up[0]), (across[1], up[0]), (across[1], up[1]), (across[0], up[1]))] for a in out])
    beam(YELLOW, (-half, half), (-0.08, 0.08), (-0.05, 0.05))
    for s in SIDES:
        beam(RED, pair(s, half - 0.4, half + 0.03), (-0.16, 0.16), (0.04, 0.09))
        beam(DARK, pair(s, half - 0.62, half - 0.58), (-0.22, 0.22), (0.3, 0.34))
        beam(DARK, pair(s, half - 0.61, half - 0.59), (-0.02, 0.02), (0.04, 0.31))
        lib.skin(p, BLUE, [[(mid[0] + s * d, mid[1] + y, z) for y, z in ((-0.3, TOP - 0.01), (0.3, TOP - 0.01), (0.06, 0.52), (-0.06, 0.52))] for d in (0.08, 0.14)])
    for colour, spot in RIDERS:
        rider(p, colour, spot)
    lib.lathe(p, TEAL, [(0.29, 1.15), (0.37, 1.15)], centre=(2.2, -2.1), n=12)
    lib.lathe(p, DARK, [(TOP - 0.01, 0.3), (0.3, 0.3)], centre=(2.2, -2.1), n=6)
    for k in range(4):
        a = pi * (k + 0.5) / 2
        spots = [(2.2 + r * cos(a), -2.1 + r * sin(a), z) for r, z in ((1.05, 0.36), (1.05, 1.07), (0.12, 1.07), (0.12, 0.36))]
        lib.sweep(p, YELLOW, spots, 0.028, n=3)
    return p


# ===== Ball courts ================================================================================================

def half_ring(y, way, half, reach, drop):
    """The line round one end of a basketball court: straight from the end line, then a bow. drop = how far the middle of the bow is from the end line."""
    low = drop + (reach ** 2 - half ** 2) ** 0.5
    bow = [(-half, low)]
    for k in range(1, 8):
        x = half * cos(pi * (1 - k / 8))
        bow.append((x, drop + (reach ** 2 - x ** 2) ** 0.5))
    shape = [(-half, 0.0), *bow, (half, low), (half, 0.0)]
    return [(x, y + way * v) for x, v in shape]


def hoop(p, s):
    """A basket at one end: a post behind the line, an arm, the board, and a ring with its net at 3.05 m above the court."""
    lib.rod(p, DARK, (0.0, s * 14.45, TOP - 0.01), (0.0, s * 14.45, 3.2), 0.1, n=5)
    lib.rod(p, DARK, (0.0, s * 14.5, 3.15), (0.0, s * 12.82, 3.4), 0.07, n=4)
    box(p, WHITE, (-0.9, 0.9), pair(s, 12.78, 12.84), (2.95, 4.0))
    box(p, ORANGE, (-0.05, 0.05), pair(s, 12.62, 12.79), (3.05, 3.11))
    lib.lathe(p, ORANGE, [(3.08, 0.23), (3.12, 0.23), (3.12, 0.19), (3.08, 0.19)], centre=(0.0, s * 12.42), n=8, wrap=True)
    for k in range(6):
        a, b = pi * k / 3, pi * (k + 1) / 3
        lib.rod(p, WHITE, (0.2 * cos(a), s * 12.42 + 0.2 * sin(a), 3.09), (0.12 * cos(b), s * 12.42 + 0.12 * sin(b), 2.67), 0.014, n=3)


@piece("BasketballCourt")
def basketball_court():
    """A full basketball court behind a fence 3.6 m high: blue with red keys and white lines, a basket at each end, a way in on the right side and a bench."""
    p = lib.Prop("GR_BasketballCourtFar_01")
    wide = 0.12
    marks = lines(WHITE, BLUE, inlay.rect(-7.5, -14.0, 7.5, 14.0), wide)
    for s in SIDES:
        for less, colour in ((0.0, WHITE), (wide, BLUE)):
            marks.append((colour, half_ring(s * (14.0 - wide), -s, 6.6 - less, 6.75 - less, 1.45)))
        for r, colour in ((1.8, WHITE), (1.8 - wide, BLUE)):                   # the bow at the free throw line
            marks.append((colour, [(r * cos(pi * k / 6), s * (8.2 - r * sin(pi * k / 6))) for k in range(7)]))
        for x, y, colour in ((2.45, 5.8, WHITE), (2.45 - wide, 5.8 - wide, RED)):
            low, high = sorted((s * (14.0 - wide), s * (14.0 - y)))
            marks.append((colour, inlay.rect(-x, low, x, high)))
    marks += [(WHITE, inlay.regular(12, 1.8)), (BLUE, inlay.regular(12, 1.8 - wide)), (WHITE, inlay.rect(-7.4, -wide / 2, 7.4, wide / 2))]
    plate(p, GREY, (8.6, 15.1), marks)
    for s in SIDES:
        hoop(p, s)
    x, y = 8.5, 15.0
    fence(p, DARK, [(x, 1.0), (x, y), (-x, y), (-x, -y), (x, -y), (x, -0.4)], 3.6, 3.75, foot=TOP - 0.01)
    lib.rod(p, DARK, (x, -0.4, 2.3), (x, 1.0, 2.3), 0.035, n=3)
    bench(p, (-8.05, 0.0), along=False, way=-1, foot=TOP - 0.01)
    return p


@piece("TennisCourt")
def tennis_court():
    """A tennis court behind a fence 3.6 m high: a green court on a red ground, white lines, a net that sags a little in the middle, a way in on the right side and two benches."""
    p = lib.Prop("GR_TennisCourtFar_01")
    court, ground, wide = "tractor_green", "roof_red", 0.12
    long, double, single, service = 11.885, 5.485, 4.115, 6.4
    marks = lines(WHITE, court, inlay.rect(-double, -long, double, long), wide)
    for s in SIDES:
        x = pair(s, single, single - wide)
        marks.append((WHITE, inlay.rect(x[0], -long + 0.05, x[1], long - 0.05)))
        y = pair(s, service, service - wide)
        marks.append((WHITE, inlay.rect(-single + 0.05, y[0], single - 0.05, y[1])))
    marks.append((WHITE, inlay.rect(-wide / 2, -service + 0.05, wide / 2, service - 0.05)))
    plate(p, ground, (9.1, 18.2), marks)
    post = 6.4
    for s in SIDES:
        lib.rod(p, DARK, (s * post, 0.0, TOP - 0.01), (s * post, 0.0, 1.16), 0.06, n=5)
        for colour, low, high, thick in (("grey_suit", 0.02, 0.0, 0.012), (WHITE, None, 0.02, 0.022)):
            top = [(0.0, TOP + 0.914), (s * (post - 0.02), TOP + 1.07)]
            under = [(u, (z - 0.09) if low is None else TOP + low) for u, z in top]
            ring = [*under, *((u, z + high) for u, z in reversed(top))]
            lib.skin(p, colour, [[(u, d, z) for u, z in ring] for d in (-thick, thick)])
    x, y = 9.0, 18.1
    fence(p, DARK, [(x, 1.0), (x, y), (-x, y), (-x, -y), (x, -y), (x, -0.4)], 3.6, 4.5, foot=TOP - 0.01)
    lib.rod(p, DARK, (x, -0.4, 2.3), (x, 1.0, 2.3), 0.035, n=3)
    for at in (-3.0, 3.0):
        bench(p, (-8.5, at), along=False, way=-1, foot=TOP - 0.01)
    return p


# ===== Dogs, chess ================================================================================================

@piece("DogRun")
def dog_run():
    """A fenced run for dogs on wood chips: two gates one after the other, a ramp to run over, a tunnel, two jumps, a bench, a bin, and a tap with a bowl."""
    p = lib.Prop("GR_DogRunFar_01")
    plate(p, CHIPS, (9.1, 6.1))
    x, y, high, low = 9.0, 6.0, 1.35, TOP - 0.01

    def rail(path, step=2.5):
        fence(p, "black", path, high, step, rails=(0.1, 0.5, 1.0), foot=low)
    rail([(-5.0, -y), (-x, -y), (-x, y), (x, y), (x, -y), (-3.6, -y)], 3.0)
    rail([(-5.4, -y + 0.02), (-5.4, -3.8), (-4.9, -3.8)])
    rail([(-3.6, -3.8), (-3.2, -3.8), (-3.2, -y + 0.02)])
    rail([(-4.97, -y + 0.1), (-4.93, -4.7)], 9.0)                                    # the outer gate, and
    rail([(-3.59, -3.9), (-3.5, -5.05)], 9.0)                                  # the inner one, both open
    peak, run = 1.5, 1.9
    for s in SIDES:
        lib.skin(p, YELLOW if s < 0 else BLUE, [[(3.4 + s * u, v, z) for u, z in ((0.0, peak), (run, low), (run + 0.1, low), (0.0, peak + 0.08))] for v in (1.6, 2.6)])
    lib.lathe(p, RED, [(-1.6, 0.36), (1.6, 0.36), (1.6, 0.31), (-1.6, 0.31)], centre=(-4.0, TOP + 0.325), axis="y", n=8, phase=pi / 8, wrap=True)
    for at in (0.6, 5.6):
        for s in SIDES:
            box(p, WHITE, sorted((at + s * 0.6, at + s * 0.68)), (-2.74, -2.66), (low, 0.95))
        lib.rod(p, RED, (at - 0.62, -2.7, 0.55), (at + 0.62, -2.7, 0.55), 0.035, n=4)
    bench(p, (-0.8, 5.2), foot=TOP - 0.01)
    lib.lathe(p, LEAF, [(low, 0.24), (0.9, 0.27)], centre=(0.8, 5.3), n=7)
    box(p, GREY, (-7.9, -7.75), (4.9, 5.05), (low, 0.95))
    box(p, GREY, (-7.87, -7.78), (4.7, 4.92), (0.8, 0.88))
    lib.lathe(p, GREY, [(low, 0.16), (0.16, 0.22)], centre=(-7.82, 4.66), n=7)
    return p


@piece("ChessTables")
def chess_tables():
    """Two stone tables with a chess board let into the top, each with two stools, on paving."""
    p = lib.Prop("GR_ChessTablesFar_01")
    plate(p, "concrete", (2.6, 1.4))
    for s in SIDES:
        x = s * 1.25
        lib.lathe(p, STONE, [(TOP - 0.01, 0.26), (0.12, 0.26), (0.2, 0.13), (0.72, 0.13)], centre=(x, 0.0), n=6)
        cell = 0.07
        board = [("black", inlay.rect((i - 4) * cell, (j - 4) * cell, (i - 3) * cell, (j - 3) * cell)) for i in range(8) for j in range(8) if not (i + j) % 2]
        marks = [("cream", inlay.rect(-4 * cell, -4 * cell, 4 * cell, 4 * cell)), *board]
        inlay.slab(p, STONE, inlay.rect(-0.42, -0.42, 0.42, 0.42), inlay.plane((x, 0.0, 0.77), (1, 0, 0), (0, 1, 0)), 0.08, marks)
        for t in SIDES:
            lib.lathe(p, STONE, [(TOP - 0.01, 0.16), (0.4, 0.14), (0.41, 0.2), (0.48, 0.2)], centre=(x, t * 0.8), n=6)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
