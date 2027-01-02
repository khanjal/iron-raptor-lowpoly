"""The worn accessories (docs/assets/briefs/worn.md): each has a place on the people, room for the head, and what a game needs to recolour it."""

import importlib.util
import json
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for folder in ("tools", "art/scripts"):
    sys.path.insert(0, str(ROOT / folder))
import catalog
import catalog_worn
import worn_forms as forms

from tests import touching
from tests import glbrig
from tests.glbflicker import flicker
from tests import test_flush_marks as flush
from tools import paints

TABLE, WARDROBE = (json.loads((ROOT / "art" / "data" / name).read_text(encoding="utf-8")) for name in ("wear_points.json", "wear_points_wardrobe.json"))
CLOSET = json.loads((ROOT / "site" / "wardrobe.json").read_text(encoding="utf-8"))
LOBES = "lobes"
ON_HAIR, ON_JACKET = {"hat", "brow", "ears", "top"}, {"hang", "chest", "back", "wrist"}
MATERIALS = {"GlobalPalette", "GlobalPaletteGlass"}
TRIANGLES = 1000
BACK = (.45, .56, .19)                       # the most that stands out behind a back: width, height, depth
LINED = .050                                 # the height up to which a hat is lined
MIDDLE = .02                                 # the lining's ceiling is hidden in the hair: its middle point does not count
OPEN = {"GW_Visor_01", "GW_Crown_01", "GW_FlowerCrown_01", "GW_Sweatband_01"}    # no crown over the hair, or a low one
STRAPS = -.03                                # what lies further back than this is not a strap


def model(aid):
    """(points, triangle count, material names) of an item, in the GLB's axes."""
    doc, blob = glbrig.read(ROOT / "site" / "models" / f"{aid}.glb")
    prims = [prim for mesh in doc["meshes"] for prim in mesh["primitives"]]
    points = [point for prim in prims for point in glbrig.accessor(doc, blob, prim["attributes"]["POSITION"])]
    count = sum(doc["accessors"][prim["indices"]]["count"] for prim in prims) // 3
    return points, count, {material["name"] for material in doc["materials"]}


NUMBERS = {name: number for number, (name, _) in enumerate(paints.palette_entries())}
# what is printed or painted on an item (the rosette's star has the color of its tails, which are parts, so it is not here)
MARKS = {"GW_NameTag_01": "label_white metal_dark", "GW_Lanyard_01": "teddy metal_dark berry_red", "GW_SmileyBadge_01": "black",
         "GW_WizardHat_01": "glow_amber", "GW_Bandana_01": "paint_white", "GW_BunnyEars_01": "pink", "GW_ButterflyWings_01": "paint_white",
         "GW_HairScarf_01": "paint_white", "GW_WristScreen_01": "glow_white glow_violet", "GW_RainbowPin_01": "food_orange paint_yellow", "GW_RainbowPin_02": "pink", "GW_RainbowPin_03": "alien_violet",
         "GW_Cameo_01": "cream", "GW_DiverWatch_01": "glow_green", "GW_DigitalWatch_01": "black", "GW_CalculatorWatch_01": "black", "GW_PocketWatch_01": "navy", "GW_NurseWatch_01": "navy",
         "GW_DiceEarrings_01": "paint_white", "GW_DuckBill_01": "dark_brown", "GW_CarrotNose_01": "rust", "GW_PigSnout_01": "fabric_red",
         "GW_Patch_01": "paint_yellow navy pine paint_white", "GW_Patch_02": "cream fur_grey berry_red food_orange", "GW_Patch_03": "paint_white berry_red leather_brown label_blue"}
MIRRORED = ("GW_FlatCap_01", "GW_SunHat_01", "GW_BaseballCap_01", "GW_Fedora_01", "GW_BucketHat_01", "GW_TopHat_01",
            "GW_PillboxHat_01", "GW_Boater_01", "GW_BowlerHat_01",
            "GW_TrapperHat_01", "GW_CaptainCap_01", "GW_SailorCap_01", "GW_RainHat_01", "GW_NetHat_01",
            "GW_Tiara_01", "GW_ButterflyBrooch_01", "GW_BeeBrooch_01")

