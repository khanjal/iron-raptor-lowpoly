"""The town buildings (buildings.py builds them once per skin). Footprints and openings are those the game's kit and doors expect."""

import props_lib
import common
from bldg_parts import (Plan, Roof, SLOT_BASE, SLOT_DOOR, SLOT_FLOOR, SLOT_ROOF, SLOT_TRIM, SLOT_WALL, chimney, corner_boards, door, dress, face,
                        floors, gable, porch, rail, steps, walls, win, window)
from shapes import (BLACK, CLOTH_RED, CONCRETE, METAL_DARK, METAL_GALV, PAINT_WHITE, RUBBER, WOOD_GREY, WOOD_LIGHT, chamfer_box, hull,
                    prism_x, prism_y, tube)

Prop = props_lib.Prop
rod = props_lib.rod
FLOOR = "Floor"


def slab(p, w, d, z0, z1):
    chamfer_box(p, SLOT_BASE, (0, 0, (z0 + z1) / 2), (w, d, z1 - z0), 0.06)


def trailer_shell(p, plan):
    """Raised body with rounded eaves, a coloured stripe and a skirt."""
    sides = {"front": [(2.0, 0.9, 0, 2.0), win(5.0, 1.2), win(9.0, 1.2), win(12.0, 0.9)],
             "back": [win(2.0, 1.0), win(6.0, 1.2), win(10.0, 1.2)], "left": [win(1.0, 1.0, 1.0, 1.0)], "right": [(1.2, 0.9, 0, 2.0)]}
    walls(p, plan, 2.5, sides)
    dress(p, plan, sides)
    floors(p, plan, (0.15, 2.5))
    hw, hd = plan.w / 2, plan.d / 2
    for y in (-hd - 0.13, hd + 0.13):
        for x0, x1 in ((-hw - 0.12, -hw + 1.9), (-hw + 3.0, hw + 0.12)) if y < 0 else ((-hw - 0.12, hw + 0.12),):
            p.box(CLOTH_RED, ((x0 + x1) / 2, y, plan.z0 + 0.45), (x1 - x0, 0.03, 0.22))
    p.box(SLOT_TRIM, (0, 0, 0.25), (plan.w + 0.1, plan.d + 0.1, 0.5))
    top = plan.z0 + 2.5
    prism_x(p, SLOT_ROOF, [(-2.15, top), (-2.15, top + 0.16), (-1.5, top + 0.42), (0, top + 0.55), (1.5, top + 0.42), (2.15, top + 0.16), (2.15, top)],
            -7.35, 7.35)


def trailer_fittings(p):
    """Door landing and steps, roof air conditioner, propane tank, hitch and a pair of wheels behind the skirt."""
    x = -4.55
    p.box(WOOD_GREY, (x, -2.4, 0.45), (1.4, 1.1, 0.1))
    for sx in (-0.6, 0.6):
        p.box(WOOD_GREY, (x + sx, -2.85, 0.22), (0.1, 0.1, 0.44))
    steps(p, x, -2.9, 1.2, 1, 0.22, run=0.2)
    for sx in (-0.66, 0.66):
        rail(p, (x + sx, -2.9), (x + sx, -1.95), z=1.35, gap=0.45)
    chamfer_box(p, METAL_GALV, (3.5, 0.0, 3.73), (0.9, 0.7, 0.44), 0.06)
    p.box(BLACK, (3.5, -0.36, 3.73), (0.7, 0.03, 0.26))
    for y in (0.38, 0.82):
        p.cyl(METAL_DARK, (7.55, y - 0.1, 0.9), 0.17, 0.7, n=10)
        p.cyl(METAL_GALV, (7.55, y - 0.1, 1.29), 0.08, 0.1, n=8)
    p.box(METAL_DARK, (7.6, 0.5, 0.52), (0.9, 0.7, 0.08))
    for y in (-1.0, 1.0):
        rod(p, METAL_DARK, (7.1, y, 0.45), (10.0, y * 0.1, 0.45), 0.14, 0.12)
    chamfer_box(p, METAL_GALV, (10.15, 0.0, 0.48), (0.4, 0.3, 0.22), 0.05)
    p.box(METAL_DARK, (9.4, 0.0, 0.45), (0.14, 0.56, 0.08))
    p.cyl(METAL_DARK, (9.4, 0.0, 0.3), 0.07, 0.6, n=8)
    for x in (1.0, 2.2):
        for y in (-1.88, 1.88):
            p.cyl(RUBBER, (x, y, 0.3), 0.3, 0.14, n=12, axis="y")
            p.cyl(METAL_GALV, (x, y * 1.04, 0.3), 0.12, 0.06, n=8, axis="y")


