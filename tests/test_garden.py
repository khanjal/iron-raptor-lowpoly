"""The garden set (docs/assets/briefs/farm-extras.md), read from its committed GLBs: triangle budgets, one mesh each, rows that join end
to end, cover that hides someone crouching, and a light container the size of the full one."""
import unittest
from itertools import product
from math import cos, pi, sin

from tests.glbrig import hit, read
from tests.test_farm_extras import entry, model, points
from tests.test_furniture_hinges import ROOT

CROUCH, SHOULDERS = 1.05, 0.6                   # someone crouching behind a hedge
LOOKS = 8 * 13 * 15                 # the rays of holes()
HIDDEN = 0.9
OVER = 0.15                         # how far a row may reach past each end of its tile
LONG = 6.076                        # a 20 foot container
# id: (most triangles, length it repeats at or None)
MODELS = {
    **{f"NT_{kind}_01": (600, None) for kind in ("Cabbage", "Lettuce", "CarrotTop", "PumpkinVine", "Tomato", "Beans")},
    **{f"NT_{kind}_01": (600, 2.0) for kind in ("CabbageRow", "LettuceRow", "CarrotRow", "PumpkinRow", "TomatoRow", "BeanRow")},
    **{f"NT_{kind}_01": (500, 4.0) for kind in ("CabbageField", "LettuceField", "CarrotField")},
    "NT_PumpkinPatch_01": (600, 4.0),
    **{f"NT_Cover{kind}_0{n}": (200, None) for kind in ("Grass", "Weeds", "Bracken") for n in (1, 2)},
    "NT_HayStubble_01": (200, 4.0),
    "NT_FlowerBed_01": (300, 2.0),
    "NT_ReedsLight_01": (400, None),
    "GC_ShippingContainer_RustyLight_01": (2000, None),
}
FRAME = "GT_ColdFrame_01"
# the yard set (farm_blooms.py, farm_yard.py): most triangles and height
YARD = {
    "NT_Rose_01": (800, 1.35), "NT_Hydrangea_01": (850, 1.04), "NT_Sunflower_01": (200, 2.0), "NT_SunflowerClump_01": (1200, 1.98),
    "GT_RaisedBed_01": (200, 0.42), "GT_RaisedBedPlanted_01": (500, 0.51), "GT_SoilStrip_01": (60, 0.09),
    "GT_TrellisClematis_01": (1250, 1.9), "GT_TrellisRose_01": (1250, 1.91), "GT_BirdBath_01": (300, 0.75),
    "GT_BirdHouse_01": (150, 1.82), "GT_GardenArch_01": (400, 2.27), FRAME: (320, 0.51), "GT_Gnome_01": (650, 0.68),
}
COVER = tuple(aid for aid in MODELS if aid.startswith("NT_Cover"))
TALL = ("NT_TomatoRow_01", "NT_BeanRow_01")
HEIGHTS = {**dict.fromkeys(COVER, (1.15, 1.32)), **dict.fromkeys(("NT_Tomato_01", "NT_TomatoRow_01", "NT_Beans_01",
                                                                   "NT_BeanRow_01"), (1.5, 1.85)),
           "NT_HayStubble_01": (0.1, 0.2), "NT_FlowerBed_01": (0.4, 0.6), "NT_ReedsLight_01": (1.8, 2.2)}
LIGHT, FULL = "GC_ShippingContainer_RustyLight_01", "GC_ShippingContainer_Rusty_01"


def shown(origin, way, tris):
    return any((hit(origin, way, tri) or -1) > 0 for tri in tris)


def holes(aid):
    """The places behind a plant that show through it, seen from eight sides."""
    tris, found = model(aid)[0], []
    widths = [i * SHOULDERS / 12 - SHOULDERS / 2 for i in range(13)]
    heights = [0.03 + j * (CROUCH - 0.03) / 14 for j in range(15)]
    for k, u, y in product(range(8), widths, heights):
        way = (cos(k * pi / 4), 0.0, sin(k * pi / 4))
        origin = (-way[2] * u - way[0] * 5, y, way[0] * u - way[2] * 5)
        if not shown(origin, way, tris):
            found.append((k * 45, round(u, 2), round(y, 2)))
    return found


