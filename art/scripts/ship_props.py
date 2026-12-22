"""Alien set dressing for the landed ship's inner wall ring (issue #143): lockers, a stasis pod, specimen jars, a cable conduit, a holo-map table,
a medical couch, a tool rack and a sample rack, and the helm, screens, cargo, bunks and table. Drawn like the ships' own insides (ship_fittings.py).
The helm and the table have sitting spots (slots Seat_1 ...). Glass with something behind it is clear_glass.

Run in Blender:  import runpy; runpy.run_path(r"<repo>/art/scripts/ship_props.py", run_name="__main__")
Optional global SHIP_PROP_LIST, e.g. ["pod", "jars"] (keys of SHIP_PROPS). Each exports to Assets/Art/Global/Vehicles/<name>.fbx.
Optional global SHIP_PROP_LAYOUT = True lays the finished props out in the ship's plan (LAYOUT, which Assets/Editor/FarmsteadShipInterior.cs
repeats) in the scene, for a look; it is for pictures only and nothing is exported from it.

Every model is a prop like the rest: it faces -Y (the front is the side you walk up to), the origin is on the floor at the middle of its
footprint, 1 unit = 1 m. A wall piece has its BACK on +Y (the ship's wall) and is placed with its back flush on one of the ship's flat
wall panels. run() prints how far each model's back is behind its origin (the `Back` numbers in Assets/Editor/FarmsteadShipInterior.cs: copy
them there when a model changes) and FarmsteadSelfTest checks the built pieces against the ship's walls, deck, ceiling and the clear areas.

Nothing hangs in the air: every part rests on, or is fixed to, something else in the same model (a hologram stands on a beam, a hanging
tool on a hook on the back plate, a jar's specimen on a plinth inside it).
"""

import importlib
import sys
from math import cos, radians, sin
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
# Blender is shared by several sessions, each running scripts from its own checkout: a `common` another checkout imported first would
# make this one write its FBX into that checkout. Drop modules that came from somewhere else so they are imported from here.
for _n in ("common", "props_lib", "emitters", "ship_kit", "ship_engines", "ship_fittings"):
    _m = sys.modules.get(_n)
    if _m is not None and Path(getattr(_m, "__file__", "") or "").resolve().parent != _HERE:
        sys.modules.pop(_n, None)

import bmesh
import bpy
from mathutils import Vector

import common
import props_lib
import ship_kit
import ship_fittings as fit_
for _m in (common, props_lib, ship_kit, fit_):
    importlib.reload(_m)
from ship_kit import (ACID, AMBER, BLACK, CLEAR, CYAN, DARK, GREY, METAL, RUST, VIOLET, YELLOW, At as props_lib_at, chain, circle, dome, fit, polar, put, ring,
                      round_solid, solid, turned_solid)
Prop = props_lib.Prop
rod = props_lib.rod

# nominal depth (into the room from the wall) and width along the wall, metres; the models are built from these
DEPTH = {"lockers": 0.55, "pod": 0.90, "jars": 0.62, "conduit": 0.34, "holo": 1.50, "couch": 0.95, "tools": 0.46, "samples": 0.40,
         "helm": 1.30, "navscreen": 0.50, "radar": 0.90, "crates": 0.90, "drums": 0.80, "bunk": 0.95, "mess": 1.10}
WIDTH = {"lockers": 2.10, "pod": 0.90, "jars": 2.00, "conduit": 1.30, "holo": 1.50, "couch": 2.00, "tools": 1.50, "samples": 1.20,
         "helm": 1.40, "navscreen": 1.90, "radar": 0.90, "crates": 2.30, "drums": 1.50, "bunk": 2.00, "mess": 1.60}


# ===== Pieces ====================================================================================================================
# Drawn with the same functions as the insides of the ships (ship_fittings.py) and fitted to the box each piece has always filled, so the layouts below hold.

def made(name, box=None):
    """A new piece; with box (x0, y0, z0, x1, y1, z1) it is fitted to exactly that."""
    p = Prop(name)
    if box:
        fit(p, box)
    return p


GREEN = "glow_green"


