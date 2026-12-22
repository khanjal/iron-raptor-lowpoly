"""Storage furniture: the classic bedroom set, lockers, safes and cases, shelves and bookcases.
household.py and interactive.py build these.

Blender axes: x right, y back, z up, the front is -y; metres. Pivots, limits and slots are what game code relies on.
"""

import random
from math import cos, pi, sin

import props_lib
from furniture_shapes import hinge_body, hinge_door, lid_hinge, BLACK, BROWN, DARK, GALV, GREEN, GREY, IRON, WHITE, WOOD, ajar, arc, extrude, floor, octagon, pad, tube

SHELF = "Shelf"
BRASS = "gold"
COPPER = "copper"
BOX_HIDE = "leather_brown"
OFFICE_DARK = "office_dark"
GREY_WOOD = "wood_grey"
FLOOR = "Floor"
DRAWER1 = "Drawer1"
INSIDE = "Inside"
BOOK_GREEN = "book_green"
LEATHER = "fabric_brown"
TERRACOTTA = "terracotta"
PAPER = "paper"
RED = "cloth_red"
STORAGE = "storage"
HINGE = "hinge"
BOOK_BLUE = "book_blue"
PLANT = "plant_green"

# ---------------------------------------------------------------- storage

def _dresser_box(p, zf):
    """The open box behind a dresser drawer's front, with its half of each runner."""
    p.box(WOOD, (0, -0.007, zf - 0.005), (1.06, 0.496, 0.012))
    for sx in (-1, 1):
        p.box(WOOD, (sx * 0.536, -0.007, zf + 0.068), (0.016, 0.494, 0.14))
        p.box(GALV, (sx * 0.5455, -0.007, zf + 0.02), (0.003, 0.494, 0.016))
    p.box(WOOD, (0, 0.234, zf + 0.062), (1.058, 0.016, 0.128))


def dresser(p, a=0.0):
    for sx in (-1, 1):
        for y in (-0.205, 0.215):
            props_lib.lathe(p, DARK, [(0.0, 0.028), (0.022, 0.05), (0.044, 0.03)], n=6, cx=sx * 0.555, cy=y)
    p.box(DARK, (0, 0.012, 0.047), (1.20, 0.519, 0.018))                              # bottom board
    for sx in (-1, 1):
        p.box(DARK, (sx * 0.586, 0.012, 0.468), (0.032, 0.52, 0.824))                  # sides
        for y in (-0.24, 0.264):                                                       # reeded corner posts
            p.box(WOOD, (sx * 0.597, y, 0.468), (0.036, 0.036, 0.80))
    p.box(DARK, (0, 0.256, 0.468), (1.14, 0.018, 0.824))                               # back
    for sx in (-1, 1):
        p.box(DARK, (sx * 0.562, -0.238, 0.462), (0.028, 0.022, 0.81))              # stiles behind the drawers' side gaps
    for z in (0.052, 0.867):
        p.box(DARK, (0, -0.234, z), (1.142, 0.03, 0.014))
    for z in (0.305, 0.594):
        p.box(DARK, (0, -0.234, z), (1.142, 0.03, 0.022))                              # rails between the drawers
    pad(p, WOOD, (0, 0.0, 0.901), (1.24, 0.568, 0.038), c=0.02, e=0.012)               # thick overhanging top
    p.box(DARK, (0, 0.0, 0.874), (1.21, 0.535, 0.016))
    pivots = {1: 0.165, 2: 0.45, 3: 0.74}
    spans = {1: (0.060, 0.295), 2: (0.315, 0.585), 3: (0.603, 0.860)}
    floors = {1: 0.070, 2: 0.350, 3: 0.632}
    for k, (z0, z1) in spans.items():
        name = f"Drawer{k}"
        zc, h, zf = (z0 + z1) / 2, z1 - z0, floors[k]
        for sx in (-1, 1):
            p.box(GALV, (sx * 0.5585, 0.012, zf + 0.02), (0.023, 0.474, 0.016))         # the case's runners
        with p.part(name, pivot=(0, -0.25, pivots[k]), kind="slide", axis="y", limit=-0.36, rest=-0.36 * ajar(name) * a):
            extrude(p, DARK, [(-0.566, z0), (0.566, z0), (0.566, z1), (-0.566, z1)], "y", -0.249, -0.268, bevel=0.0)
            extrude(p, WOOD, octagon(0, zc, 1.05, h - 0.07, 0.045), "y", -0.267, -0.279)                   # one long raised panel
            for sx in (-1, 1):
                knob = arc(0, 0, 0.032, 0, 300, 5)
                extrude(p, DARK, [(sx * 0.30 + u, zc + v) for u, v in knob], "y", -0.278, -0.306)
            _dresser_box(p, zf)
        p.slot(name, (0, -0.007, {1: 0.07, 2: 0.36, 3: 0.64}[k]), (1.02, 0.45, {1: 0.1944, 2: 0.1872, 3: 0.2016}[k]), part=name)
    p.slot("Top", (0, 0, 0.92), (1.1, 0.4, 0.4))


# ---------------------------------------------------------------- the classic bedroom set

def _knob(p, colour, x, z, yf, r=0.022):
    """A faceted knob standing on a front face at y = yf."""
    extrude(p, colour, [(x + u, z + v) for u, v in arc(0, 0, r, 0, 300, 5)], "y", yf + 0.002, yf - 0.028)


def _feet(p, colour, w, y0, y1, h=0.05):
    for sx in (-1, 1):
        for y in (y0, y1):
            props_lib.lathe(p, colour, [(0.0, 0.025), (h * 0.5, 0.045), (h, 0.028)], n=6, cx=sx * w, cy=y)


