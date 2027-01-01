"""The plants, desk toys and keepsakes (tools/catalog_desk_decor.py): the sizes of the brief, standing on the ground, light enough for a desk full of
them, painted from the palette alone, with no flickering faces, and their print lying in the surface."""

import json
import struct
import unittest
from collections import Counter
from math import cos, radians, sin
from pathlib import Path

from tests import touching
from tests.glbflicker import flicker
from tests.test_flush_marks import LIMIT, triangles, worst_mark
from tools import catalog_desk_decor, paints

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "site" / "models"
FLOOR = ("GD_Monstera_01", "GD_FiddleLeafFig_01")
DESK_ROOM, FLOOR_ROOM = (0.35, 0.5, 0.3), (0.8, 1.6, 0.8)          # the most width, height and depth, glTF axes
DESK_TRIANGLES, FLOOR_TRIANGLES = 1000, 1500
MOVING = {"GD_Bobblehead_01": ("Head", "hinge"), "GD_DrinkingBird_01": ("Bird", "hinge"), "GD_Pinwheel_01": ("Wheel", "spin")}

# id: (width, height, depth) in metres, glTF axes
SIZES = {
    "GD_Succulent_01": (0.125, 0.122, 0.128), "GD_SucculentTray_01": (0.3, 0.106, 0.09), "GD_BarrelCactus_01": (0.133, 0.167, 0.133),
    "GD_Aloe_01": (0.26, 0.355, 0.225), "GD_Bonsai_01": (0.246, 0.262, 0.13), "GD_LuckyBamboo_01": (0.188, 0.364, 0.141),
    "GD_Orchid_01": (0.272, 0.46, 0.219), "GD_SpiderPlant_01": (0.332, 0.189, 0.293), "GD_Pothos_01": (0.237, 0.249, 0.204),
    "GD_Terrarium_01": (0.152, 0.247, 0.175), "GD_Monstera_01": (0.736, 1.013, 0.707), "GD_FiddleLeafFig_01": (0.608, 1.478, 0.593),
    "GD_TinRobot_01": (0.15, 0.193, 0.101), "GD_PuzzleCube_01": (0.074, 0.057, 0.074), "GD_Bobblehead_01": (0.076, 0.153, 0.074),
    "GD_WaxLamp_01": (0.116, 0.374, 0.116), "GD_DrinkingBird_01": (0.066, 0.204, 0.127), "GD_Hourglass_01": (0.09, 0.16, 0.09),
    "GD_SpringToy_01": (0.172, 0.094, 0.069), "GD_ZenGarden_01": (0.29, 0.048, 0.197), "GD_BurrPuzzle_01": (0.076, 0.076, 0.076),
    "GD_Pinwheel_01": (0.126, 0.253, 0.08), "GD_PaperCrane_01": (0.166, 0.078, 0.157), "GD_Dice_01": (0.129, 0.09, 0.1),
    "GD_SnowGlobe_01": (0.09, 0.113, 0.09), "GD_NestingDolls_01": (0.167, 0.11, 0.066), "GD_ModelRocket_01": (0.11, 0.242, 0.11),
    "GD_ShipInBottle_01": (0.275, 0.097, 0.092), "GD_Geode_01": (0.113, 0.132, 0.076), "GD_DinoFigure_01": (0.057, 0.134, 0.217),
}
# model -> the colours painted or printed on it
MARKS = {"GD_Bobblehead_01": ("barn_red", "label_red"), "GD_TinRobot_01": ("paint_yellow", "paper"), "GD_NestingDolls_01": ("hair_blond", "skin_pale"),
         "GD_SnowGlobe_01": ("glow_warm",), "GD_DinoFigure_01": ("dark_brown", "grass")}

ADRIFT = {"GD_SnowGlobe_01": 16, "GD_WaxLamp_01": 3}                # pieces that hang in a liquid: the flakes, the wax
TILES = ("trailer_teal", "food_orange", "fabric_pink", "hi_vis", "alien_violet", "book_blue")


def area(tri):
    (ax, ay, az), (bx, by, bz), (cx, cy, cz) = tri
    ux, uy, uz, vx, vy, vz = bx - ax, by - ay, bz - az, cx - ax, cy - ay, cz - az
    return ((uy * vz - uz * vy) ** 2 + (uz * vx - ux * vz) ** 2 + (ux * vy - uy * vx) ** 2) ** 0.5 / 2


def document(aid):
    raw = (MODELS / f"{aid}.glb").read_bytes()
    return json.loads(raw[20:20 + struct.unpack_from("<I", raw, 12)[0]])


