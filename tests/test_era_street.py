"""The street of the 1950s and of a neon future (tools/catalog_era_street.py, docs/assets/briefs/era-street.md): the brief's sizes and budgets, one
piece each, right side out, no flicker, wheels on the road, and nothing that turns cuts into the rest. Read from the exported GLBs."""

import json
import unittest
from functools import lru_cache
from pathlib import Path

from tests import farlod, touching
from tests.glbflicker import flicker
from tests.test_city_view import adrift, volume, welded_pieces
from tests.test_flush_marks import triangles
from tests.test_rides import nodes, pieces, turned
from tools.catalog_era_street import ASSETS_ERA_STREET, FAR_OLD, NEAR, far_id

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "site" / "models"
MOST, MOST_FAR = 2700, 500
SIZES = {                                           # (width, height, length) in meters
    "GV_Sedan_Fifties_01": (2.09, 1.57, 5.46), "GV_Taxi_Fifties_01": (2.09, 1.70, 5.46), "GV_Wagon_Fifties_01": (2.09, 1.63, 5.46),
    "GV_Pickup_Fifties_01": (2.07, 1.88, 4.93), "GV_CityBus_Fifties_01": (2.62, 2.86, 11.07), "GR_StreetLamp_Fifties_01": (0.50, 7.63, 2.20),
    "GV_FlyingCar_Coupe_01": (3.22, 1.38, 4.73), "GV_FlyingCar_Cab_01": (3.36, 2.10, 4.46), "GV_FlyingBus_01": (6.00, 2.88, 10.46),
    "GV_GroundCar_Neon_01": (2.00, 1.29, 4.46), "GR_StreetLamp_Neon_01": (0.52, 6.94, 2.57), "GR_NoodleStand_01": (2.72, 3.22, 2.47),
}
WHEELED = ("GV_Sedan_Fifties_01", "GV_Taxi_Fifties_01", "GV_Wagon_Fifties_01", "GV_Pickup_Fifties_01", "GV_CityBus_Fifties_01", "GV_GroundCar_Neon_01")
PODS = {"GV_FlyingCar_Coupe_01": 4, "GV_FlyingCar_Cab_01": 4, "GV_FlyingBus_01": 6}
FROM_FOOT = ("GR_StreetLamp", "GR_TrafficLight", "GR_NoodleStand")      # the origin is the foot of a post, or the middle of the stand's box
LIKE = {"colour": 0.20, "area": 0.12}
OVERLAP = 0.80
THIN = {"colour": 0.30, "area": 0.30, "overlap": 0.55}                  # posts are two or three pixels wide at farlod's 30 m


@lru_cache(maxsize=None)
def manifest():
    doc = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
    return {a["id"]: a for a in doc["assets"] if a["id"] in ASSETS_ERA_STREET or far_id(a["id"]) in FAR_OLD}


def cuts(aid, role):
    """The (degrees, where) at which a part meets a piece of the rest that it does not hang on: a wheel within one facet, a pod over its range."""
    entry = manifest()[aid]["parts"][role]
    every = pieces(aid)
    moving, still = [p for p in every if p.group == role], [p for p in every if p.group != role]
    held = {(i, j) for i, a in enumerate(moving) for j, b in enumerate(still) if touching.meet(a.box, b.box) and touching.touching(a, b)}
    found = []
    for degrees in (10, 20) if entry["kind"] == "spin" else [entry["limit"] * k / 6 for k in range(1, 7)]:
        now = [turned(p, entry, degrees) for p in moving]
        found += [(round(degrees), [round(v, 2) for v in b.box[0]]) for i, a in enumerate(now) for j, b in enumerate(still)
                  if (i, j) not in held and touching.meet(a.box, b.box) and touching.touching(a, b)]
    return found