def trailer():
    """A single-wide mobile home: long rounded-eave box with a stripe, skirt, door steps, roof unit and a hitch."""
    p = Prop("GB_Trailer")
    trailer_shell(p, Plan(14.0, 3.6, 0.5))
    trailer_fittings(p)
    return p


def rollup_door(p):
    """A closed sectional garage door with a row of lights, in its trim."""
    for k in range(5):
        chamfer_box(p, SLOT_DOOR, (0.1, -2.99, 0.04 + 0.45 * k + 0.22), (5.0, 0.1, 0.445), 0.025)
    for i in range(4):
        x = -1.75 + i * 1.23
        p.box(SLOT_TRIM, (x, -3.045, 2.05), (0.9, 0.03, 0.3))
        p.box(BLACK, (x, -3.062, 2.05), (0.78, 0.02, 0.2))
    p.box(METAL_GALV, (0.1, -3.05, 0.6), (0.3, 0.05, 0.06))
    for x in (-2.47, 2.67):
        p.box(SLOT_TRIM, (x, -3.1, 1.16), (0.18, 0.14, 2.32))
    p.box(SLOT_TRIM, (0.1, -3.11, 2.41), (5.4, 0.15, 0.2))


def garage():
    """A one-car detached garage: gable to the street, a ribbed sectional door with windows and a lamp over it."""
    p = Prop("GB_Garage")
    plan = Plan(6.4, 6.0, 0.0)
    slab(p, 6.8, 6.4, -0.3, 0.1)
    sides = {"front": [(0.8, 5.0, 0, 2.3)], "back": [win(2.5, 1.2, 1.2, 0.8)], "left": [(1.5, 0.9, 0, 2.0)]}
    walls(p, plan, 2.8, sides)
    dress(p, plan, {"back": sides["back"], "left": sides["left"]})
    rollup_door(p)
    corner_boards(p, plan, 2.8)
    gable(p, plan, Roof(2.8, 1.2, 0.4, "y"))
    p.box(SLOT_TRIM, (0, -3.14, 3.25), (0.7, 0.06, 0.4))
    p.box(BLACK, (0, -3.18, 3.25), (0.55, 0.03, 0.27))
    tube(p, METAL_DARK, [(0.1, -3.11, 2.7), (0.1, -3.32, 2.76), (0.1, -3.36, 2.66)], [0.03] * 3)
    hull(p, METAL_DARK, [(0.1 + x, -3.34 + y, 2.56) for x in (-0.06, 0.06) for y in (-0.05, 0.05)] + [(0.1, -3.36, 2.68)])
    p.slot(FLOOR, (0, 0, 0.1), (6.0, 5.6, 2.7))
    return p


def town_house():
    """A small-town cottage: steep side gable, a covered stoop by the door, shutters and a brick chimney."""
    p = Prop("GB_TownHouse")
    plan = Plan(10.0, 8.0, 0.0)
    slab(p, 10.5, 8.5, -0.35, 0.1)
    sides = {"front": [(1.0, 1.0, 0.9, 1.2), (3.8, 1.2, 0, 2.2), (7.0, 1.0, 0.9, 1.2)], "back": [win(2.0), win(6.0)],
             "left": [win(2.0), win(5.5)], "right": [win(2.0), win(5.5)]}
    walls(p, plan, 2.8, sides)
    dress(p, plan, sides)
    floors(p, plan, (0.15, 2.8))
    for off in (1.0, 7.0):
        for u in (off - 0.33, off + 1.33):
            p.box(SLOT_DOOR, (-5.0 + u, -4.16, 1.5), (0.36, 0.07, 1.28))
        p.box(WOOD_LIGHT, (-4.5 + off, -4.23, 0.72), (1.1, 0.24, 0.16))
        p.box("leaf_dark", (-4.5 + off, -4.23, 0.83), (1.0, 0.18, 0.12))
    corner_boards(p, plan, 2.8)
    gable(p, plan, Roof(2.8, 2.6, 0.5, "x"))
    porch(p, -2.9, 0.5, -4.12, 2.08, (-2.7, 0.3), 2.5)
    steps(p, -0.6, -6.2, 1.4, 1, 0.12, run=0.2)
    chimney(p, 3.0, 1.0, 4.1, 6.3, side=0.85)
    return p


