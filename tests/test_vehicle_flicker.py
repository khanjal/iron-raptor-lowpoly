"""No face of a road vehicle flickers against another of a different colour in the same plane (see tests/glbflicker.py)."""
import unittest

from tests.glbflicker import flicker
from tests.test_flush_marks import MODELS, triangles
from tests.test_vehicles import VEHICLES


def square(swatch, z, x):
    """A 20 cm square facing +z at depth z, its corner at (x, 0)."""
    a, b, c, d = (x, 0.0, z), (x + 0.2, 0.0, z), (x + 0.2, 0.2, z), (x, 0.2, z)
    return [(swatch, (a, b, c)), (swatch, (a, c, d))]


class VehicleFlicker(unittest.TestCase):
    def test_no_vehicle_flickers(self):
        for aid in VEHICLES:
            with self.subTest(aid):
                self.assertEqual(flicker(triangles(MODELS / f"{aid}.glb")), [])

    def test_a_made_up_overlap_is_caught(self):
        self.assertTrue(flicker(square(1, 0.0, 0.0) + square(2, 0.0002, 0.1)))

    def test_one_colour_or_a_real_step_does_not_flicker(self):
        self.assertEqual(flicker(square(1, 0.0, 0.0) + square(1, 0.0, 0.1)), [])
        self.assertEqual(flicker(square(1, 0.0, 0.0) + square(2, 0.002, 0.1)), [])


if __name__ == "__main__":
    unittest.main()
