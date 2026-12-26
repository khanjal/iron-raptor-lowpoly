"""A cat's face reads as one: the nose is the foremost point of a blunt muzzle (muzzle pads once read as paw toes, and a nose standing out over them as a beak),
the mouth is a line in the surface below it, the two eyes mirror each other, and each ear and the neck stay joined to the skull, at rest and in the clips."""
import collections
import math
import unittest

from tests import glbrig
from tests.test_flush_marks import _distance
from tests.test_paw_slide import Skin, path_of
from tests.test_profile_and_stripes import swatches
from tools import paints

CATS = ("CatTabby", "CatTuxedo", "CatCalico", "CatSiamese", "CatKitten", "CatOrange", "CatBlack", "CatGrey")
INKS = ("rubber_b", "pink")
IRIS = {"CatTabby": "corn_green", "CatTuxedo": "paint_yellow", "CatCalico": "corn_green", "CatSiamese": "tile_blue", "CatKitten": "tile_blue", "CatOrange": "corn_green", "CatBlack": "paint_yellow", "CatGrey": "corn_green"}
GLINT = "enamel_white"      # not mirrored: it lies on the same side of both eyes
NECK_DEEP = 0.0029          # m: how far inside the skull the neck's end is at rest
MIRRORED = 0.0003           # m
NECK_AXIS = (0.0, math.sin(math.radians(50)), math.cos(math.radians(50)))          # the way the neck's end ring faces
# shares of the head's width
PROUD = 0.005               # what may stand in front of the nose
LIPS = 0.05                 # how far behind the nose's front the lips may be: a few mm
AWRY = (0.5211, 0.8022, 0.2903)           # a slanted line, so it does not run along an edge


def _key(p):
    return tuple(round(c, 5) for c in p)


def _shells(triangles):
    """The triangles (points, colour, bone) in groups that share corners."""
    root = {}

    def find(a):
        root.setdefault(a, a)
        while root[a] != a:
            root[a] = root[root[a]]
            a = root[a]
        return a

    for points, _, _ in triangles:
        first, *others = [_key(p) for p in points]
        for other in others:
            root[find(other)] = find(first)
    out = collections.defaultdict(list)
    for t in triangles:
        out[find(_key(t[0][0]))].append(t)
    return list(out.values())


def _follows(shell, bone):
    return sum(t[2].startswith(bone) for t in shell) > len(shell) / 2


def _points(shell):
    return list({_key(p): p for t in shell for p in t[0]}.values())


