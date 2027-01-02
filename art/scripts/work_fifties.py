"""Farm, dock and boat-ramp vehicles of the 1950s: a row-crop tractor, a hay wagon, a harvester with an open platform, a forklift and a boat on its
trailer (docs/assets/briefs/work-vehicles.md).

Run through tools/build_site_assets.py, group "work_fifties". Own designs, no maker's. The front faces -Y.
"""

import sys
from math import hypot
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import work_kit as kit
from curb_kit import parasol
from work_kit import BLACK, CHROME, LAMP, REAR, SIDES, STEEL, WHITE, block, field_wheel, helm, lib, mudguard, picture, picture_front, rod, seat, strip, sweep, wheel

PIECES, piece = lib.registry()
CREAM, TEAL, RED, ORANGE, YELLOW, WOOD, PLANK, TIN = "enamel_cream", "trailer_teal", "barn_red", "basket_orange", "paint_yellow", "wood_light", "wood_grey", "metal_galv"


# ===== Tractor ======================================================================================================
def _hood(p):
    """The long narrow hood with a rounded nose over the motor."""
    rows = [(-1.66, 0.15, 0.84, 1.36), (-1.58, 0.21, 0.78, 1.47), (-1.30, 0.24, 0.78, 1.53), (-0.10, 0.25, 0.98, 1.56), (0.10, 0.24, 1.00, 1.53)]
    lib.skin(p, TEAL, [[(-w, y, lo), (w, y, lo), (w, y, hi - 0.13), (w * 0.62, y, hi), (-w * 0.62, y, hi), (-w, y, hi - 0.13)] for y, w, lo, hi in rows])
    picture_front(p, TEAL, CREAM, strip(-0.13, 0.13, 0.86, 1.34))
    for k in range(5):
        p.box(BLACK, (0, -1.658, 0.92 + 0.088 * k), (0.21, 0.05, 0.035))
    picture(p, TEAL, CREAM, strip(-1.20, -0.02, 1.22, 1.28))
    block(p, STEEL, (-0.17, -0.89, 0.56), (0.17, 0.08, 1.02))
    block(p, STEEL, (-0.15, -1.36, 0.76), (0.15, -0.87, 0.98))                    # the motor
    for s in SIDES:
        for k in range(4):
            rod(p, STEEL, (s * 0.14, -1.10 + 0.28 * k, 0.86), (s * 0.235, -1.10 + 0.28 * k, 0.80), 0.045, n=5)
    block(p, STEEL, (-0.11, -1.42, 0.745), (0.11, -1.16, 0.90))
    rod(p, BLACK, (0.0, -0.82, 1.50), (0.0, -0.82, 2.02), 0.032, n=6)
    lib.lathe(p, BLACK, [(1.56, 0.03), (1.60, 0.060), (1.80, 0.060), (1.84, 0.03)], centre=(0.0, -0.82), n=8)
    rod(p, STEEL, (0.0, -0.45, 1.50), (0.0, -0.45, 1.72), 0.026, n=6)
    lib.lathe(p, CHROME, [(1.69, 0.060), (1.76, 0.060), (1.79, 0.03)], centre=(0.0, -0.45), n=8)


