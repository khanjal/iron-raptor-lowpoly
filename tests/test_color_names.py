"""Every color section of the manifest has a name that follows the rules of tools/color_names.py, or is listed with a reason in art/data/color_name_exceptions.json."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import color_names  # noqa: E402

# how many names are listed as exceptions; it may only go down
MAX_EXCEPTIONS = 0
EXCEPTIONS = ROOT / "art" / "data" / "color_name_exceptions.json"


class Manifest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.faults = color_names.manifest_faults()
        cls.listed = json.loads(EXCEPTIONS.read_text(encoding="utf-8"))
        doc = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
        cls.parts = {a["id"]: {p["part"] for p in a.get("paintable") or []} for a in doc["assets"]}

    def test_every_name_follows_the_rules(self):
        found = [f"{aid}: {name!r}: {', '.join(what)}" for aid, rows in self.faults.items()
                 for name, what in rows.items() if name not in self.listed.get(aid, {})]
        self.assertEqual(found, [], "rename it in tools/catalog*.py or art/data/part_names.json")

    def test_the_exceptions_are_still_needed(self):
        for aid, names in self.listed.items():
            self.assertIn(aid, self.parts, f"{aid}: no such model, take it off the list")
            for name, reason in names.items():
                self.assertIn(name, self.parts[aid], f"{aid}: no part {name}, take it off the list")
                self.assertIn(name, self.faults.get(aid, {}), f"{aid}: {name} passes now, take it off the list")
                self.assertTrue(reason.strip(), f"{aid}: {name} needs a reason")

    def test_the_list_does_not_grow(self):
        self.assertLessEqual(sum(len(n) for n in self.listed.values()), MAX_EXCEPTIONS)


class Rules(unittest.TestCase):
    def faults(self, name):
        return color_names.name_faults(name)

    def test_a_good_name_passes(self):
        for name in ("Handle", "Rim and hub", "Dark leaves", "Skin", "Binders A", "Lamp shade"):
            self.assertEqual(self.faults(name), [], name)

    def test_a_bare_material_or_swatch_says_no_place(self):
        for name in ("Main", "Rubber", "Glass", "Woods", "Metal dark"):
            self.assertIn("says no place", self.faults(name), name)

    def test_sentence_case_and_length(self):
        self.assertIn("not sentence case", self.faults("Left Door"))
        self.assertIn("not sentence case", self.faults("handle"))
        self.assertIn("more than 4 words", self.faults("The top of the lid"))

    def test_hue_words(self):
        for name in ("Red mug", "Grey-green lichen", "Reddish rim", "Tan trim"):
            self.assertIn("hue word", self.faults(name), name)
        self.assertNotIn("hue word", self.faults("Pale band"))

    def test_british_words(self):
        for name in ("Flower centre", "Tyres", "Worktop", "Trousers"):
            self.assertIn("British word", self.faults(name), name)

    def test_at_most_two_things(self):
        self.assertIn("joins more than 2 things", self.faults("Head, spots and legs"))
        self.assertEqual(self.faults("Head and legs"), [])

    def test_unique_and_colors_a_face(self):
        asset = {"paintable": [{"part": "Panel", "swatch": 1}, {"part": "Panels", "swatch": 2}, {"part": "Door", "swatch": 3, "with": [4]},
                               {"part": "Knob", "swatch": 5}]}
        self.assertEqual(color_names.model_faults(asset, {1, 2, 4}), {"Panels": ["not unique"], "Knob": ["colors no face"]})


if __name__ == "__main__":
    unittest.main()
