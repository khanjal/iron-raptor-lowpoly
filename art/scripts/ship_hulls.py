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
from ship_kit import (SILL, hinge_sockets, CLEAR, circle, dome, AMBER, BLACK, BLUE, CONCRETE, CYAN, DARK, DIRT, GALV, GAP, GREEN, GREY, METAL, RED, RUST, VIOLET, YELLOW, At, box_bm, chain, door, leg,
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


def shell(p, wall, band, glow, floor, holes=()):
    """Deck, wall ring, ceiling and power strip: the same places and sizes as the shell the game's colliders are built for."""
    lathe(p, floor, [(0.18, 3.3), (DECK, 5.9)], n=12, phase=15)
    for k in range(12):
        a = radians(-90 + k * 30)
        rot = (0, 0, math.degrees(a) + 90)
        if k == 0:
            p.box(wall, (0, -R_IN, (DECK + 2.4 + CEIL) / 2), (PANEL_W, 0.06, CEIL - DECK - 2.4), rot=rot)
            continue
        p.box(wall, (R_IN * cos(a), R_IN * sin(a), (DECK + CEIL) / 2), (PANEL_W, 0.06, CEIL - DECK), rot=rot)
        ship_kit.inlay(p, wall, band, ((R_IN - 0.03) * cos(a), (R_IN - 0.03) * sin(a), DECK + 1.1), (PANEL_W - 0.4, 0.002, 0.5), rot=rot)
    put(p, prism(ngon(R_IN + 0.05, 12, 15), CEIL, CEIL + 0.15), wall, [c.copy() for c in holes])
    put(p, ring_solid([(R_IN - 0.03, CEIL - 0.15), (R_IN, CEIL - 0.15), (R_IN, CEIL), (R_IN - 0.03, CEIL)], 12, phase=15), glow)
    p.cyl(glow, (0, 3.0 if holes else 0, CEIL - 0.02), 0.5, 0.04, n=6)
    ship_kit.inlay(p, floor, glow, (0, 0, DECK), (0.05, 6.0, 0.002))


def bridge_stations(p, x, y, glow, width=1.5, broken=()):
    """A pilot station each side of the doorway, facing the ship's front, each at its own view screen."""
    for sx in (1, -1):
        where = (sx * x, y, DECK)
        fit_.station(p, where, glow=glow)
        fit_.viewscreen(p, where, width=width, broken=sx in broken)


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
    put(p, round_solid(EGG, 20, 9.0, front), hull_colour, cutters + [gate_solid()], 1.65)
    gatehouse(p, TRIM, SHELL, KEEL, cutters)
    lathe(p, TRIM, [(0.09, 3.6), (0.19, 4.3)], n=20, cap=False, phase=9)
    lathe(p, LIT, [(0.08, 2.6), (0.18, 2.9)], n=20, phase=9)
    lathe(p, TRIM, [(9.7, egg_r(9.7) + 0.14), (10.05, egg_r(10.05) + 0.1)], n=20, phase=9)
    rod(p, KEEL, (0, 0, 11.3), (0, 0, 13.2), 0.16)
    p.cyl(LIT, (0, 0, 13.25), 0.2, 0.26, n=6)

    egg_halo(p)
    egg_claws(p, legs, travel, half, wells, cutters)

    bridge_stations(p, 2.2, -3.2, LIT)
    for start, stop in ((170, 221), (-41, 10)):
        fit_.arc_bench(p, (0.0, 0.0, DECK), 3.2, start, stop, seats=3)
    for sx in (-1, 1):
        fit_.tube(p, (sx * 1.3, 3.6, DECK), specimen=GREEN, base=VIOLET)
    eng.reactor(p, (-3.6, 1.8, DECK), 2.9, radius=0.5, glow=LIT)
    eng.rail(p, [(-3.95, 0.85), (-2.75, 1.25), (-2.75, 2.45), (-3.5, 2.95)], DECK)
    shell(p, SHELL, TRIM, LIT, KEEL)
    walk_door(p, TRIM, SHELL, LIT, KEEL, bands=((1.3, 1.45), (2.7, 2.85)))
    return fit_.done(p)


# ===== Freighter =================================================================================================================

SHAFT = (-3.55, -2.55, -1.75, -0.75)                  # x0, x1, y0, y1 of the ladder way from the crew room up to the wheelhouse
CAB_FLOOR = 6.55


def shaft():
    return box_bm(*SHAFT, CEIL - 0.1, CAB_FLOOR + 0.02)


def in_shaft(c):
    return SHAFT[0] - 0.01 <= c.x <= SHAFT[1] + 0.01 and SHAFT[2] - 0.01 <= c.y <= SHAFT[3] + 0.01 and CEIL - 0.1 <= c.z <= CAB_FLOOR


def freighter_hull(p, cutters):
    """The crew block with a low flat cargo deck aft and a raised wheelhouse deck forward."""
    def octo(f, z):
        return [(x * f, max(y * f, -5.85), z) for x, y in ((-3.3, -5.85), (3.3, -5.85), (5.8, -3.2), (5.8, 3.3), (3.3, 5.8), (-3.3, 5.8), (-5.8, 3.3), (-5.8, -3.2))]

    def hull_colour(c, n):
        if in_shaft(c):
            return DARK
        if is_inside(c):
            return CONCRETE
        if c.z < 1.0:
            return METAL
        if 2.75 < c.z < 3.3 and abs(n.z) < 0.3:
            return BLUE
        return GALV
    put(p, solid([octo(0.9, 0.16), octo(1.0, 0.7), octo(1.0, 2.75), octo(1.0, 3.3), octo(0.97, 3.65)]), hull_colour, cutters + [gate_solid()])
    front = [(-3.0, -5.3), (3.0, -5.3), (4.9, -3.0), (4.9, -0.2), (-4.9, -0.2), (-4.9, -3.0)]
    put(p, solid([[(x, y, 3.55) for x, y in front], [(x * 0.82, y * 0.9, 4.7) for x, y in front]]), lambda c, n: DARK if in_shaft(c) else GALV,
        [c.copy() for c in cutters] + [gate_solid()])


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


def ladder(p):
    """From the crew room's deck up the shaft and a handhold above the wheelhouse floor."""
    y, top = SHAFT[3] - 0.07, CAB_FLOOR + 0.8
    for x in (-3.28, -2.82):
        rod(p, METAL, (x, y, DECK), (x, y, top), 0.06)
    for k in range(1, int((top - DECK) / 0.3)):
        rod(p, YELLOW, (-3.28, y, DECK + k * 0.3), (-2.82, y, DECK + k * 0.3), 0.04)
    for x in (-3.28, -2.82):
        rod(p, METAL, (x, y, 5.6), (x, SHAFT[3], 5.6), 0.04)


def bridge(p):
    """The wheelhouse on its trunk: the ladder comes up through its floor, the pilot sits at the front window."""
    trunk = box_bm(-3.9, -2.2, -2.15, -0.4, 4.65, 6.45)
    put(p, trunk, lambda c, n: DARK if in_shaft(c) else GALV, [shaft()])
    cab = [(-4.9, 6.9), (-4.3, 6.4), (-0.6, 6.4), (-0.2, 7.0), (-0.2, 8.2), (-0.7, 8.65), (-3.7, 8.65), (-4.14, 8.25)]

    def inside(c):
        return in_shaft(c) or (abs(c.x + 3.0) <= 1.52 and -4.9 <= c.y <= -0.48 and CAB_FLOOR - 0.02 <= c.z <= 8.47)
    cut_outs = [box_bm(-4.5, -1.5, -4.0, -0.5, CAB_FLOOR, 8.36), box_bm(-4.4, -1.6, -5.4, -3.8, 7.15, 8.15), box_bm(*SHAFT, 6.0, CAB_FLOOR + 0.02)]
    def cab_colour(c, n):
        if inside(c):
            return DARK
        return BLUE if c.z > 8.3 else GALV
    put(p, yz_prism(cab, -4.7, -1.3), cab_colour, cut_outs)
    low, high = (-4.9 + 0.579 * 0.25 + 0.03, 7.15), (-4.9 + 0.579 * 1.25 + 0.03, 8.15)
    p.poly(CLEAR, [(-4.4, *low), (-1.6, *low), (-1.6, *high), (-4.4, *high)], facing=(0, -1, 0.5))
    for x in (-3.9, -2.1):
        rod(p, METAL, (x, low[0] - 0.04, low[1]), (x, high[0] - 0.04, high[1]), 0.07)
    fit_.station(p, (-3.0, -2.9, CAB_FLOOR), glow=AMBER)
    rod(p, METAL, (-1.8, -0.8, 8.55), (-1.8, -0.8, 8.9), 0.08)
    p.cyl(AMBER, (-1.8, -0.8, 8.9), 0.1, 0.12, n=6)
    p.box(AMBER, (-3.0, -2.4, 8.34), (0.5, 0.8, 0.04))


def freighter_room(p):
    """The ladder up to the wheelhouse on the left, cargo lashed behind a net, bunks and a locker on the right, the middle clear."""
    ladder(p)
    fit_.crate(p, (-2.3, 4.15, DECK), (1.1, 1.0, 0.9), RUST)
    fit_.crate(p, (-1.15, 4.2, DECK), (1.0, 1.0, 0.8), BLUE)
    fit_.crate(p, (-2.3, 4.15, DECK + 0.9), (0.8, 0.8, 0.6), YELLOW)
    eng.reactor(p, (-3.3, 2.3, DECK), 2.2, radius=0.4, glow=AMBER)
    eng.rail(p, [(-4.1, 1.55), (-2.55, 1.8), (-2.55, 2.9)], DECK)
    fit_.net(p, (-1.7, 3.55, DECK + 0.02), 2.1, 1.8)
    fit_.bunk(p, (3.05, -0.3, DECK), yaw=90)
    fit_.cabinet(p, (3.3, 1.45, DECK), 1.0, 0.6, 1.8, BLUE, yaw=-90)
    fit_.mess(p, (2.35, -2.55, DECK))
    for y in (-0.45, 0.45):
        fit_.fold_seat(p, (-4.94, y, DECK), yaw=90.0)
    fit_.hold(p, (0.0, -0.4, DECK), (2.6, 2.4, 2.2))


def freighter(name="GV_ShipFreighter_01"):
    """A hauler: crew block, two long outrigger engine hulls that hold the legs, a bridge on a neck to one side, containers on deck and two big drums behind."""
    p = Prop(name)
    travel, half = 1.5, 0.55
    legs = [(7.0, -4.2), (-7.0, -4.2), (7.0, 6.0), (-7.0, 6.0)]
    cutters = [*walk_cutters(), shaft()]
    freighter_hull(p, cutters)
    gatehouse(p, BLUE, CONCRETE, GALV, cutters)
    for sx in (-1, 1):
        nacelle(p, sx, legs, travel, half)
    for i, (x, y) in enumerate(legs):
        leg(p, i + 1, x, y, half, travel, METAL, CONCRETE)
    bridge(p)
    cargo(p)
    shell(p, CONCRETE, METAL, AMBER, GALV, holes=[shaft()])
    freighter_room(p)
    walk_door(p, BLUE, GALV, AMBER, METAL, bands=((0.9, 1.25), (1.65, 2.0), (2.4, 2.75)))
    return fit_.done(p)


# ===== Crashed saucer ============================================================================================================

SIDES, RIM = 24, 6.7
# the disc as (radius, height above its tilted plane): belly on the ground, the sharp rim, a lens on top
LENS = ((5.6, None), (5.65, -0.95), (5.65, -0.75), (RIM, -0.16), (RIM, 0.16), (5.6, 1.3), (3.8, 1.8), (2.0, 2.05), (0.4, 2.15))


def plane(y):
    """The height of the disc's plane: nose dug in at the back (+y), the front reared up over the door."""
    return 2.55 - 0.2 * y


def ceiling(y):
    return 3.1 - 0.1 * y


def disc_point(a, ring):
    r, h = LENS[ring]
    x, y = r * cos(a), max(r * sin(a), -5.85)
    if h is None:
        return (x, y, 0.0)
    if ring == 1:
        return (x, y, max(0.02, min(0.35, plane(y) + h)))
    return (x, y, max(0.3 + 0.03 * ring, plane(y) + h))


def crashed_room():
    """The room's cutter: the colliders' dodecagon under a ceiling that leans with the wreck."""
    plan = ngon(R_IN / cos(radians(15)), 12, 15)
    return solid([[(x, y, DECK - 0.05) for x, y in plan], [(x, y, ceiling(y)) for x, y in plan]])


def in_crashed_room(c):
    if not DECK - 0.06 <= c.z <= ceiling(c.y) + 0.02:
        return False
    if abs(c.x) <= 1.43 and -5.84 <= c.y <= -4.9:
        return True
    return all(c.x * cos(radians(k * 30)) + c.y * sin(radians(k * 30)) <= R_IN + 0.02 for k in range(12))


def breach_cutters():
    """A bite torn out of the reared rim on the left, and a panel burst from the top."""
    def at(deg, r):
        return (r * cos(radians(deg)), r * sin(radians(deg)))
    bite = [at(198, 5.45), at(207, 5.9), at(214, 5.45), at(224, 5.7), at(232, 5.45), at(240, 6.1), at(244, 8.5), at(220, 9.0), at(194, 8.5)]
    pit = [(1.0, 0.4), (2.3, 0.1), (4.1, 0.9), (3.5, 1.6), (4.4, 2.4), (2.6, 2.9), (1.9, 2.0), (1.2, 2.2)]
    top = solid([[(x, y, ceiling(y) + 0.16) for x, y in pit], [(x, y, 9.0) for x, y in pit]])
    rim = solid([[(x, y, plane(y) - 0.7) for x, y in bite], [(x, y, 12.0) for x, y in bite]])
    return [rim, top]


def crashed_disc(p, cutters):
    rings = [[disc_point(radians(7.5 + 360 * k / SIDES), r) for k in range(SIDES)] for r in range(len(LENS))]

    def colour(c, n):
        if in_crashed_room(c):
            return METAL if abs(n.z) > 0.7 else GREY
        if c.z < 0.6:
            return DARK
        if math.hypot(c.x, c.y) > 6.4:
            return METAL
        return GREY
    put(p, solid(rings), colour, [c.copy() for c in cutters] + breach_cutters() + [gate_solid()])


def on_disc(deg, radius, lift):
    a = radians(deg)
    y = radius * sin(a)
    return (radius * cos(a), y, plane(y) + lift)


def torn_edge(p):
    """Ribs and cables where the rim is torn away, ribs across the burst panel, lamps on what is left of the rim."""
    for deg, reach, sag in ((203, 6.5, 0.0), (214, 6.1, -0.5), (225, 6.7, 0.1), (236, 6.0, -0.2)):
        rod(p, METAL, on_disc(deg, 5.3, 0.05), on_disc(deg, reach, sag), 0.14)
    rod(p, METAL, on_disc(203, 6.3, -0.01), on_disc(214, 6.0, -0.4), 0.09)
    for deg, colour, drop in ((208, AMBER, 1.3), (219, CYAN, 1.8), (230, BLACK, 1.1)):
        top = on_disc(deg, 5.5, 0.0)
        mid = (top[0] * 1.08, top[1] * 1.08, top[2] - drop * 0.6)
        fit_.hanging(p, top, [mid, (mid[0] + 0.15, mid[1], mid[2] - drop * 0.4)], colour=colour)
    for y in (0.8, 1.5, 2.2):
        z = ceiling(y) + 0.3
        rod(p, METAL, (1.1, y, z), (4.2, y + 0.15, z + 0.05), 0.09)
    for k in range(SIDES):
        deg = 7.5 + 360 * k / SIDES
        if k % 2 == 0 and not (190 < deg < 300 or 30 < deg < 150):
            x, y, z = on_disc(deg, 6.55, 0.3)
            p.cyl(CYAN, (x, y, z), 0.2, 0.16, n=6)


def crown(p):
    """The bridge blister on top, leaning with the disc, its glass half gone, and the snapped mast."""
    def ring(r, h):
        return [(x, y, plane(y) + h) for x, y, _ in circle(r, 0.0, 12)]
    put(p, solid([ring(1.9, 1.9), ring(1.65, 2.4)]), METAL)
    rings = [ring(r, h) for r, h in ((1.55, 2.4), (1.2, 2.85), (0.65, 3.2), (0.05, 3.35))]
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for k in range(12):
            if (i, k) not in ((0, 7), (0, 8), (1, 8), (0, 2)):
                j = (k + 1) % 12
                p.poly(CLEAR, [a[k], a[j], b[j], b[k]], away_from=(0, 0, 3.0))
    for k in (0, 3, 6, 9):
        chain(p, METAL, [r[k] for r in rings], 0.09)
    chain(p, METAL, [(0.7, 0.8, 5.0), (0.95, 1.15, 6.3), (1.9, 1.6, 7.0)], 0.13)
    p.cyl(CYAN, (1.92, 1.6, 7.0), 0.13, 0.18, n=6)


def bank(p, stations):
    """A ridge of thrown earth: stations of (inner foot, outer foot, crest height) joined up."""
    rings = []
    for (ix, iy), (ox, oy), h in stations:
        mx, my = (ix + ox) / 2, (iy + oy) / 2
        rings.append([(ix, iy, 0.0), (ox, oy, 0.0), ((mx + ox) / 2, (my + oy) / 2, h * 0.8), (mx, my, h), ((mx + ix) / 2, (my + iy) / 2, h * 0.6)])
    for a, b in zip(rings, rings[1:]):
        put(p, solid([a, b]), DIRT)


def furrow(p):
    """Earth heaped over the buried nose, and the furrow ploughed behind it: two banks either side of the way to the ramp."""
    heap = []
    for deg, h in ((28, 0.2), (48, 1.1), (68, 1.9), (90, 2.2), (112, 1.8), (132, 1.2), (152, 0.2)):
        c, s = cos(radians(deg)), sin(radians(deg))
        heap.append(((5.5 * c, 5.5 * s), (7.7 * c, 7.7 * s), h))
    bank(p, heap)
    for sx in (-1, 1):
        bank(p, [((sx * 1.9, -5.7), (sx * 4.3, -5.9), 1.3), ((sx * 1.8, -7.2), (sx * 3.9, -7.4), 0.95), ((sx * 1.75, -8.8), (sx * 3.2, -9.0), 0.5),
                 ((sx * 1.75, -10.2), (sx * 2.6, -10.2), 0.1)])
    for x, y, s in ((5.0, -7.2, 0.5), (-4.7, -9.4, 0.4), (3.9, -9.6, 0.3), (-5.6, -5.4, 0.45), (5.8, 4.6, 0.4), (-2.6, -10.0, 0.22)):
        put(p, solid([[(x - s, y - s, 0.0), (x + s, y - s * 0.6, 0.0), (x + s * 0.5, y + s, 0.0)],
                      [(x - s * 0.3, y - s * 0.2, s * 0.7), (x + s * 0.4, y - s * 0.2, s * 0.5), (x, y + s * 0.4, s * 0.6)]]), DIRT)


def wreckage(p):
    """Loose hull plates, the broken legs at the four dent marks and the torn-out engines."""
    for x, y, yaw, lift in ((-5.3, -7.6, 25, 0.9), (-5.8, 4.8, -40, 0.3), (4.6, -8.4, 70, 0.6), (-3.0, -9.3, -12, 0.1), (5.6, -5.6, 110, 1.2)):
        a = At(p, x, y, 0.0, yaw)
        put(p, solid([[a.v((-0.7, -0.45, 0.0)), a.v((0.7, -0.3, 0.0)), a.v((0.35, 0.5, lift))], [a.v((-0.7, -0.45, 0.1)), a.v((0.7, -0.3, 0.1)), a.v((0.35, 0.5, lift + 0.1))]]),
            GREY if lift > 0.2 else DARK)
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        x, y = 4.5962 * sx, 4.5962 * sy
        p.cyl(METAL, (x, y, 0.07), 0.4, 0.14, n=8)
        root = (x * 0.82, y * 0.82, max(0.45, plane(y * 0.82) - 1.0))
        rod(p, METAL, root, (x, y, 0.14), 0.24)
        p.slot(f"ShipFoot_{i + 1}", (x, y, 0.0), size=(0.8, 0.8, 0.0))
    eng.broken_drive(p, (4.9, -7.0, 0.75), 0.8, 10)
    eng.bell(p, (-4.9, -8.5, 0.6), 0.55, 0.8, glow=BLACK)


def crashed_stations(p):
    """Two pilot stations beside the door, one screen cracked."""
    bridge_stations(p, 2.1, -3.2, CYAN, broken=(-1,))


def crashed_inside(p):
    """The saucer's room after the landing: berths, consoles, specimen pods, lockers and cargo, much of it thrown about; the middle stays clear."""
    crashed_stations(p)
    fit_.bunk(p, (-2.3, 3.9, DECK), frame=METAL, lower=DARK, upper=GREY)
    fallen = At(p, 2.3, 3.9, DECK)
    for x in (-0.93, 0.93):
        fallen.box(METAL, (x, 0.38, 0.6), (0.08, 0.08, 1.2))
    fallen.box(DARK, (0, 0, 0.14), (1.9, 0.8, 0.1))
    fallen.box(GREY, (0.05, 0, 0.36), (1.85, 0.8, 0.09), tilt=(0, 11))
    fit_.tube(p, (4.0, 1.7, DECK), height=1.8)
    fit_.tube(p, (4.5, 0.55, DECK), height=1.8)
    p.cyl(METAL, (3.3, 2.55, DECK + 0.14), 0.34, 0.28, n=8)
    p.cyl(METAL, (2.6, 2.3, DECK + 0.165), 0.34, 0.16, n=8, rot=(14, 8, 0))
    for y in (-1.45, -0.45):
        desk = At(p, 4.55, y, DECK, -90)
        desk.box(METAL, (0, 0, 0.4), (0.9, 0.55, 0.8))
        desk.box(DARK, (0, 0.12, 1.05), (0.82, 0.08, 0.5), tilt=(-12, 0))
        desk.inlay(DARK, CYAN if y < -1 else BLACK, (0, 0.0808, 1.0583), (0.66, 0.002, 0.3), tilt=(-12, 0))
    fit_.crate(p, (-4.3, -1.3, DECK), (1.0, 1.0, 0.8), DARK)
    fit_.crate(p, (-4.2, 2.2, DECK), (0.9, 0.9, 0.7), RUST, yaw=18)
    At(p, -3.0, 1.9, DECK, 40).box(RUST, (0, 0, 0.25), (0.7, 0.5, 0.45), tilt=(14, 0))
    fit_.cabinet(p, (-4.6, 0.4, DECK), 1.0, 0.55, 1.7, GREY, yaw=90)
    eng.reactor(p, (0.0, 4.2, DECK), 1.9, radius=0.42)
    for x, y in ((-1.8, -1.6), (1.8, -1.6), (0.0, 1.4)):
        p.box(AMBER if x < 0 else CYAN, (x, y, ceiling(y) - 0.02), (0.3, 1.2, 0.05), rot=(-5.71, 0, 0))
    fit_.hanging(p, (-1.9, 0.6, ceiling(0.6)), [(-2.1, 0.7, 2.4), (-1.7, 0.5, 1.9)])
    fit_.hanging(p, (2.3, -0.4, ceiling(-0.4)), [(2.2, -0.2, 2.3), (2.6, -0.5, 1.8)])
    loose = At(p, 2.4, 0.9, DECK, 35)
    loose.box(DARK, (0, 0, 0.258), (0.52, 0.78, 0.08), tilt=(0, 70))
    loose.box(METAL, (0.55, 0.05, 0.1), (0.22, 0.22, 0.2))
    p.box(METAL, (-2.4, -0.9, DECK + 0.03), (1.3, 0.9, 0.06), rot=(0, 0, 28))
    fit_.hold(p, (-1.3, 1.6, DECK), (1.0, 1.0, 1.9))


def crashed(name="GV_CrashedShip_01"):
    """A saucer that came down: one tilted disc, its nose dug into heaped earth, the reared side torn open, a furrow in front of the door.
    Its floor stays level and its ramp usable."""
    p = Prop(name)
    cutters = [crashed_room(), *walk_cutters()[1:]]
    crashed_disc(p, cutters)
    gatehouse(p, GREY, GREY, GREY, cutters)
    torn_edge(p)
    crown(p)
    furrow(p)
    wreckage(p)
    lathe(p, DARK, [(0.18, 3.3), (DECK, 5.6)], n=12, phase=15)
    crashed_inside(p)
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
