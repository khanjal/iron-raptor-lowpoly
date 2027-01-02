"""Street pieces and towers of Paris, London and Tokyo (docs/assets/briefs/streets-abroad.md): the sizes of the brief, light, facing the right way, the
buses' doors on the side their city gets on from, and no holes, flicker or loose parts."""

import json
import re
import unittest
from collections import Counter
from math import pi

from tests import touching
from tests.glbflicker import flicker
from tests.shellview import holes
from tests.test_elevated import GLASS, MODELS, ROOT, SWATCHES, VIEWS, inside
from tests.test_flush_marks import triangles
from tools import catalog_abroad as catalog

BRIEF = ROOT / "docs/assets/briefs/streets-abroad.md"
ROW = re.compile(r"^\| (\w+_01) \| ([\d.]+) x ([\d.]+) x ([\d.]+) \| ([\d,]+) \|", re.M)
STREET_MOST, TOWER_MOST = 500, 2500
PARIS_BUS, LONDON_BUS = "GV_ParisBusFar_01", "GV_DoubleDeckerFar_01"
CLOCK, MACHINES, KIOSK, BOX = "GB_GothicClockTower_01", "GR_VendingMachinesFar_01", "GR_NewsKioskFar_01", "RS_PhoneBoxRedFar_01"
GLAZED = {PARIS_BUS, LONDON_BUS, CLOCK, "GB_RedLatticeTower_01"}
LAMP, REAR, BRIGHT = (SWATCHES.index(name) for name in ("glow_warm", "glow_red", "glow_white"))
OFF = {KIOSK: 0.2, "GR_UtilityPoleFar_01": 0.7}                       # m: a counter and a lamp's arm reach out at the front
BACKS, MARK = 0.0015, 0.03
CLOSE = {"GB_IronTower_01": 0.1, "GB_RedLatticeTower_01": 0.1, CLOCK: 0.2}     # m: surfaces no further apart touch, on a tower a hundred metres high


def span(tris, axis):
    values = [q[axis] for _, tri in tris for q in tri]
    return min(values), max(values)


