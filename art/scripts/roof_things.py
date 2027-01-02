"""What stands on a city's flat roofs, far pieces: places for people (a garden, a pool, laundry, a pigeon loft) and machines (a billboard, a greenhouse, a helicopter deck,
cooling towers, dishes). The plain small things are in roof_small.py.

Run:  blender --python art/scripts/roof_things.py
Sizes and parts are in docs/assets/briefs/roofs.md. Front -Y, origin in the middle on the roof, one mesh each, nothing moves, nobody on them.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from park_kit import BLUE, GREY, LEAF, RED, SIDES, WATER, WHITE, WOOD, YELLOW, box, lump, pair, plate

PIECES, piece = lib.registry()
DARK, BLACK, STEEL, CASE, CONCRETE, PLANK, CREAM = "metal_dark", "black", "metal_galv", "office_dark", "concrete", "wood_grey", "cream"
TOP = 0.05                                                                    # the upper side of the floors these things bring with them
FOOT = TOP - 0.01


def planter(p, across, along, colours, high=0.5):
    """A long box of earth with a bush for every color in it."""
    box(p, PLANK, across, along, (FOOT, high))
    (x0, x1), (y0, y1), n = across, along, len(colours)
    for k, colour in enumerate(colours):
        t = (k + 0.5) / n
        at = (x0 + (x1 - x0) * t, (y0 + y1) / 2) if x1 - x0 > y1 - y0 else ((x0 + x1) / 2, y0 + (y1 - y0) * t)
        lump(p, colour, (*at, high + 0.25), min(x1 - x0, y1 - y0) * 0.62, 0.36, k, n=5)


def lounger(p, x, y, colour):
    """A garden bed with its head end up, its foot end to the front."""
    box(p, colour, (x - 0.32, x + 0.32), (y - 0.95, y + 0.4), (0.28, 0.36))
    lib.skin(p, colour, [[(x + d, y + a, z) for a, z in ((0.38, 0.28), (0.95, 0.72), (0.91, 0.79), (0.36, 0.36))] for d in (-0.32, 0.32)])
    for a in (-0.8, 0.34):
        box(p, WHITE, (x - 0.3, x + 0.3), (y + a - 0.03, y + a + 0.03), (FOOT, 0.29))


def parasol(p, x, y, colour):
    """A sunshade on a pole with a heavy foot."""
    box(p, CASE, (x - 0.25, x + 0.25), (y - 0.25, y + 0.25), (FOOT, 0.14))
    lib.rod(p, WHITE, (x, y, 0.1), (x, y, 2.55), 0.03, n=4)
    lib.lathe(p, colour, [(2.1, 1.25), (2.14, 1.25), (2.62, 0.04)], centre=(x, y), n=8)


# ===== Places for people ==========================================================================================

@piece("RoofGarden")
def roof_garden():
    """A garden on a roof: a wooden floor, boxes of plants along three sides, a pergola over a table with two benches, and two garden beds under a sunshade."""
    p = lib.Prop("GB_RoofGardenFar_01")
    plate(p, WOOD, (4.6, 3.6))
    planter(p, (-4.4, 4.4), (2.7, 3.4), (LEAF, "pink", "grass", LEAF, YELLOW, "grass", LEAF))
    planter(p, (-4.4, -3.7), (-3.0, 2.5), ("grass", LEAF, "grape_purple", LEAF))
    planter(p, (3.7, 4.4), (-3.0, 2.5), (LEAF, "grass", RED, "grass"))
    for x in (-3.2, 0.2):
        for y in (-0.4, 2.3):
            box(p, CREAM, (x - 0.06, x + 0.06), (y - 0.06, y + 0.06), (FOOT, 2.4))
    for y in (-0.4, 2.3):
        box(p, CREAM, (-3.5, 0.5), (y - 0.05, y + 0.05), (2.3, 2.45))
    for k in range(7):
        x = -3.3 + 0.6 * k
        box(p, CREAM, (x - 0.04, x + 0.04), (-0.7, 2.6), (2.44, 2.54))
    lump(p, LEAF, (-2.6, 2.0, 2.6), 0.9, 0.3)
    box(p, PLANK, (-2.5, -0.5), (0.6, 1.4), (0.7, 0.76))
    for x in (-2.3, -0.7):
        box(p, PLANK, (x - 0.05, x + 0.05), (0.7, 1.3), (FOOT, 0.71))
    for y in (0.1, 1.9):
        box(p, PLANK, (-2.4, -0.6), (y - 0.17, y + 0.17), (0.4, 0.46))
        for x in (-2.2, -0.8):
            box(p, PLANK, (x - 0.04, x + 0.04), (y - 0.15, y + 0.15), (FOOT, 0.41))
    for x in (1.3, 2.9):
        lounger(p, x, -0.3, WHITE)
    parasol(p, 2.1, 0.4, RED)
    return p


@piece("RoofPool")
def roof_pool():
    """A hotel's pool on a roof: a raised deck with the water let into it, steps up, six garden beds, two sunshades, a bar and a glass railing all round."""
    p = lib.Prop("GB_RoofPoolFar_01")
    half, deep, deck = 8.0, 5.0, 1.0
    x, y = 5.0, 2.2
    hole = inlay.rect(-x, -2.9, x, -2.9 + 2 * y)
    lib.block(p, CREAM, (-half, -deep, 0.0), (half, deep, deck - 0.1))
    inlay.slab(p, WOOD, inlay.rect(-half - 0.04, -deep - 0.04, half + 0.04, deep + 0.04), inlay.plane((0, 0, deck), (1, 0, 0), (0, 1, 0)), 0.12, [(WHITE, inlay.rect(-x - 0.3, -3.2, x + 0.3, 1.8)), (WATER, hole)])
    for s in SIDES:
        box(p, "glass", pair(s, half - 0.1, half - 0.06), (-deep + 0.1, deep - 0.1), (deck - 0.01, deck + 1.1))
    box(p, "glass", (-half + 0.1, half - 0.1), (-deep + 0.06, -deep + 0.1), (deck - 0.01, deck + 1.1))
    for a, b in ((-half + 0.1, -7.65), (-6.35, half - 0.1)):                    # at the back with a gap for the steps
        box(p, "glass", (a, b), (deep - 0.1, deep - 0.06), (deck - 0.01, deck + 1.1))
    for k in range(6):
        x0 = -6.6 + 1.5 * k
        box(p, WHITE, (x0 - 0.33, x0 + 0.33), (2.2, 3.5), (deck + 0.25, deck + 0.34))
        lib.skin(p, WHITE, [[(x0 + d, a, deck + z) for a, z in ((3.48, 0.25), (4.05, 0.72), (4.0, 0.79), (3.46, 0.34))] for d in (-0.33, 0.33)])
        box(p, CASE, (x0 - 0.3, x0 + 0.3), (2.4, 3.4), (deck - 0.01, deck + 0.26))
    for x0 in (-5.85, -2.85):
        lib.rod(p, WHITE, (x0, 3.2, deck - 0.01), (x0, 3.2, deck + 2.5), 0.035, n=4)
        lib.lathe(p, YELLOW, [(deck + 2.05, 1.3), (deck + 2.09, 1.3), (deck + 2.6, 0.04)], centre=(x0, 3.2), n=8)
    box(p, PLANK, (4.2, 7.4), (2.6, 3.2), (deck - 0.01, deck + 1.05))           # the bar: counter, back and roof
    box(p, WHITE, (4.0, 7.6), (2.5, 3.3), (deck + 1.04, deck + 1.1))
    box(p, PLANK, (4.2, 7.4), (4.6, 4.8), (deck - 0.01, deck + 2.5))
    for x0 in (4.3, 7.3):
        box(p, PLANK, (x0 - 0.06, x0 + 0.06), (2.7, 2.82), (deck + 1.09, deck + 2.5))
    box(p, WHITE, (3.9, 7.7), (2.3, 4.9), (deck + 2.48, deck + 2.62))
    for k in range(4):                                                         # steps up from the roof, at the back on the left
        box(p, CREAM, (-7.6, -6.4), (deep + 0.3 * k, deep + 0.3 * (k + 1)), (0.0, deck - 0.2 * (k + 1)))
    for k in range(2):
        lib.sweep(p, STEEL, [(5.3, -1.4 + 0.5 * k, deck - 0.01), (5.3, -1.4 + 0.5 * k, deck + 0.7), (4.75, -1.4 + 0.5 * k, deck + 0.7), (4.75, -1.4 + 0.5 * k, deck)], 0.025, n=3)
    return p


