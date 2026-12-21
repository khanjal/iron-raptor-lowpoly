"""A from-scratch second take on the insects and arachnids, to compare with the committed ones (insects.py stays as it is).

    python art/scripts/fresh_insects.py [ladybug,bee,...]        # writes out/fresh/<id>.glb (and out/fresh/meta)

The committed rig code is reused (insect_anim.build_armature/key_clips): same ids, bone names, clip names and paint swatches. Every shape is new.
Units are millimetres, front is -Y, up is +Z; each model is scaled at the end to the committed model's real length or width.

The idea: one closed, tapered, faceted surface per body part, with colours painted on whole faces so they end on edges (bands, stripes, wing borders),
tubes that taper through their joints instead of boxes, and the recognisable thing of each animal pushed: eyes, waist, pincers, hind legs, wings.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import insect_anim as anim
insects = anim.insects
turn = anim.turn

REPO = Path(__file__).resolve().parents[2]
V = Vector


# ----------------------------------------------------------------------------------------------------------------------
# Shapes
# ----------------------------------------------------------------------------------------------------------------------
def solid(p, faces):
    """faces: [(colour, [points])] of one closed surface. Points that coincide are welded, normals turned outwards, then each face goes to its colour."""
    bm = bmesh.new()
    verts, names, made = {}, [], []
    for colour, pts in faces:
        vs = []
        for q in pts:
            key = tuple(round(c, 4) for c in q)
            if key not in verts:
                verts[key] = bm.verts.new(q)
            if verts[key] not in vs:
                vs.append(verts[key])
        if len(vs) < 3 or bm.faces.get(vs):
            continue
        made.append(bm.faces.new(vs))
        names.append(colour)
    bmesh.ops.recalc_face_normals(bm, faces=made)
    for f, colour in zip(made, names):
        out = p._bm(colour)
        out.faces.new([out.verts.new(v.co) for v in f.verts])
    bm.free()


def loft(p, colour, rings):
    """A surface through cross-sections of equal size (a ring of one point is a tip). colour: a name, or f(segment, side) -> name."""
    pick = colour if callable(colour) else (lambda i, j: colour)
    n = max(len(r) for r in rings)
    faces = []
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for j in range(n):
            k = (j + 1) % n
            quad = [a[j % len(a)], a[k % len(a)], b[k % len(b)], b[j % len(b)]]
            faces.append((pick(i, j), quad))
    for end, seg in ((rings[0], 0), (rings[-1], len(rings) - 2)):
        if len(end) > 2:
            faces.append((pick(seg, 0), list(end)))
    solid(p, faces)


def ring(y, z, rx, up, down=None, n=8, phase=0.5, x=0.0):
    """A cross-section at y: side 0 starts on top; phase 0.5 puts a flat face on top, 0 a ridge."""
    if rx <= 0:
        return [V((x, y, z))]
    down = up if down is None else down
    out = []
    for j in range(n):
        t = 2 * pi * (j + phase) / n
        c = cos(t)
        out.append(V((x + rx * sin(t), y, z + (up if c > 0 else down) * c)))
    return out


def ball(p, colour, c, r, n=6, rings=2, tilt=0.0):
    cx, cy, cz = c
    rx, ry, rz = r
    out = []
    for k in range(rings + 2):
        phi = pi * k / (rings + 1)
        s = sin(phi) if 0 < k <= rings else 0.0
        out.append(ring(cy - ry * cos(phi), cz - tilt * cos(phi), rx * s, rz * s, n=n, x=cx))
    loft(p, colour, out)


def tube(p, colour, pts, radii, n=4):
    """A tapering limb through pts; radius 0 ends in a point. colour: a name or a list, one per segment."""
    pts = [V(q) for q in pts]
    rings = []
    side = None
    for i, q in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if side is None:
            side = d.orthogonal().normalized()
        side = (side - d * side.dot(d)).normalized()
        up = d.cross(side)
        r = radii[i]
        rings.append([q] if r <= 0 else [q + (side * cos(2 * pi * j / n) + up * sin(2 * pi * j / n)) * r for j in range(n)])
    loft(p, (lambda i, j: colour[i]) if isinstance(colour, list) else colour, rings)


def plate(p, outline, fill, rim=None, thick=0.25, inset=0.8, spots=()):
    """A thin wing or flap: outline points (3D), a rim band of colour `rim` and the inside in `fill`. inset is the inside's share of the outline."""
    out = [V(q) for q in outline]
    mid = sum(out, V()) / len(out)
    inner = [mid + (q - mid) * inset for q in out]
    drop = V((0, 0, thick))
    faces = []
    n = len(out)
    for dz in (V(), -drop):
        if rim:
            faces.append((fill, [q + dz for q in inner]))
            for i in range(n):
                k = (i + 1) % n
                faces.append((rim[i] if isinstance(rim, list) else rim, [out[i] + dz, out[k] + dz, inner[k] + dz, inner[i] + dz]))
        else:
            faces.append((fill, [q + dz for q in out]))
    for i in range(n):
        k = (i + 1) % n
        faces.append((rim[i] if isinstance(rim, list) else (rim or fill), [out[i], out[k], out[k] - drop, out[i] - drop]))
    solid(p, faces)


