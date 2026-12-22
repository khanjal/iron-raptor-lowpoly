"""Which limbs of an alien pass through one another: every pair of parts of different limbs, at every key of a clip and half way to the next.

A GLB is read once in a process and each of its poses worked out once. A clip is walked in windows of four keys: limbs first, then their parts,
and only the pairs whose boxes (over the whole window) come within MARGIN are looked at key by key and half key by half key; there their
triangles are compared only where the boxes round them meet. Standard library only.
"""
import json
import math
from itertools import combinations, product
from pathlib import Path

from tests import glbrig

# the bones that make up the trunk; a limb is whatever hangs from one of them (a head with its jaws, an arm with its hand, a shard)
TRUNK = {"Root", "Body", "Hips", "Spine", "Torso", "Neck", "Neck2", "Haunch", "Mid", "Rear", "Core", "Heart", "Skirt"}
LEGS = ("Thigh_", "Shin_", "Foot_")
SITE = Path(__file__).resolve().parents[1] / "site"
WINDOW = 4                       # keys: how often a clip is looked at where nothing comes near
MARGIN = 0.02                    # metres: boxes this close make a pair be looked at every key and half way to the next
LEAF = 4                         # triangles in the smallest box of a part
CLEAR = 0.006                    # metres: two faces further apart than this are not looked at, and a pair this clear stays so until one has moved as far
_MODELS = {}


def aliens(race=None):
    """The ids of the aliens in the manifest, of one race (as written in the id) or of all."""
    ids = [a["id"] for a in json.loads((SITE / "manifest.json").read_text(encoding="utf-8"))["assets"] if a["id"].startswith("GA_")]
    return [i for i in ids if race is None or i.split("_")[1] == race]


def load(aid):
    """The model, read once."""
    path = SITE / "models" / f"{aid}.glb"
    if path not in _MODELS:
        _MODELS[path] = Alien(path)
    return _MODELS[path]


class Alien(glbrig.Model):
    """A model that remembers its poses and the boxes of its parts."""

    def __init__(self, path):
        super().__init__(path)
        self.poses = {}
        self.trees = [_tree(part) for part in self.parts]
        self.still = [None if part.soft else _bounds(part.points) for part in self.parts]
        self.fitted = [None if part.soft else _fit(tree, part, part.points) for tree, part in zip(self.trees, self.parts)]

    def pose(self, clip=None, key=0):
        if (clip, key) not in self.poses:
            self.poses[(clip, key)] = super().pose(clip, key)
        return self.poses[(clip, key)]

    def lowest_under(self, pose, least):
        """The lowest point of the model if anything may be under `least`, else `least`: only parts whose box reaches that low are worked out."""
        low = least
        for part, box in zip(self.parts, self.still):
            if box is None or _moved(pose[part.bone], box)[0][1] < low:
                low = min([low] + [glbrig.skinned(pose, shares, p)[1] for shares, p in zip(part.shares, part.points)])
        return low


# ----------------------------------------------------------------------------------------------------------------------
# Boxes and trees
# ----------------------------------------------------------------------------------------------------------------------

def _bounds(points):
    xs, ys, zs = zip(*points)
    return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))


def _union(boxes):
    lows, highs = zip(*boxes)
    return tuple(map(min, zip(*lows))), tuple(map(max, zip(*highs)))


def _meet(a, b, margin=0.0):
    (ax, ay, az), (bx, by, bz) = a
    (cx, cy, cz), (dx, dy, dz) = b
    return ax <= dx + margin and cx <= bx + margin and ay <= dy + margin and cy <= by + margin and az <= dz + margin and cz <= bz + margin


def _moved(m, box):
    """The box round a box moved by the matrix m."""
    (ax, ay, az), (bx, by, bz) = box
    x, y, z, u, v, w = (ax + bx) / 2, (ay + by) / 2, (az + bz) / 2, (bx - ax) / 2, (by - ay) / 2, (bz - az) / 2
    low, high = [], []
    for p, q, r, t in m:
        at = p * x + q * y + r * z + t
        reach = (p if p > 0 else -p) * u + (q if q > 0 else -q) * v + (r if r > 0 else -r) * w
        low.append(at - reach)
        high.append(at + reach)
    return low, high


def _tree(part):
    """The part's triangles halved along their widest spread until LEAF are left: a list of (faces, None) leaves and (None, (one, other)) nodes,
    the root last."""
    middles = [[sum(part.points[v][k] for v in f) / 3 for k in range(3)] for f in part.faces]
    nodes = []

    def build(faces):
        if len(faces) <= LEAF:
            nodes.append((faces, None))
        else:
            axis = max(range(3), key=lambda k: max(middles[f][k] for f in faces) - min(middles[f][k] for f in faces))
            faces = sorted(faces, key=lambda f: middles[f][axis])
            half = len(faces) // 2
            nodes.append((None, (build(faces[:half]), build(faces[half:]))))
        return len(nodes) - 1

    build(list(range(len(part.faces))))
    return nodes


