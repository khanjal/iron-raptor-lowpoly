"""The ship's control panels (issue #118): the console, the bank terminal (green), the launch terminal (red).

Run in Blender:  import runpy; runpy.run_path(r"<repo>/art/scripts/terminals.py", run_name="__main__")
Optional global TERMINAL_LIST, e.g. ["bank", "launch"] (keys of TERMINALS), and STATE_LAMPS=False to leave out the three swappable lamps (the asset browser build). Each exports to Assets/Art/Global/Vehicles/<name>.fbx.

What is here (design notes: docs/art/terminal-notes.md):
  GV_ShipConsole_01         the desk along the ship's back wall: a sloped control ledge with button groups, a holo-ring between the two
                            terminals, glow strips and cables into the deck. Origin on the deck, centre of its base; 3.4 x 0.9 m like the
                            collider block FarmsteadBuilder puts there; the two terminals stand on its top plate at z = 0.93
  GV_ShipTerminalBank_01    the bank terminal: GREEN housing and a green curved screen, an intake slot with chevrons and rings that
                            stack up like a hologram, a bar graph (a ledger). Origin on the console top, over the middle of the console (the footing runs from y = -0.22 to +0.30); stands on the console
  GV_ShipTerminalLaunch_01  the launch terminal: RED housing and a red screen with a warning mark, a guarded button and a throw lever

Every terminal has three lamps as separate objects, `Lamp_Locked` (red), `Lamp_Ready` (green), `Lamp_Working` (amber): the game shows
the one that matches the terminal's state by turning their renderers on and off (Assets/Scripts/Interactables/TerminalLamps.cs).
In the FBX they are called `<model>_Lamp_Locked` and so on: Blender object names are unique across the file.

Like everything here the models face -Y, +X is the right of whoever looks at the screen, origin on the base. The sign rule (see the
blender-assets skill): a rotation about X by +t lowers the -Y end of a part, so Plane(tilt=+t) is a surface that leans its front down.
"""

import importlib
import math
import sys
from math import cos, radians, sin
from pathlib import Path

VEHICLES_CATEGORY = "Global/Vehicles"


_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
# Blender is shared by several sessions, each running scripts from its own checkout: a `common` another checkout imported first would
# make this one write its FBX into that checkout. Drop modules that came from somewhere else so they are imported from here.
for _n in ("common", "props_lib", "emitters", "ship_kit", "ship_fittings"):
    _m = sys.modules.get(_n)
    if _m is not None and Path(getattr(_m, "__file__", "") or "").resolve().parent != _HERE:
        sys.modules.pop(_n, None)

import bmesh
import bpy
from mathutils import Matrix, Vector

import common
import ship_fittings as fit_
import props_lib
import ship_kit
for _m in (common, props_lib, ship_kit):
    importlib.reload(_m)
from ship_kit import chain, put, ring_solid, solid, yz_prism
Prop = props_lib.Prop
rod = props_lib.rod


# ===== Helpers ===================================================================================================================

class Plane:
    """A tilted surface. At tilt 0 it is horizontal (v along +Y, normal up); tilt > 0 leans the front (-Y) down, 90 stands it up facing -Y,
    so a screen that leans back 12 degrees is tilt 78: v runs up it, the normal looks forward and a little up.
    at(u, v, h): u along X, v up the surface, h out along the normal."""

    def __init__(self, origin, tilt):
        self.o = Vector(origin)
        self.tilt = tilt
        self.t = radians(tilt)

    def at(self, u, v, h=0.0):
        c, s = cos(self.t), sin(self.t)
        return self.o + Vector((u, v * c - h * s, v * s + h * c))

    def box(self, p, colour, u, v, h, size, taper=1.0, spin=0.0):
        """A box lying on the surface: centre (u, v, h) in the surface's own axes, size (along X, up the surface, along the normal).
        spin turns it about the surface's normal (degrees), for chevrons and slanted marks."""
        p.box(colour, tuple(self.at(u, v, h)), size, rot=self.turned(spin), taper=taper)

    def inlay(self, p, base, mark, u, v, size, spin=0.0):
        """A mark that is colour in the surface itself: `base` is the colour there."""
        ship_kit.inlay(p, base, mark, tuple(self.at(u, v)), size, rot=self.turned(spin))

    def turned(self, spin):
        """Degrees that lay a box on the surface, turned `spin` about its normal."""
        if not spin:
            return (self.tilt, 0, 0)
        e = (Matrix.Rotation(radians(self.tilt), 3, "X") @ Matrix.Rotation(radians(spin), 3, "Z")).to_euler("XYZ")
        return (math.degrees(e.x), math.degrees(e.y), math.degrees(e.z))


