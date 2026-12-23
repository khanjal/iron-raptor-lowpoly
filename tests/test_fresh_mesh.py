"""The people's mesh writer cuts details into the surface (art/scripts/fresh_mesh.py): a cut point on an edge is made once and shared by the two faces
beside it, also by a face that is not cut itself, and two cuts crossing one level edge are two points. Runs without Blender."""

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


class CutsAndMending(unittest.TestCase):
    """Two faces, one over the other, that share a level edge; two upright stripes are cut into the upper one only."""

    def setUp(self):
        self.s = skin()
        places = ((0.0, 0.0, -1.0), (1.0, 0.0, -1.0), (1.0, 0.0, 0.0), (0.0, 0.0, 0.0), (1.0, 0.0, 1.0), (0.0, 0.0, 1.0))
        low_left, low_right, mid_right, mid_left, top_right, top_left = (self.s.vert(p, "spine_01") for p in places)
        faces = [[mid_left, mid_right, top_right, top_left], [low_left, low_right, mid_right, mid_left]]
        for left, right in ((.2, .3), (.7, .8)):
            self.s.inlays.append((range(1), [(left, -2.0), (right, -2.0), (right, 2.0), (left, 2.0)], "red", None, (0, 2)))
        self.faces, self.colours = [list(f) for f in faces], ["white", "white"]
        self.s._cut(self.faces, self.colours, [0, 1])

    def triangles(self):
        return [(f[0], f[k], f[k + 1]) for f in self.faces for k in range(1, len(f) - 1)]

    def area(self, triangle):
        """Of a triangle in the x-z plane, positive when it winds as the two faces do."""
        (ax, _, az), (bx, _, bz), (cx, _, cz) = (self.s.verts[i] for i in triangle)
        return ((bx - ax) * (cz - az) - (cx - ax) * (bz - az)) / 2

    def test_the_face_beside_the_cut_shares_its_points(self):
        sides = {(f[k], f[(k + 1) % len(f)]) for f in self.faces for k in range(len(f))}
        for a, b in ((a, b) for a, b in sides if (b, a) not in sides):
            (ax, _, az), (bx, _, bz) = self.s.verts[a], self.s.verts[b]
            for i in {i for f in self.faces for i in f} - {a, b}:
                x, _, z = self.s.verts[i]
                on = abs((bx - ax) * (z - az) - (bz - az) * (x - ax)) < 1e-9 and min(ax, bx) - 1e-9 <= x <= max(ax, bx) + 1e-9 \
                    and min(az, bz) - 1e-9 <= z <= max(az, bz) + 1e-9
                self.assertFalse(on, f"point {self.s.verts[i]} lies on the edge {self.s.verts[a]} - {self.s.verts[b]}")

    def test_no_sliver_and_nothing_lost(self):
        areas = [self.area(t) for t in self.triangles()]
        self.assertGreater(min(areas), .001)
        self.assertAlmostEqual(sum(areas), 2.0)
        red = sum(self.area((f[0], f[k], f[k + 1])) for f, c in zip(self.faces, self.colours) if c == "red" for k in range(1, len(f) - 1))
        self.assertAlmostEqual(red, .2)


if __name__ == "__main__":
    unittest.main()
