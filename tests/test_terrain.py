"""The terrain models (art/scripts/nature_terrain.py): their catalogue rows and, from their GLBs, the brief's rules (group 9 of
docs/assets/briefs/nature-terrain.md): triangle budgets, sizes, closed solids on the floor with nothing loose or hair-thin, modular
ends that are the same outline, and openings a person fits through.

The GLBs are read from site/models, or from the folder TERRAIN_GLB names. Each rule also runs on an input made to break it."""
import os
import re
import sys
import unittest
from pathlib import Path

from tests import test_nature as nature
from tests.glbrig import hit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import catalog  # noqa: E402
import catalog_terrain  # noqa: E402
import paints  # noqa: E402

GLB = Path(os.environ.get("TERRAIN_GLB") or ROOT / "site" / "models")
# id: (triangle budget, (width, depth, height) in metres)
SPEC = {
    "NT_Cliff_01": (437, (3.0, 1.2, 3.0)), "NT_Cliff_02": (437, (3.0, 1.2, 3.0)), "NT_Cliff_Corner_01": (312, (1.2, 1.2, 3.0)),
    "NT_RockArch_01": (450, (5.0, 1.6, 3.6)), "NT_RockArch_02": (450, (3.6, 1.8, 4.2)), "NT_CaveMouth_01": (500, (4.4, 3.0, 3.3)),
    "NT_CaveMouth_02": (450, (4.0, 2.2, 2.2)), "NT_Dune_01": (250, (6.0, 4.5, 1.1)), "NT_Dune_02": (312, (6.0, 2.6, 0.8)),
    "NT_SnowDrift_01": (180, (3.0, 1.8, 0.6)), "NT_SnowDrift_02": (300, (1.8, 1.4, 0.9)), "NT_Crater_01": (500, (5.0, 5.0, 0.5)),
    "NT_Crater_02": (300, (2.2, 2.0, 0.3)), "NT_Hill_Slope_01": (80, (3.0, 3.0, 1.0)),
    "NT_Hill_Corner_01": (80, (3.0, 3.0, 1.0)), "NT_Hill_Mound_01": (200, (4.5, 3.6, 1.0)),
    "NT_MudPatch_01": (250, (2.0, 1.5, 0.05)), "NT_MudPatch_02": (250, (2.4, 1.0, 0.07)),
}
# id: (middle x, width, height, depth of clear floor from the front; None for right through) that a person passes
OPEN = {"NT_RockArch_01": (0.25, 1.2, 2.0, None), "NT_RockArch_02": (0.14, 1.2, 2.0, None),
        "NT_CaveMouth_01": (0.0, 1.2, 2.0, 1.8), "NT_CaveMouth_02": (0.0, 2.0, 1.1, 1.0)}
# (model, axis of the joint (0: glTF x, 2: glTF z), where it is, the back edge to leave out): each group has one outline
CLIFF_ENDS = (("NT_Cliff_01", 0, -1.5), ("NT_Cliff_01", 0, 1.5), ("NT_Cliff_02", 0, -1.5), ("NT_Cliff_02", 0, 1.5),
              ("NT_Cliff_Corner_01", 0, -0.6), ("NT_Cliff_Corner_01", 2, -0.6))
HILL_ENDS = (("NT_Hill_Slope_01", 0, -1.5), ("NT_Hill_Slope_01", 0, 1.5), ("NT_Hill_Corner_01", 0, -1.5),
             ("NT_Hill_Corner_01", 2, -1.5))
CLIFF_BACK, HILL_BACK = 0.6, 99.0      # the cliffs' flat back is not part of the outline


def size_faults(tris, size):
    """Sizes more than 2 cm and 3 % off (width, depth, height); glTF has y up."""
    points = [p for tri in tris for p in tri]
    spans = [max(p[k] for p in points) - min(p[k] for p in points) for k in (0, 2, 1)]
    return [f"{axis} is {got:.3f}, not {want}" for axis, got, want in zip("wdh", spans, size)
            if abs(got - want) > max(0.02, 0.03 * want)]


def budget_faults(tris, budget):
    return [f"{len(tris)} triangles over {budget}"] if len(tris) > budget else []


