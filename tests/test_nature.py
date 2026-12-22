"""The nature and terrain models (NT_ ids), read from their committed GLBs: each stands on the floor or hangs from its mount, every
solid is closed and right side out, nothing floats loose and the size is the brief's (docs/assets/briefs/nature.md)."""
import json
import unittest

from tests.glbrig import cross, dot, hit, sub
from tests.test_furniture_hinges import ROOT, triangles

MOUNT = 0.002       # m: how near the floor, or a hanging model's mount, a model has to reach
SHARE = 0.15        # how far a size may be from the brief's
HANGING = ("nature/cave/stalactite", "nature/ice/icicles")
SCATTERED = ("NT_Pebbles_01", "NT_LilyPad_01")      # loose stones or pads lying apart: each on the floor
RAY = (0.3713, 0.5571, 0.7431)
# width, depth, height in metres, as the brief's table has them; None where it gives no number
SIZES = {
    "NT_Boulder_01": (1.5, 1.2, 1.0), "NT_Boulder_02": (1.7, 1.2, 1.3), "NT_Boulder_03": (2.0, 1.3, 1.1),
    "NT_RockCluster_01": (1.8, 1.4, 0.7), "NT_RockCluster_02": (1.6, 1.2, 1.3), "NT_FlatStone_01": (0.55, 0.42, 0.07),
    "NT_FlatStone_02": (0.6, 0.5, 0.2), "NT_Pebbles_01": (0.45, None, None), "NT_Pebbles_02": (0.22, 0.2, 0.36),
    "NT_Stalagmite_01": (0.45, 0.45, 1.1), "NT_Stalagmite_02": (0.9, 0.7, 0.8), "NT_Stalactite_01": (0.8, 0.5, 0.9),
    "NT_Stalactite_02": (0.9, 0.25, 0.6), "NT_IceBlock_01": (1.02, 0.51, 0.25), "NT_IceBlock_02": (0.7, 0.5, 0.45),
    "NT_Icicles_01": (1.0, None, 0.55), "NT_Icicles_02": (0.4, None, 0.8),
    "NT_Log_01": (2.4, None, None), "NT_Log_02": (1.7, None, None), "NT_HollowLog_01": (1.6, 0.55, 0.55),
    "NT_HollowLog_02": (1.3, 0.55, 0.55), "NT_Stump_01": (None, None, 0.42), "NT_Stump_02": (None, None, 1.0),
    "NT_Branch_01": (1.5, None, None), "NT_Branch_02": (1.0, None, None), "NT_LogPile_01": (1.3, 0.42, 0.75),
    "NT_LogPile_02": (1.2, 0.74, 0.6), "NT_Driftwood_01": (1.3, None, None), "NT_Driftwood_02": (0.9, 0.7, 0.65),
    "NT_FlyAgaric_01": (0.15, 0.15, 0.17), "NT_FlyAgaric_02": (None, None, None), "NT_Morel_01": (0.045, 0.045, 0.12),
    "NT_Morel_02": (None, None, 0.11), "NT_BracketFungus_01": (0.8, None, None), "NT_BracketFungus_02": (None, None, 0.8),
    "NT_Puffball_01": (0.32, 0.32, 0.26), "NT_Puffball_02": (None, None, 0.06), "NT_MushroomCluster_01": (0.2, None, 0.14),
    "NT_MushroomCluster_02": (0.16, None, 0.18),
    "NT_Fern_01": (1.1, 1.1, 0.9), "NT_Fern_02": (0.5, 0.5, 0.4), "NT_Reeds_01": (None, None, 2.3),
    "NT_Reeds_02": (None, None, 1.5), "NT_Cattail_01": (None, None, 2.0), "NT_Cattail_02": (None, None, 1.4),
    "NT_LilyPad_01": (None, None, None), "NT_LilyPad_02": (0.3, None, None), "NT_Cactus_Saguaro_01": (None, None, 4.5),
    "NT_Cactus_Saguaro_02": (None, None, 1.6), "NT_Cactus_PricklyPear_01": (1.1, None, 0.9),
    "NT_Cactus_PricklyPear_02": (0.8, None, 0.35), "NT_Tumbleweed_01": (0.7, 0.7, 0.7), "NT_Tumbleweed_02": (0.9, 0.7, 0.45),
}


