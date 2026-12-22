"""The shared shapes of the insects and arachnids: closed faceted surfaces in millimetres (head to -Y, +Z up), the registry of models and their real size.

A model is a function `build(p)` registered with @critter. Every body part is one closed, tapered surface with its colours painted on whole faces, so
colours end on edges; limbs are tubes that taper through their joints. What moves goes inside moving() (a bone in the rigged build, see insect_anim.py).
"""

from contextlib import nullcontext
from math import cos, pi, sin

import bmesh
from mathutils import Vector

import props_lib

V = Vector
MM = 0.001
DEEPEST = 0.8                  # and never further than this (mm): a long leg would otherwise come out of the other side
SUNK = 0.35                    # of a limb's first segment, how far its root is drawn back into the body
CRITTERS = {}                   # key -> (make(), group)
STATE = {"rigged": False}       # True while insect_anim.py builds the rigged models: moving() then makes separate pieces

# colours (common.PALETTE names)
BLACK, WHITE, GLASS = "black", "paint_white", "clear_glass"
DARK, RUST, TAN, BROWN, GREY = "dark_brown", "rust_dark", "tan", "fabric_brown", "wood_grey"
LEAF, LEAF_DARK, GREEN = "corn_leaf", "leaf_dark", "plant_green"
RED, YELLOW, GOLD, STRAW = "cloth_red", "paint_yellow", "golden", "straw"


def new(name):
    """A Prop whose parts are given in millimetres (scaled to metres when it is finished)."""
    p = props_lib.Prop(name)
    p.post = _to_metres
    p.bones = {}                    # role -> pivot (mm): the pieces insect_anim.py turns into bones
    p.motion = None                 # which clips insect_anim.py gives it
    return p


def _to_metres(obj):
    for v in obj.data.vertices:
        v.co *= MM


def moving(p, role, pivot):
    """Everything added inside becomes a piece that turns about `pivot` (mm) in the rigged build; in the FBX it is still part of the one mesh."""
    if not STATE["rigged"]:
        return nullcontext()
    p.bones[role] = tuple(pivot)
    return p.part(role, pivot=pivot)


def side_tag(s):
    return "L" if s > 0 else "R"


def part(p, role, s, pivot):
    """moving() for one side's piece: role_L or role_R."""
    return moving(p, f"{role}_{side_tag(s)}", pivot)


def critter(group, key, ident, motion, size, centre, span=False):
    """Register a model. size (mm) is its real length along Y, or with span=True the longer of its width and length (wings, spread legs); centre is where
    the middle of its length sits along Y (mm), as in the models before it."""
    def deco(build):
        def make():
            p = new(ident)
            p.motion = motion
            build(p)
            fit(p, size, centre, span)
            return p
        CRITTERS[key] = (make, group)
        return build
    return deco


def fit(p, size, centre, span):
    """Scale the whole model to its real size, feet on the floor, at its place along Y."""
    verts = [v for parts in [p.parts] + [g["parts"] for g in p.groups.values()] for bm in parts.values() for v in bm.verts]
    lo = [min(v.co[i] for v in verts) for i in range(3)]
    hi = [max(v.co[i] for v in verts) for i in range(3)]
    length = hi[1] - lo[1]
    if span:
        length = max(length, hi[0] - lo[0])
    k = size / length
    shift = V((0, centre - k * (lo[1] + hi[1]) / 2, -k * lo[2]))
    for v in verts:
        v.co = v.co * k + shift
    for role, g in p.groups.items():
        g["pivot"] = g["pivot"] * k + shift
        p.bones[role] = tuple(g["pivot"])


