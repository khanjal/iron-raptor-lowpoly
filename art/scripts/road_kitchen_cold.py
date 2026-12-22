"""The cold and wash side of the roadside diner's kitchen, and the small shapes the whole kitchen shares. Fronts face -Y, origin
mid-base, working height 0.9. Brief: docs/assets/briefs/roadside.md (F). The cooking side is road_kitchen.py, which takes these
MODELS into its own.

Each function's docstring lists its parts (size, place, what carries them) and its paint sections (swatch -> name).
"""

from math import cos, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import appliance_kit as kit
import fresh_lib as lib
import road_lib as road
from road_tableware import SINK, turn

STEEL, CHROME, DARK, BLACK = "metal_galv", "office_grey", "metal_dark", "black"
CHINA, PAPER, WOOD = "porcelain", "paper", "wood_light"


# ===== Shared shapes ===============================================================================================
def box(p, colour, lo, hi, r=0.006, bev=0.002, axis="z"):
    kit.block(p, colour, lo, hi, r=r, bev=bev, axis=axis)


def thin(p, colour, lo, hi):
    """A small square-edged bar or plate."""
    kit.block(p, colour, lo, hi, r=0.001, bev=0.0006, axis="z")


def rod(p, colour, a, b, radius, n=4):
    lib.rod(p, colour, a, b, radius, n=n)


def grid(p, colour, x0, x1, y0, y1, z, along_x, along_y, radius=0.004):
    """A wire shelf or rack whose top is at z: `along_y` wires front to back over `along_x` wires side to side."""
    for i in range(along_y):
        x = x0 + (x1 - x0) * (i + 0.5) / along_y
        rod(p, colour, (x, y0, z - 0.7 * radius), (x, y1, z - 0.7 * radius), radius)
    for i in range(along_x):
        y = y0 + (y1 - y0) * i / max(along_x - 1, 1)
        rod(p, colour, (x0, y, z - 1.7 * radius), (x1, y, z - 1.7 * radius), radius)


def leg(p, colour, x, y, top, radius=0.022):
    """A round leg with a flat foot, from the floor to `top`."""
    turn(p, colour, [(0, radius * 1.35), (0.018, radius * 1.35), (0.032, radius), (top, radius)], (x, y), n=8)


def caster(p, x, y, top):
    """A swivel caster: a black wheel on the floor in a steel fork that runs up to `top`."""
    kit.disc(p, BLACK, (x, y, 0.05), 0.05, 0.032, n=8, axis="x")
    for side in (-1, 1):
        rod(p, DARK, (x + side * 0.018, y, 0.045), (x + side * 0.018, y, 0.108), 0.006)
    box(p, DARK, (x - 0.024, y - 0.022, 0.104), (x + 0.024, y + 0.022, top), r=0.004)


def bar_handle(p, colour, a, b, stand, radius=0.012):
    """A bar from a to b held off the face behind it by two studs `stand` long (a vector from the bar to the face)."""
    rod(p, colour, a, b, radius, n=8)
    for t in (0.1, 0.9):
        at = [u + (v - u) * t for u, v in zip(a, b)]
        rod(p, colour, at, [u + s for u, s in zip(at, stand)], radius * 0.75, n=6)


def heap(p, colour, cx, cy, rx, ry, z, height, n=8, seed=0):
    """A lumpy mound of food standing on z."""
    rings = []
    for h, s in ((0.0, 1.0), (0.55, 0.92), (1.0, 0.45)):
        rings.append([kit.Vector((cx + rx * s * cos(tau * k / n), cy + ry * s * sin(tau * k / n),
                                  z + height * h * (1 + 0.28 * sin(k * 2.3 + seed)))) for k in range(n)])
    kit.skin(p, rings, colour)


def tub(p, colour, x0, x1, y0, y1, z, h, wall=0.008):
    """An open tub standing on z, its walls a little wider at the rim; returns the height of its floor."""
    low = kit.rrect(x0 + 0.012, x1 - 0.012, y0 + 0.012, y1 - 0.012, 0.02, seg=1)
    high = kit.rrect(x0, x1, y0, y1, 0.026, seg=1)
    kit.skin(p, [kit.ring("z", z, low), kit.ring("z", z + h, high), kit.ring("z", z + h, kit.inset(high, wall)),
                 kit.ring("z", z + wall, kit.inset(low, wall))], colour)
    return z + wall - SINK


def can(p, at, z, label, r=0.05, h=0.14):
    """A tin with a paper label."""
    turn(p, [STEEL, label, STEEL], [(0, r), (h * 0.14, r), (h * 0.84, r), (h, r)], at, n=10, z=z)


