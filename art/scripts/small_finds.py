"""Small things for yards, roads, farms and sheds: garden gnomes, US warning signs, two more traffic cones, cow bells and paint tins
(docs/assets/briefs/small-finds.md).

Run through tools/build_site_assets.py, group "small_finds".
"""

from math import cos, pi, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
import fresh_signs as signs
from fresh_lib import Prop, chamfered, lathe, prism, skin, sweep

SKIN, BEARD, BOOT, LEATHER, GRASS, WOOD = "skin", "beard_grey", "shoe_black", "leather_brown", "grass", "wood_dark"
IRON, STEEL, BRASS, COPPER = "metal_dark", "metal_galv", "gold", "copper"
ORANGE, WHITE, BLACK, RUBBER = "basket_orange", "paint_white", "black", "rubber"
YELLOW, RED, LABEL, PAINT = "paint_yellow", "label_red", "label_white", "truck_blue"
BLUE_COAT, HAT, PALE = "fabric_blue", "cap_red", "wood_light"

PIECES, piece = lib.registry()


# ===== Garden gnomes (facing -Y) ====================================================================================
def _head(p, z, hat, lean):
    """Face, nose, eyes, beard and pointed hat of a gnome whose head is centred at height z."""
    lathe(p, SKIN, [(z - 0.045, 0.03), (z - 0.022, 0.048), (z + 0.018, 0.048), (z + 0.042, 0.032)], n=10)
    lathe(p, "pink", [(z - 0.014, 0.008), (z - 0.002, 0.016), (z + 0.01, 0.007)], centre=(0.0, -0.05), n=6)
    for x in (-0.018, 0.018):
        lathe(p, BLACK, [(z + 0.012, 0.004), (z + 0.022, 0.006)], centre=(x, -0.044), n=6)
    beard = [(0.0, z - 0.135), (0.03, z - 0.095), (0.052, z - 0.05), (0.05, z - 0.012), (0.018, z - 0.018), (0.0, z - 0.024),
             (-0.018, z - 0.018), (-0.05, z - 0.012), (-0.052, z - 0.05), (-0.03, z - 0.095)]
    prism(p, BEARD, beard, -0.062, -0.034, bevel=0.007, plane="y")
    brim = z + 0.028
    tube = [(brim, 0.06, 0.0), (brim + 0.012, 0.055, 0.0), (brim + 0.07, 0.034, lean * 0.2), (brim + 0.125, 0.017, lean * 0.6),
            (brim + 0.165, 0.003, lean)]
    skin(p, hat, [inlay.ring(10, r, h, 0.0, dy) for h, r, dy in tube])


def _body(p, z, coat):
    """The tunic from its hem at height z to the shoulders, with a belt and buckle."""
    lathe(p, coat, [(z, 0.078), (z + 0.01, 0.084), (z + 0.075, 0.07), (z + 0.13, 0.052), (z + 0.15, 0.03)], n=10)
    lathe(p, WOOD, [(z + 0.04, 0.0795), (z + 0.044, 0.083), (z + 0.062, 0.0785), (z + 0.064, 0.0735)], n=10)
    lib.block(p, BRASS, (-0.016, -0.0875, z + 0.036), (0.016, -0.074, z + 0.066), cut=0.004)


def _arm(p, coat, path):
    """A sleeve along `path` from the shoulder, with a hand on the end."""
    sweep(p, coat, path, 0.02, n=6)
    x, y, z = path[-1]
    lathe(p, SKIN, [(z - 0.022, 0.01), (z - 0.01, 0.022), (z + 0.01, 0.022), (z + 0.022, 0.01)], centre=(x, y), n=8)


def _base(p, radius=0.12):
    lathe(p, GRASS, [(0.0, radius), (0.012, radius * 0.97), (0.026, radius * 0.8)], n=12)


def _boots(p, z, y=0.0):
    for x in (-0.034, 0.034):
        prism(p, BOOT, chamfered(x, y - 0.035, 0.028, 0.055, 0.016), z, z + 0.04, bevel=0.01)


def _legs(p, z0, z1):
    for x in (-0.032, 0.032):
        sweep(p, "denim", [(x, -0.005, z0), (x, 0.0, z1)], 0.025, n=8)


