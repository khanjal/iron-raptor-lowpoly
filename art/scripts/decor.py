"""Small household objects and decoration (asset list GH-07..GH-12, GE-, GL-, GT-07, GT-08): lamps, electronics, wall decor, plants,
toys, books, clothing and the clutter that makes a room look lived in. Flat faceted models.

Run in Blender:  import runpy; runpy.run_path(r"<repo>/art/scripts/decor.py", run_name="__main__")
Optional global DECOR_LIST (names or group names). Exports Assets/Art/Global/Decor/<name>.fbx.

Real sizes. Wall-mounted pieces (frames, clock, calendar, board, camera, switch...) have their origin at the centre of the mount, facing -Y;
everything else stands on the floor at the centre of its base. Pieces meant to light a room (lamps, screens, neon) use the palette's
`glow_cyan` or `lamp_shade` swatches for the lit parts; the real Light components are added in Unity.
Add a piece with the @piece(group) decorator.
"""

import importlib
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import props_lib
import decor_shapes
import decor_lamps
import decor_electronics
import decor_wall
import decor_things
for _m in (common, props_lib):
    importlib.reload(_m)
Prop = props_lib.Prop

for _m in (decor_shapes, decor_lamps, decor_electronics, decor_wall, decor_things):
    importlib.reload(_m)                        # decor_shapes first: it empties the registry the others fill again
PIECES, piece = decor_shapes.PIECES, decor_shapes.piece


# ===== Lamps (GL-06, GL-07, GL-09) =============================================================================
@piece("lamps", "TableLamp")
def table_lamp():
    p = Prop("GD_TableLamp_01")
    p.cyl("wood_dark", (0, 0, 0.02), 0.09, 0.04, n=8)
    p.cyl("wood_dark", (0, 0, 0.17), 0.025, 0.28, n=6)
    p.cyl("lamp_shade", (0, 0, 0.34), 0.14, 0.2, n=8, top_radius=0.09)
    return p


# ===== Electronics (GE-) =======================================================================================
@piece("electronics", "TV_Flat")
def tv_flat():
    p = Prop("GD_TV_Flat_01")
    p.box("black", (0, 0, 0.5), (0.95, 0.05, 0.57))
    p.box("screen", (0, -0.026, 0.5), (0.9, 0.01, 0.52))
    p.box("black", (0, 0.04, 0.03), (0.35, 0.18, 0.04))
    p.box("black", (0, 0.04, 0.12), (0.06, 0.04, 0.2))
    return p


# ===== Wall decor and story details (GH-08, GD-) ===============================================================
# ===== Plants (GB-02 houseplants) ==============================================================================
@piece("plants", "PottedPlant")
def potted_plant():
    p = Prop("GD_PottedPlant_01")
    p.cyl("terracotta", (0, 0, 0.12), 0.13, 0.24, n=8, top_radius=0.16)
    p.cyl("dirt", (0, 0, 0.24), 0.14, 0.01, n=8)
    for k in range(7):
        a = k * 51
        p.box("plant_green", (0.1 * math.cos(math.radians(a)), 0.1 * math.sin(math.radians(a)), 0.45 + (k % 3) * 0.06), (0.05, 0.14, 0.3), rot=(25, 0, a))
    return p


@piece("plants", "Cactus")
def cactus():
    p = Prop("GD_Cactus_01")
    p.cyl("terracotta", (0, 0, 0.06), 0.07, 0.12, n=8, top_radius=0.08)
    p.cyl("plant_green", (0, 0, 0.26), 0.05, 0.3, n=6, top_radius=0.04)
    p.cyl("plant_green", (0.07, 0, 0.27), 0.025, 0.1, n=5, axis="x")
    p.cyl("plant_green", (0.11, 0, 0.32), 0.025, 0.1, n=5)
    return p


@piece("plants", "HangingPlant")
def hanging_plant():
    p = Prop("GD_HangingPlant_01")
    p.cyl("black", (0, 0, -0.25), 0.004, 0.5, n=3)
    p.cyl("terracotta", (0, 0, -0.58), 0.1, 0.16, n=8, top_radius=0.13)
    for k in range(6):
        p.box("plant_green", (0.1 * math.cos(math.radians(k * 60)), 0.1 * math.sin(math.radians(k * 60)), -0.7), (0.04, 0.04, 0.3), rot=(10, 0, k * 60))
    return p


# ===== Toys (GT-07) ============================================================================================
@piece("toys", "Doll")
def doll():
    p = Prop("GD_Doll_01")
    p.box("fabric_pink", (0, 0, 0.12), (0.12, 0.07, 0.2), taper=1.4)
    p.box("skin", (0, 0, 0.27), (0.08, 0.08, 0.09))
    p.box("paint_yellow", (0, 0.01, 0.3), (0.09, 0.09, 0.05))
    for s in (-1, 1):
        p.box("skin", (s * 0.075, 0, 0.17), (0.03, 0.03, 0.12))
        p.box("skin", (s * 0.03, 0, 0.01), (0.03, 0.03, 0.06))
    return p


