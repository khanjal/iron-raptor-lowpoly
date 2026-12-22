"""Garden tools drawn again from scratch: hoe, coiled hose, pitchfork, pruning shears, shovel, snow shovel, spade, sprinkler and watering can.

Run:  blender --python art/scripts/fresh_garden.py  (or through tools/build_site_assets.py, group "fresh_garden").
Long tools keep their old orientation: the flat ones lie along X with the working end at +X, the standing ones stand on their working end, facing -Y.
"""

from math import cos, pi, radians, sin
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from fresh_lib import Prop, block, chamfered, frame, lathe, prism, rod, skin, sweep, tube

WOOD = "wood_light"
STEEL = "metal_galv"
IRON = "metal_dark"
RED = "label_red"
YELLOW = "paint_yellow"
BRASS = "copper"
BLUE = "truck_blue"

PIECES, piece = lib.registry()


def d_grip(p, start, z, lift=0.0):
    """A wooden D grip lying flat, its bar at x = start and its stem ending 0.11 further along; `lift` raises the stem end."""
    block(p, WOOD, (start, -0.068, z - 0.0125), (start + 0.03, 0.068, z + 0.0125), cut=0.006)
    for side in (-1, 1):
        sweep(p, WOOD, [(start + 0.015, side * 0.056, z), (start + 0.066, side * 0.04, z), (start + 0.115, side * 0.008, z + lift)], 0.0135, n=6)


def blade_ring(x, z, half):
    """One cross-section of the hoe's thin blade."""
    return [(x - 0.004, -half, z), (x + 0.004, -half, z), (x + 0.004, half, z), (x - 0.004, half, z)]


@piece("Hoe")
def hoe():
    """A draw hoe resting on its cutting edge and the end of its handle, so the blade shows its 75 degrees to the handle."""
    p = Prop("GT_Hoe_01")
    rise = lambda x: 0.0149 + 0.1073 * (x + 0.75) / 1.42
    sweep(p, WOOD, [(-0.745, 0, rise(-0.745)), (0.67, 0, rise(0.67))], [0.0145, 0.0125], n=8)
    sweep(p, "rubber", [(-0.75, 0, rise(-0.75)), (-0.6, 0, rise(-0.6))], 0.0162, n=8)
    sweep(p, IRON, [(0.64, 0, rise(0.64)), (0.69, 0, rise(0.69))], 0.0165, n=8)
    sweep(p, IRON, [(0.685, 0, rise(0.685)), (0.728, 0, 0.142), (0.752, 0, 0.117)], 0.009, n=6)
    # the blade, about 75 degrees to the handle, its edge coming back toward the user as on a draw hoe
    top, edge = (0.752, 0.122), (0.722, 0.0)
    skin(p, IRON, [blade_ring(*top, 0.041), blade_ring(0.74, 0.072, 0.075), blade_ring(*edge, 0.075)])
    return p


@piece("HoseCoil")
def hose_coil():
    """A garden hose coiled flat in four turns, the colour alternating turn by turn, ending in a brass nozzle."""
    p = Prop("GT_HoseCoil_01")
    cx = -0.1
    for k, (radius, z) in enumerate(((0.205, 0.0178), (0.197, 0.047), (0.202, 0.075), (0.192, 0.102))):
        points = [(cx + radius * cos(2 * pi * i / 12), radius * 1.03 * sin(2 * pi * i / 12), z + 0.002 * (i % 2)) for i in range(12)]
        sweep(p, "leaf_dark" if k % 2 else "corn_green", points, 0.0178, n=5, closed=True)
    sweep(p, "corn_green", [(cx + 0.14, -0.155, 0.018), (cx + 0.24, -0.11, 0.018), (cx + 0.29, -0.02, 0.018), (cx + 0.33, 0.0, 0.018)], 0.0145, n=6)
    tube(p, BRASS, "x", [(cx + 0.32, 0.0175, 0.0175, 0, 0.0182), (cx + 0.345, 0.018, 0.018, 0, 0.0182), (cx + 0.355, 0.012, 0.012, 0, 0.0182),
                         (cx + 0.4, 0.014, 0.014, 0, 0.0182), (cx + 0.425, 0.007, 0.007, 0, 0.0182)], n=8)
    return p


