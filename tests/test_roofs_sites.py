"""Far pieces for a city's roofs and for a building site (docs/assets/briefs/roofs.md, building-site.md): what every far set keeps to (tests/far_set.py), the small
ones light enough to stand on every roof, and the working sizes of the things people climb, land on and drive."""

import unittest
from math import atan2, hypot

from tests.far_set import FarSet, span
from tests.test_elevated import SWATCHES, inside
from tools import catalog_roofs as catalog

HELIPAD = "GB_RoofHelipadFar_01"
POOL = "GB_RoofPoolFar_01"
GARDEN = "GB_RoofGardenFar_01"
BOARD = "GB_RoofBillboardFar_01"
GREENHOUSE = "GB_RoofGreenhouseFar_01"
TOWERS = "GB_CoolingTowersFar_01"
DISHES = "GB_RoofDishesFar_01"
FRAME = "GB_SiteFrameFar_01"
SCAFFOLD = "GB_ScaffoldFar_01"
FENCE = "GR_SiteFenceFar_01"
OFFICES = "GR_SiteOfficesFar_01"
DIGGER = "GV_ExcavatorFar_01"
TRUCK = "GV_DumpTruckFar_01"
DIG = "GR_RoadDigFar_01"


class SmallRoofThings(FarSet, unittest.TestCase):
    """They stand on the roofs by the hundred, so each has at most 170 triangles."""
    brief = "roofs.md"
    ids = tuple(catalog.SMALL)
    others = tuple(catalog.LARGE)
    limit = 170
    off = {"GB_RoofHutFar_01": (0.05, 0.35), "GB_RoofVentsFar_01": (0.1, 0.35), "GB_RoofSolarFar_01": (0.05, 0.45), "GB_RoofAerialsFar_01": (0.05, 0.4), "GB_RoofUnitsFar_01": (0.2, 0.05)}


class LargeRoofThings(FarSet, unittest.TestCase):
    brief = "roofs.md"
    ids = tuple(catalog.LARGE)
    others = tuple(catalog.SMALL)
    most = {GARDEN: 1100, TOWERS: 1020}
    limit = 800
    off = {HELIPAD: (0.8, 0.9), POOL: (0.05, 0.65), BOARD: (0.05, 0.75), TOWERS: (0.05, 0.4), DISHES: (0.26, 0.5), GREENHOUSE: (0.05, 0.1), "GB_PigeonLoftFar_01": (0.2, 0.4),
           "GB_RoofLaundryFar_01": (0.05, 0.3)}

    def test_a_helicopter_can_land(self):
        """Nothing but the lamps is higher than the deck within its edge, and nothing but the wind sock outside it; the net round it stays below the deck."""
        self.assertFalse(inside(self.tris[HELIPAD], (-5.8, 2.21, -5.8), (5.8, 9.0, 5.8)))
        high = [q for swatch, tri in self.tris[HELIPAD] if swatch != SWATCHES.index("glow_green") for q in tri if q[1] > 2.2005]
        self.assertGreater(min(hypot(q[0], q[2]) for q in high), 11.0)
        deck = [q for q in self.at(HELIPAD, "office_dark") if abs(q[1] - 2.2) < 0.001]
        self.assertAlmostEqual(max(hypot(q[0], q[2]) for q in deck), 9.0, delta=0.01)
        net = self.at(HELIPAD, "fabric_green")
        self.assertLess(max(q[1] for q in net), 2.19)
        self.assertGreater(max(hypot(q[0], q[2]) for q in net), 10.63)          # 1.5 m wide in the middle of a side

    def test_the_letter_on_the_deck_is_an_h(self):
        """Two bars and one between them: white at both sides of the middle, dark above and below the cross bar."""
        white = [tri for swatch, tri in self.tris[HELIPAD] if swatch == SWATCHES.index("enamel_white") and all(abs(q[1] - 2.2) < 0.001 for q in tri)]
        area = sum(abs((b[0] - a[0]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[0] - a[0])) / 2 for a, b, c in white)
        self.assertAlmostEqual(area, 2 * 0.7 * 4.4 + 1.6 * 0.7, delta=0.01)
        corners = {(round(abs(q[0]), 2), round(abs(q[2]), 2)) for tri in white for q in tri}
        self.assertLessEqual({(1.5, 2.2), (0.8, 2.2), (0.8, 0.35)}, corners)

    def test_people_get_in(self):
        """Up the steps of the pool, onto the garden's floor from the front, and along the pool's left side."""
        for aid, low, high in ((POOL, (-7.5, 1.02, -6.1), (-6.5, 3.0, -4.3)), (GARDEN, (-3.6, 0.06, 1.6), (3.6, 2.2, 3.5)), (POOL, (-7.8, 1.02, -1.7), (-5.2, 3.0, 4.8))):
            with self.subTest((aid, low)):
                self.assertFalse(inside(self.tris[aid], low, high))

    def test_all_dishes_look_the_same_way(self):
        """Each of the four receivers hangs before its dish, a little to the right of the front."""
        posts = ((-2.4, -0.2), (1.2, -0.5), (3.4, -0.9), (3.4, 1.1))
        pods = {post: [] for post in posts}
        for q in self.at(DISHES, "office_dark"):
            if q[1] > 1.3:
                pods[min(posts, key=lambda post: hypot(q[0] - post[0] - 0.3, q[2] - post[1] - 0.8))].append(q)
        for (x, z), points in pods.items():
            with self.subTest((x, z)):
                mean = [sum(q[k] for q in points) / len(points) for k in (0, 2)]
                self.assertAlmostEqual(atan2(mean[0] - x, mean[1] - z), 0.35, delta=0.06)


