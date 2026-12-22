"""A recolour of a wild animal takes all of its fur: what keeps its own colour under a preset is a named part, or eyes, nose, claws and bare skin."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import catalog
import paints

GLINT, IRIS = "enamel_white", "dark_brown"
# the swatches that are no part, and the most of the surface (percent) each may cover: more means fur was left in it
DEER = {"rubber": 1.2, "black": 0.5, GLINT: 0.1}                            # nose and mouth; eyes
NOT_FUR = {"DeerDoe": DEER, "DeerBuck": DEER, "DeerFawn": DEER,
           "Bear": {"shadow": 1.3, "brown_coat": 0.6, "horn_cream": 0.5, GLINT: 0.1},             # nose and eyes; eye rims; claws
           "Raccoon": {IRIS: 0.6, GLINT: 0.1},
           "Opossum": {"rubber": 4.5, IRIS: 0.7, GLINT: 0.1},                                     # bare ears, nose, eye rims
           "Skunk": {"rubber": 1.2, IRIS: 0.5, "horn_cream": 1.2, GLINT: 0.1}}                    # nose, eye rims; claws


class CoatPaints(unittest.TestCase):
    def test_no_fur_keeps_a_colour_outside_the_named_parts(self):
        entries = paints.palette_entries()
        for animal, allowed in NOT_FUR.items():
            model = f"GN_{animal}_faceted_01"
            _, presets = paints.resolve(catalog.PAINTS[model], entries)
            named = set(catalog.PAINTS[model]["parts"].values())
            area = paints.surface_by_swatch(ROOT / "site" / "models" / f"{model}.glb")
            total = sum(area.values())
            for preset in presets:
                with self.subTest(animal, preset=preset["name"]):
                    for swatch, covered in area.items():
                        name = entries[swatch][0]
                        if str(swatch) not in preset["swap"] and name not in named:
                            self.assertLessEqual(100 * covered / total, allowed.get(name, 0.0), f"{name} is left in the coat")


if __name__ == "__main__":
    unittest.main()
