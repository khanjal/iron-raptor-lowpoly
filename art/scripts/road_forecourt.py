"""Forecourt fixtures of the roadside theme: pump island, canopies, air machines, vacuum, window-wash stand, tank covers and vents,
attendant's booth. Fronts face -Y, origin mid-base. Brief: docs/assets/briefs/roadside.md (A). road_fuel.py adds MODELS to its own.

Each builder's docstring lists its parts (size, where, what it touches) and its paint sections (swatch -> name).
"""

from math import cos, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: F401  before mathutils and bmesh
import bmesh
from mathutils import Vector

import appliance_kit as kit
import fresh_lib as lib
import road_lib as road

WHITE, RED, DARK, CHROME, BLACK = "enamel_white", "label_red", "metal_dark", "metal_galv", "black"
CONCRETE, YELLOW, STEEL, LAMP = "concrete", "paint_yellow", "office_grey", "glow_white"
RUBBER, KNOB, SHADOW, PANE = "rubber", "shoe_black", "shadow", "clear_glass"
CREAM, BLUE, CASE = "enamel_cream", "truck_blue", "label_white"


def _loop_coil(p, colour, centre, radius, wire, turns=3, step=0.022, n=12):
    """A hose wound in `turns` loops in the XZ plane, the loops side by side towards -Y."""
    cx, cy, cz = centre
    total = turns * n
    points = []
    for i in range(total + 1):
        a = pi / 2 + tau * i / n
        points.append((cx + radius * cos(a), cy - step * i / n, cz + radius * sin(a)))
    lib.sweep(p, colour, points, wire, n=5)


def _chuck(p, at):
    """The air chuck: a brass-bright head on a short stem, pointing down from `at`."""
    x, y, z = at
    lib.lathe(p, CHROME, [(z - 0.09, 0.012), (z - 0.075, 0.022), (z - 0.04, 0.022), (z - 0.03, 0.012), (z, 0.012)], centre=(x, y), n=8)


def _dial_marks(cu, cv, r, ink):
    """Ticks round a gauge and its needle."""
    marks = []
    for k in range(9):
        a = pi * (1.25 - 1.5 * k / 8)
        side = Vector((-sin(a), cos(a))) * r * 0.035
        inner = Vector((cu, cv)) + Vector((cos(a), sin(a))) * r * 0.66
        outer = Vector((cu, cv)) + Vector((cos(a), sin(a))) * r * 0.9
        marks.append((ink, [tuple(inner - side), tuple(outer - side), tuple(outer + side), tuple(inner + side)]))
    tip = Vector((cu, cv)) + Vector((cos(1.0), sin(1.0))) * r * 0.6
    side = Vector((-sin(1.0), cos(1.0))) * r * 0.08
    base = Vector((cu, cv))
    marks.append((RED, [tuple(base - side), tuple(tip), tuple(base + side), tuple(base - Vector((cos(1.0), sin(1.0))) * r * 0.16)]))
    return marks


# ---------------------------------------------------------------- pump island

def pump_island():
    """A pump island 4.2 x 1.2 with a hoop guard near each end.

    Parts: curb slab 4.2 x 1.2 x 0.18 with half-round ends, its upper edge painted; two hoops of round steel 0.8 wide, 0.9 high,
    across the curb at x = +-1.75, their feet on collars sunk in it. Clear between the hoops 3.4 m: two 1.05 m pumps fit.

    Paint sections (swatch -> name):
    concrete -> Curb
    paint_yellow -> Curb edge
    metal_galv -> Hoop guards
    metal_dark -> Hoop collars
    """
    p = kit.prop("RS_PumpIsland_01")
    outline = kit.rrect(-2.1, 2.1, -0.6, 0.6, 0.58, seg=8)
    rings = [(0.0, 0.0), (0.09, 0.0), (0.15, 0.0), (0.17, 0.008), (0.18, 0.03), (0.18, 0.11)]
    kit.skin(p, [kit.ring("z", z, kit.inset(outline, by) if by else outline) for z, by in rings],
             [CONCRETE, YELLOW, YELLOW, YELLOW, CONCRETE, CONCRETE, CONCRETE])
    for x in (-1.75, 1.75):
        path = [(x, -0.36, 0.17), (x, -0.36, 0.72)]
        path += [(x, -0.2 - 0.16 * cos(a), 0.72 + 0.135 * sin(a)) for a in (pi / 8, pi / 4, 3 * pi / 8, pi / 2)]
        path += [(x, 0.2 + 0.16 * sin(a), 0.72 + 0.135 * cos(a)) for a in (0, pi / 8, pi / 4, 3 * pi / 8)]
        path += [(x, 0.36, 0.72), (x, 0.36, 0.17)]
        lib.sweep(p, CHROME, path, 0.045, n=8)
        for y in (-0.36, 0.36):
            lib.lathe(p, DARK, [(0.175, 0.085), (0.2, 0.085), (0.215, 0.06)], centre=(x, y), n=10)
    return p


# ---------------------------------------------------------------- modern canopy

def _fascia(p):
    """The deep fascia: one closed ring round the roof, its color band running all the way."""
    outer = kit.rrect(-4.5, 4.5, -3.5, 3.5, 0.3, seg=2)
    proud = kit.rrect(-4.53, 4.53, -3.53, 3.53, 0.31, seg=2)
    inner = kit.rrect(-4.3, 4.3, -3.3, 3.3, 0.2, seg=2)
    steps = [(4.6, outer, CASE), (4.82, outer, RED), (4.82, proud, RED), (5.14, proud, RED), (5.14, outer, CASE), (5.4, outer, STEEL),
             (5.4, inner, CASE), (4.6, inner, CASE)]
    kit.skin(p, [kit.ring("z", z, o) for z, o, _ in steps], [c for _, _, c in steps], loop=True)


def _ceiling(p):
    """The paneled underside with square recessed lights, and the roof deck over it."""
    lights = [(x, y) for x in (-2.85, -0.95, 0.95, 2.85) for y in (-2.75, 0.0, 2.75)]
    seams = [(STEEL, road.rect(x - 0.012, -3.3, x + 0.012, 3.3)) for x in (-3.8, -1.9, 0.0, 1.9, 3.8)]
    holes = [(None, road.rect(x - 0.34, y - 0.34, x + 0.34, y + 0.34)) for x, y in lights]
    kit.painted(p, CASE, road.rect(-4.31, -3.31, 4.31, 3.31), seams + holes, lambda u, v: (u, v, 4.72), (0, 0, -1), depth=(0, 0, 0.09))
    for x, y in lights:
        kit.painted(p, LAMP, road.rect(x - 0.35, y - 0.35, x + 0.35, y + 0.35), [], lambda u, v: (u, v, 4.79), (0, 0, -1),
                    depth=(0, 0, 0.02))
    kit.slab(p, STEEL, kit.rrect(-4.31, 4.31, -3.31, 3.31, 0.2, seg=2), "z", 5.24, 5.36, 0.01)


