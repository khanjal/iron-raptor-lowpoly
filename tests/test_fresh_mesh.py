"""The people's mesh writer cuts details into the surface (art/scripts/fresh_mesh.py): a cut point on an edge is made once and shared by the two faces
beside it, and two cuts crossing one level edge are two points. Runs without Blender."""

import importlib
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]


class Vector(tuple):
    """As much of mathutils.Vector as a cut needs."""

    def lerp(self, other, t):
        return Vector(a + (b - a) * t for a, b in zip(self, other))


def skin():
    """A Skin whose Blender modules are stand-ins."""
    stubs = {name: types.ModuleType(name) for name in ("bpy", "bmesh", "common", "mathutils", "mathutils.bvhtree")}
    stubs["mathutils"].Vector = Vector
    stubs["mathutils.bvhtree"].BVHTree = None
    with mock.patch.dict(sys.modules, stubs), mock.patch.object(sys, "path", [str(ROOT / "art" / "scripts"), *sys.path]):
        sys.modules.pop("fresh_mesh", None)
        return importlib.import_module("fresh_mesh").Skin()


class CutPoints(unittest.TestCase):
    def setUp(self):
        self.s = skin()
        # a face with a level lower edge, from x = 0 to 1
        self.ring = [self.s.vert((x, 0.0, z), "spine_01") for x, z in ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))]
        self.made = {}

    def cut(self, at):
        """Split the face by the upright line x = at; returns the new points' places."""
        first = len(self.s.verts)
        self.s._split(self.ring, [self.s.verts[i][0] - at for i in self.ring], self.made)
        return [self.s.verts[i] for i in range(first, len(self.s.verts))]

    def test_two_lines_across_one_level_edge_make_their_own_points(self):
        self.assertEqual(sorted(p[0] for p in self.cut(.25)), [.25, .25])
        self.assertEqual(sorted(p[0] for p in self.cut(.75)), [.75, .75])

    def test_the_same_line_again_reuses_its_points(self):
        self.cut(.25)
        self.assertEqual(self.cut(.25), [])


if __name__ == "__main__":
    unittest.main()
