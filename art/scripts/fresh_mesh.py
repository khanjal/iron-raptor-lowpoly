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
        self.aims, self.groups, self.group, self.last = {}, [], 0, 0    # which connected surface each face belongs to, for telling its inside from its outside

    def vert(self, co, weights):
        self.verts.append(Vector(co))
        self.weights.append({weights: 1.0} if isinstance(weights, str) else weights)
        self.layers.append(self.layer)
        return len(self.verts) - 1

    def face(self, indices, colour):
        self.faces.append(list(indices))
        self.colours.append(colour)
        self.groups.append(self.group)

    def aim(self, start, way):
        """Say which way the faces from number start on look: for an open strip, whose own shape does not tell its two sides apart."""
        for i in range(start, len(self.faces)):
            self.aims[i] = Vector(way)

    def part(self):
        """Start a surface of its own; returns its number (set self.group to it again to add to it later)."""
        self.last += 1
        self.group = self.last
        return self.group

    def loft(self, rings, colour, weights, caps=(True, True)):
        """Join rings of points (all the same count). colour is a swatch name or fn(band, side) -> name; weights is a bone name, a dict, or
        fn(point, ring) -> either."""
        pick = colour if callable(colour) else lambda _b, _s: colour
        self.part()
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

    def fork(self, top, crotch, legs):
        """Waist, seat and both thighs as one skin. top: rings from the waist down to the hips, each (twelve points, weights(point), the colour of the
        band above it); crotch: (point, weights); legs: for the +x and then the -x side, rings from the upper thigh down, each (eight points as leg_round
        gives them, weights(point), colour). Each thigh grows out of half the hip ring and the crotch, so the two share the front, back and crotch."""
        self.part()
        above = None
        for points, weights, colour in top:
            ring = [self.vert(p, weights(p)) for p in points]
            if above:
                self.bridge(above, ring, colour)
            above = ring
        under = self.vert(crotch[0], crotch[1])
        for half, rings in zip((range(7), (0, 11, 10, 9, 8, 7, 6)), legs):
            last = [*(above[k] for k in half), under]
            for points, weights, colour in rings:
                ring = [self.vert(p, weights(p)) for p in points]
                self.bridge(last, ring, colour)
                last = ring

    def bridge(self, near, far, colour):
        """The quads between two closed rings of vertex numbers."""
        for k in range(len(near)):
            t = (k + 1) % len(near)
            self.face((near[k], near[t], far[t], far[k]), colour)

    def split_mirrored(self, first):
        """Cut every quad made since face `first` into two triangles, the diagonals on the -x side mirroring those on the +x side: a bent quad cut the
        same way round on both sides leaves the two halves of a face centimetres apart."""
        made = []
        for face, colour, group in zip(self.faces[first:], self.colours[first:], self.groups[first:]):
            if len(face) != 4:
                made.append((face, colour, group))
                continue
            a, b, c, d = face if sum(self.verts[i].x for i in face) > 0 else [*face[1:], face[0]]
            made += [([a, b, c], colour, group), ([a, c, d], colour, group)]
        self.faces[first:], self.colours[first:], self.groups[first:] = (list(column) for column in zip(*made))

    def solid(self, points, faces, colour, weights):
        self.part()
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
        self.part()
        for f in sel:
            self.face([out[i] for i in f], colour)
        for a, b in edges:
            if (b, a) not in edges:
                self.face((a, b, out[b], out[a]), colour)

    def grow_head(self, size, pivot=(0.0, 0.0, 1.56)):
        """Scale everything on the Head bone about the chin; a vertex partly on it moves by that part."""
        centre = Vector(pivot)
        for i, weights in enumerate(self.weights):
            share = sum(weights.get(bone, 0.0) for bone in ("Head", "Eye_L", "Eye_R")) / sum(weights.values())
            self.verts[i] = centre + (self.verts[i] - centre) * (1.0 + (size - 1.0) * share)

    def surface(self, first=0):
        """A ray finder over the faces made since `first`: hit(x, z) is the y where a ray from the front meets them."""
        tree = BVHTree.FromPolygons(self.verts, self.faces[first:])

        def hit(x, z, fallback=0.0):
            loc = tree.ray_cast(Vector((x, -5.0, z)), Vector((0.0, 1.0, 0.0)))[0]
            return fallback if loc is None else loc.y

        return hit

    def inward(self):
        """The numbers of the faces wound the wrong way round, so that their front faces into the solid. Judged one surface at a time."""
        surfaces = {}
        for i, group in enumerate(self.groups):
            surfaces.setdefault(group, []).append(i)
        out = set()
        for numbers in surfaces.values():
            out |= self._inward_of(numbers)
        out -= set(self.aims)
        return out | {i for i, way in self.aims.items() if self._normal(i).dot(way) < 0}

    def _normal(self, i):
        """The way face i looks as it is wound."""
        points = [self.verts[v] for v in self.faces[i]]
        return sum((a.cross(b) for a, b in zip(points, points[1:] + points[:1])), Vector())

    def _inward_of(self, numbers):
        bm = bmesh.new()
        verts, made = {}, {}
        for i in numbers:
            face = self.faces[i]
            corners = [verts.get(v) or verts.setdefault(v, bm.verts.new(self.verts[v])) for v in face]
            if len(set(face)) == len(face) and bm.faces.get(corners) is None:
                made[i] = bm.faces.new(corners)
        bm.normal_update()
        before = {i: face.normal.copy() for i, face in made.items()}
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.normal_update()
        out = {i for i, face in made.items() if face.normal.dot(before[i]) < 0}
        # an open surface (a bowl, a tube) can come out consistent but turned in: on the whole its faces must look away from its middle
        middle = sum((v.co for v in bm.verts), Vector()) / max(len(bm.verts), 1)
        if sum(face.calc_area() * face.normal.dot(face.calc_center_median() - middle) for face in bm.faces) < 0:
            out = set(made) - out
        bm.free()
        return out

    def make(self, name, coll, hidden=()):
        """The mesh object, flat shaded, normals out, painted from the palette and grouped by bone. hidden: face numbers to leave out."""
        me = bpy.data.meshes.new(name)
        shown = [i for i in range(len(self.faces)) if i not in set(hidden)]
        used = sorted({v for i in shown for v in self.faces[i]})
        new = {old: at for at, old in enumerate(used)}
        turned = self.inward()                   # judged on every face: a lone patch left by hiding its neighbours says nothing about its own side
        me.from_pydata([self.verts[v][:] for v in used], [], [[new[v] for v in (self.faces[i][::-1] if i in turned else self.faces[i])] for i in shown])
        me.update()
        uv = me.uv_layers.new(name="UVMap").data
        for poly, colour in zip(me.polygons, (self.colours[i] for i in shown)):
            poly.use_smooth = False
            idx = common.swatch_index(colour)
            u, v = (idx % common.GRID + 0.5) / common.GRID, 1.0 - (idx // common.GRID + 0.5) / common.GRID
            for li in poly.loop_indices:
                uv[li].uv = (u, v)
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


def leg_round(sgn, x, y, rx, ry, z):
    """Eight points round a leg whose middle is (sgn * x, y): from the inner front, by the front, the outer side and the back, to the inside."""
    angles = (math.radians(45 * k - 135) for k in range(8))
    return [Vector((sgn * max(.003, x + rx * math.cos(a)), y + ry * math.sin(a), z)) for a in angles]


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
