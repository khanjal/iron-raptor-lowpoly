"""The color list labels every row with its part's own name, also when a model has only one part (Body, Wings, Fruit), never a generic text."""
import re
import unittest
from pathlib import Path

PANEL = (Path(__file__).resolve().parents[1] / "site" / "panel.js").read_text(encoding="utf-8")


class PaintLabels(unittest.TestCase):
    def test_a_single_part_keeps_its_name(self):
        self.assertIsNone(re.search(r"parts\.length\s*>\s*1\s*\?\s*part\.part", PANEL), "a lone part must not be given a generic label")
        self.assertIsNotNone(re.search(r"el\('span',\s*\{[^}]*text:\s*part\.part\b", PANEL), "the color row's label should be the part's own name")


if __name__ == "__main__":
    unittest.main()
