"""Things in the style of one time or mood (tools/catalog_things.py): each stands on the floor or hangs from its back, holds together, is light, uses the palette's materials alone, does not flicker, and what is printed on it lies in the surface (standard library only)."""
import json
import unittest
from math import cos, radians, sin
from pathlib import Path

from tests import glbrig, touching
from tests.glbflicker import flicker
from tests.glbrig import cross, dot, sub
from tests.test_flush_marks import LIMIT, MODELS, triangles, worst_mark
from tools import catalog_things, paints

ROOT = Path(__file__).resolve().parents[1]
WALL = {"GD_SunburstClock_01", "GD_SpacePorthole_01", "GD_Barometer_01", "GD_ShipWheel_01", "GD_LifeRing_01", "GD_Snowshoes_01", "GD_ButterflyCase_01"}                                     # hang: the origin is the middle of the back
TRIANGLES = 1600
ROOM = (.62, .62, .62)                                               # the most width, height and depth of a thing
TRUNK = "GD_TravelTrunk_01"
TALL = {"GD_Umbrella_Clear_01", "GD_Umbrella_Clear_02", "GD_GiantPencil_01", "GD_GuitarCase_01", "GD_ButterflyNet_01", "GD_HikingStaff_01", "GD_Sled_01", "GD_Snowshoes_01", TRUNK, "GD_Kite_01", "GD_Bodyboard_01"}   # may be larger: an umbrella is, and a joke can be
LONG = {"GD_FishingRod_01"}                                            # may be longer still
LIGHT = {"GO_HoloGlobe_01": .07, "GD_HoloKoi_01": .05}               # pictures of light, in pieces over this height
FLOATS = {"GD_HoverBonsai_01"}                                       # one more body, held up by a magnet
GRIP = .062                                                          # metres from the axis: what a hand can close round, or the near side of a cup or a camera
MATERIALS = {"GlobalPalette", "GlobalPaletteGlass"}
MARKS = {"GO_Typewriter_01": ("black",), "GO_AddingMachine_01": ("enamel_white",), "GD_AlarmClock_01": ("black",), "GO_Blotter_01": ("navy",),
         "GD_Record_01": ("fabric_mustard", "cloth_red", "navy"), "GD_TapeRecorder_01": ("office_grey",), "GD_SunburstClock_01": ("black",), "GH_CoffeePot_01": ("cloth_red",),
         "GD_SpacePorthole_01": ("terracotta", "cream", "fabric_grey"), "FD_NoodleBowl_01": ("pink",), "FD_GlowDrink_01": ("cream",),
         "GD_FoamFinger_01": ("paint_white",), "GD_Ukulele_01": ("linen",), "GD_Ukulele_02": ("linen",), "GD_DominoLine_01": ("cream", "black"), "GD_DeskHoop_01": ("berry_red",), "GD_ChessSet_01": ("leather_brown",),
         "GO_TissueBox_01": ("navy",), "GD_YogaMat_01": ("navy",), "GO_FolderStack_01": ("grey_suit",), "GO_EReader_01": ("cream",), "GO_TabletStand_01": ("trailer_teal", "berry_red"), "GD_GroceryBag_01": ("apple_green",),
         "GD_FieldJournal_01": ("pine", "tile_blue"), "GO_RadioSet_01": ("cream",), "GD_Sextant_01": ("dark_brown",), "GD_MoonRock_01": ("metal_dark",), "GD_HikingStaff_01": ("pine",), "FD_Pretzel_01": ("tile_blue",), "FD_Pancakes_01": ("crust",),
         "GD_Barometer_01": ("paint_yellow", "navy"), "GD_TravelTrunk_01": ("berry_red", "apple_green", "food_orange"), "GD_Bodyboard_01": ("navy", "paint_yellow"), "GD_Watercolors_01": ("apple_green", "grape_purple"),
         "GD_Synthesizer_01": ("glow_cyan",), "GO_SolderingBench_01": ("glow_red",), "GD_SewingMachine_01": ("paint_white",)}
PROPS = json.loads((ROOT / "art" / "data" / "interactions.json").read_text(encoding="utf-8"))["props"]
NUMBERS = {name: number for number, (name, _) in enumerate(paints.palette_entries())}


