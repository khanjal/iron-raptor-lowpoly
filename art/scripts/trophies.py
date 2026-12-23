"""The twelve joke trophies for the alien ship's cases (docs/assets/briefs/trophies.md), each on the 14 cm foot of ship_trophies.py, except
the stop sign, which stands on the clod it was pulled up with and is too big for a niche. The rank metal is the `gold` swatch and nothing
else uses it, so bronze, silver and alien are paints (tools/catalog_ship.py).

    runpy.run_path(r"<repo>/art/scripts/trophies.py", run_name="__main__")
"""
import importlib
import random
import sys
from math import cos, sin, radians, pi, tau, sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "scripts"))

import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

import common
import props_lib
import ship_interior_lib as lib
from ship_kit import put, solid
from ship_trophies import foot
importlib.reload(common)
importlib.reload(props_lib)

R = "gold"              # the rank metal: the only swatch the paints repaint
BLACK = "black"
DARK = "metal_dark"
GALV = "metal_galv"
WHITE = "paint_white"
GREY = "alien_grey"
LINEN = "linen"
STICK = "wood_light"
BLUE = "label_blue"
ORANGE = "food_orange"
SHADOW = "shadow"
PINK = "pink"
RED = "label_red"
EMBER = "glow_red"
ENAMEL = "enamel_white"
CRUST = "crust"
YELLOW = "banana_yellow"

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def vec(x, y, z):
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


def _laid(tree, q, out, up):
    """q laid on the surface along -out, lifted `up` off it."""
    hit = tree.ray_cast(q + out * 0.08, -out)[0]
    if hit is None:
        hit = tree.find_nearest(q)[0]
    return hit + out * up


def _facing(bm, points, out):
    """A face of bm through points, turned to look along `out`."""
    f = bm.faces.new([bm.verts.new(q) for q in points])
    f.normal_update()
    if f.normal.dot(out) < 0:
        f.normal_flip()


def mark(p, color, tree, c, out, u, half_u, half_v, n=10, lift=0.0012, pinch=1.0, steps=(0.55, 1.0), crisp=False):
    """A thin mark that follows a surface: an oval (pinch > 1: an almond) round c, ray-laid from the direction `out`, its rim sunk."""
    c, out = Vector(c), Vector(out).normalized()
    u = Vector(u)
    u = (u - out * u.dot(out)).normalized()
    v = out.cross(u)
    rows = []
    for f, up in [(f, lift) for f in steps[:-1]] + [(1.0, lift if crisp else -0.0003)]:
        row = []
        for k in range(n):
            sn = sin(tau * k / n)
            across = half_v * f * abs(sn) ** pinch * (1 if sn >= 0 else -1)
            row.append(_laid(tree, c + u * (half_u * f * cos(tau * k / n)) + v * across, out, up))
        rows.append(row)
    if crisp:           # the rim stays up and drops straight down, so the facets under it cannot fray the outline
        rows.append([_laid(tree, q, out, -0.0006) for q in rows[-1]])
    mid = _laid(tree, c, out, lift)
    bm = p._bm(color)
    for k in range(n):
        j = (k + 1) % n
        _facing(bm, (mid, rows[0][k], rows[0][j]), out)
        for a, b in zip(rows, rows[1:]):
            # the rim's wall stands along `out`, so it is turned away from the middle instead
            away = (a[k] + a[j]) / 2 - mid if crisp and b is rows[-1] else out
            _facing(bm, (a[k], b[k], b[j]), away)
            _facing(bm, (a[k], b[j], a[j]), away)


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

# the folded wing seen from the side (x, z) and the three slots between its long feathers
WING = ((-0.036, 0.214), (-0.022, 0.226), (0.000, 0.229), (0.022, 0.225), (0.044, 0.222), (0.072, 0.228), (0.056, 0.212),
        (0.038, 0.195), (0.018, 0.184), (-0.004, 0.181), (-0.024, 0.189), (-0.034, 0.200))
FEATHERS = (((-0.006, 0.2150), (0.020, 0.2135), (0.052, 0.2185), (0.020, 0.2095)),
            ((-0.010, 0.2035), (0.014, 0.2015), (0.040, 0.2055), (0.014, 0.1975)),
            ((-0.012, 0.1920), (0.006, 0.1905), (0.026, 0.1935), (0.006, 0.1870)))


def _wing(p, tree, s):
    """The wing as one skin on the flank (s = side): a clean edge all round, the feather slots a colour of the same skin."""
    points = list(WING)
    edges = [(i, (i + 1) % len(WING)) for i in range(len(WING))]
    for loop in FEATHERS:
        first = len(points)
        points += loop
        edges += [(first + i, first + (i + 1) % len(loop)) for i in range(len(loop))]
    for x, z in ((col * 0.016 - 0.024, row * 0.014 + 0.186) for col in range(6) for row in range(4)):
        if _in_poly(x, z, WING) and not any(_in_poly(x, z, f) for f in FEATHERS):
            points.append((x, z))
    verts, _, faces = delaunay_2d_cdt([Vector(q) for q in points], edges, [list(range(len(WING)))], 1, 1e-6)[:3]
    out = vec(0, s, 0)
    for tri in faces:
        x, z = (sum(verts[i][k] for i in tri) / 3 for k in (0, 1))
        color = "fabric_red" if any(_in_poly(x, z, f) for f in FEATHERS) else "fabric_pink"
        _facing(p._bm(color), [_laid(tree, vec(verts[i].x, 0, verts[i].y), out, 0.0026) for i in tri], out)
    for a, b in zip(WING, WING[1:] + WING[:1]):
        top = [_laid(tree, vec(x, 0, z), out, 0.0026) for x, z in (a, b)]
        low = [_laid(tree, vec(x, 0, z), out, -0.0006) for x, z in (b, a)]
        rim = vec((a[0] + b[0]) / 2 - 0.012, 0, (a[1] + b[1]) / 2 - 0.205)
        _facing(p._bm("fabric_pink"), top + low, rim.normalized() + out * 0.3)


