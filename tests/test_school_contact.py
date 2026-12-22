"""Nothing floats on a school model: every separate piece (triangles joined by shared corners) touches, within TOL surface to surface,
something that leads through other touching pieces to what holds the model: the floor, the wall or the ceiling. A piece lying within a
closed one without crossing it counts only for the models in INSIDE. It is asked at rest and
with each moving part, one at a time, at the far ends of its travel (a spinning one a quarter and half a turn on). Standard library only.

Positions are Blender space (X right, Y back, Z up), metres, like interactions.json.
"""
import unittest
from bisect import bisect_right
from collections import Counter, defaultdict
from functools import cached_property

from tests import glbrig, test_attached, test_school as school
from tests.test_flush_marks import triangles
from tests.test_outdoor_doors import load, posed
from tests.test_vehicle_flat_parts import key, pieces

TOL = 0.002                # m: surfaces no further apart touch
FLOOR, WALL, CEILING = (2, -1), (1, 1), (2, 1)      # (axis, side): the model meets the plane 0 of that axis from that side
SPIN_STEPS = (0.25, 0.5)
# pieces that touch nothing on purpose, by model id: (the largest such piece in m, why)
EXEMPT = {"SL_ClassTank_01": (0.07, "fish swim in the water")}
# models where a piece lying within a closed one is held by it, by model id: why
INSIDE = {"SL_SpecimenJars_01": "the specimens sit in the liquid inside the jars"}
# parts whose travel is coming off the model, by model id: (the parts, why); they are still looked at where they are shipped
COMES_OFF = {
    "SL_VaultBox_01": (("Section2", "Section3", "Section4", "Section5"), "the sections lift off (brief)"),
    "SL_Torso_01": (("Lungs", "Heart", "Liver", "Stomach", "Intestines"), "the organs lift out (brief)"),
    "SL_Vent_06": (("Cover",), "the screwed cover comes off the duct"),
}


def meet(a, b):
    """Whether two boxes (low corner, high corner) come within TOL of each other."""
    (ax, ay, az), (bx, by, bz) = a
    (cx, cy, cz), (dx, dy, dz) = b
    return (ax - dx <= TOL and cx - bx <= TOL and ay - dy <= TOL and cy - by <= TOL
            and az - dz <= TOL and cz - bz <= TOL)


def within(inner, outer):
    return all(outer[0][k] - TOL <= inner[0][k] and inner[1][k] <= outer[1][k] + TOL for k in range(3))


def box_of(points):
    columns = list(zip(*points))
    return [min(c) for c in columns], [max(c) for c in columns]


class Face:
    def __init__(self, tri):
        self.tri = tri
        self.box = box_of(tri)
        normal = glbrig.cross(glbrig.sub(tri[1], tri[0]), glbrig.sub(tri[2], tri[0]))
        length = glbrig.dot(normal, normal) ** 0.5
        self.normal = tuple(v / length for v in normal) if length > 1e-10 else None


class Piece:
    def __init__(self, group, tris):
        self.group = group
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


def touching(a, b, enclosed=False):
    """Whether the surfaces meet; with `enclosed`, one lying within the other counts too."""
    near = sorted((f for f in b.faces if meet(f.box, a.box)), key=lambda f: f.box[0][0])
    lows = [f.box[0][0] - TOL for f in near]
    for face in a.faces if near else ():
        if meet(face.box, b.box):
            for other in near[:bisect_right(lows, face.box[1][0])]:       # those that do not start beyond it
                if meet(face.box, other.box) and faces_touch(face, other):
                    return True
    return enclosed and (inside(a, b) or inside(b, a))


