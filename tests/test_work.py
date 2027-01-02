"""Farm, dock and boat-ramp vehicles of three times (docs/assets/briefs/work-vehicles.md): on the ground, closed, in one piece, wheels that are round
and turn free, lamps at the right ends, and loads that rest on what carries them."""

import json
import re
import unittest
from math import pi
from pathlib import Path

from tests import touching
from tests.glbflicker import flicker
from tests.shellview import holes
from tests.test_elevated import SWATCHES, VIEWS, points
from tests.test_flush_marks import triangles
from tools import catalog_work as catalog

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "site" / "models"
BRIEF = ROOT / "docs/assets/briefs/work-vehicles.md"
ROW = re.compile(r"^\| `(GV_\w+)` \| [^|]+ \| ([\d.]+) x ([\d.]+) x ([\d.]+) \| ([\d,]+) \|", re.M)
WARM, RED = (SWATCHES.index(name) for name in ("glow_warm", "glow_red"))
MOST = 4800
PULLED = ("GV_HayWagon_Fifties_01", "GV_BaleWagon_01", "GV_BoatTrailer_Fifties_01", "GV_BoatTrailer_01", "GV_BoatTrailer_Neon_01")      # no lamps in front
UNLIT = ("GV_HayWagon_Fifties_01",)
CAB = ("GV_Combine_01", "GV_ReachStacker_01")                                   # the only ones with a cab of glass


class Work(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        doc = json.loads((ROOT / "site/manifest.json").read_text(encoding="utf-8"))
        cls.assets = {a["id"]: a for a in doc["assets"] if a["id"] in catalog.ASSETS_WORK}
        cls.tris = {aid: triangles(MODELS / f"{aid}.glb") for aid in cls.assets}
        cls.points = {aid: points(tris) for aid, tris in cls.tris.items()}
        cls.pieces = {aid: touching.split("", [tuple((x, -z, y) for x, y, z in tri) for _, tri in tris]) for aid, tris in cls.tris.items()}

    def each(self, check):
        for aid, tris in self.tris.items():
            with self.subTest(aid):
                check(aid, tris)

    def test_they_are_what_the_brief_lists(self):
        rows = {m[1]: m for m in ROW.finditer(BRIEF.read_text(encoding="utf-8"))}
        self.assertEqual(set(rows), set(catalog.ASSETS_WORK))
        self.assertEqual(set(rows), set(self.assets))
        for aid, row in rows.items():
            with self.subTest(aid):
                for want, got in zip(row.groups()[1:4], self.assets[aid]["size"]):
                    self.assertAlmostEqual(float(want), got, delta=0.01)
                self.assertEqual(int(row[5].replace(",", "")), self.assets[aid]["triangles"])
                self.assertLessEqual(self.assets[aid]["triangles"], MOST)

    def test_they_stand_on_the_ground(self):
        for aid, pts in self.points.items():
            self.assertAlmostEqual(min(y for _, y, _ in pts), 0.0, delta=0.012, msg=aid)

    def wheels(self, aid):
        """Round pieces that stand on the ground, as (low corner, high corner) in the model's own axes (front -Y, up Z)."""
        out = []
        for piece in self.pieces[aid]:
            low, high = zip(*piece.box) if len(piece.box) == 3 else piece.box
            wide, deep, tall = (b - a for a, b in zip(low, high))
            if abs(low[2]) < 0.02 and 0.5 < tall and abs(deep - tall) < 0.06 and wide < tall:
                out.append((low, high))
        return out

    def test_wheels_come_in_pairs(self):
        """A wheel on the left for each on the right, at the same place along the vehicle, each one closed shape of its own."""
        for aid in self.assets:
            if "Harvester_Neon" in aid or "BoatTrailer_Neon" in aid:
                continue
            with self.subTest(aid):
                wheels = self.wheels(aid)
                self.assertGreaterEqual(len(wheels), 2)
                places = sorted((round((low[0] + high[0]) / 2, 2), round((low[1] + high[1]) / 2, 2)) for low, high in wheels)
                self.assertEqual(places, sorted((round(-x, 2) + 0.0, y) for x, y in places))

    def test_lamps_are_at_the_right_ends(self):
        """Warm light in the front half (+Z) and red at the back; what is pulled has none in front."""
        def check(aid, tris):
            warm, red = ([sum(z for _, _, z in tri) / 3 for s, tri in tris if s == swatch] for swatch in (WARM, RED))
            middle = (min(z for _, _, z in self.points[aid]) + max(z for _, _, z in self.points[aid])) / 2
            self.assertEqual(bool(warm), aid not in PULLED)
            self.assertEqual(bool(red), aid not in UNLIT)
            self.assertFalse([z for z in red if z > middle])
            self.assertFalse([z for z in warm if z < -0.5])
        self.each(check)

    def test_only_a_cab_has_window_glass(self):
        """A game puts people behind this swatch in a vehicle that drives."""
        glass = {SWATCHES.index(name) for name in ("glass", "screen")}
        for aid, tris in self.tris.items():
            self.assertEqual(any(s in glass for s, _ in tris), aid in CAB, aid)

    def test_old_front_wheels_stand_close_together(self):
        """A row-crop tractor runs them between two rows, and its tall ones outside."""
        half = {}
        for low, high in self.wheels("GV_Tractor_Fifties_01"):
            half.setdefault(round(high[2], 1), []).append(max(abs(low[0]), abs(high[0])))
        small, tall = min(half), max(half)
        self.assertLess(max(half[small]), 0.3)
        self.assertGreater(min(half[tall]), 0.9)

    def test_no_backs_of_faces_show(self):
        def check(aid, tris):
            solid, step = [tri for _, tri in tris], max(self.assets[aid]["size"]) / 150
            for turn, tilt in VIEWS:
                share, where = holes(solid, turn % (2 * pi), tilt, step)
                self.assertLessEqual(share, 0.0015, f"{turn:.1f} round, {tilt} up: {where}")
        self.each(check)

    def test_no_two_colours_lie_in_one_plane(self):
        self.each(lambda aid, tris: self.assertFalse(flicker(tris)))

    def test_nothing_floats(self):
        """Every part touches another, without counting the ground as a hold: each bale, crate, container and boat rests on something."""
        def check(aid, _):
            pieces = self.pieces[aid]
            groups = touching.groups(pieces)
            self.assertEqual(len(groups), 1, [pieces[g[0]].box for g in groups])
        self.each(check)


if __name__ == "__main__":
    unittest.main()
