"""Kitchen and laundry appliances (the builders interactive.py and household.py register). Each takes `a`, how far a damaged model's parts
hang open (0 or 1); sizes, slots and pivots are in docs/assets/briefs/appliances-fixtures.md."""

from math import cos, sin, tau

import bpy  # first: outside Blender's own Python, bmesh only loads after it
import bmesh

from appliance_kit import (hang, BLACK, CHROME, DARK, DOOR, WHITE, barrel, block, disc, facet, frame, inset, knuckles, legs, oval, pane, prop, ring,
                           rrect, shell, side_door, skin, slab, _pour)

LINER = "paint_white"
CREAM = "enamel_cream"
STEEL = CHROME
OAK = "wood_light"
TEAK = "wood_dark"
DRAWER = "DrawerFreezer"
FREEZER_DOOR = "DoorFreezer"
AJAR = {DOOR: 35.0, FREEZER_DOOR: 80.0}     # degrees a damaged fridge's doors hang open


def _slots(p, table, part=None):
    for name, pos, size in table:
        p.slot(name, pos, size, part=part)


def _door_rack(p, name, part, x0, x1, y_back, z):
    """A rack on a door's inner face (at y_back): floor and lip, with a slot that swings with the door. Call inside the door's part."""
    x, width = (x0 + x1) / 2, x1 - x0
    p.box("clear_glass", (x, y_back + 0.045, z), (width, 0.09, 0.012))
    p.box(CHROME, (x, y_back + 0.09, z + 0.035), (width, 0.008, 0.02))
    for side in (x0 + 0.006, x1 - 0.006):
        p.box(CHROME, (side, y_back + 0.045, z + 0.028), (0.01, 0.09, 0.05))
    p.slot(name, (x, y_back + 0.045, z + 0.007), (width - 0.03, 0.078, 0.23), part=part)


def _crisper(p, half, y_front, z, height, slot_size, sill=0.0):
    """A see-through crisper drawer on the floor of the fridge: slides out once the door is open."""
    back = 0.27
    mid, depth = (y_front + back) / 2, back - y_front
    with p.part("Crisper", pivot=(0, y_front, z), kind="slide", axis="y", limit=-0.3):
        p.box(LINER, (0, mid, z + 0.006), (2 * half, depth, 0.012))
        for x in (-half + 0.006, half - 0.006):
            p.box(LINER, (x, mid, z + height / 2), (0.012, depth, height))
        p.box(LINER, (0, back - 0.006, z + height / 2), (2 * half - 0.024, 0.012, height))
        p.box("clear_glass", (0, y_front + 0.006, z + (height + sill) / 2), (2 * half - 0.024, 0.012, height - sill))
        p.box(CHROME, (0, y_front - 0.004, z + height - 0.02), (0.16, 0.012, 0.016))
    for x in (-half + 0.03, half - 0.03):                                               # runners
        p.box(CHROME, (x, mid, z - 0.0035), (0.016, depth, 0.006))
    p.slot("Crisper", (0, (y_front + back) / 2, z + 0.013), slot_size, part="Crisper")


def _shelves(p, tops, width, depth, y):
    for top in tops:
        p.box("clear_glass", (0, y, top - 0.008), (width, depth, 0.016))


# ===== Fridges ====================================================================================================
def _ajar_parts(p, a):
    for role, degrees in AJAR.items():
        p.groups[role]["rest"] = degrees * a


def fridge(a=0.0):
    """Two doors, freezer on top, rounded shoulders, dark handles and plinth."""
    p = prop("GI_Fridge_01")
    body = rrect(-0.35, 0.35, 0.09, 1.8, 0.012, 0.05)
    shell(p, CREAM, LINER, body, rrect(-0.315, 0.315, 0.13, 1.765, 0.02), -0.35, 0.348, 0.30)
    block(p, DARK, (-0.33, -0.33, 0.0), (0.33, 0.33, 0.1), axis="z")
    p.box(LINER, (0, 0.0, 1.2), (0.65, 0.63, 0.03))
    _shelves(p, (0.458, 0.758, 1.008, 1.508), 0.65, 0.55, 0.025)
    for role, z0, z1, grip in ((DOOR, 0.113, 1.19, (0.72, 1.14)), (FREEZER_DOOR, 1.214, 1.787, (1.27, 1.55))):
        knuckles(p, DARK, "z", (0.332, -0.37, 0), (z0, z1), 0.018, (0, 1, 0), 0.02)
        with side_door(p, role, "right", 0.332, -0.37, (z0 + z1) / 2, limit=100):
            block(p, CREAM, (-0.35, -0.388, z0), (0.332, -0.352, z1), r=0.008)
            barrel(p, CREAM, "z", (0.332, -0.37, 0), z0, z1, 0.018)
            block(p, DARK, (-0.31, -0.425, grip[0]), (-0.275, -0.405, grip[1]))
            for z in (grip[0] + 0.04, grip[1] - 0.04):
                p.box(DARK, (-0.2925, -0.3955, z), (0.024, 0.021, 0.03))
            for k, z in enumerate((0.45, 0.75) if role == DOOR else (1.3,)):
                _door_rack(p, f"{role}Rack{k + 1}", role, -0.27, 0.23, -0.353, z)
    _slots(p, (("Shelf1", (0, 0.045, 0.46), (0.6, 0.5, 0.27)), ("Shelf2", (0, 0.045, 0.76), (0.6, 0.5, 0.22)),
               ("Shelf3", (0, 0.045, 1.01), (0.6, 0.5, 0.17)), ("Freezer1", (0, 0.045, 1.215), (0.6, 0.5, 0.27)),
               ("Freezer2", (0, 0.045, 1.51), (0.6, 0.5, 0.23))))
    _crisper(p, 0.28, -0.24, 0.134, 0.27, (0.52, 0.48, 0.24))
    _ajar_parts(p, a)
    return p