def anchored(piece, mount):
    axis, side = mount
    return side * piece.box[(side + 1) // 2][axis] >= -TOL


class Walk:
    """The pieces joined to the mount so far, and those not yet."""

    def __init__(self, all_pieces, mount, moved, seen, enclosed):
        self.pieces, self.moved, self.seen, self.enclosed = all_pieces, moved, seen, enclosed
        self.joined = [i for i, piece in enumerate(all_pieces) if anchored(piece, mount)]
        self.rest = set(range(len(all_pieces))) - set(self.joined)
        self.links = defaultdict(list)                  # the pairs already known to touch, which cost nothing to follow
        for (i, j), answer in seen.items():
            if answer and (i in moved) == (j in moved):
                self.links[i].append(j)
                self.links[j].append(i)

    def join(self, first):
        """Joins a piece, and all that pairs already answered lead to from it."""
        todo = [first]
        while todo:
            i = todo.pop()
            if i in self.rest:
                self.rest.remove(i)
                self.joined.append(i)
                todo += self.links.get(i, ())

    def ask(self, i, j):
        still = (i in self.moved) == (j in self.moved)
        pair = (min(i, j), max(i, j))
        answer = self.seen.get(pair) if still else None
        if answer is None:
            answer = meet(self.pieces[i].box, self.pieces[j].box) and touching(self.pieces[i], self.pieces[j], self.enclosed)
            if still:
                self.seen[pair] = answer
        return answer


def loose(all_pieces, mount, moved=frozenset(), seen=None, enclosed=False):
    """The indices of the pieces that nothing joins to the mount. `seen` keeps the answers for pairs that stay as they are to each other."""
    walk = Walk(all_pieces, mount, moved, {} if seen is None else seen, enclosed)
    for i in list(walk.joined):
        for j in walk.links.get(i, ()):
            walk.join(j)
    for here in walk.joined:                                                    # grows as it is walked
        for other in sorted(walk.rest):
            if other in walk.rest and walk.ask(here, other):
                walk.join(other)
    return sorted(walk.rest)


def descendants(aid, spec):
    """{part: itself and the parts that hang under it, which go where it goes}."""
    doc, _ = glbrig.read(school.MODELS / f"{aid}.glb")
    nodes, out = doc["nodes"], {name: {name} for name in spec}

    def walk(index, above):
        name = nodes[index].get("name", "").split(".")[0]
        if name in spec:
            for part in above:
                out[part].add(name)
            above = above + [name]
        for child in nodes[index].get("children", ()):
            walk(child, above)

    for root in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        walk(root, [])
    return out


def states(entry):
    """(label, fraction of the travel) for the places a part is looked at besides the one it was exported in."""
    if entry["kind"] == "spin":
        return [(f"turned {360 * f:g}", f) for f in SPIN_STEPS]
    shipped = entry.get("rest", 0.0)
    return [(f"at {entry['limit'] * f:g}", f) for f in (0.0, 1.0) if abs(entry["limit"] * f - shipped) > 1e-6]


def mount_of(aid):
    if school.short(aid) in school.CEILING:
        return CEILING
    return WALL if school.short(aid) in school.WALL + school.RECESSED else FLOOR


def read_model(asset):
    """The triangles of a model as {"": the body, part name: its triangles}, and the moving parts' entries."""
    if asset["interactive"]:
        parts, body, spec = load(asset["id"])
        return {"": body, **parts}, spec
    tris = [tuple((x, -z, y) for x, y, z in tri) for _, tri in triangles(school.MODELS / f"{asset['id']}.glb")]
    return {"": tris}, {}


def floating(asset):
    """[(state, all the pieces as they are then, the indices of those that float)], the rest state first; a later state lists only
    what floats there and did not at rest."""
    groups, spec = read_model(asset)
    base = [piece for group, tris in groups.items() for piece in split(group, tris)]
    mount, seen, enclosed = mount_of(asset["id"]), {}, asset["id"] in INSIDE
    at_rest = loose(base, mount, seen=seen, enclosed=enclosed)
    out = [("rest", base, at_rest)] if at_rest else []
    under = descendants(asset["id"], spec) if spec else {}
    for name, entry in spec.items():
        moved = frozenset(i for i, piece in enumerate(base) if piece.group in under[name])
        for label, fraction in states(entry):
            now = list(base)
            for i in moved:
                now[i] = Piece(base[i].group, posed([f.tri for f in base[i].faces], entry, fraction))
            new = [i for i in loose(now, mount, moved, seen, enclosed) if i not in at_rest]
            if new:
                out.append((f"{name} {label}", now, new))
    return out


def excused(aid, state, piece):
    """Why this piece may float in this state, or None."""
    parts, why = COMES_OFF.get(aid, ((), None))
    if state.split()[0] in parts:
        return why
    size, why = EXEMPT.get(aid, (0.0, None))
    return why if max(high - low for low, high in zip(*piece.box)) <= size else None


def faults(asset):
    """[(state, the low corners of the pieces that float there and may not)]."""
    out = []
    for state, now, indices in floating(asset):
        corners = [[round(v, 2) for v in now[i].box[0]] for i in indices if not excused(asset["id"], state, now[i])]
        if corners:
            out.append((state, corners))
    return out


def cube(low, high):
    """The twelve triangles of a box."""
    c = [(x, y, z) for x in (low[0], high[0]) for y in (low[1], high[1]) for z in (low[2], high[2])]
    quads = ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))
    return [tri for a, b, d, e in quads for tri in ((c[a], c[b], c[d]), (c[a], c[d], c[e]))]


