"""The buildings of a city street (docs/assets/briefs/city-buildings.md): as the brief lists them, light enough to stand in rows, every window its own
rectangle of one glass colour on an upright wall, no two colours in one plane, and nothing floating."""

import json
import re
import unittest
from itertools import combinations
from math import dist, hypot
from pathlib import Path

from tests import touching
from tests.glbflicker import flicker
from tests.shellview import hidden, holes
from tests.test_flush_marks import triangles
from tools import catalog_buildings as catalog
from tools import paints

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "site" / "models"
BRIEF = ROOT / "docs/assets/briefs/city-buildings.md"
ROW = re.compile(r"^\| (GB_\w+) \| [^|]+ \| ([\d.]+) x ([\d.]+) x ([\d.]+) \| ([\d,]+) \| (\w+) \|", re.M)
SWATCHES = [name for name, _ in paints.palette_entries()]
GLASS = SWATCHES.index(catalog.GLASS)
FAR = ("city", "new-york", "san-francisco", "chicago", "tokyo", "london", "paris")        # seen from across a street or further
MOST_FAR, MOST_NEAR = 3500, 5000
NEAR = {"GB_HaussmannCorner_01", "GB_RedCourtBlock_01",                        # has café tables in front of it; stands across a narrow street
        "GB_RoundTower_01", "GB_BundledTower_01", "GB_ClockTowerOffice_01", "GB_ColumnDomeCathedral_01", "GB_RiverWheel_01",
        "GB_PaleLatticeTower_01", "GB_ClockLoft_01"}     # one of each in a skyline, and very tall
LEANS = {"GB_LondonGlassTower_01": 0.12, "GB_BracedTower_01": 0.06,
         "GB_RoundTaper_01": 0.17, "GB_TwelveSideTower_01": 0.14}                                                # how far, as the height of the wall's normal: 7, 3 and 10 degrees
FRONTS = {"GB_GreystoneFlats_01", "GB_TerracottaOffice_01", "GB_GrandTheater_01", "GB_CorniceOffice_01"}    # stone or tile towards the street only, plain brick behind
CORNERS = {row[0] for row in catalog.NEW_YORK_SQUARES + catalog.NEW_YORK_PARK + catalog.CHICAGO_RIVER + catalog.CHICAGO_LOOP
           + catalog.SF_CORNERS + catalog.VEGAS_STRIP + catalog.VEGAS_DOWNTOWN
           + catalog.PARIS_GRAND + catalog.PARIS_RIVER + catalog.LONDON_RIVER + catalog.LONDON_CITY + catalog.TOKYO_CROSSINGS + catalog.TOKYO_LANDMARKS + catalog.BROOKLYN}                                   # their panes stand further off, against flicker
NO_WINDOWS = catalog.PANELESS
VIEWS = [(0.3 + 0.785 * k, 0.12 if k % 2 else 0.6) for k in range(8)]                # radians round from the front, and up
BACKS = 0.0015                                                                  # share of a picture that may be the back of a face: single samples on an edge
HANGS, FAR_HANGS = 0.07, 0.21                                                   # m a flat mark may stand off what it is on; on a tower over 150 m high (CORNERS: over 40)


def cross(tri):
    """The normal of a triangle, as long as twice its area."""
    (ax, ay, az), (bx, by, bz), (cx, cy, cz) = tri
    ux, uy, uz, vx, vy, vz = bx - ax, by - ay, bz - az, cx - ax, cy - ay, cz - az
    return uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx


def normal(tri):
    n = cross(tri)
    size = hypot(*n)
    return [c / size for c in n]


def corners(*tris):
    return {tuple(round(c, 3) for c in p) for tri in tris for p in tri}


def panes_of(tris):
    """The glass of a model in pairs of triangles, as the exporter leaves them: one pane after another."""
    glass = [tri for swatch, tri in tris if swatch == GLASS]
    return list(zip(glass[::2], glass[1::2]))


