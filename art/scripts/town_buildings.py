"""The town buildings (buildings.py builds them once per skin). Footprints and openings are those the game's kit and doors expect."""

import math

import props_lib
import common
import wrecks
from bldg_parts import (Plan, Roof, SLOT_BASE, SLOT_DOOR, SLOT_FLOOR, SLOT_ROOF, SLOT_TRIM, SLOT_WALL, THICK, chimney, corner_boards, door, dress, face, facing_y, paint_band,
                        floors, gable, porch, rail, steps, walls, win, window)
from shapes import (BLACK, CLEAR_GLASS, HINGE, above_ground, hinge_barrel, CLOTH_RED, CONCRETE, METAL_DARK, METAL_GALV, PAINT_WHITE, RUBBER, WOOD_GREY, WOOD_LIGHT, chamfer_box, hull,
                    prism_x, prism_y, tube)

Prop = props_lib.Prop
rod = props_lib.rod
FLOOR = "Floor"


def slab(p, w, d, z0, z1):
    chamfer_box(p, SLOT_BASE, (0, 0, (z0 + z1) / 2), (w, d, z1 - z0), 0.06)


def trailer_shell(p, plan):
    """Raised body with rounded eaves, a coloured stripe and a skirt."""
    sides = {"front": [(2.0, 1.0, 0, 2.06), win(5.0, 1.2), win(9.0, 1.2), win(12.0, 0.9)],
             "back": [win(2.0, 1.0), win(6.0, 1.2), win(10.0, 1.2)], "left": [win(1.0, 1.0, 1.0, 1.0)], "right": [win(1.35, 0.9)]}
    walls(p, plan, 2.5, sides)
    dress(p, plan, sides, floor=0.01, front=("trailer", "porcelain"))
    floors(p, plan, (0.01, 2.5))
    hw, hd = plan.w / 2, plan.d / 2
    trailer_skirt(p, plan)
    top = plan.z0 + 2.5
    trailer_roof(p, top)


def trailer_skirt(p, plan):
    """The skirt under the shell; when panels are gone the piers show in the gaps."""
    hw, hd = (plan.w + 0.1) / 2, (plan.d + 0.1) / 2
    if not wrecks.ACTIVE.get("skirt"):
        p.box(SLOT_TRIM, (0, 0, 0.25), (hw * 2, hd * 2, 0.5))
        return
    p.box(SLOT_TRIM, (0, 0.9, 0.25), (hw * 2, hd * 2 - 1.8, 0.5))
    for x0, x1 in ((-hw, -4.1), (-2.2, 0.4), (3.4, hw)):
        p.box(SLOT_TRIM, ((x0 + x1) / 2, -hd + 0.05, 0.25), (x1 - x0, 0.1, 0.5))
    for x in (-3.2, 1.3, 2.6):
        p.box(CONCRETE, (x, -1.5, 0.25), (0.45, 0.45, 0.5))
    with above_ground(p):                                                  # the panels that came off
        rod(p, SLOT_TRIM, (0.6, -hd - 0.75, 0.02), (2.4, -hd - 0.35, 0.02), 0.5, 0.05)
        rod(p, SLOT_TRIM, (-3.9, -hd - 0.5, 0.02), (-2.6, -hd, 0.45), 0.45, 0.05)


def trailer_roof(p, top):
    """The rounded-eave roof; a damaged one has lost a stretch of its front half."""
    lift = 0.16
    profile = ((-2.15, top + lift), (-1.5, top + 0.42), (0, top + 0.55), (1.5, top + 0.42), (2.15, top + lift))
    hole = wrecks.ACTIVE.get("trailer_roof")
    if not hole:
        prism_x(p, SLOT_ROOF, [(-2.15, top), *profile, (2.15, top)], -7.35, 7.35)
        return
    for n, (a, b) in enumerate(zip(profile, profile[1:])):
        if n == 1:
            wrecks.holed_slope(p, SLOT_ROOF, prism_x, a, b, (-7.35, 7.35), hole, 0.14)
        else:
            prism_x(p, SLOT_ROOF, [a, b, (b[0], b[1] - 0.14), (a[0], a[1] - 0.14)], -7.35, 7.35)
    for x0, x1 in ((-7.35, -7.2), (7.2, 7.35)):
        prism_x(p, SLOT_ROOF, [(-2.15, top), *profile, (2.15, top)], x0, x1)
    wrecks.rust_on_slope(p, prism_x, profile[1], profile[2], ((-6.5, -4.2, 0.1, 0.8), (3.9, 6.6, 0.06, 0.5)))