def backplate(p, w, y, height, colour=DARK, z0=0.0):
    p.box(colour, (0, y, z0 + (height - z0) / 2), (w, 0.08, height - z0))


def lockers(name="GV_ShipLockers_01"):
    """Three rounded lockers with lit slits on a dark plinth."""
    p = made(name, (-1.08, -0.358, 0, 1.08, 0.305, 2.1))
    p.box(METAL, (0, 0.02, 0.06), (2.1, 0.5, 0.12))
    for k in range(3):
        fit_.locker(p, ((k - 1) * 0.68, 0.0, 0.12), DARK, lit=CYAN if k != 1 else AMBER)
        front = -0.25 * (1 - 0.04 * (1.0 - 0.12) / 1.9)                                 # the locker's tapered front, half way up the panel
        ship_kit.inlay(p, DARK, GREY, ((k - 1) * 0.68, front, 1.0), (0.44, 0.002, 0.9))
    p.box(METAL, (0, 0.05, 2.06), (2.16, 0.56, 0.08))
    return p


def pod(name="GV_ShipPod_01"):
    """A leaning stasis pod: a clear front with a grey sleeper behind it."""
    p = made(name, (-0.416, -0.435, 0, 0.416, 0.521, 2.23))
    put(p, round_solid([(0.0, 0.44), (0.18, 0.44), (0.3, 0.3)], 8, 22.5), DARK)
    backplate(p, 0.6, 0.3, 2.0, GREY, 0.2)
    put(p, round_solid([(1.92, 0.34), (2.1, 0.42), (2.23, 0.2)], 8, 22.5), DARK)
    ring(p, CYAN, (0, 0, 1.9), 0.26, 0.36, 0.05, n=8, phase=22.5)
    put(p, turned_solid([(0.3, 0.1), (0.9, 0.17), (1.35, 0.2), (1.45, 0.07)], (0, 0.08, 0), n=6), GREY)
    put(p, turned_solid([(1.45, 0.07), (1.62, 0.16), (1.8, 0.09)], (0, 0.06, 0), n=6), GREY)
    for sx in (-1, 1):
        p.box(BLACK, (sx * 0.06, -0.08, 1.64), (0.07, 0.03, 0.045), rot=(0, sx * 20, 0))
    for sx in (-1, 1):
        rod(p, METAL, (sx * 0.34, -0.12, 0.25), (sx * 0.34, -0.12, 1.95), 0.07)
    front = [[(0.33 * cos(radians(a)), -0.12 - 0.26 * sin(radians(a)), z) for a in (0, 45, 90, 135, 180)] for z in (0.3, 1.92)]
    for i in range(4):
        p.poly(CLEAR, [front[0][i], front[0][i + 1], front[1][i + 1], front[1][i]], away_from=(0, 0, 1.1))
    return p


def jars(name="GV_ShipJars_01"):
    """A counter with three domed specimen jars."""
    p = made(name, (-1.02, -0.341, 0, 1.02, 0.33, 1.8))
    p.box(METAL, (0, 0.02, 0.4), (1.96, 0.56, 0.8))
    ship_kit.inlay(p, METAL, DARK, (0, -0.26, 0.4), (1.8, 0.002, 0.5))
    ship_kit.inlay(p, METAL, CYAN, (0, -0.26, 0.7), (1.8, 0.002, 0.04))
    for k, (colour, tall) in enumerate(((ACID, 0.95), (VIOLET, 0.8), (ACID, 0.7))):
        x = (k - 1) * 0.66
        p.cyl(DARK, (x, 0, 0.85), 0.27, 0.1, n=8)
        put(p, turned_solid([(0.0, 0.07), (tall * 0.3, 0.17), (tall * 0.55, 0.1), (tall * 0.75, 0.15), (tall * 0.85, 0.05)], (x, 0, 0.9), n=6), colour)
        dome(p, [circle(r, z, 8, x) for r, z in ((0.25, 0.9), (0.25, 0.9 + tall * 0.8), (0.16, 0.9 + tall * 0.98), (0.03, 0.9 + tall))])
    return p


