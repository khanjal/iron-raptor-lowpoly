"""Shapes shared by the appliance, fixture and equipment builders (appliance_*.py).

A closed surface is lofted through outline rings (skin) and handed to a Prop, so bodies have rounded corners, real openings and hollow
insides without overlapping boxes. Brief with parts and sizes: docs/assets/briefs/appliances-fixtures.md.
"""

from math import cos, sin, tau

import bpy  # first: outside Blender's own Python, bmesh and mathutils only load after it
import bmesh
from mathutils import Vector

import common
import props_lib

CHROME = "metal_galv"
DARK = "metal_dark"
BLACK = "black"
WHITE = "enamel_white"
PORCELAIN = "porcelain"
DOOR = "Door"


def prop(name):
    return props_lib.Prop(name)


# ===== Outlines (2D, counter-clockwise) ===========================================================================
def rrect(u0, u1, v0, v1, rb, rt=None, seg=2):
    """A rounded rectangle; rb rounds the two low-v corners, rt the two high-v ones. seg=1 gives plain chamfers."""
    rt = rb if rt is None else rt
    corners = ((u1 - rb, v0 + rb, rb, -0.25), (u1 - rt, v1 - rt, rt, 0.0), (u0 + rt, v1 - rt, rt, 0.25), (u0 + rb, v0 + rb, rb, 0.5))
    pts = []
    for cu, cv, r, start in corners:
        for i in range(seg + 1):
            a = tau * (start + 0.25 * i / seg)
            pts.append((cu + r * cos(a), cv + r * sin(a)))
    return pts


def oval(cu, cv, ru, rv, n=12, p=2.0):
    """An ellipse (p=2) or a squarer superellipse (larger p)."""
    return [(cu + ru * u, cv + rv * v) for u, v in common._superellipse(n, p)]


def inset(outline, by):
    """The outline pulled in by about `by` metres, scaled about the middle of its bounding box."""
    us, vs = [p[0] for p in outline], [p[1] for p in outline]
    cu, cv = (min(us) + max(us)) / 2, (min(vs) + max(vs)) / 2
    su = 1 - 2 * by / (max(us) - min(us))
    sv = 1 - 2 * by / (max(vs) - min(vs))
    return [(cu + (u - cu) * su, cv + (v - cv) * sv) for u, v in outline]


def ring(axis, at, outline):
    """The outline as 3D points in the plane across `axis` at `at`."""
    place = {"x": lambda u, v: (at, u, v), "y": lambda u, v: (u, at, v), "z": lambda u, v: (u, v, at)}[axis]
    return [Vector(place(u, v)) for u, v in outline]


# ===== Solids =====================================================================================================
def _islands(faces):
    """The faces in connected groups (by shared verts)."""
    left = set(faces)
    while left:
        stack, group = [left.pop()], []
        while stack:
            face = stack.pop()
            group.append(face)
            near = {f for v in face.verts for f in v.link_faces} & left
            left -= near
            stack.extend(near)
        yield group


def _swatch(p, colour):
    """The bmesh of a colour, apart from the ones Prop.box and Prop.cyl use by name (Prop.cyl recalculates the normals of everything in
    its bmesh, which turns a one-coloured part of a larger surface inside out). The colour goes through the theme like any other."""
    return p._bm(common.swatch_index(props_lib.THEME.get(colour, colour)))


def _pour(p, faces):
    """Copy (face, colour) pairs into the prop. Each connected piece is marked structural, so Prop.damage() never drops it."""
    made, added = {}, []
    for face, colour in faces:
        target = _swatch(p, colour)
        for v in face.verts:
            if (target, v) not in made:
                made[(target, v)] = target.verts.new(v.co)
        added.append(target.faces.new([made[(target, v)] for v in face.verts]))
    for group in _islands(added):
        pts = [v.co for f in group for v in f.verts]
        lo = [min(pt[i] for pt in pts) for i in range(3)]
        hi = [max(pt[i] for pt in pts) for i in range(3)]
        p.keep_solid([(a + b) / 2 for a, b in zip(lo, hi)], [b - a for a, b in zip(lo, hi)], new=True)


