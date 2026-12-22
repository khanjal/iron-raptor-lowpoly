"""The abduction UFO (issue #148): the small craft that flies in for a tagged cow. A crane-game claw of a saucer: a disc with a walk-in cabin, a clear bubble
on top, an antigravity ring and the beam emitter under its belly and three hooked talons.

Run in Blender:  import runpy; runpy.run_path(r"<repo>/art/scripts/ufo.py", run_name="__main__")
Exports Assets/Art/Global/Ships/SH_AbductionUfo_01.fbx.

A flyer: the origin is at the centre of the underside (the emitter disc the beam comes out of), facing -Y. The front hatch (part `ShipRamp`) stands shut in the
model and lets down to the ground; inside are two seats, an examination table, specimen tubes, a reactor and a specimen locker that opens.
"""

import importlib
import sys
from math import cos, radians, sin
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
for _n in ("common", "props_lib", "emitters", "ship_kit", "ship_engines", "ship_fittings"):
    _m = sys.modules.get(_n)
    if _m is not None and Path(getattr(_m, "__file__", "") or "").resolve().parent != _HERE:
        sys.modules.pop(_n, None)

from mathutils import Vector

import common
import props_lib
import ship_kit
import ship_engines as eng
import ship_fittings as fit_
for _m in (common, props_lib, ship_kit, eng, fit_):
    importlib.reload(_m)
from ship_kit import CYAN, DARK, GREY, METAL, Entry, circle, dome, ngon, polar, prism, put, round_solid, solid

Prop = props_lib.Prop
lathe = props_lib.lathe

NAME = "SH_AbductionUfo_01"
FLOOR = 0.45
ROOM = 2.25                                              # the cabin's apothem (an octagon)


def in_cabin(c):
    if not FLOOR - 0.02 <= c.z <= 2.62:
        return False
    return all(c.x * cos(radians(k * 45)) + c.y * sin(radians(k * 45)) <= ROOM + 0.02 for k in range(8))


def talon(p, deg):
    """A shoulder on the disc, an elbow out and high, a hook tapering down and back under to the ground line."""
    u = Vector((cos(radians(deg)), sin(radians(deg)), 0))
    t = Vector((-u.y, u.x, 0))
    spine = [(2.9, 1.5, 0.58, 0.38), (3.55, 1.75, 0.5, 0.42), (3.8, 1.15, 0.4, 0.4), (3.55, 0.55, 0.28, 0.28), (2.95, 0.04, 0.05, 0.06)]
    rings = []
    for i, (r, z, w, h) in enumerate(spine):
        a, b = spine[max(i - 1, 0)], spine[min(i + 1, len(spine) - 1)]
        d = Vector((b[0] - a[0], b[1] - a[1])).normalized()
        rings.append([u * (r - d.y * h / 2 * s1) + t * s2 * w / 2 + Vector((0, 0, z + d.x * h / 2 * s1)) for s1, s2 in ((1, -1), (1, 1), (-1, 1), (-1, -1))])
    for i, (a_ring, b_ring) in enumerate(zip(rings, rings[1:])):
        put(p, solid([a_ring, b_ring]), GREY if i < 2 else METAL)
    p.cyl(METAL, tuple(u * 3.55 + Vector((0, 0, 1.75))), 0.29, 0.6, n=8, axis="x", rot=(0, 0, deg + 90))


def rim(p, entry):
    """The glowing rim: the hull's own outline, running flat across the front, its two ends flush in the door housing's sides."""
    band = round_solid([(1.4, 3.45), (1.56, 3.45)], 16, 11.25, front=-3.0)
    hole = round_solid([(1.3, 3.3), (1.66, 3.3)], 16, 11.25, front=-2.87)
    put(p, band, CYAN, [hole, entry.gate(0.7, 0.15 - 0.005)])


def abduction_ufo():
    p = Prop(NAME)
    entry = Entry(-3.1, FLOOR, 1.1, 2.0)
    belly = round_solid([(0.12, 1.7), (0.3, 2.7), (1.3, 3.35)], 16, 11.25, front=-2.9)
    top = round_solid([(1.3, 3.35), (1.65, 3.35), (2.7, 2.7), (2.85, 1.6)], 16, 11.25, front=-2.9)
    room = prism(ngon(ROOM / cos(radians(22.5)), 8, 22.5), FLOOR, 2.6), in_cabin
    ship_kit.hull_with_door(p, entry, [(belly, DARK), (top, GREY)], room, (GREY, DARK, METAL, METAL), 0.7, 1.2, margin=0.15)
    eng.antigrav(p, (0, 0, 0.3), 2.0, 10, coil_size=0.24)
    lathe(p, METAL, [(0.02, 1.05), (0.13, 0.95)], n=12)      # clear of the emitter's face
    p.cyl(CYAN, (0, 0, 0.01), 0.8, 0.02, n=12)
    rim(p, entry)
    for k in range(9):
        x, y = polar(2.9, k * 40 + 10)
        p.cyl(CYAN, (x, y, 0.76), 0.17, 0.3, n=6)
    lathe(p, METAL, [(2.84, 1.55), (3.0, 1.45)], n=12)
    dome(p, [circle(r, z, 12) for z, r in ((3.0, 1.35), (3.25, 1.1), (3.45, 0.65), (3.55, 0.05))])
    p.cyl(CYAN, (0, 0, 3.18), 0.4, 0.36, n=6)
    p.cyl(CYAN, (0, 0, 3.586), 0.11, 0.08, n=6)
    for deg in (90, 210, 330):
        talon(p, deg)
    for sx in (1, -1):
        where = (sx * 1.05, -0.7, FLOOR)
        fit_.station(p, where)
        fit_.viewscreen(p, where, width=0.8)
    fit_.table(p, (0.0, 1.0, FLOOR))
    for x, y in ((-1.8, 0.15), (1.85, 0.0)):
        fit_.tube(p, (x, y, FLOOR), height=1.7, radius=0.3)
    eng.reactor(p, (1.55, 1.15, FLOOR), 2.0, radius=0.3)
    eng.rail(p, [(0.98, 1.55), (1.0, 0.65), (2.05, 0.62)], FLOOR)
    fit_.cabinet(p, (-0.8, 1.7, FLOOR), 0.8, 0.45, 1.3, METAL)
    fit_.hold(p, (0.0, -1.3, FLOOR), (1.0, 0.8, 1.9))
    entry.door(p, (METAL, GREY, CYAN, DARK), bands=((0.95, 1.1),), treads=5)
    return fit_.done(p)


def run():
    prop = abduction_ufo()
    obj, coll = prop.finish()
    print(common.stats(obj))
    common.export_fbx(coll, f"Assets/Art/Global/Ships/{prop.name}.fbx")
    props_lib.write_interactions()
    print("ufo done")


if __name__ == "__main__":
    run()
