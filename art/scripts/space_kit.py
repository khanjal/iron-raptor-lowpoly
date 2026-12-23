"""Shapes the space set is made of: tubes along a path, spheres colored face by face, lumpy rocks, thin lined plates and hollow shells.

Everything goes into a props_lib.Prop. Parts that move are hinges; lamps are meshes of their own, listed under `surfaces`.
"""

import importlib
import random
from math import cos, pi, sin

import bmesh
from mathutils import Vector

import common
import props_lib
for _m in (common, props_lib):
    importlib.reload(_m)

SILVER, DARK, WHITE, GOLD = "metal_galv", "metal_dark", "enamel_white", "gold"
BLACK, BLUE, PALE, SUIT = "black", "navy", "office_grey", "porcelain"
ROCK, BROWN, ASH = "rock", "fabric_brown", "hair_grey"


def part(p, role, pivot=(0, 0, 0), axis="z", limit=90.0):
    """A mesh of its own that swings about its pivot."""
    return p.part(role, pivot=pivot, kind="hinge", axis=axis, limit=limit)


def lamp(p, role, pivot):
    """A lamp: a mesh of its own for the game to light. It does not move; unlist() takes it out of the moving parts after finish()."""
    return p.part(role, pivot=pivot, kind="slide", axis="z", limit=0.001)


def unlist(name):
    """Move the lamps of the prop called `name` from its moving parts to its `surfaces`."""
    entry = props_lib.INTERACTIONS.get(name)
    if not entry:
        return
    entry["surfaces"] = sorted(r for r in entry["parts"] if r.startswith("Lamp_"))
    for role in entry["surfaces"]:
        del entry["parts"][role]


def ring(centre, u, v, ru, rv, n, phase=0.0):
    return [centre + u * (ru * cos(phase + 2 * pi * k / n)) + v * (rv * sin(phase + 2 * pi * k / n)) for k in range(n)]


def capped(path, sizes):
    """The path and radii with a rounding ring added past each end."""
    caps = []
    for end, inward in ((0, 1), (-1, -2)):
        r = sizes[end]
        caps.append((path[end] + (path[end] - path[inward]).normalized() * r * 0.7, r * 0.55))
    return [caps[0][0], *path, caps[1][0]], [caps[0][1], *sizes, caps[1][1]]


def tube(p, colour, points, radii, n=7, ends=True):
    """A rounded limb or rod along a path of points with a radius at each; `ends` rounds both ends off."""
    path = [Vector(q) for q in points]
    sizes = list(radii)
    if ends:
        path, sizes = capped(path, sizes)
    rings, u = [], None
    for i, (q, r) in enumerate(zip(path, sizes)):
        way = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        u = way.orthogonal().normalized() if u is None else (u - way * u.dot(way)).normalized()
        rings.append(ring(q, u, way.cross(u), r, r, n))
    p.loft_rings(colour, rings)


def globe(p, centre, radii, paint, n=12, rings=8):
    """A faceted ball (radii: x, y, z) whose faces take their color from paint(direction of the face from the center)."""
    c = Vector(centre)
    rx, ry, rz = radii

    def at(k, j):
        polar, turn = pi * j / rings, 2 * pi * k / n
        return c + Vector((rx * sin(polar) * cos(turn), ry * sin(polar) * sin(turn), -rz * cos(polar)))

    for j in range(rings):
        for k in range(n):
            pts = [at(k, j), at(k + 1, j), at(k + 1, j + 1), at(k, j + 1)]
            if j == 0:
                pts = pts[1:]
            elif j == rings - 1:
                pts = pts[:3]
            mid = sum(pts, Vector()) / len(pts)
            p.poly(paint((mid - c).normalized()), pts, away_from=c)


def craters(bm, rng, scale, pits, blunt):
    """Push `pits` points in, facing the best view (-Y) and apart from each other; returns their vertex numbers."""
    holes = []
    for v in sorted(bm.verts, key=lambda v: (v.co.y > -0.45, rng.random())):
        near = {e.other_vert(v).index for e in v.link_edges}
        if blunt and v.co.x > 0.3:
            continue
        if len(holes) < pits and all(v.index != h and h not in near for h in holes) and len(near) == 6:
            holes.append(v.index)
            scale[v.index] = 0.68
            scale.update(dict.fromkeys(near, 1.06))
    return holes


