"""Workshop tools drawn again from scratch: bench vise, car battery, extension cord reel, hand truck, paint can, rope coil,
sawhorse and clip-on work light.

Run through tools/build_site_assets.py, group "fresh_workshop".
"""

from math import cos, pi, radians, sin
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from fresh_lib import Prop, block, chamfered, frame, lathe, prism, skin, sweep, tube

WOOD = "wood_light"
WOOD_DARK = "wood_dark"
STEEL = "metal_galv"
IRON = "metal_dark"
RUBBER = "rubber"
BLACK = "black"
RED = "barn_red"
YELLOW = "paint_yellow"
BLUE = "truck_blue"
CORD = "basket_orange"

PIECES, piece = lib.registry()


@piece("BenchVise")
def bench_vise():
    """An engineer's vise: a bolted round base, a hollow slide, a tall fixed jaw with an anvil pad and a jaw that slides out on its screw."""
    p = Prop("GT_BenchVise_01")
    lathe(p, RED, [(0.0, 0.08), (0.018, 0.08), (0.03, 0.055)], centre=(0, 0.03), n=12)
    for x in (-0.062, 0.062):
        lathe(p, IRON, [(0.016, 0.009), (0.028, 0.009)], centre=(x, 0.03), n=6)
    frame(p, RED, chamfered(0, 0.056, 0.038, 0.034, 0.008), chamfered(0, 0.056, 0.026, 0.022, 0.004), 0.036, 0.09, plane="y")
    prism(p, RED, [(-0.03, 0.076), (0.03, 0.076), (0.052, 0.105), (0.052, 0.138), (-0.052, 0.138), (-0.052, 0.105)], 0.05, 0.095, bevel=0.005, plane="y")
    block(p, STEEL, (-0.05, 0.043, 0.112), (0.05, 0.052, 0.16))
    block(p, RED, (-0.0535, 0.0485, 0.13), (0.0535, 0.0965, 0.158), cut=0.006)
    block(p, RED, (-0.035, 0.09, 0.06), (0.035, 0.158, 0.11), cut=0.008)
    with p.part("MovingJaw", pivot=(0, 0.04, 0.056), kind="slide", axis="y", limit=-0.04):
        block(p, IRON, (-0.022, -0.04, 0.038), (0.022, 0.088, 0.074))
        prism(p, RED, [(-0.03, 0.0315), (0.03, 0.0315), (0.052, 0.105), (0.052, 0.158), (-0.052, 0.158), (-0.052, 0.105)], -0.004, 0.034,
              bevel=0.005, plane="y")
        block(p, STEEL, (-0.05, 0.031, 0.112), (0.05, 0.0425, 0.16))
        lathe(p, RED, [(-0.07, 0.024), (-0.036, 0.028), (-0.002, 0.024)], centre=(0, 0.056), axis="y", n=10)
        lathe(p, IRON, [(-0.135, 0.011), (-0.065, 0.011)], centre=(0, 0.056), axis="y", n=8)
        lathe(p, IRON, [(-0.158, 0.014), (-0.13, 0.016)], centre=(0, 0.056), axis="y", n=8)
        sweep(p, STEEL, [(-0.075, -0.144, 0.056), (0.075, -0.144, 0.056)], 0.0065, n=6)
        for x in (-0.076, 0.076):
            block(p, STEEL, (x - 0.004, -0.154, 0.046), (x + 0.004, -0.134, 0.066), cut=0.002)
    return p


@piece("CarBattery")
def car_battery():
    """A car battery: a black case with a base flange and ribbed ends, a stepped lid, six filler caps, two terminals and a label."""
    p = Prop("GT_CarBattery_01")
    block(p, BLACK, (-0.12, -0.085, 0.0), (0.12, 0.085, 0.02), cut=0.006)
    block(p, BLACK, (-0.116, -0.081, 0.018), (0.116, 0.081, 0.17), cut=0.01)
    block(p, IRON, (-0.12, -0.085, 0.166), (0.12, 0.085, 0.19), cut=0.008)
    for z0, z1, colour in ((0.05, 0.056, "label_white"), (0.056, 0.086, "cloth_red"), (0.086, 0.135, "label_white")):
        block(p, colour, (-0.085, -0.0813, z0), (0.085, -0.079, z1))                 # printed bands, their edges sunk into the case
    for k in range(6):
        lathe(p, BLACK, [(0.188, 0.012), (0.196, 0.011)], centre=(-0.072 + k * 0.029, 0.035), n=8)
    for side, colour in ((-1, IRON), (1, "cloth_red")):
        block(p, colour, (side * 0.085 - 0.022, -0.072, 0.188), (side * 0.085 + 0.022, -0.028, 0.196), cut=0.008)
        lathe(p, STEEL, [(0.194, 0.012), (0.215, 0.0095)], centre=(side * 0.085, -0.05), n=8)
    return p