def shape_faults(tris, colours=None):
    """Off the floor, open, inside out, loose or coplanar solids, and hair-thin triangles."""
    out = nature.faults(tris, (None, None, None), colours=colours)
    thin = nature.slivers(nature.welded(tris))
    return out + ([f"{len(thin)} hair-thin triangles"] if thin else [])


def opening_faults(tris, way):
    """The first ray from the front, over a grid across the way through, that meets something."""
    middle, wide, high, depth = way
    front = max(p[2] for tri in tris for p in tri)
    for i in range(7):
        for j in range(9):
            start = (middle - wide / 2 + wide * i / 6, 0.03 + (high - 0.03) * j / 8, front + 1.0)
            met = [t for t in (hit(start, (0.0, 0.0, -1.0), tri) for tri in tris) if t is not None and t > 0]
            if met and (depth is None or min(met) < 1.0 + depth):
                return [f"blocked at x {start[0]:.2f}, height {start[1]:.2f}"]
    return []


def end_outline(tris, axis, at, back):
    """The outline on the plane where two pieces meet, as (out from the middle of the block, height). The end across z (a corner's
    second one) is turned into the frame of an end across x."""
    out = set()
    for p in (p for tri in tris for p in tri):
        along = -p[2] if axis == 0 else -p[0]
        if abs(p[axis] - at) < 1e-4 and abs(along - back) > 1e-4:
            out.add((round(along, 3), round(p[1], 3)))
    return sorted(out)


def turned_round(outline):
    """An end's outline as the piece shows it after a half turn."""
    return sorted((-along, high) for along, high in outline)


def outline_faults(outlines):
    """The outlines that differ from the first by more than 2 mm, or have too few points to be an end at all."""
    first = outlines[0]

    def same(other):
        return len(other) == len(first) and all(abs(a - c) < 2e-3 and abs(b - d) < 2e-3
                                                for (a, b), (c, d) in zip(first, other))
    if len(first) < 2:
        return ["no outline on the first end"]
    return [f"end {i} differs" for i, other in enumerate(outlines) if not same(other)]


def read(aid):
    return nature.coloured(GLB / f"{aid}.glb")


def cell(swatch):
    """The palette cell of a swatch, as nature.coloured gives it."""
    index = [name for name, _ in paints.palette_entries()].index(swatch)
    return index % 16, index // 16


GRASS_CELLS = (cell("grass"), cell("leaf_dark"))
LIP = 0.65                                               # m: how far below a model's top its turf hangs, at most
AREA = 1e-9                                              # m2: a triangle smaller than this has no area
RIM = 0.02                                               # m: the thinned rim of a piece on open ground, never looked under


def grass_faults(tris, colours):
    """Grass on a face that does not look up and is no part of the hanging lip: below the lip, or in a flat side of the model. A
    face of the rim on the floor is never looked under."""
    points = [p for tri in tris for p in tri]
    top = max(p[1] for p in points)
    sides = [(k, end(p[k] for p in points)) for k in (0, 2) for end in (min, max)]
    out = []
    for (a, b, c), colour in zip(tris, colours):
        n = nature.cross(nature.sub(b, a), nature.sub(c, a))
        if colour not in GRASS_CELLS or n[1] > 0.3 * nature.dot(n, n) ** 0.5 or max(a[1], b[1], c[1]) <= RIM:
            continue
        flat = any(all(abs(p[k] - at) < 1e-4 for p in (a, b, c)) for k, at in sides)
        if flat or min(a[1], b[1], c[1]) < top - LIP:
            out.append(f"grass on a face that does not look up, at height {min(a[1], b[1], c[1]):.2f}")
    return out


def area_faults(tris):
    """Triangles with no area."""
    found = [1 for a, b, c in tris
             if nature.dot(*[nature.cross(nature.sub(b, a), nature.sub(c, a))] * 2) ** 0.5 / 2 < AREA]
    return [f"{len(found)} triangles with no area"] if found else []


