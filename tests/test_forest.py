"""The campground forest conifers (docs/assets/briefs/campground-trees.md), read from their committed GLBs.

Each near tree is one mesh within its triangle budget, sound as test_nature's models are, and rooted half a meter into the ground. Each
has a far version within its own triangle limit that passes for it at 30 m in every color template (the three numbers of tests/farlod.py).
"""
import json
import unittest
from functools import lru_cache
from multiprocessing import Pool

from tests import farlod
from tests.glbrig import read
from tests.test_furniture_hinges import ROOT
from tests.test_nature import Solid, coloured, faults, holds, loose, slivers, solids, welded

NUMBERS = ("02", "03", "04", "05", "06")
NEAR_TRIANGLES = 400
FAR_TRIANGLES = {"02": 40, "03": 80, "04": 80, "05": 40, "06": 40}
WORKERS = 4
ROOT_DEPTH = 0.5
TIP_DEPTH = 0.3         # a far trunk ends inside a bough, at least this far under the top of its crown
CLOSE = 0.05            # how far the mean color and the covered area may be from the near model's, as a share
OVERLAP = 0.85           # the mean of the four sides
SIDE_OVERLAP = 0.80      # and each side alone: the far tree also casts the near one's shadow
PATHSIDE = ("03", "04")   # trees that stand beside paths: nothing but trunk below CLEAR
CLEAR, TRUNK = 2.2, 0.65  # meters: the clear height, and how far from the axis the foot of a trunk may reach
# width, depth, height in meters (above the ground; the root is extra)
SIZES = {
    "02": (1.7, 1.6, 3.2), "03": (6.5, 5.9, 21.0), "04": (6.3, 6.3, 15.1), "05": (2.9, 3.0, 12.2), "06": (1.8, 1.55, 8.0),
}
SPEC = {f"NT_Conifer{far}_{number}": SIZES[number] for number in NUMBERS for far in ("", "Far")}


def path(aid):
    return ROOT / "site" / "models" / f"{aid}.glb"


@lru_cache(maxsize=None)
def manifest():
    data = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
    return {a["id"]: a for a in data["assets"]}


def size_faults(tris, size):
    """A tree's size: the height above the ground within 5 %, the spread within 20 %."""
    spans = [max(p[k] for t in tris for p in t) - min(p[k] for t in tris for p in t) for k in (0, 2)]
    height = max(p[1] for t in tris for p in t)
    out = [f"the height is {height:.2f}, not {size[2]}"] if abs(height - size[2]) > 0.05 * size[2] else []
    return out + [f"the spread is {got:.2f}, not {want}" for got, want in zip(spans, size) if abs(got - want) > 0.2 * want]


def drawn(aid):
    """The triangle seen in every pixel from the four sides, and the palette cell of each triangle."""
    tris, cells = coloured(path(aid))
    numbered = [(tri, i) for i, tri in enumerate(tris)]
    return tris, cells, [farlod.draw(numbered, side) for side in farlod.SIDES]


def templates(aid):
    """Every color template of a model as {palette index: palette index}; the first is the model as it is."""
    names = [name for name, _ in farlod.paints.palette_entries()]
    return [{}] + [{int(k): names.index(_name_of(v)) for k, v in preset["swap"].items()}
                   for preset in manifest()[aid].get("paints", [])[1:]]


def _name_of(color):
    return next(name for name, hexed in farlod.paints.palette_entries() if hexed.lstrip("#").lower() == color.lstrip("#").lower())


