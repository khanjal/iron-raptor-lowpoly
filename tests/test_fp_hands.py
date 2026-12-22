"""The first-person hands' data and joint names (art/scripts/fp_hands_looks.py). The mesh itself needs Blender and is checked by looking."""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "art" / "scripts"))
import fp_hands_looks as looks      # noqa: E402  (the path comes first)

SKELETON = json.loads((ROOT / "art" / "data" / "ual_skeleton.json").read_text(encoding="utf-8"))["bones"]


class JointNames(unittest.TestCase):
    def test_the_bodies_names_in_their_order_with_the_slots_last(self):
        names = looks.joint_names()
        ours = [b["name"] for b in SKELETON if b["name"] in names]
        self.assertEqual(names[:-2], ours)
        self.assertEqual(names[-2:], ["HandSlot_L", "HandSlot_R"])
        self.assertEqual(len(names), len(set(names)))


class Data(unittest.TestCase):
    def test_every_race_names_palette_colours_and_covers_its_fingers(self):
        common = (ROOT / "art" / "scripts" / "common.py").read_text(encoding="utf-8")
        for race, look in looks.LOOKS.items():
            with self.subTest(race):
                for colour in look["colors"].values():
                    self.assertIn(f'("{colour}",', common)
                for table in ("spread", "length"):
                    self.assertEqual(set(look[table]), set(look["fingers"]))


if __name__ == "__main__":
    unittest.main()