def _column(p, x, y):
    """A square column with a clad foot, a base guard and a capital."""
    kit.slab(p, STEEL, kit.rrect(x - 0.15, x + 0.15, y - 0.15, y + 0.15, 0.04, seg=1), "z", 0.0, 4.73, 0.01)
    road.rounded_slab(p, CASE, kit.rrect(x - 0.23, x + 0.23, y - 0.23, y + 0.23, 0.07, seg=1), "z", 0.1, 1.25, 0.025)
    road.ribbed_band(p, RED, kit.rrect(x - 0.245, x + 0.245, y - 0.245, y + 0.245, 0.075, seg=1), 0.95, 1.12, depth=0.008, ribs=1)
    road.rounded_slab(p, YELLOW, kit.rrect(x - 0.34, x + 0.34, y - 0.34, y + 0.34, 0.12, seg=1), "z", 0.0, 0.16, 0.035)
    kit.slab(p, STEEL, kit.rrect(x - 0.21, x + 0.21, y - 0.21, y + 0.21, 0.04, seg=1), "z", 4.6, 4.73, 0.01)


def _downpipe(p, x):
    """The downpipe on the outer face of the back column at x, with its two straps."""
    face = x * 1.064
    foot = face + (0.11 if x > 0 else -0.11)
    lib.sweep(p, DARK, [(face, 1.9, 4.75), (face, 1.9, 1.45), (foot, 1.9, 1.2), (foot, 1.9, 0.02)], 0.06, n=8)
    for z in (1.8, 3.3):
        lib.block(p, DARK, (min(x, face), 1.87, z), (max(x, face), 1.93, z + 0.06))


def canopy_modern():
    """A flat canopy 9 x 7 m on four columns over two islands, 4.6 m clear.

    Parts: fascia ring 0.2 wide, z 4.6 to 5.4; ceiling panel inside it at 4.72 with twelve recessed lights 0.68 square; roof deck
    above; four columns 0.30 square at (+-2.9, +-1.9) from the floor into the ceiling, clad to 1.25, guards at the floor; a
    downpipe on the outer face of each of two columns.

    Paint sections (swatch -> name):
    label_white -> Fascia and ceiling
    label_red -> Color band
    office_grey -> Columns and seams
    glow_white -> Light panels
    paint_yellow -> Base guards
    metal_dark -> Downpipes
    """
    p = kit.prop("RS_FuelCanopy_01")
    _fascia(p)
    _ceiling(p)
    for x in (-2.9, 2.9):
        for y in (-1.9, 1.9):
            _column(p, x, y)
        _downpipe(p, x)
    for x in (-2.85, 2.85):
        for y in (-2.75, 2.75):
            p.emit("light", f"Panel_{'L' if x < 0 else 'R'}{'F' if y < 0 else 'B'}", (x, y, 4.65), color="#fff4e0", energy=6)
    return p


# ---------------------------------------------------------------- 1950s canopy

WING = ((0.0, 3.55, 3.95), (0.35, 3.57, 3.95), (3.25, 4.52, 4.6))       # (distance from the spine, underside, top)


def _under(x):
    """The wing's underside height at x."""
    d = abs(x)
    (a, za, _), (b, zb, _) = (WING[0], WING[1]) if d <= WING[1][0] else (WING[1], WING[2])
    return za + (zb - za) * (d - a) / (b - a)


def _butterfly(p):
    """The wing roof: thick at the spine, thin at the tips, with a colored edge all round."""
    stations = [(-d, u, t) for d, u, t in reversed(WING[1:])] + [WING[0]] + list(WING[1:])
    bm = bmesh.new()
    rows = []
    for x, under, top in stations:
        deep = 2.5 - 0.22 * abs(x) / 3.25
        lip = min(0.06, (top - under) / 3)
        ring = [(x, -deep + 0.12, under), (x, -deep, under + lip), (x, -deep, top - lip), (x, -deep + 0.12, top),
                (x, deep - 0.12, top), (x, deep, top - lip), (x, deep, under + lip), (x, deep - 0.12, under)]
        rows.append([bm.verts.new(q) for q in ring])
    skin = [BLUE, BLUE, BLUE, CREAM, BLUE, BLUE, BLUE, CASE]
    faces = []
    for a, b in zip(rows, rows[1:]):
        faces += [(bm.faces.new((a[k], a[(k + 1) % 8], b[(k + 1) % 8], b[k])), skin[k]) for k in range(8)]
    faces += [(bm.faces.new(rows[0]), BLUE), (bm.faces.new(rows[-1][::-1]), BLUE)]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    kit._pour(p, faces)
    bm.free()


def canopy_fifties():
    """A butterfly-wing canopy on two leaning columns, round lamps under it.

    Parts: wing 6.5 x 5.0, spine along Y at 3.55, tips at 4.6, its edges 0.08 thick; two tapered round columns, foot at y = +-1.0,
    head at +-1.6 in the spine, on round footings; eight drum lamps sunk into the underside.

    Paint sections (swatch -> name):
    enamel_cream -> Roof top
    truck_blue -> Roof edge
    label_white -> Ceiling
    enamel_white -> Columns
    label_red -> Column collars
    concrete -> Footings
    metal_galv -> Lamp housings
    glow_white -> Lamps
    """
    p = kit.prop("RS_FuelCanopy_02")
    _butterfly(p)
    for side in (-1, 1):
        foot, head = Vector((0, side * 1.0, 0.1)), Vector((0, side * 1.6, 3.66))
        lib.sweep(p, WHITE, [foot, head], [0.17, 0.12], n=12)
        lib.sweep(p, RED, [foot.lerp(head, 0.24), foot.lerp(head, 0.3)], [0.176, 0.17], n=12)
        lib.lathe(p, CONCRETE, [(0.0, 0.36), (0.1, 0.36), (0.16, 0.28)], centre=(0.0, side * 1.0), n=16)
    for x in (-2.35, -1.15, 1.15, 2.35):
        for y in (-1.35, 1.35):
            z = _under(x)
            lib.lathe(p, CHROME, [(z - 0.09, 0.2), (z - 0.05, 0.23), (z + 0.09, 0.23)], centre=(x, y), n=12)
            lib.lathe(p, LAMP, [(z - 0.13, 0.08), (z - 0.115, 0.15), (z - 0.085, 0.17)], centre=(x, y), n=12)
    for side, name in ((-1, "Left"), (1, "Right")):
        p.emit("light", name, (side * 1.7, 0, 3.8), color="#fff0d0", energy=5)
    return p