@piece("CordReel")
def cord_reel():
    """A cord reel: a black tube stand with a carry handle, and a drum of orange cord between two spoked yellow discs that winds round."""
    p = Prop("GT_CordReel_01")
    for x in (-0.128, 0.128):
        sweep(p, BLACK, [(x, -0.068, 0.0085), (x, 0.068, 0.0085)], 0.012, n=4)
    for y in (-0.068, 0.068):
        sweep(p, BLACK, [(-0.128, y, 0.0085), (-0.045, y, 0.02), (0, y, 0.15), (0, y, 0.3)], 0.009, n=4)
        sweep(p, BLACK, [(0.128, y, 0.0085), (0.045, y, 0.02), (0, y, 0.15)], 0.0085, n=4)
    tube(p, BLACK, "y", [(-0.072, 0.014, 0.014, 0, 0.315), (0.072, 0.014, 0.014, 0, 0.315)], n=8)
    for y in (-0.068, 0.068):
        sweep(p, BLACK, [(0, y, 0.29), (0, y, 0.318)], 0.009, n=6)
    lathe(p, IRON, [(-0.08, 0.012), (0.08, 0.012)], centre=(0, 0.15), axis="y", n=8)
    with p.part("Drum", pivot=(0, 0, 0.15), kind="spin", axis="y", limit=360):
        for y in (-0.05, 0.05):
            lathe(p, YELLOW, [(y - 0.006, 0.117), (y, 0.124), (y + 0.006, 0.117)], centre=(0, 0.15), axis="y", n=12)
            lathe(p, IRON, [(y - 0.0085, 0.035), (y + 0.0085, 0.035)], centre=(0, 0.15), axis="y", n=8)
        wound = [(-0.043, 0.085), (-0.028, 0.101), (-0.014, 0.09), (0.0, 0.098), (0.014, 0.09), (0.028, 0.101), (0.043, 0.085)]
        lathe(p, CORD, wound, centre=(0, 0.15), axis="y", n=12)
        sweep(p, CORD, [(0.02, 0.0, 0.249), (0.068, 0.008, 0.234), (0.092, 0.015, 0.208)], 0.007, n=5)
        sweep(p, BLACK, [(0.088, 0.014, 0.213), (0.106, 0.018, 0.181)], 0.0125, n=8)                 # the plug, lying on the winding
        sweep(p, BLACK, [(0.075, -0.054, 0.19), (0.075, -0.0575, 0.19)], 0.011, n=8)                # the winding knob
        for x in (-0.042, 0.042):                                                                  # the sockets on the front face
            lathe(p, BLACK, [(-0.0563, 0.019), (-0.054, 0.019)], centre=(x, 0.1), axis="y", n=10)
            for dx in (-0.007, 0.007):
                lathe(p, IRON, [(-0.0571, 0.003), (-0.0555, 0.003)], centre=(x + dx, 0.1), axis="y", n=5)
    return p


