"""Farm props, tools and fittings (asset list GT-, GI-, GL-, FM-): flat faceted models from simple solids.

Run in Blender:  import runpy; runpy.run_path(r"<repo>/art/scripts/props_farm.py", run_name="__main__")
Optional global PROP_LIST to build only some, e.g. PROP_LIST = ["barrel", "crate"]. Each exports to
Assets/Art/<Global or Farm>/Props/<name>.fbx. Props stand in a row along X for looking at.

Sizes are real: a rake is 1.6 m, a barrel 0.9 m tall, a square bale 0.9 x 0.45 x 0.45 m. Every prop is built facing -Y with its
origin on the floor at the centre of its base. Add a prop by writing a function that returns a Prop and listing it in PROPS.
"""

import importlib
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import props_lib
from props_lib import Prop, wheel
import shapes
import yard_props
for _m in (common, props_lib, shapes, yard_props):
    importlib.reload(_m)
Prop = props_lib.Prop
wheel = props_lib.wheel
gable_roof = props_lib.gable_roof


def rake():
    p = Prop("GT_Rake_01")
    p.cyl("wood_light", (0, 0, 0.82), 0.016, 1.4, n=6)                                  # from inside the socket (up from z 0.12) to the top
    p.box("metal_dark", (0, -0.0, 0.03), (0.42, 0.03, 0.03))
    for i in range(8):
        p.box("metal_galv", (-0.18 + i * 0.0514, 0.0, 0.035), (0.012, 0.012, 0.07), taper=0.5)
    p.box("metal_dark", (0, 0, 0.095), (0.036, 0.036, 0.15))                            # the socket: from the head bar (z 0.015-0.045) up to z 0.17
    return p


def shovel():
    p = Prop("GT_Shovel_01")
    p.cyl("wood_light", (0, 0, 0.775), 0.016, 1.01, n=6)                                 # from inside the socket (z 0.27) to inside the D handle (z 1.28)
    p.box("wood_light", (0, 0, 1.28), (0.12, 0.02, 0.03))              # D handle
    p.box("metal_galv", (0, -0.03, 0.15), (0.22, 0.012, 0.30), taper=0.55)
    p.box("metal_dark", (0, -0.01, 0.32), (0.035, 0.056, 0.12))                         # the socket: it holds the shaft and touches the blade
    return p


def pitchfork():
    p = Prop("GT_Pitchfork_01")
    p.cyl("wood_light", (0, 0, 0.99), 0.016, 1.48, n=6)                                  # from inside the socket (z 0.25) to the top
    p.box("metal_dark", (0, 0, 0.3), (0.035, 0.035, 0.12))                              # the socket the handle sits in
    p.box("metal_dark", (0, 0, 0.26), (0.20, 0.014, 0.014))
    for x in (-0.09, 0.0, 0.09):
        p.box("metal_dark", (x, 0, 0.13), (0.012, 0.012, 0.26), taper=0.3)
    return p


def bare_bulb():
    p = Prop("GL_BareBulb_01")
    p.cyl("black", (0, 0, 0.6), 0.008, 1.2, n=4)                          # the cord, hanging from the origin upwards
    p.cyl("metal_dark", (0, 0, 0.02), 0.03, 0.05, n=6)
    p.cyl("glow_cyan", (0, 0, -0.04), 0.035, 0.08, n=8, top_radius=0.02)
    return p


def pole_lamp():
    p = Prop("GL_PoleLamp_01")
    p.cyl("wood_dark", (0, 0, 3.0), 0.09, 6.0, n=8, top_radius=0.07)
    p.box("wood_dark", (0, -0.4, 5.85), (0.07, 0.8, 0.07))
    p.cyl("metal_dark", (0, -0.8, 5.78), 0.18, 0.1, n=8, top_radius=0.06)
    p.cyl("glow_cyan", (0, -0.8, 5.7), 0.1, 0.06, n=8)
    return p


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


def pin_insulator(p, x, y, z):
    """A pin insulator standing on z: an iron pin, a wide skirt and a narrower head; the wire sits 0.17 m above z."""
    p.cyl("metal_dark", (x, y, z + 0.04), 0.018, 0.08, n=5)
    p.cyl("porcelain", (x, y, z + 0.085), 0.058, 0.05, n=7, top_radius=0.05)
    p.cyl("porcelain", (x, y, z + 0.14), 0.04, 0.06, n=7, top_radius=0.03)


