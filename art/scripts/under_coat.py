"""The hidden side of a coat of several skins. A throat is the trunk, a ruff on the neck and a mane over both, one closed skin in the other; where one is
orange and what covers it is white, the orange shows as soon as the neck bends far enough for the layers to slide (the fox lying down). So what nothing sees
as the animal stands is painted in the colour of the coat nearest to it that is seen: the layers may then slide without a wrong colour coming out.

A species opts in with "under_coat": how far ahead of the body's middle the painting begins (metres of the drawing). A face that is partly in sight is cut
along the edge of what covers it, on its own surface, so the shape stays as it was; what lies less than MARGIN under another skin is left alone (it comes in
sight in Idle and Walk).
"""
import bmesh
import collie_marks
import common
from mathutils import Vector
from mathutils.bvhtree import BVHTree

COAT = ("body", "neck", "mane")                  # the parts that are painted; the head covers them too. Not the legs: the top of one that reaches out is its own colour
MARGIN = 0.003                                   # metres of the drawing under another skin
SETTLED = "settled"                              # face attribute: `straighten` has given the face its colour
SIDE = 0.02                                      # metres from the middle: the sides of the trunk, not its back
GRID = 8                                         # a face is looked at in GRID x GRID places
STEPS = 24                                       # places along an edge
NEAR = 0.001                                     # metres: cuts this near each other, or a corner, are one
RAYS = (Vector((0.31, 0.11, 0.94)), Vector((0.93, 0.29, 0.21)), Vector((-0.27, -0.91, 0.32)))


def _grid(a, b, c, n=GRID):
    """The middles of the n x n small triangles of a triangle, and their corners."""
    def at(i, j):
        return a + (b - a) * (i / n) + (c - a) * (j / n)
    for i in range(n):
        for j in range(n - i):
            yield at(i + 1 / 3, j + 1 / 3), (at(i, j), at(i + 1, j), at(i, j + 1))
            if i + j < n - 1:
                yield at(i + 2 / 3, j + 2 / 3), (at(i + 1, j), at(i + 1, j + 1), at(i, j + 1))


class _Layers:
    """The skins as the animal stands: whether a place of one lies under another, and the colour of the coat in sight nearest to a place."""

    def __init__(self, mesh):
        codes = {code: name for code, name in enumerate(collie_marks.REGIONS, 1) if name in (*COAT, "head")}
        points, uv = [v.co.copy() for v in mesh.vertices], mesh.uv_layers.active.data
        self.part = [item.value for item in mesh.attributes[collie_marks.PART].data]
        mesh.calc_loop_triangles()
        self.triangles = [t for t in mesh.loop_triangles if self.part[t.polygon_index] in codes]
        self.trees = {}
        for code in codes:
            faces = [tuple(t.vertices) for t in self.triangles if self.part[t.polygon_index] == code]
            if faces:
                self.trees[code] = BVHTree.FromPolygons(points, faces)
        self.colour = [tuple(uv[poly.loop_start].uv) for poly in mesh.polygons]
        corners, self.seen = [], []
        for t in self.triangles:
            for middle, small in _grid(*(points[i] for i in t.vertices)):
                if codes[self.part[t.polygon_index]] in COAT and not self.under(middle, self.part[t.polygon_index], 0.0):
                    corners.extend(small)
                    self.seen.append(self.colour[t.polygon_index])
        self.sight = BVHTree.FromPolygons(corners, [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(self.seen))])

    def under(self, p, own, margin=MARGIN):
        """Whether the place p of part `own` lies `margin` deep in another skin."""
        for code, tree in self.trees.items():
            if code == own:
                continue
            hits = 0
            for ray in RAYS:
                _, normal, _, _ = tree.ray_cast(p, ray)
                hits += normal is not None and normal.dot(ray) > 0
            if hits >= 2 and tree.find_nearest(p)[3] >= margin:
                return True
        return False

    def wanted(self, p, own, colour):
        """The colour a hidden place should have, None where it stays as it is."""
        if not self.under(p, own):
            return None
        near = self.seen[self.sight.find_nearest(p)[2]]
        return None if common.swatch_of_uv(*near) == common.swatch_of_uv(*colour) else near