def dot(p, colour, c, normal, r, n=6, rise=0.12):
    """A low cone of colour sitting on a surface at c: its rim is sunk, its middle raised, so it never shares a plane with what it marks."""
    nv = V(normal).normalized()
    a = nv.orthogonal().normalized()
    b = nv.cross(a)
    c = V(c)
    rim = [c + (a * cos(2 * pi * j / n) + b * sin(2 * pi * j / n)) * r - nv * 0.22 for j in range(n)]
    top = [c + (a * cos(2 * pi * j / n) + b * sin(2 * pi * j / n)) * r * 0.8 + nv * rise for j in range(n)]
    faces = [(colour, [rim[j], rim[(j + 1) % n], top[(j + 1) % n], top[j]]) for j in range(n)]
    solid(p, faces + [(colour, top)])


def S(p, role, pivot):
    return insects.moving(p, role, pivot)


def LR(s):
    return "L" if s > 0 else "R"


# ----------------------------------------------------------------------------------------------------------------------
# The models
# ----------------------------------------------------------------------------------------------------------------------
def ladybug(p):
    """A glossy high dome with four fat spots a side, a black front with two big white cheeks, six little splayed feet."""
    def elytron(s):
        def half(y, w, h):
            angles = (0, 25, 52, 90)
            top = [V((s * w * cos(radians(a)), y, 1.4 + h * sin(radians(a)) ** 0.85)) for a in angles]
            return top + [V((s * 0.02, y, 1.4))]
        st = [(-2.5, 2.7, 2.3), (-1.2, 3.8, 3.3), (0.7, 4.15, 3.7), (2.6, 3.5, 3.1), (3.9, 2.2, 1.9)]
        rings = [half(*a) for a in st] + [[V((s * 0.02, 4.75, 1.5))]]
        with S(p, f"Elytron_{LR(s)}", (s * 0.3, -2.4, 4.0)):
            loft(p, "cloth_red", rings)
            # spots on the facets: centre of the facet between two stations and two angles
            for i, j, r in ((1, 1, 1.25), (3, 0, 0.95), (3, 2, 0.95)):
                q = [rings[i][j], rings[i][j + 1], rings[i + 1][j + 1], rings[i + 1][j]]
                c = sum(q, V()) / 4
                nv = (q[2] - q[0]).cross(q[3] - q[1])
                if nv.dot(c - V((0, 0.7, 1.4))) < 0:
                    nv = -nv
                dot(p, "black", c, nv, r, n=6, rise=0.16)
    for s in (-1, 1):
        elytron(s)
    # the body under the covers, dark, seen when they open
    loft(p, "black", [ring(-2.7, 1.5, 2.3, 1.1, 0.9), ring(-0.5, 1.5, 3.2, 1.3, 1.0), ring(2.2, 1.5, 2.8, 1.1, 0.9), ring(4.1, 1.5, 0, 0)])
    # the scutellum: the seventh spot on the suture
    ball(p, "black", (0, -2.0, 3.75), (1.0, 1.05, 0.7), n=6, rings=1)
    pron = [ring(-4.3, 2.0, 1.6, 1.3, 0.7, n=6), ring(-3.3, 2.2, 2.7, 2.1, 0.85, n=6), ring(-2.1, 2.15, 2.7, 2.0, 0.8, n=6)]
    loft(p, "black", pron)
    loft(p, "black", [ring(-5.9, 1.95, 0.9, 0.6, n=6), ring(-5.0, 2.15, 1.7, 1.15, n=6), ring(-4.0, 1.95, 1.4, 0.9, n=6)])
    for s in (-1, 1):
        dot(p, "paint_white", (s * 1.75, -3.8, 3.3), (s * 0.55, -0.55, 0.62), 0.9, rise=0.1)
        ball(p, "rubber", (s * 1.3, -5.3, 2.6), (0.6, 0.65, 0.65), n=6, rings=1)
        dot(p, "paint_white", (s * 1.5, -5.85, 2.85), (s * 0.3, -1, 0.3), 0.2, n=4, rise=0.06)
        with S(p, f"WingH_{LR(s)}", (s * 0.7, -1.4, 3.0)):
            plate(p, [(s * x, y, 2.95) for x, y in ((0.4, -1.6), (2.0, -0.8), (2.5, 1.6), (1.4, 3.3), (0.4, 3.1))], "clear_glass", thick=0.1)
        with S(p, f"Antenna_{LR(s)}", (s * 0.6, -5.1, 2.4)):
            tube(p, "black", [(s * 0.6, -5.0, 2.4), (s * 1.25, -5.9, 2.85), (s * 1.65, -6.35, 2.9)], [0.16, 0.14, 0.14], n=3)
            ball(p, "black", (s * 1.75, -6.5, 2.9), (0.36, 0.36, 0.3), n=5, rings=1)
        for i, (y, fx, fy) in enumerate(((-2.5, 4.4, -4.4), (-0.6, 5.2, -0.5), (1.5, 4.6, 3.6))):
            hip = V((s * 1.8, y, 1.0))
            with S(p, f"Leg_{LR(s)}{i}", hip):
                knee = V((s * (fx * 0.3 + 2.4), (y + fy) / 2, 1.45))
                tube(p, "black", [hip, knee, (s * fx, fy, 0.22), (s * (fx + 0.55), fy + (fy - y) * 0.18, 0.2)], [0.42, 0.32, 0.22, 0.14], n=4)