@piece("RoofLaundry")
def roof_laundry():
    """Laundry on a roof: three lines between two frames, hung with sheets, towels and shirts, and a basket."""
    p = lib.Prop("GB_RoofLaundryFar_01")
    half, high = 3.2, 2.1
    for s in SIDES:
        x = s * half
        for y in (-0.9, 0.9):
            lib.rod(p, GREY, (x, y, 0.0), (x, y, high), 0.04, n=4)
        lib.rod(p, GREY, (x, -1.0, high - 0.03), (x, 1.0, high - 0.03), 0.04, n=4)
        box(p, CONCRETE, (x - 0.2, x + 0.2), (-1.15, 1.15), (0.0, 0.14))
    cloth = (((-2.9, -1.1, 1.5, WHITE), (-0.9, 0.9, 1.4, "fabric_blue"), (1.2, 2.8, 1.5, WHITE)),
             ((-2.6, -1.9, 0.9, RED), (-1.7, -1.0, 0.9, YELLOW), (0.0, 1.9, 1.5, "pink"), (2.1, 2.8, 0.9, "trailer_teal")),
             ((-2.8, -0.9, 1.5, "fabric_green"), (-0.6, 0.0, 0.8, WHITE), (0.2, 0.8, 0.8, BLUE), (1.0, 1.6, 0.8, CREAM), (1.9, 2.5, 0.8, WHITE)))
    for y, row in zip((-0.75, 0.0, 0.75), cloth):
        lib.rod(p, BLACK, (-half, y, high), (half, y, high), 0.012, n=3)
        for a, b, low, colour in row:
            lib.skin(p, colour, [[(a, y + d, high + 0.02), (b, y + d, high + 0.02), (b - 0.03, y + d + 0.1, high - low), (a + 0.03, y + d + 0.06, high - low)] for d in (-0.016, 0.016)])
    lib.lathe(p, "straw", [(0.0, 0.26), (0.36, 0.34)], centre=(0.9, -1.35), n=7)
    lib.lathe(p, WHITE, [(0.34, 0.3), (0.46, 0.16)], centre=(0.9, -1.35), n=6)
    return p