def flamingo():
    p = props_lib.Prop("SF_TrophyFlamingo_01")
    foot(p)
    for x, y in ((-0.006, -0.015), (0.026, 0.015)):
        tube(p, R, [(x, y, 0.028, 0.0042), (x, y, 0.175, 0.0042)], n=6)
    # egg body along X, tail drawn up to a point at the back
    stations = ((-0.066, 0.206, 0.008, 0.009), (-0.055, 0.204, 0.025, 0.028), (-0.034, 0.199, 0.036, 0.042), (-0.006, 0.197, 0.041, 0.047),
                (0.022, 0.198, 0.037, 0.043), (0.046, 0.205, 0.028, 0.032), (0.066, 0.216, 0.018, 0.021), (0.084, 0.232, 0.009, 0.010),
                (0.103, 0.252, 0.001, 0.0012))
    tree = body(p, PINK, [ring((x, 0, z), Y, Z, a, b, 14) for x, z, a, b in stations])
    for s in (-1, 1):
        _wing(p, tree, s)
    neck = [(-0.040, 0, 0.208, 0.020), (-0.076, 0, 0.217, 0.015), (-0.093, 0, 0.244, 0.0115), (-0.080, 0, 0.272, 0.0102),
            (-0.052, 0, 0.294, 0.0098), (-0.043, 0, 0.320, 0.0098), (-0.056, 0, 0.339, 0.0105), (-0.076, 0, 0.339, 0.012)]
    tube(p, PINK, spline(neck, 2), n=8)
    head = ellipsoid(p, PINK, (-0.075, 0, 0.337), 0.022, 0.018, 0.018, n=10, rings=5)
    for s in (-1, 1):
        mark(p, BLACK, head, (-0.080, 0, 0.343), (0, s, 0), X, 0.0045, 0.0045, n=6)
    # the bent beak: out, then straight down
    tube(p, "horn_cream", spline([(-0.088, 0, 0.336, 0.0115), (-0.107, 0, 0.332, 0.0105), (-0.118, 0, 0.320, 0.0095)], 2), n=8)
    tube(p, BLACK, spline([(-0.117, 0, 0.322, 0.0097), (-0.122, 0, 0.306, 0.0072), (-0.119, 0, 0.288, 0.0012)], 2), n=8)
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
        lo = vec(0.082 * cos(a), 0.082 * sin(a), 0.043)
        hi = vec(-0.034 * cos(a) - 0.007 * sin(a), -0.034 * sin(a) + 0.007 * cos(a), 0.128)
        axis = (hi - lo).normalized()
        tube(p, lambda c, n, axis=axis: STICK if abs(n.dot(axis)) > 0.9 else "log", [(*lo, 0.0130), (*hi, 0.0110)], n=8)
    _flame(p, "glow_amber", (0.000, 0.004, 0.036), (-0.008, 0.000, 0.208), 0.036, (0.018, 0, 0))
    _flame(p, EMBER, (-0.024, 0.008, 0.038), (-0.070, 0.006, 0.142), 0.028, (-0.012, 0, 0))
    _flame(p, EMBER, (0.024, 0.008, 0.038), (0.060, 0.010, 0.150), 0.028, (0.014, 0, 0))
    _flame(p, "straw", (0.000, -0.018, 0.036), (0.012, -0.026, 0.120), 0.022, (-0.012, -0.004, 0))
    # the stick: from the edge of the foot, leaning over the fire
    end = vec(-0.022, -0.030, 0.272)
    tube(p, "wood_dark", [(0.064, -0.020, 0.028, 0.0070), (0.070, -0.034, 0.120, 0.0062), (0.038, -0.033, 0.210, 0.0055),
                          (*end, 0.0048)], n=6)
    tube(p, "wood_dark", [(0.069, -0.033, 0.114, 0.0050), (0.098, -0.030, 0.158, 0.0014)], n=6)
    axis = (vec(-0.022, -0.030, 0.272) - vec(0.038, -0.033, 0.210)).normalized()
    mid = end + axis * 0.020
    u = axis.orthogonal().normalized()
    prof = ((-0.041, 0.020), (-0.036, 0.032), (-0.024, 0.036), (0.000, 0.0375), (0.024, 0.036), (0.036, 0.032), (0.041, 0.020))

    def toast(_, n):
        if n.z < -0.72:
            return "rust"
        if n.z < -0.25:
            return CRUST
        return "dough" if n.z < 0.15 else LINEN
    body(p, toast, [ring(mid + axis * t, u, axis.cross(u), r, r, 12) for t, r in prof])
    return p


# ===== 3 Burger ==================================================================================================

def _cheese(p):
    """A square slice: flat out to where the patty has curved away, its four corners bent down from a straight hinge."""
    half, cut, z, t = 0.092, 0.052, 0.1035, 0.00175
    spin = turn(38)
    flat_part = [(half, -cut), (half, cut), (cut, half), (-cut, half), (-half, cut), (-half, -cut), (-cut, -half), (cut, -half)]
    put(p, solid([[spin @ vec(x, y, z + dz) for x, y in flat_part] for dz in (-t, t)]), "paint_yellow")
    for k in range(4):
        hinge = spin @ turn(90 * k)
        flap = ((half, cut, z), (cut, half, z), (0.087, 0.087, 0.078))
        put(p, solid([[hinge @ vec(x, y, h + dz) for x, y, h in flap] for dz in (-t, t)]), "paint_yellow")


