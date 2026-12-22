"""The people's joints and faces, seen close: one skin from waist to knees, eyes that slide flush inside their lids, and nothing small standing off
the chest. Read from the exported GLBs."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import ROOT, EYES, ALIENS, SKIRTED, HEAD_REST, people  # noqa: E402


class PeopleJoints(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = people()

    def test_waist_seat_and_both_legs_are_one_skin(self):
        for name, model in self.models.items():
            if name.split("#")[0] in SKIRTED:
                continue
            whole = [c for c in components(model) if {"calf_l", "calf_r", "pelvis"} <= c]
            self.assertTrue(whole, name)

    def test_badges_and_buttons_lie_on_the_chest(self):
        for name, model in self.models.items():
            for found in small_things(model):
                others = [f for f in model.faces if f[0] not in found]
                proud = [p for p in (proud_of(model, others, model.points[i]) for i in found) if p is not None]
                self.assertLess(max(proud, default=0.0), .012, f"{name} a thing of {len(found)} corners stands off the chest")

    def test_the_eye_bones_are_added_after_the_others(self):
        for name, model in self.models.items():
            self.assertLessEqual(set(EYES), set(model.model.names), name)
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

    def test_the_drawn_details_are_seen(self):
        """Buttons, straps, lapels and pocket seams: what is seen from the front at each of these places is the detail, not what it lies on."""
        spots = {"GP_FbiAgentF_01#0": [("straw", 0.0, z) for z in (1.11, 1.22, 1.33)],
                 "GP_FarmerSpouse_01#0": [("wood_dark", x, z) for x in (.079, -.079) for z in (1.32, 1.40, 1.46)],
                 "GP_FbiAgent_01#0": [("rubber", x, z) for x in (.090, -.090) for z in (1.38, 1.42)],
                 "GP_Mib_01#0": [("rubber", x, z) for x in (.090, -.090) for z in (1.38, 1.42)],
                 "GP_Deputy_01#0": [("khaki_dark", x, z) for x in (.060, -.060) for z in (1.266, 1.345)]}
        for name, wanted in spots.items():
            for colour, x, z in wanted:
                self.assertEqual(front_swatch(self.models[name], x, z), colour, f"{name} at {x}, {z}")

    def test_no_small_thing_on_a_leg_or_the_trunk_stands_off_it(self):
        for name, model in self.models.items():
            if name.split("#")[0] in ALIENS:
                continue                                        # (crests and claws are meant to stand out)
            for found in surfaces(model, lambda i: i):
                points = [model.points[i] for i in found]
                extent = max(max(p[k] for p in points) - min(p[k] for p in points) for k in range(3))
                if len(found) <= 12 and extent < .2 and model.lead[min(found)].startswith(("thigh", "pelvis", "spine")):
                    others = [f for f in model.faces if f[0] not in found]
                    far = max(distance(model, others, p) for p in points)
                    self.assertLess(far, .025, f"{name} a thing of {len(found)} corners")

    def test_the_grey_looks_the_same_on_both_sides(self):
        """Its big eyes: what shows at (x, z) of the face shows at (-x, z), so no facet cuts a corner off one of them."""
        model = self.models["GP_Grey_01#0"]
        eye = [model.points[i] for face, colour in zip(model.faces, model.swatches) if colour == "black" for i in face]
        low, high = min(p[1] for p in eye if p[0] > .04), max(p[1] for p in eye if p[0] > .04)
        right = max(p[0] for p in eye)
        odd = []
        for i in range(12):
            for k in range(12):
                x, y = right * (.3 + .7 * (i + .5) / 12), low + (high - low) * (k + .5) / 12
                if front_of_face(model, x, y) != front_of_face(model, -x, y):
                    odd.append((round(x, 3), round(y, 3)))
        self.assertLessEqual(len(odd), 3, odd)

    def test_the_hoodie_pouch_is_on_both_halves(self):
        model = self.models["GP_FarmerKid_01#1"]
        for x in (.04, -.04):
            self.assertEqual(front_swatch(model, x, 1.12), "cream", f"pouch at {x}")

    def test_spectacle_lenses_are_see_through(self):
        doc = glbrig.read(ROOT / "site" / "models" / "GP_Grandparent_01.glb")[0]
        glass = [p for m in doc["meshes"] for p in m["primitives"] if doc["materials"][p["material"]].get("alphaMode") == "BLEND"]
        self.assertTrue(glass, "the glasses hide the eyes")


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


def front_swatch(model, x, z):
    """The colour seen from the front at (x, z) of the unscaled figure."""
    scale = model.at("Head")[1] / HEAD_REST
    return front_of_face(model, x * scale, z * scale)


def front_of_face(model, x, y):
    """The colour seen from the front at (x, y) of the model."""
    origin, way = (x, y, 5.0), (0.0, 0.0, -1.0)
    hits = ((glbrig.hit(origin, way, [model.points[k] for k in face]), colour) for face, colour in zip(model.faces, model.swatches))
    return min(((t, colour) for t, colour in hits if t is not None and t > 0), default=(0.0, None))[1]


def distance(model, faces, p):
    """How far the point is from the nearest of the faces that pass within 6 cm of it (.06 if none does)."""
    best = .06
    for face in faces:
        corners = [model.points[k] for k in face]
        if all(min(c[k] for c in corners) - best < p[k] < max(c[k] for c in corners) + best for k in range(3)):
            best = min(best, to_triangle(p, *corners))
    return best


def to_triangle(p, a, b, c):
    """The distance from p to the triangle abc."""
    def minus(u, v):
        return tuple(i - j for i, j in zip(u, v))

    def dot(u, v):
        return sum(i * j for i, j in zip(u, v))

    ab, ac, ap = minus(b, a), minus(c, a), minus(p, a)
    d00, d01, d11, d20, d21 = dot(ab, ab), dot(ab, ac), dot(ac, ac), dot(ap, ab), dot(ap, ac)
    whole = d00 * d11 - d01 * d01
    if whole > 1e-18:
        v, w = (d11 * d20 - d01 * d21) / whole, (d00 * d21 - d01 * d20) / whole
        if v >= 0 and w >= 0 and v + w <= 1:
            return math.dist(p, tuple(i + v * j + w * k for i, j, k in zip(a, ab, ac)))
    nearest = []
    for start, end in ((a, b), (b, c), (c, a)):
        along = minus(end, start)
        t = max(0.0, min(1.0, dot(minus(p, start), along) / max(dot(along, along), 1e-18)))
        nearest.append(math.dist(p, tuple(i + t * j for i, j in zip(start, along))))
    return min(nearest)


def proud_of(model, faces, p, out=(0.0, 0.0, 1.0)):
    """How far the point stands out from the faces behind it along out (negative: sunk in them), or None when there is nothing behind it."""
    starts = [tuple(a + .05 * b + nudge for a, b in zip(p, out)) for nudge in (0.0, .0004)]     # nudged, so a ray cannot slip along an edge
    way = tuple(-b for b in out)
    hits = (glbrig.hit(start, way, [model.points[k] for k in f]) for start in starts for f in faces)
    nearest = min((t for t in hits if t is not None and t > 0), default=None)
    return None if nearest is None else nearest - .05


if __name__ == "__main__":
    unittest.main()
