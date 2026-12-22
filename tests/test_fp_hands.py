"""The first-person hands' data and joint names (art/scripts/fp_hands_looks.py). The mesh itself needs Blender and is checked by looking."""

import json
import math
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "art" / "scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import fp_hands_looks as looks      # noqa: E402  (the path comes first)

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
                for table in ("spread", "length"):
                    self.assertEqual(set(look[table]), set(look["fingers"]))


GLB = ROOT / "out" / "fp" / "FP_Grey_01.glb"
OUT_AXIS = (0.0, 1.0, 0.0)       # where Blender's local +Z lands in a glTF node (Y up); to be confirmed on the exported file


def read_glb(path):
    data = path.read_bytes()
    length = struct.unpack_from("<I", data, 12)[0]
    return json.loads(data[20:20 + length]), data[28 + length:]


def rotate(q, v):
    x, y, z, w = q
    t = (2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0]))
    return (v[0] + w * t[0] + y * t[2] - z * t[1], v[1] + w * t[1] + z * t[0] - x * t[2], v[2] + w * t[2] + x * t[1] - y * t[0])


def placed(nodes, parents, i, v):
    """A node's own point or (with no translation asked) direction, carried up the chain to the file's space."""
    point, turn = v, OUT_AXIS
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


@unittest.skipUnless(GLB.exists(), "the pair is not built")
class Markers(unittest.TestCase):
    def test_the_six_nodes_hang_from_their_joints_with_z_out_of_the_skin(self):
        import vr_check
        gltf, blob = read_glb(GLB)
        nodes = gltf["nodes"]
        parents = {child: i for i, node in enumerate(nodes) for child in node.get("children", ())}
        named = {node.get("name"): i for i, node in enumerate(nodes)}
        joints = set(gltf["skins"][0]["joints"])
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


if __name__ == "__main__":
    unittest.main()