class DeskDecor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        doc = json.loads((ROOT / "site/manifest.json").read_text(encoding="utf-8"))
        cls.assets = {a["id"]: a for a in doc["assets"] if a["id"] in catalog_desk_decor.ASSETS_DECOR}
        cls.tris = {aid: triangles(MODELS / f"{aid}.glb") for aid in cls.assets}

    def each(self):
        for aid, asset in self.assets.items():
            with self.subTest(aid):
                yield aid, asset

    def test_sizes(self):
        self.assertEqual(set(SIZES), set(self.assets))
        for aid, asset in self.each():
            for want, got in zip(SIZES[aid], asset["size"]):
                self.assertAlmostEqual(got, want, delta=max(0.004, want * 0.05))

    def test_they_fit_a_desk_or_a_corner(self):
        for aid, asset in self.each():
            room, most = (FLOOR_ROOM, FLOOR_TRIANGLES) if aid in FLOOR else (DESK_ROOM, DESK_TRIANGLES)
            self.assertLessEqual(asset["triangles"], most)
            for got, limit in zip(asset["size"], room):
                self.assertLessEqual(got, limit)

    def test_they_stand_on_the_ground_about_their_origin(self):
        for aid, asset in self.each():
            points = [p for _, tri in self.tris[aid] for p in tri]
            self.assertAlmostEqual(min(p[1] for p in points), 0.0, delta=0.0006)
            for axis in (0, 2):
                low, high = min(p[axis] for p in points), max(p[axis] for p in points)
                self.assertLess(abs(low + high) / 2, 0.12 * max(asset["size"]), "stands far off its origin")

    def test_one_root_named_after_the_model_and_only_the_palette(self):
        for aid, _ in self.each():
            doc = document(aid)
            root, = doc["scenes"][0]["nodes"]
            self.assertEqual(doc["nodes"][root]["name"], aid)
            self.assertFalse({"translation", "rotation", "scale", "matrix"} & set(doc["nodes"][root]))
            self.assertLessEqual({m["name"] for m in doc["materials"]}, {"GlobalPalette", "GlobalPaletteGlass"})

    def test_moving_parts(self):
        for aid, asset in self.each():
            self.assertEqual({(name, p["kind"]) for name, p in asset["parts"].items()}, {MOVING[aid]} if aid in MOVING else set())

    def test_no_two_colours_lie_in_one_plane(self):
        for aid, _ in self.each():
            self.assertFalse(flicker(self.tris[aid]))

    def test_marks_lie_in_the_surface(self):
        names = [name for name, _ in paints.palette_entries()]
        for aid, colours in MARKS.items():
            for colour in colours:
                with self.subTest(aid, colour=colour):
                    off = worst_mark(self.tris[aid], names.index(colour))
                    self.assertIsNotNone(off, "no such mark on the model")
                    self.assertLessEqual(off, LIMIT)

    def test_nothing_floats_but_what_hangs_in_a_liquid(self):
        for aid, _ in self.each():
            pieces = touching.split("", [tuple((x, -z, y) for x, y, z in tri) for _, tri in self.tris[aid]])
            self.assertLessEqual(len(touching.loose(pieces, touching.FLOOR)), ADRIFT.get(aid, 0))

    def test_the_twist_puzzle_has_four_tiles_of_each_colour(self):
        names = [name for name, _ in paints.palette_entries()]
        sums = Counter()
        for swatch, tri in self.tris["GD_PuzzleCube_01"]:
            sums[names[swatch]] += area(tri)
        for colour in TILES:
            self.assertAlmostEqual(sums[colour], sums[TILES[0]], delta=3e-5)          # a tile is 3.4e-4

    def test_every_corner_of_the_twist_puzzle_could_be_real(self):
        """Three colours on each of the eight corner pieces, never two that are opposite on the solved puzzle, and no piece twice."""
        names = [name for name, _ in paints.palette_entries()]
        pieces = {}
        for swatch, tri in self.tris["GD_PuzzleCube_01"]:
            if names[swatch] in TILES:
                x, y, z = (sum(c) / 3 for c in zip(*tri))
                turn = radians(28.0 if y > 0.0285 else 0.0)              # the top layer is part way through a turn
                x, z = x * cos(turn) - z * sin(turn), x * sin(turn) + z * cos(turn)
                pieces.setdefault((x > 0, y > 0.0285, z > 0), set()).add(names[swatch])
        self.assertEqual(sorted(len(p) for p in pieces.values()), [3] * 8)
        self.assertEqual(len({frozenset(p) for p in pieces.values()}), 8)
        for pair in ({"trailer_teal", "alien_violet"}, {"food_orange", "hi_vis"}, {"fabric_pink", "book_blue"}):
            self.assertFalse([p for p in pieces.values() if pair <= p])

    def test_the_bird_drinks(self):
        """Tipped all the way, the beak's point is below the water and within the glass."""
        aid, names = "GD_DrinkingBird_01", [name for name, _ in paints.palette_entries()]
        part = self.assets[aid]["parts"]["Bird"]
        self.assertEqual(part["axis"], [1, 0, 0])
        _, py, pz = part["pivot"]
        turn = radians(part["limit"])
        beak = [p for swatch, tri in self.tris[aid] if names[swatch] == "paint_yellow" for p in tri]
        y, z = min((py + (q[1] - py) * cos(turn) - (q[2] - pz) * sin(turn), pz + (q[1] - py) * sin(turn) + (q[2] - pz) * cos(turn)) for q in beak)
        water = [p for swatch, tri in self.tris[aid] if names[swatch] == "clear_water" for p in tri]
        self.assertLess(y, max(p[1] for p in water))
        self.assertTrue(min(p[2] for p in water) < z < max(p[2] for p in water))


if __name__ == "__main__":
    unittest.main()
