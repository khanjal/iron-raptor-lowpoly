"""Things a person carries in their hands: an umbrella open and furled, a takeaway coffee, a briefcase, a tote bag, a bunch of flowers and
a box of things from a desk (docs/assets/briefs/carried.md).

Run through tools/build_site_assets.py, group "carried". Origin on the floor, under the place a hand takes hold; the front faces -Y.
"""

from math import cos, pi, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector

import fresh_lib as lib
from decor_shapes import paint
from fresh_lib import Prop, block, chamfered, lathe, prism, rod, skin, sweep

STEEL, DARK, BRASS, BLACK, WHITE = "metal_galv", "metal_dark", "gold", "black", "paint_white"
LID = "rubber"                                                            # black enough for a lid, and lighter than the hole in it
WOOD, LEATHER, STRAP, CANVAS, KRAFT = "wood_dark", "leather_brown", "dark_brown", "linen", "tan"
NAVY, RED, GREEN, LEAF = "navy", "cloth_red", "fabric_green", "plant_green"
UP = (0, 0, 1)
RIBS = 8

PIECES, piece = lib.registry()


def _round(n, radius, z, cu=0.0, cv=0.0, turn=0.0):
    return [(cu + radius * cos(2 * pi * k / n + turn), cv + radius * sin(2 * pi * k / n + turn), z) for k in range(n)]


# ===== Umbrellas ====================================================================================================
def _crook(p, z, way):
    """The hooked wooden handle: it leaves the shaft at height z and runs 0.16 m on, up (way 1) or down (way -1), with a collar at its root."""
    path = [(0, 0), (0, 0.100), (0.010, 0.130), (0.036, 0.148), (0.064, 0.136), (0.074, 0.105)]
    sweep(p, WOOD, [(x, 0, z + way * h) for x, h in path], [0.0105, 0.012, 0.012, 0.012, 0.012, 0.010], n=8)
    lathe(p, BRASS, [(z + way * 0.004, 0.0135), (z - way * 0.012, 0.0125)], n=8)


def _canopy_ring(radius, z):
    """One ring of the open canopy: a corner on every rib, and the cloth between two ribs drawn in and, at the rim, up."""
    ring = []
    for k in range(RIBS * 2):
        slack = k % 2
        r = radius * (1 - 0.10 * slack)
        angle = pi * k / RIBS
        ring.append((r * cos(angle), r * sin(angle), z + slack * 0.03 * radius))
    return ring


@piece("UmbrellaOpen")
def umbrella_open():
    """A walking umbrella held open: eight panels on ribs, the stretchers running down to the slider on the shaft, a hooked handle."""
    p = Prop("GD_Umbrella_01")
    top = 0.862
    _crook(p, 0.159, -1)
    rod(p, STEEL, (0, 0, 0.155), (0, 0, top), 0.0055)
    dome = [(0.014, top), (0.150, 0.848), (0.300, 0.800), (0.430, 0.722), (0.520, 0.630)]
    skin(p, NAVY, [_canopy_ring(r, z) for r, z in dome] + [_canopy_ring(r - 0.001, z - 0.004) for r, z in reversed(dome)])
    lathe(p, NAVY, [(top - 0.008, 0.030), (top + 0.004, 0.022), (top + 0.010, 0.009)], n=8)
    lathe(p, STEEL, [(top + 0.008, 0.0055), (top + 0.055, 0.004)], n=6)
    slider = 0.610
    lathe(p, BLACK, [(slider - 0.030, 0.010), (slider, 0.012), (slider + 0.008, 0.010)], n=8)
    for k in range(RIBS):
        c, s = cos(2 * pi * k / RIBS), sin(2 * pi * k / RIBS)
        sweep(p, DARK, [(r * c, r * s, z - 0.0055) for r, z in dome], 0.0026, n=3)
        rod(p, DARK, (0.009 * c, 0.009 * s, slider), (0.265 * c, 0.265 * s, 0.805), 0.0024, n=3)
        rod(p, STEEL, (0.516 * c, 0.516 * s, 0.632), (0.530 * c, 0.530 * s, 0.616), 0.0040, n=5)
    return p


@piece("UmbrellaFurled")
def umbrella_furled():
    """The same umbrella rolled up and strapped, standing on its tip."""
    p = Prop("GD_Umbrella_02")
    lathe(p, STEEL, [(0.0, 0.004), (0.070, 0.006)], n=6)
    rolled = [(0.060, 0.010), (0.090, 0.020), (0.260, 0.031), (0.460, 0.036), (0.600, 0.032), (0.655, 0.026), (0.690, 0.010)]
    folds = RIBS * 2
    rings = []
    for z, r in rolled:                                             # the folds lie round the shaft, each over the next
        rings.append([(r * (1 - 0.16 * (k % 2)) * cos(2 * pi * k / folds + z * 2.2), r * (1 - 0.16 * (k % 2)) * sin(2 * pi * k / folds + z * 2.2), z)
                      for k in range(folds)])
    skin(p, NAVY, rings)
    lathe(p, NAVY, [(0.500, 0.0345), (0.501, 0.0365), (0.521, 0.0358), (0.522, 0.0335)], n=12)
    lathe(p, BRASS, [(-0.0345, 0.006), (-0.0385, 0.005)], centre=(0.0, 0.511), axis="y", n=8)
    rod(p, STEEL, (0, 0, 0.680), (0, 0, 0.745), 0.0055)
    _crook(p, 0.740, 1)
    return p


