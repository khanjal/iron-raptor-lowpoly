"""A from-scratch trial of ten outdoor models, drawn without looking at the current generators' shapes.

Ids, sizes, origins, facing (-Y), moving parts and main colours are those of the models they would replace. Each builder states the real type it
follows and what makes it recognisable at 256 px.

Run with bpy (headless):  python art/scripts/fresh_outdoors.py       writes out/fresh/<id>.glb
"""

import math
import random
import sys
from pathlib import Path

import bpy
import bmesh                      # after bpy: headless, bpy provides it
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402  (bpy and the path first)
import props_lib  # noqa: E402

Prop = props_lib.Prop
rod = props_lib.rod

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
HINGE = "hinge"
CLOTH_RED = "cloth_red"
ROOF_RED = "roof_red"


# ===== shape helpers ============================================================================================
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


# ===== trees ====================================================================================================
def leaf_clump(p, colour, centre, size, rng):
    """One irregular mass of leaves: a jittered, flattened many-sided lump."""
    cx, cy, cz = centre
    rx, ry, rz = size
    pts = [(cx, cy, cz + rz), (cx, cy, cz - rz * 0.75)]
    turn = rng.uniform(0, math.tau)
    for level, spread, n in ((-0.42, 0.82, 6), (0.08, 1.0, 7), (0.62, 0.68, 5)):
        for k in range(n):
            a = turn + math.tau * k / n + level
            r = spread * rng.uniform(0.82, 1.12)
            pts.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a), cz + rz * (level + rng.uniform(-0.16, 0.16))))
    hull(p, colour, pts)


def oak():
    """English oak: a short thick bole splitting low into crooked limbs, and a broad lumpy crown wider than it is tall."""
    p = Prop("FM_TreeOak_01")
    rng = random.Random(7)  # NOSONAR: seeded modelling variation
    tube(p, BARK, [(0, 0, 0), (0, 0, 0.35), (0.04, 0, 1.3), (0.0, 0.02, 2.3)], [0.62, 0.43, 0.35, 0.36], n=8)
    for a in (20, 140, 265):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        tube(p, BARK, [(c * 0.85, s * 0.85, 0.06), (c * 0.42, s * 0.42, 0.16), (c * 0.2, s * 0.2, 0.55)], [0.06, 0.16, 0.14], n=5)
    limbs = (
        [(-0.1, 0, 2.0), (-0.95, -0.1, 3.05), (-1.6, -0.3, 3.35), (-2.45, -0.45, 4.2)],
        [(0.1, 0, 2.0), (0.9, 0.05, 2.9), (1.75, -0.15, 3.45), (2.5, -0.1, 4.0)],
        [(0, 0.05, 2.15), (-0.25, 0.7, 3.4), (-0.7, 1.35, 4.6)],
        [(0, -0.05, 2.15), (0.45, -0.7, 3.5), (0.55, -1.3, 4.5)],
        [(0.02, 0, 2.2), (-0.15, -0.05, 3.7), (0.25, 0.1, 5.0), (0.1, 0, 6.2)],
    )
    for path in limbs:
        radii = [0.27 - 0.19 * i / (len(path) - 1) for i in range(len(path))]
        tube(p, BARK, path, radii, n=6)
    tube(p, BARK, [(-0.95, -0.1, 3.05), (-1.1, 0.5, 3.9), (-1.6, 0.8, 4.6)], [0.13, 0.1, 0.06], n=5)
    tube(p, BARK, [(0.9, 0.05, 2.9), (1.2, 0.6, 3.9), (1.4, 0.9, 4.7)], [0.13, 0.1, 0.06], n=5)
    tube(p, BARK, [(-0.15, -0.05, 3.7), (-0.9, -0.6, 4.6), (-1.2, -0.9, 5.3)], [0.12, 0.09, 0.05], n=5)
    dark = (
        ((-2.3, -0.45, 4.35), (1.05, 0.95, 0.72)),
        ((2.4, -0.1, 4.15), (1.0, 1.0, 0.72)),
        ((-0.75, 1.35, 4.8), (1.15, 1.05, 0.85)),
        ((0.55, -1.35, 4.6), (1.15, 1.0, 0.8)),
        ((-1.6, 0.8, 4.9), (1.05, 1.0, 0.8)),
        ((1.45, 0.95, 4.95), (1.1, 1.05, 0.85)),
        ((-1.3, -0.9, 5.45), (1.15, 1.05, 0.85)),
        ((1.35, -0.5, 5.6), (1.2, 1.1, 0.9)),
        ((0.0, 0.5, 5.8), (1.35, 1.3, 1.0)),
    )
    light = (((0.1, -0.1, 6.65), (1.25, 1.2, 0.85)), ((-1.35, 0.15, 6.0), (1.0, 0.95, 0.7)), ((1.15, 0.35, 6.3), (0.95, 0.95, 0.68)))
    for centre, size in dark:
        leaf_clump(p, "leaf_dark", centre, size, rng)
    for centre, size in light:
        leaf_clump(p, "corn_leaf", centre, size, rng)
    return p