def cable_run(name="GV_ShipConduit_01"):
    """Fat ribbed pipes from deck to ceiling with a junction box."""
    p = made(name, (-0.65, -0.155, 0.0, 0.65, 0.22, 2.8))
    backplate(p, 1.3, 0.18, 2.8)
    for x, r, colour in ((-0.42, 0.14, METAL), (-0.08, 0.09, VIOLET), (0.34, 0.16, METAL)):
        p.cyl(colour, (x, 0.0, 1.395), r, 2.79, n=8)        # just under the plate's top
        for z in (0.3, 0.9, 1.5, 2.1, 2.6):
            p.cyl(DARK, (x, 0.0, z), r * 1.14, 0.09, n=8)
    p.box(DARK, (0.34, -0.1, 1.25), (0.42, 0.16, 0.36))
    ship_kit.inlay(p, DARK, AMBER, (0.34, -0.18, 1.3), (0.26, 0.002, 0.06))
    for z in (1.05, 1.75):
        chain(p, RUST, [(-0.42, -0.14, z + 0.2), (-0.1, -0.14, z), (0.34, -0.12, z + 0.25)], 0.04)
    return p


def holo_table(name="GV_ShipHoloTable_01"):
    """A hexagonal table throwing a cone of light with a little world in it."""
    p = made(name, (-0.74, -0.641, 0, 0.74, 0.641, 1.86))
    put(p, round_solid([(0.0, 0.42), (0.1, 0.34), (0.7, 0.22), (0.78, 0.74), (0.92, 0.74), (0.95, 0.62)], 6), DARK)
    ring(p, METAL, (0, 0, 0.95), 0.45, 0.6, 0.04, n=6)
    p.cyl(CYAN, (0, 0, 0.96), 0.42, 0.02, n=6)
    for k in range(6):
        x, y = polar(1.0, k * 60)
        rod(p, CYAN, (x * 0.35, y * 0.35, 0.96), (x * 0.56, y * 0.56, 1.62), 0.014)
    put(p, round_solid([(1.3, 0.05), (1.42, 0.2), (1.62, 0.2), (1.74, 0.05)], 8), GREEN)
    ring(p, CYAN, (0, 0, 1.5), 0.3, 0.33, 0.02, n=10)
    rod(p, CYAN, (0, 0, 0.96), (0, 0, 1.3), 0.02)
    p.cyl(AMBER, (0.3, 0, 1.54), 0.05, 0.08, n=6)
    p.cyl(CYAN, (0, 0, 1.82), 0.02, 0.16, n=5)
    return p


def couch(name="GV_ShipCouch_01"):
    """A medical couch under a scanner hoop."""
    p = made(name, (-1.02, -0.4, 0, 0.95, 0.7, 1.8))
    fit_.table(p, (0.0, 0.0, 0.0), top=GREY, frame=DARK, yaw=90.0)
    backplate(p, 1.9, 0.62, 1.8, DARK)
    ship_kit.inlay(p, DARK, CYAN, (0.3, 0.58, 1.35), (0.6, 0.002, 0.3))
    for k in range(5):
        ship_kit.inlay(p, CYAN, ACID, (0.1 + 0.1 * k, 0.58, 1.3 + 0.06 * (k % 3)), (0.07, 0.002, 0.02))
    return p


def tool_rack(name="GV_ShipToolRack_01"):
    """A pegboard of big tools: a welder, a clamp, a coil of cable and a wrench, over a bench."""
    p = made(name, (-0.75, -0.23, 0, 0.75, 0.23, 2.0))
    backplate(p, 1.5, 0.19, 2.0, GREY)
    p.box(DARK, (0, 0.0, 0.8), (1.46, 0.44, 0.08))
    for sx in (-1, 1):
        p.box(METAL, (sx * 0.68, 0.0, 0.4), (0.08, 0.4, 0.8))
    rod(p, METAL, (-0.55, 0.12, 1.1), (-0.55, 0.12, 1.75), 0.08)
    ring_y = [(-0.55 + 0.14 * cos(radians(a)), 0.12, 1.8 + 0.14 * sin(radians(a))) for a in (-40, 30, 90, 150, 220)]
    chain(p, METAL, ring_y, 0.07)
    p.cyl(YELLOW, (-0.12, 0.08, 1.5), 0.13, 0.4, n=8)
    p.cyl(METAL, (-0.12, 0.0, 1.25), 0.05, 0.22, n=6, axis="y")
    p.cyl(CYAN, (-0.12, -0.13, 1.25), 0.03, 0.05, n=6, axis="y")
    loop_ = [(0.42 + 0.22 * cos(radians(a)), 0.12, 1.5 + 0.22 * sin(radians(a))) for a in range(0, 361, 45)]
    chain(p, VIOLET, loop_, 0.06)
    for x, colour in ((-0.45, RUST), (0.0, GREEN), (0.42, AMBER)):
        p.box(colour, (x, -0.02, 0.94), (0.3, 0.24, 0.2))
    p.box(METAL, (0, 0.13, 1.93), (1.3, 0.1, 0.06))
    return p