@piece("FiftiesTractor")
def tractor():
    """A row-crop tractor: two small wheels close together in front, two tall ones far apart behind, an open seat over the gearbox."""
    p = lib.Prop("GV_Tractor_Fifties_01")
    _hood(p)
    rod(p, STEEL, (0.0, -1.29, 0.80), (0.0, -1.29, 0.36), 0.070, n=8)
    kit.axle(p, -1.29, 0.36, 0.20, 0.040)
    for s in SIDES:
        wheel(p, (s * 0.155, -1.29, 0.36), 0.36, 0.15, CREAM)
        field_wheel(p, (s * 0.86, 0.95, 0.75), 0.75, 0.32, CREAM)
        mudguard(p, TEAL, sorted((s * 0.66, s * 1.00)), (0.95, 0.75), 0.82, (0.16, 0.80))
        for y, z in ((0.42, 1.39), (1.44, 1.41)):                               # what holds the mudguard
            rod(p, STEEL, (s * 0.20, 0.95, 0.80), (s * 0.68, y, z), 0.025, n=4)
        rod(p, STEEL, (s * 0.20, -0.12, 1.34), (s * 0.40, -0.12, 1.38), 0.020, n=4)
        kit.era.round_lamp(p, LAMP, (s * 0.40, -0.14, 1.40), 0.085, 0.10)
        rod(p, STEEL, (s * 0.15, 0.20, 0.72), (s * 0.42, 0.20, 0.70), 0.020, n=4)
        block(p, STEEL, (s * 0.37 - 0.09, 0.10, 0.69), (s * 0.37 + 0.09, 0.34, 0.72))                 # a footrest
    block(p, STEEL, (-0.19, 0.04, 0.52), (0.19, 1.16, 0.98), cut=0.04)            # gearbox
    lib.lathe(p, STEEL, [(-0.80, 0.07), (-0.56, 0.11), (0.56, 0.11), (0.80, 0.07)], centre=(0.95, 0.75), axis="x", n=8)
    block(p, STEEL, (-0.05, 1.10, 0.40), (0.05, 1.62, 0.46))
    block(p, STEEL, (-0.05, 0.90, 0.42), (0.05, 1.14, 0.60))
    sweep(p, STEEL, [(0.0, 0.70, 0.94), (0.0, 1.02, 1.04), (0.0, 1.06, 1.24)], 0.030, n=4)
    seat(p, (0.0, 1.04, 1.22), TEAL)
    helm(p, (0.0, 0.58, 1.54), (0.0, 0.05, 1.36))
    rod(p, STEEL, (0.10, 0.42, 0.95), (0.12, 0.50, 1.22), 0.014, n=4)
    lib.lathe(p, BLACK, [(1.20, 0.022), (1.25, 0.026)], centre=(0.12, 0.50), n=6)
    block(p, STEEL, (0.56, 1.26, 1.38), (0.685, 1.36, 1.54))
    p.box(REAR, (0.625, 1.37, 1.47), (0.09, 0.05, 0.09))
    return p


# ===== Hay wagon ====================================================================================================
def _bales(p):
    """Square bales in five layers: two across, then three turned the other way over the joint, and so on."""
    for layer, (rows, cols) in enumerate(((5, 2), (4, 3), (5, 2), (4, 3), (3, 1))):
        z, long, deep = 1.05 + 0.42 * layer, 0.70 if cols == 3 else 1.05, 4.9 / rows - 0.03
        if rows == 3:
            deep = 1.1
        for i in range(rows):
            for j in range(cols):
                x, y = (j - (cols - 1) / 2) * (long + 0.03), (i - (rows - 1) / 2) * (deep + 0.03) + 0.1 * (layer % 2)
                block(p, "hay" if (i + j + layer) % 3 else "straw", (x - long / 2, y - deep / 2, z), (x + long / 2, y + deep / 2, z + 0.42))