def lump(p, centre, radius, seed, colour, stretch=(1, 1, 1), **shape):
    """A lumpy rock. `shape`: rough (0.24), pits (craters: a point pushed in, its faces in pit_colour) and blunt (the +X end stays round, with no notch)."""
    rough, pits, blunt = shape.get("rough", 0.24), shape.get("pits", 0), shape.get("blunt", False)
    rng = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3 if pits else 2, radius=1.0)
    bm.verts.ensure_lookup_table()
    # seeded modelling variation, not security
    scale = {v.index: 1 + rng.uniform(-rough, rough) for v in bm.verts}  # NOSONAR
    if blunt:
        scale.update({v.index: 1.0 for v in bm.verts if v.co.x > 0.45})
    holes = set(craters(bm, rng, scale, pits, blunt))
    c = Vector(centre)
    moved = {v.index: c + Vector((v.co.x * stretch[0], v.co.y * stretch[1], v.co.z * stretch[2])) * radius * scale[v.index] for v in bm.verts}
    for f in bm.faces:
        index = [v.index for v in f.verts]
        p.poly(shape.get("pit_colour", DARK) if set(index) & holes else colour, [moved[i] for i in index], away_from=c)
    bm.free()


def plate(p, centre, along, across, thick, paint, cells):
    """A thin flat panel (half-sizes `along` and `across` as vectors) with `cells` broad strips parted by fine lines in the surface; paint is (strip, line)."""
    colour, line = paint
    c, u, v = Vector(centre), Vector(along), Vector(across)
    up = u.cross(v).normalized() * (thick / 2)
    cuts = [-1.0]
    for i in range(1, cells):
        x = -1.0 + 2.0 * i / cells
        cuts += [x - 0.12 / cells, x + 0.12 / cells]
    cuts.append(1.0)
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        shade = line if i % 2 else colour
        for side in (up, -up):
            p.poly(shade, [c + u * a - v + side, c + u * b - v + side, c + u * b + v + side, c + u * a + v + side], away_from=c)
    for end, side in ((-u, v), (u, v), (-v, u), (v, u)):
        p.poly(line, [c + end - side - up, c + end + side - up, c + end + side + up, c + end - side + up], away_from=c)


def shell(p, profile, thick, outer, inner, n=12):
    """A hollow open bell or tube about the Z axis: profile is (z, radius) pairs, the wall `thick`."""
    out = [common.ring_z(z, 0, 0, r, r, n=n) for z, r in profile]
    back = [common.ring_z(z, 0, 0, r - thick, r - thick, n=n) for z, r in profile]
    for rows, colour, sign in ((out, outer, 1), (back, inner, -1)):
        for a, b in zip(rows, rows[1:]):
            for k in range(n):
                pts = [a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]]
                mid = sum(pts, Vector()) / 4
                p.poly(colour, pts, facing=Vector((mid.x, mid.y, 0)) * sign)
    for end, way in ((0, -1), (-1, 1)):
        for k in range(n):
            p.poly(outer, [out[end][k], out[end][(k + 1) % n], back[end][(k + 1) % n], back[end][k]], facing=Vector((0, 0, way)))


def disc(p, colour, centre, radius, depth, axis="z", n=10):
    p.cyl(colour, centre, radius, depth, n=n, axis=axis)


def dish(p, colour, centre, radius, depth, facing, n=14):
    """A shallow bowl opening towards `facing`: a front, and a back of its own behind it, joined at the rim."""
    c, f = Vector(centre), Vector(facing).normalized()
    u = f.orthogonal().normalized()
    v = f.cross(u)
    rim = ring(c, u, v, radius, radius, n)
    front = c + f * radius * 2
    for mid, tip, side in ((0.75, 1.0, {"toward": front}), (1.05, 1.45, {"away_from": front})):
        half = ring(c - f * depth * mid, u, v, radius * 0.55, radius * 0.55, n)
        end = c - f * depth * tip
        for k in range(n):
            j = (k + 1) % n
            p.poly(colour, [rim[k], rim[j], half[j], half[k]], **side)
            p.poly(colour, [half[k], half[j], end], **side)
