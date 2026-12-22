"""The space set (art/scripts/space_set.py), read from the built GLBs and the manifest: every thing is there, within its triangle limit, with its
size, its moving parts and its lamps under `surfaces`."""
import json
import unittest
from pathlib import Path

from tests.test_flush_marks import triangles

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
STATION, SATELLITE = "SP_Station_01", "SP_Satellite_01"
PROBE, SPUTNIK = "SP_Probe_Voyager_01", "SP_Satellite_Sputnik_01"
PLANETS = {"SP_Earth_Day_01", "SP_Earth_Night_01", "SP_Moon_01"}
ASSETS = {a["id"]: a for a in json.loads((SITE / "manifest.json").read_text(encoding="utf-8"))["assets"]
          if a["id"].startswith("SP_") and a["id"] not in PLANETS}
LAMPS = {STATION: {"Lamp_Port", "Lamp_Starboard"}, SATELLITE: {"Lamp_Blink"}, "SP_CarAstronaut_01": {"Lamp_Head_L", "Lamp_Head_R"}}
MOVES = {"SP_Telescope_Hubble_01": {"Door", "Panel_L", "Panel_R", "Dish_1", "Dish_2"}, SATELLITE: {"Panel_L", "Panel_R", "Dish"},
         "SP_Telescope_Webb_01": {"Sunshield", "SecondMirror"}, PROBE: {"Dish", "RecordDisc", "Boom"},
         SPUTNIK: {f"Aerial_{k}" for k in range(1, 5)},
         STATION: {f"Array_{k}{end}" for k in range(1, 5) for end in "AB"} | {"Radiator_1", "Radiator_2"},
         "SP_Rover_01": {"Head", "Dish"}, "SP_Astronaut_01": {"Arm_R"}, "SP_CowBubble_01": {"Cow"}}
# the longest side in meters, from the brief (docs/assets/briefs/space-set.md)
SIZES = {"SP_Telescope_Hubble_01": 20.7, "SP_Telescope_Webb_01": 21.2, PROBE: 18.2, SPUTNIK: 2.63,
         STATION: 109, "SP_Rover_01": 4.1, SATELLITE: 14.1, "SP_Rock_01": 1.75, "SP_Rock_02": 6.2, "SP_Rock_03": 9.8,
         "SP_RockCluster_01": 6.6, "SP_Junk_Panel_01": 2.47, "SP_Junk_Bolt_01": 0.15, "SP_Junk_Tank_01": 1.96, "SP_RocketStage_01": 12.7,
         "SP_Glove_01": 0.365, "SP_Astronaut_01": 2.08, "SP_CarAstronaut_01": 4.12, "SP_CowBubble_01": 3.24, "SP_Comet_01": 19.1,
         "SP_Duck_01": 0.112}
# their origin is where they turn, not their middle: the probe's dish, the ball, the flat part of the bent panel
OFF_CENTER = {PROBE, SPUTNIK, "SP_Junk_Panel_01"}


def surfaces(mid):
    entry = json.loads((ROOT / "art" / "data" / "interactions.json").read_text(encoding="utf-8"))["props"].get(mid, {})
    return set(entry.get("surfaces", []))


def off_middle(mid):
    """How far the middle of a model is from its origin, along the axis where that is most."""
    columns = list(zip(*(p for _, corners in triangles(SITE / "models" / f"{mid}.glb") for p in corners)))
    return max(abs(min(c) + max(c)) / 2 for c in columns)


class SpaceSet(unittest.TestCase):
    def test_all_are_there(self):
        self.assertEqual(21, len(ASSETS))

    def test_triangle_limits(self):
        for mid in ASSETS:
            with self.subTest(model=mid):
                self.assertLessEqual(len(triangles(SITE / "models" / f"{mid}.glb")), 3000 if mid == STATION else 1200)

    def test_parts(self):
        for mid, asset in ASSETS.items():
            with self.subTest(model=mid):
                self.assertEqual(MOVES.get(mid, set()), set(asset.get("parts", {})))

    def test_sizes_are_the_briefs(self):
        for mid, asset in ASSETS.items():
            with self.subTest(model=mid):
                self.assertAlmostEqual(1.0, max(asset["size"]) / SIZES[mid], delta=0.03)

    def test_the_origin_is_near_the_middle(self):
        for mid, asset in ASSETS.items():
            with self.subTest(model=mid):
                self.assertEqual(mid in OFF_CENTER, off_middle(mid) > 0.15 * max(asset["size"]))

    def test_lamps_are_surfaces_not_moving_parts(self):
        for mid, wanted in LAMPS.items():
            with self.subTest(model=mid):
                self.assertEqual(wanted, surfaces(mid))
                self.assertFalse(wanted & set(ASSETS[mid]["parts"]))


if __name__ == "__main__":
    unittest.main()
