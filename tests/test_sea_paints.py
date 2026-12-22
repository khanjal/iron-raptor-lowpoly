"""The sea models' paints (site/manifest.json): the named parts cover the surface, no preset "changes" a part to the colour it has, and each part is named
after the thing you can point at: sentence case, at most four words, no hue, lightness, material or palette name (none of which stays true once repainted),
American English, each name once in a model, and a face for every swatch."""
import re
import unittest

from tests import glbrig
from tests.test_flush_marks import triangles
from tests.test_sea_life import K_GLB, SITE, rows
from tools import paints

COVERED = .90           # of a model's surface, at least, lies in a named part
PARTS = 5
WORDS = 4
HUES = {"red", "orange", "yellow", "green", "blue", "purple", "violet", "pink", "brown", "black", "white", "grey", "gray", "tan", "golden", "gold",
        "silver", "cream", "olive", "teal", "rose", "dark", "pale", "light"}
MATERIALS = {"wood", "wooden", "glass", "cork", "wire", "metal", "plastic"}
BRITISH = {"centre", "centred", "grey", "colour", "coloured", "mould", "moult", "fibre", "armour"}
# part A's models keep their old names on this branch until it is merged; remove this list at the merge
PART_A_NAMES = {"GN_Flounder_01", "GN_MorayEel_01", "GN_Tuna_01", "GN_SeaLion_01"}
# models of the first sea group, not changed here: clownfish "White bands", trout "Red spots" and orca "Black" name a hue, blue tang "Dark mark and
# fin edges" is too long
FIRST_GROUP_NAMES = {"GN_Clownfish_01", "GN_Trout_01", "GN_Orca_01", "GN_BlueTang_01"}
THINGS = {"skin"}       # palette names that are also the thing itself


def area(tri):
    a, b, c = tri
    n = glbrig.cross(glbrig.sub(b, a), glbrig.sub(c, a))
    return glbrig.dot(n, n) ** .5 / 2


def swatches_of(part):
    return (part["swatch"], *part.get("with", ()))


def covered(found, paintable):
    """The share of the surface [(swatch, triangle)] whose swatch belongs to a named part."""
    named = {s for part in paintable for s in swatches_of(part)}
    return sum(area(tri) for swatch, tri in found if swatch in named) / sum(area(tri) for _, tri in found)


def unchanged(row, palette):
    """[(preset, part)] where the preset gives a part only the colours it already has."""
    return [(paint["name"], part["part"]) for paint in row.get("paints", ())[1:] for part in row["paintable"]
            if (given := [(s, paint["swap"][str(s)]) for s in swatches_of(part) if str(s) in paint["swap"]])
            and all(colour.upper() == palette[s] for s, colour in given)]


def wrong_name(name, palette_labels):
    """What breaks the rules in a part's name, or None."""
    words = re.findall(r"[A-Za-z]+", name)
    lower = {w.lower() for w in words}
    if len(words) > WORDS:
        return "more than four words"
    if name != name[:1].upper() + name[1:].lower():
        return "not sentence case"
    if name == "Main" or name.lower() in palette_labels - THINGS:
        return "Main or a palette name"
    for banned, why in ((HUES, "a hue or lightness"), (MATERIALS, "a material"), (BRITISH, "British spelling")):
        if lower & banned:
            return why
    return None


class SeaPaints(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = rows() + rows(False)
        cls.palette = paints.palette()

    def test_named_parts_cover_the_surface(self):
        self.assertTrue(self.rows)
        for a in self.rows:
            with self.subTest(a["id"]):
                self.assertLessEqual(len(a["paintable"]), PARTS)
                self.assertGreaterEqual(covered(triangles(SITE / a[K_GLB]), a["paintable"]), COVERED)

    def test_no_preset_sets_a_part_to_the_colour_it_has(self):
        for a in self.rows:
            with self.subTest(a["id"]):
                self.assertEqual(unchanged(a, self.palette), [])

    def test_parts_are_named_after_things(self):
        labels = {name.replace("_", " ") for name, _ in paints.palette_entries()}
        for a in self.rows:
            if a["id"] in PART_A_NAMES | FIRST_GROUP_NAMES:
                continue
            names = [part["part"] for part in a["paintable"]]
            with self.subTest(a["id"]):
                self.assertEqual([(n, wrong_name(n, labels)) for n in names if wrong_name(n, labels)], [])
                self.assertEqual(len(names), len({n.lower() for n in names}))

    def test_every_part_colors_a_face(self):
        for a in self.rows:
            used = {swatch for swatch, tri in triangles(SITE / a[K_GLB]) if area(tri) > 0}
            with self.subTest(a["id"]):
                self.assertEqual([p["part"] for p in a["paintable"] if not used & set(swatches_of(p))], [])

    def test_a_bad_name_is_seen(self):
        for name in ("Main", "Dark fins", "Two  Words Too Many Here", "Glass", "Centre"):
            self.assertIsNotNone(wrong_name(name, set()), name)


if __name__ == "__main__":
    unittest.main()
