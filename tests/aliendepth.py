"""How deep one part of an alien sinks into another: points over the surface of a limb that lie inside a closed part of the body, and how far
they are from its skin. A point already inside at rest (a socket, a joint ball) is not counted. Standard library only."""
import math

from tests import alienlimbs, glbrig

THIRDS = (1.0 / 3.0, 2.0 / 3.0)


def samples(part):
    """Points over a part's surface: corners, two along every edge and the middle of every face."""
    found = list(part.points)
    for a, b in part.edges:
        found.extend(tuple(p + (q - p) * k for p, q in zip(part.points[a], part.points[b])) for k in THIRDS)
    found.extend(tuple(sum(part.points[v][k] for v in face) / 3.0 for k in range(3)) for face in part.faces)
    return found


def _inside(point, triangles):
    hits = (glbrig.hit(point, glbrig.RAY, t) for t in triangles)
    return sum(1 for h in hits if h is not None and h > 0.0) % 2 == 1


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


def _to_edge(p, a, b):
    ab = glbrig.sub(b, a)
    size = glbrig.dot(ab, ab)
    k = min(max(glbrig.dot(glbrig.sub(p, a), ab) / size, 0.0), 1.0) if size > 0.0 else 0.0
    return math.dist(p, tuple(x + y * k for x, y in zip(a, ab)))


class Depths:
    """The depth of the limbs of a model in the parts of its body, at any pose: both lists are indices of rigid parts."""

    def __init__(self, model, limbs, body):
        self.model = model
        self.body = [j for j in body if model.parts[j].closed and not model.parts[j].soft]
        self.triangles = {j: [[model.parts[j].points[v] for v in f] for f in model.parts[j].faces] for j in self.body}
        rest = {i: samples(model.parts[i]) for i in limbs if not model.parts[i].soft}
        self.pairs, self.seen = [], {}
        for i, found in rest.items():
            for j in self.body:
                free = [p for p in found if not self._holds(j, p)]
                self.pairs.append((i, j, free, alienlimbs._bounds(free) if free else None))

    def _holds(self, j, p):
        lo, hi = self.model.still[j]
        return all(x <= c <= y for x, c, y in zip(lo, p, hi)) and _inside(p, self.triangles[j])

    def _deepest(self, move, j, free, box):
        deepest = 0.0
        if alienlimbs._meet(alienlimbs._moved(move, box), self.model.still[j]):
            for p in (glbrig.apply(move, q) for q in free):
                if self._holds(j, p):
                    deepest = max(deepest, min(_nearest(p, *t) for t in self.triangles[j]))
        return deepest

    def at(self, pose):
        """{(limb part, body part): the deepest a point of the one is in the other} for the pairs that meet."""
        out, parts = {}, self.model.parts
        for i, j, free, box in self.pairs:
            if box is None:
                continue
            move = glbrig.times(alienlimbs._inverse(pose[parts[j].bone]), pose[parts[i].bone])
            place = (i, j) + tuple(round(v, 3) for row in move for v in row)          # a limb that has hardly moved is as deep as before
            if place not in self.seen:
                self.seen[place] = self._deepest(move, j, free, box)
            if self.seen[place] > 0.0:
                out[(i, j)] = self.seen[place]
        return out