def skin(p, rings, colours, loop=False):
    """One closed surface through the rings. colours: one name, or one per band (plus, without loop, one for each end cap)."""
    n = len(rings[0])
    bands = len(rings) if loop else len(rings) - 1
    if isinstance(colours, str):
        colours = [colours] * (bands + 2)
    bm = bmesh.new()
    verts = [[bm.verts.new(pt) for pt in r] for r in rings]
    faces = []
    for i in range(bands):
        a, b = verts[i], verts[(i + 1) % len(verts)]
        faces += [(bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])), colours[i]) for k in range(n)]
    if not loop:
        faces.append((bm.faces.new(verts[0]), colours[bands]))
        faces.append((bm.faces.new(verts[-1][::-1]), colours[bands + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _pour(p, faces)
    bm.free()


def slab(p, colour, outline, axis, a, b, bev=0.008):
    """The outline extruded from a to b along axis, both edges chamfered."""
    small = inset(outline, bev)
    skin(p, [ring(axis, a, small), ring(axis, a + bev, outline), ring(axis, b - bev, outline), ring(axis, b, small)], colour)


def block(p, colour, lo, hi, r=0.012, bev=0.006, axis="y"):
    """A box from corner lo to corner hi with chamfered edges; `axis` is the one the outline is extruded along."""
    i = "xyz".index(axis)
    u, v = [k for k in range(3) if k != i]
    slab(p, colour, rrect(lo[u], hi[u], lo[v], hi[v], r, seg=1), axis, lo[i], hi[i], bev)


def frame(p, colour, outer, hole, axis, front, back, bev=0.006):
    """A slab with a hole through it (the outlines have the same point count), its front outer edge chamfered."""
    step = bev if back > front else -bev
    skin(p, [ring(axis, front, inset(outer, bev)), ring(axis, front + step, outer), ring(axis, back, outer), ring(axis, back, hole),
             ring(axis, front, hole)], colour, loop=True)


def disc(p, colour, centre, radius, depth, n=8, axis="y"):
    """A round disc (a true circle, unlike Prop.cyl's across x or y) centred on `centre`, `depth` thick along `axis`."""
    i = "xyz".index(axis)
    u, v = [centre[k] for k in range(3) if k != i]
    outline = oval(u, v, radius, radius, n=n)
    skin(p, [ring(axis, centre[i] - depth / 2, outline), ring(axis, centre[i] + depth / 2, outline)], colour)


def legs(p, colour, xs, ys, height, radius=0.02):
    """Four little feet from the floor up into the body."""
    for x in xs:
        for y in ys:
            p.cyl(colour, (x, y, height / 2), radius, height, n=6, top_radius=radius * 1.3)


def facet(p, colour, points, facing):
    """One flat face turned towards `facing`."""
    target = _swatch(p, colour)
    made = target.faces.new([target.verts.new(Vector(pt)) for pt in points])
    made.normal_update()
    if made.normal.dot(Vector(facing)) < 0:
        made.normal_flip()


def pane(p, axis, at, outline, outward=-1):
    """A see-through pane: a single face across `axis` at `at`, looking out (towards - or + of the axis). Lay its edges inside the frame."""
    facing = [0, 0, 0]
    facing["xyz".index(axis)] = outward
    facet(p, "clear_glass", ring(axis, at, outline), facing)


def shell(p, colour, inner, outline, hole, y_front, y_back, y_floor, bev=0.012):
    """A cabinet open to the front (-Y): outline (x, z) from y_front to y_back, hollow behind `hole` back to y_floor."""
    skin(p, [ring("y", y_back, inset(outline, bev)), ring("y", y_back - bev, outline), ring("y", y_front + bev, outline),
             ring("y", y_front, inset(outline, bev)), ring("y", y_front, hole), ring("y", y_floor, hole)],
         [colour] * 4 + [inner, colour, inner])


def side_door(p, role, side, x, y_mid, z, limit=105):
    """The part context of a door hinged on its `side` edge at x, turning about the middle of its thickness (y_mid): at that pivot a
    square-edged slab swings clear of the cabinet behind it."""
    return p.part(role, pivot=(x, y_mid, z), axis="z", limit=limit if side == "right" else -limit)


def hang(p, a):
    """The Damaged pose (a = 1): every door, lid and drawer hangs partly open, a different amount for each, the same every run. Inside parts stay put."""
    for role, group in p.groups.items():
        if role not in ("Crisper", "Rack"):
            group["rest"] = group["limit"] * a * (0.1 + 0.05 * (sum(ord(c) for c in role) % 4))


def barrel(p, colour, axis, pivot, lo, hi, radius):
    """The rounded hinge edge of a door or lid (call inside its part): a rod on the pivot line from lo to hi along `axis`. A slab as thick
    as the rod that ends on the pivot then keeps the same gap to the body at every angle."""
    centre = list(pivot)
    centre["xyz".index(axis)] = (lo + hi) / 2
    disc(p, colour, centre, radius, hi - lo, n=12, axis=axis)


def knuckles(p, colour, axis, pivot, ends, radius, toward, reach, length=0.0115):
    """The body's half of a hinge: a short pin cap on the pivot line at each of `ends` (where the door's barrel stops, lo then hi), each
    with a tab `reach` long back into the body along `toward`. They stop half a millimetre short of the barrel."""
    k = "xyz".index(axis)
    lo, hi = ends
    for start in (lo - 0.0005 - length, hi + 0.0005):
        centre = list(pivot)
        centre[k] = start + length / 2
        disc(p, colour, centre, radius, length, n=12, axis=axis)
        tab = [c + t * (reach + 0.003) / 2 for c, t in zip(centre, toward)]
        size = [abs(t) * (reach + 0.003) or 1.6 * radius for t in toward]
        size[k] = length
        p.box(colour, tab, size)


def add_option(p, group, choice, default, order, builder):
    """Give a Prop one choice of an option group: builder(q) draws it, and it is kept as a child mesh of its own with the custom
    properties common.describe reads (as quadruped_builder.py does for the buck's antlers)."""
    earlier = p.post

    def post(body):
        if earlier is not None:
            earlier(body)
        q = prop(f"{choice.replace('-', '')}_{p.name}")
        builder(q)
        obj, coll = q.finish()
        home = body.users_collection[0]
        coll.objects.unlink(obj)
        home.objects.link(obj)
        bpy.data.collections.remove(coll)
        obj.parent = body
        obj["option_group"], obj["option"], obj["option_default"], obj["option_order"] = group, choice, default, order

    p.post = post
