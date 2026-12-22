"""The cooking side of the roadside diner's kitchen: griddle, fryer, range hood, range, toaster, waffle iron and ticket rail. Fronts
face -Y, origin mid-base (wall pieces: mount's middle, back at y = 0), working height 0.9. Brief: docs/assets/briefs/roadside.md
(F). The shared shapes and the other seven models are in road_kitchen_cold.py.

Each function's docstring lists its parts (size, place, what carries them) and its paint sections (swatch -> name).
"""

from math import cos, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import appliance_kit as kit
import fresh_lib as lib
import road_kitchen_cold as cold
import road_lib as road
from road_kitchen_cold import BLACK, CHROME, DARK, PAPER, STEEL, bar_handle, box, grid, heap, leg, plates, rod, thin
from road_tableware import SINK, turn

OIL = "golden"


def _knob(p, x, y, z, radius=0.022):
    """A black knob on a face looking towards -Y at y, with a light pointer cut into its end."""
    kit.disc(p, BLACK, (x, y - 0.012, z), radius, 0.025, n=10)
    road.card(p, BLACK, road.circle(x, z, radius * 0.8, 10), [(PAPER, road.rect(x - 0.003, z, x + 0.003, z + radius * 0.7))],
              road.face_front(y - 0.0252), road.FRONT, (0, 0.002, 0))


# ===== Griddle =====================================================================================================
def _egg(p, x, y, z):
    white = [(x + 0.052 * cos(tau * k / 10) * (1 + 0.18 * sin(3 * k + x * 9)),
              y + 0.047 * sin(tau * k / 10) * (1 + 0.18 * cos(2 * k + y * 9))) for k in range(10)]
    kit.slab(p, "egg_white", white, "z", z, z + 0.007, bev=0.003)
    turn(p, "paint_yellow", [(0.0065, 0.02), (0.013, 0.019), (0.019, 0.012), (0.021, 0.004)], (x + 0.005, y - 0.004), n=10, z=z)


def _bacon(p, x, y0, y1, z, phase):
    for off, wide, colour in ((-0.014, 0.012, "meat_red"), (-0.0023, 0.0075, "cream"), (0.005, 0.01, "rust_dark")):
        rings = []
        for i in range(7):
            y = y0 + (y1 - y0) * i / 6
            low = z + 0.003 * (1 - cos(i * pi * 0.8 + phase))
            rings.append(kit.ring("y", y, [(x + off, low), (x + off + wide, low), (x + off + wide, low + 0.006), (x + off, low + 0.006)]))
        kit.skin(p, rings, colour)