class EraStreet(unittest.TestCase):
    def test_sizes_and_budgets(self):
        self.assertEqual(set(SIZES), set(NEAR))
        for aid in FAR_OLD:
            near = next(one for one in manifest() if far_id(one) == aid)
            self.assertLessEqual(manifest()[aid]["triangles"], MOST_FAR, aid)
            for want, got in zip(manifest()[near]["size"], manifest()[aid]["size"]):
                self.assertAlmostEqual(got, want, delta=max(0.03, want * 0.04), msg=aid)
        for aid, size in SIZES.items():
            for one, most, slack in ((aid, MOST, 0.01), (far_id(aid), MOST_FAR, 0.10)):
                with self.subTest(one):
                    self.assertLessEqual(manifest()[one]["triangles"], most)
                    for want, got in zip(size, manifest()[one]["size"]):
                        self.assertAlmostEqual(got, want, delta=max(0.01, want * slack))

    def test_they_stand_on_the_ground_over_their_origin(self):
        for aid in ASSETS_ERA_STREET:
            with self.subTest(aid):
                points = [p for _, tri in triangles(MODELS / f"{aid}.glb") for p in tri]
                self.assertAlmostEqual(min(p[1] for p in points), 0.0, delta=0.002)
                self.assertAlmostEqual(min(p[0] for p in points) + max(p[0] for p in points), 0.0, delta=0.01)
                if not aid.startswith(FROM_FOOT):
                    self.assertAlmostEqual(min(p[2] for p in points) + max(p[2] for p in points), 0.0, delta=0.16)

    def test_each_is_one_piece(self):
        for aid in ASSETS_ERA_STREET:
            with self.subTest(aid):
                every = pieces(aid)
                stools = [i for i, p in enumerate(every) if aid.startswith("GR_NoodleStand") and p.box[1][1] < -1.1 and p.box[1][2] < 0.75]
                off = set(adrift(every)) - set(stools)
                self.assertEqual([(every[i].group, every[i].box) for i in off], [])

    def test_right_side_out(self):
        for aid in ASSETS_ERA_STREET:
            with self.subTest(aid):
                self.assertFalse([name for name, (_, tris) in nodes(aid).items() for piece in welded_pieces(tris) if volume(piece) < -1e-9])

    def test_nothing_flickers(self):
        for aid in ASSETS_ERA_STREET:
            with self.subTest(aid):
                self.assertEqual(flicker(triangles(MODELS / f"{aid}.glb")), [])

    def test_wheels_turn_on_their_axle_and_touch_the_road(self):
        for aid in WHEELED:
            parts = manifest()[aid]["parts"]
            self.assertEqual(set(parts), {"Wheel_FL", "Wheel_FR", "Wheel_RL", "Wheel_RR"}, aid)
            for name, part in parts.items():
                with self.subTest(aid, wheel=name):
                    points = [p for tri in nodes(aid)[name][1] for p in tri]
                    self.assertAlmostEqual(min(p[2] for p in points), 0.0, delta=0.002)
                    self.assertAlmostEqual((min(p[2] for p in points) + max(p[2] for p in points)) / 2, part["pivot"][1], delta=0.012)
                    self.assertEqual(part["pivot"][0] > 0, name.endswith("L"))
                    self.assertEqual(part["pivot"][2] > 0, name[-2] == "F")

    def test_pods_are_all_there_and_tip_forward(self):
        for aid, count in PODS.items():
            parts = manifest()[aid]["parts"]
            self.assertEqual(len(parts), count, aid)
            for role, entry in parts.items():
                with self.subTest(aid, pod=role):
                    _, tris = nodes(aid)[role]
                    lit = touching.Piece("", tris)
                    ahead = turned(touching.Piece("", [face.tri for face in lit.faces]), entry, 45)
                    front = min((p for face in ahead.faces for p in face.tri), key=lambda p: p[1])
                    self.assertLess(front[2], entry["pivot"][1], "the front edge goes down, so that the fan pushes forward")

    def test_nothing_that_turns_cuts_into_what_stays(self):
        for aid in (*WHEELED, *PODS):
            for role in manifest()[aid]["parts"]:
                with self.subTest(aid, part=role):
                    self.assertEqual(cuts(aid, role), [])

    def test_the_far_ones_pass_for_the_near_ones(self):
        for aid in (*NEAR, *(near for near in manifest() if far_id(near) in FAR_OLD)):
            thin = aid.startswith(("GR_StreetLamp", "GR_TrafficLight"))
            with self.subTest(aid):
                got = farlod.compare(aid, far_id(aid))
                self.assertGreater(got["overlap"], THIN["overlap"] if thin else OVERLAP, got)
                for name, most in LIKE.items():
                    self.assertLess(got[name], THIN[name] if thin else most, got)


if __name__ == "__main__":
    unittest.main()
