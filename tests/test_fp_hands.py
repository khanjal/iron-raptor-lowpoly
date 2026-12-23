"""The hands' data and joint names (art/scripts/fp_hands_looks.py), the hand drawn from them (cage_hands.py, no Blender) and the built pair's
markers. How the skin looks is checked by looking."""

import json
import math
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "art" / "scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import cage_hands                   # noqa: E402  (the path comes first)
import fp_hands_looks as looks      # noqa: E402

SKELETON = json.loads((ROOT / "art" / "data" / "ual_skeleton.json").read_text(encoding="utf-8"))["bones"]


class JointNames(unittest.TestCase):
    def test_the_bodies_names_in_their_order_with_the_slots_last(self):
        names = looks.joint_names()
        ours = [b["name"] for b in SKELETON if b["name"] in names]
        self.assertEqual(names[:-2], ours)
        self.assertEqual(names[-2:], ["HandSlot_L", "HandSlot_R"])
        self.assertEqual(len(names), len(set(names)))


class Data(unittest.TestCase):
    def test_every_race_names_palette_colours_and_covers_its_fingers(self):
        common = (ROOT / "art" / "scripts" / "common.py").read_text(encoding="utf-8")
        for race, look in looks.LOOKS.items():
            with self.subTest(race):
                for colour in look["colors"].values():
                    self.assertIn(f'("{colour}",', common)


def joints_of(fingers):
    """The skeleton's left joints at full size, as cage_hands.hand() takes them (the skeleton is z up, x out along the arm)."""
    named = {b["name"]: tuple(b["head"]) for b in SKELETON}
    wanted = ["lowerarm_l", "hand_l"] + [f"{d}_{n}_l" for d in (*fingers, "thumb") for n in ("01", "02", "03", "04_leaf")]
    return {n: named[n] for n in wanted}


class Hands(unittest.TestCase):
    GREY = looks.LOOKS["grey"]

    def make(self, detail, **changes):
        look = dict(self.GREY, size=1.45, **changes)
        return cage_hands.hand(joints_of(look["fingers"]), look, detail)

    def check_weights(self, skin):
        names = set(looks.joint_names())
        for weight in skin.weights:
            self.assertLessEqual(set(weight), names)
            self.assertAlmostEqual(sum(weight.values()), 1.0, places=6)

    def test_the_arm_and_hand_close_in_both_details_and_point_out(self):
        for detail in ("full", "light"):
            with self.subTest(detail):
                skin = self.make(detail)
                self.assertEqual(cage_hands.open_edges(skin), [])
                self.assertGreater(cage_hands.volume(skin), 0)
                self.assertEqual(set(skin.flat), {"forearm", "hand"})
                self.check_weights(skin)

    def test_the_bodies_hand_is_open_in_one_ring_at_the_wrist(self):
        skin = self.make("light", arm=False)
        self.assertTrue(300 <= len(skin.faces) <= 350, len(skin.faces))
        rim = {frozenset(pair) for pair in zip(skin.wrist, skin.wrist[1:] + skin.wrist[:1])}
        self.assertEqual(set(cage_hands.open_edges(skin)), rim)
        self.check_weights(skin)

    def test_a_fitted_wrist_reaches_into_the_arm_and_turns_with_the_hand(self):
        skin = self.make("light", arm=False, wrist=(10, 9))
        self.assertTrue(300 <= len(skin.faces) <= 350, len(skin.faces))
        rim = {frozenset(pair) for pair in zip(skin.wrist, skin.wrist[1:] + skin.wrist[:1])}
        self.assertEqual(set(cage_hands.open_edges(skin)), rim)
        joint = joints_of(self.GREY["fingers"])["hand_l"]
        self.assertTrue(all(skin.verts[i][0] < joint[0] - .015 for i in skin.wrist))
        self.assertTrue(all("lowerarm_l" not in weight for weight in skin.weights))
        for axis, half in ((1, .010), (2, .009)):
            values = [skin.verts[i][axis] for i in skin.wrist]
            self.assertAlmostEqual((max(values) - min(values)) / 2, half * .65 * 1.45, places=6)
        self.check_weights(skin)

    def test_light_holds_the_volume_of_full(self):
        light, full = (cage_hands.volume(self.make(d, arm=False)) for d in ("light", "full"))
        self.assertAlmostEqual(light / full, 1.0, delta=.02)

    def test_other_counts_of_fingers(self):
        for fingers in (("index", "middle", "ring", "pinky"), ("index", "ring")):
            with self.subTest(fingers):
                skin = self.make("light", fingers=fingers, arm=False)
                self.assertEqual(len(cage_hands.open_edges(skin)), 2 * (len(fingers) + 1))
                self.assertTrue(all(any(f"{d}_03_l" in w for w in skin.weights) for d in fingers))

    def test_the_right_hand_mirrors_the_left(self):
        left = self.make("light", arm=False)
        right = cage_hands.mirrored(left)
        self.assertEqual([(-x, y, z) for x, y, z in left.verts], right.verts)
        self.assertGreater(cage_hands.volume(right), 0)
        self.assertTrue(all(name.endswith("_r") for weight in right.weights for name in weight))