class TerrainCatalogue(unittest.TestCase):
    def test_every_model_of_the_script_has_a_row_a_budget_and_a_build(self):
        text = (ROOT / "art" / "scripts" / "nature_terrain.py").read_text(encoding="utf-8")
        built = sorted(set(re.findall(r'"(NT_[A-Za-z0-9_]+)"', text)))
        self.assertEqual(built, sorted(SPEC))
        self.assertEqual(sorted(catalog_terrain.BUILD_TERRAIN["nature_terrain"]["ids"]), built)
        for aid in built:
            self.assertRegex(catalog.ASSETS[aid]["type"], r"^nature/terrain/(cliff|arch|cave|dune|snow|crater|hill|mud)$")

    def test_templates_use_real_swatches(self):
        entries = paints.palette_entries()
        for aid, spec in catalog_terrain.PAINTS_TERRAIN.items():
            with self.subTest(aid):
                self.assertIn(aid, catalog_terrain.ASSETS_TERRAIN)
                self.assertGreaterEqual(len(paints.resolve(spec, entries)[1]), 2)


@unittest.skipUnless(any((GLB / f"{aid}.glb").exists() for aid in SPEC), "the terrain GLBs are not built yet")
class TerrainModels(unittest.TestCase):
    def test_budget_size_and_shape(self):
        for aid, (budget, size) in SPEC.items():
            with self.subTest(aid):
                tris, colours = read(aid)
                self.assertEqual(budget_faults(tris, budget) + size_faults(tris, size) + shape_faults(tris, colours), [])

    def test_grass_lies_on_top(self):
        for aid in [*SPEC, *catalog.BUILD["nature_rocks"]["ids"]]:
            with self.subTest(aid):
                self.assertEqual(grass_faults(*read(aid)), [])

    def test_every_triangle_has_an_area(self):
        for aid in [*SPEC, *WATER_SPEC]:
            with self.subTest(aid):
                self.assertEqual(area_faults(read(aid)[0]), [])

    def test_a_person_gets_through(self):
        for aid, way in OPEN.items():
            with self.subTest(aid):
                self.assertEqual(opening_faults(read(aid)[0], way), [])

    def test_modular_ends_join(self):
        for ends, back in ((CLIFF_ENDS, CLIFF_BACK), (HILL_ENDS, HILL_BACK)):
            with self.subTest(ends[0][0]):
                self.assertEqual(outline_faults([end_outline(read(aid)[0], axis, at, back) for aid, axis, at in ends]), [])


BOX = nature.box((-0.5, 0.0, -0.5), (0.5, 1.0, 0.5))


