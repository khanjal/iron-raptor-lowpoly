"""Diner room pieces of the roadside theme. Fronts face -Y, origin mid-base. Brief: docs/assets/briefs/roadside.md (D).

Booths and counters are cross sections in (d, z) run along a path on the floor: d is measured from the back of a booth (towards the
sitter) or from the server's side of a counter (towards the customer), so every straight piece, corner and end has one and the same
section and they butt without a step.

Parts
  booth: kick plate, base body with two chrome stripes, nose band, tufted seat (to 0.47), tufted back (to 1.035), back panel, ribbed
  cap, end panels with a chrome edge down to the floor. Counter: top (0.875-0.92), ribbed nose 0.28 in front of the body, front panel,
  kick plate, two shelves open to +Y, end walls, foot rail on brackets. Tables, chairs and stools: see each function.
"""

from math import cos, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: F401  before mathutils and bmesh
import bmesh
from mathutils import Matrix, Vector

import appliance_kit as kit
import fresh_lib as lib
import road_lib as road

CHROME, DARK, BLACK = "metal_galv", "metal_dark", "black"
VINYL, BACKREST, CREAM = "cloth_red", "flannel", "enamel_cream"
TRIM, CHINA = "office_grey", "porcelain"
COLUMN = "beard_grey"
LAMINATE = "laminate"
SEAT_TOP = 0.47
HIP = 0.08
END = 0.045                       # thickness of a booth's end panel


# ===== Sections run along a path ==================================================================================
def run(p, stations, section, colours, cap=None):
    """A closed solid: `section(g)` gives (d, z) points at each station (point, offset direction, groove 0-1). colours is one swatch
    or one per edge of the section; the two end faces take `cap` (the first colour)."""
    rings = []
    bm = bmesh.new()
    for (px, py), (mx, my), g in stations:
        rings.append([bm.verts.new((px + d * mx, py + d * my, z)) for d, z in section(g)])
    n = len(rings[0])
    names = [colours] * n if isinstance(colours, str) else list(colours)
    cap = cap or names[0]
    faces = []
    for a, b in zip(rings, rings[1:]):
        faces += [(bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])), names[k]) for k in range(n)]
    faces += [(bm.faces.new(rings[0]), cap), (bm.faces.new(rings[-1][::-1]), cap)]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    kit._pour(p, faces)
    bm.free()


def _normal(a, b):
    """The unit offset direction of the segment a-b: to the right of the way it runs."""
    t = (Vector(b) - Vector(a)).normalized()
    return Vector((t.y, -t.x))


def stations(points, channels=None):
    """Stations along a polyline, mitred at its corners. channels: puffs per segment, grooved between them."""
    out = []
    normals = [_normal(a, b) for a, b in zip(points, points[1:])]
    for i, (a, b) in enumerate(zip(points, points[1:])):
        n = normals[i]
        before = normals[i - 1] if i else n
        m = (before + n) / (1 + before.dot(n))
        out.append((tuple(a), tuple(m), 1.0))
        count = channels[i] if channels else 0
        for c in range(count):
            for s, g in ((0.0, 1.0), (0.22, 0.12), (0.78, 0.12)):
                if c or s:
                    at = Vector(a).lerp(Vector(b), (c + s) / count)
                    out.append((tuple(at), tuple(n), g))
    out.append((tuple(points[-1]), tuple(normals[-1]), 1.0))
    return out


def arc(cx, cy, r, start, stop, n):
    """n + 1 points of an arc, angles in degrees."""
    return [(cx + r * cos((start + (stop - start) * k / n) * pi / 180), cy + r * sin((start + (stop - start) * k / n) * pi / 180))
            for k in range(n + 1)]


def extrude(p, colour, outline, x0, x1):
    """A (y, z) outline pushed from x0 to x1."""
    run(p, [((x0, 0), (0, 1), 1), ((x1, 0), (0, 1), 1)], lambda g: outline, colour)


# ===== Booths =====================================================================================================
def _tall(z, stretch):
    return z if z <= SEAT_TOP else SEAT_TOP + (z - SEAT_TOP) * stretch


def booth_run(p, path, channels, stretch=1.0, back=True):
    """Seat, back, base and trim of a booth along its back line `path`; the sitter is to the right of the way it runs."""
    soft = stations(path, channels)
    hard = stations(path)

    def seat(g):
        return [(0.14, 0.375), (0.575, 0.375), (0.61 - 0.004 * g, 0.39), (0.61 - 0.012 * g, 0.432 - 0.004 * g),
                (0.592 - 0.014 * g, 0.456 - 0.012 * g), (0.555, SEAT_TOP - 0.02 * g), (0.2, 0.462 - 0.02 * g), (0.14, 0.44)]

    def backrest(g):
        points = [(0.035, 0.38), (0.215, 0.38), (0.22 - 0.012 * g, 0.47), (0.19 - 0.028 * g, 0.545), (0.215 - 0.032 * g, 0.64),
                  (0.178 - 0.032 * g, 0.9), (0.152 - 0.028 * g, 0.985), (0.11, 1.03), (0.035, 1.032)]
        return [(d, _tall(z, stretch)) for d, z in points]

    run(p, soft, seat, VINYL)
    run(p, soft, backrest, BACKREST)
    run(p, hard, lambda g: [(0.035, 0.0), (0.555, 0.0), (0.555, 0.11), (0.035, 0.11)], "hair_grey")
    base = [(0.012, 0.095), (0.59, 0.095), (0.59, 0.14), (0.59, 0.158), (0.59, 0.174), (0.59, 0.192), (0.59, 0.378), (0.012, 0.378)]
    run(p, hard, lambda g: base, [CREAM, CREAM, CHROME, CREAM, CHROME, CREAM, CREAM, CREAM], cap=CREAM)
    nose = [(0.56, 0.334), (0.603, 0.334), (0.608, 0.348), (0.598, 0.359), (0.608, 0.37), (0.603, 0.384), (0.56, 0.384)]
    run(p, hard, lambda g: nose, CHROME)
    if back:
        wall = [(0.0, 0.35), (0.045, 0.35), (0.045, _tall(1.032, stretch)), (0.0, _tall(1.032, stretch)), (0.0, 0.69), (0.0, 0.66)]
        run(p, hard, lambda g: wall, [LAMINATE] * 4 + [TRIM, LAMINATE], cap=LAMINATE)
        cap = [(0.005, 1.02), (0.115, 1.02), (0.124, 1.035), (0.112, 1.047), (0.118, 1.057), (0.1, 1.07), (0.022, 1.07), (0.005, 1.056)]
        run(p, hard, lambda g: [(d, _tall(z, stretch)) for d, z in cap], TRIM)


