"""The eight balls: basketball, soccer ball, baseball, tennis ball, American football, volleyball, golf ball and bowling ball.

No globe with poles and no strips laid on top: each ball is built so its faces' edges follow the real seam pattern, and a seam is a narrow band of the ball's own
surface in another colour. Run through tools/build_site_assets.py, group "fresh_balls".
"""

import itertools
import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from fresh_lib import Prop

PIECES, piece = lib.registry()


# ===== Helpers ==================================================================================================
def _faces(bm, faces, closed):
    if closed:
        bmesh.ops.recalc_face_normals(bm, faces=faces)


def loft(p, colour, rings, cap=True):
    """Skin consecutive rings (equal point counts), closing both ends when `cap`."""
    bm = p._bm(colour)
    vr = [[bm.verts.new(Vector(pt)) for pt in ring] for ring in rings]
    n = len(vr[0])
    faces = [bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])) for a, b in zip(vr, vr[1:]) for k in range(n)]
    if cap:
        faces += [bm.faces.new(vr[0]), bm.faces.new(vr[-1][::-1])]
    _faces(bm, faces, True)


def frames(path, up=(0, 0, 1)):
    """(point, side, up) at every point of a path: the two axes of its cross-section there, with `up` as near the given direction as it can be."""
    pts = [Vector(pt) for pt in path]
    out = []
    for i, pt in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        ref = Vector(up)
        if abs(d.dot(ref.normalized())) > 0.98:
            ref = Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))
        side = d.cross(ref).normalized()
        out.append((pt, side, side.cross(d).normalized()))
    return out


def ring(point, side, up, hw, hh, n=8, p=2.0, turn=0.5):
    """A cross-section: a superellipse (p = 2 is an ellipse, larger is boxier) hw by hh half-widths; `turn` (in steps) puts a flat underneath."""
    out = []
    for i in range(n):
        a = math.tau * (i + turn) / n
        c, s = math.cos(a), math.sin(a)
        out.append(point + side * (hw * math.copysign(abs(c) ** (2 / p), c)) + up * (hh * math.copysign(abs(s) ** (2 / p), s)))
    return out


def tube(p, colour, path, radii, n=8, pw=2.0, up=(0, 0, 1), cap=True):
    """A tube along a path; radii is one (half-width, half-height) per point, or a single number or pair for all of them."""
    if not isinstance(radii, list):
        radii = [radii] * len(path)
    radii = [r if isinstance(r, tuple) else (r, r) for r in radii]
    loft(p, colour, [ring(pt, s, u, hw, hh, n, pw) for (pt, s, u), (hw, hh) in zip(frames(path, up), radii)], cap)


def exact(p, width, depth, height):
    """Finish a prop at exactly this size (a ball's real diameter, seams included), standing on the floor."""
    def settle(obj):
        lo = [min(v.co[i] for v in obj.data.vertices) for i in range(3)]
        hi = [max(v.co[i] for v in obj.data.vertices) for i in range(3)]
        for v in obj.data.vertices:
            for i, size in enumerate((width, depth, height)):
                v.co[i] = (v.co[i] - (lo[i] + hi[i]) / 2) * size / (hi[i] - lo[i]) + (size / 2 if i == 2 else 0.0)
    p.post = settle


def _basis(direction):
    d = Vector(direction).normalized()
    ref = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    u = d.cross(ref).normalized()
    return d, u, d.cross(u)


def _geodesic(steps):
    """The triangles of a geodesic sphere as unit directions: each face of an icosahedron split `steps` ways."""
    phi = (1 + 5 ** 0.5) / 2
    ico = [Vector(v).normalized() for a in (-1, 1) for b in (-phi, phi) for v in ((0, a, b), (a, b, 0), (b, 0, a))]
    edge = min((ico[0] - w).length for w in ico[1:])
    faces = [(i, j, k) for i in range(12) for j in range(i + 1, 12) for k in range(j + 1, 12)
             if all((ico[a] - ico[b]).length < edge * 1.01 for a, b in ((i, j), (j, k), (i, k)))]
    out = []
    for i, j, k in faces:
        a, b, c = ico[i], ico[j], ico[k]
        def at(u, v, a=a, b=b, c=c):
            return ((a * (steps - u - v) + b * u + c * v) / steps).normalized()
        for u in range(steps):
            for v in range(steps - u):
                out.append([at(u, v), at(u + 1, v), at(u, v + 1)])
                if u + v < steps - 1:
                    out.append([at(u + 1, v), at(u + 1, v + 1), at(u, v + 1)])
    return out


