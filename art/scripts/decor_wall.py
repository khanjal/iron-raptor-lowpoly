"""Wall pieces and paper (decor.py builds them). Recognisable at 256 px:
  landscape      a moulded wooden frame round two hills and a sun
"""

from math import cos, pi, radians, sin

from mathutils import Vector

import common
from props_lib import Prop, lathe
from decor_shapes import *  # noqa: F403  NOSONAR: the shared shapes and colour names


@piece("walldecor", "Frame_Landscape")
def frame_landscape():
    p = Prop("GD_Frame_Landscape_01")
    w, h = 0.60, 0.45

    def loop(inset, y):
        x, z = w / 2 - inset, h / 2 - inset
        return [Vector((-x, y, -z)), Vector((x, y, -z)), Vector((x, y, z)), Vector((-x, y, z))]

    moulding = [(0.0, 0.015), (0.0, -0.012), (0.014, -0.021), (0.030, -0.018), (0.046, -0.008), (0.046, 0.015), (0.0, 0.015)]
    p.loft_rings(WOOD_DARK, [loop(i, y) for i, y in moulding], cap=False)
    p.poly("tile_blue", loop(0.040, 0.0), facing=(0, -1, 0))                      # the sky: one face, in the moulding
    far = [(-0.259, -0.184), (0.259, -0.184), (0.259, 0.006), (0.150, 0.066), (0.020, -0.016), (-0.120, -0.052), (-0.259, -0.030)]
    near = [(-0.257, -0.182), (0.257, -0.182), (0.257, -0.096), (0.060, -0.062), (-0.110, 0.022), (-0.257, -0.058)]
    prism(p, "grass", far, -0.0022, 0.002)
    prism(p, "pine", near, -0.0042, 0.003)
    prism(p, YELLOW, star(-0.100, 0.100, 0.040, 0.0394, 6), -0.0030, 0.0025)
    return p