# ----------------------------------------------------------------------------------------------------------------------
# Surfaces
# ----------------------------------------------------------------------------------------------------------------------
def solid(p, faces):
    """faces: [(colour, [points])] of one closed surface. Points that coincide are welded, normals turned outwards, then each face goes to its colour."""
    bm = bmesh.new()
    welded, names, made = {}, [], []
    for colour, pts in faces:
        verts = _welded(bm, welded, pts)
        if len(verts) < 3 or bm.faces.get(verts):
            continue
        made.append(bm.faces.new(verts))
        names.append(colour)
    bmesh.ops.recalc_face_normals(bm, faces=made)
    for face, colour in zip(made, names):
        out = p._bm(colour)
        out.faces.new([out.verts.new(v.co) for v in face.verts])
    bm.free()


def _welded(bm, welded, pts):
    verts = []
    for q in pts:
        key = tuple(round(c, 4) for c in q)
        if key not in welded:
            welded[key] = bm.verts.new(q)
        if welded[key] not in verts:
            verts.append(welded[key])
    return verts


def loft(p, colour, rings):
    """A surface through cross-sections of equal size (a ring of one point is a tip). colour: a name, or f(segment, side) -> name."""
    pick = colour if callable(colour) else (lambda i, j: colour)
    n = max(len(r) for r in rings)
    faces = []
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for j in range(n):
            k = (j + 1) % n
            faces.append((pick(i, j), [a[j % len(a)], a[k % len(a)], b[k % len(b)], b[j % len(b)]]))
    for end, seg in ((rings[0], 0), (rings[-1], len(rings) - 2)):
        if len(end) > 2:
            faces.append((pick(seg, 0), list(end)))
    solid(p, faces)


def ring(y, z, rx, up, down=None, n=8, x=0.0, fuzz=0.0):
    """A cross-section at y, side 0 just right of the top. rx 0 is a tip. fuzz alternates the radius, a ragged coat."""
    if rx <= 0:
        return [V((x, y, z))]
    low = up if down is None else down
    out = []
    for j in range(n):
        t = 2 * pi * (j + 0.5) / n
        c = cos(t)
        h = up if c > 0 else low
        grow = 1.0 + fuzz * (1 if j % 2 else -1)
        out.append(V((x + rx * sin(t) * grow, y, z + h * c * grow)))
    return out


def body(p, colour, stations, n=8):
    """A loft along Y through stations (y, z, half width, height above[, height below])."""
    loft(p, colour, [ring(*s[:4], *s[4:5], n=n) for s in stations])


def ball(p, colour, c, r, n=6, rings=2):
    cx, cy, cz = c
    rx, ry, rz = r
    out = []
    for k in range(rings + 2):
        phi = pi * k / (rings + 1)
        s = sin(phi) if 0 < k <= rings else 0.0
        out.append(ring(cy - ry * cos(phi), cz, rx * s, rz * s, n=n, x=cx))
    loft(p, colour, out)


def tube(p, colour, pts, radii, n=3):
    """A tapering limb through pts; radius 0 ends in a point. colour: a name or a list, one per segment."""
    pts = [V(q) for q in pts]
    rings = []
    across = None
    for i, q in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if across is None:
            across = d.orthogonal().normalized()
        across = (across - d * across.dot(d)).normalized()
        up = d.cross(across)
        r = radii[i]
        rings.append([q] if r <= 0 else [q + (across * cos(2 * pi * j / n) + up * sin(2 * pi * j / n)) * r for j in range(n)])
    loft(p, (lambda i, j: colour[i]) if isinstance(colour, list) else colour, rings)


def plate(p, outline, fill, rim=None, thick=0.25, inset=0.8):
    """A thin wing or flap: outline points (3D), inside colour `fill`, and a band of `rim` (a name, or one per edge) inset to `inset` of the outline."""
    out = [V(q) for q in outline]
    mid = sum(out, V()) / len(out)
    drop = V((0, 0, thick))
    n = len(out)
    edge = rim if isinstance(rim, list) else [rim or fill] * n
    faces = [(edge[i], [out[i], out[(i + 1) % n], out[(i + 1) % n] - drop, out[i] - drop]) for i in range(n)]
    for dz in (V(), -drop):
        if rim is None:
            faces.append((fill, [q + dz for q in out]))
        else:
            faces.extend(_banded(out, mid, inset, dz, fill, edge))
    solid(p, faces)