def _runs(flags):
    """[(first, how many, flag)] of the stretches of equal flags round a ring."""
    n = len(flags)
    start = next((i for i in range(n) if flags[i] != flags[i - 1]), None)
    if start is None:
        return [(0, n, flags[0])]
    runs = []
    for k in range(n):
        i = (start + k) % n
        if runs and runs[-1][2] == flags[i]:
            runs[-1][1] += 1
        else:
            runs.append([i, 1, flags[i]])
    return [tuple(run) for run in runs]


class _Painter:
    """Cuts and paints one mesh."""

    def __init__(self, obj, ahead):
        self.mesh = obj.data
        self.layers = _Layers(self.mesh)
        self.bm = bmesh.new()
        self.bm.from_mesh(self.mesh)
        self.verts = list(self.bm.verts)
        self.uv, self.part = self.bm.loops.layers.uv.active, self.bm.faces.layers.int[collie_marks.PART]
        codes = {collie_marks.REGIONS.index(name) + 1 for name in COAT}
        settled = self.bm.faces.layers.int.get(SETTLED)
        self.faces = self._three_cornered([f for f in self.bm.faces if f[self.part] in codes and not (settled and f[settled]) and min(v.co.y for v in f.verts) < -ahead])

    def _look(self, face, p):
        return self.layers.wanted(p, face[self.part], tuple(face.loops[0][self.uv].uv))

    def _three_cornered(self, faces):
        """The faces that hide another colour, cut in the triangles the exporter draws them in."""
        diagonals = {}
        for t in self.layers.triangles:
            diagonals.setdefault(t.polygon_index, []).append(tuple(t.vertices))
        out = []
        for face, triangles in [(face, diagonals[face.index]) for face in faces]:             # (taken first: a cut numbers the faces anew)
            if not any(self._look(face, p) for t in triangles for p, _ in _grid(*(self.verts[i].co for i in t))):
                continue
            if len(triangles) > 2:                                 # the lid of a sleeve: its rim is in sight, its middle is not
                out.extend(self._fan(face))
                continue
            out.append(face)
            if len(triangles) == 2:
                a, b = (self.verts[i] for i in set(triangles[0]) & set(triangles[1]))
                out.append(bmesh.utils.face_split(face, a, b)[0])
        return out

    def _fan(self, face):
        """A many-cornered face cut from its middle, which goes with the bones as its corners do on average."""
        corners, bones = list(face.verts), self.bm.verts.layers.deform.active
        fan = bmesh.ops.poke(self.bm, faces=[face])
        shares = {}
        for v in corners:
            for bone, share in v[bones].items():
                shares[bone] = shares.get(bone, 0.0) + share / len(corners)
        middle = fan["verts"][0][bones]
        middle.clear()
        for bone, share in shares.items():
            middle[bone] = share
        return fan["faces"]

    def _changes(self, face, a, b):
        """How far from a to b the wanted colour changes along an edge of the face."""
        def look(t):
            return self._look(face, a.lerp(b, t))
        places = [min(max(k / STEPS, 1e-3), 1 - 1e-3) for k in range(STEPS + 1)]
        looks = [look(t) for t in places]
        out = []
        for low, high, before, after in zip(places, places[1:], looks, looks[1:]):
            if before == after:
                continue
            for _ in range(8):
                half = (low + high) / 2
                low, high = (half, high) if look(half) == before else (low, half)
            out.append((low + high) / 2)
        return out

    def _cut_edges(self):
        edges = {}
        for face in self.faces:
            for edge in face.edges:
                a, b = edge.verts
                edges.setdefault(edge, []).extend(self._changes(face, a.co, b.co))
        for edge, changes in edges.items():
            (a, b), near = edge.verts, NEAR / edge.calc_length()
            kept = []
            for t in sorted(changes):
                if near < t < 1 - near and (not kept or t - kept[-1] >= near):
                    kept.append(t)
            last = 1.0
            for t in reversed(kept):                               # from b's end, so that what is left always runs from a
                b = bmesh.utils.edge_split(self.bm.edges.get((a, b)), a, t / last)[1]
                last = t

    def _paint(self, face, colour):
        """Give the face the colour, unless some of it is in sight."""
        first, *rest = (v.co for v in face.verts)
        if all(self.layers.under(p, face[self.part], MARGIN / 2) for b, c in zip(rest, rest[1:]) if (b - first).cross(c - first).length > 1e-9
               for p, _ in _grid(first, b, c, 5)):
            for loop in face.loops:
                loop[self.uv].uv = colour
            return True
        return False

    def _pieces(self, face):
        """[(face, colour)] of what is hidden of the face, cut off along straight lines between the places where the wanted colour changes."""
        ring = list(face.verts)
        n = len(ring)
        out = []
        for first, count, colour in _runs([self._look(face, (ring[i].co + ring[(i + 1) % n].co) / 2) for i in range(n)]):
            if colour is None or count == 1:
                continue
            if count >= n - 1:                                     # all its edges but one at most: the whole face
                out.append((face, colour))
                continue
            corners = {ring[(first + k) % n] for k in range(count + 1)}
            a, b = ring[first], ring[(first + count) % n]
            whole = next(f for f in a.link_faces if corners <= set(f.verts) and f[self.part] == face[self.part])
            new = bmesh.utils.face_split(whole, a, b)[0]
            out.append((new if corners == set(new.verts) else whole, colour))
        return out

    @staticmethod
    def _bent(face):
        """Whether the face has a corner on the straight line between those beside it."""
        ring = [v.co for v in face.verts]
        return len(ring) > 3 and any((b - a).cross(c - b).length < 1e-4 * (b - a).length * (c - b).length for a, b, c in zip(ring, ring[1:] + ring[:1], ring[2:] + ring[:2]))

    def run(self):
        """Paint; returns (faces painted, faces of which some was in sight after all)."""
        self._cut_edges()
        done = [self._paint(piece, colour) for face in self.faces for piece, colour in self._pieces(face)]
        # the exporter would make triangles without area of the points along an edge
        bmesh.ops.triangulate(self.bm, faces=[f for f in self.bm.faces if self._bent(f)], quad_method="BEAUTY", ngon_method="BEAUTY")
        self.bm.normal_update()
        self.bm.to_mesh(self.mesh)
        self.bm.free()
        self.mesh.update()
        return sum(done), len(done) - sum(done)


