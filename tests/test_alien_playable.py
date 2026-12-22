"""What a playable alien needs (docs/assets/briefs/aliens.md, "Playable aliens"): its extra clips at the speeds the manifest states, a low
crouch, two hand points, and the clips it had before left alone."""
import hashlib
import json
import struct
import unittest

from tests import alienlimbs, glbrig

AID = "GA_Insectoid_01"
MOVES = ("Walk", "Run", "Scuttle", "Sprint", "CrouchWalk")
SLIDE = 0.01                    # metres a planted foot may drift from the stated speed
DOWN = 0.003                    # metres above its rest height within which a foot counts as planted
UNDER = -0.005                  # metres: nothing goes further under the floor than this
HEAD = (1.23, 1.31)             # the top of the head in the crouch (1.05 m at the game's scale of 0.82)
CLEAR = 0.3                     # metres the abdomen stays off the ground
HANDS = {"HandSlot_L": ("Fore_L", (-0.060, 0.662, 0.071)), "HandSlot_R": ("Fore_R", (0.060, 0.662, 0.071))}          # in glTF's axes
CLAWS = ("Head", "Mandible_L", "Mandible_R", "Spine")
# the first 16 characters of each old clip's channels, taken from the model as it was before these additions
OLD = {"Idle": "896516922e5c8018", "Walk": "2bb227d1472c50f6", "Run": "45f635dd0ce194d3", "Carry": "fdf45bc90b329c3b"}
SIZES = {"SCALAR": 4, "VEC3": 12, "VEC4": 16}


def read(path):
    """The JSON and the binary chunk of a GLB."""
    data = path.read_bytes()
    length = struct.unpack("<I", data[12:16])[0]
    return json.loads(data[20:20 + length]), data[28 + length:]


def data_of(gltf, blob, index):
    accessor = gltf["accessors"][index]
    start = gltf["bufferViews"][accessor["bufferView"]].get("byteOffset", 0) + accessor.get("byteOffset", 0)
    return blob[start:start + accessor["count"] * SIZES[accessor["type"]]]


def digest(gltf, blob, clip):
    rows = sorted((gltf["nodes"][c["target"]["node"]]["name"], c["target"]["path"], clip["samplers"][c["sampler"]]["input"],
                   clip["samplers"][c["sampler"]]["output"]) for c in clip["channels"])
    found = hashlib.sha256()
    for name, path, times, values in rows:
        if name not in HANDS:
            found.update(name.encode() + path.encode() + data_of(gltf, blob, times) + data_of(gltf, blob, values))
    return found.hexdigest()[:16]