def honeybee(p):
    """A golden furry ball of a thorax, a fat striped teardrop with a sting, two big almond eyes, short glassy wings with a dark leading edge."""
    # thorax: golden, with a darker saddle
    loft(p, lambda i, j: "straw" if i in (0, 3) else "golden",
         [ring(-3.0, 6.0, 1.3, 1.3, n=6), ring(-2.0, 6.25, 2.6, 2.5, 2.0, n=6), ring(-0.3, 6.35, 2.95, 2.8, 2.1, n=6), ring(0.9, 6.2, 2.35, 2.2, 1.7, n=6), ring(1.6, 5.9, 0.9, 0.9, n=6)])
    cols = ["golden", "golden", "black", "golden", "black", "golden", "black"]
    st = [(1.3, 5.7, 0.9, 0.9), (2.0, 5.5, 2.2, 2.0), (3.0, 5.35, 3.4, 2.9), (3.9, 5.2, 3.65, 3.05), (4.9, 5.0, 3.4, 2.85), (5.9, 4.75, 2.75, 2.3), (7.0, 4.4, 1.45, 1.3)]
    loft(p, lambda i, j: cols[i], [ring(y, z, w, h, n=7) for y, z, w, h in st] + [ring(7.9, 4.0, 0, 0)])
    tube(p, "black", [(0, 7.6, 4.15), (0, 8.6, 3.8)], [0.3, 0], n=4)
    # head: flat triangle face, eyes wrapping its sides
    loft(p, lambda i, j: "golden" if i < 2 and j in (0, 5) else "black", [ring(-5.6, 4.9, 0.8, 0.9, 0.9, n=6), ring(-4.7, 5.5, 2.2, 2.0, 2.2, n=6), ring(-3.3, 5.8, 2.1, 1.9, 1.6, n=6), ring(-2.6, 5.9, 0.8, 0.8, n=6)])
    for s in (-1, 1):
        ball(p, "rubber", (s * 2.05, -4.55, 5.7), (1.1, 1.25, 1.95), n=6, rings=2)
        dot(p, "paint_white", (s * 2.55, -5.45, 6.55), (s * 0.6, -0.7, 0.4), 0.42, n=4, rise=0.08)
        with S(p, f"Antenna_{LR(s)}", (s * 0.55, -4.9, 6.6)):
            tube(p, "black", [(s * 0.55, -4.75, 6.5), (s * 1.2, -5.9, 8.4), (s * 2.0, -7.7, 8.0)], [0.2, 0.18, 0.2], n=3)
        for i, (y0, fx, fy) in enumerate(((-2.0, 3.6, -4.2), (-0.5, 4.8, -0.2), (0.8, 4.4, 4.0))):
            hip = (s * 1.3, y0, 4.8)
            tube(p, "black", [hip, (s * (fx * 0.72), y0 + (fy - y0) * 0.35, 3.9), (s * (fx * 0.85), y0 + (fy - y0) * 0.75, 1.6), (s * fx, fy, 0.25)],
                 [0.55, 0.42, 0.46 if i == 2 else 0.28, 0.2], n=4)
        with S(p, f"WingF_{LR(s)}", (s * 1.2, -0.9, 8.85)):
            pts = [(1.1, -1.2), (4.0, -2.0), (7.6, -1.4), (8.9, 0.3), (7.9, 1.5), (4.6, 1.2), (1.4, 0.0)]
            plate(p, [(s * x, y, 8.9 + x * 0.12) for x, y in pts], "clear_glass", ["black", "black", "black"] + ["clear_glass"] * 4, thick=0.18, inset=0.82)
        with S(p, f"WingH_{LR(s)}", (s * 1.2, 0.5, 8.5)):
            pts = [(1.1, 0.3), (4.0, 1.45), (6.2, 2.5), (5.6, 3.7), (3.2, 3.2), (1.3, 1.3)]
            plate(p, [(s * x, y, 8.45 + x * 0.1) for x, y in pts], "clear_glass", thick=0.14)