@piece("PigeonLoft")
def pigeon_loft():
    """A wooden loft for somebody's racing pigeons: a hut on short legs with a slanted roof, a wire front with two perches, a landing board, and a door at the side."""
    p = lib.Prop("GB_PigeonLoftFar_01")
    half, deep, low = 2.0, 1.1, 0.35
    for s in SIDES:
        for y in (-deep + 0.15, deep - 0.15):
            box(p, PLANK, pair(s, half - 0.25, half - 0.1), (y - 0.08, y + 0.08), (0.0, low + 0.02))
    lib.skin(p, BLUE, [[(x, y, z) for y, z in ((-deep, low), (deep, low), (deep, 2.3), (-deep, 2.75))] for x in (-half, half)])
    lib.skin(p, CASE, [[(x, y, z) for y, z in ((-deep - 0.3, 2.8), (deep + 0.25, 2.25), (deep + 0.25, 2.34), (-deep - 0.3, 2.89))] for x in (-half - 0.2, half + 0.2)])
    for a, b in ((-1.75, -0.1), (0.1, 1.75)):
        box(p, BLACK, (a, b), (-deep - 0.03, -deep + 0.05), (1.25, 2.45))
        for k in range(6):
            x = a + (b - a) * k / 5
            lib.rod(p, STEEL, (x, -deep - 0.04, 1.23), (x, -deep - 0.04, 2.47), 0.02, n=3)
        for z in (1.55, 2.05):
            lib.rod(p, WOOD, (a, -deep - 0.06, z), (b, -deep - 0.06, z), 0.03, n=3)
    box(p, WOOD, (-1.8, 1.8), (-deep - 0.6, -deep + 0.02), (1.05, 1.12))
    for s in SIDES:
        lib.rod(p, WOOD, (s * 1.5, -deep - 0.5, 1.06), (s * 1.5, -deep + 0.02, 0.6), 0.035, n=3)
    box(p, WHITE, (half - 0.03, half + 0.04), (-0.35, 0.45), (low + 0.02, 2.1))
    box(p, PLANK, (half + 0.02, half + 0.45), (-0.35, 0.45), (0.0, 0.2))
    return p


# ===== Machines ===================================================================================================

