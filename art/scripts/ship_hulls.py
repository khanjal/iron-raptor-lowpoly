"""The crew's ship in three varieties (issue #212): one walk-in interior, three outsides, each with a ramp and (two of them) landing legs as named parts.

Run in Blender:  import runpy; runpy.run_path(r"<repo>/art/scripts/ship_hulls.py", run_name="__main__")
Optional global HULL_LIST, e.g. ["egg"] (keys of HULLS). The saucer (GV_CrashedShip_01) is built here too and exported by vehicles.py.

Shared by all three (the game's colliders are built for it): deck top 0.5 m, a ring of 12 wall panels at r 5.2 with the doorway in front (-Y), ceiling at 3.4, two
seats and a power core. The ramp is a door 2.4 x 3.6 m hinged at (0, -5.95, 0.44): shut it stands upright, filling its frame and flush with it; open its tip rests
on the ground. A leg slides up into a well in the hull, where its foot is the lid. Models are exported open, legs down. What the game places in the room
(terminals.py, ship_props.py) stands against the walls: the fixed fittings here keep inside r 3.8 and leave the walkway from the door clear.
"""

import importlib
import math
import sys
from math import cos, radians, sin
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
# Blender is shared by several sessions, each running scripts from its own checkout: drop modules that came from somewhere else.
for _n in ("common", "props_lib", "emitters", "ship_kit", "ship_engines", "ship_fittings"):
    _m = sys.modules.get(_n)
    if _m is not None and Path(getattr(_m, "__file__", "") or "").resolve().parent != _HERE:
        sys.modules.pop(_n, None)

import bmesh
from mathutils import Matrix, Vector

import common
import props_lib
import ship_kit
import ship_engines as eng
import ship_fittings as fit_
for _m in (common, props_lib, ship_kit, eng, fit_):
    importlib.reload(_m)
from ship_kit import (SILL, hinge_sockets, CLEAR, circle, dome, AMBER, BLACK, BLUE, CONCRETE, CYAN, DARK, DIRT, GALV, GAP, GREEN, GREY, METAL, RED, RUST, VIOLET, YELLOW, At, box_bm, door, leg,
                      ngon, prism, put, ring_solid, round_solid, solid, well, yz_prism)

Prop = props_lib.Prop
rod = props_lib.rod
lathe = props_lib.lathe

R_IN, DECK, CEIL = 5.2, 0.5, 3.4
DOOR_Y, DOOR_Z, DOOR_W, DOOR_L, DOOR_T = -5.95, 0.44, 2.4, 3.6, 0.12
PANEL_W = 2 * R_IN * math.tan(radians(15)) + 0.06


def walk_cutters():
    """The room, the doorway (door-sized, as deep as the door) and the passage behind it."""
    room = prism(ngon(R_IN / cos(radians(15)), 12, 15), DECK - 0.05, CEIL + 0.05)
    frame = box_bm(-DOOR_W / 2 - GAP, DOOR_W / 2 + GAP, -9.0, DOOR_Y + DOOR_T + 0.02, DOOR_Z - SILL, DOOR_Z + DOOR_L + GAP)
    passage = box_bm(-1.425, 1.425, DOOR_Y + DOOR_T, -4.9, DECK - 0.004, 2.9)
    return [room, frame, passage, *hinge_sockets(DOOR_Y, DOOR_Z, DOOR_W)]


def is_inside(c):
    """A face of the hull that looks into the room or the passage."""
    if not DECK - 0.06 <= c.z <= CEIL + 0.06:
        return False
    if abs(c.x) <= 1.43 and -5.84 <= c.y <= -4.9:
        return True
    return all(c.x * cos(radians(k * 30)) + c.y * sin(radians(k * 30)) <= R_IN + 0.02 for k in range(12))


