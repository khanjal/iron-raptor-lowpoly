"""Shapes shared by the appliance, fixture and equipment builders (appliance_*.py).

A closed surface is lofted through outline rings (skin) and handed to a Prop, so bodies have rounded corners, real openings and hollow
insides without overlapping boxes. Brief with parts and sizes: docs/assets/briefs/appliances-fixtures.md.
"""

from math import cos, pi, sin, tau

import bpy  # first: outside Blender's own Python, bmesh and mathutils only load after it
import bmesh
from mathutils import Vector, geometry

import common
import props_lib

CHROME = "metal_galv"
DARK = "metal_dark"
BLACK = "black"
WHITE = "enamel_white"
PORCELAIN = "porcelain"
DOOR = "Door"


# ===== What connects a machine, on its back =======================================================================
FLEX = "fabric_grey"                                                  # light enough to show on a black back
METAL = "metal_galv"
BRASS = "copper"


def _lead(x, y, z, r):
    """A power lead coiled against the back face at y, round (x, z) with radius r; see _cord."""
    return ("cord", (x, y, z, r))


def _pipe(colour, w, *points):
    return ("pipe", (colour, w, points))


def _trap(x, y, z, back):
    """A sink's waste trap inside its cupboard: down from the bowl's floor at (x, y, z), a U, then out through the back panel at y = back."""
    return _pipe(METAL, 0.028, (x, y, z), (x, y, z - 0.09), (x + 0.07, y, z - 0.09), (x + 0.07, y, z - 0.04), (x + 0.07, back, z - 0.04))


def _stubs(x, y, z):
    """Hot and cold water in through the back panel of a cupboard, whose inner face is at y."""
    return tuple(_pipe(BRASS, 0.018, (x + dx, y, z), (x + dx, y - 0.03, z)) for dx in (0.0, 0.06))