def sample_rack(name="GV_ShipSampleRack_01"):
    """A rack of big vials, each lit in its own colour behind clear glass."""
    p = made(name, (-0.6, -0.212, 0, 0.6, 0.2, 1.6))
    backplate(p, 1.2, 0.16, 1.6, METAL)
    for sx in (-1, 1):
        p.box(METAL, (sx * 0.57, -0.02, 0.8), (0.06, 0.38, 1.6))
    for k, z in enumerate((0.2, 0.68, 1.16)):
        p.box(DARK, (0, -0.02, z), (1.1, 0.36, 0.06))
        for j in range(3):
            x = (j - 1) * 0.34
            p.cyl((CYAN, ACID, AMBER, VIOLET)[(j + k) % 4], (x, -0.03, z + 0.14), 0.07, 0.22, n=6)
            dome(p, [circle(0.1, z + h, 6, x, -0.03) for h in (0.03, 0.32)])
            p.cyl(GREY, (x, -0.03, z + 0.34), 0.11, 0.05, n=6)
    return p


def helm(name="GV_ShipHelm_01"):
    """A pilot's chair before a wrap console and screen."""
    p = made(name)
    fit_.station(p, (0.0, -0.73, 0.0), yaw=180.0)
    backplate(p, 1.44, 0.29, 1.0, METAL)
    for sx in (-1, 1):
        p.box(DARK, (sx * 0.66, -0.05, 0.4), (0.14, 0.6, 0.8))
        p.box(AMBER, (sx * 0.66, -0.05, 0.815), (0.08, 0.4, 0.03))
    marks = [("screen", fit_.oblong(-0.62, 0.62, 1.04, 1.56))]
    marks += [(CYAN, fit_.oblong(x - 0.09, x + 0.09, z - 0.02, z + 0.02)) for x, z in ((-0.35, 1.4), (0.1, 1.22), (0.4, 1.36))]
    fit_.screen_slab(p, lambda u, v, back: (u, 0.31 if back else 0.21, v), (-0.7, 0.7, 0.97, 1.63), DARK, DARK, marks)
    return fit_.done(p)


def plot_course(p, xs, ys, course):
    """The bent screen's picture (front corners xs, ys), the course and its marks being colour in the screen's own surface."""
    marks = [(CYAN, fit_.stroke(a, b, 0.024)) for a, b in zip(course, course[1:])]
    marks += [(colour, fit_.oblong(x - 0.04, x + 0.04, z - 0.04, z + 0.04)) for (x, z), colour in zip(course, (ACID, CYAN, CYAN, AMBER))]
    for i in range(len(xs) - 1):
        x0, x1, y0, y1 = xs[i], xs[i + 1], ys[i], ys[i + 1]
        for paint, poly in fit_.split_shapes(fit_.oblong(x0, x1, 1.0, 2.0), "screen", marks):
            p.poly(paint, [(x, y0 + (y1 - y0) * (x - x0) / (x1 - x0), z) for x, z in poly], facing=(0, -1, 0))


