"""The great horned owl's clips, read from the built GLB (art/scripts/clips_birds.py): the perch, the two transitions, the wingbeat and the feet on the branch.
glTF axes: +x is the bird's left, +y up, +z its front; the origin is the top of a 6 cm branch along x. Metres."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fastskin import Skinning  # noqa: E402
from peoplerig import ROOT, Skinned  # noqa: E402

GLB = ROOT / "site" / "models" / "GN_OwlGreatHorned_faceted_01.glb"
BRANCH = 0.03
SINK = 0.003
SAME = 0.001                                     # two poses that are one may differ by this
HIDDEN, OPEN = 0.12, 0.2                         # the widest a wing is while hidden, the narrowest while open
TRUNK = ("Hips", "Spine", "Neck")
UP = (0.0123, 1.0, 0.0317)                       # a line up, slanted a little so that it meets no edge
NEAR = 0.02
TOES = ("Toes_L", "Toes_R", "HindToes_L", "HindToes_R")
CLIPS = ("Idle", "TakeOff", "Fly", "Glide", "Land")
FEET = ("Foot_L", "Foot_R")
DRIFT = 0.002                                    # how far a foot that holds the branch may move
PUSH_KEY, GRAB_KEY = 24, 47                      # TakeOff's last key with the feet on the branch, Land's first
DEEPER = 0.001                                   # a wing goes no further into a leg or the head than it does at rest, but for this
STEP = 0.01                                      # the wing's triangles are looked at in points this far apart
WINGS = {side: tuple(f"Wing{n}_{side}" for n in (1, 2, 3)) for side in "LR"}


def less(a, b):
    return tuple(x - y for x, y in zip(a, b))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def meets(p, triangle):
    """Whether the line from p along UP goes through the triangle."""
    a, b, c = triangle
    e1, e2, from_a = less(b, a), less(c, a), less(p, a)
    across = cross(UP, e2)
    det = dot(e1, across)
    if abs(det) < 1e-12:
        return False
    q = cross(from_a, e1)
    u, v = dot(from_a, across) / det, dot(UP, q) / det
    return u >= 0 and v >= 0 and u + v <= 1 and dot(e2, q) / det > 0


def boxed(triangles):
    """The triangles, each with the room (x and z) in which the line up from a point can meet it: the line leans less than NEAR over the bird's height."""
    return [(min(p[0] for p in t) - NEAR, max(p[0] for p in t) + NEAR, min(p[2] for p in t) - NEAR, max(p[2] for p in t) + NEAR, t) for t in triangles]


def inside(p, boxes):
    x, _y, z = p
    return sum(meets(p, t) for x0, x1, z0, z1, t in boxes if x0 <= x <= x1 and z0 <= z <= z1) % 2 == 1


def closest(p, triangle):
    """The distance from p to the triangle."""
    a, b, c = triangle
    ab, ac, ap = less(b, a), less(c, a), less(p, a)
    normal = cross(ab, ac)
    area = dot(normal, normal)
    if area > 1e-18:
        v, w = dot(cross(ap, ac), normal) / area, dot(cross(ab, ap), normal) / area
        if v >= 0 and w >= 0 and v + w <= 1:
            return abs(dot(ap, normal)) / math.sqrt(area)
    return min(to_edge(p, *edge) for edge in ((a, b), (b, c), (c, a)))


def to_edge(p, a, b):
    ab = less(b, a)
    share = max(0.0, min(1.0, dot(less(p, a), ab) / max(dot(ab, ab), 1e-18)))
    return math.dist(p, tuple(x + share * d for x, d in zip(a, ab)))


def grid(triangle):
    """Points over the triangle about STEP apart, its corners among them."""
    a, b, c = triangle
    n = max(1, math.ceil(max(math.dist(a, b), math.dist(b, c), math.dist(c, a)) / STEP))
    for i in range(n + 1):
        for j in range(n + 1 - i):
            u, v = i / n, j / n
            yield tuple(x + u * (y - x) + v * (z - x) for x, y, z in zip(a, b, c))


def solids(faces, points):
    """The faces parted into the closed pieces they make (points at one place are one)."""
    parent = {}

    def root(q):
        while parent.setdefault(q, q) != q:
            q = parent[q]
        return q

    places = [tuple(tuple(round(c, 6) for c in points[i]) for i in f) for f in faces]
    for a, b, c in places:
        parent[root(b)] = root(a)
        parent[root(c)] = root(a)
    out = {}
    for face, place in zip(faces, places):
        out.setdefault(root(place[0]), []).append(face)
    return list(out.values())


def depth_in(solid, triangles):
    """How far the triangles go into the closed solid (metres)."""
    corners = [p for t in solid for p in t]
    low, high = (tuple(f(axis) for axis in zip(*corners)) for f in (min, max))
    boxes, deepest = boxed(solid), 0.0
    for triangle in triangles:
        if any(min(axis) > h or max(axis) < k for axis, k, h in zip(zip(*triangle), low, high)):
            continue
        for p in grid(triangle):
            if all(k < x < h for x, k, h in zip(p, low, high)) and inside(p, boxes):
                deepest = max(deepest, min(closest(p, t) for t in solid))
    return deepest


