"""Seen straight from the side: a dog's or the fox's head is one wedge with its mouth shut, and a stripe is one whole patch."""
import json
import struct
import unittest
from collections import Counter
from pathlib import Path

from tests import glbrig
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


TORSO = ("Hips", "Spine", "Chest")
TABBIES = {"CatTabby": "rust", "CatKitten": "tan"}                                      # the colour of each one's stripes


def open_edges(name, triangles):
    """How many edges of these triangles (corner positions) no other triangle of the animal shares: what is colour in the surface has none."""
    skin = Skin(path_of(name))
    used = Counter(side for t in skin.triangles for side in sides([skin.vertices[i][0] for i in t]))
    return sum(used[side] < 2 for t in triangles for side in sides(t))


def sides(triangle):
    corners = [tuple(round(v, 4) for v in p) for p in triangle]
    return [frozenset(pair) for pair in zip(corners, corners[1:] + corners[:1]) if pair[0] != pair[1]]


class Stripes(unittest.TestCase):
    def test_a_tabby_stripe_is_one_patch_on_each_side(self):
        for name, swatch in TABBIES.items():
            body = of_swatch(name, swatch, TORSO)
            for side in (1, -1):
                with self.subTest(name, side=side):
                    self.assertEqual(5, patches([t for t in body if side * sum(p[0] for p in t) > 0]))

    def test_stripes_and_forehead_marks_are_cut_into_the_skin(self):
        """A strip or a plate laid over the skin ends in open edges, and the skin shows through it in ragged bits; a marking cut in shares every edge with the skin."""
        for name, swatch in TABBIES.items():
            for part, bones in (("body", TORSO), ("head", ("Head",))):
                with self.subTest(name, part=part):
                    marked = of_swatch(name, swatch, bones)
                    self.assertTrue(marked, "no markings")
                    self.assertEqual(0, open_edges(name, marked), "open edges round the markings")


def of_swatch(name, swatch, bones):
    """The corner positions of each triangle of an animal in a palette colour, on the given bones."""
    index = [n for n, _ in paints.palette_entries()].index(swatch)
    skin = Skin(path_of(name))
    return [[skin.vertices[i][0] for i in t] for t, sw in zip(skin.triangles, swatches(path_of(name)))
            if sw == index and skin.bone_of(skin.vertices[t[0]]) in bones]


def corners(triangles, mirror=1):
    return {(round(mirror * p[0], 3), round(p[1], 3), round(p[2], 3)) for t in triangles for p in t}


class Faces(unittest.TestCase):
    def test_an_ear_lining_is_one_patch_and_mirrored(self):
        for name, swatch in (("DogShepherd", "tan"), ("DogHusky", "pink"), ("Fox", "paint_white"), ("CatTabby", "pink")):
            with self.subTest(name):
                left, right = (of_swatch(name, swatch, (bone,)) for bone in ("Ear_L", "Ear_R"))
                self.assertEqual((1, 1), (patches(left), patches(right)))
                self.assertEqual(corners(left), corners(right, -1))
                self.assertEqual(0, open_edges(name, left + right), "a lining laid over the ear, not cut into it")

    def test_the_mouth_is_one_line_from_corner_to_corner(self):
        for name in MUZZLES:
            with self.subTest(name):
                line = of_swatch(name, "grey_suit" if name == "DogShepherd" else "hair_black", ("Head",))
                self.assertEqual(1, patches(line))
                self.assertEqual(corners(line), corners(line, -1))
                end = max(p[2] for t in line for p in t)
                across = max(p[0] for t in line for p in t if p[2] > end - 0.001)
                self.assertGreater(across, 0.01, "the line does not cross the muzzle's end")
                self.assertGreater(end - min(p[2] for t in line for p in t), 0.04, "the line does not run back along the sides")

    def test_the_heads_are_closed(self):
        """The eyes, the markings and the mouth are colour in the head: no open rim, and no pinhole at a corner of the mouth."""
        for name in (*MUZZLES, "DogBulldog", "CatBlack", "CatCalico", "CatGrey", "CatKitten", "CatOrange", "CatSiamese", "CatTabby", "CatTuxedo"):
            with self.subTest(name):
                eyes = of_swatch(name, "rubber", ("Head",))
                self.assertTrue(eyes)
                if name != "DogBulldog":                                                # its lips and teeth are parts of their own, capped
                    self.assertEqual(0, open_edges(name, head_triangles(Skin(path_of(name)))), "open edges on the head")
                else:
                    self.assertEqual(0, open_edges(name, eyes))

    def test_the_bulldog_has_no_slot_under_its_lip(self):
        skin = Skin(path_of("DogBulldog"))
        triangles = head_triangles(skin)
        low, front = min(p[1] for t in triangles for p in t), max(p[2] for t in triangles for p in t)

        def depth(x, y):
            """How far behind the foremost point the first surface lies, looking at the face from the front."""
            hits = (glbrig.hit((x, y, front + 1.0), (0.0, 0.0, -1.0), t) for t in triangles)
            return min(h for h in hits if h is not None) - 1.0

        for step in range(12):                                                          # the mouth: the lowest 7 cm of the face
            y = low + 0.004 + step * 0.006
            beside = max(depth(x, y) for x in (-0.025, 0.025))
            for x in (-0.012, -0.005, 0.0003, 0.005, 0.012):
                with self.subTest(height=round(y, 3), across=x):
                    self.assertLess(depth(x, y), beside + 0.012, "a slot into the mouth")


if __name__ == "__main__":
    unittest.main()