def navscreen(name="GV_ShipNavScreen_01"):
    """A wide curved screen with a course plotted on it."""
    p = made(name, (-0.97, -0.24, 0, 0.97, 0.25, 2.1))
    xs, ys = (-0.96, -0.5, 0.0, 0.5, 0.96), (-0.06, 0.08, 0.13, 0.08, -0.06)
    for i in range(4):
        a, b = (xs[i], ys[i]), (xs[i + 1], ys[i + 1])
        rings = [[(*a, z), (*b, z), (b[0], b[1] + 0.1, z), (a[0], a[1] + 0.1, z)] for z in (0.9, 1.0, 2.0, 2.1)]
        bm = solid(rings)
        bm.normal_update()
        front = [f for f in bm.faces if f.normal.y < -0.5 and 1.0 < f.calc_center_median().z < 2.0]
        bmesh.ops.delete(bm, geom=front, context="FACES_ONLY")           # the picture takes its place
        put(p, bm, DARK)
    plot_course(p, xs, ys, [(-0.7, 1.2), (-0.3, 1.55), (0.15, 1.4), (0.65, 1.78)])
    p.box(METAL, (0, 0.18, 0.5), (0.3, 0.14, 1.0))
    p.box(METAL, (0, 0.05, 0.05), (1.0, 0.4, 0.1))
    p.box(DARK, (0, -0.04, 0.72), (1.2, 0.38, 0.1))
    for k in range(6):
        p.box((AMBER, ACID)[k % 2], (-0.4 + 0.16 * k, -0.18, 0.79), (0.08, 0.08, 0.04))
    return p


def sweep_screen(p, z, radius):
    """A round screen on a dish: its two range rings and the sweep are cut into its face."""
    def corner(r, k):
        return polar(r, 36 * k)
    marks = [(ACID, [corner(r, k), corner(r + 0.012, k), corner(r + 0.012, k + 1), corner(r, k + 1)]) for r in (0.12, 0.22) for k in range(10)]
    marks.append((ACID, fit_.stroke((0.0, 0.0), (0.2, -0.14), 0.02)))
    face = [corner(radius, k) for k in range(10)]
    for k in range(10):
        a, b = face[k], face[(k + 1) % 10]
        p.poly("screen", [(*a, z - 0.012), (*b, z - 0.012), (*b, z), (*a, z)], away_from=(0, 0, z - 0.006))
    for colour, piece_ in fit_.split_shapes(face, "screen", marks):
        p.poly(colour, [(x, y, z) for x, y in piece_], facing=(0, 0, 1))


def radar_post(name="GV_ShipRadarPost_01"):
    """A post carrying a tilted dish over a round sweep screen."""
    p = made(name, (-0.388, -0.388, 0, 0.388, 0.388, 1.735))
    put(p, round_solid([(0.0, 0.39), (0.08, 0.36), (0.16, 0.1)], 8), DARK)
    p.cyl(METAL, (0, 0, 0.6), 0.08, 0.9, n=6)
    put(p, round_solid([(0.98, 0.14), (1.08, 0.32), (1.14, 0.32)], 10), DARK)
    sweep_screen(p, 1.151, 0.27)
    rod(p, METAL, (0, 0.2, 1.1), (0, 0.24, 1.5), 0.05)
    put(p, turned_solid([(-0.05, 0.06), (0.04, 0.24), (0.07, 0.26)], (0, 0.14, 1.52), n=10, axis="y"), GREY)
    rod(p, METAL, (0, 0.14, 1.52), (0, 0.0, 1.62), 0.03)
    p.cyl(AMBER, (0, -0.01, 1.63), 0.04, 0.08, n=6)
    p.cyl(METAL, (0, 0.18, 1.7), 0.015, 0.07, n=5)
    return p


def crates(name="GV_ShipCrates_01"):
    """Stacked, strapped cargo crates."""
    p = made(name, (-1.15, -0.45, 0, 1.15, 0.45, 1.47))
    fit_.crate(p, (-0.62, 0.0, 0.0), (1.02, 0.88, 0.82), "wood_dark", strap=METAL)
    fit_.crate(p, (0.52, 0.0, 0.0), (1.2, 0.86, 0.66), "alien_grey", strap=METAL)
    fit_.crate(p, (0.4, 0.0, 0.68), (0.84, 0.7, 0.5), "truck_blue")
    fit_.crate(p, (-0.66, 0.02, 0.84), (0.66, 0.66, 0.62), "paint_yellow", yaw=8)
    return p