def trailer_fittings(p):
    """Door landing and steps, roof air conditioner, propane tank, hitch and a pair of wheels behind the skirt."""
    x = -4.55
    p.box(WOOD_GREY, (x, -2.4, 0.46), (1.4, 1.1, 0.1))
    for sx in (-0.6, 0.6):
        p.box(WOOD_GREY, (x + sx, -2.85, 0.22), (0.1, 0.1, 0.44))
    steps(p, x, -2.89, 1.2, 2, 0.17, run=0.25)
    for sx in (-0.66, 0.66):
        rail(p, (x + sx, -2.9), (x + sx, -1.95), z=1.35, gap=0.45, base=0.5)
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
    hd = 3.6 / 2 + THICK / 2
    for y in (-hd, hd):                                                    # the stripe is the wall's own surface; painted last, see paint_band
        paint_band(p, SLOT_WALL, CLOTH_RED, 0.84, 1.06, facing_y(y))
    return p


# The garage door is one rigid panel behind the jambs. Two arms carry it on pins inside the garage: it swings up about them, most of it out over the
# drive, and ends flat under the lintel.
DOOR_X = (-2.397, 2.597)
DOOR_Y = (-2.872, -2.832)                                                  # just inside the wall's inner face
ARM_PIN = (-2.452, 1.81)                                                   # (y, z) of the pins the arms turn on
LIGHTS = tuple((-1.75 + i * 1.23 - 0.39, -1.75 + i * 1.23 + 0.39) for i in range(4))
LIGHT_Z = (1.88, 2.08)


def rollup_door(p):
    """The one-piece tilt-up door with its row of windows, on two sprung arms."""
    wrecked = wrecks.ACTIVE.get("rollup")
    lows = (0.95, 1.5) if wrecked else (0.105, 0.105)
    (y0, y1), (py, pz), (x0, x1) = DOOR_Y, ARM_PIN, DOOR_X
    pins = [(x + way * 0.073, way) for x, way in ((x0, -1), (x1, 1))]
    for x, way in pins:
        arm_stand(p, x, way)
    with p.part("Door", pivot=(0.1, py, pz), kind=HINGE, axis="x", limit=-90.0):
        hull(p, SLOT_DOOR, [(x, d, h) for x, low in ((x0, lows[0]), (x1, lows[1])) for d in (y0, y1) for h in (low, LIGHT_Z[0])])
        door_lights(p)
        p.box(SLOT_DOOR, (0.1, (y0 + y1) / 2, (LIGHT_Z[1] + 2.34) / 2), (x1 - x0, y1 - y0, 2.34 - LIGHT_Z[1]))
        for x, way in pins:
            sprung_arm(p, x, way)
        if not wrecked:
            p.box(METAL_GALV, (0.1, y0 - 0.02, 0.6), (0.3, 0.04, 0.06))
    if wrecked:                                                            # the torn-off foot of the door, propped beside the doorway
        rod(p, SLOT_DOOR, (-3.0, -4.2, 0.12), (-2.95, -3.14, 1.7), 0.5, 0.08)
    for x in (-2.52, 2.72):
        p.box(SLOT_TRIM, (x, -3.1, 1.16), (0.18, 0.14, 2.32))
    p.box(SLOT_TRIM, (0.1, -3.11, 2.41), (5.5, 0.15, 0.2))