def burger():
    p = props_lib.Prop("SF_TrophyBurger_01")
    foot(p)
    zloft(p, R, [(0.028, 0.060, 0.060), (0.038, 0.105, 0.105), (0.047, 0.112, 0.112), (0.043, 0.094, 0.094)], n=12)
    zloft(p, CRUST, [(0.040, 0.072, 0.072), (0.055, 0.093, 0.093), (0.070, 0.086, 0.086)], n=12)
    # wavy lettuce
    n = 20
    rows = []
    for rad, z, wave in ((0.060, 0.071, 0.0), (0.088, 0.074, 0.004), (0.108, 0.070, 0.011)):
        rows.append([lib.pol(k * 360 / n, rad * (1 + (wave * 6) * (0.5 if k % 2 else -0.4) * (1 if k % 6 < 3 else 0.4)),
                             z + wave * sin(k * tau * 5 / n)) for k in range(n)])
    p.quads("corn_leaf", rows, thick=0.004, wrap=True, facing=(0, 0, 1))
    zloft(p, "dark_brown", [(0.070, 0.082, 0.082), (0.077, 0.096, 0.096), (0.093, 0.098, 0.098), (0.101, 0.084, 0.084)], n=12)
    _cheese(p)
    zloft(p, RED, [(0.103, 0.082, 0.082, 0.006, -0.004), (0.112, 0.095, 0.095, 0.006, -0.004),
                           (0.122, 0.078, 0.078, 0.006, -0.004)], n=12)
    dome = zloft(p, CRUST, [(0.119, 0.074, 0.074), (0.123, 0.095, 0.095), (0.137, 0.099, 0.099), (0.158, 0.090, 0.090),
                              (0.176, 0.071, 0.071), (0.188, 0.046, 0.046), (0.195, 0.016, 0.016)], n=14)
    for az, el in ((-90, 62), (-55, 40), (-125, 42), (-20, 55), (-160, 55), (-50, 72), (-130, 72)):
        d = vec(cos(radians(el)) * cos(radians(az)), cos(radians(el)) * sin(radians(az)), sin(radians(el)))
        hit, _, _, _ = dome.ray_cast(vec(0, 0, 0.130) + d * 0.3, -d)
        mark(p, "cream", dome, hit, d, (cos(radians(az * 3)), sin(radians(az * 3)), 0.3), 0.0076, 0.0048, n=5, lift=0.0016)
    # the pick and the alien flag
    tube(p, STICK, [(0, 0, 0.185, 0.0028), (0, 0, 0.318, 0.0028)], n=4)
    flat(p, "alien_green", [(0.0015, 0.314), (0.064, 0.303), (0.050, 0.290), (0.064, 0.275), (0.0015, 0.266)], -0.0014, 0.0014)
    flat(p, BLACK, [(0.012, 0.296), (0.019, 0.286), (0.028, 0.284), (0.023, 0.294)], -0.0024, 0.0024)
    flat(p, BLACK, [(0.033, 0.284), (0.042, 0.286), (0.049, 0.296), (0.038, 0.294)], -0.0024, 0.0024)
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
    ((-45, 60), (-21, 70), (-25, 76), (-58, 76), (-52, 68)),
    ((114, -22), (122, -17), (131, -11), (142, -11), (153, -27), (149, -38), (135, -34), (116, -35)),          # Australia
    ((167, -46), (173, -35), (178, -38), (171, -47)),                                                          # New Zealand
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


ICE = 79                # the latitude of the north cap's edge


def _coast_loops():
    """The land outlines with no edge longer than 24 degrees, so that the coasts bend with the ball."""
    loops = []
    for poly in LAND:
        loop = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            n = max(1, int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) / 24) + 1)
            loop += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
        loops.append(loop)
    return loops


def _ball_grid(loops):
    """Points of longitude and latitude all over the ball, keeping clear of the coasts."""
    coast = [q for loop in loops for q in loop]
    grid = []
    for lat, step in ((-90, 30), (-72, 30), (-52, 24), (-32, 20), (-12, 20), (8, 20), (28, 20), (48, 24), (68, 30), (ICE, 45), (90, 45)):
        lons = [-180 + i * step for i in range(int(360 / step) + 1)]
        lons[-1] = 180
        grid += [(x, lat) for x in lons if abs(x) == 180 or abs(lat) == 90 or all(abs(x - a) >= 6 or abs(lat - b) >= 6 for a, b in coast)]
    return grid


def _ground(x, y):
    if y < -70 or y > ICE:
        return WHITE
    return "apple_green" if any(_in_poly(x, y, poly) for poly in LAND) else BLUE


def _ball_map(p, c, radius, tilt):
    """The globe's own faces coloured: a triangulation in longitude and latitude that follows the coasts."""
    lean = Matrix.Rotation(radians(tilt), 3, "Y")

    def world(v):
        lo, la = radians(v.x - 12), radians(v.y)
        return c + lean @ (vec(cos(la) * sin(lo), -cos(la) * cos(lo), sin(la)) * radius)
    loops = _coast_loops()
    cap = [(lon, ICE) for lon in range(-180, 181, 45)] + [(180, 90), (-180, 90)]      # its edge is kept as it is
    for tri in _cdt(_ball_grid(loops), loops + [cap]):
        pts = [world(v) for v in tri]
        if (pts[1] - pts[0]).cross(pts[2] - pts[0]).length < 1e-8:
            continue
        color = _ground(sum(v.x for v in tri) / 3, sum(v.y for v in tri) / 3)
        _facing(p._bm(color), pts, pts[0] - c)


def globe():
    p = props_lib.Prop("SF_TrophyGlobe_01")
    foot(p)
    c, r, tilt = vec(0, 0, 0.205), 0.087, 23
    _ball_map(p, c, r, tilt)
    u = vec(sin(radians(tilt)), 0, cos(radians(tilt)))
    v = vec(cos(radians(tilt)), 0, -sin(radians(tilt)))
    arm = [(*(c + (u * cos(radians(t)) + v * sin(radians(t))) * 0.101), 0.0065, 0.0050) for t in range(0, 181, 15)]
    tube(p, R, arm, n=6)
    for s in (1, -1):
        tube(p, R, [(*(c + u * s * 0.083), 0.0055), (*(c + u * s * 0.103), 0.0055)], n=8)
        ellipsoid(p, R, c + u * s * 0.103, 0.0095, 0.0095, 0.0095, n=8, rings=3)
    zloft(p, R, [(0.028, 0.040, 0.040), (0.040, 0.036, 0.036), (0.052, 0.012, 0.012), (0.085, 0.009, 0.009), (0.107, 0.012, 0.012)], n=10)
    d = vec(-0.42, -0.34, 0.84).normalized()
    a, b = c + d * 0.080, c + d * 0.150
    tube(p, DARK, [(*a, 0.0024), (*b, 0.0024)], n=5)
    ellipsoid(p, DARK, b, 0.0045, 0.0045, 0.0045, n=6, rings=2)
    back = (b - a).normalized()
    foot_of = b - back * 0.040
    cloth = [b - back * 0.004, b - back * 0.010 + vec(-0.050, 0, -0.004), foot_of]
    body(p, "alien_green", [[q + vec(0, s, 0) for q in cloth] for s in (-0.0015, 0.0015)])
    return p


