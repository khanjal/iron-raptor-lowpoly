"""A recolour of an animal takes all of its coat: what keeps its own colour under a preset is a named part, or eyes, nose, hooves, claws, horns and bare skin."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import catalog
import paints

GLINT, IRIS, NOSE, MOUTH = "enamel_white", "dark_brown", "rubber", "hair_black"
# the swatches that are no part, and the most of the surface (percent) each may cover: more means fur was left in it
DEER = {NOSE: 1.2, "black": 0.5, GLINT: 0.1}                                # nose and mouth; eyes
DOG = {NOSE: 1.0, MOUTH: 0.1, GLINT: 0.1}                                   # nose and eyes; the mouth's line
CAT = {NOSE: 0.4, "rubber_b": 0.2, "pink": 0.7, GLINT: 0.1}                 # eyes and rims; the mouth's line; ears' insides and nose
HOOF = "dark_brown"
WILD = {"DeerDoe", "DeerBuck", "DeerFawn", "Bear", "Raccoon", "Opossum", "Skunk"}
NOT_FUR = {"DeerDoe": DEER, "DeerBuck": DEER, "DeerFawn": DEER,
           "Bear": {"shadow": 1.3, "brown_coat": 0.6, "horn_cream": 0.5, GLINT: 0.1},             # nose and eyes; eye rims; claws
           "Raccoon": {IRIS: 0.6, GLINT: 0.1},
           "Opossum": {NOSE: 4.5, IRIS: 0.7, GLINT: 0.1},                                         # bare ears, nose, eye rims
           "Skunk": {NOSE: 1.2, IRIS: 0.5, "horn_cream": 1.2, GLINT: 0.1},                        # nose, eye rims; claws
           "DogCollie": {**DOG, "rubber_b": 1.0},                                                 # the ears' fronts, dark on the dark coats
           "DogCollieMerle": {**DOG, "grey_suit": 1.0},                                          # the ears' fronts
           "DogCollieBrindle": {**DOG, "brown_coat": 1.0},                                        # the ears' fronts
           "DogHusky": {**DOG, "tile_blue": 0.5, "pink": 0.3},                                    # blue eyes; ears' insides
           "DogRetriever": DOG, "DogBeagle": DOG, "DogBulldog": {**DOG, NOSE: 2.6}, "DogDachshund": DOG, "DogStray": DOG,
           "DogShepherd": {**DOG, "grey_suit": 0.1},                                              # the mouth's line on the black muzzle
           "CatTuxedo": {**CAT, "paint_yellow": 0.3}, "CatCalico": {**CAT, "corn_green": 0.3},
           "CatSiamese": {**CAT, "tile_blue": 0.4}, "CatKitten": {**CAT, NOSE: 0.8, "tile_blue": 0.5},      # (the redrawn faces: larger eyes; the eye rims, the mouth line, the lash lines)
           "CatOrange": {**CAT, "corn_green": 0.3}, "CatBlack": {**CAT, "paint_yellow": 0.3}, "CatGrey": {**CAT, "corn_green": 0.3, "pink": 0.75},        # (the gray cat's larger ears: more of their pink insides)
           "Horse": {HOOF: 3.2, NOSE: 2.5, "shadow": 0.8, "paint_white": 0.9, GLINT: 0.1},    # hooves, nose, eyes, the blaze
           "Cow": {HOOF: 8.5, "horn_cream": 1.2, NOSE: 0.5, "bark": 0.3, "fabric_pink": 0.6, GLINT: 0.1},    # hooves, horns, nose, eyes, ears' insides
           "Pig": {HOOF: 6.0, NOSE: 0.6, "rust_dark": 0.4, GLINT: 0.1},
           "Goat": {HOOF: 7.2, "horn_cream": 5.8, NOSE: 1.0, "pink": 0.7, "paint_yellow": 0.5, GLINT: 0.1},
           "Sheep": {HOOF: 5.7, "metal_dark": 0.8, NOSE: 0.4, "pink": 0.3, "paint_yellow": 0.3, "shadow": 0.1, GLINT: 0.1},
           "ChickenHen": {"straw": 11.5, "cloth_red": 1.5, "paint_white": 0.6, "shadow": 0.3},    # legs and beak, comb, eyes
           "Fox": {NOSE: 0.8, "paint_yellow": 0.4, MOUTH: 0.1, GLINT: 0.1}}


# the eyelids' lash lines, swatches of their own (catalog.LASHES)
LASH = {"tash_black": 0.5, "fur_grey": 0.5, "teddy": 0.5}


# what the model as built may show besides: a bay's ears are brown, and every other coat paints them
AS_BUILT = {"Horse": {"wood_dark": 0.5}}


class CoatPaints(unittest.TestCase):
    def test_every_pet_and_farm_animal_has_coats(self):
        for animal in sorted(set(NOT_FUR) - WILD):
            self.assertGreaterEqual(len(catalog.PAINTS[f"GN_{animal}_faceted_01"]["presets"]), 3, animal)

    def test_every_animal_s_colour_boxes_are_named_for_what_they_paint(self):
        names = [n for n, _ in paints.palette_entries()]
        by_hand = paints.part_names()
        for asset in json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"]:
            if not asset["type"].startswith("animals") or asset["id"] in catalog.PAINTS:
                continue
            for part in asset.get("paintable", []):
                swatch = names[part["swatch"]]
                with self.subTest(asset["id"], part=part["part"]):
                    self.assertNotEqual(part["part"], "Main")
                    if swatch not in by_hand.get(asset["id"], {}):
                        self.assertNotEqual(part["part"], paints.part_label(swatch), "the swatch's own name")

    def test_no_coat_s_box_is_called_main(self):
        for animal in NOT_FUR:
            self.assertNotIn("Main", catalog.PAINTS[f"GN_{animal}_faceted_01"]["parts"], animal)

    def test_no_fur_keeps_a_colour_outside_the_named_parts(self):
        entries = paints.palette_entries()
        for animal, allowed in NOT_FUR.items():
            model = f"GN_{animal}_faceted_01"
            parts, presets = paints.resolve(catalog.PAINTS[model], entries)
            named = {entries[i][0] for part in parts for i in (part["swatch"], *part.get("with", ()))}
            area = paints.surface_by_swatch(ROOT / "site" / "models" / f"{model}.glb")
            total = sum(area.values())
            if not animal.startswith("Dog"):
                allowed = {**LASH, **allowed}
            for preset in presets:
                kept = allowed if preset["swap"] else {**allowed, **AS_BUILT.get(animal, {})}
                with self.subTest(animal, preset=preset["name"]):
                    for swatch, covered in area.items():
                        name = entries[swatch][0]
                        if str(swatch) not in preset["swap"] and name not in named:
                            self.assertLessEqual(100 * covered / total, kept.get(name, 0.0), f"{name} is left in the coat")


if __name__ == "__main__":
    unittest.main()
