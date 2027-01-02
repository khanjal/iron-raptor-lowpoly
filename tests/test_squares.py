"""Far pieces for street music, squares and river banks (docs/assets/briefs/street-music.md, city-squares.md): what every far set keeps to (tests/far_set.py),
instruments a standing or sitting person can play, and room to walk, wait and board."""

import unittest
from math import hypot

from tests.far_set import FarSet, span
from tests.test_elevated import SWATCHES, inside
from tools import catalog_squares as catalog

KIT = "GR_BuskerDrumKitFar_01"
STANDING = "GR_BuskerStandUpDrumsFar_01"
KEYS = "GR_BuskerKeyboardFar_01"
MIC = "GR_BuskerMicrophoneFar_01"
CASE = "GR_BuskerGuitarCaseFar_01"
AMP = "GR_BuskerAmplifierFar_01"
BASS = "GR_BuskerDoubleBassFar_01"
TAXI = "GR_TaxiStandFar_01"
CLOCK = "GR_SquareClockFar_01"
JETS = "GR_JetFountainFar_01"
RIDER = "GR_RiderStatueFar_01"
PIER = "GR_WaterBusPierFar_01"
PIERS = {PIER: 6.0, "GR_WaterBusPierFar_02": 7.0, "GR_WaterBusPierFar_03": 4.5}       # how high their quay is
STALL = "GR_BookStallFar_01"
BOAT = "GV_HouseboatFar_01"
WHITE, BLACK = "enamel_white", "black"


class StreetMusic(FarSet, unittest.TestCase):
    brief = "street-music.md"
    ids = tuple(catalog.PLAYED)
    most = {KIT: 1200}
    limit = 600
    off = {KIT: (0.1, 0.35), STANDING: (0.1, 0.1), MIC: (0.15, 0.1), CASE: (0.05, 0.12), AMP: (0.11, 0.1)}
    mark = 0.01

    def test_they_are_at_the_height_of_hands(self):
        """Keys and the drums for someone who stands at 0.9 to 1 m, the kit's snare drum where one sits, the microphone at a mouth."""
        keys = [q[1] for q in self.at(KEYS, WHITE)]
        self.assertTrue(0.9 < min(keys) and max(keys) < 1.0)
        skins = [q[1] for q in self.at(STANDING, "paper")]
        self.assertTrue(0.88 < min(skins) and max(skins) < 0.95)
        snare = [q[1] for q in self.at(KIT, WHITE)]
        self.assertAlmostEqual(max(snare), 0.61, delta=0.04)
        self.assertTrue(1.5 < span(self.tris[MIC], 1)[1] < 1.65)

    def test_the_player_is_behind(self):
        """The keys, the stool and the head of the microphone are on the far side, the lining of the open lid faces the listeners."""
        self.assertLess(max(q[2] for q in self.at(KEYS, WHITE)), 0.001)
        self.assertLess(min(q[2] for q in self.at(MIC, "metal_galv") if q[1] > 1.5), -0.2)
        self.assertLess(min(q[2] for q in self.at(KIT, BLACK)), -0.8)
        lid = [q[2] for q in self.at(CASE, "cloth_red") if q[1] > 0.2]
        black = [q[2] for q in self.at(CASE, BLACK) if q[1] > 0.3]
        self.assertGreater(max(lid), max(black) - 0.002)

    def test_the_keyboard_has_black_keys_in_twos_and_threes(self):
        spots = sorted(sum(q[0] for q in tri) / 3 for swatch, tri in self.tris[KEYS] if swatch == SWATCHES.index(BLACK) and all(0.934 < q[1] < 0.9365 for q in tri))
        steps = [b - a for a, b in zip(spots, spots[1:]) if b - a > 0.01]      # the two triangles of a key are closer together
        self.assertEqual((len(steps) + 1, sum(step > 0.033 for step in steps)), (25, 9))          # 61 keys from C to C: five octaves of two groups

    def test_the_kit_is_for_a_right_handed_player(self):
        """Who looks to the front has the hi-hat on the left and the floor tom and the higher cymbal on the right, which is -x seen from the front."""
        snare = [q[0] for q in self.at(KIT, WHITE)]
        self.assertGreater(min(snare), 0.1)
        brass = self.at(KIT, "gold")
        self.assertGreater(min(q[0] for q in brass if q[1] < 1.0), 0.4)
        self.assertLess(max(q[0] for q in brass if q[1] > 1.0), -0.3)

    def test_the_amplifier_leans_on_its_stand(self):
        """The stand's two uprights reach the back of the case: their tops are within 2 cm of it."""
        top = max(self.at(AMP, "metal_galv"), key=lambda q: (q[2] < -0.05, q[1]))
        case = sorted({(round(q[2], 4), round(q[1], 4)) for q in self.at(AMP, BLACK) if abs(q[0]) > 0.255 and q[1] > 0.05})
        (z1, y1), (z0, y0) = case[:2]                                          # the two edges of its back
        self.assertLess(abs(top[2] - (z0 + (z1 - z0) * (top[1] - y0) / (y1 - y0))), 0.025)

    def test_the_double_bass_has_its_full_string(self):
        """1.035 m from the bridge to the end of the fingerboard."""
        bridge = max(q[1] for q in self.at(BASS, "wood_light"))
        self.assertAlmostEqual(max(q[1] for q in self.at(BASS, BLACK)) - bridge, 1.035, delta=0.02)