def bough(p, angle, z, length, width, lift):
    """One pine branch: a flat pointed pad that leaves the trunk, sags, and turns up at its tip."""
    out = Vector((math.cos(angle), math.sin(angle), 0))
    side = Vector((-out.y, out.x, 0))
    up = Vector((0, 0, 1))

    def at(along, across, rise):
        return out * (length * along) + side * (width * across) + up * (z + rise)

    root = [at(0.04, 0.08, 0.2), at(0.04, -0.08, 0.2), at(0.04, 0, -0.08)]
    belly = [at(0.55, 0.5, -0.12), at(0.55, -0.5, -0.12), at(0.5, 0, 0.14), at(0.55, 0, -0.24)]
    hull(p, PINE, root + belly)
    hull(p, PINE, belly + [at(1.0, 0, lift), at(0.8, 0.24, -0.04), at(0.8, -0.24, -0.04)])


def pine():
    """Young eastern white pine: a straight bare bole, separate whorls of flat boughs with sky between them, and a thin leader."""
    p = Prop("FM_TreePine_01")
    rng = random.Random(11)  # NOSONAR: seeded modelling variation
    tube(p, BARK, [(0, 0, 0), (0, 0, 0.3), (0, 0, 2.4), (0, 0, 4.8), (0, 0, 6.75)], [0.34, 0.24, 0.19, 0.11, 0.04], n=7)
    tiers = ((1.85, 1.86, 6), (2.85, 1.62, 6), (3.8, 1.38, 6), (4.65, 1.12, 5), (5.45, 0.86, 5), (6.1, 0.6, 5))
    for i, (z, length, n) in enumerate(tiers):
        for k in range(n):
            angle = math.tau * (k + 0.5 * (i % 2) + 0.08 * i) / n + rng.uniform(-0.12, 0.12)
            bough(p, angle, z + rng.uniform(-0.08, 0.08), length * rng.uniform(0.9, 1.03), length * 0.72, 0.16)
    p.cyl(PINE, (0, 0, 6.92), 0.27, 0.76, n=6, top_radius=0.01)
    return p


# ===== barn =====================================================================================================
EAVE = (13.8, 5.2)
BREAK = (9.6, 8.6)
RIDGE_Z = 10.15
ROOF_T = 0.24


def roof_top(x):
    """Height of the gambrel roof's upper face at x."""
    ax = abs(x)
    if ax >= BREAK[0]:
        return EAVE[1] + (EAVE[0] - ax) * (BREAK[1] - EAVE[1]) / (EAVE[0] - BREAK[0])
    return BREAK[1] + (BREAK[0] - ax) * (RIDGE_Z - BREAK[1]) / BREAK[0]


def gable_outline(x0, x1, z0):
    """The (x, z) outline of a piece of gable wall between x0 and x1, from z0 up into the roof."""
    xs = [x0] + [x for x in (-BREAK[0], 0.0, BREAK[0]) if x0 < x < x1] + [x1]
    return [(x0, z0), (x1, z0)] + [(x, roof_top(x) - 0.12) for x in reversed(xs)]


def gambrel_sheet(p, colour, y0, y1, thick, drop=0.0):
    """The four roof planes as separate slabs meeting along the breaks and the ridge."""
    line = [(-EAVE[0], EAVE[1]), (-BREAK[0], BREAK[1]), (0.0, RIDGE_Z), (BREAK[0], BREAK[1]), EAVE]
    for (ax, az), (bx, bz) in zip(line, line[1:]):
        prism_y(p, colour, [(ax, az - drop), (bx, bz - drop), (bx, bz - thick - drop), (ax, az - thick - drop)], y0, y1)


def window_side(p, x_face, y, out):
    """A four-pane window in a side wall: a proud white frame, one outward layer of clear glass and a cross."""
    x = x_face - out * 0.09
    pane = [(x, y - 0.5, 1.6), (x, y + 0.5, 1.6), (x, y + 0.5, 2.8), (x, y - 0.5, 2.8)]
    p.poly("clear_glass", pane, facing=(out, 0, 0))
    for dz in (-0.66, 0.66):
        p.box(PAINT_WHITE, (x_face - out * 0.03, y, 2.2 + dz), (0.24, 1.2, 0.14))
    for dy in (-0.53, 0.53):
        p.box(PAINT_WHITE, (x_face - out * 0.04, y + dy, 2.2), (0.21, 0.12, 1.2))
    p.box(PAINT_WHITE, (x + out * 0.04, y, 2.2), (0.05, 0.07, 1.2))
    p.box(PAINT_WHITE, (x + out * 0.035, y, 2.2), (0.036, 0.96, 0.07))


def braced_leaf(p, x0, x1, z0, z1, y):
    """A plank door with a white frame, middle rail and two X braces, its outer face at y."""
    w, h, cx = x1 - x0, z1 - z0, (x0 + x1) / 2
    p.box(WOOD_DARK, (cx, y + 0.07, (z0 + z1) / 2), (w, 0.14, h))
    for x in (x0 + 0.13, x1 - 0.13):
        p.box(PAINT_WHITE, (x, y - 0.02, (z0 + z1) / 2), (0.24, 0.08, h - 0.02))
    for z in (z0 + 0.13, (z0 + z1) / 2, z1 - 0.13):
        p.box(PAINT_WHITE, (cx, y - 0.012, z), (w - 0.3, 0.06, 0.22))
    half = (h - 0.48) / 2
    for base in (z0 + 0.24, (z0 + z1) / 2):
        rod(p, PAINT_WHITE, (x0 + 0.24, y - 0.01, base), (x1 - 0.24, y - 0.01, base + half), 0.18, 0.05)
        rod(p, PAINT_WHITE, (x0 + 0.24, y - 0.02, base + half), (x1 - 0.24, y - 0.02, base), 0.18, 0.05)