def _face(p, colour, points, centre):
    """A face of a ball from these points, repeated corners dropped, facing out."""
    out = []
    for q in points:
        if not out or (q - out[-1]).length > 1e-6:
            out.append(q)
    if len(out) > 2 and (out[0] - out[-1]).length < 1e-6:
        out.pop()
    if len(out) > 2:
        p.poly(colour, out, away_from=centre)


def _sphere_face(p, colour, directions, radius, centre):
    _face(p, colour, [centre + q * radius for q in directions], centre)


def _bb_oval(th):
    return math.radians(48 + 10 * math.cos(2 * th))                  # wide along the equator, narrow towards the top


def _bb_corner(f, target, sx, sz, sw):
    """A point of one quarter: f runs over the top from the front seam (0) to the back one (1); target(theta) is the angle from the side's middle."""
    rho = 0.8
    for _ in range(10):
        lo = math.asin(min(1.0, sw / math.sin(rho)))
        th = lo + f * (math.pi - 2 * lo)
        rho = target(th)
    return Vector((sx * math.cos(rho), math.sin(rho) * math.cos(th), sz * math.sin(rho) * math.sin(th)))


def _bb_quarter(p, rows, corner, sx, sz, radius, c, steps):
    """The bands of one quarter of the ball, and its share of the equator seam at the front and back."""
    g = [[corner(k / steps, row, sx, sz) for k in range(steps + 1)] for row in rows]
    for n, (a, b) in enumerate(zip(g, g[1:])):
        colour = "black" if n == 3 else "basket_orange"
        for k in range(steps):
            _sphere_face(p, colour, [a[k], a[k + 1], b[k + 1], b[k]], radius, c)


def _bb_equator(p, rows, corner, sx, radius, c):
    for f in (0, 1):                                                 # the equator seam, front and back
        for a, b in zip(rows, rows[1:]):
            _sphere_face(p, "black", [corner(f, a, sx, 1), corner(f, b, sx, 1), corner(f, b, sx, -1), corner(f, a, sx, -1)], radius, c)


@piece("Basketball")
def basketball():
    """Eight orange panels: a seam round the equator, one round the middle from top to bottom, and on each side an oval seam that bows in at the front."""
    p = Prop("GS_Basketball_01")
    R = 0.1225
    c = Vector((0, 0, R))
    w = 0.034                                                        # half a seam, as an angle
    sw, first, last = math.sin(w), w, math.pi / 2 - w
    def corner(f, target, sx, sz):
        return _bb_corner(f, target, sx, sz, sw)
    rows = [lambda th, s=s: first + s * (_bb_oval(th) - w - first) for s in (0, 1 / 3, 2 / 3, 1)]
    rows += [lambda th, s=s: _bb_oval(th) + w + s * (last - _bb_oval(th) - w) for s in (0, 1 / 3, 2 / 3, 1)]
    J = 8
    for sx in (1, -1):
        for sz in (1, -1):
            _bb_quarter(p, rows, corner, sx, sz, R, c, J)
        _bb_equator(p, rows, corner, sx, R, c)
    top = lambda th: last
    for sz in (1, -1):                                               # the seam from top to bottom
        for k in range(J):
            _sphere_face(p, "black", [corner(k / J, top, 1, sz), corner((k + 1) / J, top, 1, sz), corner((k + 1) / J, top, -1, sz),
                                      corner(k / J, top, -1, sz)], R, c)
    for f in (0, 1):
        _sphere_face(p, "black", [corner(f, top, 1, 1), corner(f, top, -1, 1), corner(f, top, -1, -1), corner(f, top, 1, -1)], R, c)
    exact(p, 0.245, 0.245, 0.245)
    return p


