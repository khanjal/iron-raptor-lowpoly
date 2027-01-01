"""Things to carry (art/scripts/carried.py, docs/assets/briefs/carried.md): each stands on the floor, holds together, does not flicker, uses the
palette's materials alone, and has something to hold where the brief says the hand goes (standard library only)."""
import unittest

from tests import glbrig
from tests.glbflicker import flicker
from tests.test_attached import _box, _meet, shells, touches
from tests.test_flush_marks import MODELS, triangles
from tools.catalog_carried import ASSETS_CARRIED, PAINTS_CARRIED

FLOOR = 0.0005                                                      # metres: a part this low rests on the floor
TRIANGLES = 1400
MATERIALS = {"GlobalPalette"}
HOLD = {"GD_Umbrella_01": 0.11, "GD_Umbrella_02": 0.79, "FD_TakeawayCup_01": 0.055, "GD_Briefcase_01": 0.338, "GD_ToteBag_01": 0.620,
        "GD_FlowerBunch_01": 0.06}                                  # how high above the floor a hand closes round each one
GRIP = 0.045                                                        # metres from the axis: what a hand can close round


def extent(points):
    return [(min(c), max(c)) for c in zip(*points)]


def pieces(name):
    """How many separate pieces the model falls into."""
    parts = shells(name)
    boxes = [_box(p) for p in parts]
    left, count = set(range(len(parts))), 0
    while left:
        joined = [left.pop()]
        for i in joined:                                            # grows as it is walked
            near = [j for j in left if _meet(boxes[i], boxes[j]) and touches(parts[i], parts[j])]
            joined += near
            left -= set(near)
        count += 1
    return count


class Carried(unittest.TestCase):
    def test_each_stands_on_the_floor_within_the_budget(self):
        for name in ASSETS_CARRIED:
            with self.subTest(name):
                tris = triangles(MODELS / f"{name}.glb")
                self.assertLessEqual(len(tris), TRIANGLES)
                self.assertAlmostEqual(extent([p for _swatch, tri in tris for p in tri])[1][0], 0.0, delta=FLOOR)

    def test_nothing_floats(self):
        for name in ASSETS_CARRIED:
            with self.subTest(name):
                self.assertEqual(pieces(name), 1)

    def test_there_is_something_to_hold_where_the_hand_goes(self):
        for name, height in HOLD.items():
            with self.subTest(name):
                near = [tri for _swatch, tri in triangles(MODELS / f"{name}.glb") if min(p[1] for p in tri) <= height <= max(p[1] for p in tri)
                        and min(abs(p[0]) for p in tri) < GRIP + 0.001 and min(abs(p[2]) for p in tri) < GRIP]
                self.assertTrue(near)

    def test_nothing_flickers(self):
        for name in ASSETS_CARRIED:
            with self.subTest(name):
                self.assertEqual(flicker(triangles(MODELS / f"{name}.glb")), [])

    def test_only_the_palette_is_used(self):
        for name in ASSETS_CARRIED:
            with self.subTest(name):
                doc = glbrig.read(MODELS / f"{name}.glb")[0]
                self.assertLessEqual({m["name"] for m in doc["materials"]}, MATERIALS)

    def test_both_umbrellas_are_painted_alike(self):
        self.assertEqual(PAINTS_CARRIED["GD_Umbrella_01"], PAINTS_CARRIED["GD_Umbrella_02"])


if __name__ == "__main__":
    unittest.main()