@piece("Pitchfork")
def pitchfork():
    """A four-tine pitchfork standing on its points, the tines curving forward."""
    p = Prop("GT_Pitchfork_01")
    for x in (-0.09, -0.03, 0.03, 0.09):
        sweep(p, IRON, [(x, -0.017, 0.0005), (x, 0.004, 0.09), (x, 0.012, 0.2), (x, 0.0, 0.31)], [0.0025, 0.005, 0.0065, 0.007], n=5)
    tube(p, IRON, "x", [(-0.1, 0.009, 0.009, 0, 0.312), (0.1, 0.009, 0.009, 0, 0.312)], n=6)
    sweep(p, IRON, [(0, 0, 0.31), (0, 0, 0.37)], [0.012, 0.011], n=8)
    lathe(p, IRON, [(0.36, 0.013), (0.38, 0.018), (0.5, 0.0165)], n=8)
    lathe(p, WOOD, [(0.47, 0.0145), (1.63, 0.0155)], n=8)
    lathe(p, WOOD, [(1.61, 0.015), (1.65, 0.0175), (1.73, 0.016)], n=8)
    return p


SHEAR_PIVOT = 0.036                                                 # from the middle: 6 cm of blade ahead of it, 13 cm of handle behind


def sized(outline):
    """A pruner outline drawn about its pivot, with the blades shortened and the handles lengthened to real proportions."""
    return [(SHEAR_PIVOT + x * (0.6 if x > 0 else 1.33), y) for x, y in outline]


@piece("PruningShears")
def pruning_shears():
    """Bypass pruners lying open: red grips, a dark hooked blade below and the bright cutting blade above, which closes on it."""
    p = Prop("GT_PruningShears_01")
    frame_arm = [(0.012, -0.004), (0.008, 0.008), (-0.01, 0.006), (-0.03, -0.012), (-0.092, -0.033), (-0.09, -0.043), (-0.03, -0.028), (0.0, -0.013)]
    hook = [(-0.004, -0.004), (0.03, 0.002), (0.064, 0.016), (0.087, 0.012), (0.095, -0.002), (0.082, 0.004), (0.066, 0.006), (0.04, -0.01), (0.004, -0.011)]
    frame_arm, hook = sized(frame_arm), sized(hook)
    prism(p, IRON, frame_arm, 0.001, 0.0072, bevel=0.001)
    prism(p, IRON, hook, 0.0016, 0.0066, bevel=0.001)
    grip = [(-0.033, -0.009), (-0.09, -0.029), (-0.097, -0.04), (-0.09, -0.049), (-0.03, -0.031)]
    grip = sized(grip)
    prism(p, RED, grip, 0.0, 0.0075, bevel=0.0028)
    with p.part("CuttingBlade", pivot=(SHEAR_PIVOT, 0, 0.0078), kind="hinge", axis="z", limit=17):
        arm = [(y, -x) for y, x in ((0.01, -0.006), (0.008, 0.008), (-0.03, 0.028), (-0.09, 0.043), (-0.092, 0.033), (-0.03, 0.012), (-0.008, -0.008))]
        arm = sized([(x, -y) for x, y in arm])
        blade = [(-0.004, 0.006), (0.004, -0.012), (0.04, -0.018), (0.075, -0.015), (0.098, -0.003), (0.07, -0.001), (0.03, 0.006)]
        blade = sized(blade)
        prism(p, IRON, arm, 0.0078, 0.0138, bevel=0.001)
        prism(p, STEEL, blade, 0.0084, 0.0126, bevel=0.001)
        prism(p, RED, [(x, -y) for x, y in grip], 0.0092, 0.0156, bevel=0.0028)
        lathe(p, STEEL, [(0.0136, 0.0065), (0.0150, 0.0065)], centre=(SHEAR_PIVOT, 0), n=8)
    return p


