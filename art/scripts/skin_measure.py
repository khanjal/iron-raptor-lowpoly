"""Whether a posed skin holds its shape: triangles that cross, edges folded back and triangles squeezed, against the skin at rest. Plain
Python (no Blender), so a test can read it off a GLB and a solver can use it as a cost."""

import math

FOLD = 110.0        # degrees: an edge folded further than this (and further than at rest) is a crease in the wrong place
AREA = 0.3          # the least share of its rest area a triangle keeps
GROWN = 1.0         # degrees: a fold this much over its rest angle has grown


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def weld(points, faces):
    """(the points once each, the faces numbering them): points in one place (a GLB splits them by face) are one."""
    found, kept, order = {}, [], []
    for i, p in enumerate(points):
        key = tuple(round(c, 6) for c in p)
        if key not in found:
            found[key] = len(kept)
            kept.append(i)
        order.append(found[key])
    return kept, [tuple(order[i] for i in f) for f in faces]


def pierces(a, b, triangle):
    """Whether the segment from a to b passes through the inside of the triangle."""
    p0, p1, p2 = triangle
    e1, e2, way = sub(p1, p0), sub(p2, p0), sub(b, a)
    h = cross(way, e2)
    scale = dot(e1, h)
    if abs(scale) < 1e-15:
        return False
    s = sub(a, p0)
    u = dot(s, h) / scale
    q = cross(s, e1)
    v = dot(way, q) / scale
    t = dot(e2, q) / scale
    return 1e-6 < u < 1 - 1e-6 and 1e-6 < v and u + v < 1 - 1e-6 and 1e-6 < t < 1 - 1e-6


def intersect(one, two):
    """Whether two triangles cross: an edge of one passes through the other."""
    return any(pierces(x[i], x[(i + 1) % 3], y) for x, y in ((one, two), (two, one)) for i in range(3))


def boxed(points, face):
    """(lowest corner, highest corner, point numbers, corners) of a face."""
    corners = [points[i] for i in face]
    return [min(c) for c in zip(*corners)], [max(c) for c in zip(*corners)], set(face), corners


def meet(one, other):
    """Whether two boxed faces that overlap along x cross and share no point."""
    low, high, ids, corners = one
    apart = any(other[0][k] > high[k] or other[1][k] < low[k] for k in (1, 2))
    return not apart and not ids & other[2] and intersect(corners, other[3])


def crossing(points, faces, wanted=None):
    """The pairs of faces that cross and share no point; wanted limits one of each pair to these face numbers."""
    boxes = [boxed(points, f) for f in faces]
    order = sorted(range(len(faces)), key=lambda n: boxes[n][0][0])
    every = wanted is None
    out = []
    for at, i in enumerate(order):
        for j in order[at + 1:]:
            if boxes[j][0][0] > boxes[i][1][0]:
                break
            if (every or i in wanted or j in wanted) and meet(boxes[i], boxes[j]):
                out.append((min(i, j), max(i, j)))
    return out


def normal(points, face):
    a, b, c = (points[i] for i in face)
    return cross(sub(b, a), sub(c, a))


def angle(a, b):
    """Degrees between two normals."""
    size = math.sqrt(dot(a, a) * dot(b, b))
    return math.degrees(math.acos(max(-1.0, min(1.0, dot(a, b) / size)))) if size else 180.0


class Shape:
    """A skin at rest: its faces, the edges two faces share with the fold there, and the faces' areas."""

    def __init__(self, rest, faces):
        self.faces = faces
        edges = {}
        for n, f in enumerate(faces):
            for i, j in zip(f, f[1:] + f[:1]):
                edges.setdefault(frozenset((i, j)), []).append(n)
        normals = [normal(rest, f) for f in faces]
        self.edges = [(a, b, angle(normals[a], normals[b])) for a, b in (v for v in edges.values() if len(v) == 2)]
        self.areas = [math.sqrt(dot(n, n)) for n in normals]

    def folds(self, points, wanted=None):
        """The fold (degrees) of every edge that has grown past what it is at rest."""
        normals = {}

        def of(n):
            if n not in normals:
                normals[n] = normal(points, self.faces[n])
            return normals[n]

        out = []
        for a, b, rest in self.edges:
            if wanted is None or a in wanted or b in wanted:
                fold = angle(of(a), of(b))
                if fold > rest + GROWN:
                    out.append(fold)
        return out

    def shares(self, points, wanted=None):
        """Each face's area as a share of its rest area."""
        out = []
        for n in range(len(self.faces)) if wanted is None else wanted:
            now = normal(points, self.faces[n])
            out.append(math.sqrt(dot(now, now)) / self.areas[n])
        return out

    def measure(self, points):
        """(crossing pairs, largest grown fold in degrees, smallest area share) of a posed skin."""
        return len(crossing(points, self.faces)), max(self.folds(points), default=0.0), min(self.shares(points))

    def holds(self, points):
        """Whether a posed skin passes: nothing crossing, no edge folded past FOLD, no triangle under AREA of its rest."""
        pairs, fold, share = self.measure(points)
        return not pairs and fold <= FOLD and share >= AREA

    def cost(self, points, wanted, cross_too=True):
        """How far the wanted faces are from holding their shape: 0 when they pass with a little to spare. Crossing is the slow part;
        a solver with many steps may leave it out."""
        folded = sum(max(0.0, fold - (FOLD - 8)) for fold in self.folds(points, wanted))
        thin = sum(max(0.0, (AREA + .05) - share) for share in self.shares(points, wanted))
        pairs = len(crossing(points, self.faces, wanted)) if cross_too else 0
        return pairs * 1.0 + folded * .05 + thin * 5.0