@piece("RoofBillboard")
def roof_billboard():
    """A billboard 14.6 m wide on a roof, blank: a steel frame that leans on its braces, a walkway below the board, and five lamps that light it."""
    p = lib.Prop("GB_RoofBillboardFar_01")
    half, low, high = 7.3, 2.2, 6.47
    box(p, BLACK, (-half, half), (-0.1, 0.1), (low, high))
    for a, b, c, d in ((-half - 0.12, half + 0.12, low - 0.12, low + 0.03), (-half - 0.12, half + 0.12, high - 0.03, high + 0.12), (-half - 0.12, -half + 0.03, low, high), (half - 0.03, half + 0.12, low, high)):
        box(p, WHITE, (a, b), (-0.16, 0.13), (c, d))
    for k in range(5):
        x = -6.4 + 3.2 * k
        box(p, CONCRETE, (x - 0.25, x + 0.25), (-0.3, 3.2), (0.0, 0.2))
        lib.rod(p, DARK, (x, 0.14, 0.15), (x, 0.14, high - 0.1), 0.08, n=4)
        lib.rod(p, DARK, (x, 2.95, 0.15), (x, 0.16, high - 0.6), 0.07, n=4)
        lib.rod(p, DARK, (x, 1.75, 2.6), (x, 0.16, 2.6), 0.05, n=3)
        lib.rod(p, DARK, (x, 0.16, low - 0.25), (x, -1.25, low - 0.25), 0.05, n=3)
        lib.rod(p, DARK, (x, -0.8, low - 0.25), (x, -1.6, low + 0.15), 0.03, n=3)
        box(p, CASE, (x - 0.3, x + 0.3), (-1.75, -1.5), (low + 0.08, low + 0.28))
        box(p, "glow_white", (x - 0.25, x + 0.25), (-1.52, -1.48), (low + 0.12, low + 0.26))
    for z in (2.6, 5.4):
        lib.rod(p, DARK, (-6.5, 0.2, z), (6.5, 0.2, z), 0.05, n=3)
    box(p, STEEL, (-half, half), (-1.2, -0.4), (low - 0.24, low - 0.19))
    return p


@piece("RoofGreenhouse")
def roof_greenhouse():
    """A greenhouse on a roof, 12 m long: glass between thin white bars, a pitched roof with two flaps open, a door at the front, and two beds of greens beside it."""
    p = lib.Prop("GB_RoofGreenhouseFar_01")
    half, deep, low, eave, ridge = 2.8, 6.0, 0.5, 2.6, 4.1
    box(p, CONCRETE, (-half - 0.08, half + 0.08), (-deep - 0.08, deep + 0.08), (0.0, low))
    lib.skin(p, "glass", [[(x, y, z) for x, z in ((-half, low - 0.02), (half, low - 0.02), (half, eave), (0.0, ridge), (-half, eave))] for y in (-deep, deep)])
    for k in range(7):
        y = -deep + 2 * deep * k / 6
        lib.sweep(p, WHITE, [(-half - 0.02, y, low - 0.02), (-half - 0.02, y, eave), (0.0, y, ridge + 0.02), (half + 0.02, y, eave), (half + 0.02, y, low - 0.02)], 0.05, n=3)
    for x, z in ((-half, eave), (half, eave), (0.0, ridge)):
        lib.rod(p, WHITE, (x, -deep - 0.05, z), (x, deep + 0.05, z), 0.06, n=4)
    for s in SIDES:
        lib.rod(p, WHITE, (s * half, -deep - 0.05, 1.55), (s * half, deep + 0.05, 1.55), 0.04, n=3)
        slope = [(s * 0.12, ridge - 0.02), (s * 1.3, ridge - 0.25)]             # an open flap by the ridge
        lib.skin(p, WHITE, [[(slope[0][0], y, slope[0][1]), (slope[1][0], y, slope[1][1]), (slope[1][0], y, slope[1][1] + 0.05), (slope[0][0], y, slope[0][1] + 0.05)] for y in (s * 2.0 - 0.95, s * 2.0 + 0.95)])
        box(p, PLANK, pair(s, half + 0.7, half + 1.7), (-4.6, 4.6), (0.0, 0.45))
        for k in range(6):
            lump(p, ("grass", LEAF, "apple_green")[k % 3], (s * (half + 1.2), -3.9 + 1.56 * k, 0.55), 0.6, 0.25, k, n=5)
    box(p, WHITE, (-0.6, 0.6), (-deep - 0.1, -deep + 0.02), (0.0, 2.55))
    box(p, "glass", (-0.48, 0.48), (-deep - 0.13, -deep - 0.08), (0.5, 2.4))
    return p


