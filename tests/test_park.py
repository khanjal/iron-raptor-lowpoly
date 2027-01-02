"""Far pieces of a city park (docs/assets/briefs/park.md): the sizes of the brief, light, a way in and room to play, a carousel that turns free of
everything, and no holes, flicker or loose parts."""

import json
import re
import unittest
from math import atan2, hypot, pi

from tests import touching
from tests.glbflicker import flicker
from tests.shellview import holes
from tests.test_elevated import MODELS, ROOT, SWATCHES, VIEWS, inside
from tests.test_flush_marks import triangles
from tools import catalog_park as catalog

BANDSTAND = "GR_BandstandFar_01"
TENNIS = "GR_TennisCourtFar_01"
DOGS = "GR_DogRunFar_01"
LANDING = "GR_BoatLandingFar_01"
GATE = "GR_ParkGateFar_01"
CHESS = "GR_ChessTablesFar_01"                # its boards have 64 squares each
WHITE = "enamel_white"
SWINGS = "GR_SwingSetFar_01"
BRIEF = ROOT / "docs/assets/briefs/park.md"
CAROUSEL = "GR_CarouselFar_01"
HALL = "GR_CarouselHallFar_01"
COURT = "GR_BasketballCourtFar_01"
ROW = re.compile(r"^\| (\w+_01) \| ([\d.]+) x ([\d.]+) x ([\d.]+) \| ([\d,]+) \|", re.M)
MOST = {CAROUSEL: 1700, HALL: 3100, COURT: 1800, TENNIS: 1200, DOGS: 1250, BANDSTAND: 1100, CHESS: 950,
        "GR_ParkFountainFar_01": 1000}      # what has many thin parts
BACKS, MARK = 0.0015, 0.03
OFF = {LANDING: 0.06, GATE: 1.1, BANDSTAND: 0.8, "GR_BoatPondFar_01": 0.7, "NT_BareTreeFar_01": 0.6, "NT_MapleAutumnFar_01": 0.3, "NT_CherryBlossomFar_01": 0.3,
       "NT_GinkgoFar_01": 0.3, "NT_WillowFar_01": 0.3, "NT_PoplarFar_01": 0.3}     # m: steps, leaves of a gate or benches at one end; a crown that is not even


def span(tris, axis):
    values = [q[axis] for _, tri in tris for q in tri]
    return min(values), max(values)