class _Face:
    """One cat's head: its skin, its nose pad and its ears, +Z forwards and +Y up."""

    def __init__(self, name):
        path = path_of(name)
        skin = Skin(path)
        names = [n for n, _ in paints.palette_entries()]
        bones = [skin.bone_of(v) for v in skin.vertices]
        self.triangles = [([skin.vertices[i][0] for i in t], names[sw], collections.Counter(bones[i] for i in t).most_common(1)[0][0])
                          for t, sw in zip(skin.triangles, swatches(path))]
        shells = _shells(self.triangles)
        self.skin, self.seen = skin, {}
        neck = max((s for s in shells if _follows(s, "Neck") or _follows(s, "Chest")), key=lambda s: max(p[1] for p in _points(s)))
        self.neck_end = sorted(_points(neck), key=lambda p: -glbrig.dot(p, NECK_AXIS))[:8]
        head = [s for s in shells if _follows(s, "Head")]
        self.skull = max(head, key=len)
        self.ears = [s for s in shells if _follows(s, "Ear")]
        nose = max((s for s in head if s is not self.skull and {t[1] for t in s} == {"pink"}), key=lambda s: max(p[2] for p in _points(s)))
        self.nose_front, self.nose_foot = max(p[2] for p in _points(nose)), min(p[1] for p in _points(nose))
        xs = [p[0] for p in _points(self.skull)]
        self.width = max(xs) - min(xs)
        self.front = max(v[0][2] for v, bone in zip(skin.vertices, bones) if bone == "Head")

    def behind(self, drop):
        """How far behind the nose's front the face's middle is, `drop` head widths below the nose."""
        origin = (0.0003, self.nose_foot - drop * self.width, 1.0)
        hits = [h for t in self.skull if (h := glbrig.hit(origin, (0.0, 0.0, -1.0), t[0])) is not None]
        return (self.nose_front - (1.0 - min(hits))) / self.width

    def mouth(self):
        """The area of ink low on the muzzle's front, left and right of the middle."""
        sides = [0.0, 0.0]
        for points, colour, _ in self.skull:
            x, y, z = (sum(p[k] for p in points) / 3 for k in range(3))
            if colour in INKS and y < self.nose_foot and z > self.nose_front - 0.2 * self.width and abs(x) < 0.35 * self.width:
                cross = glbrig.cross(glbrig.sub(points[1], points[0]), glbrig.sub(points[2], points[0]))
                sides[x > 0] += math.sqrt(glbrig.dot(cross, cross)) / 2
        return sides

    def inside_skull(self, point):
        key = tuple(round(c, 4) for c in point)
        if key not in self.seen:
            crossings = sum((h := glbrig.hit(point, AWRY, t[0])) is not None and h > 0 for t in self.skull)
            self.seen[key] = crossings % 2 == 1
        return self.seen[key]

    def depth(self, point):
        """How far inside the skull a point is (negative: outside)."""
        near = min(_distance(point, t[0]) for t in self.skull)
        return near if self.inside_skull(point) else -near

    def feet(self, ear):
        """The four corners of the ear's foot, and the lower two corners of its lining where they are buried at rest."""
        points = _points(ear)
        tip = max(points, key=lambda p: p[1])
        far = sorted(points, key=lambda p: -math.dist(p, tip))
        lining = sorted(_points([t for t in ear if t[1] == "pink"]), key=lambda p: -math.dist(p, tip))[:2]
        return far[:4], [p for p in lining if self.inside_skull(p)]

    def shown(self, points):
        """[(clip, key, point)] where one of `points` (at rest) comes out of the skull in Idle or Walk; the skull itself turns with the head alone."""
        at = {_key(v[0]): v for v in self.skin.vertices}
        model = self.skin.model
        head, out = model.names.index("Head"), []
        for clip in (c for c in model.clips if c.endswith(("Idle", "Walk"))):
            keys = len(self.skin.times(clip))
            for k in sorted({*range(0, keys, 2), 13, 14, 63, 69, 70, 89} & set(range(keys))):
                pose = model.pose(clip, k)
                for p in points:
                    moved = self.skin.place(pose, at[_key(p)])
                    off = [moved[r] - pose[head][r][3] for r in range(3)]
                    back = tuple(sum(pose[head][r][c] * off[r] for r in range(3)) for c in range(3))
                    if not self.inside_skull(back):
                        out.append((clip, k, p))
        return out

    def eye_mirror(self, iris):
        """The most any corner of one eye's colours is off the same colour of the other, mirrored (m)."""
        mine = [q for points, colour, _ in self.skull if colour == iris for q in points if q[0] > 0]
        middle = [sum(q[k] for q in mine) / len(mine) for k in range(3)]
        reach = max(math.dist(q, middle) for q in mine) + 0.04 * self.width
        worst = 0.0
        for ink in (iris, "rubber"):
            sides = [[], []]
            for points, colour, _ in self.skull:
                if colour not in (ink, GLINT):
                    continue
                for side, sign in enumerate((1, -1)):
                    flipped = [(sign * q[0], q[1], q[2]) for q in points]
                    if all(math.dist(q, middle) < reach for q in flipped):
                        sides[side].append((flipped, colour))
            for one, other in (sides, sides[::-1]):
                corners = {_key(q): q for points, colour in one if colour == ink for q in points}
                worst = max([worst] + [min(_distance(q, t) for t, _ in other) for q in corners.values()])
        return worst


class CatFaces(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.faces = {name: _Face(name) for name in CATS}

    def test_the_nose_is_the_foremost_point_and_the_lips_are_just_behind_it(self):
        for name, face in self.faces.items():
            with self.subTest(name):
                self.assertLessEqual(face.front - face.nose_front, PROUD * face.width, "something stands in front of the nose: a lump of a mouth")
                lips, chin = face.behind(0.03), face.behind(0.12)
                self.assertGreaterEqual(lips, 0.0)
                self.assertLessEqual(lips, LIPS, "the nose overhangs the lips: a beak")
                self.assertGreaterEqual(chin, lips, "the chin stands in front of the lips")

    def test_the_mouth_is_a_line_below_the_nose_the_same_on_both_sides(self):
        for name, face in self.faces.items():
            with self.subTest(name):
                left, right = face.mouth()
                self.assertGreater(min(left, right), 0.0, "no mouth line in the muzzle")
                self.assertAlmostEqual(left, right, delta=0.1 * (left + right))

    def test_each_ears_foot_is_inside_the_skull(self):
        for name, face in self.faces.items():
            self.assertEqual(len(face.ears), 2, name)
            for ear in face.ears:
                points = _points(ear)
                tip = max(points, key=lambda p: p[1])
                for corner in sorted(points, key=lambda p: -math.dist(p, tip))[:4]:
                    with self.subTest(name, corner=corner):
                        self.assertTrue(face.inside_skull(corner), "a corner of the ear's foot stands off the head")

    def test_each_ears_foot_stays_in_the_skull_in_idle_and_walk(self):
        for name, face in self.faces.items():
            with self.subTest(name):
                corners = [p for ear in face.ears for group in face.feet(ear) for p in group]
                self.assertEqual(face.shown(corners)[:3], [], "an ear's foot comes out of the head")

    def test_the_necks_end_is_well_inside_the_skull_and_stays_there(self):
        for name, face in self.faces.items():
            with self.subTest(name):
                self.assertGreaterEqual(min(face.depth(p) for p in face.neck_end), NECK_DEEP, "the neck stands out behind the jaw")
                self.assertEqual(face.shown(face.neck_end)[:3], [], "the neck comes through the head")

    def test_the_eyes_mirror_each_other(self):
        for name, face in self.faces.items():
            with self.subTest(name):
                self.assertLessEqual(face.eye_mirror(IRIS[name]), MIRRORED)


if __name__ == "__main__":
    unittest.main()
