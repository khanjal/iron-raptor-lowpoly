"""The people's joints and faces, seen close: one skin from waist to knees, a neck that goes up into the skull, eyes that slide flush inside their
lids, and nothing small standing off the chest. Read from the exported GLBs, with every vertex skinned by all its weights."""

import json
import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import glbrig

PEOPLE = [a for a in json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"] if a["type"].startswith("people/")]
SKIRTED = ("GP_Waitress_01", "GP_FarmerSpouse_01", "GP_Nordic_01")          # their default outfit has no trousers to join
EYES = ("Eye_L", "Eye_R")
IDENTITY = [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0]]


class Skinned:
    """The default mesh of a GLB: welded points with all their weights, and triangles. glTF axes: +y up, +z the front."""

    def __init__(self, path):
        self.model = glbrig.Model(path)
        doc, binary = self.model.doc, self.model.binary
        welded, self.points, self.held, self.faces = {}, [], [], []
        for prim in doc["meshes"][0]["primitives"]:
            attributes = prim["attributes"]
            position, joints, weights = (glbrig.accessor(doc, binary, attributes[n]) for n in ("POSITION", "JOINTS_0", "WEIGHTS_0"))
            ids = []
            for p, j, w in zip(position, joints, weights):
                skin = tuple(sorted((bone, round(share / sum(w), 3)) for bone, share in zip(j, w) if share > 0))
                key = (tuple(round(c, 6) for c in p), skin)
                if key not in welded:
                    welded[key] = len(self.points)
                    self.points.append(p)
                    self.held.append(skin)
                ids.append(welded[key])
            index = [i[0] for i in glbrig.accessor(doc, binary, prim["indices"])]
            self.faces += [(ids[index[i]], ids[index[i + 1]], ids[index[i + 2]]) for i in range(0, len(index), 3)]
        self.lead = [self.model.names[max(skin, key=lambda s: s[1])[0]] for skin in self.held]
        self.world = {name: self._world(joint, self.model.parent) for name, joint in zip(self.model.names, self.model.joints)}

    def _world(self, node, parents):
        doc = self.model.doc["nodes"][node]
        local = glbrig.compose(doc.get("translation", (0, 0, 0)), doc.get("rotation", (0, 0, 0, 1)), doc.get("scale", (1, 1, 1)))
        return glbrig.times(self._world(parents[node], parents), local) if node in parents else local

    def at(self, bone):
        """Where a bone starts, in the model (from its inverse bind matrix)."""
        inverse = self.model.inverse[self.model.names.index(bone)]
        scale = sum(inverse[0][j] ** 2 for j in range(3))
        return tuple(-sum(inverse[j][i] * inverse[j][3] for j in range(3)) / scale for i in range(3))

    def under(self, bone, name):
        """Whether the bone `name` is `bone` or hangs from it."""
        node = self.model.joints[self.model.names.index(name)]
        wanted = self.model.joints[self.model.names.index(bone)]
        while node != wanted and node in self.model.parent:
            node = self.model.parent[node]
        return node == wanted

    def skinned(self, matrices):
        out = []
        for p, skin in zip(self.points, self.held):
            moved = [glbrig.apply(matrices[bone], p) for bone, _share in skin]
            out.append(tuple(sum(m[k] * share for m, (_bone, share) in zip(moved, skin)) for k in range(3)))
        return out

    def turned(self, yaw, pitch):
        """The points with the head turned (degrees; +pitch up), shared between neck and head as the Look clip shares it."""
        steps = [(bone, about(self.at(bone), yaw * share, -pitch * share)) for bone, share in (("neck_01", .4), ("Head", .6))]
        matrices = []
        for name in self.model.names:
            matrix = IDENTITY
            for bone, step in reversed(steps):
                if self.under(bone, name):
                    matrix = glbrig.times(step, matrix)
            matrices.append(matrix)
        return self.skinned(matrices)