# ---------------------------------------------------------------- air and water

def _air_side(p, sign, colour):
    """One hose: a hook on the side of the cabinet, the hose wound over it, and its end clipped below with the chuck."""
    x = sign * 0.2
    kit.disc(p, DARK, (sign * 0.163, 0.02, 1.02), 0.016, 0.07, n=8, axis="x")
    lib.rod(p, DARK, (sign * 0.19, 0.02, 1.02), (sign * 0.19, -0.06, 1.02), 0.012)
    lib.rod(p, DARK, (sign * 0.19, -0.06, 1.015), (sign * 0.19, -0.06, 1.05), 0.012)
    centre = (x, 0.012, 0.91)
    loops = []
    for i in range(3 * 12 + 1):
        a = pi / 2 + tau * i / 12
        loops.append((sign * (0.176 + 0.0125 * i / 12), 0.01 + 0.105 * cos(a), centre[2] + 0.105 * sin(a)))
    lib.sweep(p, colour, loops, 0.012, n=5)
    kit.disc(p, CHROME, (sign * 0.165, 0.08, 0.6), 0.028, 0.014, n=8, axis="x")          # the union on the cabinet
    kit.disc(p, CHROME, (sign * 0.18, 0.08, 0.6), 0.018, 0.018, n=6, axis="x")
    lib.sweep(p, colour, [(sign * 0.185, 0.08, 0.6), (sign * 0.215, 0.08, 0.66), (sign * 0.19, 0.04, 0.8), loops[0]], 0.012, n=5)
    lib.sweep(p, colour, [loops[-1], (sign * 0.21, -0.1, 0.9), (sign * 0.19, -0.11, 0.72)], 0.012, n=5)
    lib.block(p, DARK, (min(sign * 0.15, sign * 0.21), -0.125, 0.7), (max(sign * 0.15, sign * 0.21), -0.095, 0.735))
    _chuck(p, (sign * 0.19, -0.11, 0.73))


def _compressor(p):
    """A tank on two feet, the motor and finned head on it, and the pipe out to the side wall."""
    lib.tube(p, "fabric_red", "x", [(x, r, r, -0.045, 0.27) for x, r in ((-0.1, 0.05), (-0.08, 0.078), (0.08, 0.078), (0.1, 0.05))], n=12)
    for x in (-0.05, 0.05):
        lib.block(p, DARK, (x - 0.015, -0.065, 0.165), (x + 0.015, -0.025, 0.2))
    lib.block(p, DARK, (-0.075, -0.085, 0.34), (0.08, -0.005, 0.358))
    kit.disc(p, "grey_cat", (-0.035, -0.045, 0.393), 0.042, 0.085, n=12, axis="x")
    for k in range(4):
        lib.block(p, "shingle", (0.02, -0.08, 0.355 + 0.022 * k), (0.075, -0.01, 0.37 + 0.022 * k))
    lib.block(p, "shingle", (0.033, -0.06, 0.36), (0.062, -0.03, 0.445))
    lib.sweep(p, "copper", [(0.047, -0.045, 0.44), (0.047, -0.045, 0.5), (-0.09, -0.045, 0.5), (-0.09, 0.02, 0.46), (-0.12, 0.02, 0.46)],
              0.012, n=6)


def air_pump_modern():
    """A modern air and water machine: coin box, gauge and two coiled hoses.

    Parts: plinth 0.45 x 0.40; cabinet 0.32 x 0.28 from 0.08 to 1.40, open low behind Door (compressor tank inside); header on top;
    face plate with gauge and coin slot; per side a hook, a coiled hose from a fitting low on the side to a chuck in a clip.

    Paint sections (swatch -> name):
    concrete -> Plinth
    enamel_white -> Cabinet
    office_dark -> Cabinet inside
    truck_blue -> Header
    label_white -> Header symbol
    grey_suit -> Face panel
    paper -> Gauge face
    black -> Gauge marks
    label_red -> Needle
    office_grey -> Coin box and door
    shadow -> Slots
    paint_yellow -> Start button
    fabric_red -> Air tank
    grey_cat -> Motor
    shingle -> Pump head
    copper -> Pipe
    rubber -> Air hose
    label_blue -> Water hose
    metal_galv -> Chucks and gauge ring
    metal_dark -> Hooks and clips
    """
    p = kit.prop("RS_AirPump_01")
    road.rounded_slab(p, CONCRETE, kit.rrect(-0.2, 0.2, -0.2, 0.2, 0.05, seg=2), "z", 0.0, 0.09, 0.02)
    kit.shell(p, WHITE, "office_dark", kit.rrect(-0.16, 0.16, 0.08, 1.39, 0.02, seg=2), kit.rrect(-0.115, 0.115, 0.17, 0.6, 0.015, seg=2),
              -0.14, 0.14, 0.07)
    _compressor(p)
    road.rounded_slab(p, BLUE, kit.rrect(-0.19, 0.19, 1.37, 1.5, 0.02, 0.06, seg=3), "y", -0.165, 0.165, 0.02)
    road.card(p, CASE, road.circle(0.0, 1.43, 0.04, n=12), [(BLUE, road.circle(0.0, 1.43, 0.018, n=8))], road.face_front(-0.171),
              road.FRONT, (0, 0.008, 0))
    road.card(p, "grey_suit", road.rect(-0.13, 0.68, 0.13, 1.33), [(STEEL, road.rect(-0.09, 0.72, 0.09, 0.93)),
              (SHADOW, road.rect(-0.007, 0.83, 0.007, 0.9)), (YELLOW, road.circle(0.0, 0.775, 0.026, n=10))],
              road.face_front(-0.148), road.FRONT, (0, 0.009, 0))
    road.card(p, "paper", road.circle(0.0, 1.14, 0.098), _dial_marks(0.0, 1.14, 0.098, BLACK), road.face_front(-0.158), road.FRONT,
              (0, 0.011, 0))
    kit.frame(p, CHROME, road.circle(0.0, 1.14, 0.122), road.circle(0.0, 1.14, 0.097), "y", -0.172, -0.147)
    hinge = (-0.118, -0.151, 0.0)
    kit.knuckles(p, STEEL, "z", hinge, (0.21, 0.56), 0.011, (0, 1, 0), 0.016)
    with kit.side_door(p, "Door", "left", hinge[0], hinge[1], 0.38, limit=100):
        kit.barrel(p, STEEL, "z", hinge, 0.21, 0.56, 0.011)
        kit.painted(p, STEEL, road.rect(-0.118, 0.165, 0.118, 0.605), [(SHADOW, road.circle(0.075, 0.4, 0.014, n=8))],
                    road.face_front(-0.162), road.FRONT, depth=(0, 0.02, 0))
    _air_side(p, -1, RUBBER)
    _air_side(p, 1, "label_blue")
    return p


