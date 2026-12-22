"""The farm buildings (buildings.py builds them once per skin). Footprints and openings are those the game's kit and doors expect."""

import math

import doors
import props_lib
import common
import wrecks
from bldg_parts import (Plan, Roof, SLOT_BASE, SLOT_DOOR, SLOT_FLOOR, SLOT_ROOF, SLOT_TRIM, SLOT_WALL, chimney, corner_boards, door, dress, face,
                        floors, gable, porch, rail, steps, walls, win, window)
from shapes import (BLACK, HINGE, hinge_barrel, METAL_DARK, METAL_GALV, PAINT_WHITE, ROOF_RED, RUST_DARK, WOOD_DARK, WOOD_GREY, WOOD_LIGHT, chamfer_box, disc_y,
                    hull, prism_x, prism_y, tube, turned)

Prop = props_lib.Prop
rod = props_lib.rod
INSIDE = "Inside"
FLOOR = "Floor"


def slab(p, w, d, z0, z1):
    chamfer_box(p, SLOT_BASE, (0, 0, (z0 + z1) / 2), (w, d, z1 - z0), 0.06)


# The farmhouse stair, rising toward +x in the middle of the house: where it starts, its near edge, and the two floors it joins.
STAIR_X, STAIR_Y, STAIR_W = -5.0, 0.4, 0.9
RISERS, TREAD = 14, 0.265
FOOT, LANDING = 0.248, 2.758
RISE = (LANDING - FOOT) / RISERS
OPEN_FROM = 2                                                              # the step where the upper floor opens: 2.0 m of headroom above it


def stair_hole():
    """The opening in the upper floor over the stair: (x0, x1, y0, y1)."""
    return (STAIR_X + OPEN_FROM * TREAD, STAIR_X + (RISERS - 1) * TREAD, STAIR_Y, STAIR_Y + STAIR_W)


def stairs(p):
    """Thirteen treads up to the upper floor, a railing on both sides of the flight and round three sides of the opening."""
    for i in range(1, RISERS):
        x, top = STAIR_X + (i - 0.5) * TREAD, FOOT + i * RISE
        p.box(SLOT_TRIM, (x, STAIR_Y + STAIR_W / 2, (FOOT - 0.01 + top - 0.04) / 2), (TREAD, STAIR_W - 0.02, top - FOOT - 0.03))
        p.box(WOOD_LIGHT, (x, STAIR_Y + STAIR_W / 2, top - 0.02), (TREAD + 0.004, STAIR_W, 0.04))
    end = STAIR_X + (RISERS - 1) * TREAD
    for y in (STAIR_Y + 0.05, STAIR_Y + STAIR_W - 0.05):
        for i in (1, 5, 9, 13):
            x = STAIR_X + (i - 0.5) * TREAD
            p.box(WOOD_DARK, (x, y, FOOT + i * RISE + 0.44), (0.07, 0.07, 0.9))
        for i in (3, 7, 11):
            x = STAIR_X + (i - 0.5) * TREAD
            p.box(WOOD_DARK, (x, y, FOOT + i * RISE + 0.44), (0.035, 0.035, 0.88))
        rod(p, WOOD_DARK, (STAIR_X + 0.5 * TREAD, y, FOOT + RISE + 0.9), (end - 0.5 * TREAD, y, FOOT + 13 * RISE + 0.9), 0.06, 0.06)
    x0, x1, y0, y1 = stair_hole()
    for a, b in (((x0 - 0.05, y0 - 0.05), (x1, y0 - 0.05)), ((x0 - 0.05, y1 + 0.05), (x1, y1 + 0.05)), ((x0 - 0.05, y0 - 0.05), (x0 - 0.05, y1 + 0.05))):
        guard_rail(p, a, b)


def guard_rail(p, a, b):
    """A waist-high rail on posts along an edge of the upper floor."""
    n = max(int((abs(b[0] - a[0]) + abs(b[1] - a[1])) / 0.4 + 0.5), 1)
    for i in range(n + 1):
        x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
        p.box(WOOD_DARK, (x, y, LANDING + 0.46), (0.05, 0.05, 0.93))
    rod(p, WOOD_DARK, (a[0], a[1], LANDING + 0.95), (b[0], b[1], LANDING + 0.95), 0.07, 0.06)


def farmhouse():
    """American I-house: two storeys under one gable, a deep porch across the west half and a tall brick chimney."""
    p = Prop("FM_Farmhouse")
    plan, up = Plan(24.0, 18.0, 0.0), Plan(24.0, 18.0, 2.7)
    slab(p, 24.6, 18.6, -0.4, 0.1)
    low = {"front": [(2.5, 1.2, 0, 2.35)] + [win(o) for o in (6.0, 9.5, 13.0, 17.0, 20.5)],
           "back": [(3.0, 1.2, 0, 2.2)] + [win(o) for o in (7.0, 11.0, 15.0, 19.0)],
           "left": [win(4.0), win(9.0), win(13.5)], "right": [(5.0, 1.2, 0, 2.2), win(10.0), win(14.0)]}
    high = {"front": [win(o) for o in (4.0, 8.5, 13.0, 17.5, 21.0)], "back": [win(o) for o in (4.0, 9.0, 14.0, 19.0)],
            "left": [win(5.0), win(11.0)], "right": [win(5.0), win(11.0)]}
    for level, sides in ((plan, low), (up, high)):
        walls(p, level, 2.7, sides)
        dress(p, level, sides, floor=0.25, front=("farmhouse", "barn_red"))
    floors(p, plan, (0.25, 2.76, 5.4), holes={2.76: stair_hole()})
    stairs(p)
    corner_boards(p, plan, 5.4)
    gable(p, plan, Roof(5.4, 3.6, 0.7, "x"))
    porch(p, -12.45, 0.5, -9.12, 2.9, (-12.0, -10.1, -7.6, -5.0, -2.4, 0.0), 2.95)
    for a, b in ((-12.0, -10.1), (-7.6, 0.0)):
        rail(p, (a, -11.84), (b, -11.84))
    steps(p, -8.9, -12.0, 1.9, 4, 0.0625)
    chimney(p, 8.5, 2.0, 5.2, 9.7)
    return p


