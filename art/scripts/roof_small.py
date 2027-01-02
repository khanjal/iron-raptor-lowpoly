"""The plain things on a city's flat roofs, far pieces as light as they can be, to set down by the hundred: air conditioners, stair hut, water tank, vents, skylights, solar panels, chimneys, a mast.

Run:  blender --python art/scripts/roof_small.py
Sizes and parts are in docs/assets/briefs/roofs.md. Front -Y, origin in the middle on the roof, one mesh each, nothing moves. At most 170 triangles each.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from park_kit import GREY, SIDES, WHITE, box

PIECES, piece = lib.registry()
DARK, BLACK, STEEL, CASE, CONCRETE, WOOD, TAR, BRICK = "metal_dark", "black", "metal_galv", "office_dark", "concrete", "wood_grey", "shingle", "brick"


def lid(p, colour, across, along, up, over):
    """A thin roof that reaches `over` m past a box on all sides."""
    box(p, colour, (across[0] - over, across[1] + over), (along[0] - over, along[1] + over), up)


@piece("RoofUnits")
def roof_units():
    """Two air conditioners of different size on sleepers, a dark fan in the top of each, louvers on the long sides and a duct between them."""
    p = lib.Prop("GB_RoofUnitsFar_01")
    for x0, x1, deep, high in ((-2.6, -0.6, 1.5, 1.7), (0.7, 2.3, 1.0, 1.3)):
        box(p, GREY, (x0, x1), (-deep, deep), (0.15, high))
        mid = (x0 + x1) / 2
        lib.lathe(p, CASE, [(high - 0.02, 0.62), (high + 0.12, 0.62)], centre=(mid, -deep / 3), n=7)
        for y in (-deep * 0.6, deep * 0.6):
            box(p, DARK, (x0 - 0.1, x1 + 0.1), (y - 0.1, y + 0.1), (0.0, 0.16))
        box(p, CASE, (x0 - 0.03, x1 + 0.03), (-deep * 0.8, deep * 0.8), (0.45, high - 0.45))
    box(p, STEEL, (-0.65, 0.75), (-0.3, 0.3), (0.5, 1.0))
    return p


@piece("RoofHut")
def roof_hut():
    """The hut where the stairs come out on a roof: plain walls, a thin roof, a steel door with a lamp over it, and two vents on top."""
    p = lib.Prop("GB_RoofHutFar_01")
    half, deep, high = 1.6, 2.3, 2.6
    box(p, "stucco", (-half, half), (-deep, deep), (0.0, high))
    lid(p, TAR, (-half, half), (-deep, deep), (high - 0.02, high + 0.15), 0.15)
    box(p, CASE, (-0.5, 0.5), (-deep - 0.05, -deep + 0.05), (0.1, 2.15))
    box(p, CONCRETE, (-0.7, 0.7), (-deep - 0.7, -deep + 0.02), (0.0, 0.11))
    box(p, "glow_warm", (-0.12, 0.12), (-deep - 0.14, -deep + 0.02), (2.27, 2.4))
    for x, y in ((-0.7, 1.2), (0.6, 0.4)):
        lib.rod(p, STEEL, (x, y, high + 0.1), (x, y, high + 0.75), 0.12, n=5)
    return p


@piece("RoofTank")
def roof_tank():
    """A wooden water tank on four legs, the plain distant one: platform, tank, a pointed roof and the pipe down its middle."""
    p = lib.Prop("GB_RoofTankFar_01")
    n, low, high = 8, 2.4, 5.6
    for x in SIDES:
        for y in SIDES:
            lib.rod(p, DARK, (1.3 * x, 1.3 * y, 0.012), (1.1 * x, 1.1 * y, low), 0.1, n=3)
    box(p, DARK, (-1.55, 1.55), (-1.55, 1.55), (low - 0.02, low + 0.18))
    lib.skin(p, WOOD, [[(r * cos(2 * pi * k / n), r * sin(2 * pi * k / n), z) for k in range(n)] for r, z in ((1.6, low + 0.16), (1.5, high))])
    lib.lathe(p, TAR, [(high - 0.05, 1.68), (high + 0.9, 0.06)], n=n)
    lib.rod(p, STEEL, (0.0, 0.0, 0.0), (0.0, 0.0, low + 0.05), 0.12, n=4)
    return p


@piece("RoofVents")
def roof_vents():
    """A handful of pipes out of the roof: two mushroom hoods, a bent one that looks to the front, two thin stacks, and a flat hatch."""
    p = lib.Prop("GB_RoofVentsFar_01")
    for x, y, r, high in ((-1.5, 0.5, 0.25, 0.9), (1.3, -0.2, 0.32, 0.7)):
        lib.rod(p, STEEL, (x, y, 0.0), (x, y, high), r, n=5)
        lib.lathe(p, STEEL, [(high - 0.05, r * 1.9), (high + 0.2, r * 0.6)], centre=(x, y), n=6)
    lib.sweep(p, GREY, [(-0.3, 0.1, 0.0), (-0.3, 0.1, 1.0), (-0.3, -0.5, 1.15)], 0.24, n=4)
    for x, y, high in ((0.45, 0.7, 1.5), (0.7, 0.7, 1.2)):
        lib.rod(p, CASE, (x, y, 0.0), (x, y, high), 0.07, n=4)
    box(p, GREY, (-0.5, 0.5), (-1.5, -0.7), (0.0, 0.25))
    return p


@piece("RoofSkylights")
def roof_skylights():
    """Three pyramids of glass in a row on their curbs, each with its four pale bars."""
    p = lib.Prop("GB_RoofSkylightsFar_01")
    half, low, tip = 0.9, 0.4, 1.05
    for x in (-2.4, 0.0, 2.4):
        box(p, WHITE, (x - half - 0.1, x + half + 0.1), (-half - 0.1, half + 0.1), (0.0, low))
        lib.skin(p, "glass", [[(x + q * i, q * j, z) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, z in ((half, low - 0.02), (0.04, tip))])
        for i in SIDES:
            lib.rod(p, WHITE, (x + i * half, -half, low), (x, 0.0, tip + 0.02), 0.04, n=3)
            lib.rod(p, WHITE, (x + i * half, half, low), (x, 0.0, tip + 0.02), 0.04, n=3)
    return p


@piece("RoofSolar")
def roof_solar():
    """Four rows of solar panels 9 m long, each row a closed wedge tipped a little to the front with two fields between pale edges, on blocks."""
    p = lib.Prop("GB_RoofSolarFar_01")
    half, long, rise = 4.5, 1.69, 0.3
    for row in range(4):
        y = -3.9 + 2.3 * row
        lib.skin(p, STEEL, [[(x, y + a, z) for a, z in ((0.0, 0.2), (0.0, 0.25), (long, 0.25 + rise), (long, 0.2))] for x in (-half, half)])
        for x0, x1 in ((-half + 0.06, -0.03), (0.03, half - 0.06)):
            lib.skin(p, "navy", [[(x, y + long * t, 0.2 + rise * t + b) for t, b in ((0.04, 0.03), (0.04, 0.062), (0.96, 0.062), (0.96, 0.03))] for x in (x0, x1)])
    for x in (-3.0, 3.0):
        box(p, CONCRETE, (x - 0.15, x + 0.15), (-4.0, 4.7), (0.0, 0.24))
    return p


@piece("RoofChimneys")
def roof_chimneys():
    """A broad brick chimney with a ledge and four clay pots, as on old houses in rows."""
    p = lib.Prop("GB_RoofChimneysFar_01")
    box(p, BRICK, (-1.2, 1.2), (-0.35, 0.35), (0.0, 1.9))
    lid(p, "stucco", (-1.2, 1.2), (-0.35, 0.35), (1.88, 2.05), 0.1)
    for k in range(4):
        x = -0.84 + 0.56 * k
        lib.lathe(p, "terracotta", [(2.03, 0.18), (2.5 + 0.12 * (k % 2), 0.13)], centre=(x, 0.0), n=5)
        lib.lathe(p, BLACK, [(2.45 + 0.12 * (k % 2), 0.09), (2.52 + 0.12 * (k % 2), 0.09)], centre=(x, 0.0), n=4)
    return p


@piece("RoofAerials")
def roof_aerials():
    """A mast with antennas for telephones on three sides, its box, and a red lamp on top."""
    p = lib.Prop("GB_RoofAerialsFar_01")
    box(p, CONCRETE, (-0.8, 0.8), (-0.8, 0.8), (0.0, 0.3))
    lib.rod(p, STEEL, (0.0, 0.0, 0.25), (0.0, 0.0, 6.0), 0.1, n=5)
    for k in range(3):
        a = 2 * pi * k / 3 - pi / 2
        x, y = 0.62 * cos(a), 0.62 * sin(a)
        for z in (4.5, 5.3):
            lib.rod(p, DARK, (0.0, 0.0, z), (x, y, z), 0.04, n=3)
        lib.skin(p, WHITE, [[(x + 0.14 * i * -sin(a) + 0.07 * j * cos(a), y + 0.14 * i * cos(a) + 0.07 * j * sin(a), z) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (4.1, 5.7)])
    box(p, GREY, (-0.45, 0.45), (0.9, 1.5), (0.0, 1.4))
    lib.rod(p, BLACK, (0.0, 0.05, 0.9), (0.0, 1.0, 0.9), 0.05, n=3)
    lib.rod(p, "glow_red", (0.0, 0.0, 5.95), (0.0, 0.0, 6.2), 0.1, n=4)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
