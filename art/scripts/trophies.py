"""Twelve rough trophy samples for the ship's case (docs/assets/briefs/trophies.md, the last table). Nothing is exported.

Headless only, with the bpy module:  python art/scripts/trophies.py [singles] [outline] [sheet] [case]
Pictures go to out/trophies/.
"""
import ctypes
import random
import sys
from math import cos, sin, radians, pi, tau, sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "out" / "trophies"
sys.path.insert(0, str(ROOT / "art" / "scripts"))

import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

import common
import props_lib
import ship_interior as si
import ship_interior_lib as lib
import ship_trophies
from ship_kit import put, solid
from ship_trophies import foot

common.configure(out=str(OUT / "export"))
R = "gold"          # the rank metal

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def V(x, y, z):
    return Vector((x, y, z))


# ===== Shapes ====================================================================================================

def ring(c, u, v, a, b, n, phase=0.0, pw=1.0):
    """n points round c in the plane of u and v, half widths a and b; pw under 1 makes it squarer."""
    out = []
    for k in range(n):
        t = phase + tau * k / n
        cs, sn = cos(t), sin(t)
        out.append(Vector(c) + u * (a * abs(cs) ** pw * (1 if cs >= 0 else -1)) + v * (b * abs(sn) ** pw * (1 if sn >= 0 else -1)))
    return out


def body(p, color, rings, at=None):
    """A closed loft through rings; `color` is a swatch or fn(centre, normal). Returns a ray tree of it (for marks laid on it)."""
    if at is not None:
        rings = [[at @ q for q in r] for r in rings]
    bm = solid(rings)
    tree = BVHTree.FromBMesh(bm)
    put(p, bm, color)
    return tree


def zloft(p, color, sections, n=12, pw=1.0, at=None):
    """Upright loft from (z, half width x, half depth y[, x shift, y shift])."""
    rings = []
    for s in sections:
        z, a, b = s[:3]
        dx, dy = (s[3], s[4]) if len(s) > 3 else (0.0, 0.0)
        rings.append(ring((dx, dy, z), X, Y, a, b, n, -pi / 2, pw))
    return body(p, color, rings, at)


def spline(pts, steps):
    """Catmull-Rom through pts, `steps` pieces between each two; every point may carry extra numbers (radii)."""
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = (pts[max(0, min(len(pts) - 1, j))] for j in (i - 1, i, i + 1, i + 2))
        for s in range(steps):
            t = s / steps
            out.append([0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
                        for a, b, c, d in zip(p0, p1, p2, p3)])
    out.append(list(pts[-1]))
    return out


def tube(p, color, path, n=8, side=Y, at=None, pw=1.0):
    """A smooth tube. path rows: (x, y, z, radius) or (x, y, z, radius across `side`, radius the other way)."""
    rings, u = [], Vector(side)
    for i, row in enumerate(path):
        q = Vector(row[:3])
        d = (Vector(path[min(i + 1, len(path) - 1)][:3]) - Vector(path[max(i - 1, 0)][:3])).normalized()
        u = (u - d * u.dot(d))
        u = u.normalized() if u.length > 1e-6 else d.orthogonal().normalized()
        a = max(row[3], 0.0006)
        b = max(row[4], 0.0006) if len(row) > 4 else a
        rings.append(ring(q, u, d.cross(u), a, b, n, 0.0, pw))
    return body(p, color, rings, at)


def ellipsoid(p, color, c, rx, ry, rz, n=12, rings=7, at=None):
    sec = []
    for k in range(rings + 2):
        f = pi * k / (rings + 1)
        sec.append(ring((c[0], c[1], c[2] - rz * cos(f)), X, Y, max(rx * sin(f), 0.0004), max(ry * sin(f), 0.0004), n, -pi / 2))
    return body(p, color, sec, at)


def mark(p, color, tree, c, out, u, half_u, half_v, n=10, lift=0.0012, pinch=1.0, steps=(0.55, 1.0)):
    """A thin mark that follows a surface: an oval (pinch > 1: an almond) round c, ray-laid from the direction `out`, its rim sunk."""
    c, out = Vector(c), Vector(out).normalized()
    u = Vector(u)
    u = (u - out * u.dot(out)).normalized()
    v = out.cross(u)

    def laid(q, up):
        hit, normal, _, _ = tree.ray_cast(q + out * 0.08, -out)
        if hit is None:
            hit, normal, _, _ = tree.find_nearest(q)
        return hit + out * up

    rows = []
    for f, up in [(f, lift) for f in steps[:-1]] + [(1.0, -0.0003)]:
        row = []
        for k in range(n):
            t = tau * k / n
            sn = sin(t)
            row.append(laid(c + u * (half_u * f * cos(t)) + v * (half_v * f * (abs(sn) ** pinch) * (1 if sn >= 0 else -1)), up))
        rows.append(row)
    mid = laid(c, lift)
    bm = p._bm(color)
    for k in range(n):
        j = (k + 1) % n
        tris = [(mid, rows[0][k], rows[0][j])]
        for a, b in zip(rows, rows[1:]):
            tris += [(a[k], b[k], b[j]), (a[k], b[j], a[j])]
        for tri in tris:
            f = bm.faces.new([bm.verts.new(q) for q in tri])
            f.normal_update()
            if f.normal.dot(out) < 0:
                f.normal_flip()


def flat(p, color, points, y0, y1):
    """A prism along Y from a polygon in x, z."""
    put(p, solid([[(x, y0, z) for x, z in points], [(x, y1, z) for x, z in points]]), color)


def turn(deg):
    return Matrix.Rotation(radians(deg), 4, "Z")


def turned(p, deg):
    """Turn everything already built, the round foot with it."""
    for bm in p.parts.values():
        bmesh.ops.transform(bm, matrix=turn(deg), verts=bm.verts)


# ===== 1 Flamingo ================================================================================================

def flamingo():
    p = props_lib.Prop("SF_TrophyFlamingo_01")
    foot(p)
    for x, y in ((-0.006, -0.015), (0.026, 0.015)):
        tube(p, R, [(x, y, 0.028, 0.0042), (x, y, 0.175, 0.0042)], n=6)
    # egg body along X, tail drawn up to a point at the back
    stations = ((-0.066, 0.206, 0.008, 0.009), (-0.055, 0.204, 0.025, 0.028), (-0.034, 0.199, 0.036, 0.042), (-0.006, 0.197, 0.041, 0.047),
                (0.022, 0.198, 0.037, 0.043), (0.046, 0.205, 0.028, 0.032), (0.066, 0.216, 0.018, 0.021), (0.084, 0.232, 0.009, 0.010),
                (0.103, 0.252, 0.001, 0.0012))
    tree = body(p, "pink", [ring((x, 0, z), Y, Z, a, b, 14) for x, z, a, b in stations])
    for s in (-1, 1):        # folded wing and two feather lines
        mark(p, "fabric_pink", tree, (0.014, 0, 0.205), (0, s, 0), (1, 0, 0.22), 0.050, 0.022, n=9, lift=0.0028, pinch=1.3, steps=(0.4, 0.75, 1.0))
        for dz in (-0.004, 0.009):
            mark(p, "fabric_red", tree, (0.030, 0, 0.199 + dz), (0, s, 0), (1, 0, 0.34), 0.028, 0.0028, n=6, lift=0.0042)
    neck = [(-0.040, 0, 0.208, 0.020), (-0.076, 0, 0.217, 0.015), (-0.093, 0, 0.244, 0.0115), (-0.080, 0, 0.272, 0.0102),
            (-0.052, 0, 0.294, 0.0098), (-0.043, 0, 0.320, 0.0098), (-0.056, 0, 0.339, 0.0105), (-0.076, 0, 0.339, 0.012)]
    tube(p, "pink", spline(neck, 2), n=8)
    head = ellipsoid(p, "pink", (-0.075, 0, 0.337), 0.022, 0.018, 0.018, n=10, rings=5)
    for s in (-1, 1):
        mark(p, "black", head, (-0.080, 0, 0.343), (0, s, 0), X, 0.0045, 0.0045, n=6)
    # the bent beak: out, then straight down
    tube(p, "horn_cream", spline([(-0.088, 0, 0.336, 0.0115), (-0.107, 0, 0.332, 0.0105), (-0.118, 0, 0.320, 0.0095)], 2), n=8)
    tube(p, "black", spline([(-0.117, 0, 0.322, 0.0097), (-0.122, 0, 0.306, 0.0072), (-0.119, 0, 0.288, 0.0012)], 2), n=8)
    return p


# ===== 2 Marshmallow =============================================================================================

def _flame(p, color, base, tip, width, bend):
    a, b = Vector(base), Vector(tip)
    m1 = a.lerp(b, 0.36) + Vector(bend)
    m2 = a.lerp(b, 0.70) - Vector(bend) * 0.5
    rows = [(*a, width * 0.6, width * 0.45), (*m1, width, width * 0.7), (*m2, width * 0.52, width * 0.4), (*b, 0.0008, 0.0008)]
    tube(p, color, spline(rows, 2), n=5, side=X)


