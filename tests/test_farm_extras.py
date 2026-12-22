"""The farm extras (docs/assets/briefs/farm-extras.md), read from their committed GLBs.

The spruce: the near model within its triangle budget, rooted half a metre into the ground, and a far one of 40 triangles or fewer
whose outline and average colour match it.
"""
import json
import unittest

from tests import farlod
from tests.glbrig import read
from tests.test_furniture_hinges import ROOT
from tests.test_nature import coloured

NEAR, FAR = "NT_Conifer_01", "NT_ConiferFar_01"
FAR_PAIRS = ((NEAR, FAR),)
CLOSE = 0.05            # how far the mean colour and the covered area may be from the near model's, as a share
OVERLAP = 0.85          # share of the joined outline that both have, mean over the four sides


def model(aid):
    return coloured(ROOT / "site" / "models" / f"{aid}.glb")


def entry(aid):
    manifest = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
    return next(a for a in manifest["assets"] if a["id"] == aid)


class Spruce(unittest.TestCase):
    def test_triangle_budgets(self):
        self.assertLessEqual(len(model(NEAR)[0]), 400)
        self.assertLessEqual(len(model(FAR)[0]), 40)

    def test_one_mesh_one_material_nothing_moves(self):
        for aid in (NEAR, FAR):
            doc = read(ROOT / "site" / "models" / f"{aid}.glb")[0]
            self.assertEqual((len(doc["meshes"]), len(doc["meshes"][0]["primitives"]), len(doc["materials"])), (1, 1, 1), aid)
            self.assertEqual(entry(aid)["parts"], {}, aid)

    def test_height_and_root(self):
        for aid in (NEAR, FAR):
            heights = [p[1] for tri in model(aid)[0] for p in tri]
            self.assertTrue(9.0 <= max(heights) <= 11.0, aid)
            self.assertAlmostEqual(min(heights), -0.5, delta=0.002)

    def test_trunk_is_as_thick_as_a_spruce(self):
        for aid in (NEAR, FAR):
            foot = [p for tri in model(aid)[0] for p in tri if p[1] < -0.49]
            width = max(2 * (p[0] ** 2 + p[2] ** 2) ** 0.5 for p in foot)
            self.assertTrue(0.35 <= width <= 0.62, f"{aid}: {width}")


class FarVersions(unittest.TestCase):
    """Every model with a distant version: the three numbers of tests/farlod.py, seen from four sides at 30 m."""

    def test_distant_models_pass_for_the_near_ones(self):
        for near, far in FAR_PAIRS:
            with self.subTest(far):
                got = farlod.compare(near, far)
                self.assertLess(got["colour"], CLOSE, got)
                self.assertLess(got["area"], CLOSE, got)
                self.assertGreater(got["overlap"], OVERLAP, got)

    def test_a_different_tree_fails(self):
        got = farlod.compare(NEAR, "FM_TreePine_01")
        self.assertLess(got["overlap"], OVERLAP)


if __name__ == "__main__":
    unittest.main()
