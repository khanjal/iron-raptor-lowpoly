"""The farm extras (docs/assets/briefs/farm-extras.md), read from their committed GLBs.

The spruce: the near model within its triangle budget, rooted half a metre into the ground, and a far one of 40 triangles or fewer
whose outline and average colour match it. The rest: sizes and budgets, hedges that hide someone crouching, a corn row that
repeats, moving parts that stay clear at both ends, slots with nothing in them, and letters that read from outside.
"""
import json
import unittest
from itertools import product
from math import cos, pi, radians, sin

from tests import farlod
from tests.glbrig import accessor, hit, read
from tests.test_furniture_hinges import ROOT, add, rotate
from tests.test_nature import coloured, solids, welded

NEAR, FAR = "NT_Conifer_01", "NT_ConiferFar_01"
FAR_PAIRS = ((NEAR, FAR),)
CLOSE = 0.05            # how far the mean colour and the covered area may be from the near model's, as a share
OVERLAP = 0.85          # share of the joined outline that both have, mean over the four sides


def model(aid):
    return coloured(ROOT / "site" / "models" / f"{aid}.glb")


def entry(aid):
    manifest = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
    return next(a for a in manifest["assets"] if a["id"] == aid)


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


class FarVersions(unittest.TestCase):
    """Every model with a distant version: the three numbers of tests/farlod.py, seen from four sides at 30 m."""

    def test_distant_models_pass_for_the_near_ones(self):
        for near, far in FAR_PAIRS:
            with self.subTest(far):
                got = farlod.compare(near, far)
                self.assertLess(got["colour"], CLOSE, got)
                self.assertLess(got["area"], CLOSE, got)
                self.assertGreater(got["overlap"], OVERLAP, got)

    def test_a_different_tree_fails(self):
        got = farlod.compare(NEAR, "FM_TreePine_01")
        self.assertLess(got["overlap"], OVERLAP)


HEDGES = ("NT_Hedge_01", "NT_Hedge_02", "NT_Hedge_03")
PLANTS = ("NT_CornStalk_01", "NT_CornStalk_02", "NT_CornStalk_03", "NT_CornStalk_Young_01")
HEIGHTS = {"GT_Bucket_01": (0.40, 0.48), "NT_CornStalk_01": (2.1, 2.5), "NT_CornStalk_02": (2.1, 2.5),
           "NT_CornStalk_03": (2.1, 2.5), "NT_CornStalk_Young_01": (1.1, 1.3), "NT_Hedge_01": (1.2, 1.6), "NT_Hedge_02": (1.2, 1.6),
           "NT_Hedge_03": (1.2, 1.6), "GL_ServicePole_01": (5.0, 6.0), "GR_PlankBridge_01": (0.25, 0.4)}
CROUCH, SHOULDERS = 1.05, 0.6                   # someone crouching behind a hedge
MOVING = ("GT_Bucket_01", "GC_FeedBin_01", "GL_PhoneBox_01")
HINGE_ROOM = 0.06                               # m: this near its axis a part may run into what carries it
HANGING_SLOTS = ("Hook", "Tool")                # their clear height is below the point, not above it
SHARED = {"GC_MilkCanStand_01": ("Can1", "GT_MilkCan_01"), "GC_FeedBin_01": ("BinLeft", "GT_FeedSack_01")}


def points(aid):
    return [p for tri in model(aid)[0] for p in tri]


def shown(origin, way, tris):
    return any((hit(origin, way, tri) or -1) > 0 for tri in tris)


def holes(aid):
    """The places behind a hedge that show through it, seen from eight sides."""
    tris, found = model(aid)[0], []
    widths = [i * SHOULDERS / 12 - SHOULDERS / 2 for i in range(13)]
    heights = [0.03 + j * (CROUCH - 0.03) / 14 for j in range(15)]
    for k, u, y in product(range(8), widths, heights):
        way = (cos(k * pi / 4), 0.0, sin(k * pi / 4))
        origin = (-way[2] * u - way[0] * 5, y, way[0] * u - way[2] * 5)
        if not shown(origin, way, tris):
            found.append((k * 45, round(u, 2), round(y, 2)))
    return found