def straighten(obj, edge, coat, bib):
    """Give the pale chest one edge over the shoulders: what of the trunk's sides of colour `coat` lies ahead of and under the line `edge` (places (y, z) from the
    back to the front, metres of the drawing; the last stretch goes on) becomes `bib`, on both sides, cut on the surface. `paint` leaves these faces alone."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    uv, part = bm.loops.layers.uv.active, bm.faces.layers.int[collie_marks.PART]
    settled = bm.faces.layers.int.new(SETTLED)
    trunk, spots = collie_marks.REGIONS.index("body") + 1, {common.swatch_of_uv(*f.loops[0][uv].uv): f.loops[0][uv].uv.copy() for f in bm.faces}
    for f in bm.faces:
        f[settled] = (f[part] == trunk and common.swatch_of_uv(*f.loops[0][uv].uv) == common.swatch_index(coat)
                      and max(v.co.y for v in f.verts) < edge[0][0] + NEAR and min(abs(v.co.x) for v in f.verts) > SIDE)

    def cut(at, normal):
        faces = [f for f in bm.faces if f[settled]]
        around = [*faces, *{e for f in faces for e in f.edges}, *{v for f in faces for v in f.verts}]
        bmesh.ops.bisect_plane(bm, geom=around, dist=NEAR / 10, plane_co=at, plane_no=normal)

    lines = []
    for n, (a, b) in enumerate(zip(edge, edge[1:])):
        at, normal = Vector((0.0, *a)), Vector((0.0, a[1] - b[1], b[0] - a[0])).normalized()             # down and ahead
        lines.append((a[0], at, normal))
        cut(at, normal)
        if n:
            cut(at, Vector((0.0, 1.0, 0.0)))
    for face in [f for f in bm.faces if f[settled]]:
        middle = face.calc_center_median()
        _, at, normal = [line for line in lines if middle.y < line[0] + NEAR][-1]
        if (middle - at).dot(normal) > 0.0:
            for loop in face.loops:
                loop[uv].uv = spots[common.swatch_index(bib)]
    bm.to_mesh(obj.data)
    bm.free()


def paint(obj, ahead):
    """Paint the hidden side of the coat of `obj` (skinned, its faces tagged by collie_marks.tag), ahead of `ahead` metres before its middle."""
    return _Painter(obj, ahead).run()
