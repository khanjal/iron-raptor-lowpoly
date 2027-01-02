"""More street traffic (tools/catalog_traffic.py, docs/assets/briefs/street-traffic.md, service-vehicles.md): budgets, one piece each, right side out, no flicker, wheels on
the road that turn clear of the rest, one window swatch that nothing else has, and far versions that pass for the near ones. Read from the GLBs."""

import json
import unittest
from functools import lru_cache
from pathlib import Path

from tests import farlod, test_era_street as era, touching
from tests.glbflicker import flicker
from tests.test_city_view import adrift, volume, welded_pieces
from tests.test_flush_marks import triangles
from tests.test_rides import nodes, pieces, turned
from tools import paints
from tools.catalog_traffic import ASSETS_TRAFFIC, CITIES, NEAR, SERVICE, far_id

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "site" / "models"
MOST, MOST_FAR, MOST_SERVICE, MOST_SERVICE_FAR = 2200, 640, 2700, 900
BIG = (*SERVICE, *CITIES)
TRIKE = "GV_ThreeWheelTruck_Fifties_01"
FLYING = ("GV_FlyingVan_01", "GV_FlyingCar_Solo_01")
SCOOTER, OPEN = "GV_MotorScooter_Fifties_01", "GV_Convertible_Fifties_01"
HATCHED = ("GV_IceCreamVan", "GV_FoodTruck", "GV_NoodleTruck_Neon")            # an awning or a lid and a counter stand out on the right
OVERHANG = {"GV_TowTruck_Fifties": 0.34, "GV_Sweeper_Neon": 0.42}                # a boom behind, brushes ahead
WHEELS = {SCOOTER: {"Wheel_Front", "Wheel_Rear"}, TRIKE: {"Wheel_Front", "Wheel_RL", "Wheel_RR"}}
WHEELED = [aid for aid in NEAR if aid not in (*FLYING, SCOOTER)]
NAMES = [name for name, _ in paints.palette_entries()]
WINDOWS, LAMPS, REARS = ("glass", "screen"), "glow_warm", "glow_red"
LENGTHS = {"GV_Hatchback_01": 4.43, "GV_Minivan_01": 5.17, "GV_CrewPickup_01": 5.89, "GV_SUV_01": 5.1, "GV_MotorScooter_Fifties_01": 1.70,
           "GV_BlackCab_Fifties_01": 4.40, "GV_DoubleDecker_Fifties_01": 7.92, "GV_WoodWagon_Fifties_01": 3.79, "GV_ClothTop_Fifties_01": 3.86, "GV_RibbedVan_Fifties_01": 4.26,
           "GV_PlatformBus_Fifties_01": 9.5, "GV_TaxiTokyo_Fifties_01": 3.86, "GV_ThreeWheelTruck_Fifties_01": 4.33, "GV_BonnetBus_Fifties_01": 7.92}         # looked up: the brief


@lru_cache(maxsize=None)
def manifest():
    doc = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
    return {a["id"]: a for a in doc["assets"] if a["id"] in ASSETS_TRAFFIC}


@lru_cache(maxsize=None)
def faces(aid):
    """[(name of the swatch, triangle)] of a model, in glTF axes."""
    return [(NAMES[cell], tri) for cell, tri in triangles(MODELS / f"{aid}.glb")]


def cuts(aid, role, entry):
    """Where a part (entry = its row in the manifest) meets a piece of the rest that it does not hang on, as it turns."""
    every = pieces(aid)
    moving, still = [p for p in every if p.group == role], [p for p in every if p.group != role]
    held = {(i, j) for i, a in enumerate(moving) for j, b in enumerate(still) if touching.meet(a.box, b.box) and touching.touching(a, b)}
    found = []
    for degrees in (10, 20) if entry["kind"] == "spin" else (15, 40, entry["limit"]):
        now = [turned(p, entry, degrees) for p in moving]
        found += [(degrees, [round(v, 2) for v in b.box[0]]) for i, a in enumerate(now) for j, b in enumerate(still)
                  if (i, j) not in held and touching.meet(a.box, b.box) and touching.touching(a, b)]
    return found


