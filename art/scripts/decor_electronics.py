"""Electronics (decor.py builds them). Recognisable at 256 px:
  CRT television a grey set with a round-cornered screen and rabbit ears on a low wooden cabinet, a stepped back
  radio          a 1950s table radio: slatted speaker, round dial, two knobs, a handle, a whip aerial
  monitor        a thin flat screen on a neck and an oval foot
  laptop         an open clamshell with rows of keys, a trackpad and a tilted screen
"""

from math import cos, pi, radians, sin

from mathutils import Vector

import common
from props_lib import Prop, lathe
from decor_shapes import *  # noqa: F403  NOSONAR: the shared shapes and colour names


@piece("electronics", "TV_CRT")
def tv_crt():
    p = Prop("GD_TV_CRT_01")
    for sx in (-1, 1):
        for y in (-0.190, 0.190):
            post(p, TRIM, (sx * 0.270, y, 0.0), (sx * 0.250, y * 0.95, 0.065), 0.014, 0.024)
    block(p, WOOD_DARK, (0, -0.005), (0.600, 0.460), 0.012, 0.055, 0.345, steps=1)
    block(p, WOOD_DARK, (0, -0.012), (0.600, 0.476), 0.012, 0.340, 0.366, steps=1)
    for sx in (-1, 1):
        prism(p, WOOD_DARK, turned(sx * 0.140, 0.197, 0.262, 0.236), -0.243, -0.232)
        p.cyl(YELLOW, (sx * 0.030, -0.247, 0.210), 0.012, 0.012, n=8, axis="y")
    slab(p, GREY, (0, 0.557), (0.560, 0.388), 0.050, -0.236, 0.130, 0.016, steps=1)
    slab(p, METAL, (-0.070, 0.557), (0.384, 0.332), 0.085, -0.244, -0.230, 0.004)
    slab(p, SCREEN, (-0.070, 0.557), (0.350, 0.298), 0.075, -0.250, -0.238, 0.007)
    for z in (0.680, 0.605):
        p.cyl(METAL, (0.200, -0.240, z), 0.030, 0.016, n=8, axis="y")
        p.box(WHITE, (0.200, -0.2485, z + 0.015), (0.006, 0.003, 0.022))
    for k in range(4):
        p.box(METAL, (0.200, -0.236, 0.425 + 0.032 * k), (0.096, 0.008, 0.014))
    slab(p, GREY, (0, 0.545), (0.440, 0.300), 0.040, 0.122, 0.272, 0.014, steps=1)
    slab(p, GREY, (0, 0.530), (0.280, 0.200), 0.030, 0.264, 0.376, 0.012, steps=1)
    for k in range(3):
        p.box(METAL, (0, 0.165 + 0.035 * k, 0.695), (0.300, 0.016, 0.006))
        p.box(METAL, (0, 0.378, 0.490 + 0.036 * k), (0.200, 0.004, 0.014))
    lathe(p, METAL, [(0.750, 0.055), (0.776, 0.030)], n=8, cy=-0.04)
    for s in (-1, 1):
        tube(p, GALV, [(s * 0.012, -0.04, 0.770), (s * 0.165, -0.04, 0.832)], 0.0045, n=4)
        blob(p, GALV, (s * 0.165, -0.04, 0.832), (0.008, 0.008, 0.008), n=5, rings=1)
    return p


@piece("electronics", "Radio_Retro")
def radio_retro():
    p = Prop("GD_Radio_Retro_01")
    for sx in (-1, 1):
        for y in (-0.045, 0.060):
            post(p, BLACK, (sx * 0.150, y, 0.0), (sx * 0.150, y, 0.022), 0.012, 0.017)
    slab(p, WOOD_LIGHT, (0, 0.142), (0.400, 0.256), 0.055, -0.078, 0.085, 0.016)
    slab(p, SHADE, (-0.076, 0.142), (0.196, 0.190), 0.030, -0.086, -0.070, 0.004)
    for k in range(5):
        p.box(WOOD_DARK, (-0.076, -0.0875, 0.082 + 0.030 * k), (0.166, 0.006, 0.012))
    p.cyl(COPPER, (0.100, -0.082, 0.180), 0.066, 0.012, n=14, axis="y")
    p.cyl(SHADE, (0.100, -0.088, 0.180), 0.054, 0.006, n=14, axis="y")
    p.box(RED, (0.114, -0.0920, 0.196), (0.007, 0.004, 0.052), rot=(0, 40, 0))
    p.cyl(BLACK, (0.100, -0.092, 0.180), 0.009, 0.008, n=6, axis="y")
    for x in (0.064, 0.140):
        p.cyl(BLACK, (x, -0.087, 0.078), 0.022, 0.022, n=8, axis="y", top_radius=0.022)
    handle = [(-0.110, 0, 0.262), (-0.092, 0, 0.305), (-0.050, 0, 0.320), (0.050, 0, 0.320), (0.092, 0, 0.305), (0.110, 0, 0.262)]
    tube(p, BLACK, handle, 0.010, n=6)
    post(p, GALV, (0.150, 0.050, 0.262), (0.150, 0.050, 0.285), 0.013, 0.010)
    tube(p, GALV, [(0.150, 0.050, 0.278), (0.190, 0.050, 0.512)], [0.0050, 0.0035], n=5)
    blob(p, GALV, (0.1902, 0.050, 0.512), (0.007, 0.007, 0.007), n=5, rings=1)
    return p


@piece("electronics", "Monitor")
def monitor():
    p = Prop("GD_Monitor_01")
    block(p, GREY, (0, 0), (0.260, 0.200), 0.070, 0.0, 0.020, steps=3)
    side_prism(p, GREY, [(0.040, 0.015), (0.020, 0.200), (0.052, 0.200), (0.082, 0.015)], 0.035, 0.008)
    slab(p, GREY, (0, 0.300), (0.460, 0.310), 0.020, -0.010, 0.030, 0.006)
    slab(p, GREY, (0, 0.295), (0.260, 0.180), 0.050, 0.022, 0.060, 0.014)
    prism(p, SCREEN, turned(0, 0.308, 0.424, 0.262), -0.014, -0.006)
    p.box("glow_green", (0.190, -0.011, 0.160), (0.014, 0.004, 0.006))
    return p


@piece("electronics", "Laptop")
def laptop():
    p = Prop("GD_Laptop_01")
    block(p, GREY, (0, 0), (0.340, 0.240), 0.018, 0.0, 0.018, 0.004)
    for row in range(4):
        for k in range(9):
            p.box(BLACK, (-0.128 + 0.032 * k, -0.008 + 0.027 * row, 0.0185), (0.026, 0.020, 0.004))
    p.box(METAL, (0, -0.070, 0.0182), (0.110, 0.062, 0.002))
    lid = [(0.098, 0.016), (0.140, 0.244), (0.151, 0.242), (0.110, 0.012)]
    side_prism(p, GREY, lid, 0.170, 0.004)
    screen = [(0.1018, 0.040), (0.1360, 0.226), (0.1400, 0.226), (0.1058, 0.040)]
    side_prism(p, SCREEN, screen, 0.152, 0.001)
    return p
