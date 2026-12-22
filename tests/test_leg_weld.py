"""The farm animals' legs grow out of the trunk (art/scripts/leg_weld.py): in the exported GLBs the trunk and its four legs are one closed skin."""
import sys
import unittest
from collections import Counter
from pathlib import Path

from tests import glbrig

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "art" / "scripts"))
import leg_weld

ANIMALS = ("Cow", "Horse", "Sheep", "Pig", "Goat", "DeerDoe", "DeerBuck", "DeerFawn", "Bear", "Raccoon", "Opossum", "Skunk")


def shells(points, triangles):
    """The triangles in groups that hang together by a shared place."""
    parent = {p: p for p in points}

    def root(p):
        while parent[p] != p:
            parent[p] = parent[parent[p]]
            p = parent[p]
        return p

    for a, b, c in triangles:
        parent[root(b)] = root(a)
        parent[root(c)] = root(a)
    groups = {}
    for t in triangles:
        groups.setdefault(root(t[0]), []).append(t)
    return list(groups.values())


def skin(name):
    """The shell of an animal that reaches furthest down from its highest point: the trunk with whatever is joined to it."""
    doc, binary = glbrig.read(ROOT / "site" / "models" / f"GN_{name}_faceted_01.glb")
    triangles = []
    for primitive in doc["meshes"][0]["primitives"]:
        places = [tuple(round(c, 5) for c in p) for p in glbrig.accessor(doc, binary, primitive["attributes"]["POSITION"])]
        corners = [places[i[0]] for i in glbrig.accessor(doc, binary, primitive["indices"])]
        triangles += zip(corners[::3], corners[1::3], corners[2::3])
    triangles = [t for t in triangles if len(set(t)) == 3]
    return max(shells({p for t in triangles for p in t}, triangles), key=lambda g: max(p[1] for t in g for p in t) - min(p[1] for t in g for p in t))


class LegWeldTest(unittest.TestCase):
    def test_an_opening_is_two_stretches_by_two_planes_on_each_side(self):
        gaps = leg_weld.openings({"hind": {"at": 7}})
        self.assertEqual(gaps, {(i, j) for i in (7, 8) for j in (3, 4, 6, 7)})
        self.assertEqual(leg_weld.openings({}), set())

    def test_the_trunk_and_four_legs_are_one_closed_skin(self):
        for name in ANIMALS:
            with self.subTest(name):
                group = skin(name)
                edges = Counter(frozenset(e) for a, b, c in group for e in ((a, b), (b, c), (c, a)))
                self.assertEqual({n for n in edges.values() if n != 2}, set(), "an open edge: the seam is not closed")
                top = max(p[1] for t in group for p in t)
                low = {(p[0] > 0, p[2] > 0) for t in group for p in t if p[1] < 0.1 * top}
                self.assertEqual(len(low), 4, "a leg is not part of the skin")


if __name__ == "__main__":
    unittest.main()