def _panel_profile(stretch):
    """An end panel's side view in (d, z), from its back foot over the top to its front foot."""
    points = [(-0.006, 0.0), (-0.006, 0.99), (0.02, 1.04), (0.065, 1.065), (0.135, 1.06), (0.18, 1.02), (0.215, 0.9), (0.255, 0.66),
              (0.305, 0.57), (0.375, 0.54), (0.555, 0.535), (0.6, 0.505), (0.617, 0.455), (0.617, 0.0)]
    return [(d, _tall(z, stretch)) for d, z in points]


def end_panel(p, at, towards, out, stretch=1.0, colour="barn_red"):
    """The end of a booth at the path point `at`: `towards` is the sitter's direction, `out` the way the path leaves it."""
    profile = _panel_profile(stretch)
    start = Vector(at) - Vector(out) * 0.004
    finish = Vector(at) + Vector(out) * END
    run(p, [(tuple(start), towards, 1), (tuple(finish), towards, 1)], lambda g: profile, colour)
    middle = Vector(at) + Vector(out) * (END / 2)
    edge = [(0.006, 0.0)] + [(d, z) for d, z in profile[1:-1]] + [(0.615, 0.0)]
    lib.sweep(p, "siding_grey", [(middle.x + towards[0] * d, middle.y + towards[1] * d, z) for d, z in edge], 0.015, n=4)


def booth_single():
    """A single booth bench in tufted vinyl.

    Paint sections (swatch -> name):
    hair_grey -> Kick plate
    enamel_cream -> Base panel
    metal_galv -> Base trim
    cloth_red -> Seat
    flannel -> Backrest
    office_grey -> Back trim
    laminate -> Back panel
    barn_red -> End panels
    siding_grey -> End trim
    """
    p = kit.prop("RS_Booth_01")
    booth_run(p, [(-0.565, 0.305), (0.565, 0.305)], [8])
    for x in (-1, 1):
        end_panel(p, (x * 0.565, 0.305), (0, -1), (x, 0))
    for k, x in enumerate((-0.27, 0.27)):
        p.slot(f"Seat_{k + 1}", (x, -0.1, SEAT_TOP + HIP), (0.52, 0.36, 0.5))
    return p


def booth_double():
    """Two booth benches back to back under one cap, between two shared end panels.

    Paint sections (swatch -> name):
    hair_grey -> Kick plates
    enamel_cream -> Base panels
    metal_galv -> Base trim
    cloth_red -> Seats
    flannel -> Backrests
    office_grey -> Back trim
    laminate -> Back filler
    barn_red -> End panels
    siding_grey -> End trim
    """
    p = kit.prop("RS_Booth_02")
    booth_run(p, [(-0.565, 0.0), (0.565, 0.0)], [6], back=False)
    booth_run(p, [(0.565, 0.0), (-0.565, 0.0)], [6], back=False)
    extrude(p, LAMINATE, [(-0.04, 0.0), (0.04, 0.0), (0.04, 1.032), (-0.04, 1.032)], -0.566, 0.566)
    cap = [(-0.115, 1.02), (0.115, 1.02), (0.124, 1.035), (0.112, 1.047), (0.118, 1.057), (0.09, 1.07), (-0.09, 1.07),
           (-0.118, 1.057), (-0.112, 1.047), (-0.124, 1.035)]
    extrude(p, TRIM, cap, -0.567, 0.567)
    half = _panel_profile(1.0)[3:]
    outline = [(-d, z) for d, z in reversed(half)] + half
    for x in (-1, 1):
        extrude(p, "barn_red", outline, *sorted((x * 0.561, x * 0.61)))
        lib.sweep(p, "siding_grey", [(x * 0.5875, y * 0.998, z) for y, z in outline], 0.015, n=4)
    for k, (x, y) in enumerate(((-0.27, -0.4), (0.27, -0.4), (0.27, 0.4), (-0.27, 0.4))):
        p.slot(f"Seat_{k + 1}", (x, y, SEAT_TOP + HIP), (0.52, 0.36, 0.5))
    return p


def booth_corner():
    """A corner booth: the seat and back turn the corner in three facets, channels following.

    Paint sections (swatch -> name):
    hair_grey -> Kick plate
    enamel_cream -> Base panel
    metal_galv -> Base trim
    cloth_red -> Seat
    flannel -> Backrest
    office_grey -> Back trim
    laminate -> Back panel
    barn_red -> End panels
    siding_grey -> End trim
    """
    p = kit.prop("RS_Booth_03")
    path = [(-0.95, -0.905)] + arc(-0.15, 0.15, 0.8, 180, 90, 3) + [(0.905, 0.95)]
    booth_run(p, path, [7, 1, 1, 1, 7])
    end_panel(p, path[0], (1, 0), (0, -1))
    end_panel(p, path[-1], (0, -1), (1, 0))
    for k, (x, y) in enumerate(((-0.55, -0.6), (-0.55, -0.05), (-0.36, 0.36), (0.1, 0.55), (0.62, 0.55))):
        p.slot(f"Seat_{k + 1}", (x, y, SEAT_TOP + HIP), (0.45, 0.45, 0.5))
    return p