@piece("FiftiesHayWagon")
def hay_wagon():
    """A flat wooden wagon piled with square bales, with a ladder at its back end."""
    p = lib.Prop("GV_HayWagon_Fifties_01")
    for k in range(8):                                                          # planks of the floor
        x = -1.12 + 0.32 * k
        block(p, PLANK if k % 2 else WOOD, (x - 0.155, -2.70, 0.98), (x + 0.155, 2.70, 1.05))
    for y in (-2.4, -1.2, 0.0, 1.2, 2.4):
        block(p, PLANK, (-1.24, y - 0.05, 0.88), (1.24, y + 0.05, 0.985))
    for s in SIDES:
        block(p, PLANK, (s * 0.42 - 0.06, -2.55, 0.72), (s * 0.42 + 0.06, 2.55, 0.89))
        rod(p, WOOD, (s * 1.02, 2.63, 0.95), (s * 1.02, 2.68, 3.05), 0.045, n=4)
        for y in (-1.75, 1.75):
            wheel(p, (s * 0.92, y, 0.36), 0.36, 0.18, RED)
            block(p, STEEL, (s * 0.42 - 0.09, y - 0.10, 0.34), (s * 0.42 + 0.09, y + 0.10, 0.74))
    for k in range(5):
        rod(p, WOOD, (-1.06, 2.64 + 0.01 * k, 1.30 + 0.40 * k), (1.06, 2.64 + 0.01 * k, 1.30 + 0.40 * k), 0.035, n=4)
    for y in (-1.75, 1.75):
        kit.axle(p, y, 0.36, 0.94, 0.045)
    rod(p, STEEL, (0.0, -1.75, 0.40), (0.0, 1.75, 0.42), 0.045, n=5)
    for s in SIDES:
        rod(p, STEEL, (s * 0.38, -1.80, 0.38), (0.0, -2.90, 0.42), 0.035, n=5)
    rod(p, STEEL, (0.0, -2.84, 0.42), (0.0, -3.92, 0.46), 0.045, n=5)
    block(p, STEEL, (-0.05, -4.06, 0.43), (0.05, -3.86, 0.49))
    _bales(p)
    return p


# ===== Harvester ====================================================================================================
BELTS = ((0.50, 1.10, 0.24), (1.95, 1.62, 0.34), (3.00, 1.40, 0.17))                         # the belt wheels on the left side: y, z, radius


def _thresher(p):
    """The tin body: a tall box that slopes away behind, with doors, belts and a hood where the straw comes out."""
    lib.prism(p, TIN, [(-1.15, 1.00), (-1.15, 2.30), (2.55, 2.30), (3.75, 1.98), (4.15, 1.55), (4.05, 1.20), (3.30, 1.06), (0.60, 0.86), (-0.50, 0.86)], -0.72, 0.72, bevel=0.03, plane="x")
    picture(p, TIN, ORANGE, strip(-1.05, 2.60, 1.98, 2.18))
    for y0, y1 in ((-0.85, 0.10), (0.24, 1.35), (1.50, 2.60)):
        picture(p, TIN, STEEL, strip(y0, y1, 1.22, 1.80))
        picture(p, STEEL, TIN, strip(y0 + 0.03, y1 - 0.03, 1.25, 1.77))
    for y, z, r in BELTS:
        lib.lathe(p, ORANGE, [(0.70, r), (0.83, r), (0.83, r * 0.7), (0.80, r * 0.6), (0.80, 0.02)], centre=(y, z), axis="x", n=12)
    for (ya, za, ra), (yb, zb, rb) in zip(BELTS, BELTS[1:]):
        for side in SIDES:
            lean = side / hypot(yb - ya, zb - za)
            (ny, nz) = (-(zb - za) * lean, (yb - ya) * lean)
            rod(p, BLACK, (0.765, ya + ny * ra, za + nz * ra), (0.765, yb + ny * rb, zb + nz * rb), 0.018, n=3)