@piece("toys", "Football")
def football():
    p = Prop("GD_Football_01")
    p.box("fabric_brown", (0, 0, 0.11), (0.22, 0.22, 0.22), taper=0.9)
    return p


@piece("toys", "ToyBlocks")
def toy_blocks():
    p = Prop("GD_ToyBlocks_01")
    for x, y, z, c in ((0, 0, 0.03, "cloth_red"), (0.07, 0.01, 0.03, "truck_blue"), (0.035, 0.0, 0.09, "paint_yellow"), (-0.07, 0.05, 0.03, "tractor_green")):
        p.box(c, (x, y, z), (0.06, 0.06, 0.06))
    return p


# ===== Books and paper (GH-08) =================================================================================
# ===== Household clutter and clothing (GH-, GT-) ===============================================================
@piece("clutter", "UmbrellaStand")
def umbrella_stand():
    p = Prop("GD_UmbrellaStand_01")
    p.cyl("metal_dark", (0, 0, 0.25), 0.12, 0.5, n=8)
    for k, (x, y, r, c) in enumerate(((0.03, 0, 6, "navy"), (-0.04, 0.03, -10, "cloth_red"))):
        p.cyl(c, (x, y, 0.55), 0.02, 0.65, n=4, rot=(r, 0, 0))
    p.box("wood_dark", (0.03, 0, 0.9), (0.03, 0.03, 0.08))
    return p


@piece("clutter", "CoatHooks")
def coat_hooks():                          # against a wall, origin at the centre of the rail at 1.7 m
    p = Prop("GD_CoatHooks_01")
    p.box("wood_dark", (0, 0, 0.0), (1.0, 0.03, 0.1))
    for x in (-0.35, 0.0, 0.35):
        p.box("metal_dark", (x, -0.04, 0.0), (0.02, 0.07, 0.02))
    p.box("fabric_brown", (-0.35, -0.08, -0.45), (0.4, 0.07, 0.9), taper=0.9)
    p.box("fabric_blue", (0.0, -0.08, -0.4), (0.36, 0.06, 0.8), taper=0.9)
    p.box("tan", (0.35, -0.08, -0.35), (0.34, 0.06, 0.7), taper=0.9)
    return p


@piece("clutter", "BootsPair")
def boots_pair():
    p = Prop("GD_BootsPair_01")
    for s in (-1, 1):
        p.box("wood_dark", (s * 0.08, 0.02, 0.1), (0.1, 0.12, 0.2))
        p.box("wood_dark", (s * 0.08, -0.07, 0.04), (0.1, 0.16, 0.08))
        p.box("rubber", (s * 0.08, -0.03, 0.01), (0.105, 0.3, 0.02))
    return p


@piece("clutter", "Doormat")
def doormat():
    p = Prop("GD_Doormat_01")
    p.box("fabric_brown", (0, 0, 0.01), (0.7, 0.45, 0.02))
    p.box("fabric_mustard", (0, 0, 0.022), (0.5, 0.25, 0.004))
    return p


@piece("clutter", "TrashCan_Indoor")
def trash_can():
    p = Prop("GD_TrashCan_01")
    p.cyl("metal_galv", (0, 0, 0.2), 0.17, 0.4, n=8, top_radius=0.2)
    p.box("metal_dark", (0.0, 0.0, 0.41), (0.1, 0.02, 0.02))
    return p


@piece("clutter", "LaundryBasket")
def laundry_basket():
    p = Prop("GD_LaundryBasket_01")
    p.box("wood_light", (0, 0, 0.25), (0.5, 0.35, 0.5), taper=1.1)
    p.box("linen", (0, 0, 0.5), (0.42, 0.3, 0.08))
    p.box("fabric_blue", (0.05, 0, 0.55), (0.3, 0.2, 0.06), rot=(0, 10, 12))
    return p


@piece("clutter", "IroningBoard")
def ironing_board():
    p = Prop("GD_IroningBoard_01")
    p.box("fabric_grey", (0, 0, 0.85), (1.2, 0.32, 0.03), taper=1.0)
    for s in (-1, 1):
        p.box("metal_galv", (0.3, s * 0.1, 0.42), (0.02, 0.02, 0.85), rot=(s * 12, 0, 0))
        p.box("metal_galv", (-0.3, s * 0.1, 0.42), (0.02, 0.02, 0.85), rot=(s * -12, 0, 0))
    return p


@piece("clutter", "Broom")
def broom():
    p = Prop("GD_Broom_01")
    p.cyl("wood_light", (0, 0, 0.7), 0.014, 1.3, n=6)
    p.box("straw", (0, 0, 0.12), (0.3, 0.05, 0.24), taper=1.0)
    p.box("wood_dark", (0, 0, 0.26), (0.32, 0.06, 0.03))
    return p