class Squares(FarSet, unittest.TestCase):
    brief = "city-squares.md"
    ids = tuple(catalog.SET)
    most = {JETS: 1700, CLOCK: 1600, "GR_FlowerRoundFar_01": 1550, "GR_BowlFountainFar_01": 1100, **dict.fromkeys(PIERS, 1950), BOAT: 1200}
    off = {TAXI: (0.1, 0.3), **dict.fromkeys(PIERS, (0.05, 0.1)), STALL: (0.05, 0.3)}
    low = {STALL: -0.256}

    def test_people_get_through(self):
        """Under the taxi stand's roof, to the river side where the boats stop, along the walkway and off its landing to the quay, before the ticket window, on the houseboat's deck."""
        ways = {TAXI: ((-5.9, 0.1, 0.05), (5.5, 2.3, 1.4)), PIER: ((-3.9, 0.75, 2.6), (3.9, 2.9, 4.1)), BOAT: ((-2.1, 1.4, 8.9), (2.1, 3.0, 10.8))}
        for aid, (low, high) in ways.items():
            with self.subTest(aid):
                self.assertFalse(inside(self.tris[aid], low, high))
        self.assertFalse(inside(self.tris[BOAT], (1.57, 1.4, -9.5), (2.1, 3.2, -8.8)))       # before a door of the wheelhouse
        for low, high in (((11.5, 6.05, -4.1), (14.8, 8.0, -2.6)), ((7.0, 0.75, 1.7), (9.2, 2.6, 3.6)), ((-12.4, 1.0, -3.7), (-12.3, 2.8, -2.2))):
            with self.subTest(low):
                self.assertFalse(inside(self.tris[PIER], low, high))

    def test_the_piers_end_at_their_quay(self):
        """The landing is as high over the water as the quay and reaches the back edge, where the quay wall is; nothing stands behind it."""
        for aid, quay in PIERS.items():
            with self.subTest(aid):
                self.assertAlmostEqual(span(self.tris[aid], 2)[0], -4.0, delta=0.001)
                self.assertAlmostEqual(max(q[1] for _, tri in self.tris[aid] for q in tri if q[2] < -3.99), quay, delta=0.001)

    def test_the_book_stall_keeps_to_the_rules_for_such_boxes(self):
        """At most 2 m long, 0.75 m deep, 0.35 m high on the side of the street and 0.6 m on the side of the river; and the open lid is as long as the box, so that it can close."""
        box = [q for q in self.at(STALL, "pine") if -0.02 < q[1] <= 0.601 and abs(q[0]) < 1.001]
        for axis, want in ((0, 2.0), (2, 0.75)):
            self.assertAlmostEqual(max(q[axis] for q in box) - min(q[axis] for q in box), want, delta=0.01)
        self.assertAlmostEqual(max(q[1] for q in box if q[2] > 0.49), 0.35, delta=0.01)
        self.assertAlmostEqual(max(q[1] for q in box if q[2] < -0.24), 0.6, delta=0.01)
        lid = [q for q in self.at(STALL, "pine") if q[1] > 0.7]
        self.assertAlmostEqual(max(hypot(q[2] + 0.25, q[1] - 0.58) for q in lid), hypot(0.77, 0.24), delta=0.03)

    def test_the_pier_has_a_railing_along_its_back(self):
        """Posts at most 3.8 m apart from the right end to the platform where the walkway starts, and across to the walkway."""
        posts = sorted({round(q[0], 1) for q in self.at(PIER, "metal_dark") if abs(q[2] + 1.3) < 0.04 and 1.7 < q[1] < 1.76})
        self.assertTrue(posts[0] < -11.9 and posts[-1] > 14.7)
        self.assertLess(max(b - a for a, b in zip(posts, posts[1:]) if a > -12.2), 3.85)
        self.assertTrue(any(abs(q[0] + 12.05) < 0.05 and abs(q[2] + 2.15) < 0.05 and q[1] > 1.7 for q in self.at(PIER, "metal_dark")))

    def test_all_four_clocks_say_the_same(self):
        """Each face has as much black, in the same places, seen from its own side."""
        def side(turn):
            spots = []
            for swatch, tri in self.tris[CLOCK]:
                if swatch == SWATCHES.index(BLACK):
                    x, y, z = (sum(q[i] for q in tri) / 3 for i in range(3))
                    along, out = ((x, z), (-z, x), (-x, -z), (z, -x))[turn]
                    if out > 0.44:
                        spots.append((round(along, 2), round(y, 2)))
            return sorted(spots)
        first = side(0)
        self.assertGreater(len(first), 20)
        self.assertTrue(any(hypot(x - 0.15, y - 3.58) < 0.03 for x, y in first))          # the long hand at ten past: 60 degrees to the right
        for turn in (1, 2, 3):
            other = side(turn)
            self.assertEqual(len(first), len(other))
            for a, b in zip(first, other):
                self.assertLess(hypot(a[0] - b[0], a[1] - b[1]), 0.025)

    def test_the_rider_is_over_life_size_on_a_block_of_stone(self):
        bronze = [q for q in self.at(RIDER, "fabric_brown") if q[1] > 3.25]
        self.assertTrue(3.2 < max(q[1] for q in bronze) - 3.3 < 3.6)
        self.assertLess(max(abs(q[2]) for q in bronze), 2.35)
        self.assertGreater(max(q[2] for q in bronze if q[1] > 5.0), 1.5)         # the horse's head is to the front


if __name__ == "__main__":
    unittest.main()