@piece("HandTruck")
def hand_truck():
    """A hand truck: a bent tube frame with cross bars and two hand grips, a bright toe plate and two wheels that turn."""
    p = Prop("GT_HandTruck_01")
    for side in (-1, 1):
        y = side * 0.15
        sweep(p, BLUE, [(-0.06, y, 0.006), (-0.06, y, 0.98), (-0.085, y, 1.06), (-0.14, y, 1.095)], 0.016, n=6)
        sweep(p, BLACK, [(-0.1, y, 1.07), (-0.16, y, 1.1)], 0.019, n=8)
        sweep(p, BLUE, [(-0.06, y, 0.17), (-0.06, y * 0.95, 0.1)], 0.012, n=4)
    for z in (0.03, 0.37, 0.66, 0.95):
        sweep(p, BLUE, [(-0.06, -0.15, z), (-0.06, 0.15, z)], 0.011, n=6)
    prism(p, STEEL, [(-0.075, -0.155), (0.14, -0.155), (0.16, -0.12), (0.16, 0.12), (0.14, 0.155), (-0.075, 0.155)], 0.0, 0.012, bevel=0.003)
    lathe(p, IRON, [(-0.214, 0.009), (0.214, 0.009)], centre=(-0.06, 0.1), axis="y", n=6)
    with p.part("Wheels", pivot=(-0.06, 0, 0.1), kind="spin", axis="y", limit=360):
        for side in (-1, 1):
            y = side * 0.196
            lathe(p, RUBBER, [(y - 0.02, 0.082), (y - 0.012, 0.1), (y + 0.012, 0.1), (y + 0.02, 0.082)], centre=(-0.06, 0.1), axis="y", n=12)
            lathe(p, STEEL, [(y - 0.022, 0.042), (y + 0.022, 0.042)], centre=(-0.06, 0.1), axis="y", n=8)
    return p


@piece("PaintCan")
def paint_can():
    """An open-able paint can, hollow, with yellow paint inside and a drip down the label, a wire bail and a lid that lifts off."""
    p = Prop("GT_PaintCan_01")
    lathe(p, STEEL, [(0.0, 0.078), (0.006, 0.084), (0.012, 0.08), (0.164, 0.08), (0.17, 0.084), (0.176, 0.082), (0.176, 0.074), (0.01, 0.074)], n=12)
    lathe(p, "label_red", [(0.04, 0.0795), (0.042, 0.0815), (0.128, 0.0815), (0.13, 0.0795), (0.128, 0.078), (0.042, 0.078)], n=12, wrap=True)
    lathe(p, YELLOW, [(0.009, 0.0745), (0.12, 0.0745)], n=12)
    prism(p, YELLOW, [(-0.022, 0.1755), (0.024, 0.1755), (0.017, 0.15), (0.012, 0.105), (0.002, 0.1), (-0.004, 0.14), (-0.018, 0.155)],
          -0.0835, -0.078, plane="y")
    for side in (-1, 1):
        lathe(p, IRON, [(side * 0.076, 0.009), (side * 0.084, 0.009)], centre=(0, 0.15), axis="x", n=6)
    hang = [(0.089 * cos(radians(a)), -0.089 * sin(radians(a)), 0.15 - 0.072 * sin(radians(a))) for a in (35, 62, 90, 118, 145)]
    sweep(p, IRON, [(0.082, 0, 0.15)] + hang + [(-0.082, 0, 0.15)], 0.003, n=4)          # the bail, hanging down the front
    with p.part("Lid", pivot=(0, 0, 0.176), kind="slide", axis="z", limit=0.1):
        lathe(p, STEEL, [(0.1762, 0.083), (0.184, 0.083), (0.187, 0.072), (0.183, 0.066), (0.183, 0.045), (0.188, 0.04)], n=12)
    p.slot("Inside", (0, 0, 0.12), (0.13, 0.13, 0.05))
    return p


@piece("RopeCoil")
def rope_coil():
    """A coil of thick rope in three turns, each a real round rope with a slight twist, with a frayed end laid along the floor."""
    p = Prop("GT_RopeCoil_01")
    cx = -0.06
    for k, colour in enumerate(("tan", "hay", "tan")):
        points = [(cx + 0.133 * cos(2 * pi * i / 16), 0.133 * sin(2 * pi * i / 16), 0.016 + 0.029 * k + 0.002 * ((i + k) % 2)) for i in range(16)]
        sweep(p, colour, points, [0.0168 if i % 2 else 0.0148 for i in range(16)], n=5, closed=True)
    sweep(p, "tan", [(cx + 0.11, -0.085, 0.015), (cx + 0.19, -0.065, 0.0135), (cx + 0.245, -0.02, 0.0135)], 0.0135, n=6)
    lathe(p, "dark_brown", [(cx + 0.238, 0.0142), (cx + 0.252, 0.0142)], centre=(-0.023, 0.0137), axis="x", n=6)
    sweep(p, "hay", [(cx + 0.248, -0.022, 0.0135), (cx + 0.27, -0.005, 0.006)], [0.01, 0.002], n=4)
    return p