# ===== 5 Alarm clock =============================================================================================

def _circle(c, y, r, n=16):
    return ring(c + vec(0, y, 0), X, Z, r, r, n, pi / 2)


def _hoop_solid(p, color, rows):
    """A closed ring of section `rows` (loops of equal length)."""
    bm = bmesh.new()
    vs = [[bm.verts.new(q) for q in row] for row in rows]
    n = len(vs[0])
    for a, b in zip(vs, vs[1:] + vs[:1]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    put(p, bm, color)


def _dial(p, c, y):
    """The face: its twelve marks are faces of the dial itself."""
    angs, hot = [], []
    for h in range(12):
        half = 4.2 if h % 3 == 0 else 2.6
        angs += [h * 30 - half, h * 30 + half]
        hot += [True, False]

    def at(a, r):
        return c + vec(sin(radians(a)) * r, y, cos(radians(a)) * r)
    for i, a in enumerate(angs):
        b = angs[(i + 1) % len(angs)]
        for r0, r1, color in ((0.0, 0.052, ENAMEL), (0.052, 0.069, BLACK if hot[i] else ENAMEL), (0.069, 0.078, ENAMEL)):
            pts = [at(a, r1), at(b, r1)] + ([at(b, r0), at(a, r0)] if r0 else [c + vec(0, y, 0)])
            p.poly(color, pts, facing=(0, -1, 0))


def _hand(p, c, a, length, w, y0):
    d = vec(sin(radians(a)), 0, cos(radians(a)))
    s = vec(d.z, 0, -d.x)
    pts = [c - d * 0.010 + s * w, c + d * length * 0.8 + s * w * 0.8, c + d * length, c + d * length * 0.8 - s * w * 0.8,
           c - d * 0.010 - s * w]
    flat(p, BLACK, [(q.x, q.z) for q in pts], y0, -0.0322)


def _bells(p, c):
    for s in (-1, 1):
        d = vec(s * sin(radians(37)), 0, cos(radians(37)))
        base = c + d * 0.104
        m = Matrix.Translation(base) @ Matrix.Rotation(radians(s * 37), 4, "Y")
        zloft(p, R, [(-0.008, 0.038, 0.038), (-0.002, 0.040, 0.040), (0.012, 0.034, 0.034), (0.024, 0.022, 0.022), (0.029, 0.006, 0.006)],
              n=10, at=m)
        tube(p, DARK, [(*(c + d * 0.078), 0.0045), (*(base + d * 0.034), 0.0045)], n=6)
        ellipsoid(p, DARK, base + d * 0.036, 0.007, 0.007, 0.007, n=6, rings=1)
        tube(p, DARK, [(s * 0.048, 0, 0.104, 0.009), (s * 0.058, 0, 0.029, 0.0055)], n=6)
    # handle over the bells and the hammer between them
    tube(p, DARK, spline([(-0.069, 0.016, 0.269, 0.0042), (-0.048, 0.016, 0.306, 0.0042), (0, 0.016, 0.320, 0.0042),
                          (0.048, 0.016, 0.306, 0.0042), (0.069, 0.016, 0.269, 0.0042)], 2), n=6)
    tube(p, DARK, [(0, 0, 0.244, 0.0042), (0, 0, 0.280, 0.0042)], n=6)
    ellipsoid(p, DARK, (0, 0, 0.283), 0.014, 0.010, 0.010, n=6, rings=2)


def clock():
    p = props_lib.Prop("SF_TrophyClock_01")
    foot(p)
    c = vec(0, 0, 0.162)
    body(p, RED, [_circle(c, y, r) for y, r in ((-0.028, 0.083), (-0.018, 0.088), (0.022, 0.088), (0.036, 0.074), (0.040, 0.050))])
    # the rim: a closed ring standing proud of the face
    _hoop_solid(p, R, [_circle(c, y, r) for y, r in ((-0.027, 0.075), (-0.042, 0.078), (-0.037, 0.090), (-0.022, 0.087))])
    _dial(p, c, -0.033)
    _hand(p, c, 176, 0.043, 0.0060, -0.0370)       # just before six
    _hand(p, c, -30, 0.064, 0.0042, -0.0390)       # five to
    ellipsoid(p, BLACK, c + vec(0, -0.0375, 0), 0.007, 0.004, 0.007, n=6, rings=2)
    _bells(p, c)
    return p


# ===== 6 Man in black ============================================================================================

CHEST = ((0.027, 0.066, 0.038), (0.048, 0.080, 0.045), (0.085, 0.085, 0.047), (0.104, 0.074, 0.042), (0.118, 0.052, 0.034),
         (0.128, 0.030, 0.028))


def _front(z):
    """How far forward the chest reaches at height z."""
    for (z0, _, b0), (z1, _, b1) in zip(CHEST, CHEST[1:]):
        if z0 <= z <= z1:
            return -(b0 + (b1 - b0) * (z - z0) / (z1 - z0))
    return -0.028


def _panel(p, color, rows, lift):
    """A piece of clothing laid on the front of the chest, from rows of (z, left x, right x)."""
    grid = [[vec(x0 + (x1 - x0) * i, _front(z) - lift, z) for i in range(2)] for z, x0, x1 in rows]
    p.quads(color, grid, thick=lift + 0.0015, facing=(0, -1, 0))


def _clothes(p):
    zloft(p, BLACK, CHEST, n=12, pw=0.85)
    zs = (0.052, 0.085, 0.104, 0.116, 0.126)
    _panel(p, WHITE, [(z, -w, w) for z, w in zip(zs, (0.003, 0.022, 0.029, 0.028, 0.022))], 0.0035)
    _panel(p, BLACK, [(0.056, -0.002, 0.002), (0.070, -0.010, 0.010), (0.104, -0.006, 0.006), (0.116, -0.008, 0.008)], 0.0075)
    for s in (-1, 1):
        rows = [(z, min(s * a, s * b), max(s * a, s * b)) for z, a, b in
                ((0.052, 0.003, 0.010), (0.085, 0.020, 0.038), (0.104, 0.028, 0.050), (0.110, 0.029, 0.039), (0.116, 0.028, 0.038))]
        _panel(p, "office_dark", rows, 0.0058)


def _face(p):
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
            d = vec(sin(radians(a)), -cos(radians(a)), 0)
            hit = head.ray_cast(vec(0, 0, z) + d * 0.2, -d)[0]
            row.append(hit + d * 0.0062)
        rows.append(row)
    p.quads(BLACK, rows, thick=0.0055, away_from=(0, 0, 0.21))
    for a in (-42, -30):      # one glint
        d = vec(sin(radians(a)), -cos(radians(a)), 0)
        hit = head.ray_cast(vec(0, 0, 0.21) + d * 0.2, -d)[0]
        q = hit + d * 0.0064
        side = vec(cos(radians(a)), sin(radians(a)), 0)
        p.poly("glass", [q + side * 0.001 + vec(0, 0, -0.009), q + side * 0.006 + vec(0, 0, -0.009), q + side * 0.010 + vec(0, 0, 0.011),
                         q + side * 0.005 + vec(0, 0, 0.011)], facing=d)


def _fedora(p):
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
            row.append(tip @ vec(x, y, dz + up))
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
    body(p, lambda c, nn: BLACK if (tip.inverted() @ c).z < 0.018 else "grey_suit", crown)


def agent():
    p = props_lib.Prop("SF_TrophyAgent_01")
    foot(p)
    _clothes(p)
    _face(p)
    _fedora(p)
    return p


# ===== 7 Whole crew home =========================================================================================

def _grey_eye(p, tree, c, s, scale, n=8, lift=0.0014):
    """One slanted eye on a grey head whose face looks toward -Y; s = side."""
    d = vec(s * 0.45, -1, 0).normalized()
    mark(p, BLACK, tree, c, d, (s * 1.0, 0.0, 0.62), 0.028 * scale, 0.0145 * scale, n=n, lift=lift, pinch=1.25, crisp=True)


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
        ellipsoid(p, "glow_amber" if k % 2 else EMBER, (0.126 * cos(a), 0.126 * sin(a), 0.1665), 0.0115, 0.0115, 0.0115, n=4, rings=1)
    for a in (-30, 90, 210):        # three short splayed legs
        d = vec(cos(radians(a)), sin(radians(a)), 0)
        knee, end = d * 0.052 + vec(0, 0, 0.150), d * 0.100 + vec(0, 0, 0.106)
        tube(p, DARK, [(*knee, 0.0065), (*end, 0.0050)], n=4)
        zloft(p, DARK, [(0.099, 0.014, 0.014, end.x, end.y), (0.109, 0.009, 0.009, end.x, end.y)], n=4)
    base_z = 0.184
    heads = ((-0.030, -0.026, 0.022, -20, 0.80), (0.030, -0.026, 0.022, -10, 0.80), (-0.019, 0.008, 0.054, -20, 0.80),
             (0.019, 0.008, 0.054, -10, 0.80))
    for x, y, up, yaw, k in heads:
        z = base_z + up
        m = Matrix.Translation((x, y, z)) @ turn(yaw)
        sec = ((-0.023, 0.004, 0.004), (-0.012, 0.014, 0.013), (0.005, 0.021, 0.019), (0.018, 0.017, 0.016), (0.025, 0.007, 0.007))
        tree = zloft(p, GREY, [(sz * k, a * k, b * k) for sz, a, b in sec], n=7, at=m)
        for s in (-1, 1):
            d = m.to_3x3() @ vec(s * 0.42, -1, 0).normalized()
            mark(p, BLACK, tree, m @ vec(s * 0.0095 * k, -0.018 * k, 0.001), d, m.to_3x3() @ vec(s, 0, 0.6), 0.0100 * k, 0.0060 * k,
                 n=5, pinch=1.2, lift=0.0018)
        tube(p, GREY, [(x, y, base_z - 0.004, 0.0075), (x, y, z - 0.015, 0.0055)], n=5)
    # the bubble: a half ellipsoid, round all the way up
    n = 12
    dome = [[lib.pol(i * 360 / n, 0.065 * cos(t), base_z + 0.085 * sin(t)) for i in range(n)]
            for t in (radians(d) for d in (0, 28, 52, 72))]
    p.quads("clear_glass", dome, wrap=True, away_from=(0, 0, base_z))
    for i in range(n):
        p.poly("clear_glass", [dome[-1][i], dome[-1][(i + 1) % n], (0, 0, base_z + 0.085)], away_from=(0, 0, base_z))
    lib.hoop(p, DARK, 0.060, 0.071, 0.182, 0.189, 9)
    return p


# ===== 8 Grey ====================================================================================================

def _star(p, tree, c, size):
    """A thin five-pointed badge bent over the front of the crown (a ridge runs down its middle), its edge sunk into the felt."""
    def laid(k, up):
        r = size if k % 2 == 0 else size * 0.43
        return _laid(tree, c + vec(r * sin(k * pi / 5), 0, r * cos(k * pi / 5)), -Y, up)
    bm = p._bm(R)
    mid = _laid(tree, c, -Y, 0.0022)
    for k in range(10):
        a, b = laid(k, 0.0022), laid(k + 1, 0.0022)
        _facing(bm, (mid, a, b), -Y)
        _facing(bm, (a, b, laid(k + 1, -0.0006), laid(k, -0.0006)), (a + b) / 2 - mid)


def grey():
    p = props_lib.Prop("SF_TrophyGrey_01")
    foot(p)
    zloft(p, R, [(0.027, 0.046, 0.028), (0.044, 0.062, 0.036, 0, -0.004), (0.060, 0.076, 0.033, 0, -0.002), (0.071, 0.069, 0.028),
                 (0.084, 0.041, 0.022), (0.096, 0.015, 0.015)], n=10, pw=0.9)
    zloft(p, GREY, [(0.085, 0.016, 0.016), (0.110, 0.012, 0.012), (0.148, 0.014, 0.014)], n=8)
    head = zloft(p, GREY, [(0.123, 0.007, 0.007, 0, -0.012), (0.131, 0.018, 0.018, 0, -0.010), (0.147, 0.027, 0.028, 0, -0.007),
                                   (0.168, 0.040, 0.040, 0, -0.003), (0.192, 0.058, 0.053), (0.216, 0.070, 0.062), (0.240, 0.072, 0.064),
                                   (0.262, 0.064, 0.058), (0.280, 0.044, 0.042), (0.290, 0.018, 0.018)], n=14)
    for s in (-1, 1):
        _grey_eye(p, head, (s * 0.030, -0.06, 0.196), s, 1.08, n=12, lift=0.0026)
        mark(p, WHITE, head, (s * 0.020, -0.06, 0.205), (s * 0.4, -1, 0), X, 0.0042, 0.0042, n=6, lift=0.0044, steps=(1.0,))
        mark(p, SHADOW, head, (s * 0.0045, -0.06, 0.160), (0, -1, 0), (s, 0, 1), 0.0028, 0.0016, n=6, steps=(1.0,))
    mark(p, SHADOW, head, (0, -0.05, 0.144), (0, -1, 0), X, 0.011, 0.0018, n=8)
    # cowboy hat: the brim rolled up at both sides, a creased crown
    n = 16
    tip = Matrix.Translation((0, 0, 0.262)) @ Matrix.Rotation(radians(-3), 4, "X")
    brim = []
    for f in (0.0, 0.55, 1.0):
        row = []
        for k in range(n):
            a = tau * k / n - pi / 2
            x = cos(a) * (0.062 + 0.050 * f)
            y = sin(a) * (0.060 + 0.064 * f)
            up = 0.042 * abs(cos(a)) ** 2.5 * f ** 2 - 0.012 * abs(sin(a)) ** 3 * f
            row.append(tip @ vec(x * (1 - 0.06 * f * f * abs(cos(a))), y, up))
        brim.append(row)
    p.quads("hat_brown", brim, thick=0.005, wrap=True, facing=(0, 0, 1))
    crown = []
    for z, a, b, crease in ((-0.006, 0.068, 0.064, 0), (0.018, 0.061, 0.060, 0), (0.046, 0.050, 0.055, 0), (0.072, 0.047, 0.052, 0),
                            (0.084, 0.036, 0.041, 0.006), (0.078, 0.018, 0.026, 0.008)):
        row = []
        for q in ring((0, 0, z), X, Y, a, b, 14, -pi / 2):
            if abs(q.x) < 0.02:
                q.z -= crease * 1.6
            row.append(tip @ q)
        crown.append(row)
    felt = body(p, lambda c, nn: "dark_brown" if (tip.inverted() @ c).z < 0.018 else "hat_brown", crown)
    _star(p, felt, vec(0, -0.07, 0.303), 0.022)
    return p


# ===== 9 Duck ====================================================================================================

def duck():
    p = props_lib.Prop("SF_TrophyDuck_01")
    foot(p)
    stations = ((-0.078, 0.092, 0.020, 0.026), (-0.064, 0.090, 0.047, 0.050), (-0.035, 0.086, 0.065, 0.058), (0.000, 0.085, 0.070, 0.057),
                (0.036, 0.087, 0.062, 0.052), (0.064, 0.096, 0.045, 0.040), (0.086, 0.113, 0.027, 0.028), (0.104, 0.138, 0.013, 0.015),
                (0.114, 0.160, 0.002, 0.002))
    body(p, YELLOW, [ring((x, 0, z), Y, Z, a, b, 12, 0, 0.92) for x, z, a, b in stations])
    zloft(p, YELLOW, [(0.115, 0.038, 0.038, -0.036, 0), (0.160, 0.031, 0.031, -0.046, 0)], n=10)
    head = ellipsoid(p, YELLOW, (-0.048, 0, 0.195), 0.052, 0.050, 0.050, n=12, rings=7)
    for s in (-1, 1):
        d = vec(-0.55, s, 0.18).normalized()
        at_ = vec(-0.048, 0, 0.195) + d * 0.051
        mark(p, BLACK, head, at_, d, X, 0.0085, 0.0100, n=8, lift=0.0018)
        mark(p, WHITE, head, at_ + vec(-0.002, 0, 0.004), d, X, 0.0028, 0.0028, n=6, lift=0.0032)
        wing = [(-0.028, s * 0.064, 0.096, 0.004), (0.004, s * 0.067, 0.092, 0.011, 0.028), (0.040, s * 0.058, 0.096, 0.008, 0.018),
                (0.070, s * 0.040, 0.116, 0.002)]
        tube(p, "paint_yellow", spline(wing, 2), n=6, side=Y)
    bill = [(-0.088, 0, 0.186, 0.028, 0.013), (-0.106, 0, 0.183, 0.030, 0.008), (-0.124, 0, 0.183, 0.026, 0.006),
            (-0.138, 0, 0.188, 0.012, 0.004)]
    tube(p, ORANGE, bill, n=8)
    tube(p, ORANGE, [(-0.086, 0, 0.172, 0.020, 0.008), (-0.108, 0, 0.171, 0.019, 0.005), (-0.122, 0, 0.172, 0.009, 0.003)], n=5)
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
    tube(p, GALV, [(-0.056, 0.046, 0.244, 0.0065), (-0.056, 0.030, 0.244, 0.0065)], n=8, side=Z)
    tube(p, GALV, [(-0.056, 0.031, 0.244, 0.0055), (-0.092, 0.028, 0.236, 0.0065)], n=8, side=Z)
    turned(p, 40)
    return p


# ===== 11 The other sock =========================================================================================

# the sock flat against the air, seen from the front (x, z): cuff at the top, foot pointing away from the pole, toe drooping
SOCK = ((-0.071, 0.300), (-0.072, 0.275), (-0.072, 0.252), (-0.072, 0.230), (-0.072, 0.208), (-0.072, 0.186), (-0.073, 0.172),
        (-0.078, 0.162), (-0.090, 0.149), (-0.105, 0.143), (-0.112, 0.141), (-0.128, 0.134), (-0.135, 0.124), (-0.133, 0.114),
        (-0.124, 0.108), (-0.112, 0.108), (-0.105, 0.110), (-0.090, 0.114), (-0.075, 0.119), (-0.060, 0.122), (-0.048, 0.125),
        (-0.034, 0.128), (-0.023, 0.133), (-0.017, 0.143), (-0.017, 0.155), (-0.020, 0.166), (-0.025, 0.176), (-0.026, 0.186),
        (-0.026, 0.208), (-0.026, 0.230), (-0.026, 0.252), (-0.026, 0.275), (-0.027, 0.300))
HEEL = ((-0.034, 0.128), (-0.040, 0.138), (-0.043, 0.151), (-0.038, 0.164), (-0.025, 0.176))       # the curve that cuts the heel off
# the stripe edges: pairs of outline points joined across the sock (cuff, the leg's bands, then the foot's and the toe's)
SEAMS = (((-0.072, 0.275), (-0.026, 0.275)), ((-0.072, 0.252), (-0.026, 0.252)), ((-0.072, 0.230), (-0.026, 0.230)),
         ((-0.072, 0.208), (-0.026, 0.208)), ((-0.072, 0.186), (-0.026, 0.186)), ((-0.060, 0.122), (-0.072, 0.186)),
         ((-0.075, 0.119), (-0.078, 0.162)), ((-0.090, 0.114), (-0.090, 0.149)), ((-0.105, 0.110), (-0.105, 0.143)),
         ((-0.112, 0.108), (-0.112, 0.141)))
HEEL_AREA = HEEL + ((-0.010, 0.177), (-0.010, 0.120), (-0.034, 0.120))
THICK = 0.0115          # half the sock's depth


def _sock_color(x, z):
    if _in_poly(x, z, HEEL_AREA) or z > 0.275 or (x < -0.112 and z < 0.142):
        return ORANGE
    if z > 0.186:
        return BLUE if 0.230 < z < 0.252 or 0.186 < z < 0.208 else LINEN
    front = x + 0.012 * (z - 0.12) / 0.066 if x > -0.075 else x
    return BLUE if -0.075 < front < -0.0615 or -0.105 < x < -0.090 else LINEN


def _sock_shape(p):
    """A flat, soft sock: two striped faces and a rounded edge all round."""
    points = [Vector(q) for q in SOCK] + [Vector(q) for q in HEEL[1:-1]]
    n = len(SOCK)
    first = SOCK.index(HEEL[0])
    chain = [first] + list(range(n, len(points))) + [SOCK.index(HEEL[-1])]
    edges = [(i, (i + 1) % n) for i in range(n)] + list(zip(chain, chain[1:]))
    edges += [(SOCK.index(a), SOCK.index(b)) for a, b in SEAMS]
    verts, _, faces = delaunay_2d_cdt(points, edges, [list(range(n))], 1, 1e-6)[:3]
    for tri in faces:
        pts = [verts[i] for i in tri]
        color = _sock_color(sum(v.x for v in pts) / 3, sum(v.y for v in pts) / 3)
        for y in (-THICK, THICK):
            _facing(p._bm(color), [vec(v.x, y, v.y) for v in pts], vec(0, y, 0))
    outline = [Vector((x, 0, z)) for x, z in SOCK]
    for i, a in enumerate(outline):
        b = outline[(i + 1) % n]
        along = (b - a).normalized()
        out = vec(-along.z, 0, along.x)       # the outline runs anticlockwise seen from the front
        if out.dot((a + b) / 2 - vec(-0.048, 0, 0.190)) < 0 and i != n - 1:
            out = -out
        mid = (a + b) / 2 - out * 0.004
        bm = p._bm(_sock_color(mid.x, mid.z))
        lip_a, lip_b = a + _bulge(outline, i), b + _bulge(outline, (i + 1) % n)
        for y in (-THICK, THICK):
            _facing(bm, [a + vec(0, y, 0), b + vec(0, y, 0), lip_b, lip_a], _bulge(outline, i) + vec(0, y, 0))


def _bulge(outline, i):
    """How far the rounded edge stands out from outline point i."""
    a, q, b = outline[i - 1], outline[i], outline[(i + 1) % len(outline)]
    e0, e1 = (q - a).normalized(), (b - q).normalized()
    n0, n1 = vec(e0.z, 0, -e0.x), vec(e1.z, 0, -e1.x)
    n = (n0 + n1).normalized()
    return n * 0.0035 * SPIN


SPIN = 1.0 if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(SOCK, SOCK[1:] + SOCK[:1])) > 0 else -1.0


