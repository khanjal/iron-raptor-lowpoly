"""Things for the squares and river banks of a city, far pieces: a long bench with plants, a taxi stand, a clock, a round flower bed, two fountains, a rider of bronze, a water bus pier, a book stall, a houseboat.

Run:  blender --python art/scripts/city_squares.py
Sizes and parts are in docs/assets/briefs/city-squares.md. Front -Y, origin in the middle on the ground, or at the waterline; one mesh each, nothing moves.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from park_kit import BLUE, GREY, LEAF, RED, SIDES, STONE, WATER, WHITE, WOOD, YELLOW, bench, box, lump, pair, plate

PIECES, piece = lib.registry()
DARK, STEEL, GLASS, BLACK, CASE, GRASS, FOAM, LIT = "metal_dark", "metal_galv", "glass", "black", "office_dark", "grass", "porcelain", "glow_warm"
PANE, CREAM = "curtain_dark", "cream"


def turned(pts, a):
    """Points in the plane, turned by `a` round the origin."""
    return [(x * cos(a) - y * sin(a), x * sin(a) + y * cos(a)) for x, y in pts]


# ===== Squares ======================================================================================================

@piece("StoneBench")
def stone_bench():
    """A low block of stone 6 m long with a bed of grasses and small shrubs along its middle, and wooden seats on both long sides."""
    p = lib.Prop("GR_StoneBenchFar_01")
    half, deep = 3.0, 0.75
    box(p, CASE, (-half + 0.1, half - 0.1), (-deep + 0.1, deep - 0.1), (0.0, 0.11))
    lib.frame(p, STONE, lib.counter_clockwise([(-half, -deep), (half, -deep), (half, deep), (-half, deep)]),
              [(-half + 0.5, -0.22), (half - 0.5, -0.22), (half - 0.5, 0.22), (-half + 0.5, 0.22)], 0.1, 0.45)
    box(p, "dirt", (-half + 0.45, half - 0.45), (-0.26, 0.26), (0.11, 0.4))
    for s in SIDES:
        for x in (-1.55, 1.55):
            box(p, WOOD, (x - 1.15, x + 1.15), pair(s, 0.28, deep - 0.06), (0.44, 0.49))
    for k in range(7):
        x = -2.1 + 0.7 * k
        lump(p, (LEAF, GRASS, "pine")[k % 3], (x, 0.0, 0.56), 0.3, 0.2 + 0.06 * (k % 2), k, n=5)
    return p


@piece("TaxiStand")
def taxi_stand():
    """A roof 12 m long over the line for taxis: four posts a little behind its middle, a glass wall behind two benches, a strip of light below, and a tall sign with a lit yellow head."""
    p = lib.Prop("GR_TaxiStandFar_01")
    half, deep, high = 6.0, 1.5, 2.9
    for x in (-4.8, -1.6, 1.6, 4.8):
        lib.rod(p, STEEL, (x, 0.5, 0.0), (x, 0.5, high + 0.03), 0.09, n=6)
        box(p, GREY, (x - 0.2, x + 0.2), (0.3, 0.7), (0.0, 0.05))
        lib.rod(p, STEEL, (x, 0.5, high - 0.45), (x, -0.9, high + 0.03), 0.05, n=4)
    lib.skin(p, WHITE, [[(x, y, z) for y, z in ((-deep, high + 0.05), (0.5, high), (deep, high + 0.05), (deep, high + 0.2), (0.5, high + 0.13), (-deep, high + 0.2))] for x in (-half, half)])
    box(p, "glow_white", (-5.4, 5.4), (-0.3, -0.16), (high - 0.03, high + 0.03))
    for a, b in ((-4.75, -1.65), (1.65, 4.75)):
        box(p, GLASS, (a, b), (0.48, 0.52), (0.25, 2.3))
        for z in (0.2, 2.3):
            box(p, STEEL, (a - 0.05, b + 0.05), (0.46, 0.54), (z, z + 0.07))
        box(p, WOOD, (a + 0.4, b - 0.4), (-0.02, 0.36), (0.42, 0.48))
        for x in (a + 0.6, b - 0.6):
            box(p, DARK, (x - 0.03, x + 0.03), (0.02, 0.34), (0.0, 0.43))
    lib.rod(p, DARK, (half - 0.25, -1.9, 0.0), (half - 0.25, -1.9, 3.6), 0.05, n=5)
    box(p, BLACK, (half - 0.62, half + 0.12), (-1.99, -1.81), (3.45, 4.15))
    for y0, y1 in ((-2.02, -1.98), (-1.82, -1.78)):
        box(p, "glow_amber", (half - 0.56, half + 0.06), (y0, y1), (3.51, 4.09))
    return p


@piece("SquareClock")
def square_clock():
    """A clock with four faces on an iron post: a stepped foot, an eight-sided post with two collars, a case with pale lit faces and a small roof with a ball. All four say ten past ten."""
    p = lib.Prop("GR_SquareClockFar_01")
    lib.lathe(p, STONE, [(0.0, 0.5), (0.2, 0.5), (0.2, 0.42), (0.36, 0.42)], n=8, phase=pi / 8)
    lib.lathe(p, "pine", [(0.34, 0.3), (0.55, 0.3), (0.7, 0.16), (1.3, 0.13), (1.32, 0.17), (1.42, 0.17), (1.44, 0.11), (2.75, 0.085), (2.8, 0.16), (2.9, 0.16), (3.08, 0.3)], n=8)
    half, low = 0.42, 3.05
    box(p, "pine", (-half, half), (-half, half), (low, low + 0.9))
    for z in (low - 0.02, low + 0.84):
        box(p, "gold", (-half - 0.04, half + 0.04), (-half - 0.04, half + 0.04), (z, z + 0.08))
    hands = [(BLACK, turned([(-0.018, -0.05), (0.018, -0.05), (0.012, 0.26), (-0.012, 0.26)], -pi / 3)),
             (BLACK, turned([(-0.024, -0.04), (0.024, -0.04), (0.018, 0.17), (-0.018, 0.17)], 55 * pi / 180))]
    ticks = [(BLACK, turned([(-0.012, 0.28), (0.012, 0.28), (0.012, 0.325), (-0.012, 0.325)], pi * k / 6)) for k in range(12)]
    for k in range(4):
        a = pi * k / 2
        out, along = (sin(a), -cos(a)), (cos(a), sin(a), 0.0)
        place = inlay.plane((out[0] * (half + 0.03), out[1] * (half + 0.03), low + 0.45), along, (0, 0, 1))
        inlay.slab(p, LIT, inlay.regular(16, 0.35), place, 0.05, ticks + hands)
    lib.skin(p, "pine", [[(x * q, y * q, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, z in ((half + 0.02, low + 0.9), (0.18, low + 1.15), (0.05, low + 1.24))])
    lib.lathe(p, "gold", [(low + 1.21, 0.03), (low + 1.28, 0.09), (low + 1.35, 0.03)], n=6)
    return p


@piece("FlowerRound")
def flower_round():
    """A round flower bed 8 m across: a low stone edge, rings of red, white and yellow flowers in low green, and a clipped cone of green in the middle."""
    p = lib.Prop("GR_FlowerRoundFar_01")
    lib.frame(p, STONE, lib.circle(16, 4.0), lib.circle(16, 3.72), 0.0, 0.38)
    lib.lathe(p, GRASS, [(0.0, 3.75), (0.26, 3.75), (0.55, 1.2)], n=16)
    for r, n, colour, z in ((3.25, 20, RED, 0.34), (2.55, 16, WHITE, 0.42), (1.85, 12, YELLOW, 0.5)):
        for k in range(n):
            a = 2 * pi * (k + 0.5) / n
            lib.lathe(p, colour, [(z - 0.1, 0.34), (z + 0.1, 0.3), (z + 0.18, 0.1)], centre=(r * cos(a), r * sin(a)), n=5, phase=k)
    lib.lathe(p, "pine", [(0.4, 0.75), (0.75, 0.85), (2.5, 0.12)], n=8)
    return p


@piece("JetFountain")
def jet_fountain():
    """Water out of the pavement: a dark wet square 8 m wide with a pale edge and five rows of five jets, highest in the middle; people can walk through."""
    p = lib.Prop("GR_JetFountainFar_01")
    half = 4.0
    wet = [(CASE, inlay.rect(-half + 0.4, -half + 0.4, half - 0.4, half - 0.4))]
    plate(p, STONE, (half, half), wet)
    for i in range(5):
        for k in range(5):
            x, y = -2.8 + 1.4 * i, -2.8 + 1.4 * k
            high = 2.6 - 0.45 * (abs(i - 2) + abs(k - 2))
            lib.lathe(p, STEEL, [(0.04, 0.17), (0.065, 0.17)], centre=(x, y), n=6)
            lib.lathe(p, FOAM, [(0.06, 0.04), (high * 0.75, 0.08), (high, 0.02)], centre=(x, y), n=5, phase=i + k)
            lib.lathe(p, WATER, [(0.055, 0.34), (0.085, 0.12)], centre=(x, y), n=6)
    return p


@piece("BowlFountain")
def bowl_fountain():
    """A square basin 8 m wide with one wide shallow bowl on a thick stem; the water runs over the bowl's rim all round, and four low jets rise from the corners."""
    p = lib.Prop("GR_BowlFountainFar_01")
    half = 4.0
    lib.frame(p, STONE, inlay.rect(-half, -half, half, half), inlay.rect(-half + 0.45, -half + 0.45, half - 0.45, half - 0.45), 0.0, 0.55)
    box(p, WATER, (-half + 0.4, half - 0.4), (-half + 0.4, half - 0.4), (0.0, 0.38))
    lib.lathe(p, STONE, [(0.3, 0.9), (0.55, 0.9), (0.7, 0.5), (1.25, 0.42), (1.5, 1.2), (1.85, 2.2), (2.0, 2.25), (1.9, 2.05)], n=14)
    lib.lathe(p, WATER, [(1.8, 2.1), (1.96, 2.1)], n=14)
    line = [(2.26, 1.95), (2.36, 1.3), (2.42, 0.36), (2.38, 0.36), (2.32, 1.3), (2.2, 1.95)]
    for k in range(18):                                                        # the falling water, in narrow sheets with gaps
        a = 2 * pi * k / 18
        lib.skin(p, FOAM if k % 3 else WATER, [[(r * cos(a + d), r * sin(a + d), z) for r, z in line] for d in (-0.1, 0.1)])
    lib.lathe(p, FOAM, [(1.9, 0.5), (2.15, 0.25), (2.7, 0.14), (2.95, 0.03)], n=7)
    for x in SIDES:
        for y in SIDES:
            lib.lathe(p, FOAM, [(0.35, 0.28), (0.5, 0.12), (1.3, 0.09), (1.5, 0.02)], centre=(2.9 * x, 2.9 * y), n=5)
    return p