# ---------------------------------------------------------------- 1950s air tower

def air_pump_fifties():
    """A 1950s air tower: rounded pillar, big clock dial, crank and a hose on its hook.

    Parts: round foot 0.36; pillar 0.22 x 0.18 from 0.06 to 1.10; drum head 0.40 dia x 0.20 on it with the dial; crest knob; Crank
    on the right of the pillar; hook on the left with the hose, its chuck clipped below.

    Paint sections (swatch -> name):
    metal_dark -> Foot and hook
    cloth_red -> Pillar and head
    metal_galv -> Chrome trim
    paper -> Dial face
    black -> Dial marks
    label_red -> Needle
    fabric_grey -> Crank
    shoe_black -> Crank knob
    rubber -> Hose
    """
    p = kit.prop("RS_AirPump_02")
    lib.lathe(p, DARK, [(0.0, 0.17), (0.04, 0.175), (0.08, 0.13)], n=16)
    road.rounded_slab(p, "cloth_red", kit.rrect(-0.11, 0.11, -0.09, 0.09, 0.065, seg=4), "z", 0.06, 1.14, 0.02)
    for z in (0.13, 1.02):
        road.ribbed_band(p, CHROME, kit.rrect(-0.12, 0.12, -0.1, 0.1, 0.07, seg=4), z, z + 0.055, depth=0.006, ribs=1)
    lib.lathe(p, "cloth_red", [(-0.1, 0.175), (-0.075, 0.2), (0.075, 0.2), (0.1, 0.175)], centre=(0.0, 1.29), axis="y", n=20)
    road.card(p, "paper", road.circle(0.0, 1.29, 0.143, n=20), _dial_marks(0.0, 1.29, 0.143, BLACK), road.face_front(-0.114),
              road.FRONT, (0, 0.016, 0))
    kit.frame(p, CHROME, road.circle(0.0, 1.29, 0.168, n=20), road.circle(0.0, 1.29, 0.142, n=20), "y", -0.128, -0.098)
    lib.lathe(p, CHROME, [(1.475, 0.055), (1.495, 0.05), (1.5, 0.02), (1.515, 0.025), (1.53, 0.012)], n=10)
    pivot = (0.132, 0.0, 0.78)
    kit.disc(p, "fabric_grey", (0.116, 0.0, 0.78), 0.04, 0.02, n=10, axis="x")
    with p.part("Crank", pivot=pivot, kind="spin", axis="x", limit=360):
        kit.disc(p, "fabric_grey", pivot, 0.022, 0.012, n=10, axis="x")
        road.pill(p, "fabric_grey", (0.142, 0.0, 0.78), (0.142, 0.0, 0.67), 0.012)
        road.pill(p, KNOB, (0.138, 0.0, 0.67), (0.2, 0.0, 0.67), 0.016)
    lib.sweep(p, DARK, [(-0.105, 0.0, 0.93), (-0.17, 0.0, 0.93), (-0.175, 0.0, 0.965)], 0.012, n=6)
    loops = []
    for i in range(3 * 12 + 1):
        a = pi / 2 + tau * i / 12
        loops.append((-0.132 - 0.0135 * i / 12, 0.12 * cos(a), 0.801 + 0.12 * sin(a)))
    lib.sweep(p, RUBBER, loops, 0.013, n=5)
    kit.disc(p, CHROME, (-0.11, 0.05, 0.35), 0.028, 0.016, n=8, axis="x")          # the union on the pillar
    kit.disc(p, CHROME, (-0.125, 0.05, 0.35), 0.018, 0.018, n=6, axis="x")
    lib.sweep(p, RUBBER, [(-0.13, 0.05, 0.35), (-0.17, 0.08, 0.42), (-0.16, 0.05, 0.66), loops[0]], 0.013, n=5)
    lib.sweep(p, RUBBER, [loops[-1], (-0.19, -0.09, 0.78), (-0.14, -0.11, 0.6)], 0.013, n=5)
    lib.block(p, DARK, (-0.17, -0.125, 0.575), (-0.08, -0.07, 0.61))
    _chuck(p, (-0.14, -0.11, 0.61))
    return p


# ---------------------------------------------------------------- car vacuum

def _ribbed_hose(p, colour, path, radius):
    """A fat corrugated hose along a path of points: ridge and groove by turns."""
    lib.sweep(p, colour, path, [radius if i % 2 else radius * 0.8 for i in range(len(path))], n=6)


def _vacuum_filter(p):
    """A pleated cloth cone standing in the drum and the dirt heaped round it on the floor (z 0.76)."""
    cloth = [(t, r, r, 0.0, 0.0) for t, r in ((0.758, 0.092), (0.8, 0.095), (0.935, 0.06))]
    lib.tube(p, "egg_white", "z", cloth, n=20, flute=0.8)
    lib.lathe(p, DARK, [(0.928, 0.066), (0.948, 0.066), (0.955, 0.03)], n=12)
    for x, y, r, high in ((0.02, 0.125, 0.052, 0.07), (-0.1, 0.085, 0.05, 0.045), (0.115, 0.04, 0.045, 0.035),
                          (-0.11, -0.05, 0.04, 0.025)):
        lib.lathe(p, "dirt", [(0.758, r), (0.758 + high * 0.55, r * 0.75), (0.758 + high, r * 0.2)], centre=(x, y), n=7)
    for x, y in ((0.07, 0.11), (-0.045, 0.14)):
        lib.block(p, "straw", (x - 0.022, y - 0.006, 0.758), (x + 0.022, y + 0.006, 0.81), cut=0.004)