def mean_color(view, swap):
    tris, cells, images = view
    turned = [swap.get(row * 16 + column, row * 16 + column) for column, row in cells]
    lit = farlod.swatches(tris, [(k % 16, k // 16) for k in turned])
    seen = [lit[i][1] for image in images for i in image.values()]
    return [sum(color[k] for color in seen) / len(seen) for k in range(3)]


def compare(number):
    """(worst color difference over the templates, area difference, overlap, worst side's overlap) of a far tree against its near one."""
    near_id, far_id = f"NT_Conifer_{number}", f"NT_ConiferFar_{number}"
    near, far = drawn(near_id), drawn(far_id)
    color = 0.0
    for swap, far_swap in zip(templates(near_id), templates(far_id)):
        a, b = mean_color(near, swap), mean_color(far, far_swap)
        color = max(color, *(abs(y - x) / x for x, y in zip(a, b)))
    areas = [sum(map(len, view[2])) for view in (near, far)]
    overlaps = [len(a.keys() & b.keys()) / len(a.keys() | b.keys()) for a, b in zip(near[2], far[2])]
    return color, abs(areas[1] - areas[0]) / areas[0], sum(overlaps) / len(overlaps), min(overlaps)


class Forest(unittest.TestCase):
    def test_triangle_budgets(self):
        for aid in SPEC:
            with self.subTest(aid):
                self.assertLessEqual(len(coloured(path(aid))[0]), FAR_TRIANGLES[aid[-2:]] if "Far" in aid else NEAR_TRIANGLES)

    def test_trunks_beside_paths_are_clear(self):
        for number in PATHSIDE:
            for aid in (f"NT_Conifer_{number}", f"NT_ConiferFar_{number}"):
                with self.subTest(aid):
                    low = [p for tri in coloured(path(aid))[0] for p in tri if p[1] < CLEAR]
                    self.assertLessEqual(max((p[0] ** 2 + p[2] ** 2) ** 0.5 for p in low), TRUNK)
                    self.assertGreaterEqual(min(p[1] for tri in coloured(path(aid))[0] for p in tri
                                                if (p[0] ** 2 + p[2] ** 2) ** 0.5 > TRUNK), CLEAR)

    def test_one_mesh_one_material_nothing_moves(self):
        for aid in SPEC:
            with self.subTest(aid):
                doc, _ = read(path(aid))
                self.assertEqual(len(doc["meshes"]), 1)
                self.assertEqual(len(doc["meshes"][0]["primitives"]), 1)
                self.assertEqual(len(doc["materials"]), 1)
                self.assertEqual(len(doc["nodes"]), 1)
                self.assertNotIn("animations", doc)

    def test_sound_rooted_and_to_size(self):
        for aid, size in SPEC.items():
            with self.subTest(aid):
                tris, colors = coloured(path(aid))
                self.assertEqual(faults(tris, (None, None, None), colours=colors, root=ROOT_DEPTH), [])
                self.assertEqual(slivers(welded(tris)), [])
                self.assertEqual(size_faults(tris, size), [])

    def test_no_piece_hangs_free(self):
        for aid in SPEC:
            with self.subTest(aid):
                parts = [Solid(part) for part in solids(welded(coloured(path(aid))[0]))]
                self.assertEqual(loose(parts, False, False), {})

    def test_every_far_trunk_ends_inside_the_crown(self):
        for aid in SPEC:
            if "Far" not in aid:
                continue
            with self.subTest(aid):
                tris, colors = coloured(path(aid))
                bark = colors[min(range(len(tris)), key=lambda i: min(p[1] for p in tris[i]))]     # the foot is the trunk's
                trunk, crown = (max(p[1] for tri, c in zip(tris, colors) for p in tri if (c == bark) == wood) for wood in (True, False))
                self.assertGreater(crown - trunk, TIP_DEPTH)
                tip = max((p for tri, c in zip(tris, colors) for p in tri if c == bark), key=lambda p: p[1])
                boughs = [Solid(part) for part in solids(welded([tri for tri, c in zip(tris, colors) if c != bark]))]
                self.assertTrue(any(holds(bough, tip) for bough in boughs), "the trunk's tip is in the open")

    def test_the_far_tree_is_a_variant_of_the_near_one(self):
        for number in NUMBERS:
            near = manifest()[f"NT_Conifer_{number}"]
            self.assertIn(f"NT_ConiferFar_{number}", json.dumps(near.get("variants")))

    def test_every_template_changes_every_needle_zone(self):
        for aid in SPEC:
            paints = manifest()[aid]
            zones = [str(p["swatch"]) for p in paints["paintable"] if p["part"].startswith("Needle")]
            self.assertEqual(len(zones), 2, aid)
            for preset in paints["paints"][1:]:
                self.assertEqual([k for k in zones if k not in preset["swap"]], [], f"{aid} {preset['name']}")

    def test_far_trees_pass_for_the_near_ones(self):
        with Pool(WORKERS) as pool:
            found = pool.map(compare, NUMBERS)
        for number, (color, area, overlap, worst) in zip(NUMBERS, found):
            with self.subTest(number):
                self.assertLessEqual(color, CLOSE)
                self.assertLessEqual(area, CLOSE)
                self.assertGreater(overlap, OVERLAP)
                self.assertGreaterEqual(worst, SIDE_OVERLAP)

    def test_a_different_tree_fails(self):
        got = farlod.compare("NT_Conifer_06", "NT_ConiferFar_02")
        self.assertLess(got["overlap"], OVERLAP)