def pieces_of(aid):
    """(triangles of the body, {role: (triangles about the pivot, pivot)}) of a model with moving parts, glTF axes."""
    doc, blob = read(ROOT / "site" / "models" / f"{aid}.glb")
    body, parts = [], {}
    for node in doc["nodes"]:
        if "mesh" not in node:
            continue
        tris = []
        for prim in doc["meshes"][node["mesh"]]["primitives"]:
            verts = accessor(doc, blob, prim["attributes"]["POSITION"])
            order = [i[0] for i in accessor(doc, blob, prim["indices"])]
            tris += [tuple(verts[i] for i in order[k:k + 3]) for k in range(0, len(order), 3)]
        if node["name"] in entry(aid)["parts"]:
            parts[node["name"]] = (tris, tuple(node.get("translation", (0, 0, 0))))
        else:
            body += tris
    return body, parts


def off_axis(point, pivot, axis):
    d = [a - b for a, b in zip(point, pivot)]
    along = sum(a * b for a, b in zip(d, axis))
    return sum((a - along * b) ** 2 for a, b in zip(d, axis)) ** 0.5


def crossings(start, end, faces):
    """The places where the edge from `start` to `end` runs through one of `faces`."""
    way = tuple(q - p for p, q in zip(start, end))
    along = (hit(start, way, face) for face in faces)
    return [tuple(p + t * w for p, w in zip(start, way)) for t in along if t is not None and 0 <= t <= 1]


def cuts(aid, role, angle):
    """Where the edges of a part turned by `angle` degrees run through the body, away from its hinge."""
    body, parts = pieces_of(aid)
    tris, pivot = parts[role]
    axis = entry(aid)["parts"][role]["axis"]
    half = radians(angle) / 2
    turn = (*(a * sin(half) for a in axis), cos(half))
    found = []
    for tri in tris:
        a, b, c = (add(rotate(turn, v), pivot) for v in tri)
        for start, end in ((a, b), (b, c), (c, a)):
            found += [at for at in crossings(start, end, body) if off_axis(at, pivot, axis) > HINGE_ROOM]
    return found


def cut_off(shape, k, bound, sign):
    """The part of a polygon on the `sign` side of the plane where coordinate k is `bound`."""
    kept = []
    for a, b in zip(shape, shape[1:] + shape[:1]):
        inside = [(p[k] - bound) * sign > 0 for p in (a, b)]
        if inside[0]:
            kept.append(a)
        if inside[0] != inside[1]:
            share = (bound - a[k]) / (b[k] - a[k])
            kept.append(tuple(p + share * (q - p) for p, q in zip(a, b)))
    return kept


def clipped_area(tri, low, high):
    """Whether any of a triangle lies inside the box from `low` to `high`."""
    shape = list(tri)
    for k in range(3):
        for bound, sign in ((low[k], 1), (high[k], -1)):
            shape = cut_off(shape, k, bound, sign)
    return bool(shape)


def slots(aid):
    doc = json.loads((ROOT / "art" / "data" / "interactions.json").read_text(encoding="utf-8"))["props"]
    return doc[aid]["slots"]