def car_vacuum():
    """A coin vacuum: steel drum with a domed cap, a mast and a fat ribbed hose arching to its nozzle.

    Parts: three-footed base; drum 0.42 dia from 0.08 to 0.95, hollow with a filter; Lid hinged at its back; mast on the left side
    of the drum up to 1.55; hose from a port low on the front left, up over the mast's hook and down to the nozzle in a holder ring
    on the right; coin box on the front.

    Paint sections (swatch -> name):
    metal_dark -> Base and mast
    metal_galv -> Drum
    label_red -> Drum band
    truck_blue -> Cap
    office_dark -> Drum inside
    egg_white -> Filter
    dirt -> Dirt
    straw -> Litter
    paint_yellow -> Coin box
    shadow -> Coin slot
    rubber -> Hose
    shoe_black -> Nozzle
    fabric_grey -> Hinge
    """
    p = kit.prop("RS_CarVacuum_01")
    lib.lathe(p, DARK, [(0.0, 0.25), (0.05, 0.25), (0.09, 0.18)], n=16)
    drum = [(0.07, 0.19), (0.1, 0.21), (0.95, 0.21), (0.975, 0.225), (0.975, 0.19), (0.77, 0.18), (0.76, 0.01)]
    kit.skin(p, [kit.ring("z", z, kit.oval(0.0, 0.0, r, r, n=18)) for z, r in drum], [CHROME] * 4 + ["office_dark"] * 2 + [CHROME, "office_dark"])
    _vacuum_filter(p)
    band = [(0.72, 0.2), (0.72, 0.214), (0.74, 0.219), (0.77, 0.213), (0.79, 0.213), (0.82, 0.219), (0.84, 0.214), (0.84, 0.2)]
    kit.skin(p, [kit.ring("z", z, kit.oval(0.0, 0.0, r, r, n=18)) for z, r in band], RED, loop=True)          # open in the middle
    hinge = (0.0, 0.242, 0.978)
    kit.knuckles(p, "fabric_grey", "x", hinge, (-0.07, 0.07), 0.012, (0, -1, 0), 0.022)
    kit.block(p, "fabric_grey", (-0.095, 0.19, 0.93), (0.095, 0.242, 0.968), r=0.006, bev=0.003)
    with p.part("Lid", pivot=hinge, axis="x", limit=-75):
        kit.barrel(p, "fabric_grey", "x", hinge, -0.07, 0.07, 0.012)
        lib.block(p, BLUE, (-0.055, 0.17, 0.98), (0.055, 0.242, 0.998))
        lib.lathe(p, BLUE, [(0.9752, 0.205), (1.0, 0.21), (1.05, 0.175), (1.09, 0.11), (1.105, 0.04)], n=18)
        road.pill(p, KNOB, (0.0, -0.05, 1.1), (0.0, 0.05, 1.1), 0.02)
    lib.sweep(p, DARK, [(-0.2, 0.05, 0.3), (-0.265, 0.05, 0.34), (-0.265, 0.05, 1.5), (-0.23, 0.05, 1.56), (-0.14, 0.05, 1.56)], 0.022, n=8)
    lib.rod(p, DARK, (-0.2, 0.05, 0.88), (-0.265, 0.05, 0.88), 0.016)
    path = road.bezier((-0.08, -0.19, 0.28), (-0.2, -0.46, 0.26), (-0.36, -0.1, 0.7), (-0.3, 0.0, 1.35), n=16)
    path += road.bezier((-0.3, 0.0, 1.35), (-0.24, 0.08, 1.76), (0.1, -0.02, 1.68), (0.29, -0.08, 1.2), n=16)[1:]
    path += [Vector((0.29, -0.09, 1.02))]
    _ribbed_hose(p, RUBBER, path, 0.046)
    kit.disc(p, DARK, (-0.08, -0.19, 0.28), 0.06, 0.05, n=10)
    lib.lathe(p, KNOB, [(0.72, 0.035), (0.76, 0.03), (0.92, 0.04), (0.93, 0.05), (1.04, 0.05)], centre=(0.29, -0.09), n=8)
    lib.sweep(p, DARK, [(0.17, -0.11, 0.9), (0.25, -0.1, 0.92)], 0.016, n=6)
    kit.frame(p, DARK, road.circle(0.29, -0.09, 0.062, n=12), road.circle(0.29, -0.09, 0.038, n=12), "z", 0.935, 0.9)
    road.card(p, YELLOW, road.rect(-0.07, 0.42, 0.09, 0.64), [(SHADOW, road.rect(0.0, 0.52, 0.015, 0.6)),
              (KNOB, road.circle(0.01, 0.465, 0.022, n=8))], road.face_front(-0.23), road.FRONT, (0, 0.04, 0))
    return p


# ---------------------------------------------------------------- window wash stand

def squeegee_stand():
    """A window-wash stand: a post with a bucket of water, a lifting squeegee and a towel box.

    Parts: base disc 0.34; post 0.04 to 1.1; bucket 0.24 dia at 0.55 to 0.82 on a bracket from the post, water in it; Squeegee
    standing in the water, blade down, handle up through nothing (slides up 0.3); towel box on the post with a sheet hanging.

    Paint sections (swatch -> name):
    metal_dark -> Base and post
    metal_galv -> Rims and bracket
    truck_blue -> Bucket
    water_blue -> Water
    wood_light -> Squeegee handle
    rubber -> Blade
    paint_yellow -> Squeegee head
    label_white -> Towel box
    paper -> Towel
    shadow -> Towel slot
    """
    p = kit.prop("RS_SqueegeeStand_01")
    lib.lathe(p, DARK, [(0.0, 0.17), (0.035, 0.175), (0.07, 0.06)], n=16)
    lib.rod(p, DARK, (0.0, 0.12, 0.03), (0.0, 0.12, 1.14), 0.022, n=8)
    lib.lathe(p, BLUE, [(0.52, 0.09), (0.54, 0.1), (0.82, 0.13), (0.82, 0.118), (0.56, 0.09), (0.555, 0.001)], centre=(0.0, -0.04), n=16)
    water = [(u, v - 0.04) for u, v in road.circle(0.0, 0.0, 0.113)]
    kit.painted(p, "water_blue", water, [(None, road.rect(-0.08, -0.092, 0.08, -0.058))], lambda u, v: (u, v, 0.76), (0, 0, 1),
                depth=(0, 0, -0.02))
    lib.lathe(p, CHROME, [(0.805, 0.129), (0.815, 0.14), (0.835, 0.14), (0.835, 0.118), (0.805, 0.12)], centre=(0.0, -0.04), n=16, wrap=True)
    lib.block(p, CHROME, (-0.03, 0.06, 0.66), (0.03, 0.12, 0.72))
    lib.block(p, CHROME, (-0.02, -0.09, 0.554), (0.02, -0.06, 0.56))          # the rest the blade stands on
    with p.part("Squeegee", pivot=(0.0, -0.075, 0.6), kind="slide", axis="z", limit=0.32):
        lib.block(p, RUBBER, (-0.075, -0.082, 0.56), (0.075, -0.068, 0.585))
        lib.block(p, YELLOW, (-0.08, -0.092, 0.583), (0.08, -0.058, 0.625), cut=0.008)
        lib.rod(p, "wood_light", (0.0, -0.075, 0.615), (0.0, -0.075, 1.004), 0.014, n=8)
        road.pill(p, RUBBER, (0.0, -0.075, 0.96), (0.0, -0.075, 1.06), 0.02)
    road.rounded_slab(p, CASE, kit.rrect(-0.14, 0.14, 0.93, 1.2, 0.03, 0.06, seg=3), "y", 0.01, 0.165, 0.015)
    kit.painted(p, SHADOW, road.rect(-0.1, 0.945, 0.1, 0.975), [], road.face_front(0.006), road.FRONT, depth=(0, 0.008, 0))
    kit.painted(p, "paper", [(-0.085, 0.96), (-0.06, 0.875), (0.0, 0.89), (0.06, 0.87), (0.085, 0.96)], [], road.face_front(0.0),
                road.FRONT, depth=(0, 0.008, 0))
    return p


