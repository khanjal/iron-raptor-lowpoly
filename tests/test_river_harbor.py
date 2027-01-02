"""Far pieces for rivers and harbors (docs/assets/briefs/river-things.md, harbor-things.md): what every far set keeps to (tests/far_set.py), and that boats fit under
bridges, piers reach their walls and the crane reaches over the ship."""

import math
import unittest

from tests.far_set import FarSet, span
from tests.test_elevated import SWATCHES, inside
from tools import catalog_river as catalog

GLASS_BOAT = "GV_GlassBoatFar_01"
SIGHT = "GV_SightseeingBoatFar_01"
CLIPPER = "GV_FastFerryFar_01"
FLAT = "GV_GlassRiverBusFar_01"
LANTERNS = "GV_LanternBoatFar_01"
ROW = "GV_LanternBoatsFar_01"
PIER = "GR_FerryPierFar_01"
STAIRS = "GR_RiverStairsFar_01"
MARINA = "GR_MarinaFar_01"
SHIP = "GV_ContainerShipFar_01"
LINER = "GV_CruiseShipFar_01"
TRAWLER = "GV_FishingBoatFar_01"
CRANE = "GB_ContainerCraneFar_01"
HALL = "GB_FishHallFar_01"
LIGHT = "GB_LighthouseFar_01"
WALL = "GR_BreakwaterFar_01"


class River(FarSet, unittest.TestCase):
    brief = "river-things.md"
    ids = tuple(catalog.RIVER)
    most = {GLASS_BOAT: 950, SIGHT: 1150, ROW: 1000, PIER: 1500, MARINA: 1120}
    limit = 850
    grow = 1 / 20
    off = {ROW: (0.05, 1.15), PIER: (0.05, 0.15), STAIRS: (0.05, 0.1)}

    def test_boats_fit_under_low_bridges(self):
        for aid, most in {GLASS_BOAT: 3.5, SIGHT: 5.1, FLAT: 4.0, LANTERNS: 3.5}.items():
            with self.subTest(aid):
                self.assertLess(span(self.tris[aid], 1)[1], most)

    def test_the_bow_is_at_the_front(self):
        """Within 1 m of the front end a boat is much narrower than within 1 m of its stern."""
        for aid in (GLASS_BOAT, SIGHT, CLIPPER, FLAT, LANTERNS):
            with self.subTest(aid):
                tris = self.tris[aid]
                stern, bow = span(tris, 2)
                wide = [max(abs(q[0]) for _, tri in tris for q in tri if abs(q[2] - end) < 1.0) for end in (bow, stern)]
                self.assertLess(wide[0], wide[1])

    def test_the_lamp_on_the_right_is_green(self):
        """Seen by who looks to the bow (+Z here), the right side is -X."""
        for aid in (GLASS_BOAT, SIGHT, CLIPPER, FLAT):
            with self.subTest(aid):
                self.assertLess(max(q[0] for q in self.at(aid, "glow_green")), 0.0)

    def test_the_pier_reaches_its_wall(self):
        """The covered bridge ends 7 m above the water at the back edge, one can walk up it, and boats have two gaps in the front rail."""
        tris = self.tris[PIER]
        floor = [q for q in self.at(PIER, "office_grey") if q[2] < -17.4]
        self.assertAlmostEqual(max(q[1] for q in floor), 7.0, delta=0.001)
        self.assertFalse(inside(tris, (-1.4, 1.35, 8.9), (1.4, 3.2, 10.5)))                  # nothing stands before the bridge
        for y, z in ((2.2, 5.0), (4.1, -4.0), (6.2, -13.0)):
            self.assertFalse(inside(tris, (-1.2, y + 0.3, z - 0.3), (1.2, y + 2.0, z + 0.3)))
        for side in (-1, 1):
            low, high = sorted((side * 6.0, side * 23.0))
            self.assertFalse(inside(tris, (low, 1.15, 17.0), (high, 4.0, 17.6)))

    def test_the_stairs_are_even_and_stained_by_the_tide(self):
        """28 steps of 25 cm; the dark stone ends 5 m up."""
        heights = {round(q[1], 2) for q in self.at(STAIRS, "bark", "rock")}
        self.assertEqual(heights, {round(0.25 * k, 2) for k in range(29)})
        self.assertAlmostEqual(max(q[1] for q in self.at(STAIRS, "bark")), 5.0, delta=0.001)
        self.assertAlmostEqual(min(q[1] for q in self.at(STAIRS, "rock")), 5.0, delta=0.001)

    def test_six_boats_lie_at_the_marina(self):
        """Six dark screens, three a side, and a clear way down the middle of the float."""
        screens = {(q[0] > 0, round(q[2] / 7.0 - 0.3)) for q in self.at(MARINA, "curtain_dark")}
        self.assertEqual(len(screens), 6)
        self.assertFalse(inside(self.tris[MARINA], (-0.5, 0.6, -12.0), (0.5, 2.5, 12.9)))