def _peg(p, x, gap):
    """A wooden clothes peg astride the bar, its two legs `gap` either side of the middle at the bottom."""
    for s in (-1, 1):
        leg = [(x, s * gap, 0.286, 0.0062, 0.0035), (x, s * 0.0078, 0.332, 0.0062, 0.0035), (x, s * 0.0125, 0.354, 0.0055, 0.0030)]
        tube(p, STICK, leg, n=6, side=X)
    tube(p, GALV, [(x, -0.0120, 0.3265, 0.0032), (x, 0.0120, 0.3265, 0.0032)], n=6, side=X)


def sock():
    p = props_lib.Prop("SF_TrophySock_01")
    foot(p)
    # a washing-line post: a slim pole with its bar, a knob on every end
    tube(p, R, [(0, 0, 0.028, 0.0070), (0, 0, 0.336, 0.0055)], n=8)
    tube(p, R, [(-0.105, 0, 0.334, 0.0052), (0.105, 0, 0.334, 0.0052)], n=8, side=Y)
    for x, z in ((-0.107, 0.334), (0.107, 0.334), (0.0, 0.340)):
        ellipsoid(p, R, (x, 0, z), 0.0085, 0.0085, 0.0085, n=8, rings=3)
    zloft(p, R, [(0.028, 0.016, 0.016), (0.046, 0.008, 0.008)], n=8)
    _sock_shape(p)
    _peg(p, -0.049, THICK + 0.0030)         # holding the cuff
    _peg(p, 0.062, 0.0040)                  # and the empty one, where the partner should be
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


