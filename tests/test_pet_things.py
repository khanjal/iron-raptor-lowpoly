"""Things for a cat or a dog (art/scripts/pet_things.py, docs/assets/briefs/pet-things.md): they stand on the floor, keep to the budget and do not flicker, and a bed
has a level place to lie on, with nothing above it, that is reached over a low front (standard library only)."""
import unittest

from tests.glbflicker import flicker
from tests.test_flush_marks import MODELS, triangles
from tools.catalog_pet_things import ASSETS_PET, PAINTS_PET

TRIANGLES = 1500
BEDS = {"GD_PetBedRound_01": 0.066, "GD_PetBedLarge_01": 0.108, "GD_PetBasket_01": 0.082, "GD_PetCushion_01": 0.088}   # how high a pet lies


def highest(tris, x, z):
    """The top of what is at (x, z), or 0."""
    best = 0.0
    for a, b, c in tris:
        area = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2])
        if abs(area) < 1e-12:
            continue
        v = ((x - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (z - a[2])) / area
        w = ((b[0] - a[0]) * (z - a[2]) - (x - a[0]) * (b[2] - a[2])) / area
        if v >= 0 and w >= 0 and v + w <= 1:
            best = max(best, a[1] + v * (b[1] - a[1]) + w * (c[1] - a[1]))
    return best


class PetThings(unittest.TestCase):
    def test_each_stands_on_the_floor_within_the_budget(self):
        for name in ASSETS_PET:
            with self.subTest(name):
                tris = [tri for _swatch, tri in triangles(MODELS / f"{name}.glb")]
                self.assertLessEqual(len(tris), TRIANGLES)
                self.assertAlmostEqual(min(p[1] for tri in tris for p in tri), 0.0, delta=0.0005)

    def test_a_bed_has_a_place_to_lie_and_a_low_front(self):
        for name, lying in BEDS.items():
            with self.subTest(name):
                tris = [tri for _swatch, tri in triangles(MODELS / f"{name}.glb")]
                for x, z in ((0.001, 0.002), (0.08, 0.002), (-0.08, 0.002), (0.001, 0.07), (0.001, -0.07)):
                    self.assertAlmostEqual(highest(tris, x, z), lying, delta=0.002)
                front = max(highest(tris, 0.001, 0.01 * k) for k in range(8, 45))
                back = max(highest(tris, 0.001, -0.01 * k) for k in range(8, 45))
                self.assertLessEqual(front, back + 0.001)
                self.assertLess(front, 0.125)

    def test_nothing_flickers(self):
        for name in ASSETS_PET:
            with self.subTest(name):
                self.assertEqual(flicker(triangles(MODELS / f"{name}.glb")), [])

    def test_every_one_has_color_options(self):
        self.assertEqual(set(PAINTS_PET), set(ASSETS_PET))


if __name__ == "__main__":
    unittest.main()
