"""Marks on the ships, their fittings and terminals are colour in the surface: no face lies a hair in front of another of a different colour, as a
raised stripe, key print or readout would. Read from the GLBs, without Blender."""
import unittest

from tests import glbflicker
from tests.glbflicker import clipped, dot, faces, hit, minus
from tests.test_flush_marks import MODELS, triangles
from tests.test_paints import ENTRIES
from tests.test_ship_flicker import SHIP_FILES

LOW, HIGH = glbflicker.APART, 0.0035          # m in front: nearer is flicker (test_ship_flicker), further is a part with a shape of its own
CLEAR = 0.02                                  # m of open space in front that make a face one a person can look at, in a room as much as outside
GLASS = {i for i, (name, *_) in enumerate(ENTRIES) if "glass" in name}          # a pane over something is not a mark on it


def open_to_view(found, point, normal):
    """Is there open space in front: nothing within CLEAR, and the first thing further off is not the inside of a solid the point is buried in."""
    start = tuple(point[k] + normal[k] * 2e-4 for k in range(3))
    nearest = min(((t, face) for face in found if (t := hit(start, normal, face.tri)) is not None and t > 1e-5), key=lambda h: h[0], default=None)
    return nearest is None or (nearest[0] > CLEAR and dot(nearest[1].normal, normal) < 0)


def overlap(a, b):
    """(area, a point of a) of where two near-parallel faces lie over each other, seen along a's normal; None if they do not."""
    axis = max(range(3), key=lambda k: abs(a.normal[k]))
    keep = [k for k in range(3) if k != axis]
    poly = clipped(*[[tuple(p[k] for k in keep) for p in f.tri] for f in (a, b)])
    if not poly:
        return None
    middle = [0.0, 0.0, 0.0]
    for i, k in enumerate(keep):
        middle[k] = sum(p[i] for p in poly) / len(poly)
    middle[axis] = a.tri[0][axis] - sum(a.normal[k] * (middle[k] - a.tri[0][k]) for k in keep) / a.normal[axis]
    area = abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1]))) / 2 / abs(a.normal[axis])
    return area, middle


def standing(face, other):
    """(gap, mark, face under it, point on the mark) where two faces of different colours lie a hair apart, or None."""
    if other.swatch == face.swatch or {face.swatch, other.swatch} & GLASS or dot(other.normal, face.normal) < glbflicker.PARALLEL:
        return None
    if any(other.low[i] > face.high[i] + HIGH or face.low[i] > other.high[i] + HIGH for i in (0, 1)):
        return None
    over = overlap(face, other)
    if over is None or over[0] <= glbflicker.AREA:
        return None
    middle = over[1]
    apart = dot(other.normal, minus(middle, other.tri[0]))            # measured where they overlap: two faces need not be quite parallel
    if not LOW < abs(apart) <= HIGH:
        return None
    if apart > 0:
        return apart, face, other, tuple(middle)
    return -apart, other, face, tuple(middle[k] - apart * other.normal[k] for k in range(3))


def proud(tris):
    """[(mm, swatch of the mark, swatch under it, point)] of the faces that stand just off another one, where that can be seen."""
    found = sorted(faces(tris), key=lambda f: f.low[2])
    out, active = [], []
    for face in found:
        active = [other for other in active if other.high[2] >= face.low[2] - HIGH]
        for other in active:
            hit_ = standing(face, other)
            if hit_ is None:
                continue
            gap, top, under, point = hit_
            if open_to_view(found, point, top.normal):
                out.append((round(gap * 1000, 1), top.swatch, under.swatch, tuple(round(v, 3) for v in point)))
        active.append(face)
    return out


class ShipMarks(unittest.TestCase):
    def test_no_mark_stands_proud(self):
        for model in SHIP_FILES:
            with self.subTest(model):
                self.assertEqual(proud(triangles(MODELS / f"{model}.glb"))[:4], [])

    def test_a_raised_mark_is_caught_and_a_part_is_not(self):
        def square(swatch, z, half):
            a, b, c, d = (-half, -half, z), (half, -half, z), (half, half, z), (-half, half, z)
            return [(swatch, (a, b, c)), (swatch, (a, c, d))]
        for gap, caught in ((0.0008, True), (0.002, True), (0.0, False), (0.006, False)):
            with self.subTest(gap=gap):
                self.assertEqual(bool(proud(square(1, 0.0, 0.2) + square(2, gap, 0.05))), caught)


if __name__ == "__main__":
    unittest.main()