RIDGE = 10.05                                   # low, so the cupolas stand clear of the roof inside the original height
KNEE, KNEE_Z = 11.8, 8.4                          # where the gambrel breaks from its steep lower slope to the shallow upper one
EAVE, EAVE_Z = 13.8, 5.2


def barn_roof_top(x):
    """Height of the gambrel roof's upper face at x."""
    ax = abs(x)
    if ax >= KNEE:
        return EAVE_Z + (EAVE - ax) * (KNEE_Z - EAVE_Z) / (EAVE - KNEE)
    return KNEE_Z + (KNEE - ax) * (RIDGE - KNEE_Z) / KNEE


def gable_outline(x0, x1, z0):
    """The (x, z) outline of a piece of gambrel gable wall between x0 and x1, from z0 up into the roof."""
    xs = [x0] + [x for x in (-KNEE, 0.0, KNEE) if x0 < x < x1] + [x1]
    return [(x0, z0), (x1, z0)] + [(x, barn_roof_top(x) - 0.12) for x in reversed(xs)]


def gambrel_sheet(p, colour, y0, y1, thick, drop=0.0, holes=None, over=0.0):
    """The four slopes of the gambrel roof from y0 to y1; `holes` maps a slope number (0 = lower left) to a hole in it."""
    line = [(-EAVE - over, EAVE_Z), (-KNEE, KNEE_Z), (0.0, RIDGE), (KNEE, KNEE_Z), (EAVE + over, EAVE_Z)]
    for n, ((ax, az), (bx, bz)) in enumerate(zip(line, line[1:])):
        if n in (holes or {}):
            wrecks.holed_slope(p, colour, prism_y, (ax, az - drop), (bx, bz - drop), (y0, y1), holes[n], thick)
        else:
            prism_y(p, colour, [(ax, az - drop), (bx, bz - drop), (bx, bz - thick - drop), (ax, az - thick - drop)], y0, y1)


def barn_window(p, plan, side, u):
    window(p, plan, side, (u, 1.0, 1.6, 1.2))


def braced_leaf(p, x0, x1, z0, z1, y):
    """A plank door with a white frame, middle rail and two X braces, its outer face at y."""
    w, h, cx = x1 - x0, z1 - z0, (x0 + x1) / 2
    p.box(SLOT_DOOR, (cx, y + 0.07, (z0 + z1) / 2), (w, 0.14, h))
    for x in (x0 + 0.13, x1 - 0.13):
        p.box(PAINT_WHITE, (x, y - 0.02, (z0 + z1) / 2), (0.24, 0.08, h - 0.02))
    for z in (z0 + 0.13, (z0 + z1) / 2, z1 - 0.13):
        p.box(PAINT_WHITE, (cx, y - 0.012, z), (w - 0.3, 0.06, 0.22))
    half = (h - 0.48) / 2
    for base in (z0 + 0.24, (z0 + z1) / 2):
        rod(p, PAINT_WHITE, (x0 + 0.24, y - 0.01, base), (x1 - 0.24, y - 0.01, base + half), 0.18, 0.05)
        rod(p, PAINT_WHITE, (x0 + 0.24, y - 0.02, base + half), (x1 - 0.24, y - 0.02, base), 0.18, 0.05)


def fallen_leaf(p, x0, x1):
    """A sliding door off its track: it stands on the ground beside the doorway, leaning on the wall."""
    section = ((-16.5, 0.0), (-16.36, 0.0), (-15.2, 4.62), (-15.125, 4.52))
    hull(p, SLOT_DOOR, [(x, y, z) for x in (x0, x1) for y, z in section])
    for a, b in ((x0 + 0.15, x1 - 0.15), (x1 - 0.15, x0 + 0.15)):
        rod(p, PAINT_WHITE, (a, -16.45, 0.35), (b, -15.4, 4.2), 0.2, 0.06)


def hung_leaf(p, x0, x1):
    """A big sliding door with its two hangers: a wheel on top of the track, a strap down its face and a shoe on the leaf."""
    braced_leaf(p, x0, x1, 0.104, 5.006, -15.33)
    for x in (x0 + 0.5, x1 - 0.5):
        p.box(METAL_DARK, (x, -15.388, 4.9), (0.14, 0.11, 0.1))
        p.box(METAL_DARK, (x, -15.439, 5.075), (0.12, 0.012, 0.44))
        p.cyl(METAL_DARK, (x, -15.401, 5.261), 0.05, 0.085, n=12, axis="y")


def barn_doors(p):
    """The two sliding leaves on their track; a damaged barn's left one has come off and leans beside the way in."""
    if wrecks.ACTIVE.get("barn_door"):
        fallen_leaf(p, -8.6, -4.6)
    else:
        doors.slide_door(p, "DoorL", (-2.055, -15.26, 2.5), -4.0, lambda: hung_leaf(p, -4.1, -0.0005))
    doors.slide_door(p, "DoorR", (2.055, -15.26, 2.5), 4.0, lambda: hung_leaf(p, 0.0005, 4.1))


