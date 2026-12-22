"""Tires, stacks, the tire rack and wheel chocks of the roadside garage bay.

A tire is a closed round ring about its own axis: you look through it. Fronts face -Y, origin mid-base.
Brief: docs/assets/briefs/roadside.md (C). Parts of every model are listed in its function's docstring.
"""

from math import cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: F401  before mathutils and bmesh: the venv build only has them once bpy is in
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import appliance_kit as kit
import fresh_lib as lib
import road_lib as road

RUBBER, GROOVE, BAND, WALL, HOLE = "rubber", "black_b", "black_c", "office_dark", "black"
SIDES, FINE_SIDES = 14, 16
STEP = 0.006                                    # m: how far a settling tire moves between two looks
SINK = 0.0025                                   # m: how far it then presses into what carries it, so that they meet


def _profile(radius, width, bore, fine):
    """The cross-section as (axial, radial) points going round, and the swatch of each edge to the next point.

    The sidewall bulges out in the middle; a fine tire also has a rim bead and a rounded shoulder and two tread grooves, the others
    one groove."""
    h = width / 2
    wall = radius - bore
    side = [(-0.7, bore)]
    colours = []
    if fine:
        side += [(-0.94, bore + 0.09 * wall), (-0.84, bore + 0.18 * wall), (-1.0, bore + 0.52 * wall), (-0.9, radius - 0.16 * wall)]
        colours = [RUBBER, RUBBER, RUBBER, BAND, RUBBER]
    else:
        side += [(-1.0, bore + 0.5 * wall)]
        colours = [RUBBER, BAND]
    side.append((-0.66, radius))
    deep = 0.05 * wall + 0.004
    centres = (-0.3, 0.3) if fine else (0.0,)
    tread, tread_colours = [], []
    for c in centres:
        tread += [(c - 0.09, radius), (c, radius - deep), (c + 0.09, radius)]
        tread_colours += [RUBBER, GROOVE, GROOVE]
    mirrored = [(-t, r) for t, r in reversed(side)]
    points = [(t * h, r) for t, r in side + tread + mirrored]
    return points, colours + tread_colours + [RUBBER] + colours[::-1] + [RUBBER]


def _notched(points, faces, corners, colour):
    """The quad `corners` with a small dark notch in it, pointing in from the edge between its last two corners."""
    quad = [points[i] for i in corners]

    def at(across, along):
        low = quad[0].lerp(quad[1], across)
        high = quad[3].lerp(quad[2], across)
        points.append(low.lerp(high, along))
        return len(points) - 1

    left, right, tip = at(0.34, 0.9), at(0.66, 0.9), at(0.5, 0.2)
    a, b, c, d = corners
    faces.append(((left, right, tip), GROOVE))
    for tri in ((a, b, tip), (b, right, tip), (b, c, right), (c, d, right), (d, left, right), (d, a, left), (a, tip, left)):
        faces.append((tri, colour))


def tire_mesh(at, normal, radius=0.33, width=0.21, bore=0.19, turn=0.0, fine=False, band=BAND):
    """A tire as (points, faces): an even circle round `at`, axle along `normal`, with grooves round its tread; a fine one (16 sides)
    also has notches at both shoulders, the others (14 sides) are plainer. faces are (point numbers, swatch)."""
    profile, colours = _profile(radius, width, bore, fine)
    colours = [band if c == BAND else c for c in colours]
    sides = FINE_SIDES if fine else SIDES
    spin = Vector((0, 0, 1)).rotation_difference(Vector(normal).normalized())
    centre = Vector(at)
    points, faces = [], []
    for k in range(sides):
        angle = turn + tau * k / sides
        points += [centre + spin @ Vector((r * cos(angle), r * sin(angle), t)) for t, r in profile]
    count = len(profile)
    edge = profile.index(min(profile, key=lambda q: (-q[1], q[0])))          # the near tread edge: the shoulder ends there
    far = count - 2 - edge                                                   # the far shoulder's edge number mirrors it
    for k in range(sides):
        one, two = k * count, (k + 1) % sides * count
        for j, colour in enumerate(colours):
            quad = (one + j, two + j, two + (j + 1) % count, one + (j + 1) % count)
            if fine and k % 2 and j == edge - 1:
                _notched(points, faces, quad, colour)
            elif fine and k % 2 and j == far:
                _notched(points, faces, (quad[3], quad[2], quad[1], quad[0]), colour)
            else:
                faces.append((quad, colour))
    return points, faces