# ---------------------------------------------------------------- tank filler covers

TANK_COVERS = ((-0.55, "label_red"), (0.0, "label_blue"), (0.55, YELLOW))
COVER_Y = -0.05


def _cover_top(p, x, ring, z):
    """A round steel cover with a colored ring and a tread of dark slots."""
    marks = [(ring, road.circle(x, COVER_Y, 0.155)), (CHROME, road.circle(x, COVER_Y, 0.11))]
    marks += [(DARK, road.rect(x - 0.06, COVER_Y + dy - 0.009, x + 0.06, COVER_Y + dy + 0.009)) for dy in (-0.045, 0.0, 0.045)]
    road.card(p, CHROME, road.circle(x, COVER_Y, 0.18), marks, lambda u, v: (u, v, z), (0, 0, 1), (0, 0, -0.012))


def tank_lids():
    """Three filler covers in a concrete slab; the middle one opens over a pit with its cap.

    Parts: slab 1.8 x 1.2 x 0.05 with a 0.30 hole in the middle; pit floor and filler neck with its cap in the hole; two fixed
    covers 0.36 dia on the slab; Lid on a hinge at the back of the middle one, its barrel above the slab.

    Paint sections (swatch -> name):
    concrete -> Slab
    office_dark -> Pit
    metal_dark -> Filler pipe and slots
    paint_yellow -> Third ring
    label_red -> First ring
    label_blue -> Middle ring
    metal_galv -> Cover plates
    copper -> Filler cap
    fabric_grey -> Hinge
    """
    p = kit.prop("RS_TankLids_01")
    kit.painted(p, CONCRETE, road.rect(-0.9, -0.6, 0.9, 0.6), [(None, road.circle(0.0, COVER_Y, 0.155))], lambda u, v: (u, v, 0.05),
                (0, 0, 1), depth=(0, 0, -0.05))
    lib.lathe(p, "office_dark", [(0.0, 0.157), (0.008, 0.157)], centre=(0.0, COVER_Y), n=16)
    lib.lathe(p, DARK, [(0.006, 0.06), (0.026, 0.06)], centre=(0.0, COVER_Y), n=12)
    lib.lathe(p, "copper", [(0.024, 0.075), (0.038, 0.075), (0.044, 0.05)], centre=(0.0, COVER_Y), n=8)
    for x, ring in (TANK_COVERS[0], TANK_COVERS[2]):
        _cover_top(p, x, ring, 0.062)
    hinge = (0.0, COVER_Y + 0.192, 0.062)
    kit.knuckles(p, "fabric_grey", "x", hinge, (-0.05, 0.05), 0.012, (0, 0, -1), 0.012)
    with p.part("Lid", pivot=hinge, axis="x", limit=-100):
        kit.barrel(p, "fabric_grey", "x", hinge, -0.05, 0.05, 0.012)
        lib.block(p, "fabric_grey", (-0.04, COVER_Y + 0.165, 0.052), (0.04, COVER_Y + 0.194, 0.061))
        _cover_top(p, 0.0, TANK_COVERS[1][1], 0.062)
    return p


# ---------------------------------------------------------------- tank vents

def tank_vents():
    """Three vent pipes clamped to a two-post frame.

    Parts: footing 0.9 x 0.2; two square posts to 2.6 at x = +-0.40; two rails between them at 1.0 and 2.45; three pipes 0.06 dia
    at x = -0.22, 0, 0.22 from the footing to 3.45, a clamp at each rail, a hooded cap on top.

    Paint sections (swatch -> name):
    concrete -> Footing
    metal_dark -> Frame
    metal_galv -> Vent pipes
    paint_yellow -> Clamps
    fabric_grey -> Caps
    """
    p = kit.prop("RS_TankVents_01")
    road.rounded_slab(p, CONCRETE, kit.rrect(-0.45, 0.45, -0.1, 0.1, 0.04, seg=2), "z", 0.0, 0.1, 0.02)
    for x in (-0.4, 0.4):
        lib.block(p, DARK, (x - 0.03, 0.0, 0.08), (x + 0.03, 0.06, 2.6), cut=0.01)
    for z in (1.0, 2.45):
        lib.block(p, DARK, (-0.39, 0.01, z - 0.035), (0.39, 0.05, z + 0.035))
    for x, top in ((-0.22, 3.35), (0.0, 3.48), (0.22, 3.35)):
        lib.lathe(p, CHROME, [(0.09, 0.033), (top, 0.033)], centre=(x, -0.025), n=8)
        lib.lathe(p, CHROME, [(0.09, 0.055), (0.14, 0.055), (0.16, 0.035)], centre=(x, -0.025), n=8)
        lib.lathe(p, "fabric_grey", [(top - 0.02, 0.04), (top + 0.02, 0.04), (top + 0.03, 0.075), (top + 0.07, 0.07), (top + 0.12, 0.015)],
                  centre=(x, -0.025), n=10)
        for z in (1.0, 2.45):
            lib.block(p, YELLOW, (x - 0.05, -0.07, z - 0.025), (x + 0.05, 0.02, z + 0.025), cut=0.012)
    return p


# ---------------------------------------------------------------- attendant's booth

SLOT = (-0.5, -0.14, 0.918, 0.99)          # the pay tray's slot through the front wall: x0, x1, z0, z1
HALF_X, HALF_Y, WALL = 1.05, 0.95, 0.06
FLOOR_TOP, CEILING, SILL, HEAD = 0.08, 2.46, 1.04, 2.38
DOOR_Y = (-0.56, 0.18)                     # the doorway in the right wall


