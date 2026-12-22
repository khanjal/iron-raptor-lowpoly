"""The alien craft that are not one of the crew's three walk-in hulls or the abduction UFO: flat faceted models, each with room for whoever flies it.

Run in Blender:  import runpy; runpy.run_path(r"<repo>/art/scripts/ships.py", run_name="__main__")
Optional global SHIP_LIST (names or group names: "parts", "ships", "debris", "tools"). Exports Assets/Art/Global/Ships/<name>.fbx. The parts, tools and debris
are drawn in ship_parts.py.

Faces -Y, origin on the ground at the centre (flyers hover above it), 1 unit = 1 m. Craft big enough have a walk-in room behind a door that stands shut in the
model (part `ShipRamp`); the small ones have a cockpit tub with a lifting canopy (part `Canopy`). Sitting spots are slots Seat_1 (pilot), Seat_2 ... at the hip
point on the cushion (ship_fittings.py). Glass with something behind it is see-through (clear_glass). Engines are in ship_engines.py. The probe drone is
uncrewed and has no seat.
"""

import importlib
import math
import sys
from math import cos, sin
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
# Blender is shared by several sessions, each running scripts from its own checkout: drop modules that came from somewhere else.
for _n in ("common", "props_lib", "emitters", "ship_kit", "ship_engines", "ship_fittings", "ship_parts"):
    _m = sys.modules.get(_n)
    if _m is not None and Path(getattr(_m, "__file__", "") or "").resolve().parent != _HERE:
        sys.modules.pop(_n, None)

import common
import props_lib
import ship_kit
import ship_engines as eng
import ship_fittings as fit_
for _m in (common, props_lib, ship_kit, eng, fit_):
    importlib.reload(_m)
import ship_parts
importlib.reload(ship_parts)
from ship_kit import (AMBER, CYAN, DARK, GREY, METAL, PIECES, SHADOW, YELLOW, Entry, box_bm, box_room, chain, circle, cockpit_hull, dome, fit, piece, polar, put,
                      ring_solid, round_solid, solid, turned_solid, yz_prism)

Prop = props_lib.Prop
rod = props_lib.rod


def mirrored(points):
    """A plan outline given as its right half from nose to tail."""
    return points + [(-x, y) for x, y in reversed(points) if x > 0]


def plate(points, z0, z1):
    return solid([[(x, y, z0) for x, y in points], [(x, y, z1) for x, y in points]])


def lid(p, role, hinge, size, colour):
    """A hatch over a bay, hinged at its back edge, shut in the model (it lifts). hinge is on the barrel's axis."""
    x, y, z = hinge
    w, d = size
    ship_kit.hinge_lugs(p, METAL, w / 2, y, z, ship_kit.LID_PIN, leaf=0.05)
    with p.part(role, pivot=hinge, kind="hinge", axis="x", limit=-80.0, rest=0.0):
        p.box(colour, (x, y - d / 2, z), (w, d, 0.05))
        p.box(METAL, (x, y - d + 0.06, z + 0.04), (0.3, 0.05, 0.03))
        ship_kit.put(p, ship_kit.barrel_x(x - w / 2, x + w / 2, y, z, ship_kit.LID_PIN), METAL)


# ===== small craft: a cockpit ======================================================================================================

