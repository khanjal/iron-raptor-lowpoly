"""The desk gear (art/scripts/desk_*.py, docs/assets/briefs/desk-gear.md): every model fits on a desk, stands on it, holds together, does not
flicker, uses the palette's materials alone and lights up where it should (standard library only)."""
import unittest

from tests import glbrig
from tests.glbflicker import flicker
from tests.test_attached import _box, _meet, shells, touches
from tests.test_flush_marks import MODELS, triangles
from tools.catalog_desk import ASSETS_DESK, PAINTS_DESK

FLOOR = 0.0005                                                      # metres: a part this low rests on the desk
TRIANGLES = 1000
WIDE, TALL, DEEP = 0.35, 0.50, 0.30
WIDE_MAT = {"GO_DeskMat_01": 0.65}                                  # a desk mat is meant to run under the keyboard as well
STANDS_IN = {"GO_Speakers_Pair_01": 2}                              # separate things in one model; every other one is a single piece
MATERIALS = {"GlobalPalette", "GlobalPaletteGlass"}
GLOWS = {14, 105, 106, 107, 151, 152, 159}                          # the palette's glow_ swatches

LIT = """
    GO_Keyboard_Mechanical_01 GO_Mouse_Gaming_01 GO_Soundbar_01 GO_HeadphoneStand_02 GO_Lamp_Architect_01 GO_Lamp_Banker_01 GO_Lamp_Bar_01
    GO_Lamp_Mushroom_01 GO_RingLight_01 GO_LightPanel_01 GO_MacroPad_01 GO_PhoneStand_01 GO_DeskClock_01 GO_MugWarmer_01
""".split()
HANDLES = ["GO_Mug_Cat_01", "GO_Mug_Tall_01", "GO_Tumbler_01", "GO_MugWarmer_01"]


def extent(points):
    return [(min(c), max(c)) for c in zip(*points)]


def groups(name):
    """The model's shells gathered into the pieces that hold together, each as its lowest height."""
    parts = shells(name)
    boxes = [_box(p) for p in parts]
    left, found = set(range(len(parts))), []
    while left:
        joined = [left.pop()]
        for i in joined:                                            # grows as it is walked
            near = [j for j in left if _meet(boxes[i], boxes[j]) and touches(parts[i], parts[j])]
            joined += near
            left -= set(near)
        found.append(extent([p for i in joined for t in parts[i] for p in t]))
    return found


class DeskGear(unittest.TestCase):
    def test_each_fits_on_a_desk_and_stands_on_it(self):
        for name in ASSETS_DESK:
            with self.subTest(name):
                path = MODELS / f"{name}.glb"
                tris = triangles(path)
                across, up, deep = extent([p for _swatch, tri in tris for p in tri])
                self.assertLessEqual(len(tris), TRIANGLES)
                self.assertLessEqual(across[1] - across[0], WIDE_MAT.get(name, WIDE))
                self.assertLessEqual(up[1], TALL)
                self.assertLessEqual(deep[1] - deep[0], DEEP + 1e-4)
                self.assertAlmostEqual(up[0], 0.0, delta=FLOOR)

    def test_nothing_floats(self):
        for name in ASSETS_DESK:
            with self.subTest(name):
                found = groups(name)
                self.assertEqual(len(found), STANDS_IN.get(name, 1), found)
                for piece in found:
                    self.assertLessEqual(piece[1][0], FLOOR, "a piece that hangs in the air")

    def test_both_ends_of_a_handle_meet_the_cup(self):
        for name in HANDLES:
            with self.subTest(name):
                parts = sorted(shells(name), key=lambda part: max(p[0] for t in part for p in t))
                handle, cup = parts.pop(), [t for part in parts for t in part]
                low, high = extent([p for t in handle for p in t])[1]
                for upper in (False, True):
                    end = [t for t in handle if (sum(p[1] for p in t) / 3 > (low + high) / 2) == upper]
                    self.assertTrue(touches(end, cup), "the upper end" if upper else "the lower end")

    def test_nothing_flickers(self):
        for name in ASSETS_DESK:
            with self.subTest(name):
                path = MODELS / f"{name}.glb"
                self.assertEqual(flicker(triangles(path)), [])

    def test_what_is_lit_glows(self):
        for name in LIT:
            with self.subTest(name):
                self.assertTrue(GLOWS & {swatch for swatch, _tri in triangles(MODELS / f"{name}.glb")})

    def test_only_the_palette_is_used(self):
        for name in ASSETS_DESK:
            with self.subTest(name):
                path = MODELS / f"{name}.glb"
                doc = glbrig.read(path)[0]
                self.assertLessEqual({m["name"] for m in doc["materials"]}, MATERIALS)
                self.assertEqual(doc["nodes"][doc["scenes"][0]["nodes"][0]]["name"], name)

    def test_every_one_has_color_options(self):
        self.assertEqual(set(PAINTS_DESK), set(ASSETS_DESK))


if __name__ == "__main__":
    unittest.main()
