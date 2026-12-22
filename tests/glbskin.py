"""Read a GLB with real blended skinning (up to four bones a vertex, as the sea animals are), on top of tests/glbrig.py. Standard library only.

A shell is one connected surface: corners in one place with the same weights are welded. Each face keeps its palette swatch, read from its UV.
Positions are metres, glTF axes (Y up).
"""
from tests import glbrig

GRID = 16                        # the palette image is GRID x GRID swatches (art/scripts/common.py)


class Shell(glbrig.Part):
    def __init__(self, bone, points, faces, weights, swatches):
        super().__init__(bone, points, faces)
        self.weights = weights
        self.swatches = swatches
        self.blend = None                # worked out on first use


def _indexed(doc, binary, prim, corners, welded, points, weights, uv):
    """(triangles, swatches) of a primitive: corners in one place with the same weights become one vertex of `points`."""
    ids = []
    for p, pairs in corners:
        key = (tuple(round(c, 6) for c in p), pairs)
        if key not in welded:
            welded[key] = len(points)
            points.append(p)
            weights.append(pairs)
        ids.append(welded[key])
    index = [i[0] for i in glbrig.accessor(doc, binary, prim["indices"])]
    tris = [(ids[index[i]], ids[index[i + 1]], ids[index[i + 2]]) for i in range(0, len(index), 3)]
    colours = [int(uv[index[i]][1] * GRID) * GRID + int(uv[index[i]][0] * GRID) for i in range(0, len(index), 3)]
    return tris, colours


def _blend(flat, pairs):
    """The weighted sum of the bones' matrices (each twelve numbers) by the (bone, weight) pairs."""
    bone, w = pairs[0]
    if w == 1.0:
        return flat[bone]
    sums = [v * w for v in flat[bone]]
    for bone, w in pairs[1:]:
        sums = [s + v * w for s, v in zip(sums, flat[bone])]
    return sums


def _only_bone(own, n):
    """The one bone a shell follows; a shell that bends (or has no bones) gets a number of its own, so it is never "rigid together" with another."""
    bones = {pairs[0][0] for pairs in own if len(pairs) == 1}
    if len(bones) == 1 and all(len(pairs) == 1 for pairs in own):
        return bones.pop()
    return -1 - n


class Model(glbrig.Model):
    def _parts(self):
        welded, points, weights, faces, swatches = {}, [], [], [], []
        for mesh in self.doc["meshes"]:
            for prim in mesh["primitives"]:
                tris, colours = self._triangles(prim, welded, points, weights)
                faces.extend(tris)
                swatches.extend(colours)
        root = list(range(len(points)))

        def find(a):
            while root[a] != a:
                root[a] = root[root[a]]
                a = root[a]
            return a

        for f in faces:
            root[find(f[1])] = find(f[0])
            root[find(f[2])] = find(f[0])
        shells = {}
        for f, colour in zip(faces, swatches):
            shells.setdefault(find(f[0]), []).append((f, colour))
        return [self._shell(n, rows, points, weights) for n, rows in enumerate(shells.values())]

    def _triangles(self, prim, welded, points, weights):
        attributes = prim["attributes"]
        position, joints, weight, uv = (glbrig.accessor(self.doc, self.binary, attributes[a]) for a in ("POSITION", "JOINTS_0", "WEIGHTS_0", "TEXCOORD_0"))
        corners = []
        for p, j, w in zip(position, joints, weight):
            total = sum(w) or 1.0
            corners.append((p, tuple(sorted((bone, round(x / total, 4)) for bone, x in zip(j, w) if x > 0))))
        return _indexed(self.doc, self.binary, prim, corners, welded, points, weights, uv)

    def _shell(self, n, rows, points, weights):
        used = sorted({i for f, _ in rows for i in f})
        local = {v: i for i, v in enumerate(used)}
        own = [weights[v] for v in used]
        bone = _only_bone(own, n)
        return Shell(bone, [points[v] for v in used], [tuple(local[i] for i in f) for f, _ in rows], own, [c for _, c in rows])

    def _matrices(self, part, pose):
        """The blended matrix of each set of weights a shell uses (as twelve numbers), and which of them each vertex takes. Weights of zero were left out
        when the file was read."""
        if part.blend is None:
            kinds = {}
            part.blend = ([], [kinds.setdefault(pairs, len(kinds)) for pairs in part.weights])
            part.blend[0].extend(kinds)
        kinds, which = part.blend
        flat = {bone: [*m[0], *m[1], *m[2]] for bone, m in enumerate(pose)}
        matrices = [_blend(flat, pairs) for pairs in kinds]
        return matrices, which

    def skinned(self, pose):
        """The points of every shell in a pose, each vertex blended between its bones."""
        out = []
        for part in self.parts:
            matrices, which = self._matrices(part, pose)
            placed = []
            for (x, y, z), k in zip(part.points, which):
                m = matrices[k]
                placed.append((m[0] * x + m[1] * y + m[2] * z + m[3], m[4] * x + m[5] * y + m[6] * z + m[7],
                               m[8] * x + m[9] * y + m[10] * z + m[11]))
            out.append(placed)
        return out

    def lowest(self, pose):
        """The lowest point (Y) of the model in a pose; only the heights are worked out."""
        low = float("inf")
        for part in self.parts:
            matrices, which = self._matrices(part, pose)
            low = min(low, min(m[4] * x + m[5] * y + m[6] * z + m[7] for (x, y, z), m in zip(part.points, map(matrices.__getitem__, which))))
        return low