@piece("ships", "Dart")
def dart():
    """A needle with forward-swept wings and two afterburning nozzles."""
    p = Prop("SH_Dart_01")
    sections = ((-3.96, 0.06, 0.88, 1.0), (-2.4, 0.45, 0.68, 1.2), (-0.7, 0.82, 0.57, 1.47), (1.1, 0.85, 0.57, 1.47), (2.6, 0.6, 0.7, 1.4))
    hull = solid([[(-w * 0.6, y, z0), (w * 0.6, y, z0), (w, y, (z0 + z1) / 2), (w, y, z1), (-w, y, z1), (-w, y, (z0 + z1) / 2)] for y, w, z0, z1 in sections])
    cockpit_hull(p, hull, 0.0, 0.3, 0.62, GREY)
    fit_.station(p, (0.0, 0.3, 0.62), DARK, yaw=0.0)
    for sx in (-1, 1):
        put(p, plate([(sx * 0.78, 0.9), (sx * 2.9, -0.9), (sx * 2.9, -0.35), (sx * 0.78, 2.3)], 0.86, 0.98), GREY)
        rod(p, METAL, (sx * 2.86, -1.5, 0.92), (sx * 2.86, -0.3, 0.92), 0.1)
        put(p, yz_prism([(1.6, 1.38), (2.7, 1.38), (3.25, 1.92), (2.8, 1.92)], sx * 0.45 - 0.05, sx * 0.45 + 0.05), METAL)
        eng.bell(p, (sx * 0.3, 2.6, 1.05), 0.3, 0.6, glow=CYAN)
    return fit_.done(p)


@piece("ships", "Triangle")
def triangle():
    """A flat black wedge with a notched tail and an antigravity emitter under each corner."""
    p = Prop("SH_Triangle_01")
    outline = mirrored([(0.3, -5.5), (5.22, 3.6), (4.3, 4.61), (1.6, 3.0)])
    hull = solid([[(x * 0.8, y * 0.8, 0.9) for x, y in outline], [(x, y, 1.3) for x, y in outline], [(x * 0.45, y * 0.45, 1.75) for x, y in outline]])
    boot = box_bm(-0.45, 0.45, 0.9, 1.6, 1.0, 3.0)
    cockpit_hull(p, hull, 0.0, 0.3, 0.9, SHADOW, extra=(boot,), open_degrees=48.0)
    fit_.station(p, (0.0, 0.3, 0.9), DARK, yaw=0.0)
    lid(p, "CargoLid", (0.0, 1.6, 1.781), (0.98, 0.68), SHADOW)
    fit_.hold(p, (0.0, 1.25, 1.0), (0.9, 0.7, 0.7))
    for x, y in ((0.0, -3.9), (-3.5, 2.95), (3.5, 2.95)):
        eng.antigrav(p, (x, y, 0.82), 0.5, 6, coil_size=0.16, emitters=False)
        p.cyl(CYAN, (x, y, 0.83), 0.3, 0.14, n=10)
    for sx in (-1, 1):
        rod(p, METAL, (sx * 0.95, -1.6, 1.6), (sx * 2.1, 1.7, 1.55), 0.12)
    p.box(METAL, (0, 2.0, 1.66), (1.4, 0.7, 0.16))
    eng.reactor(p, (0.0, 2.95, 1.3), 0.8, radius=0.34, pipes=False)
    return fit_.done(p)


@piece("ships", "MIBCraft")
def mib_craft():
    """A black stingray: broad swept wings, a long sting of a tail, two tall fins, two nozzles."""
    p = Prop("SH_MIBCraft_01")
    outline = mirrored([(0.35, -4.0), (1.2, -2.2), (3.38, 1.3), (2.9, 2.0), (1.1, 1.6), (0.3, 4.35)])
    hull = solid([[(x * 0.75, y * 0.85, 1.85) for x, y in outline], [(x, y, 2.3) for x, y in outline], [(x * 0.5, y * 0.55, 2.77) for x, y in outline]])
    cockpit_hull(p, hull, 0.0, -0.1, 1.92, SHADOW)
    fit_.station(p, (0.0, -0.1, 1.92), DARK, yaw=0.0)
    for sx in (-1, 1):
        put(p, yz_prism([(0.5, 2.55), (1.7, 2.45), (2.5, 3.9), (2.05, 3.9)], sx * 1.1 - 0.06, sx * 1.1 + 0.06), SHADOW)
        eng.thruster(p, (sx * 0.78, 1.55, 2.32), 0.34, glow=AMBER)
        p.box(CYAN, (sx * 1.9, 0.6, 2.55), (0.5, 0.12, 0.08))
    p.box(METAL, (0, 3.4, 2.3), (0.16, 1.8, 0.2))
    return fit_.done(p)


