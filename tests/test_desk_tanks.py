"""The tanks with small animals (art/scripts/desk_tanks*.py, docs/assets/briefs/desk-tanks.md): each fits on a desk, its animal is inside the glass, what
moves is named and hangs where it turns, and the front is free to look through (standard library only)."""
import unittest

from tests import glbrig
from tests.glbflicker import flicker
from tests.test_flush_marks import MODELS, triangles
from tools.catalog_tanks import ASSETS_TANKS, PAINTS_TANKS

WIDE, TALL, DEEP, TRIANGLES = 0.41, 0.315, 0.21, 2700
GLASS = 0.004                                            # metres from the rims to the glass
MOVES = {
    "GD_Aquarium_01": {f"Fish{k}" for k in range(1, 6)},
    "GD_BettaTank_01": {"Body", "Tail"},
    "GD_TurtleTank_01": {"Body", "Head", "LegFront_L", "LegFront_R", "LegHind_L", "LegHind_R"},
    "GD_BoxTurtleTank_01": {"Body", "Head"},
    "GD_GeckoTank_01": {"Body", "Head", "Tail"},
    "GD_DragonTank_01": {"Body", "Head", "Tail"},
    "GD_SnakeTank_01": {"Head", "Tongue"},
    "GD_TarantulaTank_01": {"Body", "FrontLegs"},
    "GD_AxolotlTank_01": {"Body", "Head", "Tail"},
    "GD_SeahorseTank_01": {"Seahorse1", "Seahorse2"},
    "GD_FrogTank_01": {"Body"},
    "GD_ChameleonTank_01": {"Body", "Head", "Tail", "Eye_L", "Eye_R"},
    "GD_IguanaTank_01": {"Body", "Head", "Tail"},
    "GD_PythonTank_01": {"Head", "Tongue"},
    "GD_TortoiseTank_01": {"Body", "Head"},
    "GD_HermitCrabTank_01": {"Body", "Claws"},
    "GD_ShrimpTank_01": {f"Shrimp{k}" for k in range(1, 5)},
    "GD_NewtTank_01": {"Body", "Head", "Tail"},
    "GD_DartFrogTank_01": {"Frog1", "Frog2"},
    "GD_JumpingSpiderTank_01": {"Body", "FrontLegs"},
    "GD_SnailTank_01": {"Body", "Feelers"},
    "GD_StickInsectTank_01": {"Body"},
    "GD_AntFarm_01": {f"Ant{k}" for k in range(1, 7)},
    "GD_GerbilTank_01": {"Body", "Head", "Tail"},
    "GD_MouseTank_01": {"Body", "Head", "Tail", "Wheel"},
    "GD_BudgieCage_01": {"Body", "Head", "Swing"},
}


def extent(points):
    return [(min(c), max(c)) for c in zip(*points)]


def nodes(name):
    """{node name: (its origin, its own points)} in the model's space; the nodes are only moved, not turned."""
    doc, binary = glbrig.read(MODELS / f"{name}.glb")
    found = {}

    def walk(index, at):
        node = doc["nodes"][index]
        here = tuple(a + b for a, b in zip(at, node.get("translation", (0, 0, 0))))
        points = []
        if "mesh" in node:
            for prim in doc["meshes"][node["mesh"]]["primitives"]:
                points += [tuple(a + b for a, b in zip(here, p)) for p in glbrig.accessor(doc, binary, prim["attributes"]["POSITION"])]
        found[node["name"]] = (here, points)
        for child in node.get("children", ()):
            walk(child, here)
    walk(doc["scenes"][0]["nodes"][0], (0, 0, 0))
    return found