def shell(p, wall, band, glow, seat, cap, floor):
    """Deck, wall ring, ceiling, seats, power core: the same places and sizes as the shell the game's colliders are built for."""
    lathe(p, floor, [(0.18, 3.3), (DECK, 5.9)], n=12, phase=15)
    for k in range(12):
        a = radians(-90 + k * 30)
        rot = (0, 0, math.degrees(a) + 90)
        if k == 0:
            p.box(wall, (0, -R_IN, (DECK + 2.4 + CEIL) / 2), (PANEL_W, 0.06, CEIL - DECK - 2.4), rot=rot)
            continue
        p.box(wall, (R_IN * cos(a), R_IN * sin(a), (DECK + CEIL) / 2), (PANEL_W, 0.06, CEIL - DECK), rot=rot)
        p.box(band, ((R_IN - 0.05) * cos(a), (R_IN - 0.05) * sin(a), DECK + 1.1), (PANEL_W - 0.4, 0.04, 0.5), rot=rot)
    lathe(p, wall, [(CEIL, R_IN + 0.05), (CEIL + 0.15, R_IN + 0.05)], n=12, phase=15)
    put(p, ring_solid([(R_IN - 0.03, CEIL - 0.15), (R_IN, CEIL - 0.15), (R_IN, CEIL), (R_IN - 0.03, CEIL)], 12, phase=15), glow)
    p.cyl(glow, (0, 0, CEIL - 0.02), 0.5, 0.04, n=6)
    for sx in (1, -1):
        fit_.station(p, (sx * 1.0, 2.6, DECK), seat, glow=glow)
    p.box(glow, (0, 0, DECK), (0.05, 6.0, 0.02))


def gate_solid(top=4.4, half=1.65, shoulder=0.45, back=-4.6, low=0.08):
    """The gate block, uncut: the hull is cut by it too, so the two never leave the same face twice in the passage."""
    pts = [(-half, low), (half, low), (half, top - shoulder), (half - shoulder, top), (-half + shoulder, top), (-half, top - shoulder)]
    return solid([[(x, DOOR_Y, z) for x, z in pts], [(x, back, z) for x, z in pts]])


def gatehouse(p, colour, inner, floor, cutters):
    """The framed opening: a gate block whose front face is the door's plane."""
    def col(c, n):
        if abs(c.z - DECK) < 0.02 and n.z > 0.9:
            return floor
        return inner if is_inside(c) else colour
    put(p, gate_solid(), col, cutters)


def walk_door(p, edge, panel, stripe, tread, bands):
    return door(p, DOOR_Y, DOOR_Z, DOOR_W, DOOR_L, DOOR_T, -1, (edge, panel, stripe, tread), True, bands=bands)


# ===== 2. egg ship ===============================================================================================================

SHELL, TRIM, KEEL, LIT = "alien_gold", "alien_violet", "alien_dark", "glow_green"
EGG = [(0.16, 5.0), (0.45, 6.05), (1.5, 6.35), (3.0, 6.45), (4.4, 6.2), (5.9, 5.55), (7.4, 4.65), (8.9, 3.5), (9.9, 2.4), (10.8, 1.3), (11.4, 0.35)]


