"""The people's paint parts: plain names, no "Main", and every part colours something that is there to be seen."""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import paints

PEOPLE = [a for a in json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"] if a["type"].startswith("people/")]


class PeopleParts(unittest.TestCase):
    def test_every_part_is_named_and_seen(self):
        swatches = [name for name, _ in paints.palette_entries()]
        for a in PEOPLE:
            area = paints.surface_by_swatch(ROOT / "site" / a["glb"])
            labels = [p["part"] for p in a["paintable"]]
            self.assertEqual(len(labels), len(set(labels)), a["id"])
            for part in a["paintable"]:
                self.assertNotIn(part["part"], ("Main", paints.part_label(swatches[part["swatch"]]) if part["part"] not in ("Skin", "Hair") else "Main"),
                                 a["id"])
                self.assertGreater(area.get(part["swatch"], 0.0), 0.0, f"{a['id']}: {part['part']} colours nothing")


if __name__ == "__main__":
    unittest.main()