def diner_front(p):
    """The stainless parapet, red bands, the door awning and the tall pole sign."""
    for y in (-4.12, 4.12):
        p.box(METAL_GALV, (0, y, 3.45), (18.5, 0.3, 0.5))
        p.box(CLOTH_RED, (0, y * 1.035, 3.45), (18.54, 0.05, 0.14))
    for x in (-9.12, 9.12):
        p.box(METAL_GALV, (x, 0, 3.45), (0.3, 7.94, 0.5))
    for x in (-9.14, 9.14):
        for y in (-4.14, 4.14):
            p.cyl(METAL_GALV, (x, y, 1.74), 0.16, 3.28, n=8)
    prism_y(p, CLOTH_RED, [(-9.1, 0.14), (-1.3, 0.14), (-1.3, 0.55), (-9.1, 0.55)], -4.19, -4.1)
    prism_y(p, CLOTH_RED, [(0.5, 0.14), (9.1, 0.14), (9.1, 0.55), (0.5, 0.55)], -4.19, -4.1)
    prism_x(p, CLOTH_RED, [(-4.39, 2.35), (-4.39, 2.47), (-4.1, 2.85), (-4.1, 2.73)], -1.55, 0.75)
    p.box(METAL_DARK, (-6.0, -4.2, 4.95), (0.22, 0.14, 2.6))
    chamfer_box(p, CLOTH_RED, (-6.0, -4.2, 6.55), (3.2, 0.34, 1.1), 0.1)
    p.box("glow_cyan", (-6.0, -4.38, 6.55), (2.6, 0.04, 0.6))
    for i in range(4):
        p.box(PAINT_WHITE, (-6.9 + i * 0.6, -4.405, 6.55), (0.36, 0.03, 0.34))
    hull(p, "glow_amber", [(-4.4 + x, -4.2 + y, 7.0 + z) for x, y, z in
                           ((0.18, 0, 0), (-0.18, 0, 0), (0, 0.1, 0), (0, -0.1, 0), (0, 0, 0.1), (0, 0, -0.18))])
    rod(p, METAL_DARK, (-4.5, -4.2, 6.9), (-4.35, -4.2, 7.0), 0.06, 0.06)


def diner_booths(p):
    """What the big windows look into: red booths under the glass, tables, and a counter with stools behind."""
    for x in (-7.0, -4.2, 2.2, 5.6):
        p.box(PAINT_WHITE, (x, -3.0, 0.82), (0.8, 1.1, 0.07))
        p.box(METAL_GALV, (x, -3.0, 0.47), (0.12, 0.12, 0.66))
        for s in (-1, 1):
            p.box(CLOTH_RED, (x + s * 0.75, -3.0, 0.42), (0.55, 1.2, 0.55))
            p.box(CLOTH_RED, (x + s * 0.98, -3.0, 0.95), (0.16, 1.18, 0.6))
    p.box(METAL_GALV, (0.5, 1.6, 0.65), (12.0, 0.7, 1.0))
    p.box(PAINT_WHITE, (0.5, 1.6, 1.18), (12.2, 0.9, 0.09))
    for i in range(9):
        x = -4.5 + i * 1.25
        p.cyl(METAL_GALV, (x, 0.7, 0.45), 0.06, 0.62, n=6)
        p.cyl(CLOTH_RED, (x, 0.7, 0.8), 0.22, 0.12, n=8)


def diner():
    """A roadside diner: a long low box in stainless bands and red, a wall of windows onto booths, a lit pole sign."""
    p = Prop("GB_Diner")
    plan = Plan(18.0, 8.0, 0.0)
    slab(p, 18.4, 8.4, -0.3, 0.1)
    sides = {"front": [(7.8, 1.6, 0, 2.2), win(1.0, 2.5, 0.8, 1.8), win(3.8, 3.0, 0.8, 1.8), win(10.2, 3.0, 0.8, 1.8), win(13.6, 3.0, 0.8, 1.8)],
             "back": [(3.0, 1.2, 0, 2.2), win(8.0, 1.0)], "left": [win(3.0, 1.2)], "right": [win(3.0, 1.2)]}
    walls(p, plan, 3.4, sides)
    dress(p, plan, sides, trim=METAL_GALV)
    floors(p, plan, (0.15,))
    p.box(SLOT_ROOF, (0, 0, 3.55), (18.0, 8.0, 0.24))
    chamfer_box(p, METAL_GALV, (4.0, 1.0, 3.85), (2.2, 1.6, 0.44), 0.08)
    diner_front(p)
    diner_booths(p)
    return p