@piece("GnomeLantern")
def gnome_lantern():
    """A standing gnome holding up a lantern."""
    p = Prop("GD_Gnome_Lantern_01")
    _base(p)
    _boots(p, 0.02)
    _legs(p, 0.052, 0.11)
    _body(p, 0.095, BLUE_COAT)
    _head(p, 0.272, HAT, 0.02)
    _arm(p, BLUE_COAT, [(-0.04, 0.0, 0.215), (-0.082, -0.01, 0.175), (-0.092, -0.03, 0.13)])
    _arm(p, BLUE_COAT, [(0.04, 0.0, 0.215), (0.09, -0.02, 0.19), (0.12, -0.04, 0.215)])
    x, y = 0.12, -0.04
    sweep(p, IRON, [(x, y, 0.2), (x, y - 0.002, 0.168)], 0.004, n=4)
    lathe(p, IRON, [(0.146, 0.034), (0.162, 0.022), (0.17, 0.006)], centre=(x, y), n=8)
    lathe(p, "glow_amber", [(0.098, 0.022), (0.148, 0.022)], centre=(x, y), n=8)
    lathe(p, IRON, [(0.086, 0.03), (0.1, 0.028)], centre=(x, y), n=8)
    for k in range(4):
        dx, dy = 0.024 * cos(pi * k / 2 + pi / 4), 0.024 * sin(pi * k / 2 + pi / 4)
        sweep(p, IRON, [(x + dx, y + dy, 0.095), (x + dx, y + dy, 0.152)], 0.0035, n=4)
    return p


@piece("GnomeShovel")
def gnome_shovel():
    """A standing gnome leaning both hands on a shovel."""
    p = Prop("GD_Gnome_Shovel_01")
    _base(p)
    _boots(p, 0.02, 0.012)
    _legs(p, 0.052, 0.11)
    _body(p, 0.095, "fabric_green")
    _head(p, 0.272, HAT, -0.015)
    y = -0.108
    sweep(p, PALE, [(0.0, y, 0.085), (0.0, y, 0.2)], 0.008, n=6)
    sweep(p, WOOD, [(-0.028, y, 0.2), (0.028, y, 0.2)], 0.009, n=6)
    blade = [(-0.038, 0.095), (-0.036, 0.045), (0.0, 0.015), (0.036, 0.045), (0.038, 0.095)]
    prism(p, STEEL, blade, y - 0.006, y + 0.006, bevel=0.002, plane="y")
    for side in (-1, 1):
        _arm(p, "fabric_green", [(side * 0.04, 0.0, 0.215), (side * 0.072, -0.05, 0.19), (side * 0.024, y + 0.004, 0.197)])
    return p


@piece("GnomeFishing")
def gnome_fishing():
    """A gnome sitting on a toadstool with a fishing rod, the float hanging in front."""
    p = Prop("GD_Gnome_Fishing_01")
    _base(p, 0.13)
    lathe(p, "horn_cream", [(0.018, 0.042), (0.03, 0.034), (0.085, 0.03)], centre=(0.0, 0.025), n=10)
    lathe(p, HAT, [(0.072, 0.06), (0.082, 0.092), (0.098, 0.085), (0.112, 0.05)], centre=(0.0, 0.025), n=12)
    for a in (20, 100, 160, 250, 320):
        x, y = 0.07 * cos(radians(a)), 0.025 + 0.07 * sin(radians(a))
        lathe(p, WHITE, [(0.092, 0.012), (0.109, 0.007)], centre=(x, y), n=6)
    for x in (-0.032, 0.032):
        sweep(p, "denim", [(x, 0.01, 0.125), (x, -0.095, 0.122), (x, -0.108, 0.055)], 0.022, n=8)
        prism(p, BOOT, chamfered(x, -0.128, 0.027, 0.045, 0.015), 0.018, 0.062, bevel=0.01)
    _body(p, 0.11, "cloth_red")
    _head(p, 0.287, "fabric_mustard", 0.02)
    for side in (-1, 1):
        _arm(p, "cloth_red", [(side * 0.04, 0.0, 0.23), (side * 0.07, -0.05, 0.18), (side * 0.016, -0.1, 0.175)])
    tip = (0.0, -0.27, 0.32)
    sweep(p, WOOD, [(0.0, -0.07, 0.155), tip], [0.006, 0.0028], n=6)
    sweep(p, IRON, [tip, (0.0, -0.272, 0.06)], 0.0012, n=4)
    lathe(p, RED, [(0.045, 0.003), (0.058, 0.012), (0.064, 0.012)], centre=(0.0, -0.272), n=8)
    lathe(p, WHITE, [(0.0638, 0.0122), (0.07, 0.009), (0.082, 0.002)], centre=(0.0, -0.272), n=8)
    return p


# ===== US warning signs =============================================================================================
_HALF = 0.76 / 2 ** 0.5
_MID = signs.FOOT + _HALF


