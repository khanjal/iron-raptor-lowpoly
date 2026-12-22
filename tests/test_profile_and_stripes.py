"""Seen straight from the side: a dog's or the fox's head is one wedge with its mouth shut, and a stripe is one whole patch."""
import json
import struct
import unittest
from pathlib import Path

from tests.test_paw_slide import Skin, path_of
from tools import paints

# the muzzle's depth at its root as shares of the skull's (its deepest section), and the most it may keep near the nose
MUZZLES = {"DogShepherd": (0.58, 0.68, 0.50), "DogCollie": (0.58, 0.68, 0.52), "DogHusky": (0.58, 0.69, 0.52), "DogRetriever": (0.63, 0.73, 0.60),
           "DogBeagle": (0.63, 0.73, 0.60), "DogStray": (0.60, 0.72, 0.62), "DogDachshund": (0.55, 0.65, 0.50), "Fox": (0.44, 0.55, 0.35)}
ROOT_AT, NOSE_AT = 0.40, 0.10                        # shares of the head's length, back from the nose


def head_triangles(skin):
    return [[skin.vertices[i][0] for i in t] for t in skin.triangles if all(skin.bone_of(skin.vertices[i]) == "Head" for i in t)]


def section(triangles, z, gap=0.002):
    """The stretches of height (m) the head covers at z along it, seen from the side."""
    spans = []
    for t in triangles:
        ys = [a[1] + (z - a[2]) / (b[2] - a[2]) * (b[1] - a[1]) for a, b in zip(t, t[1:] + t[:1]) if a[2] != b[2] and (a[2] - z) * (b[2] - z) <= 0]
        if ys:
            spans.append((min(ys), max(ys)))
    out = []
    for low, high in sorted(spans):
        if out and low <= out[-1][1] + gap:
            out[-1][1] = max(out[-1][1], high)
        else:
            out.append([low, high])
    return out


class Profiles(unittest.TestCase):
    def test_mouth_shut_and_muzzle_a_wedge(self):
        for name, (low, high, at_nose) in MUZZLES.items():
            with self.subTest(name):
                triangles = head_triangles(Skin(path_of(name)))
                back, nose = min(p[2] for t in triangles for p in t), max(p[2] for t in triangles for p in t)
                sections = {k / 40: section(triangles, nose - (nose - back) * k / 40) for k in range(2, 38)}
                for at, spans in sections.items():
                    self.assertEqual(1, len(spans), f"daylight through the head {at:.3f} of the way back from the nose")
                skull = max(s[0][1] - s[0][0] for s in sections.values())
                root, end = ((sections[at][0][1] - sections[at][0][0]) / skull for at in (ROOT_AT, NOSE_AT))
                self.assertTrue(low <= root <= high, f"muzzle root {root:.2f} of the skull's depth")
                self.assertTrue(0.20 <= end <= at_nose, f"muzzle near the nose {end:.2f} of the skull's depth")


def swatches(path):
    """The swatch of every triangle, in the order Skin holds them."""
    raw = Path(path).read_bytes()
    length = struct.unpack_from("<I", raw, 12)[0]
    doc, blob = json.loads(raw[20:20 + length]), raw[28 + length:]
    return [sw for mesh in doc["meshes"] for prim in mesh["primitives"] for sw, _ in paints.primitive_areas(doc, blob, Path(path), prim)]


def patches(triangles):
    """How many connected patches the triangles make (sharing a corner joins them)."""
    groups = []
    for t in triangles:
        corners = {tuple(round(v, 4) for v in p) for p in t}
        touching = [g for g in groups if g & corners]
        groups = [g for g in groups if not g & corners] + [corners.union(*touching)]
    return len(groups)


class Stripes(unittest.TestCase):
    def test_a_tabby_stripe_is_one_patch_on_each_side(self):
        stripe = [n for n, _ in paints.palette_entries()].index("rust")
        skin = Skin(path_of("CatTabby"))
        body = [[skin.vertices[i][0] for i in t] for t, sw in zip(skin.triangles, swatches(path_of("CatTabby")))
                if sw == stripe and sum(skin.bone_of(skin.vertices[i]) in ("Hips", "Spine", "Chest") for i in t) >= 2]
        for side in (1, -1):
            with self.subTest(side=side):
                self.assertEqual(5, patches([t for t in body if side * sum(p[0] for p in t) > 0]))

    def test_a_tabby_stripe_is_cut_into_the_skin(self):
        """A strip laid over the skin ends in open edges, and the skin shows through it in ragged bits; a stripe cut in shares every edge with the skin around it."""
        stripe = [n for n, _ in paints.palette_entries()].index("rust")
        skin = Skin(path_of("CatTabby"))
        edges, mine = {}, []
        for t, sw in zip(skin.triangles, swatches(path_of("CatTabby"))):
            corners = [tuple(round(v, 4) for v in skin.vertices[i][0]) for i in t]
            sides = [frozenset(pair) for pair in zip(corners, corners[1:] + corners[:1])]
            for side in sides:
                edges[side] = edges.get(side, 0) + 1
            if sw == stripe and sum(skin.bone_of(skin.vertices[i]) in ("Hips", "Spine", "Chest") for i in t) >= 2:
                mine += sides
        self.assertEqual(0, sum(edges[side] < 2 for side in mine if len(side) == 2), "open edges round the stripes")


if __name__ == "__main__":
    unittest.main()