def pour(p, mesh):
    points, faces = mesh
    bm = bmesh.new()
    verts = [bm.verts.new(q) for q in points]
    made = [(bm.faces.new([verts[i] for i in idx]), colour) for idx, colour in faces]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    kit._pour(p, made)
    bm.free()


def tree(mesh):
    points, faces = mesh
    return BVHTree.FromPolygons(points, [idx for idx, _ in faces])


def _moved(mesh, way):
    return [q + way for q in mesh[0]], mesh[1]


def settle(mesh, way, carriers):
    """The mesh moved along `way` until it meets one of the carriers (BVH trees) or the floor, then pressed SINK into it."""
    way = Vector(way).normalized()
    low = min(q.z for q in mesh[0])
    travel = 0.0
    while travel < 4.0:
        ahead = travel + STEP
        if way.z < 0 and low + way.z * ahead <= 0:
            return _moved(mesh, way * (low / -way.z))
        there = tree(_moved(mesh, way * ahead))
        if any(there.overlap(c) for c in carriers):
            lo, hi = travel, ahead
            for _ in range(5):
                mid = (lo + hi) / 2
                hit = tree(_moved(mesh, way * mid))
                lo, hi = (lo, mid) if any(hit.overlap(c) for c in carriers) else (mid, hi)
            return _moved(mesh, way * (hi + SINK))
        travel = ahead
    return mesh


# ===== Tires ======================================================================================================================
def _standing(radius, width, bore, band):
    """A lone tire on its tread, axle along Y: (mesh, height of its axle)."""
    mesh = tire_mesh((0, 0, 0), (0, 1, 0), radius=radius, width=width, bore=bore, fine=True, turn=tau / FINE_SIDES / 2, band=band)
    lift = -min(q.z for q in mesh[0])
    return _moved(mesh, Vector((0, 0, lift))), lift


def _wheel(p, height, bore, width, holes, colour):
    """A steel wheel in a tire's bore: a rim barrel with its flanges, and a dished disc with holes, colour in its face."""
    r = bore + 0.003
    half = width * 0.36
    profile = [(-half, r + 0.012), (-half + 0.012, r), (half - 0.012, r), (half, r + 0.012), (half, r - 0.014), (-half, r - 0.014)]
    lib.lathe(p, colour, profile, centre=(0, height), axis="y", n=FINE_SIDES, phase=tau / FINE_SIDES / 2, wrap=True)
    marks = []
    for k in range(holes):
        a = tau * (k + 0.5) / holes
        marks.append((HOLE, road.circle(bore * 0.66 * cos(a), height + bore * 0.66 * sin(a), bore * (0.75 / holes + 0.04), 8)))
    face = -width * 0.2
    road.card(p, colour, road.circle(0, height, bore - 0.008, FINE_SIDES * 2), marks, road.face_front(face), road.FRONT, (0, 0.022, 0))
    return face


def tire_car():
    """A car tire standing on its tread.

    Parts: one closed round ring 0.66 across and 0.21 wide, its bore 0.38; a rim bead, a bulged sidewall with its band, two grooves
    round the tread and notches at both shoulders.

    Paint sections (swatch -> name):
    rubber -> Tread and walls
    office_dark -> Sidewall band
    black_b -> Tread grooves
    """
    p = kit.prop("RS_Tire_01")
    pour(p, _standing(0.33, 0.21, 0.19, WALL)[0])
    return p


def tire_truck():
    """A truck tire, taller and wider.

    Parts: one closed round ring 1.05 across and 0.28 wide, bore 0.57, two deep grooves and notched shoulders.

    Paint sections (swatch -> name):
    rubber -> Tread and walls
    black_c -> Sidewall band
    black_b -> Tread grooves
    """
    p = kit.prop("RS_Tire_02")
    pour(p, _standing(0.525, 0.28, 0.285, BAND)[0])
    return p


def tire_whitewall():
    """A whitewall car tire mounted on a steel wheel.

    Parts: the car tire with a white band on each sidewall; in its bore a rim barrel with flanges; a disc with eight lug holes; a domed
    hubcap with a raised rim on the disc.

    Paint sections (swatch -> name):
    rubber -> Tread and walls
    label_white -> Whitewalls
    black_b -> Tread grooves
    label_red -> Wheel
    metal_galv -> Hubcap
    black -> Lug holes
    """
    p = kit.prop("RS_Tire_03")
    mesh, height = _standing(0.33, 0.21, 0.19, "label_white")
    pour(p, mesh)
    face = _wheel(p, height, 0.19, 0.21, 8, "label_red")
    cap = [(face - 0.042, 0.012), (face - 0.038, 0.035), (face - 0.024, 0.06), (face - 0.012, 0.064), (face - 0.012, 0.082),
           (face + 0.004, 0.086)]
    lib.lathe(p, "metal_galv", cap, centre=(0, height), axis="y", n=FINE_SIDES)
    return p