def barn_shell(p):
    """Floor, four hollow walls with the door and window openings, loft floor and posts."""
    p.box(CONCRETE, (0, 0, -0.15), (26.6, 30.6, 0.5))
    fy, by = -15.125, 15.125
    for x0, x1 in ((-13.125, -4.0), (4.0, 13.125)):
        p.box(BARN_RED, ((x0 + x1) / 2, fy + 0.125, 2.55), (x1 - x0, 0.25, 4.9))
    prism_y(p, BARN_RED, gable_outline(-13.125, -1.0, 5.0), fy, fy + 0.25)
    prism_y(p, BARN_RED, gable_outline(1.0, 13.125, 5.0), fy, fy + 0.25)
    prism_y(p, BARN_RED, gable_outline(-1.0, 1.0, 7.0), fy, fy + 0.25)
    for x0, x1 in ((-13.125, -1.0), (1.0, 13.125)):
        p.box(BARN_RED, ((x0 + x1) / 2, by - 0.125, 1.5), (x1 - x0, 0.25, 3.0))
    prism_y(p, BARN_RED, gable_outline(-13.125, 13.125, 3.0), by - 0.25, by)
    for side, ys in ((-1, (10.0, 3.0, -4.0, -10.0)), (1, (-10.0, -3.0, 4.0, 10.0))):
        barn_side(p, side, ys)
    p.box(WOOD_LIGHT, (0, 0, 5.0), (25.8, 29.8, 0.2))
    for x in (-6.0, 6.0):
        for y in (-7.5, 0.0, 7.5):
            p.box(WOOD_LIGHT, (x, y, 2.5), (0.3, 0.3, 4.86))


def barn_side(p, side, window_ys):
    """A side wall: bands below and above the windows, piers between them."""
    x = side * 13.0
    p.box(BARN_RED, (x, 0, 0.85), (0.25, 29.76, 1.5))
    p.box(BARN_RED, (x, 0, 4.2), (0.25, 29.76, 2.8))
    edges = [-14.88] + [y + s * 0.5 for y in sorted(window_ys) for s in (-1, 1)] + [14.88]
    for y0, y1 in zip(edges[::2], edges[1::2]):
        p.box(BARN_RED, (x, (y0 + y1) / 2, 2.2), (0.25, y1 - y0, 1.2))
    for y in window_ys:
        window_side(p, side * 13.125, y, side)


def barn_inside(p):
    """What the windows look into: stall partitions down both sides and stacked hay."""
    for side in (-1, 1):
        for y in (-13.0, -6.5, 0.0, 6.5, 13.0):
            p.box(WOOD_DARK, (side * 9.6, y, 0.85), (6.4, 0.18, 1.5))
            p.box(WOOD_LIGHT, (side * 6.4, y, 1.15), (0.26, 0.26, 2.1))
        for y, high in ((-9.7, 3), (3.3, 2), (9.8, 3)):
            for level in range(high):
                p.box(HAY, (side * (11.6 + 0.12 * level), y + 0.1 * level, 0.55 + 0.9 * level), (1.9, 2.6, 0.92))


def barn_trim(p):
    """Corner boards, the white edge of each gable, the sliding doors and their track, the loft door and the man door."""
    for x in (-13.13, 13.13):
        for y in (-15.13, 15.13):
            p.box(PAINT_WHITE, (x, y, 2.95), (0.34, 0.34, 5.3))
    for y0 in (-15.86, 15.62):
        gambrel_sheet(p, PAINT_WHITE, y0, y0 + 0.24, 0.55, drop=0.05)
    braced_leaf(p, -4.1, -0.01, 0.08, 5.0, -15.33)
    braced_leaf(p, 0.01, 4.1, 0.08, 5.0, -15.33)
    p.box(METAL_DARK, (0, -15.27, 5.11), (16.0, 0.32, 0.2))
    braced_leaf(p, -1.08, 1.08, 5.26, 7.02, -15.19)
    p.box(PAINT_WHITE, (0, -15.17, 7.12), (2.5, 0.14, 0.2))
    p.box(WOOD_DARK, (0, 15.06, 1.5), (2.04, 0.1, 3.0))
    for x in (-1.08, 1.08):
        p.box(PAINT_WHITE, (x, 15.15, 1.55), (0.18, 0.12, 3.1))
    p.box(PAINT_WHITE, (0, 15.16, 3.12), (2.4, 0.14, 0.18))


