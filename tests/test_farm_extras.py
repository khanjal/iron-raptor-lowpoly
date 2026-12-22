"""The farm extras (docs/assets/briefs/farm-extras.md), read from their committed GLBs.

The spruce: the near model within its triangle budget, rooted half a metre into the ground, and a far one of 40 triangles or fewer
whose outline and average colour match it.
"""
import json
import unittest
from math import cos, pi, sin

from tests.glbrig import cross, read, sub
from tests.test_furniture_hinges import ROOT
from tests.test_nature import coloured

NEAR, FAR = "NT_Conifer_01", "NT_ConiferFar_01"
VIEWS = tuple(k * pi / 8 for k in range(8))
CELL = 0.1              # m: the outline is sampled on this grid
OVERLAP = 0.8           # share of the joined outline that both have, mean over the views
COLOUR = 0.12           # how far the far model's share of the lighter green may be from the near one's


def model(aid):
    return coloured(ROOT / "site" / "models" / f"{aid}.glb")


def entry(aid):
    manifest = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
    return next(a for a in manifest["assets"] if a["id"] == aid)


def flat(tri, turn):
    """A triangle as seen from the side after turning the model by `turn` (glTF: y is up)."""
    return [(p[0] * cos(turn) + p[2] * sin(turn), p[1]) for p in tri]


def inside(point, tri):
    sides = [(b[0] - a[0]) * (point[1] - a[1]) - (b[1] - a[1]) * (point[0] - a[0]) for a, b in zip(tri, tri[1:] + tri[:1])]
    return all(v >= 0 for v in sides) or all(v <= 0 for v in sides)


def outline(tris, turn):
    """The grid cells a model covers, seen from one side."""
    cells = set()
    for tri in (flat(t, turn) for t in tris):
        xs, ys = [p[0] for p in tri], [p[1] for p in tri]
        for i in range(int(min(xs) / CELL) - 1, int(max(xs) / CELL) + 2):
            for j in range(int(min(ys) / CELL) - 1, int(max(ys) / CELL) + 2):
                if inside(((i + 0.5) * CELL, (j + 0.5) * CELL), tri):
                    cells.add((i, j))
    return cells


def lighter_share(aid):
    """The share of the green surface (by area) in the lighter of its two greens."""
    tris, colours = model(aid)
    names = {p["swatch"]: p["part"] for p in entry(aid)["paintable"]}
    areas = {}
    for tri, cell in zip(tris, colours):
        normal = cross(sub(tri[1], tri[0]), sub(tri[2], tri[0]))
        swatch = cell[1] * 16 + cell[0]
        if normal[1] > 0:                                       # what looks up is what is seen from a player's height
            areas[names[swatch]] = areas.get(names[swatch], 0.0) + sum(v * v for v in normal) ** 0.5
    return areas["Needle tips"] / (areas["Needle tips"] + areas["Needles"])


class Spruce(unittest.TestCase):
    def test_triangle_budgets(self):
        self.assertLessEqual(len(model(NEAR)[0]), 400)
        self.assertLessEqual(len(model(FAR)[0]), 40)

    def test_one_mesh_one_material_nothing_moves(self):
        for aid in (NEAR, FAR):
            doc = read(ROOT / "site" / "models" / f"{aid}.glb")[0]
            self.assertEqual((len(doc["meshes"]), len(doc["meshes"][0]["primitives"]), len(doc["materials"])), (1, 1, 1), aid)
            self.assertEqual(entry(aid)["parts"], {}, aid)

    def test_height_and_root(self):
        for aid in (NEAR, FAR):
            heights = [p[1] for tri in model(aid)[0] for p in tri]
            self.assertTrue(9.0 <= max(heights) <= 11.0, aid)
            self.assertAlmostEqual(min(heights), -0.5, delta=0.002)

    def test_trunk_is_as_thick_as_a_spruce(self):
        for aid in (NEAR, FAR):
            foot = [p for tri in model(aid)[0] for p in tri if p[1] < -0.49]
            width = max(2 * (p[0] ** 2 + p[2] ** 2) ** 0.5 for p in foot)
            self.assertTrue(0.35 <= width <= 0.62, f"{aid}: {width}")

    def test_far_outline_matches_the_near_one(self):
        shares = []
        for turn in VIEWS:
            near, far = outline(model(NEAR)[0], turn), outline(model(FAR)[0], turn)
            shares.append(len(near & far) / len(near | far))
        self.assertGreater(sum(shares) / len(shares), OVERLAP)

    def test_far_colour_matches_the_near_one(self):
        self.assertAlmostEqual(lighter_share(NEAR), lighter_share(FAR), delta=COLOUR)


if __name__ == "__main__":
    unittest.main()