class BuildingSite(FarSet, unittest.TestCase):
    brief = "building-site.md"
    ids = tuple(catalog.WORKS)
    most = {FRAME: 2000, SCAFFOLD: 1200}
    limit = 850
    off = {FRAME: (1.2, 0.05), FENCE: (0.05, 1.3), OFFICES: (0.05, 0.6), DIGGER: (0.05, 1.9), TRUCK: (0.05, 0.1), "GR_MaterialsFar_01": (0.2, 0.25)}

    def test_the_gate_of_the_fence_is_open(self):
        self.assertFalse(inside(self.tris[FENCE], (-2.35, 0.0, -2.6), (2.35, 3.0, 1.0)))

    def test_the_lifts_of_the_scaffold_are_two_meters(self):
        """Five floors of planks at 2, 4, 6, 8 and 10 m, a hatch in each round its ladder, and a clear way along the rest."""
        planks = {round(q[1], 2) for q in self.at(SCAFFOLD, "crust") if q[1] > 0.1}
        self.assertEqual(planks, {round(2.0 * k + d, 2) for k in range(1, 6) for d in (0.0, 0.06)})
        wood = [(swatch, tri) for swatch, tri in self.tris[SCAFFOLD] if swatch == SWATCHES.index("crust")]
        for k in range(5):
            x = -3.6 if k % 2 else -2.9
            self.assertFalse(inside(wood, (x - 0.26, 2.0 * k + 1.9, -0.14), (x + 0.26, 2.0 * k + 2.2, 0.23)))
        self.assertFalse(inside(self.tris[SCAFFOLD], (0.0, 2.1, -0.5), (7.1, 3.9, 0.5)))

    def test_the_stairs_reach_the_upper_office(self):
        """Thirteen equal steps from the ground to the landing before the upper door, and nobody has to duck on the landing."""
        heights = {round(q[1], 2) for q in self.at(OFFICES, "metal_galv") if q[2] > 1.3}
        self.assertLessEqual({round(2.79 * k / 13, 2) for k in range(1, 14)}, heights)
        self.assertFalse(inside(self.tris[OFFICES], (-2.75, 2.85, 1.35), (-1.6, 4.8, 2.1)))

    def test_the_excavator_has_its_real_size(self):
        """Tracks 2.98 m over their shoes and 4.2 to 4.5 m long; the bucket is on the ground in front, its teeth towards the machine."""
        track = self.at(DIGGER, "black")
        rows = [q for q in track if q[1] < 0.9 and q[2] < 2.5]
        self.assertAlmostEqual(max(q[0] for q in rows), 1.49, delta=0.01)
        self.assertTrue(4.1 < max(q[2] for q in rows) - min(q[2] for q in rows) < 4.5)
        bucket = [q for q in self.at(DIGGER, "office_dark") if q[2] > 3.9]
        self.assertAlmostEqual(min(q[1] for q in bucket), 0.0, delta=0.001)
        teeth = [q[2] for q in self.at(DIGGER, "metal_galv") if q[1] < 0.55 and q[2] > 3.0]
        self.assertLess(min(teeth), min(q[2] for q in bucket))

    def test_the_hoist_stops_at_the_floors(self):
        """Its ties to the building are at every floor, and the cage stands clear of the floors' edge."""
        ties = {round(q[1], 1) for q in self.at(FRAME, "paint_yellow") if 9.9 < q[0] < 10.05 and abs(abs(q[2] - 3.45) - 0.55) < 0.01}
        self.assertEqual(ties, {round(3.6 * k + d, 1) for k in range(1, 6) for d in (0.1, 0.2)})
        self.assertGreater(span(self.tris[FRAME], 0)[1], 12.2)
        for k in range(1, 6):
            with self.subTest(floor=k):                                        # and one can step off it
                self.assertFalse(inside(self.tris[FRAME], (8.0, 3.6 * k + 0.32, 3.0), (10.8, 3.6 * k + 2.3, 3.9)))

    def test_the_pit_has_a_barrier_on_both_sides(self):
        for side in (-1, 1):
            red = [q for q in self.at(DIG, "cloth_red") if side * q[2] > 1.6]
            self.assertGreater(max(q[0] for q in red) - min(q[0] for q in red), 7.5)


if __name__ == "__main__":
    unittest.main()