def butterfly(p):
    """Two big wings a side with a thick black margin dotted white and black veins running to the body; a slim furry body and long clubbed antennae."""
    loft(p, lambda i, j: "black" if i % 2 else "wood_grey", [ring(1.0, 3.2, 1.3, 1.3, n=5), ring(3.5, 3.1, 1.75, 1.6, n=6), ring(6.0, 3.0, 1.6, 1.5, n=6),
                                                            ring(8.5, 2.9, 1.35, 1.25, n=6), ring(11.0, 2.9, 0.8, 0.8, n=6), ring(13.0, 2.9, 0, 0)])
    loft(p, "black", [ring(-8.0, 3.4, 1.0, 1.0), ring(-6.0, 3.6, 2.4, 2.4), ring(-2.0, 3.6, 2.7, 2.6), ring(1.2, 3.3, 1.2, 1.2)])
    loft(p, "black", [ring(-11.6, 3.4, 0.9, 0.9), ring(-10.0, 3.6, 2.0, 1.8), ring(-8.3, 3.5, 1.5, 1.4), ring(-7.2, 3.4, 0.7, 0.7)])
    lift = 0.44
    for s in (-1, 1):
        ball(p, "rubber", (s * 1.7, -10.3, 4.4), (1.35, 1.4, 1.4), n=5, rings=1)
        with S(p, f"Antenna_{LR(s)}", (s * 0.6, -10.6, 4.8)):
            tube(p, "black", [(s * 0.6, -10.4, 4.5), (s * 5.0, -19.0, 9.0), (s * 7.2, -22.6, 10.0), (s * 8.4, -24.6, 10.0)], [0.4, 0.34, 1.05, 0], n=4)
        for y in (-6.0, -3.0):
            tube(p, "black", [(s * 1.5, y, 2.2), (s * 3.6, y - 1.5, 1.7), (s * 4.6, y - 2.0, 0.3)], [0.6, 0.45, 0.3], n=3)

        def W(x, y, lo=0.0):
            return (s * x, y, 3.6 + lo + lift * max(0.0, x - 1.5))
        with S(p, f"Wing_{LR(s)}", (s * 1.5, -4.0, 3.6)):
            fore = [(1.4, -7.0), (13, -20.0), (37, -27.0), (43.5, -23.0), (38, -7.0), (20, -2.2), (1.4, -2.6)]
            plate(p, [W(x, y) for x, y in fore], "wing_blue", ["black"] * 7, thick=0.7, inset=0.73)
            hind = [(1.4, -2.0), (22, -0.5), (33.5, 9.0), (28, 19.5), (18, 23.0), (1.4, 4.0)]
            plate(p, [W(x, y, -0.15) for x, y in hind], "wing_blue", ["black"] * 6, thick=0.7, inset=0.72)
            up = V((-lift * s, 0, 1)).normalized()
            for x, y in ((38.3, -23.6), (38.8, -16.2), (35.2, -8.6)):
                dot(p, "paint_white", V(W(x, y)), up, 1.75, n=5, rise=0.16)
            for x, y in ((29.3, 8.0), (25.8, 17.0), (17.8, 19.2)):
                dot(p, "paint_white", V(W(x, y, -0.15)), up, 1.6, n=5, rise=0.16)
            for (x, y), (x1, y1), lo in (((31, -17), (2, -5.0), 0.0), ((22, 10), (2, 0.0), -0.15)):
                a, b = V(W(x1, y1, lo)), V(W(x, y, lo))
                side = (b - a).cross(up).normalized() * 0.8
                e = up * 0.14
                solid_pts = [a + side + e, a - side + e, b - side * 0.25 + e, b + side * 0.25 + e]
                low = [q - up * 0.4 for q in solid_pts]
                loft(p, "black", [solid_pts, low])


def ant(p):
    """Three hard beads on a thread: a big square head with pincers and elbowed feelers, a humped thorax, a pointed gaster, long stilted legs."""
    M, R = "black", "rust_dark"
    loft(p, lambda i, j: R if i == 1 else M, [ring(2.2, 3.4, 0, 0), ring(2.9, 3.55, 1.25, 1.2), ring(3.7, 3.7, 1.95, 1.85), ring(5.4, 3.65, 2.1, 1.95),
                                              ring(7.0, 3.3, 1.35, 1.3), ring(8.1, 3.0, 0, 0)])
    loft(p, R, [ring(1.3, 3.0, 0.3, 0.3, n=6), ring(2.0, 3.55, 0.6, 0.85, 0.5, n=6), ring(2.55, 3.3, 0.4, 0.4, n=6)])
    loft(p, R, [ring(-2.8, 3.3, 0.6, 0.6), ring(-2.0, 3.55, 1.15, 1.15), ring(-0.6, 3.4, 0.85, 0.85), ring(0.5, 3.35, 1.0, 1.1), ring(1.6, 3.0, 0.45, 0.45)])
    loft(p, M, [ring(-6.0, 3.3, 0.9, 0.55), ring(-5.2, 3.6, 1.65, 1.2, 1.0), ring(-3.6, 3.85, 1.9, 1.45, 1.15), ring(-2.8, 3.7, 1.35, 1.1, 0.9), ring(-2.4, 3.5, 0, 0)])
    for s in (-1, 1):
        ball(p, "rubber", (s * 1.55, -4.55, 4.2), (0.65, 0.85, 0.75), n=6, rings=1)
        dot(p, "wood_grey", (s * 1.95, -5.05, 4.5), (s, -0.6, 0.45), 0.2, n=4, rise=0.08)
        tube(p, R, [(s * 0.75, -5.7, 3.0), (s * 1.3, -7.0, 2.85), (s * 0.25, -7.65, 2.85)], [0.38, 0.28, 0], n=4)
        with S(p, f"Antenna_{LR(s)}", (s * 0.6, -5.35, 4.3)):
            tube(p, R, [(s * 0.6, -5.2, 4.2), (s * 2.6, -5.9, 6.2), (s * 3.2, -8.5, 4.9)], [0.26, 0.3, 0.24], n=4)
        for i, (y0, kx, ky, fx, fy) in enumerate(((-1.9, 3.6, -3.2, 4.4, -5.8), (-0.6, 3.9, -0.4, 5.3, -0.5), (0.7, 4.0, 3.2, 5.0, 6.8))):
            hip = (s * 0.55, y0, 2.9)
            with S(p, f"Leg_{LR(s)}{i}", hip):
                tube(p, R, [hip, (s * kx, ky, 4.3), (s * (kx + fx) / 2, (ky + fy) / 2, 1.7), (s * fx, fy, 0.22), (s * (fx + 0.6), fy + (fy - y0) * 0.14, 0.17)],
                     [0.42, 0.4, 0.27, 0.21, 0.13], n=3)