def fridge_retro(a=0.0):
    """One domed door with a long chrome lever, a waist band and a badge plate (a 1950s fridge)."""
    p = prop("GI_Fridge_01")
    body = rrect(-0.36, 0.36, 0.055, 1.6, 0.04, 0.15, seg=3)
    front = rrect(-0.332, 0.332, 0.06, 1.595, 0.035, 0.14, seg=3)
    hole = rrect(-0.31, 0.31, 0.125, 1.545, 0.03, 0.11, seg=3)
    skin(p, [ring("y", 0.35, inset(body, 0.03)), ring("y", 0.31, body), ring("y", -0.33, body), ring("y", -0.365, front),
             ring("y", -0.365, hole), ring("y", 0.30, hole)], [CREAM] * 4 + [LINER, CREAM, LINER])
    _shelves(p, (0.405, 0.705, 1.005, 1.275), 0.64, 0.55, 0.025)
    legs(p, CHROME, (-0.28, 0.28), (-0.30, 0.28), 0.075, 0.022)
    knuckles(p, CHROME, "z", (0.31, -0.386, 0), (0.18, 1.38), 0.019, (0, 1, 0), 0.022)
    with p.part(DOOR, pivot=(0.31, -0.386, 0.86), axis="z", limit=100, rest=100 * 0.35 * a):
        back = rrect(-0.33, 0.29, 0.085, 1.57, 0.04, 0.13, seg=3)
        face_ring = rrect(-0.36, 0.29, 0.055, 1.6, 0.04, 0.15, seg=3)
        skin(p, [ring("y", -0.367, back), ring("y", -0.405, face_ring), ring("y", -0.425, inset(face_ring, 0.022))], CREAM)
        barrel(p, CREAM, "z", (0.31, -0.386, 0), 0.18, 1.38, 0.019)
        p.box(CREAM, (0.299, -0.386, 0.78), (0.022, 0.036, 1.2))                                   # the web from the door to its hinge
        for z in (1.08, 1.38):
            p.box(CHROME, (-0.27, -0.427, z), (0.03, 0.016, 0.03))
        block(p, CHROME, (-0.292, -0.447, 1.04), (-0.248, -0.433, 1.42), r=0.012)
        block(p, CHROME, (-0.345, -0.437, 0.84), (0.27, -0.424, 0.885), r=0.008, bev=0.003)       # waist band
        slab(p, CHROME, oval(0.04, 1.34, 0.12, 0.05, n=10), "y", -0.436, -0.424, bev=0.004)        # badge plate
        p.box(DARK, (0.04, -0.4365, 1.34), (0.13, 0.004, 0.022))
        for k, z in enumerate((0.4, 0.7, 1.0)):
            _door_rack(p, f"DoorRack{k + 1}", DOOR, -0.25, 0.2, -0.37, z)
    _slots(p, (("Shelf1", (0, 0.045, 0.41), (0.6, 0.5, 0.27)), ("Shelf2", (0, 0.045, 0.71), (0.6, 0.5, 0.27)),
               ("Shelf3", (0, 0.045, 1.01), (0.6, 0.5, 0.22)), ("Freezer1", (0, 0.05, 1.28), (0.55, 0.42, 0.23))))
    _crisper(p, 0.22, -0.24, 0.129, 0.25, (0.4, 0.48, 0.22))
    return p


def _dispenser(p):
    """Ice and water dispenser in the left door: dark recess, lit selector, paddle and drip tray."""
    block(p, BLACK, (-0.33, -0.404, 1.1), (-0.11, -0.396, 1.5), r=0.02, bev=0.002)
    p.box("glow_cyan", (-0.22, -0.405, 1.45), (0.13, 0.004, 0.04))
    p.box(DARK, (-0.22, -0.413, 1.36), (0.11, 0.02, 0.07))
    block(p, STEEL, (-0.32, -0.47, 1.105), (-0.12, -0.402, 1.125), r=0.012, axis="z")


