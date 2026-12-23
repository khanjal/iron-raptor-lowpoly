"""The Greys' handheld slate (art/scripts/grey_slate.py): what an engine counts on, read from the GLB."""

import json
import struct
import unittest

from tests.glbrig import accessor, read
from tests.test_nature import ROOT, coloured

PATH = ROOT / "site" / "models" / "AD_GreySlate_01.glb"


class GreySlate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc, cls.blob = read(PATH)
        cls.nodes = {n["name"]: n for n in cls.doc["nodes"]}
        screen = cls.doc["meshes"][cls.nodes["Screen_Main"]["mesh"]]["primitives"][0]
        cls.material = cls.doc["materials"][screen["material"]]
        cls.points = accessor(cls.doc, cls.blob, screen["attributes"]["POSITION"])
        cls.uvs = accessor(cls.doc, cls.blob, screen["attributes"]["TEXCOORD_0"])

    def test_the_nodes_a_game_asks_for(self):
        self.assertEqual(sorted(self.nodes), ["AD_GreySlate_01", "Grip_L", "Grip_R", "Lamp_L", "Lamp_R", "Lamp_Rim", "Screen_Main"])
        sidecar = json.loads(PATH.with_name("AD_GreySlate_01.interactions.json").read_text(encoding="utf-8"))
        self.assertEqual(sidecar["surfaces"], ["Lamp_L", "Lamp_R", "Lamp_Rim", "Screen_Main"])

    def test_sizes_and_triangles(self):
        tris = coloured(PATH)[0]
        size = [max(p[k] for t in tris for p in t) - min(p[k] for t in tris for p in t) for k in range(3)]
        for got, wanted in zip(size, (0.44, 0.28, 0.037)):
            self.assertAlmostEqual(got, wanted, delta=0.002)
        self.assertTrue(500 <= len(tris) <= 650, len(tris))

    def test_the_screen_is_bowed_toward_the_holder(self):
        for k, wanted in ((0, 0.36), (1, 0.22)):
            self.assertAlmostEqual(max(p[k] for p in self.points) - min(p[k] for p in self.points), wanted, delta=0.001)
        # glTF axes: +Z is toward the holder; the middle is the origin, the edge lies 0.01 behind it
        self.assertAlmostEqual(max(p[2] for p in self.points), 0.0, places=5)
        self.assertAlmostEqual(min(p[2] for p in self.points), -0.01, places=5)
        middle = max(self.points, key=lambda p: p[2])
        self.assertAlmostEqual(abs(middle[0]) + abs(middle[1]), 0.0, places=5)

    def test_a_picture_on_the_screen_stands_upright_and_not_mirrored(self):
        for (x, y, _), (u, v) in zip(self.points, self.uvs):
            self.assertAlmostEqual(u, 0.5 + x / 0.36, delta=0.001)         # left to right as the holder sees it
            self.assertAlmostEqual(v, 0.5 - y / 0.22, delta=0.001)         # glTF counts v from the top of the picture
        for axis in (0, 1):
            self.assertAlmostEqual(min(uv[axis] for uv in self.uvs), 0.0, places=4)
            self.assertAlmostEqual(max(uv[axis] for uv in self.uvs), 1.0, places=4)

    def test_the_screen_has_a_dark_material_of_its_own(self):
        self.assertEqual(self.material["name"], "GlobalScreen")
        self.assertIn("baseColorTexture", self.material["pbrMetallicRoughness"])
        users = [p for m in self.doc["meshes"] for p in m["primitives"] if self.doc["materials"][p["material"]]["name"] == "GlobalScreen"]
        self.assertEqual(len(users), 1)

    def test_the_grips_thumbs_up_and_palms_in(self):
        for name, side in (("Grip_L", -1), ("Grip_R", 1)):
            node = self.nodes[name]
            x, y, z, w = node["rotation"]
            thumb = (2 * (x * y - w * z), 1 - 2 * (x * x + z * z), 2 * (y * z + w * x))
            palm = (2 * (x * z + w * y), 2 * (y * z - w * x), 1 - 2 * (x * x + y * y))
            self.assertGreater(node["translation"][0] * side, 0.2)
            self.assertLess(node["translation"][1], 0.0)
            self.assertGreater(thumb[1], 0.99)
            self.assertGreater(palm[0] * -side, 0.99)


if __name__ == "__main__":
    unittest.main()