def _case(p, colour, w, y0, y1, z0, z1, t=0.03):
    """An open-fronted case: sides, back, floor and ceiling. w is the outer width, y0 the front edge, y1 the back."""
    mid, d, h = (y0 + y1) / 2, y1 - y0, z1 - z0
    for sx in (-1, 1):
        p.box(colour, (sx * (w - t) / 2, mid, z0 + h / 2), (t, d, h))
    p.box(colour, (0, y1 - 0.01, z0 + h / 2), (w - 2 * t + 0.006, 0.018, h - 0.004))
    for z in (z0 + 0.012, z1 - 0.012):
        p.box(colour, (0, mid - 0.002, z), (w - 2 * t + 0.004, d - 0.008, 0.024))


def _door(p, role, hinge_x, z, y, limit, a):
    """A hinged door part turning at hinge_x over the heights z = (bottom, top), its middle plane at y. Returns the part's context."""
    pivot = (hinge_x, y, (z[0] + z[1]) / 2)
    return p.part(role, pivot=pivot, kind=HINGE, axis="z", limit=limit, rest=limit * ajar(role) * a)


def _leaf(p, colour, inlay, x0, x1, z, y, thick=0.022):
    """A door leaf with a raised panel: the slab x0..x1, z0..z1 about the plane y."""
    z0, z1 = z
    p.box(colour, ((x0 + x1) / 2, y, (z0 + z1) / 2), (x1 - x0, thick, z1 - z0))
    front = y - thick / 2
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    extrude(p, inlay, octagon(cx, cz, (x1 - x0) - 0.09, (z1 - z0) - 0.10, 0.03), "y", front + 0.002, front - 0.01, bevel=0.007)


WARDROBE_FRONT = -0.2766
WARDROBE_HINGES = (0.32, 0.96, 1.60)
DOOR_Z = (0.125, 1.785)                                      # the wardrobe's doors: their pivots sit at mid-height, 0.955


def _hinges(p, x, y, side, heights):
    """The body's knuckles at each height."""
    for z in heights:
        hinge_body(p, GALV, x, y, side, z)


def _leaves(p, x, y, side, heights):
    """The door's knuckles at each height (call inside the door's part)."""
    for z in heights:
        hinge_door(p, GALV, x, y, side, z)


def _lid_hinges(p, colour, line, x, on_lid):
    """A pair of knuckles at -x and x on the hinge line (y, z): the body's (on_lid 0) or the lid's (1)."""
    for at in (-x, x):
        lid_hinge(p, colour, line[0], line[1], at, on_lid)


def _cover_strip(p, colour, y, z):
    """The strip on a left-hand door that covers the gap to its neighbour, so no post stands in the opening.

    It stops just short of the other door's edge, so either door opens alone without touching it."""
    z0, z1 = z
    p.box(colour, (-0.0096, y - 0.0145, (z0 + z1) / 2), (0.0208, 0.008, z1 - z0 - 0.012))


def _wardrobe_case(p, colour, trim):
    _feet(p, trim, 0.44, -0.23, 0.22)
    _case(p, colour, 0.98, -0.2766, 0.275, 0.045, 1.80, t=0.035)
    p.box(trim, (0, -0.2646, 0.099), (0.91, 0.024, 0.05))                                  # the rail under the doors
    pad(p, trim, (0, 0.004, 1.815), (1.0, 0.56, 0.036), c=0.012, e=0.008)
    extrude(p, colour, [(-0.46, 1.832), (0.46, 1.832), (0.34, 1.875), (0.14, 1.90), (-0.14, 1.90), (-0.34, 1.875)], "y", -0.255, -0.215, bevel=0.008)
    p.box(colour, (0, -0.02, 0.585), (0.92, 0.49, 0.022))                                   # the shelf, and the rail over it
    tube(p, trim, [(-0.462, 0.0, 1.72), (0.462, 0.0, 1.72)], 0.014, n=6)


def wardrobe(p, a=0.0):
    _wardrobe_case(p, WOOD, DARK)
    z = DOOR_Z
    for role, side, limit in (("DoorL", -1, -110), ("DoorR", 1, 110)):
        _hinges(p, side * 0.49, WARDROBE_FRONT, side, WARDROBE_HINGES)
        with _door(p, role, side * 0.49, z, WARDROBE_FRONT, limit, a):
            _leaves(p, side * 0.49, WARDROBE_FRONT, side, WARDROBE_HINGES)
            x0, x1 = sorted((side * 0.49, side * 0.001))
            _leaf(p, WOOD, DARK, x0, x1, z, -0.2875)
            _knob(p, BRASS, side * 0.07, 0.96, -0.2985)
            if side < 0:
                _cover_strip(p, DARK, -0.2875, z)
    p.slot("Rail", (0, 0, 0.98), (0.9, 0.4, 0.72))
    p.slot(SHELF, (0, 0, 0.597), (0.9, 0.45, 0.375))
    p.slot(FLOOR, (0, 0, 0.07), (0.9, 0.45, 0.42))