def _fit(tree, part, points):
    """The box of every node of a tree with its points where `points` has them."""
    boxes = []
    for faces, children in tree:
        if faces is None:
            boxes.append(_union([boxes[children[0]], boxes[children[1]]]))
        else:
            boxes.append(_bounds([points[v] for f in faces for v in part.faces[f]]))
    return boxes


def _inverse(m):
    """Of a turn and a move."""
    turn = [[m[j][i] for j in range(3)] for i in range(3)]
    return [turn[i] + [-sum(turn[i][j] * m[j][3] for j in range(3))] for i in range(3)]


def _through(a, b):
    """Whether an edge of triangle a passes through triangle b."""
    for start, end in ((a[0], a[1]), (a[1], a[2]), (a[2], a[0])):
        t = glbrig.hit(start, glbrig.sub(end, start), b)
        if t is not None and 0.0 <= t <= 1.0:
            return True
    return False


def _gap(plane, triangle):
    """How far a triangle stands to one side of a plane (unit normal, distance); 0 where it reaches the plane or has both sides of it."""
    (x, y, z), d = plane
    (p, q, r), (s, t, u), (v, w, n) = triangle
    a, b, c = x * p + y * q + z * r - d, x * s + y * t + z * u - d, x * v + y * w + z * n - d
    if a > 0.0:
        return min(a, b, c) if b > 0.0 and c > 0.0 else 0.0
    return -max(a, b, c) if b < 0.0 and c < 0.0 else 0.0


class _Side:
    """One part of a pair, seen in the frame the pair is compared in."""

    def __init__(self, part, tree, fitted, points, move):
        self.part, self.tree, self.fitted, self.points, self.move = part, tree, fitted, points, move
        self.seen, self.corners, self.faces = {}, {}, {}

    def box(self, n):
        if self.move is None:
            return self.fitted[n]
        if n not in self.seen:
            self.seen[n] = _moved(self.move, self.fitted[n])
        return self.seen[n]

    def point(self, v):
        if self.move is None:
            return self.points[v]
        if v not in self.corners:
            self.corners[v] = glbrig.apply(self.move, self.points[v])
        return self.corners[v]

    def face(self, f):
        """(its corners, the box round them, its plane) of face f."""
        if f not in self.faces:
            triangle = [self.point(v) for v in self.part.faces[f]]
            normal = glbrig.cross(glbrig.sub(triangle[1], triangle[0]), glbrig.sub(triangle[2], triangle[0]))
            length = math.sqrt(glbrig.dot(normal, normal)) or 1.0
            normal = tuple(n / length for n in normal)
            self.faces[f] = triangle, _bounds(triangle), (normal, glbrig.dot(normal, triangle[0]))
        return self.faces[f]


def _apart(one, other):
    """(how far apart two faces surely are, whether they pass through one another); each face is (corners, box, plane)."""
    (first, ((ax, ay, az), (bx, by, bz)), plane), (second, ((cx, cy, cz), (dx, dy, dz)), level) = one, other
    gap = max(ax - dx, cx - bx, ay - dy, cy - by, az - dz, cz - bz)
    if gap < CLEAR:
        gap = max(gap, _gap(level, first), _gap(plane, second))
    if gap > 0.0:
        return gap, False
    return 0.0, _through(first, second) or _through(second, first)


def _crossing(a, b):
    """(two faces, one of each, that cut one another, or None; how clear the parts are, up to CLEAR). The trees are walked together, only where
    their boxes come within CLEAR."""
    todo, clear = [(len(a.tree) - 1, len(b.tree) - 1)], CLEAR
    while todo:
        i, j = todo.pop()
        if not _meet(a.box(i), b.box(j), CLEAR):
            continue
        (fa, ka), (fb, kb) = a.tree[i], b.tree[j]
        if fa is None and (fb is not None or i >= j):
            todo.extend((k, j) for k in ka)
        elif fb is None:
            todo.extend((i, k) for k in kb)
        else:
            for f, g in product(fa, fb):
                gap, cut = _apart(a.face(f), b.face(g))
                if cut:
                    return (f, g), 0.0
                clear = min(clear, gap)
    return None, clear