def dragonfly(p):
    """Goggle eyes that meet on top, a humped thorax with pale side stripes, a long needle of a tail in alternating bands, four long flat wings."""
    loft(p, "tile_green", [ring(-9.8, 6.4, 1.6, 1.5, n=6), ring(-7.8, 6.8, 3.0, 2.9, 2.5, n=6), ring(-3.6, 7.0, 3.3, 3.3, 2.6, n=6), ring(0.2, 6.6, 2.5, 2.4, 2.0, n=6), ring(2.4, 6.3, 1.2, 1.2, n=6)])
    for s in (-1, 1):
        for y0, y1 in ((-7.2, -5.2), (-3.6, -1.4)):
            tube(p, "black", [(s * 2.6, y0, 8.2), (s * 3.2, y1, 5.6)], [0.42, 0.42], n=4)
    cols = ["trailer_teal", "black"] * 3
    ys = [2.0, 9.0, 11.6, 20.0, 22.6, 30.5, 34.0]
    ws = [1.5, 1.2, 1.15, 1.1, 1.2, 1.85, 0.7]
    loft(p, lambda i, j: cols[i], [ring(y, 6.3 - 0.02 * y, w, w, n=4) for y, w in zip(ys, ws)])
    for s in (-1, 1):
        tube(p, "black", [(s * 0.4, 33.6, 5.6), (s * 1.3, 36.6, 5.6)], [0.35, 0], n=3)
    loft(p, "black", [ring(-13.8, 6.2, 1.2, 1.0), ring(-12.2, 6.4, 2.0, 1.8), ring(-9.4, 6.5, 1.6, 1.5)])
    loft(p, "trailer_teal", [ring(-14.2, 5.7, 0.7, 0.45), ring(-13.3, 5.6, 1.4, 0.7), ring(-12.3, 5.5, 0.9, 0.55)])
    for s in (-1, 1):
        ball(p, "tile_blue", (s * 2.35, -11.3, 7.7), (2.8, 3.0, 2.8), n=7, rings=2)
        dot(p, "black", (s * 3.6, -13.65, 8.8), (s * 0.45, -0.75, 0.45), 1.0, n=5, rise=0.12)
        for i, y in enumerate((-8.0, -6.2, -4.4)):
            tube(p, "black", [(s * 1.6, y, 4.8), (s * (4.2 + i * 0.3), y - 1.8 + i * 1.2, 3.4), (s * (3.6 + i * 0.4), y - 3.2 + i * 2.4, 0.25)], [0.45, 0.3, 0.2], n=3)
        for role, y0, z0, pts in (("WingF", -5.6, 10.1, ((1.4, -6.8), (12, -10.4), (25.5, -10.0), (29.0, -7.2), (24, -4.2), (9, -3.4), (1.4, -4.4))),
                                  ("WingH", -0.9, 9.4, ((1.4, -2.0), (10, -2.7), (24, -2.0), (27.0, 1.0), (22, 4.6), (8, 5.8), (1.4, 0.6)))):
            with S(p, f"{role}_{LR(s)}", (s * 1.5, y0, z0 - 0.3)):
                plate(p, [(s * x, y, z0 + x * 0.05) for x, y in pts], "clear_glass", ["black"] * 3 + ["clear_glass"] * 4, thick=0.3, inset=0.83)
                m = pts[2]
                dot(p, "black", (s * (m[0] - 2.2), m[1] + 1.2, z0 + (m[0] - 2.2) * 0.05), (0, 0, 1), 0.8, n=4, rise=0.1)
                tube(p, "black", [(s * 1.0, y0, z0 - 1.0), (s * 2.2, y0, z0 - 0.05)], [0.6, 0.4], n=4)