class DeskTanks(unittest.TestCase):
    def test_each_fits_on_a_desk_and_stands_on_it(self):
        for name in ASSETS_TANKS:
            with self.subTest(name):
                tris = triangles(MODELS / f"{name}.glb")
                across, up, deep = extent([p for _swatch, tri in tris for p in tri])
                self.assertLessEqual(len(tris), TRIANGLES)
                self.assertLessEqual(across[1] - across[0], WIDE)
                self.assertLessEqual(up[1], TALL)
                self.assertLessEqual(deep[1] - deep[0], DEEP)
                self.assertAlmostEqual(up[0], 0.0, delta=0.0005)

    def test_what_moves_is_a_part_inside_the_glass(self):
        self.assertEqual(set(MOVES), set(ASSETS_TANKS))
        for name, parts in MOVES.items():
            found = nodes(name)
            self.assertEqual(set(found) - {name}, parts, name)
            across, _up, deep = extent(found[name][1])
            for part in parts:
                with self.subTest(name, part=part):
                    origin, points = found[part]
                    box = extent(points)
                    self.assertGreater(box[0][0], across[0] + GLASS)
                    self.assertLess(box[0][1], across[1] - GLASS)
                    self.assertGreater(box[2][0], deep[0] + GLASS)
                    self.assertLess(box[2][1], deep[1] - GLASS)
                    for at, (low, high) in zip(origin, box):
                        self.assertTrue(low - 0.004 <= at <= high + 0.004, "it turns about a point outside itself")

    def test_nothing_stands_between_you_and_the_animal(self):
        """Seen straight from the front, no more than a third of the animal is behind something else in the tank."""
        for name, parts in MOVES.items():
            with self.subTest(name):
                found = nodes(name)
                body = [p for part in parts for p in found[part][1]]
                solid = [tri for swatch, tri in triangles(MODELS / f"{name}.glb") if swatch not in (133, 136, 154)]
                near = max(p[2] for p in body)
                blocks = [tri for tri in solid if min(p[2] for p in tri) > near + 0.001]
                hidden = sum(any(_covers(tri, p) for tri in blocks) for p in body)
                self.assertLess(hidden, len(body) / 3)

    def test_nothing_flickers(self):
        for name in ASSETS_TANKS:
            with self.subTest(name):
                self.assertEqual(flicker(triangles(MODELS / f"{name}.glb")), [])

    def test_a_shell_has_the_same_pattern_on_both_sides(self):
        for name in ("GD_TurtleTank_01", "GD_BoxTurtleTank_01", "GD_TortoiseTank_01"):
            with self.subTest(name):
                origin, points = nodes(name)["Body"]
                own = {tuple(round(c, 5) for c in p) for p in points}
                sides = ({}, {})
                for swatch, tri in triangles(MODELS / f"{name}.glb"):
                    if all(tuple(round(c, 5) for c in p) in own for p in tri):
                        half = sides[sum(p[2] for p in tri) / 3 > origin[2]]
                        key = swatch, _faces_ahead(tri)
                        half[key] = half.get(key, 0.0) + _area(tri)
                self.assertEqual(set(sides[0]), set(sides[1]))
                for swatch, area in sides[0].items():
                    self.assertAlmostEqual(area, sides[1][swatch], delta=0.00004, msg=f"swatch {swatch}")

    def test_every_one_has_color_options(self):
        self.assertEqual(set(PAINTS_TANKS), set(ASSETS_TANKS))


def _faces_ahead(tri):
    u, v = ([b - a for a, b in zip(tri[0], tri[k])] for k in (1, 2))
    return u[1] * v[2] - u[2] * v[1] > 0


def _area(tri):
    u, v = ([b - a for a, b in zip(tri[0], tri[k])] for k in (1, 2))
    return sum((u[i] * v[j] - u[j] * v[i]) ** 2 for i, j in ((0, 1), (1, 2), (2, 0))) ** 0.5 / 2


def _covers(tri, point):
    """Whether a triangle covers a point, seen along the depth."""
    signs = [(b[0] - a[0]) * (point[1] - a[1]) - (b[1] - a[1]) * (point[0] - a[0]) for a, b in zip(tri, tri[1:] + tri[:1])]
    return all(s > 0 for s in signs) or all(s < 0 for s in signs)


if __name__ == "__main__":
    unittest.main()