CZ = 0.748             # the sign's middle


def _octagon(r):
    return [(r * cos(pi / 8 + k * pi / 4), CZ + r * sin(pi / 8 + k * pi / 4)) for k in range(8)]


def _is_white(x, z, ring_in, ring_out, letters):
    if _in_poly(x, z, ring_out) and not _in_poly(x, z, ring_in):
        return True
    return any(_in_poly(x, z, a) and not (hole and _in_poly(x, z, hole)) for a, hole in letters)


def _plate(p):
    rc = 0.250 / cos(pi / 8)
    outer, ri, ro = _octagon(rc), _octagon(rc - 0.030), _octagon(rc - 0.012)
    letters = _letters(CZ)
    loops = [outer, ri, ro] + [loop for pair in letters for loop in pair if loop]
    y0, y1 = -0.006, 0.006
    for tri in _cdt([], loops):
        x, z = (sum(v[k] for v in tri) / 3 for k in (0, 1))
        if _in_poly(x, z, outer):
            p.poly(WHITE if _is_white(x, z, ri, ro, letters) else RED, [(v.x, y0, v.y) for v in tri], facing=(0, -1, 0))
    p.poly(GALV, [(x, y1, z) for x, z in outer], facing=(0, 1, 0))
    for a, b in zip(outer, outer[1:] + outer[:1]):
        p.poly(WHITE, [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], away_from=(0, 0, CZ))
    for z in (CZ + 0.180, CZ - 0.180):
        tube(p, R, [(0, -0.013, z, 0.014), (0, -0.003, z, 0.014)], n=8, side=X)