def _french_drawer(p):
    with p.part(DRAWER, pivot=(0, -0.36, 0.381), kind="slide", axis="y", limit=-0.4):
        block(p, STEEL, (-0.45, -0.398, 0.105), (0.45, -0.362, 0.652))
        p.box(LINER, (0, -0.03, 0.15), (0.8, 0.664, 0.02))
        for x in (-0.39, 0.39):
            p.box(LINER, (x, -0.03, 0.34), (0.02, 0.664, 0.38))
        p.box(LINER, (0, 0.29, 0.34), (0.76, 0.02, 0.38))
        block(p, BLACK, (-0.3, -0.433, 0.56), (0.3, -0.415, 0.59), r=0.008)
        for x in (-0.26, 0.26):
            p.box(BLACK, (x, -0.407, 0.575), (0.03, 0.022, 0.022))


def _french_door(p, role, side, x0, x1, dispenser):
    """One of the pair of doors: hinge, slab, bar handle, two racks and, on the left door of one model, the dispenser."""
    edge = x0 + 0.018 if side == "left" else x1 - 0.018
    grip = x1 - 0.05 if side == "left" else x0 + 0.05
    knuckles(p, DARK, "z", (edge, -0.38, 0), (0.674, 1.836), 0.018, (0, 1, 0), 0.02)
    with side_door(p, role, side, edge, -0.38, 1.255, limit=100):
        block(p, STEEL, (max(x0, edge) if side == "left" else x0, -0.398, 0.674), (x1 if side == "left" else edge, -0.362, 1.836), r=0.008)
        barrel(p, STEEL, "z", (edge, -0.38, 0), 0.674, 1.836, 0.018)
        block(p, BLACK, (grip - 0.015, -0.433, 0.85), (grip + 0.015, -0.415, 1.6), r=0.008)
        for z in (0.89, 1.56):
            p.box(BLACK, (grip, -0.406, z), (0.022, 0.022, 0.03))
        if dispenser:
            _dispenser(p)
        rack_x = -0.36 if side == "left" else 0.09
        for k, z in enumerate((0.95, 1.25)):
            _door_rack(p, f"{role}Rack{k + 1}", role, rack_x, rack_x + 0.27, -0.362, z)


def _french(name, dispenser=False, back=None):
    p = prop(name, back)
    for x in (-0.408, 0.408):                                                            # the freezer drawer's runners
        p.box(CHROME, (x, 0.0, 0.32), (0.014, 0.62, 0.02))
    shell(p, STEEL, LINER, rrect(-0.45, 0.45, 0.645, 1.85, 0.008, 0.035), rrect(-0.415, 0.415, 0.665, 1.815, 0.02), -0.36, 0.362, 0.31)
    shell(p, STEEL, LINER, rrect(-0.45, 0.45, 0.095, 0.648, 0.008), rrect(-0.415, 0.415, 0.12, 0.63, 0.02), -0.36, 0.362, 0.31)
    block(p, BLACK, (-0.42, -0.33, 0.0), (0.42, 0.33, 0.1), axis="z")
    _shelves(p, (0.928, 1.228, 1.528), 0.85, 0.565, 0.025)
    for role, side, x0, x1 in (("DoorL", "left", -0.45, -0.002), ("DoorR", "right", 0.002, 0.45)):
        _french_door(p, role, side, x0, x1, dispenser and side == "left")
    _french_drawer(p)
    _slots(p, (("Shelf1", (0, 0.045, 0.93), (0.8, 0.5, 0.27)), ("Shelf2", (0, 0.045, 1.23), (0.8, 0.5, 0.27)),
               ("Shelf3", (0, 0.045, 1.53), (0.8, 0.5, 0.27))))
    _crisper(p, 0.37, -0.24, 0.668, 0.2, (0.7, 0.48, 0.19), sill=0.012)      # the glass stands on the floor, not flush in front of it
    p.slot(DRAWER, (0, -0.03, 0.162), (0.76, 0.62, 0.39), part=DRAWER)
    if dispenser:
        p.slot("DispenserGlass", (-0.22, -0.457, 1.127), (0.12, 0.1, 0.16))
    return p


def fridge_modern(a=0.0):
    p = _french("GI_Fridge_01", back="GI_Fridge_Modern_01")
    hang(p, a)
    return p


def fridge_dispenser(a=0.0):
    p = _french("GI_Fridge_Dispenser_01", dispenser=True)
    hang(p, a)
    return p


# ===== Cooking ====================================================================================================
def _hob(p, x, y, radius):
    disc(p, DARK, (x, y, 0.915), radius, 0.014, n=8, axis="z")
    disc(p, BLACK, (x, y, 0.921), radius * 0.55, 0.012, n=6, axis="z")