SCREEN_TILT = 90 - 12      # a standing screen is a work surface turned up to 78 degrees: it leans back 12 degrees from the vertical


def lamp_objects(prop_name, body, coll, plane, v, h, us, size=0.06):
    """The three state lamps: separate meshes (Lamp_Locked red, Lamp_Ready green, Lamp_Working amber) parented to the body. Returns them."""
    made = []
    for key, colour, u in zip(("Locked", "Ready", "Working"), ("glow_red", "glow_green", "glow_amber"), us):
        orphan = bpy.data.meshes.get(f"{prop_name}_Lamp_{key}")
        if orphan is not None and orphan.users == 0:
            bpy.data.meshes.remove(orphan)                    # a leftover of an earlier build would give this mesh a .00N name in the FBX
        bm = bmesh.new()
        common.add_box(bm, tuple(plane.at(u, v, h)), (size, size, size * 0.8), rot_deg=(plane.tilt, 0, 0))
        o = common.new_mesh_object(f"{prop_name}_Lamp_{key}", bm, coll, colour, flat=True)
        o.parent = body
        made.append(o)
    return made


HOUSING_DARK, TRIM, DARK_TRIM = "alien_dark", "metal_dark", "black"
GREEN_GLOW, AMBER_GLOW = "glow_green", "glow_amber"


def disc_ring(p, colour, centre, r_out, width, height=0.02, n=6):
    """A flat hexagonal ring standing at centre."""
    put(p, ring_solid([(r_out - width, 0.0), (r_out, 0.0), (r_out, height), (r_out - width, height)], n, *centre), colour)


def ship_console(name="GV_ShipConsole_01"):
    """The desk along the ship's back wall: two angled wings of keys on faceted legs, a hex pillar between them carrying a holo ring. The flat top plate at
    z 0.93 is where the two terminals stand."""
    p = Prop(name)
    put(p, yz_prism([(-0.24, 0.84), (0.44, 0.84), (0.44, 0.93), (-0.24, 0.93)], -1.72, 1.72), HOUSING_DARK)
    front = Plane((0.0, -0.517, 0.79), 26.8)
    for sx in (-1, 1):
        put(p, solid([[(sx * x, y, z) for x, y, z in ((1.72, -0.24, 0.84), (2.219, -0.05, 0.84), (2.219, 0.44, 0.84), (1.72, 0.44, 0.84))],
                      [(sx * x, y, z) for x, y, z in ((1.72, -0.24, 0.93), (2.219, -0.05, 0.93), (2.219, 0.44, 0.93), (1.72, 0.44, 0.93))]]), TRIM)
        put(p, yz_prism([(-0.517, 0.79), (-0.24, 0.93), (-0.24, 0.79), (-0.5, 0.75)], min(sx * 0.42, sx * 1.72), max(sx * 0.42, sx * 1.72)), TRIM)
        for k in range(9):
            colour = ("glow_cyan", "alien_violet", AMBER_GLOW)[k % 3]
            front.box(p, colour, sx * (0.55 + 0.13 * k), 0.09, 0.01, (0.075, 0.075, 0.025))
            front.box(p, DARK_TRIM, sx * (0.55 + 0.13 * k), 0.215, 0.008, (0.07, 0.07, 0.02))
        for x in (0.55, 1.65):
            p.cyl(HOUSING_DARK, (sx * x, 0.16, 0.045), 0.2, 0.09, n=6)
            p.cyl(TRIM, (sx * x, 0.16, 0.46), 0.1, 0.78, n=6, top_radius=0.15)
        ship_kit.inlay(p, TRIM, "glow_cyan", tuple(front.at(sx * 1.1, 0.025)), (1.1, 0.02, 0.002), rot=(front.tilt, 0, 0))     # a light strip
        chain(p, "black", [(sx * 0.62, 0.3, 0.86), (sx * 0.85, 0.43, 0.45), (sx * 1.05, 0.43, 0.03)], 0.05)
        p.box(HOUSING_DARK, (sx * 2.09, 0.33, 1.13), (0.12, 0.2, 0.42), taper=0.6)
        p.box(AMBER_GLOW, (sx * 2.09, 0.26, 1.35), (0.06, 0.05, 0.03))
    p.cyl(HOUSING_DARK, (0, -0.02, 0.45), 0.24, 0.8, n=6)
    p.cyl(TRIM, (0, -0.02, 0.035), 0.34, 0.07, n=6)
    p.cyl("glow_cyan", (0, -0.02, 0.62), 0.25, 0.05, n=6)
    p.cyl(TRIM, (0, 0.0, 0.95), 0.27, 0.05, n=6)
    rod(p, "glow_cyan", (0, 0, 0.95), (0, 0, 1.31), 0.022)
    for z, r in ((1.08, 0.25), (1.2, 0.18), (1.3, 0.1)):
        disc_ring(p, "glow_cyan", (0, 0, z), r, 0.025, n=10)
        rod(p, "glow_cyan", (-r + 0.012, 0, z + 0.01), (r - 0.012, 0, z + 0.01), 0.012)
    return p