@piece("ships", "ProbeDrone")
def probe_drone():
    """An uncrewed eye: a ball with one great lens, two sensor paddles, a small thruster and three trailing antennae."""
    p = Prop("SH_ProbeDrone_01")
    put(p, turned_solid([(-0.62, 0.15), (-0.45, 0.48), (0.0, 0.66), (0.45, 0.48), (0.62, 0.15)], (0, 0, 1.7), n=12), METAL)
    put(p, turned_solid([(-0.8, 0.34), (-0.72, 0.34), (-0.55, 0.42)], (0, 0, 1.7), n=12, axis="y"), GREY)
    p.cyl(CYAN, (0, -0.8, 1.7), 0.2, 0.05, n=10, axis="y")
    for sx in (-1, 1):
        rod(p, GREY, (sx * 0.55, 0, 1.75), (sx * 0.85, 0, 1.75), 0.1)
        p.box(GREY, (sx * 0.96, 0, 1.75), (0.22, 0.5, 0.75), rot=(0, sx * 12, 0))
    eng.bell(p, (0, 0.6, 1.7), 0.24, 0.3, glow=CYAN)
    for deg in (90, 210, 330):
        x, y = polar(0.3, deg)
        chain(p, GREY, [(x, y, 1.25), (x * 2.0, y * 2.0, 0.98), (x * 2.6, y * 2.6, 0.76)], 0.06)
    chain(p, METAL, [(0, 0.1, 2.25), (0, 0.25, 2.36)], 0.05)
    fit(p, (-1.07, -0.927, 0.76, 1.07, 0.927, 2.36))
    return p


# ===== craft with a walk-in room =================================================================================================

@piece("ships", "DropShip")
def drop_ship():
    """A squat troop hopper: a clear bubble cab for two, a long hold with a tail door, four ducted fans on stubby shoulders, two skids."""
    p = Prop("SH_DropShip_01")
    entry = Entry(3.55, 0.6, 1.5, 1.95, front=1)

    def section(y):
        return [(x, y, z) for x, z in ((-1.0, 0.3), (1.0, 0.3), (1.45, 0.75), (1.45, 2.3), (1.1, 2.75), (-1.1, 2.75), (-1.45, 2.3), (-1.45, 0.75))]
    hold = solid([section(-1.45), section(3.45)])
    nose = [[(x, y, z) for x, z in ring_] for y, ring_ in (
        (-1.45, ((-1.0, 0.35), (1.0, 0.35), (1.4, 0.8), (1.4, 2.0), (0.85, 2.6), (-0.85, 2.6), (-1.4, 2.0), (-1.4, 0.8))),
        (-3.1, ((-0.8, 0.35), (0.8, 0.35), (1.15, 0.7), (1.15, 1.2), (0.6, 1.5), (-0.6, 1.5), (-1.15, 1.2), (-1.15, 0.7))),
        (-4.4, ((-0.3, 0.6), (0.3, 0.6), (0.45, 0.7), (0.45, 0.95), (0.25, 1.05), (-0.25, 1.05), (-0.45, 0.95), (-0.45, 0.7))))]

    def skin(c, n):
        return DARK if c.z < 0.75 else GREY
    cab = ((box_bm(-0.95, 0.95, -3.2, -1.44, 0.6, 3.0), lambda c: abs(c.x) <= 0.97 and -3.22 <= c.y <= -1.2 and c.z >= 0.58),
           (box_bm(-0.95, 0.95, -1.5, -1.2, 0.6, 2.5), lambda c: False))
    ship_kit.hull_with_door(p, entry, [(hold, skin), (solid(nose), skin)], box_room(1.1, -1.3, 3.36, 0.6, 2.6), (GREY, DARK, GREY, GREY), 0.3, 0.3,
                            margin=0.12, extra=cab)
    drop_bubble(p)
    for sx in (-1, 1):
        drop_side(p, sx)
    drop_cabin(p)
    entry.door(p, (METAL, GREY, CYAN, DARK), bands=((1.25, 1.4),), treads=4)
    return fit_.done(p)