def wardrobe_damaged(p, a=1.0):
    """The same wardrobe, ruined: both doors hanging, a panel kicked in, boards slipped and the crest broken."""
    body, trim = DARK, WOOD                                     # the Damaged theme turns these into rust and weathered grey
    _wardrobe_case(p, body, trim)
    z = DOOR_Z
    for side in (-1, 1):
        _hinges(p, side * 0.49, WARDROBE_FRONT, side, WARDROBE_HINGES)
    with _door(p, "DoorL", -0.49, z, WARDROBE_FRONT, -110, a):
        _leaves(p, -0.49, WARDROBE_FRONT, -1, WARDROBE_HINGES)
        _leaf(p, body, trim, -0.49, -0.001, z, -0.2875)
        _cover_strip(p, trim, -0.2875, z)
        _knob(p, BRASS, -0.07, 0.96, -0.2985)
        p.box(body, (-0.25, -0.307, 0.62), (0.40, 0.012, 0.075), rot=(0, 14, 0))         # a splintered board nailed askew
    with _door(p, "DoorR", 0.49, z, WARDROBE_FRONT, 110, a):
        _leaves(p, 0.49, WARDROBE_FRONT, 1, WARDROBE_HINGES)
        for x0, x1 in ((0.001, 0.11), (0.383, 0.49)):                                   # the panel is gone: only the frame is left
            p.box(body, ((x0 + x1) / 2, -0.2875, 0.935), (x1 - x0, 0.022, 1.70))
        for zc, h in ((0.17, 0.17), (1.72, 0.13), (1.02, 0.09)):
            p.box(body, (0.25, -0.2875, zc), (0.282, 0.022, h))
        p.box(trim, (0.23, -0.2875, 0.50), (0.075, 0.016, 0.56), rot=(0, -17, 0))
    p.box(trim, (-0.10, -0.05, 0.079), (0.10, 0.40, 0.022), rot=(0, 0, 38))               # a board and a fallen shelf slat
    p.box(trim, (0.12, -0.02, 0.605), (0.60, 0.11, 0.02), rot=(0, 4, 6))
    for x, zc, ang in ((-0.495, 1.30, 28), (0.495, 0.55, -34)):
        p.box(trim, (x, 0.02, zc), (0.014, 0.07, 0.44), rot=(ang, 0, 0))
    p.slot("Rail", (0, 0, 0.98), (0.9, 0.4, 0.72))
    p.slot(SHELF, (0, 0, 0.645), (0.9, 0.45, 0.33))
    p.slot(FLOOR, (0, 0, 0.095), (0.9, 0.45, 0.4))


def nightstand(p, a=0.0):
    _feet(p, DARK, 0.19, -0.15, 0.17, h=0.036)
    _case(p, WOOD, 0.45, -0.1975, 0.215, 0.016, 0.555, t=0.028)
    pad(p, WOOD, (0, -0.001, 0.572), (0.48, 0.45, 0.036), c=0.02, e=0.008)
    p.box(DARK, (0, -0.175, 0.337), (0.394, 0.045, 0.025))
    for sx in (-1, 1):
        p.box(GALV, (sx * 0.1855, 0.005, 0.372), (0.023, 0.39, 0.014))                # the case's runners
    with p.part(DRAWER1, pivot=(0, -0.2, 0.435), kind="slide", axis="y", limit=-0.27, rest=-0.27 * ajar(DRAWER1) * a):
        p.box(WOOD, (0, -0.2085, 0.450), (0.3945, 0.022, 0.196))
        extrude(p, DARK, octagon(0, 0.450, 0.31, 0.12, 0.02), "y", -0.218, -0.226, bevel=0.005)
        _knob(p, WOOD, 0, 0.450, -0.226)
        p.box(WOOD, (0, -0.009, 0.356), (0.34, 0.38, 0.012))
        for sx in (-1, 1):
            p.box(WOOD, (sx * 0.162, -0.009, 0.41), (0.016, 0.378, 0.096))
            p.box(GALV, (sx * 0.1718, -0.009, 0.372), (0.0044, 0.378, 0.014))         # the drawer's half of each runner
        p.box(WOOD, (0, 0.173, 0.41), (0.32, 0.016, 0.096))
    _hinges(p, 0.225, -0.1975, 1, (0.10, 0.27))
    with p.part("Door", pivot=(0.225, -0.1975, 0.182), kind=HINGE, axis="z", limit=100, rest=100 * ajar("Door") * a):
        _leaves(p, 0.225, -0.1975, 1, (0.10, 0.27))
        _leaf(p, WOOD, DARK, -0.222, 0.225, (0.041, 0.323), -0.2085)
        _knob(p, WOOD, -0.145, 0.19, -0.222)
    p.slot(DRAWER1, (0, -0.012, 0.363), (0.3, 0.35, 0.16), part=DRAWER1)
    p.slot(SHELF, (0, 0, 0.04), (0.36, 0.3, 0.25))
    p.slot("Top", (0, 0, 0.59), (0.4, 0.35, 0.3))


def cabinet(p, a=0.0):
    """A china cabinet: two panelled doors below, two glazed doors above."""
    p.box(IRON, (0, -0.012, 0.025), (0.74, 0.33, 0.05))                             # iron plinth
    _case(p, WOOD, 0.78, -0.1908, 0.19, 0.035, 1.165, t=0.03)
    pad(p, DARK, (0, -0.012, 1.182), (0.80, 0.41, 0.035), c=0.015, e=0.008)
    p.box(DARK, (0, -0.008, 0.598), (0.73, 0.35, 0.024))
    p.box(WOOD, (0, 0.02, 0.90), (0.73, 0.30, 0.018))
    p.box(WHITE, (0, 0.168, 0.875), (0.70, 0.01, 0.50))                             # the painted back behind the china
    y = -0.2018
    p.box(WOOD, (0, -0.1795, 0.598), (0.718, 0.02, 0.046))                          # the rail between the door pairs
    for role, side, limit, z in (("DoorUL", -1, -105, (0.618, 1.152)), ("DoorUR", 1, 105, (0.618, 1.152)),
                                 ("DoorLL", -1, -105, (0.052, 0.578)), ("DoorLR", 1, 105, (0.052, 0.578))):
        ends = (z[0] + 0.08, z[1] - 0.08)
        _hinges(p, side * 0.39, -0.1908, side, ends)
        with _door(p, role, side * 0.39, z, -0.1908, limit, a):
            _leaves(p, side * 0.39, -0.1908, side, ends)
            x0, x1 = sorted((side * 0.39, side * 0.001))
            if role[4] == "U":
                _glazed(p, x0, x1, z, y)
            else:
                _leaf(p, WOOD, DARK, x0, x1, z, y)
            _knob(p, IRON, side * 0.045, (z[0] + z[1]) / 2, -0.214)
            if side < 0:
                _cover_strip(p, DARK, y, z)
    p.slot("ShelfUpper", (0, 0, 0.611), (0.7, 0.3, 0.27))
    p.slot("ShelfLower", (0, 0, 0.061), (0.7, 0.3, 0.51))
    p.slot("Top", (0, 0, 1.2), (0.7, 0.3, 0.3))