def _banded(p, u0, u1, place, facing, depth, holes=()):
    """A low wall panel with the colored band painted in it, from the floor to the sill."""
    marks = [(RED, road.rect(u0, 0.66, u1, 0.82))] + [(None, hole) for hole in holes]
    kit.painted(p, CASE, road.rect(u0, FLOOR_TOP - 0.01, u1, SILL), marks, place, facing, depth=depth)


def _glaze(p, axis, at, outline):
    """A pane as a thin closed slab."""
    kit.skin(p, [kit.ring(axis, at - 0.003, outline), kit.ring(axis, at + 0.003, outline)], PANE)


def _window(p, axis, at, u0, u1, z0=SILL, z1=HEAD):
    """Glass with a chrome sill and head rail on a wall running along the other axis."""
    _glaze(p, axis, at, road.rect(u0, z0, u1, z1))
    for low, high in ((z0, z0 + 0.04), (z1 - 0.03, z1)):
        if axis == "y":
            lib.block(p, CHROME, (u0, at - 0.035, low), (u1, at + 0.035, high))
        else:
            lib.block(p, CHROME, (at - 0.035, u0, low), (at + 0.035, u1, high))


def _booth_walls(p):
    """Floor, corner posts, banded low walls, windows all round and the top rail."""
    road.rounded_slab(p, CONCRETE, kit.rrect(-1.1, 1.1, -1.0, 1.0, 0.08, seg=2), "z", 0.0, FLOOR_TOP, 0.02)
    xin, yin = HALF_X - 0.08, HALF_Y - 0.08
    for x in (-HALF_X + 0.04, HALF_X - 0.04):
        for y in (-HALF_Y + 0.04, HALF_Y - 0.04):
            kit.slab(p, CHROME, kit.rrect(x - 0.042, x + 0.042, y - 0.042, y + 0.042, 0.015, seg=1), "z", 0.07, CEILING + 0.01, 0.005)
    slot = road.rect(SLOT[0], SLOT[2], SLOT[1], SLOT[3])
    _banded(p, -xin, xin, road.face_front(-HALF_Y + 0.01), road.FRONT, (0, WALL, 0), holes=[slot])
    _banded(p, -xin, xin, lambda u, v: (u, HALF_Y - 0.01, v), (0, 1, 0), (0, -WALL, 0))
    _banded(p, -yin, yin, lambda u, v: (-HALF_X + 0.01, u, v), (-1, 0, 0), (WALL, 0, 0))
    _banded(p, -yin, DOOR_Y[0] - 0.02, lambda u, v: (HALF_X - 0.01, u, v), (1, 0, 0), (-WALL, 0, 0))
    _banded(p, DOOR_Y[1] + 0.02, yin, lambda u, v: (HALF_X - 0.01, u, v), (1, 0, 0), (-WALL, 0, 0))
    _window(p, "y", -HALF_Y + 0.04, -xin, xin)
    _window(p, "y", HALF_Y - 0.04, -xin, xin)
    _window(p, "x", -HALF_X + 0.04, -yin, yin)
    _window(p, "x", HALF_X - 0.04, -yin, DOOR_Y[0])
    _window(p, "x", HALF_X - 0.04, DOOR_Y[1], yin)
    lib.block(p, CHROME, (-0.02, -HALF_Y + 0.01, SILL), (0.02, -HALF_Y + 0.07, HEAD))
    for y in (-HALF_Y + 0.04, HALF_Y - 0.04):
        lib.block(p, CASE, (-xin, y - 0.03, HEAD), (xin, y + 0.03, CEILING + 0.01))
    lib.block(p, CASE, (-HALF_X + 0.01, -yin, HEAD), (-HALF_X + 0.07, yin, CEILING + 0.01))
    for y0, y1 in ((-yin, DOOR_Y[0]), (DOOR_Y[1], yin)):
        lib.block(p, CASE, (HALF_X - 0.07, y0, HEAD), (HALF_X - 0.01, y1, CEILING + 0.01))
    for y in DOOR_Y:
        jamb = -0.04 if y == DOOR_Y[0] else 0.04
        lib.block(p, CHROME, (HALF_X - 0.07, min(y, y + jamb), 0.07), (HALF_X - 0.005, max(y, y + jamb), CEILING + 0.01))
        lib.block(p, CHROME, (HALF_X - 0.085, y - 0.02, FLOOR_TOP - 0.01), (HALF_X - 0.069, y + 0.02, CEILING + 0.01))
    lib.block(p, CHROME, (HALF_X - 0.085, DOOR_Y[0], CEILING - 0.015), (HALF_X - 0.069, DOOR_Y[1], CEILING + 0.01))


def _booth_door(p):
    """The door in the right wall, hinged at its back edge and opening outward."""
    y0, y1 = DOOR_Y[0] + 0.004, DOOR_Y[1] - 0.004
    hinge = (HALF_X - 0.001, y1 + 0.006, 0.0)
    for z in (0.3, 1.25, 2.2):
        kit.knuckles(p, "fabric_grey", "z", hinge, (z - 0.08, z + 0.08), 0.014, (0, 1, 0), 0.03)

    def place(u, v):
        return (HALF_X - 0.012, u, v)

    with p.part("Door", pivot=(hinge[0], hinge[1], 1.2), axis="z", limit=105):
        for z in (0.3, 1.25, 2.2):
            kit.barrel(p, "fabric_grey", "z", hinge, z - 0.08, z + 0.08, 0.014)
        window = road.rect(y0 + 0.08, SILL + 0.06, y1 - 0.08, 2.3)
        kit.painted(p, CASE, road.rect(y0, FLOOR_TOP + 0.004, y1, CEILING - 0.004),
                    [(RED, road.rect(y0, 0.66, y1, 0.82)), (None, window)], place, (1, 0, 0), depth=(-0.045, 0, 0))
        _glaze(p, "x", HALF_X - 0.035, window)
        for x in (HALF_X + 0.012, HALF_X - 0.082):
            road.pill(p, DARK, (x, y0 + 0.09, 1.0), (x, y0 + 0.09, 1.2), 0.014)
            face = HALF_X - (0.013 if x > HALF_X else 0.056)
            for z in (1.02, 1.18):
                lib.rod(p, DARK, (x, y0 + 0.09, z), (face, y0 + 0.09, z), 0.01)


