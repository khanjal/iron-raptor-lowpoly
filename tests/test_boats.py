"""Boats by era and more that flies (tools/catalog_boats.py, docs/assets/briefs/boats.md): budgets, one piece each, right side out, no flicker, nothing under
the water, lamps on the right sides, pods that tip clear, and far versions that pass for the near ones. Read from the GLBs."""

import json
import unittest
from functools import lru_cache
from pathlib import Path

from tests import farlod, test_era_street as era
from tests.glbflicker import flicker
from tests.test_city_view import adrift, volume, welded_pieces
from tests.test_flush_marks import triangles
from tests.test_rides import nodes, pieces
from tests.test_traffic import cuts
from tools import paints
from tools.catalog_boats import ASSETS_BOATS, BOATS, FLYING, NEAR, far_id

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "site" / "models"
MOST, MOST_FAR = 2400, 680
NAMES = [name for name, _ in paints.palette_entries()]
LENGTHS = {"GV_TourBoat_01": 29.9, "GV_SteamTug_Fifties_01": 24.4, "GV_ContainerBarge_01": 48.0}         # m; where they come from is in the brief
OPEN = ("GV_Junk_Neon_01", "GV_WaterTaxi_01", "GV_TourBoat_01")               # sails, posts and benches: thin from some sides
SMALL = (*FLYING, *OPEN)


@lru_cache(maxsize=None)
def manifest():
    doc = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
    return {a["id"]: a for a in doc["assets"] if a["id"] in ASSETS_BOATS}


@lru_cache(maxsize=None)
def faces(aid):
    """[(name of the swatch, triangle)] of a model, in glTF axes."""
    return [(NAMES[cell], tri) for cell, tri in triangles(MODELS / f"{aid}.glb")]


def middle(aid, swatch, axis):
    values = [p[axis] for name, tri in faces(aid) if name == swatch for p in tri]
    return sum(values) / len(values)


class Boats(unittest.TestCase):
    def test_budgets_and_sizes(self):
        for aid in NEAR:
            with self.subTest(aid):
                self.assertLessEqual(manifest()[aid]["triangles"], MOST)
                self.assertLessEqual(manifest()[far_id(aid)]["triangles"], MOST_FAR)
                for axis, near, far in zip("xyz", manifest()[aid]["size"], manifest()[far_id(aid)]["size"]):
                    self.assertAlmostEqual(near, far, delta=1.1 if axis == "y" else 0.5)        # far ones leave out aerials
        for aid, long in LENGTHS.items():
            self.assertAlmostEqual(manifest()[aid]["size"][2], long, delta=long * 0.03, msg=aid)

    def test_they_stand_at_the_waterline_over_their_origin(self):
        for aid in ASSETS_BOATS:
            with self.subTest(aid):
                points = [p for _, tri in faces(aid) for p in tri]
                self.assertAlmostEqual(min(p[1] for p in points), 0.0, delta=0.002)
                self.assertAlmostEqual(min(p[0] for p in points) + max(p[0] for p in points), 0.0, delta=0.03)
                self.assertAlmostEqual(min(p[2] for p in points) + max(p[2] for p in points), 0.0, delta=0.5)

    def test_each_is_one_piece(self):
        for aid in ASSETS_BOATS:
            with self.subTest(aid):
                every = pieces(aid)
                self.assertEqual([(every[i].group, every[i].box) for i in adrift(every)], [])

    def test_right_side_out(self):
        for aid in ASSETS_BOATS:
            with self.subTest(aid):
                self.assertFalse([name for name, (_, tris) in nodes(aid).items() for piece in welded_pieces(tris) if volume(piece) < -1e-9])

    def test_nothing_flickers(self):
        for aid in ASSETS_BOATS:
            with self.subTest(aid):
                self.assertEqual(flicker(triangles(MODELS / f"{aid}.glb")), [])

    def test_the_green_lamp_is_on_the_right_of_a_boat(self):
        for aid in BOATS:
            for one in (aid, far_id(aid)):
                with self.subTest(one):
                    for swatch, way in (("glow_green", -1), ("label_red", 1)):  # the front faces +Z, so the right is -X
                        across = [p[0] * way for name, tri in faces(one) if name == swatch for p in tri]
                        self.assertTrue(across, swatch)
                        self.assertGreater(min(across), 0)
                        self.assertGreater(middle(one, swatch, 2), 0, "the lamps are ahead of the middle")

    def test_what_flies_has_lamps_at_its_ends_and_pods_that_tip_clear(self):
        for aid in FLYING:
            parts = manifest()[aid]["parts"]
            self.assertEqual(len(parts), 6 if aid == "GV_FlyingLifter_01" else 4)
            self.assertGreater(middle(aid, "glow_warm", 2), 0.9)
            self.assertLess(middle(aid, "glow_red", 2), -0.9)
            for name in parts:
                with self.subTest(aid, pod=name):
                    self.assertEqual(cuts(aid, name, parts[name]), [])

    def test_the_far_ones_pass_for_the_near_ones(self):
        for aid in NEAR:
            with self.subTest(aid):
                got = farlod.compare(aid, far_id(aid))
                self.assertGreater(got["overlap"], era.THIN["overlap"] if aid in SMALL else era.OVERLAP, got)
                for name, most in era.LIKE.items():
                    self.assertLess(got[name], era.THIN[name] if aid in SMALL else most, got)


if __name__ == "__main__":
    unittest.main()