class Synthetic(unittest.TestCase):
    TABLE = cube((0.0, 0.0, 0.0), (0.4, 0.4, 0.5))

    def floats(self, *boxes, enclosed=False):
        built = [p for tris in (self.TABLE, *boxes) for p in split("", tris)]
        return len(loose(built, FLOOR, enclosed=enclosed))

    def test_a_floating_box_is_caught_and_a_resting_one_passes(self):
        self.assertEqual(self.floats(cube((0.1, 0.1, 0.56), (0.2, 0.2, 0.6))), 1)
        self.assertEqual(self.floats(cube((0.1, 0.1, 0.503), (0.2, 0.2, 0.6))), 1)
        self.assertEqual(self.floats(cube((0.1, 0.1, 0.501), (0.2, 0.2, 0.6))), 0)

    def test_a_rod_through_a_plate_and_crossing_edges_touch(self):
        plate = cube((-0.2, 0.1, 0.3), (0.7, 0.2, 0.32))
        self.assertEqual(self.floats(plate, cube((0.55, 0.14, 0.2), (0.56, 0.15, 0.4))), 0)
        self.assertLess(segment_gap((0, 0, 0), (1, 0, 0), (0.5, -1, 0.001), (0.5, 1, 0.001)), TOL)

    def test_a_piece_inside_a_closed_one_touches_only_where_allowed(self):
        within_the_table = cube((0.1, 0.1, 0.1), (0.2, 0.2, 0.2))
        self.assertEqual(self.floats(within_the_table, enclosed=True), 0)
        self.assertEqual(self.floats(within_the_table), 1)

    def test_a_part_that_leaves_its_guide_is_caught(self):
        guide = split("", self.TABLE)
        rod = cube((0.1, 0.1, 0.4), (0.2, 0.2, 0.7))
        for travel, want in ((0.09, []), (0.2, [1])):
            entry = {"kind": "slide", "axis": "z", "limit": travel}
            now = guide + split("Rod", posed(rod, entry, 1.0))
            self.assertEqual(loose(now, FLOOR, frozenset([1])), want)

    def test_the_wall_and_ceiling_hold_too(self):
        shelf = split("", cube((0.0, -0.3, 1.0), (0.4, 0.0, 1.1)))
        lamp = split("", cube((0.0, 0.0, -0.4), (0.2, 0.2, 0.0)))
        self.assertEqual((loose(shelf, WALL), loose(shelf, FLOOR), loose(lamp, CEILING)), ([], [0], []))


class SchoolContact(unittest.TestCase):
    def test_nothing_floats(self):
        for asset in school.SCHOOL:
            with self.subTest(asset["id"]):
                self.assertEqual(faults(asset), [], "pieces with daylight round them (state, their low corners)")


if __name__ == "__main__":
    unittest.main()