def grasshopper(p):
    """A blunt upright face, a saddle-shaped collar, long folded wing blades and enormous Z-folded hind legs whose knees stand above its back."""
    G, D, B, K = "corn_leaf", "leaf_dark", "fabric_brown", "black"
    # abdomen, pale under, under the wing covers
    loft(p, lambda i, j: "corn_green" if i % 2 else G, [ring(-2.0, 7.6, 3.4, 3.0, 3.2, n=6), ring(3.0, 7.4, 3.5, 2.8, 3.1, n=6), ring(7.0, 7.1, 3.2, 2.5, 2.8, n=6),
                                                        ring(11.0, 6.8, 2.6, 2.1, 2.3, n=6), ring(15.0, 6.6, 1.7, 1.5, 1.5, n=6), ring(19.0, 6.6, 0, 0)])
    # the collar: a saddle with a dark keel and a flared back edge
    st = [ring(-10.5, 8.4, 3.4, 3.5, 2.8), ring(-7.5, 8.8, 3.6, 3.8, 3.2), ring(-2.0, 9.0, 4.3, 3.9, 3.6), ring(0.4, 8.8, 4.0, 3.5, 3.0)]
    loft(p, lambda i, j: D if j in (0, 7) else G, st)
    # head: tall, blunt and leaning back
    loft(p, G, [ring(-16.0, 6.0, 1.5, 1.6, 1.8), ring(-15.0, 7.0, 2.8, 3.2, 3.2), ring(-13.0, 8.2, 3.3, 3.7, 3.4), ring(-9.8, 8.4, 3.0, 3.0, 3.0)])
    loft(p, B, [ring(-16.5, 3.9, 0.6, 0.5), ring(-15.4, 3.9, 1.7, 0.95), ring(-13.6, 4.6, 1.2, 0.8)])
    for s in (-1, 1):
        ball(p, B, (s * 2.8, -13.2, 10.2), (1.55, 2.1, 2.35), n=6, rings=2)
        dot(p, K, (s * 4.05, -13.9, 10.6), (s, -0.45, 0.2), 0.85, n=6, rise=0.14)
        # wing covers: long blades that roof the abdomen and overshoot it
        blade = [(0.15, -1.0, 12.9), (2.6, 0.0, 11.6), (3.6, 8.0, 9.1), (2.2, 21.0, 7.6), (0.15, 25.5, 8.6), (0.15, 10.0, 11.2)]
        plate(p, [(s * x, y, z) for x, y, z in blade], D, thick=0.45)
        tube(p, B, [(s * 2.75, 1.0, 11.45), (s * 3.2, 9.0, 9.1), (s * 2.0, 20.0, 8.0)], [0.35, 0.35, 0.15], n=3)
        with S(p, f"Antenna_{LR(s)}", (s * 1.0, -14.2, 11.4)):
            tube(p, K, [(s * 1.0, -14.0, 11.2), (s * 3.2, -18.5, 15.5), (s * 6.6, -20.5, 16.8), (s * 9.6, -20.0, 16.0)], [0.36, 0.3, 0.25, 0.12], n=3)
        for y0, kx, ky, fx, fy in ((-9.0, 6.0, -11.5, 6.6, -15.0), (-4.5, 6.8, -4.0, 7.8, -5.5)):
            tube(p, [G, D, D], [(s * 2.2, y0, 6.2), (s * kx, ky, 6.3), (s * fx, fy, 0.5), (s * (fx + 0.5), fy - 2.2, 0.35)], [0.85, 0.65, 0.42, 0.3], n=4)
        hip = V((s * 3.3, -0.5, 7.0))
        with S(p, f"Hind_{LR(s)}", hip):
            knee = V((s * 6.4, 10.5, 17.0))
            shin = V((s * 6.9, 17.0, 1.2))
            d = knee - hip
            tube(p, [G, G, D, K], [hip, hip + d * 0.22 + V((s * 0.3, 0, 0)), hip + d * 0.5, hip + d * 0.82, knee + d * 0.04], [0.9, 2.3, 1.8, 0.8, 0.75], n=5)
            tube(p, B, [knee, shin], [0.62, 0.48], n=4)
            tube(p, K, [shin, (s * 7.4, 21.5, 0.45)], [0.5, 0.3], n=4)


def scorpion(p):
    """Two big open lobster claws held forward, a flat plated back, eight angled legs and a knuckled tail hooped high over it, ending in a black needle."""
    T, D = "tan", "dark_brown"
    st = [(-9.0, 3.6, 1.1), (-7.0, 5.6, 2.1), (-2.0, 5.6, 2.3), (1.5, 6.6, 2.6), (6.0, 6.4, 2.5), (10.0, 3.8, 1.8), (12.0, 1.7, 1.3)]
    loft(p, lambda i, j: T if i in (0, 2, 4, 6) else "wood_light", [ring(y, 6.2, w, h, h * 0.7, n=6) for y, w, h in st])
    for s in (-1, 1):
        ball(p, "black", (s * 1.2, -6.4, 8.1), (0.75, 0.75, 0.55), n=5, rings=1)
        tube(p, D, [(s * 1.3, -8.4, 5.8), (s * 1.1, -10.8, 5.0), (s * 0.3, -11.6, 4.6)], [0.95, 0.7, 0], n=4)
        # arm and claw
        tube(p, T, [(s * 3.4, -7.2, 5.6), (s * 9.0, -10.0, 6.6), (s * 9.6, -15.5, 6.0)], [1.2, 1.25, 1.1], n=4)
        tube(p, D, [(s * 9.5, -14.4, 6.0), (s * 11.0, -18.5, 6.0), (s * 11.0, -22.5, 6.0), (s * 9.8, -24.6, 6.0)], [1.3, 4.3, 3.7, 1.3], n=6)
        tube(p, D, [(s * 12.2, -23.0, 6.0), (s * 13.4, -27.6, 6.0), (s * 11.0, -31.0, 6.0)], [2.0, 1.4, 0], n=4)
        tube(p, D, [(s * 8.4, -23.0, 6.0), (s * 6.8, -27.2, 6.0), (s * 9.0, -30.4, 6.0)], [1.6, 1.1, 0], n=4)
        for i, (y0, fx, fy) in enumerate(((-5.0, 13.0, -10.5), (-1.5, 15.5, -3.5), (2.0, 16.0, 5.0), (5.5, 14.5, 13.0))):
            hip = (s * 4.2, y0, 5.2)
            with S(p, f"Leg_{LR(s)}{i}", hip):
                knee = (s * (4.2 + (fx - 4.2) * 0.55), y0 + (fy - y0) * 0.45, 9.0)
                ankle = (s * (fx - 1.4), y0 + (fy - y0) * 0.86, 2.8)
                tube(p, [T, T, D], [hip, knee, ankle, (s * fx, fy, 0.35)], [1.15, 1.0, 0.65, 0.25], n=3)
    # the tail: five fat knuckles with narrow joints, up and over
    path = [(11.2, 6.2), (16.5, 7.4), (19.8, 11.8), (19.0, 17.4), (14.4, 20.8), (8.6, 20.6)]
    radii = [1.9, 1.8, 1.7, 1.6, 1.55]
    for i, r in enumerate(radii):
        a, b = V((0, *path[i])), V((0, *path[i + 1]))
        d = b - a
        tube(p, T if i < 4 else "wood_light", [a - d * 0.04, a + d * 0.3, a + d * 0.68, b + d * 0.04], [r * 0.6, r * 1.15, r, r * 0.6], n=5)
    tube(p, D, [(0, 9.3, 20.7), (0, 6.4, 20.0), (0, 3.6, 18.2), (0, 2.8, 15.6), (0, 3.2, 13.4)], [0.9, 2.0, 1.25, 0.6, 0], n=6)