def _banded(out, mid, inset, dz, fill, edge):
    inner = [mid + (q - mid) * inset for q in out]
    n = len(out)
    faces = [(fill, [q + dz for q in inner])]
    for i in range(n):
        k = (i + 1) % n
        faces.append((edge[i], [out[i] + dz, out[k] + dz, inner[k] + dz, inner[i] + dz]))
    return faces


def dot(p, colour, c, normal, r, n=6, rise=0.12):
    """A low cone of colour sitting on a surface at c: its rim is sunk, its middle raised, so it never shares a plane with what it marks."""
    nv = V(normal).normalized()
    a = nv.orthogonal().normalized()
    b = nv.cross(a)
    c = V(c)
    spoke = [a * cos(2 * pi * j / n) + b * sin(2 * pi * j / n) for j in range(n)]
    rim = [c + d * r - nv * 0.22 for d in spoke]
    top = [c + d * r * 0.8 + nv * rise for d in spoke]
    faces = [(colour, [rim[j], rim[(j + 1) % n], top[(j + 1) % n], top[j]]) for j in range(n)]
    solid(p, faces + [(colour, top)])


# ----------------------------------------------------------------------------------------------------------------------
# Parts many of them share
# ----------------------------------------------------------------------------------------------------------------------
def eye(p, s, at, radii, colour=BLACK, glint=0.0):
    """An eye at side s: at is (|x|, y, z). A glint is a small white facet up and forward."""
    x, y, z = at
    ball(p, colour, (s * x, y, z), radii, n=6, rings=2)
    if glint:
        dot(p, WHITE, (s * (x + radii[0] * 0.45), y - radii[1] * 0.65, z + radii[2] * 0.45), (s * 0.5, -0.7, 0.5), glint, n=4, rise=0.06)


def buried(pts):
    """The limb path with its first point drawn back past the joint, so the root stays sunk in the body it grows from."""
    out = pts[0] - pts[1]
    return [pts[0] + out.normalized() * min(out.length * SUNK, DEEPEST)] + pts[1:]


def antenna(p, s, pts, radius, colour=BLACK, club=0.0):
    """A feeler through pts (their x given for the left side), a bone at its root."""
    path = [V((s * q[0], q[1], q[2])) for q in pts]
    with part(p, "Antenna", s, path[0]):
        tube(p, colour, buried(path), [radius] * len(path))
        if club:
            ball(p, colour, path[-1], (club, club * 1.2, club), n=5, rings=1)


def legs(p, table, radii, colour=BLACK, moves=True):
    """Six (or eight) legs from a table, one row a pair from the front: (hip, knee, foot) with x for the left side. A bone Leg_<L|R><n> at each hip
    when moves; otherwise the legs are part of the body."""
    for s in (-1, 1):
        for i, row in enumerate(table):
            pts = [V((s * q[0], q[1], q[2])) for q in row]
            with moving_leg(p, moves, s, i, pts[0]):
                tube(p, colour, buried(pts), radii)


def moving_leg(p, moves, s, i, hip):
    if moves:
        return moving(p, f"Leg_{side_tag(s)}{i}", hip)
    return nullcontext()


def dome(p, colour, s, stations, base, angles=(0, 25, 52, 90), suture=0.03):
    """Half a domed wing cover on side s: stations (y, half width, height) over z = base, closed to a point at the last y. Returns the rings."""
    def half(y, w, h):
        top = [V((s * w * cos(a * pi / 180), y, base + h * sin(a * pi / 180) ** 0.85)) for a in angles]
        return top + [V((s * suture, y, base + h * 0.45)), V((s * w * 0.6, y, base + h * 0.2))]
    rings = [half(*a) for a in stations[:-1]]
    rings.append([V((s * suture, stations[-1][0], base + 0.1))])
    loft(p, colour, rings)
    return rings
