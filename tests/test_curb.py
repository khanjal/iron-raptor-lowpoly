"""Parked and working vehicles by era (tools/catalog_curb.py, docs/assets/briefs/curb-vehicles.md): budgets, sizes of the real ones, one piece each,
right side out, no flicker, wheels on the ground that turn clear of everything, and far versions that pass for the near ones. Read from the GLBs."""

import json
import unittest
from functools import lru_cache
from unittest import mock

from tests import farlod, test_era_street as era
from tests.glbflicker import flicker
from tests.test_boats import MODELS
from tests.test_city_view import adrift, volume, welded_pieces
from tests.test_flush_marks import triangles
from tests.test_rides import nodes, pieces
from tests.test_traffic import cuts
from tools import make_manifest
from tools.catalog_curb import ASSETS_CURB, NEAR, far_id

MOST, MOST_FAR, MOST_FAR_TRUCK = 3300, 600, 1150
TRUCKS = ("GV_LineTruck_Fifties_01", "GV_BucketTruck_01", "GV_RepairRig_Neon_01")
REAL = {"GV_RoadRoller_Fifties_01": (None, 2.18, 4.52), "GV_CargoBike_01": (None, None, 2.49), "GV_MiniExcavator_01": (1.70, 2.47, 4.75), "GV_HotDogCart_Fifties_01": (None, 2.62, None),
        "GV_DeliveryRobot_Neon_01": (0.57, 1.25, 0.68)}                        # m, width x height x length; where they come from is in the brief
TURNING = {"GV_HotDogCart_Fifties_01": 3, "GV_DeliveryTrike_Fifties_01": 3, "GV_RoadRoller_Fifties_01": 2, "GV_LineTruck_Fifties_01": 4, "GV_CargoBike_01": 2, "GV_Moped_01": 2,
           "GV_BucketTruck_01": 4, "GV_Courier_Neon_01": 4, "GV_RepairRig_Neon_01": 4, "GV_DeliveryRobot_Neon_01": 6}


@lru_cache(maxsize=None)
def manifest():
    doc = json.loads((make_manifest.ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
    return {a["id"]: a for a in doc["assets"] if a["id"] in ASSETS_CURB}


class Curb(unittest.TestCase):
    def test_budgets_and_sizes(self):
        for aid in NEAR:
            with self.subTest(aid):
                self.assertLessEqual(manifest()[aid]["triangles"], MOST)
                self.assertLessEqual(manifest()[far_id(aid)]["triangles"], MOST_FAR_TRUCK if aid in TRUCKS else MOST_FAR)
                for near, far in zip(manifest()[aid]["size"], manifest()[far_id(aid)]["size"]):
                    self.assertAlmostEqual(near, far, delta=0.40)
        for aid, real in REAL.items():
            for got, want in zip(manifest()[aid]["size"], real):
                if want:
                    self.assertAlmostEqual(got, want, delta=want * 0.12, msg=aid)

    def test_each_stands_on_the_ground(self):
        for aid in ASSETS_CURB:
            with self.subTest(aid):
                self.assertAlmostEqual(min(piece.box[0][2] for piece in pieces(aid)), 0.0, delta=0.012)

    def test_each_is_one_piece(self):
        for aid in ASSETS_CURB:
            with self.subTest(aid):
                every = pieces(aid)
                self.assertEqual([(every[i].group, every[i].box) for i in adrift(every)], [])

    def test_right_side_out(self):
        for aid in ASSETS_CURB:
            with self.subTest(aid):
                self.assertFalse([name for name, (_, tris) in nodes(aid).items() for piece in welded_pieces(tris) if volume(piece) < -1e-9])

    def test_nothing_flickers(self):
        for aid in ASSETS_CURB:
            with self.subTest(aid):
                self.assertEqual(flicker(triangles(MODELS / f"{aid}.glb")), [])

    def test_wheels_turn_clear(self):
        for aid, count in TURNING.items():
            with self.subTest(aid):
                parts = {name: entry for name, entry in manifest()[aid]["parts"].items() if entry["kind"] == "spin"}
                self.assertEqual(len(parts), count)
                for name, entry in parts.items():
                    self.assertEqual(cuts(aid, name, entry), [], name)

    def test_the_far_ones_pass_for_the_near_ones(self):
        for aid in NEAR:
            size = manifest()[aid]["size"]
            with self.subTest(aid), mock.patch.object(farlod, "DISTANCE", max(size) * 4), mock.patch.object(farlod, "EYE", size[1] / 2):
                got = farlod.compare(aid, far_id(aid))
                self.assertGreater(got["overlap"], era.THIN["overlap"], got)
                for name in era.LIKE:
                    self.assertLess(got[name], era.THIN[name], got)


if __name__ == "__main__":
    unittest.main()
