"""Lamps and lights (decor.py builds them). Recognisable at 256 px:
  chandelier     six brass arms with candles on a heavy chain
  floor lamp     a domed foot, a slim pole and a wide drum shade
  desk lamp      two jointed arms and a yellow cone head
  ceiling shade  a domed pendant on a flex, the bulb showing
  fluorescent    a long tray with two white tubes
  kerosene lamp  a copper font, a flame in a clear glass chimney, a wire bail
  neon sign      red OPEN letters inside a cyan border
  candle         a chamberstick: copper tray and finger loop, a dripping candle, a teardrop flame
"""

from math import cos, pi, radians, sin

from mathutils import Vector

import common
from props_lib import Prop, lathe
from decor_shapes import (BLACK, COPPER, FLAME, GALV, LAMPS, METAL, RED, SHADE, WHITE, YELLOW, blob, block, flame, hoop, piece, post, rrect, shell,
                          side_prism, slab, tube)


def _chandelier_arm(p, angle):
    ux, uy = cos(angle), sin(angle)

    def at(r, z):
        return (ux * r, uy * r, z)

    path = [at(0.025, -0.440), at(0.095, -0.515), at(0.210, -0.515), at(0.290, -0.425)]
    tube(p, COPPER, path, 0.009, n=4)
    x, y, _ = at(0.290, 0)
    lathe(p, COPPER, [(-0.432, 0.010), (-0.404, 0.027)], n=6, cx=x, cy=y)
    lathe(p, WHITE, [(-0.406, 0.012), (-0.322, 0.012)], n=5, cx=x, cy=y)
    flame(p, (x, y, -0.325), 0.016, 0.060, n=4)


@piece(LAMPS, "Chandelier")
def chandelier():
    p = Prop("GD_Chandelier_01")
    lathe(p, COPPER, [(-0.040, 0.022), (-0.022, 0.060), (0.0, 0.068)], n=8)
    for k, z in enumerate((-0.069, -0.124, -0.179)):
        hoop(p, BLACK, (0, 0, z), 0.026, 0.036, 0.0095, turn=20 + 90 * (k % 2), n=5)
    body = [(-0.548, 0.012), (-0.505, 0.050), (-0.462, 0.040), (-0.425, 0.048), (-0.385, 0.018),
            (-0.305, 0.015), (-0.262, 0.038), (-0.232, 0.020), (-0.206, 0.012)]
    lathe(p, COPPER, body, n=8)
    lathe(p, COPPER, [(-0.600, 0.0005), (-0.575, 0.022), (-0.545, 0.008)], n=8)
    for k in range(6):
        _chandelier_arm(p, k * pi / 3)
    return p


@piece(LAMPS, "Candle")
def candle():
    p = Prop("GD_Candle_01")
    dish = [(0, 0.030), (0.008, 0.041), (0.020, 0.043), (0.020, 0.037), (0.009, 0.031)]
    lathe(p, COPPER, dish, n=10)
    lathe(p, COPPER, [(0.006, 0.015), (0.018, 0.021), (0.036, 0.022), (0.036, 0.017)], n=8)
    lathe(p, WHITE, [(0.028, 0.0155), (0.162, 0.0150), (0.172, 0.0125)], n=8)
    for a, z, length in ((250, 0.150, 0.022), (170, 0.158, 0.013), (330, 0.156, 0.017)):
        ang = radians(a)
        blob(p, WHITE, (0.0148 * cos(ang), 0.0148 * sin(ang), z), (0.0045, 0.0045, length), n=5, rings=2)
    post(p, BLACK, (0, 0, 0.170), (0.001, 0, 0.183), 0.0022, 0.0018, n=4)
    flame(p, (0, 0, 0.178), 0.0125, 0.042)
    hoop(p, COPPER, (0.047, 0, 0.018), 0.010, 0.012, 0.0035, n=8)
    return p