def _round_top(p, centre, r, z, n=20):
    """A round laminate top with a ribbed chrome edge, its surface at height z."""
    ring = kit.oval(centre[0], centre[1], r - 0.012, r - 0.012, n=n)
    kit.skin(p, [kit.ring("z", z - 0.04, ring), kit.ring("z", z, ring)], LAMINATE)
    cx, cy = centre
    lib.lathe(p, CHROME, [(z - 0.045, r - 0.02), (z - 0.04, r), (z - 0.028, r - 0.006), (z - 0.016, r), (z - 0.006, r - 0.012)],
              centre=(cx, cy), n=n)


def _pedestal(p, x, y, top, foot, n=14, column=CHROME):
    """A chrome column on a dished floor plate, up into the underside of a top at height `top`."""
    lib.lathe(p, DARK, [(0.0, foot), (0.015, foot), (0.035, foot * 0.55), (0.055, 0.06)], centre=(x, y), n=n)
    lib.lathe(p, column, [(0.045, 0.045), (top - 0.02, 0.045)], centre=(x, y), n=12)
    lib.lathe(p, DARK, [(top - 0.025, 0.12), (top + 0.004, 0.14)], centre=(x, y), n=n)


def booth_half_round():
    """A half-round booth round a table: the back bends in six facets.

    Paint sections (swatch -> name):
    hair_grey -> Kick plate
    enamel_cream -> Base panel
    metal_galv -> Base trim
    beard_grey -> Table column
    cloth_red -> Seat
    flannel -> Backrest
    office_grey -> Back trim
    laminate -> Back and tabletop
    barn_red -> End panels
    siding_grey -> End trim
    metal_dark -> Table foot
    """
    p = kit.prop("RS_Booth_04")
    stretch = 1.19
    path = [(-1.15, -0.755)] + arc(0, -0.35, 1.15, 180, 0, 6) + [(1.15, -0.755)]
    booth_run(p, path, [2, 2, 2, 2, 2, 2, 2, 2], stretch=stretch)
    end_panel(p, path[0], (1, 0), (0, -1), stretch)
    end_panel(p, path[-1], (-1, 0), (0, -1), stretch)
    _round_top(p, (0, -0.35), 0.52, 0.76, n=18)
    _pedestal(p, 0, -0.35, 0.72, 0.27, column=COLUMN)
    for k, a in enumerate((180, 135, 90, 45, 0)):
        x, y = arc(0, -0.35, 0.78, a, a, 1)[0]
        p.slot(f"Seat_{k + 1}", (x, y - (0.2 if a in (0, 180) else 0), SEAT_TOP + HIP), (0.45, 0.45, 0.5))
    return p


def booth_wooden():
    """A plank-built booth with a high back, arched end boards and a coat hook.

    Paint sections (swatch -> name):
    wood_dark -> End boards
    wood_light -> Back boards
    log -> Seat planks
    bark -> Rails
    copper -> Coat hook
    """
    p = kit.prop("RS_Booth_05")
    end = [(-0.305, 0.0), (-0.22, 0.0), (-0.18, 0.09), (0.18, 0.09), (0.22, 0.0), (0.305, 0.0), (0.305, 1.15), (0.27, 1.2),
           (0.2, 1.22), (0.13, 1.2), (0.09, 1.12), (0.06, 0.72), (-0.02, 0.63), (-0.24, 0.62), (-0.305, 0.55)]
    for x in (-1, 1):
        extrude(p, "wood_dark", end, *sorted((x * 0.565, x * 0.61)))
    for k in range(3):
        y0 = -0.3 + 0.142 * k
        kit.block(p, "log", (-0.57, y0, 0.42), (0.57, y0 + 0.14, SEAT_TOP), r=0.008, bev=0.007, axis="x")
    kit.block(p, "bark", (-0.57, -0.27, 0.33), (0.57, -0.235, 0.425), axis="x")
    for k in range(7):
        x0 = -0.567 + 0.162 * k
        kit.block(p, "wood_light", (x0, 0.14, 0.4), (x0 + 0.161, 0.185, 1.14), r=0.012, bev=0.007, axis="y")
    kit.block(p, "bark", (-0.575, 0.125, 1.11), (0.575, 0.21, 1.19), r=0.02, axis="x")
    kit.block(p, "bark", (-0.57, 0.175, 0.62), (0.57, 0.215, 0.69), axis="x")
    kit.block(p, "bark", (-0.57, 0.16, 0.33), (0.57, 0.2, 0.425), axis="x")
    kit.block(p, "copper", (0.605, 0.17, 1.0), (0.622, 0.21, 1.11), r=0.006)
    lib.sweep(p, "copper", [(0.616, 0.19, 1.03), (0.65, 0.19, 1.025), (0.662, 0.19, 1.085)], 0.011, n=6)
    for k, x in enumerate((-0.27, 0.27)):
        p.slot(f"Seat_{k + 1}", (x, -0.08, SEAT_TOP + HIP), (0.52, 0.36, 0.5))
    return p


# ===== Tables =====================================================================================================
def _slab_top(p, hx, hy, z, r=0.05):
    """A rectangular laminate top with one closed ribbed chrome band round it, its surface at height z."""
    kit.slab(p, LAMINATE, kit.rrect(-hx + 0.017, hx - 0.017, -hy + 0.017, hy - 0.017, r - 0.006, seg=2), "z", z - 0.038, z, 0.002)
    road.ribbed_band(p, CHROME, kit.rrect(-hx, hx, -hy, hy, r + 0.008, seg=2), z - 0.045, z - 0.003, depth=0.006, ribs=1)