def marshmallow():
    p = props_lib.Prop("SF_TrophyMarshmallow_01")
    foot(p)
    for k in range(7):
        a = radians(k * 360 / 7 + 10)
        ellipsoid(p, R, (0.060 * cos(a), 0.060 * sin(a), 0.037), 0.018, 0.018, 0.012, n=6, rings=1)
    for k in range(4):        # four logs leaning in, crossing above the fire and running on past each other
        a = radians(k * 90 + 45)
        lo = V(0.082 * cos(a), 0.082 * sin(a), 0.043)
        hi = V(-0.034 * cos(a) - 0.007 * sin(a), -0.034 * sin(a) + 0.007 * cos(a), 0.128)
        axis = (hi - lo).normalized()
        tube(p, lambda c, n, axis=axis: "wood_light" if abs(n.dot(axis)) > 0.9 else "log", [(*lo, 0.0130), (*hi, 0.0110)], n=8)
    _flame(p, "glow_amber", (0.000, 0.004, 0.036), (-0.008, 0.000, 0.208), 0.036, (0.018, 0, 0))
    _flame(p, "glow_red", (-0.024, 0.008, 0.038), (-0.070, 0.006, 0.142), 0.028, (-0.012, 0, 0))
    _flame(p, "glow_red", (0.024, 0.008, 0.038), (0.060, 0.010, 0.150), 0.028, (0.014, 0, 0))
    _flame(p, "straw", (0.000, -0.018, 0.036), (0.012, -0.026, 0.120), 0.022, (-0.012, -0.004, 0))
    # the stick: from the edge of the foot, leaning over the fire
    end = V(-0.022, -0.030, 0.272)
    tube(p, "wood_dark", [(0.064, -0.020, 0.028, 0.0070), (0.070, -0.034, 0.120, 0.0062), (0.038, -0.033, 0.210, 0.0055),
                          (*end, 0.0048)], n=6)
    tube(p, "wood_dark", [(0.069, -0.033, 0.114, 0.0050), (0.098, -0.030, 0.158, 0.0014)], n=6)
    axis = (V(-0.022, -0.030, 0.272) - V(0.038, -0.033, 0.210)).normalized()
    mid = end + axis * 0.020
    u = axis.orthogonal().normalized()
    prof = ((-0.041, 0.020), (-0.036, 0.032), (-0.024, 0.036), (0.000, 0.0375), (0.024, 0.036), (0.036, 0.032), (0.041, 0.020))

    def toast(c, n):
        if n.z < -0.72:
            return "rust"
        if n.z < -0.25:
            return "crust"
        return "dough" if n.z < 0.15 else "linen"
    body(p, toast, [ring(mid + axis * t, u, axis.cross(u), r, r, 12) for t, r in prof])
    return p


# ===== 3 Burger ==================================================================================================

def burger():
    p = props_lib.Prop("SF_TrophyBurger_01")
    foot(p)
    zloft(p, R, [(0.028, 0.060, 0.060), (0.038, 0.105, 0.105), (0.047, 0.112, 0.112), (0.043, 0.094, 0.094)], n=12)
    zloft(p, "crust", [(0.040, 0.072, 0.072), (0.055, 0.093, 0.093), (0.070, 0.086, 0.086)], n=12)
    # wavy lettuce
    n = 20
    rows = []
    for rad, z, wave in ((0.060, 0.071, 0.0), (0.088, 0.074, 0.004), (0.108, 0.070, 0.011)):
        rows.append([lib.pol(k * 360 / n, rad * (1 + (wave * 6) * (0.5 if k % 2 else -0.4) * (1 if k % 6 < 3 else 0.4)),
                             z + wave * sin(k * tau * 5 / n)) for k in range(n)])
    p.quads("corn_leaf", rows, thick=0.004, wrap=True, facing=(0, 0, 1))
    zloft(p, "dark_brown", [(0.070, 0.082, 0.082), (0.077, 0.096, 0.096), (0.093, 0.098, 0.098), (0.101, 0.084, 0.084)], n=12)
    # cheese: a square sheet, its corners hanging over the patty
    grid = []
    spin = turn(38)
    for j in range(5):
        row = []
        for i in range(5):
            x, y = (i - 2) / 2 * 0.092, (j - 2) / 2 * 0.092
            over = max(0.0, sqrt(x * x + y * y) - 0.090)
            k = 1.0 - over * 0.30 / max(sqrt(x * x + y * y), 0.01)
            row.append(spin @ V(x * k, y * k, 0.1035 - over * 0.95))
        grid.append(row)
    p.quads("paint_yellow", grid, thick=0.0035, facing=(0, 0, 1))
    zloft(p, "label_red", [(0.103, 0.082, 0.082, 0.006, -0.004), (0.112, 0.095, 0.095, 0.006, -0.004),
                           (0.122, 0.078, 0.078, 0.006, -0.004)], n=12)
    dome = zloft(p, "crust", [(0.119, 0.074, 0.074), (0.123, 0.095, 0.095), (0.137, 0.099, 0.099), (0.158, 0.090, 0.090),
                              (0.176, 0.071, 0.071), (0.188, 0.046, 0.046), (0.195, 0.016, 0.016)], n=14)
    for az, el in ((-90, 62), (-55, 40), (-125, 42), (-20, 55), (-160, 55), (-50, 72), (-130, 72)):
        d = V(cos(radians(el)) * cos(radians(az)), cos(radians(el)) * sin(radians(az)), sin(radians(el)))
        hit, _, _, _ = dome.ray_cast(V(0, 0, 0.130) + d * 0.3, -d)
        mark(p, "cream", dome, hit, d, (cos(radians(az * 3)), sin(radians(az * 3)), 0.3), 0.0076, 0.0048, n=5, lift=0.0016)
    # the pick and the alien flag
    tube(p, "wood_light", [(0, 0, 0.185, 0.0028), (0, 0, 0.318, 0.0028)], n=4)
    flat(p, "alien_green", [(0.0015, 0.314), (0.064, 0.303), (0.050, 0.290), (0.064, 0.275), (0.0015, 0.266)], -0.0014, 0.0014)
    flat(p, "black", [(0.012, 0.296), (0.019, 0.286), (0.028, 0.284), (0.023, 0.294)], -0.0024, 0.0024)
    flat(p, "black", [(0.033, 0.284), (0.042, 0.286), (0.049, 0.296), (0.038, 0.294)], -0.0024, 0.0024)
    return p


# ===== 4 Globe ===================================================================================================

LAND = (
    ((-17, 15), (-16, 27), (-7, 35), (10, 37), (11, 33), (20, 31), (32, 31), (34, 27), (37, 19), (43, 11), (51, 12), (40, -3),
     (40, -15), (35, -24), (28, -33), (18, -35), (12, -18), (13, -5), (9, 4), (-8, 4)),
    ((-9, 38), (-9, 44), (-2, 44), (-5, 48), (8, 54), (5, 61), (15, 69), (30, 71), (70, 73), (110, 76), (150, 71), (178, 66),
     (160, 59), (141, 53), (128, 40), (121, 29), (108, 20), (106, 9), (99, 15), (89, 22), (79, 8), (72, 21), (62, 25), (51, 29),
     (59, 23), (45, 13), (39, 21), (35, 30), (36, 36), (27, 37), (23, 37), (19, 42), (13, 45), (18, 40), (15, 38), (9, 44),
     (3, 43), (0, 39), (-5, 36)),
    ((-80, 9), (-62, 11), (-50, 1), (-35, -6), (-41, -22), (-56, -36), (-67, -55), (-74, -50), (-71, -19), (-81, -5)),
    ((-166, 66), (-130, 71), (-95, 69), (-80, 72), (-57, 51), (-75, 36), (-80, 25), (-85, 30), (-97, 27), (-95, 18), (-83, 14),
     (-83, 11), (-105, 20), (-124, 40), (-135, 58)),
    ((-45, 60), (-21, 70), (-25, 82), (-58, 79), (-52, 68)),
    ((114, -22), (131, -12), (137, -16), (142, -11), (153, -27), (146, -39), (131, -32), (115, -34)),
)


def _in_poly(x, y, poly):
    inside = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            inside = not inside
    return inside


def _cdt(points, loops):
    """Triangles of a flat set of points that keep the edges of every loop (lists of (x, y))."""
    pts = [Vector(q) for q in points]
    edges = []
    for loop in loops:
        first = len(pts)
        pts += [Vector(q) for q in loop]
        edges += [(first + i, first + (i + 1) % len(loop)) for i in range(len(loop))]
    verts, _, faces = delaunay_2d_cdt(pts, edges, [], 0, 1e-6)[:3]
    return [[verts[i] for i in f] for f in faces]


