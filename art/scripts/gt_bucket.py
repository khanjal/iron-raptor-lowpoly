"""GT_Bucket_01: a galvanized pail, hollow, with a rolled rim, two ear lugs and a wire bail with a wooden grip that lifts.

Run:  blender --python art/scripts/gt_bucket.py
Sizes and parts are in docs/assets/briefs/farm-extras.md. Front is -Y, the foot is on z = 0; the bail turns about the line
through the lugs (the x axis). At rest it hangs to the front with its grip on the rim, as on a real pail.
"""

import sys
from math import cos, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from fresh_lib import Prop

ZINC, WIRE, GRIP = "metal_galv", "metal_dark", "wood_light"
SIDES = 14
HEIGHT = 0.30
BOTTOM_R, TOP_R, WALL = 0.108, 0.146, 0.006
LUG_Z = HEIGHT - 0.035
BAIL_R = 0.172                # past the rim, so that the bail swings clear of it
BAIL_DOWN = 74.0              # degrees from upright at which the grip lies on the rim
WIRE_R = 0.004

PIECES, piece = lib.registry()


def radius_at(z):
    """The outside of the wall at height z."""
    return BOTTOM_R + (TOP_R - BOTTOM_R) * z / HEIGHT


def body(p):
    wall = ((0.0, BOTTOM_R), (HEIGHT, TOP_R), (HEIGHT, TOP_R - WALL), (0.012, radius_at(0.012) - WALL))
    lib.lathe(p, ZINC, wall, n=SIDES, wrap=True)
    lib.lathe(p, ZINC, ((0.004, radius_at(0.004) - 0.003), (0.016, radius_at(0.016) - 0.003)), n=SIDES)        # the floor
    rim = ((HEIGHT - 0.008, TOP_R + 0.001), (HEIGHT + 0.001, TOP_R + 0.012), (HEIGHT + 0.009, TOP_R - 0.001),
           (HEIGHT + 0.001, TOP_R - 0.012))
    lib.lathe(p, ZINC, rim, n=SIDES, wrap=True)
    bead = ((0.19, radius_at(0.19) - 0.002), (0.197, radius_at(0.197) + 0.005), (0.204, radius_at(0.204) - 0.002))
    lib.lathe(p, ZINC, bead, n=SIDES, wrap=True)
    for side in (-1, 1):
        inner, outer = side * (radius_at(LUG_Z) - 0.012), side * (BAIL_R + 0.006)
        lib.block(p, ZINC, (min(inner, outer), -0.012, LUG_Z - 0.013), (max(inner, outer), 0.012, LUG_Z + 0.011), cut=0.005)


def on_the_bail(x, up):
    """The point `up` from the lugs in the bail's own plane, which leans forward by BAIL_DOWN."""
    return (x, -up * sin(radians(BAIL_DOWN)), LUG_Z + up * cos(radians(BAIL_DOWN)))


def bail(p):
    """A half circle of wire from lug to lug with a turned wooden grip, lying forward on the rim."""
    with p.part("Handle", pivot=(0.0, 0.0, LUG_Z), kind="hinge", axis="x", limit=-BAIL_DOWN):
        arc = [on_the_bail(BAIL_R * cos(radians(a)), BAIL_R * sin(radians(a))) for a in range(0, 181, 15)]
        arc = [(BAIL_R - 0.018, 0.0, LUG_Z)] + arc + [(-BAIL_R + 0.018, 0.0, LUG_Z)]
        lib.sweep(p, WIRE, arc, WIRE_R, n=4)
        _, y, z = on_the_bail(0.0, BAIL_R - 0.002)
        grip = ((-0.052, 0.009), (-0.044, 0.014), (0.044, 0.014), (0.052, 0.009))
        lib.lathe(p, GRIP, grip, centre=(y, z), axis="x", n=8)


@piece("Bucket_01")
def bucket():
    p = Prop("GT_Bucket_01")
    body(p)
    bail(p)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Props")