@piece("RiderStatue")
def rider_statue():
    """A rider of bronze on a walking horse, nobody in particular: bare head, a long cloak, both hands at the reins; on a stone block with two steps and a blank plate."""
    p = lib.Prop("GR_RiderStatueFar_01")
    metal, top = "fabric_brown", 3.2
    for x, y, a, b in ((2.0, 3.1, 0.0, 0.25), (1.65, 2.75, 0.24, 0.5), (1.2, 2.3, 0.49, 0.85), (1.05, 2.15, 0.84, 2.9), (1.25, 2.35, 2.89, top)):
        box(p, STONE, (-x, x), (-y, y), (a, b))
    box(p, metal, (-0.6, 0.6), (-2.19, -2.14), (1.5, 2.3))
    box(p, metal, (-0.85, 0.85), (-1.95, 1.95), (top - 0.01, top + 0.1))
    z = top + 0.1
    lib.tube(p, metal, "y", [(t, u, v, 0.0, z + h) for t, u, v, h in ((-1.02, 0.18, 0.28, 1.72), (-0.8, 0.34, 0.45, 1.62), (-0.2, 0.37, 0.44, 1.55), (0.5, 0.36, 0.43, 1.6), (0.88, 0.34, 0.42, 1.68), (1.12, 0.14, 0.2, 1.72))], n=8)
    for bone in (((-0.72, 1.62, 0.24, 0.52, 0.5), (-1.0, 2.1, 0.17, 0.36, 0.5), (-1.22, 2.52, 0.12, 0.22, 0.35)),          # the neck, then the head
                 ((-1.04, 2.68, 0.09, 0.12, 2.3), (-1.24, 2.5, 0.13, 0.22, 2.3), (-1.48, 2.24, 0.085, 0.14, 2.3), (-1.66, 2.02, 0.08, 0.11, 2.3), (-1.72, 1.95, 0.05, 0.07, 2.3))):
        lib.skin(p, metal, [[(u * cos(a), y + v * cos(lean) * sin(a), z + h + v * sin(lean) * sin(a)) for a in (2 * pi * k / 6 for k in range(6))] for y, h, u, v, lean in bone])
    for s in SIDES:
        lib.skin(p, metal, [[(s * 0.07 + d, y, z + h) for y, h in ((-1.02, 2.66), (-1.16, 2.62), (-1.07, 2.92))] for d in (-0.02, 0.02)])
    lib.skin(p, metal, [[(d, y, z + h) for y, h in ((-0.7, 1.95), (-1.05, 2.35), (-1.1, 2.72), (-0.95, 2.72), (-0.72, 2.45), (-0.4, 2.02))] for d in (-0.05, 0.05)])
    legs = (((-0.2, -0.75, 1.5), (-0.2, -0.78, 0.78), (-0.2, -0.72, 0.16), (-0.2, -0.8, 0.0)),               # standing
            ((0.2, -0.8, 1.5), (0.2, -1.22, 1.08), (0.2, -1.08, 0.55), (0.2, -1.2, 0.42)),                   # the front leg on its left is lifted
            ((-0.2, 0.85, 1.5), (-0.2, 1.02, 0.8), (-0.2, 1.2, 0.16), (-0.2, 1.1, 0.0)), ((0.2, 0.8, 1.5), (0.2, 0.72, 0.8), (0.2, 0.72, 0.16), (0.2, 0.62, 0.0)))
    for leg in legs:
        lib.sweep(p, metal, [(x, y, z + h - (0.01 if h < 0.001 else 0.0)) for x, y, h in leg], [0.25, 0.12, 0.075, 0.11], n=6)
    lib.sweep(p, metal, [(0, 1.05, z + 1.9), (0, 1.3, z + 1.8), (0, 1.38, z + 1.2), (0, 1.3, z + 0.6)], [0.08, 0.12, 0.13, 0.04], n=5)
    lib.skin(p, metal, [[(u * cos(a), y + v * sin(a), z + h) for a in (2 * pi * k / 8 for k in range(8))] for u, v, y, h in ((0.3, 0.3, 0.05, 1.85), (0.24, 0.2, 0.05, 2.3), (0.33, 0.2, 0.05, 2.78), (0.12, 0.11, 0.03, 2.95), (0.1, 0.1, 0.0, 3.05))])
    lib.lathe(p, metal, [(z + 2.98, 0.1), (z + 3.1, 0.17), (z + 3.28, 0.17), (z + 3.4, 0.07)], centre=(0.0, -0.01), n=7)
    lib.skin(p, metal, [[(x, y, z + h) for x, y, h in ((-w, a, h), (w, a, h), (w, b, h), (-w, b, h))] for w, a, b, h in ((0.3, 0.08, 0.26, 2.84), (0.4, 0.12, 0.5, 2.36), (0.47, 0.12, 0.84, 2.17), (0.53, 0.1, 1.0, 1.5))])
    for s in SIDES:
        lib.sweep(p, metal, [(s * 0.18, 0.0, z + 1.95), (s * 0.46, -0.28, z + 1.5), (s * 0.45, -0.12, z + 0.95), (s * 0.45, -0.38, z + 0.85)], [0.15, 0.13, 0.08, 0.06], n=5)
        lib.sweep(p, metal, [(s * 0.33, 0.04, z + 2.7), (s * 0.38, -0.08, z + 2.35), (s * 0.08, -0.48, z + 2.2)], [0.1, 0.085, 0.055], n=5)
        lib.sweep(p, metal, [(s * 0.06, -0.48, z + 2.2), (s * 0.27, -0.85, z + 2.22), (s * 0.2, -1.25, z + 2.2), (s * 0.07, -1.64, z + 2.03)], 0.02, n=3)
    return p


