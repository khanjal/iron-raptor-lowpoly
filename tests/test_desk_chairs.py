"""Twelve more desk chairs (art/scripts/desk_chairs.py, docs/assets/briefs/desk-chairs.md): whoever sits in GO_Chair_Office_01 sits in them, they stand on the floor,
hang together, face outward, do not flicker and stay light (standard library only)."""
import json
import unittest

from tests import touching
from tests.glbflicker import flicker
from tests.glbrig import cross, dot, sub
from tests.test_flush_marks import triangles as painted
from tests.test_office_eras import ARM, MODELS, ROOT, SEAT, model, top_at
from tools.catalog_chairs import ASSETS_CHAIRS, PAINTS_CHAIRS

EVERY = tuple(ASSETS_CHAIRS)
OPEN_SIDES = {"GO_Chair_Shell_01", "GO_Chair_Steno_01", "GO_Chair_Saddle_01", "GO_Chair_Egg_01", "GO_Chair_Cloud_01"}          # without two arm rests
TRUNK, HEAD = ((-0.19, 0.19), (-0.20, 0.17), (0.60, 1.00)), ((-0.13, 0.13), (-0.17, 0.12), (1.00, 1.50))
SITTER = (TRUNK, HEAD)           # where whoever sits there is: x, y, z
TRIANGLES = 1500


def spread(tri, n=8):
    """Points all over a triangle, its corners among them."""
    a, b, c = tri
    return [tuple((u * i + v * j + w * (n - i - j)) / n for u, v, w in zip(a, b, c)) for i in range(n + 1) for j in range(n + 1 - i)]


class DeskChairs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        doc = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
        cls.assets = {a["id"]: a for a in doc["assets"] if a["id"] in ASSETS_CHAIRS}
        cls.tris = {aid: model(aid, cls.assets[aid])[""] for aid in EVERY}

    def test_seat_and_arms_are_where_the_office_chair_has_them(self):
        for aid, tris in self.tris.items():
            with self.subTest(aid):
                self.assertAlmostEqual(top_at(tris, 0.0, -0.05, 0.20), SEAT, delta=0.03)
                if aid not in OPEN_SIDES:
                    for hand in (-1, 1):
                        self.assertAlmostEqual(top_at(tris, hand * 0.30, 0.0, 0.05), ARM, delta=0.02)

    def test_nothing_is_where_the_sitter_is(self):
        for aid, tris in self.tris.items():
            with self.subTest(aid):
                self.assertEqual([p for tri in tris for p in spread(tri) if any(all(low < v < high for v, (low, high) in zip(p, box)) for box in SITTER)], [])

    def test_they_stand_on_the_floor_and_stay_light(self):
        for aid, tris in self.tris.items():
            with self.subTest(aid):
                self.assertAlmostEqual(min(p[2] for tri in tris for p in tri), 0.0, delta=0.002)
                self.assertLessEqual(self.assets[aid]["triangles"], TRIANGLES)

    def test_nothing_floats_or_flickers(self):
        for aid, tris in self.tris.items():
            with self.subTest(aid):
                pieces = touching.split("", tris)
                self.assertEqual([[round(v, 3) for v in pieces[i].box[0]] for i in touching.loose(pieces, touching.FLOOR)], [])
                self.assertEqual(flicker(painted(MODELS / f"{aid}.glb")), [])

    def test_closed_solids_face_outward(self):
        for aid, tris in self.tris.items():
            with self.subTest(aid):
                for piece in touching.split("", tris):
                    if piece.closed:
                        start = piece.box[0]
                        volume = sum(dot(sub(a, start), cross(sub(b, start), sub(c, start))) for a, b, c in (f.tri for f in piece.faces))
                        self.assertGreater(volume, 0.0, start)

    def test_each_has_color_sets(self):
        self.assertEqual(set(PAINTS_CHAIRS), set(ASSETS_CHAIRS))


if __name__ == "__main__":
    unittest.main()
