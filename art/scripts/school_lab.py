"""Science room furniture: lab benches, stools, the fume cupboard, safety fittings, the chemical cabinet and two wall charts.

Run:  blender --python art/scripts/school_lab.py
Sizes are in docs/assets/briefs/school.md. Front is -Y. Floor pieces stand on z = 0; wall pieces have their back at y = 0 and
the middle of the mount at the origin.

LabBench_01 (1.80 x 1.20 x 1.25)  island: black top with a raised drip edge, a bowl with a drain and a tall tap, two double gas
                                  taps, a socket riser, knee space for four stools, drawers (Drawer1, 2) and cupboards (Door1-4)
LabBench_02 (1.80 x 0.66 x 1.08)  wall bench: upstand with sockets, a gas tap, drawers (Drawer1-5) and two cupboards (Door1, 2)
LabBench_03 (1.50 x 0.75 x 1.22)  student table: steel legs, a trough sink with a tap, one double gas tap
LabStool_01, _02                  round steel stool, and one with a back
FumeCupboard_01 (1.22 x 0.83 x 2.45)  base cupboard (DoorLeft, DoorRight), lined chamber with a baffle and lamp, airfoil sill,
                                  a sash that slides up into the head (Sash), controls, duct stub
EyeWash_01                        wall bowl with two spray heads and a push paddle (Lever)
SafetyShower_01 (2.30 high)       standing pipe, rain head, pull handle (Handle), eyewash bowl
ChemCabinet_01 (0.90 x 0.42 x 1.85)  glass doors over bottles on shelves, solid doors below
PeriodicTable_01, BodyChart_01    wall posters, drawn into the sheet
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import school_lib as school
from mathutils import Vector

kit, lib, block = school.kit, school.lib, school.block
YELLOW = "paint_yellow"
GREEN = "tractor_green"
BLUE = "truck_blue"
OAK = "wood_light"
TEAL = "trailer_teal"
CREAM = "enamel_cream"
PAPER = "paper"
RED = "cloth_red"
ORANGE = "food_orange"
SLIDE = "slide"
RESIN, STEEL, DARK, BLACK, WHITE = "black", "metal_galv", "metal_dark", "rubber", "porcelain"
GAS, SHELF = YELLOW, "office_grey"
SAFETY, PIPE = GREEN, YELLOW

PIECES, piece = school.registry()


# ---- shared: trays, tops, taps and cupboards ------------------------------------------------------------------------------------

def tray(p, outer, inner, lo, hi, wall=0.01, round_by=0.02):
    """A box open at the top with rounded upright corners: a drawer, a sink bowl, a cage base."""
    def ring(inset, z):
        outline = kit.rrect(lo[0] + inset, hi[0] - inset, lo[1] + inset, hi[1] - inset, max(round_by - inset, 0.004), seg=1)
        return kit.ring("z", z, outline)

    rings = [ring(0, lo[2]), ring(0, hi[2]), ring(wall, hi[2]), ring(wall, lo[2] + wall)]
    kit.skin(p, rings, [outer, outer, inner, outer, inner])


def bench_top(p, lo, hi, top_z, hole=None, thick=0.036):
    """A black resin top with a raised drip edge all round; `hole` (x0, x1, y0, y1) is cut through for a sink."""
    def ring(inset, z, box=None):
        x0, x1, y0, y1 = box or (lo[0], hi[0], lo[1], hi[1])
        return kit.ring("z", z, kit.rrect(x0 + inset, x1 - inset, y0 + inset, y1 - inset, max(0.02 - inset, 0.004), seg=1))

    z0 = top_z - thick
    rings = [ring(0.004, z0), ring(0, z0 + 0.004), ring(0, top_z + 0.006), ring(0.006, top_z + 0.009),
             ring(0.022, top_z + 0.009), ring(0.03, top_z)]
    if hole:
        rings += [ring(0, top_z, hole), ring(0, z0, hole)]
    kit.skin(p, rings, RESIN, loop=hole is not None)


def sink(p, hole, top_z, depth, colour=STEEL):
    """The bowl hung under a hole in a top, with its drain."""
    x0, x1, y0, y1 = hole
    floor = top_z - depth
    tray(p, colour, colour, (x0 - 0.012, y0 - 0.012, floor - 0.012), (x1 + 0.012, y1 + 0.012, top_z - 0.004), wall=0.014,
         round_by=0.035)
    centre = ((x0 + x1) / 2, (y0 + y1) / 2)
    lib.lathe(p, DARK, [(floor - 0.002, 0.026), (floor + 0.004, 0.022)], centre=centre, n=8)
    lib.lathe(p, BLACK, [(floor + 0.003, 0.009), (floor + 0.006, 0.009)], centre=centre, n=6)


def nozzle(p, tip, way, colour=STEEL, radius=0.008):
    """A serrated hose nozzle from `tip` along the unit direction `way`."""
    tip, way = Vector(tip), Vector(way)
    steps = ((0.0, 1.0), (0.012, 1.4), (0.016, 0.8), (0.028, 1.2), (0.034, 0.8))
    lib.sweep(p, colour, [tip + way * d for d, _ in steps], [radius * r for _, r in steps], n=5)


def gooseneck(p, at, reach, height=0.32):
    """A tall tap standing at `at` whose swan neck reaches `reach` (negative: toward -Y) with a serrated nozzle."""
    x, y, z = at
    lib.lathe(p, STEEL, [(z - 0.004, 0.032), (z + 0.03, 0.026), (z + 0.055, 0.018)], centre=(x, y), n=8)
    path = [(x, y, z + 0.04), (x, y, z + height), (x, y + reach, z + height), (x, y + reach, z + height - 0.09)]
    school.bent_tube(p, STEEL, path, 0.012, bend=0.08, seg=3, n=6)
    nozzle(p, (x, y + reach, z + height - 0.085), (0, 0, -1))
    school.bent_tube(p, STEEL, [(x, y, z + 0.035), (x + 0.04, y, z + 0.045)], 0.007, n=4)
    block(p, WHITE, (x + 0.035, y - 0.01, z + 0.037), (x + 0.085, y + 0.01, z + 0.055), cut=0.004)


def gas_tap(p, at):
    """A double gas tap: a pillar, two nozzles to the sides and two yellow lever handles."""
    x, y, z = at
    lib.lathe(p, STEEL, [(z - 0.004, 0.028), (z + 0.012, 0.022), (z + 0.016, 0.014), (z + 0.075, 0.014)], centre=(x, y), n=8)
    kit.disc(p, STEEL, (x, y, z + 0.075), 0.016, 0.07, n=8, axis="x")
    for s in (-1, 1):
        nozzle(p, (x + s * 0.033, y, z + 0.075), (s, 0, 0))
        lib.lathe(p, STEEL, [(z + 0.08, 0.006), (z + 0.102, 0.006)], centre=(x + s * 0.02, y), n=6)
        block(p, GAS, (x + s * 0.02 - 0.008, y - 0.05, z + 0.098), (x + s * 0.02 + 0.008, y + 0.01, z + 0.11), cut=0.004)


def socket_plate(p, x, y, z, out):
    """A double socket on a face at `y` that looks `out` (-1 or 1) along Y; its slots are drawn in the plate."""
    holes = [(DARK, kit.rrect(x + dx - 0.004, x + dx + 0.004, z - 0.012, z + 0.012, 0.002, seg=1))
             for dx in (-0.04, -0.022, 0.022, 0.04)]
    outline = kit.rrect(x - 0.062, x + 0.062, z - 0.036, z + 0.036, 0.008, seg=1)
    kit.painted(p, WHITE, outline, holes, lambda u, v: (u, y + out * 0.007, v), (0, out, 0), depth=(0, -out * 0.009, 0))


def cupboard(p, colour, x0, x1, z0, z1, front, out, depth):
    """An open carcass whose mouth is at y = `front` and looks `out` (-1 or 1) along Y."""
    back = front - out * depth
    floor = back + out * 0.016

    def ring(inset, y):
        return kit.ring("y", y, kit.rrect(x0 + inset, x1 - inset, z0 + inset, z1 - inset, 0.006, seg=1))

    rings = [ring(0.004, back), ring(0, back + out * 0.004), ring(0, front - out * 0.004), ring(0.004, front),
             ring(0.018, front), ring(0.018, floor)]
    kit.skin(p, rings, [colour] * 4 + [SHELF, colour, SHELF])


def door(p, role, colour, x0, x1, z0, z1, front, out, hinge_left, glazed=False):
    """A door before the mouth of a cupboard, swinging out; its knob by the free edge. A glazed one is a frame round a pane."""
    hinge_x = x0 if hinge_left else x1
    free = x1 - 0.035 if hinge_left else x0 + 0.035
    face = front + out * 0.019
    limit = 105 * out * (1 if hinge_left else -1)
    lo, hi = sorted((front + out * 0.001, face))
    with p.part(role, pivot=(hinge_x, front + out * 0.001, (z0 + z1) / 2), axis="z", limit=limit):
        if glazed:
            outer = kit.rrect(x0, x1, z0, z1, 0.006, seg=1)
            hole = kit.rrect(x0 + 0.045, x1 - 0.045, z0 + 0.045, z1 - 0.045, 0.006, seg=1)
            kit.frame(p, colour, outer, hole, "y", face, front + out * 0.001, bev=0.004)
            kit.pane(p, "y", front + out * 0.01, kit.rrect(x0 + 0.042, x1 - 0.042, z0 + 0.042, z1 - 0.042, 0.006, seg=1), out)
        else:
            kit.block(p, colour, (x0, lo, z0), (x1, hi, z1), r=0.006, bev=0.004)
        knob = z1 - 0.07 if z0 < 0.4 else z0 + 0.12
        kit.block(p, STEEL, (free - 0.008, min(face - out * 0.002, face + out * 0.022), knob - 0.035),
                  (free + 0.008, max(face - out * 0.002, face + out * 0.022), knob + 0.035), r=0.005, bev=0.003)


def drawer(p, role, colour, x0, x1, z0, z1, front, out, depth):
    """A drawer in the mouth of a cupboard: its face, an open lined box behind it, its sides running on the carcass walls, and a bar pull."""
    face = front + out * 0.019
    back = front - out * depth
    lo, hi = sorted((front + out * 0.001, face))
    with p.part(role, pivot=((x0 + x1) / 2, front, (z0 + z1) / 2), kind=SLIDE, axis="y", limit=out * depth * 0.75):
        kit.block(p, colour, (x0, lo, z0), (x1, hi, z1), r=0.006, bev=0.004)
        y0, y1 = sorted((back, front + out * 0.004))
        tray(p, SHELF, SHELF, (x0 + 0.0115, y0, z0 + 0.014), (x1 - 0.0115, y1, z1 - 0.02), wall=0.009, round_by=0.008)
        mid, zm = (x0 + x1) / 2, (z0 + z1) / 2
        bar = front + out * 0.042
        school.bent_tube(p, STEEL, [(mid - 0.055, face - out * 0.004, zm), (mid - 0.055, bar, zm), (mid + 0.055, bar, zm),
                                    (mid + 0.055, face - out * 0.004, zm)], 0.006, bend=0.012, n=4, seg=1)


# ---- the benches ----------------------------------------------------------------------------------------------------------------

def _island_end(p, side, out):
    """One cupboard of the island: at the -x end a drawer over a door, at the sink end a fixed panel over a door."""
    x0, x1 = sorted((side * 0.45, side * 0.86))
    front = out * 0.545
    cupboard(p, BLUE, x0, x1, 0.09, 0.884 if side < 0 else 0.69, front, out, 0.53)
    number = (1 if side < 0 else 3) + (0 if out < 0 else 1)
    door(p, f"Door{number}", BLUE, x0 + 0.006, x1 - 0.006, 0.098, 0.665, front, out, hinge_left=side < 0)
    if side < 0:
        drawer(p, f"Drawer{number}", BLUE, x0 + 0.006, x1 - 0.006, 0.676, 0.862, front, out, 0.45)
    else:
        _sink_apron(p, x0, x1, front, out)


def _sink_apron(p, x0, x1, front, out):
    """The boards round the sink bowl, over the lower cupboard: a fixed front and both sides."""
    lo, hi = sorted((front - out * 0.014, front + out * 0.012))
    kit.block(p, BLUE, (x0, lo, 0.682), (x1, hi, 0.884), r=0.006, bev=0.004)
    y0, y1 = sorted((out * 0.001, front - out * 0.008))
    for x in (x0, x1 - 0.018):
        block(p, BLUE, (x, y0, 0.682), (x + 0.018, y1, 0.883))


@piece("LabBench01")
def island():
    p = school.Prop("SL_LabBench_01")
    hole = (0.46, 0.80, -0.20, 0.14)
    bench_top(p, (-0.9, -0.6), (0.9, 0.6), 0.91, hole=hole)
    sink(p, hole, 0.91, 0.19)
    gooseneck(p, (0.63, 0.24, 0.91), -0.24)
    for side in (-1, 1):
        for out in (-1, 1):
            _island_end(p, side, out)
        x0, x1 = sorted((side * 0.47, side * 0.84))
        block(p, DARK, (x0, -0.50, 0.0), (x1, 0.50, 0.10))
    kit.block(p, BLUE, (-0.47, -0.018, 0.30), (0.47, 0.018, 0.88), r=0.006, bev=0.004)
    school.bent_tube(p, STEEL, [(-0.47, 0.0, 0.16), (0.47, 0.0, 0.16)], 0.016)
    # the riser with sockets on both faces
    kit.block(p, STEEL, (-0.40, -0.035, 0.905), (0.22, 0.035, 1.03), r=0.012, bev=0.006)
    for x in (-0.24, 0.06):
        for out in (-1, 1):
            socket_plate(p, x, out * 0.035, 0.968, out)
    gas_tap(p, (-0.62, 0.0, 0.91))
    gas_tap(p, (0.34, 0.0, 0.91))
    return p


def _wall_bay(p, k, x0, x1):
    front = -0.29
    cupboard(p, OAK, x0, x1, 0.09, 0.884, front, -1, 0.56)
    if k < 2:
        door(p, f"Door{k + 1}", OAK, x0 + 0.006, x1 - 0.006, 0.098, 0.665, front, -1, hinge_left=k == 0)
        drawer(p, f"Drawer{k + 1}", OAK, x0 + 0.006, x1 - 0.006, 0.676, 0.862, front, -1, 0.48)
        return
    for n, (z0, z1) in enumerate(((0.10, 0.43), (0.44, 0.665), (0.676, 0.862))):
        drawer(p, f"Drawer{3 + n}", OAK, x0 + 0.006, x1 - 0.006, z0, z1, front, -1, 0.48)


@piece("LabBench02")
def wall_bench():
    p = school.Prop("SL_LabBench_02")
    bench_top(p, (-0.9, -0.33), (0.9, 0.33), 0.91)
    for k in range(3):
        _wall_bay(p, k, -0.87 + k * 0.58, -0.29 + k * 0.58)
    block(p, DARK, (-0.85, -0.23, 0.0), (0.85, 0.25, 0.10))
    kit.block(p, RESIN, (-0.897, 0.285, 0.905), (0.897, 0.327, 1.08), r=0.008, bev=0.004)
    for x in (-0.55, 0.0, 0.55):
        socket_plate(p, x, 0.285, 1.0, -1)
    gas_tap(p, (0.45, 0.10, 0.91))
    return p


@piece("LabBench03")
def student_table():
    p = school.Prop("SL_LabBench_03")
    hole = (-0.34, 0.34, 0.12, 0.27)
    bench_top(p, (-0.75, -0.375), (0.75, 0.375), 0.86, hole=hole)
    sink(p, hole, 0.86, 0.10, WHITE)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 0.69, sy * 0.315
            kit.block(p, STEEL, (x - 0.022, y - 0.022, 0.015), (x + 0.022, y + 0.022, 0.83), r=0.008, bev=0.004, axis="z")
            school.glide(p, x, y, 0.03, 0.022)
        school.bent_tube(p, STEEL, [(sx * 0.69, -0.315, 0.16), (sx * 0.69, 0.315, 0.16)], 0.016)
        kit.block(p, STEEL, (sx * 0.69 - 0.012, -0.30, 0.77), (sx * 0.69 + 0.012, 0.30, 0.828), r=0.004, bev=0.003)
    kit.block(p, STEEL, (-0.68, 0.303, 0.77), (0.68, 0.327, 0.828), r=0.004, bev=0.003)
    school.bent_tube(p, STEEL, [(-0.69, 0.315, 0.16), (0.69, 0.315, 0.16)], 0.016)
    gooseneck(p, (0.0, 0.32, 0.86), -0.12, height=0.30)
    gas_tap(p, (-0.52, 0.18, 0.86))
    return p


# ---- stools ---------------------------------------------------------------------------------------------------------------------

def _stool(p, seat_colour, top=0.60):
    """A round dished seat on four splayed steel legs with a foot ring."""
    lib.lathe(p, seat_colour, [(top - 0.045, 0.145), (top - 0.032, 0.168), (top - 0.010, 0.170), (top, 0.158),
                               (top - 0.007, 0.07)], n=12)
    lib.lathe(p, DARK, [(top - 0.07, 0.09), (top - 0.042, 0.11)], n=12)
    for sx in (-1, 1):
        for sy in (-1, 1):
            head, foot = (sx * 0.065, sy * 0.065, top - 0.055), (sx * 0.17, sy * 0.17, 0.0)
            school.bent_tube(p, STEEL, [foot, head], 0.015)
            school.glide(p, foot[0], foot[1], 0.022)
    z = 0.20
    reach = 0.17 - (0.17 - 0.065) * z / (top - 0.055)
    lib.sweep(p, STEEL, [(reach * 1.414 * cos(k * pi / 8), reach * 1.414 * sin(k * pi / 8), z) for k in range(16)], 0.011, n=6,
              closed=True)


@piece("LabStool01")
def stool():
    p = school.Prop("SL_LabStool_01")
    _stool(p, GREEN)
    return p


@piece("LabStool02")
def stool_with_back():
    p = school.Prop("SL_LabStool_02")
    _stool(p, "barn_red")
    for s in (-1, 1):
        school.bent_tube(p, STEEL, [(s * 0.075, 0.06, 0.545), (s * 0.085, 0.175, 0.545), (s * 0.085, 0.19, 0.84)], 0.012,
                         bend=0.05, seg=3)
    sheet = school.cloth.Cloth()
    columns = (-1.0, -0.6, -0.2, 0.2, 0.6, 1.0)
    rows = [[(u * half, 0.188 - 0.035 * u * u, z) for u in columns]
            for z, half in ((0.74, 0.135), (0.765, 0.16), (0.85, 0.16), (0.875, 0.135))]
    sheet.grid(rows, "barn_red")
    sheet.commit(p, thick=0.016, inside=(0.0, -1.0, 0.8))
    return p


# ---- the fume cupboard --------------------------------------------------------------------------------------------------------

def _fume_base(p):
    block(p, DARK, (-0.57, -0.33, 0.0), (0.57, 0.38, 0.09))
    cupboard(p, TEAL, -0.61, 0.61, 0.085, 0.84, -0.385, -1, 0.79)
    door(p, "DoorLeft", TEAL, -0.595, -0.003, 0.10, 0.825, -0.385, -1, hinge_left=True)
    door(p, "DoorRight", TEAL, 0.003, 0.595, 0.10, 0.825, -0.385, -1, hinge_left=False)
    bench_top(p, (-0.61, -0.415), (0.61, 0.415), 0.875)


def _fume_walls(p):
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.548, s * 0.61))
        kit.block(p, CREAM, (x0, -0.415, 0.87), (x1, 0.415, 2.34), r=0.01, bev=0.004)
        # the two runners the sash slides between
        for y0, y1 in ((-0.403, -0.392), (-0.368, -0.357)):
            x0, x1 = sorted((s * 0.528, s * 0.551))
            block(p, DARK, (x0, y0, 0.885), (x1, y1, 2.32))
    kit.block(p, WHITE, (-0.552, 0.385, 0.87), (0.552, 0.413, 2.335), r=0.004, bev=0.003)
    kit.block(p, CREAM, (-0.55, -0.415, 1.66), (0.55, -0.405, 2.335), r=0.004, bev=0.002)
    kit.block(p, CREAM, (-0.612, -0.417, 2.325), (0.612, 0.417, 2.365), r=0.01, bev=0.005)
    block(p, WHITE, (-0.552, -0.356, 1.66), (0.552, 0.39, 1.69))


def _fume_inside(p):
    slots = [(None, kit.rrect(-0.40, 0.40, z, z + 0.035, 0.008, seg=1)) for z in (0.985, 1.40, 1.52)]
    outline = kit.rrect(-0.552, 0.552, 0.90, 1.61, 0.006, seg=1)
    kit.painted(p, SHELF, outline, slots, lambda u, v: (u, 0.33, v), (0, -1, 0), depth=(0, 0.014, 0))
    for x in (-0.45, 0.45):
        for z in (0.93, 1.57):
            block(p, DARK, (x - 0.015, 0.338, z - 0.012), (x + 0.015, 0.39, z + 0.012))
    block(p, "glow_white", (-0.30, -0.18, 1.645), (0.30, -0.06, 1.665))
    p.emit("light", "Lamp", pos=(0.0, -0.12, 1.62), colour="white", range=1.2, intensity=1.0, flicker=False, when="on",
           shape="point")
    gas_tap(p, (-0.36, 0.17, 0.875))
    # the airfoil sill: a rounded nose standing a little over the worktop
    foil = [(-0.452, 0.896), (-0.448, 0.906), (-0.43, 0.914), (-0.405, 0.914), (-0.355, 0.902), (-0.358, 0.892),
            (-0.43, 0.884), (-0.446, 0.888)]
    lib.prism(p, STEEL, foil, -0.549, 0.549, plane="x")
    for x in (-0.54, 0.54):
        block(p, STEEL, (x - 0.008, -0.44, 0.866), (x + 0.008, -0.39, 0.895))


def _fume_controls(p):
    kit.block(p, SHELF, (0.14, -0.424, 1.71), (0.50, -0.412, 1.83), r=0.008, bev=0.003)
    for x, colour in ((0.20, SAFETY), (0.28, RED), (0.36, GAS)):
        kit.disc(p, colour, (x, -0.428, 1.77), 0.022, 0.012, n=8)
    kit.disc(p, DARK, (0.445, -0.433, 1.77), 0.032, 0.022, n=10)
    p.emit("switch", "Switch", pos=(0.20, -0.44, 1.77), controls=["Lamp"], action="toggle", by=["human", "alien"])
    lib.lathe(p, STEEL, [(2.355, 0.17), (2.38, 0.17), (2.385, 0.145), (2.46, 0.145), (2.46, 0.125), (2.37, 0.125)],
              centre=(0.0, 0.1), n=12)


def _sash(p):
    with p.part("Sash", pivot=(0.0, -0.38, 0.92), kind=SLIDE, axis="z", limit=0.66):
        outer = kit.rrect(-0.545, 0.545, 0.917, 1.675, 0.006, seg=1)
        hole = kit.rrect(-0.50, 0.50, 0.965, 1.63, 0.006, seg=1)
        kit.frame(p, STEEL, outer, hole, "y", -0.391, -0.369, bev=0.004)
        kit.pane(p, "y", -0.38, kit.rrect(-0.505, 0.505, 0.96, 1.635, 0.006, seg=1))
        kit.block(p, DARK, (-0.30, -0.414, 0.925), (0.30, -0.388, 0.947), r=0.008, bev=0.003)


@piece("FumeCupboard01")
def fume_cupboard():
    p = school.Prop("SL_FumeCupboard_01")
    _fume_base(p)
    _fume_walls(p)
    _fume_inside(p)
    _fume_controls(p)
    _sash(p)
    return p


# ---- eyewash and shower -------------------------------------------------------------------------------------------------------

def _wash_bowl(p, at, colour):
    """A shallow bowl with two capped spray heads; `at` is the middle of its rim."""
    x, y, z = at
    lib.lathe(p, colour, [(z - 0.085, 0.035), (z - 0.06, 0.10), (z, 0.155), (z + 0.008, 0.147), (z - 0.004, 0.135),
                          (z - 0.045, 0.085), (z - 0.06, 0.02)], centre=(x, y), n=12)
    lib.lathe(p, DARK, [(z - 0.062, 0.022), (z - 0.056, 0.018)], centre=(x, y), n=8)
    for s in (-1, 1):
        school.bent_tube(p, STEEL, [(x + s * 0.035, y, z - 0.07), (x + s * 0.05, y, z + 0.03)], 0.01)
        lib.lathe(p, STEEL, [(z + 0.02, 0.014), (z + 0.035, 0.022), (z + 0.045, 0.022)], centre=(x + s * 0.05, y), n=8)
        lib.lathe(p, PIPE, [(z + 0.043, 0.023), (z + 0.053, 0.02)], centre=(x + s * 0.05, y), n=8)


def _paddle(p, x, y, z):
    """The push flag beside a bowl: it turns about the pin it hangs from."""
    school.bent_tube(p, STEEL, [(x - 0.04, y, z), (x + 0.005, y, z)], 0.009)
    with p.part("Lever", pivot=(x, y, z), axis="x", limit=70):
        school.bent_tube(p, STEEL, [(x, y, z), (x, y - 0.09, z - 0.015)], 0.008)
        kit.block(p, PIPE, (x - 0.008, y - 0.19, z - 0.06), (x + 0.008, y - 0.08, z + 0.02), r=0.02, bev=0.004, axis="x")


@piece("EyeWash01")
def eyewash():
    p = school.Prop("SL_EyeWash_01")
    kit.block(p, STEEL, (-0.07, -0.022, -0.20), (0.07, 0.0, 0.17), r=0.02, bev=0.006)
    for z in (-0.17, 0.11):
        school.screw(p, (0.0, -0.022, z), "y", DARK)
    school.bent_tube(p, SAFETY, [(0.0, -0.015, -0.13), (0.0, -0.21, -0.13), (0.0, -0.21, -0.055)], 0.022, bend=0.05, n=8, seg=3)
    school.bent_tube(p, SAFETY, [(0.0, -0.09, -0.13), (0.0, -0.09, -0.32), (0.0, -0.012, -0.32)], 0.018, bend=0.04, n=8)
    _wash_bowl(p, (0.0, -0.21, 0.03), SAFETY)
    _paddle(p, 0.185, -0.17, 0.02)
    school.bent_tube(p, STEEL, [(0.125, -0.17, 0.02), (0.148, -0.17, 0.02)], 0.0075)
    # the sign over it: a white cross on green
    cross = [(-0.022, 0.19), (0.022, 0.19), (0.022, 0.228), (0.06, 0.228), (0.06, 0.272), (0.022, 0.272), (0.022, 0.31),
             (-0.022, 0.31), (-0.022, 0.272), (-0.06, 0.272), (-0.06, 0.228), (-0.022, 0.228)]
    outline = kit.rrect(-0.10, 0.10, 0.15, 0.35, 0.012, seg=1)
    kit.painted(p, SAFETY, outline, [(WHITE, cross)], lambda u, v: (u, -0.030, v), (0, -1, 0), depth=(0, 0.01, 0))
    return p


@piece("SafetyShower01")
def shower():
    p = school.Prop("SL_SafetyShower_01")
    lib.lathe(p, DARK, [(0.0, 0.17), (0.018, 0.17), (0.03, 0.06), (0.09, 0.045)], n=12)
    for k in range(4):
        school.screw(p, (0.13 * cos(k * pi / 2 + pi / 4), 0.13 * sin(k * pi / 2 + pi / 4), 0.018), "z")
    school.bent_tube(p, PIPE, [(0.0, 0.0, 0.05), (0.0, 0.0, 2.29), (0.0, -0.50, 2.29), (0.0, -0.50, 2.22)], 0.026, bend=0.09,
                     n=8, seg=4)
    lib.lathe(p, SAFETY, [(2.135, 0.15), (2.155, 0.155), (2.215, 0.06), (2.24, 0.04)], centre=(0.0, -0.50), n=12)
    lib.lathe(p, STEEL, [(2.126, 0.12), (2.137, 0.13)], centre=(0.0, -0.50), n=12)
    # the valve and the rod that pulls it
    kit.block(p, STEEL, (-0.05, -0.21, 2.25), (0.05, -0.13, 2.33), r=0.015, bev=0.005)
    with p.part("Handle", pivot=(0.07, -0.17, 2.29), kind=SLIDE, axis="z", limit=-0.055):
        school.bent_tube(p, STEEL, [(0.045, -0.17, 2.315), (0.11, -0.17, 2.315), (0.11, -0.17, 1.74)], 0.008)
        school.bent_tube(p, SAFETY, [(0.11, -0.17, 1.75), (0.195, -0.17, 1.60), (0.025, -0.17, 1.60)], 0.012, bend=0.02,
                         closed=True)
    school.bent_tube(p, PIPE, [(0.0, 0.0, 0.93), (0.0, -0.30, 0.93), (0.0, -0.30, 1.0)], 0.022, bend=0.05, n=8, seg=3)
    _wash_bowl(p, (0.0, -0.30, 1.075), SAFETY)
    _paddle(p, 0.185, -0.26, 1.06)
    school.bent_tube(p, STEEL, [(0.125, -0.26, 1.06), (0.148, -0.26, 1.06)], 0.0075)
    return p


# ---- the chemical cabinet ------------------------------------------------------------------------------------------------------

def _bottle(p, x, y, z, radius, height, glass):
    lib.lathe(p, glass, [(z, radius), (z + height * 0.68, radius), (z + height * 0.8, radius * 0.42),
                         (z + height * 0.93, radius * 0.42)], centre=(x, y), n=8)
    lib.lathe(p, PAPER, [(z + height * 0.2, radius * 1.05), (z + height * 0.5, radius * 1.05)], centre=(x, y), n=8)
    lib.lathe(p, DARK, [(z + height * 0.91, radius * 0.5), (z + height, radius * 0.5)], centre=(x, y), n=8)


@piece("ChemCabinet01")
def chem_cabinet():
    p = school.Prop("SL_ChemCabinet_01")
    wood = "wood_dark"
    block(p, DARK, (-0.43, -0.17, 0.0), (0.43, 0.19, 0.08))
    cupboard(p, wood, -0.45, 0.45, 0.075, 1.82, -0.19, -1, 0.40)
    kit.block(p, wood, (-0.465, -0.215, 1.81), (0.465, 0.215, 1.85), r=0.008, bev=0.004)
    for z in (0.78, 1.14, 1.48):
        block(p, OAK, (-0.437, -0.185, z - 0.018), (0.437, 0.196, z))
    kinds = (("glass_brown", 0.048, 0.22), ("glass_green", 0.04, 0.19), ("glass_brown", 0.033, 0.15), ("water_blue", 0.045, 0.2))
    for row, z in enumerate((0.78, 1.14, 1.48)):
        for k in range(5 - row % 2):
            glass, radius, height = kinds[(k + row) % len(kinds)]
            _bottle(p, -0.33 + k * 0.158 + 0.08 * (row % 2), 0.05 - 0.07 * (k % 2), z, radius, height, glass)
    for s, role in ((-1, "Left"), (1, "Right")):
        x0, x1 = sorted((s * 0.003, s * 0.435))
        door(p, f"Door{role}", wood, x0, x1, 0.79, 1.80, -0.19, -1, hinge_left=s < 0, glazed=True)
        door(p, f"Lower{role}", wood, x0, x1, 0.095, 0.775, -0.19, -1, hinge_left=s < 0)
    return p


# ---- wall charts ----------------------------------------------------------------------------------------------------------------

def _poster(p, outline, marks, width, height, rod):
    """A printed sheet held by a rod along its top and bottom, its back against the wall."""
    kit.painted(p, PAPER, outline, marks, lambda u, v: (u, -0.012, v), (0, -1, 0))
    block(p, PAPER, (-width / 2 + 0.002, -0.0112, -height / 2 + 0.002), (width / 2 - 0.002, -0.004, height / 2 - 0.002))
    for z in (height / 2, -height / 2):
        kit.disc(p, rod, (0.0, -0.012, z), 0.015, width + 0.04, n=8, axis="x")
        for s in (-1, 1):
            kit.disc(p, DARK, (s * (width / 2 + 0.028), -0.012, z), 0.019, 0.018, n=8, axis="x")
    for s in (-1, 1):
        kit.block(p, DARK, (s * width * 0.35 - 0.008, -0.009, height / 2 - 0.008),
                  (s * width * 0.35 + 0.008, 0.0, height / 2 + 0.03), r=0.004, bev=0.002)


def _element_colour(row, column):
    if column < 2 or (row == 0 and column == 17):
        return RED
    if column < 12:
        return BLUE
    return ORANGE if column == 17 else GREEN


def _cell(column, z, size):
    x = -0.663 + column * size
    return kit.rrect(x + 0.004, x + size - 0.004, z + 0.004, z + size - 0.004, 0.002, seg=1)


@piece("PeriodicTable01")
def periodic_table():
    p = school.Prop("SL_PeriodicTable_01")
    size, marks = 0.0737, []
    present = ((0, 17), (0, 1, *range(12, 18)), (0, 1, *range(12, 18))) + (tuple(range(18)),) * 4
    for row, columns in enumerate(present):
        marks += [(_element_colour(row, c), _cell(c, 0.25 - row * size, size)) for c in columns]
    for row in range(2):                                             # the two rows set apart below
        marks += [(YELLOW, _cell(c, -0.308 - row * size, size)) for c in range(3, 17)]
    marks.append((DARK, kit.rrect(-0.36, 0.36, 0.37, 0.405, 0.008, seg=1)))
    outline = kit.rrect(-0.72, 0.72, -0.46, 0.46, 0.006, seg=1)
    _poster(p, outline, marks, 1.44, 0.92, "wood_dark")
    return p


def _mirror(half):
    """A closed outline from its right half, listed from the top middle down to the bottom middle."""
    return half + [(-x, z) for x, z in half[::-1] if abs(x) > 1e-4]


def _blob(cx, cz, rx, rz, n=10):
    return kit.oval(cx, cz, rx, rz, n=n)


@piece("BodyChart01")
def body_chart():
    p = school.Prop("SL_BodyChart_01")
    body = _mirror([(0.0, 0.455), (0.038, 0.445), (0.052, 0.41), (0.046, 0.362), (0.022, 0.338), (0.024, 0.305), (0.11, 0.285),
                    (0.145, 0.24), (0.19, 0.02), (0.212, -0.07), (0.19, -0.095), (0.163, -0.05), (0.118, 0.155), (0.088, 0.02),
                    (0.105, -0.09), (0.085, -0.27), (0.075, -0.46), (0.098, -0.49), (0.024, -0.49), (0.018, -0.27),
                    (0.0, -0.13)])
    gut = [(-0.05, -0.02), (0.05, -0.022), (-0.045, -0.045), (0.045, -0.052), (-0.03, -0.078), (0.02, -0.085)]
    marks = [("skin", body), ("pink", _blob(0.0, 0.41, 0.032, 0.027)),
             ("fabric_pink", _blob(-0.048, 0.19, 0.036, 0.072)), ("fabric_pink", _blob(0.048, 0.19, 0.036, 0.072)),
             (RED, [(0.0, 0.135), (0.034, 0.17), (0.028, 0.196), (0.01, 0.19), (-0.004, 0.198), (-0.02, 0.182)]),
             ("leather_brown", [(-0.085, 0.108), (0.02, 0.102), (0.005, 0.072), (-0.04, 0.045), (-0.082, 0.05)]),
             (ORANGE, _blob(0.048, 0.072, 0.036, 0.026)),
             ("terracotta", kit.rrect(-0.072, 0.072, -0.105, 0.028, 0.03, seg=2))]
    marks += [("pink", school.stroke(gut, 0.017))]
    for k, colour in enumerate(("pink", RED, "leather_brown", ORANGE)):
        z = 0.25 - k * 0.12
        marks.append((colour, kit.rrect(0.215, 0.275, z, z + 0.03, 0.006, seg=1)))
    marks.append((DARK, kit.rrect(-0.27, -0.12, 0.45, 0.485, 0.008, seg=1)))
    outline = kit.rrect(-0.30, 0.30, -0.54, 0.54, 0.006, seg=1)
    _poster(p, outline, marks, 0.60, 1.08, STEEL)
    return p


if __name__ == "__main__":
    school.run(PIECES, "School")