def barn_roof(p):
    """Gambrel roof, the pointed hay hood with its hoist beam, ridge cap and two cupolas."""
    gambrel_sheet(p, METAL_GALV, -15.8, 15.8, ROOF_T)
    hull(p, METAL_GALV, [(-1.7, -15.7, roof_top(1.7) + 0.06), (1.7, -15.7, roof_top(1.7) + 0.06), (0, -15.7, RIDGE_Z + 0.09),
                         (0, -17.0, RIDGE_Z + 0.02), (-0.9, -15.7, RIDGE_Z - 0.55), (0.9, -15.7, RIDGE_Z - 0.55)])
    p.box(WOOD_DARK, (0, -15.95, 9.45), (0.22, 1.7, 0.22))
    p.box(METAL_DARK, (0, -16.6, 9.2), (0.12, 0.12, 0.34))
    p.box(METAL_GALV, (0, 0, RIDGE_Z + 0.02), (0.5, 31.64, 0.14))
    for y in (-7.0, 7.0):
        p.box(PAINT_WHITE, (0, y, 10.25), (2.6, 2.6, 1.1))
        for face in (-1, 1):
            p.box(METAL_DARK, (0, y + face * 1.31, 10.45), (1.7, 0.06, 0.5))
            p.box(METAL_DARK, (face * 1.31, y, 10.45), (0.06, 1.7, 0.5))
        hull(p, METAL_DARK, [(x, y + d, 10.77) for x in (-1.65, 1.65) for d in (-1.65, 1.65)] + [(0, y, 11.4)])


def barn():
    """American gambrel hay barn: the broken roof line, pointed hay hood, white X-braced sliding doors on red."""
    p = Prop("FM_Barn_01")
    barn_shell(p)
    barn_inside(p)
    barn_trim(p)
    barn_roof(p)
    return p


# ===== outhouse =================================================================================================
def crescent(p, cx, cz, y, r):
    """A crescent moon cut-out: a run of short tapering pieces along an arc, on the face at y."""
    steps = 7
    arc = []
    for i in range(steps + 1):
        a = math.radians(55 + 250 * i / steps)
        thin = r * 0.34 * math.sin(math.pi * i / steps) + 0.004
        arc.append(((cx + r * math.cos(a), cz + r * math.sin(a)), (cx + (r - thin) * math.cos(a) + thin * 0.5, cz + (r - thin) * math.sin(a))))
    for (o0, i0), (o1, i1) in zip(arc, arc[1:]):
        prism_y(p, BLACK, [o0, o1, i1, i0], y - 0.012, y)


def outhouse_walls(p):
    """Board walls with battens, the doorway in front and the vent on the right."""
    e = 0.94
    for x in (-0.8, 0.8):
        p.box(WOOD_GREY, (x, -e, 1.2), (0.4, 0.12, 2.4))
    p.box(WOOD_GREY, (0, -e, 2.3), (1.2, 0.12, 0.2))
    p.box(WOOD_GREY, (0, e, 1.2), (2.0, 0.12, 2.4))
    p.box(WOOD_GREY, (-e, 0, 1.2), (0.12, 1.76, 2.4))
    p.box(WOOD_GREY, (e, 0, 0.85), (0.12, 1.76, 1.7))
    p.box(WOOD_GREY, (e, 0, 2.2), (0.12, 1.76, 0.4))
    for y in (-0.54, 0.54):
        p.box(WOOD_GREY, (e, y, 1.85), (0.12, 0.68, 0.3))
    for t in (-0.62, -0.21, 0.21, 0.62):
        p.box(DEAD_WOOD, (-1.008, t, 1.2), (0.03, 0.05, 2.36))
        p.box(DEAD_WOOD, (t, 1.008, 1.2), (0.05, 0.03, 2.36))
    for t in (-0.62, 0.62):
        p.box(DEAD_WOOD, (1.008, t, 1.2), (0.03, 0.05, 2.36))
    for x in (-0.97, 0.97):
        for y in (-0.97, 0.97):
            p.box(DEAD_WOOD, (x, y, 1.21), (0.1, 0.1, 2.4))
    for x in (-0.66, 0.66):
        p.box(DEAD_WOOD, (x, -1.012, 1.11), (0.11, 0.03, 2.22))
    p.box(DEAD_WOOD, (0, -1.018, 2.27), (1.46, 0.042, 0.13))
    for z in (-0.2, 0.2):
        p.box(DEAD_WOOD, (1.012, 0, 1.85 + z), (0.03, 0.5, 0.06))


def outhouse_roof(p):
    """Two rusty tin slopes with raised ribs, over plank gables."""
    for y0, y1 in ((-1.0, -0.9), (0.9, 1.0)):
        prism_y(p, WOOD_GREY, [(-1.0, 2.39), (1.0, 2.39), (0, 2.87)], y0, y1)
    for s in (-1, 1):
        prism_y(p, RUST, [(s * 1.15, 2.4), (0, 2.91), (0, 2.83), (s * 1.15, 2.32)], -1.15, 1.15)
        for y in (-1.02, -0.51, 0.0, 0.51, 1.02):
            rod(p, RUST_DARK, (s * 1.13, y, 2.405), (s * 0.02, y, 2.9), 0.07, 0.04)
    p.box(RUST_DARK, (0, 0, 2.915), (0.14, 2.26, 0.07))


def outhouse_door(p):
    """The plank door with its Z brace, moon, strap hinges and latch, hinged on the left."""
    hx, e = -0.6, 0.94
    with p.part("Door", pivot=(hx, -e, 0.0), kind=HINGE, axis="z", limit=100):
        for i in range(4):
            x0 = hx + 0.006 + i * 0.297
            p.box(WOOD_DARK, (x0 + 0.147, -e, 1.115), (0.294, 0.05, 2.13))
        front = -e - 0.025
        for z in (0.42, 1.5):
            p.box(WOOD_LIGHT, (0, front - 0.012, z), (1.1, 0.028, 0.13))
        rod(p, WOOD_LIGHT, (-0.48, front - 0.009, 0.48), (0.48, front - 0.009, 1.44), 0.11, 0.024)
        for z in (0.42, 1.5):
            p.box(METAL_DARK, (hx + 0.22, front - 0.03, z), (0.45, 0.012, 0.05))
        p.box(METAL_DARK, (0.47, front - 0.02, 1.12), (0.07, 0.044, 0.16))
        crescent(p, 0.03, 1.89, front, 0.15)


