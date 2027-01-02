"""Things in the style of one time or mood (tools/catalog_things.py): each stands on the floor or hangs from its back, holds together, is light, uses the palette's materials alone, does not flicker, and what is printed on it lies in the surface (standard library only)."""
import json
import unittest
from pathlib import Path

from tests import glbrig, touching
from tests.glbflicker import flicker
from tests.test_flush_marks import LIMIT, MODELS, triangles, worst_mark
from tools import catalog_things, paints

ROOT = Path(__file__).resolve().parents[1]
WALL = {"GD_SunburstClock_01", "GD_SpacePorthole_01"}                                     # hang: the origin is the middle of the back
TRIANGLES = 1600
ROOM = (.62, .62, .62)                                               # the most width, height and depth of a thing
TALL = {"GD_Umbrella_Clear_01", "GD_Umbrella_Clear_02", "GD_GiantPencil_01"}   # may be larger: an umbrella is, and a joke can be
LIGHT = {"GO_HoloGlobe_01": .07, "GD_HoloKoi_01": .05}               # pictures of light, in pieces over this height
FLOATS = {"GD_HoverBonsai_01"}                                       # one more body, held up by a magnet
GRIP = .062                                                          # metres from the axis: what a hand can close round, or the near side of a cup or a camera
MATERIALS = {"GlobalPalette", "GlobalPaletteGlass"}
MARKS = {"GO_Typewriter_01": ("black",), "GO_AddingMachine_01": ("enamel_white",), "GD_AlarmClock_01": ("black",), "GO_Blotter_01": ("navy",),
         "GD_Record_01": ("fabric_mustard", "cloth_red", "navy"), "GD_TapeRecorder_01": ("office_grey",), "GD_SunburstClock_01": ("black",), "GH_CoffeePot_01": ("cloth_red",),
         "GD_SpacePorthole_01": ("terracotta", "cream", "fabric_grey"), "FD_NoodleBowl_01": ("pink",), "FD_GlowDrink_01": ("cream",),
         "GD_FoamFinger_01": ("paint_white",), "GD_Ukulele_01": ("linen",), "GD_Ukulele_02": ("linen",), "GD_AntFarm_01": ("teddy",), "GD_DominoLine_01": ("cream", "black"), "GD_DeskHoop_01": ("berry_red",), "GD_ChessSet_01": ("leather_brown",)}
NUMBERS = {name: number for number, (name, _) in enumerate(paints.palette_entries())}


class Things(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        manifest = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
        cls.assets = {a["id"]: a for a in manifest["assets"] if a["id"] in catalog_things.ASSETS_THINGS}
        cls.tris = {aid: triangles(MODELS / f"{aid}.glb") for aid in cls.assets}

    def each(self):
        for aid, asset in self.assets.items():
            with self.subTest(aid):
                yield aid, asset

    def test_all_are_on_the_site(self):
        self.assertEqual(set(self.assets), set(catalog_things.ASSETS_THINGS))

    def test_size_and_weight(self):
        for aid, asset in self.each():
            self.assertLessEqual(asset["triangles"], TRIANGLES)
            for got, most in zip(asset["size"], (1.1, 1.1, 1.1) if aid in TALL else ROOM):
                self.assertLessEqual(got, most)

    def test_they_stand_on_the_floor_or_hang_from_their_back(self):
        for aid, _ in self.each():
            points = [p for _swatch, tri in self.tris[aid] for p in tri]
            low = min(p[2] for p in points) if aid in WALL else min(p[1] for p in points)
            self.assertAlmostEqual(low, 0, delta=.0006)

    def test_only_the_palette_is_used(self):
        for aid, _ in self.each():
            doc = glbrig.read(MODELS / f"{aid}.glb")[0]
            self.assertLessEqual({m["name"] for m in doc["materials"]}, MATERIALS)

    def test_nothing_floats(self):
        for aid, _ in self.each():
            pieces = touching.split("", [tuple((x, -z, y) for x, y, z in tri) for _swatch, tri in self.tris[aid]])
            loose = [pieces[k] for k in touching.loose(pieces, touching.WALL if aid in WALL else touching.FLOOR)]
            if aid in LIGHT:
                loose = [piece for piece in loose if piece.box[0][2] < LIGHT[aid]]
            self.assertEqual(len(touching.groups(loose)), 1 if aid in FLOATS else 0)

    def test_nothing_flickers(self):
        for aid, _ in self.each():
            self.assertEqual(flicker(self.tris[aid]), [])

    def test_print_lies_in_the_surface(self):
        for aid, swatches in MARKS.items():
            for swatch in swatches:
                with self.subTest(aid, swatch=swatch):
                    self.assertLessEqual(worst_mark(self.tris[aid], NUMBERS[swatch]), LIMIT)

    def test_the_crank_comes_towards_the_user(self):
        """A turn about +X by a positive angle brings what stands over the pivot forwards (-Y)."""
        parts = json.loads((ROOT / "art" / "data" / "interactions.json").read_text(encoding="utf-8"))["props"]["GO_AddingMachine_01"]["parts"]
        self.assertEqual(parts["Crank"]["axis"], "x")
        self.assertGreater(parts["Crank"]["limit"], 0)

    def test_there_is_something_to_hold_where_the_hand_goes(self):
        for aid, height in catalog_things.CARRIED.items():
            if height is not None:
                with self.subTest(aid):
                    self.assertTrue([tri for _swatch, tri in self.tris[aid] if min(p[1] for p in tri) <= height <= max(p[1] for p in tri)
                                     and min(abs(p[0]) for p in tri) < GRIP and min(abs(p[2]) for p in tri) < GRIP])


if __name__ == "__main__":
    unittest.main()