def barn_shell(p, plan):
    """Floor, four hollow walls with the door and window openings, the gables, the loft floor and its posts."""
    slab(p, 26.6, 30.6, -0.4, 0.1)
    fy, by = -15.125, 15.125
    for x0, x1 in ((-13.125, -4.0), (4.0, 13.125)):
        p.box(SLOT_WALL, ((x0 + x1) / 2, fy + 0.125, 2.5), (x1 - x0, 0.25, 5.0))
    for x0, x1, z0 in ((-13.125, -1.0, 5.0), (1.0, 13.125, 5.0), (-1.0, 1.0, 7.0)):
        prism_y(p, SLOT_WALL, gable_outline(x0, x1, z0), fy, fy + 0.25)
    for x0, x1 in ((-13.125, -1.0), (1.0, 13.125)):
        p.box(SLOT_WALL, ((x0 + x1) / 2, by - 0.125, 1.5), (x1 - x0, 0.25, 3.0))
    prism_y(p, SLOT_WALL, gable_outline(-13.125, 13.125, 3.0), by - 0.25, by)
    offsets = (5.0, 12.0, 19.0, 25.0)
    for side, x, ys in (("left", -13.0, [15.0 - u - 0.5 for u in offsets]), ("right", 13.0, [-15.0 + u + 0.5 for u in offsets])):
        for y0, y1 in (((-14.88, -8.2), (-6.4, -5.5), (-4.6, 14.88)) if side in wrecks.ACTIVE.get("barn_gaps", ()) else ((-14.88, 14.88),)):
            p.box(SLOT_WALL, (x, (y0 + y1) / 2, 0.8), (0.25, y1 - y0, 1.6))
        p.box(SLOT_WALL, (x, 0, 4.5), (0.25, 29.76, 3.4))
        edges = [-14.88] + [y + s * 0.5 for y in sorted(ys) for s in (-1, 1)] + [14.88]
        for y0, y1 in zip(edges[::2], edges[1::2]):
            p.box(SLOT_WALL, (x, (y0 + y1) / 2, 2.2), (0.25, y1 - y0, 1.2))
        for u in offsets:
            barn_window(p, plan, side, u)
    barn_loft(p)
    for x in (-6.0, 6.0):
        for y in (-6.5, 0.0, 6.5):
            p.box(SLOT_DOOR, (x, y, 2.5), (0.3, 0.3, 4.86))


def barn_loft(p):
    """The loft floor with its hatch, and the ladder that comes up through it from beside the aisle."""
    x0, x1, y0, y1 = 3.9, 5.1, 9.0, 11.6
    for ax, bx, ay, by in ((-12.9, x0, -14.9, 14.9), (x1, 12.9, -14.9, 14.9), (x0, x1, -14.9, y0), (x0, x1, y1, 14.9)):
        p.box(SLOT_DOOR, ((ax + bx) / 2, (ay + by) / 2, 5.0), (bx - ax, by - ay, 0.2))
    foot, head = (9.4, 0.14), (11.52, 5.6)
    for x in (4.2, 4.8):
        rod(p, SLOT_TRIM, (x, foot[0], foot[1]), (x, head[0], head[1]), 0.08, 0.14)
    for k in range(1, 15):
        f = k / 15.5
        p.box(SLOT_TRIM, (4.5, foot[0] + (head[0] - foot[0]) * f, foot[1] + (head[1] - foot[1]) * f), (0.62, 0.12, 0.05))


def barn_stalls(p):
    """Empty box stalls down both sides, open to the middle aisle, and the slots a game fills."""
    for s, tag in ((-1, "L"), (1, "R")):
        for y in (-13.0, -6.5, 0.0, 6.5, 13.0):
            p.box(SLOT_DOOR, (s * 9.6, y, 0.85), (6.4, 0.18, 1.5))
            p.box(SLOT_DOOR, (s * 6.4, y, 1.15), (0.26, 0.26, 2.1))
        for i, y in enumerate((-9.75, -3.25, 3.25, 9.75)):
            p.slot(f"Stall{tag}{i + 1}", (s * 9.6, y, 0.1), (6.0, 6.2, 2.0))
    p.slot(FLOOR, (0, 0, 0.1), (11.0, 29.0, 4.6))
    p.slot("Loft", (0, 0, 5.1), (18.0, 29.0, 2.6))


def barn_trim(p):
    """Corner boards, barge boards on each gable, the sliding doors and their track, the loft door and the man door."""
    for x in (-13.13, 13.13):
        for y in (-15.13, 15.13):
            p.box(SLOT_TRIM, (x, y, 3.0), (0.34, 0.34, 5.8))
    for y0 in (-15.8, 15.56):
        gambrel_sheet(p, SLOT_TRIM, y0, y0 + 0.24, 0.55, drop=0.05, over=0.012)
    barn_doors(p)
    p.box(METAL_DARK, (0, -15.27, 5.11), (16.4, 0.32, 0.2))
    if not wrecks.ACTIVE.get("barn_door"):
        braced_leaf(p, -1.08, 1.08, 5.21, 7.02, -15.19)
    p.box(SLOT_TRIM, (0, -15.17, 7.12), (2.5, 0.14, 0.2))
    p.box(SLOT_DOOR, (0, 15.06, 1.5), (2.04, 0.1, 3.0))
    for x in (-1.08, 1.08):
        p.box(SLOT_TRIM, (x, 15.15, 1.55), (0.18, 0.12, 3.1))
    p.box(SLOT_TRIM, (0, 15.16, 3.12), (2.4, 0.14, 0.18))


def barn_crown(p):
    """The roof, the wide pointed hay hood over the loft door with its hoist beam, and two broad cupolas."""
    gambrel_sheet(p, SLOT_ROOF, -15.77, 15.77, 0.24, holes=wrecks.ACTIVE.get("gambrel"))
    back = -15.6
    z = barn_roof_top(3.4)
    hull(p, SLOT_ROOF, [(-3.4, back, z + 0.07), (3.4, back, z + 0.07), (0, back, RIDGE + 0.06), (0, -16.8, RIDGE - 0.1), (-2.0, back, z - 0.35), (2.0, back, z - 0.35)])
    for s in (-1, 1):
        rod(p, SLOT_TRIM, (s * 3.38, -15.8, z - 0.05), (0, -16.67, RIDGE - 0.21), 0.24, 0.24)
    p.box(WOOD_DARK, (0, -15.9, 9.45), (0.24, 1.7, 0.24))
    p.box(METAL_DARK, (0, -16.6, 9.15), (0.14, 0.14, 0.4))
    for y in (-7.5, 7.5):
        cupola(p, y, wrecks.ACTIVE.get("cupola_lost") == y)


