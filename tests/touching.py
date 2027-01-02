"""Which pieces of a model are held: a piece (triangles joined by shared corners) is held when it touches, within TOL surface to
surface, something that leads through other touching pieces to what carries the model, the floor or the wall. Standard library only.
The method is that of the school pieces' contact test. Positions are Blender space (X right, Y back, Z up), meters.
"""
from bisect import bisect_right
from collections import Counter
from functools import cached_property

from tests import glbrig, test_attached
from tests.test_vehicle_flat_parts import key, pieces

TOL = 0.002                # m: surfaces no further apart touch
FLOOR, WALL = (2, -1), (1, 1)      # (axis, side): the model meets the plane 0 of that axis from that side
SPIN_STEPS = (0.25, 0.5)


def box_of(points):
    columns = list(zip(*points))
    return [min(c) for c in columns], [max(c) for c in columns]


def meet(a, b):
    """Whether two boxes (low corner, high corner) come within TOL of each other."""
    return all(a[0][k] - b[1][k] <= TOL and b[0][k] - a[1][k] <= TOL for k in range(3))


def within(inner, outer):
    return all(outer[0][k] - TOL <= inner[0][k] and inner[1][k] <= outer[1][k] + TOL for k in range(3))


class Face:
    def __init__(self, tri):
        self.tri = tri
        self.box = box_of(tri)
        normal = glbrig.cross(glbrig.sub(tri[1], tri[0]), glbrig.sub(tri[2], tri[0]))
        length = glbrig.dot(normal, normal) ** 0.5
        self.normal = tuple(v / length for v in normal) if length > 1e-10 else None


class Piece:
    def __init__(self, group, tris):
        self.group = group                              # "" for the body, else the moving part's name
        self.faces = [Face(t) for t in tris]
        self.box = box_of([p for t in tris for p in t])

    @cached_property
    def closed(self):
        """Every edge is shared by two triangles."""
        edges = Counter(frozenset((key(f.tri[i - 1]), key(f.tri[i]))) for f in self.faces for i in range(3))
        return all(n == 2 for n in edges.values())


def split(group, tris):
    return [Piece(group, part) for part in pieces(tris)]


def clamp(value):
    return max(0.0, min(1.0, value))


def segment_gap(p1, q1, p2, q2):
    """The shortest distance between two segments."""
    d1, d2, r = glbrig.sub(q1, p1), glbrig.sub(q2, p2), glbrig.sub(p1, p2)
    a, e, f = glbrig.dot(d1, d1) or 1e-12, glbrig.dot(d2, d2) or 1e-12, glbrig.dot(d2, r)
    b, c = glbrig.dot(d1, d2), glbrig.dot(d1, r)
    denom = a * e - b * b
    s = clamp((b * f - c * e) / denom) if denom > 1e-12 * a * e else 0.0
    t = (b * s + f) / e
    if not 0.0 <= t <= 1.0:
        t = clamp(t)
        s = clamp((b * t - c) / a)
    gap = [r[k] + d1[k] * s - d2[k] * t for k in range(3)]
    return glbrig.dot(gap, gap) ** 0.5


def edges_of(tri):
    return ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0]))


def clear_of_plane(face, other):
    """Whether all of `other` lies more than TOL to one side of the plane of `face`."""
    if face.normal is None:
        return False
    heights = [glbrig.dot(face.normal, glbrig.sub(p, face.tri[0])) for p in other.tri]
    return min(heights) > TOL or max(heights) < -TOL


def faces_touch(a, b):
    """Corner to face, edge through face, or edge to edge."""
    if clear_of_plane(a, b) or clear_of_plane(b, a):
        return False
    return (any(test_attached.distance(p, b.tri) <= TOL for p in a.tri)
            or any(test_attached.distance(p, a.tri) <= TOL for p in b.tri)
            or test_attached._pierces(a.tri, b.tri) or test_attached._pierces(b.tri, a.tri)
            or any(segment_gap(*one, *two) <= TOL for one in edges_of(a.tri) for two in edges_of(b.tri)))