def utility_pole_body(p):
    """A tapered 8 m pole (0.34 m across at the foot, 0.22 at the top), a weathered butt band and a cap."""
    p.cyl("wood_grey", (0, 0, 4.0), 0.17, 8.0, n=8, top_radius=0.11)
    p.cyl("wood_dark", (0, 0, 1.0), 0.175, 0.5, n=8, top_radius=0.17)        # the creosoted butt
    p.cyl("wood_dark", (0, 0, 8.02), 0.10, 0.05, n=8, top_radius=0.05)       # a little cap
    pin_insulator(p, 0, 0, 8.045)                                            # the middle wire sits on a pin on the top of the pole (wire 8.215 m up), not on the arm: it would run through the pole
    p.box("metal_dark", (0, -0.13, 3.0), (0.03, 0.02, 2.4))                  # the ground wire's strap down the front


def _crossarm_x(p, z, face, reach, braces, middle):
    """A crossarm on the front face of the pole (along x)."""
    p.box("wood_dark", (0, face + 0.02, z), (2.0 * reach, 0.15, 0.13))      # 0.15 deep, its front face stays at face - 0.055 and its back goes into the pole
    for x in ((-0.9 * reach, 0.0, 0.9 * reach) if middle else (-0.9 * reach, 0.9 * reach)):
        pin_insulator(p, x, face, z + 0.065)
    if braces:
        for s in (-1, 1):
            props_lib.rod(p, "metal_galv", (s * 0.06, face * 0.54, z - 0.75), (s * 0.7, face, z - 0.05), w=0.035, h=0.05)


def _crossarm_y(p, z, face, reach, braces, middle):
    """A crossarm on the Blender -X face of the pole (along y)."""
    x0 = face                                                            # the Blender -X face: Unity +X, where the road wires are tied
    p.box("wood_dark", (x0 + 0.02, 0, z), (0.15, 2.0 * reach, 0.13))
    for y in ((-0.9 * reach, 0.0, 0.9 * reach) if middle else (-0.9 * reach, 0.9 * reach)):
        pin_insulator(p, x0, y, z + 0.065)
    if braces:
        for s in (-1, 1):
            props_lib.rod(p, "metal_galv", (x0 * 0.54, s * 0.06, z - 0.75), (x0, s * 0.7, z - 0.05), w=0.05, h=0.035)


def crossarm(p, z, along="x", face=-0.185, reach=1.0, braces=True, middle=False):
    """A crossarm 2 m long with a pin insulator at each end (and in the middle if `middle`: only the lower arm, the top arm's middle wire sits on the pole top) and two angle braces. along x: on the front face, along y: on the +X face."""
    if along == "x":
        _crossarm_x(p, z, face, reach, braces, middle)
    else:
        _crossarm_y(p, z, face, reach, braces, middle)


def utility_pole():
    p = Prop("GL_UtilityPole_01")
    utility_pole_body(p)
    crossarm(p, ARM_Z)
    return p


def utility_pole_corner():
    """Where the line turns: the road line on the top arm (along Y), the branch to the farm on a lower arm (along X)."""
    p = Prop("GL_UtilityPoleCorner_01")
    utility_pole_body(p)
    crossarm(p, ARM_Z, along="y")
    crossarm(p, 6.35, along="x", middle=True)
    return p


def utility_pole_transformer():
    """The last pole of the farm's branch: a pole-top transformer on the Unity +X side and the secondary spools on the Unity -X side (Blender +X: the X axis is mirrored on import), where the service drop starts."""
    p = Prop("GL_UtilityPoleTransformer_01")
    utility_pole_body(p)
    crossarm(p, ARM_Z)
    p.box("metal_dark", (-0.2, 0, 6.85), (0.34, 0.07, 0.07))                 # the hanger
    p.cyl("metal_galv", (-0.5, 0, 6.45), 0.2, 0.64, n=10)                    # the can
    p.cyl("metal_galv", (-0.5, 0, 6.8), 0.2, 0.06, n=10, top_radius=0.15)    # its lid
    for y in (-0.08, 0.08):
        p.cyl("porcelain", (-0.5, y, 6.88), 0.035, 0.1, n=6, top_radius=0.025)  # the bushings
    p.box("metal_dark", (0.14, 0, 6.32), (0.1, 0.05, 0.55))                 # the secondary rack on the Unity -X side
    for z in (6.15, 6.5):
        p.cyl("porcelain", (0.22, 0, z), 0.04, 0.07, n=6, axis="x")         # the spools the drop wires are tied to
    return p