def _booth_inside(p):
    """Counter under the slot, pay tray, register, stool and shelf."""
    yf = -HALF_Y + 0.01 + WALL
    lib.block(p, "laminate", (-0.97, yf - 0.002, 0.87), (0.97, yf + 0.48, 0.92), cut=0.012)
    for x in (-0.93, 0.93):
        lib.block(p, STEEL, (x - 0.025, yf - 0.002, 0.07), (x + 0.025, yf + 0.4, 0.875))
    with p.part("Tray", pivot=((SLOT[0] + SLOT[1]) / 2, -HALF_Y, SLOT[2]), kind="slide", axis="y", limit=-0.14):
        x0, x1, z0 = SLOT[0] + 0.006, SLOT[1] - 0.006, SLOT[2] + 0.002
        front, back = -HALF_Y - 0.05, yf + 0.16
        lib.block(p, CHROME, (x0, front, z0), (x1, back, z0 + 0.012))
        for x in (x0, x1 - 0.014):
            lib.block(p, CHROME, (x, front, z0 + 0.01), (x + 0.014, back, z0 + 0.05))
        for y in (front, back - 0.014):
            lib.block(p, CHROME, (x0 + 0.013, y, z0 + 0.01), (x1 - 0.013, y + 0.014, z0 + 0.04))
    lib.block(p, DARK, (0.3, yf + 0.14, 0.915), (0.68, yf + 0.44, 1.03), cut=0.025)
    kit.slab(p, STEEL, [(yf + 0.14, 1.02), (yf + 0.44, 1.02), (yf + 0.44, 1.08), (yf + 0.34, 1.11), (yf + 0.14, 1.17)][::-1], "x",
             0.32, 0.66, 0.008)
    marks = [("screen", road.rect(0.36, 1.035, 0.62, 1.09)), ("glow_green", road.rect(0.47, 1.05, 0.59, 1.075))]
    road.card(p, STEEL, road.rect(0.34, 1.025, 0.64, 1.1), marks, lambda u, v: (u, yf + 0.445, v), (0, 1, 0), (0, -0.008, 0))
    keys = [(KNOB, road.rect(0.37 + 0.065 * col, yf + 0.16 + 0.055 * row, 0.415 + 0.065 * col, yf + 0.195 + 0.055 * row))
            for row in range(3) for col in range(4)]
    road.card(p, STEEL, road.rect(0.34, yf + 0.145, 0.64, yf + 0.33), keys,
              lambda u, v: (u, v, 1.176 - (v - yf - 0.14) * 0.3), (0, 0, 1), (0, 0, -0.03))
    lib.lathe(p, DARK, [(0.07, 0.19), (0.11, 0.18), (0.13, 0.04)], centre=(-0.3, -0.12), n=12)
    lib.rod(p, CHROME, (-0.3, -0.12, 0.11), (-0.3, -0.12, 0.6), 0.028, n=8)
    lib.lathe(p, CHROME, [(0.28, 0.13), (0.305, 0.13)], centre=(-0.3, -0.12), n=12)
    lib.lathe(p, "cloth_red", [(0.59, 0.15), (0.61, 0.175), (0.65, 0.17), (0.665, 0.12)], centre=(-0.3, -0.12), n=14)
    yb = HALF_Y - 0.01 - WALL
    lib.block(p, "wood_light", (-0.8, yb - 0.24, 1.0), (0.8, yb + 0.002, 1.04))
    for x in (-0.6, 0.6):
        lib.sweep(p, DARK, [(x, yb, 0.8), (x, yb - 0.18, 1.0)], 0.014, n=4)
    for k, colour in enumerate(("label_blue", YELLOW, "tractor_green", RED)):
        lib.block(p, colour, (-0.7 + 0.14 * k, yb - 0.19, 1.035), (-0.59 + 0.14 * k, yb - 0.05, 1.19 + 0.03 * (k % 2)), cut=0.012)


def _booth_roof(p):
    """A closed roof: ceiling, lit header and an overhanging cap."""
    kit.slab(p, CASE, kit.rrect(-HALF_X, HALF_X, -HALF_Y, HALF_Y, 0.02, seg=1), "z", CEILING, CEILING + 0.05, 0.004)
    road.rounded_slab(p, RED, kit.rrect(-1.06, 1.06, -0.96, 0.96, 0.05, seg=2), "z", CEILING + 0.045, 2.76, 0.012)
    road.card(p, LAMP, road.rect(-0.82, 2.55, 0.82, 2.72), [(RED, road.rect(-0.62 + 0.45 * k, 2.6, -0.28 + 0.45 * k, 2.67))
                                                           for k in range(3)], road.face_front(-0.966), road.FRONT, (0, 0.012, 0))
    road.rounded_slab(p, CASE, kit.rrect(-1.1, 1.1, -1.0, 1.0, 0.1, seg=2), "z", 2.755, 2.85, 0.03)
    lib.lathe(p, LAMP, [(CEILING - 0.035, 0.11), (CEILING - 0.02, 0.15), (CEILING + 0.01, 0.16)], centre=(0.0, 0.0), n=12)


def attendant_booth():
    """A cashier's booth: windows all round, a sliding pay tray, counter and stool inside, a door in the right side.

    Parts: floor slab 2.2 x 2.0 x 0.08; four corner posts; banded low walls to 1.04 (front one slotted for the tray); glass to
    2.38 and a top rail to the ceiling at 2.46 (2.38 clear); Door 0.73 x 2.37 in the right wall with stops behind its edges; Tray
    through the slot; counter on two legs, register, stool, shelf with tins; roof, lit header, cap, to 2.85.

    Paint sections (swatch -> name):
    concrete -> Floor
    label_white -> Walls and roof cap
    label_red -> Color band
    metal_galv -> Frames and tray
    laminate -> Counter top
    office_grey -> Counter legs and register
    metal_dark -> Handles and register base
    screen -> Register window
    glow_green -> Register figures
    shoe_black -> Register keys
    cloth_red -> Stool seat
    wood_light -> Shelf
    label_blue -> First tin
    paint_yellow -> Second tin
    tractor_green -> Third tin
    glow_white -> Header and lamp
    fabric_grey -> Door hinges
    clear_glass -> Glass
    """
    p = kit.prop("RS_AttendantBooth_01")
    _booth_walls(p)
    _booth_door(p)
    _booth_inside(p)
    _booth_roof(p)
    p.emit("light", "Ceiling", (0, 0, 2.38), color="#fff4e0", energy=3)
    return p


MODELS = {"RS_PumpIsland_01": pump_island, "RS_FuelCanopy_01": canopy_modern, "RS_FuelCanopy_02": canopy_fifties,
          "RS_AirPump_01": air_pump_modern, "RS_AirPump_02": air_pump_fifties, "RS_CarVacuum_01": car_vacuum,
          "RS_SqueegeeStand_01": squeegee_stand, "RS_TankLids_01": tank_lids, "RS_TankVents_01": tank_vents,
          "RS_AttendantBooth_01": attendant_booth}
