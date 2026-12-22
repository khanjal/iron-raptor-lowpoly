"""How deep the limbs of an alien sink into its body and into one another, in metres: points over the surface of one part that lie inside a
closed part of another limb or of the body, and how far they are from its skin. Standard library only.

Not counted: a point already inside that part at rest, and the socket round a limb's first joint, where the limb turns in what it grows from:
as far from the joint as the limb is buried in the body at rest and then as far again as its first segment is thick (a muscle that turns about
a joint dips by up to its own half width), never past SOCKET of the limb's length."""
import math

from tests import alienlimbs, glbrig

SOCKET = 0.3              # of a limb's length: the most of its root end that may work inside what it grows from
DEEP = 0.01               # metres one part may go into another
# Overlaps that are meant: (the models' ids start, one bone's name starts, the other's, how deep in metres, why). Either way round.
MEANT = (
    ("GA_EnergyBeing_", "", "", 0.115, "bodies of light, which run into one another"),
    ("GA_SignalIntelligence_", "Iris", "Core", 0.055, "the iris is a lens set into the core and slides over it"),
    ("GA_SignalIntelligence_02", "Core", "Blade", 0.015, "the blades are rooted in the core, which swells and shrinks"),
    ("GA_SignalIntelligence_03", "Ring", "Core", 0.012, "the rings are threaded on the mast that runs through the core"),
    ("GA_PhaseEntity_01", "Slice", "Core", 0.050, "a phasing body: its slices pass through its core"),
    ("GA_SyntheticBiologic_", "Head", "Spine", 0.028, "feed hoses and jaw tubes run from the head into the collar"),
    ("GA_SyntheticBiologic_", "Jaw", "Spine", 0.028, "feed hoses and jaw tubes run from the head into the collar"),
    ("GA_Watcher_03", "Head", "Neck", 0.030, "the hood hangs over the neck"),
)
SLOW = 150                # keys: a clip longer than this moves slowly
CELL = 0.0025             # a part that has moved less than this against another (rounded matrix) is as deep in it as before


def _weights():
    """Barycentric weights of the points taken over a triangle: corners, two along every edge and the middle."""
    a, b = 2.0 / 3.0, 1.0 / 3.0
    return ((1, 0, 0), (0, 1, 0), (0, 0, 1), (a, b, 0), (b, a, 0), (0, a, b), (0, b, a), (a, 0, b), (b, 0, a), (b, b, b))


def _samples(part, points):
    found = {}
    for face in part.faces:
        for w in _weights():
            key = tuple(sorted((v, k) for v, k in zip(face, w) if k))
            if key not in found:
                found[key] = tuple(sum(points[v][c] * k for v, k in key) for c in range(3))
    return list(found.values())


def _enters(origin, box):
    """Whether the ray glbrig.RAY from `origin` passes through a box."""
    low, high = 0.0, math.inf
    for o, d, a, b in zip(origin, glbrig.RAY, box[0], box[1]):
        one, two = (a - o) / d, (b - o) / d
        low, high = max(low, min(one, two)), min(high, max(one, two))
    return low <= high


def _outside(p, box):
    return math.sqrt(sum(max(a - c, c - b, 0.0) ** 2 for c, a, b in zip(p, box[0], box[1])))


def _to_edge(p, a, b):
    ab = glbrig.sub(b, a)
    size = glbrig.dot(ab, ab)
    k = min(max(glbrig.dot(glbrig.sub(p, a), ab) / size, 0.0), 1.0) if size > 0.0 else 0.0
    return math.dist(p, tuple(x + y * k for x, y in zip(a, ab)))


def _nearest(p, a, b, c):
    """The distance from p to the triangle abc."""
    ab, ac, ap = glbrig.sub(b, a), glbrig.sub(c, a), glbrig.sub(p, a)
    n = glbrig.cross(ab, ac)
    size = glbrig.dot(n, n)
    if size > 0.0:
        v = glbrig.dot(glbrig.cross(ap, ac), n) / size
        w = glbrig.dot(glbrig.cross(ab, ap), n) / size
        if v >= 0.0 and w >= 0.0 and v + w <= 1.0:
            return abs(glbrig.dot(ap, n)) / math.sqrt(size)
    return min(_to_edge(p, a, b), _to_edge(p, b, c), _to_edge(p, c, a))


class _Solid:
    """A closed rigid part, asked whether points are inside it."""

    def __init__(self, model, j):
        part = model.parts[j]
        self.tree, self.boxes, self.box = model.trees[j], model.fitted[j], model.still[j]
        self.triangles = [[part.points[v] for v in face] for face in part.faces]

    def holds(self, p):
        if not all(a <= c <= b for a, c, b in zip(self.box[0], p, self.box[1])):
            return False
        crossed, todo = 0, [len(self.tree) - 1]
        while todo:
            node = todo.pop()
            if not _enters(p, self.boxes[node]):
                continue
            faces, children = self.tree[node]
            if faces is None:
                todo.extend(children)
                continue
            hits = (glbrig.hit(p, glbrig.RAY, self.triangles[f]) for f in faces)
            crossed += sum(1 for t in hits if t is not None and t > 0.0)
        return crossed % 2 == 1

    def depth(self, p, known):
        """How far p, inside, is from the skin, if that is more than `known`; else `known`."""
        best, todo = math.inf, [len(self.tree) - 1]
        while todo and best > known:
            node = todo.pop()
            if _outside(p, self.boxes[node]) >= best:
                continue
            faces, children = self.tree[node]
            if faces is None:
                todo.extend(sorted(children, key=lambda c: -_outside(p, self.boxes[c])))
            else:
                best = min([best] + [_nearest(p, *self.triangles[f]) for f in faces])
        return max(known, best)

    def deepest(self, points, known=0.0):
        for p in points:
            if self.holds(p):
                known = self.depth(p, known)
        return known