def outhouse():
    """A weathered one-hole board privy: gable tin roof, plank door with a crescent moon, skids."""
    p = Prop("FM_Outhouse_01")
    outhouse_walls(p)
    outhouse_roof(p)
    p.box(WOOD_GREY, (0, 0, 0.02), (1.8, 1.8, 0.04))
    chamfer_box(p, WOOD_LIGHT, (0, 0.65, 0.24), (1.6, 0.48, 0.44), 0.03)
    p.cyl(BLACK, (0, 0.62, 0.463), 0.14, 0.014, n=10)
    p.cyl("paper", (-0.68, 0.83, 1.0), 0.07, 0.12, n=8, axis="x")
    p.box(METAL_DARK, (-0.68, 0.855, 1.0), (0.16, 0.06, 0.025))
    for x in (-0.84, 0.84):                                  # skid ends, showing under the front and back walls
        for end in (-1, 1):
            prism_x(p, WOOD_DARK, [(end * 0.99, 0.0), (end * 1.1, 0.0), (end * 1.15, 0.04), (end * 1.12, 0.15), (end * 0.99, 0.15)], x - 0.08, x + 0.08)
    outhouse_door(p)
    return p


# ===== mailbox ==================================================================================================
def arch_outline(half, base, straight, n=7):
    """The (x, z) outline of a tunnel shape: straight sides under a half circle."""
    pts = [(-half, base), (half, base)]
    for i in range(n):
        a = math.pi * i / (n - 1)
        pts.append((half * math.cos(a), base + straight + half * math.sin(a)))
    return pts


def mailbox_box(p):
    """The hollow arched tin box: a shell of strips, a floor liner and a closed back."""
    outer = arch_outline(0.1, 1.05, 0.1)
    inner = arch_outline(0.088, 1.062, 0.088)
    for i in range(len(outer)):
        j = (i + 1) % len(outer)
        liner = METAL_DARK if i else "fabric_grey"
        prism_y(p, liner, [outer[i], outer[j], inner[j], inner[i]], -0.199, 0.188)
    prism_y(p, METAL_DARK, outer, 0.188, 0.2)


def mailbox():
    """US rural mailbox: the round-topped tin box with its red flag, on a timber post with a braced arm."""
    p = Prop("GI_Mailbox_01")
    chamfer_box(p, WOOD_DARK, (0, 0.02, 0.515), (0.09, 0.09, 1.03), 0.018)
    chamfer_box(p, WOOD_DARK, (0, 0.0, 1.036), (0.15, 0.36, 0.028), 0.006)
    rod(p, WOOD_DARK, (0, -0.01, 0.78), (0, -0.14, 1.03), 0.05, 0.05)
    mailbox_box(p)
    p.cyl(METAL_GALV, (0.09, 0.0, 1.2), 0.022, 0.028, n=8, axis="x")
    for s in (-1, 1):
        p.box(PAINT_WHITE, (s * 0.101, 0.09, 1.12), (0.004, 0.14, 0.05))
    with p.part("Flap", pivot=(0.0, -0.206, 1.05), kind=HINGE, axis="x", limit=90):
        prism_y(p, METAL_DARK, arch_outline(0.104, 1.05, 0.1), -0.212, -0.2)
        p.box(METAL_GALV, (0, -0.217, 1.225), (0.04, 0.012, 0.022))
    with p.part("Flag", pivot=(0.1, 0.0, 1.2), kind=HINGE, axis="y", limit=90):
        p.box(CLOTH_RED, (0.108, 0.0, 1.2685), (0.01, 0.024, 0.143))
        p.box(CLOTH_RED, (0.108, 0.047, 1.3), (0.008, 0.08, 0.072))
    p.slot("Inside", (0, 0, 1.062), (0.16, 0.34, 0.15))
    return p


# ===== windmill =================================================================================================
def leg_half(z):
    """Half the width of the tower at height z."""
    return 1.2 - 0.85 * z / 9.2


def tower(p):
    """Four tapering galvanised legs with girts and crossed braces above the tank."""
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))

    def at(k, z):
        sx, sy = corners[k % 4]
        return Vector((sx * leg_half(z), sy * leg_half(z), z))

    for k in range(4):
        rod(p, PAINT_WHITE, at(k, 0.0), at(k, 9.2), 0.13, 0.13)
        p.box(CONCRETE, (at(k, 0).x, at(k, 0).y, -0.07), (0.34, 0.34, 0.22))
    levels = (1.9, 4.5, 6.9, 9.0)
    for z0, z1 in zip(levels, levels[1:]):
        for k in range(4):
            rod(p, PAINT_WHITE, at(k, z0), at(k + 1, z0), 0.07, 0.07)
            rod(p, METAL_DARK, at(k, z0), at(k + 1, z1), 0.035, 0.035)
            rod(p, METAL_DARK, at(k + 1, z0), at(k, z1), 0.035, 0.035)