def drums(name="GV_ShipDrums_01"):
    """Drums on a pallet, strapped."""
    p = made(name, (-0.75, -0.4, 0, 0.75, 0.465, 0.94))
    for y in (-0.3, 0.3):
        p.box("wood_dark", (0, y, 0.04), (1.5, 0.14, 0.08))
    p.box("wood_dark", (0, 0.03, 0.1), (1.5, 0.84, 0.04))
    for x, y, colour in ((-0.46, -0.12, "truck_blue"), (0.04, 0.16, "paint_yellow"), (0.5, -0.1, "barn_red")):
        p.cyl(colour, (x, y, 0.5), 0.25, 0.76, n=10)
        for z in (0.3, 0.7):
            p.cyl(DARK, (x, y, z), 0.262, 0.05, n=10)
        p.cyl(METAL, (x + 0.08, y, 0.9), 0.05, 0.05, n=6)
    chain(p, "alien_grey", [(-0.72, -0.355, 0.5), (0.72, -0.355, 0.5)], 0.03)
    return p


def bunk(name="GV_ShipBunk_01"):
    """Two capsule berths with a ladder."""
    p = made(name, (-1.01, -0.475, 0, 1.0, 0.485, 1.9))
    fit_.bunk(p, (0.0, 0.0, 0.0))
    backplate(p, 2.0, 0.45, 1.9, METAL)
    p.box(METAL, (0, 0, 1.86), (2.0, 0.9, 0.08))
    for x in (-0.97, 0.97):
        p.box(METAL, (x, 0.0, 1.0), (0.06, 0.9, 1.8))
    p.box(AMBER, (-0.5, 0.397, 1.75), (0.3, 0.03, 0.05))
    return p


def mess(name="GV_ShipMess_01"):
    """A wall table with two stools and a vent over it."""
    p = made(name)
    p.box(DARK, (0, 0.14, 0.73), (1.6, 0.42, 0.06))
    for sx in (-1, 1):
        p.box(METAL, (sx * 0.74, 0.2, 0.36), (0.08, 0.28, 0.72))
        p.cyl(METAL, (sx * 0.4, -0.55, 0.22), 0.06, 0.44, n=6)
        p.cyl(METAL, (sx * 0.4, -0.55, 0.02), 0.22, 0.04, n=8)
        p.cyl(GREY, (sx * 0.4, -0.55, 0.455), 0.22, 0.05, n=8)
        fit_.seat_at(props_lib_at(p, sx * 0.4, -0.55, 0.0, 180.0))
        p.cyl("porcelain", (sx * 0.4, 0.1, 0.77), 0.11, 0.02, n=8)
        p.box("food_orange" if sx < 0 else "meat_red", (sx * 0.4, 0.1, 0.795), (0.09, 0.07, 0.03))
    p.cyl("copper", (0.0, 0.14, 0.82), 0.05, 0.12, n=6)
    p.box(METAL, (0, 0.31, 1.0), (0.1, 0.06, 0.5))
    p.box(DARK, (0, 0.29, 1.2), (0.9, 0.12, 0.3))
    ship_kit.inlay(p, DARK, AMBER, (0, 0.23, 1.2), (0.5, 0.002, 0.04))
    return fit_.done(p)


# ===== Build, layout and export ==========================================================================================================

SHIP_PROPS = {
    "lockers": lockers, "pod": pod, "jars": jars, "conduit": cable_run, "holo": holo_table, "couch": couch, "tools": tool_rack, "samples": sample_rack,
    "helm": helm, "navscreen": navscreen, "radar": radar_post, "crates": crates, "drums": drums, "bunk": bunk, "mess": mess,
}