def tire_truck_wheel():
    """A big truck tire on a ten-hole wheel.

    Parts: the truck tire; in its bore a rim barrel with flanges; a disc with ten hand holes; a hub drum on the disc, a ring of ten
    studs round it and a pointed hub cap.

    Paint sections (swatch -> name):
    rubber -> Tread and walls
    black_c -> Sidewall band
    black_b -> Tread grooves
    office_grey -> Wheel
    metal_dark -> Hub
    metal_galv -> Studs and cap
    black -> Hand holes
    """
    p = kit.prop("RS_Tire_04")
    mesh, height = _standing(0.525, 0.28, 0.285, BAND)
    pour(p, mesh)
    face = _wheel(p, height, 0.285, 0.28, 10, "office_grey")
    lib.lathe(p, "metal_dark", [(face - 0.04, 0.095), (face - 0.028, 0.11), (face + 0.004, 0.11)], centre=(0, height), axis="y", n=12)
    lib.lathe(p, "metal_galv", [(face - 0.09, 0.015), (face - 0.07, 0.045), (face - 0.035, 0.055)], centre=(0, height), axis="y", n=10)
    for k in range(10):
        a = tau * k / 10
        lib.lathe(p, "metal_galv", [(face - 0.052, 0.011), (face - 0.03, 0.011)],
                  centre=(0.078 * cos(a), height + 0.078 * sin(a)), axis="y", n=6)
    return p


def tire_stack():
    """Five tires laid flat one on another, a little off true.

    Parts: five tires; the lowest on the floor, each of the others pressed onto the one below, shifted up to 3 cm and turned.

    Paint sections (swatch -> name):
    rubber -> Tread and walls
    black_c -> Sidewall bands
    black_b -> Tread grooves
    """
    p = kit.prop("RS_TireStack_01")
    shifts = ((0.0, 0.0, 0.0), (0.022, -0.012, 0.21), (-0.012, 0.016, 0.47), (0.026, 0.014, 0.11), (-0.016, -0.018, 0.33))
    for i, (x, y, turn) in enumerate(shifts):
        pour(p, tire_mesh((x, y, 0.105 + i * 0.208), (0, 0, 1), turn=turn))
    return p


def tire_heap():
    """A heap of old tires.

    Parts: a pile of three flat tires at the back left, a pile of two at the right, one tipped on the low pile, one on the floor in
    front and three standing ones rolled up against the piles until they rest on them. Every one touches the floor or another.

    Paint sections (swatch -> name):
    rubber -> Tread and walls
    black_c -> Sidewall bands
    black_b -> Tread grooves
    """
    p = kit.prop("RS_TireStack_02")
    placed = []

    def add(mesh):
        pour(p, mesh)
        placed.append(tree(mesh))

    for i, (x, y) in enumerate(((-0.28, 0.2), (-0.24, 0.23), (-0.30, 0.19))):
        add(tire_mesh((x, y, 0.105 + i * 0.208), (0, 0, 1), turn=0.17 * i))
    add(tire_mesh((0.43, 0.14, 0.105), (0, 0, 1), turn=0.3))
    add(tire_mesh((0.46, 0.17, 0.313), (0, 0, 1), turn=0.05))
    add(settle(tire_mesh((0.47, 0.10, 1.4), (-0.2, -0.3, 0.93), turn=0.4), (0, 0, -1), placed))
    add(tire_mesh((0.02, -0.52, 0.105), (0, 0, 1), turn=0.12))
    for start, lean, way in (((-1.6, 0.1), (-0.94, -0.05, 0.34), (1, 0, 0)), ((1.7, 0.02), (0.9, -0.1, 0.42), (-1, 0, 0)),
                             ((-0.45, -1.6), (-0.12, -0.9, 0.42), (0, 1, 0))):
        standing = settle(tire_mesh((*start, 0.8), lean, turn=0.2), (0, 0, -1), ())
        add(settle(standing, way, placed))
    return p


