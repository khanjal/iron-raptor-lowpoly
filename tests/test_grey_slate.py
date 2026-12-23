"""The Greys' handheld slate (art/scripts/grey_slate.py): what an engine counts on, read from the GLB."""

import json
import struct
import unittest
from math import dist

from tests.glbrig import accessor, cross, dot, read, sub
from tests.test_nature import ROOT, coloured

PATH = ROOT / "site" / "models" / "AD_GreySlate_01.glb"


MIRROR = 0.0001                                 # m: how far a point's mirror image may lie from the model
# the corners, edge middles and middle of a triangle, as weights of its corners
SAMPLES = ((1, 0, 0), (0, 1, 0), (0, 0, 1), (0.5, 0.5, 0), (0, 0.5, 0.5), (0.5, 0, 0.5), (1 / 3, 1 / 3, 1 / 3))


def _distance(point, tri):
    """From a point to the nearest point of a triangle."""
    a, b, c = tri
    ab, ac, ap = sub(b, a), sub(c, a), sub(point, a)
    n = cross(ab, ac)
    area = dot(n, n)
    if area > 0:
        v, w = dot(cross(ap, ac), n) / area, dot(cross(ab, ap), n) / area
        if v >= 0 and w >= 0 and v + w <= 1:
            return abs(dot(ap, n)) / area ** 0.5
    edges = []
    for p, q in ((a, b), (b, c), (c, a)):
        d = sub(q, p)
        share = max(0.0, min(1.0, dot(sub(point, p), d) / (dot(d, d) or 1.0)))
        edges.append(dist(point, tuple(p[k] + d[k] * share for k in range(3))))
    return min(edges)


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

    def test_left_and_right_are_mirror_images(self):
        tris = coloured(PATH)[0]
        boxes = [[(min(p[k] for p in t) - MIRROR, max(p[k] for p in t) + MIRROR) for k in range(3)] for t in tris]
        worst = 0.0
        for tri in tris:
            for weights in SAMPLES:
                x, y, z = (sum(w * p[k] for w, p in zip(weights, tri)) for k in range(3))
                at = (-x, y, z)
                near = [_distance(at, t) for t, box in zip(tris, boxes) if all(lo <= v <= hi for v, (lo, hi) in zip(at, box))]
                worst = max(worst, min(near, default=1.0))
        self.assertLessEqual(worst, MIRROR)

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