@piece("Shovel")
def shovel():
    """A round-point shovel standing on its tip: a dished blade with foot steps, lifted forward of the handle, and a D grip."""
    p = Prop("GT_Shovel_01")

    def section(z, half, lean, dish):
        ys = [(-1.0, -dish), (-0.5, -dish * 0.25), (0.0, 0.0), (0.5, -dish * 0.25), (1.0, -dish)]
        front = [(u * half, lean + d - 0.004, z) for u, d in ys]
        return front + [(u * half, lean + d + 0.004, z) for u, d in reversed(ys)]
    skin(p, STEEL, [section(0.0, 0.012, -0.034, 0.002), section(0.07, 0.082, -0.022, 0.012), section(0.17, 0.11, -0.01, 0.016),
                    section(0.3, 0.104, 0.0, 0.012)])
    for side in (-1, 1):
        block(p, STEEL, (side * 0.063 - 0.038, -0.014, 0.296), (side * 0.063 + 0.038, 0.012, 0.308))
    lathe(p, IRON, [(0.2, 0.01), (0.26, 0.017), (0.42, 0.018)], n=8)
    lathe(p, WOOD, [(0.39, 0.0155), (1.17, 0.0155)], n=8)
    for side in (-1, 1):
        sweep(p, WOOD, [(0, 0, 1.165), (side * 0.04, 0, 1.22), (side * 0.052, 0, 1.28)], 0.013 if side < 0 else 0.0128, n=6)
    tube(p, WOOD, "x", [(-0.068, 0.012, 0.012, 0, 1.28), (-0.055, 0.015, 0.015, 0, 1.28), (0.055, 0.015, 0.015, 0, 1.28),
                        (0.068, 0.012, 0.012, 0, 1.28)], n=8)
    return p


@piece("SnowShovel")
def snow_shovel():
    """A snow shovel resting on its lip and its grip: the wide curved blue scoop sits at an angle to the handle."""
    p = Prop("GT_SnowShovel_01")
    d_grip(p, -0.632, 0.0135, lift=0.012)
    sweep(p, WOOD, [(-0.53, 0, 0.0245), (0.3, 0, 0.11)], 0.0145, n=8)
    sweep(p, IRON, [(0.25, 0, 0.105), (0.36, 0, 0.112)], 0.019, n=8)
    # the scoop in cross-section along X: a curved floor from the raised back to the lip on the ground, with side walls
    floor = [(0.3, 0.118), (0.36, 0.062), (0.46, 0.026), (0.632, 0.001)]
    outline = floor + [(x, z + 0.008) for x, z in reversed(floor)]
    prism(p, BLUE, outline, -0.215, 0.215, plane="y")
    wall = [(0.29, 0.116), (0.36, 0.06), (0.46, 0.024), (0.6, 0.006), (0.56, 0.05), (0.42, 0.11), (0.32, 0.138)]
    for side in (-1, 1):
        prism(p, BLUE, wall, side * 0.213 - 0.012, side * 0.213 + 0.012, plane="y", bevel=0.003)
    block(p, STEEL, (0.612, -0.214, 0.0), (0.634, 0.214, 0.006))
    return p


@piece("Spade")
def spade():
    """A digging spade lying flat: a square-ended blade tipped slightly up, foot steps, a socket and a D grip."""
    p = Prop("GT_Spade_01")
    d_grip(p, -0.615, 0.0135)
    sweep(p, WOOD, [(-0.505, 0, 0.0135), (0.27, 0, 0.0155)], 0.0145, n=8)
    sweep(p, IRON, [(0.22, 0, 0.0185), (0.34, 0, 0.019)], [0.017, 0.0195], n=8)

    def section(x, half, z):
        return [(x, -half, z), (x, -half * 0.4, z - 0.005), (x, half * 0.4, z - 0.005), (x, half, z),
                (x, half, z + 0.008), (x, half * 0.4, z + 0.003), (x, -half * 0.4, z + 0.003), (x, -half, z + 0.008)]
    skin(p, STEEL, [section(0.33, 0.095, 0.006), section(0.46, 0.093, 0.018), section(0.62, 0.082, 0.056)])
    for side in (-1, 1):
        block(p, STEEL, (0.316, side * 0.06 - 0.035, 0.008), (0.338, side * 0.06 + 0.035, 0.022))
    return p