def _glazed(p, x0, x1, z, y):
    """A framed door with a pane and a glazing bar."""
    z0, z1 = z
    cx, cz, w, h = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0
    for sx in (-1, 1):
        p.box(WOOD, (cx + sx * (w - 0.05) / 2, y, cz), (0.05, 0.022, h))
    for zc in (z0 + 0.025, z1 - 0.025):
        p.box(WOOD, (cx, y, zc), (w - 0.096, 0.022, 0.05))
    p.box("clear_glass", (cx, y + 0.004, cz), (w - 0.09, 0.006, h - 0.09))
    p.box(WOOD, (cx, y - 0.004, cz), (w - 0.09, 0.012, 0.018))


def chest(p, a=0.0):
    """A travelling chest with a barrel lid and iron straps."""
    for sy in (-1, 1):
        p.box(WOOD, (0, sy * 0.2375, 0.23), (0.90, 0.025, 0.42))
    for sx in (-1, 1):
        p.box(WOOD, (sx * 0.4375, 0, 0.23), (0.025, 0.45, 0.42))
        for sy in (-1, 1):
            p.box(DARK, (sx * 0.40, sy * 0.205, 0.01), (0.09, 0.08, 0.02))     # inset, under the walls
    p.box(DARK, (0, 0, 0.032), (0.86, 0.46, 0.02))
    for x in (-0.28, 0.28):
        for sy in (-1, 1):
            h = 0.415 if sy < 0 else 0.36                                              # the back straps stop short of the hinged lid
            p.box(IRON, (x, sy * 0.2515, 0.022 + h / 2), (0.055, 0.004, h))
    p.box(IRON, (0, -0.2515, 0.40), (0.09, 0.004, 0.075))
    _lid_hinges(p, IRON, (0.25, 0.44), 0.16, 0)
    with p.part("Lid", pivot=(0, 0.25, 0.44), kind=HINGE, axis="x", limit=-110, rest=-110 * ajar("Lid") * a):
        _lid_hinges(p, IRON, (0.25, 0.44), 0.16, 1)
        arch = [(-0.25, 0.44), (0.25, 0.44), (0.25, 0.49), (0.17, 0.545), (0.06, 0.562), (-0.06, 0.562), (-0.17, 0.545), (-0.25, 0.49)]
        extrude(p, WOOD, arch, "x", -0.449, 0.449)                                # square ends: no wedge of daylight at the hinge edge
        for x in (-0.28, 0.28):
            band = [(min(u * 1.03, 0.252), v + 0.006 if v > 0.45 else v + 0.0008) for u, v in arch]
            extrude(p, IRON, band, "x", x - 0.028, x + 0.028)
        p.box(DARK, (0, -0.2515, 0.468), (0.07, 0.004, 0.05))
    p.slot(INSIDE, (0, 0, 0.04), (0.8, 0.4, 0.38))


# ---------------------------------------------------------------- metal and small storage

def locker(p, a=0.0):
    """A school locker: louvred door, name plate and a lever handle, up on short legs."""
    green = GREEN
    for sx in (-1, 1):
        for y in (-0.22, 0.22):
            p.box(IRON, (sx * 0.175, y, 0.016), (0.035, 0.035, 0.031))
    _case(p, green, 0.40, -0.251, 0.25, 0.03, 1.74, t=0.018)
    extrude(p, green, [(-0.249, 1.738), (0.249, 1.738), (0.249, 1.80), (-0.19, 1.78)], "x", -0.199, 0.199)
    p.box(GALV, (0, 0.01, 1.40), (0.368, 0.44, 0.014))                              # the hat shelf
    p.cyl(GALV, (0, 0.0, 1.30), 0.012, 0.368, n=5, axis="x")                        # the hanging rod under it
    _hinges(p, 0.2, -0.251, 1, (0.20, 0.88, 1.56))
    with p.part("Door", pivot=(0.2, -0.251, 0.885), kind=HINGE, axis="z", limit=110, rest=110 * ajar("Door") * a):
        _leaves(p, 0.2, -0.251, 1, (0.20, 0.88, 1.56))
        p.box(green, (0.0015, -0.262, 0.885), (0.397, 0.022, 1.69))
        for top in (1.62, 0.40):
            for k in range(4):
                p.box(IRON, (0, -0.2737, top - k * 0.045), (0.24, 0.003, 0.018))
        p.box(GALV, (0, -0.2737, 1.30), (0.12, 0.002, 0.06))
        p.box(GALV, (0, -0.2737, 0.13), (0.37, 0.002, 0.15))                       # kick plate
        p.box(GALV, (-0.135, -0.283, 0.92), (0.035, 0.022, 0.15))
        p.box(IRON, (-0.135, -0.299, 0.92), (0.022, 0.018, 0.05))
    p.slot(SHELF, (0, 0, 1.41), (0.32, 0.4, 0.3))
    p.slot(FLOOR, (0, 0, 0.056), (0.32, 0.4, 1.23))


