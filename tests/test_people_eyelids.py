"""The people's eyelids (art/scripts/people_lids.py): the bones eyelid_l and eyelid_r under the head, a lid for each eye, the two exact mirrors. Open, no
part of a lid can be seen and the eye is bare; turned CLOSE degrees about the bone's X axis it covers the eye. On the way it cuts through no brow, glasses,
hair or nose. The lid is the colour of the skin round the eye; every clip leaves it open."""

import math
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import ALIENS, GREYS, PEOPLE, ROOT, Skinned, surfaces  # noqa: E402

CLOSE = 160.0                  # degrees, about each lid bone's +X: the same as the dogs'
BONES = ("eyelid_l", "eyelid_r")
TRIANGLES = 96                 # both lids together
LASHES = ("shadow", "dark_brown")                    # the dark line at a lid's lower edge
OUT = 0.0001                   # m: how far a point of an open lid may stand out of what hides it
OFF = 0.5                      # degrees
SWEEP = (0.0, 20.0, 40.0, 60.0, 80.0, 100.0, 120.0, 140.0, CLOSE)
TILTS = (0.0, 20.0, -20.0)     # degrees off the way the eye looks, across and up
WHITE = "label_white"
FLAT = 0.0025                  # m: how far the shut lid may stand in front of the eye it covers
LARGER = 1.12                  # of the eye's width and height: the most of a shut lid that may show
AROUND = 0.03                  # m: the head's faces this near an eye's middle are the skin round it
# directions from which a lid might be seen: all round, but not from underneath the chin
SEEN_FROM = [(math.cos(up) * math.sin(yaw), math.sin(up), math.cos(up) * math.cos(yaw))
             for up in (math.radians(a) for a in (-35, 0, 35, 70)) for yaw in (math.radians(a) for a in range(0, 360, 30))]


def humans():
    """(name, mesh) of every human person and the Nordic, every outfit, by "id#mesh"."""
    out = {}
    for asset in PEOPLE:
        if asset["id"] in (*ALIENS, *GREYS):
            continue
        path = ROOT / "site" / asset["glb"]
        for mesh in range(len(glbrig.read(path)[0]["meshes"])):
            out[f"{asset['id']}#{mesh}"] = Skinned(path, mesh)
    return out


def frame(model, name):
    """(the joint's place, its axes) at rest, in the mesh's space."""
    m = model.model.inverse[model.model.names.index(name)]
    rows = [m[r][:3] for r in range(3)]
    det = glbrig.dot(rows[0], glbrig.cross(rows[1], rows[2]))
    columns = [tuple(v / det for v in glbrig.cross(rows[(r + 1) % 3], rows[(r + 2) % 3])) for r in range(3)]
    inverse = list(zip(*columns))
    place = tuple(-glbrig.dot(inverse[r], (m[0][3], m[1][3], m[2][3])) for r in range(3))
    axes = [tuple(inverse[r][c] for r in range(3)) for c in range(3)]
    return place, [tuple(v / math.sqrt(glbrig.dot(a, a)) for v in a) for a in axes]


def turned(point, centre, axis, degrees):
    """`point` turned about the line through `centre` along the unit `axis`."""
    v, a = glbrig.sub(point, centre), math.radians(degrees)
    w, along = glbrig.cross(axis, v), glbrig.dot(axis, v)
    return tuple(centre[i] + v[i] * math.cos(a) + w[i] * math.sin(a) + axis[i] * along * (1 - math.cos(a)) for i in range(3))


def blocked(start, way, triangles):
    return any((glbrig.hit(start, way, t) or -1.0) > 0.0 for t in triangles)


def crosses(first, second):
    """Whether an edge of either triangle passes through the other."""
    for one, other in ((first, second), (second, first)):
        for a, b in zip(one, one[1:] + one[:1]):
            t = glbrig.hit(a, glbrig.sub(b, a), other)
            if t is not None and 0.0 <= t <= 1.0:
                return True
    return False


class Face:
    """One mesh's lids, eyes and what is round them."""

    def __init__(self, model):
        self.model = model
        self.lids = {}
        for bone in BONES:
            self.lids[bone] = [n for n, f in enumerate(model.faces) if all(model.lead[i] == bone for i in f)]
        lid_faces = {n for faces in self.lids.values() for n in faces}
        self.others = [n for n in range(len(model.faces)) if n not in lid_faces]
        self.head = [n for n in self.others if all(model.lead[i] == "Head" for i in model.faces[n])]

    def corners(self, n):
        return [self.model.points[i] for i in self.model.faces[n]]

    def eye(self, bone):
        """The eye under a lid: (its white's and iris's outward points, its box (x low, x high, y low, y high))."""
        sign = 1 if bone == "eyelid_l" else -1
        iris = {i for i, lead in enumerate(self.model.lead) if lead == ("Eye_L" if sign > 0 else "Eye_R")}
        white = {i for n in self.head if self.model.swatches[n] == WHITE for i in self.model.faces[n] if self.model.points[i][0] * sign > 0}
        points = [self.model.points[i] for i in white | iris]
        way = frame(self.model, bone)[1][1]
        front = max(glbrig.dot(p, way) for p in points)
        box = tuple(f(p[k] for p in points) for k in (0, 1) for f in (min, max))
        return [p for p in points if glbrig.dot(p, way) > front - 0.006], box

    def of_the_eye(self, n, box):
        """Whether a face lies wholly within an eye's white, as its iris, catch light and upper line do."""
        return all(box[0] - 0.004 <= p[0] <= box[1] + 0.004 and box[2] - 0.003 <= p[1] <= box[3] + 0.003 for p in self.corners(n))


