"""Parked and working vehicles by era (tools/catalog_curb.py, docs/assets/briefs/curb-vehicles.md): budgets, sizes of the real ones, one piece each,
right side out, no flicker, wheels on the ground that turn clear of everything, and far versions that pass for the near ones. Read from the GLBs."""

import json
import unittest
from functools import lru_cache
from math import hypot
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
REAL = {"GV_RoadRoller_Fifties_01": (None, None, 4.52), "GV_CargoBike_01": (None, None, 2.49), "GV_MiniExcavator_01": (1.70, 2.47, 4.75), "GV_HotDogCart_Fifties_01": (None, 2.62, None),
        "GV_BucketTruck_01": (None, 3.12, None), "GR_BikeDock_01": (3.00, None, None),
        "GV_DeliveryRobot_Neon_01": (0.57, 1.25, 0.68)}                        # m, width x height x length; where they come from is in the brief
APART = {"GV_RoadRoller_Fifties_01": 3.15, "GV_CargoBike_01": 1.87, "GV_Moped_01": 1.18, "GV_BucketTruck_01": 3.68}      # m between the axles of the real ones
TURNING = {"GV_HotDogCart_Fifties_01": 3, "GV_DeliveryTrike_Fifties_01": 3, "GV_RoadRoller_Fifties_01": 2, "GV_LineTruck_Fifties_01": 4, "GV_CargoBike_01": 2, "GV_Moped_01": 2,
           "GV_BucketTruck_01": 4, "GV_Courier_Neon_01": 4, "GV_RepairRig_Neon_01": 4, "GV_DeliveryRobot_Neon_01": 6}

# older ones whose wrapped bumper ends ran into the front tires
CHROME_BUMPERS = [f"GV_{kind}_Fifties_01" for kind in ("BoxTruck", "StakeTruck", "TowTruck", "FireEngine", "SmallCar")]


@lru_cache(maxsize=None)
def every():
    doc = json.loads((make_manifest.ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
    return {a["id"]: a for a in doc["assets"]}


def manifest():
    return {aid: every()[aid] for aid in ASSETS_CURB}


def grid(tri, n=10):
    """Points all over a triangle."""
    return [tuple((a * i + b * j + c * (n - i - j)) / n for a, b, c in zip(*tri)) for i in range(n + 1) for j in range(n + 1 - i)]


def inside(wheel, still, pivot):
    """Points of the rest that lie in the outer half of a wheel, where its tire is."""
    px, py, pz = pivot[0], -pivot[2], pivot[1]                                  # glTF axes to z up
    radius = max(hypot(y - py, z - pz) for tri in wheel for _, y, z in tri)
    half = max(abs(x - px) for tri in wheel for x, y, z in tri if hypot(y - py, z - pz) > radius * 0.9)
    near = [tri for tri in still if min(abs(x - px) for x, _, _ in tri) < 0.5 and min(hypot(y - py, z - pz) for _, y, z in tri) < radius * 4]
    return sorted({tuple(round(c, 2) for c in (x, y, z)) for tri in near for x, y, z in grid(tri) if abs(x - px) < half * 0.9 and radius * 0.88 < hypot(y - py, z - pz) < radius * 0.985})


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

    def test_axles_are_as_far_apart_as_the_real_ones(self):
        for aid, real in APART.items():
            spots = [entry["pivot"][2] for entry in manifest()[aid]["parts"].values() if entry["kind"] == "spin"]
            self.assertAlmostEqual(max(spots) - min(spots), real, delta=real * 0.12, msg=aid)

    def test_no_tire_runs_in_something(self):
        """A piece that reaches into a tire already at rest is not seen by `cuts`, so look for anything between its hub and its tread."""
        for aid in (*TURNING, *CHROME_BUMPERS):
            still = nodes(aid)[aid][1]
            for name, entry in every()[aid]["parts"].items():
                if entry["kind"] == "spin":
                    with self.subTest(aid, part=name):
                        self.assertEqual(inside(nodes(aid)[name][1], still, entry["pivot"]), [])

    def test_each_stands_on_the_ground(self):
        for aid in ASSETS_CURB:
            with self.subTest(aid):
                self.assertAlmostEqual(min(piece.box[0][2] for piece in pieces(aid)), 0.0, delta=0.012)

    def test_each_is_one_piece(self):
        for aid in ASSETS_CURB:
            with self.subTest(aid):
                all_of_it = pieces(aid)
                self.assertEqual([(all_of_it[i].group, all_of_it[i].box) for i in adrift(all_of_it)], [])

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