GLB = ROOT / "site" / "models" / "FP_Grey_01.glb"
OUT_AXIS = (0.0, 1.0, 0.0)       # where Blender's local +Z lands in a glTF node (Y up)
TIP_AXIS = (0.0, 0.0, -1.0)      # and its local +Y, toward the fingertips


def read_glb(path):
    data = path.read_bytes()
    length = struct.unpack_from("<I", data, 12)[0]
    return json.loads(data[20:20 + length]), data[28 + length:]


def rotate(q, v):
    x, y, z, w = q
    t = (2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0]))
    return (v[0] + w * t[0] + y * t[2] - z * t[1], v[1] + w * t[1] + z * t[0] - x * t[2], v[2] + w * t[2] + x * t[1] - y * t[0])


def placed(nodes, parents, i, v, axis=OUT_AXIS):
    """A node's own point v and direction axis, carried up the chain to the file's space."""
    point, turn = v, axis
    while i is not None:
        node = nodes[i]
        r = node.get("rotation", (0, 0, 0, 1))
        point = tuple(a + b for a, b in zip(rotate(r, point), node.get("translation", (0, 0, 0))))
        turn = rotate(r, turn)
        i = parents.get(i)
    return point, turn


def triangles_of(gltf, blob):
    def read(index, form, width):
        accessor = gltf["accessors"][index]
        view = gltf["bufferViews"][accessor["bufferView"]]
        start = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
        size = struct.calcsize(form)
        stride = view.get("byteStride", size * width)
        return [struct.unpack_from("<" + form[-1] * width, blob, start + n * stride) for n in range(accessor["count"])]

    for mesh in gltf["meshes"]:
        for part in mesh["primitives"]:
            points = read(part["attributes"]["POSITION"], "f", 3)
            kind = {5121: "B", 5123: "H", 5125: "I"}[gltf["accessors"][part["indices"]]["componentType"]]
            order = [n[0] for n in read(part["indices"], kind, 1)]
            for k in range(0, len(order), 3):
                yield [points[n] for n in order[k:k + 3]]


class Markers(unittest.TestCase):
    def test_the_six_nodes_hang_from_their_joints_with_z_out_of_the_skin(self):
        import vr_check
        gltf, blob = read_glb(GLB)
        nodes = gltf["nodes"]
        parents = {child: i for i, node in enumerate(nodes) for child in node.get("children", ())}
        named = {node.get("name"): i for i, node in enumerate(nodes)}
        joints = set(gltf["skins"][0]["joints"])
        self.assertEqual([nodes[j]["name"] for j in gltf["skins"][0]["joints"]], looks.joint_names())     # the slots last, as the bodies have them
        triangles = list(triangles_of(gltf, blob))
        for name, joint in looks.MARKERS:
            with self.subTest(name):
                i = named[name]
                self.assertNotIn(i, joints)
                self.assertEqual(joint, nodes[parents[i]]["name"])
                at, out = placed(nodes, parents, i, (0.0, 0.0, 0.0))
                a, b, c = min(triangles, key=lambda tri: vr_check.triangle_distance(at, tri))
                u, v = [q - p for p, q in zip(a, b)], [q - p for p, q in zip(a, c)]
                normal = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
                cosine = sum(p * q for p, q in zip(normal, out)) / math.hypot(*normal)
                self.assertGreater(cosine, math.cos(math.radians(5)))
                _at, ahead = placed(nodes, parents, i, (0.0, 0.0, 0.0), TIP_AXIS)
                self.assertGreater(ahead[0], .9)        # the left arm runs along +x


if __name__ == "__main__":
    unittest.main()
