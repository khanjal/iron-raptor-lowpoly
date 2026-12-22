"""A plastic drum, a two-drum rack, a heating oil tank, a large propane tank, a tall gas cylinder and an oil can with its funnel
(docs/assets/briefs/containers-street.md).

Run through tools/build_site_assets.py, group "street_tanks".
"""

from math import cos, pi, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_drums
import fresh_inlay as inlay
import fresh_lib as lib
import furniture_shapes as shapes
from fresh_lib import Prop, block, lathe, prism
from mathutils import Matrix, Vector

BLUE, WHITE, BLACK, GALV, IRON = "truck_blue", "paint_white", "black", "metal_galv", "metal_dark"
TANK_GREY, GREEN, BRASS, CONCRETE = "fabric_grey", "tractor_green", "golden", "concrete"
RED, GLASS, MARK = "cloth_red", "clear_glass", "label_red"
HINGE = "hinge"
TAU = 2 * pi

PIECES, piece = lib.registry()


@piece("DrumPlastic")
def drum_plastic():
    """A plastic drum: a smooth wall with two moulded grip rings, a raised handling rim round the domed head and two screw bungs."""
    p = Prop("GC_Drum_Plastic_01")
    wall = [(0.0, 0.255), (0.035, 0.282)]
    for z in (0.3, 0.62):
        wall += [(z - 0.03, 0.282), (z - 0.012, 0.292), (z + 0.012, 0.292), (z + 0.03, 0.282)]
    wall += [(0.83, 0.282), (0.875, 0.265), (0.928, 0.262), (0.93, 0.248), (0.885, 0.242), (0.9, 0.15), (0.905, 0.0005)]
    inlay.turned(p, BLUE, wall, 20)
    for x in (-0.14, 0.14):
        lathe(p, WHITE, [(0.892, 0.05), (0.918, 0.046)], centre=(x, 0.0), n=12)
        lathe(p, WHITE, [(0.916, 0.026), (0.928, 0.024)], centre=(x, 0.0), n=6)
    return p


def _lying_drum(p, centre_z):
    """A closed steel drum on its side, its head to the front and the large bung at the bottom."""
    before = shapes.snapshot(p)
    inlay.turned(p, BLUE, fresh_drums._drum_outer() + [(fresh_drums.TOP, 0.28), (fresh_drums.HEAD_Z, 0.278)], fresh_drums.SIDES)
    fresh_drums._bungs(p, fresh_drums.HEAD_Z)
    turn = Matrix.Rotation(radians(90), 4, "X") @ Matrix.Rotation(radians(90), 4, "Z")
    shapes.move_since(p, before, Matrix.Translation(Vector((0.0, 0.44, centre_z))) @ turn)


def _cradle(p, centre_z, y):
    """A saddle that follows the drum's facets, on a cross rail."""
    angles = [radians(225 + 22.5 * k) for k in range(5)]
    outer = [(0.314 * cos(a), centre_z + 0.314 * sin(a)) for a in angles]
    inner = [(0.282 * cos(a), centre_z + 0.282 * sin(a)) for a in angles]
    inlay.ribbon(p, IRON, outer, inner, y - 0.022, y + 0.022, lambda x, z, t: Vector((x, t, z)))
    block(p, IRON, (-0.42, y - 0.022, centre_z - 0.343), (0.42, y + 0.022, centre_z - 0.305))


def _tap(p, z):
    """A brass tap screwed into the lower bung, spout down, its lever on top."""
    lathe(p, BRASS, [(-0.53, 0.022), (-0.43, 0.022)], centre=(0.0, z), axis="y", n=8)
    lathe(p, BRASS, [(-0.53, 0.028), (-0.49, 0.028)], centre=(0.0, z), axis="y", n=8)
    inlay.bar(p, BRASS, [(0.0, -0.51, z - 0.02), (0.0, -0.51, z - 0.075)], 0.015, n=8)
    block(p, RED, (-0.008, -0.517, z + 0.025), (0.008, -0.503, z + 0.055))
    block(p, RED, (-0.042, -0.518, z + 0.05), (0.042, -0.502, z + 0.066), cut=0.003)


