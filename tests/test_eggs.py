"""The vehicles to hide in a city (tools/catalog_eggs.py, docs/assets/briefs/eggs.md): the brief's sizes and budget, one piece each, right side out,
no flicker, on the ground, and wheels that turn clear of the body. Read from the exported GLBs."""

import json
import unittest
from pathlib import Path

from tests import touching
from tests.glbflicker import flicker
from tests.test_city_view import adrift, volume, welded_pieces
from tests.test_flush_marks import triangles
from tests.test_rides import nodes, pieces, turned
from tools.catalog_eggs import ASSETS_EGGS

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "site" / "models"
MOST = 3500
SIZES = {"GV_TimeCoupe_01": (2.52, 2.60, 4.83), "GV_OddAmbulance_01": (2.09, 2.93, 6.21)}      # (width, height, length) in meters


def manifest():
    doc = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
    return {a["id"]: a for a in doc["assets"] if a["id"] in ASSETS_EGGS}


class Eggs(unittest.TestCase):
    def test_sizes_and_budget(self):
        rows = manifest()
        self.assertEqual(set(rows), set(SIZES))
        for aid, size in SIZES.items():
            with self.subTest(aid):
                self.assertLessEqual(rows[aid]["triangles"], MOST)
                for want, got in zip(size, rows[aid]["size"]):
                    self.assertAlmostEqual(got, want, delta=0.01)

    def test_they_stand_on_the_ground_and_are_one_piece(self):
        for aid in ASSETS_EGGS:
            with self.subTest(aid):
                low = min(p[1] for _, tri in triangles(MODELS / f"{aid}.glb") for p in tri)
                self.assertAlmostEqual(low, 0.0, delta=0.002)
                every = pieces(aid)
                self.assertEqual([(every[i].group, every[i].box) for i in adrift(every)], [])

    def test_right_side_out_without_flicker(self):
        for aid in ASSETS_EGGS:
            with self.subTest(aid):
                self.assertFalse([name for name, (_, tris) in nodes(aid).items() for piece in welded_pieces(tris) if volume(piece) < -1e-9])
                self.assertEqual(flicker(triangles(MODELS / f"{aid}.glb")), [])

    def test_wheels_turn_clear_of_the_body(self):
        aid = "GV_OddAmbulance_01"
        parts, every = manifest()[aid]["parts"], pieces(aid)
        self.assertEqual(set(parts), {"Wheel_FL", "Wheel_FR", "Wheel_RL", "Wheel_RR"})
        for role, entry in parts.items():
            with self.subTest(role):
                moving, still = [p for p in every if p.group == role], [p for p in every if p.group != role]
                axle = [b for b in still if any(touching.meet(a.box, b.box) and touching.touching(a, b) for a in moving)]
                self.assertEqual(len(axle), 1, "a wheel touches its axle and nothing else")
                now = [turned(p, entry, 15) for p in moving]
                self.assertFalse([b.box for a in now for b in still if b is not axle[0] and touching.meet(a.box, b.box) and touching.touching(a, b)])


if __name__ == "__main__":
    unittest.main()