def drop_bubble(p):
    """The cab's glass: one layer of clear panes in a metal frame."""
    rings = [[(x * w, y, base + z * h) for x, z in ((-1, 0), (-0.85, 0.65), (-0.45, 1), (0.45, 1), (0.85, 0.65), (1, 0))]
             for y, w, h, base in ((-3.95, 0.4, 0.18, 1.08), (-3.0, 1.0, 0.85, 1.42), (-2.1, 1.1, 0.95, 1.75), (-1.45, 0.9, 0.4, 2.3))]
    for a, b in zip(rings, rings[1:]):
        for i in range(5):
            p.poly("clear_glass", [a[i], a[i + 1], b[i + 1], b[i]], away_from=(0.0, (a[0][1] + b[0][1]) / 2, a[0][2] - 0.3))
    p.poly("clear_glass", rings[0], facing=(0, -1, 0))
    for i in (0, 2, 3, 5):
        chain(p, METAL, [r[i] for r in rings], 0.07)
    chain(p, METAL, rings[2], 0.08)


def drop_side(p, sx):
    """One side of the drop ship: two ducted fans, a skid and a tail fin."""
    for y in (-1.15, 2.35):
        cx = sx * 3.15
        put(p, ring_solid([(0.82, -0.3), (1.08, -0.2), (1.08, 0.2), (0.92, 0.36), (0.78, 0.25)], 14, cx=cx, cy=y, cz=1.8), lambda c, n: METAL if n.z < 0.3 else GREY)
        eng.ducted_fan(p, (cx, y, 1.82), 0.82)
        p.box(GREY, (sx * 1.75, y, 1.82), (0.9, 0.55, 0.22))
    rod(p, METAL, (sx * 1.35, -2.4, 0.07), (sx * 1.35, 2.5, 0.07), 0.2, 0.14)
    rod(p, METAL, (sx * 1.35, -2.4, 0.07), (sx * 1.35, -2.9, 0.34), 0.2, 0.14)
    for y in (-1.3, 1.8):
        rod(p, METAL, (sx * 1.35, y, 0.1), (sx * 0.95, y, 0.45), 0.18)
    put(p, yz_prism([(1.9, 2.7), (3.0, 2.7), (3.45, 2.95), (2.9, 2.95)], sx * 0.75 - 0.07, sx * 0.75 + 0.07), DARK)
    p.box(CYAN, (sx * 1.47, 0.6, 1.62), (0.04, 0.9, 0.08))


def drop_cabin(p):
    """Two pilots under the bubble, two facing rows of fold-down seats and two gear racks."""
    for sx in (1, -1):
        fit_.station(p, (sx * 0.46, -2.3, 0.6), DARK, yaw=0.0)
        for y in (0.75, 1.65, 2.55):
            fit_.fold_seat(p, (sx * 0.86, y, 0.6), DARK, yaw=sx * -90.0)
    fit_.rack(p, (-0.9, -0.1, 0.6), width=0.5, height=1.5, yaw=90.0)
    fit_.cabinet(p, (0.86, -0.1, 0.6), 0.6, 0.45, 1.5, DARK, yaw=-90.0)
    p.box(CYAN, (0, 1.6, 2.59), (0.3, 2.6, 0.03))
    fit_.hold(p, (0.0, 1.0, 0.6), (0.36, 1.2, 1.9))
    fit_.hold(p, (0.0, 3.16, 0.6), (1.4, 0.34, 1.9))