def _warning(name, symbol, ground=YELLOW):
    """A 30 inch warning diamond: a black edge line round `symbol`, which is given about its own centre."""
    marks = [(BLACK, signs._diamond(_HALF - 0.022, _MID)), (ground, signs._diamond(_HALF - 0.048, _MID))]
    marks += [(colour, [(x, _MID + z) for x, z in shape]) for colour, shape in symbol]
    return signs.sheet_on_post(name, signs._diamond(_HALF, _MID), ground, marks, _MID + _HALF - 0.07, (_MID - 0.36, _MID + 0.34))


def _arrow_up(x, z0, z1, shaft=0.045, head=0.09, neck=0.085):
    s, h, n = shaft / 2, head, z1 - neck
    return [(x - s, z0), (x + s, z0), (x + s, n), (x + h, n), (x, z1), (x - h, n), (x - s, n)]


@piece("StopAhead")
def stop_ahead():

    def octagon(apothem):
        return inlay.regular(8, apothem / cos(pi / 8), 0.0, -0.09, turn=22.5)

    return _warning("GR_Sign_StopAhead_01", [(WHITE, octagon(0.125)), (RED, octagon(0.11)), (BLACK, _arrow_up(0.0, 0.06, 0.235))])


@piece("SignalAhead")
def signal_ahead():
    head = chamfered(0.0, 0.0, 0.09, 0.215, 0.03)
    lamps = [(colour, inlay.regular(12, 0.054, 0.0, z)) for colour, z in ((RED, 0.13), (YELLOW, 0.0), ("tractor_green", -0.13))]
    return _warning("GR_Sign_SignalAhead_01", [(BLACK, head)] + lamps)


@piece("TwoWay")
def two_way():
    down = [(-x, -z) for x, z in _arrow_up(0.0, -0.2, 0.22)]
    return _warning("GR_Sign_TwoWay_01", [(BLACK, _arrow_up(0.095, -0.2, 0.22)), (BLACK, [(x - 0.095, z) for x, z in down])])


@piece("Merge")
def merge():
    branch = [(0.105, -0.225), (0.17, -0.225), (0.17, -0.17), (0.02, 0.04), (0.02, -0.075), (0.105, -0.195)]
    return _warning("GR_Sign_Merge_01", [(BLACK, branch), (BLACK, _arrow_up(-0.02, -0.24, 0.24, shaft=0.08, head=0.105, neck=0.11))])


@piece("RoadWork")
def road_work():
    """The orange worker sign: a figure with a shovel beside a heap."""
    worker = [(-0.135, -0.19), (-0.085, -0.19), (-0.04, -0.075), (0.0, -0.19), (0.05, -0.19), (0.0, -0.02), (0.035, 0.085),
              (-0.03, 0.115), (-0.095, 0.0), (-0.085, -0.075)]
    shovel = [(0.0, 0.058), (0.016, 0.078), (0.135, -0.09), (0.175, -0.095), (0.155, -0.165), (0.105, -0.13), (0.12, -0.105)]
    heap = [(0.075, -0.19), (0.135, -0.135), (0.175, -0.175), (0.215, -0.19)]
    figure = [[(-x, z) for x, z in reversed(shape)] for shape in (worker, shovel, heap)]
    symbol = [(BLACK, inlay.regular(10, 0.047, -0.015, 0.17))] + [(BLACK, shape) for shape in figure]
    return _warning("GR_Sign_RoadWork_01", symbol, ORANGE)


# ===== Traffic cones ================================================================================================
def _cone(name, height, half, foot, collars):
    """A road cone: a square rubber foot, a hollow orange cone and white collars (height fractions) painted in it."""
    p = Prop(name)
    prism(p, RUBBER, chamfered(0.0, 0.0, half, half, half * 0.33), 0.0, foot, bevel=foot * 0.18)
    low, high = half * 0.75, half * 0.17

    def radius(z):
        return low + (high - low) * (z - foot) / (height - foot)

    heights = [foot - 0.005] + [height * f for pair in collars for f in pair] + [height]
    rings = [inlay.ring(16, radius(z), z) for z in heights]
    rings += [inlay.ring(16, radius(z) - 0.006, z) for z in (height, height * 0.84)]
    white = set(range(1, 2 * len(collars), 2))
    inlay.shell(p, rings, lambda band, side: WHITE if band in white else ORANGE, caps=(None, ORANGE))
    return p


@piece("ConeMid")
def cone_mid():
    """The 28 inch cone: a 6 inch collar with a 4 inch one below it."""
    return _cone("GR_TrafficCone_02", 0.71, 0.18, 0.04, ((0.317 / 0.71, 0.418 / 0.71), (0.469 / 0.71, 0.621 / 0.71)))