@piece("clutter", "MopBucket")
def mop_bucket():
    p = Prop("GD_MopBucket_01")
    p.box("truck_blue", (0, 0, 0.17), (0.34, 0.34, 0.34), taper=1.15)
    p.cyl("wood_light", (0.05, 0.05, 0.75), 0.014, 1.2, n=6, rot=(8, 0, 0))
    p.box("paint_white", (0.05, 0.1, 0.38), (0.12, 0.12, 0.1))
    return p


@piece("clutter", "FireExtinguisher")
def fire_extinguisher():
    p = Prop("GD_FireExtinguisher_01")
    p.cyl("cloth_red", (0, 0, 0.22), 0.07, 0.44, n=8)
    p.cyl("metal_dark", (0, 0, 0.47), 0.03, 0.06, n=6)
    p.box("black", (0.04, 0, 0.5), (0.1, 0.02, 0.02))
    p.cyl("black", (0.08, 0, 0.4), 0.01, 0.18, n=4, rot=(0, 40, 0))
    return p


@piece("clutter", "FirstAidKit")
def first_aid():
    p = Prop("GD_FirstAidKit_01")
    p.box("paint_white", (0, 0, 0.0), (0.26, 0.09, 0.2))
    p.box("cloth_red", (0, -0.047, 0.0), (0.12, 0.004, 0.04))
    p.box("cloth_red", (0, -0.047, 0.0), (0.04, 0.004, 0.12))
    return p


@piece("clutter", "Toolbox")
def toolbox():
    p = Prop("GD_Toolbox_01")
    p.box("cloth_red", (0, 0, 0.1), (0.5, 0.22, 0.2))
    p.box("metal_dark", (0, 0, 0.21), (0.5, 0.04, 0.02))
    p.box("metal_dark", (0, 0, 0.27), (0.3, 0.02, 0.1), rot=(0, 0, 0))
    return p


@piece("clutter", "Flashlight")
def flashlight():
    p = Prop("GD_Flashlight_01")
    p.cyl("black", (0, 0, 0.1), 0.02, 0.18, n=6, axis="y")
    p.cyl("metal_dark", (0, -0.12, 0.1), 0.03, 0.06, n=6, axis="y", top_radius=0.03)
    p.cyl("glow_cyan", (0, -0.152, 0.1), 0.026, 0.006, n=6, axis="y")
    return p


@piece("clutter", "Thermos")
def thermos():
    p = Prop("GD_Thermos_01")
    p.cyl("tractor_green", (0, 0, 0.14), 0.045, 0.28, n=8)
    p.cyl("metal_dark", (0, 0, 0.29), 0.04, 0.04, n=8)
    return p


@piece("clutter", "Lunchbox")
def lunchbox():
    p = Prop("GD_Lunchbox_01")
    p.box("metal_galv", (0, 0, 0.09), (0.25, 0.1, 0.18))
    p.box("cloth_red", (0, 0, 0.2), (0.25, 0.1, 0.04), taper=0.85)
    p.box("metal_dark", (0, 0, 0.23), (0.14, 0.02, 0.02))
    return p


@piece("clutter", "Backpack")
def backpack():
    p = Prop("GD_Backpack_01")
    p.box("tractor_green", (0, 0, 0.2), (0.3, 0.16, 0.4), taper=0.95)
    p.box("tractor_green", (0, -0.1, 0.1), (0.24, 0.05, 0.16))
    for s in (-1, 1):
        p.box("black", (s * 0.1, 0.09, 0.22), (0.04, 0.02, 0.36))
    return p


@piece("clutter", "PicnicBasket")
def picnic_basket():
    p = Prop("GD_PicnicBasket_01")
    p.box("wood_light", (0, 0, 0.12), (0.45, 0.3, 0.24), taper=1.1)
    p.box("wood_dark", (0, 0, 0.26), (0.4, 0.26, 0.03))
    p.box("fabric_red", (0, -0.15, 0.2), (0.4, 0.01, 0.12))
    p.box("wood_dark", (0, 0, 0.35), (0.04, 0.2, 0.16), rot=(0, 90, 0))
    return p


def run():
    names = globals().get("DECOR_LIST")
    chosen = [k for k, (fn, g) in PIECES.items() if not names or k in names or g in names]
    x, row, y = 0.0, None, 0.0
    for key in chosen:
        fn, group = PIECES[key]
        if group != row:
            row, x, y = group, 0.0, y + 2.0 if row is not None else 0.0
        prop = fn()
        obj, coll = prop.finish()
        common.export_fbx(coll, f"Assets/Art/Global/Decor/{prop.name}.fbx")
        obj.location = (x, y, 0)
        x += max(0.4, obj.dimensions.x + 0.25)
    props_lib.write_interactions()
    print("decor done", len(chosen))


if __name__ == "__main__":
    run()
