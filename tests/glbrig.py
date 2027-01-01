"""Read a skinned GLB (mostly one bone per part, as the insects are; cloth may blend several) and ask whether its parts touch in a pose. Standard library only.

A part is one welded shell of one bone. Two parts touch when an edge of one crosses a face of the other, or one holds a corner of the other inside it.
Positions are metres, glTF axes (Y up).
"""
import json
import struct

SIZES = {5121: ("B", 1), 5123: ("H", 2), 5125: ("I", 4), 5126: ("f", 4)}
WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
STILL = "still"                  # the key under which a pair of one bone is remembered
RAY = (0.3713, 0.5571, 0.7431)


def read(path):
    raw = path.read_bytes()
    length = struct.unpack_from("<I", raw, 12)[0]
    return json.loads(raw[20:20 + length]), raw[28 + length:]


def accessor(doc, binary, index):
    """The elements of an accessor. One stored sparsely (the shape keys of a mesh with many of them) is its few written elements over the rest."""
    acc = doc["accessors"][index]
    if "sparse" not in acc:
        return stored(doc, binary, acc)
    few = acc["sparse"]
    out = stored(doc, binary, acc) if "bufferView" in acc else [(0,) * WIDTHS[acc["type"]]] * acc["count"]
    places = stored(doc, binary, {**few["indices"], "count": few["count"], "type": "SCALAR"})
    values = stored(doc, binary, {**few["values"], "count": few["count"], "type": acc["type"], "componentType": acc["componentType"]})
    for (place,), value in zip(places, values):
        out[place] = value
    return out


def stored(doc, binary, acc):
    """What an accessor's own buffer view holds."""
    view = doc["bufferViews"][acc["bufferView"]]
    code, size = SIZES[acc["componentType"]]
    width = WIDTHS[acc["type"]]
    start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    stride = view.get("byteStride") or size * width
    layout = "<%d%s" % (width, code)
    if stride == size * width:                        # packed: read the run of them in one go
        rows = list(struct.iter_unpack(layout, binary[start:start + stride * acc["count"]]))
    else:
        rows = [struct.unpack_from(layout, binary, start + i * stride) for i in range(acc["count"])]
    if acc.get("normalized"):                         # whole numbers that stand for 0 to 1 (art/scripts/compact_glb.py)
        most = float(2 ** (8 * size) - 1)
        return [tuple(value / most for value in row) for row in rows]
    return rows


def between(output, key):
    """The value at `key`, a whole key or part way to the next (a turn takes the short way round)."""
    low = min(int(key), len(output) - 1)
    far = key - int(key)
    a, b = output[low], output[min(low + 1, len(output) - 1)]
    if far <= 0:
        return a
    sign = -1.0 if len(a) == 4 and sum(x * y for x, y in zip(a, b)) < 0 else 1.0
    return tuple(x + (sign * y - x) * far for x, y in zip(a, b))


def compose(t, r, s):
    """A node's matrix, three rows of four."""
    x, y, z, w = r
    n = (x * x + y * y + z * z + w * w) ** 0.5
    x, y, z, w = x / n, y / n, z / n, w / n
    rows = ((1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)),
            (2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)),
            (2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)))
    return [[rows[i][0] * s[0], rows[i][1] * s[1], rows[i][2] * s[2], t[i]] for i in range(3)]


def times(a, b):
    (p, q, r, s), (t, u, v, w), (x, y, z, o) = b
    return [[i * p + j * t + k * x, i * q + j * u + k * y, i * r + j * v + k * z, i * s + j * w + k * o + m] for i, j, k, m in a]


def apply(m, p):
    return tuple(m[i][0] * p[0] + m[i][1] * p[1] + m[i][2] * p[2] + m[i][3] for i in range(3))


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def hit(origin, direction, tri):
    """How far along `direction` the line from `origin` crosses the triangle (in lengths of `direction`), or None."""
    e1, e2 = sub(tri[1], tri[0]), sub(tri[2], tri[0])
    p = cross(direction, e2)
    det = dot(e1, p)
    if det == 0.0:
        return None
    s = sub(origin, tri[0])
    u = dot(s, p) / det
    if u < 0.0 or u > 1.0:
        return None
    q = cross(s, e1)
    v = dot(direction, q) / det
    if v < 0.0 or u + v > 1.0:
        return None
    return dot(e2, q) / det