def about(centre, yaw, pitch):
    """A turn of pitch about the sideways axis and then yaw about the upright one, both through centre."""
    a, b = math.radians(yaw), math.radians(pitch)
    up = [[math.cos(a), 0.0, math.sin(a), 0.0], [0.0, 1.0, 0.0, 0.0], [-math.sin(a), 0.0, math.cos(a), 0.0]]
    side = [[1.0, 0.0, 0.0, 0.0], [0.0, math.cos(b), -math.sin(b), 0.0], [0.0, math.sin(b), math.cos(b), 0.0]]
    turn = glbrig.times(up, side)
    for i in range(3):
        turn[i][3] = centre[i] - sum(turn[i][j] * centre[j] for j in range(3))
    return turn


def seen(points, faces, origin, way):
    """Whether the ray meets any triangle."""
    for face in faces:
        t = glbrig.hit(origin, way, [points[i] for i in face])
        if t is not None and t > 0.0:
            return True
    return False


def background(model, points):
    """The places of the neck that show background: rays from the side, the back, back three-quarter and below, through the neck itself from its
    root up into the skull."""
    neck = [p for p, lead in zip(model.points, model.lead) if lead == "neck_01"]
    middle = tuple(sum(c) / len(neck) for c in zip(*neck))
    r = (max(p[0] for p in neck) - min(p[0] for p in neck)) / 2
    low, high = middle[1] - 2 * r, middle[1] + 4 * r
    near = [f for f in model.faces if any(low <= points[i][1] <= high for i in f)]
    views = ((1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (.75, -.1, 1.0), (.3, 1.0, .2))
    found = []
    for up in (-.3, 0.0, .3, .6, .9, 1.2):
        for back in (0.0, -.15, -.3):
            spot = carried(model, points, (middle[0] + .2 * r, middle[1] + up * r, middle[2] + back * r))
            for view in views:
                origin = tuple(s + v * 2.0 for s, v in zip(spot, view))
                if not seen(points, near, origin, tuple(-v for v in view)):
                    found.append((up, back, view))
    return found


def carried(model, points, spot):
    """Where a place in the neck has gone: as the skin round it at rest has, on average."""
    near = sorted(range(len(model.points)), key=lambda i: math.dist(model.points[i], spot))[:10]
    return tuple(s + sum(points[i][k] - model.points[i][k] for i in near) / len(near) for k, s in enumerate(spot))


def surfaces(model, key):
    """The connected surfaces of the faces, as sets of vertex numbers; key(i) says which vertices are one."""
    root = {}

    def find(a):
        while root.setdefault(a, a) != a:
            root[a] = root[root[a]]
            a = root[a]
        return a

    for f in model.faces:
        root[find(key(f[1]))] = find(key(f[0]))
        root[find(key(f[2]))] = find(key(f[0]))
    found = {}
    for i in range(len(model.points)):
        found.setdefault(find(key(i)), set()).add(i)
    return list(found.values())


def components(model):
    """The sets of leading bones of each connected surface."""
    place = [tuple(round(c, 5) for c in p) for p in model.points]
    return [{model.lead[i] for i in found} for found in surfaces(model, place.__getitem__)]


def small_things(model):
    """The little surfaces on the front of the chest and belly (badges, buttons, buckles, collar points)."""
    for found in surfaces(model, lambda i: i):
        points = [model.points[i] for i in found]
        small = max(max(p[0] for p in points) - min(p[0] for p in points), max(p[1] for p in points) - min(p[1] for p in points)) < .09
        lead = model.lead[min(found)]
        if small and len(found) >= 6 and (lead.startswith("spine") or lead == "pelvis") and min(p[2] for p in points) > 0:
            yield found


class PeopleJoints(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = {a["id"]: Skinned(ROOT / "site" / a["glb"]) for a in PEOPLE}

    def test_waist_seat_and_both_legs_are_one_skin(self):
        for name, model in self.models.items():
            if name in SKIRTED:
                continue
            whole = [c for c in components(model) if {"calf_l", "calf_r", "pelvis"} <= c]
            self.assertTrue(whole, name)

    def test_badges_and_buttons_lie_on_the_chest(self):
        for name, model in self.models.items():
            for found in small_things(model):
                others = [f for f in model.faces if f[0] not in found]
                proud = [p for p in (proud_of(model, others, model.points[i]) for i in found) if p is not None]
                self.assertLess(max(proud, default=0.0), .012, f"{name} a thing of {len(found)} corners stands off the chest")

    def test_no_background_between_collar_neck_and_skull(self):
        for name, model in self.models.items():
            for yaw, pitch in ((0, 0), (70, 0), (-70, 0), (0, 35), (0, -40)):
                self.assertEqual(background(model, model.turned(yaw, pitch))[:4], [], f"{name} head {yaw}, {pitch}")

    def test_the_eye_bones_are_added_after_the_others(self):
        for name, model in self.models.items():
            self.assertTrue(set(EYES) <= set(model.model.names), name)
            self.assertTrue(all(model.under("Head", eye) for eye in EYES), name)

    def test_the_eyes_look_about_and_stay_flush(self):
        for name, model in self.models.items():
            channels = model.model.clips["Look"]
            for eye in EYES:
                number = model.model.names.index(eye)
                own = [i for i, lead in enumerate(model.lead) if lead == eye]
                self.assertTrue(own, f"{name} {eye}")
                rest = [f for f in model.faces if model.lead[f[0]] not in EYES and model.lead[f[0]] == "Head"]
                keys = channels[(model.model.joints[number], "translation")][1]
                start = keys[0]
                far = max(math.dist(k, start) for k in keys)
                self.assertGreater(far, .006, f"{name} {eye} does not move")
                for key in sorted({max(range(len(keys)), key=lambda k, axis=axis, way=way: way * keys[k][axis]) for axis in range(3) for way in (1, -1)}):
                    shift = tuple(b - a for a, b in zip(start, keys[key]))
                    self.assertEqual(off_the_eye(model, own, rest, eye, shift), [], f"{name} {eye} key {key}")

    def test_spectacle_lenses_are_see_through(self):
        doc = glbrig.read(ROOT / "site" / "models" / "GP_Grandparent_01.glb")[0]
        glass = [p for m in doc["meshes"] for p in m["primitives"] if doc["materials"][p["material"]].get("alphaMode") == "BLEND"]
        self.assertTrue(glass, "the glasses hide the eyes")


def off_the_eye(model, own, rest, eye, shift):
    """The eye's points that showed at rest and, slid by shift, stand 16 mm off the head or have sunk into it (or left it)."""
    bone = model.world["Head"]
    moved = tuple(sum(bone[i][j] * shift[j] for j in range(3)) for i in range(3))
    axis = [model.world[eye][i][1] for i in range(3)]          # an eye bone points square out of the face
    out = tuple(a / math.hypot(*axis) for a in axis)
    wrong = []
    for i in own:
        was = proud_of(model, rest, model.points[i], out)
        if was is None or was < .001:
            continue                                     # the back of a plate, sunk in the head
        now = proud_of(model, rest, tuple(a + b for a, b in zip(model.points[i], moved)), out)
        if now is None or not -.004 <= now <= .016:                   # a lid lies up to 4 mm over the iris; a domed eye stands 15 mm out
            wrong.append((i, now))
    return wrong


def proud_of(model, faces, p, out=(0.0, 0.0, 1.0)):
    """How far the point stands out from the faces behind it along out (negative: sunk in them), or None when there is nothing behind it."""
    starts = [tuple(a + .05 * b + nudge for a, b in zip(p, out)) for nudge in (0.0, .0004)]     # nudged, so a ray cannot slip along an edge
    way = tuple(-b for b in out)
    hits = (glbrig.hit(start, way, [model.points[k] for k in f]) for start in starts for f in faces)
    nearest = min((t for t in hits if t is not None and t > 0), default=None)
    return None if nearest is None else nearest - .05


if __name__ == "__main__":
    unittest.main()
