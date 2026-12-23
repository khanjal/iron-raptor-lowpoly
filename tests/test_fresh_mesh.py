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

    def __add__(self, other):
        return Vector(a + b for a, b in zip(self, other))

    def __sub__(self, other):
        return Vector(a - b for a, b in zip(self, other))

    def __mul__(self, size):
        return Vector(a * size for a in self)

    def __truediv__(self, size):
        return Vector(a / size for a in self)


def skin():
    """A Skin whose Blender modules are stand-ins."""
    stubs = {name: types.ModuleType(name) for name in ("bpy", "bmesh", "common", "mathutils", "mathutils.bvhtree")}
    stubs["mathutils"].Vector = Vector
    stubs["mathutils.bvhtree"].BVHTree = None
    with mock.patch.dict(sys.modules, stubs), mock.patch.object(sys, "path", [str(ROOT / "art" / "scripts"), *sys.path]):
        sys.modules.pop("fresh_mesh", None)
        return importlib.import_module("fresh_mesh").Skin()


def left_on_one_side(s, faces):
    """[(place, end, end)] of the points that lie on an edge a face has no partner for."""
    sides = {(f[k], f[(k + 1) % len(f)]) for f in faces for k in range(len(f))}
    used, found = {i for f in faces for i in f}, []
    for a, b in ((a, b) for a, b in sides if (b, a) not in sides):
        (ax, _, az), (bx, _, bz) = s.verts[a], s.verts[b]
        for i in used - {a, b}:
            x, _, z = s.verts[i]
            if abs((bx - ax) * (z - az) - (bz - az) * (x - ax)) < 1e-9 and min(ax, bx) - 1e-9 <= x <= max(ax, bx) + 1e-9 \
                    and min(az, bz) - 1e-9 <= z <= max(az, bz) + 1e-9:
                found.append((s.verts[i], s.verts[a], s.verts[b]))
    return found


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
            self.s.inlays.append((range(1), [(left, -2.0), (right, -2.0), (right, 2.0), (left, 2.0)], "red", None, (0, 2), 0))
        self.faces, self.colours = [list(f) for f in faces], ["white", "white"]
        self.s._cut(self.faces, self.colours, [0, 1])

    def triangles(self):
        return [(f[0], f[k], f[k + 1]) for f in self.faces for k in range(1, len(f) - 1)]

    def area(self, triangle):
        """Of a triangle in the x-z plane, positive when it winds as the two faces do."""
        (ax, _, az), (bx, _, bz), (cx, _, cz) = (self.s.verts[i] for i in triangle)
        return ((bx - ax) * (cz - az) - (cx - ax) * (bz - az)) / 2

    def test_the_face_beside_the_cut_shares_its_points(self):
        self.assertEqual([], left_on_one_side(self.s, self.faces))

    def test_no_sliver_and_nothing_lost(self):
        areas = [self.area(t) for t in self.triangles()]
        self.assertGreater(min(areas), .001)
        self.assertAlmostEqual(sum(areas), 2.0)
        red = sum(self.area((f[0], f[k], f[k + 1])) for f, c in zip(self.faces, self.colours) if c == "red" for k in range(1, len(f) - 1))
        self.assertAlmostEqual(red, .2)


class TwoCutsOfOneEdge(unittest.TestCase):
    """Two faces that share a level edge, each cut by its own stripe: both put points on the edge while it is still whole on the other side."""

    def test_no_point_is_left_on_one_side(self):
        s = skin()
        places = ((0.0, 0.0, -1.0), (1.0, 0.0, -1.0), (1.0, 0.0, 0.0), (0.0, 0.0, 0.0), (1.0, 0.0, 1.0), (0.0, 0.0, 1.0))
        low_left, low_right, mid_right, mid_left, top_right, top_left = (s.vert(p, "spine_01") for p in places)
        faces = [[mid_left, mid_right, top_right, top_left], [low_left, low_right, mid_right, mid_left]]
        for number, left, right in ((0, .2, .3), (1, .7, .8)):
            s.inlays.append((range(number, number + 1), [(left, -2.0), (right, -2.0), (right, 2.0), (left, 2.0)], "red", None, (0, 2), 0))
        colours = ["white", "white"]
        s._cut(faces, colours, [0, 1])
        self.assertEqual([], left_on_one_side(s, faces))


class MarksOnAGrownHead(unittest.TestCase):
    """A detail cut into the head is drawn on the head as it was, and grows with it; one on the body stays."""

    def test_the_outline_grows_with_the_head_alone(self):
        s = skin()
        for bone in ("Head", "spine_01"):
            corners = [s.vert(p, bone) for p in ((0.0, 0.0, 2.0), (1.0, 0.0, 2.0), (1.0, 0.0, 3.0), (0.0, 0.0, 3.0))]
            s.faces.append(corners)
        square = [(.2, 2.2), (.4, 2.2), (.4, 2.4), (.2, 2.4)]
        for number in (0, 1):
            s.inlays.append((range(number, number + 1), list(square), "red", lambda c: c[0] < .5, (0, 2), 0))
        s.grow_head(2.0, pivot=(0.0, 0.0, 2.0), marks=True)
        head, body = s.inlays
        self.assertEqual([(round(x, 6), round(z, 6)) for x, z in head[1]], [(.4, 2.4), (.8, 2.4), (.8, 2.8), (.4, 2.8)])
        self.assertEqual(body[1], square)
        self.assertTrue(head[3](Vector((.9, 0.0, 2.5))))                  # .45 on the head as drawn
        self.assertFalse(body[3](Vector((.9, 0.0, 2.5))))


if __name__ == "__main__":
    unittest.main()