def plates(p, at, z, count, r=0.1, step=0.0097):
    """A stack of plates, each nested in the one under it."""
    for i in range(count):
        turn(p, CHINA, [(0, r * 0.62), (0.016, r), (0.02, r - 0.006), (0.01, r * 0.66)], at, n=10, z=z + step * i)


def hinges(p, pivot, lo, hi, radius):
    """The body's two knuckles for an upright door whose barrel runs from lo to hi on the pivot line."""
    kit.knuckles(p, CHROME, "z", pivot, (lo, hi), radius, (0, 1, 0), radius)


# ===== Prep table ==================================================================================================
def _knife(p, z):
    """A chef's knife lying on the board."""
    kit.slab(p, "hair_grey", [(-0.2, -0.17), (-0.04, -0.17), (-0.04, -0.125), (-0.12, -0.13), (-0.19, -0.155)], "z", z - SINK,
             z + 0.004, bev=0.001)
    box(p, BLACK, (-0.042, -0.166, z - SINK), (0.07, -0.136, z + 0.018), r=0.006, bev=0.004)


def _drawer_case(p):
    """The drawer under the top at the right, and in it a ladle and a whisk handle."""
    outline = kit.rrect(0.16, 0.66, 0.73, 0.861, 0.004, seg=1)
    hole = kit.rrect(0.185, 0.635, 0.745, 0.845, 0.003, seg=1)
    kit.shell(p, "fur_grey", "office_dark", outline, hole, -0.31, 0.2, 0.17, bev=0.004)
    with p.part("Drawer", pivot=(0.41, -0.31, 0.79), kind="slide", axis="y", limit=-0.26):
        box(p, "beard_grey", (0.175, -0.33, 0.736), (0.645, -0.3101, 0.854), r=0.006, axis="y")
        box(p, "fur_grey", (0.19, -0.311, 0.7449), (0.63, 0.14, 0.756), r=0.001, bev=0.0006)
        for x0, x1 in ((0.19, 0.198), (0.622, 0.63)):
            thin(p, "fur_grey", (x0, -0.311, 0.755), (x1, 0.14, 0.81))
        thin(p, "fur_grey", (0.197, 0.132, 0.755), (0.623, 0.14, 0.81))
        rod(p, DARK, (0.3, -0.24, 0.762), (0.3, 0.08, 0.762), 0.007, n=6)
        turn(p, DARK, [(0, 0.022), (0.016, 0.034), (0.014, 0.03), (0.005, 0.02)], (0.3, 0.09), n=8, z=0.756 - SINK)
        rod(p, DARK, (0.46, -0.22, 0.766), (0.5, 0.06, 0.766), 0.012, n=6)
        bar_handle(p, "grey_suit", (0.33, -0.36, 0.8), (0.49, -0.36, 0.8), (0, 0.031, 0), 0.008)


