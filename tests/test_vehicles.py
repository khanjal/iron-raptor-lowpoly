"""The road vehicles in site/: their triangle budget, and where the driver sits."""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUDGET = 6000
VEHICLES = ("GV_Sedan_01", "GV_Sedan_Damaged_01", "GV_Taxi_Yellow_01", "GV_Van_01", "GV_Police_Sheriff_01", "GV_Ambulance_White_01",
            "GV_Motorcycle_01", "GV_Tractor_01", "GV_Pickup_01", "GV_Van_Fbi_01", "GV_Police_MIB_Sedan_01", "GV_Police_MIB_SUV_01",
            "GV_Police_FBI_SUV_01", "GV_Police_Deputy_01", "GV_Police_StatePolice_01")
CENTRED = ("GV_Motorcycle_01", "GV_Tractor_01")          # their driver sits on the middle line


def slots(aid):
    return json.loads((ROOT / "site" / "models" / f"{aid}.interactions.json").read_text(encoding="utf-8"))["slots"]


class Vehicles(unittest.TestCase):
    def test_each_stays_within_the_budget(self):
        manifest = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
        triangles = {a["id"]: a["triangles"] for a in manifest["assets"]}
        for aid in VEHICLES:
            self.assertLessEqual(triangles[aid], BUDGET, aid)

    def test_the_driver_is_on_the_left_and_every_seat_says_which_way_it_faces(self):
        for aid in VEHICLES:
            seats = {name: s for name, s in slots(aid).items() if name.startswith("Seat_")}
            self.assertIn("Seat_1", seats, aid)
            x = seats["Seat_1"]["position"][0]
            if aid in CENTRED:
                self.assertAlmostEqual(x, 0.0, places=3, msg=aid)
            else:
                self.assertGreater(x, 0.0, aid)                  # a model faces -Y, so its own left is +X
            for name, seat in seats.items():
                self.assertIn("facing", seat, f"{aid} {name}")


if __name__ == "__main__":
    unittest.main()
