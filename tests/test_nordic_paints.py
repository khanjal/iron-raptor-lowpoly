"""What the paint presets of the people and the Nordics may and may not recolour: every piece of a Nordic's clothing is in a part (the glowing lines and
the Healer's instrument are the accents that stay), no preset reaches the lashes, and the lashes stand off the skin in every preset."""

import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import paints  # noqa: E402
import test_people_eyelids as lids  # noqa: E402
from peoplerig import PALETTE, PEOPLE, ROOT, Skinned  # noqa: E402

NORDICS = tuple(f"GP_Nordic_0{n}" for n in range(1, 10))
ASSETS = {a["id"]: a for a in PEOPLE}
ACCENTS = {"GP_Nordic_09": {"metal_dark"}}          # the instrument at the Healer's wrist
HEAD = ("Head", "Eye", "eye")                       # the face's own colours, and the bones of the lids
APART = 1.5                                         # the least contrast of a lash against the lid it lines


def light(colour):
    """The relative luminance of a "#rrggbb"."""
    parts = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    red, green, blue = (c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in parts)
    return .2126 * red + .7152 * green + .0722 * blue


def contrast(first, second):
    high, low = sorted((light(first), light(second)), reverse=True)
    return (high + .05) / (low + .05)


def boxed(asset):
    """The swatches the colour boxes paint: each part's own, and those that go with it."""
    return {PALETTE[i] for p in asset.get("paintable", []) for i in (p["swatch"], *p.get("with", ()))}


class NordicPaints(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.people = lids.humans()

    def test_every_piece_of_clothing_is_in_a_part(self):
        for person in NORDICS:
            with self.subTest(person):
                model = Skinned(ROOT / "site" / ASSETS[person]["glb"], 0)
                parted = boxed(ASSETS[person])
                worn = Counter(swatch for face, swatch in zip(model.faces, model.swatches) if not model.lead[face[0]].startswith(HEAD)
                               and not swatch.startswith(("skin", "glow_")))
                self.assertEqual({s: n for s, n in worn.items() if s not in parted | ACCENTS.get(person, set())}, {})

    def test_no_preset_reaches_the_lashes_and_they_stand_off_the_skin(self):
        colours = dict(paints.palette_entries())
        for name, model in self.people.items():
            person = name.split("#")[0]
            used = Counter(swatch for face, swatch in zip(model.faces, model.swatches) if model.lead[face[0]] in lids.BONES)
            skin = next(s for s, _ in used.most_common() if s.startswith("skin"))
            lash = next(s for s in used if s != skin)
            asset = ASSETS[person]
            with self.subTest(name):
                self.assertNotIn(lash, boxed(asset))
                for paint in asset.get("paints", [{"name": "as drawn", "swap": {}}]):
                    swap = {PALETTE[int(i)]: colour for i, colour in paint["swap"].items()}
                    self.assertNotIn(lash, swap, paint["name"])
                    self.assertGreaterEqual(contrast(colours[lash], swap.get(skin, colours[skin])), APART, f"{paint['name']}: {lash} on {skin}")


if __name__ == "__main__":
    unittest.main()