def within(points, lo, hi):
    """Whether the box round `points` overlaps the box lo..hi."""
    return all(max(p[k] for p in points) >= lo[k] and min(p[k] for p in points) <= hi[k] for k in range(3))


def skinned(pose, shares, p):
    """Where the skin matrices of `pose` take point p, by its bones' shares."""
    if len(shares) == 1:
        return apply(pose[shares[0][0]], p)
    moved = [apply(pose[bone], p) for bone, _ in shares]
    return tuple(sum(m[k] * w for m, (_, w) in zip(moved, shares)) for k in range(3))


class Part:
    def __init__(self, bone, points, faces, shares=None):
        """`shares`, per point ((bone, weight), ...), is for a part whose points bend between bones; then `bone` is not used."""
        self.shares = shares or [((bone, 1.0),)] * len(points)
        if shares:
            totals = {}
            for name, w in (s for point in shares for s in point):
                totals[name] = totals.get(name, 0.0) + w
            bone = max(totals, key=totals.get)                  # the bone it mostly follows
        self.bone = bone
        self.soft = bool(shares) and any(len(s) > 1 or s[0][0] != bone for s in shares)
        self.points = points
        self.faces = faces
        edges = {}
        for f in faces:
            for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
                key = (min(a, b), max(a, b))
                edges[key] = edges.get(key, 0) + 1
        self.edges = list(edges)
        self.closed = all(n == 2 for n in edges.values())


class Model:
    def __init__(self, path):
        self.doc, self.binary = read(path)
        nodes = self.doc["nodes"]
        self.parent = {c: i for i, n in enumerate(nodes) for c in n.get("children", [])}
        skin = self.doc["skins"][0]
        self.joints = skin["joints"]
        self.names = [nodes[j]["name"] for j in self.joints]
        inverse = accessor(self.doc, self.binary, skin["inverseBindMatrices"])
        self.inverse = [[[m[col * 4 + row] for col in range(4)] for row in range(3)] for m in inverse]
        self.parts = self._parts()
        self.clips = {a["name"]: self._channels(a) for a in self.doc.get("animations", [])}

    def _parts(self):
        welded, points, bones, faces = {}, [], [], []
        for mesh in self.doc["meshes"]:
            for prim in mesh["primitives"]:
                faces.extend(self._faces(prim, welded, points, bones))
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
        for f in faces:
            shells.setdefault(find(f[0]), []).append(f)
        out = []
        for shell in shells.values():
            used = sorted({i for f in shell for i in f})
            local = {v: i for i, v in enumerate(used)}
            out.append(Part(None, [points[v] for v in used], [tuple(local[i] for i in f) for f in shell], [bones[v] for v in used]))
        return out

    def _faces(self, prim, welded, points, bones):
        """The primitive's triangles as indices into `points`, corners of one bone in one place welded."""
        attributes = prim["attributes"]
        position, joints, weights = (accessor(self.doc, self.binary, attributes[a]) for a in ("POSITION", "JOINTS_0", "WEIGHTS_0"))
        ids = []
        for p, j, w in zip(position, joints, weights):
            total = sum(w)
            share = tuple(sorted((j[k], round(w[k] / total, 4)) for k in range(4) if w[k] > 0))
            if len(share) == 1:
                share = ((share[0][0], 1.0),)
            key = (share,) + tuple(round(c, 6) for c in p)
            if key not in welded:
                welded[key] = len(points)
                points.append(p)
                bones.append(share)
            ids.append(welded[key])
        index = [i[0] for i in accessor(self.doc, self.binary, prim["indices"])]
        return [(ids[index[i]], ids[index[i + 1]], ids[index[i + 2]]) for i in range(0, len(index), 3)]

    def _channels(self, animation):
        out = {}
        for channel in animation["channels"]:
            sampler = animation["samplers"][channel["sampler"]]
            keys = [v[0] for v in accessor(self.doc, self.binary, sampler["input"])]
            out[(channel["target"]["node"], channel["target"]["path"])] = (keys, accessor(self.doc, self.binary, sampler["output"]))
        return out

    def keys(self, clip):
        return max((len(k) for k, _ in self.clips[clip].values()), default=1)

    def pose(self, clip=None, key=0):
        """The skin matrix of every joint at key number `key` of `clip` (the rest pose without a clip); a key may lie between two."""
        nodes, channels, world = self.doc["nodes"], self.clips.get(clip, {}), {}

        def local(i):
            values = []
            for name, default in (("translation", (0, 0, 0)), ("rotation", (0, 0, 0, 1)), ("scale", (1, 1, 1))):
                if (i, name) in channels:
                    output = channels[(i, name)][1]
                    values.append(between(output, key))
                else:
                    values.append(nodes[i].get(name, default))
            return compose(*values)

        def at(i):
            if i not in world:
                world[i] = times(at(self.parent[i]), local(i)) if i in self.parent else local(i)
            return world[i]

        return [times(at(j), self.inverse[n]) for n, j in enumerate(self.joints)]

    def lowest(self, pose):
        return min(skinned(pose, shares, p)[1] for part in self.parts for shares, p in zip(part.shares, part.points))


