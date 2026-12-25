"""The people's eyelids (art/scripts/people_lids.py): the bones eyelid_l and eyelid_r under the head, a lid for each eye, the two exact mirrors. Open, no
part of a lid can be seen, the eye is bare and no iris shows under the lower lid; turned CLOSE degrees about the bone's X axis it covers the eye, from
60 degrees to either side and 20 above and below. The turn is looked at every 5 degrees: where a lid passes through a brow, glasses, hair or nose, the
crossing is inside the skull, where nothing of it shows. The lid is the colour of the skin round the eye; every clip leaves it open. The manifest says
how each model shuts its lids (the dogs' values are their own)."""

import json
import math
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import ALIENS, GREYS, PEOPLE, ROOT, Skinned, surfaces  # noqa: E402

CLOSE = 160.0                  # degrees, about each lid bone's +X; no slide
BONES = ("eyelid_l", "eyelid_r")
TRIANGLES = 120                # both lids together
LASHES = ("shadow", "dark_brown")                    # the dark line at a lid's lower edge
OUT = 0.0001                   # m: how far a point of an open lid may stand out of what hides it
OFF = 0.5                      # degrees
SHUT = 160.0                     # degrees a shut lid has turned (the models' "eyelids" value)
SHUTS = {"LieDown": (False, True), "Sleep": (True, True), "GetUp": (True, False)}      # whether the eyes are shut at the first and last key
SWEEP = tuple(float(a) for a in range(0, int(CLOSE) + 1, 5))
YAWS = (-60, -45, -30, -15, 0, 15, 30, 45, 60)      # degrees off the way the eye looks, from which a shut eye is looked at
PITCHES = (-20, -10, 0, 10, 20)
STRIP = 0.00005                # m: the most of an open eye's iris that may show under the lower lid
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


def crossings(first, second):
    """Where an edge of either triangle passes through the other."""
    for one, other in ((first, second), (second, first)):
        for a, b in zip(one, one[1:] + one[:1]):
            t = glbrig.hit(a, glbrig.sub(b, a), other)
            if t is not None and 0.0 <= t <= 1.0:
                yield tuple(a[k] + (b[k] - a[k]) * t for k in range(3))


def looks(side, way, up):
    """The directions from which a shut eye is looked at."""
    for yaw in map(math.radians, YAWS):
        for pitch in map(math.radians, PITCHES):
            yield tuple(way[i] * math.cos(yaw) * math.cos(pitch) + side[i] * math.sin(yaw) * math.cos(pitch) + up[i] * math.sin(pitch) for i in range(3))


def front(triangle, way):
    """Whether a triangle is drawn for a viewer that way: the models are one-sided, a face seen from behind is not there."""
    a, b, c = triangle
    return glbrig.dot(glbrig.cross(glbrig.sub(b, a), glbrig.sub(c, a)), way) > 0


def seen(point, way, triangles):
    """Whether nothing stands between a point and a viewer that way. The triangle that was in the way last is tried first."""
    start = tuple(point[i] + way[i] * 3e-5 for i in range(3))
    for at, triangle in enumerate(triangles):
        if front(triangle, way) and (glbrig.hit(start, way, triangle) or -1.0) > 0.0:
            triangles.insert(0, triangles.pop(at))
            return False
    return True


