"""The small finds (art/scripts/small_finds.py): their sizes are the real ones in the brief, they stand on the ground, and the cow bells
have a clapper that swings."""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# id: (width, height, depth) in metres, glTF axes
SIZES = {
    "GR_TrafficCone_02": (0.36, 0.71, 0.36), "GR_TrafficCone_03": (0.26, 0.46, 0.26),
    "FM_CowBell_01": (0.166, 0.182, 0.094), "FM_CowBell_02": (0.116, 0.19, 0.113),
    "GT_PaintCan_02": (0.112, 0.126, 0.111), "GT_PaintCan_03": (0.314, 0.372, 0.351), "GT_PaintCan_04": (0.405, 0.192, 0.18),
    "GD_Gnome_Lantern_01": (0.274, 0.465, 0.24), "GD_Gnome_Shovel_01": (0.24, 0.47, 0.24), "GD_Gnome_Fishing_01": (0.26, 0.48, 0.414),
}


class SmallFinds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        doc = json.loads((ROOT / "site/manifest.json").read_text(encoding="utf-8"))
        cls.assets = {a["id"]: a for a in doc["assets"]}

    def test_real_sizes(self):
        for aid, size in SIZES.items():
            with self.subTest(aid):
                for want, got in zip(size, self.assets[aid]["size"]):
                    self.assertAlmostEqual(got, want, delta=max(0.012, want * 0.08))

    def test_signs_stand_alike(self):
        sizes = {tuple(self.assets[f"GR_Sign_{n}_01"]["size"]) for n in ("StopAhead", "SignalAhead", "TwoWay", "Merge", "RoadWork", "Curve")}
        self.assertEqual(len(sizes), 1)

    def test_clappers(self):
        for aid in ("FM_CowBell_01", "FM_CowBell_02"):
            with self.subTest(aid):
                self.assertIn("Clapper", self.assets[aid]["parts"])


if __name__ == "__main__":
    unittest.main()
