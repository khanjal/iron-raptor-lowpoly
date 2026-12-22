"""The merle and the brindle are the collie with their markings cut in: a game swaps one for another on the dog in the scene."""
import hashlib
import json
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import paints

MODELS = ROOT / "site" / "models"
COLLIE = "GN_DogCollie_faceted_01"
# (model, the coat's swatch, the marking's)
COATS = (("GN_DogCollieMerle_faceted_01", "grey_cat", "black"), ("GN_DogCollieBrindle_faceted_01", "tan", "dark_brown"))
SIZE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
KIND = {5121: "B", 5123: "H", 5125: "I", 5126: "f"}


class Glb:
    def __init__(self, model):
        raw = (MODELS / f"{model}.glb").read_bytes()
        length = struct.unpack_from("<I", raw, 12)[0]
        self.doc, self.blob = json.loads(raw[20:20 + length]), raw[20 + length + 8:]
        prim, = self.doc["meshes"][0]["primitives"]
        self.co = self.read(prim["attributes"]["POSITION"])
        index = [i for i, in self.read(prim["indices"])]
        self.faces = [index[i:i + 3] for i in range(0, len(index), 3)]
        self.uv = self.read(prim["attributes"]["TEXCOORD_0"])
        self.joints, self.weights = self.read(prim["attributes"]["JOINTS_0"]), self.read(prim["attributes"]["WEIGHTS_0"])

    def read(self, i):
        a = self.doc["accessors"][i]
        view = self.doc["bufferViews"][a["bufferView"]]
        row = struct.Struct("<" + KIND[a["componentType"]] * SIZE[a["type"]])
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        return [row.unpack_from(self.blob, start + k * view.get("byteStride", row.size)) for k in range(a["count"])]

    def skeleton(self):
        skin, = self.doc["skins"]
        return [{k: v for k, v in self.doc["nodes"][j].items() if k != "extras"} for j in skin["joints"]], self.read(skin["inverseBindMatrices"])

    def clips(self):
        return {a["name"]: [(c["target"]["path"], self.doc["nodes"][c["target"]["node"]]["name"], self.read(a["samplers"][c["sampler"]]["input"]),
                             self.read(a["samplers"][c["sampler"]]["output"])) for c in a["channels"]] for a in self.doc["animations"]}

    def point(self, v):
        return tuple(round(c, 5) for c in self.co[v])

    def skinned(self):
        """{place: the (bone, weight) sets of the vertices there}."""
        out = {}
        for v in range(len(self.co)):
            out.setdefault(self.point(v), set()).add(frozenset((j, round(w, 4)) for j, w in zip(self.joints[v], self.weights[v]) if w))
        return out


def digest(data):
    """A short stand-in for skeletons and clips, whose differences would be pages long."""
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def length(a):
    return dot(a, a) ** 0.5


def on_segment(p, a, b, slack=4e-5):
    """True when p lies on the segment a-b."""
    along = sub(b, a)
    t = dot(sub(p, a), along) / dot(along, along)
    return -1e-4 <= t <= 1 + 1e-4 and length(cross(sub(p, a), along)) <= slack * length(along)


def on_triangle(p, a, b, c, slack=4e-5):
    n = cross(sub(b, a), sub(c, a))
    area = length(n)
    if not area or abs(dot(sub(p, a), n)) > slack * area:
        return False
    return all(dot(cross(sub(v, u), sub(p, u)), n) >= -slack * area * length(sub(v, u)) for u, v in ((a, b), (b, c), (c, a)))