class Park(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        doc = json.loads((ROOT / "site/manifest.json").read_text(encoding="utf-8"))
        cls.assets = {a["id"]: a for a in doc["assets"] if a["id"] in catalog.ASSETS_PARK}
        cls.tris = {aid: triangles(MODELS / f"{aid}.glb") for aid in cls.assets}

    def each(self, check):
        for aid, tris in self.tris.items():
            with self.subTest(aid):
                check(aid, tris)

    def test_the_brief_lists_them_all_with_their_sizes(self):
        rows = {aid: (*map(float, size), int(count.replace(",", ""))) for aid, *size, count in ROW.findall(BRIEF.read_text(encoding="utf-8"))}
        self.assertEqual(set(rows), set(catalog.ASSETS_PARK))
        self.assertEqual(set(self.assets), set(catalog.ASSETS_PARK))

        def check(aid, tris):
            *size, count = rows[aid]
            for axis, want in enumerate(size):
                low, high = span(tris, axis)
                self.assertAlmostEqual(high - low, want, delta=0.01)
            self.assertEqual((len(tris), self.assets[aid]["triangles"]), (count, count))
        self.each(check)

    def test_they_are_light_and_stand_on_the_ground_round_the_origin(self):
        def check(aid, tris):
            self.assertLessEqual(len(tris), MOST.get(aid, 900))
            self.assertAlmostEqual(span(tris, 1)[0], 0.0, delta=0.002)
            for axis in (0, 2):
                low, high = span(tris, axis)
                uneven = axis == 2 or aid.startswith("NT_")
                self.assertLess(abs(low + high) / 2, OFF.get(aid, 0.05) if uneven else 0.05)
        self.each(check)

    def test_people_and_boats_get_in(self):
        """Nothing stands in the ways in: to the courts, through both gates of the dog run, between the piers, up to the bandstand and along the jetty."""
        ways = {COURT: ((8.0, 0.1, -0.9), (8.7, 2.1, 0.3)), TENNIS: ((8.5, 0.1, -0.9), (9.2, 2.1, 0.3)),
                DOGS: ((-4.75, 0.1, 3.0), (-3.75, 2.0, 6.2)), GATE: ((-1.9, 0.0, -3.0), (1.9, 3.0, 1.0)),
                BANDSTAND: ((-1.1, 0.95, 2.0), (1.1, 3.9, 5.5)), HALL: ((-4.9, 0.12, 5.6), (4.9, 7.4, 12.0)), LANDING: ((-0.9, 0.6, -5.1), (0.9, 2.6, 5.1))}
        for aid, (low, high) in ways.items():
            with self.subTest(aid):
                self.assertFalse(inside(self.tris[aid], low, high))

    def test_the_slide_and_the_swings_have_room(self):
        """To the edge of the mat, 1.6 m in front of the slide and 4 m before and behind the swings between their frames, nothing is higher than the mat."""
        for aid, low, high in (("GR_PlayTowerFar_01", (-2.5, 0.06, 3.6), (-1.3, 2.5, 5.2)), (SWINGS, (-2.9, 0.06, 0.3), (-0.4, 2.3, 4.4)),
                               (SWINGS, (-2.9, 0.06, -4.4), (-0.4, 2.3, -0.3)),
                               (SWINGS, (0.4, 0.06, 0.3), (2.9, 2.3, 4.4)), (SWINGS, (0.4, 0.06, -4.4), (2.9, 2.3, -0.3))):
            with self.subTest((aid, low)):
                self.assertFalse(inside(self.tris[aid], low, high))

    def test_the_rings_hang_at_their_height(self):
        """3.05 m over the court, whose floor is 5 cm up, 1.57 m inside the end line, at both ends."""
        for side in (-1, 1):
            ring = [q for swatch, tri in self.tris[COURT] if swatch == SWATCHES.index("food_orange") for q in tri if side * q[2] < 12.66 and side * q[2] > 0]
            self.assertTrue(ring)
            self.assertAlmostEqual(max(q[1] for q in ring), 3.1, delta=0.03)
            self.assertAlmostEqual((min(q[2] for q in ring) + max(q[2] for q in ring)) / 2, side * 12.42, delta=0.05)

    def test_both_ends_of_the_courts_are_alike(self):
        """Every color of the ground reaches as far to one end as to the other, and as far to the left as to the right."""
        for aid, names in ((COURT, ("cloth_red", "truck_blue", WHITE)), (TENNIS, ("tractor_green", WHITE))):
            for name in names:
                at = [q for swatch, tri in self.tris[aid] if swatch == SWATCHES.index(name) for q in tri if all(abs(r[1] - 0.05) < 0.001 for r in tri)]
                for axis in (0, 2):
                    with self.subTest((aid, name, axis)):
                        self.assertAlmostEqual(min(q[axis] for q in at), -max(q[axis] for q in at), delta=0.01)

    def at(self, aid, *names):
        """The corners of everything in these colors."""
        wanted = {SWATCHES.index(name) for name in names}
        return [q for swatch, tri in self.tris[aid] if swatch in wanted for q in tri]

    def test_the_carousel_turns_about_its_middle(self):
        """Its roof is round about the middle, the step under it stays below the part, and the horses are clear of floor, roof, edge and drum."""
        part = self.assets[CAROUSEL]["parts"]["Platform"]
        self.assertEqual((part["kind"], part["limit"], part["axis"], part["pivot"][0], part["pivot"][2]), ("spin", 360.0, [0, 1, 0], 0, 0))
        roof = [hypot(x, z) for x, y, z in self.at(CAROUSEL, "glow_warm") if y > 4]
        self.assertLess(max(roof) - min(roof), 0.25)
        self.assertLess(max(y for _, y, _ in self.at(CAROUSEL, "stucco")), 0.18)
        for x, y, z in self.at(CAROUSEL, "brown_coat", "fur_grey", WHITE):
            self.assertTrue(0.47 < y < 3.6 and 1.6 < hypot(x, z) < 4.95, (x, y, z))

    def test_the_carousel_turns_free_in_its_hall(self):
        """The same part as the one in the open, under the roof and its lights and away from benches and glass."""
        self.assertFalse(inside(self.tris[HALL], (-4.9, 0.12, -12.0), (4.9, 7.4, -5.6)))     # open at the back as at the front
        self.assertEqual(self.assets[HALL]["parts"]["Platform"], self.assets[CAROUSEL]["parts"]["Platform"])
        still = {SWATCHES.index(name) for name in ("clear_glass", "office_grey", "pine")}
        self.assertFalse(inside([(k, tri) for k, tri in self.tris[HALL] if k in still], (-5.6, 0.5, -5.6), (5.6, 7.5, 5.6)))
        self.assertLess(max(q[1] for q in self.at(HALL, "gold")), min(q[1] for q in self.at(HALL, "glow_warm") if q[1] > 5.0) - 0.2)

    def test_benches_stand_up_and_face_what_there_is_to_see(self):
        """The seat is 0.4 m over the landing's deck, and the boards behind the backs at the courts are on the side of the fence."""
        seat = [q for q in self.at(LANDING, "crust") if -4.1 < q[0] < -2.3 and 0.9 < q[1] < 1.5]
        self.assertTrue(seat)
        for aid, x in ((COURT, -8.05), (TENNIS, -8.5)):
            with self.subTest(aid):
                back = [q[0] for q in self.at(aid, "crust") if q[1] > 0.6]
                self.assertTrue(back and max(back) < x)

    def test_the_dog_run_has_two_gates(self):
        """Two leaves longer than a meter stand inside the lock, from the outer and from the inner line."""
        rail = [q for q in self.at(DOGS, "black") if 1.2 < q[1]]
        for low, high, x in ((4.6, 6.1, -4.95), (3.7, 5.1, -3.55)):
            at = [z for a, _, z in rail if abs(a - x) < 0.12 and low < z < high]
            self.assertGreater(max(at) - min(at), 1.1)

    def test_the_park_gate_can_close(self):
        """Each open leaf is as long as half the way between the piers, give or take 5 cm."""
        leaf = [q[2] for q in self.at(GATE, "pine") if 1.9 < q[0] < 2.1]
        self.assertAlmostEqual(-min(leaf) - 0.55, 2.04, delta=0.05)

    def test_the_horses_look_the_way_they_turn(self):
        """Against the clock from above: the highest point of every outer horse, its head, is ahead of its middle."""
        coats = [(atan2(-z, x), y) for x, y, z in self.at(CAROUSEL, "brown_coat", "fur_grey", WHITE, "cream") if hypot(x, z) > 3.9 and 0.5 < y < 2.3]
        for k in range(8):
            middle = pi * (k + 0.5) / 4
            horse = [((a - middle + pi) % (2 * pi) - pi, y) for a, y in coats if abs((a - middle + pi) % (2 * pi) - pi) < 0.35]
            self.assertGreater(max(horse, key=lambda q: q[1])[0], 0.1, k)

    def test_a_chess_board_has_64_squares(self):
        black = [tri for swatch, tri in self.tris[CHESS] if swatch == SWATCHES.index("black")]
        area = sum(abs((b[0] - a[0]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[0] - a[0])) / 2 for a, b, c in black)
        self.assertEqual(len({tuple(round(sum(q[i] for q in tri) / 3 // 0.07) for i in (0, 2)) for tri in black}), 64)     # two boards with 32 dark ones each
        self.assertAlmostEqual(area, 64 * 0.07 ** 2, delta=0.001)

    def test_nothing_comes_through_the_boat(self):
        """The seats end inside the hull: at their place along the boat its rim is wider, by what it leans in down to their height."""
        rim = sorted({(round(z, 3), round(abs(x), 3)) for x, y, z in self.at("GV_RowboatFar_01", "truck_blue") if y > 0.45})
        outer = {}
        for z, x in rim:
            outer[z] = max(x, outer.get(z, 0.0))
        line = sorted(outer.items())
        for x, y, z in self.at("GV_RowboatFar_01", "straw"):
            (z0, x0), (z1, x1) = next(pair for pair in zip(line, line[1:]) if pair[0][0] <= z <= pair[1][0])
            wide = x0 + (x1 - x0) * (z - z0) / (z1 - z0)
            self.assertLess(abs(x), wide * (0.82 + 0.18 * (y - 0.08) / 0.38), (x, y, z))

    def test_no_backs_of_faces_show(self):
        def check(_, tris):
            solid = [tri for _, tri in tris]
            high = max(y for tri in solid for _, y, _ in tri)
            for turn, tilt in VIEWS:
                share, where = holes(solid, turn % (2 * pi), tilt, MARK * max(1.0, high / 12))
                self.assertLessEqual(share, BACKS, f"{turn:.1f} round, {tilt} up: {where}")
        self.each(check)

    def test_no_two_colours_lie_in_one_plane(self):
        self.each(lambda _, tris: self.assertFalse(flicker(tris)))

    def test_nothing_floats(self):
        def check(_, tris):
            pieces = touching.split("", [tuple((x, -z, y) for x, y, z in tri) for _, tri in tris])
            self.assertFalse([pieces[i].box for i in touching.loose(pieces, touching.FLOOR)])
        self.each(check)


if __name__ == "__main__":
    unittest.main()