def safe(p, a=0.0):
    """A heavy safe: thick walls, proud hinges, a combination dial and a three-spoke wheel."""
    for sx in (-1, 1):
        for y in (-0.20, 0.20):
            p.cyl(IRON, (sx * 0.19, y, 0.024), 0.035, 0.048, n=6)
    for sx in (-1, 1):
        p.box(IRON, (sx * 0.213, -0.005, 0.32), (0.074, 0.51, 0.56))
    p.box(IRON, (0, -0.005, 0.054), (0.355, 0.508, 0.022))
    p.box(IRON, (0, -0.005, 0.53), (0.355, 0.508, 0.14))
    p.box(IRON, (0, 0.222, 0.26), (0.355, 0.048, 0.40))
    _hinges(p, 0.25, -0.26, 1, (0.17, 0.46))
    with p.part("Door", pivot=(0.25, -0.26, 0.315), kind=HINGE, axis="z", limit=110, rest=110 * ajar("Door") * a):
        _leaves(p, 0.25, -0.26, 1, (0.17, 0.46))
        p.box(IRON, (0.01, -0.275, 0.315), (0.48, 0.030, 0.53))
        extrude(p, GALV, octagon(0, 0.315, 0.43, 0.49, 0.035), "y", -0.290, -0.295)
        extrude(p, GREY, octagon(0, 0.315, 0.38, 0.44, 0.03), "y", -0.294, -0.300, bevel=0.004)
        p.cyl(GALV, (-0.06, -0.309, 0.42), 0.052, 0.024, n=12, axis="y")
        p.cyl(IRON, (-0.06, -0.325, 0.42), 0.022, 0.012, n=8, axis="y")
        for k in range(3):
            ang = pi / 2 + k * 2 * pi / 3
            tube(p, GALV, [(-0.05, -0.318, 0.24), (-0.05 + 0.085 * cos(ang), -0.318, 0.24 + 0.085 * sin(ang))], 0.012, n=5)
        p.cyl(GALV, (-0.05, -0.306, 0.24), 0.026, 0.030, n=8, axis="y")
    p.slot(INSIDE, (0, 0, 0.065), (0.34, 0.34, 0.35))


def suitcase(p, a=0.0):
    """A leather case with mustard corner caps, two straps and a carry handle on the front."""
    leather, cap = BROWN, "fabric_mustard"
    for sy in (-1, 1):
        p.box(leather, (0, sy * 0.19, 0.0705), (0.60, 0.02, 0.139))
    for sx in (-1, 1):
        p.box(leather, (sx * 0.29, 0, 0.0705), (0.02, 0.36, 0.139))
    p.box(leather, (0, 0, 0.01), (0.56, 0.36, 0.018))
    for sx in (-1, 1):
        for sy in (-1, 1):                                  # corner caps: plates on the two outer faces, nothing inside the case
            p.box(cap, (sx * 0.277, sy * 0.2015, 0.028), (0.054, 0.005, 0.056))
            p.box(cap, (sx * 0.3015, sy * 0.1745, 0.028), (0.005, 0.049, 0.056))
        p.box(cap, (sx * 0.15, -0.2012, 0.07), (0.045, 0.003, 0.135))
        p.box(cap, (sx * 0.07, -0.21, 0.11), (0.022, 0.02, 0.022))
    tube(p, cap, [(-0.07, -0.21, 0.11), (-0.045, -0.214, 0.075), (0.045, -0.214, 0.075), (0.07, -0.21, 0.11)], 0.011, n=5)
    _lid_hinges(p, cap, (0.2, 0.14), 0.19, 0)
    with p.part("Lid", pivot=(0, 0.2, 0.14), kind=HINGE, axis="x", limit=-115, rest=-115 * ajar("Lid") * a):
        _lid_hinges(p, cap, (0.2, 0.14), 0.19, 1)
        p.box(leather, (0, 0, 0.1795), (0.60, 0.40, 0.079))
        for sx in (-1, 1):
            p.box(cap, (sx * 0.15, -0.2012, 0.175), (0.045, 0.003, 0.068))
            p.box(cap, (sx * 0.15, 0, 0.2200), (0.045, 0.37, 0.003))
            for sy in (-1, 1):
                p.box(cap, (sx * 0.272, sy * 0.172, 0.196), (0.058, 0.058, 0.052))
    p.slot(INSIDE, (0, 0, 0.02), (0.47, 0.29, 0.12))


def medicine_cabinet(p, a=0.0):
    """A bathroom cabinet: white case, mirrored door with a small cross above the glass."""
    _case(p, WHITE, 0.40, -0.0695, 0.07, -0.275, 0.262, t=0.018)
    pad(p, WHITE, (0, 0.0, 0.263), (0.40, 0.145, 0.024), c=0.01, e=0.006)
    for z in (-0.072, 0.098):
        p.box(GREY, (0, 0.006, z), (0.3665, 0.11, 0.012))
    _hinges(p, -0.2, -0.0695, -1, (-0.18, 0.16))
    with p.part("Door", pivot=(-0.2, -0.0695, 0.0), kind=HINGE, axis="z", limit=-110, rest=-110 * ajar("Door") * a):
        _leaves(p, -0.2, -0.0695, -1, (-0.18, 0.16))
        p.box(WHITE, (-0.0015, -0.0795, -0.008), (0.397, 0.02, 0.51))
        extrude(p, "glass", octagon(0, -0.035, 0.31, 0.38, 0.04), "y", -0.088, -0.097, bevel=0.006)      # the mirror
        for w, h, y in ((0.07, 0.022, -0.0901), (0.022, 0.07, -0.0904)):               # printed flat on the door
            p.box(RED, (0, y, 0.205), (w, 0.002, h))
        _knob(p, GREY, 0.165, -0.06, -0.095, r=0.016)
    p.slot("ShelfLow", (0, 0, -0.06), (0.34, 0.1, 0.15))
    p.slot("ShelfHigh", (0, 0, 0.11), (0.34, 0.1, 0.125))