def door_lights(p):
    """The band of the door that holds its windows: the wood between them, a closed pane in each and a frame round it outside."""
    (y0, y1), (low, high), mid = DOOR_Y, LIGHT_Z, sum(LIGHT_Z) / 2
    edges = [DOOR_X[0], *[x for pair in LIGHTS for x in pair], DOOR_X[1]]
    for a, b in zip(edges[::2], edges[1::2]):
        p.box(SLOT_DOOR, ((a + b) / 2, (y0 + y1) / 2, mid), (b - a, y1 - y0, high - low))
    for a, b in LIGHTS:
        p.box(CLEAR_GLASS, ((a + b) / 2, (y0 + y1) / 2, mid), (b - a + 0.01, 0.008, high - low + 0.01))
        for z in (low, high):
            p.box(SLOT_TRIM, ((a + b) / 2, y0 - 0.005, z), (b - a + 0.12, 0.012, 0.05))
        for x in (a - 0.035, b + 0.035):
            p.box(SLOT_TRIM, (x, y0 - 0.005, mid), (0.05, 0.012, high - low - 0.05))


def arm_stand(p, x, way):
    """The post inside the jamb that holds an arm's pin, braced back to the side wall, and the pin's two fixed knuckles."""
    py, pz = ARM_PIN
    post = x + way * 0.06
    p.box(METAL_DARK, (post, py, (pz + 0.14) / 2), (0.06, 0.08, pz - 0.06))
    wall = way * 3.08 + 0.0
    p.box(METAL_DARK, ((post + wall) / 2, py, 1.2), (abs(wall - post), 0.05, 0.06))
    hinge_barrel(p, METAL_GALV, (x - 0.03, py, pz), (x + 0.03, py, pz), 0.012, False, knuckles=3)


def sprung_arm(p, x, way):
    """The arm from the pin to the door's edge, its lug on the back of the door and the coil spring wound along it."""
    py, pz = ARM_PIN
    y1 = DOOR_Y[1]
    hinge_barrel(p, METAL_GALV, (x - 0.03, py, pz), (x + 0.03, py, pz), 0.012, True, knuckles=3)
    p.box(METAL_GALV, (x, (py + y1) / 2, pz), (0.018, py - y1, 0.04))
    p.box(METAL_GALV, (x - way * 0.044, y1 + 0.008, pz), (0.106, 0.016, 0.09))
    for k in range(6):
        p.cyl(METAL_DARK, (x, y1 + 0.07 + k * 0.045, pz), 0.031, 0.028, n=8, axis="y")


def garage():
    """A one-car detached garage: gable to the street, a one-piece tilt-up door with windows and a lamp over it."""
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
    for z in (3.15, 3.25, 3.35):                                          # louvres
        p.box(METAL_DARK, (0, -3.175, z), (0.56, 0.02, 0.05))
    tube(p, METAL_DARK, [(0.1, -3.11, 2.7), (0.1, -3.32, 2.76), (0.1, -3.36, 2.66)], [0.03] * 3)
    hull(p, METAL_DARK, [(0.1 + x, -3.34 + y, 2.56) for x in (-0.06, 0.06) for y in (-0.05, 0.05)] + [(0.1, -3.36, 2.68)])
    p.slot(FLOOR, (0, 0, 0.1), (6.0, 5.6, 2.7))
    return p


def town_house():
    """A small-town cottage: steep side gable, a covered stoop by the door, shutters and a brick chimney."""
    p = Prop("GB_TownHouse")
    plan = Plan(10.0, 8.0, 0.0)
    slab(p, 10.5, 8.5, -0.35, 0.1)
    sides = {"front": [(1.0, 1.0, 0.9, 1.2), (3.8, 1.2, 0, 2.35), (7.0, 1.0, 0.9, 1.2)], "back": [win(2.0), win(6.0)],
             "left": [win(2.0), win(5.5)], "right": [win(2.0), win(5.5)]}
    walls(p, plan, 2.8, sides)
    dress(p, plan, sides, floor=0.25, front=("craftsman", "navy"))
    floors(p, plan, (0.25, 2.8))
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