class Posed:
    """One model in one pose."""

    def __init__(self, model, pose):
        self.parts = model.parts
        self.points = [[skinned(pose, shares, p) for shares, p in zip(part.shares, part.points)] for part in model.parts]
        self.boxes = [([min(c) for c in zip(*points)], [max(c) for c in zip(*points)]) for points in self.points]

    def near(self, i, j):
        (lo_a, hi_a), (lo_b, hi_b) = self.boxes[i], self.boxes[j]
        return all(lo_a[k] <= hi_b[k] and lo_b[k] <= hi_a[k] for k in range(3))

    def triangle(self, i, face):
        return [self.points[i][v] for v in self.parts[i].faces[face]]

    def crosses(self, i, edge, j, face):
        a, b = (self.points[i][v] for v in self.parts[i].edges[edge])
        t = hit(a, sub(b, a), self.triangle(j, face))
        return t is not None and 0.0 <= t <= 1.0

    def inside(self, i, j):
        """Whether the first corner of part i lies inside the closed part j."""
        if not self.parts[j].closed:
            return False
        origin = self.points[i][0]
        crossings = (hit(origin, RAY, self.triangle(j, f)) for f in range(len(self.parts[j].faces)))
        return sum(1 for t in crossings if t is not None and t > 0.0) % 2 == 1

    def crossing(self, i, j):
        """(i, edge, j, face) of one edge of part i through one face of part j, or None."""
        lo = [max(self.boxes[i][0][k], self.boxes[j][0][k]) for k in range(3)]          # only here can they meet
        hi = [min(self.boxes[i][1][k], self.boxes[j][1][k]) for k in range(3)]
        faces = [f for f in range(len(self.parts[j].faces)) if within(self.triangle(j, f), lo, hi)]
        for e, (a, b) in enumerate(self.parts[i].edges):
            if not within((self.points[i][a], self.points[i][b]), lo, hi):
                continue
            for f in faces:
                if self.crosses(i, e, j, f):
                    return i, e, j, f
        return None

    def touch(self, i, j, seen):
        """Whether parts i and j touch. `seen` remembers the edge and face that crossed last time, which mostly still cross in the next pose."""
        if self.parts[i].bone == self.parts[j].bone and not (self.parts[i].soft or self.parts[j].soft):          # rigid together: the answer is the same in every pose
            if (i, j, STILL) not in seen:
                seen[(i, j, STILL)] = self._meet(i, j, seen)
            return seen[(i, j, STILL)]
        return self._meet(i, j, seen)

    def _meet(self, i, j, seen):
        if not self.near(i, j):
            return False
        last = seen.get((i, j))
        if last and self.crosses(*last):
            return True
        found = self.crossing(i, j) or self.crossing(j, i)
        if found:
            seen[(i, j)] = found
            return True
        return self.inside(i, j) or self.inside(j, i)


def loose(posed, seen):
    """The indices of the parts that do not hang together with the largest one in this pose."""
    start = max(range(len(posed.parts)), key=lambda i: len(posed.parts[i].faces))
    joined, todo = {start}, [start]
    rest = set(range(len(posed.parts))) - joined
    while todo:
        here = todo.pop()
        for other in sorted(rest):
            if posed.touch(min(here, other), max(here, other), seen):
                rest.remove(other)
                joined.add(other)
                todo.append(other)
    return sorted(rest)