class TheRulesFail(unittest.TestCase):
    def test_budget(self):
        self.assertEqual(budget_faults(BOX, 12), [])
        self.assertTrue(budget_faults(BOX, 11))

    def test_size(self):
        self.assertEqual(size_faults(BOX, (1.0, 1.0, 1.0)), [])
        self.assertEqual(len(size_faults(BOX, (1.1, 1.0, 0.9))), 2)

    def test_shape(self):
        self.assertEqual(shape_faults(BOX), [])
        for expect, tris in (("foot", nature.box((-0.5, 0.1, -0.5), (0.5, 1.1, 0.5))), ("open", BOX[1:]),
                             ("inside out", [tri[::-1] for tri in BOX]),
                             ("touches nothing", BOX + nature.box((0.7, 0.3, 0.0), (0.9, 0.5, 0.2))),
                             ("hair-thin", BOX + [((0.0, 1.0, 0.0), (0.4, 1.0, 0.0), (0.2, 1.0, 0.0001))])):
            found = shape_faults(tris)
            self.assertTrue(any(expect in f for f in found), (expect, found))

    def test_grass(self):
        def faults_of(tris):
            return grass_faults(tris, [GRASS_CELLS[0]] * len(tris))
        def on(axis, at):                                    # the box's two triangles in one of its sides
            return [t for t in BOX if all(abs(p[axis] - at) < 1e-9 for p in t)]

        def in_box(tri):                                     # one grass triangle among faces of another colour
            return grass_faults(BOX + [tri], [(0, 0)] * len(BOX) + [GRASS_CELLS[1]])
        self.assertEqual(faults_of(on(1, 1.0) + on(1, 0.0)), [])                  # the top, and what lies on the floor
        self.assertTrue(faults_of(on(2, -0.5)))                                   # a back wall
        lip = ((0.0, 0.8, 0.3), (0.2, 0.8, 0.3), (0.1, 0.7, 0.4))                 # high up, looking down
        self.assertEqual(in_box(lip), [])
        self.assertTrue(in_box(tuple((x, y - 0.6, z) for x, y, z in lip)))        # the same low down
        self.assertTrue(in_box(((-0.5, 0.8, 0.0), (-0.5, 0.7, 0.1), (-0.5, 0.8, 0.2))))        # in a flat end

    def test_area(self):
        self.assertEqual(area_faults(BOX), [])
        self.assertTrue(area_faults(BOX + [((0.0, 1.0, 0.0), (0.2, 1.0, 0.0), (0.4, 1.0, 0.0))]))

    def test_a_lopsided_end(self):
        even = [(-0.5, 0.0), (0.0, 0.4), (0.5, 0.0)]
        self.assertEqual(outline_faults([even, turned_round(even)]), [])
        lopsided = [(-0.4, 0.0), (0.2, 0.4), (0.7, 0.0)]
        self.assertTrue(outline_faults([lopsided, turned_round(lopsided)]))

    def test_opening(self):
        posts = nature.box((-1.0, 0.0, -0.5), (-0.7, 2.5, 0.5)) + nature.box((0.7, 0.0, -0.5), (1.0, 2.5, 0.5))
        way = (0.0, 1.2, 2.0, None)
        self.assertEqual(opening_faults(posts, way), [])
        self.assertTrue(opening_faults(posts + nature.box((-0.8, 1.8, -0.2), (0.8, 2.2, 0.2)), way))
        deep = posts + nature.box((-0.8, 0.0, -0.5), (0.8, 2.5, -0.4))
        self.assertTrue(opening_faults(deep, way))
        self.assertEqual(opening_faults(deep, (0.0, 1.2, 2.0, 0.5)), [])

    def test_ends(self):
        joined = [end_outline(BOX, 0, at, HILL_BACK) for at in (-0.5, 0.5)]
        self.assertEqual(outline_faults(joined), [])
        low = end_outline(nature.box((-0.5, 0.0, -0.5), (0.5, 0.9, 0.5)), 0, 0.5, HILL_BACK)
        self.assertTrue(outline_faults([joined[0], low]))
        self.assertTrue(outline_faults([end_outline(BOX, 0, 2.0, HILL_BACK)] * 2))


# ---- ground cover and the water's edge (art/scripts/nature_water.py, group 10) -------------------------------------------------
# id: (triangle budget, (width, depth, height) in metres; None where the brief gives no number)
WATER_SPEC = {
    "NT_Lichen_01": (350, (0.4, 0.35, 0.12)), "NT_Lichen_02": (350, (0.55, 0.46, 0.5)), "NT_Sapling_01": (500, (None, None, 1.6)),
    "NT_Sapling_02": (120, (None, None, 0.25)), "NT_SteppingStones_01": (300, (0.5, 2.4, 0.06)),
    "NT_SteppingStones_02": (250, (0.6, 1.8, 0.3)), "NT_RockPool_01": (600, (1.6, 1.3, 0.35)),
    "NT_RockPool_02": (450, (0.9, 0.7, 0.2)), "NT_Shore_Straight_01": (200, (3.0, 3.0, 0.3)),
    "NT_Shore_Corner_01": (200, (3.0, 3.0, 0.3)), "NT_BeaverDam_01": (1200, (3.0, 1.4, 0.9)),
    "NT_BeaverDam_02": (900, (1.8, 1.4, None)),
}
SCATTERED = ("NT_SteppingStones_01", "NT_SteppingStones_02")       # stones lying apart
SHORE_ENDS = (("NT_Shore_Straight_01", 0, -1.5), ("NT_Shore_Straight_01", 0, 1.5), ("NT_Shore_Corner_01", 0, -1.5),
              ("NT_Shore_Corner_01", 2, -1.5))
DAM_ENDS = (("NT_BeaverDam_01", 0, -1.5), ("NT_BeaverDam_01", 0, 1.5), ("NT_BeaverDam_02", 0, -0.9))
CLEAR_WATER = (8, 8)                                     # the palette cell of `clear_water`
# places (x, z) where one looks down through the water at bare floor
FLOOR_AT = {"NT_RockPool_01": ((0.0, -0.02),), "NT_RockPool_02": ((-0.11, 0.08),),
            "NT_Shore_Straight_01": ((0.0, 1.0), (-1.2, 1.3)), "NT_Shore_Corner_01": ((0.5, 0.8),)}