def models():
    manifest = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
    return [a for a in manifest["assets"] if a["type"].startswith("nature/") and not a["type"].startswith(GRASS) and a["id"].startswith("NT_")]


def welded(tris):
    return [tuple(tuple(round(c, 5) for c in p) for p in tri) for tri in tris]


def edges(tri):
    return [tuple(sorted((tri[i], tri[(i + 1) % 3]))) for i in range(3)]


def solids(tris):
    """The triangles grouped into the parts that are joined edge to edge."""
    by_edge = {}
    for i, tri in enumerate(tris):
        for e in edges(tri):
            by_edge.setdefault(e, []).append(i)
    seen, out = set(), []
    for start in range(len(tris)):
        if start in seen:
            continue
        seen.add(start)
        group, todo = [], [start]
        while todo:
            tri = tris[todo.pop()]
            group.append(tri)
            fresh = [j for e in edges(tri) for j in by_edge[e] if j not in seen]
            seen.update(fresh)
            todo.extend(fresh)
        out.append(group)
    return out


def closed(solid):
    count = {}
    for tri in solid:
        for e in edges(tri):
            count[e] = count.get(e, 0) + 1
    return all(n == 2 for n in count.values())


def volume(solid):
    return sum(dot(a, cross(b, c)) for a, b, c in solid) / 6


def inside(point, solid):
    return sum((hit(point, RAY, tri) or -1) > 0 for tri in solid) % 2 == 1


SLACK = 1e-9        # boxes this far apart cannot touch


def box_of(points):
    xs, ys, zs = zip(*points)
    return min(xs) - SLACK, min(ys) - SLACK, min(zs) - SLACK, max(xs) + SLACK, max(ys) + SLACK, max(zs) + SLACK


def apart(a, b):
    """Whether two boxes (from `box_of`) have nothing in common: then nothing in them can cross."""
    return a[3] < b[0] or b[3] < a[0] or a[4] < b[1] or b[4] < a[1] or a[5] < b[2] or b[5] < a[2]


class Solid:
    """A solid with the boxes round it, its triangles and its edges."""

    def __init__(self, tris):
        self.tris = tris
        self.box = box_of([p for tri in tris for p in tri])
        self.faces = [(tri, box_of(tri)) for tri in tris]
        self.edges = [(p, sub(q, p), box_of((p, q))) for p, q in {e for tri in tris for e in edges(tri)}]


def pierces(a, b):
    """Whether an edge of solid a crosses a face of solid b."""
    for p, way, around in a.edges:
        if apart(around, b.box):
            continue
        for tri, face in b.faces:
            if not apart(around, face):
                t = hit(p, way, tri)
                if t is not None and 0 <= t <= 1:
                    return True
    return False


def holds(solid, point):
    return not apart(box_of((point,)), solid.box) and inside(point, solid.tris)


def touches(a, b):
    if apart(a.box, b.box):
        return False
    return pierces(a, b) or pierces(b, a) or holds(b, a.tris[0][0]) or holds(a, b.tris[0][0])


def heights(solid):
    return [p[1] for tri in solid for p in tri]


def supported(solid, hanging):
    """On the floor, or at the mount."""
    return max(heights(solid)) > -MOUNT if hanging else min(heights(solid)) < MOUNT


def loose(parts, hanging, scattered):
    """The numbers of the solids that touch nothing they should."""
    out = []
    boxed = [Solid(part) for part in parts]
    for i, part in enumerate(parts):
        if len(parts) == 1 or any(touches(boxed[i], other) for j, other in enumerate(boxed) if j != i):
            continue
        if not (scattered and supported(part, hanging)):
            out.append(i)
    return out


def size_faults(tris, size):
    points = [p for tri in tris for p in tri]
    spans = [max(p[k] for p in points) - min(p[k] for p in points) for k in (0, 2, 1)]       # glTF has y up
    return [f"{axis} is {got:.3f}, not {want}" for axis, got, want in zip("wdh", spans, size) if want and abs(got - want) > SHARE * want]


