"""The worn accessories (docs/assets/briefs/worn.md): each has a place on the people, room for the head, and what a game needs to recolour it."""

import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for folder in ("tools", "art/scripts"):
    sys.path.insert(0, str(ROOT / folder))
import catalog
import catalog_worn
import worn_forms as forms

from tests import glbrig

TABLE = json.loads((ROOT / "art" / "data" / "wear_points.json").read_text(encoding="utf-8"))
MATERIALS = {"GlobalPalette", "GlobalPaletteGlass"}
TRIANGLES = 1000
BACK = (.45, .56, .19)                       # the most that stands out behind a back: width, height, depth
LINED = .050                                 # the height up to which a hat is lined
MIDDLE = .02                                 # the lining's ceiling is hidden in the hair: its middle point does not count
OPEN = {"GW_Visor_01", "GW_Crown_01", "GW_FlowerCrown_01"}
STRAPS = -.03                                # what lies further back than this is not a strap


def model(aid):
    """(points, triangle count, material names) of an item, in the GLB's axes."""
    doc, blob = glbrig.read(ROOT / "site" / "models" / f"{aid}.glb")
    prims = [prim for mesh in doc["meshes"] for prim in mesh["primitives"]]
    points = [point for prim in prims for point in glbrig.accessor(doc, blob, prim["attributes"]["POSITION"])]
    count = sum(doc["accessors"][prim["indices"]]["count"] for prim in prims) // 3
    return points, count, {material["name"] for material in doc["materials"]}


class Worn(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = {aid: model(aid) for aid in catalog_worn.WEAR}

    def test_every_item_has_a_place_on_the_body_it_is_made_for(self):
        self.assertEqual(set(catalog_worn.WEAR), set(catalog_worn.ASSETS_WORN))
        self.assertLessEqual(set(catalog_worn.WEAR.values()), set(TABLE[forms.REFERENCE]))

    def test_the_table_names_people_of_the_site_and_known_points(self):
        for body, points in TABLE.items():
            self.assertIn(body, catalog.ASSETS)
            self.assertLessEqual(set(points), set(catalog_worn.POINTS), body)
            for point, row in points.items():
                self.assertAlmostEqual(sum(v * v for v in row["turn"]), 1, places=3, msg=f"{body} {point}")
                self.assertTrue(.5 < row["scale"] < 1.5, f"{body} {point}: {row['scale']}")

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "needs numpy")
    def test_the_table_is_what_the_bodies_give(self):
        import wear_points
        self.assertEqual(wear_points.TABLE.read_text(encoding="utf-8"), wear_points.written(wear_points.whole_table()))

    def test_the_main_color_is_used_by_nothing_else_on_the_item(self):
        for aid, paint in catalog_worn.PAINTS_WORN.items():
            main, *others = paint["parts"]
            self.assertNotIn(paint["parts"][main], [paint["parts"][part] for part in others], aid)
            for name, preset in paint["presets"].items():
                self.assertNotIn(preset["set"][main], [preset["set"][part] for part in others], f"{aid} {name}")

    def test_an_item_is_light_and_has_only_the_shared_materials(self):
        for aid, (_points, count, materials) in self.models.items():
            self.assertLessEqual(count, TRIANGLES, aid)
            self.assertLessEqual(materials, MATERIALS, aid)

    def test_a_hat_leaves_room_for_the_head(self):
        """Round the head nothing stands further in than the lining, and a closed crown ends above the hair."""
        for aid in (a for a, point in catalog_worn.WEAR.items() if point == "hat"):
            points = self.models[aid][0]
            inside = [p for p in points if .004 < p[1] < LINED and max(abs(p[0]), abs(p[2])) > MIDDLE and forms.head_need([(p[0], -p[2], p[1])]) < .93]
            self.assertEqual(inside, [], aid)
            if aid not in OPEN:
                self.assertGreaterEqual(max(p[1] for p in points), forms.HEAD_ROOM[-1][0] - .01, aid)

    def test_what_hangs_on_a_back_clears_a_chair(self):
        for aid in (a for a, point in catalog_worn.WEAR.items() if point == "back"):
            behind = [p for p in self.models[aid][0] if p[2] < STRAPS]
            for axis, most in enumerate(BACK):
                size = max(p[axis] for p in behind) - min(p[axis] for p in behind)
                self.assertLessEqual(size, most, f"{aid}, axis {axis}")


if __name__ == "__main__":
    unittest.main()