@piece("ships", "Scout")
def scout():
    """A four-legged lander: a faceted pod held high on long splayed legs, an antigravity ring under it, a clear crown over its beacon."""
    p = Prop("SH_Scout_01")
    entry = Entry(-2.9, 1.2, 1.2, 2.6)
    body = round_solid([(0.9, 1.0), (1.05, 2.5), (1.9, 3.0), (3.45, 2.75), (4.0, 1.7), (4.2, 0.6)], 12, 15.0, front=-2.6)
    ship_kit.hull_with_door(p, entry, [(body, lambda c, n: DARK if c.z < 1.7 else METAL)], box_room(1.6, -1.75, 1.8, 1.2, 3.35), (METAL, DARK, METAL, METAL), 1.2, 1.4,
                            margin=0.15)
    eng.antigrav(p, (0, 0.45, 0.72), 1.15, 8, coil_size=0.24)
    p.cyl(METAL, (0, 0.45, 0.82), 0.5, 0.2, n=8)
    for x, y in ((1.15, 0.45), (-1.15, 0.45), (0, 1.6)):
        rod(p, METAL, (0, 0.45, 0.8), (x, y, 0.72), 0.08)
    dome(p, [circle(r, z, 10) for z, r in ((4.15, 1.2), (4.55, 0.85), (4.82, 0.1))])
    p.cyl(AMBER, (0, 0, 4.42), 0.35, 0.5, n=6)
    for sx in (-1, 1):
        for sy in (-1, 1):
            chain(p, GREY, [(sx * 1.7, sy * 1.7, 2.3), (sx * 3.7, sy * 3.7, 2.9), (sx * 4.3, sy * 4.3, 0.18)], 0.34)
            p.cyl(GREY, (sx * 4.3, sy * 4.3, 0.09), 0.55, 0.18, n=8)
        p.cyl(AMBER, (sx * 1.0, -2.55, 3.95), 0.18, 0.2, n=6, axis="y")
    chain(p, GREY, [(0.5, 0.6, 4.1), (0.7, 0.9, 5.0)], 0.1)
    for sx in (1, -1):
        fit_.station(p, (sx * 0.56, 0.5, 1.2), DARK, yaw=180.0)
    eng.reactor(p, (-1.15, -1.2, 1.2), 1.6, radius=0.3)
    eng.rail(p, [(-1.55, -0.7), (-0.68, -0.7), (-0.68, -1.65)], 1.2)
    fit_.cabinet(p, (1.2, -1.3, 1.2), 0.7, 0.5, 1.6, GREY, yaw=180)
    fit_.hold(p, (0.0, -0.9, 1.2), (1.0, 0.9, 1.9))
    entry.door(p, (GREY, METAL, AMBER, DARK), bands=((1.3, 1.5),), treads=7)
    return fit_.done(p)


def oval(y, w, z=3.31, squash=0.815, n=14):
    return [(w * cos(math.tau * k / n), y, z + w * squash * sin(math.tau * k / n)) for k in range(n)]