def wheel_point(radius, angle, y):
    """A point on the sail wheel, round its hub at (0, y, 9.7)."""
    return Vector((radius * math.sin(angle), y, 9.7 + radius * math.cos(angle)))


def sail_wheel(p, y=-1.06, blades=18):
    """The many-bladed wheel: tilted tapered sails held by two rims and six spokes."""
    for k in range(blades):
        a = math.tau * k / blades
        half_in, half_out = 0.075, 0.135
        pts = []
        for dy in (0.0, 0.035):
            pts += [wheel_point(0.55, a - half_in, y - 0.07 + dy), wheel_point(0.55, a + half_in, y + 0.05 + dy),
                    wheel_point(1.8, a - half_out, y - 0.1 + dy), wheel_point(1.8, a + half_out, y + 0.08 + dy)]
        hull(p, PAINT_WHITE, pts)
    for radius in (0.78, 1.5):
        for k in range(12):
            a, b = math.tau * k / 12, math.tau * (k + 1) / 12
            rod(p, METAL_DARK, wheel_point(radius, a, y + 0.07), wheel_point(radius, b, y + 0.07), 0.045, 0.045)
    for k in range(6):
        a = math.tau * k / 6 + 0.26
        rod(p, METAL_DARK, wheel_point(0.1, a, y + 0.075), wheel_point(1.52, a, y + 0.075), 0.05, 0.05)
    disc_y(p, METAL_DARK, (0, y, 9.7), 0.24, 0.24)
    disc_y(p, ROOF_RED, (0, y - 0.15, 9.7), 0.11, 0.1, n=6)


def stock_tank(p, n=12, radius=0.92):
    """An open round steel stock tank under the tower, with water in it."""
    rings = [common.ring_z(z, 0, 0, r, r, n=n) for z, r in ((0.0, radius), (0.72, radius), (0.72, radius - 0.09), (0.12, radius - 0.09))]
    p.loft_rings(METAL_DARK, rings)
    p.cyl("glass", (0, 0, 0.37), radius - 0.085, 0.5, n=n)
    for z in (0.07, 0.69):
        band = [common.ring_z(h, 0, 0, r, r, n=n) for h, r in ((z - 0.04, radius - 0.02), (z - 0.04, radius + 0.03), (z + 0.05, radius + 0.03),
                                                              (z + 0.05, radius - 0.02), (z - 0.04, radius - 0.02))]
        p.loft_rings(METAL_GALV, band, cap=False)


def windmill():
    """American farm water-pumping windmill (Aermotor type): lattice tower, many-bladed wheel, big tail vane, stock tank."""
    p = Prop("FM_Windmill_01")
    tower(p)
    stock_tank(p)
    rod(p, METAL_GALV, (0, 0, 0.3), (0, 0, 9.4), 0.05, 0.05)
    p.box(WOOD_LIGHT, (0, 0, 8.72), (1.5, 1.5, 0.1))
    p.cyl(METAL_DARK, (0, 0, 9.3), 0.13, 0.4, n=8)
    chamfer_box(p, METAL_DARK, (0, -0.15, 9.7), (0.6, 0.9, 0.55), 0.12)
    p.cyl(METAL_DARK, (0, -0.8, 9.7), 0.08, 0.55, n=6, axis="y")
    sail_wheel(p)
    rod(p, METAL_DARK, (0, 0.2, 9.82), (0, 2.0, 9.75), 0.09, 0.09)
    rod(p, METAL_DARK, (0, 0.2, 9.5), (0, 1.6, 9.7), 0.04, 0.04)
    prism_x(p, PAINT_WHITE, [(1.3, 9.55), (2.9, 9.15), (2.9, 10.55), (1.3, 10.0)], -0.025, 0.025)
    prism_x(p, ROOF_RED, [(2.5, 9.24), (2.91, 9.135), (2.91, 10.565), (2.5, 10.43)], -0.032, 0.032)
    return p


# ===== generator ================================================================================================
def roll_cage(p):
    """Two bent-tube side hoops joined by cross tubes, on rubber feet."""
    for x in (-0.425, 0.425):
        loop = [(x, -0.29, 0.1), (x, -0.375, 0.18), (x, -0.375, 0.89), (x, -0.29, 0.975), (x, 0.29, 0.975), (x, 0.375, 0.89),
                (x, 0.375, 0.18), (x, 0.29, 0.1)]
        for a, b in zip(loop, loop[1:] + loop[:1]):
            tube(p, METAL_DARK, [a, b], [0.03, 0.03], n=4)
        for y in (-0.28, 0.28):
            p.box(RUBBER, (x * 0.96, y, 0.045), (0.09, 0.14, 0.09), taper=0.75)
    for y in (-0.31, 0.31):
        tube(p, METAL_DARK, [(-0.425, y, 0.115), (0.425, y, 0.115)], [0.022, 0.022])
    p.box(METAL_DARK, (0, 0, 0.14), (0.8, 0.6, 0.035))