class CityBuildings(unittest.TestCase):
    part = 0                            # of four: every fourth building; the rest are in test_city_buildings_second.py to _fourth.py, so that the runner looks at all four at once

    @classmethod
    def setUpClass(cls):
        doc = json.loads((ROOT / "site/manifest.json").read_text(encoding="utf-8"))
        cls.assets = {a["id"]: a for a in doc["assets"] if a["id"] in catalog.ASSETS_BUILDINGS}
        cls.tris = {aid: triangles(MODELS / f"{aid}.glb") for aid in sorted(cls.assets)[cls.part::4]}

    def each(self, check):
        for aid, tris in self.tris.items():
            with self.subTest(aid):
                check(aid, tris)

    def test_they_are_what_the_brief_lists(self):
        rows = {m[1]: m for m in ROW.finditer(BRIEF.read_text(encoding="utf-8"))}
        self.assertEqual(set(rows), set(catalog.ASSETS_BUILDINGS))
        for aid, row in rows.items():
            with self.subTest(aid):
                wide, tall, deep = self.assets[aid]["size"]
                for want, got in zip(row.groups()[1:4], (wide, deep, tall)):
                    self.assertAlmostEqual(float(want), got, delta=0.06)
                self.assertEqual(int(row[5].replace(",", "")), self.assets[aid]["triangles"])
                self.assertEqual(row[6], catalog.WALLS[aid])

    def test_light_enough_to_stand_in_rows(self):
        def check(aid, _):
            far = self.assets[aid]["type"].split("/")[1] in FAR and aid not in NEAR
            self.assertLessEqual(self.assets[aid]["triangles"], MOST_FAR if far else MOST_NEAR)
        self.each(check)

    def test_they_stand_on_the_ground(self):
        def check(_, tris):
            self.assertAlmostEqual(min(p[1] for _, tri in tris for p in tri), 0.0, delta=0.002)
        self.each(check)

    def test_every_window_is_a_rectangle_of_its_own(self):
        """Two triangles in one plane with four corners between them, and two diagonals of one length."""
        def check(aid, tris):
            panes = panes_of(tris)
            self.assertEqual(not panes, aid in NO_WINDOWS)
            self.assertFalse([pane for pane in panes if len(corners(*pane)) != 4])
            self.assertFalse([pane for pane in panes if sum(a * b for a, b in zip(normal(pane[0]), normal(pane[1]))) < 0.9999])
            if aid not in LEANS:
                spans = [sorted(dist(a, b) for a, b in combinations(corners(*pane), 2)) for pane in panes]
                self.assertFalse([span for span in spans if span[5] - span[4] > 0.01])
        self.each(check)

    def test_windows_are_on_walls_never_on_a_roof(self):
        def check(aid, tris):
            steep = [pane for pane in panes_of(tris) if abs(normal(pane[0])[1]) > LEANS.get(aid, 0.001)]
            self.assertFalse(steep)
        self.each(check)

    def test_no_window_lies_over_another(self):
        def check(_, tris):
            self.assertFalse(flicker([(k, tri) for k, pane in enumerate(panes_of(tris)) for tri in pane]))
        self.each(check)

    def test_no_window_is_behind_something(self):
        """A pane sunk in a roof, or behind a door surround, a screen or a chimney, would be lit where nobody sees it."""
        def check(_, tris):
            self.assertFalse(hidden(panes_of(tris), [tri for swatch, tri in tris if swatch != GLASS]))
        self.each(check)

    def test_no_pane_touches_the_next(self):
        """An engine that gathers what is joined finds one window at a time: no two panes that face one way have a corner in common."""
        def check(_, tris):
            seen = [(corner, tuple(round(c, 2) for c in normal(pane[0]))) for pane in panes_of(tris) for corner in corners(*pane)]
            self.assertEqual(len(seen), len(set(seen)))
        self.each(check)

    def test_no_backs_of_faces_show(self):
        """From eight sides, level and from above, every surface seen is the front of a face: no holes, and nothing with its back left off."""
        def check(aid, tris):
            solid = [tri for _, tri in tris]
            step = min(max(self.assets[aid]["size"]) / 110, 0.5)          # fine enough for one pane of a tower to count
            for turn, tilt in VIEWS:
                share, where = holes(solid, turn, tilt, step)
                self.assertLessEqual(share, BACKS, f"{turn:.1f} round, {tilt} up: {where}")
        self.each(check)

    def test_the_main_wall_is_one_swatch(self):
        """The swatch WALLS names has the most upright surface after the glass, or on a glass tower the second most: its fins may have more.

        On the FRONTS only the side to the street is counted."""
        def check(aid, tris):
            area = {}
            for swatch, tri in tris:
                n = cross(tri)
                if swatch != GLASS and abs(n[1]) < 0.2 * hypot(*n) and (aid not in FRONTS or n[2] > 0.6 * hypot(*n)):
                    area[swatch] = area.get(swatch, 0.0) + hypot(*n)
            most = sorted(area, key=area.get, reverse=True)[:2 if self.assets[aid]["type"].endswith("/tower") else 1]
            self.assertIn(catalog.WALLS[aid], [SWATCHES[k] for k in most])
        self.each(check)

    def test_no_two_colours_lie_in_one_plane(self):
        def check(_, tris):
            self.assertFalse(flicker(tris))
        self.each(check)

    def test_nothing_floats(self):
        """Every piece leads to the ground, a mark on a surface counting as on it."""
        near = touching.TOL
        try:
            def check(aid, tris):
                touching.TOL = FAR_HANGS if self.assets[aid]["size"][1] > (40 if aid in CORNERS else 150) else HANGS
                pieces = touching.split("", [tuple((x, -z, y) for x, y, z in tri) for _, tri in tris])
                self.assertFalse([pieces[i].box for i in touching.loose(pieces, touching.FLOOR)])
            self.each(check)
        finally:
            touching.TOL = near


if __name__ == "__main__":
    unittest.main()