def _plate_setting(p, x, y, z, food):
    """A plate with something on it and a cup beside it."""
    lib.lathe(p, CHINA, [(z - 0.001, 0.07), (z + 0.012, 0.11), (z + 0.016, 0.108)], centre=(x, y), n=12)
    lib.lathe(p, food, [(z + 0.014, 0.06), (z + 0.035, 0.055), (z + 0.045, 0.02)], centre=(x, y), n=8)
    lib.lathe(p, CHINA, [(z - 0.001, 0.028), (z + 0.075, 0.042), (z + 0.078, 0.034), (z + 0.066, 0.031)], centre=(x + 0.19, y), n=10)


def _quarter_turn(p):
    """Turn a finished prop so that what was at +X is at +Y."""
    turn = Matrix.Rotation(pi / 2, 4, "Z")
    for bm in p.parts.values():
        bm.transform(turn)
    p.slots = {name: (tuple(turn @ Vector(at)), (size[1], size[0], size[2]), part) for name, (at, size, part) in p.slots.items()}


def booth_set():
    """Two booth benches facing each other over a table set for two, closed at one end by a wall panel.

    Paint sections (swatch -> name):
    hair_grey -> Kick plates
    enamel_cream -> Bases and wall
    metal_galv -> Metal trim
    cloth_red -> Seats
    flannel -> Backrests
    office_grey -> Back trim
    laminate -> Backs and tabletop
    barn_red -> End panels
    siding_grey -> End trim
    metal_dark -> Table foot
    porcelain -> Plates and cups
    crust -> Sandwich
    food_orange -> Fries
    label_red -> Ketchup bottle
    """
    p = kit.prop("RS_BoothSet_01")
    half = 0.95
    booth_run(p, [(-0.565, half), (0.565, half)], [5])
    booth_run(p, [(0.565, -half), (-0.565, -half)], [5])
    for y, towards in ((half, (0, -1)), (-half, (0, 1))):
        for x in (-1, 1):
            end_panel(p, (x * 0.565, y), towards, (x, 0))
    kit.block(p, CREAM, (0.607, -0.36, 0.0), (0.66, 0.36, 1.05), r=0.01, axis="x")
    kit.block(p, CHROME, (0.6, -0.365, 1.045), (0.667, 0.365, 1.075), r=0.008, axis="y")
    _slab_top(p, 0.56, 0.33, 0.76)
    kit.block(p, CHROME, (0.55, -0.15, 0.67), (0.61, 0.15, 0.722), r=0.006)
    _pedestal(p, -0.05, 0, 0.72, 0.24)
    _plate_setting(p, -0.12, -0.19, 0.76, "crust")
    _plate_setting(p, -0.12, 0.19, 0.76, "food_orange")
    lib.lathe(p, "label_red", [(0.759, 0.03), (0.87, 0.032), (0.9, 0.012), (0.93, 0.01)], centre=(0.42, -0.05), n=8)
    kit.block(p, CHROME, (0.37, 0.06, 0.759), (0.47, 0.13, 0.875), r=0.012)
    for k, (x, y) in enumerate(((-0.27, 0.56), (0.27, 0.56), (-0.27, -0.56), (0.27, -0.56))):
        p.slot(f"Seat_{k + 1}", (x, y, SEAT_TOP + HIP), (0.52, 0.36, 0.5))
    _quarter_turn(p)
    return p


def table_booth():
    """A booth table: one leg and a bracket to the wall at its +X end.

    Paint sections (swatch -> name):
    laminate -> Tabletop
    metal_galv -> Edge and leg
    metal_dark -> Leg foot
    office_grey -> Wall bracket
    """
    p = kit.prop("RS_DinerTable_01")
    _slab_top(p, 0.585, 0.355, 0.76)
    _pedestal(p, -0.22, 0, 0.72, 0.26)
    kit.block(p, TRIM, (0.556, -0.24, 0.6), (0.583, 0.24, 0.724), r=0.008, axis="x")
    for y in (-0.16, 0.16):
        lib.sweep(p, TRIM, [(0.568, y, 0.615), (0.3, y, 0.718)], 0.017, n=4)
        for z in (0.63, 0.69):
            lib.rod(p, "metal_dark", (0.578, y * 1.3, z), (0.59, y * 1.3, z), 0.012)
    return p


def table_round():
    """A round pedestal table.

    Paint sections (swatch -> name):
    laminate -> Tabletop
    metal_galv -> Edge and column
    metal_dark -> Foot
    """
    p = kit.prop("RS_DinerTable_02")
    _round_top(p, (0, 0), 0.38, 0.76, n=24)
    _pedestal(p, 0, 0, 0.72, 0.25, n=18)
    return p


def table_square():
    """A square table on four chrome tube legs.

    Paint sections (swatch -> name):
    laminate -> Tabletop
    metal_galv -> Edge and legs
    office_grey -> Apron
    black -> Glides
    """
    p = kit.prop("RS_DinerTable_03")
    _slab_top(p, 0.4, 0.4, 0.76)
    kit.frame(p, TRIM, kit.rrect(-0.355, 0.355, -0.355, 0.355, 0.04, seg=1), kit.rrect(-0.32, 0.32, -0.32, 0.32, 0.03, seg=1),
              "z", 0.66, 0.724)
    for x in (-1, 1):
        for y in (-1, 1):
            lib.sweep(p, CHROME, [(x * 0.352, y * 0.352, 0.018), (x * 0.33, y * 0.33, 0.72)], 0.024, n=8)
            lib.lathe(p, BLACK, [(0.0, 0.027), (0.025, 0.025)], centre=(x * 0.352, y * 0.352), n=8)
    return p