def diner_roof(p):
    """The flat roof; a damaged one has fallen in over the right-hand booths."""
    if not wrecks.ACTIVE.get("diner"):
        p.box(SLOT_ROOF, (0, 0, 3.55), (18.0, 8.0, 0.24))
        return
    x0, x1, y0, y1 = 1.4, 6.6, -3.6, 0.2
    for ax, bx, ay, by in ((-9.0, x0, -4.0, 4.0), (x1, 9.0, -4.0, 4.0), (x0, x1, -4.0, y0), (x0, x1, y1, 4.0)):
        p.box(SLOT_ROOF, ((ax + bx) / 2, (ay + by) / 2, 3.55), (bx - ax, by - ay, 0.24))
    for x in (2.6, 4.0, 5.4):
        p.box(WOOD_GREY, (x, (y0 + y1) / 2, 3.48), (0.16, y1 - y0 + 0.2, 0.12))
    hull(p, SLOT_ROOF, [(x, y, z) for x in (x0 + 0.2, x0 + 2.4) for y, z in ((y1 + 0.02, 3.53), (y1 + 0.02, 3.43), (y0 + 1.2, 1.6), (y0 + 1.2, 1.5))])


def diner_front(p):
    """The stainless parapet, red bands, the door awning and the tall pole sign."""
    wrecked = wrecks.ACTIVE.get("diner")
    for y in (-4.12, 4.12):
        for x0, x1 in ((-9.25, 1.0), (7.0, 9.25)) if wrecked and y < 0 else ((-9.25, 9.25),):
            p.box(METAL_GALV, ((x0 + x1) / 2, y, 3.45), (x1 - x0, 0.3, 0.5))
    if wrecked:                                                            # the fallen length of parapet leans from the ground to the roof
        rod(p, METAL_GALV, (1.3, -5.6, 0.12), (6.8, -4.3, 2.3), 0.5, 0.2)
    for x in (-9.12, 9.12):
        p.box(METAL_GALV, (x, 0, 3.45), (0.3, 7.94, 0.5))
    for x in (-9.14, 9.14):
        for y in (-4.14, 4.14):
            p.cyl(METAL_GALV, (x, y, 1.74), 0.16, 3.28, n=8)
    if wrecked:                                                            # the awning is down, leaning on the wall beside the door
        hull(p, CLOTH_RED, [(x, y, z) for x in (-3.5, -1.4) for y, z in ((-5.0, 0.0), (-4.88, 0.0), (-4.2, 1.0), (-4.1, 0.95))])
    else:
        prism_x(p, CLOTH_RED, [(-4.39, 2.35), (-4.39, 2.47), (-4.1, 2.85), (-4.1, 2.73)], -1.55, 0.75)
    p.box(METAL_DARK, (-6.0, -4.2, 4.95), (0.22, 0.14, 2.6))
    diner_sign(p, 0.3 if wrecked else 0.0)


def diner_bands(p):
    """The red along the foot of the front wall and round the parapet, both in the surface; painted last, see paint_band."""
    paint_band(p, SLOT_WALL, CLOTH_RED, 0.14, 0.55, facing_y(-4.0 - THICK / 2))
    for y in (-4.27, 4.27):
        paint_band(p, METAL_GALV, CLOTH_RED, 3.38, 3.52, facing_y(y))


def diner_sign(p, tip):
    """The lit sign on its pole; a damaged one has slipped round, lost letters and gone dark."""
    def at(x, y, z):
        return (-6.0 + x * math.cos(tip) + z * math.sin(tip), y, 6.3 - x * math.sin(tip) + z * math.cos(tip))

    def block(colour, cx, y0, y1, cz, w, h):
        hull(p, colour, [at(cx + sx * w / 2, y, cz + sz * h / 2) for sx in (-1, 1) for y in (y0, y1) for sz in (-1, 1)])

    block(CLOTH_RED, 0.0, -4.37, -4.03, 0.25, 3.2, 1.1)
    block(BLACK if tip else "glow_cyan", 0.0, -4.4, -4.36, 0.25, 2.6, 0.6)
    for i in (0, 3) if tip else range(4):
        block(PAINT_WHITE, -0.9 + i * 0.6, -4.42, -4.39, 0.25, 0.36, 0.34)
    if not tip:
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
    dress(p, plan, sides, trim=METAL_GALV, floor=0.15, front=("diner", "office_grey", 0.95))
    p.box(CONCRETE, (-0.4, -4.35, 0.075), (1.9, 0.3, 0.15))
    floors(p, plan, (0.15,))
    diner_roof(p)
    chamfer_box(p, METAL_GALV, (4.0, 1.0, 3.85), (2.2, 1.6, 0.44), 0.08)
    diner_front(p)
    diner_booths(p)
    diner_bands(p)
    return p
