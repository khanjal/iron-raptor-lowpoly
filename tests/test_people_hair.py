"""Hair hangs as one: pieces of a person's hair that touch at rest still touch in every clip and with the head turned or tilted; long hair bends
without any stretch of it being left behind, lies on the back below the shoulder blades, and goes into neither neck, shoulders nor chest."""

import itertools
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
import shapekeys  # noqa: E402
from peoplerig import PEOPLE, PALETTE, ROOT, Skinned, surfaces  # noqa: E402

# degrees to the side and up: turned, nodded and both together. 51 up is how far the head is from the chest in a crouch
HEADS = ((70, 0), (-70, 0), (0, 35), (0, -40), (70, -40), (-70, -40), (70, 35), (-70, 35), (0, 51))
KEYS = 8                                           # keys looked at in each clip
TOUCH = .004                                       # m between two pieces that count as touching
PARTED = .008                                      # m: touching pieces this far apart in a pose have come apart
DEEP = .005                                        # m a piece of long hair may go into the body
GROWN = .05                                        # m an edge of long hair may grow: longer, and one end has been left behind by the other
DEEP_BACK = .003                                   # m the sheet down the back may go into it
GAP = .012                                         # m that sheet may stand off the back from the shoulder blades down
BLADES = .07                                       # m the shoulder blades are under the neck bone
CELL = .03                                         # m: the squares the body's faces are filed in
LONG_HAIR = ("GP_Nordic_01", "GP_Nordic_02", "GP_Nordic_03", "GP_Nordic_04", "GP_Nordic_05",
             "GP_Nordic_06", "GP_Nordic_07", "GP_Nordic_08", "GP_Nordic_09")
DOWN_THE_BACK = ("GP_Nordic_01", "GP_Nordic_02", "GP_Nordic_07")     # hair long enough to lie on the back; the others' ends at the shoulders or above
DOWN_THE_CHEST = ("GP_Nordic_02", "GP_Nordic_05", "GP_Nordic_07")    # a strand or a braid comes down onto the chest
ON_CHEST = .010                                    # m the most it may stand off the clothes there
BODY = ("spine", "clavicle", "upperarm", "pelvis", "neck")


def hair_of(asset):
    """The person's hair as connected pieces, each a list of faces, and the model."""
    swatch = next(PALETTE[p["swatch"]] for p in asset["paintable"] if p["part"] == "Hair")
    model = Skinned(ROOT / "site" / asset["glb"])
    faces = [f for f, s in zip(model.faces, model.swatches) if s == swatch]
    places = [tuple(round(c, 4) for c in p) for p in model.points]
    only = type("Hair", (), {"faces": faces, "points": model.points})
    pieces = []
    for members in surfaces(only, places.__getitem__):
        mine = [f for f in faces if f[0] in members]
        if mine:
            pieces.append(mine)
    return model, pieces