def cupola(p, y, lost):
    """A small square louvred box on the ridge under a pitched cap; a lost one leaves its curb and a corner post."""
    if lost:
        p.box(SLOT_TRIM, (0, y, 10.02), (2.0, 2.0, 0.16))
        p.box(SLOT_TRIM, (-0.85, y - 0.85, 10.45), (0.18, 0.18, 0.75))
        return
    p.box(SLOT_TRIM, (0, y, 10.21), (1.8, 1.8, 0.76))
    for z in (10.2, 10.36, 10.52):
        for s in (-1, 1):
            p.box(METAL_DARK, (0, y + s * 0.91, z), (1.3, 0.05, 0.08))
            p.box(METAL_DARK, (s * 0.91, y, z), (0.05, 1.3, 0.08))
    prism_y(p, METAL_DARK, [(-1.15, 10.56), (1.15, 10.56), (0, 11.0)], y - 1.1, y + 1.1)


def barn():
    """American gambrel hay barn: the broken roof line, pointed hay hood, two cupolas, white X-braced sliding doors."""
    p = Prop("FM_Barn")
    barn_shell(p, Plan(26.0, 30.0, 0.0))
    barn_stalls(p)
    barn_trim(p)
    barn_crown(p)
    return p


def workshop():
    """A farm workshop: a low wide gable, a lean-to hood over the door, a stovepipe and a work bench under the back window."""
    p = Prop("FM_Workshop")
    plan = Plan(12.0, 10.0, 0.0)
    slab(p, 12.4, 10.4, -0.3, 0.1)
    sides = {"front": [(2.5, 1.2, 0, 2.2), (6.6, 2.4, 1.0, 1.2)], "back": [(8.0, 1.0, 1.0, 1.2)]}
    walls(p, plan, 3.2, sides)
    dress(p, plan, sides, floor=0.12, front=("workshop", "truck_blue"))
    floors(p, plan, (0.12,), colour="concrete")
    corner_boards(p, plan, 3.2)
    gable(p, plan, Roof(3.2, 1.7, 0.5, "x"))
    sag = wrecks.ACTIVE.get("hood", 0.0)
    hull(p, SLOT_ROOF, [(x, y, z - low) for x, low in ((-4.75, 0.0), (-1.25, sag)) for y, z in ((-5.8, 2.62), (-5.8, 2.74), (-5.1, 3.06), (-5.1, 2.94))])
    for x in (-4.6,) if sag else (-4.6, -1.4):
        rod(p, SLOT_TRIM, (x, -5.1, 2.2), (x, -5.7, 2.66), 0.1, 0.1)
    p.box(WOOD_LIGHT, (-2.5, 4.4, 0.95), (2.6, 0.8, 0.1))
    for x in (-3.7, -1.3):
        p.box(WOOD_DARK, (x, 4.4, 0.5), (0.1, 0.7, 0.85))
    p.cyl(METAL_DARK, (3.6, 1.6, 4.3), 0.16, 1.1, n=8)
    hull(p, METAL_DARK, [(3.6 + x, 1.6 + y, 4.8) for x in (-0.26, 0.26) for y in (-0.26, 0.26)] + [(3.6, 1.6, 4.9)])
    p.slot(FLOOR, (0, -0.6, 0.12), (11.2, 8.0, 2.9))
    return p


def shed():
    """A board tool shed: steep little gable, Z-braced plank door, one side window."""
    p = Prop("FM_Shed")
    plan = Plan(3.2, 4.0, 0.0)
    slab(p, 3.5, 4.3, -0.2, 0.05)
    opening = (0.9, 1.2, 0, 2.08)
    walls(p, plan, 2.4, {"front": [opening], "left": [win(1.0, 0.8, 1.0, 0.6)]})
    window(p, plan, "left", win(1.0, 0.8, 1.0, 0.6))
    door(p, plan, "front", opening, floor=0.05)
    for x in (-1.3, -0.95, 0.95, 1.3):
        if (-1, -1) in wrecks.ACTIVE.get("no_corner", ()) and x < 0:
            continue
        p.box(SLOT_TRIM, (x, -2.135, 1.21), (0.06, 0.03, 2.36))
    for y in (-1.2, -0.2, 0.8, 1.6):
        p.box(SLOT_TRIM, (1.735, y, 1.21), (0.03, 0.06, 2.36))
    corner_boards(p, plan, 2.4, 0.16)
    gable(p, plan, Roof(2.4, 0.9, 0.3, "y"), thick=0.12)
    p.slot(FLOOR, (0, 0, 0.05), (2.9, 3.7, 2.3))
    return p