class CollieCoats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.collie = Glb(COLLIE)
        cls.coats = {model: Glb(model) for model, _, _ in COATS}
        cls.places = {cls.collie.point(v) for v in range(len(cls.collie.co))}
        cls.edges = {frozenset((cls.collie.point(a), cls.collie.point(b))) for f in cls.collie.faces for a, b in zip(f, f[1:] + f[:1])}

    def test_the_bones_and_clips_are_the_collie_s(self):
        for model, coat in self.coats.items():
            with self.subTest(model):
                self.assertEqual(digest(coat.skeleton()), digest(self.collie.skeleton()), "bones, their order or the bind pose differ")
                self.assertEqual(digest(coat.clips()), digest(self.collie.clips()), "clips differ")

    def test_the_skin_at_the_collie_s_vertices_is_the_collie_s(self):
        here = self.collie.skinned()
        for model, coat in self.coats.items():
            there = coat.skinned()
            with self.subTest(model):
                self.assertEqual([p for p, w in here.items() if there.get(p) != w], [])

    def test_the_cuts_stay_in_the_collie_s_surface(self):
        triangles = [[self.collie.co[v] for v in f] for f in self.collie.faces]
        boxes = [([min(c) - 1e-4 for c in zip(*t)], [max(c) + 1e-4 for c in zip(*t)], t) for t in triangles]
        for model, coat in self.coats.items():
            new = [coat.co[v] for v in range(len(coat.co)) if coat.point(v) not in self.places]
            off = [p for p in set(new) if not any(all(lo[k] <= p[k] <= hi[k] for k in range(3)) and on_triangle(p, *t) for lo, hi, t in boxes)]
            with self.subTest(model):
                self.assertEqual(off, [])

    def test_no_cut_leaves_a_sliver_or_a_t_junction(self):
        for model, coat in self.coats.items():
            new = {coat.point(v): coat.co[v] for v in range(len(coat.co)) if coat.point(v) not in self.places}
            thin, loose = [], []
            for f in coat.faces:
                a, b, c = (coat.co[v] for v in f)
                if any(coat.point(v) in new for v in f) and length(cross(sub(b, a), sub(c, a))) < 2e-4 * max(length(sub(b, a)), length(sub(c, b)), length(sub(a, c))):
                    thin.append(f)
                for u, v in ((a, b), (b, c), (c, a)):
                    ends = {tuple(round(x, 5) for x in u), tuple(round(x, 5) for x in v)}
                    lo, hi = [min(x) - 1e-4 for x in zip(u, v)], [max(x) + 1e-4 for x in zip(u, v)]
                    loose.extend(p for p, q in new.items() if p not in ends and all(lo[k] <= q[k] <= hi[k] for k in range(3)) and on_segment(q, u, v, 1e-5))
            with self.subTest(model):
                self.assertEqual((len(thin), len(loose)), (0, 0))

    def test_no_marking_turns_a_square_corner(self):
        names = [n for n, _ in paints.palette_entries()]
        for model, coat_name, mark_name in COATS:
            coat, pair = self.coats[model], {names.index(coat_name), names.index(mark_name)}
            sides = {}
            for f in coat.faces:
                u, v = coat.uv[f[0]]
                swatch = int(u * 16) + 16 * int(v * 16)
                for a, b in zip(f, f[1:] + f[:1]):
                    sides.setdefault(frozenset((coat.point(a), coat.point(b))), set()).add(swatch)
            ends = {}
            for edge, colours in sides.items():
                if len(edge) != 2:
                    continue
                a, b = tuple(edge)
                # a marking's edge is a cut; the grid's own lines (muzzle against head) are not the pattern's
                if colours == pair and not any(on_segment(a, *e) and on_segment(b, *e) for e in self.edges):
                    ends.setdefault(a, []).append(b)
                    ends.setdefault(b, []).append(a)
            corners = [(p, q) for p, q in ends.items() if len(q) == 2]
            square = [p for p, (a, b) in corners if abs(dot(sub(a, p), sub(b, p))) < 0.05 * length(sub(a, p)) * length(sub(b, p))]
            with self.subTest(model):
                self.assertGreater(len(corners), 100)
                self.assertEqual(square, [])

    def test_the_split_swatches_are_the_ones_meant(self):
        """A GLB holds swatch numbers, not names: a palette that grew under a built model would give its faces other colours."""
        names = [n for n, _ in paints.palette_entries()]
        split = {"black_b", "black_c", "tan_b", "tan_c", "tan_d", "white_b", "rubber_b"}
        meant = {COLLIE: split | {"black", "tan", "paint_white", "rubber", "hair_black", "enamel_white"},
                 COATS[0][0]: {"grey_cat", "grey_suit", "black", "tan", "paint_white", "rubber", "hair_black", "enamel_white"},
                 COATS[1][0]: {"tan", "tan_b", "cream", "dark_brown", "brown_coat", "paint_white", "rubber", "hair_black", "enamel_white"}}
        for model, expected in meant.items():
            with self.subTest(model):
                used = {names[i] for i in paints.used_swatches(MODELS / f"{model}.glb")}
                self.assertEqual(used - expected, set(), "a colour that was not meant")
                self.assertEqual(used & split, expected & split)

    def test_each_pattern_is_on_the_coat(self):
        names = [n for n, _ in paints.palette_entries()]
        for model, _, mark in COATS:
            area = paints.surface_by_swatch(MODELS / f"{model}.glb")
            self.assertGreater(area.get(names.index(mark), 0.0) / sum(area.values()), 0.06, model)


if __name__ == "__main__":
    unittest.main()
