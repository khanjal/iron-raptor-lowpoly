"""Far pieces for a parade, a film crew, a festival, a race and fireworks (docs/assets/briefs/street-events.md): the sizes of the brief, light,
standing where they should, and no holes, flicker or loose parts."""

import json
import re
import unittest
from math import pi

from tests import touching
from tests.glbflicker import flicker
from tests.shellview import holes
from tests.test_elevated import MODELS, ROOT, SWATCHES, VIEWS, clipped, inside
from tests.test_flush_marks import triangles
from tools import catalog_events as catalog

BRIEF = ROOT / "docs/assets/briefs/street-events.md"
ROW = re.compile(r"^\| (\w+_01) \| ([\d.]+) x ([\d.]+) x ([\d.]+) \| ([\d,]+) \|", re.M)
MOST, BACKS, MARK = 700, 0.0015, 0.03
OFF = {"GV_FilmTruckFar_01": 1.0, "GR_StreetStageFar_01": 0.7, "GR_CameraCraneFar_01": 1.1, "GR_RaceArchFar_01": 0.4,
       "GR_FilmLightFar_01": 0.3, "GR_FilmScreenFar_01": 0.2, "GR_ParadeWhaleFar_01": 0.6}      # m: a tail lift, steps, an arm or a tail reaches out at one end
BARGE, WHALE, ARCH = "GV_FireworksBargeFar_01", "GR_ParadeWhaleFar_01", "GR_RaceArchFar_01"


def span(tris, axis):
    values = [q[axis] for _, tri in tris for q in tri]
    return min(values), max(values)


class StreetEvents(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        doc = json.loads((ROOT / "site/manifest.json").read_text(encoding="utf-8"))
        cls.assets = {a["id"]: a for a in doc["assets"] if a["id"] in catalog.ASSETS_EVENTS}
        cls.tris = {aid: triangles(MODELS / f"{aid}.glb") for aid in cls.assets}

    def each(self, check):
        for aid, tris in self.tris.items():
            with self.subTest(aid):
                check(aid, tris)

    def test_the_brief_lists_them_all_with_their_sizes(self):
        rows = {aid: (*map(float, size), int(count.replace(",", ""))) for aid, *size, count in ROW.findall(BRIEF.read_text(encoding="utf-8"))}
        self.assertEqual(set(rows), set(catalog.ASSETS_EVENTS))
        self.assertEqual(set(self.assets), set(catalog.ASSETS_EVENTS))

        def check(aid, tris):
            *size, count = rows[aid]
            for axis, want in enumerate(size):
                low, high = span(tris, axis)
                self.assertAlmostEqual(high - low, want, delta=0.01)
            self.assertEqual((len(tris), self.assets[aid]["triangles"]), (count, count))
        self.each(check)

    def test_they_are_light_and_stand_on_the_ground_round_the_origin(self):
        def check(aid, tris):
            self.assertLessEqual(len(tris), MOST)
            self.assertAlmostEqual(span(tris, 1)[0], 0.0, delta=0.002)
            for axis in (0, 2):
                low, high = span(tris, axis)
                self.assertLess(abs(low + high) / 2, OFF.get(aid, 0.05) if axis == 2 else 0.05)
        self.each(check)

    def test_traffic_and_runners_pass_under(self):
        """Nothing hangs lower than 4.2 m over the middle of a street with lights, than 3.6 m in the arch but its mats, and the whale is over 6 m up."""
        for aid, low, high in (("GR_FestivalLightsFar_01", (-6.0, 0.05, -1.0), (6.0, 4.2, 1.0)), (ARCH, (-3.4, 0.05, -1.0), (3.4, 3.6, 1.0))):
            with self.subTest(aid):
                self.assertFalse(inside(self.tris[aid], low, high))
        whale = [q for swatch, tri in self.tris[WHALE] if swatch == SWATCHES.index("label_white") for q in tri]
        self.assertGreater(min(y for _, y, _ in whale), 6.0)

    def test_the_lines_reach_into_the_whale(self):
        """Above and below the upper end of every line there is balloon."""
        skin = [tri for swatch, tri in self.tris[WHALE] if swatch in (SWATCHES.index("truck_blue"), SWATCHES.index("label_white"))]
        ends = {tuple(round(c, 1) for c in q) for swatch, tri in self.tris[WHALE] if swatch == SWATCHES.index("office_grey") for q in tri if q[1] > 6}
        self.assertGreaterEqual(len(ends), 10)
        for x, y, z in ends:
            with self.subTest((x, y, z)):
                heights = [q[1] for tri in skin for q in clipped(tri, (x - 0.15, 0.0, z - 0.15), (x + 0.15, 20.0, z + 0.15))]
                self.assertTrue(min(heights) < y < max(heights))

    def test_the_whale_is_the_same_on_both_sides(self):
        for name in ("label_white", "truck_blue"):
            at = [q for swatch, tri in self.tris[WHALE] if swatch == SWATCHES.index(name) for q in tri]
            for axis in (1, 2):
                for pick in (min, max):
                    left, right = (pick(q[axis] for q in at if side * q[0] > 0.2) for side in (-1, 1))
                    self.assertAlmostEqual(left, right, delta=0.01, msg=name)

    def test_the_tail_lift_meets_the_truck(self):
        """The cart on it rolls into the box when it is up: no gap of more than 5 cm behind the sill at y = 3.74 (-Z in the GLB)."""
        lift = inside(self.tris["GV_FilmTruckFar_01"], (-0.9, -0.01, -6.0), (0.9, 0.08, -3.3))
        self.assertLess(-3.74 - max(z for *_, z in lift), 0.05)

    def test_the_barge_carries_the_lamps_of_a_boat(self):
        """Green on its right (-X with the bow to +Z), red on its left."""
        for name, side in (("glow_green", -1), ("label_red", 1)):
            at = [q for swatch, tri in self.tris[BARGE] if swatch == SWATCHES.index(name) for q in tri if q[2] > 14 and q[1] > 1.7]
            self.assertTrue(at and all(side * x > 4 for x, *_ in at), name)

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