@piece("DrumRack")
def drum_rack():
    """A welded rack with two drums lying one above the other, a tap in each and a drip tray under them."""
    p = Prop("GC_DrumRack_01")
    low, high = 0.52, 1.17
    for x in (-0.42, 0.42):
        for y in (-0.38, 0.38):
            block(p, IRON, (x - 0.022, y - 0.022, 0.008), (x + 0.022, y + 0.022, high - 0.1))
            block(p, IRON, (x - 0.05, y - 0.05, 0.0), (x + 0.05, y + 0.05, 0.012))
        for z in (0.1, low - 0.335, high - 0.335):
            block(p, IRON, (x - 0.018, -0.38, z - 0.008), (x + 0.018, 0.38, z + 0.026))
    for centre_z in (low, high):
        _lying_drum(p, centre_z)
        for y in (-0.29, 0.29):
            _cradle(p, centre_z, y)
        _tap(p, centre_z - 0.19)
    block(p, IRON, (-0.42, 0.36, 0.095), (0.42, 0.4, 0.125))
    block(p, GALV, (-0.22, -0.78, 0.0), (0.22, -0.4, 0.008))
    for x0, x1, y0, y1 in ((-0.22, 0.22, -0.78, -0.768), (-0.22, 0.22, -0.412, -0.4), (-0.22, -0.208, -0.768, -0.412),
                           (0.208, 0.22, -0.768, -0.412)):
        block(p, GALV, (x0, y0, 0.006), (x1, y1, 0.05))
    return p


def _oval(half, low, high):
    """An upright flat-sided oval: (y, z) round a lower and an upper half circle of radius `half`."""
    bottom = [(half * cos(radians(a)), low + half * sin(radians(a))) for a in range(180, 361, 20)]
    top = [(half * cos(radians(a)), high + half * sin(radians(a))) for a in range(0, 181, 20)]
    return bottom + top


@piece("OilTank")
def oil_tank():
    """A 275 gallon heating oil tank: an oval shell on four pipe legs, fill and vent pipes and a float gauge on top, a valve low at one end."""
    p = Prop("GC_OilTank_01")
    prism(p, TANK_GREY, _oval(0.345, 0.695, 1.005), -0.7, 0.7, bevel=0.025, plane="x")
    for x in (-0.55, 0.55):
        for y in (-0.2, 0.2):
            lathe(p, IRON, [(0.008, 0.028), (0.45, 0.028)], centre=(x, y), n=8)
            block(p, IRON, (x - 0.055, y - 0.055, 0.0), (x + 0.055, y + 0.055, 0.012))
    lathe(p, IRON, [(1.34, 0.035), (1.392, 0.035)], centre=(-0.45, 0.0), n=10)
    lathe(p, GALV, [(1.385, 0.046), (1.4, 0.046)], centre=(-0.45, 0.0), n=10)
    lathe(p, IRON, [(1.34, 0.022), (1.385, 0.022)], centre=(-0.22, 0.0), n=8)
    lathe(p, GALV, [(1.378, 0.04), (1.388, 0.04), (1.4, 0.012)], centre=(-0.22, 0.0), n=8)
    lathe(p, IRON, [(1.34, 0.034), (1.362, 0.034)], centre=(0.25, 0.0), n=10)
    lathe(p, MARK, [(1.362, 0.01), (1.386, 0.01)], centre=(0.25, 0.0), n=6)
    lathe(p, GLASS, [(1.36, 0.027), (1.39, 0.027), (1.398, 0.015)], centre=(0.25, 0.0), n=10)
    lathe(p, IRON, [(0.69, 0.02), (0.775, 0.02)], centre=(0.0, 0.4), axis="x", n=8)
    block(p, BRASS, (0.735, -0.028, 0.372), (0.785, 0.028, 0.428), cut=0.006)
    lathe(p, BRASS, [(0.42, 0.008), (0.455, 0.008)], centre=(0.76, 0.0), n=6)
    block(p, MARK, (0.752, -0.045, 0.45), (0.768, 0.045, 0.462))
    return p


def _saddle(p, x, centre_z, radius):
    """A steel saddle cupping the tank, on a concrete block."""
    arc = [(radius * cos(radians(a)), centre_z + radius * sin(radians(a))) for a in (315, 292.5, 270, 247.5, 225)]
    prism(p, IRON, [(-0.37, 0.145), (0.37, 0.145)] + arc, x - 0.05, x + 0.05, plane="x")
    block(p, CONCRETE, (x - 0.13, -0.41, 0.0), (x + 0.13, 0.41, 0.15), cut=0.012)


def _dome_fittings(p):
    """What the dome lid covers: two valves with their hand wheels and a dial gauge."""
    for x in (-0.075, 0.075):
        lathe(p, BRASS, [(1.1, 0.022), (1.155, 0.022)], centre=(x, -0.03), n=8)
        lathe(p, RED, [(1.153, 0.036), (1.165, 0.036)], centre=(x, -0.03), n=10)
    lathe(p, BRASS, [(1.1, 0.012), (1.14, 0.012)], centre=(0.0, 0.07), n=6)
    lathe(p, "label_white", [(1.138, 0.042), (1.15, 0.042)], centre=(0.0, 0.07), n=10)
    block(p, MARK, (-0.004, 0.068, 1.149), (0.028, 0.072, 1.153))


