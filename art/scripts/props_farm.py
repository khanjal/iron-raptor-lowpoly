"""Farm props, tools and fittings (asset list GT-, GI-, GL-, FM-): flat faceted models from simple solids.

Run in Blender:  import runpy; runpy.run_path(r"<repo>/art/scripts/props_farm.py", run_name="__main__")
Optional global PROP_LIST to build only some, e.g. PROP_LIST = ["barrel", "crate"]. Each exports to
Assets/Art/<Global or Farm>/Props/<name>.fbx. Props stand in a row along X for looking at.

Sizes are real: a barrel 0.9 m tall, a square bale 0.9 x 0.45 x 0.45 m. Every prop is built facing -Y with its
origin on the floor at the centre of its base. Add a prop by writing a function that returns a Prop and listing it in PROPS.
"""

import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import props_lib
import appliance_kit
import appliance_outdoor
from props_lib import Prop, wheel
import shapes
import yard_props
for _m in (common, props_lib, shapes, yard_props, appliance_kit, appliance_outdoor):
    importlib.reload(_m)
Prop = props_lib.Prop
wheel = props_lib.wheel
gable_roof = props_lib.gable_roof


def landline_phone():
    p = Prop("GE_LandlinePhone_01")
    p.box("black", (0, 0, 0.05), (0.22, 0.24, 0.1))
    p.box("black", (0, 0, 0.115), (0.24, 0.07, 0.04))
    p.box("black", (-0.1, 0, 0.13), (0.05, 0.09, 0.05))
    p.box("black", (0.1, 0, 0.13), (0.05, 0.09, 0.05))
    p.cyl("metal_galv", (0, -0.075, 0.1), 0.05, 0.012, n=8)
    return p


# ---- The power line (issue #144): utility poles with a crossarm and insulators, and the meter box on the farmhouse wall -------------
# Wire attach points (the Unity side, Assets/Editor/FarmsteadPowerLines.cs, hangs the wires from these; pole at the origin, arm along X
# on the +Z side of the pole after the import; Blender's +X arrives as -X in Unity, so what is at Blender +X is on the pole's -X side there): top arm at 7.45 m, insulators at x = -0.9 and +0.9, wire sits 7.70 m up; the middle wire sits on a pin on the pole top, 8.215 m up. The corner pole has its top
# arm along Y (the road line) and a lower arm along X at 6.35 m, wire 6.60 m up. The transformer pole has two spools on its Unity -X side (Blender +X, the side facing the house) at 6.15 and 6.50, the can on its Unity +X side.

ARM_Z = 7.45
ARM_FACE = -0.185          # arms are bolted on the front (-Y) face of the pole


bare_bulb, pole_lamp, service_entry, floodlight_stand = (appliance_outdoor.bare_bulb, appliance_outdoor.pole_lamp,
                                                          appliance_outdoor.service_entry, appliance_outdoor.floodlight_stand)
utility_pole, utility_pole_corner, utility_pole_transformer = (appliance_outdoor.utility_pole, appliance_outdoor.utility_pole_corner,
                                                               appliance_outdoor.utility_pole_transformer)

PROPS = {
    "barrel": (yard_props.barrel, "Global"),
    "crate": (yard_props.crate, "Global"), "milk_can": (yard_props.milk_can, "Global"), "hay_square": (yard_props.hay_square, "Global"), "hay_round": (yard_props.hay_round, "Global"),
    "wheelbarrow": (yard_props.wheelbarrow, "Global"), "jerrycan": (yard_props.jerrycan, "Global"), "feed_sack": (yard_props.feed_sack, "Global"),
    "stool": (yard_props.stool, "Global"), "firewood": (yard_props.firewood_stack, "Global"), "firewood_triangle": (yard_props.firewood_triangle, "Global"), "firewood_small": (yard_props.firewood_small, "Global"),
    "firewood_loose": (yard_props.firewood_loose, "Global"), "chopping_block": (yard_props.chopping_block, "Global"),
    "fence": (yard_props.fence_section, "Global"), "gate": (yard_props.gate, "Global"), "mailbox": (yard_props.mailbox_post, "Global"),
    "bare_bulb": (bare_bulb, "Global"), "pole_lamp": (pole_lamp, "Global"), "phone": (landline_phone, "Global"),
    "utility_pole": (utility_pole, "Global"), "utility_pole_corner": (utility_pole_corner, "Global"), "utility_pole_transformer": (utility_pole_transformer, "Global"),
    "service_entry": (service_entry, "Global"), "floodlight_stand": (floodlight_stand, "Global"),
    "doghouse": (yard_props.doghouse, "Farm"), "generator": (yard_props.generator, "Farm"), "trough": (yard_props.water_trough, "Farm"), "scarecrow": (yard_props.scarecrow, "Farm"),
}

names = globals().get("PROP_LIST") or list(PROPS)
x = 0.0
for key in names:
    fn, area = PROPS[key]
    prop = fn()
    obj, coll = prop.finish()
    print(common.stats(obj))
    common.export_fbx(coll, f"Assets/Art/{area}/Props/{prop.name}.fbx")
    obj.location.x = x
    x += max(1.0, obj.dimensions.x + 0.5)
props_lib.write_interactions()
print("props done", len(names))
