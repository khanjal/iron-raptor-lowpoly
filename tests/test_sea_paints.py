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
# models of the first sea group, not changed here: clownfish "White bands", trout "Red spots" and orca "Black" name a hue, blue tang "Dark mark and
# fin edges" is too long
FIRST_GROUP_NAMES = {"GN_Clownfish_01", "GN_Trout_01", "GN_Orca_01", "GN_BlueTang_01"}
THINGS = {"skin"}       # palette names that are also the thing itself
# a part's first word says where it is
UPPER, LOWER = {"upper", "back", "crown", "top"}, {"lower", "belly", "underside", "base"}
UPSIDE_DOWN = {"GN_Shell_Cowrie_02"}       # washed up on its back: its parts keep the names they have alive
HOLLOW = .5             # of an "Inside", how much looks into the model, or its mean upward or downward lean in an open shell


def normal(tri):
    a, b, c = tri
    return glbrig.cross(glbrig.sub(b, a), glbrig.sub(c, a))


def area(tri):
    n = normal(tri)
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


def of_part(found, part):
    return [tri for swatch, tri in found if swatch in swatches_of(part) and area(tri) > 0]


def height(tris):
    """The area-weighted height of these triangles' middles (glTF's up is Y)."""
    return sum(area(t) * sum(p[1] for p in t) / 3 for t in tris) / sum(map(area, tris))


def lean(tris):
    """The mean upward part of the normals, from -1 (all facing down) to 1."""
    return sum(normal(t)[1] / 2 for t in tris) / sum(map(area, tris))


def hits(start, way, tri):
    """Whether the ray from `start` along `way` passes through the triangle."""
    e1, e2 = glbrig.sub(tri[1], tri[0]), glbrig.sub(tri[2], tri[0])
    h = glbrig.cross(way, e2)
    det = glbrig.dot(e1, h)
    if abs(det) < 1e-14:
        return False
    s = glbrig.sub(start, tri[0])
    u = glbrig.dot(s, h) / det
    q = glbrig.cross(s, e1)
    v = glbrig.dot(way, q) / det
    return u >= 0 and v >= 0 and u + v <= 1 and glbrig.dot(e2, q) / det > 1e-6


def looking_in(tris, every):
    """The share of the triangles' area that sees another face of the model straight ahead."""
    seen = 0.0
    for t in tris:
        n = normal(t)
        way = tuple(c / (2 * area(t)) for c in n)
        start = tuple(sum(p[k] for p in t) / 3 for k in range(3))
        seen += area(t) * any(hits(start, way, other) for other in every if other is not t)
    return seen / sum(map(area, tris))


def upside_down(placed, first):
    """[fault] each upper part that does not lie above each lower one."""
    return [f"{high} below {low}" for high in placed if first[high] in UPPER for low in placed
            if first[low] in LOWER and height(placed[high]) <= height(placed[low])]


def misplaced(ident, found, paintable):
    """[part] whose name says a place its faces are not in."""
    placed = {p["part"]: of_part(found, p) for p in paintable}
    first = {name: name.split()[0].strip(",").lower() for name in placed}
    out = [] if ident in UPSIDE_DOWN else upside_down(placed, first)
    for name, tris in placed.items():
        if first[name] == "underside" and lean(tris) >= 0:
            out.append(f"{name} faces up")
        if first[name] == "inside" and abs(lean(tris)) < HOLLOW and looking_in(tris, [t for _, t in found]) < HOLLOW:
            out.append(f"{name} does not face the hollow")
    return out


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
            if a["id"] in FIRST_GROUP_NAMES:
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

    def test_parts_are_where_their_names_say(self):
        for a in self.rows:
            with self.subTest(a["id"]):
                self.assertEqual(misplaced(a["id"], triangles(SITE / a[K_GLB]), a["paintable"]), [])

    def test_a_part_in_the_wrong_place_is_seen(self):
        up, down = ((0, 1, 0), (0, 1, 1), (1, 1, 0)), ((0, 0, 0), (1, 0, 0), (0, 0, 1))
        parts = [{"part": "Upper half", "swatch": 1}, {"part": "Lower half", "swatch": 2}]
        self.assertEqual(misplaced("x", [(1, up), (2, down)], parts), [])
        self.assertEqual(len(misplaced("x", [(2, up), (1, down)], parts)), 1)
        self.assertEqual(len(misplaced("x", [(1, up)], [{"part": "Underside", "swatch": 1}])), 1)

    def test_a_bad_name_is_seen(self):
        for name in ("Main", "Dark fins", "Two  Words Too Many Here", "Glass", "Centre"):
            self.assertIsNotNone(wrong_name(name, set()), name)


if __name__ == "__main__":
    unittest.main()