def service_entry():
    """Wall-mounted: a meter box (origin = its middle, the back flat on the wall), the disconnect below it and a conduit riser up to a weatherhead
    3.5 m above the meter, where the drop from the pole ends. Faces -Y like everything (Unity +Z): turn it to face out of the wall."""
    p = Prop("GL_ServiceEntry_01")
    d = 0.14                                                                 # depth of the box
    p.box("metal_galv", (0, -d / 2, 0.0), (0.32, d, 0.44))                   # the meter box
    p.cyl("glass", (0, -d - 0.005, 0.03), 0.105, 0.05, n=10, axis="y")        # the meter's glass
    p.cyl("metal_dark", (0, -d + 0.015, 0.03), 0.115, 0.03, n=10, axis="y")  # its ring
    p.box("porcelain", (0, -d + 0.005, 0.03), (0.15, 0.01, 0.15))            # the dial
    p.box("metal_dark", (0, -d / 2, 0.255), (0.12, 0.1, 0.06))               # the hub on top
    p.box("metal_galv", (0, -0.065, -0.39), (0.26, 0.13, 0.34))              # the disconnect box
    p.box("metal_dark", (0.0, -0.135, -0.39), (0.04, 0.02, 0.2))             # its lever
    p.cyl("metal_galv", (0, -0.07, 1.9), 0.026, 3.3, n=6)                    # the riser conduit (0.25 m up to 3.55 m)
    for z in (1.0, 2.3, 3.2):
        p.box("metal_dark", (0, -0.035, z), (0.07, 0.07, 0.03))              # clamps
    p.cyl("metal_dark", (0, -0.07, 3.56), 0.05, 0.1, n=7, top_radius=0.035)  # the weatherhead body
    p.box("metal_dark", (0, -0.12, 3.62), (0.09, 0.1, 0.07))                 # its hood, bent out and down
    p.box("metal_dark", (0, -0.17, 3.57), (0.09, 0.03, 0.12))
    return p


def floodlight_stand():
    """The FBI's floodlight (issue #19): a tripod with a mast and a big lamp head. The lamp looks along -Y (Unity +Z); origin on the ground at the middle of the legs.
    The head's middle is 3.1 m up: the beam in Unity starts there (FbiFloodlight.mountHeight)."""
    p = Prop("GL_FloodlightStand_01")
    for ang in (90, 210, 330):
        fx, fy = 0.8 * math.cos(math.radians(ang)), 0.8 * math.sin(math.radians(ang))
        props_lib.rod(p, "metal_dark", (0, 0, 1.05), (fx, fy, 0.03), w=0.05)                    # a leg, from the collar to its foot
        p.box("rubber", (fx, fy, 0.015), (0.12, 0.12, 0.03))                          # its foot
    p.cyl("metal_dark", (0, 0, 1.05), 0.07, 0.14, n=8)                                # the collar the legs meet at
    p.cyl("metal_galv", (0, 0, 2.05), 0.03, 2.1, n=8)                                 # the mast, from the collar up
    p.box("metal_dark", (0, 0, 3.1), (0.82, 0.24, 0.5))                               # the lamp head
    p.box("paint_white", (0, -0.125, 3.1), (0.7, 0.02, 0.38))                         # the lens
    p.box("metal_dark", (0, -0.14, 3.1), (0.72, 0.02, 0.04))                          # a bar across it
    for sx in (-1, 1):
        p.box("metal_dark", (sx * 0.43, 0.0, 3.1), (0.04, 0.2, 0.28))                 # the yoke it swings in
    p.box("metal_dark", (0, 0.18, 3.1), (0.5, 0.12, 0.34))                            # the housing at the back
    return p


PROPS = {
    "rake": (rake, "Global"), "shovel": (shovel, "Global"), "pitchfork": (pitchfork, "Global"), "barrel": (yard_props.barrel, "Global"),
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