@piece(LAMPS, "FloorLamp")
def floor_lamp():
    """A standard lamp: a domed foot, a slim pole with brass collars, a hollow drum shade on three spokes."""
    p = Prop("GD_FloorLamp_01")
    lathe(p, METAL, [(0.0, 0.170), (0.022, 0.170), (0.042, 0.115), (0.062, 0.030)], n=12)
    post(p, METAL, (0, 0, 0.055), (0, 0, 1.625), 0.018, 0.015, n=8)
    for z in (0.080, 0.800, 1.400):
        lathe(p, METAL, [(z - 0.022, 0.020), (z - 0.008, 0.031), (z + 0.008, 0.031), (z + 0.022, 0.020)], n=8)
    tube(p, METAL, [(0, -0.012, 1.245), (0, -0.046, 1.232), (0, -0.048, 1.190)], 0.005, n=4)
    blob(p, METAL, (0, -0.048, 1.180), (0.014, 0.014, 0.018), n=6, rings=2)
    shell(p, SHADE, [(1.440, 0.220), (1.740, 0.135), (1.740, 0.124), (1.440, 0.209)], n=14)
    for z, r in ((1.446, 0.221), (1.729, 0.139)):
        shell(p, METAL, [(z - 0.008, r), (z + 0.008, r - 0.001), (z + 0.008, r - 0.016), (z - 0.008, r - 0.015)], n=14)
    for k in range(3):
        a = radians(90 + 120 * k)
        tube(p, METAL, [(0, 0, 1.600), (0.166 * cos(a), 0.166 * sin(a), 1.600)], 0.005, n=4)
    blob(p, FLAME, (0, 0, 1.545), (0.040, 0.040, 0.050), n=8, rings=2)
    return p


@piece(LAMPS, "DeskLamp")
def desk_lamp():
    """A jointed desk lamp: round foot, two thin arms with round joints, a yellow cone head looking down."""
    p = Prop("GD_DeskLamp_01")
    lathe(p, METAL, [(0.0, 0.090), (0.018, 0.090), (0.034, 0.060)], n=12)
    elbow, wrist = (0, 0.078, 0.228), (0, -0.075, 0.372)
    for sx in (-0.014, 0.014):
        tube(p, METAL, [(sx, 0.012, 0.040), (sx, elbow[1], elbow[2])], 0.0055, n=5)
        tube(p, METAL, [(sx, elbow[1], elbow[2]), (sx, wrist[1], wrist[2])], 0.0055, n=5)
    for y, z in ((0.012, 0.042), (elbow[1], elbow[2]), (wrist[1], wrist[2])):
        p.cyl(YELLOW, (0, y, z), 0.016, 0.046, n=8, axis="x")
    tube(p, METAL, [wrist, (0, -0.110, 0.385)], 0.010, n=6)
    tube(p, YELLOW, [(0, -0.098, 0.388), (0, -0.120, 0.375)], [0.020, 0.030], n=10)
    hood = [Vector((0, -0.116, 0.378)), Vector((0, -0.182, 0.322))]
    tube(p, YELLOW, hood, [0.028, 0.064], n=10, cap=False)
    tube(p, YELLOW, [(0, -0.116, 0.378), (0, -0.119, 0.3755)], [0.028, 0.028], n=10)
    blob(p, FLAME, (0, -0.142, 0.357), (0.030, 0.030, 0.030), n=8, rings=2)
    return p


@piece(LAMPS, "CeilingShade")
def ceiling_shade():
    """A pendant: a ceiling rose, a flex, a wide domed shade open underneath with the bulb showing."""
    p = Prop("GD_CeilingShade_01")
    lathe(p, BLACK, [(-0.030, 0.030), (0.0, 0.052)], n=10)
    post(p, BLACK, (0, 0, -0.400), (0, 0, -0.024), 0.006, 0.006, n=5)
    lathe(p, BLACK, [(-0.425, 0.040), (-0.392, 0.022)], n=10)
    shell(p, SHADE, [(-0.590, 0.200), (-0.520, 0.170), (-0.450, 0.096), (-0.418, 0.035), (-0.428, 0.030), (-0.458, 0.084),
                     (-0.524, 0.158), (-0.590, 0.188)], n=14)
    post(p, BLACK, (0, 0, -0.490), (0, 0, -0.420), 0.022, 0.022, n=8)
    blob(p, FLAME, (0, 0, -0.536), (0.062, 0.062, 0.054), n=10, rings=3)
    return p