def _soccer_panels(ico, near, third):
    """The 12 pentagons and 20 hexagons as (colour, corner keys in order round the panel)."""
    def ordered(keys, axis):
        _, u, v = _basis(axis)
        return sorted(keys, key=lambda k: math.atan2(third(*k).dot(v), third(*k).dot(u)))
    panels = [("black", ordered([(i, j) for j in near[i]], ico[i])) for i in range(12)]
    for i, j, k in itertools.combinations(range(12), 3):
        if j in near[i] and k in near[i] and k in near[j]:
            panels.append(("label_white", ordered([(i, j), (j, i), (j, k), (k, j), (k, i), (i, k)], ico[i] + ico[j] + ico[k])))
    return panels


@piece("Soccerball")
def soccerball():
    """A truncated icosahedron: 12 black pentagons and 20 white hexagons, each slightly domed, with a seam of even width between every two."""
    p = Prop("GS_Soccerball_01")
    R, half = 0.11, 0.021
    c = Vector((0, 0, R))
    phi = (1 + 5 ** 0.5) / 2
    ico = [Vector(v) for a in (-1, 1) for b in (-phi, phi) for v in ((0, a, b), (a, b, 0), (b, 0, a))]
    edge = min((ico[0] - q).length for q in ico[1:])
    near = [[j for j, q in enumerate(ico) if abs((v - q).length - edge) < 1e-4] for v in ico]
    third = lambda i, j: ((ico[i] * 2 + ico[j]) / 3).normalized()
    panels = _soccer_panels(ico, near, third)
    at_corner, along_edge = {}, {}
    for colour, keys in panels:
        middle = sum((third(*k) for k in keys), Vector()).normalized()
        side = (third(*keys[0]) - third(*keys[1])).length
        apothem = side / (2 * math.tan(math.pi / len(keys)))
        ring = [middle.lerp(third(*k), 1 - half / apothem).normalized() for k in keys]
        flat = (sum(ring, Vector()) / len(ring)).length
        dome = flat + 0.6 * (1.0 - flat)                              # a gentle swell, not a point
        for n, key in enumerate(keys):
            m = (n + 1) % len(keys)
            _sphere_face(p, colour, [middle * dome, ring[n], ring[m]], R, c)
            at_corner.setdefault(key, []).append(ring[n])
            along_edge.setdefault(frozenset((key, keys[m])), []).append({key: ring[n], keys[m]: ring[m]})
    for edge_key, (one, two) in along_edge.items():
        a, b = tuple(edge_key)
        _sphere_face(p, "fabric_grey", [one[a], one[b], two[b], two[a]], R, c)
    for pts in at_corner.values():
        _sphere_face(p, "fabric_grey", pts, R, c)
    exact(p, 0.22, 0.22, 0.22)
    return p


def _one_seam(p, radius, leather, seam, halves, per_half, across):
    """A ball of two equal dogbone panels sewn along one continuous curve (a baseball, a tennis ball). `halves(j)` is half the seam's width at sample j."""
    c = Vector((0, 0, radius))
    a, b = 0.7, 0.3
    h = 2 * math.sqrt(a * b)
    step = math.pi / per_half
    def point(t):
        return Vector((a * math.cos(t) + b * math.cos(3 * t), a * math.sin(t) - b * math.sin(3 * t), h * math.sin(2 * t)))
    def edge(j, side):
        t = -math.pi / 4 + step * j
        q = point(t).normalized()
        n = q.cross((point(t + 1e-4) - point(t - 1e-4)).normalized()).normalized()
        return q * math.cos(halves(j)) + n * side * math.sin(halves(j))
    t_top = point(math.pi / 4).normalized()
    north = 1 if t_top.cross(point(math.pi / 4 + 1e-4) - point(math.pi / 4 - 1e-4)).z > 0 else -1
    count = 2 * per_half
    for j in range(count):
        _sphere_face(p, seam, [edge(j, 1), edge(j + 1, 1), edge(j + 1, -1), edge(j, -1)], radius, c)
    rows = [[edge(i, north).slerp(edge(count - i, north), k / across) for k in range(across + 1)] for i in range(per_half + 1)]
    turn = lambda q: Vector((-q.y, q.x, -q.z))                       # the other panel is this one turned over
    for r0, r1 in zip(rows, rows[1:]):
        for k in range(across):
            quad = [r0[k], r0[k + 1], r1[k + 1], r1[k]]
            _sphere_face(p, leather, quad, radius, c)
            _sphere_face(p, leather, [turn(q) for q in quad], radius, c)