@piece("ships", "Cigar")
def cigar():
    """A long smooth spindle with three thick drive collars and a reactor in the aft room."""
    p = Prop("SH_Cigar_01")
    entry = Entry(6.9, 2.1, 1.2, 3.2, front=1)
    spindle = solid([oval(y, w) for y, w in ((-9.15, 0.12), (-8.3, 0.85), (-6.5, 1.75), (-4.0, 2.35), (0.0, 2.5), (4.0, 2.35), (6.0, 1.9), (7.8, 1.0),
                                             (9.05, 0.15))])
    hulls = [(spindle, GREY)]
    collars = ((-4.2, 2.6), (0.0, 2.75), (4.2, 2.6))
    for y, w in collars:
        hulls.append((solid([oval(y - 0.4, w - 0.15), oval(y - 0.2, w), oval(y + 0.2, w), oval(y + 0.4, w - 0.15)]), METAL))
    ship_kit.hull_with_door(p, entry, hulls, box_room(1.7, -4.3, 4.5, 2.1, 4.3), (GREY, METAL, GREY, METAL), 2.6, 2.6)
    for y, w in collars:
        for x, _, z in oval(y, w)[::2]:
            p.box(CYAN, (x, y, z), (0.2, 0.3, 0.2))
    for sx in (1, -1):
        p.box(AMBER, (sx * 0.55, -7.9, 3.9), (0.3, 0.5, 0.14))
        fit_.station(p, (sx * 0.85, -3.1, 2.1), DARK, yaw=0.0)
        for y in (-0.8, 0.3):
            fit_.fold_seat(p, (sx * 1.48, y, 2.1), DARK, yaw=sx * -90.0)
    fit_.tube(p, (1.25, 1.8, 2.1), height=1.9)
    eng.reactor(p, (-1.15, 2.6, 2.1), 2.0, radius=0.42)
    eng.rail(p, [(-1.65, 1.75), (-0.55, 1.75), (-0.55, 3.45), (-1.65, 3.45)], 2.1)
    fit_.cabinet(p, (1.35, 3.3, 2.1), 1.0, 0.5, 1.6, METAL, yaw=-90)
    fit_.hold(p, (0.0, -1.9, 2.1), (1.4, 1.2, 2.0))
    entry.door(p, (METAL, GREY, CYAN, DARK), bands=((1.4, 1.6),), treads=8)
    return fit_.done(p)


@piece("ships", "EscapePod")
def escape_pod():
    """A squat capsule on a dark heat shield, one seat behind its hatch, a rocket motor on its back."""
    p = Prop("SH_EscapePod_01")
    entry = Entry(-1.22, 0.55, 0.9, 1.9)
    shield = round_solid([(0.0, 0.8), (0.22, 1.2), (0.45, 1.2)], 12, 15.0, front=-1.14)
    body = round_solid([(0.45, 1.18), (1.0, 1.22), (2.0, 1.1), (2.5, 0.78), (2.6, 0.5)], 12, 15.0, front=-1.14)

    def striped(c, n):
        return YELLOW if 1.25 < c.z < 1.75 else GREY
    ship_kit.hull_with_door(p, entry, [(shield, DARK), (body, striped)], box_room(0.74, -0.78, 0.78, 0.55, 2.42), (GREY, METAL, GREY, METAL), 0.5, 0.55, margin=0.12)
    p.cyl(METAL, (0, 0, 2.66), 0.36, 0.14, n=10)
    p.cyl(CYAN, (0, 0, 2.75), 0.12, 0.05, n=8)
    for deg in (20, 160):
        x, y = polar(1.0, deg)
        p.box(METAL, (x * 1.12, y * 1.12, 0.75), (0.14, 0.5, 0.9), rot=(0, 0, deg))
    eng.rocket(p, (0.0, 1.17, 0.6), 0.22, axis="-z")
    p.box(METAL, (0.0, 1.12, 1.1), (0.4, 0.16, 0.1))
    fit_.station(p, (-0.12, 0.1, 0.55), DARK, yaw=90.0)
    entry.door(p, (METAL, GREY, YELLOW, DARK), bands=((1.2, 1.35),), treads=4)
    return fit_.done(p)