def coop_house(p):
    """The hollow hen house on legs: floor, straw, walls with a pop hole and a nest hatch, roosts and a tin roof."""
    z0, h, t = 0.4, 1.2, 0.06
    p.box(WOOD_GREY, (0, 0.4, z0 + 0.031), (2.392, 1.592, 0.06))
    p.box("hay", (0, 0.4, z0 + 0.075), (2.2, 1.4, 0.03))
    plan = Plan(2.34, 1.54, z0)
    shifted = (("front", [(0.97, 0.4, 0.35, 0.5)]), ("right", [(0.62, 0.3, 0.55, 0.3)]))
    at_y = 0.4
    hw, hd = plan.w / 2, plan.d / 2
    runs = {"front": ((-hw - t / 2, at_y - hd), (hw + t / 2, at_y - hd), t / 2), "back": ((hw + t / 2, at_y + hd), (-hw - t / 2, at_y + hd), t / 2),
            "left": ((-hw, at_y + hd - t / 2), (-hw, at_y - hd + t / 2), -t / 2), "right": ((hw, at_y - hd + t / 2), (hw, at_y + hd - t / 2), -t / 2)}
    holes = dict(shifted)
    for side, (a, b, shift) in runs.items():
        openings = [(off + shift, w, sill, oh) for off, w, sill, oh in holes.get(side, ())]
        props_lib.wall_run(p, SLOT_WALL, a, b, z0, h, openings, thick=t, fill=False, frame=False)
    for x in (-0.22, 0.22):
        p.box(SLOT_TRIM, (x, -0.405, z0 + 0.6), (0.05, 0.04, 0.55))
    p.box(SLOT_TRIM, (0, -0.411, z0 + 0.884), (0.54, 0.05, 0.06))
    for y in (0.7, 1.0):
        p.cyl(WOOD_DARK, (0, y, z0 + 0.55), 0.025, 2.3, n=5, axis="x")
    for x in (-1.0, 1.0):
        for y in (-0.2, 1.0):
            p.box(WOOD_DARK, (x, y, 0.21), (0.1, 0.1, 0.42))
    for s in (-1, 1):
        prism_x(p, SLOT_ROOF, [(0.4 + s * 0.95, 1.6), (0.4, 2.1), (0.4, 2.03), (0.4 + s * 0.95, 1.53)], -1.35, 1.35)
    for x in (-1.17, 1.17):
        prism_x(p, SLOT_WALL, [(-0.39, 1.58), (1.19, 1.58), (0.4, 2.045)], x - 0.028, x + 0.028)


def coop_door(p):
    """The hatch over the pop hole: it slides to the right between a bottom and a top runner."""
    for z in (0.7452, 1.2548):
        p.box(METAL_DARK, (0.21, -0.438, z), (0.9, 0.036, 0.008))
    with p.part("Door", pivot=(0.0, -0.446, 1.0), kind="slide", axis="x", limit=0.42):
        p.box(SLOT_DOOR, (0.0, -0.446, 1.0), (0.42, 0.012, 0.5))
        p.box(METAL_DARK, (-0.15, -0.455, 1.0), (0.04, 0.012, 0.09))


def coop_nest(p):
    """The nest box on the east side, hollow, under a sloped lid."""
    p.box(WOOD_DARK, (1.35, 0.4, 0.95), (0.31, 0.8, 0.04))
    p.box(WOOD_DARK, (1.35, 0.4, 1.37), (0.36, 0.86, 0.04), rot=(0, 10, 0))
    p.box(WOOD_DARK, (1.49, 0.4, 1.16), (0.04, 0.79, 0.4))
    for y in (0.0, 0.8):
        p.box(WOOD_DARK, (1.35, y, 1.16), (0.3, 0.04, 0.39))


def coop_run(p):
    """The hen ramp down from the pop hole and the wire run round it."""
    tilt = math.radians(22)
    top_y, top_z = -0.4, 0.72
    length = (top_z - 0.019) / math.sin(tilt)
    p.box(WOOD_LIGHT, (0.0, top_y - length / 2 * math.cos(tilt), top_z - length / 2 * math.sin(tilt)), (0.4, length, 0.04), rot=(22, 0, 0))
    for k in range(1, 6):
        d = k * length / 6
        p.box(WOOD_DARK, (0.0, top_y - d * math.cos(tilt), top_z - d * math.sin(tilt) + 0.03), (0.36, 0.04, 0.03))
    for x in (-1.2, 1.2):
        for y in (-3.42, -1.9):
            p.box(WOOD_GREY, (x, y, 0.6), (0.08, 0.08, 1.2))
        p.box(WOOD_GREY, (x, -1.9, 1.19), (0.06, 3.0, 0.05))
    p.box(WOOD_GREY, (0, -3.42, 1.195), (2.36, 0.07, 0.045))
    wire = "fabric_grey"
    for i in range(1, 16):
        p.box(wire, (-1.2 + i * 0.15, -3.42, 0.6), (0.012, 0.012, 1.18))
    for j in range(1, 19):
        for x in (-1.2, 1.2):
            p.box(wire, (x, -3.42 + j * 0.16, 0.6), (0.012, 0.012, 1.18))
    for z in (0.1, 0.62):
        p.box(wire, (0, -3.42, z), (2.4, 0.02, 0.016))
        for x in (-1.2, 1.2):
            p.box(wire, (x, -1.9, z), (0.02, 3.0, 0.016))


def coop():
    """A backyard hen house on legs: gable roof, nest box out the side, cleated ramp into a wire run."""
    p = Prop("FM_ChickenCoop")
    coop_house(p)
    coop_door(p)
    coop_nest(p)
    coop_run(p)
    p.slot(INSIDE, (0, 0.4, 0.49), (2.2, 1.4, 1.0))
    p.slot("NestBox", (1.34, 0.4, 0.97), (0.26, 0.74, 0.34))
    return p


OUTHOUSE_DOOR = 1.2
EDGE = 0.94                                    # the outhouse's wall centre lines


def crescent(p, cx, cz, y, r):
    """A crescent moon cut-out: a run of short tapering pieces along an arc, on the face at y."""
    n = 7
    arc = []
    for i in range(n + 1):
        a = math.radians(55 + 250 * i / n)
        thin = r * 0.34 * math.sin(math.pi * i / n) + 0.004
        arc.append(((cx + r * math.cos(a), cz + r * math.sin(a)), (cx + (r - thin) * math.cos(a) + thin * 0.5, cz + (r - thin) * math.sin(a))))
    for (o0, i0), (o1, i1) in zip(arc, arc[1:]):
        prism_y(p, BLACK, [o0, o1, i1, i0], y - 0.0015, y)