def engine(p):
    """Finned engine block on the left, round alternator on the right, muffler and its stack behind."""
    chamfer_box(p, METAL_DARK, (-0.17, 0.03, 0.37), (0.38, 0.42, 0.44), 0.07)
    for z in (0.31, 0.39, 0.47):
        p.box(METAL_GALV, (-0.17, 0.03, z), (0.41, 0.45, 0.024))
    disc_y(p, BLACK, (-0.17, -0.235, 0.41), 0.155, 0.14)
    disc_y(p, METAL_GALV, (-0.17, -0.31, 0.41), 0.07, 0.03)
    p.cyl(BLACK, (0.2, 0.03, 0.34), 0.17, 0.36, axis="x")
    for x in (0.06, 0.35):
        p.cyl(METAL_GALV, (x, 0.03, 0.34), 0.185, 0.035, axis="x")
    p.box(METAL_DARK, (0.2, 0.03, 0.17), (0.24, 0.3, 0.06))
    chamfer_box(p, METAL_GALV, (0.2, 0.26, 0.57), (0.34, 0.18, 0.17), 0.04)
    p.box(METAL_DARK, (0.2, 0.2, 0.43), (0.07, 0.07, 0.14))
    tube(p, METAL_GALV, [(0.3, 0.3, 0.6), (0.3, 0.355, 0.66), (0.3, 0.355, 1.14)], [0.032, 0.032, 0.032], n=5)
    p.cyl(METAL_DARK, (0.3, 0.355, 1.165), 0.044, 0.07, n=6)


def control_panel(p):
    """The panel with two sockets, a switch and a ready lamp."""
    p.box(METAL_GALV, (0.19, -0.34, 0.52), (0.4, 0.05, 0.22))
    p.box(METAL_DARK, (0.19, -0.27, 0.48), (0.08, 0.12, 0.08))
    for x in (0.08, 0.2):
        p.box(PAINT_WHITE, (x, -0.37, 0.5), (0.085, 0.02, 0.1))
        for dx in (-0.018, 0.018):
            p.box(BLACK, (x + dx, -0.382, 0.51), (0.012, 0.008, 0.034))
    disc_y(p, "glow_cyan", (0.32, -0.37, 0.57), 0.022, 0.02)
    p.box(CLOTH_RED, (0.32, -0.373, 0.48), (0.045, 0.026, 0.06))
    for x in (0.02, 0.37):
        rod(p, METAL_DARK, (x, -0.34, 0.42), (x, -0.31, 0.13), 0.03, 0.03)


def generator():
    """Portable open-frame petrol generator: tube cage, big fuel tank on top, engine with pull start, socket panel."""
    p = Prop("FM_Generator_01")
    roll_cage(p)
    engine(p)
    control_panel(p)
    for y in (-0.29, 0.29):
        p.box(METAL_DARK, (0, y, 0.67), (0.86, 0.05, 0.04))
    for x in (-0.425, 0.425):
        p.box(METAL_DARK, (x, 0, 0.67), (0.045, 0.72, 0.045))
    levels = ((0.33, 0.29, 0.69), (0.39, 0.34, 0.76), (0.39, 0.34, 0.87), (0.31, 0.27, 0.96))
    hull(p, "paint_yellow", [(sx * a, sy * b, c) for a, b, c in levels for sx in (-1, 1) for sy in (-1, 1)])
    p.cyl(BLACK, (-0.14, 0.0, 0.975), 0.065, 0.05, n=8)
    tube(p, BLACK, [(-0.17, -0.3, 0.46), (-0.17, -0.385, 0.62), (-0.17, -0.385, 0.84)], [0.008, 0.008, 0.008], n=4)
    tube(p, RUBBER, [(-0.25, -0.385, 0.84), (-0.09, -0.385, 0.84)], [0.022, 0.022])
    return p


# ===== gate =====================================================================================================
def gate():
    """British five-bar timber field gate: rails closer at the bottom, a long diagonal brace, strap hinges, on a stout post."""
    p = Prop("GI_Gate_01")
    chamfer_box(p, WOOD_GREY, (-1.44, 0, 0.66), (0.14, 0.14, 1.32), 0.02)
    hull(p, WOOD_GREY, [(x, y, 1.31) for x in (-1.51, -1.37) for y in (-0.07, 0.07)] + [(-1.44, 0, 1.4)])
    chamfer_box(p, WOOD_LIGHT, (-1.28, 0, 0.77), (0.11, 0.08, 1.16), 0.015)
    chamfer_box(p, WOOD_LIGHT, (1.35, 0, 0.7), (0.09, 0.07, 1.02), 0.012)
    for z, h in ((0.3, 0.11), (0.45, 0.085), (0.62, 0.085), (0.84, 0.085), (1.12, 0.11)):
        p.box(WOOD_LIGHT, (0.035, 0, z), (2.6, 0.045, h))
    rod(p, WOOD_LIGHT, (-1.25, -0.033, 0.28), (0.06, -0.033, 1.12), 0.035, 0.085)
    rod(p, WOOD_LIGHT, (0.06, -0.036, 1.12), (1.33, -0.036, 0.3), 0.032, 0.085)
    p.box(WOOD_LIGHT, (0.06, -0.047, 0.71), (0.085, 0.026, 0.93))
    for z in (0.3, 1.12):
        p.box(METAL_DARK, (-1.05, -0.056, z), (0.56, 0.014, 0.045))
        p.box(METAL_DARK, (-1.36, -0.05, z), (0.1, 0.03, 0.06))
    p.box(METAL_DARK, (1.335, -0.047, 0.95), (0.13, 0.024, 0.045))
    return p