def tire_rack():
    """A two-tier rack holding eight tires.

    Parts: four square uprights on floor plates at the corners; on each of two tiers two rails running between the side frames, with
    cross bars at both ends; four tires standing on each pair of rails.

    Paint sections (swatch -> name):
    truck_blue -> Frame
    metal_galv -> Rails
    metal_dark -> Foot plates
    rubber -> Tread and walls
    black_c -> Sidewall bands
    black_b -> Tread grooves
    """
    p = kit.prop("RS_TireRack_01")
    for x in (-0.775, 0.775):
        for y in (-0.22, 0.22):
            kit.block(p, "metal_dark", (x - 0.045, y - 0.045, 0.0), (x + 0.045, y + 0.045, 0.015), r=0.01, bev=0.004, axis="z")
            kit.block(p, "truck_blue", (x - 0.025, y - 0.025, 0.012), (x + 0.025, y + 0.025, 1.70), r=0.008, bev=0.005, axis="z")
        for z in (0.14, 0.94, 1.66):
            p.box("truck_blue", (x, 0, z), (0.035, 0.40, 0.035))
    for i, z in enumerate((0.14, 0.94)):
        carriers = []
        for y in (-0.2, 0.2):
            p.box("metal_galv", (0, y, z), (1.53, 0.05, 0.048))
            carriers.append(tree(_box_mesh((0, y, z), (1.53, 0.05, 0.048))))
        for k, x in enumerate((-0.555, -0.185, 0.185, 0.555)):
            mesh = tire_mesh((x, 0, z + 0.55), (1, 0, 0), turn=0.11 * k + 0.2 * i)
            pour(p, settle(mesh, (0, 0, -1), carriers))
    return p


def _box_mesh(centre, size):
    cx, cy, cz = centre
    hx, hy, hz = (s / 2 for s in size)
    pts = [Vector((cx + i * hx, cy + j * hy, cz + k * hz)) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
    quads = ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))
    return pts, [(q, RUBBER) for q in quads]


# ===== Chocks =====================================================================================================================
def _chock(p, x):
    """A ribbed rubber wedge: flat foot, a steep curved face against the tire, a sloped back with four ribs, a painted end."""
    side = [(-0.14, 0.0), (0.14, 0.0), (0.14, 0.035)]
    top, low = Vector((-0.02, 0.18)), Vector((0.14, 0.035))
    for i in range(4):                                                       # ribs up the back slope
        a, b = low.lerp(top, i / 4), low.lerp(top, (i + 0.55) / 4)
        rise = Vector((0.67, 0.74)) * 0.012
        side += [tuple(a + rise), tuple(b + rise), tuple(b), tuple(low.lerp(top, (i + 1) / 4))]
    side += [(-0.065, 0.18), (-0.085, 0.11), (-0.115, 0.05), (-0.14, 0.02)]
    lib.prism(p, "paint_yellow", side, x - 0.07, x + 0.07, bevel=0.008, plane="x")
    for s in (-1, 1):
        kit.disc(p, "metal_dark", (x + s * 0.07, 0.03, 0.055), 0.016, 0.012, n=8, axis="x")


def wheel_chocks():
    """A pair of wheel chocks joined by a rope.

    Parts: two ribbed wedges on the floor; an eye on each side of each; a rope from the inner eye of one, lying slack on the floor,
    to the inner eye of the other.

    Paint sections (swatch -> name):
    paint_yellow -> Wedges
    metal_dark -> Rope eyes
    straw -> Rope
    """
    p = kit.prop("RS_WheelChocks_01")
    for x in (-0.18, 0.18):
        _chock(p, x)
    path = road.bezier((-0.108, 0.03, 0.055), (-0.02, 0.03, 0.04), (-0.085, -0.02, 0.009), (-0.04, -0.09, 0.009), n=6)
    path += road.bezier((-0.04, -0.09, 0.009), (0.03, -0.19, 0.009), (0.02, 0.03, 0.04), (0.108, 0.03, 0.055), n=8)[1:]
    lib.sweep(p, "straw", path, 0.009, n=6)
    return p


MODELS = {"RS_Tire_01": tire_car, "RS_Tire_02": tire_truck, "RS_Tire_03": tire_whitewall, "RS_Tire_04": tire_truck_wheel,
          "RS_TireStack_01": tire_stack, "RS_TireStack_02": tire_heap,
          "RS_TireRack_01": tire_rack, "RS_WheelChocks_01": wheel_chocks}


if __name__ == "__main__":
    lib.run(MODELS, "Roadside")