def _oven_door(p):
    knuckles(p, DARK, "x", (0, -0.362, 0.075), (-0.29, 0.29), 0.015, (0, 1, 0), 0.017)
    with p.part(DOOR, pivot=(0, -0.362, 0.075), axis="x", limit=90):
        window = rrect(-0.21, 0.21, 0.27, 0.62, 0.035, seg=1)
        barrel(p, WHITE, "x", (0, -0.362, 0.075), -0.29, 0.29, 0.015)
        frame(p, WHITE, rrect(-0.29, 0.29, 0.075, 0.775, 0.008, seg=1), window, "y", -0.377, -0.347)
        frame(p, BLACK, inset(window, -0.022), inset(window, 0.004), "y", -0.381, -0.373, bev=0.003)
        pane(p, "y", -0.362, inset(window, -0.004))
        for x in (-0.22, 0.22):
            p.box(CHROME, (x, -0.382, 0.71), (0.03, 0.018, 0.026))
        disc(p, CHROME, (0, -0.391, 0.71), 0.012, 0.52, n=6, axis="x")


def stove(a=0.0):
    p = prop("GI_Stove_01")
    body = rrect(-0.3, 0.3, 0.05, 0.9, 0.02, seg=1)
    shell(p, WHITE, DARK, body, rrect(-0.25, 0.25, 0.2, 0.73, 0.03, seg=1), -0.345, 0.32, 0.27, bev=0.012)
    for x in (-0.245, -0.08, 0.08, 0.245):
        disc(p, BLACK, (x, -0.362, 0.83), 0.03, 0.036, n=6)
        p.box(CHROME, (x, -0.381, 0.83), (0.009, 0.006, 0.05))
    block(p, BLACK, (-0.295, -0.34, 0.888), (0.295, 0.27, 0.915), r=0.02, bev=0.005, axis="z")
    for x, y, radius in ((-0.14, -0.17, 0.105), (0.14, -0.17, 0.08), (-0.14, 0.11, 0.08), (0.14, 0.11, 0.105)):
        _hob(p, x, y, radius)
    block(p, WHITE, (-0.3, 0.255, 0.87), (0.3, 0.315, 1.1), r=0.025, bev=0.01)          # backsplash
    p.box(BLACK, (0, 0.253, 1.02), (0.22, 0.008, 0.06))                                 # clock
    for x in (-0.243, 0.243):                                                           # the rails the rack runs on
        p.box(CHROME, (x, 0.01, 0.287), (0.016, 0.52, 0.012))
    with p.part("Rack", pivot=(0, 0, 0.3), kind="slide", axis="y", limit=-0.3):
        for x in (-0.232, -0.12, 0.0, 0.12, 0.232):
            p.box(CHROME, (x, 0.0, 0.3), (0.012, 0.52, 0.01))
        for y in (-0.255, 0.255):
            p.box(CHROME, (0, y, 0.3), (0.476, 0.012, 0.012))
    legs(p, DARK, (-0.25, 0.25), (-0.29, 0.26), 0.07)
    _oven_door(p)
    p.slot("Oven", (0, 0, 0.308), (0.46, 0.46, 0.4), part="Rack")
    for side, x in (("L", -0.14), ("R", 0.14)):
        p.slot(f"Burner{side}", (x, -0.17, 0.928), (0.2, 0.2, 0.3))
        p.slot(f"BurnerBack{side}", (x, 0.11, 0.928), (0.2, 0.2, 0.3))
    hang(p, a)
    return p


def microwave(a=0.0):
    p = prop("GI_Microwave_01")
    body = rrect(-0.25, 0.25, 0.015, 0.3, 0.025, seg=1)
    shell(p, WHITE, DARK, body, rrect(-0.23, 0.095, 0.03, 0.27, 0.022, seg=1), -0.2025, 0.1955, 0.155, bev=0.012)
    disc(p, CHROME, (-0.07, -0.02, 0.034), 0.13, 0.012, n=12, axis="z")                   # turntable
    block(p, CHROME, (0.122, -0.215, 0.028), (0.242, -0.199, 0.285), r=0.012, bev=0.004)  # control panel
    p.box(BLACK, (0.182, -0.217, 0.25), (0.09, 0.006, 0.036))
    for col in range(3):
        for row in range(3):
            p.box(DARK, (0.15 + 0.032 * col, -0.217, 0.2 - 0.032 * row), (0.022, 0.008, 0.02))
    p.box(DARK, (0.182, -0.217, 0.075), (0.074, 0.008, 0.038))                            # start
    legs(p, DARK, (-0.21, 0.21), (-0.16, 0.15), 0.025, 0.014)
    knuckles(p, DARK, "z", (-0.237, -0.2163, 0), (0.033, 0.282), 0.012, (0, 1, 0), 0.014)
    with p.part(DOOR, pivot=(-0.237, -0.2163, 0.15), axis="z", limit=-105):
        window = rrect(-0.215, 0.05, 0.062, 0.253, 0.025, seg=1)
        barrel(p, WHITE, "z", (-0.237, -0.2163, 0), 0.033, 0.282, 0.012)
        frame(p, WHITE, rrect(-0.237, 0.116, 0.033, 0.282, 0.008, seg=1), window, "y", -0.228, -0.2045, bev=0.005)
        frame(p, DARK, inset(window, -0.016), inset(window, 0.004), "y", -0.232, -0.222, bev=0.002)
        pane(p, "y", -0.215, inset(window, -0.004))
        for z in (0.075, 0.24):
            p.box(DARK, (0.088, -0.233, z), (0.018, 0.016, 0.018))
        block(p, DARK, (0.077, -0.2425, 0.055), (0.099, -0.236, 0.26), r=0.006, bev=0.002)
    p.slot("Inside", (-0.067, -0.02, 0.041), (0.3, 0.28, 0.2))
    hang(p, a)
    return p