def _griddle_food(p, z):
    """Burger patties, eggs, sliced onion, bacon and a turner, all lying on the plate."""
    for x, y in ((-0.33, -0.17), (-0.2, -0.17), (-0.33, -0.02), (-0.2, -0.02), (-0.33, 0.13)):
        turn(p, "brown_coat", [(0, 0.052), (0.008, 0.058), (0.017, 0.054), (0.02, 0.035)], (x, y), n=10, z=z)
    for x, y in ((-0.03, -0.15), (0.085, -0.1), (-0.02, 0.0)):
        _egg(p, x, y, z)
    for i in range(12):
        cx, cy = 0.02 + 0.045 * (i % 4) - 0.02 * (i // 4 % 2), 0.11 + 0.035 * (i // 4)
        arc = [(cx + 0.028 * cos(i + 0.8 * k), cy + 0.028 * sin(i + 0.8 * k), z + 0.0028) for k in range(4)]
        lib.sweep(p, "cream" if i % 3 else "dough", arc, 0.0055, n=4)
    for i in range(3):
        _bacon(p, 0.23 + 0.05 * i, -0.21, -0.02, z, i * 1.3)
    box(p, "fur_grey", (0.3, 0.05, z - SINK), (0.4, 0.16, z + 0.006), r=0.012, bev=0.002)
    lib.sweep(p, "fur_grey", [(0.35, 0.15, z + 0.004), (0.355, 0.19, z + 0.025), (0.36, 0.22, z + 0.028)], 0.006, n=4)
    rod(p, BLACK, (0.359, 0.215, z + 0.028), (0.375, 0.32, z + 0.028), 0.014, n=8)


def _grease_drawer(p):
    """The grease tray behind its front, on two runners."""
    for x in (-0.1, 0.1):
        thin(p, STEEL, (x - 0.008, -0.359, 0.7236), (x + 0.008, -0.04, 0.73))
    with p.part("Drawer", pivot=(0.0, -0.36, 0.755), kind="slide", axis="y", limit=-0.22):
        box(p, STEEL, (-0.137, -0.378, 0.718), (0.137, -0.3601, 0.797), r=0.006, axis="y")
        thin(p, "office_dark", (-0.123, -0.361, 0.7299), (0.123, -0.05, 0.737))
        for x0, x1 in ((-0.123, -0.117), (0.117, 0.123)):
            thin(p, "office_dark", (x0, -0.361, 0.736), (x1, -0.05, 0.775))
        thin(p, "office_dark", (-0.118, -0.056, 0.736), (0.118, -0.05, 0.775))
        thin(p, "dark_brown", (-0.118, -0.355, 0.736), (0.118, -0.055, 0.748))
        bar_handle(p, BLACK, (-0.07, -0.402, 0.772), (0.07, -0.402, 0.772), (0, 0.025, 0), 0.008)


def griddle():
    """A flat-top griddle 0.95 x 0.75 on its stand. Four legs and a shelf; a case with three knobs, a lamp and the grease Drawer in
    the front; the dark plate at 0.9 with a grease gutter and hole in front of it; a splash guard round the back and sides; food
    cooking on the plate.

    Paint sections: metal_galv -> Case and guard; office_grey -> Legs; siding_grey -> Stand shelf; fur_grey -> Turner;
    metal_dark -> Plate; office_dark -> Grease tray; grey_suit -> Grease gutter; black -> Knobs and handles; paper -> Knob
    pointers; glow_red -> Lamp; brown_coat -> Patties; egg_white -> Egg whites; paint_yellow -> Yolks; cream, dough -> Onion;
    meat_red -> Bacon; rust_dark -> Bacon edges; dark_brown -> Grease; porcelain -> Plate stack
    """
    p = kit.prop("RS_Griddle_01")
    for x in (-0.43, 0.43):
        for y in (-0.3, 0.32):
            leg(p, CHROME, x, y, 0.705)
    box(p, "siding_grey", (-0.45, -0.32, 0.22), (0.45, 0.34, 0.245), r=0.012)
    plates(p, (-0.2, 0.0), 0.245 - SINK, 4, r=0.12)
    kit.shell(p, STEEL, DARK, kit.rrect(-0.475, 0.475, 0.7, 0.87, 0.012, seg=2), kit.rrect(-0.13, 0.13, 0.724, 0.79, 0.004, seg=2), -0.36, 0.375,
              -0.03, bev=0.008)
    for x in (-0.38, -0.24, 0.24):
        _knob(p, x, -0.36, 0.768, 0.028)
    road.card(p, STEEL, road.circle(0.37, 0.77, 0.022, 10), [("glow_red", road.circle(0.37, 0.77, 0.012, 8))],
              road.face_front(-0.3606), road.FRONT, (0, 0.003, 0))
    box(p, DARK, (-0.456, -0.3, 0.8695), (0.456, 0.352, 0.9), r=0.004)
    kit.painted(p, "grey_suit", road.rect(-0.455, -0.342, 0.455, -0.299), [(BLACK, road.circle(0.27, -0.32, 0.016, 10))],
                lambda u, v: (u, v, 0.8712), (0, 0, 1), depth=(0, 0, -0.002))
    box(p, STEEL, (-0.475, -0.36, 0.869), (0.475, -0.34, 0.888), r=0.004, axis="x")
    wall = [(-0.34, 0.869), (0.375, 0.869), (0.375, 1.0), (0.18, 1.0), (-0.34, 0.915)]
    for x0, x1 in ((-0.475, -0.454), (0.454, 0.475)):
        kit.skin(p, [kit.ring("x", at, wall) for at in (x0, x1)], STEEL)
    box(p, STEEL, (-0.456, 0.35, 0.869), (0.456, 0.374, 0.999), r=0.003, axis="y")
    _griddle_food(p, 0.9 - SINK)
    _grease_drawer(p)
    p.trait("power")
    return p


# ===== Deep fryer ==================================================================================================
def _basket(p, role, cx):
    """A wire basket of fries: it hangs by a hook on the back rail, drained above the oil, with a grip out over the front."""
    x0, x1, y0, y1, low, top = cx - 0.066, cx + 0.066, -0.27, 0.1, 0.845, 0.945
    with p.part(role, pivot=(cx, 0.31, 1.05), kind="slide", axis="z", limit=0.2):
        for i in range(5):
            x = x0 + (x1 - x0) * i / 4
            lib.sweep(p, "fur_grey", [(x, y0, top), (x, y0, low), (x, y1, low), (x, y1, top)], 0.003, n=4)
        for i in range(1, 6):
            y = y0 + (y1 - y0) * i / 6
            lib.sweep(p, "fur_grey", [(x0, y, top), (x0, y, low), (x1, y, low), (x1, y, top)], 0.003, n=4)
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            rod(p, "fur_grey", (a[0], a[1], top), (b[0], b[1], top), 0.006)
        box(p, "banana_yellow", (x0 + 0.008, y0 + 0.012, low - SINK), (x1 - 0.008, y1 - 0.012, low + 0.038), r=0.02, bev=0.01)
        for i in range(34):
            x = cx - 0.043 + 0.0172 * (i % 6)
            y = y0 + 0.05 + 0.04 * (i % 8) - 0.004 * (i // 8)
            z = low + 0.027 + 0.004 * (i // 12)
            dx, dy = 0.03 * sin(i * 2.1), 0.035 * cos(i * 1.3)
            rod(p, "banana_yellow", (x - dx / 2, y - dy / 2, z), (x + dx / 2, y + dy / 2, z + 0.024 + 0.014 * (i % 3)), 0.0068)
        lib.sweep(p, "fur_grey", [(cx, y1, top), (cx, 0.2, 1.076), (cx, 0.288, 1.0775)], 0.0065, n=5)
        thin(p, "fur_grey", (cx - 0.008, 0.284, 1.0699), (cx + 0.008, 0.331, 1.078))
        thin(p, "fur_grey", (cx - 0.0078, 0.323, 1.035), (cx + 0.0078, 0.3312, 1.0702))
        lib.sweep(p, "fur_grey", [(cx, y0, top), (cx, -0.32, 0.975), (cx, -0.35, 0.985)], 0.0065, n=5)
        rod(p, BLACK, (cx, -0.343, 0.983), (cx, -0.45, 1.01), 0.015, n=8)


def _fryer_cupboard(p):
    """What shows behind the door: the drain pipe down from the tank with its valve and spout, and the square oil pan under it."""
    rod(p, "siding_grey", (0.0, -0.2, 0.665), (0.0, -0.2, 0.34), 0.026, n=8)
    box(p, "siding_grey", (-0.045, -0.235, 0.42), (0.045, -0.165, 0.49), r=0.012)
    rod(p, "label_red", (0.0, -0.23, 0.455), (0.0, -0.3, 0.455), 0.011, n=6)
    rod(p, "label_red", (-0.055, -0.3, 0.455), (0.055, -0.3, 0.455), 0.013, n=8)
    cold.tub(p, "hair_grey", -0.135, 0.135, -0.33, -0.06, 0.155 - SINK, 0.13, wall=0.012)
    pivot = (-0.172, -0.374, 0.385)
    cold.hinges(p, pivot, 0.152, 0.618, 0.013)
    with kit.side_door(p, "Door", "left", -0.172, -0.374, 0.385):
        kit.barrel(p, CHROME, "z", pivot, 0.151, 0.619, 0.013)
        box(p, STEEL, (-0.172, -0.387, 0.152), (0.172, -0.3603, 0.618), r=0.006, axis="y")
        bar_handle(p, BLACK, (0.11, -0.418, 0.36), (0.11, -0.418, 0.54), (0, 0.032, 0), 0.01)


def fryer():
    """A two-well fryer 0.4 x 0.8. Four legs, a cupboard with Door, drain and filter pan, the tank above with two open wells of oil
    over a dark floor, two knobs, a back panel with a rail, and Basket_1, Basket_2 of fries that hook on the rail and lift.

    Paint sections: metal_galv -> Cabinet and tank; office_grey -> Legs and hinges; siding_grey -> Rail and drain; fur_grey ->
    Baskets; metal_dark -> Inside; dark_brown -> Well floor; golden -> Frying oil; hair_grey -> Oil pan; banana_yellow -> Fries;
    black -> Knobs and grips; paper -> Knob pointers; label_red -> Drain valve
    """
    p = kit.prop("RS_DeepFryer_01")
    for x in (-0.16, 0.16):
        for y in (-0.31, 0.34):
            leg(p, CHROME, x, y, 0.14, 0.026)
    kit.shell(p, STEEL, DARK, kit.rrect(-0.2, 0.2, 0.12, 0.66, 0.012, seg=2), kit.rrect(-0.17, 0.17, 0.155, 0.615, 0.004, seg=2),
              -0.36, 0.4, 0.3, bev=0.006)
    kit.frame(p, STEEL, kit.rrect(-0.2, 0.2, -0.36, 0.4, 0.02, seg=2), kit.rrect(-0.17, 0.17, -0.3, 0.13, 0.012, seg=2), "z",
              0.9, 0.655, bev=0.008)
    thin(p, STEEL, (-0.011, -0.302, 0.66), (0.011, 0.132, 0.897))
    box(p, "dark_brown", (-0.172, -0.302, 0.659), (0.172, 0.132, 0.7), r=0.004)
    for x0, x1 in ((-0.171, -0.01), (0.01, 0.171)):
        kit.slab(p, OIL, road.rect(x0, -0.301, x1, 0.131), "z", 0.834, 0.84, bev=0.001)
    for x in (-0.09, 0.09):
        _knob(p, x, -0.36, 0.8, 0.028)
    box(p, STEEL, (-0.2, 0.37, 0.895), (0.2, 0.4, 1.15), r=0.008, axis="y")
    thin(p, "siding_grey", (-0.185, 0.298, 1.046), (0.185, 0.322, 1.07))
    for x in (-0.175, 0.175):
        rod(p, "siding_grey", (x, 0.31, 1.058), (x, 0.372, 1.058), 0.009, n=6)
    _fryer_cupboard(p)
    _basket(p, "Basket_1", -0.09)
    _basket(p, "Basket_2", 0.09)
    p.trait("power")
    return p


# ===== Range hood ==================================================================================================
HOOD_SIDE = [(0.0, -0.3), (-1.0, -0.3), (-1.0, -0.12), (-0.45, 0.22), (0.0, 0.22)]


def _filters(p):
    """Three baffle filters sloping from the back wall down to the front gutter, their slots cut as dark bands."""
    def place(u, v):
        return (u, -0.975 + 0.955 * v, -0.232 + 0.36 * v)

    for i in range(3):
        x = -0.875 + 0.585 * i
        slots = [(DARK, road.rect(x + 0.035 + 0.066 * k, 0.06, x + 0.067 + 0.066 * k, 0.94)) for k in range(8)]
        kit.painted(p, CHROME, road.rect(x + 0.002, 0.0, x + 0.578, 1.0), slots, place, (0, 0.36, -0.95), depth=(0, -0.008, 0.02))


def _hood_seams(p):
    """Two panel seams running up the sloped front, each a raised strip with five rivets."""
    length = (0.55 ** 2 + 0.34 ** 2) ** 0.5
    along, out = (0.55 / length, 0.34 / length), (-0.34 / length, 0.55 / length)

    def at(t, lift):
        d = t * length
        return (-1.0 + along[0] * d + out[0] * lift, -0.12 + along[1] * d + out[1] * lift)

    for x in (-0.3, 0.3):
        strip = [at(0.02, -0.002), at(0.98, -0.002), at(0.98, 0.006), at(0.02, 0.006)]
        kit.skin(p, [kit.ring("x", x + side, strip) for side in (-0.012, 0.012)], "hair_grey")
        for i in range(5):
            t = 0.1 + 0.2 * i
            rings = [[(x + radius * cos(tau * k / 4), *at(t + radius * sin(tau * k / 4) / length, lift)) for k in range(4)]
                     for radius, lift in ((0.011, 0.005), (0.006, 0.012))]
            kit.skin(p, [[kit.Vector(point) for point in ring] for ring in rings], "hair_grey")


def _fire_pipe(p):
    """The fire suppression pipe under the front edge, hung from the gutter at both ends, with four nozzles."""
    rod(p, "label_red", (-0.77, -0.955, -0.298), (0.77, -0.955, -0.298), 0.014, n=8)
    for x in (-0.74, 0.74):
        thin(p, "label_red", (x - 0.012, -0.967, -0.3), (x + 0.012, -0.945, -0.258))
    for x in (-0.6, -0.2, 0.2, 0.6):
        turn(p, "label_red", [(0, 0.022), (0.012, 0.018), (0.03, 0.008)], (x, -0.955), n=6, z=-0.334)


def range_hood():
    """A wall-hung canopy hood 1.8 x 1.0 x 0.66, open underneath: front lip and sloping front with two riveted seams, top and back,
    two end walls, a flanged duct collar on top at the back, three slanted filters inside, a drip gutter along the front with its
    grease cup at the right corner, a fire suppression pipe under the front edge, a switch box with two switches on the front lip
    and two lamps on the back wall.

    Paint sections: metal_galv -> Canopy; office_grey -> Filters; hair_grey -> Seams and rivets; fur_grey -> Duct collar;
    siding_grey -> Drip gutter; metal_dark -> Filter slots; office_dark -> Grease cup; label_red -> Fire pipe; grey_suit -> Switch
    box; rubber -> Switches; black -> Lamp housings; glow_white -> Lamps
    """
    p = kit.prop("RS_RangeHood_01")
    shell = [(-1.0, -0.3), (-1.0, -0.12), (-0.45, 0.22), (0.0, 0.22), (0.0, -0.3), (-0.025, -0.3), (-0.025, 0.195),
             (-0.442, 0.195), (-0.975, -0.132), (-0.975, -0.3)]
    kit.skin(p, [kit.ring("x", x, shell) for x in (-0.877, 0.877)], STEEL)
    for x0, x1 in ((-0.9, -0.875), (0.875, 0.9)):
        kit.slab(p, STEEL, HOOD_SIDE, "x", x0, x1, bev=0.006)
    turn(p, "fur_grey", [(0, 0.16), (0.08, 0.16), (0.08, 0.19), (0.1, 0.19), (0.1, 0.145), (0, 0.145)], (0.0, -0.21), n=12,
         z=0.22 - SINK, loop=True)
    _hood_seams(p)
    box(p, "siding_grey", (-0.9, -1.012, -0.3), (0.9, -0.99, -0.262), r=0.006, axis="x")
    _filters(p)
    box(p, "siding_grey", (-0.877, -0.977, -0.262), (0.877, -0.925, -0.246), r=0.002, axis="x")
    turn(p, "office_dark", [(0, 0.032), (0.01, 0.042), (0.075, 0.046), (0.075, 0.038), (0.012, 0.03)], (0.82, -0.95), n=12,
         z=-0.335)
    _fire_pipe(p)
    box(p, "grey_suit", (-0.72, -1.028, -0.238), (-0.5, -0.999, -0.142), r=0.01, axis="y")
    for x in (-0.665, -0.555):
        box(p, "rubber", (x - 0.018, -1.044, -0.218), (x + 0.018, -1.027, -0.162), r=0.005, axis="y")
    for x in (-0.5, 0.5):
        box(p, BLACK, (x - 0.09, -0.11, -0.25), (x + 0.09, -0.022, -0.2), r=0.012, axis="y")
        box(p, "glow_white", (x - 0.065, -0.095, -0.264), (x + 0.065, -0.04, -0.249), r=0.006)
    p.trait("power", "noisy")
    return p


# ===== Range =======================================================================================================
def _oven(p, number, x0, x1):
    """One oven: a hollow case with two wire racks, and OvenDoor_n with a window that drops down on its lower edge."""
    hx0, hx1, mid = x0 + 0.055, x1 - 0.055, (x0 + x1) / 2
    kit.shell(p, STEEL, "shadow", kit.rrect(x0, x1, 0.12, 0.862, 0.016, seg=2), kit.rrect(hx0, hx1, 0.205, 0.66, 0.006, seg=2),
              -0.36, 0.4, 0.3, bev=0.008)
    for z in (0.34, 0.5):
        grid(p, "fur_grey", hx0 - 0.004, hx1 + 0.004, -0.33, 0.302, z, 2, 5, radius=0.005)
    turn(p, DARK, [(0, 0.1), (0.075, 0.125), (0.075, 0.113), (0.012, 0.09)], (mid, 0.0), n=10, z=0.34 - SINK)
    pivot = (mid, -0.374, 0.2)
    kit.knuckles(p, CHROME, "x", pivot, (hx0 - 0.02, hx1 + 0.02), 0.0135, (0, 1, 0), 0.0135)
    with p.part(f"OvenDoor_{number}", pivot=pivot, axis="x", limit=90.0):
        outer = kit.rrect(hx0 - 0.022, hx1 + 0.022, 0.2, 0.685, 0.008, seg=2)
        window = kit.rrect(hx0 + 0.06, hx1 - 0.06, 0.3, 0.55, 0.02, seg=2)
        kit.frame(p, STEEL, outer, window, "y", -0.388, -0.3603, bev=0.005)
        kit.slab(p, "clear_glass", kit.inset(window, -0.004), "y", -0.3755, -0.3725, bev=0.0005)
        kit.barrel(p, CHROME, "x", pivot, hx0 - 0.021, hx1 + 0.021, 0.0135)
        bar_handle(p, "hair_grey", (hx0 + 0.04, -0.425, 0.63), (hx1 - 0.04, -0.425, 0.63), (0, 0.038, 0), 0.014)


def _burner(p, x, y):
    """A burner cap and its square grate: a frame on four feet with four fingers towards the flame."""
    turn(p, "rubber", [(0, 0.062), (0.01, 0.055), (0.012, 0.036), (0.022, 0.03)], (x, y), n=8, z=0.878 - SINK)
    for side in (-1, 1):
        rod(p, DARK, (x - 0.122, y + side * 0.125, 0.906), (x + 0.122, y + side * 0.125, 0.906), 0.012)
        rod(p, DARK, (x + side * 0.115, y - 0.125, 0.906), (x + side * 0.115, y + 0.125, 0.906), 0.012)
        rod(p, DARK, (x + side * 0.035, y, 0.906), (x + side * 0.115, y, 0.906), 0.012)
        rod(p, DARK, (x, y + side * 0.035, 0.906), (x, y + side * 0.125, 0.906), 0.012)
        for other in (-1, 1):
            rod(p, DARK, (x + side * 0.115, y + other * 0.125, 0.878), (x + side * 0.115, y + other * 0.125, 0.908), 0.012)


def _pot_and_pan(p, z):
    x, y = -0.46, 0.13
    turn(p, "grey_cat", [(0, 0.1), (0.012, 0.115), (0.15, 0.115), (0.16, 0.123), (0.16, 0.106), (0.016, 0.104)], (x, y), n=14, z=z)
    turn(p, "food_orange", [(0.015, 0.1045), (0.12, 0.1062)], (x, y), n=14, z=z)
    for s in (-1, 1):
        lib.sweep(p, BLACK, [(x + s * 0.11, y - 0.035, z + 0.128), (x + s * 0.155, y - 0.025, z + 0.13),
                             (x + s * 0.155, y + 0.025, z + 0.13), (x + s * 0.11, y + 0.035, z + 0.128)], 0.009, n=5)
    x, y = 0.46, -0.13
    turn(p, "tash_black", [(0, 0.1), (0.008, 0.11), (0.045, 0.14), (0.045, 0.128), (0.012, 0.1)], (x, y), n=14, z=z)
    for dx, dy, colour in ((-0.04, 0.02, "meat_red"), (0.045, 0.03, "plant_green"), (0.0, -0.045, "orange_cat"),
                           (0.02, 0.01, "plant_green"), (-0.05, -0.04, "meat_red")):
        heap(p, colour, x + dx, y + dy, 0.033, 0.033, z + 0.011, 0.028, n=6, seed=int(dx * 100))
    lib.sweep(p, BLACK, [(x + 0.09, y - 0.09, z + 0.035), (x + 0.17, y - 0.17, z + 0.052), (x + 0.23, y - 0.23, z + 0.052)],
              [0.01, 0.014, 0.013], n=6)


def range_cooker():
    """A six-burner range 1.5 x 0.8. Four legs; two ovens with racks and OvenDoor_1, OvenDoor_2; a knob rail; a drip tray with six
    burners under square grates at 0.9; a stock pot and a frying pan on two of them; a back riser with a shelf over, plates on it.

    Paint sections: metal_galv -> Body; office_grey -> Legs and hinges; fur_grey -> Oven racks; hair_grey -> Door handles;
    grey_cat -> Stock pot; metal_dark -> Grates and oven pans; rubber -> Burners; shadow -> Oven insides; black -> Knobs and
    handles; paper -> Knob pointers; tash_black -> Frying pan; food_orange -> Soup; orange_cat -> Carrots; meat_red -> Meat;
    plant_green -> Vegetables; porcelain -> Plates; siding_grey -> Drip tray; clear_glass -> Oven windows
    """
    p = kit.prop("RS_RangeCooker_01")
    for x in (-0.69, 0.0, 0.69):
        for y in (-0.3, 0.34):
            leg(p, CHROME, x, y, 0.135, 0.028)
    _oven(p, 1, -0.75, 0.001)
    _oven(p, 2, -0.001, 0.75)
    box(p, "siding_grey", (-0.735, -0.33, 0.855), (0.735, 0.34, 0.879), r=0.004)
    box(p, STEEL, (-0.75, -0.385, 0.775), (0.75, -0.325, 0.895), r=0.012, bev=0.006, axis="x")
    for x in (-0.6, -0.36, -0.12, 0.12, 0.36, 0.6):
        _knob(p, x, -0.385, 0.83, 0.028)
    for x0, x1 in ((-0.75, -0.722), (0.722, 0.75)):
        box(p, STEEL, (x0, -0.33, 0.85), (x1, 0.36, 0.9), r=0.006, axis="y")
    for x in (-0.46, 0.0, 0.46):
        for y in (-0.165, 0.15):
            _burner(p, x, y)
    _pot_and_pan(p, 0.9143)
    box(p, STEEL, (-0.75, 0.33, 0.85), (0.75, 0.4, 1.36), r=0.008, axis="x")
    box(p, STEEL, (-0.75, 0.08, 1.35), (0.75, 0.332, 1.38), r=0.008, axis="x")
    for x0, x1 in ((-0.74, -0.715), (0.715, 0.74)):
        kit.skin(p, [kit.ring("x", at, [(0.331, 1.17), (0.331, 1.352), (0.11, 1.352)]) for at in (x0, x1)], STEEL)
    plates(p, (-0.4, 0.2), 1.38 - SINK, 4, r=0.1)
    plates(p, (-0.16, 0.2), 1.38 - SINK, 2, r=0.1)
    p.trait("power")
    return p


# ===== Conveyor toaster ============================================================================================
def _slice(p, x, y, z, colour):
    """A slice of bread lying flat: a crust with a paler face set into it."""
    loaf = kit.rrect(x - 0.048, x + 0.048, y - 0.048, y + 0.048, 0.01, 0.03, seg=2)
    kit.slab(p, "crust", loaf, "z", z, z + 0.014, bev=0.002)
    kit.slab(p, colour, kit.inset(loaf, 0.009), "z", z + 0.0125, z + 0.0155, bev=0.0006)


def _belt(p, z):
    """Side chains, two end rollers and the wires across them."""
    for x in (-0.155, 0.155):
        rod(p, DARK, (x, -0.262, z), (x, 0.25, z), 0.006, n=5)
    for y in (-0.262, 0.25):
        rod(p, CHROME, (-0.172, y, z), (0.172, y, z), 0.012, n=8)
    for i in range(1, 20):
        y = -0.262 + 0.512 * i / 20
        rod(p, CHROME, (-0.158, y, z + 0.001), (0.158, y, z + 0.001), 0.0035)


def toaster():
    """A conveyor toaster 0.45 x 0.55 x 0.4: two end cheeks on feet, a heated cover over a tunnel, a wire belt running out to the
    front with slices of bread on it, a sloping tray under it with a toast that has come through, and two knobs.

    Paint sections: metal_galv -> Cheeks and cover; office_grey -> Belt; siding_grey -> Crumb tray; metal_dark -> Chains;
    office_dark -> Vents; grey_suit -> Tunnel back; rubber -> Feet; black -> Knobs; paper -> Knob pointers; crust -> Crusts and
    toast; dough -> Bread; glow_red -> Heater bars
    """
    p = kit.prop("RS_ToasterConveyor_01")
    for x in (-0.198, 0.198):
        for y in (-0.11, 0.23):
            turn(p, "rubber", [(0, 0.022), (0.025, 0.018)], (x, y), n=8)
        box(p, STEEL, (x - 0.027, -0.15, 0.022), (x + 0.027, 0.27, 0.34), r=0.02, bev=0.006, axis="x")
    road.rounded_slab(p, STEEL, [(-0.15, 0.235), (0.27, 0.235), (0.27, 0.37), (0.23, 0.4), (-0.1, 0.4), (-0.15, 0.35)], "x",
                      -0.218, 0.218, 0.008, steps=1)
    vents = [("office_dark", road.rect(-0.13, y, 0.13, y + 0.016)) for y in (0.0, 0.05, 0.1, 0.15)]
    kit.painted(p, STEEL, road.rect(-0.16, -0.03, 0.16, 0.19), vents, lambda u, v: (u, v, 0.4006), (0, 0, 1), depth=(0, 0, -0.003))
    thin(p, "grey_suit", (-0.173, 0.245, 0.1), (0.173, 0.262, 0.238))
    for y in (-0.08, 0.02, 0.12):
        rod(p, "glow_red", (-0.172, y, 0.23), (0.172, y, 0.23), 0.006)
    _belt(p, 0.155)
    for x, y, colour in ((-0.055, -0.21, "dough"), (0.062, -0.19, "dough"), (-0.005, -0.04, "crust")):
        _slice(p, x, y, 0.1576, colour)
    tray = [(-0.22, 0.035), (0.245, 0.09), (0.245, 0.1), (-0.22, 0.045), (-0.232, 0.062), (-0.24, 0.06), (-0.23, 0.035)]
    kit.skin(p, [kit.ring("x", x, tray) for x in (-0.173, 0.173)], "siding_grey")
    _slice(p, 0.0, -0.13, 0.055, "crust")
    for x in (-0.198, 0.198):
        _knob(p, x, -0.15, 0.27, 0.022)
    p.trait("power")
    return p


# ===== Waffle iron =================================================================================================
def _grid_plate(p, z0, z1, radius=0.122, step=0.04):
    """The ridges of a waffle plate between z0 and z1 inside a ring."""
    for i in range(-2, 3):
        at = i * step
        half = (radius ** 2 - at ** 2) ** 0.5
        rod(p, DARK, (at, -half, (z0 + z1) / 2), (at, half, (z0 + z1) / 2), (z1 - z0) * 0.72)
        rod(p, DARK, (-half, at, (z0 + z1) / 2 + 0.0002), (half, at, (z0 + z1) / 2 + 0.0002), (z1 - z0) * 0.7)
    lib.sweep(p, DARK, [((radius + 0.006) * cos(tau * k / 16), (radius + 0.006) * sin(tau * k / 16), (z0 + z1) / 2)
                        for k in range(16)], (z1 - z0) / 2 + 0.001, n=4, closed=True)


def waffle_iron():
    """A round waffle iron 0.3 x 0.45: a base on three feet with a gridded plate and a front handle, two hinge ears at the back, and
    Lid with its own grid, dome and handle that flips up about them.

    Paint sections: metal_galv -> Base and lid; office_grey -> Trim ring; metal_dark -> Plates and hinge; black -> Handles;
    rubber -> Feet; dough -> Batter wells; glow_red -> Ready lamp
    """
    p = kit.prop("RS_WaffleIron_01")
    for k in range(3):
        a = tau * k / 3 + pi / 2
        turn(p, "rubber", [(0, 0.018), (0.016, 0.02)], (0.11 * cos(a), 0.11 * sin(a)), n=8)
    turn(p, [STEEL, CHROME, STEEL, STEEL], [(0.014, 0.125), (0.035, 0.15), (0.052, 0.15), (0.072, 0.145), (0.08, 0.13)], n=18)
    turn(p, "dough", [(0.0798, 0.122), (0.0815, 0.12)], n=18)
    _grid_plate(p, 0.0805, 0.091)
    box(p, BLACK, (-0.035, -0.235, 0.032), (0.035, -0.14, 0.056), r=0.012, bev=0.006)
    road.card(p, BLACK, road.circle(0.075, 0.048, 0.014, 10), [("glow_red", road.circle(0.075, 0.048, 0.008, 8))],
              road.face_front(-0.139), road.FRONT, (0, 0.012, 0))
    pivot = (0.0, 0.172, 0.096)
    for s in (-1, 1):
        rod(p, DARK, (s * 0.036, 0.172, 0.096), (s * 0.062, 0.172, 0.096), 0.012, n=8)
        thin(p, DARK, (s * 0.049 - 0.011, 0.125, 0.062), (s * 0.049 + 0.011, 0.174, 0.09))
    with p.part("Lid", pivot=pivot, axis="x", limit=-105.0):
        turn(p, [STEEL, CHROME, STEEL, STEEL], [(0.104, 0.135), (0.112, 0.15), (0.13, 0.15), (0.155, 0.12), (0.172, 0.06)], n=18)
        turn(p, "dough", [(0.1025, 0.12), (0.1042, 0.122)], n=18)
        _grid_plate(p, 0.0935, 0.103)
        box(p, DARK, (-0.0358, 0.11, 0.106), (0.0358, 0.172, 0.12), r=0.004)
        rod(p, DARK, (-0.0362, 0.172, 0.096), (0.0362, 0.172, 0.096), 0.0115, n=8)
        thin(p, DARK, (-0.03, 0.162, 0.096), (0.03, 0.178, 0.112))
        box(p, BLACK, (-0.035, -0.24, 0.112), (0.035, -0.142, 0.136), r=0.012, bev=0.006)
        turn(p, BLACK, [(0.17, 0.03), (0.182, 0.028), (0.19, 0.012)], n=12)
    p.trait("power")
    return p


# ===== Ticket rail =================================================================================================
def _ticket(p, x, low, tilt, head):
    """An order slip hanging from between a marble and the back of the rail: a colored head and lines of writing."""
    place = lambda u, v: (x + u + tilt * (0.07 - v), -0.0065, v)
    marks = [(head, road.rect(-0.028, 0.02, 0.028, 0.034))]
    marks += [("hair_grey", road.rect(-0.028, v, 0.028 - 0.012 * (i % 3), v + 0.005))
              for i, v in enumerate((0.0, -0.018, -0.036, -0.054)) if v > low + 0.008]
    kit.painted(p, PAPER, road.rect(-0.035, low, 0.035, 0.074), marks, place, road.FRONT, depth=(0, 0.0012, 0))


def ticket_rail():
    """A wall ticket rail 0.6 x 0.04 x 0.2: a back strip, a hood over it, a low front lip, two end caps, a row of marbles resting in
    it, and five order slips held between marbles and the back.

    Paint sections: metal_galv -> Rail; metal_dark -> End caps; label_blue -> Marbles; paper -> Slips; label_red, plant_green ->
    Slip heads; hair_grey -> Writing
    """
    p = kit.prop("RS_TicketRail_01")
    thin(p, STEEL, (-0.29, -0.0055, 0.03), (0.29, 0.0, 0.1))
    box(p, STEEL, (-0.29, -0.038, 0.088), (0.29, -0.004, 0.1), r=0.003, axis="x")
    lip = [(-0.038, 0.048), (-0.028, 0.045), (-0.0235, 0.058), (-0.028, 0.062), (-0.038, 0.062)]
    kit.skin(p, [kit.ring("x", x, lip) for x in (-0.29, 0.29)], STEEL)
    for x0, x1 in ((-0.3, -0.288), (0.288, 0.3)):
        box(p, DARK, (x0, -0.04, 0.03), (x1, 0.0, 0.1), r=0.004, axis="x")
    for i in range(20):
        x = -0.2755 + 0.029 * i
        road.ball(p, "label_blue", (x, -0.0185, 0.0685), 0.0138)
    for x, low, tilt, head in ((-0.218, -0.095, 0.02, "label_red"), (-0.102, -0.06, -0.03, "plant_green"),
                               (0.014, -0.1, 0.0, "label_red"), (0.13, -0.075, 0.04, "plant_green"),
                               (0.217, -0.045, -0.02, "label_red")):
        _ticket(p, x, low, tilt, head)
    return p


MODELS = {
    "RS_Griddle_01": griddle, "RS_DeepFryer_01": fryer, "RS_RangeHood_01": range_hood, "RS_RangeCooker_01": range_cooker,
    "RS_ToasterConveyor_01": toaster, "RS_WaffleIron_01": waffle_iron, "RS_TicketRail_01": ticket_rail, **cold.MODELS,
}

if __name__ == "__main__":
    lib.run({key: build for key, build in MODELS.items() if key not in cold.MODELS}, "Roadside")