class Posed(glbrig.Posed):
    """One model in one pose. The box round each face and edge is worked out once, the first time the shell is compared."""

    def __init__(self, model, pose):
        self.parts = model.parts
        self.points = model.skinned(pose)
        self.boxes = [([min(c) for c in zip(*points)], [max(c) for c in zip(*points)]) for points in self.points]
        self._faces, self._edges = {}, {}

    def _boxed(self, cache, i, rows):
        """[(index, box as six numbers)] of the faces or edges of shell i."""
        if i not in cache:
            points = self.points[i]
            cache[i] = [(n, _box([points[v] for v in row])) for n, row in enumerate(rows)]
        return cache[i]

    def crossing(self, i, j):
        """As glbrig.Posed.crossing: the first edge of part i through a face of part j, faces and edges outside the shared box left out."""
        (a, b), (c, d) = self.boxes[i], self.boxes[j]
        shared = (max(a[0], c[0]), max(a[1], c[1]), max(a[2], c[2]), min(b[0], d[0]), min(b[1], d[1]), min(b[2], d[2]))
        faces = [row for row in self._boxed(self._faces, j, self.parts[j].faces) if _overlap(row[1], shared)]
        if not faces:
            return None
        for e, box in self._boxed(self._edges, i, self.parts[i].edges):
            if not _overlap(box, shared):
                continue
            for f, other in faces:
                if _overlap(box, other) and self.crosses(i, e, j, f):
                    return i, e, j, f
        return None


def _box(points):
    xs, ys, zs = zip(*points)
    return min(xs), min(ys), min(zs), max(xs), max(ys), max(zs)


def _overlap(a, b):
    return a[0] <= b[3] and b[0] <= a[3] and a[1] <= b[4] and b[1] <= a[4] and a[2] <= b[5] and b[2] <= a[5]


class Static(Model):
    """A GLB without a rig: the same shells, one place each (no weights, no clips)."""

    def __init__(self, path):
        self.doc, self.binary = glbrig.read(path)
        self.parts = self._parts()

    def _triangles(self, prim, welded, points, weights):
        attributes = prim["attributes"]
        position, uv = (glbrig.accessor(self.doc, self.binary, attributes[a]) for a in ("POSITION", "TEXCOORD_0"))
        return _indexed(self.doc, self.binary, prim, [(p, ()) for p in position], welded, points, weights, uv)


def volume(shell):
    """The signed volume of a closed shell: positive when its faces look out."""
    return sum(glbrig.dot(shell.points[a], glbrig.cross(shell.points[b], shell.points[c])) for a, b, c in shell.faces) / 6.0