def _post(p):
    """The post behind the plate, a little bent, with its row of holes."""
    y = 0.018
    points = [(0.030, 0.075), (0.006, 0.300), (0.000, 0.520), (0.000, 0.860)]
    section = ((-0.022, -0.0125), (0.022, -0.0125), (0.022, 0.0125), (-0.022, 0.0125))
    for (xa, za), (xb, zb) in zip(points, points[1:]):
        body(p, GALV, [[vec(x + dx, y + dy, z) for dx, dy in section] for x, z in ((xa, za - 0.004), (xb, zb + 0.004))])
        k = za + 0.035
        while k < min(zb, 0.49):
            x = xa + (xb - xa) * (k - za) / (zb - za)
            flat(p, BLACK, [(x + 0.0090 * cos(i * tau / 6), k + 0.0090 * sin(i * tau / 6)) for i in range(6)], y - 0.0137, y - 0.0115)
            k += 0.070


def _clod(p):
    """The torn-out lump of earth with turf on top; returns a ray tree of it."""
    # seeded modelling variation, not security
    rng = random.Random(5)  # NOSONAR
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
    tree = BVHTree.FromBMesh(bm)
    put(p, bm, lambda c, n: "grass" if c.z > 0.083 and n.z > 0.55 else "dirt")
    return tree