def moved(aid, name, share=1.0):
    """The corners of a moving part in Blender's axes (x, y, z), with the part a share of its limit along."""
    doc, blob = glbrig.read(MODELS / f"{aid}.glb")
    node = next(n for n in doc["nodes"] if n.get("name") == name)
    how = PROPS[aid]["parts"][name]
    u, v = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[how["axis"]]
    step, out = how["limit"] * share, []
    for prim in doc["meshes"][node["mesh"]]["primitives"]:
        for x, y, z in glbrig.accessor(doc, blob, prim["attributes"]["POSITION"]):
            at = [x, -z, y]
            if how["kind"] == "slide":
                at["xyz".index(how["axis"])] += step
            else:
                turn = radians(step)
                at[u], at[v] = at[u] * cos(turn) - at[v] * sin(turn), at[u] * sin(turn) + at[v] * cos(turn)
            out.append([a + b for a, b in zip(at, how["pivot"])])
    return out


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
            for got, most in zip(asset["size"], (1.6,) * 3 if aid in LONG else (1.1,) * 3 if aid in TALL else ROOM):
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

    def test_closed_solids_face_outward(self):
        """A bevel deeper than half a plate's height turns the plate inside out: engines that cull back faces then show a hole.
        Solids with paint in them are cut open by it and are not covered here."""
        for aid, _ in self.each():
            for piece in touching.split("", [tuple((x, -z, y) for x, y, z in tri) for _swatch, tri in self.tris[aid]]):
                if piece.closed:
                    start = piece.box[0]
                    volume = sum(dot(sub(a, start), cross(sub(b, start), sub(c, start))) for a, b, c in (f.tri for f in piece.faces))
                    self.assertGreater(volume, 0.0, start)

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
        parts = PROPS["GO_AddingMachine_01"]["parts"]
        self.assertEqual(parts["Crank"]["axis"], "x")
        self.assertGreater(parts["Crank"]["limit"], 0)

    def test_the_carriers_door_opens_outwards(self):
        self.assertLess(max(y for _x, y, _z in moved("GD_CatCarrier_01", "Door")), -.22)

    def test_the_pots_open(self):
        """The espresso pot's lid lifts clear of the pot and its handle, and the teapot's stays under the hoop it hangs from."""
        self.assertGreater(min(z for _x, _y, z in moved("GH_EspressoMaker_01", "Lid")), .150)
        self.assertLess(max(z for _x, _y, z in moved("GH_TeaSet_01", "Lid")), .169)

    def test_the_print_head_stays_over_the_bed(self):
        bed = moved("GO_Printer3D_01", "Bed", 0)
        for share in (-1, 1):
            tip = min(moved("GO_Printer3D_01", "Print head", share), key=lambda p: p[2])
            self.assertTrue(min(p[0] for p in bed) < tip[0] < max(p[0] for p in bed))

    def test_the_headsets_straps_lie_flat_on_a_head(self):
        """Not on edge: seen from the front, the one over the top is a band."""
        top = [p for _swatch, tri in self.tris["GO_VRHeadset_01"] for p in tri if p[1] > .112]
        self.assertGreater(max(p[0] for p in top) - min(p[0] for p in top), .02)

    def test_the_trunks_lid_opens_upwards(self):
        self.assertGreater(min(z for _x, _y, z in moved(TRUNK, "Lid")), .05)
        self.assertGreater(max(z for _x, _y, z in moved(TRUNK, "Lid")), .55)

    def test_nothing_sticks_through_the_trunks_lining(self):
        """Corners, ribs and the lock stay in the walls: what is inside, over the floor and under the lid, is lining."""
        tan = NUMBERS["tan"]
        inside = [swatch for swatch, tri in self.tris[TRUNK] for x, y, z in tri if abs(x) < .282 and abs(z) < .172 and .032 < y < .355]
        self.assertEqual(set(inside) - {tan}, set())

    def test_there_is_something_to_hold_where_the_hand_goes(self):
        for aid, height in catalog_things.CARRIED.items():
            if height is not None:
                with self.subTest(aid):
                    self.assertTrue([tri for _swatch, tri in self.tris[aid] if min(p[1] for p in tri) <= height <= max(p[1] for p in tri)
                                     and min(abs(p[0]) for p in tri) < GRIP and min(abs(p[2]) for p in tri) < GRIP])


if __name__ == "__main__":
    unittest.main()
