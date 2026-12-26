"""Small mesh-writing helpers for the fresh take on the people (fresh_people.py): one vertex list, a swatch per face and hand-written bone weights per
vertex, so every joint is weighted on purpose and not by distance.

Coordinates are the humanoid rig's: the character faces -Y, +X is its left, Z is up, metres, feet on z = 0."""

import math

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import common


def _split_edge(ring, ends, new):
    """The face in triangles with `new` on its edge between `ends`, or None when it has no such edge or has the point already. The triangles are the
    flat fan from its first corner (as a cut takes them), so that no other diagonal moves."""
    if new in ring or not any({a, b} == ends for a, b in zip(ring, ring[1:] + ring[:1])):
        return None
    out = []
    for k in range(1, len(ring) - 1):
        corners = [ring[0], ring[k], ring[k + 1]]
        at = next((j for j in range(3) if {corners[j], corners[(j + 1) % 3]} == ends), None)
        if at is None:
            out.append(corners)
        else:
            a, b, c = (corners[(at + j) % 3] for j in range(3))
            out += [[a, new, c], [new, b, c]]
    return out


class Skin:
    """Vertices with their weights, faces with their colours."""

    def __init__(self):
        self.verts, self.weights, self.faces, self.colours = [], [], [], []
        self.layers, self.layer = [], 0          # which piece each vertex belongs to (0 the skin)
        self.aims, self.groups, self.group, self.last = {}, [], 0, 0    # which connected surface each face belongs to, for telling its inside from its outside
        self.inlays = []                         # details cut into the surface, made when the mesh is
        self.normals = {}                        # faces lit as though they looked another way, to lie unseen on the surface under them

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

    def split_mirrored(self, first, keep_look=False):
        """Cut every quad made since face `first` into two triangles, the diagonals on the -x side mirroring those on the +x side: a bent quad cut the
        same way round on both sides leaves the two halves of a face centimetres apart. keep_look: light both halves as the quad was lit."""
        made = []
        for face, colour, group in zip(self.faces[first:], self.colours[first:], self.groups[first:]):
            if len(face) != 4:
                made.append((face, colour, group))
                continue
            a, b, c, d = face if sum(self.verts[i].x for i in face) > 0 else [*face[1:], face[0]]
            if keep_look:
                points = [self.verts[i] for i in face]
                flat = sum((p.cross(q) for p, q in zip(points, points[1:] + points[:1])), Vector()).normalized()
                self.normals[first + len(made)] = self.normals[first + len(made) + 1] = flat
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

    def inlay(self, first, outline, colour, where=None, axes=(0, 2), groove=0.0):
        """A detail that is the surface itself, so it can neither stand off it nor sink into it: the parts of the faces made since `first` that lie inside
        the outline (convex; in x and z, seen from the front, or the two `axes` named) are cut out of them and painted. where(middle of a face): whether
        that face is one to cut, by default every one. groove: how deep the painted part is cut in (metres): an old scar, not a stripe."""
        turn = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1]))
        self.inlays.append((range(first, len(self.faces)), list(outline) if turn > 0 else list(outline)[::-1], colour, where, axes, groove))

    def _split(self, ring, sides, made):
        """The two parts of a face either side of a line, as (ring on the + side or None, the other or None). sides: each corner's distance from it."""
        keep, drop = [], []
        for k, i in enumerate(ring):
            j, here, there = ring[(k + 1) % len(ring)], sides[k], sides[(k + 1) % len(ring)]
            if here >= -1e-7:
                keep.append(i)
            if here <= 1e-7:
                drop.append(i)
            if (here > 1e-7 and there < -1e-7) or (here < -1e-7 and there > 1e-7):
                key = (min(i, j), max(i, j), *(round(float(c), 5) for c in self.verts[i].lerp(self.verts[j], here / (here - there))))
                if key not in made:
                    made[key] = self._between(i, j, here / (here - there))
                keep.append(made[key])
                drop.append(made[key])
        return (keep if max(sides) > 1e-7 else None), (drop if min(sides) < -1e-7 else None)

    def _between(self, i, j, t):
        """A new vertex part t of the way from vertex i to j, moving as that much of each."""
        a, b = self.weights[i], self.weights[j]
        total_a, total_b = sum(a.values()), sum(b.values())
        weights = {bone: a.get(bone, 0.0) / total_a * (1 - t) + b.get(bone, 0.0) / total_b * t for bone in {**a, **b}}
        self.verts.append(self.verts[i].lerp(self.verts[j], t))
        self.weights.append(weights)
        self.layers.append(self.layers[i])
        return len(self.verts) - 1

    def _inside(self, ring, outline, axes, made):
        """(the part of the face inside the outline or None, the parts outside it)."""
        outside = []
        for a, b in zip(outline, outline[1:] + outline[:1]):
            u, v = b[0] - a[0], b[1] - a[1]
            sides = [u * (self.verts[i][axes[1]] - a[1]) - v * (self.verts[i][axes[0]] - a[0]) for i in ring]
            ring, rest = self._split(ring, sides, made)
            if rest:
                outside.append(rest)
            if not ring:
                return None, []
        return ring, outside

    def _cut(self, faces, colours, numbers):
        """Make the inlays in faces (with their colours and the number of the face each came from)."""
        made = {}
        for inlay in self.inlays:
            painted = self._paint(faces, colours, numbers, inlay, made)
            if inlay[-1]:                                    # a groove: the painted part is cut in
                for at in painted:
                    self._sink(faces, colours, numbers, at, inlay[-1])
        self._mend(faces, colours, numbers, made)

    def _paint(self, faces, colours, numbers, inlay, made):
        """Cut one inlay out of the faces and paint it; returns the places of the painted faces."""
        span, outline, colour, where, axes, _groove = inlay
        painted = []
        for at in range(len(faces)):
            if numbers[at] not in span or (where and not where(sum((self.verts[i] for i in faces[at]), Vector()) / len(faces[at]))):
                continue
            new = self._cut_face(faces[at], (outline, axes, made), colour, colours[at])
            if not new:
                continue
            (faces[at], colours[at]), rest = new[0], new[1:]
            painted += [at] if new[0][1] == colour else []
            for ring, paint in rest:
                painted += [len(faces)] if paint == colour else []
                faces.append(ring)
                colours.append(paint)
                numbers.append(numbers[at])
        return painted

    def _sink(self, faces, colours, numbers, at, depth):
        """The face as a shallow pit: its middle pushed in by depth, its corners where they were, so that the skin stays closed."""
        ring = faces[at]
        points = [self.verts[i] for i in ring]
        out = sum((a.cross(b) for a, b in zip(points, points[1:] + points[:1])), Vector()).normalized()
        middle = self._between(ring[0], ring[1], .5)
        self.verts[middle] = sum(points, Vector()) / len(points) - out * depth
        weights = {}
        for i in ring:
            for bone, value in self.weights[i].items():
                weights[bone] = weights.get(bone, 0.0) + value / sum(self.weights[i].values()) / len(ring)
        self.weights[middle] = weights
        sides = list(zip(ring, ring[1:] + ring[:1]))
        faces[at] = [*sides[0], middle]
        for a, b in sides[1:]:
            faces.append([a, b, middle])
            colours.append(colours[at])
            numbers.append(numbers[at])

    def _mend(self, faces, colours, numbers, made):
        """Split the faces beside a cut at the points the cut put on their edges, so that both sides share them: a point on one side only is shut at
        rest and opens as the skin bends. made: {(end, end, x, y, z): point}, in the order the points were made. A point's home is the first corners
        it came from: it is put into every edge between points of that home that it lies on, however many cuts crossed the same edge. Corners in the same
        place count as one, so that the face of a part that only meets the cut one (a trunk's lowest ring and the legs') is split too."""
        first = {}
        home = {i: {first.setdefault(tuple(round(float(c), 5) for c in v), i)} for i, v in enumerate(self.verts)}
        for (a, b, *_), new in made.items():
            home[new] = home[a] | home[b]
        used = {i for ring in faces for i in ring}
        for new in [point for point in made.values() if point in used]:
            for at in range(len(faces)):
                pieces = self._shared(faces[at], new, home)
                if pieces:
                    faces[at] = pieces[0]
                    faces += pieces[1:]
                    colours += [colours[at]] * (len(pieces) - 1)
                    numbers += [numbers[at]] * (len(pieces) - 1)

    def _shared(self, ring, new, home):
        """The face split at the point `new`, if the point lies on one of its edges between points of its home; else None."""
        ends = home[new]
        for a, b in zip(ring, ring[1:] + ring[:1]):
            if home.get(a, {a}) <= ends and home.get(b, {b}) <= ends and self._lies_on(new, a, b):
                return _split_edge(ring, {a, b}, new)
        return None

    def _lies_on(self, point, a, b):
        """Whether vertex `point` is on the edge from a to b, between its ends."""
        p, q, r = (self.verts[i] for i in (point, a, b))
        along, way = [r[k] - q[k] for k in range(3)], [p[k] - q[k] for k in range(3)]
        length = sum(c * c for c in along)
        t = sum(w * c for w, c in zip(way, along)) / length if length else 0.0
        return .001 < t < .999 and sum((w - c * t) ** 2 for w, c in zip(way, along)) < 1e-10

    def _cut_face(self, ring, inlay, colour, shade):
        """[(corners, swatch)] that one face is cut into by the inlay (outline, axes, made); empty when the inlay misses it."""
        outline, axes, made = inlay
        pieces = [[ring[0], ring[k], ring[k + 1]] for k in range(1, len(ring) - 1)]      # flat, so that a cut cannot bend them
        cut = [self._inside(piece, outline, axes, made) for piece in pieces]
        if not any(inner for inner, _outer in cut):
            return []
        new = []
        for piece, (inner, outer) in zip(pieces, cut):
            new += [(inner, colour), *((part, shade) for part in outer)] if inner else [(piece, shade)]
        return new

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

    def grow_head(self, size, pivot=(0.0, 0.0, 1.56), marks=False):
        """Scale everything on the Head bone about the chin; a vertex partly on it moves by that part. marks: the details cut into the head grow with
        it (they are cut later, from outlines drawn on the head as it was)."""
        centre = Vector(pivot)
        if marks:
            self.inlays = [self._grown(inlay, size, centre) for inlay in self.inlays]
        for i, weights in enumerate(self.weights):
            share = sum(weights.get(bone, 0.0) for bone in ("Head", "Eye_L", "Eye_R", "eyelid_l", "eyelid_r")) / sum(weights.values())
            self.verts[i] = centre + (self.verts[i] - centre) * (1.0 + (size - 1.0) * share)

    def surface(self, first=0):
        """A ray finder over the faces made since `first`: hit(x, z) is the y where a ray from the front meets them."""
        tree = BVHTree.FromPolygons(self.verts, self.faces[first:])

        def hit(x, z, fallback=0.0):
            loc = tree.ray_cast(Vector((x, -5.0, z)), Vector((0.0, 1.0, 0.0)))[0]
            return fallback if loc is None else loc.y

        return hit

    def _grown(self, inlay, size, centre):
        """The inlay as it lies on a head grown by size about centre; one on anything else comes back as it is."""
        span, outline, colour, where, axes, groove = inlay
        if not span or any(set(self.weights[i]) != {"Head"} for i in self.faces[span[0]]):
            return inlay
        outline = [tuple(centre[axis] + (value - centre[axis]) * size for axis, value in zip(axes, point)) for point in outline]
        there = where and (lambda c, where=where: where(centre + (c - centre) / size))
        return span, outline, colour, there, axes, groove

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

    def _light(self, me, numbers):
        """Give every face of me its own normal at all its corners, or the one asked for in self.normals."""
        looks = [self.normals.get(number) or poly.normal.copy() for poly, number in zip(me.polygons, numbers)]
        looks = [n if n.dot(poly.normal) >= 0 else -n for n, poly in zip(looks, me.polygons)]          # a face wound round after its normal was asked
        for poly in me.polygons:
            poly.use_smooth = True
        me.normals_split_custom_set([looks[poly.index][:] for poly in me.polygons for _ in poly.loop_indices])

    def make(self, name, coll, hidden=()):
        """The mesh object, flat shaded, normals out, painted from the palette and grouped by bone. hidden: face numbers to leave out."""
        me = bpy.data.meshes.new(name)
        turned = self.inward()                   # judged on every face: a lone patch left by hiding its neighbours says nothing about its own side
        faces = [list(face[::-1] if i in turned else face) for i, face in enumerate(self.faces)]
        colours, numbers = list(self.colours), list(range(len(faces)))
        self._cut(faces, colours, numbers)
        left_out = set(hidden)
        shown = [i for i, number in enumerate(numbers) if number not in left_out]
        used = sorted({v for i in shown for v in faces[i]})
        new = {old: at for at, old in enumerate(used)}
        me.from_pydata([self.verts[v][:] for v in used], [], [[new[v] for v in faces[i]] for i in shown])
        me.update()
        if self.normals:
            self._light(me, [numbers[i] for i in shown])
        uv = me.uv_layers.new(name="UVMap").data
        for poly, colour in zip(me.polygons, (colours[i] for i in shown)):
            poly.use_smooth = bool(self.normals)         # custom normals count only on smooth faces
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