# ===== River banks ==================================================================================================

def rail(p, points, high=1.05):
    """A railing of two bars on posts at every point of the path."""
    for h in (0.55, high):
        lib.sweep(p, DARK, [(x, y, z + h) for x, y, z in points], 0.03, n=3)
    for x, y, z in points:
        lib.rod(p, DARK, (x, y, z - 0.03), (x, y, z + high), 0.035, n=3)


def pier(name, quay):
    """A pier for water buses: a float 30 m long held by four piles, with a glass shelter, a ticket hut and a lit sign, and a walkway that climbs `quay` m above the water along the quay wall, which is at its back edge, to a landing."""
    p = lib.Prop(name)
    half, front, deep, deck = 15.0, -4.0, 1.4, 0.7
    a, b, y0, y1 = -12.5, 10.5, 2.1, 3.8                                       # the walkway, from the float's back up to the landing
    box(p, CASE, (-half, half), (front, deep), (0.0, deck - 0.1))
    box(p, WOOD, (-half, half), (front, deep), (deck - 0.1, deck))
    for k in range(7):                                                         # buffers along the river side
        x = -12.0 + 4.0 * k
        box(p, BLACK, (x - 0.15, x + 0.15), (front - 0.12, front + 0.02), (0.1, deck - 0.02))
    for x in (-half + 0.6, half - 0.6):
        for y in (front + 0.6, deep - 0.5):
            lib.rod(p, DARK, (x, y, 0.0), (x, y, 4.2), 0.28, n=7)
            lib.lathe(p, WHITE, [(4.18, 0.3), (4.5, 0.06)], centre=(x, y), n=7)
    rail(p, [(-half + 0.15, deep - 0.1, deck), (-half + 0.15, -1.3, deck), (-half + 0.15, front + 0.15, deck), (-9.0, front + 0.15, deck), (-4.0, front + 0.15, deck)])      # gaps where the boats stop
    rail(p, [(4.0, front + 0.15, deck), (9.0, front + 0.15, deck), (half - 0.15, front + 0.15, deck), (half - 0.15, -1.3, deck),
             *((x, deep - 0.1, deck) for x in (half - 0.15, 11.2, 7.5, 3.9, 0.2, -3.5, -7.1, -9.5)), (a + 0.45, deep - 0.1, deck), (a + 0.45, y0 + 0.05, deck)])
    for x in (-7.0, -3.4, 0.2, 3.8):                                          # the shelter
        for y in (-1.9, 0.9):
            lib.rod(p, WHITE, (x, y, deck - 0.02), (x, y, deck + 2.75), 0.06, n=4)
    box(p, GLASS, (-7.0, 3.8), (0.88, 0.92), (deck + 0.1, deck + 2.5))
    for x in (-7.0, 3.8):
        box(p, GLASS, (x - 0.02, x + 0.02), (-1.0, 0.9), (deck + 0.1, deck + 2.5))
    lib.skin(p, BLUE, [[(x, y, deck + h) for y, h in ((-2.5, 2.7), (1.2, 2.7), (1.2, 2.85), (-0.5, 3.15), (-2.5, 2.85))] for x in (-7.5, 4.3)])
    for x in (-5.2, -1.6, 2.0):
        bench(p, (x, 0.5), foot=deck)
    box(p, WHITE, (7.0, 10.0), (-1.3, 0.9), (deck - 0.02, deck + 2.5))         # the ticket hut, its window to the river
    box(p, BLUE, (6.8, 10.2), (-1.7, 1.1), (deck + 2.48, deck + 2.68))
    box(p, PANE, (7.4, 9.0), (-1.34, -1.26), (deck + 1.05, deck + 2.1))
    box(p, GREY, (7.3, 9.1), (-1.6, -1.28), (deck + 0.95, deck + 1.05))
    box(p, CASE, (6.95, 7.02), (-0.5, 0.4), (deck, deck + 2.05))
    box(p, GREY, (5.1, 5.8), (-0.1, 0.25), (deck - 0.02, deck + 1.6))          # a ticket machine
    box(p, LIT, (5.2, 5.7), (-0.13, -0.08), (deck + 1.0, deck + 1.4))
    lib.rod(p, DARK, (11.6, -2.9, deck - 0.02), (11.6, -2.9, deck + 3.9), 0.06, n=5)
    box(p, BLUE, (11.0, 12.2), (-2.98, -2.82), (deck + 3.3, deck + 4.1))
    for c, d in ((-3.0, -2.95), (-2.85, -2.8)):
        box(p, LIT, (11.1, 12.1), (c, d), (deck + 3.5, deck + 4.0))
    box(p, WOOD, (a - 2.0, a + 0.5), (deep - 0.02, y1 + 0.06), (deck - 0.25, deck - 0.004))
    box(p, CASE, (a - 1.9, a + 0.3), (deep - 0.02, y1 - 0.1), (0.0, deck - 0.24))

    rail(p, [(a - 0.1, y1 - 0.05, deck), (a - 1.9, y1 - 0.05, deck), (-half + 0.15, deep - 0.1, deck)])

    def climb(x):
        return deck + (quay - deck) * (x - a) / (b - a)
    lib.skin(p, GREY, [[(x, y, climb(x) + h) for x, h in ((a, -0.01), (a, -0.24), (b, -0.24), (b, -0.01))] for y in (y0, y1)])
    for y in (y0 + 0.05, y1 - 0.05):
        stops = [a + (b - a) * k / 8 for k in range(9)]
        rail(p, [(x, y, climb(x)) for x in stops])
        for x0, x1 in zip(stops, stops[1:]):
            lib.rod(p, DARK, (x0, y, climb(x0)), (x1, y, climb(x1) + 1.05), 0.025, n=3)
    box(p, GREY, (b - 0.02, half), (y0 - 0.4, 4.0), (quay - 0.25, quay))
    for x in (b + 0.6, half - 0.5):
        lib.rod(p, DARK, (x, 2.5, 0.0), (x, 2.5, quay - 0.2), 0.22, n=6)
    rail(p, [(b + 0.05, y0 + 0.05, quay), (b + 0.05, y0 - 0.35, quay), (12.7, y0 - 0.35, quay), (half - 0.05, y0 - 0.35, quay), (half - 0.05, 3.9, quay)])
    return p