def hidden(aid):
    return 1 - len(holes(aid)) / LOOKS


def end(aid, side, length):
    return sorted({(round(y, 3), round(z, 3)) for x, y, z in points(aid) if abs(x - side * length / 2) < 1e-4})


class Garden(unittest.TestCase):
    def test_budgets(self):
        for aid, (most, _) in MODELS.items():
            with self.subTest(aid):
                self.assertLessEqual(len(model(aid)[0]), most)

    def test_one_mesh_one_material_nothing_moves(self):
        for aid in MODELS:
            doc = read(ROOT / "site" / "models" / f"{aid}.glb")[0]
            with self.subTest(aid):
                self.assertEqual((len(doc["meshes"]), len(doc["meshes"][0]["primitives"]), len(doc["materials"])), (1, 1, 1))
                self.assertEqual(entry(aid)["parts"], {})

    def test_the_yard_set(self):
        for aid, (most, high) in YARD.items():
            with self.subTest(aid):
                self.assertLessEqual(len(model(aid)[0]), most)
                self.assertAlmostEqual(max(p[1] for p in points(aid)), high, delta=0.01)
                self.assertEqual(set(entry(aid)["parts"]), {"Lid"} if aid == FRAME else set())

    def test_the_cold_frame_lid_hinges_at_the_back_and_is_glass(self):
        lid = entry(FRAME)["parts"]["Lid"]
        self.assertEqual((lid["kind"], lid["limit"] != 0), ("hinge", True))
        # the front is +z here, so the back is the least z; the pivot is on that edge, up on the rim
        self.assertAlmostEqual(lid["pivot"][2], min(p[2] for p in points(FRAME)), delta=0.02)
        self.assertGreater(lid["pivot"][1], 0.4)
        materials = read(ROOT / "site" / "models" / f"{FRAME}.glb")[0]["materials"]
        self.assertIn("GlobalPaletteGlass", [m["name"] for m in materials])

    def test_it_stands_on_the_ground(self):
        for aid in (*MODELS, *YARD):
            with self.subTest(aid):
                self.assertAlmostEqual(min(p[1] for p in points(aid)), 0.0, delta=0.01)

    def test_heights(self):
        for aid, (low, high) in HEIGHTS.items():
            with self.subTest(aid):
                self.assertTrue(low <= max(p[1] for p in points(aid)) <= high, max(p[1] for p in points(aid)))

    def test_rows_reach_both_ends(self):
        """Each repeating strip ends flat at half its length on both sides, with the same outline, so the next one carries on."""
        for aid, (_, length) in MODELS.items():
            if length is None:
                continue
            with self.subTest(aid):
                self.assertGreaterEqual(len(end(aid, 1, length)), 4)
                self.assertEqual(end(aid, -1, length), end(aid, 1, length))

    def test_rows_stay_near_their_tile(self):
        """Leaves may lap into the next tile, but not grow through its plants."""
        for aid, (_, length) in MODELS.items():
            if length is None:
                continue
            with self.subTest(aid):
                self.assertLessEqual(max(abs(p[0]) for p in points(aid)), length / 2 + OVER + 1e-3)

    def test_cover_hides_someone_crouching(self):
        for aid in (*COVER, *TALL):
            with self.subTest(aid):
                self.assertGreaterEqual(hidden(aid), HIDDEN)

    def test_low_things_hide_nobody(self):
        self.assertLess(hidden("NT_CabbageRow_01"), 0.5)

    def test_the_light_container_is_the_same_size(self):
        light, full = ([(min(c), max(c)) for c in zip(*points(aid))] for aid in (LIGHT, FULL))
        for k, side in ((0, 0), (0, 1), (1, 0), (1, 1), (2, 0)):
            self.assertAlmostEqual(light[k][side], full[k][side], delta=0.03)
        # the full one's doors stand out further, so its length is held to the 20 foot box itself
        self.assertAlmostEqual(light[2][1] - light[2][0], LONG, delta=0.03)
        self.assertLess(len(model(LIGHT)[0]), len(model(FULL)[0]) / 2)


if __name__ == "__main__":
    unittest.main()