# ---------------------------------------------------------------- shelves and bookcases

def _book_row(p, rng, x0, x1, z, clear, colours, gap=0.0, tall=(0.62, 0.9), thick=(0.035, 0.07), slump=True):
    """Books standing from x0 to x1 on a shelf at z, the last one slumped against its neighbour."""
    x = x0
    while x < x1 - thick[0]:
        w = min(rng.uniform(*thick), x1 - x)  # NOSONAR  seeded layout, not security
        h = clear * rng.uniform(*tall)  # NOSONAR
        colour = rng.choice(colours)  # NOSONAR
        depth = rng.uniform(0.17, 0.22)  # NOSONAR
        p.box(colour, (x + w / 2, 0.135 - depth / 2, z + h / 2), (w - 0.004, depth, h))
        x += w + (gap if rng.random() < 0.2 else 0.0)  # NOSONAR
    if slump and x1 < 0.3:
        h = clear * 0.7
        p.box(colours[0], (x1 + 0.075, 0.04, z + h * 0.475), (0.045, 0.18, h), rot=(0, -24, 0))


SHELF_Z = (0.10, 0.52, 0.94, 1.36)


def _bookcase_shell(p):
    """The frame the four bookcases share: plinth, sides, boards, back and a crown."""
    pad(p, DARK, (0, 0.0, 0.04), (0.84, 0.30, 0.08), c=0.008, e=0)
    for sx in (-1, 1):
        p.box(DARK, (sx * 0.395, 0.005, 0.90), (0.04, 0.28, 1.66))
    p.box(DARK, (0, 0.135, 0.90), (0.76, 0.016, 1.66))
    for z in SHELF_Z:
        p.box(DARK, (0, -0.002, z - 0.012), (0.755, 0.262, 0.024))
    pad(p, DARK, (0, 0.0, 1.75), (0.84, 0.30, 0.05), c=0.008, e=0.01)
    p.box(DARK, (0, 0.0, 1.787), (0.80, 0.27, 0.026))


def bookcase_02(p):
    """Novels: full upright rows."""
    rng = random.Random(22)  # NOSONAR
    _bookcase_shell(p)
    colours = ["book_red", "cream", BOOK_GREEN, "fabric_mustard"] * 3 + [BOOK_BLUE, PAPER]
    for i, z in enumerate(SHELF_Z):
        _book_row(p, rng, -0.372, (0.372, 0.22, 0.372, 0.18)[i], z, 0.37, colours, gap=0.02)


def bookcase_03(p):
    """A sparse case: a few books, a vase, a box and a stack."""
    rng = random.Random(33)  # NOSONAR
    _bookcase_shell(p)
    colours = [BOOK_GREEN, LEATHER, TERRACOTTA, PAPER]
    for z, x0, x1 in ((SHELF_Z[0], -0.36, 0.02), (SHELF_Z[1], 0.0, 0.33), (SHELF_Z[2], -0.36, -0.08), (SHELF_Z[3], 0.05, 0.36)):
        _book_row(p, rng, x0, x1, z, 0.36, colours, thick=(0.05, 0.08))
    props_lib.lathe(p, COPPER, [(0.0, 0.05), (0.07, 0.085), (0.15, 0.06), (0.21, 0.028), (0.24, 0.045)], n=8, cx=-0.2, cy=0.02, z0=SHELF_Z[1])
    for k, colour in enumerate((PAPER, BOOK_GREEN, LEATHER)):
        p.box(colour, (0.19 + 0.012 * k, 0.02, SHELF_Z[2] + 0.023 + k * 0.046), (0.24 - k * 0.03, 0.18, 0.046), rot=(0, 0, 7 * k - 6))
    pad(p, BOX_HIDE, (-0.19, 0.02, SHELF_Z[3] + 0.075), (0.24, 0.20, 0.15), c=0.02, e=0.008)
    props_lib.ball(p, COPPER, (0.22, 0.01, SHELF_Z[0] + 0.078), 0.08, n=8, rings=3)


def bookcase_04(p):
    """Office binders: wide spines in sober colours, each with a label."""
    rng = random.Random(44)  # NOSONAR
    _bookcase_shell(p)
    colours = ["black", "fabric_grey", "navy", LEATHER]
    for i, z in enumerate(SHELF_Z):
        x, end = -0.37, (0.37, 0.37, 0.14, 0.37)[i]
        while x < end - 0.06:
            w = rng.uniform(0.062, 0.085)  # NOSONAR
            h = rng.uniform(0.30, 0.33)  # NOSONAR
            colour = rng.choice(colours)  # NOSONAR
            p.box(colour, (x + w / 2, 0.03, z + h / 2), (w - 0.006, 0.21, h))
            if rng.random() < 0.7:  # NOSONAR
                p.box("fabric_grey", (x + w / 2, -0.0757, z + h * 0.66), (w * 0.55, 0.002, 0.08))
            x += w
    p.box("navy", (0.26, 0.02, SHELF_Z[2] + 0.06), (0.19, 0.21, 0.12))