# ===== crate ====================================================================================================
def crate_side(p, axis, sign):
    """One framed side of the crate: two rails and a diagonal brace on the face across `axis`."""
    def at(u, z, out):
        return (u, sign * out, z) if axis else (sign * out, u, z)

    for z in (0.035, 0.465):
        size = (0.4, 0.04, 0.07) if axis else (0.04, 0.4, 0.07)
        p.box(WOOD_DARK, at(0, z, 0.236), size)
    rod(p, WOOD_DARK, at(-0.195 * sign, 0.075, 0.228), at(0.195 * sign, 0.425, 0.228), 0.055, 0.02)


def crate():
    """A framed wooden shipping crate: dark corner frame and a diagonal brace on every side, pale planks between."""
    p = Prop("GT_Crate_01")
    for z in (0.085, 0.195, 0.305, 0.415):
        chamfer_box(p, WOOD_LIGHT, (0, 0, z), (0.444, 0.444, 0.106), 0.008)
    p.box(WOOD_DARK, (0, 0, 0.245), (0.41, 0.41, 0.45))
    for x in (-0.227, 0.227):
        for y in (-0.227, 0.227):
            chamfer_box(p, WOOD_DARK, (x, y, 0.25), (0.066, 0.066, 0.5), 0.01)
    for axis in (0, 1):
        for sign in (-1, 1):
            crate_side(p, axis, sign)
    for x in (-0.13, 0.0, 0.13):
        chamfer_box(p, WOOD_LIGHT, (x, 0, 0.478), (0.123, 0.43, 0.03), 0.006)
    return p


# ===== wheelbarrow ==============================================================================================
def tray(p):
    """A deep steel tray with a raked nose: four walls, a floor and a rolled rim."""
    top = ((-0.29, -0.43, 0.625), (0.29, -0.43, 0.625), (0.26, 0.42, 0.585), (-0.26, 0.42, 0.585))
    base = ((-0.16, -0.2, 0.34), (0.16, -0.2, 0.34), (0.16, 0.27, 0.32), (-0.16, 0.27, 0.32))
    rim = [Vector(q) for q in top]
    foot = [Vector(q) for q in base]
    in_rim = [Vector((v.x * 0.9, v.y * 0.93, v.z)) for v in rim]
    in_foot = [Vector((v.x * 0.87, v.y * 0.9, v.z + 0.025)) for v in foot]
    for i in range(4):
        j = (i + 1) % 4
        hull(p, METAL_DARK, [rim[i], rim[j], foot[i], foot[j], in_rim[i], in_rim[j], in_foot[i], in_foot[j]])
        tube(p, METAL_GALV, [rim[i], rim[j]], [0.016, 0.016])
    hull(p, METAL_DARK, foot + in_foot)


def wheelbarrow():
    """Contractor's wheelbarrow: deep flared tray with a raked nose over one fat tyre, long timber handles and two legs."""
    p = Prop("GT_Wheelbarrow_01")
    tray(p)
    axle = (0, -0.44, 0.19)
    tyre = [common.ring_x(x, axle[1], axle[2], r, r, n=12) for x, r in ((-0.06, 0.14), (-0.04, 0.19), (0.04, 0.19), (0.06, 0.14))]
    p.loft_rings(RUBBER, tyre)
    p.cyl(METAL_GALV, axle, 0.09, 0.14, n=8, axis="x")
    p.cyl(METAL_DARK, axle, 0.022, 0.3, n=6, axis="x")
    for x in (-0.135, 0.135):
        s = math.copysign(1.0, x)
        rod(p, WOOD_LIGHT, (x, -0.46, 0.19), (x * 1.3, 0.1, 0.31), 0.045, 0.05)
        rod(p, WOOD_LIGHT, (x * 1.3, 0.09, 0.31), (s * 0.27, 0.76, 0.54), 0.045, 0.05)
        tube(p, RUBBER, [(s * 0.262, 0.72, 0.525), (s * 0.28, 0.9, 0.588)], [0.03, 0.03])
        tube(p, METAL_DARK, [(x * 1.35, 0.2, 0.34), (x * 1.5, 0.29, 0.02), (x * 1.5, 0.4, 0.02), (x * 1.4, 0.3, 0.38)], [0.018] * 4)
        rod(p, METAL_DARK, (x, -0.43, 0.2), (x * 1.1, -0.28, 0.42), 0.025, 0.025)
    tube(p, METAL_DARK, [(-0.205, 0.378, 0.1), (0.205, 0.378, 0.1)], [0.012, 0.012])
    return p


BUILDERS = (oak, pine, barn, outhouse, mailbox, windmill, generator, gate, crate, wheelbarrow)


def build_all():
    """Every model, one at a time, as (name, object, collection)."""
    for make in BUILDERS:
        prop = make()
        name = prop.name
        obj, coll = prop.finish()
        yield name, obj, coll


def clear(coll):
    """Remove a built model, so the next one can use role names such as Door again."""
    for o in list(coll.all_objects):
        bpy.data.objects.remove(o)


def run():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    common.configure(out=str(common.REPO / "out"), glb=str(common.REPO / "out" / "fresh"), formats="glb")
    for name, obj, coll in build_all():
        common.export_glb(coll, name, meta=False)
        tris = sum(len(f.vertices) - 2 for o in [obj, *obj.children] if o.type == "MESH" for f in o.data.polygons)
        print("BUILT", name, tris)
        clear(coll)


if __name__ == "__main__":
    run()