def _ball_map(p, c, radius, tilt):
    """The globe's own faces coloured: a triangulation in longitude and latitude that follows the coasts."""
    loops = []
    for poly in LAND:
        loop = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            n = max(1, int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) / 24) + 1)
            loop += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
        loops.append(loop)

    def near(x, y):
        return any(abs(x - a) < 6 and abs(y - b) < 6 for loop in loops for a, b in loop)
    grid = []
    for lat, step in ((-90, 30), (-72, 30), (-52, 24), (-32, 20), (-12, 20), (8, 20), (28, 20), (48, 24), (68, 30), (80, 45), (90, 45)):
        lons = [-180 + i * step for i in range(int(360 / step) + 1)]
        lons[-1] = 180
        grid += [(x, lat) for x in lons if abs(x) == 180 or abs(lat) == 90 or not near(x, lat)]

    def world(lon, lat):
        lo, la = radians(lon - 12), radians(lat)
        q = V(cos(la) * sin(lo), -cos(la) * cos(lo), sin(la)) * radius
        return Vector(c) + Matrix.Rotation(radians(tilt), 3, "Y") @ q

    made = {}
    for tri in _cdt(grid, loops):
        x, y = (sum(v[k] for v in tri) / 3 for k in (0, 1))
        pts = [world(v.x, v.y) for v in tri]
        if (pts[1] - pts[0]).cross(pts[2] - pts[0]).length < 1e-8:
            continue
        color = "paint_white" if y < -70 or y > 80 else "apple_green" if any(_in_poly(x, y, poly) for poly in LAND) else "label_blue"
        bm = made.setdefault(color, p._bm(color))
        f = bm.faces.new([bm.verts.new(q) for q in pts])
        f.normal_update()
        if f.normal.dot(pts[0] - Vector(c)) < 0:
            f.normal_flip()


def globe():
    p = props_lib.Prop("SF_TrophyGlobe_01")
    foot(p)
    c, r, tilt = V(0, 0, 0.205), 0.087, 23
    _ball_map(p, c, r, tilt)
    u = V(sin(radians(tilt)), 0, cos(radians(tilt)))
    v = V(cos(radians(tilt)), 0, -sin(radians(tilt)))
    arm = [(*(c + (u * cos(radians(t)) + v * sin(radians(t))) * 0.101), 0.0065, 0.0050) for t in range(0, 181, 15)]
    tube(p, R, arm, n=6)
    for s in (1, -1):
        tube(p, R, [(*(c + u * s * 0.083), 0.0055), (*(c + u * s * 0.103), 0.0055)], n=8)
        ellipsoid(p, R, c + u * s * 0.103, 0.0095, 0.0095, 0.0095, n=8, rings=3)
    zloft(p, R, [(0.028, 0.040, 0.040), (0.040, 0.036, 0.036), (0.052, 0.012, 0.012), (0.085, 0.009, 0.009), (0.107, 0.012, 0.012)], n=10)
    d = V(-0.42, -0.34, 0.84).normalized()
    a, b = c + d * 0.080, c + d * 0.150
    tube(p, "metal_dark", [(*a, 0.0024), (*b, 0.0024)], n=5)
    ellipsoid(p, "metal_dark", b, 0.0045, 0.0045, 0.0045, n=6, rings=2)
    back = (b - a).normalized()
    foot_of = b - back * 0.040
    cloth = [b - back * 0.004, b - back * 0.010 + V(-0.050, 0, -0.004), foot_of]
    body(p, "alien_green", [[q + V(0, s, 0) for q in cloth] for s in (-0.0015, 0.0015)])
    return p


# ===== 5 Alarm clock =============================================================================================