# ===== Chairs and stools ==========================================================================================
def chair():
    """A chrome tube chair with a padded seat and back.

    Paint sections (swatch -> name):
    metal_galv -> Frame
    cloth_red -> Seat pad
    flannel -> Back pad
    office_dark -> Seat board
    enamel_cream -> Back stripe
    black -> Glides
    """
    p = kit.prop("RS_DinerChair_01")
    for x in (-0.18, 0.18):
        for y, top in ((-0.195, 0.0), (0.195, 0.0)):
            lib.lathe(p, BLACK, [(top, 0.022), (0.022, 0.02)], centre=(x, y), n=6)
    rear = [(-0.18, 0.195, 0.015), (-0.18, 0.165, 0.45), (-0.18, 0.21, 0.78), (-0.155, 0.222, 0.84), (-0.1, 0.228, 0.855),
            (0.1, 0.228, 0.855), (0.155, 0.222, 0.84), (0.18, 0.21, 0.78), (0.18, 0.165, 0.45), (0.18, 0.195, 0.015)]
    lib.sweep(p, CHROME, rear, 0.018, n=8)
    for x in (-0.18, 0.18):
        lib.sweep(p, CHROME, [(x, -0.195, 0.015), (x, -0.17, 0.4), (x, -0.13, 0.425), (x, 0.17, 0.425)], 0.018, n=8)
        lib.rod(p, CHROME, (x, -0.18, 0.2), (x, 0.182, 0.2), 0.011)
    kit.block(p, "office_dark", (-0.195, -0.2, 0.415), (0.195, 0.165, 0.45), r=0.05, axis="z")
    road.rounded_slab(p, VINYL, kit.rrect(-0.205, 0.205, -0.225, 0.165, 0.07, seg=3), "z", 0.445, 0.49, 0.022, steps=3)
    pad = kit.rrect(-0.172, 0.172, 0.62, 0.8, 0.04, seg=2)
    road.rounded_slab(p, BACKREST, pad, "y", 0.185, 0.245, 0.018)
    road.card(p, CREAM, road.rect(-0.14, 0.695, 0.14, 0.725), [], road.face_front(0.183), road.FRONT, (0, 0.006, 0))
    p.slot("Seat_1", (0, -0.03, 0.49 + HIP), (0.4, 0.4, 0.5))
    return p


def _stool_base(p):
    """Flanged base with four hex bolts, fluted column, foot ring on three spokes and the bearing on top."""
    lib.lathe(p, CHROME, [(0.0, 0.17), (0.012, 0.172), (0.022, 0.158), (0.022, 0.118), (0.05, 0.072), (0.09, 0.058)], n=16)
    for k in range(4):
        a = tau * (k + 0.5) / 4
        lib.lathe(p, DARK, [(0.021, 0.013), (0.032, 0.013), (0.035, 0.009)], centre=(0.138 * cos(a), 0.138 * sin(a)), n=6)
    lib.tube(p, TRIM, "z", [(0.085, 0.048, 0.048, 0, 0), (0.45, 0.04, 0.04, 0, 0)], n=16, flute=0.84)
    lib.lathe(p, "siding_grey", [(0.19, 0.052), (0.2, 0.062), (0.23, 0.062), (0.24, 0.052)], n=16)
    ring = [(0.155 * cos(tau * k / 18), 0.155 * sin(tau * k / 18), 0.215) for k in range(18)]
    lib.sweep(p, "siding_grey", ring, 0.014, n=5, closed=True)
    for k in range(3):
        a = tau * k / 3 - pi / 2
        lib.rod(p, "siding_grey", (0.04 * cos(a), 0.04 * sin(a), 0.215), (0.155 * cos(a), 0.155 * sin(a), 0.215), 0.01)
    lib.lathe(p, TRIM, [(0.44, 0.046), (0.455, 0.062), (0.5, 0.066), (0.512, 0.05)], n=16)


def stool_mushroom():
    """A fixed counter stool: a piped mushroom cushion on a fluted column.

    Paint sections (swatch -> name):
    metal_galv -> Base
    metal_dark -> Base bolts
    office_grey -> Column
    siding_grey -> Foot ring
    office_dark -> Seat plate
    hair_grey -> Seat rim
    cloth_red -> Seat cushion
    enamel_cream -> Cushion piping
    """
    p = kit.prop("RS_DinerStool_01")
    _stool_base(p)
    with p.part("Seat", pivot=(0, 0, 0.51), kind="spin", axis="z", limit=360):
        lib.lathe(p, "office_dark", [(0.512, 0.12), (0.535, 0.13)], n=16)
        lib.lathe(p, "hair_grey", [(0.53, 0.168), (0.537, 0.184), (0.55, 0.176), (0.562, 0.186), (0.574, 0.178)], n=20)
        lib.lathe(p, VINYL, [(0.57, 0.172), (0.584, 0.19), (0.604, 0.192), (0.626, 0.176), (0.643, 0.14), (0.654, 0.09),
                             (0.66, 0.02)], n=18)
        ring = [(0.183 * cos(tau * k / 18), 0.183 * sin(tau * k / 18), 0.575) for k in range(18)]
        lib.sweep(p, CREAM, ring, 0.008, n=4, closed=True)
        lib.lathe(p, VINYL, [(0.656, 0.028), (0.665, 0.022), (0.668, 0.008)], n=10)
    p.slot("Seat_1", (0, 0, 0.66 + HIP), (0.36, 0.36, 0.5))
    return p