def bookcase_05(p):
    """A children's case: short bright picture books, blocks and a ball."""
    rng = random.Random(55)  # NOSONAR
    _bookcase_shell(p)
    colours = ["pink", "paint_yellow", BOOK_BLUE, RED] * 3 + ["fabric_blue", "fabric_green"]
    for z, x0, x1 in ((SHELF_Z[0], -0.37, 0.14), (SHELF_Z[1], -0.12, 0.37), (SHELF_Z[2], -0.37, 0.10), (SHELF_Z[3], -0.37, -0.02)):
        _book_row(p, rng, x0, x1, z, 0.35, colours, tall=(0.55, 0.85), thick=(0.04, 0.07), slump=False)
    props_lib.ball(p, "tile_blue", (0.27, 0.0, SHELF_Z[0] + 0.095), 0.095, n=8, rings=3)
    for x, z, colour in ((-0.30, SHELF_Z[1] + 0.05, "basket_orange"), (-0.20, SHELF_Z[1] + 0.05, "apple_green"), (-0.25, SHELF_Z[1] + 0.15, "wing_blue"),
                         (0.22, SHELF_Z[2] + 0.05, "berry_red")):
        p.box(colour, (x, -0.02, z), (0.096, 0.096, 0.10))
    pad(p, "tile_green", (0.17, 0.0, SHELF_Z[3] + 0.11), (0.20, 0.17, 0.22), c=0.05, e=0.04)


def bookcase_modern(p):
    """Offset cubes in a black steel frame on a low base, a few boxes and books in them."""
    rng = random.Random(66)  # NOSONAR
    for sx in (-1, 1):
        for y in (-0.13, 0.13):
            tube(p, GREY_WOOD, [(sx * 0.57, y + y * 0.15, 0.0), (sx * 0.54, y, 0.16)], 0.02, n=6, radii=[0.014, 0.026])
    boards = (0.17, 0.61, 1.07, 1.53)
    for z in boards:
        p.box(BLACK, (0, 0.0, z), (1.23, 0.34, 0.03))
    uprights = (((-0.60, -0.05, 0.60), (0.17, 0.61)), ((-0.60, 0.12, 0.60), (0.61, 1.07)), ((-0.60, -0.22, 0.60), (1.07, 1.53)))
    for xs, (z0, z1) in uprights:
        for x in xs:
            p.box(BLACK, (x, 0.005, (z0 + z1) / 2), (0.03, 0.31, z1 - z0 - 0.028))
    for x, z, w in ((-0.33, 0.61, 0.48), (0.36, 1.07, 0.42)):
        p.box(OFFICE_DARK, (x, 0.155, z - 0.23), (w, 0.016, 0.43))
    pad(p, "enamel_white", (0.26, 0.0, 0.335), (0.34, 0.27, 0.30), c=0.02, e=0.008)
    pad(p, "grey_suit", (-0.40, 0.0, 0.73), (0.30, 0.26, 0.21), c=0.02, e=0.008)
    pad(p, "porcelain", (0.0, 0.0, 1.205), (0.16, 0.20, 0.24), c=0.04, e=0.02)
    props_lib.ball(p, COPPER, (-0.42, 0.0, 1.183), 0.098, n=8, rings=3)
    tone = [WHITE, GREY, WOOD]
    for x0, x1, z in ((-0.50, -0.16, 0.185), (0.18, 0.50, 0.625), (0.24, 0.56, 1.085)):
        _book_row(p, rng, x0, x1, z, 0.36, tone, slump=False)
    floor(p)                                                     # the splayed legs' ends, flat on the ground


def jar_shelf(p):
    """A wall rack: two boards between shaped ends, a rail in front of each and jars of preserves on them."""
    for sx in (-1, 1):
        side = [(0.15, -0.35), (0.15, 0.50), (0.07, 0.50), (0.07, 0.34), (-0.01, 0.27), (-0.01, -0.20), (0.07, -0.35)]
        extrude(p, WOOD, side, "x", sx * 0.425, sx * 0.452, bevel=0.005)
    for z in (-0.22, 0.17):
        p.box(WOOD, (0, 0.07, z), (0.86, 0.15, 0.025))
        tube(p, DARK, [(-0.43, -0.0, z + 0.075), (0.43, -0.0, z + 0.075)], 0.009, n=5)
    p.box(DARK, (0, 0.142, 0.41), (0.855, 0.016, 0.06))
    jars = [(-0.32, -0.2075, 0.062, 0.17, RED), (-0.16, -0.2075, 0.055, 0.21, PLANT), (0.01, -0.2075, 0.07, 0.15, WOOD),
            (0.19, -0.2075, 0.055, 0.19, RED), (0.33, -0.2075, 0.058, 0.16, PLANT), (-0.30, 0.1825, 0.055, 0.20, PLANT),
            (-0.13, 0.1825, 0.066, 0.15, RED), (0.06, 0.1825, 0.05, 0.24, WOOD), (0.22, 0.1825, 0.062, 0.17, RED)]
    for x, z, r, h, colour in jars:
        props_lib.lathe(p, colour, [(0.0, r * 0.88), (0.014, r), (h * 0.76, r), (h * 0.86, r * 0.7)], n=8, cx=x, cy=0.075, z0=z)
        props_lib.lathe(p, GALV, [(h * 0.855, r * 0.74), (h, r * 0.74)], n=8, cx=x, cy=0.075, z0=z)
    floor_z = 0.5285
    p.box(DARK, (0, 0.11, floor_z - 0.014), (0.90, 0.08, 0.028))


def shelf_wall_01(p):
    """A plain pine plank on iron brackets whose straps wrap over its top and curl down the front."""
    pad(p, WOOD, (0, 0, 0.0), (1.0, 0.22, 0.03), c=0.008, e=0.004)
    for x in (-0.36, 0.36):
        p.box(IRON, (x, 0.103, -0.07), (0.05, 0.012, 0.16))
        p.box(IRON, (x, -0.001, 0.0165), (0.045, 0.222, 0.005))
        p.box(IRON, (x, -0.113, -0.009), (0.045, 0.006, 0.056))
        p.cyl(IRON, (x, -0.113, -0.042), 0.022, 0.008, n=8, axis="y")
        p.box(IRON, (x, 0.01, -0.0185), (0.04, 0.19, 0.009))
        tube(p, IRON, [(x, 0.10, -0.145), (x, 0.045, -0.12), (x, 0.0, -0.065), (x, -0.085, -0.022)], 0.011, n=4)