class Eyelids(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = humans()
        cls.faces = {name: Face(model) for name, model in cls.models.items()}

    def test_every_person_is_looked_at(self):
        self.assertEqual(len({name.split("#")[0] for name in self.models}), 12)

    def test_each_lid_has_a_bone_under_the_head_and_few_triangles(self):
        for name, face in self.faces.items():
            with self.subTest(name):
                model = face.model
                nodes, names = model.model.doc["nodes"], model.model.names
                head = model.model.joints[names.index("Head")]
                for bone in BONES:
                    self.assertIn(model.model.joints[names.index(bone)], nodes[head]["children"])
                self.assertEqual(sum(map(len, face.lids.values())), TRIANGLES)

    def test_left_is_right_mirrored(self):
        for name, face in self.faces.items():
            with self.subTest(name):
                left, right = ({i for n in face.lids[bone] for i in face.model.faces[n]} for bone in BONES)
                theirs = [face.model.points[i] for i in right]
                worst = max(min(math.dist((-p[0], p[1], p[2]), q) for q in theirs) for p in (face.model.points[i] for i in left))
                self.assertEqual(len(left), len(right))
                self.assertLess(worst, 1e-5)
                (at_l, (x_l, _, _)), (at_r, (x_r, _, _)) = (frame(face.model, bone) for bone in BONES)
                self.assertLess(math.dist((-at_l[0], at_l[1], at_l[2]), at_r), 1e-5)
                self.assertLess(math.dist((x_l[0], -x_l[1], -x_l[2]), x_r), 1e-4, "the lids do not turn alike")

    def test_a_lid_is_the_skin_round_its_eye_with_a_dark_lash_line(self):
        for name, face in self.faces.items():
            for bone in BONES:
                with self.subTest(name, bone=bone):
                    _, box = face.eye(bone)
                    middle = ((box[0] + box[1]) / 2, (box[2] + box[3]) / 2)
                    near = Counter(face.model.swatches[n] for n in face.head if face.model.swatches[n].startswith("skin")
                                   and any(math.dist(p[:2], middle) < AROUND for p in face.corners(n)))
                    used = Counter(face.model.swatches[n] for n in face.lids[bone])
                    skin = near.most_common(1)[0][0]
                    self.assertEqual(used.most_common(1)[0][0], skin)
                    self.assertEqual(len(used), 2)
                    self.assertIn(next(s for s in used if s != skin), LASHES)

    def test_open_no_lid_can_be_seen(self):
        for name, face in self.faces.items():
            with self.subTest(name):
                near = [face.corners(n) for n in face.others if any(face.model.lead[i] in ("Head", "neck_01") for i in face.model.faces[n])]
                seen = []
                for i in sorted({i for faces in face.lids.values() for n in faces for i in face.model.faces[n]}):
                    p = face.model.points[i]
                    for way in SEEN_FROM:
                        start = tuple(c + w * OUT for c, w in zip(p, way))
                        if not blocked(start, way, near):
                            seen.append((p, way))
                            break
                self.assertEqual(seen[:3], [])

    def bare(self, face, bone, degrees, ignore):
        """The share of the lines of sight to the eye that neither the skin of the head (if not ignored) nor the lid crosses."""
        at, (side, way, _) = frame(face.model, bone)
        lid = [[turned(p, at, side, degrees) for p in face.corners(n)] for n in face.lids[bone]]
        skin = [face.corners(n) for n in face.head if face.model.swatches[n].startswith("skin")]
        points, _ = face.eye(bone)
        up = glbrig.cross(way, side)
        total = open_ = 0
        for tilt in TILTS:
            for axis in (side, up):
                look = turned(way, (0, 0, 0), axis, tilt)
                for p in points:
                    if blocked(p, look, skin):
                        continue
                    total += 1
                    open_ += ignore or not blocked(p, look, lid)
        return total, open_ / total if total else 0.0

    def test_open_the_eye_is_bare_and_shut_it_is_covered(self):
        for name, face in self.faces.items():
            for bone in BONES:
                with self.subTest(name, bone=bone):
                    total, _ = self.bare(face, bone, 0.0, True)
                    self.assertGreater(total, 20, "no eye to see")
                    points, _ = face.eye(bone)
                    at, (side, way, _) = frame(face.model, bone)
                    lid = [face.corners(n) for n in face.lids[bone]]
                    self.assertEqual([p for p in points if blocked(p, way, lid)], [], "the open lid is over the eye")
                    self.assertEqual(self.bare(face, bone, CLOSE, False)[1], 0.0)

    def test_a_shut_lid_is_little_larger_than_the_eye(self):
        for name, face in self.faces.items():
            for bone in BONES:
                with self.subTest(name, bone=bone):
                    points, box = face.eye(bone)
                    at, (side, way, _) = frame(face.model, bone)
                    shown = min(glbrig.dot(p, way) for p in points)          # what of the lid stands in front of the white is what is seen
                    lid = [turned(face.model.points[i], at, side, CLOSE) for n in face.lids[bone] for i in face.model.faces[n]]
                    seen = [p for p in lid if glbrig.dot(p, way) > shown]
                    eye = [p for n in face.head if face.of_the_eye(n, box) for p in face.corners(n)
                           if face.model.swatches[n] in LASHES and glbrig.dot(p, way) > shown] + points
                    for k in (0, 1):
                        size = [max(p[k] for p in group) - min(p[k] for p in group) for group in (seen, eye)]
                        self.assertLessEqual(size[0], size[1] * LARGER + 0.0001, "wider" if k == 0 else "taller")

    def test_a_shut_lid_lies_flat_on_the_eye(self):
        for name, face in self.faces.items():
            for bone in BONES:
                with self.subTest(name, bone=bone):
                    points, box = face.eye(bone)
                    at, (side, way, _) = frame(face.model, bone)
                    line = [p for n in face.head if face.of_the_eye(n, box) and face.model.swatches[n] in LASHES for p in face.corners(n)]
                    eye = max(glbrig.dot(p, way) for p in points + line)
                    lid = max(glbrig.dot(turned(face.model.points[i], at, side, CLOSE), way) for n in face.lids[bone] for i in face.model.faces[n])
                    self.assertLessEqual(lid - eye, FLAT, "the shut lid stands out like a box")

    def test_shutting_a_lid_cuts_through_no_brow_glasses_hair_or_nose(self):
        for name, face in self.faces.items():
            for bone in BONES:
                with self.subTest(name, bone=bone):
                    _, box = face.eye(bone)
                    at, (side, _, _) = frame(face.model, bone)
                    things = [face.corners(n) for n in face.head if not face.model.swatches[n].startswith("skin")
                              and face.model.swatches[n] != WHITE and not face.of_the_eye(n, box)]
                    things += [face.corners(n) for n in nose(face)]
                    lid = [face.corners(n) for n in face.lids[bone]]
                    reach = max(math.dist(p, at) for f in lid for p in f) + 0.002
                    things = [t for t in things if near(at, t, reach)]
                    for degrees in SWEEP:
                        moved = [[turned(p, at, side, degrees) for p in f] for f in lid]
                        self.assertFalse(any(crosses(f, t) for f in moved for t in things), f"cuts at {degrees} degrees")

    def test_every_clip_leaves_the_eyes_open(self):
        for name, face in self.faces.items():
            model = face.model.model
            for bone in BONES:
                node = model.joints[model.names.index(bone)]
                rest = model.doc["nodes"][node].get("rotation", (0, 0, 0, 1))
                for clip, channels in model.clips.items():
                    with self.subTest(name, bone=bone, clip=clip):
                        for q in channels[(node, "rotation")][1]:
                            off = 2 * math.degrees(math.acos(min(1.0, abs(sum(a * b for a, b in zip(q, rest))))))
                            self.assertLess(off, OFF)


def near(at, triangle, reach):
    """Whether a triangle's box comes within reach of a place."""
    return math.sqrt(sum(max(min(p[k] for p in triangle) - at[k], 0.0, at[k] - max(p[k] for p in triangle)) ** 2 for k in range(3))) < reach


def nose(face):
    """The faces of the nose: the surface of skin, other than the head itself, that crosses the middle of the face and reaches furthest forward."""
    model = face.model
    wanted = set(face.head)
    pieces = []
    for piece in surfaces(model, lambda i: i):
        faces = [n for n in wanted if model.faces[n][0] in piece and model.swatches[n].startswith("skin")]
        xs = [model.points[i][0] for i in piece]
        if faces and min(xs) < 0 < max(xs) and max(xs) - min(xs) < 0.08:
            pieces.append(faces)
    return max(pieces, key=lambda fs: max(model.points[i][2] for n in fs for i in model.faces[n]))


if __name__ == "__main__":
    unittest.main()