def _terminal_body(p, housing, glow, marks):
    """What the two terminals share: a splayed foot, a neck, a sloped key face, a leaning screen in a frame and a lamp rail over it."""
    put(p, solid([[(x, y, 0.0) for x, y in ((-0.42, -0.2), (0.42, -0.2), (0.5, 0.3), (-0.5, 0.3))],
                  [(x, y, 0.06) for x, y in ((-0.36, -0.14), (0.36, -0.14), (0.42, 0.28), (-0.42, 0.28))]]), DARK_TRIM)
    put(p, yz_prism([(-0.02, 0.05), (0.3, 0.05), (0.34, 0.45), (0.06, 0.36)], -0.24, 0.24), housing)
    face = Plane((0.0, -0.19, 0.27), 30)
    face.box(p, housing, 0.0, 0.2, -0.03, (1.16, 0.42, 0.07))
    face.box(p, TRIM, 0.0, 0.0, -0.01, (1.2, 0.04, 0.06))
    screen = Plane((0.0, 0.2, 0.44), 78)
    screen.box(p, housing, 0.0, 0.25, -0.04, (1.14, 0.56, 0.08))
    fit_.screen_slab(p, lambda u, v, back: tuple(screen.at(u, v, 0.002 if back else 0.014)), (-0.49, 0.49, 0.04, 0.46), glow, glow, marks)
    screen.box(p, TRIM, 0.0, 0.535, -0.01, (0.5, 0.09, 0.09))
    for sx in (-1, 1):
        put(p, yz_prism([(0.14, 0.4), (0.4, 0.4), (0.482, 1.03), (0.3, 1.081)], min(sx * 0.575, sx * 0.655), max(sx * 0.575, sx * 0.655)), TRIM)
        post = Plane((0.0, 0.14, 0.4), 90 - math.degrees(math.atan2(0.16, 0.681)))       # the post's leaning front
        post.inlay(p, TRIM, glow, sx * 0.615, 0.342, (0.025, 0.4, 0.002))
    return screen, face


def bank_terminal(name="GV_ShipTerminalBank_01"):
    """Green: an intake slot with chevrons, a bar ledger on the screen, a stack of coins turning over the face."""
    p = Prop(name)
    bars = [(-0.36 + 0.09 * k, h) for k, h in enumerate((0.1, 0.16, 0.13, 0.22, 0.2, 0.3))]
    marks = [(DARK_TRIM, fit_.oblong(u - 0.0275, u + 0.0275, 0.09, 0.09 + h)) for u, h in bars]
    marks += [(DARK_TRIM, fit_.oblong(0.18, 0.42, 0.125 + 0.09 * k, 0.155 + 0.09 * k)) for k in range(3)]
    screen, face = _terminal_body(p, "plant_green", GREEN_GLOW, marks)
    face.box(p, TRIM, -0.3, 0.2, 0.02, (0.4, 0.14, 0.03))
    face.box(p, DARK_TRIM, -0.3, 0.2, 0.04, (0.32, 0.035, 0.012))
    for k in range(3):
        for sx in (-1, 1):
            face.inlay(p, "plant_green", GREEN_GLOW, -0.3 + sx * 0.03, 0.04 + 0.04 * k, (0.07, 0.015, 0.002), spin=sx * -30)
    for row in range(3):
        for col in range(4):
            face.box(p, (GREEN_GLOW, "metal_galv", "alien_green")[(row + col) % 3], 0.12 + 0.09 * col, 0.09 + 0.09 * row, 0.019, (0.055, 0.055, 0.03))
    rod(p, TRIM, (0.43, 0.02, 0.36), (0.43, 0.02, 0.62), 0.018)
    for k, r in enumerate((0.085, 0.07, 0.055)):
        disc_ring(p, GREEN_GLOW, (0.43, 0.02, 0.45 + 0.07 * k), r, 0.025, n=10)
        rod(p, GREEN_GLOW, (0.43 - r + 0.012, 0.02, 0.46 + 0.07 * k), (0.43 + r - 0.012, 0.02, 0.46 + 0.07 * k), 0.012)
    return p, {"plane": screen, "v": 0.535, "h": 0.05, "us": (-0.12, 0.0, 0.12)}