def egg_r(z):
    for (z0, r0), (z1, r1) in zip(EGG, EGG[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return EGG[-1][1]


def egg_halo(p):
    # the halo: a diamond-section ring on three blades
    put(p, ring_solid([(7.0, 0.0), (7.45, 0.42), (7.95, 0.0), (7.45, -0.42)], 28, cz=6.5),
        lambda c, n: TRIM if n.z > 0 else KEEL)
    put(p, ring_solid([(7.9, -0.07), (8.0, -0.07), (8.0, 0.07), (7.9, 0.07)], 28, cz=6.5), LIT)
    for deg in (90, 210, 330):
        a = radians(deg)
        u, t = Vector((cos(a), sin(a), 0)), Vector((-sin(a), cos(a), 0)) * 0.12
        pts = [u * 4.7 + Vector((0, 0, 5.6)), u * 7.3 + Vector((0, 0, 6.35)), u * 7.3 + Vector((0, 0, 6.65)), u * 4.2 + Vector((0, 0, 7.6))]
        put(p, solid([[q - t for q in pts], [q + t for q in pts]]), TRIM)


def egg_claws(p, legs, travel, half, wells, cutters):
    # four claws: each leg's well is in the flat underside of one
    for i, (x, y) in enumerate(legs):
        a = math.atan2(y, x)
        u, t = Vector((cos(a), sin(a), 0)), Vector((-sin(a), cos(a), 0))
        section = [(5.7, travel), (8.2, travel), (8.3, 2.0), (7.9, 2.95), (6.6, 4.0), (5.4, 4.5)]
        widths = [0.85, 0.8, 0.8, 0.75, 0.5, 0.4]
        rings = [[u * r + t * s * w + Vector((0, 0, z)) for (r, z), w in zip(section, widths)] for s in (-1, 1)]
        put(p, solid(rings), lambda c, n: KEEL if c.z < 2.0 else TRIM, cutters + [wells[i]])
        leg(p, i + 1, x, y, half, travel, KEEL, TRIM, angle=a)

    fit_.cabinet(p, (3.6, 1.6, DECK), 1.0, 0.55, 1.7, TRIM, yaw=-90)


def egg():
    """An egg wearing a wide halo ring, standing on four claws."""
    p = Prop("GV_ShipEgg_01")
    front = -5.85
    travel, half = 1.2, 0.5
    legs = [(5.2, 5.2), (-5.2, 5.2), (-5.2, -5.2), (5.2, -5.2)]
    wells = [well(x, y, half + 0.01, travel, math.atan2(y, x)) for x, y in legs]
    cutters = walk_cutters()

    def hull_colour(c, n):
        if is_inside(c):
            return SHELL
        if abs(c.z - DECK) < 0.02 and n.z > 0.9:
            return KEEL
        if c.z < 1.5:
            return KEEL
        if 4.4 < c.z < 5.9 and int((math.degrees(math.atan2(c.y, c.x)) + 369) // 18) % 2:
            return "glow_amber"                          # a band of lamps: it lies above the ceiling, so there is nothing to see into
        if c.z > 9.8:
            return TRIM
        return SHELL
    put(p, round_solid(EGG, 20, 9.0, front), hull_colour, cutters + [gate_solid()])
    gatehouse(p, TRIM, SHELL, KEEL, cutters)
    lathe(p, TRIM, [(0.09, 3.6), (0.19, 4.3)], n=20, cap=False, phase=9)
    lathe(p, LIT, [(0.08, 2.6), (0.18, 2.9)], n=20, phase=9)
    lathe(p, TRIM, [(9.7, egg_r(9.7) + 0.14), (10.05, egg_r(10.05) + 0.1)], n=20, phase=9)
    rod(p, KEEL, (0, 0, 11.3), (0, 0, 13.2), 0.16)
    p.cyl(LIT, (0, 0, 13.25), 0.2, 0.26, n=6)

    egg_halo(p)
    egg_claws(p, legs, travel, half, wells, cutters)

    for start, stop in ((165, 222), (-42, 15)):
        fit_.arc_bench(p, (0.0, 0.0, DECK), 3.2, start, stop, VIOLET, seats=3)
    for sx in (-1, 1):
        fit_.tube(p, (sx * 2.2, -2.8, DECK), specimen=GREEN, base=VIOLET)
    eng.reactor(p, (-3.6, 1.8, DECK), 2.9, radius=0.5, glow=LIT)
    eng.rail(p, [(-3.95, 0.85), (-2.75, 1.25), (-2.75, 2.45), (-3.5, 2.95)], DECK)
    shell(p, SHELL, TRIM, LIT, TRIM, KEEL, KEEL)
    walk_door(p, TRIM, SHELL, LIT, KEEL, bands=((1.3, 1.45), (2.7, 2.85)))
    return fit_.done(p)


# ===== Freighter =================================================================================================================

def freighter_hull(p, cutters):
    """The crew block with a low flat cargo deck aft and a raised wheelhouse deck forward."""
    def octo(f, z):
        return [(x * f, max(y * f, -5.85), z) for x, y in ((-3.3, -5.85), (3.3, -5.85), (5.8, -3.2), (5.8, 3.3), (3.3, 5.8), (-3.3, 5.8), (-5.8, 3.3), (-5.8, -3.2))]

    def hull_colour(c, n):
        if is_inside(c):
            return CONCRETE
        if c.z < 1.0:
            return METAL
        if 2.75 < c.z < 3.3 and abs(n.z) < 0.3:
            return BLUE
        return GALV
    put(p, solid([octo(0.9, 0.16), octo(1.0, 0.7), octo(1.0, 2.75), octo(1.0, 3.3), octo(0.97, 3.65)]), hull_colour, cutters + [gate_solid()])
    front = [(-3.0, -5.3), (3.0, -5.3), (4.9, -3.0), (4.9, -0.2), (-4.9, -0.2), (-4.9, -3.0)]
    put(p, solid([[(x, y, 3.55) for x, y in front], [(x * 0.82, y * 0.9, 4.7) for x, y in front]]), GALV, cutters + [gate_solid()])


def nacelle(p, sx, legs, travel, half):
    def section(y, f):
        pts = ((-0.45, 1.5), (0.45, 1.5), (0.8, 2.1), (0.8, 3.3), (0.45, 4.0), (-0.45, 4.0), (-0.8, 3.3), (-0.8, 2.1))
        return [(sx * 7.0 + x * f, y, 2.75 + (z - 2.75) * f) for x, z in pts]
    wells = [well(x, y, half + 0.01, travel) for x, y in legs if x * sx > 0]
    hull = solid([section(-6.3, 0.55), section(-5.2, 1.0), section(6.9, 1.0), section(7.7, 0.75)])
    put(p, hull, lambda c, n: BLUE if c.y < -5.1 or c.y > 6.85 else GALV, wells)
    p.cyl(METAL, (sx * 7.0, -6.36, 2.75), 0.38, 0.14, n=8, axis="y")
    eng.thruster(p, (sx * 7.0, 7.45, 2.75), 0.62)
    for y in (-2.4, 3.4):
        p.box(METAL, (sx * 6.0, y, 3.0), (0.9, 1.1, 0.45))
    for y in (-0.8, 1.0, 2.0):
        p.box(METAL, (sx * 7.79, y, 2.7), (0.1, 0.5, 0.8))


def cargo(p):
    """Strapped containers on the aft deck and two drums carried high behind it."""
    for x, y, z, colour in ((-1.3, 1.15, 3.65, RED), (1.3, 1.15, 3.65, YELLOW), (-1.3, 3.55, 3.65, BLUE), (1.3, 3.55, 3.65, RUST), (0.0, 2.35, 4.95, RED)):
        fit_.crate(p, (x, y, z), (2.3, 2.15, 1.3), colour, strap=METAL)
    p.box(METAL, (0, 7.9, 2.9), (1.6, 4.8, 1.8))
    for y in (7.35, 9.95):
        def disc(r, x0, x1, y=y):
            return yz_prism([(y + r * cos(math.tau * k / 10), 4.55 + r * sin(math.tau * k / 10)) for k in range(10)], x0, x1)
        put(p, disc(1.25, -4.6, 4.6), GALV)
        for x in (-4.75, -2.3, 2.3, 4.75):
            put(p, disc(1.35, x - 0.2, x + 0.2), BLUE if abs(x) > 3 else CONCRETE)


def bridge(p):
    put(p, yz_prism([(-2.3, 4.55), (0.2, 4.55), (-1.2, 6.6), (-3.2, 6.6)], -4.0, -2.1), GALV)
    cab = [(-4.9, 6.9), (-4.3, 6.4), (-0.6, 6.4), (-0.2, 7.0), (-0.2, 7.9), (-0.7, 8.35), (-3.6, 8.35), (-4.35, 7.85)]
    def inside(c):
        return abs(c.x + 3.0) <= 1.52 and -4.9 <= c.y <= -0.48 and 6.53 <= c.z <= 8.17
    cut_outs = [box_bm(-4.5, -1.5, -4.2, -0.5, 6.55, 8.15), box_bm(-4.4, -1.6, -5.4, -4.0, 7.05, 7.7)]
    put(p, yz_prism(cab, -4.7, -1.3), lambda c, n: DARK if inside(c) else (BLUE if c.z > 8.0 else GALV), cut_outs)
    low, high = (-4.9 + 0.579 * 0.15 + 0.03, 7.05), (-4.9 + 0.579 * 0.8 + 0.03, 7.7)
    p.poly(CLEAR, [(-4.4, *low), (-1.6, *low), (-1.6, *high), (-4.4, *high)], facing=(0, -1, 0.5))
    rod(p, METAL, (-3.0, low[0] - 0.04, low[1]), (-3.0, high[0] - 0.04, high[1]), 0.08)
    fit_.seat(p, (-3.6, -2.9, 6.55), DARK, yaw=0.0)
    fit_.controls(p, (-3.6, -2.9, 6.55), yaw=0.0)
    rod(p, METAL, (-1.8, -0.8, 8.25), (-1.8, -0.8, 8.6), 0.08)
    p.cyl(AMBER, (-1.8, -0.8, 8.6), 0.1, 0.12, n=6)


def freighter_room(p):
    """Cargo lashed on the left behind a net, bunks and a locker on the right, the middle clear."""
    fit_.crate(p, (-3.0, -0.8, DECK), (1.1, 1.0, 0.9), RUST)
    fit_.crate(p, (-3.0, 0.45, DECK), (1.0, 1.0, 0.8), BLUE)
    fit_.crate(p, (-3.0, -0.8, DECK + 0.9), (0.8, 0.8, 0.6), YELLOW)
    eng.reactor(p, (-2.7, 2.6, DECK), 2.2, radius=0.4, glow=AMBER)
    eng.rail(p, [(-3.6, 1.8), (-1.95, 2.1), (-1.95, 3.2)], DECK)
    fit_.net(p, (-2.3, -0.2, DECK + 0.02), 2.4, 1.8, yaw=90)
    fit_.bunk(p, (3.05, -0.3, DECK), yaw=90)
    fit_.cabinet(p, (3.3, 1.45, DECK), 1.0, 0.6, 1.8, BLUE, yaw=-90)
    fit_.mess(p, (2.35, -2.55, DECK), BLUE)
    for y in (-3.0, -2.05):
        fit_.fold_seat(p, (-3.2, y, DECK), RUST, yaw=90.0)
    fit_.hold(p, (0.0, -0.4, DECK), (2.6, 2.4, 2.2))


def freighter(name="GV_ShipFreighter_01"):
    """A hauler: crew block, two long outrigger engine hulls that hold the legs, a bridge on a neck to one side, containers on deck and two big drums behind."""
    p = Prop(name)
    travel, half = 1.5, 0.55
    legs = [(7.0, -4.2), (-7.0, -4.2), (7.0, 6.0), (-7.0, 6.0)]
    cutters = walk_cutters()
    freighter_hull(p, cutters)
    gatehouse(p, BLUE, CONCRETE, GALV, cutters)
    for sx in (-1, 1):
        nacelle(p, sx, legs, travel, half)
    for i, (x, y) in enumerate(legs):
        leg(p, i + 1, x, y, half, travel, METAL, CONCRETE)
    bridge(p)
    cargo(p)
    shell(p, CONCRETE, METAL, AMBER, RUST, METAL, GALV)
    freighter_room(p)
    walk_door(p, BLUE, GALV, AMBER, METAL, bands=((0.9, 1.25), (1.65, 2.0), (2.4, 2.75)))
    return fit_.done(p)


# ===== Crashed saucer ============================================================================================================

SIDES, SLOPE, RIM = 20, 0.38, 6.5


def rim_height(a):
    """The height of the saucer's rim at angle a: the plane it lies on is tipped, +X dug in and -X reared up."""
    return 2.0 - RIM * cos(a) * SLOPE


def surface(a, ring):
    """The point of ring `ring` (0 belly .. 7 crown) of the saucer's skin at angle a."""
    rz, lean = rim_height(a), -cos(a) * SLOPE
    radius, z = ((4.6, 0.0), (5.7, 0.15), (5.75, min(2.9, max(0.15, rz - 1.2))), (RIM, max(0.0, rz - 0.3)), (RIM, max(0.3, rz + 0.1)),
                 (5.65, max(3.6, rz + 0.55)), (3.8, 4.55 + 1.2 * lean), (2.0, 5.1 + 0.6 * lean))[ring]
    return (radius * cos(a), max(radius * sin(a), -5.85), z)


def saucer_hull(p, cutters):
    hole_plan = [(-6.9, -0.8), (-4.6, -1.5), (-4.9, -2.6), (-3.2, -2.9), (-3.5, -4.0), (-2.3, -4.4), (-3.4, -5.7), (-6.9, -4.0)]
    hole = prism(hole_plan, 3.75, 9.0)
    rings = [[surface(math.radians(9 + 360 * k / SIDES), r) for k in range(SIDES)] for r in range(8)]

    def colour(c, n):
        if is_inside(c):
            return GREY
        if 3.72 < c.z < 3.8 and n.z > 0.9:
            return DARK
        a = math.atan2(c.y, c.x)
        if n.z < -0.05 or c.z < min(2.9, rim_height(a) - 1.0):
            return DARK
        return METAL if rim_height(a) - 0.35 < c.z < rim_height(a) + 0.15 and math.hypot(c.x, c.y) > 6.3 else GREY
    put(p, solid(rings), colour, cutters + [hole, gate_solid()])
    for deg in (193, 210, 227):
        a = math.radians(deg)
        pts = [surface(a, r) for r in (7, 6, 5, 4)]
        for start, end in zip(pts, pts[1:]):
            rod(p, GREY, start, end, 0.2)
    rod(p, METAL, surface(math.radians(188), 6), surface(math.radians(232), 6), 0.12)
    for k in range(0, SIDES, 2):
        a = math.radians(9 + 360 * k / SIDES)
        if not 170 < math.degrees(a) < 310:
            x, y, z = surface(a, 4)
            p.cyl(CYAN, (x * 0.96, y * 0.96, z + 0.03), 0.22, 0.14, n=6)


def crown(p):
    lean = Matrix.Translation((0, 0, 5.0)) @ Matrix.Rotation(math.radians(19), 4, "Y") @ Matrix.Translation((0, 0, -5.0))
    def tilted(profile):
        return [[tuple(lean @ Vector(q)) for q in circle(r, z, 12)] for z, r in profile]
    bm = round_solid([(4.6, 2.3), (5.45, 1.75)], 12)
    bmesh.ops.transform(bm, matrix=lean, verts=bm.verts)
    put(p, bm, METAL)
    dome(p, tilted([(5.4, 1.55), (6.0, 1.2), (6.4, 0.6), (6.5, 0.05)]))
    p.cyl(CYAN, tuple(lean @ Vector((0, 0, 5.75))), 0.45, 0.6, n=6)
    rod(p, METAL, (0.9, 1.6, 4.8), (1.6, 2.2, 6.5), 0.16)
    rod(p, METAL, (1.6, 2.2, 6.5), (3.2, 2.7, 7.0), 0.11)
    p.cyl(CYAN, (3.25, 2.72, 7.0), 0.14, 0.2, n=6)


def ridge_point(deg, radius, z):
    a = math.radians(deg)
    return (radius * cos(a), radius * sin(a), z)


def furrow(p):
    """The earth it shoved up: a ridge round the buried edge and two low banks trailing back along the track."""
    degrees = (-78, -55, -30, -8, 16, 40, 62, 80)
    heights = (0.25, 0.8, 1.15, 1.5, 1.2, 1.35, 0.7, 0.2)
    rings = []
    for deg, h in zip(degrees, heights):
        rings.append([ridge_point(deg, 5.4, 0.0), ridge_point(deg, 6.6, 0.0), ridge_point(deg, 6.35, h * 0.75), ridge_point(deg, 5.9, h)])
    for a, b in zip(rings, rings[1:]):
        put(p, solid([a, b]), DIRT)
    for y in (-6.6, 6.0):
        put(p, solid([[(x, y - 0.5, 0.0), (x, y + 0.5, 0.0), (x, y, h)] for x, h in ((0.6, 0.12), (3.0, 0.55), (4.6, 0.3))]), DIRT)
    for x, y, s in ((5.8, -4.6, 0.55), (5.2, 5.0, 0.45), (6.2, 2.0, 0.35), (3.6, -7.0, 0.4)):
        put(p, solid([[(x - s, y - s, 0.0), (x + s, y - s * 0.6, 0.0), (x + s * 0.5, y + s, 0.0)], [(x - s * 0.3, y - s * 0.2, s * 0.7), (x + s * 0.4, y - s * 0.2, s * 0.5), (x, y + s * 0.4, s * 0.6)]]), DIRT)


def wreckage(p):
    """Torn plates on the ground, the broken legs at the four dent marks and the engines at the back."""
    for x, y, yaw, lift in ((-5.6, -6.6, 25, 0.5), (-6.0, 5.6, -40, 0.3), (4.6, 6.3, 70, 0.7), (-3.4, -7.4, -12, 0.12)):
        a = At(p, x, y, 0.0, yaw)
        put(p, solid([[a.v((-0.7, -0.45, 0.0)), a.v((0.7, -0.3, 0.0)), a.v((0.35, 0.5, lift))], [a.v((-0.7, -0.45, 0.1)), a.v((0.7, -0.3, 0.1)), a.v((0.35, 0.5, lift + 0.1))]]),
            GREY if lift > 0.2 else DARK)
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        x, y = 4.5962 * sx, 4.5962 * sy
        p.cyl(METAL, (x, y, 0.07), 0.4, 0.14, n=8)
        if sx < 0:
            knee = (x * 0.86 - 0.4, y * 0.98, 1.3)
            rod(p, METAL, (x * 0.84, y * 0.84, 2.3), knee, 0.24)
            rod(p, METAL, knee, (x, y, 0.14), 0.2)
        else:
            rod(p, METAL, (x * 0.8, y * 0.8, 0.45), (x, y, 0.17), 0.26)
        p.slot(f"ShipFoot_{i + 1}", (x, y, 0.0), size=(0.8, 0.8, 0.0))
    eng.broken_drive(p, (2.4, 6.1, 1.0), 1.0, 10)
    x, y = 6.0 * cos(math.radians(118)), 6.0 * sin(math.radians(118))
    eng.bell(p, (x, y, 2.3), 0.75, 0.9, glow=BLACK)


def thrown_about(p):
    """The saucer's room after the landing: cables down, a sparking panel, a chair torn loose, a ceiling plate on the floor."""
    fit_.hanging(p, (-1.9, 0.4, CEIL), [(-2.1, 0.5, 2.6), (-1.7, 0.3, 2.0)])
    fit_.hanging(p, (2.3, -1.4, CEIL), [(2.2, -1.2, 2.5), (2.6, -1.5, 1.9)])
    p.box(GREY, (3.3, 0.6, DECK + 0.62), (0.08, 1.2, 1.3), rot=(0, 24, 0))
    p.box(METAL, (3.0, 0.6, DECK + 0.05), (0.5, 1.2, 0.1))
    fit_.hanging(p, (3.45, 0.6, DECK + 1.2), [(2.9, 0.9, DECK + 0.75), (2.75, 1.0, DECK + 0.4)])
    loose = At(p, 2.2, -2.2, DECK, 35)
    loose.box(DARK, (0, 0, 0.27), (0.52, 0.78, 0.08), tilt=(0, 70))
    loose.box(DARK, (0.25, 0, 0.1), (0.5, 0.45, 0.08), tilt=(0, -20))
    loose.box(METAL, (0.55, 0.05, 0.12), (0.22, 0.22, 0.2))
    p.box(METAL, (-2.4, -1.9, DECK + 0.09), (1.3, 0.9, 0.06), rot=(6, -5, 28))


def crashed(name="GV_CrashedShip_01"):
    """A saucer that came down: its rim dug into a furrow, the far rim high, a hole torn in the top. Its floor stays level and its ramp usable."""
    p = Prop(name)
    cutters = walk_cutters()
    saucer_hull(p, cutters)
    gatehouse(p, GREY, GREY, GREY, cutters)
    crown(p)
    furrow(p)
    wreckage(p)
    shell(p, GREY, DARK, CYAN, DARK, DARK, GREY)
    thrown_about(p)
    fit_.cabinet(p, (-3.7, 0.9, DECK), 1.0, 0.55, 1.7, GREY, yaw=90)
    walk_door(p, GREY, METAL, CYAN, DARK, bands=((2.5, 2.75),))
    return fit_.done(p)


# ===== Build and export ==========================================================================================================

HULLS = {"egg": (egg, "Global"), "freighter": (freighter, "Global")}


def run():
    for key in globals().get("HULL_LIST") or list(HULLS):
        fn, area = HULLS[key]
        prop = fn()
        obj, coll = prop.finish()
        print(common.stats(obj))
        common.export_fbx(coll, f"Assets/Art/{area}/Vehicles/{prop.name}.fbx")
    props_lib.write_interactions()


if __name__ == "__main__":
    run()
