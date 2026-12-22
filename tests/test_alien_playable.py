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
HEAD = (1.23, 1.281)             # the top of the head in the crouch (1.05 m at the game's scale of 0.82)
CLEAR = 0.3                     # metres the abdomen stays off the ground
HANDS = {"HandSlot_L": ("Fore_L", (-0.060, 0.662, 0.071)), "HandSlot_R": ("Fore_R", (0.060, 0.662, 0.071))}          # in glTF's axes
# where both hand points carry a thing, standing and crouched: above the floor, forward of the middle (metres)
HELD = {"Carry": (1.34, 0.67), "CrouchCarry": (0.68, 0.90)}
BOX = 0.35                      # metres: the side of a thing carried, centred between the hand points
ROOM = 0.02                     # how far that thing stays from everything but the arms that hold it
AROUND = ("Head", "Mandible_", "Antenna_", "Spine", "Arm2_", "Thigh_", "Shin_")          # bones it must stay clear of
LIFT = (0.03, 0.05)             # how high a foot comes off the floor in the crouched walk (metres)
# the first 16 characters of the channels of the clips nothing here may alter, as the model first had them
OLD = {"Idle": "896516922e5c8018", "Walk": "2bb227d1472c50f6"}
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


def crosses(triangle, half):
    """Whether a triangle, given from the middle of an upright cube of half side `half`, reaches into it (separating axes)."""
    units = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
    edges = [minus(triangle[(i + 1) % 3], triangle[i]) for i in range(3)]
    axes = [*units, cross(edges[0], edges[1])] + [cross(edge, unit) for edge in edges for unit in units]
    for axis in axes:
        along = [sum(a * b for a, b in zip(axis, point)) for point in triangle]
        reach = half * sum(abs(a) for a in axis)
        if min(along) > reach or max(along) < -reach:
            return False
    return True


def minus(a, b):
    return tuple(x - y for x, y in zip(a, b))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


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

    def test_its_idle_and_walk_are_unchanged(self):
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
        self.assertGreaterEqual(gaits["CrouchWalk"]["speed"], 2.0)
        self.assertLessEqual(gaits["CrouchWalk"]["speed"], 2.5)

    def joint(self, name):
        """Where a bone's head is at rest: no bone of the file is turned at rest, so the offsets up to the root add up."""
        nodes, at = self.gltf["nodes"], [0.0, 0.0, 0.0]
        found = next((i for i, n in enumerate(nodes) if n.get("name") == name), None)
        while found is not None:
            at = [c + t for c, t in zip(at, nodes[found].get("translation", (0, 0, 0)))]
            found = next((i for i, n in enumerate(nodes) if found in n.get("children", ())), None)
        return tuple(at)

    def stances(self, clip, foot):
        """For every time the foot is down, at every key and half way to the next: where its ankle is, sideways and forward on ground that
        goes by at the stated speed."""
        gait, keys, rest = self.entry["gaits"][clip], self.model.keys(clip) - 1, self.joint(foot)
        bone = self.model.names.index(foot)
        ankles = [glbrig.apply(self.model.pose(clip, k / 2)[bone], rest) for k in range(2 * keys)]
        down = [a[1] < rest[1] + DOWN for a in ankles]
        first = down.index(False)          # start in the air, so that no stance is cut in two by the loop's end
        runs = [[]]
        for n in range(first, first + 2 * keys):
            k = n % (2 * keys)
            if down[k]:
                runs[-1].append((ankles[k][0], ankles[k][2] + gait["speed"] * gait["seconds"] * n / (2 * keys)))
            elif runs[-1]:
                runs.append([])
        return [r for r in runs if r]

    def test_planted_feet_do_not_slide_at_that_speed(self):
        for clip in MOVES:
            for foot in ("Foot_L", "Foot_R"):
                runs = self.stances(clip, foot)
                with self.subTest(clip, foot=foot):
                    self.assertGreater(max(len(r) for r in runs), 8)
                    for axis, way in enumerate(("sideways", "forward")):
                        self.assertLess(max(max(p[axis] for p in r) - min(p[axis] for p in r) for r in runs), SLIDE, way)

    def test_nothing_goes_under_the_floor(self):
        for clip in self.model.clips:
            with self.subTest(clip):
                lowest = min(self.model.lowest_under(self.model.pose(clip, k), UNDER + 0.001) for k in range(self.model.keys(clip)))
                self.assertGreater(lowest, UNDER)

    def test_the_crouch_is_low_with_the_abdomen_clear(self):
        for clip in ("Crouch", "CrouchWalk", "CrouchCarry"):
            poses = [self.model.pose(clip, k) for k in range(0, self.model.keys(clip), 4)]
            top = max(p[1] for pose in poses for p in self.points(pose, "Head"))
            with self.subTest(clip):
                self.assertGreaterEqual(top, HEAD[0])
                self.assertLessEqual(top, HEAD[1])
                self.assertGreater(min(p[1] for pose in poses for p in self.points(pose, "Abdomen")), CLEAR)

    def test_the_hand_points_carry_a_thing_where_stated(self):
        for clip, (height, forward) in HELD.items():
            for name in HANDS:
                bone, rest = self.model.names.index(name), self.joint(name)
                at = [glbrig.apply(self.model.pose(clip, k)[bone], rest) for k in range(self.model.keys(clip))]
                with self.subTest(clip, hand=name):
                    for point in at:
                        self.assertAlmostEqual(point[1], height, delta=0.035)
                        self.assertAlmostEqual(point[2], forward, delta=0.01)

    def in_the_way(self, clip):
        """The bones that reach into the thing held, over every key of `clip`."""
        hands = [(self.model.names.index(name), self.joint(name)) for name in HANDS]
        parts = [part for part in self.model.parts if self.model.names[part.bone].startswith(AROUND)]
        found = set()
        for k in range(self.model.keys(clip)):
            pose = self.model.pose(clip, k)
            at = [glbrig.apply(pose[bone], rest) for bone, rest in hands]
            middle = tuple((a + b) / 2.0 for a, b in zip(*at))
            for part in parts:
                points = [minus(glbrig.skinned(pose, s, p), middle) for s, p in zip(part.shares, part.points)]
                if any(crosses((points[f[0]], points[f[i]], points[f[i + 1]]), BOX / 2.0 + ROOM) for f in part.faces for i in range(1, len(f) - 1)):
                    found.add(self.model.names[part.bone])
        return found

    def test_there_is_room_for_the_thing_between_the_hands(self):
        for clip in ("Carry", "CrouchCarry"):
            with self.subTest(clip):
                self.assertEqual(self.in_the_way(clip), set())

    def test_the_crouched_walk_lifts_its_feet(self):
        for name in ("Foot_L", "Foot_R"):
            lowest = [min(p[1] for p in self.points(self.model.pose("CrouchWalk", k), name)) for k in range(self.model.keys("CrouchWalk"))]
            with self.subTest(name):
                self.assertGreaterEqual(max(lowest) - min(lowest), LIFT[0])
                self.assertLessEqual(max(lowest) - min(lowest), LIFT[1])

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


if __name__ == "__main__":
    unittest.main()