@piece("ships", "Mothership")
def mothership():
    """A vast crown: a broad disc with six pods on its rim, an antigravity ring under its stepped tower, a hangar inside."""
    p = Prop("SH_Mothership_01")
    entry = Entry(-37.0, 2.0, 8.0, 8.0)
    disc = round_solid([(0.0, 8.0), (0.7, 22.0), (3.0, 34.0), (6.0, 36.5), (9.0, 33.0), (11.5, 24.0), (13.0, 15.0)], 24, 7.5, front=-36.5)
    ship_kit.hull_with_door(p, entry, [(disc, lambda c, n: GREY if c.z < 3.0 else METAL)], box_room(13.0, -13.0, 13.0, 2.0, 9.2), (METAL, METAL, METAL, METAL),
                            9.0, 25.0, margin=0.6)
    for z0, z1, r0, r1, colour in ((12.6, 17.0, 12.0, 10.0, METAL), (17.0, 22.0, 8.0, 7.0, GREY), (22.0, 27.0, 5.0, 4.0, METAL), (27.0, 29.0, 6.5, 6.5, GREY)):
        put(p, round_solid([(z0, r0), (z1, r1)], 12), colour)
    p.cyl(GREY, (0, 0, 31.0), 1.2, 4.0, n=8, top_radius=0.5)
    p.cyl(CYAN, (0, 0, 33.5), 0.9, 1.0, n=8)
    eng.antigrav(p, (0, 0, 14.2), 14.0, 16, coil_size=1.3)
    for x, y in (polar(35.5, d) for d in (0, 60, 120, 180, 240, 300)):
        put(p, turned_solid([(1.5, 1.5), (3.5, 4.6), (7.5, 5.0), (10.0, 2.5)], (x, y, 0.0), n=10), GREY)
        p.cyl(CYAN, (x, y, 10.2), 1.2, 0.5, n=8)
        rod(p, METAL, (x * 0.93, y * 0.93, 9.0), (x * 0.3, y * 0.3, 15.0), 1.4, 1.0)
    for k in range(24):
        x, y = polar(35.9, k * 15 + 7.5)
        if y > -30:
            p.box(AMBER, (x * 0.995, y * 0.995, 6.2), (1.2, 1.2, 0.5), rot=(0, 0, k * 15 + 7.5))
    hangar(p)
    entry.door(p, (METAL, GREY, CYAN, DARK), bands=((3.5, 4.0), (5.5, 6.0)), treads=10)
    return fit_.done(p)


def hangar(p):
    """What stands on the mothership's hangar deck, at a person's size."""
    for sx in (1, -1):
        fit_.station(p, (sx * 2.0, 9.5, 2.0), DARK, yaw=180.0)
        for y in (-7.0, -2.0, 3.0):
            fit_.tube(p, (sx * 11.5, y, 2.0), height=3.2, radius=0.9)
        fit_.crate(p, (sx * 7.0, -8.0, 2.0), (3.0, 3.0, 2.2), METAL)
        fit_.crate(p, (sx * 7.0, -4.2, 2.0), (2.2, 2.2, 1.5), DARK)
        fit_.rack(p, (sx * 10.0, 9.0, 2.0), width=2.4, height=2.4)
    for sx in (1, -1):
        fit_.cabinet(p, (sx * 12.4, 7.0, 2.0), 2.0, 0.9, 2.4, METAL, yaw=sx * -90, door_role='LockerDoor' if sx > 0 else 'LockerDoor_2')
        fit_.hold(p, (sx * 5.0, 6.0, 2.0), (3.0, 3.0, 5.0))
    for start in (150, -30):
        fit_.arc_bench(p, (0.0, 0.0, 2.0), 6.0, start, start + 60, DARK, base=METAL, seats=4)
    eng.reactor(p, (0.0, 0.0, 2.0), 7.0, radius=2.0)
    eng.rail(p, [polar(3.8, k * 45) for k in (1, 2, 3, 4, 5, 6, 7, 8, 1)], 2.0)


def run():
    names = globals().get("SHIP_LIST")
    chosen = [k for k, (fn, g) in PIECES.items() if not names or k in names or g in names]
    y, row, x = 0.0, None, 0.0
    for key in chosen:
        fn, group = PIECES[key]
        if group != row:
            if row is not None:
                y += 90.0 if group == "ships" else 3.0
            row, x = group, 0.0
        prop = fn()
        obj, coll = prop.finish()
        print(common.stats(obj))
        common.export_fbx(coll, f"Assets/Art/Global/Ships/{prop.name}.fbx")
        obj.location = (x, y, 0)
        x += max(0.8, obj.dimensions.x + (3.0 if group == "ships" else 0.4))
    props_lib.write_interactions()
    print("ships done", len(chosen))


if __name__ == "__main__":
    run()