class Moment:
    """A model at one key: what is asked about is worked out once."""

    def __init__(self, model, pose):
        self.model, self.pose = model, pose
        self.skinned, self.boxes, self.fits = {}, {}, {}

    def points(self, i):
        if i not in self.skinned:
            part = self.model.parts[i]
            self.skinned[i] = [glbrig.skinned(self.pose, shares, p) for shares, p in zip(part.shares, part.points)]
        return self.skinned[i]

    def box(self, i):
        if i not in self.boxes:
            still = self.model.still[i]
            self.boxes[i] = _bounds(self.points(i)) if still is None else _moved(self.pose[self.model.parts[i].bone], still)
        return self.boxes[i]

    def _side(self, i, frame):
        """Part i seen in the frame of bone `frame` (None: the world)."""
        model, part = self.model, self.model.parts[i]
        if part.soft:                                    # always seen in the world, and fitted once for every part it is compared with
            points = self.points(i)
            if i not in self.fits:
                self.fits[i] = _fit(model.trees[i], part, points)
            return _Side(part, model.trees[i], self.fits[i], points, None)
        move = self.pose[part.bone] if frame is None else glbrig.times(_inverse(self.pose[frame]), self.pose[part.bone])
        return _Side(part, model.trees[i], model.fitted[i], part.points, move)

    def sides(self, i, j):
        """Parts i and j in one frame: the world if either bends, else one's own."""
        bends = self.model.parts[i].soft or self.model.parts[j].soft
        frame = None if bends else self.model.parts[j].bone
        return self._side(i, frame), self._side(j, frame)

    def _corners(self, i, j):
        """The corners of rigid part i's box as rigid part j sees them."""
        move = glbrig.times(_inverse(self.pose[self.model.parts[j].bone]), self.pose[self.model.parts[i].bone])
        lo, hi = self.model.still[i]
        return [glbrig.apply(move, c) for c in product(*zip(lo, hi))]

    def touch(self, i, j, seen):
        """Whether parts i and j touch. `seen` remembers the two faces that cut last time, which mostly still cut at the next key, and how clear
        two rigid parts were, who cannot meet before one has moved that far as the other sees it."""
        if not _meet(self.box(i), self.box(j)):
            return False
        rigid = not (self.model.parts[i].soft or self.model.parts[j].soft)
        corners = self._corners(i, j) if rigid else None
        stored = seen.get(("clear", i, j))
        if stored and max(math.dist(p, q) for p, q in zip(corners, stored[0])) < stored[1]:
            return False
        a, b = self.sides(i, j)
        last = seen.get((i, j))
        if last and _apart(a.face(last[0]), b.face(last[1]))[1]:
            return True
        found, clear = _crossing(a, b)
        if found:
            seen[(i, j)] = found
            return True
        if _inside(a, b) or _inside(b, a):
            return True
        if rigid:
            seen[("clear", i, j)] = corners, clear
        return False


def _inside(a, b):
    """Whether the first corner of a lies inside the closed part b."""
    if not b.part.closed:
        return False
    origin = a.point(0)
    lo, hi = b.box(len(b.tree) - 1)
    if not all(x <= p <= y for x, p, y in zip(lo, origin, hi)):
        return False
    hits = (glbrig.hit(origin, glbrig.RAY, b.face(f)[0]) for f in range(len(b.part.faces)))
    return sum(1 for t in hits if t is not None and t > 0.0) % 2 == 1


# ----------------------------------------------------------------------------------------------------------------------
# Limbs
# ----------------------------------------------------------------------------------------------------------------------

def limb_of(model):
    """Per part, the name of the limb it belongs to, or None for the trunk and the cloth."""
    nodes = model.doc["nodes"]
    out = []
    for part in model.parts:
        node, limb = model.joints[part.bone], None
        while node is not None and nodes[node]["name"] not in TRUNK:
            node, limb = model.parent.get(node), nodes[node]["name"]
        out.append(None if part.soft else limb)
    return out


def pairs(model):
    """{(one limb, the other): [pairs of their parts]} to hold apart: of two limbs, or a leg and the cloth, and not already meeting at rest."""
    limbs = limb_of(model)
    rest, seen, out = Moment(model, model.pose()), {}, {}
    for i, j in combinations(range(len(model.parts)), 2):
        cloth = any(model.parts[a].soft and model.names[model.parts[b].bone].startswith(LEGS) for a, b in ((i, j), (j, i)))
        if (cloth or (limbs[i] and limbs[j] and limbs[i] != limbs[j])) and not rest.touch(i, j, seen):
            out.setdefault((limbs[i] or f"cloth {i}", limbs[j] or f"cloth {j}"), []).append((i, j))
    return out


def _near(moments, held):
    """The pairs of parts that come within MARGIN of each other somewhere between these moments: limbs first, then their parts."""
    parts = {i for group in held.values() for pair in group for i in pair}
    swept = {i: _union([m.box(i) for m in moments]) for i in parts}
    limbs = {}
    for (one, other), group in held.items():
        limbs.setdefault(one, set()).update(i for i, _ in group)
        limbs.setdefault(other, set()).update(j for _, j in group)
    boxes = {name: _union([swept[i] for i in mine]) for name, mine in limbs.items()}
    return [(i, j) for (one, other), group in held.items() if _meet(boxes[one], boxes[other], MARGIN) for i, j in group
            if _meet(swept[i], swept[j], MARGIN)]


def crossings(model, clip, held, span=None):
    """{(bone of one, bone of the other): the first key where they pass through each other} over a clip (or the windows that start from
    span[0] to before span[1]); `held` is from pairs()."""
    last = model.keys(clip) - 1
    found, seen, moments = {}, {}, {}

    def at(key):
        if key not in moments:
            moments[key] = Moment(model, model.pose(clip, key))
        return moments[key]

    for start in range(*(span or (0, max(last, 1))), WINDOW):
        end = min(start + WINDOW, last)
        close = _near([at(start), at((start + end) / 2), at(end)], held)
        for n in range(2 * (end - start) + (end == last)):
            key = start + n / 2
            for i, j in close:
                names = (model.names[model.parts[i].bone], model.names[model.parts[j].bone])
                if names not in found and at(key).touch(i, j, seen):
                    found[names] = key
    return found