def stool_backed():
    """A counter stool with a squared seat and a low padded back on two chrome stays.

    Paint sections (swatch -> name):
    metal_galv -> Base and stays
    metal_dark -> Base bolts
    office_grey -> Column
    siding_grey -> Foot ring
    office_dark -> Seat plate
    cloth_red -> Seat cushion
    flannel -> Back pad
    """
    p = kit.prop("RS_DinerStool_02")
    _stool_base(p)
    with p.part("Seat", pivot=(0, 0, 0.51), kind="spin", axis="z", limit=360):
        lib.lathe(p, "office_dark", [(0.512, 0.12), (0.545, 0.14)], n=16)
        road.rounded_slab(p, VINYL, kit.rrect(-0.195, 0.195, -0.2, 0.17, 0.09, seg=3), "z", 0.54, 0.625, 0.028, steps=3)
        for x in (-0.11, 0.11):
            lib.sweep(p, CHROME, [(x, 0.05, 0.545), (x, 0.195, 0.56), (x, 0.212, 0.63), (x, 0.205, 0.82)], 0.016, n=8)
        road.rounded_slab(p, BACKREST, kit.rrect(-0.2, 0.2, 0.75, 0.92, 0.065, seg=3), "y", 0.17, 0.235, 0.024)
    p.slot("Seat_1", (0, -0.02, 0.625 + HIP), (0.38, 0.36, 0.5))
    return p


def high_chair():
    """A wooden restaurant high chair: splayed legs, a tray rail all round, a crotch strap and a belt.

    Paint sections (swatch -> name):
    wood_light -> Seat and back
    wood_dark -> Legs and rails
    leather_brown -> Safety straps
    metal_galv -> Strap buckle
    """
    p = kit.prop("RS_HighChair_01")
    seat, rail = 0.52, 0.69
    for x in (-1, 1):
        for y in (-1, 1):
            lib.sweep(p, "wood_dark", [(x * 0.232, y * 0.232, 0.006), (x * 0.168, y * 0.158, seat)], 0.024, n=6)
            lib.rod(p, "wood_dark", (x * 0.168, y * 0.158, seat - 0.02), (x * 0.18, y * 0.17, rail), 0.017)
        lib.rod(p, "wood_dark", (x * 0.208, -0.205, 0.19), (x * 0.208, 0.205, 0.19), 0.013)
    lib.rod(p, "wood_dark", (-0.213, -0.21, 0.17), (0.213, -0.21, 0.17), 0.015)
    lib.rod(p, "wood_dark", (-0.2, 0.196, 0.25), (0.2, 0.196, 0.25), 0.013)
    road.rounded_slab(p, "wood_light", kit.rrect(-0.2, 0.2, -0.185, 0.19, 0.045, seg=2), "z", seat - 0.035, seat, 0.012)
    loop = [(-0.17, 0.19, rail), (-0.195, 0.14, rail), (-0.195, -0.18, rail), (-0.16, -0.215, rail), (0.16, -0.215, rail),
            (0.195, -0.18, rail), (0.195, 0.14, rail), (0.17, 0.19, rail)]
    lib.sweep(p, "wood_dark", loop, 0.022, n=6)
    for x in (-0.13, 0.13):
        lib.rod(p, "wood_dark", (x * 1.3, 0.172, seat - 0.02), (x * 1.25, 0.2, 0.77), 0.018)
    road.rounded_slab(p, "wood_light", kit.rrect(-0.195, 0.195, 0.66, 0.785, 0.05, seg=2), "y", 0.178, 0.214, 0.01)
    lib.sweep(p, "leather_brown", [(0, -0.06, seat - 0.004), (0, -0.14, seat + 0.03), (0, -0.2, 0.62), (0, -0.215, rail + 0.016)],
              0.022, n=4)
    for x in (-1, 1):
        lib.sweep(p, "leather_brown", [(x * 0.19, 0.1, seat - 0.004), (x * 0.1, 0.02, seat + 0.012), (x * 0.015, -0.035, seat + 0.012)],
                  0.013, n=4)
    kit.block(p, CHROME, (-0.03, -0.065, seat - 0.002), (0.03, -0.015, seat + 0.028), r=0.006, axis="z")
    p.slot("Seat_1", (0, 0.04, seat + HIP), (0.34, 0.3, 0.4))
    return p


def wait_bench():
    """A padded entry bench: a channelled cushion on a wooden apron and chrome legs.

    Paint sections (swatch -> name):
    cloth_red -> Cushion
    enamel_cream -> Cushion piping
    wood_dark -> Apron
    metal_galv -> Legs
    black -> Glides
    """
    p = kit.prop("RS_WaitBench_01")
    road.cushion_seat(p, VINYL, -0.65, 0.65, ((-0.25, 0.39, 0.45), (-0.225, 0.385, 0.49), (-0.18, 0.385, 0.505),
                                             (0.18, 0.385, 0.505), (0.225, 0.385, 0.49), (0.25, 0.39, 0.45)), 0.022, 7)
    outline = kit.rrect(-0.645, 0.645, -0.243, 0.243, 0.03, seg=1)
    road.ribbed_band(p, CREAM, outline, 0.375, 0.4, depth=0.004, ribs=0)
    kit.slab(p, "wood_dark", kit.rrect(-0.63, 0.63, -0.228, 0.228, 0.025, seg=1), "z", 0.29, 0.385, 0.012)
    for x in (-0.57, 0.57):
        for y in (-0.175, 0.175):
            lib.sweep(p, CHROME, [(x * 1.05, y * 1.12, 0.015), (x, y, 0.3)], 0.022, n=8)
            lib.lathe(p, BLACK, [(0.0, 0.028), (0.025, 0.025)], centre=(x * 1.05, y * 1.12), n=8)
        lib.rod(p, CHROME, (x * 1.03, -0.19, 0.11), (x * 1.03, 0.19, 0.11), 0.012)
    lib.rod(p, CHROME, (-0.587, 0, 0.11), (0.587, 0, 0.11), 0.012)
    for k, x in enumerate((-0.33, 0.33)):
        p.slot(f"Seat_{k + 1}", (x, 0, 0.5 + HIP), (0.55, 0.42, 0.5))
    return p


