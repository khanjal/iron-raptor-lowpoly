"""Striking tools and household tools drawn again from scratch: mallet, sledgehammer, bathroom scale, boot scraper, clothes iron,
fire poker, plunger and toilet brush.

Run through tools/build_site_assets.py, group "fresh_household".
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from fresh_lib import Prop, block, chamfered, frame, lathe, prism, skin, sweep, tube

WOOD = "wood_light"
STEEL = "metal_galv"
IRON = "metal_dark"
RUBBER = "rubber"
BLACK = "black"
WHITE = "paint_white"

PIECES, piece = lib.registry()


@piece("Mallet")
def mallet():
    """A rubber mallet lying on its side: a barrel-shaped black head with domed faces, square to a shaped wooden handle."""
    p = Prop("GT_Mallet_01")
    z = 0.0231
    tube(p, WOOD, "x", [(-0.172, 0.015, 0.014, 0, z), (-0.155, 0.018, 0.017, 0, z), (-0.12, 0.013, 0.013, 0, z), (0.02, 0.014, 0.013, 0, z),
                        (0.14, 0.012, 0.012, 0, z), (0.1628, 0.0115, 0.0115, 0, z)], n=8)
    tube(p, RUBBER, "y", [(-0.06, 0.019, 0.019, 0.137, z), (-0.052, 0.025, 0.025, 0.137, z), (-0.02, 0.025, 0.025, 0.137, z),
                          (0.02, 0.025, 0.025, 0.137, z), (0.052, 0.025, 0.025, 0.137, z), (0.06, 0.019, 0.019, 0.137, z)], n=8,
         phase=0.3926990817)
    return p


@piece("Sledgehammer")
def sledgehammer():
    """A sledge lying on its side: an eight-sided steel head with bright chamfered faces, square to a long handle with a black grip."""
    p = Prop("GT_Sledgehammer_01")
    z = 0.028
    tube(p, RUBBER, "x", [(-0.45, 0.02, 0.019, 0, z), (-0.43, 0.023, 0.022, 0, z), (-0.41, 0.018, 0.017, 0, z), (-0.27, 0.019, 0.018, 0, z)], n=8)
    tube(p, WOOD, "x", [(-0.28, 0.016, 0.015, 0, z), (0.3, 0.0155, 0.014, 0, z), (0.39, 0.019, 0.017, 0, z), (0.45, 0.017, 0.015, 0, z)], n=8)
    x = 0.415
    tube(p, IRON, "y", [(-0.072, 0.03, 0.03, x, z), (-0.04, 0.0325, 0.03, x, z), (0.04, 0.0325, 0.03, x, z), (0.072, 0.03, 0.03, x, z)], n=8,
         phase=0.3926990817)
    for side in (-1, 1):
        tube(p, STEEL, "y", [(side * 0.07, 0.028, 0.028, x, z), (side * 0.083, 0.028, 0.028, x, z), (side * 0.091, 0.021, 0.021, x, z)], n=8,
             phase=0.3926990817)
    return p


@piece("BathroomScale")
def bathroom_scale():
    """A white platform with rounded corners on four rubber feet, a display window and two grip pads."""
    p = Prop("GT_BathroomScale_01")
    prism(p, WHITE, chamfered(0, 0, 0.15, 0.15, 0.035), 0.012, 0.041, bevel=0.007)
    for sx in (-1, 1):
        for sy in (-1, 1):
            lathe(p, RUBBER, [(0.0, 0.022), (0.014, 0.018)], centre=(sx * 0.108, sy * 0.108), n=8)
    block(p, IRON, (-0.058, -0.128, 0.039), (0.058, -0.078, 0.0435), cut=0.002)
    block(p, "screen", (-0.046, -0.12, 0.043), (0.046, -0.086, 0.045))
    for side in (-1, 1):
        prism(p, STEEL, chamfered(side * 0.075, 0.025, 0.032, 0.075, 0.025), 0.039, 0.0425, bevel=0.001)
    return p


@piece("BootScraper")
def boot_scraper():
    """A cast-iron boot scraper: a footed tray, two curled posts and a thin blade with a bright top edge."""
    p = Prop("GT_BootScraper_01")
    frame(p, BLACK, chamfered(0, 0, 0.15, 0.06, 0.02), chamfered(0, 0, 0.128, 0.04, 0.012), 0.0, 0.022, bevel=0.004)
    prism(p, BLACK, chamfered(0, 0, 0.132, 0.043, 0.012), 0.002, 0.008)
    for side in (-1, 1):
        sweep(p, BLACK, [(side * 0.135, 0, 0.012), (side * 0.118, 0, 0.06), (side * 0.118, 0, 0.105), (side * 0.13, 0, 0.116),
                         (side * 0.142, 0, 0.106)], 0.008, n=6)
    block(p, IRON, (-0.118, -0.006, 0.068), (0.118, 0.006, 0.115))
    prism(p, STEEL, [(-0.006, 0.114), (0.006, 0.114), (0.0, 0.125)], -0.11, 0.11, plane="x")
    return p


@piece("ClothesIron")
def clothes_iron():
    """A steam iron on its sole: a pointed bright sole plate to the front, a white shell, an arched black handle, a red dial and a cord stub."""
    p = Prop("GT_ClothesIron_01")
    sole = [(-0.06, 0.135), (0.06, 0.135), (0.06, 0.0), (0.045, -0.07), (0.0, -0.135), (-0.045, -0.07), (-0.06, 0.0)]
    prism(p, STEEL, sole, 0.0, 0.022, bevel=0.004)
    rings = [(0.02, 0.94, 0.0), (0.065, 0.84, 0.005), (0.095, 0.6, 0.015)]
    skin(p, WHITE, [[(x * s, y * s + dy, z) for x, y in sole] for z, s, dy in rings])
    sweep(p, BLACK, [(0, -0.052, 0.085), (0, -0.028, 0.14), (0, 0.02, 0.167), (0, 0.075, 0.162), (0, 0.092, 0.085)], 0.016, n=6)
    lathe(p, "cloth_red", [(0.088, 0.019), (0.106, 0.016)], centre=(0, -0.048), n=10)
    sweep(p, BLACK, [(0, 0.078, 0.07), (0, 0.11, 0.085), (0, 0.128, 0.12)], [0.011, 0.009, 0.006], n=6)
    return p


@piece("FirePoker")
def fire_poker():
    """A wrought iron poker: a ring handle, a twisted grip, a long shaft, a point and a hook."""
    p = Prop("GT_FirePoker_01")
    ring = [(-0.335 + 0.026 * c, 0.022 * s, 0.0085) for c, s in ((1, 0), (0.5, 0.87), (-0.5, 0.87), (-1, 0), (-0.5, -0.87), (0.5, -0.87))]
    sweep(p, IRON, ring, 0.0058, n=4, closed=True)
    sweep(p, IRON, [(-0.311, 0, 0.0085), (0.362, 0, 0.0085)], 0.0065, n=6)
    tube(p, IRON, "x", [(-0.29 + k * 0.016, r, r, 0, 0.0085) for k, r in enumerate((0.0065, 0.0085, 0.0065, 0.0085, 0.0065, 0.0085, 0.0065))], n=4)
    sweep(p, IRON, [(0.296, 0, 0.0085), (0.315, 0.022, 0.0085), (0.345, 0.036, 0.0085)], [0.0062, 0.005, 0.0025], n=5)
    return p


@piece("Plunger")
def plunger():
    """A sink plunger: a bell-shaped rubber cup with a flange lip, a wooden handle and a knob."""
    p = Prop("GT_Plunger_01")
    lathe(p, RUBBER, [(0.0, 0.066), (0.0, 0.075), (0.016, 0.074), (0.022, 0.064), (0.055, 0.056), (0.078, 0.033), (0.1, 0.022), (0.1, 0.012),
                      (0.075, 0.022), (0.045, 0.047), (0.004, 0.058)], n=12, wrap=True)
    lathe(p, WOOD, [(0.072, 0.013), (0.52, 0.012)], n=8)
    lathe(p, "wood_dark", [(0.51, 0.013), (0.522, 0.021), (0.54, 0.018), (0.545, 0.01)], n=8)
    return p


@piece("ToiletBrush")
def toilet_brush():
    """A toilet brush standing in its open white holder; it lifts out."""
    p = Prop("GT_ToiletBrush_01")
    lathe(p, WHITE, [(0.0, 0.044), (0.012, 0.048), (0.11, 0.041), (0.165, 0.05), (0.165, 0.044), (0.11, 0.035), (0.014, 0.04)], n=12)
    with p.part("Brush", pivot=(0, 0, 0.2), kind="slide", axis="z", limit=0.28):
        tube(p, "tan", "z", [(z, r, r, 0, 0) for z, r in ((0.014, 0.012), (0.03, 0.03), (0.115, 0.033), (0.145, 0.014))], n=16, flute=0.72)
        lathe(p, BLACK, [(0.12, 0.012), (0.17, 0.0085), (0.44, 0.0095), (0.475, 0.013), (0.505, 0.017), (0.52, 0.01)], n=8)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Tools")