# ===== A coffee to go ===============================================================================================
@piece("TakeawayCup")
def takeaway_cup():
    """A 12 oz paper cup with a cardboard sleeve and a lid with a drinking hole at the front."""
    p = Prop("FD_TakeawayCup_01")

    def wall(z):
        return 0.0290 + (0.0430 - 0.0290) * z / 0.106
    lathe(p, WHITE, [(0.0, 0.0270), (0.0015, wall(0.0015)), (0.104, wall(0.104))], n=18)
    lathe(p, KRAFT, [(0.030, wall(0.030) - 0.001), (0.0305, wall(0.030) + 0.0016), (0.0805, wall(0.080) + 0.0016), (0.081, wall(0.080) - 0.001)], n=18)
    lathe(p, LID, [(0.099, 0.0415), (0.099, 0.0455), (0.105, 0.0460), (0.107, 0.0420), (0.119, 0.0400), (0.120, 0.0375), (0.1165, 0.0355)], n=18)
    paint(p, LID, [(BLACK, chamfered(0.0, -0.0265, 0.0070, 0.0026, 0.0015))], view=UP, where=lambda c: c.z > 0.116)
    return p


# ===== Bags =========================================================================================================
@piece("Briefcase")
def briefcase():
    """A leather briefcase: a flap over the front held by two buckled straps, a handle on top."""
    p = Prop("GD_Briefcase_01")
    block(p, LEATHER, (-0.205, -0.050, 0.004), (0.205, 0.050, 0.290), cut=0.012)
    for x in (-0.170, 0.170):
        for y in (-0.030, 0.030):
            lathe(p, BRASS, [(0.0, 0.006), (0.006, 0.007)], centre=(x, y), n=6)
    flap = [(0.046, 0.287), (0.046, 0.294), (-0.050, 0.294), (-0.058, 0.286), (-0.058, 0.118), (-0.049, 0.118), (-0.049, 0.287)]
    prism(p, LEATHER, flap, -0.198, 0.198, plane="x")
    for x in (-0.115, 0.115):
        over = [(0.030, 0.293), (0.030, 0.2965), (-0.051, 0.2965), (-0.0605, 0.287), (-0.0605, 0.112), (-0.0525, 0.098), (-0.0525, 0.070),
                (-0.0495, 0.070), (-0.0495, 0.0985), (-0.0575, 0.1135), (-0.0575, 0.286), (-0.050, 0.293)]
        prism(p, STRAP, over, x - 0.013, x + 0.013, plane="x")
        lib.frame(p, BRASS, chamfered(x, 0.150, 0.019, 0.015, 0.004), chamfered(x, 0.150, 0.0125, 0.009, 0.003), -0.0635, -0.0598, plane="y")
        rod(p, BRASS, (x, -0.0615, 0.140), (x, -0.0615, 0.160), 0.0016, n=4)
    for x in (-0.068, 0.068):
        lathe(p, BRASS, [(0.292, 0.011), (0.300, 0.009)], centre=(x, 0.0), n=8)
    sweep(p, STRAP, [(-0.068, 0, 0.296), (-0.064, 0, 0.322), (-0.042, 0, 0.338), (0.042, 0, 0.338), (0.064, 0, 0.322), (0.068, 0, 0.296)],
          [0.006, 0.008, 0.010, 0.010, 0.008, 0.006], n=8)
    return p