def outhouse_walls(p):
    """Board walls with battens, the doorway in front and the vent on the right."""
    e = EDGE
    p.box(SLOT_WALL, (-0.8, -e, 1.2), (0.4, 0.12, 2.4))
    p.box(SLOT_WALL, (0.8, -e, 1.2), (0.4, 0.12, 2.4))
    p.box(SLOT_WALL, (0, -e, 2.3), (1.2, 0.12, 0.2))
    p.box(SLOT_WALL, (0, e, 1.2), (2.0, 0.12, 2.4))
    p.box(SLOT_WALL, (-e, 0, 1.2), (0.12, 1.76, 2.4))
    p.box(SLOT_WALL, (e, 0, 0.85), (0.12, 1.76, 1.7))
    p.box(SLOT_WALL, (e, 0, 2.2), (0.12, 1.76, 0.4))
    for y in (-0.54, 0.54):
        p.box(SLOT_WALL, (e, y, 1.85), (0.12, 0.68, 0.3))
    for t in (-0.62, -0.21, 0.21, 0.62):
        p.box(SLOT_TRIM, (-1.008, t, 1.2), (0.03, 0.05, 2.36))
        p.box(SLOT_TRIM, (t, 1.008, 1.2), (0.05, 0.03, 2.36))
    for t in (-0.62, 0.62):
        p.box(SLOT_TRIM, (1.008, t, 1.2), (0.03, 0.05, 2.36))
    for x in (-0.97, 0.97):
        for y in (-0.97, 0.97):
            p.box(SLOT_TRIM, (x, y, 1.21), (0.1, 0.1, 2.4))
    for x in (-0.665, 0.66):
        p.box(SLOT_TRIM, (x, -1.012, 1.11), (0.11, 0.03, 2.22))
    p.box(SLOT_TRIM, (0, -1.018, 2.27), (1.46, 0.042, 0.13))
    for z in (-0.2, 0.2):
        p.box(SLOT_TRIM, (1.012, 0, 1.85 + z), (0.03, 0.5, 0.06))


def outhouse_roof(p):
    """Two tin slopes with raised ribs, over plank gables."""
    for y0, y1 in ((-1.0, -0.9), (0.9, 1.0)):
        prism_y(p, SLOT_WALL, [(-1.0, 2.39), (1.0, 2.39), (0, 2.87)], y0, y1)
    for s in (-1, 1):
        prism_y(p, SLOT_ROOF, [(s * 1.15, 2.4), (0, 2.91), (0, 2.83), (s * 1.15, 2.32)], -1.15, 1.15)
        for y in (-1.02, -0.51, 0.0, 0.51, 1.02):
            rod(p, RUST_DARK, (s * 1.13, y, 2.405), (s * 0.02, y, 2.9), 0.07, 0.04)
    p.box(RUST_DARK, (0, 0, 2.915), (0.14, 2.26, 0.07))


def outhouse_door(p):
    """The plank door with its Z brace, moon and latch, opening inward on a piano hinge down the inside of the left jamb."""
    hx = -OUTHOUSE_DOOR / 2
    r = 0.012
    inner = -EDGE + 0.06                                                    # the wall's inside face, which the leaf's back is flush with
    x, y = hx + 0.0015, inner + r
    mid = inner - 0.025                                                     # the leaf's middle
    hinge_barrel(p, METAL_DARK, (x, y, 0.06), (x, y, 2.17), r, False)
    with p.part("Door", pivot=(x, y, 0.0), kind=HINGE, axis="z", limit=100):
        hinge_barrel(p, METAL_DARK, (x, y, 0.06), (x, y, 2.17), r, True)
        for i in range(4):
            x0 = hx + 0.003 + i * 0.29825
            p.box(SLOT_DOOR, (x0 + 0.1491, mid, 1.12), (0.298, 0.05, 2.152))
        front = mid - 0.025
        for z in (0.42, 1.5):
            p.box(WOOD_LIGHT, (0, front - 0.012, z), (1.1, 0.028, 0.13))
        rod(p, WOOD_LIGHT, (-0.48, front - 0.009, 0.48), (0.48, front - 0.009, 1.44), 0.11, 0.024)
        for z in (0.42, 1.5):
            p.box(METAL_DARK, (hx + 0.23, front - 0.03, z), (0.45, 0.012, 0.05))
        p.box(METAL_DARK, (0.47, front - 0.02, 1.12), (0.07, 0.044, 0.16))
        crescent(p, 0.03, 1.89, front, 0.15)


def outhouse():
    """A weathered one-hole board privy: gable tin roof, plank door with a crescent moon, skids."""
    p = Prop("FM_Outhouse")
    outhouse_walls(p)
    outhouse_roof(p)
    p.box(SLOT_FLOOR, (0, 0, 0.02), (1.8, 1.8, 0.04))
    chamfer_box(p, WOOD_LIGHT, (0, 0.65, 0.24), (1.6, 0.48, 0.44), 0.03)
    p.cyl(BLACK, (0, 0.62, 0.463), 0.14, 0.014, n=10)
    p.cyl("paper", (-0.68, 0.83, 1.0), 0.07, 0.12, n=8, axis="x")
    p.box(METAL_DARK, (-0.68, 0.855, 1.0), (0.16, 0.06, 0.025))
    for x in (-0.84, 0.84):
        for end in (-1, 1):
            prism_x(p, WOOD_DARK, [(end * 0.99, 0.0), (end * 1.1, 0.0), (end * 1.15, 0.04), (end * 1.12, 0.15), (end * 0.99, 0.15)], x - 0.08, x + 0.08)
    outhouse_door(p)
    p.slot(INSIDE, (0, -0.2, 0.04), (1.6, 1.1, 1.9))
    return p