@piece("Sprinkler")
def sprinkler():
    """An oscillating sprinkler: a yellow sled, a drive housing, and a bent spray tube with a row of nozzles that rocks."""
    p = Prop("GT_Sprinkler_01")
    for side in (-1, 1):
        sweep(p, YELLOW, [(-0.14, side * 0.072, 0.0064), (0.16, side * 0.072, 0.0064)], 0.009, n=4)
    for x in (-0.14, 0.152):
        block(p, YELLOW, (x - 0.012, -0.072, 0.003), (x + 0.012, 0.072, 0.014))
    block(p, YELLOW, (-0.165, -0.032, 0.01), (-0.12, 0.032, 0.058), cut=0.008)
    block(p, YELLOW, (0.14, -0.016, 0.01), (0.19, 0.016, 0.05), cut=0.006)
    tube(p, BRASS, "x", [(-0.19, 0.016, 0.016, 0, 0.032), (-0.176, 0.019, 0.019, 0, 0.032), (-0.162, 0.013, 0.013, 0, 0.032)], n=8)
    with p.part("SprayBar", pivot=(0, 0, 0.042), kind="hinge", axis="x", limit=35):
        tube(p, STEEL, "x", [(-0.1199, 0.008, 0.008, 0, 0.042), (-0.07, 0.011, 0.011, 0, 0.044), (0.09, 0.011, 0.011, 0, 0.044),
                             (0.1399, 0.008, 0.008, 0, 0.042)], n=8)
        for k in range(8):
            x = -0.066 + k * 0.022
            lathe(p, "black", [(0.052, 0.0048), (0.069, 0.003)], centre=(x, 0), n=6)
    return p


@piece("WateringCan")
def watering_can():
    """A galvanised can, open at the top: oval body with rolled bands, a long spout with a flat rose, a top handle and a back handle."""
    p = Prop("GT_WateringCan_01")
    stations = [(0.0, 0.11, 0.088), (0.012, 0.116, 0.095), (0.23, 0.112, 0.09), (0.26, 0.108, 0.086), (0.26, 0.101, 0.079), (0.012, 0.107, 0.085)]
    tube(p, STEEL, "z", [(z, hx, hy, 0, 0) for z, hx, hy in stations], n=12)
    for z in (0.045, 0.2):
        tube(p, IRON, "z", [(z, 0.1165, 0.0945, 0, 0), (z + 0.008, 0.1195, 0.0975, 0, 0), (z + 0.016, 0.1165, 0.0945, 0, 0)], n=12)
    # the back half of the top is closed, as on a real can
    prism(p, STEEL, [(-0.104, -0.035), (-0.085, -0.06), (-0.02, -0.078), (-0.02, 0.078), (-0.085, 0.06), (-0.104, 0.035)], 0.252, 0.262)
    sweep(p, STEEL, [(0.095, 0, 0.05), (0.37, 0, 0.29)], [0.026, 0.0125], n=8)
    sweep(p, STEEL, [(0.1, 0, 0.19), (0.245, 0, 0.19)], 0.006, n=5)
    tilt = radians(48)
    face = [(0.37 + d * sin(tilt), 0, 0.29 + d * cos(tilt)) for d in (-0.015, 0.012, 0.028)]
    sweep(p, IRON, [(0.358, 0, 0.279)] + face, [0.012, 0.016, 0.043, 0.046], n=10)
    sweep(p, IRON, [(-0.085, 0, 0.255), (-0.07, 0, 0.32), (-0.02, 0, 0.343), (0.05, 0, 0.32), (0.085, 0, 0.255)], 0.008, n=6)
    sweep(p, IRON, [(-0.1, 0, 0.23), (-0.165, 0, 0.21), (-0.174, 0, 0.11), (-0.11, 0, 0.055)], 0.01, n=6)
    p.slot("Inside", (0, 0, 0.012), (0.15, 0.13, 0.23))
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Tools")