@piece("Sawhorse")
def sawhorse():
    """A carpenter's sawhorse: a pale top beam, four splayed dark legs let into it and plywood gussets across each pair."""
    p = Prop("GT_Sawhorse_01")
    block(p, WOOD, (-0.4, -0.045, 0.55), (0.4, 0.045, 0.6), cut=0.004)
    for sx in (-1, 1):
        for sy in (-1, 1):
            leg = [(sx * 0.3, sy * 0.035, 0.585), (sx * 0.35, sy * 0.19, 0.0)]
            foot = lambda x, y, z: [(x - 0.026, y - 0.019, z), (x + 0.026, y - 0.019, z), (x + 0.026, y + 0.019, z), (x - 0.026, y + 0.019, z)]
            skin(p, WOOD_DARK, [foot(*leg[0]), foot(*leg[1])])
        gusset = [(-0.085, 0.42), (0.085, 0.42), (0.055, 0.552), (-0.055, 0.552)]
        prism(p, WOOD_DARK, gusset, sx * 0.343 - 0.007, sx * 0.343 + 0.007, plane="x", bevel=0.002)
        block(p, WOOD_DARK, (sx * 0.338 - 0.012, -0.16, 0.14), (sx * 0.338 + 0.012, 0.16, 0.175), cut=0.003)
    block(p, WOOD_DARK, (-0.338, -0.017, 0.142), (0.338, 0.017, 0.166))
    return p


@piece("WorkLight")
def work_light():
    """A clip-on work light: a sprung clamp, an arm, and a bright reflector with a bulb behind a glass front, tilting on its joint."""
    p = Prop("GT_WorkLight_01")
    prism(p, BLACK, [(-0.045, 0.0), (0.078, 0.0), (0.078, 0.014), (0.01, 0.028), (-0.045, 0.016)], -0.032, 0.032, bevel=0.004, plane="x")
    prism(p, BLACK, [(-0.04, 0.032), (0.01, 0.028), (0.078, 0.04), (0.078, 0.054), (0.005, 0.048), (-0.04, 0.046)], -0.028, 0.028, bevel=0.004,
          plane="x")
    lathe(p, IRON, [(-0.033, 0.014), (0.033, 0.014)], centre=(0.008, 0.03), axis="x", n=8)
    sweep(p, BLACK, [(0, 0.008, 0.035), (0, 0.05, 0.09), (0, 0.045, 0.132), (0, 0.037, 0.14)], 0.009, n=6)
    lathe(p, IRON, [(-0.0105, 0.0095), (0.0105, 0.0095)], centre=(0.035, 0.14), axis="x", n=8)
    with p.part("Head", pivot=(0, 0.035, 0.14), kind="hinge", axis="x", limit=-35):
        lathe(p, BLACK, [(0.0065, 0.03), (0.022, 0.022)], centre=(0, 0.14), axis="y", n=12)
        for x in (-0.0145, 0.0145):
            block(p, BLACK, (x - 0.0035, 0.012, 0.132), (x + 0.0035, 0.038, 0.148), cut=0.002)
            lathe(p, STEEL, [(x - 0.0038, 0.0055), (x + 0.0038, 0.0055)], centre=(0.035, 0.14), axis="x", n=6)
        lathe(p, STEEL, [(0.016, 0.028), (-0.004, 0.064), (-0.066, 0.108), (-0.078, 0.11), (-0.078, 0.1), (-0.064, 0.097), (-0.006, 0.055),
                         (0.008, 0.02)], centre=(0, 0.14), axis="y", n=10)
        lathe(p, BLACK, [(-0.012, 0.016), (0.012, 0.016)], centre=(0, 0.14), axis="y", n=8)
        lathe(p, YELLOW, [(-0.056, 0.012), (-0.046, 0.028), (-0.03, 0.026), (-0.01, 0.012)], centre=(0, 0.14), axis="y", n=10)
        lathe(p, "clear_glass", [(-0.0765, 0.1005), (-0.0735, 0.1005)], centre=(0, 0.14), axis="y", n=12)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Tools")