def poses(model):
    """(name, the points) at rest, with the head held each way and through every clip."""
    yield "rest", model.points
    for yaw, pitch in HEADS:
        yield f"head {yaw}, {pitch}", model.turned(yaw, pitch)
    model.mesh_number = 0
    shaped = shapekeys.Shaped(model)
    for clip in model.model.clips:
        keys = model.model.keys(clip)
        for key in range(0, keys, max(1, keys // KEYS)):
            # on a bed hair has a shape of its own, and it is drawn with it
            yield f"{clip} key {key}", shaped.place(clip, key) if clip in ("LieDown", "Sleep", "GetUp") else model.skinned(model.pose(clip, key))


def distance(p, tri):
    """How far the point is from the triangle."""
    a, b, c = tri
    ab, ac, ap = glbrig.sub(b, a), glbrig.sub(c, a), glbrig.sub(p, a)
    normal = glbrig.cross(ab, ac)
    size = glbrig.dot(normal, normal)
    if size > 0:
        u = glbrig.dot(glbrig.cross(ap, ac), normal) / size
        v = glbrig.dot(glbrig.cross(ab, ap), normal) / size
        if u >= 0 and v >= 0 and u + v <= 1:
            return abs(glbrig.dot(ap, normal)) / math.sqrt(size)
    return min(to_line(p, a, b), to_line(p, b, c), to_line(p, c, a))


def to_line(p, a, b):
    way = glbrig.sub(b, a)
    t = max(0.0, min(1.0, glbrig.dot(glbrig.sub(p, a), way) / (glbrig.dot(way, way) or 1.0)))
    return math.dist(p, tuple(x + w * t for x, w in zip(a, way)))


def spots(points, piece):
    """The corners, middles of edges and middle of every face of a piece."""
    out = []
    for f in piece:
        a, b, c = (points[i] for i in f)
        out += [a, b, c]
        out += [tuple((x + y) / 2 for x, y in zip(u, v)) for u, v in ((a, b), (b, c), (c, a))]
        out.append(tuple(sum(v) / 3 for v in zip(a, b, c)))
    return list(dict.fromkeys(out))


def boxed(piece, points, margin):
    lows = [min(points[i][k] for f in piece for i in f) - margin for k in range(3)]
    highs = [max(points[i][k] for f in piece for i in f) + margin for k in range(3)]
    return lambda p: all(low <= x <= high for low, x, high in zip(lows, p, highs))


def near(points, one, other, limit):
    """Whether any spot of either piece is within `limit` of the other."""
    for a, b in ((one, other), (other, one)):
        within = boxed(b, points, limit)
        tris = [[points[i] for i in f] for f in b]
        if any(within(p) and any(distance(p, t) <= limit for t in tris) for p in spots(points, a)):
            return True
    return False


def grown(rest, points, pieces):
    """The most any edge of the hair is longer than at rest, in metres."""
    edges = {(a, b) for piece in pieces for f in piece for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0]))}
    return max(math.dist(points[a], points[b]) - math.dist(rest[a], rest[b]) for a, b in edges)


def under_side(model, piece):
    """The faces of a piece behind the body, from the shoulder blades down, that are turned to it: what lies on the back."""
    blades = model.at("neck_01")[1] - BLADES
    out = []
    for f in piece:
        a, b, c = (model.points[i] for i in f)
        normal = glbrig.cross(glbrig.sub(b, a), glbrig.sub(c, a))
        if max(a[1], b[1], c[1]) <= blades and a[2] + b[2] + c[2] < -.09 and normal[2] > .5 * math.hypot(*normal):
            out.append(f)
    return out


def standing_off(points, under, body):
    """The furthest any spot of those faces is from the body, in metres (no further than CELL is looked for)."""
    filed = {}
    for f in body:
        tri = [points[i] for i in f]
        spans = [range(math.floor((min(p[k] for p in tri) - CELL) / CELL), math.floor((max(p[k] for p in tri) + CELL) / CELL) + 1) for k in range(3)]
        for cell in itertools.product(*spans):
            filed.setdefault(cell, []).append(tri)
    return max(min((distance(p, tri) for tri in filed.get(tuple(math.floor(x / CELL) for x in p), ())), default=CELL) for p in spots(points, under))


def joined(points, pieces, limit=TOUCH):
    return [(i, j) for i in range(len(pieces)) for j in range(i + 1, len(pieces)) if near(points, pieces[i], pieces[j], limit)]


def on_chest(model, piece):
    """The faces of a piece in front of the body, from just under the neck bone down, that are turned to it: what lies on the shoulder and the chest."""
    top = model.at("neck_01")[1] - .02
    out = []
    for f in piece:
        a, b, c = (model.points[i] for i in f)
        normal = glbrig.cross(glbrig.sub(b, a), glbrig.sub(c, a))
        if a[1] + b[1] + c[1] <= 3 * top and a[2] + b[2] + c[2] > .15 and -(normal[1] + normal[2]) > .7 * math.hypot(*normal):
            out.append(f)
    return out