def _growth(p, top):
    """Tufts of grass on the clod, roots trailing to the floor and two stones."""
    for i in range(7):
        a, r = i * 2.4, 0.035 + 0.070 * ((i * 7) % 11) / 11
        x, y = 0.022 + r * cos(a), 0.008 + r * sin(a) * 0.82
        hit = top.ray_cast(vec(x, y, 0.4), vec(0, 0, -1))[0]
        if hit is not None:
            tip = vec(x + 0.018 * cos(a), y + 0.018 * sin(a), hit.z + 0.028 + 0.012 * (i % 3))
            tube(p, "leaf_dark" if i % 3 == 0 else "grass", [(x, y, hit.z - 0.006, 0.0075, 0.003), (*tip, 0.0007)], n=4)
    o = vec(0.022, 0.008, 0)
    for a, reach in ((200, 0.145), (235, 0.138), (305, 0.142), (345, 0.142), (90, 0.135)):
        d = vec(cos(radians(a)), sin(radians(a)), 0)
        root = [(*(o + d * 0.085 + vec(0, 0, 0.040)), 0.0085), (*(o + d * 0.118 + vec(0, 0, 0.032)), 0.0060),
                (*(o + d * reach + vec(0, 0, 0.004)), 0.0022)]
        tube(p, "bark", spline(root, 2), n=4, side=Z)
    for x, y in ((-0.085, -0.075), (0.130, -0.060)):
        ellipsoid(p, "rock", (x, y, 0.020), 0.022, 0.020, 0.020, n=7, rings=2)


def stop():
    p = props_lib.Prop("SF_TrophyStop_01")
    _plate(p)
    _post(p)
    _growth(p, _clod(p))
    lib.hoop(p, R, 0.096, 0.134, 0.028, 0.042, 14, 0.0, (0.022, 0.008))
    return p


BUILDERS = (flamingo, marshmallow, burger, globe, clock, agent, crew, grey, duck, throne, sock, stop)


def run():
    for build in BUILDERS:
        prop = build()
        obj, coll = prop.finish()
        print(common.stats(obj))
        common.export_fbx(coll, f"Assets/Art/Global/SciFi/{prop.name}.fbx")


if __name__ == "__main__":
    run()
