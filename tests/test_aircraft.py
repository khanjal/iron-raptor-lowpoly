"""Aircraft by era (tools/catalog_aircraft.py, docs/assets/briefs/aircraft.md): budgets, sizes of the real ones, one piece each, right side out, no flicker,
lamps on the right sides, rotors that turn clear of everything, and far versions that pass for the near ones. Read from the GLBs."""

import unittest
from functools import lru_cache
from unittest import mock

from tests import farlod, test_era_street as era
from tests.glbflicker import flicker
from tests.test_boats import MODELS, faces
from tests.test_city_view import adrift, volume, welded_pieces
from tests.test_flush_marks import triangles
from tests.test_rides import nodes, pieces
from tests.test_traffic import cuts
from tools import make_manifest
from tools.catalog_aircraft import ASSETS_AIRCRAFT, NEAR, far_id

MOST, MOST_FAR = 3200, 1250
REAL = {"GV_PropLiner_Fifties_01": (38.9, 9.7, 34.2), "GV_Biplane_Fifties_01": (9.8, 2.9, 7.5), "GV_SmallPlane_01": (11.0, 2.7, 8.3),
        "GV_BusinessJet_01": (14.6, 4.3, 17.7)}                                # m, width x height x length; where they come from is in the brief
SPINNING = {"GV_PropLiner_Fifties": 4, "GV_Biplane_Fifties": 1, "GV_BannerPlane_Fifties": 1, "GV_Blimp_Fifties": 2, "GV_Helicopter": 2, "GV_SmallPlane": 1,
            "GV_Tiltrotor_Neon": 2}


@lru_cache(maxsize=None)
def manifest():
    import json
    doc = json.loads((make_manifest.ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
    return {a["id"]: a for a in doc["assets"] if a["id"] in ASSETS_AIRCRAFT}


class Aircraft(unittest.TestCase):
    def test_budgets_and_sizes(self):
        for aid in NEAR:
            with self.subTest(aid):
                self.assertLessEqual(manifest()[aid]["triangles"], MOST)
                self.assertLessEqual(manifest()[far_id(aid)]["triangles"], MOST_FAR)
                for near, far in zip(manifest()[aid]["size"], manifest()[far_id(aid)]["size"]):
                    self.assertAlmostEqual(near, far, delta=1.4 if aid.startswith("GV_Banner") else 0.5)
        for aid, real in REAL.items():
            for got, want in zip(manifest()[aid]["size"], real):
                self.assertAlmostEqual(got, want, delta=want * 0.10, msg=aid)

    def test_the_belly_or_the_wheels_are_at_the_origins_height(self):
        """Rotors may reach lower."""
        for aid in ASSETS_AIRCRAFT:
            with self.subTest(aid):
                low = min(piece.box[0][2] for piece in pieces(aid) if not piece.group.startswith(("Prop", "Rotor")))
                self.assertAlmostEqual(low, 0.0, delta=0.16)

    def test_each_is_one_piece(self):
        for aid in ASSETS_AIRCRAFT:
            with self.subTest(aid):
                every = pieces(aid)
                self.assertEqual([(every[i].group, every[i].box) for i in adrift(every)], [])

    def test_right_side_out(self):
        for aid in ASSETS_AIRCRAFT:
            with self.subTest(aid):
                self.assertFalse([name for name, (_, tris) in nodes(aid).items() for piece in welded_pieces(tris) if volume(piece) < -1e-9])

    def test_nothing_flickers(self):
        for aid in ASSETS_AIRCRAFT:
            with self.subTest(aid):
                self.assertEqual(flicker(triangles(MODELS / f"{aid}.glb")), [])

    def test_the_green_lamp_is_on_the_right(self):
        for aid in ASSETS_AIRCRAFT:
            with self.subTest(aid):
                points = [p for name, tri in faces(aid) if name == "glow_green" for p in tri]
                self.assertTrue(points)
                self.assertLess(max(p[0] for p in points), 0)                   # the front faces +Z, so the right is -X
                self.assertTrue([1 for name, tri in faces(aid) if name == "glow_red" and min(p[0] for p in tri) > 0])

    def test_rotors_spin_clear(self):
        for stem, count in SPINNING.items():
            for aid in (f"{stem}_01", f"{stem}Far_01"):
                parts = {k: v for k, v in manifest()[aid]["parts"].items() if v["kind"] == "spin"}
                self.assertEqual(len(parts), count, aid)
                for name, entry in parts.items():
                    with self.subTest(aid, part=name):
                        for turn in (70, 105, 150):                             # with the 15 and 40 of `cuts`, round half a turn
                            self.assertEqual(cuts(aid, name, {**entry, "kind": "hinge", "limit": turn}), [])

    def test_the_airships_fans_tip_clear(self):
        parts = manifest()["GV_Airship_Neon_01"]["parts"]
        self.assertEqual(len(parts), 4)
        for name, entry in parts.items():
            with self.subTest(name):
                self.assertEqual(cuts("GV_Airship_Neon_01", name, entry), [])

    def test_the_far_ones_pass_for_the_near_ones(self):
        for aid in NEAR:
            size = manifest()[aid]["size"]
            with self.subTest(aid), mock.patch.object(farlod, "DISTANCE", max(size) * 4), mock.patch.object(farlod, "EYE", size[1] / 2):
                got = farlod.compare(aid, far_id(aid))
                self.assertGreater(got["overlap"], era.THIN["overlap"], got)
                for name in era.LIKE:
                    self.assertLess(got[name], era.THIN[name], got)


if __name__ == "__main__":
    unittest.main()