DEPTH = 0.03                                             # m of water over that floor, at least


def water_faults(tris, colours, places):
    """No water, water that no wall holds, or less than DEPTH of it over the floor at one of `places`."""
    welded = nature.welded(tris)
    colour_of = dict(zip(welded, colours))
    parts = [nature.Solid(part) for part in nature.solids(welded)]
    wet = [part for part in parts if any(colour_of.get(tri) == CLEAR_WATER for tri in part.tris)]
    if not wet:
        return ["no water"]
    dry = [part for part in parts if part not in wet]
    out = [] if all(any(nature.touches(a, b) for b in dry) for a in wet) else ["water that no wall holds"]
    surface = max(p[1] for part in wet for tri in part.tris for p in tri)
    floor = [tri for part in dry for tri in part.tris]
    for x, z in places:
        under = [t for t in (hit((x, surface + 0.001, z), (0.0, -1.0, 0.0), tri) for tri in floor) if t is not None and t > 0]
        depth = min(under, default=0.0) - 0.001
        if depth < DEPTH:
            out.append(f"water {depth:.3f} deep at {x}, {z}")
    return out


class WaterCatalogue(unittest.TestCase):
    def test_every_model_of_the_script_has_a_row_a_budget_and_a_build(self):
        text = (ROOT / "art" / "scripts" / "nature_water.py").read_text(encoding="utf-8")
        built = sorted(set(re.findall(r'"(NT_[A-Za-z0-9_]+)"', text)))
        self.assertEqual(built, sorted(WATER_SPEC))
        self.assertEqual(sorted(catalog_terrain.BUILD_TERRAIN["nature_water"]["ids"]), built)
        for aid in built:
            self.assertRegex(catalog.ASSETS[aid]["type"],
                             r"^nature/(ground/lichen|ground/stepping-stones|plants/sapling|water/rock-pool|water/shore|water/beaver-dam)$")


@unittest.skipUnless(any((GLB / f"{aid}.glb").exists() for aid in WATER_SPEC), "the water GLBs are not built yet")
class WaterModels(unittest.TestCase):
    def test_budget_size_and_shape(self):
        for aid, (budget, size) in WATER_SPEC.items():
            with self.subTest(aid):
                tris, colours = read(aid)
                found = nature.faults(tris, size, scattered=aid in SCATTERED, colours=colours)
                self.assertEqual(budget_faults(tris, budget) + found, [])

    def test_the_broken_dam_fits_both_ends(self):
        for aid, axis, at in DAM_ENDS:
            with self.subTest(f"{aid} at {at}"):
                end = end_outline(read(aid)[0], axis, at, HILL_BACK)
                self.assertEqual(outline_faults([end, turned_round(end)]), [])

    def test_water_lies_over_its_floor(self):
        for aid, places in FLOOR_AT.items():
            with self.subTest(aid):
                self.assertEqual(water_faults(*read(aid), places), [])

    def test_modular_ends_join(self):
        for ends in (SHORE_ENDS, DAM_ENDS):
            with self.subTest(ends[0][0]):
                self.assertEqual(outline_faults([end_outline(read(aid)[0], axis, at, HILL_BACK) for aid, axis, at in ends]), [])


class TheWaterRuleFails(unittest.TestCase):
    def test_water(self):
        floor = nature.box((-1.0, 0.0, -1.0), (1.0, 0.1, 1.0))
        for expect, low, high in (("", 0.095, 0.2), ("deep", 0.095, 0.12), ("no wall", 0.3, 0.4)):
            water = nature.box((-0.5, low, -0.5), (0.5, high, 0.5))
            found = water_faults(floor + water, [(0, 0)] * len(floor) + [CLEAR_WATER] * len(water), ((0.0, 0.0),))
            self.assertEqual(bool(found), bool(expect), (expect, found))
            self.assertTrue(all(expect in f for f in found), (expect, found))
        self.assertEqual(water_faults(floor, [(0, 0)] * len(floor), ()), ["no water"])


if __name__ == "__main__":
    unittest.main()