@piece("ConeSmall")
def cone_small():
    """The 18 inch cone, one 6 inch collar near the top."""
    return _cone("GR_TrafficCone_03", 0.46, 0.13, 0.03, ((0.232 / 0.46, 0.384 / 0.46),))


# ===== Cow bells ====================================================================================================
def _clapper(p, top, bottom, swing=22.0):
    with p.part("Clapper", pivot=(0, 0, top), axis="x", limit=swing):
        sweep(p, IRON, [(0, 0, top + 0.004), (0, 0, bottom + 0.012)], 0.0045, n=6)
        lathe(p, IRON, [(bottom, 0.006), (bottom + 0.008, 0.015), (bottom + 0.022, 0.014), (bottom + 0.03, 0.005)], n=8)


def _bell_ring(hu, hv, z, arch=0.0):
    """A cut-cornered ring of the steel bell at height z; `arch` lifts the middle of the front and back edges."""
    c = min(hu, hv) * 0.4
    plan = [(-hu + c, -hv), (0, -hv), (hu - c, -hv), (hu, -hv + c), (hu, hv - c), (hu - c, hv), (0, hv), (-hu + c, hv), (-hu, hv - c),
            (-hu, -hv + c)]
    lift = (0.35, 1, 0.35, 0, 0, 0.35, 1, 0.35, 0, 0)
    return [(x, y, z + arch * k) for (x, y), k in zip(plan, lift)]


@piece("CowBellSteel")
def cow_bell_steel():
    """The American cow bell: folded steel, wider than deep, a slightly flared and nearly straight mouth, a riveted seam bent over
    down each side and a strap loop on top. It rests on its clapper, which hangs below the rim."""
    p = Prop("FM_CowBell_01")
    rim = 0.017
    shell = [(0.074, 0.046, 0.0, 0.005), (0.059, 0.036, 0.046, 0.0), (0.046, 0.028, 0.135, 0.0), (0.034, 0.02, 0.15, 0.0),
             (0.028, 0.015, 0.143, 0.0), (0.041, 0.023, 0.13, 0.0), (0.054, 0.031, 0.046, 0.0), (0.069, 0.041, 0.0, 0.005)]
    skin(p, "rust_dark", [_bell_ring(hu, hv, rim + z, arch) for hu, hv, z, arch in shell], wrap=True)
    lib.block(p, "rust_dark", (-0.033, -0.019, rim + 0.142), (0.033, 0.019, rim + 0.151))
    for side in (-1, 1):
        seam = [(side * x, rim + z)
                for x, z in ((0.072, 0.0), (0.081, 0.0), (0.065, 0.046), (0.052, 0.136), (0.044, 0.136), (0.057, 0.046))]
        prism(p, "rust", seam, -0.007, 0.007, bevel=0.0015, plane="y")
        for x, z in ((0.0724, 0.027), (0.0613, 0.072), (0.055, 0.113)):
            lathe(p, IRON, [(side * (x - 0.002), 0.0055), (side * (x + 0.004), 0.003)], centre=(0.0, rim + z), axis="x", n=8)
    loop = [(-0.024, 0.148), (-0.022, 0.176), (0.022, 0.176), (0.024, 0.148)]
    sweep(p, IRON, [(x, 0, rim + z) for x, z in loop], 0.0055, n=6)
    _clapper(p, rim + 0.142, 0.0, swing=10.0)
    return p


@piece("CowBellBrass")
def cow_bell_brass():
    """A round cast brass bell on a short leather strap with a buckle, standing on its mouth."""
    p = Prop("FM_CowBell_02")
    lathe(p, BRASS, [(0.0, 0.058), (0.012, 0.053), (0.06, 0.04), (0.085, 0.024), (0.092, 0.008), (0.084, 0.008), (0.078, 0.02),
                     (0.055, 0.034), (0.008, 0.047), (0.0, 0.05)], n=14, wrap=True)
    lathe(p, BRASS, [(0.081, 0.011), (0.0925, 0.009)], n=8)
    sweep(p, BRASS, [(-0.016, 0, 0.086), (-0.016, 0, 0.12), (0.016, 0, 0.12), (0.016, 0, 0.086)], 0.0055, n=6)
    loop = [(0.0, y, z) for y, z in ((0.0, 0.103), (-0.034, 0.117), (-0.04, 0.157), (0.0, 0.181), (0.04, 0.157), (0.034, 0.117))]
    sweep(p, LEATHER, loop, 0.0075, n=6, closed=True)          # across the lug, through its hole
    lib.block(p, STEEL, (-0.012, 0.029, 0.128), (0.012, 0.049, 0.146), cut=0.003)
    _clapper(p, 0.082, 0.01)
    return p


