"""The street cable car (docs/assets/briefs/cable-car.md): real size, light, open in front and closed behind, no holes, flicker or loose parts, no
name on it."""

import json
import unittest
from math import pi

from tests import touching
from tests.glbflicker import flicker
from tests.shellview import holes
from tests.test_elevated import GLASS, MODELS, ROOT, SWATCHES, VIEWS, inside
from tests.test_flush_marks import triangles

DARK, BLACK = SWATCHES.index("metal_dark"), SWATCHES.index("black")
CAR = "GV_CableCar_01"
SIZE, MOST = (2.44, 3.15, 8.38), 1500


class CableCar(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        doc = json.loads((ROOT / "site/manifest.json").read_text(encoding="utf-8"))
        cls.asset = next(a for a in doc["assets"] if a["id"] == CAR)
        cls.tris = triangles(MODELS / f"{CAR}.glb")

    def test_size_and_weight(self):
        for want, got in zip(SIZE, self.asset["size"]):
            self.assertAlmostEqual(got, want, delta=0.03)
        self.assertLessEqual(self.asset["triangles"], MOST)
        self.assertAlmostEqual(min(y for _, tri in self.tris for _, y, _ in tri), 0.0, delta=0.03)

    def test_the_front_is_open_and_the_back_is_closed(self):
        """Over the benches' backs only the levers and the poles stand between the two sides; behind, windows fill the same height."""
        for side in (-1, 1):
            low, high = sorted((side * 0.42, side * 1.04))
            self.assertFalse(inside(self.tris, (low, 1.9, 0.5), (high, 2.5, 3.2)))
            panes = [tri for swatch, tri in self.tris if swatch == GLASS and all(side * x > 0.9 and -3.4 < z < 0.4 and y < 2.6 for x, y, z in tri)]
            self.assertEqual(len(panes), 10)

    def test_a_passenger_can_sit_and_get_on(self):
        """There is floor in front of each bench, a step beside it and beside the platform at the back, and a rail across the platform's end."""
        for side in (-1, 1):
            def span(a, b, side=side):
                return sorted((side * a, side * b))
            low, high = span(0.79, 1.0)
            self.assertFalse(inside(self.tris, (low, 0.83, 0.5), (high, 2.5, 3.1)))
            low, high = span(0.95, 1.2)
            for near, far in ((0.5, 3.1), (-3.9, -3.4)):
                self.assertTrue(inside(self.tris, (low, 0.35, near), (high, 0.45, far)))
        self.assertTrue(inside(self.tris, (-0.1, 0.9, -4.1), (0.1, 1.45, -3.95)))

    def test_wheels_stand_beside_the_frame(self):
        frame = [x for swatch, tri in self.tris for x, y, _ in tri if swatch == DARK and 0.5 < y < 0.8 and abs(x) < 0.8]
        wheels = [abs(x) for swatch, tri in self.tris for x, _, _ in tri if swatch == BLACK]
        self.assertLess(max(frame), min(wheels))

    def test_panes_are_rectangles(self):
        glass = [tri for swatch, tri in self.tris if swatch == GLASS]
        for one, two in zip(glass[::2], glass[1::2]):
            corners = {tuple(round(c, 3) for c in p) for tri in (one, two) for p in tri}
            self.assertEqual((len(corners), len({y for _, y, _ in corners}), len({(x, z) for x, _, z in corners})), (4, 2, 2))

    def test_no_backs_of_faces_show(self):
        solid = [tri for _, tri in self.tris]
        for turn, tilt in VIEWS:
            share, where = holes(solid, turn % (2 * pi), tilt, 0.03)
            self.assertLessEqual(share, 0.0015, f"{turn:.1f} round, {tilt} up: {where}")

    def test_no_two_colours_lie_in_one_plane(self):
        self.assertFalse(flicker(self.tris))

    def test_nothing_floats(self):
        pieces = touching.split("", [tuple((x, -z, y) for x, y, z in tri) for _, tri in self.tris])
        self.assertFalse([pieces[i].box for i in touching.loose(pieces, touching.FLOOR)])


if __name__ == "__main__":
    unittest.main()