def _toaster_shell(p):
    """The domed body with its two slots cut in: one closed surface, lofted along x."""
    half = [(-0.06, 0.026), (-0.074, 0.05), (-0.077, 0.12), (-0.072, 0.155), (-0.066, 0.175), (-0.056, 0.185)]
    profile = half + [(-y, z) for y, z in reversed(half)]
    xs = (-0.116, -0.074, -0.042, 0.042, 0.074, 0.116)
    bm = bmesh.new()
    rows = [[bm.verts.new((x, y, z)) for y, z in profile] for x in xs]
    colours = {}
    n, lid = len(profile), len(half) - 1
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        slot = i in (1, 3)
        for k in range(n):
            if not (slot and k == lid):
                colours[bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))] = CHROME
        if slot:
            top = [a[lid], a[lid + 1], b[lid + 1], b[lid]]
            floor = [bm.verts.new((v.co.x, v.co.y, 0.065)) for v in top]
            colours[bm.faces.new(floor)] = BLACK
            for k in range(4):
                colours[bm.faces.new((top[k], top[(k + 1) % 4], floor[(k + 1) % 4], floor[k]))] = DARK
    colours[bm.faces.new(rows[0])] = CHROME
    colours[bm.faces.new(rows[-1][::-1])] = CHROME
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _pour(p, list(colours.items()))
    bm.free()


def toaster(a=0.0):
    p = prop("GI_Toaster_01")
    _toaster_shell(p)
    end = rrect(-0.077, 0.077, 0.026, 0.18, 0.02, 0.07, seg=2)
    for x0, x1 in ((-0.132, -0.112), (0.112, 0.132)):
        slab(p, DARK, end, "x", x0, x1, bev=0.008)
    block(p, BLACK, (-0.154, -0.08, 0.01), (0.154, 0.08, 0.034), r=0.025, bev=0.005, axis="z")          # base plate
    legs(p, BLACK, (-0.105, 0.105), (-0.055, 0.055), 0.014, 0.012)
    p.box(BLACK, (0.0, -0.0775, 0.118), (0.224, 0.004, 0.014))                                          # slot line along the front
    disc(p, DARK, (0.062, -0.078, 0.07), 0.026, 0.006, n=8)                                               # browning dial
    p.box(CHROME, (0.062, -0.0815, 0.08), (0.006, 0.003, 0.022))
    p.box(BLACK, (0.1325, -0.018, 0.105), (0.003, 0.016, 0.075))                                        # the lever's track
    with p.part("Lever", pivot=(0.14, 0.0, 0.14), kind="slide", axis="z", limit=-0.05):
        p.box(BLACK, (0.1405, -0.018, 0.135), (0.012, 0.01, 0.008))
        block(p, BLACK, (0.146, -0.075, 0.124), (0.154, 0.02, 0.146), r=0.006, bev=0.002, axis="x")
    for side, x in (("L", -0.058), ("R", 0.058)):
        p.slot(f"Slot{side}", (x, 0, 0.066), (0.03, 0.11, 0.12))
    hang(p, a)
    return p


# ===== Cupboards on the worktop ===================================================================================
def _kitchen_drawer(p, role, zc, height):
    """One drawer of the counter: front, box and a chrome bar pull."""
    x0, x1, floor = -0.585, -0.03, zc - height / 2 + 0.03
    with p.part(role, pivot=(-0.3075, -0.3, zc), kind="slide", axis="y", limit=-0.4):
        block(p, TEAK, (x0, -0.322, zc - height / 2 + 0.003), (x1, -0.302, zc + height / 2 - 0.003), r=0.008, bev=0.004)
        p.box(OAK, (-0.3075, -0.019, floor), (0.515, 0.567, 0.016))
        for x in (x0 + 0.028, x1 - 0.028):
            p.box(OAK, (x, -0.019, floor + 0.06), (0.016, 0.567, 0.12))
        p.box(OAK, (-0.3075, 0.256, floor + 0.06), (0.5, 0.016, 0.12))
        p.box(CHROME, (-0.3075, -0.3475, zc + 0.03), (0.165, 0.015, 0.02))
        for x in (-0.375, -0.24):
            p.box(CHROME, (x, -0.331, zc + 0.03), (0.016, 0.02, 0.014))
    for x in (x0 + 0.028, x1 - 0.028):                                                  # runners under the drawer's sides
        p.box(DARK, (x, -0.02, floor - 0.0125), (0.016, 0.56, 0.008))
    p.slot(role, (-0.3075, -0.045, floor + 0.01), (0.47, 0.47, height * 0.68), part=role)