def well_stones(p):
    """A ring of dressed stones in two courses round an open shaft."""
    n = 10
    for course, (z0, z1, turn) in enumerate(((0.0, 0.47, 0.0), (0.44, 0.9, 0.5))):
        for k in range(n):
            a0, a1 = math.tau * (k + turn) / n, math.tau * (k + 0.985 + turn) / n
            out = 0.87 - 0.02 * ((k + course) % 2)
            hull(p, "rock", [(r * math.cos(a), r * math.sin(a), z + 0.012 * ((k * 3) % 4) * (z > 0.8))
                             for a in (a0, a1) for r in (0.6, out) for z in (z0, z1)])
    rings = [common.ring_z(z, 0, 0, 0.66, 0.66, n=n) for z in (0.0, 0.1)]
    p.loft_rings("navy", rings)


def well():
    """A draw well: stone ring, two posts carrying a little gable roof, a windlass with crank, rope and bucket."""
    p = Prop("FM_Well")
    well_stones(p)
    for s in (-1, 1):
        chamfer_box(p, SLOT_TRIM, (s * 0.8, 0, 1.45), (0.12, 0.12, 1.9), 0.015)
    p.box(SLOT_TRIM, (0, 0, 2.29), (1.8, 0.1, 0.1))
    for s in (-1, 1):
        prism_x(p, SLOT_ROOF, [(s * 0.87, 2.05), (0, 2.42), (0, 2.34), (s * 0.87, 1.97)], -0.97, 0.97)
        for x in (-0.66, -0.22, 0.22, 0.66):
            rod(p, RUST_DARK, (x, s * 0.855, 2.058), (x, s * 0.04, 2.405), 0.05, 0.025)
    p.cyl(WOOD_DARK, (0, 0, 1.75), 0.09, 1.94, n=8, axis="x")
    p.cyl("tan", (0, 0, 1.75), 0.125, 0.5, n=8, axis="x")
    tube(p, METAL_DARK, [(0.95, 0, 1.75), (1.01, 0, 1.75), (1.01, 0, 1.45), (1.09, 0, 1.45)], [0.025] * 4)
    tube(p, "tan", [(0, -0.05, 1.68), (0, -0.05, 1.33)], [0.014, 0.014], n=4)
    p.cyl(WOOD_DARK, (0, -0.05, 1.12), 0.14, 0.28, n=10, top_radius=0.18)
    for z, r in ((1.01, 0.152), (1.23, 0.175)):
        p.cyl(METAL_GALV, (0, -0.05, z), r, 0.035, n=10)
    tube(p, METAL_DARK, [(-0.17, -0.05, 1.24), (-0.1, -0.05, 1.33), (0.1, -0.05, 1.33), (0.17, -0.05, 1.24)], [0.012] * 4, n=4)
    return p


def silo_point(n, k, r):
    """Corner k of the silo's n-sided plan at radius r; facet 0 (corners 0 and 1) faces the front."""
    a = math.tau * (k - 0.5) / n - math.pi / 2
    return r * math.cos(a), r * math.sin(a)


def silo_wall(p, n):
    """The stave wall with its inside face, open at the foot of the front facet, round a concrete floor."""
    out, inner = 2.5, 2.38
    for k in range(n):
        low = 2.2 if k == 0 else 0.0
        hull(p, SLOT_WALL, [(*silo_point(n, i, r), z) for i in (k, k + 1) for r in (out, inner) for z in (low, 14.0)])
    hull(p, SLOT_BASE, [(*silo_point(n, k, 2.4), z) for k in range(n) for z in (0.0, 0.05)])


def silo_bands(p, n):
    """The steel bands; the one below the lintel stops at each side of the doorway."""
    for z in (0.5, 2.3, 4.1, 5.9, 7.7, 9.5, 11.3, 13.1):
        if z > 2.2:
            p.loft_rings(SLOT_TRIM, [common.ring_z(h, 0, 0, r, r, n=n) for h, r in ((z, 2.47), (z, 2.54), (z + 0.14, 2.54), (z + 0.14, 2.47))], cap=False)
            continue
        for k in range(1, n):
            hull(p, SLOT_TRIM, [(*silo_point(n, i, r), h) for i in (k, k + 1) for r in (2.5, 2.54) for h in (z, z + 0.14)])


def silo_door(p, n):
    """The hatch door in the front facet, swinging in."""
    (xa, ya), (xb, _) = silo_point(n, 0, 2.38), silo_point(n, 1, 2.38)

    def at(u, depth, z):
        return (xa + u, ya - depth, z)

    def size(du, depth, dz):
        return (du, depth, dz)

    doors.swing_door(p, at, size, (0.003, xb - xa - 0.004, 0, 2.11), 0.048, 0.0, SLOT_DOOR, SLOT_TRIM, detail=SLOT_TRIM)