def _by_length(point, samples=2000):
    """on_curve(u): the closed curve `point` by its length, starting at one panel's end; also returns the whole length."""
    fine = [point(-math.pi / 4 + math.tau * k / samples) for k in range(samples + 1)]
    run = [0.0]
    for q, r in zip(fine, fine[1:]):
        run.append(run[-1] + (r - q).length)
    length = run[-1]

    def on_curve(u):
        u %= length
        lo, hi = 0, len(run) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            lo, hi = (mid, hi) if run[mid] <= u else (lo, mid)
        f = (u - run[lo]) / (run[hi] - run[lo])
        return fine[lo].slerp(fine[hi], f)
    return on_curve, length


def _panel_strip(p, edge, first, pairs, count, across, radius, c):
    """One dogbone panel between its two stitched edges, running from one of its ends to the other."""
    rows = [[edge[(first + 2 * k) % count].slerp(edge[(first - 2 * k) % count], j / across) for j in range(across + 1)] for k in range(pairs // 2 + 1)]
    for k, (r0, r1) in enumerate(zip(rows, rows[1:])):
        for j in range(1, across - 1):
            _sphere_face(p, "label_white", [r0[j], r0[j + 1], r1[j + 1], r1[j]], radius, c)
        for j0, j1, mid in ((0, 1, edge[(first + 2 * k + 1) % count]), (across, across - 1, edge[(first - 2 * k - 1) % count])):
            _sphere_face(p, "label_white", [r0[j0], mid, r0[j1]], radius, c)
            _sphere_face(p, "label_white", [mid, r1[j0], r1[j1]], radius, c)
            _sphere_face(p, "label_white", [mid, r1[j1], r0[j1]], radius, c)


@piece("Baseball")
def baseball():
    """The two dogbone panels, a thin raised seam along their one curve and pairs of short red stitches slanting across it in a V."""
    p = Prop("GS_Baseball_01")
    R = 0.037
    c = Vector((0, 0, R))
    a, b = 0.7, 0.3
    h = 2 * math.sqrt(a * b)
    def point(t):
        return Vector((a * math.cos(t) + b * math.cos(3 * t), a * math.sin(t) - b * math.sin(3 * t), h * math.sin(2 * t))).normalized()
    on_curve, length = _by_length(point)
    def beside(u, off):
        """The point `off` (an angle, signed) to one side of the curve at length u."""
        q = on_curve(u)
        n = q.cross((on_curve(u + 1e-3) - on_curve(u - 1e-3)).normalized()).normalized()
        return q * math.cos(off) + n * math.sin(off)
    pairs = 32
    step = length / pairs
    seam, reach, wide, slant = 0.034, 0.19, 0.085, 0.1
    inner, outer = [], {1: [], -1: []}
    for k in range(pairs):
        start = k * step - slant                                     # the stitch's foot on the seam, its head `slant` further along
        inner += [start, start + wide]
        for side in (1, -1):
            outer[side] += [beside(start + slant, side * reach), beside(start + slant + wide, side * reach)]
    count = len(inner)
    for i, u in enumerate(inner):
        nxt = inner[(i + 1) % count]
        for side in (1, -1):
            low = [beside(u, side * seam), beside(nxt, side * seam)]
            _face(p, "label_white", [c + low[0] * R, c + low[1] * R, c + on_curve(nxt) * R * 1.022, c + on_curve(u) * R * 1.022], c)
            _sphere_face(p, "cloth_red" if i % 2 == 0 else "label_white", [low[0], low[1], outer[side][(i + 1) % count], outer[side][i]], R, c)
    across = 6
    north = 1 if beside(length / 4, 0.1).z > on_curve(length / 4).z else -1     # at the top of the curve
    for side, first in ((north, 0), (-north, count // 4)):
        _panel_strip(p, outer[side], first, pairs, count, across, R, c)
    exact(p, 0.074, 0.074, 0.074)
    return p


@piece("TennisBall")
def tennis_ball():
    """The same two dogbone panels in felt, joined by the wider pale seam."""
    p = Prop("GS_TennisBall_01")
    _one_seam(p, 0.033, "tennis_yellow", "label_white", lambda j: 0.075, 24, 5)
    exact(p, 0.066, 0.066, 0.066)
    return p


@piece("Football")
def football():
    """An American football on its side: a pointed body of four leather panels, a white stripe near each end and laces seated on the top seam."""
    p = Prop("GS_Football_01")
    L, R, half = 0.28, 0.085, 0.0019
    def rad(x):
        return R * max(0.0, 1 - (2 * x / L) ** 2) ** 0.72
    def at(x, angle):
        r = rad(x)
        return Vector((x, r * math.sin(angle), R + r * math.cos(angle)))
    def angles(x):
        """Round the body at x: four seams of the same width, four faces of panel between each two."""
        gap = min(0.3, half / max(rad(x), 1e-4))
        out = []
        for q in range(4):
            a0 = q * math.pi / 2
            out += [a0 - gap, a0 + gap] + [a0 + gap + (math.pi / 2 - 2 * gap) * k / 4 for k in (1, 2, 3)]
        return out
    xs = (-0.14, -0.128, -0.113, -0.098, -0.08, -0.055, -0.028, 0.0, 0.028, 0.055, 0.08, 0.098, 0.113, 0.128, 0.14)
    for x0, x1 in zip(xs, xs[1:]):
        a, b = angles(x0), angles(x1)
        striped = 0.08 < abs((x0 + x1) / 2) < 0.098
        for k in range(len(a)):
            m = (k + 1) % len(a)
            face = "label_white" if striped else "leather_brown"
            colour = "wood_dark" if k % 5 == 0 else face
            _face(p, colour, [at(x0, a[k]), at(x0, a[m]), at(x1, b[m]), at(x1, b[k])], Vector(((x0 + x1) / 2, 0, R)))
    top = lambda x: 2 * R - (R - rad(x))
    tube(p, "label_white", [(x, 0, top(x) + 0.0006) for x in (-0.058, -0.02, 0.02, 0.058)], (0.0042, 0.0022), n=4)
    for k in range(7):
        x = -0.042 + k * 0.014
        tube(p, "label_white", [(x, -0.019, R + rad(x) * math.cos(0.225)), (x, 0, top(x) + 0.0028), (x, 0.019, R + rad(x) * math.cos(0.225))],
                      (0.0034, 0.0028), n=4)
    exact(p, 0.28, 0.17, 0.176)
    return p


def _volley_end(p, colour, face, strip, us, vs, at, radius, c):
    """The side that meets the next face's strip ends: it takes that face's corners, so the two faces share every point and nothing gapes."""
    edge, inner = strip
    a = b = 0
    while a < len(us) - 1 or b < len(vs) - 1:
        if b == len(vs) - 1 or (a < len(us) - 1 and us[a + 1] <= vs[b + 1]):
            tri = [at(face, edge, us[a]), at(face, edge, us[a + 1]), at(face, inner, vs[b])]
            a += 1
        else:
            tri = [at(face, edge, us[a]), at(face, inner, vs[b + 1]), at(face, inner, vs[b])]
            b += 1
        _sphere_face(p, colour, tri, radius, c)


def _volley_face(p, face, us, vs, at, radius, c):
    """One side of the cube: its three panels side by side, with the seam round each."""
    for i, (u0, u1) in enumerate(zip(us, us[1:])):
        panel = "label_blue" if i in (4, 5) else "paint_yellow"
        colour = "fabric_grey" if i in (0, 3, 6, 9) else panel
        if i in (0, len(us) - 2):
            _volley_end(p, colour, face, (u0, u1) if i == 0 else (u1, u0), us, vs, at, radius, c)
            continue
        for j, (v0, v1) in enumerate(zip(vs, vs[1:])):
            _sphere_face(p, "fabric_grey" if j in (0, len(vs) - 2) else colour,
                         [at(face, u0, v0), at(face, u1, v0), at(face, u1, v1), at(face, u0, v1)], radius, c)


@piece("Volleyball")
def volleyball():
    """A cube blown round: each of the six sides is three parallel panels, and every side lies across its neighbours; a narrow seam round each panel."""
    p = Prop("GS_Volleyball_01")
    R, s = 0.1065, 0.035
    c = Vector((0, 0, R))
    us = (-1, -1 + s, -2 / 3, -1 / 3 - s, -1 / 3 + s, 0, 1 / 3 - s, 1 / 3 + s, 2 / 3, 1 - s, 1)
    vs = (-1, -1 + s, -0.4, 0.4, 1 - s, 1)
    def at(face, a, b):
        axis, sign = face // 2, 1 if face % 2 else -1
        v = [0.0, 0.0, 0.0]
        v[axis] = sign
        v[(axis + 1) % 3] = math.tan(a * math.pi / 4)
        v[(axis + 2) % 3] = math.tan(b * math.pi / 4)
        return Vector(v).normalized()
    for face in range(6):
        _volley_face(p, face, us, vs, at, R, c)
    exact(p, 0.213, 0.213, 0.213)
    return p


@piece("GolfBall")
def golf_ball():
    """A round white ball in even cells (12 pentagons, the rest hexagons): each a ring of the ball's own surface round one shallow dimple."""
    p = Prop("GS_GolfBall_01")
    R = 0.0214
    c = Vector((0, 0, R))
    steps, share, depth = 3, 0.68, 0.04                              # 3 makes 92 cells; the dimple's share of its cell; its depth
    cells = {}                                                     # a dimple's middle -> the corners of its cell
    for tri in _geodesic(steps):
        mid = sum(tri, Vector()).normalized()
        for q in tri:
            cells.setdefault(tuple(round(v, 5) for v in q), []).append(mid)
    for key, corners in cells.items():
        axis, u, v = _basis(key)
        corners.sort(key=lambda q, u=u, v=v: math.atan2(q.dot(v), q.dot(u)))
        size = share * sum(axis.angle(q) for q in corners) / len(corners)
        rim = [axis * math.cos(size) + (q - axis * axis.dot(q)).normalized() * math.sin(size) for q in corners]
        for k in range(len(corners)):
            m = (k + 1) % len(corners)
            _sphere_face(p, "label_white", [corners[k], corners[m], rim[m], rim[k]], R, c)
            _face(p, "label_white", [c + rim[k] * R, c + rim[m] * R, c + axis * R * (1.0 - depth)], c)
    exact(p, 0.043, 0.043, 0.043)
    return p


@piece("BowlingBall")
def bowling_ball():
    """A polished violet ball with three round finger holes, dark inside, on the upper front."""
    p = Prop("GS_BowlingBall_01")
    R, n = 0.108, 12
    c = Vector((0, 0, R))
    holes = [(Vector(d).normalized(), r / R) for d, r in (((-0.25, -0.62, 0.75), 0.016), ((0.25, -0.62, 0.75), 0.016), ((0.0, -0.9, 0.42), 0.018))]
    rims = []
    for d, size in holes:
        _, u, v = _basis(d)
        rims.append([(d * math.cos(size) + (u * math.cos(math.tau * k / n) + v * math.sin(math.tau * k / n)) * math.sin(size)).normalized() for k in range(n)])
    loose = {tuple(round(x, 5) for x in q): q for tri in _geodesic(4) for q in tri}.values()
    points = [q for q in loose if all(q.angle(d) > size * 1.45 for d, size in holes)]
    bm = bmesh.new()                                               # the hull of the points is the ball, each rim the edge of a flat cap
    ring_of = {}
    for group, rim in enumerate([points] + rims):
        for q in rim:
            ring_of[bm.verts.new(q)] = group
    bmesh.ops.convex_hull(bm, input=list(bm.verts))
    for f in bm.faces:
        groups = {ring_of[v] for v in f.verts}
        if len(groups) != 1 or groups == {0}:
            p.poly("alien_violet", [c + v.co * R for v in f.verts], away_from=c)
    bm.free()
    for (d, size), rim in zip(holes, rims):
        top = [c + q * R for q in rim]
        middle = sum(top, Vector()) / n
        floor = [middle.lerp(q, 0.8) - d * 0.014 for q in top]
        p.quads("black", [top, floor], wrap=True, toward=middle)
        p.poly("black", floor, facing=d)
    exact(p, 0.216, 0.216, 0.216)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Sports")