class StreetsAbroad(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        doc = json.loads((ROOT / "site/manifest.json").read_text(encoding="utf-8"))
        cls.assets = {a["id"]: a for a in doc["assets"] if a["id"] in catalog.ASSETS_ABROAD}
        cls.tris = {aid: triangles(MODELS / f"{aid}.glb") for aid in cls.assets}

    def each(self, check, ids=None):
        for aid in ids or self.tris:
            with self.subTest(aid):
                check(aid, self.tris[aid])

    def test_the_brief_lists_them_all_with_their_sizes(self):
        rows = {aid: (*map(float, size), int(count.replace(",", ""))) for aid, *size, count in ROW.findall(BRIEF.read_text(encoding="utf-8"))}
        self.assertEqual(set(rows), set(catalog.ASSETS_ABROAD))
        self.assertEqual(set(self.assets), set(catalog.ASSETS_ABROAD))

        def check(aid, tris):
            *size, count = rows[aid]
            for axis, want in enumerate(size):
                low, high = span(tris, axis)
                self.assertAlmostEqual(high - low, want, delta=0.01)
            self.assertEqual((len(tris), self.assets[aid]["triangles"]), (count, count))
        self.each(check)

    def test_they_are_light_and_stand_on_the_ground_round_the_origin(self):
        def check(aid, tris):
            self.assertLessEqual(len(tris), TOWER_MOST if aid in catalog.TOWERS else STREET_MOST)
            self.assertAlmostEqual(span(tris, 1)[0], 0.0, delta=0.002)
            for axis in (0, 2):
                low, high = span(tris, axis)
                self.assertLess(abs(low + high) / 2, OFF.get(aid, 0.05))
        self.each(check)

    def test_vehicles_look_the_right_way(self):
        """Head lamps are at the front (+Z), red ones at the back."""
        def check(_, tris):
            front = [tri for swatch, tri in tris if swatch == LAMP and all(y < 1.4 for _, y, _ in tri)]
            back = [tri for swatch, tri in tris if swatch == REAR]
            self.assertTrue(front and back)
            self.assertGreater(min(z for tri in front for *_, z in tri), 1.5)
            self.assertLess(max(z for tri in back for *_, z in tri), -1.5)
        self.each(check, [aid for aid in self.tris if aid.startswith("GV_")])

    def test_buses_open_on_the_side_of_their_city(self):
        """A door is glass down to the step, wide enough for two people side by side: on the right (-X) in Paris, on the left in London."""
        def doors(aid, side):
            low = [tri for swatch, tri in self.tris[aid] if swatch == GLASS and min(y for _, y, _ in tri) < 0.45 and all(side * x > 1.2 for x, *_ in tri)]
            return sum(max(z for *_, z in tri) - min(z for *_, z in tri) for tri in low) / 2
        for aid, side in ((PARIS_BUS, -1), (LONDON_BUS, 1)):
            with self.subTest(aid):
                self.assertGreater(doors(aid, side), 2.0)
                self.assertEqual(doors(aid, -side), 0)

    def test_people_can_use_them(self):
        """The kiosk's counter is at a hand's height and open above, the phone box has its glass in front and its back closed, and the machines'
        lit window and slot are in front."""
        kiosk = self.tris[KIOSK]
        self.assertAlmostEqual(max(y for _, y, _ in inside(kiosk, (-1.0, 0.85, 1.2), (1.0, 1.02, 1.3))), 1.0, delta=0.03)
        self.assertFalse(inside(kiosk, (-1.0, 1.1, 0.55), (1.0, 2.15, 1.25)))
        for aid, swatch, wall in ((BOX, "screen", 0.44), (MACHINES, "glow_white", 0.365), (MACHINES, "black", 0.365)):
            sheets = {round(tri[0][2], 3) for paint, tri in self.tris[aid] if paint == SWATCHES.index(swatch) and len({round(z, 3) for *_, z in tri}) == 1}
            self.assertIn(wall, sheets, f"{aid}: {swatch}")
            self.assertNotIn(-wall, sheets, f"{aid}: {swatch}")

    def test_a_dial_on_every_side_of_the_clock_tower(self):
        dials = [tri for swatch, tri in self.tris[CLOCK] if swatch == BRIGHT]
        for axis, side in ((0, -1), (0, 1), (2, -1), (2, 1)):
            face = [q for tri in dials if all(side * p[axis] > 6.5 for p in tri) for q in tri]
            self.assertAlmostEqual(max(y for _, y, _ in face) - min(y for _, y, _ in face), 6.9, delta=0.2)

    def test_panes_are_rectangles(self):
        """Each alone: no edge of one is an edge of another, so that an engine can light them one by one."""
        def check(aid, tris):
            glass = [tri for swatch, tri in tris if swatch == GLASS]
            self.assertEqual(bool(glass), aid in GLAZED)
            sides = Counter(frozenset(tuple(round(c, 3) for c in tri[k - j]) for j in (0, 1)) for tri in glass for k in range(3))
            self.assertEqual(sum(n == 2 for n in sides.values()) * 2, len(glass))
            for one, two in zip(glass[::2], glass[1::2]):
                corners = {tuple(round(c, 3) for c in p) for tri in (one, two) for p in tri}
                self.assertEqual((len(corners), len({y for _, y, _ in corners}), len({(x, z) for x, _, z in corners})), (4, 2, 2))
        self.each(check)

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
        def check(aid, tris):
            scale = touching.TOL / CLOSE.get(aid, touching.TOL)
            pieces = touching.split("", [tuple((x * scale, -z * scale, y * scale) for x, y, z in tri) for _, tri in tris])
            self.assertFalse([pieces[i].box for i in touching.loose(pieces, touching.FLOOR)])
        self.each(check)


if __name__ == "__main__":
    unittest.main()