# The interior types' plans, repeated in Assets/Editor/FarmsteadShipInterior.cs (Plans): (model key, wall panel k, offset along the panel, free-standing radius or 0).
# Panel 0 is the doorway, panel 6 the back wall with the console on it, the numbers count clockwise from above in the game and (the FBX importer mirrors a model's X,
# which makes the plan come out the same way round) clockwise here too. Offsets are along the panel towards the next number. A free-standing piece (the holo table) has
# its origin that far from the middle instead of its back on the wall. Panel 4 is in front of the power core: only shallow pieces (the conduit) go there.
LAYOUTS = {
    "lab": [
        ("pod", 1, 0.5, 0), ("jars", 2, 0.0, 0), ("couch", 3, 0.0, 0), ("conduit", 4, 0.0, 0), ("samples", 5, -0.5, 0),
        ("tools", 7, 0.5, 0), ("lockers", 8, 0.0, 0), ("holo", 9, 0.0, 3.95), ("conduit", 10, 0.0, 0), ("pod", 11, -0.5, 0),
    ],
    "bridge": [
        ("helm", 1, 0.5, 0), ("navscreen", 2, 0.0, 0), ("helm", 3, 0.0, 0), ("conduit", 4, 0.0, 0), ("radar", 5, -0.5, 0),
        ("radar", 7, 0.5, 0), ("navscreen", 8, 0.0, 0), ("holo", 9, 0.0, 3.95), ("helm", 10, 0.0, 0), ("helm", 11, -0.5, 0),
    ],
    "cargo": [
        ("drums", 1, 0.5, 0), ("crates", 2, 0.0, 0), ("crates", 3, 0.0, 0), ("conduit", 4, 0.0, 0), ("drums", 5, -0.5, 0),
        ("tools", 7, 0.5, 0), ("crates", 8, 0.0, 0), ("drums", 9, 0.0, 0), ("crates", 10, 0.0, 0), ("drums", 11, -0.5, 0),
    ],
    "quarters": [
        ("pod", 1, 0.5, 0), ("bunk", 2, 0.0, 0), ("bunk", 3, 0.0, 0), ("conduit", 4, 0.0, 0), ("samples", 5, -0.5, 0),
        ("pod", 7, 0.5, 0), ("mess", 8, 0.0, 0), ("bunk", 9, 0.0, 0), ("bunk", 10, 0.0, 0), ("pod", 11, -0.5, 0),
    ],
}
LAYOUT = LAYOUTS["lab"]


def lay_out(objs, plan="lab"):
    """Put the built props where LAYOUTS[plan] says, in the ship's plan (Blender frame: front -Y, the ring numbered clockwise), for a picture. Returns the copies."""
    out = []
    r_wall = 5.16                                                       # where the backs stand: FarmsteadShipInterior.WallFace
    for key, k, off, free in LAYOUTS[plan]:
        a = radians(-90 - 30 * k)
        o = objs[key]
        back = max(v.co.y for v in o.data.vertices)
        inst = o.copy()
        inst.data = o.data
        bpy.context.scene.collection.objects.link(inst)
        radial = Vector((cos(a), sin(a), 0.0))
        tangent = Vector((sin(a), -cos(a), 0.0))                         # towards the next panel number
        inst.rotation_euler = (0, 0, a - radians(90))                    # the prop's back (+Y) turns to the wall: its +Y points along the radial
        inst.location = radial * (free if free else r_wall - back) + tangent * off
        out.append(inst)
    return out


def run():
    names = globals().get("SHIP_PROP_LIST") or list(SHIP_PROPS)
    x = 0.0
    out = {}
    for key in names:
        prop = SHIP_PROPS[key]()
        obj, coll = prop.finish()
        print(common.stats(obj), "back %.3f m behind the origin" % max(v.co.y for v in obj.data.vertices))
        common.export_fbx(coll, f"Assets/Art/Global/Vehicles/{prop.name}.fbx")
        obj.location.x = x
        x += max(1.0, obj.dimensions.x + 0.6)
        out[key] = obj
    plan = globals().get("SHIP_PROP_LAYOUT")
    if plan and all(k in out for k in SHIP_PROPS):
        globals()["PLACED"] = lay_out(out, plan if isinstance(plan, str) else "lab")
    props_lib.write_interactions()
    print("ship props done", names)
    return out


if __name__ == "__main__":
    run()
    for _n in ("common", "props_lib", "emitters"):          # leave the next session's import to find its own copy
        sys.modules.pop(_n, None)