def launch_terminal(name="GV_ShipTerminalLaunch_01"):
    """Red: a warning triangle on the screen, a button under a guard cage, a throw lever that leans out to the front, hazard stripes."""
    p = Prop(name)
    corners = ((-0.17, 0.11), (0.17, 0.11), (0.0, 0.4))
    marks = [(DARK_TRIM, fit_.stroke(a, b, 0.035)) for a, b in zip(corners, corners[1:] + corners[:1])]
    marks += [(DARK_TRIM, fit_.oblong(-0.02, 0.02, 0.195, 0.305)), (DARK_TRIM, fit_.oblong(-0.02, 0.02, 0.1425, 0.1775))]
    screen, face = _terminal_body(p, "barn_red", "glow_red", marks)
    for k in range(9):
        face.inlay(p, "barn_red", "hi_vis" if k % 2 else DARK_TRIM, -0.48 + 0.12 * k, 0.385, (0.12, 0.04, 0.002))
    face.box(p, TRIM, -0.32, 0.19, 0.02, (0.24, 0.22, 0.03))
    p.cyl(AMBER_GLOW, tuple(face.at(-0.32, 0.19, 0.055)), 0.065, 0.045, n=8, rot=(30, 0, 0))
    for sx in (-1, 1):
        rod(p, "hi_vis", tuple(face.at(-0.32 + sx * 0.1, 0.09, 0.03)), tuple(face.at(-0.32 + sx * 0.1, 0.19, 0.12)), 0.02)
        rod(p, "hi_vis", tuple(face.at(-0.32 + sx * 0.1, 0.19, 0.12)), tuple(face.at(-0.32 + sx * 0.1, 0.29, 0.03)), 0.02)
    face.box(p, DARK_TRIM, 0.34, 0.2, 0.012, (0.08, 0.28, 0.02))
    rod(p, "metal_galv", tuple(face.at(0.34, 0.14, 0.02)), (0.34, -0.27, 0.45), 0.04)
    p.cyl("glow_red", (0.34, -0.27, 0.46), 0.045, 0.07, n=7)
    for col in range(3):
        face.box(p, ("glow_red", AMBER_GLOW, "glow_cyan")[col], -0.08 + 0.09 * col, 0.17, 0.019, (0.055, 0.09, 0.03))
    return p, {"plane": screen, "v": 0.535, "h": 0.05, "us": (-0.12, 0.0, 0.12)}


# ===== Build and export ==========================================================================================================

TERMINALS = {
    "console": (ship_console, VEHICLES_CATEGORY),
    "bank": (bank_terminal, VEHICLES_CATEGORY),
    "launch": (launch_terminal, VEHICLES_CATEGORY),
}


def run():
    names = globals().get("TERMINAL_LIST") or list(TERMINALS)
    x = 0.0
    out = {}
    for key in names:
        fn, area = TERMINALS[key]
        built = fn()
        prop, lamps = built if isinstance(built, tuple) else (built, None)
        obj, coll = prop.finish()
        if lamps is not None and globals().get("STATE_LAMPS", True):      # the asset browser has no state to show: it builds without the three swappable lamps
            lamp_objects(prop.name, obj, coll, lamps["plane"], lamps["v"], lamps["h"], lamps["us"], lamps.get("size", 0.06))
        print(common.stats(obj))
        common.export_fbx(coll, f"Assets/Art/{area}/{prop.name}.fbx")
        obj.location.x = x
        x += max(1.0, obj.dimensions.x + 0.6)
        out[key] = obj
    print("terminals done", names)
    return out


if __name__ == "__main__":
    run()
    for _n in ("common", "props_lib", "emitters"):          # leave the next session's import to find its own copy
        sys.modules.pop(_n, None)