@piece("PropaneLarge")
def propane_tank_large():
    """A 500 gallon propane tank on two saddles and blocks, its valves in a collar under a hinged dome."""
    p = Prop("GC_PropaneTank_Large_01")
    centre_z, radius = 0.66, 0.475
    ends = ((1.525, 0.06), (1.49, 0.25), (1.41, 0.385), (1.3, 0.455), (1.18, radius))
    profile = [(-x, r) for x, r in ends] + [(x, r) for x, r in ends[::-1]]
    lathe(p, WHITE, profile, centre=(0.0, centre_z), axis="x", n=16)
    for x in (-0.9, 0.9):
        _saddle(p, x, centre_z, radius - 0.004)
    wall = [radians(22.5 * k) for k in range(17)]
    inlay.lattice(p, WHITE, wall, [1.085, 1.19], lambda a, z, w: ((0.17 - 0.008 * w) * cos(a), (0.17 - 0.008 * w) * sin(a), z),
                  lambda i, j: True, wrap=True)
    _dome_fittings(p)
    pivot_y, pivot_z = 0.183, 1.19
    for a, b in ((-0.075, -0.035), (0.035, 0.075)):
        lathe(p, IRON, [(a, 0.012), (b, 0.012)], centre=(pivot_y, pivot_z), axis="x", n=8)
    block(p, IRON, (-0.08, 0.162, 1.13), (0.08, 0.186, 1.185))
    with p.part("Dome", pivot=(0.0, pivot_y, pivot_z), kind=HINGE, axis="x", limit=-105):
        lathe(p, WHITE, [(1.19, 0.182), (1.212, 0.182), (1.245, 0.135), (1.262, 0.07), (1.268, 0.012)], n=16)
        lathe(p, IRON, [(-0.035, 0.012), (0.035, 0.012)], centre=(pivot_y, pivot_z), axis="x", n=8)
    return p


@piece("GasCylinder")
def gas_cylinder():
    """A tall gas cylinder: a foot ring, a painted shoulder and a screwed cap with side slots round the valve."""
    p = Prop("GC_GasCylinder_01")
    profile = ((0.0, 0.108), (0.012, 0.115), (1.1, 0.115), (1.17, 0.108), (1.23, 0.086), (1.265, 0.058), (1.28, 0.04))
    inlay.shell(p, [inlay.ring(16, r, z) for z, r in profile], lambda band, side: WHITE if band >= 2 else GREEN, caps=(GREEN, WHITE))
    lathe(p, IRON, [(0.012, 0.118), (0.05, 0.118)], n=16)
    lathe(p, GALV, [(1.268, 0.062), (1.295, 0.062)], n=16)
    lathe(p, BRASS, [(1.29, 0.018), (1.37, 0.018)], n=8)
    lathe(p, BRASS, [(-0.04, 0.012), (0.04, 0.012)], centre=(0.0, 1.34), axis="x", n=6)
    angles = [radians(22.5 * k) for k in range(17)]
    inlay.lattice(p, GALV, angles, [1.292, 1.315, 1.395, 1.43],
                  lambda a, z, w: ((0.055 - 0.006 * w) * cos(a), (0.055 - 0.006 * w) * sin(a), z),
                  lambda i, j: not (j == 1 and i % 8 in (3, 4)), wrap=True)
    lathe(p, GALV, [(1.428, 0.055), (1.442, 0.045), (1.45, 0.012)], n=16)
    return p


@piece("OilCan")
def oil_can():
    """A pump oiler with a long thin spout and a thumb lever, and a funnel standing beside it on its rim."""
    p = Prop("GC_OilCan_01")
    lathe(p, RED, [(0.0, 0.049), (0.008, 0.053), (0.018, 0.05), (0.092, 0.024), (0.102, 0.02)], n=14)
    lathe(p, GALV, [(0.098, 0.023), (0.116, 0.023)], n=10)
    lathe(p, BRASS, [(0.112, 0.013), (0.138, 0.011)], n=8)
    inlay.bar(p, BRASS, [(0.0, 0.0, 0.128), (-0.028, 0.0, 0.166), (-0.135, 0.0, 0.236)], [0.0075, 0.006, 0.0038], n=8)
    inlay.bar(p, IRON, [(0.008, 0.0, 0.124), (0.06, 0.0, 0.13), (0.076, 0.0, 0.098)], 0.005, n=6)
    funnel = [(0.0, 0.056), (0.008, 0.056), (0.07, 0.013), (0.116, 0.01), (0.116, 0.007), (0.07, 0.009), (0.008, 0.051), (0.0, 0.051)]
    lib.lathe(p, GALV, funnel, centre=(0.135, 0.0), n=14, wrap=True)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Props")