class Depths:
    """The sinking of one model's limbs, at any pose."""

    def __init__(self, model):
        self.model = model
        self.limbs = alienlimbs.limb_of(model)
        self.solids = {j: _Solid(model, j) for j, p in enumerate(model.parts) if p.closed and not p.soft}
        self.rest = {i: _samples(p, p.points) for i, p in enumerate(model.parts)}
        self.sockets = self._sockets()
        self.pairs, self.seen = [], {}
        for i, found in self.rest.items():
            for j, solid in self.solids.items():
                if self.limbs[i] != self.limbs[j]:
                    free = [(n, p) for n, p in enumerate(found) if not (self._socketed(i, j, p) or solid.holds(p))]
                    if free:
                        self.pairs.append((i, j, [n for n, _ in free], alienlimbs._bounds([p for _, p in free])))

    def _sockets(self):
        """{limb: (its first joint at rest, how far round it is socket)}."""
        model, out = self.model, {}
        rest = model.pose()
        for limb in set(self.limbs) - {None}:
            k = model.names.index(limb)
            bind = alienlimbs._inverse(model.inverse[k])
            root = glbrig.apply(rest[k], (bind[0][3], bind[1][3], bind[2][3]))
            mine = [p for i, name in enumerate(self.limbs) if name == limb for p in self.rest[i]]
            buried = [math.dist(p, root) for p in mine
                      if any(s.holds(p) for j, s in self.solids.items() if self.limbs[j] is None)]
            reach = max(math.dist(p, root) for p in mine)
            out[limb] = root, min(max(buried) + self._thickness(k, root), SOCKET * reach) if buried else 0.0
        return out

    def _thickness(self, k, root):
        """The half width of a limb's first segment: the furthest a point of its first bone is from the line to the next joint."""
        model = self.model
        mine = [p for i, part in enumerate(model.parts) if part.bone == k for p in self.rest[i]]
        below = [j for j, node in enumerate(model.joints) if model.parent.get(node) == model.joints[k]]
        if not (mine and below):
            return 0.0
        rest = model.pose()
        ends = []
        for j in below:
            bind = alienlimbs._inverse(model.inverse[j])
            ends.append(glbrig.apply(rest[j], (bind[0][3], bind[1][3], bind[2][3])))
        end = max(ends, key=lambda e: math.dist(e, root))
        axis = glbrig.sub(end, root)
        size = glbrig.dot(axis, axis)
        if not size > 0.0:
            return 0.0
        out = [math.dist(p, tuple(r + a * glbrig.dot(glbrig.sub(p, root), axis) / size for r, a in zip(root, axis))) for p in mine]
        return sorted(out)[len(out) * 9 // 10]

    def _socketed(self, i, j, p):
        """Whether rest point p of part i is in the socket of its own limb, or (of the body's) of the limb of part j."""
        limb = self.limbs[i] or self.limbs[j]
        root, reach = self.sockets[limb]
        return math.dist(p, root) < reach

    def at(self, pose, known=0.0):
        """{(part, the part it is in): depth} for those deeper than `known`."""
        out, parts, soft = {}, self.model.parts, {}
        for i, j, free, box in self.pairs:
            solid = self.solids[j]
            back = alienlimbs._inverse(pose[parts[j].bone])
            if parts[i].soft:
                if i not in soft:
                    soft[i] = _samples(parts[i], [glbrig.skinned(pose, s, p) for s, p in zip(parts[i].shares, parts[i].points)])
                deep = solid.deepest((glbrig.apply(back, soft[i][n]) for n in free), known)
            else:
                move = glbrig.times(back, pose[parts[i].bone])
                if not alienlimbs._meet(alienlimbs._moved(move, box), solid.box):
                    continue
                place = (i, j) + tuple(round(v / CELL) for row in move for v in row)
                if place not in self.seen:
                    self.seen[place] = solid.deepest((glbrig.apply(move, self.rest[i][n]) for n in free), known)
                deep = self.seen[place]
            if deep > known:
                out[(i, j)] = deep
        return out

    def clip(self, clip, step=None, known=0.0):
        """{(bone of the one, bone of the other): (the deepest, at which key)} over a whole clip: every other key, or every fourth of a long
        (slow) one."""
        out, names = {}, [self.model.names[p.bone] for p in self.model.parts]
        step = step or (4 if self.model.keys(clip) > SLOW else 2)
        for key in range(0, max(self.model.keys(clip) - 1, 1), step):
            for (i, j), deep in self.at(self.model.pose(clip, key), known).items():
                pair = names[i], names[j]
                if deep > out.get(pair, (0.0, 0))[0]:
                    out[pair] = deep, key
        return out


def allowed(aid, one, other):
    """How deep bone `one`'s parts may be in bone `other`'s on model `aid`."""
    for model, a, b, depth, _ in MEANT:
        if aid.startswith(model) and any(x.startswith(a) and y.startswith(b) for x, y in ((one, other), (other, one))):
            return depth
    return DEEP
