"""Lamps and lights (decor.py builds them). Recognisable at 256 px:
  chandelier     six brass arms with candles on a heavy chain
  candle         a chamberstick: copper tray and finger loop, a dripping candle, a teardrop flame
"""

from math import cos, pi, radians, sin

from mathutils import Vector

import common
from props_lib import Prop, lathe
from decor_shapes import *  # noqa: F403  NOSONAR: the shared shapes and colour names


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


@piece("lamps", "Chandelier")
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


@piece("lamps", "Candle")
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