class FarmModels(unittest.TestCase):
    def test_heights(self):
        for aid, (low, high) in HEIGHTS.items():
            tall = max(p[1] for p in points(aid)) - min(p[1] for p in points(aid))
            self.assertTrue(low <= tall <= high, f"{aid}: {tall:.3f}")

    def test_triangle_budgets(self):
        for aid in PLANTS:
            self.assertLess(len(model(aid)[0]), 60, aid)
        self.assertLess(len(model("NT_CornRow_01")[0]), 600)
        for aid in HEDGES:
            self.assertTrue(150 <= len(model(aid)[0]) <= 350, aid)

    def test_a_crouching_person_is_hidden(self):
        for aid in HEDGES:
            self.assertEqual(holes(aid), [], aid)

    def test_something_low_hides_nobody(self):
        self.assertTrue(holes("NT_CornFlat_01"))

    def test_two_clipped_hedges_join(self):
        first = model("NT_Hedge_03")[0]
        row = first + [tuple((x + 2.0, y, z) for x, y, z in tri) for tri in first]
        for x, y in product((0.701 + 0.05 * i for i in range(13)), (0.05 + 0.1 * j for j in range(11))):
            self.assertTrue(shown((x, y, -5.0), (0.0, 0.0, 1.0), row), (x, y))      # no gap where the two meet

    def test_the_corn_row_repeats(self):
        stalks = [s for s in solids(welded(model("NT_CornRow_01")[0]))
                  if min(p[1] for t in s for p in t) < 0.01 and max(p[1] for t in s for p in t) > 1.5]
        middles = sorted(sum(p[0] for t in s for p in t if p[1] < 0.01) / sum(1 for t in s for p in t if p[1] < 0.01)
                         for s in stalks)
        self.assertEqual(len(middles), 10)
        for k, x in enumerate(middles):                       # 0.3 m apart, and 0.3 m from the first of the next strip
            self.assertAlmostEqual(x, -1.35 + 0.3 * k, delta=0.02)

    def test_moving_parts_are_clear_at_both_ends(self):
        for aid in MOVING:
            for role, part in entry(aid)["parts"].items():
                for angle in (0.0, part["limit"] / 10, part["limit"]):
                    with self.subTest(f"{aid} {role} {angle}"):
                        self.assertEqual(cuts(aid, role, angle), [])
        self.assertTrue(cuts("GL_PhoneBox_01", "Door", 60.0))            # the wrong way, into the box

    def test_slots_are_empty(self):
        for aid in slots_of_the_set():
            body = pieces_of(aid)[0]
            for name, slot in slots(aid).items():
                (x, y, z), (w, d, h) = slot["position"], slot["size"]
                foot = z - h if name.startswith(HANGING_SLOTS) else z
                low, high = (x - w / 2 + 0.03, foot + 0.02, -y - d / 2 + 0.03), (x + w / 2 - 0.03, foot + h - 0.02, -y + d / 2 - 0.03)
                if name.startswith(HANGING_SLOTS):
                    low, high = (low[0] + 0.05, low[1], max(low[2], 0.16)), (high[0] - 0.05, high[1] - 0.05, high[2])
                with self.subTest(f"{aid} {name}"):
                    self.assertFalse(any(clipped_area(tri, low, high) for tri in body))

    def test_the_old_can_and_sack_fit(self):
        for aid, (name, thing) in SHARED.items():
            width, height, depth = entry(thing)["size"]
            w, d, h = slots(aid)[name]["size"]
            self.assertTrue(width <= w and depth <= d and height <= h, aid)

    def test_letters_read_from_outside_on_both_sides(self):
        tris, cells = model("GV_Van_Fbi_01")
        white = next(i for i, (name, _) in enumerate(farlod.paints.palette_entries()) if name == "paint_white")
        sides = {1: [], -1: []}
        for tri, cell in zip(tris, cells):
            xs = [p[0] for p in tri]
            if cell[1] * 16 + cell[0] == white and max(xs) - min(xs) < 1e-4 and abs(xs[0]) > 0.9 and min(p[1] for p in tri) > 1.0:
                sides[1 if xs[0] > 0 else -1].append(tri)
        shapes = []
        for side, found in sides.items():
            # what a reader outside sees as rightward is -z (glTF) on the side at +x, +z on the other
            flat = [[(-side * p[2], p[1]) for p in tri] for tri in found]
            left = min(u for tri in flat for u, _ in tri)
            shapes.append([[(u - left, v) for u, v in tri] for tri in flat])
        for shape in shapes:
            self.assertAlmostEqual(max(u for tri in shape for u, _ in tri), 0.875, delta=0.01)
            stem, arms = area_between(shape, 0.0, 0.08), area_between(shape, 0.17, 0.25)
            self.assertGreater(stem, 2 * arms)                   # the F's upright is on its left


def slots_of_the_set():
    return ("GC_Pegboard_01", "GC_ToolRack_01", "GC_ShopShelf_01", "GC_WoodShelf_01", "GC_FeedBin_01", "GC_SaddleRack_01",
            "GC_MilkCanStand_01")


def area_between(flat, low, high):
    """The area of the flat triangles whose middles lie between two u values."""
    total = 0.0
    for a, b, c in flat:
        if low <= (a[0] + b[0] + c[0]) / 3 < high:
            total += abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) / 2
    return total


if __name__ == "__main__":
    unittest.main()