class BirdClips(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.owl = Skinned(GLB)
        cls.skin = Skinning(cls.owl.points, cls.owl.held, range(len(cls.owl.points)))
        cls.wing_faces = cls.faces_of([name for side in "LR" for name in WINGS[side]])
        cls.solids = {part: solids(cls.faces_of(names), cls.owl.points) for part, names in
                      (("leg", ("LegUpper_L", "LegLower_L")), ("other leg", ("LegUpper_R", "LegLower_R")), ("head", ("Head",)))}
        cls.trunk = [f for f in cls.owl.faces if all(cls.owl.lead[i] in TRUNK for i in f)]

    @classmethod
    def faces_of(cls, names):
        return [f for f in cls.owl.faces if all(cls.owl.lead[i] in names for i in f)]

    def keys(self, clip):
        return range(self.owl.model.keys(clip))

    def at(self, clip, key):
        return self.skin.place(self.owl.pose(clip, key))

    def of(self, points, names):
        return [p for p, bone in zip(points, self.owl.lead) if bone in names]

    def width(self, points, side):
        return math.hypot(*(max(axis) - min(axis) for axis in zip(*self.of(points, WINGS[side]))))

    def same(self, a, b):
        self.assertLess(max(math.dist(p, q) for p, q in zip(a, b)), SAME)

    def test_the_loops_close(self):
        for clip in ("Idle", "Fly", "Glide"):
            with self.subTest(clip):
                self.same(self.at(clip, 0), self.at(clip, self.keys(clip)[-1]))

    def test_the_transitions_join_the_loops(self):
        perched, flying = self.at("Idle", 0), self.at("Fly", 0)
        for clip, first, last in (("TakeOff", perched, flying), ("Land", flying, perched)):
            with self.subTest(clip):
                self.same(self.at(clip, 0), first)
                self.same(self.at(clip, self.keys(clip)[-1]), last)

    def test_every_key_has_one_wing_on_each_side(self):
        """An open wing and no shield outside the trunk, or the shield and no open wing; always the shield while it is perched."""
        for clip in ("Idle", "TakeOff", "Fly", "Glide", "Land"):
            for key in self.keys(clip):
                points = self.at(clip, key)
                for side in "LR":
                    self._one_wing(points, side, f"{clip} key {key}")

    def _one_wing(self, points, side, where):
        width = self.width(points, side)
        if width < HIDDEN:
            return
        self.assertGreater(width, OPEN, f"{where}: the wing is half grown")
        self.assertFalse(where.startswith("Idle"), f"{where}: an open wing on the perch")
        shield = set(self.of(points, (f"WingFold_{side}",)))
        trunk = boxed([tuple(points[i] for i in f) for f in self.trunk])
        self.assertTrue(all(inside(p, trunk) for p in shield), f"{where}: the shield shows beside the open wing")

    def test_the_wings_mirror_in_flight(self):
        for key in self.keys("Fly")[::3]:
            points = self.at("Fly", key)
            left = [(-x, y, z) for x, y, z in self.of(points, WINGS["L"])]
            right = self.of(points, WINGS["R"])
            for ours, theirs in ((left, right), (right, left)):
                self.assertLess(max(min(math.dist(p, q) for q in theirs) for p in ours), 0.002, f"key {key}")

    def test_the_toes_grip_the_branch(self):
        for key in self.keys("Idle"):
            toes = self.of(self.at("Idle", key), TOES)
            self.assertGreater(min(math.hypot(z, y + BRANCH) for _x, y, z in toes), BRANCH - SINK, f"key {key}: a toe is in the branch")
            self.assertLess(min(y for _x, y, _z in toes), -0.004, f"key {key}: no toe reaches round the branch")

    def test_the_feet_hold_the_branch_until_the_push_and_after_the_landing(self):
        held = [i for i, bone in enumerate(self.owl.lead) if bone in FEET + TOES]
        rest = self.at("Idle", 0)
        for clip, keys in (("TakeOff", range(PUSH_KEY + 1)), ("Land", range(GRAB_KEY, len(self.keys("Land"))))):
            worst = max((max(math.dist(points[i], rest[i]) for i in held), key) for key in keys for points in [self.at(clip, key)])
            with self.subTest(clip):
                self.assertLessEqual(worst[0], DRIFT, f"a foot is {worst[0] * 1000:.1f} mm off its place at key {worst[1]}")

    def test_the_wings_stay_out_of_the_legs_and_the_head(self):
        """At every key of every clip, the open wing's sheets and fingers against the legs and the head."""
        rest = self.at("Idle", 0)
        allowed = {part: self._depth(rest, pieces) + DEEPER for part, pieces in self.solids.items()}
        for clip in CLIPS:
            worst = dict.fromkeys(self.solids, (0.0, 0))
            for key in self.keys(clip):
                points = self.at(clip, key)
                if self.width(points, "L") >= HIDDEN:
                    worst = {part: max(worst[part], (self._depth(points, pieces), key)) for part, pieces in self.solids.items()}
            for part, (depth, key) in worst.items():
                with self.subTest(clip=clip, part=part):
                    self.assertLessEqual(depth, allowed[part], f"the wing is {depth * 1000:.1f} mm in the {part} at key {key}")

    def _depth(self, points, pieces):
        """How far the wings go into the closed pieces."""
        wings = [tuple(points[i] for i in f) for f in self.wing_faces]
        return max(depth_in([tuple(points[i] for i in f) for f in piece], wings) for piece in pieces)


if __name__ == "__main__":
    unittest.main()