def clock():
    p = props_lib.Prop("SF_TrophyClock_01")
    foot(p)
    c = V(0, 0, 0.162)

    def circ(y, r, n=24):
        return ring(c + V(0, y, 0), X, Z, r, r, n, pi / 2)
    body(p, "label_red", [circ(y, r, 16) for y, r in ((-0.028, 0.083), (-0.018, 0.088), (0.022, 0.088), (0.036, 0.074), (0.040, 0.050))])
    # the rim: a closed ring standing proud of the face
    sec = ((-0.027, 0.075), (-0.042, 0.078), (-0.037, 0.090), (-0.022, 0.087))
    rows = [circ(y, r, 16) for y, r in sec]
    bm = bmesh.new()
    vs = [[bm.verts.new(q) for q in row] for row in rows]
    for a, b in zip(vs, vs[1:] + vs[:1]):
        for k in range(16):
            bm.faces.new((a[k], a[(k + 1) % 16], b[(k + 1) % 16], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    put(p, bm, R)
    # face: its twelve marks are faces of the dial itself
    angs, hot = [], []
    for h in range(12):
        half = 4.2 if h % 3 == 0 else 2.6
        angs += [h * 30 - half, h * 30 + half]
        hot += [True, False]
    y = -0.033

    def at(a, r, yy=y):
        return c + V(sin(radians(a)) * r, yy, cos(radians(a)) * r)
    for i, a in enumerate(angs):
        b = angs[(i + 1) % len(angs)]
        for r0, r1, color in ((0.0, 0.052, "enamel_white"), (0.052, 0.069, "black" if hot[i] else "enamel_white"),
                              (0.069, 0.078, "enamel_white")):
            pts = [at(a, r1), at(b, r1)] + ([at(b, r0), at(a, r0)] if r0 else [c + V(0, y, 0)])
            p.poly(color, pts, facing=(0, -1, 0))

    def hand(a, length, w, y0):
        d = V(sin(radians(a)), 0, cos(radians(a)))
        s = V(d.z, 0, -d.x)
        pts = [c - d * 0.010 + s * w, c + d * length * 0.8 + s * w * 0.8, c + d * length, c + d * length * 0.8 - s * w * 0.8,
               c - d * 0.010 - s * w]
        flat(p, "black", [(q.x, q.z) for q in pts], y0, -0.0322)
    hand(176, 0.043, 0.0060, -0.0370)       # just before six
    hand(-30, 0.064, 0.0042, -0.0390)       # five to
    ellipsoid(p, "black", c + V(0, -0.0375, 0), 0.007, 0.004, 0.007, n=6, rings=2)
    for s in (-1, 1):
        d = V(s * sin(radians(37)), 0, cos(radians(37)))
        base = c + d * 0.104
        m = Matrix.Translation(base) @ Matrix.Rotation(radians(s * 37), 4, "Y")
        zloft(p, R, [(-0.008, 0.038, 0.038), (-0.002, 0.040, 0.040), (0.012, 0.034, 0.034), (0.024, 0.022, 0.022), (0.029, 0.006, 0.006)],
              n=10, at=m)
        tube(p, "metal_dark", [(*(c + d * 0.078), 0.0045), (*(base + d * 0.034), 0.0045)], n=6)
        ellipsoid(p, "metal_dark", base + d * 0.036, 0.007, 0.007, 0.007, n=6, rings=1)
        tube(p, "metal_dark", [(s * 0.048, 0, 0.104, 0.009), (s * 0.058, 0, 0.029, 0.0055)], n=6)
    # handle over the bells and the hammer between them
    tube(p, "metal_dark", spline([(-0.069, 0.016, 0.269, 0.0042), (-0.048, 0.016, 0.306, 0.0042), (0, 0.016, 0.320, 0.0042),
                                  (0.048, 0.016, 0.306, 0.0042), (0.069, 0.016, 0.269, 0.0042)], 2), n=6)
    tube(p, "metal_dark", [(0, 0, 0.244, 0.0042), (0, 0, 0.280, 0.0042)], n=6)
    ellipsoid(p, "metal_dark", (0, 0, 0.283), 0.014, 0.010, 0.010, n=6, rings=2)
    return p


# ===== 6 Man in black ============================================================================================

def agent():
    p = props_lib.Prop("SF_TrophyAgent_01")
    foot(p)
    chest = ((0.027, 0.066, 0.038), (0.048, 0.080, 0.045), (0.085, 0.085, 0.047), (0.104, 0.074, 0.042), (0.118, 0.052, 0.034),
             (0.128, 0.030, 0.028))
    zloft(p, "black", chest, n=12, pw=0.85)

    def front(z):
        for (z0, _, b0), (z1, _, b1) in zip(chest, chest[1:]):
            if z0 <= z <= z1:
                return -(b0 + (b1 - b0) * (z - z0) / (z1 - z0))
        return -0.028

    def panel(color, rows, lift):
        grid = [[V(x0 + (x1 - x0) * i, front(z) - lift, z) for i in range(2)] for z, x0, x1 in rows]
        p.quads(color, grid, thick=lift + 0.0015, facing=(0, -1, 0))
    zs = (0.052, 0.085, 0.104, 0.118, 0.130)
    panel("paint_white", [(z, -w, w) for z, w in zip(zs, (0.003, 0.022, 0.029, 0.030, 0.028))], 0.0035)
    panel("black", [(0.056, -0.002, 0.002), (0.070, -0.010, 0.010), (0.104, -0.006, 0.006), (0.116, -0.008, 0.008)], 0.0075)
    for s in (-1, 1):
        rows = [(z, min(s * a, s * b), max(s * a, s * b)) for z, a, b in
                ((0.052, 0.003, 0.010), (0.085, 0.020, 0.038), (0.104, 0.028, 0.050), (0.110, 0.029, 0.039), (0.126, 0.028, 0.038))]
        panel("office_dark", rows, 0.0058)
    zloft(p, R, [(0.112, 0.024, 0.024), (0.150, 0.023, 0.023)], n=8)
    # smooth head with a chin and a nose
    head = zloft(p, R, [(0.133, 0.012, 0.012, 0, -0.022), (0.143, 0.028, 0.028, 0, -0.013), (0.160, 0.040, 0.043, 0, -0.005),
                        (0.185, 0.048, 0.051, 0, -0.001), (0.226, 0.052, 0.055), (0.262, 0.042, 0.046),
                        (0.276, 0.028, 0.030)], n=14)
    nose = [(-0.046, 0.212), (-0.068, 0.184), (-0.043, 0.176)]
    put(p, solid([[(x, y, z) for y, z in nose] for x in (-0.007, 0.007)]), R)
    # wraparound dark glasses
    rows = []
    heights = ((-108, 0.207, 0.217), (-75, 0.201, 0.222), (-48, 0.188, 0.227), (-22, 0.188, 0.227), (-7, 0.205, 0.224),
               (7, 0.205, 0.224), (22, 0.188, 0.227), (48, 0.188, 0.227), (75, 0.201, 0.222), (108, 0.207, 0.217))
    for k in (0, 1):
        row = []
        for a, lo, hi in heights:
            z = lo + (hi - lo) * k
            d = V(sin(radians(a)), -cos(radians(a)), 0)
            hit = head.ray_cast(V(0, 0, z) + d * 0.2, -d)[0]
            row.append(hit + d * 0.0062)
        rows.append(row)
    p.quads("black", rows, thick=0.0055, away_from=(0, 0, 0.21))
    for a in (-42, -30):      # one glint
        d = V(sin(radians(a)), -cos(radians(a)), 0)
        hit = head.ray_cast(V(0, 0, 0.21) + d * 0.2, -d)[0]
        q = hit + d * 0.0064
        side = V(cos(radians(a)), sin(radians(a)), 0)
        p.poly("glass", [q + side * 0.001 + V(0, 0, -0.009), q + side * 0.006 + V(0, 0, -0.009), q + side * 0.010 + V(0, 0, 0.011),
                         q + side * 0.005 + V(0, 0, 0.011)], facing=d)
    # fedora: brim, dark band, crown pinched at the front and dented on top
    n = 16
    tip = Matrix.Translation((0, 0, 0.252)) @ Matrix.Rotation(radians(4), 4, "X")
    brim = []
    for rad, dz in ((0.040, 0.0), (0.070, -0.002), (0.094, 0.002)):
        row = []
        for k in range(n):
            a = tau * k / n - pi / 2
            x, y = rad * cos(a), rad * sin(a) * 1.04
            up = (abs(cos(a)) ** 3 * 0.012 - max(0, -sin(a)) * 0.007) * (rad - 0.040) / 0.054
            row.append(tip @ V(x, y, dz + up))
        brim.append(row)
    p.quads("grey_suit", brim, thick=0.005, wrap=True, facing=(0, 0, 1))
    crown = []
    for z, a, b, pinch, dent in ((-0.004, 0.056, 0.060, 0.0, 0), (0.018, 0.0545, 0.059, 0.0, 0), (0.045, 0.051, 0.056, 0.25, 0),
                                 (0.066, 0.045, 0.052, 0.42, 0), (0.077, 0.036, 0.043, 0.45, 0.0), (0.072, 0.018, 0.025, 0.4, 0.010),
                                 (0.066, 0.004, 0.010, 0.0, 0.010)):
        row = []
        for q in ring((0, 0, z), X, Y, a, b, n, -pi / 2):
            front_ = max(0.0, -q.y / b)
            q.x *= 1 - pinch * front_ ** 4
            if dent == 0 and z > 0.05 and abs(q.x) < 0.012:
                q.z -= 0.009
            row.append(tip @ q)
        crown.append(row)
    body(p, lambda c, nn: "black" if (tip.inverted() @ c).z < 0.018 else "grey_suit", crown)
    return p


# ===== 7 Whole crew home =========================================================================================

def _grey_eye(p, tree, c, s, scale, n=8, lift=0.0014):
    """One slanted eye on a grey head whose face looks toward -Y; s = side."""
    d = V(s * 0.45, -1, 0).normalized()
    mark(p, "black", tree, c, d, (s * 1.0, 0.0, 0.62), 0.028 * scale, 0.0145 * scale, n=n, lift=lift, pinch=1.25)


def crew():
    p = props_lib.Prop("SF_TrophyCrew_01")
    foot(p)
    tube(p, "alien_dark", [(0, 0, 0.028, 0.010), (0, 0, 0.050, 0.0055), (0, 0, 0.124, 0.0055)], n=6)

    def paint(c, n):
        if n.z < -0.2 and sqrt(c.x * c.x + c.y * c.y) < 0.062:
            return "glow_cyan"
        return R
    zloft(p, paint, [(0.118, 0.022, 0.022), (0.130, 0.050, 0.050), (0.150, 0.060, 0.060), (0.163, 0.1375, 0.1375),
                     (0.170, 0.1365, 0.1365), (0.186, 0.066, 0.066)], n=12)
    for k in range(6):
        a = radians(k * 60)
        ellipsoid(p, "glow_amber" if k % 2 else "glow_red", (0.126 * cos(a), 0.126 * sin(a), 0.1665), 0.0115, 0.0115, 0.0115, n=4, rings=1)
    for a in (-30, 90, 210):        # three short splayed legs
        d = V(cos(radians(a)), sin(radians(a)), 0)
        knee, end = d * 0.052 + V(0, 0, 0.150), d * 0.100 + V(0, 0, 0.106)
        tube(p, "metal_dark", [(*knee, 0.0065), (*end, 0.0050)], n=4)
        zloft(p, "metal_dark", [(0.099, 0.014, 0.014, end.x, end.y), (0.109, 0.009, 0.009, end.x, end.y)], n=4)
    base_z = 0.184
    heads = ((-0.030, -0.026, 0.022, -20, 0.80), (0.030, -0.026, 0.022, -10, 0.80), (-0.019, 0.008, 0.054, -20, 0.80),
             (0.019, 0.008, 0.054, -10, 0.80))
    for x, y, up, yaw, k in heads:
        z = base_z + up
        m = Matrix.Translation((x, y, z)) @ turn(yaw)
        sec = ((-0.023, 0.004, 0.004), (-0.012, 0.014, 0.013), (0.005, 0.021, 0.019), (0.018, 0.017, 0.016), (0.025, 0.007, 0.007))
        tree = zloft(p, "alien_grey", [(sz * k, a * k, b * k) for sz, a, b in sec], n=7, at=m)
        for s in (-1, 1):
            d = m.to_3x3() @ V(s * 0.42, -1, 0).normalized()
            mark(p, "black", tree, m @ V(s * 0.0095 * k, -0.018 * k, 0.001), d, m.to_3x3() @ V(s, 0, 0.6), 0.0100 * k, 0.0060 * k,
                 n=5, pinch=1.2, lift=0.0018)
        tube(p, "alien_grey", [(x, y, base_z - 0.004, 0.0075), (x, y, z - 0.015, 0.0055)], n=5)
    # the bubble: a half ellipsoid, round all the way up
    n = 12
    dome = [[lib.pol(i * 360 / n, 0.065 * cos(t), base_z + 0.085 * sin(t)) for i in range(n)]
            for t in (radians(d) for d in (0, 28, 52, 72))]
    p.quads("clear_glass", dome, wrap=True, away_from=(0, 0, base_z))
    for i in range(n):
        p.poly("clear_glass", [dome[-1][i], dome[-1][(i + 1) % n], (0, 0, base_z + 0.085)], away_from=(0, 0, base_z))
    lib.hoop(p, "metal_dark", 0.060, 0.071, 0.182, 0.189, 9)
    return p


# ===== 8 Grey ====================================================================================================

def grey():
    p = props_lib.Prop("SF_TrophyGrey_01")
    foot(p)
    zloft(p, R, [(0.027, 0.046, 0.028), (0.044, 0.062, 0.036, 0, -0.004), (0.060, 0.076, 0.033, 0, -0.002), (0.071, 0.069, 0.028),
                 (0.084, 0.041, 0.022), (0.096, 0.015, 0.015)], n=10, pw=0.9)
    zloft(p, "alien_grey", [(0.085, 0.016, 0.016), (0.110, 0.012, 0.012), (0.148, 0.014, 0.014)], n=8)
    head = zloft(p, "alien_grey", [(0.123, 0.007, 0.007, 0, -0.012), (0.131, 0.018, 0.018, 0, -0.010), (0.147, 0.027, 0.028, 0, -0.007),
                                   (0.168, 0.040, 0.040, 0, -0.003), (0.192, 0.058, 0.053), (0.216, 0.070, 0.062), (0.240, 0.072, 0.064),
                                   (0.262, 0.064, 0.058), (0.280, 0.044, 0.042), (0.290, 0.018, 0.018)], n=14)
    for s in (-1, 1):
        _grey_eye(p, head, (s * 0.030, -0.06, 0.196), s, 1.08, n=14, lift=0.0024)
        mark(p, "paint_white", head, (s * 0.020, -0.06, 0.205), (s * 0.4, -1, 0), X, 0.0042, 0.0042, n=6, lift=0.0042)
        mark(p, "shadow", head, (s * 0.0045, -0.06, 0.160), (0, -1, 0), (s, 0, 1), 0.0028, 0.0016, n=6)
    mark(p, "shadow", head, (0, -0.05, 0.144), (0, -1, 0), X, 0.011, 0.0018, n=8)
    # cowboy hat: the brim rolled up at both sides, a creased crown
    n = 16
    tip = Matrix.Translation((0, 0, 0.262)) @ Matrix.Rotation(radians(-3), 4, "X")
    brim = []
    for f in (0.0, 0.55, 1.0):
        row = []
        for k in range(n):
            a = tau * k / n - pi / 2
            x = cos(a) * (0.054 + 0.056 * f)
            y = sin(a) * (0.054 + 0.068 * f)
            up = 0.042 * abs(cos(a)) ** 2.5 * f ** 2 - 0.012 * abs(sin(a)) ** 3 * f
            row.append(tip @ V(x * (1 - 0.06 * f * f * abs(cos(a))), y, up))
        brim.append(row)
    p.quads("leather_brown", brim, thick=0.005, wrap=True, facing=(0, 0, 1))
    crown = []
    for z, a, b, crease in ((-0.004, 0.057, 0.060, 0), (0.018, 0.055, 0.058, 0), (0.046, 0.050, 0.055, 0), (0.072, 0.047, 0.052, 0),
                            (0.084, 0.036, 0.041, 0.006), (0.078, 0.018, 0.026, 0.008)):
        row = []
        for q in ring((0, 0, z), X, Y, a, b, 14, -pi / 2):
            if abs(q.x) < 0.02:
                q.z -= crease * 1.6
            row.append(tip @ q)
        crown.append(row)
    body(p, lambda c, nn: "hat_brown" if (tip.inverted() @ c).z < 0.018 else "leather_brown", crown)
    star = []
    for k in range(10):
        a = k * pi / 5
        r = 0.022 if k % 2 == 0 else 0.0095
        star.append((r * sin(a), 0.301 + r * cos(a)))
    flat(p, R, star, -0.064, -0.050)
    return p


# ===== 9 Duck ====================================================================================================

def duck():
    p = props_lib.Prop("SF_TrophyDuck_01")
    foot(p)
    stations = ((-0.078, 0.092, 0.020, 0.026), (-0.064, 0.090, 0.047, 0.050), (-0.035, 0.086, 0.065, 0.058), (0.000, 0.085, 0.070, 0.057),
                (0.036, 0.087, 0.062, 0.052), (0.064, 0.096, 0.045, 0.040), (0.086, 0.113, 0.027, 0.028), (0.104, 0.138, 0.013, 0.015),
                (0.114, 0.160, 0.002, 0.002))
    body(p, "banana_yellow", [ring((x, 0, z), Y, Z, a, b, 12, 0, 0.92) for x, z, a, b in stations])
    zloft(p, "banana_yellow", [(0.115, 0.038, 0.038, -0.036, 0), (0.160, 0.031, 0.031, -0.046, 0)], n=10)
    head = ellipsoid(p, "banana_yellow", (-0.048, 0, 0.195), 0.052, 0.050, 0.050, n=12, rings=7)
    for s in (-1, 1):
        d = V(-0.55, s, 0.18).normalized()
        at_ = V(-0.048, 0, 0.195) + d * 0.051
        mark(p, "black", head, at_, d, X, 0.0085, 0.0100, n=8, lift=0.0018)
        mark(p, "paint_white", head, at_ + V(-0.002, 0, 0.004), d, X, 0.0028, 0.0028, n=6, lift=0.0032)
        wing = [(-0.028, s * 0.064, 0.096, 0.004), (0.004, s * 0.067, 0.092, 0.011, 0.028), (0.040, s * 0.058, 0.096, 0.008, 0.018),
                (0.070, s * 0.040, 0.116, 0.002)]
        tube(p, "paint_yellow", spline(wing, 2), n=6, side=Y)
    bill = [(-0.088, 0, 0.186, 0.028, 0.013), (-0.106, 0, 0.183, 0.030, 0.008), (-0.124, 0, 0.183, 0.026, 0.006),
            (-0.138, 0, 0.188, 0.012, 0.004)]
    tube(p, "food_orange", bill, n=8)
    tube(p, "food_orange", [(-0.086, 0, 0.172, 0.020, 0.008), (-0.108, 0, 0.171, 0.019, 0.005), (-0.122, 0, 0.172, 0.009, 0.003)], n=5)
    for s in (-1, 1):
        stalk = [(-0.045, s * 0.016, 0.236, 0.004), (-0.046, s * 0.028, 0.276, 0.0034), (-0.060, s * 0.046, 0.308, 0.0034)]
        tube(p, R, spline(stalk, 2), n=5)
        ellipsoid(p, R, (-0.060, s * 0.046, 0.312), 0.014, 0.014, 0.014, n=7, rings=3)
    turned(p, 22)
    return p


# ===== 10 Throne =================================================================================================

def throne():
    p = props_lib.Prop("SF_TrophyThrone_01")
    foot(p)
    cy = -0.030

    def oval(z, a, b, dy=0.0, n=16):
        return ring((0, cy + dy, z), X, Y, a, b, n, -pi / 2)
    # foot, bowl, rim and the inside, one skin
    rings = [oval(0.027, 0.046, 0.058, 0.012), oval(0.040, 0.043, 0.054, 0.012), oval(0.070, 0.032, 0.040, 0.016),
             oval(0.098, 0.050, 0.058, 0.006), oval(0.125, 0.069, 0.078), oval(0.145, 0.074, 0.084),
             oval(0.152, 0.072, 0.082), oval(0.152, 0.052, 0.061), oval(0.135, 0.047, 0.055), oval(0.105, 0.032, 0.038)]
    body(p, R, rings)
    zloft(p, "water_blue", [(0.120, 0.043, 0.050, 0, cy), (0.141, 0.0495, 0.0575, 0, cy)], n=14)
    # the seat: an open ring on the rim
    sec = [oval(0.150, 0.050, 0.059), oval(0.150, 0.077, 0.088), oval(0.162, 0.076, 0.087), oval(0.165, 0.053, 0.062)]
    bm = bmesh.new()
    vs = [[bm.verts.new(q) for q in row] for row in sec]
    for a, b in zip(vs, vs[1:] + vs[:1]):
        for k in range(16):
            bm.faces.new((a[k], a[(k + 1) % 16], b[(k + 1) % 16], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    put(p, bm, R)
    # the tank on its shelf, with a cap, and the neck of the bowl under it
    zloft(p, R, [(0.060, 0.026, 0.020, 0, 0.045), (0.110, 0.038, 0.030, 0, 0.050), (0.148, 0.056, 0.034, 0, 0.056)], n=12, pw=0.7)
    zloft(p, R, [(0.140, 0.066, 0.030, 0, 0.076), (0.150, 0.074, 0.034, 0, 0.076), (0.262, 0.078, 0.035, 0, 0.076),
                 (0.268, 0.072, 0.032, 0, 0.076)], n=16, pw=0.35)
    zloft(p, R, [(0.265, 0.080, 0.039, 0, 0.076), (0.278, 0.083, 0.041, 0, 0.076), (0.287, 0.074, 0.034, 0, 0.076)], n=16, pw=0.35)
    # the lid, up, leaning on the tank
    m = Matrix.Translation((0, 0.022, 0.160)) @ Matrix.Rotation(radians(-8), 4, "X")

    def lid(y, k):
        return [m @ q for q in ring((0, y, 0.078), X, Z, 0.055 * k, 0.078 * k, 16, pi / 2)]
    body(p, R, [lid(-0.008, 0.90), lid(-0.006, 1.0), lid(0.004, 1.0), lid(0.006, 0.92)])
    for s in (-1, 1):
        tube(p, R, [(s * 0.030 - 0.010, 0.026, 0.163, 0.008), (s * 0.030 + 0.010, 0.026, 0.163, 0.008)], n=8, side=Z)
    tube(p, "metal_galv", [(-0.056, 0.046, 0.244, 0.0065), (-0.056, 0.030, 0.244, 0.0065)], n=8, side=Z)
    tube(p, "metal_galv", [(-0.056, 0.031, 0.244, 0.0055), (-0.092, 0.028, 0.236, 0.0065)], n=8, side=Z)
    turned(p, 40)
    return p


# ===== 11 The other sock =========================================================================================

def sock():
    p = props_lib.Prop("SF_TrophySock_01")
    foot(p)
    # toe, sole, round heel, then a straight leg: (x, z, half depth y, half width in the sock's side view)
    foot_part = [(-0.077, 0.056, 0.004, 0.005), (-0.072, 0.056, 0.018, 0.020), (-0.058, 0.057, 0.027, 0.028),
                 (-0.034, 0.059, 0.029, 0.029), (-0.004, 0.061, 0.028, 0.030), (0.023, 0.069, 0.029, 0.040),
                 (0.035, 0.091, 0.028, 0.044), (0.032, 0.114, 0.0275, 0.040)]
    leg = [(z, 0.031, 0.0275, 0.0425) for z in (0.128, 0.142, 0.156, 0.170, 0.190, 0.211, 0.232, 0.253, 0.272)]
    rows = spline([(x, 0, z, a, b) for x, z, a, b in foot_part], 2)
    rows += [[x, 0, z, a, b] for z, x, a, b in leg]
    rows += [[0.0305, 0, 0.276, 0.031, 0.047], [0.026, 0, 0.314, 0.031, 0.047]]      # the cuff: a little wider, tipped
    lengths = [0.0]
    for a, b in zip(rows, rows[1:]):
        lengths.append(lengths[-1] + (Vector(b[:3]) - Vector(a[:3])).length)
    total = lengths[-1]
    n = 14
    u_prev = Y.copy()
    rings = []
    for i, row in enumerate(rows):
        d = (Vector(rows[min(i + 1, len(rows) - 1)][:3]) - Vector(rows[max(i - 1, 0)][:3])).normalized()
        u_prev = (u_prev - d * u_prev.dot(d)).normalized()
        rings.append(ring(Vector(row[:3]), u_prev, d.cross(u_prev), row[3], row[4], n))
        for q in rings[-1]:        # two shallow wrinkles across the front of the ankle
            if q.x < row[0] - 0.02:
                q.x += {0.128: 0.0045, 0.142: -0.002, 0.156: 0.0045}.get(round(row[2], 3), 0.0)
    cols = {}
    cuff = len(rows) - 3        # whole rings, so the cuff's edge is clean

    def color_of(i, pts):
        s = (lengths[i] + lengths[i + 1]) / 2
        c = sum(pts, Vector()) / len(pts)
        if s < 0.030 or i >= cuff or (c - V(0.068, 0, 0.066)).length < 0.049:
            return R
        return "cloth_red" if int((lengths[cuff] - s) / 0.024) % 2 == 0 else "paint_white"

    def face(color, pts, out):
        bm = cols.setdefault(color, p._bm(color))
        f = bm.faces.new([bm.verts.new(v) for v in pts])
        f.normal_update()
        if f.normal.dot(out) < 0:
            f.normal_flip()
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        mid = (Vector(rows[i][:3]) + Vector(rows[i + 1][:3])) / 2
        for k in range(n):
            pts = [a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]]
            face(color_of(i, pts), pts, sum(pts, Vector()) / 4 - mid)
    face(R, rings[0], V(0, 0, -1))
    # the open mouth: a lip, the inside wall and a dark bottom
    top, axis = Vector(rows[-1][:3]), (Vector(rows[-1][:3]) - Vector(rows[-2][:3])).normalized()
    lip = [top + (q - top) * 0.82 for q in rings[-1]]
    deep = [top + (q - top) * 0.70 - axis * 0.030 for q in rings[-1]]
    for k in range(n):
        j = (k + 1) % n
        face(R, [rings[-1][k], rings[-1][j], lip[j], lip[k]], axis)
        face("barn_red", [lip[k], lip[j], deep[j], deep[k]], top - lip[k])
    face("shadow", deep, axis)
    turned(p, 4)
    return p


# ===== 12 Stop sign ==============================================================================================

def _stroke(line, w):
    """A polyline thickened to a polygon (mitred)."""
    pts = [Vector(q) for q in line]
    left, right = [], []
    for i, q in enumerate(pts):
        a = (q - pts[i - 1]).normalized() if i else (pts[1] - q).normalized()
        b = (pts[i + 1] - q).normalized() if i < len(pts) - 1 else a
        na, nb = Vector((-a.y, a.x)), Vector((-b.y, b.x))
        m = (na + nb).normalized()
        k = w / 2 / max(m.dot(na), 0.5)
        left.append(q + m * k)
        right.append(q - m * k)
    return [tuple(v) for v in left + right[::-1]]


def _letters(cz):
    """[(outline, hole or None)] of the word STOP in the sign's plane (x, z)."""
    w, h, gap, t = 0.084, 0.174, 0.022, 0.027
    x0 = -(4 * w + 3 * gap) / 2
    z0 = cz - h / 2
    out = []
    line = ((0.90, 0.80), (0.74, 0.90), (0.50, 0.92), (0.26, 0.89), (0.14, 0.76), (0.20, 0.60), (0.50, 0.51), (0.80, 0.42),
            (0.86, 0.25), (0.74, 0.11), (0.50, 0.08), (0.26, 0.10), (0.10, 0.20))
    out.append((_stroke([(x0 + x * w, z0 + y * h) for x, y in line], t), None))
    x = x0 + w + gap
    out.append(([(x, z0 + h), (x + w, z0 + h), (x + w, z0 + h - t), (x + w / 2 + t / 2, z0 + h - t), (x + w / 2 + t / 2, z0),
                 (x + w / 2 - t / 2, z0), (x + w / 2 - t / 2, z0 + h - t), (x, z0 + h - t)], None))
    x += w + gap

    def oct_(x, z, w, h, c):
        return [(x + c, z), (x + w - c, z), (x + w, z + c), (x + w, z + h - c), (x + w - c, z + h), (x + c, z + h), (x, z + h - c), (x, z + c)]
    out.append((oct_(x, z0, w, h, 0.028), oct_(x + t, z0 + t, w - 2 * t, h - 2 * t, 0.012)))
    x += w + gap
    bowl = z0 + h * 0.43
    outer = [(x, z0), (x + t, z0), (x + t, bowl), (x + w - 0.022, bowl), (x + w, bowl + 0.022), (x + w, z0 + h - 0.022),
             (x + w - 0.022, z0 + h), (x, z0 + h)]
    hole = [(x + t, bowl + t), (x + w - t - 0.006, bowl + t), (x + w - t, bowl + t + 0.006), (x + w - t, z0 + h - t - 0.006),
            (x + w - t - 0.006, z0 + h - t), (x + t, z0 + h - t)]
    out.append((outer, hole))
    return out


def stop():
    p = props_lib.Prop("SF_TrophyStop_01")
    cz = 0.748
    flats = 0.250
    rc = flats / cos(pi / 8)

    def octagon(r):
        return [(r * cos(pi / 8 + k * pi / 4), cz + r * sin(pi / 8 + k * pi / 4)) for k in range(8)]
    outer, ri, ro = octagon(rc), octagon(rc - 0.030), octagon(rc - 0.012)
    letters = _letters(cz)
    loops = [outer, ri, ro]
    for a, hole in letters:
        loops.append(a)
        if hole:
            loops.append(hole)
    y0, y1 = -0.006, 0.006
    for tri in _cdt([], loops):
        x, z = (sum(v[k] for v in tri) / 3 for k in (0, 1))
        if not _in_poly(x, z, outer):
            continue
        white = _in_poly(x, z, ro) and not _in_poly(x, z, ri)
        for a, hole in letters:
            white = white or (_in_poly(x, z, a) and not (hole and _in_poly(x, z, hole)))
        p.poly("paint_white" if white else "label_red", [(v.x, y0, v.y) for v in tri], facing=(0, -1, 0))
    p.poly("metal_galv", [(x, y1, z) for x, z in outer], facing=(0, 1, 0))
    for a, b in zip(outer, outer[1:] + outer[:1]):
        p.poly("paint_white", [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], away_from=(0, 0, cz))
    for z in (cz + 0.180, cz - 0.180):
        tube(p, R, [(0, -0.013, z, 0.014), (0, -0.003, z, 0.014)], n=8, side=X)
    # the post, behind the plate, a little bent, with its row of holes
    y = 0.018
    post = [(0.030, 0.075), (0.006, 0.300), (0.000, 0.520), (0.000, 0.860)]
    for (xa, za), (xb, zb) in zip(post, post[1:]):
        body(p, "metal_galv", [[V(x + dx, y + dy, z) for dx, dy in ((-0.022, -0.0125), (0.022, -0.0125), (0.022, 0.0125), (-0.022, 0.0125))]
                               for x, z in ((xa, za - 0.004), (xb, zb + 0.004))])
        k = za + 0.035
        while k < min(zb, 0.49):
            x = xa + (xb - xa) * (k - za) / (zb - za)
            hole = [(x + 0.0090 * cos(i * tau / 6), k + 0.0090 * sin(i * tau / 6)) for i in range(6)]
            flat(p, "black", hole, y - 0.0137, y - 0.0115)
            k += 0.070
    # the torn-out clod: earth with turf on top and roots trailing to the floor
    rng = random.Random(5)     # NOSONAR: seeded modelling variation
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    for v in bm.verts:
        q = v.co.normalized()
        lump = 1 + rng.uniform(-0.13, 0.13)
        z = max(0.0, 0.052 + q.z * 0.066 * lump)
        if q.z > 0.45:
            z = 0.092 + rng.uniform(-0.006, 0.006) + (q.z - 0.45) * 0.012
        v.co = (0.022 + q.x * 0.122 * lump, 0.008 + q.y * 0.100 * lump, z)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    top = BVHTree.FromBMesh(bm)
    put(p, bm, lambda c, n: "grass" if c.z > 0.083 and n.z > 0.55 else "dirt")
    for i in range(7):
        a, r = i * 2.4, 0.035 + 0.070 * ((i * 7) % 11) / 11
        x, yy = 0.022 + r * cos(a), 0.008 + r * sin(a) * 0.82
        hit = top.ray_cast(V(x, yy, 0.4), V(0, 0, -1))[0]
        if hit is None:
            continue
        tip = V(x + 0.018 * cos(a), yy + 0.018 * sin(a), hit.z + 0.028 + 0.012 * (i % 3))
        tube(p, "leaf_dark" if i % 3 == 0 else "grass", [(x, yy, hit.z - 0.006, 0.0075, 0.003), (*tip, 0.0007)], n=4)
    for a, reach in ((200, 0.145), (235, 0.138), (305, 0.142), (345, 0.142), (90, 0.135)):
        d = V(cos(radians(a)), sin(radians(a)), 0)
        o = V(0.022, 0.008, 0)
        root = [(*(o + d * 0.085 + V(0, 0, 0.040)), 0.0085), (*(o + d * 0.118 + V(0, 0, 0.032)), 0.0060),
                (*(o + d * reach + V(0, 0, 0.004)), 0.0022)]
        tube(p, "bark", spline(root, 2), n=4, side=Z)
    for x, yy in ((-0.085, -0.075), (0.130, -0.060)):
        ellipsoid(p, "rock", (x, yy, 0.020), 0.022, 0.020, 0.020, n=7, rings=2)
    si.hoop(p, R, 0.096, 0.134, 0.028, 0.042, 14, 0.0, 0.022, 0.008)
    return p


BUILDERS = {
    "Flamingo": flamingo,
    "Marshmallow": marshmallow,
    "Burger": burger,
    "Globe": globe,
    "Alarm clock": clock,
    "Man in black": agent,
    "Whole crew home": crew,
    "Grey": grey,
    "Rubber duck": duck,
    "Throne": throne,
    "The other sock": sock,
    "Stop sign": stop,
}
TALL = "Stop sign"

# how each is looked at in the sheet: (azimuth, elevation); negative azimuth = from the front left
VIEWS = {"Flamingo": (0, 6), "Marshmallow": (-8, 14), "Burger": (-10, 16), "Globe": (-6, 8), "Alarm clock": (-16, 8),
         "Man in black": (-20, 8), "Whole crew home": (-6, 6), "Grey": (-18, 6), "Rubber duck": (-8, 12), "Throne": (-4, 30),
         "The other sock": (-4, 14), "Stop sign": (-18, 8)}


# ===== Build and check ===========================================================================================

def stats(obj):
    me = obj.data
    me.calc_loop_triangles()
    co = [v.co for v in me.vertices]
    lo = Vector([min(c[i] for c in co) for i in range(3)])
    hi = Vector([max(c[i] for c in co) for i in range(3)])
    return len(me.loop_triangles), lo, hi


def loose(obj):
    """Centres of the parts that touch nothing that leads back to the lowest part."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)
    bm.verts.index_update()
    seen, parts = set(), []
    for start in bm.verts:
        if start in seen:
            continue
        stack, verts = [start], []
        seen.add(start)
        while stack:
            v = stack.pop()
            verts.append(v)
            for e in v.link_edges:
                o = e.other_vert(v)
                if o not in seen:
                    seen.add(o)
                    stack.append(o)
        faces = {f for v in verts for f in v.link_faces}
        if not faces:
            continue
        index = {v: i for i, v in enumerate(verts)}
        tree = BVHTree.FromPolygons([v.co for v in verts], [[index[v] for v in f.verts] for f in faces])
        pts = [v.co.copy() for v in verts] + [f.calc_center_median() for f in faces]
        parts.append((tree, pts, min(v.co.z for v in verts)))

    def touch(a, b):
        return bool(a[0].overlap(b[0])) or any(b[0].find_nearest(q, 0.0015)[0] is not None for q in a[1]) \
            or any(a[0].find_nearest(q, 0.0015)[0] is not None for q in b[1])
    reached = {min(range(len(parts)), key=lambda i: parts[i][2])}
    todo = list(reached)
    while todo:
        i = todo.pop()
        for j in range(len(parts)):
            if j not in reached and touch(parts[i], parts[j]):
                reached.add(j)
                todo.append(j)
    bm.free()
    return [tuple(round(x, 3) for x in sum(parts[j][1], Vector()) / len(parts[j][1])) for j in range(len(parts)) if j not in reached]


def build_all():
    """name -> finished object (hidden). Fails if one is over its limit."""
    objs, bad = {}, []
    for name, build in BUILDERS.items():
        obj, _ = build().finish()
        tris, lo, hi = stats(obj)
        size = hi - lo
        wide, high = (0.55, 1.0) if name == TALL else (0.28, 0.36)
        print(f"TROPHY {name}: {size.x:.3f} x {size.y:.3f} x {size.z:.3f} m, z {lo.z:.3f}..{hi.z:.3f}, {tris} tris")
        if size.x > wide + 1e-4 or size.y > wide + 1e-4 or hi.z > high + 1e-3 or lo.z < -1e-3 or not 300 <= tris <= 1200:
            bad.append(name)
        stray = loose(obj)
        if stray:
            print(f"LOOSE {name}: {len(stray)}", stray[:8])
        objs[name] = obj
    for o in objs.values():
        o.hide_render = True
    if bad:
        raise SystemExit(f"OVER LIMIT: {bad}")
    return objs


# ===== Pictures ==================================================================================================

def instance(obj, loc=(0, 0, 0), rz=0.0):
    """Copies of a trophy on the stage: its solid faces, and its glass faces as their own object."""
    made = []
    for glassy in (False, True):
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        uv = bm.loops.layers.uv.active
        drop = []
        for f in bm.faces:
            at = sum((lp[uv].uv for lp in f.loops), Vector((0, 0))) / len(f.loops)
            if common.PALETTE[common.swatch_of_uv(at.x, at.y)][0].startswith("clear_") != glassy:
                drop.append(f)
        bmesh.ops.delete(bm, geom=drop, context="FACES")
        if bm.faces:
            me = bpy.data.meshes.new("glass" if glassy else "solid")
            bm.to_mesh(me)
            for m in obj.data.materials:
                me.materials.append(m)
            o = bpy.data.objects.new(("Beam" if glassy else "inst") + obj.name, me)
            o.location, o.rotation_euler = loc, (0, 0, radians(rz))
            si.STAGE.objects.link(o)
            made.append(o)
        bm.free()
    return made


def setup():
    cam = si.render_setup()
    sc = bpy.context.scene
    sc.display.shading.cavity_type = "BOTH"
    sc.world.color = (0.50, 0.53, 0.57)
    sc.view_settings.exposure = 0.15
    sc.render.film_transparent = False
    return cam


def render_to(path, w, h):
    """Render (glass blended over what is behind it) and hand back the pixels, rows from the top."""
    import numpy
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.filepath = str(path)
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)
    img = si.pixels(sc.render.filepath)
    panes = [o for o in si.STAGE.objects if o.name.startswith("Beam")]
    if panes:
        for o in panes:
            o.hide_render = True
        bpy.ops.render.render(write_still=True)
        img = si.pixels(sc.render.filepath) * 0.72 + img * 0.28
        for o in panes:
            o.hide_render = False
    out = img.reshape(h, w, 4)[::-1].copy()
    save(out, path)
    return out


def save(arr, path):
    import numpy
    h, w = arr.shape[:2]
    im = bpy.data.images.new("out", w, h, alpha=True)
    im.pixels.foreach_set(numpy.ascontiguousarray(arr[::-1], dtype=numpy.float32).ravel())
    im.filepath_raw, im.file_format = str(path), "PNG"
    im.save()
    bpy.data.images.remove(im)


def look(cam, objs, az, el, size_w=1, size_h=1, margin=1.08, ortho=False):
    """Aim the camera from azimuth/elevation so that the objects fill the frame."""
    ob, data = cam
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    d = V(sin(radians(az)) * cos(radians(el)), -cos(radians(az)) * cos(radians(el)), sin(radians(el)))
    rot = (-d).to_track_quat("-Z", "Y")
    right, up = rot @ X, rot @ Y
    xs, ys, zs = ([q.dot(a) for q in pts] for a in (right, up, d))
    mx, my, mz = ((max(a) + min(a)) / 2 for a in (xs, ys, zs))
    wx, wy = max(xs) - min(xs), max(ys) - min(ys)
    centre = right * mx + up * my + d * mz
    frame = margin * max(wx, wy * size_w / size_h)
    ob.rotation_euler = rot.to_euler()
    data.shift_x = data.shift_y = 0
    data.sensor_fit = "HORIZONTAL"
    if ortho:
        data.type, data.ortho_scale = "ORTHO", frame
        ob.location = centre + d * 3
    else:
        data.type, data.lens = "PERSP", 180
        ob.location = centre + d * (frame * 180 / 36 + (max(zs) - min(zs)) / 2)


def label(cam, text, w, h):
    """The name as a strip of pixels, dark on the sheet's background."""
    ob, data = cam
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y = text, 1.0, "CENTER", "CENTER"
    cu.offset = 0.018
    t = bpy.data.objects.new("t", cu)
    si.STAGE.objects.link(t)
    sh = bpy.context.scene.display.shading
    sh.light, sh.color_type, sh.single_color, cav = "FLAT", "SINGLE", (0.012, 0.012, 0.016), sh.show_cavity
    sh.show_cavity = False
    data.type, data.ortho_scale = "ORTHO", 9.2
    ob.location, ob.rotation_euler = (0, 0, 10), (0, 0, 0)
    out = render_to(OUT / "_label.png", w, h)
    sh.light, sh.color_type, sh.show_cavity = "STUDIO", "TEXTURE", cav
    bpy.data.objects.remove(t)
    (OUT / "_label.png").unlink()
    return out


def grid(cells, cols):
    import numpy
    rows = [numpy.concatenate(cells[i:i + cols], axis=1) for i in range(0, len(cells), cols)]
    return numpy.concatenate(rows, axis=0)


def slug(name):
    return name.lower().replace(" ", "_")


def pic_singles(cam, objs):
    import numpy
    cells = []
    for name, obj in objs.items():
        si.clear_stage()
        made = instance(obj)
        pair = []
        for tag, az, el in (("34", -35, 18), ("side", -90, 0)):
            look(cam, made, az, el, margin=1.12)
            pair.append(render_to(OUT / f"single_{slug(name)}_{tag}.png", 600, 600))
        cells.append(numpy.concatenate(pair, axis=1))
    save(grid(cells[:6], 1), OUT / "singles_a.png")
    save(grid(cells[6:], 1), OUT / "singles_b.png")


def pic_outline(cam, objs):
    sc = bpy.context.scene
    sh = sc.display.shading
    old = sc.world.color[:], sc.view_settings.exposure
    sc.world.color = (1, 1, 1)
    sc.view_settings.exposure = 0.0
    sh.light, sh.color_type, sh.single_color, sh.show_cavity = "FLAT", "SINGLE", (0, 0, 0), False
    cells = []
    for name, obj in objs.items():
        si.clear_stage()
        made = instance(obj)
        for o in made:                       # a silhouette has no see-through
            o.name = "solid_" + o.name[4:]
        look(cam, made, VIEWS[name][0] if name in ("Grey", "Man in black") else 0, 5, ortho=True, margin=1.15)
        cells.append(render_to(OUT / "_cell.png", 300, 300))
    (OUT / "_cell.png").unlink()
    save(grid(cells, 4), OUT / "outline.png")
    sc.world.color, sc.view_settings.exposure = old
    sh.light, sh.color_type, sh.show_cavity = "STUDIO", "TEXTURE", True


def pic_sheet(cam, objs):
    import numpy
    cells = []
    for name, obj in objs.items():
        si.clear_stage()
        made = instance(obj)
        look(cam, made, *VIEWS[name], margin=1.07)
        pic = render_to(OUT / "_cell.png", 480, 480)
        si.clear_stage()
        cell = numpy.concatenate([pic, label(cam, name, 480, 80)], axis=0)
        cell[:, :2, :3] = 1.0
        cell[:2, :, :3] = 1.0
        cells.append(cell)
    (OUT / "_cell.png").unlink()
    save(grid(cells, 4), OUT / "sheet.png")


def pic_case(cam, objs):
    si.niche_ring("TC_Ring")
    si.base("TC_Base", True)
    si.honor("TC_Honor")
    si.widen(si.neck("TC_Neck1", si.RH), 1.1)
    si.widen(si.tall_center(), si.STACK_R / 0.45)
    bpy.context.view_layer.update()
    for root in si.TEMPLATES.values():
        for o in [root] + list(root.children_recursive):
            o.hide_render = True
    corn, _ = ship_trophies.corn().finish()
    corn.hide_render = True
    every = dict(objs, Corn=corn)
    sc = bpy.context.scene
    sc.view_settings.exposure = 0.6
    sc.display.shading.cavity_type = "WORLD"
    si.clear_stage()
    mine, furniture = [], []

    def piece(name, loc, turn_=None):
        o = si.place(name, loc, 0, turn_)
        furniture.extend([o] + list(o.children_recursive))

    def put_on(name, loc):
        mine.append((name, instance(every[name], loc)))

    def stacked(x, rings, niches, top):
        piece("TC_Base", (x, 0, 0), {"Turntable": 30})
        for k in range(rings):
            z = si.BASE_H + k * si.RH
            o = si.place("TC_Ring", (x, 0, z), 30)
            furniture.extend([o] + list(o.children_recursive))
            for name, az in zip(niches[rings - 1 - k], (-120, -60)):        # rows are listed from the top down
                at_ = si.pol(az, si.slot_radius(6))
                put_on(name, (x + at_.x, at_.y, z + 0.037))
        if rings < 3:
            piece(f"TC_Neck{3 - rings}", (x, 0, si.BASE_H + rings * si.RH))
        zt = si.BASE_H + 3 * si.RH
        piece("TC_Honor", (x, 0, zt))
        put_on(top, (x, 0, zt + 0.072))

    step = 1.12
    stacked(0.0, 3, (("Alarm clock", "Burger"), ("Flamingo", "Globe"), ("Marshmallow", "Rubber duck")), "Grey")
    stacked(step, 2, (("Whole crew home", "Throne"), ("The other sock", "Corn")), "Man in black")
    piece("TC_Base", (2 * step, 0, 0))
    piece("TC_Plinth", (2 * step, 0, si.BASE_H))
    put_on(TALL, (2 * step, 0, si.BASE_H + 0.10))
    check_case(mine, furniture)
    # straight on, from far off and a touch above; the frame is the bounding box of everything
    bpy.context.view_layer.update()
    shown = furniture + [o for _, made in mine for o in made]
    look(cam, [o for o in shown if o.type == "MESH" and not o.hide_render], 0, 4, 2600, 1800, margin=1.025, ortho=True)
    xs, zs = [], []
    inverse = cam[0].matrix_world.copy()
    bpy.context.view_layer.update()
    inverse = cam[0].matrix_world.inverted()
    for o in shown:
        if o.type == "MESH" and not o.hide_render:
            for v in o.data.vertices:
                q = inverse @ (o.matrix_world @ v.co)
                xs.append(q.x)
                zs.append(q.y)
    wide, high = max(xs) - min(xs), max(zs) - min(zs)
    w = 2600
    h = int(round(w * (high + 0.06) / (wide + 0.06)))
    cam[1].ortho_scale = max(wide + 0.06, (high + 0.06) * w / h)
    render_to(OUT / "case.png", w, h)


def _world_tree(o, lift=0.0):
    me = o.data
    pts = [o.matrix_world @ v.co + V(0, 0, lift) for v in me.vertices]
    return BVHTree.FromPolygons(pts, [list(f.vertices) for f in me.polygons])


def check_case(mine, furniture):
    """Nothing a trophy is made of may cross a wall, post, lamp or shelf (each is lifted 1.5 mm off what it stands on)."""
    bpy.context.view_layer.update()
    trees = [(o.name, _world_tree(o)) for o in furniture if o.type == "MESH"]
    hits = 0
    for name, made in mine:
        for o in made:
            tree = _world_tree(o, 0.0015)
            for other, t in trees:
                n = len(tree.overlap(t))
                if n:
                    hits += 1
                    print(f"TOUCH {name} - {other}: {n} face pairs")
    print(f"CASE: {len(mine)} trophies checked against {len(trees)} case parts, {hits} touching")


if __name__ == "__main__":
    if sys.platform == "win32":                                   # below normal priority: other work shares the machine
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    bpy.ops.wm.read_factory_settings(use_empty=True)               # headless only: never run this in a shared Blender
    OUT.mkdir(parents=True, exist_ok=True)
    si.STAGE = bpy.data.collections.new("stage")
    bpy.context.scene.collection.children.link(si.STAGE)
    args = sys.argv[1:]
    built = build_all()
    camera = setup()
    for arg, fn in (("singles", pic_singles), ("outline", pic_outline), ("sheet", pic_sheet), ("case", pic_case)):
        if arg in args:
            fn(camera, built)