class Solid:
    """The body's faces, filed by where they stand as seen from the front, so that a point is asked only about the few in front of and behind it."""

    def __init__(self, points, faces):
        self.tris = [[points[i] for i in f] for f in faces]
        self.filed = {}
        for tri in self.tris:
            columns, rows = ({math.floor(p[k] / CELL) for p in tri} for k in (0, 1))
            for column in range(min(columns), max(columns) + 1):
                for row in range(min(rows), max(rows) + 1):
                    self.filed.setdefault((column, row), []).append(tri)

    def odd(self, p):
        """Whether the faces in front of the point, and those behind it, are an odd number. (The neck is open at the top, so not looked at from above.)"""
        aim = (p[0] + 1.3e-6, p[1] + 1.7e-6, p[2])          # off the edges the faces share
        near_by = self.filed.get((math.floor(aim[0] / CELL), math.floor(aim[1] / CELL)), ())
        return [sum((glbrig.hit(aim, (0.0, 0.0, way), tri) or 0) > 0 for tri in near_by) % 2 == 1 for way in (1.0, -1.0)]

    def holds(self, p):
        """Whether the point is inside: an odd number of faces to one side of it at least, and the body all round it."""
        return any(self.odd(p)) and self.around(p) > .5

    def around(self, p):
        """How much of the way round the point the faces are: near 1 in the body, near 0 outside it. A line that goes in by an open sleeve or neck and out
        through one wall meets an odd number of faces too, but the wall is on one side of the point only (the body here ends at the elbows)."""
        total = 0.0
        for tri in self.tris:
            a, b, c = (glbrig.sub(q, p) for q in tri)
            x, y, z = math.hypot(*a), math.hypot(*b), math.hypot(*c)
            total += math.atan2(glbrig.dot(a, glbrig.cross(b, c)), x * y * z + glbrig.dot(a, b) * z + glbrig.dot(b, c) * x + glbrig.dot(c, a) * y)
        return total / (2 * math.pi)

    def depth(self, spots_):
        """How deep the deepest of the points is inside, in metres."""
        return max((min(distance(p, tri) for tri in self.tris) for p in spots_ if self.holds(p)), default=0.0)


def body_of(model, pieces):
    hair = {f for piece in pieces for f in piece}
    return [f for f in model.faces if f not in hair and all(model.lead[i].startswith(BODY) for i in f)]


class PeopleHair(unittest.TestCase):
    walked = LONG_HAIR[::2]    # every other one: test_people_hair_rest.py walks the rest, and the runner runs the two side by side

    def test_pieces_that_touch_still_touch(self):
        for asset in (a for a in PEOPLE if a["id"] in self.walked):
            model, pieces = hair_of(asset)
            together = joined(model.points, pieces)
            for name, points in poses(model):
                apart = [(i, j) for i, j in together if not near(points, pieces[i], pieces[j], PARTED)]
                self.assertEqual(apart, [], f"{asset['id']} {name}")

    def test_long_hair_is_not_left_behind(self):
        for asset in (a for a in PEOPLE if a["id"] in self.walked):
            model, pieces = hair_of(asset)
            for name, points in poses(model):
                self.assertLessEqual(grown(model.points, points, pieces), GROWN, f"{asset['id']} {name}")

    def test_long_hair_stays_out_of_the_body(self):
        for asset in (a for a in PEOPLE if a["id"] in self.walked):
            model, pieces = hair_of(asset)
            body = body_of(model, pieces)
            limits = [DEEP_BACK if under_side(model, piece) else DEEP for piece in pieces]
            for name, points in poses(model):
                solid = Solid(points, body)
                for n, piece in enumerate(pieces):
                    self.assertLessEqual(solid.depth(spots(points, piece)), limits[n], f"{asset['id']} piece {n}, {name}")

    def test_long_hair_lies_on_the_back(self):
        for asset in (a for a in PEOPLE if a["id"] in DOWN_THE_BACK and a["id"] in self.walked):
            model, pieces = hair_of(asset)
            body = body_of(model, pieces)
            under = [f for piece in pieces for f in under_side(model, piece)]
            self.assertTrue(under, f"{asset['id']}: no hair lies on its back")
            for name, points in poses(model):
                self.assertLessEqual(standing_off(points, under, body), GAP, f"{asset['id']} {name}")

    def test_hair_lies_on_the_chest(self):
        for asset in (a for a in PEOPLE if a["id"] in DOWN_THE_CHEST and a["id"] in self.walked):
            model, pieces = hair_of(asset)
            body = body_of(model, pieces)
            under = [f for piece in pieces for f in on_chest(model, piece)]
            self.assertTrue(under, f"{asset['id']}: no hair lies on its chest")
            for name, points in poses(model):
                self.assertLessEqual(standing_off(points, under, body), ON_CHEST, f"{asset['id']} {name}")


if __name__ == "__main__":
    unittest.main()