class Harbor(FarSet, unittest.TestCase):
    brief = "harbor-things.md"
    ids = tuple(catalog.HARBOR)
    most = {SHIP: 1900, LINER: 2300, WALL: 1200}
    limit = 900
    grow = 1 / 15
    off = {CRANE: (1.7, 14.1), HALL: (0.05, 1.05), LIGHT: (0.05, 0.95), WALL: (0.1, 0.4)}

    def test_the_crane_reaches_over_the_ship(self):
        """With the ship along the quay, 3 m before the crane's front rail, the beam and the container that hangs from it pass over every pile, and the beam reaches the far side."""
        piles = max(q[1] for _, tri in self.tris[SHIP] for q in tri if -55.0 < q[2] < 65.0)
        beam = [q for q in self.at(CRANE, "truck_blue") if q[2] > 20.0]
        self.assertLess(piles + 2.0, min(q[1] for q in self.at(CRANE, "rust")))
        self.assertLess(piles + 2.0, min(q[1] for q in beam))
        self.assertGreater(max(q[2] for q in beam) - 18.0, span(self.tris[SHIP], 0)[1] * 2)

    def test_the_trolley_can_run_to_the_quay(self):
        """Nothing of the crane is in the way of the trolley, its cab and a container from where they hang now to the back legs."""
        self.assertFalse(inside(self.tris[CRANE], (-6.2, 24.8, -14.5), (6.2, 37.9, 29.2)))

    def test_no_deck_comes_out_of_a_raked_bow(self):
        """The front edge of the deck is behind the stem at its height."""
        for aid, side, deck in ((LINER, "enamel_white", "crust"), (SHIP, "navy", "office_dark"), (TRAWLER, "truck_blue", "crust")):
            with self.subTest(aid):
                bow = span(self.tris[aid], 2)[1]
                stem = [q for q in self.at(aid, side) if abs(q[0]) < 0.6 and q[2] > 0.85 * bow]
                low, high = min(stem, key=lambda q: (q[1], -q[2])), max(stem, key=lambda q: (q[1], q[2]))
                edge = [q for q in self.at(aid, deck) if q[2] > 0.95 * bow]
                self.assertTrue(edge)
                for q in edge:
                    self.assertLess(q[2], low[2] + (high[2] - low[2]) * (q[1] - low[1]) / (high[1] - low[1]))

    def test_doors_and_windows_lie_on_the_lighthouse(self):
        """The wall leans, and so do they, a few cm before it."""
        for q in self.at(LIGHT, "office_dark", "curtain_dark"):
            if q[1] < 18.0:
                wall = (3.7 - 1.5 * (q[1] - 1.5) / 19.5) * math.cos(math.pi / 12)
                self.assertLess(min(abs(abs(q[2]) - wall - 0.05), abs(abs(q[2]) - wall + 0.1)), 0.002)

    def test_the_containers_have_their_size(self):
        """Every pile on the ship and in the yard is 12.19 m long and as high as whole containers of 2.59 m; the first bay stands higher, on the rising deck."""
        hues = [SWATCHES.index(name) for name in ("rust", "siding_blue", "tractor_green", "basket_orange", "fabric_grey", "trailer_teal", "cream")]
        for aid, foot, axis in ((SHIP, 9.0, 2), ("GR_ContainerYardFar_01", 0.0, 0)):
            with self.subTest(aid):
                tris = [tri for swatch, tri in self.tris[aid] if swatch in hues]
                for tri in tris:
                    long = max(q[axis] for q in tri) - min(q[axis] for q in tri)
                    self.assertTrue(long < 0.001 or abs(long - 12.19) < 0.01)
                    base = 10.0 if aid == SHIP and min(q[2] for q in tri) > 50.5 else foot
                    for q in tri:
                        self.assertLess(abs((q[1] - base + 1.0) % 2.59 - 1.0), 0.11)

    def test_containers_side_by_side_differ(self):
        """In the yard no container has the colour of the one on top of it or beside it."""
        seen = {}
        for swatch, tri in self.tris["GR_ContainerYardFar_01"]:
            if max(q[0] for q in tri) - min(q[0] for q in tri) < 0.001:                         # an end of a container
                at = [(max(q[i] for q in tri) + min(q[i] for q in tri)) / 2 for i in (0, 1, 2)]
                seen[at[0] > 0, round((at[2] + 6.5) / 2.6), round(at[1] / 2.59 - 0.5)] = swatch
        self.assertGreater(len(seen), 24)
        for (half, row, tier), swatch in seen.items():
            for other in ((half, row + 1, tier), (half, row, tier + 1)):
                self.assertNotEqual(swatch, seen.get(other))

    def test_the_lanterns_are_clear(self):
        """A lamp inside a room of glass can be seen: its glass is one of the clear swatches."""
        for aid in (LIGHT, "GB_HarborLightFar_01"):
            self.assertTrue(self.at(aid, "clear_glass"))
            self.assertFalse(self.at(aid, "glass"))

    def test_lamps_burn_where_ships_look_for_them(self):
        for aid, name, least in ((LIGHT, "glow_warm", 21.5), ("GB_HarborLightFar_01", "glow_white", 5.9), ("GR_BuoyFar_01", "glow_red", 3.45)):
            with self.subTest(aid):
                self.assertGreater(min(q[1] for q in self.at(aid, name)), least)

    def test_the_trawler_can_haul_its_net(self):
        """Between the drum and the stern nothing stands in the middle of the deck."""
        self.assertFalse(inside(self.tris[TRAWLER], (-0.9, 1.5, -9.4), (0.9, 5.1, -6.4)))


if __name__ == "__main__":
    unittest.main()