SETS = [aid for group in ("worn_fifties", "worn_future", "worn_playful", "worn_everyday", "worn_explorer", "worn_jewelry", "worn_earrings", "worn_party") for aid in catalog_worn.BUILD_WORN[group]["ids"]]
SHOULDER = ("GW_ShoulderDrone_01", "GW_Parrot_01")                  # beside the head, over any chair
SEPARATE = {"GW_GlowBangles_01", "GW_HearingAids_01", "GW_Earbuds_01"}   # worn as several rings, or one in each ear
ON_SKIN = {"GW_HeadScarf_01"}                                       # worn with the hair left out, so its front lies on the forehead


def twice_area(corners):
    """Twice the area of a triangle."""
    (ax, ay, az), (bx, by, bz) = ([q - p for p, q in zip(corners[0], corner)] for corner in corners[1:])
    return ((ay * bz - az * by) ** 2 + (az * bx - ax * bz) ** 2 + (ax * by - ay * bx) ** 2) ** .5


def closed(part):
    """Whether every side of every triangle has a neighbour that runs along it the other way."""
    sides = {(tuple(round(v, 5) for v in tri[i - 1]), tuple(round(v, 5) for v in tri[i])) for tri in part for i in range(3)}
    return all((b, a) in sides for a, b in sides)


def volume(part):
    """Six times the room inside a closed part, negative when its faces look inwards."""
    x, y, z = part[0][0]
    total = 0.0
    for tri in part:
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = ((p[0] - x, p[1] - y, p[2] - z) for p in tri)
        total += ax * (by * cz - bz * cy) + ay * (bz * cx - bx * cz) + az * (bx * cy - by * cx)
    return total