class Playable(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = alienlimbs.load(AID)
        cls.gltf, cls.blob = read(alienlimbs.SITE / "models" / f"{AID}.glb")
        manifest = json.loads((alienlimbs.SITE / "manifest.json").read_text(encoding="utf-8"))
        cls.entry = next(a for a in manifest["assets"] if a["id"] == AID)

    def points(self, pose, bone):
        return [glbrig.skinned(pose, s, p) for part in self.model.parts if self.model.names[part.bone] == bone
                for s, p in zip(part.shares, part.points)]

    def test_the_clips_it_had_are_unchanged(self):
        now = {c["name"]: digest(self.gltf, self.blob, c) for c in self.gltf["animations"] if c["name"] in OLD}
        self.assertEqual(now, OLD)

    def test_every_moving_clip_states_its_speed(self):
        self.assertEqual(set(self.entry["gaits"]), set(MOVES))
        for clip, gait in self.entry["gaits"].items():
            with self.subTest(clip):
                self.assertAlmostEqual((self.model.keys(clip) - 1) / 60.0, gait["seconds"], delta=0.02)
                self.assertGreaterEqual(2.0 / gait["seconds"], 1.4, "steps a second")
        gaits = self.entry["gaits"]
        self.assertAlmostEqual(gaits["Scuttle"]["speed"], 4.7, delta=0.05)
        self.assertAlmostEqual(gaits["Sprint"]["speed"], 9.15, delta=0.05)
        self.assertTrue(2.0 <= gaits["CrouchWalk"]["speed"] <= 2.5)

    def joint(self, name):
        """Where a bone's head is at rest: no bone of the file is turned at rest, so the offsets up to the root add up."""
        nodes, at = self.gltf["nodes"], [0.0, 0.0, 0.0]
        found = next((i for i, n in enumerate(nodes) if n.get("name") == name), None)
        while found is not None:
            at = [c + t for c, t in zip(at, nodes[found].get("translation", (0, 0, 0)))]
            found = next((i for i, n in enumerate(nodes) if found in n.get("children", ())), None)
        return tuple(at)

    def stances(self, clip, foot):
        """For every time the foot is down: where its ankle is, forward, on ground that goes by at the stated speed."""
        gait, keys, rest = self.entry["gaits"][clip], self.model.keys(clip) - 1, self.joint(foot)
        bone = self.model.names.index(foot)
        ankles = [glbrig.apply(self.model.pose(clip, k)[bone], rest) for k in range(keys)]
        down = [a[1] < rest[1] + DOWN for a in ankles]
        first = down.index(False)          # start in the air, so that no stance is cut in two by the loop's end
        runs = [[]]
        for n in range(first, first + keys):
            if down[n % keys]:
                runs[-1].append(ankles[n % keys][2] + gait["speed"] * gait["seconds"] * n / keys)
            elif runs[-1]:
                runs.append([])
        return [r for r in runs if r]

    def test_planted_feet_do_not_slide_at_that_speed(self):
        for clip in MOVES:
            for foot in ("Foot_L", "Foot_R"):
                runs = self.stances(clip, foot)
                with self.subTest(clip, foot=foot):
                    self.assertGreater(max(len(r) for r in runs), 4)
                    self.assertLess(max(max(r) - min(r) for r in runs), SLIDE)

    def test_nothing_goes_under_the_floor(self):
        for clip in self.model.clips:
            with self.subTest(clip):
                lowest = min(p[1] for k in range(self.model.keys(clip)) for part in self.model.parts
                             for p in self.points(self.model.pose(clip, k), self.model.names[part.bone]))
                self.assertGreater(lowest, UNDER)

    def test_the_crouch_is_low_with_the_abdomen_clear(self):
        for clip in ("Crouch", "CrouchWalk"):
            poses = [self.model.pose(clip, k) for k in range(0, self.model.keys(clip), 4)]
            top = max(p[1] for pose in poses for p in self.points(pose, "Head"))
            with self.subTest(clip):
                self.assertTrue(HEAD[0] <= top <= HEAD[1], top)
                self.assertGreater(min(p[1] for pose in poses for p in self.points(pose, "Abdomen")), CLEAR)

    def test_the_hand_points_are_last_bare_and_level(self):
        nodes = self.gltf["nodes"]
        joints = [nodes[j]["name"] for j in self.gltf["skins"][0]["joints"]]
        self.assertEqual(joints[-2:], list(HANDS))
        weighted = {self.model.names[bone] for part in self.model.parts for shares in part.shares for bone, w in shares if w > 0}
        for name, (parent, at) in HANDS.items():
            node = next(n for n in nodes if n.get("name") == name)
            above = next(n for n in nodes if n.get("name") == parent)
            with self.subTest(name):
                self.assertIn(nodes.index(node), above["children"])
                self.assertNotIn(name, weighted)
                self.assertNotIn("rotation", node, "a held thing points +Z, forward, at rest")
                for got, wanted in zip(node["translation"], at):
                    self.assertAlmostEqual(got, wanted, delta=0.002)

    def test_the_claws_stay_out_of_the_face_and_the_chest(self):
        by = {}
        for i, part in enumerate(self.model.parts):
            by.setdefault(self.model.names[part.bone], []).append(i)
        held = {(f"Fore_{side}", other): [(i, j) for i in by[f"Fore_{side}"] for j in by[other]] for side in "LR" for other in CLAWS}
        for clip in ("Scuttle", "Crouch"):
            with self.subTest(clip):
                self.assertEqual(alienlimbs.crossings(self.model, clip, held), {})


if __name__ == "__main__":
    unittest.main()