def _platform(p):
    """Where the driver sits, up in front: boards, rail, seat, wheel, levers, and an umbrella."""
    block(p, STEEL, (-0.70, -2.02, 1.66), (0.70, -1.10, 1.72))
    for s in SIDES:
        rod(p, STEEL, (s * 0.60, -1.95, 1.67), (s * 0.60, -1.12, 1.15), 0.035, n=4)
    kit.rail(p, [(-0.69, -1.16, 1.72), (-0.69, -1.99, 1.72), (0.66, -1.99, 1.72), (0.66, -1.72, 1.72)], 0.78, ORANGE)
    block(p, STEEL, (-0.14, -1.42, 1.70), (0.14, -1.18, 2.06))
    seat(p, (0.0, -1.35, 2.05), ORANGE)
    helm(p, (0.0, -1.70, 2.36), (0.0, -1.90, 1.70), 0.19)
    for x in (-0.30, -0.40):
        rod(p, STEEL, (x, -1.72, 1.71), (x - 0.02, -1.62, 2.20), 0.014, n=4)
    rod(p, STEEL, (0.30, -1.13, 1.70), (0.30, -1.20, 3.45), 0.022, n=5)
    parasol(p, False, (0.30, -1.20), 0.86, 3.08, 3.44, (ORANGE, CREAM))
    kit.steps(p, 0.76, 1.12, -1.512, (0.44, 1.74), 4)
    block(p, STEEL, (0.70, -1.50, 1.66), (1.16, -1.16, 1.70))


@piece("FiftiesCombine")
def combine():
    """A small harvester that drives itself: the driver sits in the open under an umbrella, behind a reel of wooden bats."""
    p = lib.Prop("GV_Combine_Fifties_01")
    _thresher(p)
    _platform(p)
    for s in SIDES:
        field_wheel(p, (s * 1.24, -0.65, 0.66), 0.66, 0.34, CREAM, lugs=11)
        wheel(p, (s * 0.62, 2.85, 0.38), 0.38, 0.17, CREAM)
        kit.era.round_lamp(p, LAMP, (s * 0.52, -2.05, 1.90), 0.10, 0.12)
        rod(p, STEEL, (s * 0.52, -1.97, 1.88), (s * 0.52, -2.0, 1.69), 0.025, n=4)
        p.box(REAR, (s * 0.55, 3.93, 1.84), (0.12, 0.10, 0.10))
    lib.lathe(p, STEEL, [(-1.20, 0.07), (-0.80, 0.13), (0.80, 0.13), (1.20, 0.07)], centre=(-0.65, 0.66), axis="x", n=8)
    block(p, STEEL, (-0.55, -0.80, 0.62), (0.55, -0.50, 0.95))
    kit.axle(p, 2.85, 0.38, 0.62, 0.05)
    block(p, STEEL, (-0.10, 2.74, 0.36), (0.10, 2.96, 1.06))
    kit.tank(p, TIN, 0.62, (-0.60, 1.00), (2.28, 2.96), 0.18)
    block(p, ORANGE, (-0.50, 1.45, 2.28), (0.50, 2.40, 2.86), cut=0.05)            # the motor's cover, on top
    picture(p, ORANGE, BLACK, strip(1.62, 2.22, 2.42, 2.70))
    rod(p, BLACK, (-0.30, 2.10, 2.84), (-0.30, 2.10, 3.30), 0.035, n=6)
    sweep(p, TIN, [(-0.70, 0.90, 2.42), (-0.96, 0.92, 2.90), (-1.02, 1.60, 3.04), (-1.02, 2.90, 3.00)], 0.11, n=7)              # unloading pipe
    block(p, STEEL, (-0.92, 1.35, 1.92), (-0.60, 1.45, 2.06))
    rod(p, STEEL, (-0.90, 1.40, 2.00), (-1.00, 1.60, 2.98), 0.030, n=4)
    lib.skin(p, TIN, [[(-0.48, y, lo), (0.48, y, lo), (0.48, y, hi), (-0.48, y, hi)] for y, lo, hi in ((-1.05, 0.98, 1.56), (-2.44, 0.34, 0.86))])
    kit.header(p, ORANGE, 1.78, -2.40, tall=0.98)
    kit.reel(p, 1.70, (-3.56, 1.12), 0.52, ORANGE, WOOD, (-2.46, 0.92))
    return p