@piece("RoofHelipad")
def roof_helipad():
    """A deck for helicopters on a tall building: eight sides, 18 m across, on legs, a net all round its edge, a yellow ring and a white H in its surface, green lamps, a stair whose rails stay below the deck, and a wind sock."""
    p = lib.Prop("GB_RoofHelipadFar_01")
    top, r = 2.2, 9.0
    edge = inlay.regular(8, r, turn=22.5)
    mark = [("paint_yellow", inlay.regular(16, 6.6)), (CASE, inlay.regular(16, 6.1))]
    mark += [(WHITE, inlay.rect(-1.5, -2.2, -0.8, 2.2)), (WHITE, inlay.rect(0.8, -2.2, 1.5, 2.2)), (WHITE, inlay.rect(-0.8, -0.35, 0.8, 0.35))]
    inlay.slab(p, CASE, edge, inlay.plane((0, 0, top), (1, 0, 0), (0, 1, 0)), 0.35, mark, back_colour=GREY)
    for k in range(8):
        a = pi * (k + 0.5) / 4
        x, y = cos(a), sin(a)
        lib.rod(p, STEEL, (6.5 * x, 6.5 * y, 0.0), (6.5 * x, 6.5 * y, top - 0.3), 0.18, n=5)
        box(p, "glow_green", (8.55 * x - 0.1, 8.55 * x + 0.1), (8.55 * y - 0.1, 8.55 * y + 0.1), (top - 0.02, top + 0.07))
        b = pi * (k + 1.5) / 4
        u, v = cos(b), sin(b)
        rim = [(r * 0.99 * x, r * 0.99 * y, top - 0.16), (r * 0.99 * u, r * 0.99 * v, top - 0.16), (10.7 * u, 10.7 * v, top - 0.06), (10.7 * x, 10.7 * y, top - 0.06)]
        if k != 5:                                                             # the stair comes up at the front
            lib.skin(p, "fabric_green", [[(i, j, z + d) for i, j, z in rim] for d in (-0.03, 0.0)])
        lib.rod(p, STEEL, (r * 0.97 * x, r * 0.97 * y, top - 0.2), (10.7 * x, 10.7 * y, top - 0.06), 0.05, n=3)
    front = r * cos(pi / 8)
    for k in range(8):
        y, z = -front - 0.3 * (k + 1), top - 0.25 * (k + 1)
        box(p, STEEL, (-0.6, 0.6), (y, y + 0.34), (z - 0.06, z))
    for s in SIDES:
        lib.skin(p, GREY, [[(s * q, y, z) for y, z in ((-front + 0.02, top - 0.3), (-front - 2.2, 0.0), (-front - 2.5, 0.0), (-front + 0.02, top - 0.02))] for q in (0.58, 0.66)])
        lib.sweep(p, STEEL, [(s * 0.62, -front - 0.9, top - 0.8), (s * 0.62, -front - 0.9, top - 0.06), (s * 0.62, -front - 2.3, 1.05), (s * 0.62, -front - 2.3, 0.0)], 0.03, n=3)
    lib.rod(p, WHITE, (9.2, 9.2, 0.0), (9.2, 9.2, 4.6), 0.06, n=5)
    box(p, CONCRETE, (8.8, 9.6), (8.8, 9.6), (0.0, 0.2))
    lib.lathe(p, "food_orange", [(9.2, 0.3), (10.9, 0.14)], centre=(9.2, 4.4), axis="y", n=6)
    return p