# ===== Counter ====================================================================================================
SERVER = 0.375                    # y of a straight counter's server side
FACE = 0.47                       # d of the body's face on the customer's side: 0.28 of the top overhangs it
TOP = 0.92
RAIL_D, RAIL_Z = 0.6, 0.18
NOSE = [(0.718, 0.866), (0.744, 0.866), (0.75, 0.874), (0.74, 0.882), (0.75, 0.89), (0.74, 0.898), (0.75, 0.906),
        (0.744, 0.916), (0.718, 0.916)]
FRONT_PANEL = [(FACE - 0.03, 0.095), (FACE, 0.095), (FACE, 0.16), (FACE, 0.3), (FACE, 0.62), (FACE, 0.645), (FACE, 0.685),
               (FACE, 0.71), (FACE, 0.8775), (FACE - 0.03, 0.8775)]
KICK = [(0.39, 0.0), (FACE - 0.025, 0.0), (FACE - 0.025, 0.0952), (0.39, 0.0952)]
FLOOR_SHELF = [(0.03, 0.095), (FACE - 0.0305, 0.095), (FACE - 0.0305, 0.13), (0.03, 0.13)]
MID_SHELF = [(0.08, 0.48), (FACE - 0.0305, 0.48), (FACE - 0.0305, 0.505), (0.08, 0.505)]
END_WALL = [(0.03, 0.0), (FACE - 0.001, 0.0), (FACE - 0.001, 0.8785), (0.03, 0.8785)]


def top_slab(p, path_stations):
    """The laminate top and its ribbed nose: the one profile every section shares."""
    run(p, path_stations, lambda g: [(0.0, 0.878), (0.7182, 0.878), (0.7182, TOP), (0.0, TOP)], LAMINATE)
    run(p, path_stations, lambda g: NOSE, CHROME)


def counter_run(p, path, rail=True):
    """A counter along its server line `path`, the customer to the right of the way it runs."""
    st = stations(path)
    top_slab(p, st)
    stripes = [CREAM, CREAM, VINYL, CREAM, CHROME, CREAM, CHROME, CREAM, CREAM, CREAM]
    run(p, st, lambda g: FRONT_PANEL, stripes, cap=CREAM)
    run(p, st, lambda g: KICK, "hair_grey")
    run(p, st, lambda g: FLOOR_SHELF, TRIM)
    run(p, st, lambda g: MID_SHELF, TRIM)
    if rail:
        lib.sweep(p, "siding_grey", [(x + RAIL_D * mx, y + RAIL_D * my, RAIL_Z) for (x, y), (mx, my), _ in st], 0.024, n=8)


def bracket(p, at, towards):
    """A foot rail bracket out of the body's face at the path point `at`."""
    x, y = at
    mx, my = towards

    def point(d, z):
        return (x + d * mx, y + d * my, z)

    lib.sweep(p, "siding_grey", [point(FACE - 0.01, 0.3), point(RAIL_D, 0.2), point(RAIL_D, RAIL_Z)], 0.014, n=6)


def end_wall(p, x0, x1):
    """A partition across a straight counter from x0 to x1."""
    run(p, [((x0, SERVER), (0, -1), 1), ((x1, SERVER), (0, -1), 1)], lambda g: END_WALL, TRIM)


def _plates(p, x, y, z, count):
    for i in range(count):
        base = z + 0.017 * i
        lib.lathe(p, CHINA, [(base - 0.001, 0.07), (base + 0.014, 0.11), (base + 0.018, 0.1)], centre=(x, y), n=10)


def _cups(p, x, y, z, count):
    for i in range(count):
        lib.lathe(p, CHINA, [(z - 0.001, 0.028), (z + 0.08, 0.042), (z + 0.084, 0.035), (z + 0.07, 0.032)],
                  centre=(x + 0.1 * i, y), n=8)


def _tub(p, x, y, z):
    """A bus tub."""
    kit.slab(p, "office_dark", kit.rrect(x - 0.17, x + 0.17, y - 0.12, y + 0.12, 0.04, seg=1), "z", z - 0.001, z + 0.02, 0.004)
    kit.frame(p, "office_dark", kit.rrect(x - 0.19, x + 0.19, y - 0.14, y + 0.14, 0.04, seg=1),
              kit.rrect(x - 0.165, x + 0.165, y - 0.115, y + 0.115, 0.03, seg=1), "z", z + 0.14, z + 0.015)


def counter_straight():
    """A straight counter section: paneled front with stripes, foot rail, shelves with dishes on the server's side.

    Paint sections (swatch -> name):
    laminate -> Countertop
    metal_galv -> Edge and stripes
    enamel_cream -> Front panel
    cloth_red -> Front band
    hair_grey -> Kick plate
    office_grey -> Shelves and ends
    siding_grey -> Foot rail
    porcelain -> Dishes
    office_dark -> Bus tub
    """
    p = kit.prop("RS_DinerCounter_01")
    counter_run(p, [(-0.9, SERVER), (0.9, SERVER)])
    end_wall(p, -0.899, -0.875)
    end_wall(p, 0.875, 0.899)
    end_wall(p, -0.012, 0.012)
    for x in (-0.6, 0.0, 0.6):
        bracket(p, (x, SERVER), (0, -1))
    _plates(p, -0.62, 0.18, 0.505, 4)
    _plates(p, -0.35, 0.18, 0.505, 2)
    _cups(p, 0.2, 0.18, 0.505, 5)
    _tub(p, 0.45, 0.18, 0.13)
    _plates(p, -0.45, 0.18, 0.13, 3)
    return p