# ===== Forklift =====================================================================================================
def _mast(p, half, y, tall):
    """Two rails with cross bars, the ram between them, and the carriage with its two forks."""
    for s in SIDES:
        block(p, STEEL, (s * half - 0.045, y - 0.07, 0.08), (s * half + 0.045, y + 0.07, tall))
        block(p, STEEL, (s * 0.20 - 0.05, y - 1.14, 0.205), (s * 0.20 + 0.05, y - 0.14, 0.25))
        block(p, STEEL, (s * 0.20 - 0.05, y - 0.17, 0.13), (s * 0.20 + 0.05, y - 0.125, 0.62))
        rod(p, CHROME, (s * 0.10, y - 0.05, 0.50), (s * 0.10, y - 0.05, tall - 0.10), 0.014, n=3)
    for z in (0.14, tall - 0.14):
        block(p, STEEL, (-half, y - 0.03, z - 0.05), (half, y + 0.05, z + 0.05))
    for z in (0.28, 0.54):
        block(p, STEEL, (-half - 0.10, y - 0.13, z - 0.04), (half + 0.10, y - 0.06, z + 0.04))
    rod(p, CHROME, (0.0, y, 0.15), (0.0, y, tall - 0.12), 0.035, n=7)


@piece("FiftiesForklift")
def forklift():
    """A small forklift with round shoulders and no roof, carrying crates on a pallet."""
    p = lib.Prop("GV_Forklift_Fifties_01")
    block(p, YELLOW, (-0.31, -0.58, 0.22), (0.31, 1.05, 0.62))                    # narrow between the wheels, wide over them
    block(p, YELLOW, (-0.45, -0.19, 0.22), (0.45, 0.43, 0.60), cut=0.04)
    block(p, STEEL, (-0.42, 0.93, 0.26), (0.42, 1.07, 0.50), cut=0.03)
    rows = [(-0.62, 0.34, 0.54, 0.69), (-0.52, 0.44, 0.54, 0.74), (-0.06, 0.46, 0.54, 0.74)]
    lib.skin(p, YELLOW, [[(-w, y, lo), (w, y, lo), (w, y, hi - 0.07), (w - 0.07, y, hi), (-w + 0.07, y, hi), (-w, y, hi - 0.07)] for y, w, lo, hi in rows])
    rows = [(-0.10, 0.45, 0.46, 0.98), (0.55, 0.47, 0.46, 0.98), (0.92, 0.44, 0.46, 0.92), (1.10, 0.34, 0.50, 0.80)]
    lib.skin(p, YELLOW, [[(-w, y, lo), (w, y, lo), (w, y, hi - 0.10), (w - 0.10, y, hi), (-w + 0.10, y, hi), (-w, y, hi - 0.10)] for y, w, lo, hi in rows])
    picture(p, YELLOW, BLACK, strip(0.12, 0.52, 0.62, 0.84))
    for s in SIDES:
        wheel(p, (s * 0.43, -0.48, 0.255), 0.255, 0.20, CREAM, n=12)
        wheel(p, (s * 0.43, 0.68, 0.215), 0.215, 0.16, CREAM, n=12)
        kit.era.round_lamp(p, LAMP, (s * 0.28, -0.63, 0.60), 0.055, 0.06)
        p.box(REAR, (s * 0.27, 1.085, 0.66), (0.08, 0.07, 0.06))
        rod(p, STEEL, (s * 0.27, -0.50, 0.62), (s * 0.27, -0.82, 1.20), 0.035, n=5)
        block(p, STEEL, (s * 0.27 - 0.05, -0.88, 0.16), (s * 0.27 + 0.05, -0.55, 0.30))
    kit.axle(p, -0.48, 0.255, 0.43)
    kit.axle(p, 0.68, 0.215, 0.43)
    _mast(p, 0.27, -0.84, 2.10)
    seat(p, (0.0, 0.24, 0.96), BLACK)
    helm(p, (0.0, -0.14, 1.20), (0.0, -0.34, 0.68), 0.17, 0.7)
    for x in (-0.22, -0.28):
        rod(p, STEEL, (x, -0.34, 0.70), (x, -0.28, 1.02), 0.012, n=4)
    rod(p, BLACK, (0.30, 0.86, 0.88), (0.30, 0.86, 1.34), 0.025, n=5)
    for x in (-0.46, 0.0, 0.46):                                                # the pallet, and what is on it
        block(p, PLANK, (x - 0.05, -1.99, 0.13), (x + 0.05, -0.99, 0.25))
    for k in range(5):
        block(p, WOOD, (-0.52, -2.00 + 0.22 * k, 0.24), (0.52, -2.00 + 0.22 * k + 0.14, 0.28))
    for x, y, z, w, d, h, hue in ((-0.25, -1.50, 0.28, 0.44, 0.86, 0.46, WOOD), (0.25, -1.50, 0.28, 0.44, 0.86, 0.46, "tan"), (0.0, -1.48, 0.74, 0.60, 0.70, 0.42, WOOD)):
        block(p, hue, (x - w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z + h))
        for up in (0.05, h - 0.13):
            block(p, PLANK, (x - w / 2 - 0.012, y - d / 2 - 0.015, z + up), (x + w / 2 + 0.012, y + d / 2 + 0.015, z + up + 0.08))
    return p