def silo():
    """A tower silo: banded staves, a domed cap with a hatch, the unloading chute and ladder up one side."""
    p = Prop("FM_Silo")
    n = 16
    silo_wall(p, n)
    silo_bands(p, n)
    cap = ((13.95, 2.54), (14.1, 2.54), (14.75, 2.1), (15.15, 1.3), (15.35, 0.35), (15.4, 0.1))
    p.loft_rings(SLOT_ROOF, [common.ring_z(z, 0, 0, r, r, n=n) for z, r in cap])
    p.box(SLOT_ROOF, (0, -1.6, 14.95), (0.8, 0.7, 0.5))
    p.box(METAL_DARK, (0, -1.96, 14.95), (0.6, 0.05, 0.34))
    silo_door(p, n)
    for x in (-0.58, 0.58):
        p.box(SLOT_TRIM, (x, -2.54, 1.1), (0.16, 0.12, 2.0))
    p.box(SLOT_TRIM, (0, -2.54, 2.18), (1.32, 0.12, 0.16))
    hull(p, SLOT_ROOF, [(x, y, z) for z in (0.6, 14.05) for x, y in ((2.4, -0.48), (2.54, -0.36), (2.54, 0.36), (2.4, 0.48))])
    for y in (-0.26, 0.26):
        p.box(METAL_DARK, (2.6, y, 7.3), (0.04, 0.05, 13.6))
    for k in range(27):
        p.box(METAL_DARK, (2.6, 0, 0.7 + k * 0.5), (0.03, 0.52, 0.035))
    for z in (0.8, 7.0, 13.8):
        p.box(METAL_DARK, (2.56, 0, z), (0.09, 0.5, 0.05))
    return p


def windmill_tower(p):
    """Four tapering legs with girts and crossed braces, on concrete footings."""
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))

    def at(k, z):
        sx, sy = corners[k % 4]
        half = 1.2 - 0.85 * z / 9.2
        return (sx * half, sy * half, z)

    for k in range(4):
        rod(p, SLOT_WALL, at(k, 0.0), at(k, 9.2), 0.13, 0.13)
        foot = at(k, 0)
        p.box(SLOT_BASE, (foot[0], foot[1], -0.07), (0.34, 0.34, 0.22))
    levels = (1.9, 4.5, 6.9, 9.0)
    for z0, z1 in zip(levels, levels[1:]):
        for k in range(4):
            rod(p, SLOT_TRIM, at(k, z0), at(k + 1, z0), 0.07, 0.07)
            rod(p, METAL_DARK, at(k, z0), at(k + 1, z1), 0.035, 0.035)
            rod(p, METAL_DARK, at(k + 1, z0), at(k, z1), 0.035, 0.035)


def wheel_point(radius, angle, y):
    return (radius * math.sin(angle), y, 9.7 + radius * math.cos(angle))


def sail_wheel(p, y=-1.06, blades=18):
    """The many-bladed wheel: tilted tapered sails held by two rims and six spokes."""
    for k in range(blades):
        a = math.tau * k / blades
        pts = []
        for dy in (0.0, 0.035):
            pts += [wheel_point(0.55, a - 0.075, y - 0.07 + dy), wheel_point(0.55, a + 0.075, y + 0.05 + dy),
                    wheel_point(1.8, a - 0.135, y - 0.1 + dy), wheel_point(1.8, a + 0.135, y + 0.08 + dy)]
        hull(p, SLOT_TRIM, pts)
    for radius in (0.78, 1.5):
        for k in range(12):
            a, b = math.tau * k / 12, math.tau * (k + 1) / 12
            rod(p, METAL_DARK, wheel_point(radius, a, y + 0.07), wheel_point(radius, b, y + 0.07), 0.045, 0.045)
    for k in range(6):
        a = math.tau * k / 6 + 0.26
        rod(p, METAL_DARK, wheel_point(0.1, a, y + 0.075), wheel_point(1.52, a, y + 0.075), 0.05, 0.05)
    disc_y(p, METAL_DARK, (0, y, 9.7), 0.24, 0.24)
    disc_y(p, ROOF_RED, (0, y - 0.15, 9.7), 0.11, 0.1, n=6)


def windmill_head(p):
    """Gearbox, sail wheel and the tail vane that holds the wheel to the wind."""
    chamfer_box(p, METAL_DARK, (0, -0.15, 9.7), (0.6, 0.9, 0.55), 0.12)
    p.cyl(METAL_DARK, (0, -0.8, 9.7), 0.08, 0.55, n=6, axis="y")
    sail_wheel(p)
    rod(p, METAL_DARK, (0, 0.2, 9.82), (0, 2.0, 9.75), 0.09, 0.09)
    rod(p, METAL_DARK, (0, 0.2, 9.5), (0, 1.6, 9.7), 0.04, 0.04)
    prism_x(p, SLOT_TRIM, [(1.3, 9.55), (2.9, 9.15), (2.9, 10.55), (1.3, 10.0)], -0.025, 0.025)
    prism_x(p, ROOF_RED, [(2.5, 9.24), (2.91, 9.135), (2.91, 10.565), (2.5, 10.43)], -0.032, 0.032)


def windmill():
    """American farm water-pumping windmill (Aermotor type): lattice tower, many-bladed wheel, big tail vane, stock tank."""
    p = Prop("FM_Windmill")
    windmill_tower(p)
    n = 12
    tank = ((0.0, 0.92), (0.72, 0.92), (0.72, 0.83), (0.12, 0.83))
    p.loft_rings(SLOT_ROOF, [common.ring_z(z, 0, 0, r, r, n=n) for z, r in tank])
    p.cyl("glass", (0, 0, 0.37), 0.835, 0.5, n=n)
    for z in (0.07, 0.69):
        band = ((z - 0.04, 0.9), (z - 0.04, 0.95), (z + 0.05, 0.95), (z + 0.05, 0.9), (z - 0.04, 0.9))
        p.loft_rings(METAL_GALV, [common.ring_z(h, 0, 0, r, r, n=n) for h, r in band], cap=False)
    rod(p, METAL_GALV, (0, 0, 0.3), (0, 0, 9.4), 0.05, 0.05)
    p.box(SLOT_FLOOR, (0, 0, 8.72), (1.5, 1.5, 0.1))
    p.cyl(METAL_DARK, (0, 0, 9.3), 0.13, 0.4, n=8)
    with turned(p, -68):                                       # turned into the wind from the left, so wheel and tail both show from the front-left
        windmill_head(p)
    return p