def wolf_spider(p):
    """Low, heavy and hairy: a pale stripe down the head and a pale pattern down a fat abdomen, two big forward eyes over a row of small ones, dark fangs, thick banded legs."""
    M, A, L = "dark_brown", "fabric_brown", "tan"
    # cephalothorax: high at the front, a pale middle stripe
    loft(p, lambda i, j: L if j in (0, 7) else M,
         [ring(-7.8, 6.2, 2.3, 2.4, 1.8), ring(-6.0, 6.4, 3.7, 3.2, 2.2), ring(-2.0, 6.3, 4.6, 3.0, 2.3), ring(2.0, 5.9, 3.9, 2.3, 2.0), ring(4.0, 5.6, 1.5, 1.2)])
    st = [(3.4, 6.0, 1.4, 1.4), (5.4, 6.9, 5.0, 3.8), (9.0, 7.6, 6.7, 4.9), (12.8, 7.4, 6.2, 4.5), (15.9, 6.5, 3.9, 3.0)]
    loft(p, lambda i, j: (L if (j in (0, 7) and i in (0, 1, 3)) else M if j in (1, 6) and i in (1, 2, 3) else A),
         [ring(y, z, w, h) for y, z, w, h in st] + [ring(18.0, 5.8, 0, 0)])
    for s in (-1, 1):
        tube(p, M, [(s * 0.9, 16.8, 5.6), (s * 1.3, 19.0, 4.9)], [0.5, 0], n=3)
        ball(p, "black", (s * 1.45, -7.6, 7.8), (1.45, 1.2, 1.45), n=7, rings=2)
        dot(p, "paint_white", (s * 1.9, -8.7, 8.4), (s * 0.3, -1, 0.35), 0.45, n=4, rise=0.08)
        for x, y, z in ((0.7, -8.0, 5.9), (2.2, -7.6, 6.0)):
            ball(p, "black", (s * x, y, z), (0.45, 0.45, 0.45), n=5, rings=1)
        # chelicerae and palps
        tube(p, [L, "black"], [(s * 1.1, -7.2, 5.4), (s * 1.25, -9.0, 3.8), (s * 0.45, -9.4, 2.2)], [1.15, 0.85, 0], n=5)
        tube(p, [A, M], [(s * 2.7, -6.6, 5.0), (s * 4.3, -10.0, 5.6), (s * 4.0, -12.2, 2.6)], [0.75, 0.65, 0.5], n=4)
        for i, (y0, kx, ky, fx, fy) in enumerate(((-4.8, 9.0, -11.0, 13.5, -18.0), (-2.4, 11.5, -5.0, 19.0, -7.5),
                                                  (0.0, 12.5, 2.0, 19.5, 4.5), (2.2, 12.5, 9.0, 17.5, 18.5))):
            hip = V((s * 3.2, y0, 5.2))
            with S(p, f"Leg_{LR(s)}{i}", hip):
                knee = V((s * kx * 0.82, y0 + (ky - y0) * 0.82, 10.2))
                foot = V((s * fx, fy, 0.45))
                shin = knee.lerp(foot, 0.55) + V((0, 0, 1.3))
                tube(p, [A, M, A, M], [hip, knee, shin, foot.lerp(shin, 0.18), foot], [1.45, 1.35, 1.0, 0.72, 0.42], n=4)


# ----------------------------------------------------------------------------------------------------------------------
# Clips that have to know the new shapes
# ----------------------------------------------------------------------------------------------------------------------
def bee_idle(r, t):
    w = 2 * pi * t
    turn(r, "Body", x=1.2 * sin(w))
    anim.antennae(r, w)
    # folded back over the abdomen, the hind pair under the fore pair and the right of each over the left
    for prefix, down, up in (("WingF", 3.0, 1.15), ("WingH", 1.0, 1.0)):
        for name, s in anim.sides(r, prefix):
            turn(r, name, z=s * (74.0 + 2.0 * sin(w)), shift=(-s * 0.25 * MM[0], 0, (up + (0.3 if s < 0 else 0.0)) * MM[0]))
            turn(r, name, x=-down)


def walk(r, t, swing=22.0, lift=16.0):
    """The committed gait, but the body only ever bobs upwards, so no planted foot sinks."""
    w = 2 * pi * t
    turn(r, "Body", z=2.0 * sin(w), shift=(0, 0, 0.12 * MM[0] * abs(sin(2 * w))))
    anim.antennae(r, w, amp=7.0)
    for name, s in anim.sides(r, "Leg"):
        i = int(name[5:])
        psi = w + pi * ((i + (0 if s > 0 else 1)) % 2)
        turn(r, name, y=-s * lift * max(0.0, -cos(psi)), z=s * swing * sin(psi))