def counter_kitchen(a=0.0):
    p = prop("GI_Counter_Kitchen_01")
    shell(p, OAK, TEAK, rrect(-0.6, 0.6, 0.0, 0.87, 0.006), rrect(-0.585, 0.585, 0.02, 0.855, 0.006), -0.3, 0.3, 0.27, bev=0.006)
    p.box(OAK, (0, -0.012, 0.44), (0.03, 0.57, 0.84))                                                   # divider
    p.box(OAK, (0.3, 0.02, 0.42), (0.57, 0.52, 0.02))                                                   # cupboard shelf
    block(p, "concrete", (-0.62, -0.32, 0.868), (0.62, 0.32, 0.91), r=0.014, bev=0.008, axis="z")
    for role, zc, height in (("Drawer1", 0.7383, 0.262), ("Drawer2", 0.45, 0.31), ("Drawer3", 0.1617, 0.262)):
        _kitchen_drawer(p, role, zc, height)
    knuckles(p, CHROME, "z", (0.586, -0.316, 0), (0.046, 0.849), 0.014, (0, 1, 0), 0.016)
    with p.part(DOOR, pivot=(0.586, -0.316, 0.45), axis="z", limit=105):
        barrel(p, TEAK, "z", (0.586, -0.316, 0), 0.046, 0.849, 0.014)
        block(p, TEAK, (0.0, -0.33, 0.046), (0.586, -0.302, 0.849), r=0.006)
        p.box(OAK, (0.3, -0.332, 0.45), (0.46, 0.006, 0.68))                                        # raised panel
        block(p, CHROME, (0.035, -0.358, 0.56), (0.053, -0.343, 0.76), r=0.006, bev=0.002)
        for z in (0.575, 0.745):
            p.box(CHROME, (0.044, -0.337, z), (0.014, 0.016, 0.016))
    for name, pos, size in (("Cabinet", (0.3, 0, 0.03), (0.5, 0.5, 0.37)), ("CabinetUpper", (0.3, 0, 0.43), (0.5, 0.5, 0.4)),
                            ("Top", (0, 0, 0.91), (1.1, 0.5, 0.4))):
        p.slot(name, pos, size)
    hang(p, a)
    return p


def bread_box(a=0.0):
    """Enamel bin with a domed roll-top lid and a chrome knob."""
    p = prop("GI_BreadBox_01")
    outline = rrect(-0.2, 0.2, -0.125, 0.125, 0.03)
    inner = rrect(-0.182, 0.182, -0.107, 0.107, 0.022)
    skin(p, [ring("z", 0.0, inset(outline, 0.012)), ring("z", 0.012, outline), ring("z", 0.152, outline), ring("z", 0.152, inner),
             ring("z", 0.018, inner)], [CREAM] * 4 + [LINER, CREAM, LINER])
    p.box(CHROME, (0, -0.1262, 0.075), (0.16, 0.004, 0.022))                                             # badge plate
    knuckles(p, CHROME, "x", (0, 0.113, 0.166), (-0.194, 0.194), 0.012, (0, 0, -1), 0.016, length=0.0055)
    with p.part("Lid", pivot=(0, 0.113, 0.166), axis="x", limit=-100):
        barrel(p, CREAM, "x", (0, 0.113, 0.166), -0.194, 0.194, 0.012)
        profile = [(-0.125, 0.154), (-0.125, 0.19), (-0.1, 0.228), (-0.05, 0.25), (0.03, 0.255), (0.09, 0.24), (0.117, 0.205), (0.113, 0.154)]
        skin(p, [ring("x", x, inset(profile, shrink)) for x, shrink in ((-0.194, 0.008), (-0.184, 0.0), (0.184, 0.0), (0.194, 0.008))], CREAM)
        disc(p, CHROME, (0, -0.127, 0.182), 0.016, 0.02, n=8)
    p.slot("Inside", (0, 0, 0.018), (0.35, 0.2, 0.13))
    hang(p, a)
    return p