class Traffic(unittest.TestCase):
    def test_budgets_and_lengths(self):
        for aid in NEAR:
            with self.subTest(aid):
                self.assertLessEqual(manifest()[aid]["triangles"], MOST_SERVICE if aid in BIG else MOST)
                self.assertLessEqual(manifest()[far_id(aid)]["triangles"], MOST_SERVICE_FAR if aid in BIG else MOST_FAR)
                for near, far in zip(manifest()[aid]["size"], manifest()[far_id(aid)]["size"]):
                    self.assertAlmostEqual(near, far, delta=0.36)
        for aid, long in LENGTHS.items():
            self.assertAlmostEqual(manifest()[aid]["size"][2], long, delta=long * 0.06, msg=aid)

    def test_they_stand_on_the_ground_over_their_origin(self):
        for aid in ASSETS_TRAFFIC:
            with self.subTest(aid):
                points = [p for _, tri in faces(aid) for p in tri]
                self.assertAlmostEqual(min(p[1] for p in points), 0.0, delta=0.002)
                name = aid.replace("Far_01", "").replace("_01", "")
                across = [p[0] for p in points if name not in HATCHED or p[1] < 1.0]
                self.assertAlmostEqual(min(across) + max(across), 0.0, delta=0.03)
                self.assertAlmostEqual(min(p[2] for p in points) + max(p[2] for p in points), 0.0, delta=OVERHANG.get(name, 0.22))

    def test_each_is_one_piece(self):
        for aid in ASSETS_TRAFFIC:
            with self.subTest(aid):
                every = pieces(aid)
                self.assertEqual([(every[i].group, every[i].box) for i in adrift(every)], [])

    def test_right_side_out(self):
        for aid in ASSETS_TRAFFIC:
            with self.subTest(aid):
                self.assertFalse([name for name, (_, tris) in nodes(aid).items() for piece in welded_pieces(tris) if volume(piece) < -1e-9])

    def test_nothing_flickers(self):
        for aid in ASSETS_TRAFFIC:
            with self.subTest(aid):
                self.assertEqual(flicker(triangles(MODELS / f"{aid}.glb")), [])

    def test_wheels_turn_on_their_axle_clear_of_the_rest(self):
        for aid in (*WHEELED, SCOOTER):
            parts = manifest()[aid]["parts"]
            self.assertEqual(set(parts), WHEELS.get(aid, {"Wheel_FL", "Wheel_FR", "Wheel_RL", "Wheel_RR"}), aid)
            for name, part in parts.items():
                with self.subTest(aid, wheel=name):
                    points = [p for tri in nodes(aid)[name][1] for p in tri]
                    self.assertAlmostEqual(min(p[2] for p in points), 0.0, delta=0.002)
                    self.assertAlmostEqual(max(p[2] for p in points) / 2, part["pivot"][1], delta=0.012)
                    self.assertEqual(part["pivot"][2] > 0, "F" in name)
                    self.assertEqual(cuts(aid, name, manifest()[aid]["parts"][name]), [])

    def test_pods_tip_clear_of_the_rest(self):
        for aid in FLYING:
            self.assertEqual(len(manifest()[aid]["parts"]), 4)
            for name in manifest()[aid]["parts"]:
                with self.subTest(aid, pod=name):
                    self.assertEqual(cuts(aid, name, manifest()[aid]["parts"][name]), [])

    def test_windows_have_one_swatch_of_their_own_over_the_belt(self):
        for aid in ASSETS_TRAFFIC:
            if aid.startswith(SCOOTER.removesuffix("_01")):
                continue
            with self.subTest(aid):
                panes = [(name, tri) for name, tri in faces(aid) if name in WINDOWS]
                self.assertEqual(len({name for name, _ in panes}), 1)
                top = max(p[1] for _, tri in panes for p in tri)
                self.assertGreater(min(p[1] for _, tri in panes for p in tri), top * (0.25 if "DoubleDecker" in aid else 0.35), "a window reaches below the belt line")

    def test_lamps_are_at_their_ends(self):
        for aid in ASSETS_TRAFFIC:
            with self.subTest(aid):
                long = max(p[2] for _, tri in faces(aid) for p in tri)
                self.assertGreater(max(p[2] for name, tri in faces(aid) if name == LAMPS for p in tri), long * 0.60)
                self.assertLess(max(p[2] for name, tri in faces(aid) if name == REARS for p in tri), -long * 0.60)

    def test_no_head_or_rear_lamp_on_a_roof(self):
        for aid in ASSETS_TRAFFIC:
            if aid in SERVICE or aid.replace("Far_01", "_01") in SERVICE:
                with self.subTest(aid):
                    top = max(p[1] for _, tri in faces(aid) for p in tri)
                    self.assertLess(max(p[1] for name, tri in faces(aid) if name in (LAMPS, REARS) for p in tri), top * 0.60)

    def test_open_car_has_places_for_four_the_driver_on_the_left(self):
        doc = json.loads((ROOT / "art" / "data" / "interactions.json").read_text(encoding="utf-8"))["props"][OPEN]["slots"]
        self.assertEqual(sorted(doc), ["Seat_1", "Seat_2", "Seat_3", "Seat_4"])

    def test_the_far_ones_pass_for_the_near_ones(self):
        for aid in NEAR:
            with self.subTest(aid):
                got = farlod.compare(aid, far_id(aid))
                small = aid in (SCOOTER, OPEN, *FLYING)
                self.assertGreater(got["overlap"], era.THIN["overlap"] if small else era.OVERLAP, got)
                for name, most in era.LIKE.items():
                    self.assertLess(got[name], era.THIN[name] if small else most, got)


if __name__ == "__main__":
    unittest.main()