def prep_table():
    """A steel prep table 1.5 x 0.7. Four legs to the floor, a top at 0.88, an under-shelf in the legs, a drawer housing hung under the
    top at the right with Drawer, a cutting board on the top with a knife and chopped vegetables, two bowls.

    Paint sections: metal_galv -> Countertop; beard_grey -> Drawer front; office_grey -> Legs; fur_grey -> Drawer; office_dark
    -> Drawer cavity; grey_suit -> Drawer pull; siding_grey -> Under-shelf; wood_light -> Cutting board; hair_grey -> Knife
    blade; black -> Knife handle; plant_green -> Chopped peppers; cream -> Chopped onion; porcelain -> Bowls; metal_dark ->
    Utensils
    """
    p = kit.prop("RS_PrepTable_01")
    road.rounded_slab(p, STEEL, kit.rrect(-0.75, 0.75, -0.35, 0.35, 0.025, seg=2), "z", 0.855, 0.88, 0.008)
    for x in (-0.7, 0.7):
        for y in (-0.29, 0.29):
            leg(p, CHROME, x, y, 0.86)
        rod(p, CHROME, (x, -0.29, 0.5), (x, 0.29, 0.5), 0.013, n=6)
    box(p, "siding_grey", (-0.72, -0.31, 0.2), (0.72, 0.31, 0.225), r=0.014)
    _drawer_case(p)
    box(p, WOOD, (-0.42, -0.22, 0.88 - SINK), (0.14, 0.16, 0.905), r=0.02, bev=0.004)
    _knife(p, 0.905)
    for i in range(14):
        x, y = -0.34 + 0.038 * (i % 5), -0.01 + 0.04 * (i // 5) + 0.008 * (i % 2)
        thin(p, "plant_green" if i % 5 < 3 else "cream", (x, y, 0.905 - SINK), (x + 0.022, y + 0.022, 0.922 + 0.004 * (i % 3)))
    for x, y, r in ((0.38, 0.12, 0.13), (0.6, -0.08, 0.09)):
        turn(p, CHINA, [(0, r * 0.45), (0.012, r * 0.66), (r * 0.7, r), (r * 0.7, r - 0.009), (0.016, r * 0.5)], (x, y), n=14,
             z=0.88 - SINK)
    heap(p, "plant_green", 0.38, 0.12, 0.085, 0.085, 0.895, 0.055, seed=1)
    return p


# ===== Sandwich unit ===============================================================================================
PAN_FOODS = (("lettuce_heart", "cap_red", "cheese_cut", "meat_red", "plant_green"),
             ("cream", "brown_coat", "egg_white", "food_orange", "berry_red"))


def _pans(p):
    """Two rows of five steel pans in the deck, each with its own food."""
    for row, foods in enumerate(PAN_FOODS):
        y0 = -0.052 + 0.19 * row
        for col, food in enumerate(foods):
            x0 = -0.536 + 0.215 * col
            kit.frame(p, "fur_grey", road.rect(x0, y0, x0 + 0.212, y0 + 0.187), road.rect(x0 + 0.014, y0 + 0.014, x0 + 0.198, y0 + 0.173),
                      "z", 0.899, 0.83, bev=0.002)
            kit.slab(p, DARK, road.rect(x0 + 0.01, y0 + 0.01, x0 + 0.202, y0 + 0.177), "z", 0.829, 0.846, bev=0.001)
            for i, (dx, dy) in enumerate(((0.064, 0.062), (0.148, 0.07), (0.102, 0.128))):
                heap(p, food, x0 + dx, y0 + dy, 0.054, 0.048, 0.846 - SINK, 0.028 + 0.006 * ((i + col) % 3), n=6,
                     seed=col + 3 * i + row)


def _sandwich_lid(p):
    """The flat cover of the pans on a hinge along the back of the deck, with a bar at its front."""
    pivot = (0.0, 0.352, 0.918)
    with p.part("Lid", pivot=pivot, axis="x", limit=-82.0):
        box(p, "siding_grey", (-0.55, -0.075, 0.904), (0.55, 0.343, 0.922), r=0.008)
        rod(p, "office_dark", (-0.3, 0.352, 0.918), (0.3, 0.352, 0.918), 0.011, n=8)
        bar_handle(p, BLACK, (-0.14, -0.06, 0.952), (0.14, -0.06, 0.952), (0, 0, -0.031), 0.009)
    for x in (-0.3284, 0.3284):
        rod(p, "office_dark", (x - 0.028, 0.352, 0.918), (x + 0.028, 0.352, 0.918), 0.011, n=8)
        thin(p, "office_dark", (x - 0.02, 0.343, 0.89), (x + 0.02, 0.371, 0.915))


def _cupboard_door(p, role, side, x0, x1, handle_x, z0, z1, y):
    """A flat steel door on its outer edge with an upright bar handle; its front at y - 0.034."""
    edge = x0 if side == "left" else x1
    pivot_y = y - 0.017
    pivot = (edge, pivot_y, (z0 + z1) / 2)
    hinges(p, pivot, z0, z1, 0.016)
    with kit.side_door(p, role, side, edge, pivot_y, (z0 + z1) / 2):
        kit.barrel(p, CHROME, "z", pivot, z0 - 0.001, z1 + 0.001, 0.016)
        box(p, STEEL, (x0 + 0.002, y - 0.034, z0), (x1 - 0.002, y - 0.0003, z1), r=0.006, axis="y")
        bar_handle(p, "grey_suit", (handle_x, y - 0.066, z0 + (z1 - z0) * 0.32), (handle_x, y - 0.066, z0 + (z1 - z0) * 0.82),
                   (0, 0.033, 0))


def sandwich_unit():
    """A cold sandwich table 1.2 x 0.8. A hollow case on four legs with a shelf and Door_1, Door_2; a deck with two rows of five pans
    of food; Lid over the pans on a hinge at the back; a cutting board on the front ledge; an upright back panel.

    Paint sections: metal_galv -> Case and doors; fur_grey -> Pans; hair_grey -> Deck; office_grey -> Legs and hinges;
    enamel_white -> Inner shelves; metal_dark -> Inside; grey_suit -> Door handles; office_dark -> Lid hinge; siding_grey ->
    Lid; wood_light -> Cutting board; black -> Lid handle; lettuce_heart, cap_red, cheese_cut, meat_red, plant_green, cream,
    brown_coat, egg_white, food_orange, berry_red -> Fillings; paper -> Tub lids; label_blue -> Stored tubs
    """
    p = kit.prop("RS_SandwichUnit_01")
    for x in (-0.55, 0.55):
        for y in (-0.25, 0.35):
            leg(p, CHROME, x, y, 0.14, 0.028)
    kit.shell(p, STEEL, DARK, kit.rrect(-0.6, 0.6, 0.12, 0.8, 0.02, seg=2), kit.rrect(-0.56, 0.56, 0.17, 0.74, 0.008, seg=2),
              -0.28, 0.4, 0.37, bev=0.008)
    thin(p, "enamel_white", (-0.01, -0.279, 0.168), (0.01, 0.37, 0.745))
    thin(p, "enamel_white", (-0.562, -0.26, 0.445), (0.562, 0.372, 0.46))
    for i, x in enumerate((-0.43, -0.24, 0.12, 0.38)):
        top = 0.46 - SINK if i % 2 else 0.17 - SINK
        floor = tub(p, "label_blue", x - 0.08, x + 0.08, -0.14, 0.08, top, 0.15)
        heap(p, PAPER, x, -0.03, 0.055, 0.075, floor, 0.11)
    _cupboard_door(p, "Door_1", "left", -0.562, -0.001, -0.06, 0.168, 0.744, -0.28)
    _cupboard_door(p, "Door_2", "right", 0.001, 0.562, 0.06, 0.168, 0.744, -0.28)
    kit.frame(p, "hair_grey", road.rect(-0.6, -0.085, 0.6, 0.4), road.rect(-0.54, -0.056, 0.54, 0.329), "z", 0.891, 0.799, bev=0.006)
    thin(p, DARK, (-0.55, -0.06, 0.798), (0.55, 0.34, 0.8303))
    box(p, "hair_grey", (-0.6, -0.28, 0.797), (0.6, -0.084, 0.862), r=0.008, axis="x")
    box(p, WOOD, (-0.57, -0.4, 0.861), (0.57, -0.11, 0.9), r=0.012, bev=0.004)
    box(p, STEEL, (-0.599, 0.372, 0.87), (0.599, 0.401, 1.1), r=0.008, axis="y")
    _pans(p)
    _sandwich_lid(p)
    p.trait("power")
    return p


# ===== Reach-in refrigerator =======================================================================================
def _shelf_food(p, side, z, kind):
    """What stands on one wire shelf of the refrigerator."""
    cx = side * 0.31
    if kind == 0:
        for i, colour in enumerate(("cream", "cap_red", "lettuce_heart")):
            x = cx - 0.19 + 0.19 * i
            floor = tub(p, PAPER, x - 0.085, x + 0.085, -0.16, 0.08, z, 0.14)
            heap(p, colour, x, -0.04, 0.06, 0.085, floor, 0.15)
    elif kind == 1:
        for i, colour in enumerate(("label_blue", "food_orange", "label_blue", "food_orange")):
            x = cx - 0.19 + 0.127 * i
            turn(p, [colour, colour, "linen"], [(0, 0.052), (0.2, 0.052), (0.25, 0.022), (0.29, 0.022)], (x, -0.08), n=8, z=z)
    else:
        for x, colour in ((cx - 0.13, "tan_uniform"), (cx + 0.14, "egg_brown")):
            box(p, colour, (x - 0.12, -0.2, z), (x + 0.12, 0.12, z + 0.13), r=0.012)
            box(p, "linen", (x - 0.07, -0.204, z + 0.04), (x + 0.07, -0.196, z + 0.09), r=0.002, bev=0.001, axis="y")


def _fridge_door(p, role, side):
    s = -1 if side == "left" else 1
    x0, x1 = sorted((s * 0.6345, s * 0.002))
    pivot = (s * 0.6345, -0.382, 1.01)
    hinges(p, pivot, 0.222, 1.798, 0.019)
    with kit.side_door(p, role, side, s * 0.6345, -0.382, 1.01):
        kit.barrel(p, CHROME, "z", pivot, 0.222 - 0.001, 1.798 + 0.001, 0.019)
        box(p, STEEL, (x0, -0.404, 0.222), (x1, -0.3603, 1.798), r=0.012, bev=0.006, axis="y")
        bar_handle(p, "grey_suit", (s * 0.075, -0.45, 0.82), (s * 0.075, -0.45, 1.34), (0, 0.047, 0), 0.018)


def fridge():
    """A two-door steel reach-in 1.35 x 0.8 x 2.05. Four casters, a hollow case with a middle post, three wire shelves a side with tubs,
    bottles and boxes, the compressor cover with its grille on top, and DoorLeft, DoorRight with big bar handles.

    Paint sections: metal_galv -> Case and doors; office_grey -> Shelves and hinges; enamel_white -> Inside; grey_suit -> Door
    handles; office_dark -> Grille slots; paper -> Food tubs; linen -> Labels and caps; cream, cap_red, lettuce_heart ->
    Prepared food; label_blue, food_orange -> Bottles; tan_uniform, egg_brown -> Boxes; metal_dark -> Caster forks; black ->
    Casters
    """
    p = kit.prop("RS_KitchenFridge_01")
    for x in (-0.6, 0.6):
        for y in (-0.3, 0.32):
            caster(p, x, y, 0.152)
    kit.shell(p, STEEL, "enamel_white", kit.rrect(-0.675, 0.675, 0.15, 1.86, 0.02, seg=2),
              kit.rrect(-0.625, 0.625, 0.23, 1.79, 0.008, seg=2), -0.36, 0.4, 0.34, bev=0.012)
    thin(p, CHROME, (-0.012, -0.359, 0.228), (0.012, 0.342, 1.792))
    for side in (-1, 1):
        for z, kind in ((0.26, 2), (0.66, 0), (1.06, 1), (1.48, 2)):
            x0, x1 = sorted((side * 0.006, side * 0.627))
            grid(p, CHROME, x0, x1, -0.3, 0.342, z, 2, 4)
            for x in (x0 + 0.004, x1 - 0.004):
                rod(p, CHROME, (x, -0.3, z - 0.007), (x, 0.342, z - 0.007), 0.006)
            _shelf_food(p, side, z - SINK, kind)
    box(p, STEEL, (-0.675, -0.375, 1.859), (0.675, 0.4, 2.05), r=0.02, bev=0.008, axis="y")
    slats = [("office_dark", road.rect(-0.55, 1.895 + 0.033 * i, 0.55, 1.913 + 0.033 * i)) for i in range(4)]
    road.card(p, STEEL, road.rect(-0.6, 1.875, 0.6, 2.03), slats, road.face_front(-0.3756), road.FRONT, (0, 0.003, 0))
    _fridge_door(p, "DoorLeft", "left")
    _fridge_door(p, "DoorRight", "right")
    p.trait("power")
    return p


# ===== Three-bowl sink =============================================================================================
BOWLS = (-0.43, 0.0, 0.43)


def _bowls(p):
    """The three bowls hung in the deck, each open with a floor and a drain."""
    for x in BOWLS:
        kit.frame(p, STEEL, kit.rrect(x - 0.205, x + 0.205, -0.27, 0.23, 0.04, seg=2),
                  kit.rrect(x - 0.19, x + 0.19, -0.255, 0.215, 0.03, seg=2), "z", 0.881, 0.6, bev=0.004)
        kit.slab(p, STEEL, kit.rrect(x - 0.195, x + 0.195, -0.26, 0.22, 0.03, seg=2), "z", 0.595, 0.612, bev=0.003)
        turn(p, "rubber", [(0.611, 0.03), (0.6135, 0.026)], (x, 0.03), n=10)


def _sink_pipes(p):
    """A waste from every bowl into one pipe under them, which turns down to the floor."""
    for x in BOWLS:
        rod(p, DARK, (x, 0.03, 0.6), (x, 0.03, 0.42), 0.022, n=8)
    rod(p, DARK, (-0.445, 0.03, 0.43), (0.445, 0.03, 0.43), 0.026, n=8)
    lib.sweep(p, DARK, [(0.0, 0.03, 0.43), (0.0, 0.14, 0.43), (0.0, 0.17, 0.38), (0.0, 0.17, 0.0)], 0.028, n=8)
    turn(p, DARK, [(0, 0.055), (0.016, 0.052)], (0.0, 0.17), n=10)


def _sprayer(p):
    """The tap with its swinging spout, and the spring sprayer arched over from a riser with its head on a hook."""
    for x in (-0.3, -0.13):
        rod(p, "siding_grey", (x, 0.325, 1.02), (x, 0.265, 1.02), 0.02, n=8)
        rod(p, "shoe_black", (x, 0.268, 1.02), (x, 0.268, 1.07), 0.008, n=6)
    rod(p, "siding_grey", (-0.3, 0.29, 1.02), (-0.13, 0.29, 1.02), 0.016, n=8)
    lib.sweep(p, "siding_grey", [(-0.215, 0.29, 1.02), (-0.215, 0.25, 1.09), (-0.215, 0.13, 1.1), (-0.215, 0.07, 1.04)], 0.014, n=8)
    x = 0.215
    turn(p, "siding_grey", [(0.879, 0.035), (0.91, 0.03), (0.92, 0.017), (1.22, 0.017)], (x, 0.28), n=10)
    lib.sweep(p, "siding_grey", [(x, 0.28, 1.21), (x, 0.265, 1.34), (x, 0.2, 1.385), (x, 0.11, 1.39), (x, 0.04, 1.35), (x, 0.02, 1.29)],
              0.008, n=6)
    rod(p, BLACK, (x, 0.02, 1.295), (x, 0.02, 1.1), 0.006, n=5)
    road.coil(p, "siding_grey", (x, 0.02, 1.295), (x, 0.02, 1.1), 0.019, 0.0035, turns=11)
    turn(p, BLACK, [(1.0, 0.038), (1.03, 0.034), (1.07, 0.016), (1.105, 0.014)], (x, 0.02), n=10)
    rod(p, "siding_grey", (x, 0.28, 1.085), (x, 0.035, 1.085), 0.007, n=6)


def dish_station():
    """A three-bowl sink 2.0 x 0.7 on six legs: a deck with a raised edge and a grooved drainboard at each end, three hollow bowls with
    drains, pipes under them to the floor, a back splash carrying the tap, and a spring sprayer arched from a riser to a hook.

    Paint sections: metal_galv -> Deck and bowls; hair_grey -> Deck edge; office_grey -> Legs; siding_grey -> Faucet and
    sprayer; metal_dark -> Pipes; office_dark -> Drain grooves; rubber -> Drains; black -> Spray head and hose; shoe_black ->
    Faucet knobs; porcelain -> Plates
    """
    p = kit.prop("RS_DishStation_01")
    for x in (-0.94, -0.66, 0.66, 0.94):
        for y in (-0.28, 0.28):
            leg(p, CHROME, x, y, 0.87)
    for x in (-0.94, -0.66, 0.66, 0.94):
        rod(p, CHROME, (x, -0.28, 0.26), (x, 0.28, 0.26), 0.012, n=6)
    for y in (-0.28, 0.28):
        rod(p, CHROME, (-0.94, y, 0.26), (-0.66, y, 0.26), 0.012, n=6)
        rod(p, CHROME, (0.66, y, 0.26), (0.94, y, 0.26), 0.012, n=6)
    holes = [(None, kit.rrect(x - 0.195, x + 0.195, -0.26, 0.22, 0.03, seg=2)) for x in BOWLS]
    grooves = [("office_dark", road.rect(s * 0.96 if s < 0 else 0.67, y, -0.67 if s < 0 else 0.96, y + 0.016))
               for s in (-1, 1) for y in (-0.22, -0.11, 0.0, 0.11, 0.2)]
    kit.painted(p, STEEL, road.rect(-0.995, -0.345, 0.995, 0.33), holes + grooves, lambda u, v: (u, v, 0.88), (0, 0, 1),
                depth=(0, 0, -0.028))
    box(p, "hair_grey", (-1.0, -0.352, 0.85), (1.0, -0.322, 0.9), r=0.008, axis="x")
    for x in (-1.0, 0.978):
        box(p, "hair_grey", (x, -0.325, 0.851), (x + 0.022, 0.33, 0.899), r=0.006, axis="y")
    box(p, STEEL, (-0.998, 0.315, 0.851), (0.998, 0.35, 1.15), r=0.008, axis="x")
    _bowls(p)
    _sink_pipes(p)
    _sprayer(p)
    plates(p, (-0.8, -0.02), 0.88 - SINK, 6, r=0.11)
    return p


# ===== Dish machine ================================================================================================
def _plate_rack(p, z):
    """A wire crate on the deck with eight plates standing in it."""
    for h in (z + 0.012, z + 0.075):
        for y in (-0.25, 0.19):
            rod(p, DARK, (-0.255, y, h), (0.255, y, h), 0.006)
        for x in (-0.25, 0.25):
            rod(p, DARK, (x, -0.25, h), (x, 0.19, h), 0.006)
    for x in (-0.25, 0.25):
        for y in (-0.25, 0.19):
            rod(p, DARK, (x, y, z), (x, y, z + 0.078), 0.007)
    for x in (-0.1, 0.0, 0.1):
        rod(p, DARK, (x, -0.25, z + 0.008), (x, 0.19, z + 0.008), 0.006)
    for i in range(8):
        y = -0.2 + 0.05 * i
        kit.disc(p, CHINA, (0.0, y, z + 0.122), 0.11, 0.012, n=16)


def _hood(p):
    """The box hood: four walls and a roof that stand on the deck, guides riding on the two back rails and a bar across its
    front."""
    with p.part("Hood", pivot=(0, 0.3, 1.135), kind="slide", axis="z", limit=0.35):
        kit.frame(p, STEEL, kit.rrect(-0.33, 0.33, -0.34, 0.295, 0.04, seg=2), kit.rrect(-0.31, 0.31, -0.32, 0.275, 0.025, seg=2),
                  "z", 1.375, 0.9 - SINK, bev=0.006)
        road.rounded_slab(p, STEEL, kit.rrect(-0.33, 0.33, -0.34, 0.295, 0.04, seg=2), "z", 1.365, 1.41, 0.014)
        bar_handle(p, BLACK, (-0.24, -0.385, 0.985), (0.24, -0.385, 0.985), (0, 0.047, 0), 0.016)
        for x in (-0.24, 0.24):
            for z in (0.96, 1.075):
                box(p, "office_dark", (x - 0.03, 0.29, z), (x + 0.03, 0.316, z + 0.07), r=0.004)


def dish_machine():
    """A door-type dish machine 0.7 x 0.75. Four legs, a wash tank cabinet with a control strip, a deck with a plate rack, two rails at
    the back joined by a top bar, and Hood that slides 0.35 up them.

    Paint sections: metal_galv -> Hood and tank; hair_grey -> Deck; office_grey -> Legs; siding_grey -> Hood rails; metal_dark
    -> Plate rack; office_dark -> Hood guides; grey_suit -> Control panel; black -> Hood handle; rubber -> Dial needle;
    label_red, plant_green -> Buttons; paper -> Dial face; porcelain -> Plates
    """
    p = kit.prop("RS_DishMachine_01")
    for x in (-0.3, 0.3):
        for y in (-0.31, 0.32):
            leg(p, CHROME, x, y, 0.32, 0.028)
    road.rounded_slab(p, STEEL, kit.rrect(-0.33, 0.33, -0.34, 0.35, 0.03, seg=2), "z", 0.3, 0.86, 0.012)
    road.rounded_slab(p, "hair_grey", kit.rrect(-0.35, 0.35, -0.375, 0.37, 0.035, seg=2), "z", 0.855, 0.9, 0.01)
    marks = [(PAPER, road.circle(-0.18, 0.76, 0.045, 12)), ("rubber", road.rect(-0.185, 0.76, -0.175, 0.8)),
             ("plant_green", road.circle(0.02, 0.76, 0.025, 10)), ("label_red", road.circle(0.11, 0.76, 0.025, 10))]
    road.card(p, "grey_suit", road.rect(-0.27, 0.7, 0.27, 0.82), marks, road.face_front(-0.3406), road.FRONT, (0, 0.003, 0))
    for x in (-0.24, 0.24):
        box(p, "siding_grey", (x - 0.015, 0.316, 0.895), (x + 0.015, 0.345, 1.5), r=0.004)
    rod(p, "siding_grey", (-0.255, 0.33, 1.49), (0.255, 0.33, 1.49), 0.012, n=8)
    _plate_rack(p, 0.9 - SINK)
    _hood(p)
    p.trait("power", "noisy")
    return p


# ===== Wire shelving ===============================================================================================
def _sack(p, x, z, colour, band):
    """A filled sack standing on a shelf, pinched in under a tied neck."""
    rings = []
    for h, sx, sy in ((0, 0.12, 0.11), (0.02, 0.155, 0.145), (0.19, 0.15, 0.135), (0.25, 0.1, 0.09), (0.28, 0.035, 0.035),
                      (0.33, 0.06, 0.04)):
        rings.append(kit.ring("z", z + h, kit.oval(x, 0.0, sx, sy, n=10, p=2.6)))
    kit.skin(p, rings, [colour, band, colour, colour, colour, colour, colour])


def wire_shelf():
    """A chrome wire shelving unit 1.2 x 0.45 x 1.85: four posts, four wire shelves with rims, and on them cans with labels, sacks
    and lidded tubs.

    Paint sections: office_grey -> Posts and shelves; black -> Post caps; metal_galv -> Tins; label_red, label_blue, plant_green
    -> Tin labels; tan_uniform, linen -> Sacks; fabric_red -> Sack bands; paper -> Tubs; food_orange, denim -> Tub lids
    """
    p = kit.prop("RS_WireShelf_01")
    for x in (-0.585, 0.585):
        for y in (-0.21, 0.21):
            leg(p, CHROME, x, y, 1.84, 0.015)
            turn(p, BLACK, [(1.839, 0.019), (1.85, 0.016)], (x, y), n=8)
    shelves = (0.18, 0.7, 1.22, 1.72)
    for z in shelves:
        kit.frame(p, CHROME, road.rect(-0.6, -0.225, 0.6, 0.225), road.rect(-0.574, -0.199, 0.574, 0.199), "z", z + 0.004,
                  z - 0.026, bev=0.003)
        grid(p, CHROME, -0.578, 0.578, -0.202, 0.202, z, 2, 13)
    _sack(p, -0.36, shelves[0] - SINK, "tan_uniform", "fabric_red")
    _sack(p, -0.02, shelves[0] - SINK, "linen", "fabric_red")
    _sack(p, 0.34, shelves[0] - SINK, "tan_uniform", "fabric_red")
    for i in range(8):
        x = -0.48 + 0.137 * i
        can(p, (x, -0.06), shelves[1] - SINK, ("label_red", "label_blue", "plant_green")[i % 3], r=0.062, h=0.17)
    for i, lid in enumerate(("food_orange", "denim", "food_orange")):
        x = -0.36 + 0.36 * i
        turn(p, [PAPER, lid, lid], [(0, 0.12), (0.22, 0.14), (0.225, 0.148), (0.255, 0.146)], (x, 0.0), n=12,
             z=shelves[2] - SINK)
    for i in range(7):
        x = -0.45 + 0.15 * i
        can(p, (x, 0.02), shelves[3] - SINK, ("plant_green", "label_red", "label_blue")[i % 3], r=0.05, h=0.11)
    return p


# ===== Bus cart ====================================================================================================
def _dishes(p, x, z, kind):
    """Dirty dishes in one tub: stacked plates, cups and cutlery."""
    plates(p, (x - 0.07, -0.02), z, 4 if kind == 0 else 3, r=0.09)
    for i in range(3 if kind == 0 else 5):
        at = (x + 0.06 + 0.07 * (i % 2), -0.11 + 0.055 * i)
        turn(p, CHINA, [(0, 0.028), (0.085, 0.036), (0.085, 0.031), (0.01, 0.024)], at, n=10, z=z)
    for i in range(3):
        rod(p, "hair_grey", (x - 0.14, 0.09 + 0.022 * i, z + 0.0028), (x + 0.03, 0.12 + 0.018 * i, z + 0.0028), 0.0045)


def bus_cart():
    """A bussing cart 0.9 x 0.5: four casters, four posts, two rimmed shelves, a push bar at one end, two gray tubs of dirty dishes on
    the top shelf and stacked plates below.

    Paint sections: office_grey -> Frame; metal_galv -> Shelves; hair_grey -> Cutlery; fabric_grey -> Tubs; porcelain -> Dishes;
    metal_dark -> Caster forks; black -> Casters; rubber -> Push grip
    """
    p = kit.prop("RS_BusCart_01")
    for x in (-0.4, 0.4):
        for y in (-0.215, 0.215):
            caster(p, x, y, 0.14)
            rod(p, CHROME, (x, y, 0.135), (x, y, 0.77), 0.016, n=8)
    for z in (0.28, 0.74):
        box(p, STEEL, (-0.415, -0.232, z - 0.02), (0.415, 0.232, z), r=0.015)
        for y in (-0.24, 0.222):
            box(p, CHROME, (-0.42, y, z - 0.024), (0.42, y + 0.018, z + 0.016), r=0.004, axis="x")
        for x in (-0.425, 0.407):
            box(p, CHROME, (x, -0.224, z - 0.023), (x + 0.018, 0.224, z + 0.015), r=0.004, axis="y")
    for y in (-0.19, 0.19):
        lib.sweep(p, CHROME, [(-0.4, y, 0.755), (-0.448, y, 0.82), (-0.45, y, 0.935)], 0.014, n=8)
    rod(p, "rubber", (-0.45, -0.21, 0.935), (-0.45, 0.21, 0.935), 0.018, n=10)
    for kind, x in enumerate((-0.195, 0.195)):
        floor = tub(p, "fabric_grey", x - 0.188, x + 0.188, -0.215, 0.215, 0.74 - SINK, 0.16, wall=0.012)
        _dishes(p, x, floor, kind)
    plates(p, (-0.2, 0.0), 0.28 - SINK, 5, r=0.12)
    plates(p, (0.15, 0.02), 0.28 - SINK, 3, r=0.12)
    return p


MODELS = {
    "RS_PrepTable_01": prep_table, "RS_SandwichUnit_01": sandwich_unit, "RS_KitchenFridge_01": fridge,
    "RS_DishStation_01": dish_station, "RS_DishMachine_01": dish_machine, "RS_WireShelf_01": wire_shelf,
    "RS_BusCart_01": bus_cart,
}

if __name__ == "__main__":
    lib.run(MODELS, "Roadside")