@piece("CoolingTowers")
def cooling_towers():
    """Two cooling towers side by side on a steel frame: louvers on both long sides, a round fan hood on each, a ladder, and the pipes that run from under them down into the roof."""
    p = lib.Prop("GB_CoolingTowersFar_01")
    for x in (-3.3, 0.0, 3.3):
        for y in (-1.5, 1.5):
            box(p, CONCRETE, (x - 0.25, x + 0.25), (y - 0.25, y + 0.25), (0.0, 0.25))
            lib.rod(p, DARK, (x, y, 0.2), (x, y, 0.85), 0.1, n=4)
    for y in (-1.5, 1.5):
        box(p, DARK, (-3.5, 3.5), (y - 0.08, y + 0.08), (0.8, 1.0))
    for s in SIDES:
        x0, x1 = pair(s, 0.1, 3.3)
        mid = (x0 + x1) / 2
        box(p, GREY, (x0, x1), (-1.6, 1.6), (0.98, 4.2))
        for t in SIDES:
            box(p, CASE, (x0 + 0.2, x1 - 0.2), pair(t, 1.55, 1.66), (1.3, 3.2))
            for k in range(5):
                box(p, GREY, (x0 + 0.15, x1 - 0.15), pair(t, 1.6, 1.74), (1.45 + 0.38 * k, 1.52 + 0.38 * k))
        lib.frame(p, GREY, lib.circle(10, 1.3, mid, 0.0), lib.circle(10, 1.15, mid, 0.0), 4.15, 4.9)
        lib.lathe(p, BLACK, [(4.18, 1.2), (4.3, 1.2)], centre=(mid, 0.0), n=10)
        for k in range(2):
            a = pi * k / 2 + 0.4
            lib.skin(p, STEEL, [[(mid + u * cos(a) - v * sin(a), u * sin(a) + v * cos(a), z) for u, v in ((-1.1, -0.16), (1.1, -0.16), (1.1, 0.16), (-1.1, 0.16))] for z in (4.42 + 0.05 * k, 4.46 + 0.05 * k)])
        lib.rod(p, DARK, (mid, 0.0, 4.28), (mid, 0.0, 4.54), 0.14, n=5)
        lib.sweep(p, LEAF, [(mid, 0.9, 1.0), (mid, 0.9, 0.45), (mid, 2.3, 0.45), (mid, 2.3, 0.0)], 0.2, n=6)
    for y in (-0.25, 0.25):                                                    # a ladder up the right side
        lib.rod(p, YELLOW, (3.42, y, 0.0), (3.42, y, 4.9), 0.03, n=3)
    for k in range(9):
        lib.rod(p, YELLOW, (3.42, -0.25, 0.5 + 0.45 * k), (3.42, 0.25, 0.5 + 0.45 * k), 0.022, n=3)
    for z in (1.5, 3.8):
        box(p, YELLOW, (3.28, 3.44), (-0.3, -0.2), (z, z + 0.05))
        box(p, YELLOW, (3.28, 3.44), (0.2, 0.3), (z, z + 0.05))
    return p


def dish(p, at, r, turn, tilt):
    """A dish on a post that looks up at the sky: `turn` from the front, `tilt` above the horizon, with its receiver on an arm."""
    x, y, z = at
    way = (sin(turn) * cos(tilt), -cos(turn) * cos(tilt), sin(tilt))
    across = (cos(turn), sin(turn), 0.0)
    up = (-sin(turn) * sin(tilt), cos(turn) * sin(tilt), cos(tilt))

    def spot(out, q, a):
        return tuple(c + way[i] * out + q * (across[i] * cos(a) + up[i] * sin(a)) for i, c in enumerate((x, y, z)))
    n = 10
    rings = [[spot(out, q, 2 * pi * k / n) for k in range(n)] for out, q in ((0.05 * r, 0.15 * r), (0.38 * r, r), (0.42 * r, r), (0.14 * r, 0.2 * r))]
    lib.skin(p, WHITE, rings)
    lib.rod(p, DARK, spot(0.34 * r, 0.85 * r, -pi / 2), spot(1.0 * r, 0.0, 0.0), 0.035, n=3)
    lib.rod(p, CASE, spot(0.9 * r, 0.0, 0.0), spot(1.1 * r, 0.0, 0.0), 0.1, n=5)
    lib.rod(p, GREY, (x, y, 0.1), (x, y, z), 0.09, n=5)
    lib.rod(p, GREY, (x, y, z), spot(0.1 * r, 0.0, 0.0), 0.12, n=5)
    box(p, CONCRETE, (x - 0.45 * r, x + 0.45 * r), (y - 0.45 * r, y + 0.45 * r), (0.0, 0.18))


@piece("RoofDishes")
def roof_dishes():
    """Four dishes that all look at the same part of the sky, a cabinet for them, and the cables between."""
    p = lib.Prop("GB_RoofDishesFar_01")
    for at, r in (((-2.4, 0.2, 1.9), 1.5), ((1.2, 0.5, 1.5), 1.1), ((3.4, 0.9, 1.1), 0.7), ((3.4, -1.1, 1.1), 0.7)):
        dish(p, at, r, 0.35, 0.65)
    box(p, "stucco", (-0.7, 0.3), (1.9, 2.5), (0.0, 1.7))
    box(p, GREY, (-0.62, -0.24), (1.87, 1.92), (0.1, 1.6))
    box(p, GREY, (-0.16, 0.22), (1.87, 1.92), (0.1, 1.6))
    for (x0, y0), (x1, y1) in (((-2.4, 0.2), (-0.4, 2.1)), ((1.2, 0.5), (0.1, 2.1)), ((3.4, 0.9), (0.2, 2.3)), ((3.4, -1.1), (3.4, 0.9))):
        lib.rod(p, BLACK, (x0, y0, 0.04), (x1, y1, 0.04), 0.045, n=3)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
