"""art/scripts/leaf_lib.py: no leaf goes under the floor, over a flat top or past a joining end, none is bigger than given, and the
distant outline is one closed solid facing out."""
import sys
import unittest
from pathlib import Path
from random import Random

from tests.test_nature import closed, one_way, solids, volume, welded

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "art" / "scripts"))
import leaf_lib as leaf  # noqa: E402

LOBES = ((-0.3, 0.0, 0.45, 0.5, 0.45, 0.45), (0.35, -0.1, 0.4, 0.42, 0.42, 0.4), (0.0, 0.1, 0.9, 0.38, 0.38, 0.36))
HEDGE = tuple((x, 0.0, 0.62, 0.38, 0.36, 0.62) for x in (-0.75, -0.25, 0.25, 0.75))
STYLE = leaf.Foliage(count=50, length=0.3, width=0.2, floor=0.02)
FLAT = leaf.Foliage(count=80, length=0.24, width=0.16, top=1.25, half=1.0)


CROWN = ((0.0, 0.0, 8.5, 2.6, 2.6, 3.0), (1.2, 0.4, 11.5, 2.2, 2.2, 2.6), (-0.6, -0.5, 13.2, 1.6, 1.6, 1.8))
HIGH_UP = leaf.Foliage(count=90, length=0.9, width=0.6, base=6.0, stems=None)


def area(points):
    a, b, c = points
    return leaf.length_of(leaf.cross(leaf.plus(b, a, -1.0), leaf.plus(c, a, -1.0))) / 2


def y_up(faces):
    """The faces as test_nature reads triangles: (x, z, -y)."""
    return welded([tuple((x, z, -y) for x, y, z in points) for _, points in faces])


def leaves(lobes, style):
    high = leaf.height(lobes, style)
    rng = Random(1)
    return [face for spot in leaf.places(lobes, style, rng) for face in leaf.tuft(spot, style, high, rng)]


def span(a, b):
    return leaf.length_of(leaf.plus(a, b, -1.0))


class LeafLib(unittest.TestCase):
    def test_no_leaf_under_the_floor_or_bigger_than_given(self):
        for lobes, style in ((LOBES, STYLE), (HEDGE, FLAT)):
            faces = leaves(lobes, style)
            self.assertGreater(len(faces), 100)
            for _, (base, a, b) in faces:
                self.assertGreaterEqual(min(base[2], a[2], b[2]), style.floor - 1e-9)
                self.assertLessEqual(max(span(base, a), span(base, b)), style.length + 1e-9)

    def test_a_hedge_is_flat_topped_and_joins(self):
        points = [q for _, tri in leaves(HEDGE, FLAT) for q in tri]
        self.assertLessEqual(max(q[2] for q in points), 1.25 + 1e-9)
        self.assertEqual((min(q[0] for q in points), max(q[0] for q in points)), (-1.0, 1.0))

    def test_cores_stems_and_blossom_are_closed(self):
        made = [leaf.core(LOBES[0], STYLE), leaf.stems(LOBES, STYLE), leaf.spike((0, 0, 1), (0.0, 0.0, 1.0), 0.29, ("a", "b"))]
        for faces in made:
            for part in solids(y_up(faces)):
                self.assertTrue(closed(part) and one_way(part))
                self.assertGreater(volume(part), 0)

    def test_a_crown_starts_at_its_base(self):
        shell = leaf.outline(CROWN, "leaf_dark", HIGH_UP) + [f for lobe in CROWN for f in leaf.core(lobe, HIGH_UP)]
        foliage = leaves(CROWN, HIGH_UP)
        for _, points in shell + foliage:
            self.assertGreaterEqual(min(q[2] for q in points), 6.0 - 1e-9)
            self.assertGreater(area(points), 1e-6)
        third = 6.0 + (leaf.height(CROWN, HIGH_UP) - 6.0) / 3
        low = {colour for colour, points in foliage if max(q[2] for q in points) < third}
        self.assertLessEqual({"pine", "plant_green"}, low)

    def test_a_base_of_nothing_changes_nothing(self):
        plain = leaf.Foliage(count=50, length=0.3, width=0.2, floor=0.02, base=0.0)
        self.assertEqual(leaves(LOBES, plain), leaves(LOBES, STYLE))
        self.assertEqual([p[2] for _, pts in leaf.outline(LOBES, "a", STYLE)[:1] for p in pts][0], 0.02)

    def test_the_far_outline_is_one_closed_low_shape(self):
        for lobes, style, most in ((LOBES, STYLE, 80), (HEDGE, FLAT, 100)):
            tris = y_up(leaf.outline(lobes, "leaf_dark", style))
            self.assertLessEqual(len(tris), most)
            parts = solids(tris)
            self.assertEqual(len(parts), 1)
            self.assertTrue(closed(parts[0]) and one_way(parts[0]))
            self.assertGreater(volume(parts[0]), 0)


if __name__ == "__main__":
    unittest.main()
