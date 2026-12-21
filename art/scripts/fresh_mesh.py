"""Small mesh-writing helpers for the fresh take on the people (fresh_people.py): one vertex list, a swatch per face and hand-written bone weights per
vertex, so every joint is weighted on purpose and not by distance.

Coordinates are the humanoid rig's: the character faces -Y, +X is its left, Z is up, metres, feet on z = 0."""

import math

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import common


class Skin:
    """Vertices with their weights, faces with their colours."""

    def __init__(self):
        self.verts, self.weights, self.faces, self.colours = [], [], [], []
        self.layers, self.layer = [], 0          # which piece each vertex belongs to (0 the skin)

    def vert(self, co, weights):
        self.verts.append(Vector(co))
        self.weights.append({weights: 1.0} if isinstance(weights, str) else weights)
        self.layers.append(self.layer)
        return len(self.verts) - 1

    def face(self, indices, colour):
        self.faces.append(list(indices))
        self.colours.append(colour)

    def loft(self, rings, colour, weights, caps=(True, True)):
        """Join rings of points (all the same count). colour is a swatch name or fn(band, side) -> name; weights is a bone name, a dict, or
        fn(point, ring) -> either."""
        pick = colour if callable(colour) else lambda _b, _s: colour
        rows = []
        for i, ring in enumerate(rings):
            rows.append([self.vert(p, weights(Vector(p), i) if callable(weights) else weights) for p in ring])
        n = len(rows[0])
        for i, (a, b) in enumerate(zip(rows, rows[1:])):
            for s in range(n):
                t = (s + 1) % n
                self.face((a[s], a[t], b[t], b[s]), pick(i, s))
        if caps[0]:
            self.face(rows[0], pick(0, 0))
        if caps[1]:
            self.face(rows[-1][::-1], pick(len(rows) - 2, 0))
        return rows

    def solid(self, points, faces, colour, weights):
        ids = [self.vert(p, weights) for p in points]
        for f in faces:
            self.face([ids[i] for i in f], colour)

    def plate(self, outline, back, colour, weights):
        """A thin solid: the outline (a list of points) and the same outline moved by `back`."""
        n = len(outline)
        front = [Vector(p) for p in outline]
        pts = front + [p + Vector(back) for p in front]
        faces = [list(range(n)), list(range(2 * n - 1, n - 1, -1))]
        faces += [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)]
        self.solid(pts, faces, colour, weights)

    def shell(self, first, chosen, colour, thick, weights):
        """A layer over some faces already made (hair): those for which chosen(centre, face number) is true, counting from face `first`, pushed out along
        their normals by thick and closed round the edge. Faces must already wind outwards."""
        sel = []
        for number, f in enumerate(self.faces[first:], first):
            c = sum((self.verts[i] for i in f), Vector()) / len(f)
            if chosen(c, number):
                sel.append(f)
        normals = {}
        for f in sel:
            a, b, c = (self.verts[i] for i in f[:3])
            d = self.verts[f[-1]]
            n = (c - a).cross(d - b) if len(f) == 4 else (b - a).cross(c - a)
            for i in f:
                normals[i] = normals.get(i, Vector()) + n.normalized()
        out = {i: self.vert(self.verts[i] + n.normalized() * thick, weights or self.weights[i]) for i, n in normals.items()}
        edges = {(f[k], f[(k + 1) % len(f)]) for f in sel for k in range(len(f))}
        for f in sel:
            self.face([out[i] for i in f], colour)
        for a, b in edges:
            if (b, a) not in edges:
                self.face((a, b, out[b], out[a]), colour)

    def grow_head(self, size, pivot=(0.0, 0.0, 1.56)):
        """Scale everything on the Head bone about the chin; a vertex partly on it moves by that part."""
        centre = Vector(pivot)
        for i, weights in enumerate(self.weights):
            share = weights.get("Head", 0.0) / sum(weights.values())
            self.verts[i] = centre + (self.verts[i] - centre) * (1.0 + (size - 1.0) * share)

    def surface(self, first=0):
        """A ray finder over the faces made since `first`: hit(x, z) is the y where a ray from the front meets them."""
        tree = BVHTree.FromPolygons(self.verts, self.faces[first:])

        def hit(x, z, fallback=0.0):
            loc = tree.ray_cast(Vector((x, -5.0, z)), Vector((0.0, 1.0, 0.0)))[0]
            return fallback if loc is None else loc.y

        return hit

    def make(self, name, coll, hidden=()):
        """The mesh object, flat shaded, normals out, painted from the palette and grouped by bone. hidden: face numbers to leave out."""
        me = bpy.data.meshes.new(name)
        shown = [i for i in range(len(self.faces)) if i not in set(hidden)]
        used = sorted({v for i in shown for v in self.faces[i]})
        new = {old: at for at, old in enumerate(used)}
        me.from_pydata([self.verts[v][:] for v in used], [], [[new[v] for v in self.faces[i]] for i in shown])
        me.update()
        uv = me.uv_layers.new(name="UVMap").data
        for poly, colour in zip(me.polygons, (self.colours[i] for i in shown)):
            poly.use_smooth = False
            idx = common.swatch_index(colour)
            u, v = (idx % common.GRID + 0.5) / common.GRID, 1.0 - (idx // common.GRID + 0.5) / common.GRID
            for li in poly.loop_indices:
                uv[li].uv = (u, v)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(common.palette_material())
        obj = bpy.data.objects.new(name, me)
        obj["layers"] = [self.layers[v] for v in used]
        coll.objects.link(obj)
        for i, w in enumerate(self.weights[v] for v in used):
            total = sum(w.values())
            for bone, value in w.items():
                group = obj.vertex_groups.get(bone) or obj.vertex_groups.new(name=bone)
                group.add([i], value / total, "REPLACE")
        return obj


def ellipse(centre, a, b, n, axis_a, axis_b, power=1.0, turn=0.5):
    """A ring of n points round centre in the plane of axis_a and axis_b, radii a and b. power below 1 squares it off; turn is in steps."""
    c, u, v = Vector(centre), Vector(axis_a), Vector(axis_b)
    out = []
    for k in range(n):
        t = 2 * math.pi * (k + turn) / n
        cs, sn = math.cos(t), math.sin(t)
        out.append(c + u * (a * math.copysign(abs(cs) ** power, cs)) + v * (b * math.copysign(abs(sn) ** power, sn)))
    return out


def mirrored(half):
    """A closed ring from its +X half, which runs from the front centre to the back centre."""
    left = [(-x, y, z) for x, y, z in half[-2:0:-1]]
    return [Vector(p) for p in list(half) + left]


def blend(value, stops):
    """Weights along one axis: stops is [(position, bone), ...] in rising order; between two stops the weights mix."""
    if value <= stops[0][0]:
        return {stops[0][1]: 1.0}
    for (a, bone_a), (b, bone_b) in zip(stops, stops[1:]):
        if value <= b:
            t = (value - a) / (b - a)
            if bone_a == bone_b:
                return {bone_a: 1.0}
            return {bone_a: 1.0 - t, bone_b: t}
    return {stops[-1][1]: 1.0}