FRIDGE = (_lead(0.15, 0.348, 0.25, 0.055),)
WIDE_FRIDGE = (_lead(0.15, 0.362, 0.25, 0.055),)
BACKS = {
    "GI_Fridge_01": FRIDGE, "GI_Fridge_Modern_01": WIDE_FRIDGE, "GI_Fridge_Retro_01": (_lead(0.15, 0.35, 0.25, 0.055),),
    "GI_Fridge_Dispenser_01": WIDE_FRIDGE + (_pipe(FLEX, 0.014, (-0.2, 0.362, 0.5), (-0.2, 0.378, 0.5), (-0.2, 0.378, 0.12), (-0.26, 0.362, 0.12)),),
    "GI_Stove_01": (_pipe(BRASS, 0.03, (0.18, 0.32, 0.18), (0.18, 0.345, 0.18), (0.18, 0.345, 0.07)), _pipe("paint_yellow", 0.016,
                    (0.15, 0.345, 0.13), (0.21, 0.345, 0.13))),
    "GI_Microwave_01": (_lead(0.1, 0.196, 0.12, 0.045),),
    "GI_Toaster_01": (_lead(0.0, 0.077, 0.07, 0.03),),
    "GH_CoffeeMachine_01": (_lead(0.0, 0.175, 0.17, 0.045),),
    "GI_Washer_01": (_lead(-0.17, 0.333, 0.55, 0.05),
                     _pipe(FLEX, 0.022, (0.06, 0.333, 0.8), (0.06, 0.352, 0.8), (0.06, 0.352, 0.55), (0.12, 0.333, 0.55)),
                     _pipe(FLEX, 0.022, (0.16, 0.333, 0.8), (0.16, 0.352, 0.8), (0.16, 0.352, 0.62), (0.22, 0.333, 0.62)),
                     _pipe(METAL, 0.036, (0.2, 0.333, 0.16), (0.2, 0.358, 0.16), (0.2, 0.358, 0.46), (0.14, 0.358, 0.46), (0.14, 0.333, 0.46))),
    "GI_Dryer_01": (_lead(-0.19, 0.333, 0.62, 0.05),
                    ("duct", (0.1, 0.333, 0.27, 0.52))),
    "GH_Sink_Kitchen_01": (_trap(-0.2, 0.0, 0.704, 0.275),) + _stubs(-0.14, 0.275, 0.5),
    "GH_Sink_Bath_01": (_trap(0.0, 0.106, 0.62, 0.135),) + tuple(_pipe(BRASS, 0.016, (x, 0.135, 0.0), (x, 0.135, 0.76), (x, 0.11, 0.76))
                                                       for x in (-0.05, 0.09)),           # the supplies rise from the floor
    "GH_LabBench_01": (_trap(0.63, 0.02, 0.709, 0.348),) + _stubs(0.46, 0.348, 0.5),
    "GH_AirConditioner_01": (_lead(0.15, 0.233, 0.09, 0.04),),
    "GH_Toilet_01": (_pipe(BRASS, 0.016, (-0.14, 0.275, 0.45), (-0.14, 0.292, 0.45), (-0.14, 0.292, 0.15), (-0.14, 0.302, 0.15)),
                     _pipe(CHROME, 0.05, (-0.14, 0.298, 0.15), (-0.14, 0.306, 0.15))),
    "GI_VendingMachine_01": (_lead(0.25, 0.4, 0.25, 0.055),),
    "GH_Jukebox_01": (_lead(0.2, 0.341, 0.25, 0.055),),
    "GH_ArcadeUpright_01": (_lead(0.15, 0.41, 0.25, 0.055),), "GH_ArcadeUpright_02": (_lead(0.15, 0.41, 0.25, 0.055),),
    "GH_ArcadeUpright_03": (_lead(0.15, 0.39, 0.25, 0.055),), "GH_ArcadeUpright_04": (_lead(0.15, 0.307, 0.25, 0.035),),
    "GH_ArcadeUpright_05": (_lead(0.12, 0.29, 0.25, 0.05),), "GH_ArcadeRacer_01": (_lead(0.2, 0.71, 0.25, 0.055),),
    "GH_ArcadeCocktail_01": (_lead(0.0, 0.215, 0.42, 0.05),),
    "GH_Pinball_01": (_lead(0.15, 0.445, 0.88, 0.05),), "GH_Pinball_02": (_lead(0.15, 0.445, 0.88, 0.05),),
    "GH_Pinball_03": (_lead(0.15, 0.445, 0.88, 0.05),),
    "GH_ClawMachine_01": (_lead(0.2, 0.45, 0.25, 0.055),),
    "GH_AirHockey_01": (_lead(0.7, 0.57, 0.65, 0.045),),
    "GH_SkeeBall_01": (_lead(0.15, 1.39, 0.7, 0.055),),
    "GH_ServerRack_01": (_lead(0.15, 0.414, 0.25, 0.055),),
    "GH_Microscope_01": (_pipe(FLEX, 0.008, (0.0, 0.119, 0.02), (0.0, 0.15, 0.02), (0.04, 0.15, 0.02)), _pipe(FLEX, 0.02,
                         (0.035, 0.15, 0.02), (0.06, 0.15, 0.02))),
    "GO_Copier_01": (_lead(0.25, 0.35, 0.25, 0.055),),
    "GO_Printer_Desktop_01": (_lead(0.1, 0.19, 0.12, 0.04),),
    "GO_WaterCooler_01": (_lead(0.0, 0.17, 0.25, 0.045),),
    "GO_Shredder_01": (_lead(0.0, 0.13, 0.25, 0.045),),
}


def _run(p, colour, w, points):
    """Rods end to end through the points, a block filling each elbow."""
    for a, b in zip(points, points[1:]):
        props_lib.rod(p, colour, a, b, w=w)
    for point in points[1:-1]:
        p.box(colour, point, (w * 0.96, w * 0.96, w * 0.96))


def _cord(p, x, y, z, r):
    """The coil leaves the back at its top and ends in a two-pin plug."""
    turns = [pi / 2 - 2 * pi * k / 12 for k in range(11)]
    disc(p, BLACK, (x, y + 0.004, z + r), 0.011, 0.01, n=8)
    _run(p, FLEX, 0.008, [(x + r * cos(t), y + 0.0048, z + r * sin(t)) for t in turns])
    end = (x + r * cos(turns[-1]), z + r * sin(turns[-1]))
    block(p, BLACK, (end[0] - 0.014, y - 0.001, end[1] - 0.008), (end[0] + 0.014, y + 0.018, end[1] + 0.026), r=0.004, bev=0.002)
    for dx in (-0.006, 0.006):
        p.box(CHROME, (end[0] + dx, y + 0.009, end[1] + 0.033), (0.004, 0.008, 0.016))