def faults(tris, size, hanging=False, scattered=False):
    """What is wrong with a model made of `tris` (glTF axes)."""
    tris = welded(tris)
    end = max(heights(tris)) if hanging else min(heights(tris))
    out = [f"the {'mount' if hanging else 'foot'} is at {end:.3f}"] if abs(end) > MOUNT else []
    parts = solids(tris)
    out += [f"solid {i} is open" for i, part in enumerate(parts) if not closed(part)]
    out += [f"solid {i} is inside out or flat" for i, part in enumerate(parts) if volume(part) <= 0]
    out += [f"solid {i} touches nothing" for i in loose(parts, hanging, scattered)]
    return out + size_faults(tris, size)


def box(lo, hi):
    """The twelve triangles of a box, facing out."""
    p = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    quads = ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))
    return [tri for a, b, c, d in quads for tri in ((p[a], p[b], p[c]), (p[a], p[c], p[d]))]


class NatureModels(unittest.TestCase):
    def test_every_model_has_its_size(self):
        self.assertEqual(sorted(a["id"] for a in models()), sorted(SIZES))

    def test_models_are_sound(self):
        for a in models():
            with self.subTest(a["id"]):
                tris = triangles(ROOT / "site" / a["glb"], {})[""]
                self.assertEqual(faults(tris, SIZES[a["id"]], a["type"] in HANGING, a["id"] in SCATTERED), [])


class TheCheckFails(unittest.TestCase):
    """Each fault on an input made to have it."""

    def check(self, tris, expect, hanging=False):
        found = faults(tris, (1.0, 1.0, 1.0), hanging)
        self.assertTrue(any(expect in f for f in found), found)

    def test_a_sound_box_passes(self):
        self.assertEqual(faults(box((-0.5, 0, -0.5), (0.5, 1, 0.5)), (1.0, 1.0, 1.0)), [])

    def test_floating(self):
        self.check(box((-0.5, 0.1, -0.5), (0.5, 1.1, 0.5)), "foot")
        self.check(box((-0.5, -1.1, -0.5), (0.5, -0.1, 0.5)), "mount", hanging=True)

    def test_open(self):
        self.check(box((-0.5, 0, -0.5), (0.5, 1, 0.5))[1:], "open")

    def test_inside_out(self):
        self.check([tri[::-1] for tri in box((-0.5, 0, -0.5), (0.5, 1, 0.5))], "inside out")

    def test_loose_solid(self):
        self.check(box((-0.5, 0, -0.5), (0.2, 1, 0.5)) + box((0.3, 0.4, 0), (0.5, 0.6, 0.2)), "touches nothing")

    def test_open_and_loose_at_a_centimetre(self):
        """The fungi are centimetres across: the rounding of `welded` must not hide a fault of that size."""
        stem = box((-0.005, 0, -0.005), (0.005, 0.02, 0.005))
        cap = box((-0.01, 0.019, -0.01), (0.01, 0.028, 0.01))
        size = (None, None, None)
        self.assertEqual(faults(stem + cap, size), [])
        self.assertTrue(any("open" in f for f in faults(stem + cap[1:], size)))
        apart = box((-0.01, 0.0201, -0.01), (0.01, 0.028, 0.01))                                  # 0.1 mm over the stem
        self.assertTrue(any("touches nothing" in f for f in faults(stem + apart, size)))

    def test_wrong_size(self):
        self.check(box((-0.5, 0, -0.5), (0.5, 2, 0.5)), "h is")


# ---- grass (docs/assets/briefs/nature-ground.md): many blades that go into the ground, so it has rules of its own
GRASS = "nature/grass/"
GRASS_HEIGHTS = {"lawn": (0.06, 0.09), "medium": (0.18, 0.28), "meadow": (0.45, 0.7), "dry": (0.25, 0.4), "wind": (0.3, 0.45),
                 "tussock": (0.35, 0.5), "seed": (0.5, 0.8), "wheat": (0.6, 0.8), "marsh": (0.6, 0.9)}
