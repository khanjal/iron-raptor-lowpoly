"""GB_MobileHome_Single_01, held to tests/mobile_checks.py; and those checks held to made-up faults."""
import unittest

from tests import building_checks as checks
from tests import mobile_checks as mobile
from tests import test_ship_shut as ships
from tests.mobile_checks import MobileChecks
from tests.test_big_buildings import box_tris as boxed


class Single1(MobileChecks, unittest.TestCase):
    HOUSE = "GB_MobileHome_Single_01"


class TheChecksSeeFaults(unittest.TestCase):
    """Each check of tests/mobile_checks.py on a made-up bad case, and on the same without the fault."""

    def test_a_narrow_doorway(self):
        opening = ("x", 0.0, 0.12, -0.53, 0.53, 0.0, 2.15)
        for clear, wide_enough in ((0.9, False), (1.04, True)):
            tris = boxed((-1.0, -clear / 2), (-0.06, 0.06), (0.0, 2.2)) + boxed((clear / 2, 1.0), (-0.06, 0.06), (0.0, 2.2))
            width, _ = mobile.clear_opening(checks.bucketed(tris), opening)
            self.assertEqual(wide_enough, width >= mobile.ROOM_WIDE)

    def test_a_narrow_hall_and_a_low_ceiling(self):
        tris = boxed((-1.0, 1.0), (-0.6, -0.55), (0.0, 2.5)) + boxed((-1.0, 1.0), (0.55, 0.6), (0.0, 2.5))
        self.assertAlmostEqual(1.1, mobile.face_distance(checks.bucketed(tris), (0.0007, 0.0, 1.2), 1), delta=0.001)
        heights = checks.columns(boxed((-1.0, 1.0), (-1.0, 1.0), (2.3, 2.4)))
        self.assertLess(mobile.lowest_ceiling(heights, ((-1.0, 1.0), (-1.0, 1.0)), 0.0), mobile.CEILING_MIN)

    def test_a_walker_too_wide_for_a_gap(self):
        for gap, through in ((0.98, set()), (1.02, {"beyond"})):
            tris = boxed((-2.0, -gap / 2), (-0.06, 0.06), (0.0, 2.5)) + boxed((gap / 2, 2.0), (-0.06, 0.06), (0.0, 2.5))
            lines = (mobile.lattice(-1.0, 1.0, [0.0]), mobile.lattice(-1.0, 1.0, []))
            band = mobile.Band(tris, 0.2, 2.15)
            self.assertEqual(through, mobile.reached(band, mobile.WALKER, lines, (0.0, -1.0), {"beyond": (0.0, 1.0)}))

    def test_a_hole_in_a_skirt_and_a_small_opening(self):
        us, zs = mobile.samples(0.0, 2.0, mobile.HOLE), mobile.samples(0.0, 0.7, mobile.HOLE)
        sheet = [[(0.0, 0.0), (2.0, 0.0), (2.0, 0.7)], [(0.0, 0.0), (2.0, 0.7), (0.0, 0.7)]]
        self.assertEqual([], mobile.openings_in(mobile.covered(sheet, us, zs), us, zs))
        holed = _sheet(0.0, 1.0) + _sheet(1.03, 2.0)
        self.assertTrue(mobile.openings_in(mobile.covered(holed, us, zs), us, zs))
        for gap, opens in ((0.8, False), (1.0, True)):
            found = mobile.covered(_sheet(0.0, 0.5) + _sheet(0.5 + gap, 2.0), us, zs)
            self.assertEqual(opens, mobile.has_opening(found, len(us), len(zs), (90, 60)))

    def test_light_through_a_missing_side(self):
        whole = [(tri, True) for tri in boxed((-1.0, 1.0), (-1.0, 1.0), (-1.0, 1.0))]
        self.assertEqual([], ships.escapes((0.013, 0.007, 0.003), whole, 48))
        self.assertTrue(ships.escapes((0.013, 0.007, 0.003), whole[2:], 48))

    def test_a_wheel_in_the_open_is_seen(self):
        wheel, skirt = boxed((-0.3, 0.3), (1.4, 1.6), (0.0, 0.6)), boxed((-2.0, 2.0), (2.2, 2.23), (0.0, 0.7))
        eye, face = (0.01, 6.0, 0.3), (0.01, 1.6, 0.3)
        self.assertTrue(mobile.seen(wheel, eye, face))
        self.assertFalse(mobile.seen(wheel + skirt, eye, face))

    def test_too_many_or_too_few_triangles(self):
        self.assertFalse(mobile.within(14001, mobile.SINGLE_LIMITS))
        self.assertFalse(mobile.within(7999, mobile.SINGLE_LIMITS))
        self.assertFalse(mobile.within(17001, mobile.DOUBLE_LIMITS))
        self.assertTrue(mobile.within(12000, mobile.SINGLE_LIMITS))


def _sheet(a, b):
    """A skirt's sheet from a to b along a side, as (u, z) triangles."""
    return [[(a, 0.0), (b, 0.0), (b, 0.7)], [(a, 0.0), (b, 0.7), (a, 0.7)]]


if __name__ == "__main__":
    unittest.main()