def samples(corners, n=3):
    """Points spread over a triangle, just inside its edges."""
    a, b, c = corners
    for i in range(n + 1):
        for j in range(n + 1 - i):
            u, v = (i + .05) / (n + .15), (j + .05) / (n + .15)
            yield tuple(a[k] + (b[k] - a[k]) * u + (c[k] - a[k]) * v for k in range(3))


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

    def eye_faces(self, bone):
        """The faces of an eye: its iris and catch light (on the eye's bone), its white and its upper line."""
        sign = 1 if bone == "eyelid_l" else -1
        iris = "Eye_L" if sign > 0 else "Eye_R"
        _, box = self.eye(bone)
        turning = [n for n, f in enumerate(self.model.faces) if all(self.model.lead[i] == iris for i in f)]
        still = [n for n in self.head if not self.model.swatches[n].startswith("skin") and self.of_the_eye(n, box) and self.corners(n)[0][0] * sign > 0]
        return turning, still

    def plates(self, bone):
        """The skin plates above and below an open eye: (the outline in front, the faces) of each."""
        sign = 1 if bone == "eyelid_l" else -1
        _, box = self.eye(bone)
        middle = ((box[0] + box[1]) / 2, (box[2] + box[3]) / 2)
        out = []
        for piece in surfaces(self.model, lambda i: i):
            faces = [n for n in self.head if self.model.faces[n][0] in piece and self.model.swatches[n].startswith("skin")]
            points = {tuple(round(c, 5) for c in self.model.points[i]) for n in faces for i in self.model.faces[n]}
            near_eye = points and all(p[0] * sign > 0 and abs(p[0] - middle[0]) < .035 and abs(p[1] - middle[1]) < .028 for p in points)
            if len(points) == 12 and near_eye:
                front_of = {}
                for p in sorted(points, key=lambda p: p[2]):
                    front_of[(p[0], p[1])] = p
                out.append((list(front_of.values()), set(faces)))
        return out

    def outer(self, bone, plate):
        """The points of a plate's outline that should lie on the face: its two ends along the eye and its two outer corners."""
        _, box = self.eye(bone)
        across, height = (box[0] + box[1]) / 2, (box[2] + box[3]) / 2
        ends = sorted(plate, key=lambda p: abs(p[0] - across))[-2:]
        corners = sorted((p for p in plate if p not in ends), key=lambda p: abs(p[1] - height))[-2:]
        return ends + corners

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
                    open_ += ignore or not blocked(p, look, [t for t in lid if front(t, look)])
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

    def test_shut_no_eye_shows_from_the_sides_above_or_below(self):
        for name, face in self.faces.items():
            for bone in BONES:
                with self.subTest(name, bone=bone):
                    at, (side, way, _) = frame(face.model, bone)
                    turning, still = face.eye_faces(bone)
                    eye = set(turning) | set(still)
                    occluders = [[turned(p, at, side, CLOSE) for p in face.corners(n)] for n in face.lids[bone]]
                    occluders += [face.corners(n) for n in face.head if n not in eye and near(at, face.corners(n), 0.09)]
                    points = []
                    for n in eye:
                        a, b, c = face.corners(n)
                        out = glbrig.cross(glbrig.sub(b, a), glbrig.sub(c, a))
                        points += [(p, out) for p in samples((a, b, c))]
                    shows = [(p, d) for d in looks(side, way, glbrig.cross(way, side)) for p, out in points
                             if glbrig.dot(out, d) > 0 and seen(p, d, occluders)]
                    self.assertEqual(shows[:3], [])

    def test_open_no_iris_shows_under_the_lower_lid(self):
        for name, face in self.faces.items():
            for bone in BONES:
                with self.subTest(name, bone=bone):
                    at, (side, way, _) = frame(face.model, bone)
                    up = glbrig.cross(way, side)
                    iris = [face.corners(n) for n in face.eye_faces(bone)[0]]
                    skin = [face.corners(n) for n in face.head if face.model.swatches[n].startswith("skin")]
                    across, height = ([glbrig.dot(glbrig.sub(p, at), axis) for f in iris for p in f] for axis in (side, up))
                    middle, centre = (min(across) + max(across)) / 2, (min(height) + max(height)) / 2
                    for u in (middle - .003, middle, middle + .003):
                        v, hidden, strip = centre, None, 0.0
                        while v > min(height):
                            start = tuple(at[k] + side[k] * u + up[k] * v + way[k] * .1 for k in range(3))
                            back = tuple(-w for w in way)
                            hits = [t for t in (glbrig.hit(start, back, f) for f in iris) if t is not None and t > 0]
                            if hits:
                                point = tuple(start[k] + back[k] * min(hits) for k in range(3))
                                if not seen(point, way, skin):
                                    hidden = v if hidden is None else hidden
                                elif hidden is not None:
                                    strip = max(strip, hidden - v)
                            v -= STRIP / 2
                        self.assertLessEqual(strip, STRIP, "iris under the lower lid")

    def test_the_skin_round_the_open_eyes_lies_on_the_face_left_and_right_alike(self):
        for name, face in self.faces.items():
            if "Nordic" in name:
                continue
            with self.subTest(name):
                plates = {bone: face.plates(bone) for bone in BONES}
                left, right = ([p for plate, _ in plates[bone] for p in plate] for bone in BONES)
                self.assertEqual([len(plates[bone]) for bone in BONES], [2, 2], "an upper and a lower plate to each eye")
                worst = max(min(math.dist((-p[0], p[1], p[2]), q) for q in right) for p in left)
                self.assertLess(worst, 0.0005, "left and right differ")
                for bone in BONES:
                    for plate, faces in plates[bone]:
                        under = [face.corners(n) for n in face.head if n not in faces and face.model.swatches[n].startswith("skin")]
                        for p in face.outer(bone, plate):
                            depths = [1.0 - t for t in (glbrig.hit((p[0], p[1], 1.0), (0.0, 0.0, -1.0), c) for c in under) if t is not None and t > 0]
                            self.assertLess(abs(p[2] - max(depths)), 0.0005, f"{bone}: stands off the face or sunk in it at {p}")

    def test_the_manifest_says_how_each_person_shuts_them(self):
        manifest = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
        shut = {a["id"]: a["eyelids"] for a in manifest["assets"] if "eyelids" in a}
        for aid in {name.split("#")[0] for name in self.models}:
            self.assertEqual(shut.get(aid), {"turn": CLOSE, "shift": 0.0}, aid)
        self.assertEqual({v["turn"] for k, v in shut.items() if "Dog" in k}, {-CLOSE})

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
                    at, (side, way, _) = frame(face.model, bone)
                    things = [face.corners(n) for n in face.head if not face.model.swatches[n].startswith("skin")
                              and face.model.swatches[n] != WHITE and not face.of_the_eye(n, box)]
                    things += [face.corners(n) for n in nose(face)]
                    lid = [face.corners(n) for n in face.lids[bone]]
                    reach = max(math.dist(p, at) for f in lid for p in f) + 0.002
                    things = [t for t in things if near(at, t, reach)]
                    for degrees in SWEEP:
                        moved = [[turned(p, at, side, degrees) for p in f] for f in lid]
                        cut = [p for f in moved for t in things for p in crossings(f, t)]
                        if cut:
                            occluders = moved + [face.corners(n) for n in face.head]
                            shows = [p for p in cut if any(seen(p, d, occluders) for d in looks(side, way, glbrig.cross(way, side)))]
                            self.assertEqual(shows[:3], [], f"cuts where it shows at {degrees} degrees")

    def test_every_clip_leaves_the_eyes_open(self):
        for name, face in self.faces.items():
            model = face.model.model
            for bone in BONES:
                node = model.joints[model.names.index(bone)]
                rest = model.doc["nodes"][node].get("rotation", (0, 0, 0, 1))
                for clip, channels in model.clips.items():
                    with self.subTest(name, bone=bone, clip=clip):
                        turned = [2 * math.degrees(math.acos(min(1.0, abs(sum(a * b for a, b in zip(q, rest)))))) for q in channels[(node, "rotation")][1]]
                        if clip not in SHUTS:
                            self.assertLess(max(turned), OFF)
                            continue
                        # a sleep clip shuts them: each end is as that clip begins and ends, and between they are never past shut
                        self.assertLess(max(turned), SHUT + OFF)
                        for off, shut in zip((turned[0], turned[-1]), SHUTS[clip]):
                            self.assertAlmostEqual(off, SHUT if shut else 0.0, delta=OFF)
                        if all(SHUTS[clip]):
                            self.assertGreater(min(turned), SHUT - OFF)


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