@piece("ToteBag")
def tote_bag():
    """A canvas tote: an open bag, a little slack, its two long handles drawn together where a hand holds them, a leaf printed on the front."""
    p = Prop("GD_ToteBag_01")

    def ring(z, half, deep, wall=0.0):
        return [(x, y, z) for x, y in chamfered(0.0, 0.0, half - wall, deep - wall, min(half, deep) * 0.45)]
    outside = [(0.0, 0.150, 0.048), (0.012, 0.165, 0.058), (0.150, 0.180, 0.060), (0.300, 0.186, 0.046), (0.370, 0.188, 0.036)]
    skin(p, CANVAS, [ring(*o) for o in outside] + [ring(z, h, d, 0.004) for z, h, d in ((0.370, 0.188, 0.036), (0.300, 0.186, 0.046), (0.060, 0.170, 0.058))])
    edge = [(0.012, 0.0), (0.012, 0.0), (0.012, 0.0), (0.010, -0.003), (0.007, -0.008)]         # half the strap's width, across its run
    for way in (-1, 1):
        strap = [(-0.085, 0.0506, 0.240), (-0.085, 0.0450, 0.300), (-0.085, 0.0356, 0.368), (-0.062, 0.022, 0.500), (-0.030, 0.0065, 0.606), (0.0, 0.0050, 0.620),
                 (0.030, 0.0065, 0.606), (0.062, 0.022, 0.500), (0.085, 0.0356, 0.368), (0.085, 0.0450, 0.300), (0.085, 0.0506, 0.240)]
        rings = []
        for (x, y, z), (dx, dz) in zip(strap, edge + [(0.0, -0.0115)] + [(-dx, dz) for dx, dz in reversed(edge)]):
            a, b = (x - dx, z - dz), (x + dx, z + dz)
            rings.append([(a[0], way * y, a[1]), (b[0], way * y, b[1]), (b[0], way * (y + 0.004), b[1]), (a[0], way * (y + 0.004), a[1])])
        skin(p, GREEN, rings)
    leaf = [(0.0, 0.095), (0.036, 0.135), (0.040, 0.175), (0.0, 0.235), (-0.040, 0.175), (-0.036, 0.135)]
    stem = [(-0.0025, 0.104), (0.0025, 0.104), (0.0025, 0.205), (-0.0025, 0.205)]
    stalk = [(-0.0035, 0.072), (0.0035, 0.072), (0.0035, 0.097), (-0.0035, 0.097)]
    paint(p, CANVAS, [(GREEN, leaf), (GREEN, stalk)], where=lambda c: c.y < -0.030)
    paint(p, None, [(CANVAS, stem)], where=lambda c: c.y < -0.030, level=2)
    return p


# ===== Flowers ======================================================================================================
def _bloom(p, colour, x, y, z, size):
    """A flower head leaning out from the middle of the bunch: a cup of petals and a yellow eye."""
    lean = 2.2
    rings = [[(x + x * lean * h + r * cos(2 * pi * k / 10), y + y * lean * h + r * sin(2 * pi * k / 10), z + h + (0.006 if k % 2 else 0.0) * (r > 0.02))
              for k in range(10)] for h, r in ((-0.022, 0.006), (-0.004, size * 0.8), (0.010, size), (0.012, size * 0.45))]
    skin(p, colour, rings)
    lathe(p, "paint_yellow", [(z + 0.008, size * 0.42), (z + 0.018, size * 0.30)], centre=(x * (1 + lean * 0.012), y * (1 + lean * 0.012)), n=7)
    rod(p, LEAF, (x * 0.20, y * 0.20, 0.106), (x * 0.96, y * 0.96, z - 0.018), 0.003, n=4)


@piece("FlowerBunch")
def flower_bunch():
    """A bunch of flowers in a paper cone tied with a ribbon; it is held by the narrow end."""
    p = Prop("GD_FlowerBunch_01")
    n = 14

    def paper(r, z, jag=0.0):
        return [(r * cos(2 * pi * k / n), r * sin(2 * pi * k / n), z + jag * (k % 2)) for k in range(n)]
    skin(p, KRAFT, [paper(0.020, 0.0), paper(0.026, 0.100), paper(0.062, 0.200), paper(0.108, 0.300, 0.028), paper(0.105, 0.300, 0.028), paper(0.058, 0.202),
                    paper(0.022, 0.110)])
    lathe(p, RED, [(0.098, 0.0235), (0.099, 0.0285), (0.117, 0.0345), (0.118, 0.0300)], n=n)
    for s in (-1, 1):
        prism(p, RED, [(s * 0.002, 0.108), (s * 0.034, 0.128), (s * 0.038, 0.110), (s * 0.030, 0.099)], -0.0385, -0.0325, plane="y")
        prism(p, RED, [(s * 0.001, 0.108), (s * 0.010, 0.106), (s * 0.021, 0.094), (s * 0.011, 0.092)], -0.0365, -0.0270, plane="y")
    lathe(p, RED, [(-0.030, 0.008), (-0.041, 0.006)], centre=(0.0, 0.108), axis="y", n=6)
    heads = [("fabric_pink", 0.0, 0.0, 0.385, 0.036)]
    colours = (WHITE, "fabric_pink", "alien_violet")
    for k in range(6):
        angle = 2 * pi * k / 6 + 0.3
        heads.append((colours[k % 3], 0.066 * cos(angle), 0.066 * sin(angle), 0.355 + 0.012 * (k % 2), 0.031))
    for head in heads:
        _bloom(p, *head)
    for k in range(6):                                              # leaves between the outer flowers
        angle = 2 * pi * k / 6 + 0.3 + pi / 6
        c, s = cos(angle), sin(angle)
        spine = [(0.013, 0.106, 0.003), (0.034, 0.220, 0.005), (0.072, 0.300, 0.017), (0.104, 0.352, 0.013), (0.122, 0.385, 0.001)]
        skin(p, LEAF, [[(r * c - w * s, r * s + w * c, z), (r * c * 0.985, r * s * 0.985, z + 0.004), (r * c + w * s, r * s - w * c, z), (r * c, r * s, z - 0.003)]
                       for r, z, w in spine])
    return p