# ===== Paint tins ===================================================================================================
def _label(p, radius, bands):
    """A printed label round a wall whose radius at height z is radius(z): (colour, z0, z1) bands, edge to edge."""
    for colour, z0, z1 in bands:
        outer = [(z0, radius(z0) + 0.0015), (z1, radius(z1) + 0.0015)]
        lathe(p, colour, outer + [(z1, radius(z1) - 0.0015), (z0, radius(z0) - 0.0015)], n=14 if radius(0) < 0.1 else 16, wrap=True)


def _pail_radius(z):
    return 0.134 + (z - 0.008) * (0.148 - 0.134) / 0.312


def _bail(p, radius, z, drop, reach, wire):
    """A wire handle from two ears at height z, hanging down the front."""
    for side in (-1, 1):
        lathe(p, IRON, [(side * (radius - 0.004), wire * 3), (side * (radius + wire + 0.003), wire * 3)], centre=(0, z), axis="x", n=6)
    out = radius + wire
    hang = [(out * cos(radians(a)), -(out + reach) * sin(radians(a)), z - drop * sin(radians(a))) for a in (30, 60, 90, 120, 150)]
    sweep(p, IRON, [(out, 0, z)] + hang + [(-out, 0, z)], wire, n=4)


@piece("PaintQuart")
def paint_quart():
    """A shut quart tin."""
    p = Prop("GT_PaintCan_02")
    lathe(p, STEEL, [(0.0, 0.05), (0.004, 0.056), (0.008, 0.053), (0.114, 0.053), (0.118, 0.056), (0.123, 0.054), (0.123, 0.048),
                     (0.119, 0.046), (0.119, 0.04), (0.126, 0.038)], n=14)
    _label(p, lambda z: 0.053, ((PAINT, 0.022, 0.048), (LABEL, 0.048, 0.074), (PAINT, 0.074, 0.1)))
    return p


@piece("PaintPail")
def paint_pail():
    """A five gallon pail with its lid pressed on and a wire handle with a grip."""
    p = Prop("GT_PaintCan_03")
    lathe(p, WHITE, [(0.0, 0.128), (0.008, 0.134), (0.32, 0.148), (0.322, 0.155), (0.334, 0.155), (0.336, 0.15), (0.35, 0.151),
                     (0.352, 0.157), (0.368, 0.156), (0.372, 0.146), (0.368, 0.13)], n=16)
    _label(p, _pail_radius, ((PAINT, 0.08, 0.135), (LABEL, 0.135, 0.195), (PAINT, 0.195, 0.25)))
    _bail(p, 0.149, 0.305, 0.13, 0.03, 0.004)
    lathe(p, PALE, [(-0.04, 0.011), (0.04, 0.011)], centre=(-0.183, 0.175), axis="x", n=8)
    return p


@piece("PaintOpen")
def paint_open():
    """An open gallon tin with a brush laid across its rim and the lid beside it, paint side up."""
    p = Prop("GT_PaintCan_04")
    lathe(p, STEEL, [(0.0, 0.078), (0.006, 0.084), (0.012, 0.08), (0.164, 0.08), (0.17, 0.084), (0.176, 0.082), (0.176, 0.074),
                     (0.01, 0.074)], n=14)
    lathe(p, PAINT, [(0.009, 0.0745), (0.135, 0.0745)], n=14)
    _label(p, lambda z: 0.08, ((LABEL, 0.04, 0.075), (PAINT, 0.075, 0.095), (LABEL, 0.095, 0.13)))
    _bail(p, 0.08, 0.15, 0.075, 0.01, 0.003)
    lib.block(p, PALE, (-0.135, -0.011, 0.1755), (-0.02, 0.011, 0.19), cut=0.004)
    lib.block(p, STEEL, (-0.022, -0.028, 0.175), (0.022, 0.028, 0.192), cut=0.003)
    lib.block(p, "hair_blond", (0.021, -0.027, 0.1765), (0.068, 0.027, 0.19))
    lib.block(p, PAINT, (0.067, -0.027, 0.177), (0.092, 0.027, 0.1895), cut=0.005)
    lid = (0.19, -0.02)
    lathe(p, STEEL, [(0.0, 0.074), (0.004, 0.08), (0.008, 0.08), (0.009, 0.072), (0.013, 0.068)], centre=lid, n=14)
    lathe(p, PAINT, [(0.0125, 0.062), (0.0145, 0.055)], centre=lid, n=12)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Props")