def _duct(p, x, y, z0, z1, r=0.05):
    """A dryer's round exhaust duct: out of the back low down, up, and into the wall."""
    for z in (z0, z1):
        disc(p, METAL, (x, y + 0.03, z), r, 0.06, n=8)
        disc(p, CHROME, (x, y + 0.004, z), r + 0.012, 0.01, n=8)
    disc(p, METAL, (x, y + 0.06, (z0 + z1) / 2), r, z1 - z0 + 2 * r, n=8, axis="z")


def prop(name, back=None):
    """A new prop, with its leads and pipes already on its back (`back` names whose, when it is not the prop's own name)."""
    p = props_lib.Prop(name)
    for kind, args in BACKS.get(back or name, ()):
        {"cord": _cord, "duct": _duct, "pipe": _run}[kind](p, *args)
    return p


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


def _inside(point, outline):
    """Whether a 2D point lies within an outline (crossing count)."""
    crossings = sum(1 for a, b in zip(outline, outline[1:] + outline[:1])
                    if (a.y > point.y) != (b.y > point.y) and point.x < a.x + (b.x - a.x) * (point.y - a.y) / (b.y - a.y))
    return crossings % 2 == 1


def _tiles(base, marks):
    """The base outline cut along every mark's outline: (points, triangles, the number of the topmost outline over each triangle)."""
    points, edges, loops = [], [], []
    for outline in [base] + [outline for _, outline in marks]:
        start = len(points)
        points += [Vector((u, v)) for u, v in outline]
        loops.append(list(range(start, len(points))))
    found, _, triangles = geometry.delaunay_2d_cdt(points, edges, loops, 0, 1e-6)[:3]
    outlines = [[points[i] for i in loop] for loop in loops]
    out = []
    for tri in triangles:
        middle = (found[tri[0]] + found[tri[1]] + found[tri[2]]) / 3
        over = [k for k, outline in enumerate(outlines) if _inside(middle, outline)]
        if over and over[0] == 0:
            out.append((tri, over[-1]))
    return found, out


def painted(p, colour, outline, marks, place, facing, depth=None):
    """A flat face with its markings in it: stripes, art and print are colour in the surface, never shapes standing on it.

    outline and each mark's outline are 2D points; marks are (colour, outline), later ones over earlier ones, and a colour of None cuts a
    hole. place(u, v) gives the 3D point and facing the way the face looks. With `depth` (a vector from the face back into the body) it is a
    closed slab: the same face, its sides, a plain back and the walls of any hole."""
    points, triangles = _tiles(outline, marks)
    colours = [colour] + [c for c, _ in marks]
    kept = [(tri, colours[top]) for tri, top in triangles if colours[top] is not None]
    bm = bmesh.new()
    front = [bm.verts.new(Vector(place(u, v))) for u, v in points]
    faces = [(bm.faces.new([front[i] for i in tri]), c) for tri, c in kept]
    if depth is None:
        for face, _ in faces:
            face.normal_update()
            if face.normal.dot(Vector(facing)) < 0:
                face.normal_flip()
    else:
        back = [bm.verts.new(v.co + Vector(depth)) for v in front]
        faces += [(bm.faces.new([back[i] for i in tri[::-1]]), colour) for tri, _ in kept]
        count = {}
        for tri, _ in kept:
            for a, b in zip(tri, list(tri[1:]) + [tri[0]]):
                count[frozenset((a, b))] = count.get(frozenset((a, b)), []) + [(a, b)]
        faces += [(bm.faces.new((front[a], front[b], back[b], back[a])), colour) for a, b in (pair[0] for pair in count.values() if len(pair) == 1)]
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _pour(p, faces)
    bm.free()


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