def inside(piece, shell):
    """Whether a piece that crosses no surface of a closed one lies within it."""
    if not within(piece.box, shell.box) or not shell.closed:
        return False
    start = piece.faces[0].tri[0]
    hits = (glbrig.hit(start, glbrig.RAY, f.tri) for f in shell.faces)
    return sum(1 for t in hits if t is not None and t > 0.0) % 2 == 1


def touching(a, b):
    near = sorted((f for f in b.faces if meet(f.box, a.box)), key=lambda f: f.box[0][0])
    lows = [f.box[0][0] - TOL for f in near]
    for face in a.faces if near else ():
        if meet(face.box, b.box):
            for other in near[:bisect_right(lows, face.box[1][0])]:       # those that do not start beyond it
                if meet(face.box, other.box) and faces_touch(face, other):
                    return True
    return inside(a, b) or inside(b, a)


def anchored(piece, mount):
    axis, side = mount
    return side * piece.box[(side + 1) // 2][axis] >= -TOL


def joins(all_pieces, i, j, moved, seen):
    """Whether two pieces touch; `seen` keeps the answer for a pair that stays as it is: both among the `moved` or neither."""
    pair, still = (min(i, j), max(i, j)), (i in moved) == (j in moved)
    if still and pair in seen:
        return seen[pair]
    a, b = all_pieces[i], all_pieces[j]
    answer = meet(a.box, b.box) and touching(a, b)
    if still:
        seen[pair] = answer
    return answer


def loose(all_pieces, mount, moved=frozenset(), seen=None):
    """The indices of the pieces that nothing joins to the mount."""
    seen = {} if seen is None else seen
    joined = [i for i, piece in enumerate(all_pieces) if anchored(piece, mount)]
    rest = set(range(len(all_pieces))) - set(joined)
    for here in joined:                                                     # grows as it is walked
        for other in sorted(rest):
            if joins(all_pieces, here, other, moved, seen):
                rest.remove(other)
                joined.append(other)
    return sorted(rest)


def groups(all_pieces):
    """The pieces sorted into groups that hold together: lists of indices."""
    rest, out = set(range(len(all_pieces))), []
    while rest:
        group = [rest.pop()]
        for here in group:                                                  # grows as it is walked
            found = [other for other in rest if joins(all_pieces, here, other, (), {})]
            group += found
            rest.difference_update(found)
        out.append(group)
    return out


def states(entry):
    """(label, fraction of the travel) for the places a part is looked at besides the one it was exported in."""
    if entry["kind"] == "spin":
        return [(f"turned {360 * f:g}", f) for f in SPIN_STEPS]
    shipped = entry.get("rest", 0.0)
    return [(f"at {entry['limit'] * f:g}", f) for f in (0.0, 1.0) if abs(entry["limit"] * f - shipped) > 1e-6]


def let_go(groups, spec, coupled, mount, posed):
    """[(part, state, {the parts that come loose there and were held at rest}, their low corners)], each part moved on its own, with
    the parts that ride on it. `groups` is {"": the body, part: triangles}; `posed` moves triangles as an entry says."""
    base = [piece for group, tris in groups.items() for piece in split(group, tris)]
    seen = {}
    at_rest = set(loose(base, mount, seen=seen))
    out = []
    for name, entry in spec.items():
        under = {name} | {rider for carrier, rider in coupled if carrier == name}
        moved = frozenset(i for i, piece in enumerate(base) if piece.group in under)
        for label, fraction in states(entry):
            now = list(base)
            for i in moved:
                now[i] = Piece(base[i].group, posed([f.tri for f in base[i].faces], entry, fraction))
            new = [i for i in loose(now, mount, moved, seen) if i not in at_rest]
            if new:
                corners = [tuple(round(v, 2) for v in now[i].box[0]) for i in new]
                out.append((name, label, {now[i].group for i in new}, corners[:4]))
    return out