def _sink_door(p, role, s):
    """One of the two cupboard doors, hinged on its outer edge (s = -1 left, 1 right)."""
    pivot = (0.586 * s, -0.316, 0)
    knuckles(p, CHROME, "z", pivot, (0.09, 0.81), 0.014, (0, 1, 0), 0.016)
    with p.part(role, pivot=(0.586 * s, -0.316, 0.45), axis="z", limit=105 * s):
        barrel(p, TEAK, "z", pivot, 0.09, 0.81, 0.014)
        block(p, TEAK, (min(0.003 * s, 0.586 * s), -0.33, 0.09), (max(0.003 * s, 0.586 * s), -0.302, 0.81), r=0.006)
        p.box(OAK, (0.295 * s, -0.332, 0.45), (0.45, 0.006, 0.58))                                  # raised panel
        disc(p, CHROME, (0.035 * s, -0.34, 0.7), 0.018, 0.022)


def sink_kitchen():
    """A sink unit: two doors on an open cupboard, a steel bowl let into the worktop and a gooseneck tap."""
    p = prop("GH_Sink_Kitchen_01")
    shell(p, OAK, TEAK, rrect(-0.6, 0.6, 0.07, 0.7, 0.008), rrect(-0.585, 0.585, 0.09, 0.685, 0.006), -0.3, 0.3, 0.27, bev=0.006)
    frame(p, OAK, rrect(-0.6, 0.6, -0.3, 0.3, 0.008, seg=1), rrect(-0.48, 0.08, -0.23, 0.23, 0.05, seg=1), "z", 0.83, 0.699, bev=0.001)   # round the bowl
    block(p, DARK, (-0.57, -0.26, 0.0), (0.57, 0.28, 0.08), r=0.008, axis="z")
    top = rrect(-0.62, 0.62, -0.32, 0.32, 0.015, seg=1)
    bowl = rrect(-0.45, 0.05, -0.2, 0.2, 0.05, seg=1)
    frame(p, "concrete", top, bowl, "z", 0.89, 0.83, bev=0.008)
    skin(p, [ring("z", 0.701, inset(bowl, 0.012)), ring("z", 0.9, inset(bowl, -0.02)), ring("z", 0.9, inset(bowl, 0.012)), ring("z", 0.72, inset(bowl, 0.03))],
         [STEEL, STEEL, STEEL, DARK, DARK])                                                               # an open bowl with a floor
    for role, side in (("DoorL", -1), ("DoorR", 1)):
        _sink_door(p, role, side)
    p.slot("Cabinet", (0.0, 0.0, 0.092), (1.0, 0.46, 0.5))
    for k in range(4):
        p.box(STEEL, (0.18 + 0.1 * k, 0.0, 0.892), (0.035, 0.36, 0.008))                                # drainer ribs
    disc(p, STEEL, (-0.2, 0.25, 0.91), 0.035, 0.05, n=8, axis="z")
    disc(p, STEEL, (-0.2, 0.25, 1.005), 0.016, 0.18, n=6, axis="z")
    block(p, STEEL, (-0.216, 0.08, 1.085), (-0.184, 0.266, 1.12), r=0.01)
    disc(p, STEEL, (-0.2, 0.095, 1.065), 0.013, 0.05, n=6, axis="z")
    p.box(STEEL, (-0.13, 0.25, 0.93), (0.11, 0.022, 0.018))                                             # lever
    disc(p, CHROME, (-0.2, 0.0, 0.7215), 0.03, 0.006, axis="z")
    p.slot("Plug", (-0.2, 0.0, 0.722), (0.06, 0.06, 0.02))
    return p


# ===== Laundry ====================================================================================================
def _round_front(p, colour, body, radius, depth):
    """The laundry cabinet: rounded sides, a round opening and the drum behind it."""
    # one point of the circle for each of the outline's, starting below and to the right as the rounded rectangle does
    turns = [tau * (k / len(body) - 0.21875) for k in range(len(body))]
    mouth = [(radius * cos(t), 0.41 + radius * sin(t)) for t in turns]
    skin(p, [ring("y", 0.333, inset(body, 0.02)), ring("y", 0.31, body), ring("y", -0.33, body), ring("y", -0.34, inset(body, 0.008)),
             ring("y", -0.34, mouth), ring("y", -0.29, inset(mouth, 0.012)), ring("y", depth, mouth)],
         [colour] * 4 + [DARK, DARK, colour, DARK])
    for k in range(3):                                                                  # the drum's three lifters
        angle = tau * (k / 3 + 0.25)
        p.box(CHROME, (0.185 * cos(angle), -0.04, 0.41 + 0.185 * sin(angle)), (0.022, 0.4, 0.022))
    block(p, colour, (-0.3, -0.352, 0.862), (0.3, 0.333, 0.9), r=0.015, bev=0.008, axis="z")             # worktop
    p.box(DARK, (0, -0.338, 0.095), (0.54, 0.008, 0.07))                                                 # toe panel
    legs(p, DARK, (-0.25, 0.25), (-0.29, 0.27), 0.055, 0.025)


