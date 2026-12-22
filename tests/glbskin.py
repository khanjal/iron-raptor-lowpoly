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
        ids = []
        for p, j, w in zip(position, joints, weight):
            total = sum(w) or 1.0
            pairs = tuple(sorted((bone, round(x / total, 4)) for bone, x in zip(j, w) if x > 0))
            key = (tuple(round(c, 6) for c in p), pairs)
            if key not in welded:
                welded[key] = len(points)
                points.append(p)
                weights.append(pairs)
            ids.append(welded[key])
        index = [i[0] for i in glbrig.accessor(self.doc, self.binary, prim["indices"])]
        tris = [(ids[index[i]], ids[index[i + 1]], ids[index[i + 2]]) for i in range(0, len(index), 3)]
        colours = [int(uv[index[i]][1] * GRID) * GRID + int(uv[index[i]][0] * GRID) for i in range(0, len(index), 3)]
        return tris, colours

    def _shell(self, n, rows, points, weights):
        used = sorted({i for f, _ in rows for i in f})
        local = {v: i for i, v in enumerate(used)}
        own = [weights[v] for v in used]
        bones = {pairs[0][0] for pairs in own if len(pairs) == 1}
        rigid = len(bones) == 1 and all(len(pairs) == 1 for pairs in own)
        bone = bones.pop() if rigid else -1 - n              # shells that bend are never "rigid together"
        return Shell(bone, [points[v] for v in used], [tuple(local[i] for i in f) for f, _ in rows], own, [c for _, c in rows])

    def skinned(self, pose):
        """The points of every shell in a pose, each vertex blended between its bones."""
        out = []
        for part in self.parts:
            placed = []
            for p, pairs in zip(part.points, part.weights):
                x = y = z = 0.0
                for bone, w in pairs:
                    a, b, c = glbrig.apply(pose[bone], p)
                    x, y, z = x + a * w, y + b * w, z + c * w
                placed.append((x, y, z))
            out.append(placed)
        return out


class Posed(glbrig.Posed):
    def __init__(self, model, pose):
        self.parts = model.parts
        self.points = model.skinned(pose)
        self.boxes = [([min(c) for c in zip(*points)], [max(c) for c in zip(*points)]) for points in self.points]


def volume(shell):
    """The signed volume of a closed shell: positive when its faces look out."""
    return sum(glbrig.dot(shell.points[a], glbrig.cross(shell.points[b], shell.points[c])) for a, b, c in shell.faces) / 6.0