def _corner_path():
    """Server line of the outer corner: from -X round to +Y."""
    return [(-0.475, 0.275)] + arc(-0.375, 0.375, 0.1, -90, 0, 4) + [(-0.275, 0.475)]


def counter_corner():
    """An outer corner section: the front rounds the corner in four facets.

    Paint sections (swatch -> name):
    laminate -> Countertop
    metal_galv -> Edge and stripes
    enamel_cream -> Front panel
    cloth_red -> Front band
    hair_grey -> Kick plate
    office_grey -> Shelves and ends
    siding_grey -> Foot rail
    porcelain -> Dishes
    """
    p = kit.prop("RS_DinerCounter_02")
    path = _corner_path()
    counter_run(p, path)
    run(p, [((-0.474, 0.275), (0, -1), 1), ((-0.45, 0.275), (0, -1), 1)], lambda g: END_WALL, TRIM)
    run(p, [((-0.275, 0.45), (1, 0), 1), ((-0.275, 0.474), (1, 0), 1)], lambda g: END_WALL, TRIM)
    bracket(p, (-0.37 + 0.0707, 0.375 - 0.0707), (0.707, -0.707))
    _plates(p, -0.13, 0.13, 0.505, 3)
    _plates(p, -0.2, 0.07, 0.13, 2)
    return p


def counter_end():
    """A rounded end section: a quarter round that closes a run.

    Paint sections (swatch -> name):
    laminate -> Countertop
    metal_galv -> Edge and stripes
    enamel_cream -> Front panel
    cloth_red -> Front band
    hair_grey -> Kick plate
    office_grey -> Shelves and ends
    siding_grey -> Foot rail
    porcelain -> Dishes
    """
    p = kit.prop("RS_DinerCounter_03")
    path = [(-0.385, SERVER)] + arc(-0.379, SERVER + 0.002, 0.002, -90, 0, 5) + [(-0.377, SERVER + 0.003)]
    counter_run(p, path)
    end_wall(p, -0.384, -0.379)
    bracket(p, (-0.3762, 0.3762), (0.707, -0.707))
    _cups(p, -0.2, 0.15, 0.505, 2)
    _plates(p, -0.15, 0.15, 0.13, 3)
    return p


def counter_gate():
    """A gate section: the top lifts as a flap and the half door below it swings in.

    Paint sections (swatch -> name):
    laminate -> Countertop
    metal_galv -> Edge and hinges
    office_grey -> End walls
    enamel_cream -> Gate panel
    cloth_red -> Gate band
    hair_grey -> Kick blocks
    black -> Flap grip
    """
    p = kit.prop("RS_DinerCounter_04")
    end_wall(p, -0.399, -0.374)
    end_wall(p, 0.374, 0.399)
    top_slab(p, [((-0.4, SERVER), (0, -1), 1), ((-0.3602, SERVER), (0, -1), 1)])
    top_slab(p, [((0.368, SERVER), (0, -1), 1), ((0.4, SERVER), (0, -1), 1)])
    for x in (-0.3875, 0.3875):
        kit.block(p, "hair_grey", (x - 0.0125, -0.09, 0.0), (x + 0.0125, -0.05, 0.11), r=0.004)
    pivot = (-0.36, 0.0, 0.928)                            # above the top, so nothing of the flap swings into the ledge
    kit.knuckles(p, CHROME, "y", pivot, (-0.26, 0.29), 0.0092, (-1, 0, 0), 0.028, length=0.03)
    kit.block(p, TRIM, (0.345, 0.2, 0.855), (0.376, 0.3, 0.877), r=0.004)
    with p.part("Flap", pivot=pivot, axis="y", limit=-88):
        kit.barrel(p, CHROME, "y", pivot, -0.2606, 0.2906, 0.0085)
        top_slab(p, [((-0.3595, SERVER), (0, -1), 1), ((0.364, SERVER), (0, -1), 1)])
        kit.block(p, BLACK, (0.29, -0.05, TOP - 0.002), (0.34, 0.05, TOP + 0.014), r=0.006, axis="z")
    hinge = (-0.362, -0.075, 0.5)
    kit.knuckles(p, CHROME, "z", hinge, (0.16, 0.82), 0.011, (-1, 0, 0), 0.016, length=0.03)
    with p.part("Gate", pivot=hinge, axis="z", limit=88):
        kit.barrel(p, CHROME, "z", hinge, 0.1594, 0.8206, 0.011)
        road.card(p, CREAM, road.rect(-0.3605, 0.06, 0.369, 0.868), [(VINYL, road.rect(-0.33, 0.162, 0.337, 0.3)),
                                                                  (CHROME, road.rect(-0.33, 0.62, 0.337, 0.645)),
                                                                  (CHROME, road.rect(-0.33, 0.685, 0.337, 0.71))],
                  road.face_front(hinge[1] - 0.011), road.FRONT, (0, 0.022, 0))
    return p


MODELS = {"RS_Booth_01": booth_single, "RS_Booth_02": booth_double, "RS_Booth_03": booth_corner, "RS_Booth_04": booth_half_round,
          "RS_Booth_05": booth_wooden, "RS_BoothSet_01": booth_set, "RS_DinerTable_01": table_booth,
          "RS_DinerTable_02": table_round, "RS_DinerTable_03": table_square, "RS_DinerChair_01": chair,
          "RS_DinerStool_01": stool_mushroom, "RS_DinerStool_02": stool_backed, "RS_DinerCounter_01": counter_straight,
          "RS_DinerCounter_02": counter_corner, "RS_DinerCounter_03": counter_end, "RS_DinerCounter_04": counter_gate,
          "RS_HighChair_01": high_chair, "RS_WaitBench_01": wait_bench}


if __name__ == "__main__":
    lib.run(MODELS, "Roadside")
