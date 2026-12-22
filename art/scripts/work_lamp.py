"""GL_WorkLamp_01: a low work lamp on a stand, about a metre high, unlit until the game switches it on.

Run:  blender --python art/scripts/work_lamp.py
Sizes and parts are in docs/assets/briefs/emergency-lights.md. The front (the lens) is -Y; the feet are on z = 0.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import vehicle_lamps as lamp
from fresh_lib import Prop

STAND, SHELL, LENS, CABLE = "metal_dark", "paint_yellow", "office_grey", "black"
HEAD_Z = 0.87                                    # the middle of the lamp head
PIECES, piece = lib.registry()


def stand(p):
    """A rectangle of tube on the floor, a post and a yoke."""
    for x in (-0.20, 0.20):
        lib.sweep(p, STAND, [(x, -0.22, 0.016), (x, 0.22, 0.016)], 0.016, n=6)
        lib.block(p, CABLE, (x - 0.02, -0.25, 0.0), (x + 0.02, -0.215, 0.034))
        lib.block(p, CABLE, (x - 0.02, 0.215, 0.0), (x + 0.02, 0.25, 0.034))
    lib.sweep(p, STAND, [(-0.20, 0.0, 0.016), (0.20, 0.0, 0.016)], 0.016, n=6)
    lib.sweep(p, STAND, [(0.0, 0.0, 0.016), (0.0, 0.0, 0.70)], 0.018, n=8)
    lib.lathe(p, CABLE, ((0.40, 0.027), (0.46, 0.027)), n=8)                     # the height clamp
    lib.block(p, STAND, (-0.19, -0.022, 0.69), (0.19, 0.022, 0.715))
    for s in (-1, 1):
        lib.block(p, STAND, (s * 0.165 - 0.008, -0.022, 0.71), (s * 0.165 + 0.008, 0.022, HEAD_Z + 0.02))
        lib.block(p, CABLE, (s * 0.163 - 0.022, -0.016, HEAD_Z - 0.016), (s * 0.163 + 0.022, 0.016, HEAD_Z + 0.016), cut=0.006)


def head(p):
    """The lamp: a shell, its lens, a wire guard and a handle."""
    lib.block(p, SHELL, (-0.145, -0.05, HEAD_Z - 0.11), (0.145, 0.065, HEAD_Z + 0.11), cut=0.014)
    lib.block(p, SHELL, (-0.09, 0.06, HEAD_Z - 0.07), (0.09, 0.095, HEAD_Z + 0.07), cut=0.01)
    lib.block(p, CABLE, (-0.135, -0.056, HEAD_Z - 0.10), (0.135, -0.048, HEAD_Z + 0.10))
    with lamp.node(p, "C", (0.0, -0.06, HEAD_Z)):
        lib.block(p, LENS, (-0.118, -0.064, HEAD_Z - 0.083), (0.118, -0.054, HEAD_Z + 0.083))
    for z in (HEAD_Z - 0.04, HEAD_Z + 0.04):
        lib.sweep(p, STAND, [(-0.135, -0.05, z), (-0.135, -0.078, z), (0.135, -0.078, z), (0.135, -0.05, z)], 0.005, n=4)
    for x in (-0.05, 0.05):
        lib.sweep(p, STAND, [(x, -0.05, HEAD_Z + 0.10), (x, -0.078, HEAD_Z + 0.095), (x, -0.078, HEAD_Z - 0.095), (x, -0.05, HEAD_Z - 0.10)],
                  0.005, n=4)
    lib.sweep(p, CABLE, [(-0.08, 0.0, HEAD_Z + 0.10), (-0.08, 0.0, HEAD_Z + 0.15), (0.08, 0.0, HEAD_Z + 0.15), (0.08, 0.0, HEAD_Z + 0.10)],
              0.011, n=6)


def cable(p):
    lib.sweep(p, CABLE, [(0.0, 0.09, HEAD_Z - 0.04), (0.0, 0.10, 0.62), (0.0, 0.025, 0.45), (0.0, 0.028, 0.08), (0.04, 0.10, 0.008),
                         (0.18, 0.28, 0.008), (0.34, 0.30, 0.008)], 0.008, n=4)
    lib.block(p, CABLE, (0.33, 0.275, 0.0), (0.39, 0.325, 0.035), cut=0.008)


@piece("WorkLamp_01")
def work_lamp():
    p = Prop("GL_WorkLamp_01")
    stand(p)
    head(p)
    cable(p)
    lamp.marker(p, "Work", "C", (0.0, -0.09, HEAD_Z), "warm", 6.0, 4.0, (0.0, -1.0, -0.35), 0.9)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Props")