def _porthole(p, side):
    """The round door: a fat ring, a chrome trim, a domed see-through window and a grip on the free side."""
    hinge = -0.26 * side
    knuckles(p, CHROME, "z", (hinge, -0.3565, 0), (0.335, 0.485), 0.0145, (0, 1, 0), 0.0165)
    with p.part(DOOR, pivot=(hinge, -0.3565, 0.4), axis="z", limit=-110 * side):
        barrel(p, "paint_white", "z", (hinge, -0.3565, 0), 0.335, 0.485, 0.0145)
        p.box("paint_white", (hinge + 0.014 * side, -0.3565, 0.41), (0.028, 0.027, 0.13))              # the hinge's web to the ring
        frame(p, "paint_white", oval(0, 0.41, 0.245, 0.245, n=12), oval(0, 0.41, 0.165, 0.165, n=12), "y", -0.372, -0.343, bev=0.012)
        frame(p, CHROME, oval(0, 0.41, 0.18, 0.18, n=12), oval(0, 0.41, 0.155, 0.155, n=12), "y", -0.378, -0.366, bev=0.003)
        dome = [ring("y", y, oval(0, 0.41, r, r, n=12)) for y, r in ((-0.368, 0.168), (-0.384, 0.11))]
        for k in range(12):
            corners = [dome[0][k], dome[0][(k + 1) % 12], dome[1][(k + 1) % 12], dome[1][k]]
            facet(p, "clear_glass", corners, (0, -1, 0))
        facet(p, "clear_glass", dome[1], (0, -1, 0))
        block(p, CHROME, (0.182 * side - 0.018, -0.385, 0.355), (0.182 * side + 0.018, -0.366, 0.465), r=0.01)


def _detergent(p):
    """The washer's control fascia, open where the soap drawer slides out of it."""
    fascia = rrect(-0.3, 0.3, 0.7, 0.866, 0.012)
    shell(p, WHITE, DARK, fascia, rrect(-0.265, -0.05, 0.722, 0.828, 0.008), -0.34, 0.333, -0.17, bev=0.008)
    with p.part("Detergent", pivot=(-0.1575, -0.345, 0.775), kind="slide", axis="y", limit=-0.115):
        block(p, "paint_white", (-0.27, -0.352, 0.718), (-0.045, -0.342, 0.832), r=0.008, bev=0.003)
        p.box(DARK, (-0.1575, -0.355, 0.8), (0.11, 0.008, 0.022))
        p.box("paint_white", (-0.1575, -0.263, 0.733), (0.19, 0.16, 0.008))
        for x in (-0.249, -0.066):
            p.box("paint_white", (x, -0.263, 0.758), (0.008, 0.16, 0.042))
        p.box("paint_white", (-0.1575, -0.187, 0.758), (0.175, 0.008, 0.042))
    p.box(DARK, (-0.1575, -0.255, 0.7255), (0.05, 0.168, 0.006))                          # its runner
    p.slot("Detergent", (-0.1575, -0.265, 0.738), (0.17, 0.14, 0.05), part="Detergent")


def washer(a=0.0):
    p = prop("GI_Washer_01")
    _round_front(p, WHITE, rrect(-0.3, 0.3, 0.04, 0.705, 0.03, seg=2), 0.21, 0.19)
    _detergent(p)
    disc(p, CHROME, (0.075, -0.358, 0.775), 0.048, 0.04, n=8)
    p.box(DARK, (0.075, -0.381, 0.795), (0.012, 0.008, 0.04))
    p.box(BLACK, (0.21, -0.342, 0.778), (0.11, 0.008, 0.065))                                           # display
    _porthole(p, 1)
    p.slot("Drum", (0, -0.04, 0.25), (0.2, 0.4, 0.26))
    hang(p, a)
    return p


def dryer(a=0.0):
    """The washer's partner: cream, hinged the other way, two dials, a long display and a lint filter slot."""
    p = prop("GI_Dryer_01")
    _round_front(p, CREAM, rrect(-0.3, 0.3, 0.04, 0.705, 0.03, seg=2), 0.21, 0.19)
    block(p, CREAM, (-0.3, -0.34, 0.7), (0.3, 0.333, 0.866), r=0.012)                                    # control fascia
    p.box(BLACK, (-0.13, -0.342, 0.79), (0.22, 0.008, 0.08))
    p.box("glow_amber", (-0.17, -0.347, 0.79), (0.08, 0.004, 0.028))
    for x in (0.08, 0.21):
        disc(p, BLACK, (x, -0.355, 0.79), 0.036, 0.034, n=8)
        p.box(CHROME, (x, -0.374, 0.806), (0.01, 0.006, 0.032))
    for x in (-0.14, -0.07, 0.0, 0.07, 0.14):
        p.box(CHROME, (x, -0.344, 0.095), (0.022, 0.006, 0.05))                                         # lint grille
    _porthole(p, -1)
    p.slot("Drum", (0, -0.04, 0.25), (0.2, 0.4, 0.26))
    hang(p, a)
    return p