def still(r, t):
    """Idle for legged ones: only the feelers move and the body rises a hair, so the feet stay on the ground."""
    w = 2 * pi * t
    turn(r, "Body", shift=(0, 0, 0.15 * MM[0] * (0.5 - 0.5 * cos(w))))
    anim.antennae(r, w, amp=9.0)


def spider_idle(r, t):
    w = 2 * pi * t
    still(r, t)
    for name, s in anim.sides(r, "Leg"):
        if name.endswith("0"):
            turn(r, name, y=-s * (6.0 + 6.0 * sin(w + (0.0 if s > 0 else 1.3))))


def butterfly_fly(r, t):
    """The committed flap, held a little higher so the wing tips clear the floor on the downstroke."""
    anim.fly(r, t, 38.0, 14.0, 0.0015, 3.0)
    turn(r, "Body", shift=(0, 0, 0.0018))


def hop(r, t):
    """Sit back onto the hind legs, spring, sail nose-up then nose-down, land and settle. The body never drops below its standing height."""
    w = 2 * pi * t
    crouch = sin(pi * t / 0.25) if t < 0.25 else 0.0
    u = (t - 0.25) / 0.5 if 0.25 <= t < 0.75 else 0.0
    air = sin(pi * u)
    settle = sin(pi * (t - 0.75) / 0.25) if t >= 0.75 else 0.0
    turn(r, "Body", x=-4.0 * crouch - 16.0 * sin(2 * pi * u), shift=(0, 0, 0.022 * air + 0.0004 * (crouch + settle)))
    anim.antennae(r, w, amp=6.0)
    for name, s in anim.sides(r, "Hind"):
        turn(r, name, x=4.0 * crouch - 32.0 * air + 1.0 * settle)


MM = [0.001]        # one design millimetre in metres, after the fit (set per model)

# key: (id, builder, motion, clips). The frame counts and clip names are the committed ones.
m = anim.MOTIONS
LEGGED = (("Idle", still, 48, 24), ("Walk", lambda r, t: walk(r, t, swing=16.0), 24, 24))
EIGHT = (("Idle", spider_idle, 48, 24), ("Walk", lambda r, t: walk(r, t, swing=13.0, lift=14.0), 24, 24))
MODELS = {
    "ladybug": ("GN_Ladybug_01", ladybug, LEGGED + (m["ladybug"][2],)),
    "bee": ("GN_Honeybee_01", honeybee, (("Idle", bee_idle, 48, 24), m["bee"][1])),
    "butterfly": ("GN_Butterfly_01", butterfly, (m["butterfly"][0], ("Fly", butterfly_fly, 8, 24))),
    "ant": ("GN_Ant_01", ant, LEGGED),
    "dragonfly": ("GN_Dragonfly_01", dragonfly, m["dragonfly"]),
    "grasshopper": ("GN_Grasshopper_01", grasshopper, (("Idle", still, 48, 24), ("Hop", hop, 36, 24))),
    "scorpion": ("GN_Scorpion_01", scorpion, EIGHT),
    "wolfspider": ("GN_WolfSpider_01", wolf_spider, EIGHT),
}


def committed_box(mid):
    """(centre y, longest of width and length) of the committed model, in Blender axes, metres."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(REPO / "site" / "models" / f"{mid}.glb"))
    rig = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in bpy.context.scene.objects if o.type == "MESH" and o.find_armature() for v in o.data.vertices]
    ext = [max(q[i] for q in pts) - min(q[i] for q in pts) for i in range(3)]
    return (max(q[1] for q in pts) + min(q[1] for q in pts)) / 2, max(ext[0], ext[1])


def fit(p, cy, longest):
    """Scale the whole model (millimetres) to the committed one's size, feet on the ground, same place along Y."""
    groups = [p.parts] + [g["parts"] for g in p.groups.values()]
    pts = [v.co for parts in groups for bm in parts.values() for v in bm.verts]
    lo = [min(q[i] for q in pts) for i in range(3)]
    hi = [max(q[i] for q in pts) for i in range(3)]
    k = longest * 1000 / max(hi[0] - lo[0], hi[1] - lo[1])
    shift = V((0, cy * 1000 - k * (lo[1] + hi[1]) / 2, -k * lo[2]))
    for parts in groups:
        for bm in parts.values():
            for v in bm.verts:
                v.co = v.co * k + shift
    for role, g in p.groups.items():
        g["pivot"] = g["pivot"] * k + shift
        p.bones[role] = tuple(g["pivot"])
    MM[0] = k * 0.001


def build(key, out):
    mid, fn, clips = MODELS[key]
    cy, longest = committed_box(mid)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    common.configure(reset=True, out=str(out), glb=str(out), formats="glb", only={mid})

    def make():
        p = insects.new(mid)
        p.motion = "fresh"
        fn(p)
        fit(p, cy, longest)
        return p
    insects.CRITTERS["fresh"] = (make, "fresh")
    anim.MOTIONS["fresh"] = clips
    _, rig, coll, _ = anim.build_rigged("fresh")
    if key == "butterfly":
        rig.name = "GN_Butterfly_Blue_01_Rig"                    # the committed file's armature node name
    anim.key_clips(rig, clips)
    common.export_glb(coll, mid)


if __name__ == "__main__":
    for key in (sys.argv[1].split(",") if len(sys.argv) > 1 else MODELS):
        build(key, REPO / "out" / "fresh")
        print("BUILT", key)
