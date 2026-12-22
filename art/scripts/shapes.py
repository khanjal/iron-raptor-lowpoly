"""Shared shapes and colour names of the outdoor models (farm props and structures, trees, buildings).

Everything is a closed, flat-shaded convex piece or a tube, so parts join by overlapping inside each other and never share a visible face.
"""

import math
from contextlib import contextmanager

import bpy
import bmesh                      # after bpy: headless, bpy provides it
from mathutils import Matrix, Vector

WOOD_LIGHT = "wood_light"
WOOD_DARK = "wood_dark"
WOOD_GREY = "wood_grey"
DEAD_WOOD = "dead_wood"
METAL_DARK = "metal_dark"
METAL_GALV = "metal_galv"
PAINT_WHITE = "paint_white"
BLACK = "black"
RUBBER = "rubber"
RUST = "rust"
RUST_DARK = "rust_dark"
BARK = "bark"
PINE = "pine"
HAY = "hay"
BARN_RED = "barn_red"
CONCRETE = "concrete"
CLOTH_RED = "cloth_red"
ROOF_RED = "roof_red"
CLEAR_GLASS = "clear_glass"
HINGE = "hinge"


def hull(p, colour, points):
    """The convex solid round a set of points."""
    bm = p._bm(colour)
    verts = [bm.verts.new(Vector(pt)) for pt in points]
    made = bmesh.ops.convex_hull(bm, input=verts)
    faces = [f for f in made["geom"] if isinstance(f, bmesh.types.BMFace)]
    bmesh.ops.recalc_face_normals(bm, faces=faces)


def chamfer_box(p, colour, centre, size, b):
    """A box whose edges are all cut by b."""
    c = Vector(centre)
    half = [s / 2 for s in size]
    pts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                sign = (sx, sy, sz)
                for long_axis in range(3):
                    pts.append(c + Vector([sign[i] * (half[i] - (0 if i == long_axis else b)) for i in range(3)]))
    hull(p, colour, pts)


def prism_y(p, colour, outline, y0, y1):
    """A convex outline of (x, z) points pushed from y0 to y1."""
    hull(p, colour, [(x, y, z) for y in (y0, y1) for x, z in outline])


def prism_x(p, colour, outline, x0, x1):
    """A convex outline of (y, z) points pushed from x0 to x1."""
    hull(p, colour, [(x, y, z) for x in (x0, x1) for y, z in outline])


def tube(p, colour, path, radii, n=6):
    """A faceted tube along a polyline, one radius per point; capped."""
    pts = [Vector(q) for q in path]
    rings = []
    for i, c in enumerate(pts):
        along = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = along.orthogonal().normalized() if abs(along.z) < 0.5 else along.cross(Vector((0, 1, 0))).normalized()
        other = along.cross(side)
        rings.append([c + (side * math.cos(math.tau * k / n) + other * math.sin(math.tau * k / n)) * radii[i] for k in range(n)])
    p.loft_rings(colour, rings)


def disc_y(p, colour, centre, radius, depth, n=8):
    """A faceted disc facing -Y."""
    p.cyl(colour, centre, radius, depth, n=n, axis="y")


def hinge_barrel(p, colour, a, b, radius, moving, knuckles=7, n=12):
    """Every other knuckle of a piano hinge from a to b on the hinge axis: call it on the body (moving=False) and inside the part (moving=True).
    The knuckles meet end to end; the leaf and the frame stay at least `radius` from the axis, so the barrel fills the slot between them."""
    start, step = Vector(a), (Vector(b) - Vector(a)) / knuckles
    gap = step.normalized() * 0.0004
    for k in range(1 if moving else 0, knuckles, 2):
        tube(p, colour, [start + step * k + gap, start + step * (k + 1) - gap], [radius, radius], n=n)


@contextmanager
def above_ground(p):
    """Nothing added inside dips below the ground: what would is flattened against it."""
    before = {colour: len(bm.verts) for colour, bm in p.parts.items()}
    try:
        yield
    finally:
        for colour, bm in p.parts.items():
            for v in list(bm.verts)[before.get(colour, 0):]:
                v.co.z = max(v.co.z, 0.0)


@contextmanager
def turned(p, degrees_about_z):
    """Everything added inside is turned about the model's vertical axis."""
    before = {colour: len(bm.verts) for colour, bm in p.parts.items()}
    try:
        yield
    finally:
        turn = Matrix.Rotation(math.radians(degrees_about_z), 3, "Z")
        for colour, bm in p.parts.items():
            bm.verts.ensure_lookup_table()
            bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=turn, verts=list(bm.verts)[before.get(colour, 0):])
