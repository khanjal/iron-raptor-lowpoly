"""The space set (art/scripts/space_set.py), read from the built GLBs and the manifest: every thing is there, within its triangle limit, with its
moving parts and its lamps under `surfaces`."""
import json
import unittest
from pathlib import Path

from tests.test_flush_marks import triangles

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
STATION = "SP_Station_01"
PLANETS = {"SP_Earth_Day_01", "SP_Earth_Night_01", "SP_Moon_01"}
ASSETS = {a["id"]: a for a in json.loads((SITE / "manifest.json").read_text(encoding="utf-8"))["assets"]
          if a["id"].startswith("SP_") and a["id"] not in PLANETS}
LAMPS = {STATION: {"Lamp_Port", "Lamp_Starboard"}, "SP_Satellite_01": {"Lamp_Blink"}, "SP_CarAstronaut_01": {"Lamp_Head_L", "Lamp_Head_R"}}
MOVES = {"SP_Telescope_Hubble_01": {"Door", "Panel_L", "Panel_R", "Dish_1", "Dish_2"}, "SP_Satellite_01": {"Panel_L", "Panel_R", "Dish"},
         "SP_Rover_01": {"Head", "Dish"}, "SP_Astronaut_01": {"Arm_R"}}


def surfaces(mid):
    entry = json.loads((ROOT / "art" / "data" / "interactions.json").read_text(encoding="utf-8"))["props"].get(mid, {})
    return set(entry.get("surfaces", []))


class SpaceSet(unittest.TestCase):
    def test_all_are_there(self):
        self.assertEqual(21, len(ASSETS))

    def test_triangle_limits(self):
        for mid in ASSETS:
            with self.subTest(model=mid):
                self.assertLessEqual(len(triangles(SITE / "models" / f"{mid}.glb")), 3000 if mid == STATION else 1200)

    def test_parts(self):
        for mid, wanted in MOVES.items():
            with self.subTest(model=mid):
                self.assertEqual(wanted, set(ASSETS[mid]["parts"]))

    def test_lamps_are_surfaces_not_moving_parts(self):
        for mid, wanted in LAMPS.items():
            with self.subTest(model=mid):
                self.assertEqual(wanted, surfaces(mid))
                self.assertFalse(wanted & set(ASSETS[mid]["parts"]))


if __name__ == "__main__":
    unittest.main()