# ===== Boat on a trailer ============================================================================================
@piece("FiftiesBoatTrailer")
def boat_trailer():
    """A runabout with fins and a small outboard motor on a trailer with one axle."""
    p = lib.Prop("GV_BoatTrailer_Fifties_01")
    kit.trailer(p, RED, (-3.10, -1.55, 2.30), (0.95,), (0.98, 0.33, 0.16), RED, 0.98, 0.655, (-2.17, 1.00))
    rows = [(-2.26, 0.04, 1.27, 1.21, 1.15), (-2.02, 0.20, 1.265, 1.06, 0.92), (-1.60, 0.46, 1.25, 0.94, 0.74), (-0.90, 0.78, 1.21, 0.82, 0.66), (0.40, 0.90, 1.16, 0.76, 0.66), (1.90, 0.86, 1.14, 0.74, 0.66), (2.20, 0.84, 1.14, 0.74, 0.66)]
    kit.boat(p, (WHITE, TEAL, WHITE), rows, 0.80)
    kit.foredeck(p, WHITE, [(-2.16, 0.10, 1.27), *(r[:3] for r in rows[1:4]), (-0.55, 0.81, 1.195)])
    for s in SIDES:                                                             # tail fins along the back
        lib.skin(p, WHITE, [[(s * (x - 0.10), y, 1.12), (s * (x + 0.005), y, 1.12), (s * (x + 0.02), y, z), (s * (x - 0.03), y, z)] for x, y, z in ((0.885, 0.90, 1.17), (0.87, 1.80, 1.34), (0.85, 2.26, 1.42))])
        sweep(p, CHROME, [(s * (r[1] + 0.005), r[0], r[2] - 0.05) for r in rows], 0.018, n=4)
    for y in (0.20, 1.20):
        block(p, RED, (-0.70, y - 0.20, 0.78), (0.70, y + 0.22, 1.00), cut=0.03)
        block(p, RED, (-0.70, y + 0.14, 0.98), (0.70, y + 0.26, 1.30), cut=0.03)
    lib.skin(p, "clear_white", [[(x, y + d, z) for x, y, z in ((-0.70, -0.62, 1.22), (0.0, -0.84, 1.26), (0.70, -0.62, 1.22), (0.60, -0.46, 1.52), (0.0, -0.68, 1.55), (-0.60, -0.46, 1.52))] for d in (0.0, 0.025)])
    helm(p, (0.36, -0.24, 1.30), (0.36, -0.62, 1.12), 0.15, 0.9)
    kit.outboard(p, (0.0, 2.20, 1.16), RED, 0.80)
    rod(p, CHROME, (0.0, -1.80, 1.29), (0.0, -1.80, 1.37), 0.025, n=5)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "vehicles")