@piece("WaterBusPier")
def water_bus_pier():
    """For a quay 6 m above the water."""
    return pier("GR_WaterBusPierFar_01", 6.0)


@piece("WaterBusPierHigh")
def water_bus_pier_high():
    """For a quay 7 m above the water."""
    return pier("GR_WaterBusPierFar_02", 7.0)


@piece("WaterBusPierLow")
def water_bus_pier_low():
    """For a quay 4.5 m above the water."""
    return pier("GR_WaterBusPierFar_03", 4.5)


@piece("BookStall")
def book_stall():
    """A book dealer's box that sits on the wall along a river: 2 m long, deep green, its lid held up by two struts, books in rows with their backs up, and prints that hang from the lid. Its origin is on top of the wall."""
    p = lib.Prop("GR_BookStallFar_01")
    half, front, back, low, high = 1.0, -0.5, 0.25, 0.35, 0.6
    green = "pine"
    box(p, green, (-half, half), (front, back), (0.0, 0.05))
    for s in SIDES:
        lib.skin(p, green, [[(x, y, z) for y, z in ((front, 0.04), (back, 0.04), (back, high), (front, low))] for x in pair(s, half - 0.04, half)])
        lib.rod(p, DARK, (s * 0.94, front + 0.05, low), (s * 0.94, -0.15, 1.2), 0.015, n=3)
        lib.sweep(p, DARK, [(s * 0.7, -0.44, 0.01), (s * 0.7, -0.2, -0.24), (s * 0.7, -0.2, 0.01)], 0.025, n=4)     # a bracket against the wall
    box(p, green, (-half, half), (front, front + 0.04), (0.04, low))
    box(p, green, (-half, half), (back - 0.04, back), (0.04, high))
    lib.skin(p, green, [[(x, y, z) for y, z in ((0.25, 0.58), (-0.215, 1.243), (-0.174, 1.272), (0.291, 0.609))] for x in (-half - 0.02, half + 0.02)])      # as long as the box is deep
    books = ("book_red", CREAM, "book_blue", "book_green", "golden", "paper", "fabric_brown")
    for row, (y, z) in enumerate(((-0.34, 0.33), (-0.12, 0.42), (0.1, 0.52))):
        x, k = -half + 0.05, row * 2
        while x < half - 0.12:
            wide = 0.07 + 0.03 * ((k * 5) % 4)
            box(p, books[(k * 3 + row) % 7], (x, x + wide), (y - 0.08, y + 0.08), (0.04, z + 0.02 * (k % 3)))
            x, k = x + wide + 0.006, k + 1
    for x, colour in ((-0.6, CREAM), (-0.2, "paper"), (0.2, "egg_blue"), (0.6, CREAM)):
        lib.skin(p, colour, [[(x + d, -0.19 + t, z) for d, t in ((-0.14, 0.0), (0.14, 0.0), (0.14, 0.012), (-0.14, 0.012))] for z in (0.86, 1.24)])
        box(p, (RED, BLUE, GRASS, WOOD)[round(x * 2.5 + 1.5)], (x - 0.09, x + 0.09), (-0.196, -0.186), (0.94, 1.14))
    return p


