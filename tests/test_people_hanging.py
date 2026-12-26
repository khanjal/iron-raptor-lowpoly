"""Cloth that hangs from the waist: sitting, the front of a long garment's hem stays down over the shins; and the end of a sash stays out of the leg
it hangs over."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_people_cloth as cloth_test  # noqa: E402
import test_people_transitions as transitions  # noqa: E402
from peoplerig import ROOT, Skinned, surfaces  # noqa: E402

RISE = .15                  # m: the most the front of a hem may stand above where it hangs, sitting; more is an awning over bare shins
RISES = {"GP_Grey_04": .165}      # whose legs hang 139 mm off the floor and carry the hem up with them: 23 mm more than the shins
SHIN = .5                   # m: a garment that ends above this has no hem at the shins
FRONT = (.02, .30)          # m: how far ahead of the middle, and how far to a side at most, the front of a hem is
SASHED = "GP_Nordic_08"
SASH = ("straw", "screen")
DEEP, FOLDED = .025, .040   # m: how far into the leg the sash may go, and where a crouch folds the thigh up into the hip
LEG = ("thigh_l", "calf_l", "pelvis")


def front_hem(model, swatch, painted_seat):
    """The corners of a long garment's hem in front of the shins; none for a garment that ends higher."""
    worn = {i for face in cloth_test.garment(model, swatch, painted_seat)[0] for i in face}
    if not worn or min(model.points[i][1] for i in worn) > SHIN:
        return []
    low = min(model.points[i][1] for i in worn) + .04
    return [i for i in worn if model.points[i][1] < low and model.points[i][2] > FRONT[0] and abs(model.points[i][0]) < FRONT[1]]


def sash_end(model):
    """The corners of the loose end of the sash, down over the left hip."""
    place = [tuple(round(c, 5) for c in p) for p in model.points]
    colours = {i: colour for face, colour in zip(model.faces, model.swatches) for i in face}
    ends = [found for found in surfaces(model, place.__getitem__)
            if len(found) == 12 and {colours[i] for i in found} <= set(SASH) and .7 < min(model.points[i][1] for i in found) < .9
            and all(model.points[i][2] > .06 and model.points[i][0] > .03 for i in found)]
    if len(ends) != 1:
        raise AssertionError(f"{len(ends)} ends of a sash found")
    return ends[0]


def reach(point, way, triangle):
    """How far along the way from the point the triangle is met, or None."""
    a, b, c = triangle
    u, v = sub(b, a), sub(c, a)
    across = cross(way, v)
    size = dot(u, across)
    if abs(size) < 1e-12:
        return None
    start = sub(point, a)
    first = dot(start, across) / size
    other = cross(start, u)
    second = dot(way, other) / size
    if first < 0 or second < 0 or first + second > 1:
        return None
    far = dot(v, other) / size
    return far if far > 0 else None


def sub(a, b):
    return a[0] - b[0], a[1] - b[1], a[2] - b[2]


def cross(a, b):
    return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def away(point, triangle):
    """How far the point is from the triangle."""
    a, b, c = triangle
    edges = ((a, b), (b, c), (c, a))
    normal = cross(sub(b, a), sub(c, a))
    size = dot(normal, normal)
    if size > 1e-14:
        off = dot(sub(point, a), normal) / size
        flat = tuple(point[k] - off * normal[k] for k in range(3))
        if all(dot(cross(sub(y, x), sub(flat, x)), normal) >= 0 for x, y in edges):
            return math.dist(point, flat)
    return min(math.dist(point, cloth_test.along(point, x, y)) for x, y in edges)


def boxed(triangles):
    """Each triangle with its box, a little larger than it: only a triangle whose box a point is in can be near the point."""
    return [(tuple(min(p[k] for p in t) - .12 for k in range(3)), tuple(max(p[k] for p in t) + .12 for k in range(3)), t) for t in triangles]


def depth(point, bones, leg, known):
    """How far the point is inside the leg, where that is more than `known` (else 0): the leg's surface lies further from its bone than the point does."""
    way = sub(point, cloth_test.nearest(point, bones))
    size = math.hypot(*way)
    if size < 1e-6:
        return 0.0
    way = tuple(x / size for x in way)
    x, y, z = point
    near = [t for low, high, t in leg if low[0] <= x <= high[0] and low[1] <= y <= high[1] and low[2] <= z <= high[2]]
    met = [far for far in (reach(point, way, t) for t in near) if far is not None and far < .12]
    if not met or min(met) <= known:          # the surface is no nearer than where the way out meets it
        return 0.0
    return min(away(point, t) for t in near)


class PeopleHanging(unittest.TestCase):
    def test_the_front_of_a_long_hem_stays_down_sitting(self):
        looked = []
        for name, swatch in cloth_test.LONG.items():
            person, mesh = name.split("#")
            if swatch == cloth_test.CAPE:
                continue
            path = ROOT / "site" / "models" / f"{person}.glb"
            model = Skinned(path, int(mesh))
            hem = front_hem(model, swatch, person in cloth_test.PAINTED_SEATS)
            if not hem:
                continue
            looked.append(person)
            surface = transitions.Surface(path, int(mesh))
            for clip, at in (("Sit", 0), ("SitDown", -1), ("StandUp", 0)):
                if clip not in model.model.clips:
                    continue
                key = at % model.model.keys(clip)
                with self.subTest(name, clip=clip):
                    corners = surface.corners(clip, key)
                    self.assertLessEqual(max(corners[i][1] - model.points[i][1] for i in hem), RISES.get(person, RISE))
        self.assertIn("GP_Nordic_07", looked)
        self.assertGreaterEqual(len(looked), 8, looked)

    def test_the_end_of_a_sash_stays_out_of_the_leg(self):
        path = ROOT / "site" / "models" / f"{SASHED}.glb"
        model = Skinned(path, 0)
        end = sash_end(model)
        leg = [face for face in model.faces if not set(face) & end and all(model.lead[i] in LEG for i in face)]
        edges = sorted({tuple(sorted(pair)) for a, b, c in model.faces if {a, b, c} <= end for pair in ((a, b), (b, c), (c, a))})
        surface = transitions.Surface(path, 0)
        for clip in model.model.clips:
            with self.subTest(clip=clip):
                worst = 0.0
                for key in range(model.model.keys(clip)):
                    corners = surface.corners(clip, key)
                    bones = cloth_test.ready(cloth_test.bones(model, model.pose(clip, key))["l"])
                    triangles = boxed([corners[i] for i in face] for face in leg)
                    points = [corners[i] for i in end] + [tuple((corners[a][k] + corners[b][k]) / 2 for k in range(3)) for a, b in edges]
                    for point in points:
                        worst = max(worst, depth(point, bones, triangles, worst))
                self.assertLessEqual(worst, FOLDED if clip.startswith("Crouch") else DEEP, "the sash's end inside the leg, m")


if __name__ == "__main__":
    unittest.main()