def shelf_wall_02(p):
    """A dark board on black pipe brackets that come up in front of it and carry a guard rail."""
    pad(p, DARK, (0, 0.01, -0.0015), (1.0, 0.17, 0.039), c=0.006, e=0.004)
    for x in (-0.38, 0.38):
        p.cyl(BLACK, (x, 0.104, -0.072), 0.034, 0.012, n=8, axis="y")
        tube(p, BLACK, [(x, 0.10, -0.072), (x, 0.03, -0.040), (x, -0.089, -0.036), (x, -0.092, 0.05)], 0.015, n=6)
        p.cyl(BLACK, (x, -0.092, 0.056), 0.024, 0.016, n=8)
        p.cyl(BLACK, (x, 0.03, -0.028), 0.028, 0.016, n=8)
    tube(p, BLACK, [(-0.47, -0.092, 0.045), (0.47, -0.092, 0.045)], 0.011, n=6)
    for x in (-0.485, 0.485):
        p.cyl(BLACK, (x, -0.092, 0.045), 0.019, 0.03, n=8, axis="x")


def shelf_wall_03(p):
    """A white floating box shelf: three open cubbies against a dark back."""
    for z in (-0.045, 0.045):
        pad(p, WHITE, (0, 0.0, z), (1.0, 0.22, 0.022), c=0.004, e=0.002)
    for x in (-0.489, -0.165, 0.165, 0.489):
        p.box(WHITE, (x, 0.0, 0.0), (0.022, 0.214, 0.072))
    p.box(DARK, (0, 0.098, 0.0), (0.962, 0.012, 0.07))


def shelf_wall_04(p):
    """A weathered picture ledge: a tall back board, a raised front lip with a galvanised rail and end plates."""
    p.box(GREY_WOOD, (0, -0.001, -0.02), (0.974, 0.204, 0.022))
    pad(p, GREY_WOOD, (0, 0.097, 0.045), (0.977, 0.024, 0.15), c=0.006, e=0)
    p.box(GREY_WOOD, (0, -0.099, 0.004), (0.98, 0.022, 0.052))
    tube(p, GALV, [(-0.485, -0.099, 0.046), (0.485, -0.099, 0.046)], 0.007, n=5)
    for x in (-0.30, 0.0, 0.30):
        p.box(GALV, (x, -0.099, 0.036), (0.014, 0.014, 0.018))
    for x in (-0.492, 0.492):
        extrude(p, GALV, [(-0.112, -0.033), (0.111, -0.033), (0.111, 0.11), (0.075, 0.11), (-0.112, 0.052)], "x", x - 0.008, x + 0.008)


def shelf_wall_05(p):
    """A thick slab on scalloped wooden brackets, stained red-brown, with a scalloped apron along the front."""
    pad(p, WOOD, (0, 0, -0.012), (1.0, 0.218, 0.05), c=0.012, e=0.006)
    bracket = [(0.109, -0.035), (-0.085, -0.035), (-0.082, -0.06), (-0.045, -0.058), (-0.035, -0.092), (0.012, -0.088),
               (0.025, -0.125), (0.07, -0.122), (0.082, -0.156), (0.109, -0.156)]
    for x in (-0.37, 0.37):
        extrude(p, "rust", bracket, "x", x - 0.027, x + 0.027, bevel=0.004)
    apron = [(-0.342, -0.035), (0.342, -0.035)]
    for k in range(6):                                                              # six scallops hang between the brackets
        x = 0.342 - k * 0.114
        apron += [(x, -0.052), (x - 0.03, -0.072), (x - 0.057, -0.078), (x - 0.084, -0.072)]
    apron.append((-0.342, -0.052))
    extrude(p, "rust", apron, "y", -0.088, -0.072)


HOUSEHOLD = [(STORAGE, "Bookcase_02", "GH_Bookcase_02", bookcase_02), (STORAGE, "Bookcase_03", "GH_Bookcase_03", bookcase_03),
             (STORAGE, "Bookcase_04", "GH_Bookcase_04", bookcase_04), (STORAGE, "Bookcase_05", "GH_Bookcase_05", bookcase_05),
             (STORAGE, "Shelf_Wall", "GH_Shelf_Wall_01", shelf_wall_01), (STORAGE, "Shelf_Wall_02", "GH_Shelf_Wall_02", shelf_wall_02),
             (STORAGE, "Shelf_Wall_03", "GH_Shelf_Wall_03", shelf_wall_03), (STORAGE, "Shelf_Wall_04", "GH_Shelf_Wall_04", shelf_wall_04),
             (STORAGE, "Shelf_Wall_05", "GH_Shelf_Wall_05", shelf_wall_05), ("kitchen", "JarShelf", "GH_JarShelf_01", jar_shelf)]
INTERACTIVE = [("Wardrobe", "GI_Wardrobe_01", wardrobe), ("Dresser", "GI_Dresser_01", dresser), ("Nightstand", "GI_Nightstand_01", nightstand),
               ("Cabinet", "GI_Cabinet_01", cabinet), ("Locker", "GI_Locker_01", locker), ("Safe", "GI_Safe_01", safe), ("Chest", "GI_Chest_01", chest),
               ("Suitcase", "GI_Suitcase_01", suitcase), ("MedicineCabinet", "GI_MedicineCabinet_01", medicine_cabinet)]