def terrace(p, y, floor):
    """A table with two chairs under a sunshade."""
    lib.rod(p, DARK, (0.0, y, floor), (0.0, y, floor + 2.3), 0.035, n=4)
    lib.lathe(p, RED, [(floor + 1.85, 1.35), (floor + 1.89, 1.35), (floor + 2.35, 0.04)], centre=(0.0, y), n=8)
    lib.lathe(p, WHITE, [(floor + 0.68, 0.55), (floor + 0.73, 0.55)], centre=(0.0, y), n=8)
    lib.lathe(p, WHITE, [(floor - 0.01, 0.25), (floor + 0.05, 0.05), (floor + 0.69, 0.05)], centre=(0.0, y), n=6)
    for s in SIDES:
        x = s * 1.05
        box(p, BLUE, (x - 0.22, x + 0.22), (y - 0.22, y + 0.22), (floor + 0.4, floor + 0.45))
        box(p, BLUE, pair(s, 1.24, 1.28), (y - 0.22, y + 0.22), (floor + 0.4, floor + 0.85))
        for t in SIDES:
            box(p, DARK, (x - 0.2, x + 0.2), sorted((y + t * 0.17, y + t * 0.21)), (floor - 0.01, floor + 0.41))


@piece("Houseboat")
def houseboat():
    """A barge 30 m long that somebody lives on, cut off at the waterline: dark hull with a pale rim, a long low cabin with a row of windows, wheelhouse at the stern, a deck with table, chairs and sunshade, plants and four fenders."""
    p = lib.Prop("GV_HouseboatFar_01")
    rows = ((-15.0, 0.12, 1.75), (-14.2, 1.1, 1.6), (-12.4, 2.05, 1.35), (-10.0, 2.45, 1.2), (11.5, 2.45, 1.2), (13.8, 2.1, 1.3), (15.0, 1.2, 1.4))
    edge = [(-w, y) for y, w, _ in rows] + [(w, y) for y, w, _ in rows[::-1]]
    rim = [(u + (0.06 if u > 0 else -0.06), v) for u, v in edge]
    tops = [z for *_, z in rows] + [z for *_, z in rows[::-1]]
    lib.skin(p, "navy", [[(u, v, 0.0) for u, v in edge], [(u, v, z - 0.25) for (u, v), z in zip(edge, tops)]])
    lib.skin(p, WHITE, [[(u, v, z - 0.25) for (u, v), z in zip(rim, tops)], [(u, v, z) for (u, v), z in zip(rim, tops)]])
    deck, roof = 1.1, 2.55
    lib.skin(p, WOOD, [[(x, y, z) for x, y in ((-1.6, -11.8), (1.6, -11.8), (2.2, -10.0), (2.2, 11.5), (1.8, 12.9), (-1.8, 12.9), (-2.2, 11.5), (-2.2, -10.0))] for z in (1.0, 1.37)])
    box(p, WHITE, (-1.9, 1.9), (-5.5, 8.0), (deck, roof))
    box(p, GREY, (-2.05, 2.05), (-5.7, 8.1), (roof - 0.02, roof + 0.12))
    for s in SIDES:
        for k in range(7):
            y = -4.4 + 1.8 * k
            box(p, "navy", pair(s, 1.88, 1.94), (y - 0.56, y + 0.56), (1.62, 2.34))
            box(p, PANE, pair(s, 1.9, 1.97), (y - 0.48, y + 0.48), (1.7, 2.26))
    box(p, WOOD, (-0.45, 0.45), (-5.56, -5.48), (1.36, 2.45))
    box(p, WHITE, (-1.5, 1.5), (8.6, 11.2), (deck, 3.4))                        # the wheelhouse
    box(p, "navy", (-1.7, 1.7), (8.4, 11.4), (3.38, 3.52))
    for lo, hi in (((-1.25, 8.56), (1.25, 8.63)), ((-1.25, 11.17), (1.25, 11.24)), ((-1.54, 9.7), (-1.47, 10.9)), ((1.47, 9.7), (1.54, 10.9))):
        box(p, PANE, (lo[0], hi[0]), (lo[1], hi[1]), (2.4, 3.2))
    lib.lathe(p, BLACK, [(roof + 0.1, 0.13), (roof + 0.95, 0.13), (roof + 0.95, 0.2), (roof + 1.05, 0.05)], centre=(-1.0, 5.5), n=6)
    for k, colour in enumerate((RED, LEAF, YELLOW, GRASS)):                    # boxes of plants on the roof
        y = -4.6 + 1.5 * k
        box(p, WOOD, (0.9, 1.5), (y - 0.5, y + 0.5), (roof + 0.11, roof + 0.4))
        lump(p, colour, (1.2, y, roof + 0.5), 0.42, 0.22, k, n=5)
    for x in (-1.2, -0.1):                                                     # two solar panels
        box(p, CASE, (x - 0.5, x + 0.5), (0.4, 2.1), (roof + 0.11, roof + 0.2))
    terrace(p, -8.2, 1.36)
    for s in SIDES:
        box(p, WOOD, pair(s, 1.48, 1.55), (8.75, 9.5), (1.36, 3.15))            # the doors of the wheelhouse
        for y in (-3.0, 5.0):
            lib.rod(p, BLACK, (s * 2.58, y, 0.25), (s * 2.58, y, 0.95), 0.13, n=6)
            lib.rod(p, WHITE, (s * 2.54, y, 0.9), (s * 2.5, y, 1.15), 0.02, n=3)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