PATCHES = {"01": (0.5, 0.08), "02": (1.0, 0.08), "03": (2.0, 0.12)}        # nominal size across, depth of the roots
STRIPS = {"01": 1.0, "02": 2.0, "03": 1.0, "04": 2.0, "05": 2.0, "06": 2.0}  # length
TUFT_ROOTS, STRIP_ROOTS = 0.05, 0.12
SHORTEST, TALLEST = 0.85, 1.12        # how far a height may be from the kind's range
FOOTPRINT, GROUND = 0.1, 0.05         # a patch's or strip's size is its extent below GROUND, within this share of the nominal size


def grass_rules(aid):
    """(roots' depth, most triangles, footprint (width, depth; None where free)) of a grass model."""
    number = aid[-2:]
    if "Strip" in aid:
        return STRIP_ROOTS, 800, (STRIPS[number], None)
    if "Patch" in aid:
        across, depth = PATCHES[number]
        return depth, 800, (across, across)
    return TUFT_ROOTS, 150, (None, None)


def grass_faults(tris, depth, most, footprint, height):
    """What is wrong with a grass model made of `tris` (glTF axes). A blade that touches nothing is held by the ground: its foot
    has to be below it."""
    tris = welded(tris)
    low, top = min(heights(tris)), max(heights(tris))
    out = [] if abs(low + depth) <= MOUNT else [f"the roots are at {low:.3f}, not {-depth}"]
    if len(tris) > most:
        out.append(f"{len(tris)} triangles")
    if not height[0] * SHORTEST <= top <= height[1] * TALLEST:
        out.append(f"h is {top:.3f}, not {height}")
    near = [p for tri in tris for p in tri if p[1] < GROUND]
    for axis, k, want in (("w", 0, footprint[0]), ("d", 2, footprint[1])):
        got = max(p[k] for p in near) - min(p[k] for p in near)
        if want and abs(got - want) > FOOTPRINT * want:
            out.append(f"{axis} at the ground is {got:.3f}, not {want}")
    parts = solids(tris)
    out += [f"solid {i} is open" for i, part in enumerate(parts) if not closed(part)]
    out += [f"solid {i} is inside out or flat" for i, part in enumerate(parts) if volume(part) <= 0]
    boxed = [Solid(part) for part in parts]
    for i, part in enumerate(parts):
        if min(heights(part)) >= 0 and not any(touches(boxed[i], other) for j, other in enumerate(boxed) if j != i):
            out.append(f"solid {i} touches nothing")
    return out


class GrassModels(unittest.TestCase):
    def test_every_grass_is_there(self):
        manifest = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(sum(a["type"].startswith(GRASS) for a in manifest["assets"]), 60)

    def test_grass_is_sound(self):
        manifest = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
        for a in (a for a in manifest["assets"] if a["type"].startswith(GRASS)):
            with self.subTest(a["id"]):
                low, high = GRASS_HEIGHTS[a["type"].removeprefix(GRASS)]
                if "Strip" in a["id"]:
                    low = 0.0                     # a strip's edge may be all short blades
                tris = triangles(ROOT / "site" / a["glb"], {})[""]
                self.assertEqual(grass_faults(tris, *grass_rules(a["id"]), (low, high)), [])

    def test_the_grass_check_fails(self):
        blade = box((-0.01, -0.05, -0.01), (0.01, 0.3, 0.01))
        rules = (0.05, 150, (None, None), (0.25, 0.4))
        self.assertEqual(grass_faults(blade, *rules), [])
        head = box((0.1, 0.2, 0), (0.12, 0.25, 0.02))
        self.assertTrue(any("touches nothing" in f for f in grass_faults(blade + head, *rules)))
        self.assertTrue(any("open" in f for f in grass_faults(blade[1:], *rules)))
        self.assertTrue(any("roots" in f for f in grass_faults(blade, 0.08, *rules[1:])))
        self.assertTrue(any("triangles" in f for f in grass_faults(blade, 0.05, 6, *rules[2:])))
        self.assertTrue(any("at the ground" in f for f in grass_faults(blade, 0.05, 150, (0.5, None), rules[3])))


if __name__ == "__main__":
    unittest.main()