# ===== A box of things from a desk ==================================================================================
@piece("DeskBox")
def desk_box():
    """An open cardboard box with somebody's desk in it: a plant, a picture, books and a rolled poster."""
    p = Prop("GC_DeskBox_01")
    half, deep, tall = 0.200, 0.150, 0.240
    lib.frame(p, KRAFT, [(-half, -deep), (half, -deep), (half, deep), (-half, deep)],
              [(-half + 0.005, -deep + 0.005), (half - 0.005, -deep + 0.005), (half - 0.005, deep - 0.005), (-half + 0.005, deep - 0.005)], 0.0, tall)
    block(p, KRAFT, (-half + 0.003, -deep + 0.003, 0.001), (half - 0.003, deep - 0.003, 0.007))
    for s in (-1, 1):
        paint(p, KRAFT, [(STRAP, chamfered(0.0, 0.185, 0.042, 0.013, 0.011))], view=(s, 0, 0), where=lambda c, s=s: s * c.x > half - 0.001)
        paint(p, KRAFT, [(STRAP, chamfered(0.0, 0.185, 0.042, 0.013, 0.011))], view=(-s, 0, 0), where=lambda c, s=s: half - 0.006 < s * c.x < half - 0.004)
    # a plant at the back left
    lathe(p, "terracotta", [(0.006, 0.036), (0.190, 0.052), (0.191, 0.058), (0.215, 0.058), (0.216, 0.050), (0.209, 0.049)], centre=(-0.115, 0.065), n=10)
    lathe(p, "dirt", [(0.200, 0.046), (0.2110, 0.046)], centre=(-0.115, 0.065), n=10)
    for k in range(7):
        angle, high = 2 * pi * k / 7, 0.340 + 0.045 * (k % 3) / 2
        c, s = cos(angle), sin(angle)
        spine = [(0.006, 0.200, 0.006), (0.030, (0.200 + high) / 2, 0.018), (0.060, high - 0.012, 0.014), (0.092, high + 0.030, 0.001)]
        skin(p, LEAF, [[(-0.115 + r * c - w * s, 0.065 + r * s + w * c, z), (-0.115 + r * c * 0.97, 0.065 + r * s * 0.97, z + 0.004),
                        (-0.115 + r * c + w * s, 0.065 + r * s - w * c, z), (-0.115 + r * c * 1.01, 0.065 + r * s * 1.01, z - 0.004)] for r, z, w in spine])
    # books on end along the right wall
    for x, width, high, colour in ((0.1805, 0.028, 0.275, "book_blue"), (0.1510, 0.030, 0.255, "book_red"), (0.1265, 0.018, 0.285, "fabric_mustard")):
        block(p, colour, (x - width / 2, -0.060, 0.006), (x + width / 2, 0.135, high))
        block(p, "paper", (x - width / 2 + 0.003, -0.0606, 0.012), (x + width / 2 - 0.003, 0.131, high + 0.0006))      # pages on top and at the end you see
    # a framed picture standing against the front wall, looking out over it
    lib.frame(p, WOOD, [(-0.150, 0.006), (0.030, 0.006), (0.030, 0.310), (-0.150, 0.310)], [(-0.134, 0.022), (0.014, 0.022), (0.014, 0.294), (-0.134, 0.294)],
              -0.1455, -0.1300, plane="y")
    block(p, "siding_blue", (-0.137, -0.1400, 0.019), (0.017, -0.1365, 0.297))
    block(p, STRAP, (-0.137, -0.1370, 0.0185), (0.017, -0.1315, 0.2975))
    hill = [(-0.133, 0.160), (0.013, 0.160), (0.013, 0.240), (-0.050, 0.268), (-0.133, 0.238)]
    paint(p, "siding_blue", [(LEAF, hill), ("paint_yellow", lib.circle(8, 0.011, -0.010, 0.277))], where=lambda c: c.y < -0.139)
    # a rolled poster leaning on the back wall
    low, high = Vector((0.045, 0.060, 0.0105)), Vector((0.030, 0.1715, 0.405))
    sweep(p, "paper", [low, high], 0.018, n=10)
    sweep(p, RED, [low.lerp(high, 0.70), low.lerp(high, 0.74)], 0.0192, n=10)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Carried")