@piece(LAMPS, "Fluorescent")
def fluorescent():
    """A ceiling strip light: a long metal tray with end caps and two white tubes under it."""
    p = Prop("GD_Fluorescent_01")
    side_prism(p, METAL, [(-0.040, -0.045), (-0.070, -0.012), (-0.070, 0.0), (0.070, 0.0), (0.070, -0.012), (0.040, -0.045)], 0.600, 0.006)
    for sx in (-1, 1):
        block(p, GALV, (sx * 0.605, 0), (0.040, 0.142), 0.010, -0.092, 0.0)
    for y in (-0.032, 0.032):
        p.cyl("enamel_white", (0, y, -0.064), 0.019, 1.180, n=8, axis="x")
        for x in (-0.400, 0.400):
            p.box(METAL, (x, y, -0.048), (0.022, 0.046, 0.016))
    return p


@piece(LAMPS, "KeroseneLamp")
def kerosene_lamp():
    """A hurricane-style oil lamp: copper font, a flame inside a clear glass chimney, a wire bail over the top."""
    p = Prop("GD_KeroseneLamp_01")
    lathe(p, COPPER, [(0.0, 0.052), (0.014, 0.052), (0.028, 0.032), (0.046, 0.054), (0.076, 0.052), (0.100, 0.028), (0.124, 0.032)], n=12)
    lathe(p, METAL, [(0.122, 0.036), (0.140, 0.033)], n=12)
    post(p, METAL, (0, 0, 0.138), (0, 0, 0.150), 0.011, 0.009, n=8)
    p.cyl(COPPER, (0.040, 0, 0.130), 0.009, 0.018, n=8, axis="x")
    flame(p, (0, 0, 0.147), 0.014, 0.052)
    lathe(p, "clear_glass", [(0.138, 0.030), (0.175, 0.044), (0.215, 0.036), (0.268, 0.022)], n=10, cap=False)
    lathe(p, COPPER, [(0.264, 0.026), (0.278, 0.034), (0.286, 0.016)], n=10)
    bail = [(-0.046, 0, 0.074), (-0.056, 0, 0.150), (-0.052, 0, 0.270), (-0.028, 0, 0.318), (0.028, 0, 0.318), (0.052, 0, 0.270),
            (0.056, 0, 0.150), (0.046, 0, 0.074)]
    tube(p, METAL, bail, 0.0035, n=4)
    return p


def _letter(p, x, strokes):
    for stroke in strokes:
        tube(p, "glow_red", [(x + u, -0.006, v) for u, v in stroke], 0.012, n=5)


@piece("decor", "NeonSign")
def neon_sign():
    """An OPEN sign: red neon letters on a black board inside a cyan neon border and a red frame."""
    p = Prop("GD_NeonSign_01")
    slab(p, RED, (0, 0), (1.000, 0.350), 0.045, 0.014, 0.040, 0.006)
    slab(p, BLACK, (0, 0), (0.952, 0.302), 0.030, 0.006, 0.020, 0.004)
    loop = rrect(0, 0, 0.885, 0.240, 0.050, 2)
    tube(p, "glow_cyan", [(x, -0.002, z) for x, z in loop + loop[:2]], 0.008, n=4)
    for x, z in ((-0.33, 0.120), (0.33, 0.120), (-0.33, -0.120), (0.33, -0.120)):
        p.cyl(GALV, (x, 0.001, z), 0.008, 0.014, n=6, axis="y")
    half, high = 0.050, 0.078
    ring = [(half * cos(a), high * sin(a)) for a in (radians(30 * k) for k in range(13))]
    _letter(p, -0.270, [ring])
    _letter(p, -0.090, [[(-half, -high), (-half, high), (half * 0.6, high), (half, high * 0.6), (half, high * 0.3), (half * 0.6, 0), (-half, 0)]])
    _letter(p, 0.090, [[(half, high), (-half, high), (-half, -high), (half, -high)], [(-half, 0), (half * 0.6, 0)]])
    _letter(p, 0.270, [[(-half, -high), (-half, high), (half, -high), (half, high)]])
    for x in (-0.270, -0.090, 0.090, 0.270):
        for z in (-high, high):
            p.cyl(GALV, (x - half, -0.001, z), 0.006, 0.016, n=5, axis="y")
    return p