class Worn(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = {aid: model(aid) for aid in catalog_worn.WEAR}

    def test_every_item_has_a_place_on_the_body_it_is_made_for(self):
        self.assertEqual(set(catalog_worn.WEAR), set(catalog_worn.ASSETS_WORN))
        self.assertLessEqual(set(catalog_worn.WEAR.values()), set(TABLE[forms.REFERENCE]))
        manifest = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual({asset["id"]: asset["wear"] for asset in manifest["assets"] if "wear" in asset}, catalog_worn.WEAR)

    def test_the_table_names_people_of_the_site_and_known_points(self):
        for body, points in TABLE.items():
            self.assertIn(body, catalog.ASSETS)
            self.assertLessEqual(set(points), set(catalog_worn.POINTS), body)
            self.check_rows(points, body)

    def check_rows(self, points, where):
        for point, row in points.items():
            self.assertAlmostEqual(sum(v * v for v in row["turn"]), 1, places=3, msg=f"{where} {point}")
            self.assertTrue(.5 < row["scale"] < 1.5, f"{where} {point}: {row['scale']}")

    def test_every_hair_style_top_and_jacket_of_the_wardrobe_has_its_points(self):
        slots = {"Hair": ON_HAIR | {LOBES}, "Top": ON_JACKET | {"neck"}, "Outer": ON_JACKET}
        wanted = {CLOSET["body"]["mesh"]: ON_HAIR | {"face", LOBES}, **{g["mesh"]: slots[g["slot"]] for g in CLOSET["garments"] if g["slot"] in slots}}
        self.assertEqual(set(WARDROBE), {body["id"] for body in CLOSET["bodies"]})
        for body, meshes in WARDROBE.items():
            self.assertEqual({mesh: set(points) for mesh, points in meshes.items()}, wanted, body)
            for mesh, points in meshes.items():
                self.check_rows(points, f"{body} {mesh}")

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "needs numpy")
    def test_the_tables_are_what_the_bodies_give(self):
        import wear_points
        for path, text in wear_points.texts().items():
            self.assertEqual(path.read_text(encoding="utf-8"), text, path.name)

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
        for aid in (a for a, point in catalog_worn.WEAR.items() if point in ("hat", "brow") and a not in ON_SKIN):
            points = self.models[aid][0]
            inside = [p for p in points if .004 < p[1] < LINED and max(abs(p[0]), abs(p[2])) > MIDDLE and forms.head_need([(p[0], -p[2], p[1])]) < .93]
            self.assertEqual(inside, [], aid)
            if aid not in OPEN:
                self.assertGreaterEqual(max(p[1] for p in points), forms.HEAD_ROOM[-1][0] - .01, aid)

    def test_print_and_paint_lie_in_the_surface(self):
        for aid, swatches in MARKS.items():
            tris = flush.triangles(ROOT / "site" / "models" / f"{aid}.glb")
            for swatch in swatches.split():
                self.assertLessEqual(flush.worst_mark(tris, NUMBERS[swatch]), flush.LIMIT, f"{aid} {swatch}")

    def test_no_closed_part_is_inside_out(self):
        for aid in catalog_worn.WEAR:
            for part in flush.patches([corners for _swatch, corners in flush.triangles(ROOT / "site" / "models" / f"{aid}.glb")]):
                sides = Counter(frozenset((tuple(round(v, 5) for v in tri[i - 1]), tuple(round(v, 5) for v in tri[i]))) for tri in part for i in range(3))
                if aid in SETS and set(sides.values()) == {2}:
                    self.assertTrue(closed(part), f"{aid}: some faces of a part near {part[0][0]} look inwards")
                if closed(part):
                    self.assertGreater(volume(part), 0, f"{aid}: a part near {part[0][0]}")

    def test_print_on_the_chest_looks_forwards(self):
        """A viewer leaves out faces seen from behind: print that is turned round would not show."""
        for aid in ("GW_NameTag_01", "GW_Lanyard_01", "GW_SmileyBadge_01", "GW_Bandana_01"):
            numbers = {NUMBERS[swatch] for swatch in MARKS[aid].split()}
            for swatch, (a, b, c) in flush.triangles(ROOT / "site" / "models" / f"{aid}.glb"):
                if swatch in numbers:
                    self.assertGreater((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]), 0, aid)

    def test_the_two_sides_of_a_plain_hat_are_painted_alike(self):
        for aid in MIRRORED:
            sides = ({}, {})
            for swatch, corners in flush.triangles(ROOT / "site" / "models" / f"{aid}.glb"):
                side = sum(p[0] for p in corners)
                if abs(side) > .003:
                    area = sides[side > 0]
                    area[swatch] = area.get(swatch, 0) + twice_area(corners)
            self.assertEqual(set(sides[0]), set(sides[1]), aid)
            for swatch, much in sides[0].items():
                self.assertAlmostEqual(much, sides[1][swatch], delta=much * .02, msg=f"{aid} {swatch}")

    def test_the_sets_hold_together(self):
        for aid in (a for a in SETS if a not in SEPARATE and catalog_worn.WEAR[a] != LOBES):
            parts = touching.split("", [corners for _swatch, corners in flush.triangles(ROOT / "site" / "models" / f"{aid}.glb")])
            self.assertEqual(len(touching.groups(parts)), 4 if aid == "GW_ButterflyClips_01" else 1, aid)

    def test_an_earring_is_on_both_ears_and_holds_together(self):
        """Each ear's half is one thing, and it reaches from inside the lobe to outside it."""
        for aid in (a for a, point in catalog_worn.WEAR.items() if point == LOBES):
            parts = touching.split("", [corners for _swatch, corners in flush.triangles(ROOT / "site" / "models" / f"{aid}.glb")])
            halves = touching.groups(parts)
            self.assertEqual(len(halves), 2, aid)
            for half in halves:
                across = [abs(p[0]) for i in half for face in parts[i].faces for p in face.tri if p[1] > -.012]
                self.assertTrue(min(across) < forms.LOBE_X - .002 and max(across) > forms.LOBE_X + .002, aid)

    def test_nothing_in_the_sets_flickers(self):
        for aid in SETS:
            self.assertEqual(flicker(flush.triangles(ROOT / "site" / "models" / f"{aid}.glb")), [], aid)

    def test_what_sits_on_a_shoulder_keeps_clear_of_every_head(self):
        for aid, (who, points) in ((aid, row) for aid in SHOULDER for row in TABLE.items()):
            near = min(p[0] for p in self.models[aid][0])
            self.assertGreater(points["back"]["position"][0] + near * points["back"]["scale"], forms.HEAD_X * next(points[name]["scale"] for name in ("hat", "face", "back") if name in points), f"{aid} on {who}")

    def test_what_hangs_on_a_back_clears_a_chair(self):
        for aid in (a for a, point in catalog_worn.WEAR.items() if point == "back" and a not in SHOULDER):
            behind = [p for p in self.models[aid][0] if p[2] < STRAPS]
            for axis, most in enumerate(BACK):
                size = max(p[axis] for p in behind) - min(p[axis] for p in behind)
                self.assertLessEqual(size, most, f"{aid}, axis {axis}")


if __name__ == "__main__":
    unittest.main()
