"""Both hands of the people who lie down, sleep and get up stay out of what is worn (art/scripts/lie_moves.py): out of a skirt, an apron, a coat, and out of
trousers where thigh and hip meet, whose faces follow two bones and which a test of "the thigh" or "the trunk" passes over. Every key of the two moves.

Reads the same files as test_people_lie.py."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_people_lie import CLIPS, HANDS, Person, files  # noqa: E402

CELL = .05
TWO_WALLS = .25                 # the part of a piece that faces inward from which it has an inner wall
IN_CLOTH = .011                 # metres a hand may be in what is worn, or a hair deeper than Sit has it
IN_SECOND = .030                # the same in a second outfit, which the clips are not fitted to
AXES = ((1, 0, 2), (0, 1, 2), (2, 0, 1))         # a ray's axis and the two across it: up first


def way_of(a, b, c):
    u, v = [b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]
    return u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]


def pieces(model):
    """The faces of a mesh by which hang together, points in one place being one."""
    parent = {}

    def root(p):
        while parent.setdefault(p, p) != p:
            parent[p] = parent[parent[p]]
            p = parent[p]
        return p

    place = [tuple(round(c, 5) for c in p) for p in model.points]
    for a, b, c in model.faces:
        parent[root(place[a])] = root(place[b])
        parent[root(place[b])] = root(place[c])
    found = {}
    for face in model.faces:
        found.setdefault(root(place[face[0]]), []).append(face)
    return list(found.values())


def outside(model, piece):
    """A piece without its inner wall, where it has one: what is under a skirt is under its outside."""
    points = [model.points[i] for i in {i for face in piece for i in face}]
    x, z = (sum(p[k] for p in points) / len(points) for k in (0, 2))
    outer, inner, area = [], 0.0, 0.0
    for face in piece:
        corners = [model.points[i] for i in face]
        way = way_of(*corners)
        size = math.hypot(*way)
        area += size
        if way[0] * (sum(p[0] for p in corners) / 3 - x) + way[2] * (sum(p[2] for p in corners) / 3 - z) < 0:
            inner += size
        else:
            outer.append(face)
    return outer if inner > TWO_WALLS * area else piece


def worn(model):
    """The pieces of trunk, trousers, skirt, apron and coat."""
    out = []
    for piece in pieces(model):
        leads = {model.lead[i] for face in piece for i in face}
        if len(piece) >= 8 and any(lead.startswith(("pelvis", "spine", "thigh")) for lead in leads) and not any(lead.startswith(("lowerarm", "Head", *HANDS)) for lead in leads):
            out.append(outside(model, piece))
    return out


def in_cells(faces, axis):
    """The faces by the cells of the plane across an axis."""
    _, u, v = next(axes for axes in AXES if axes[0] == axis)
    cells = {}
    for face in faces:
        us, vs = [p[u] for p in face], [p[v] for p in face]
        for i in range(math.floor(min(us) / CELL), math.floor(max(us) / CELL) + 1):
            for j in range(math.floor(min(vs) / CELL), math.floor(max(vs) / CELL) + 1):
                cells.setdefault((i, j), []).append(face)
    return cells


def met(p, cells, axes):
    """How far along an axis, both ways, a point's line meets the faces."""
    axis, u, v = axes
    out = []
    for a, b, c in cells.get((math.floor(p[u] / CELL), math.floor(p[v] / CELL)), ()):
        det = (b[v] - c[v]) * (a[u] - c[u]) + (c[u] - b[u]) * (a[v] - c[v])
        if abs(det) < 1e-12:
            continue
        s = ((b[v] - c[v]) * (p[u] - c[u]) + (c[u] - b[u]) * (p[v] - c[v])) / det
        t = ((c[v] - a[v]) * (p[u] - c[u]) + (a[u] - c[u]) * (p[v] - c[v])) / det
        if s >= 0 and t >= 0 and s + t <= 1:
            out.append(s * a[axis] + t * b[axis] + (1 - s - t) * c[axis] - p[axis])
    return out


def wound(p, faces):
    """How much of the way round a point a surface is: 1 inside, 0 outside, a little off by an open waist or hem."""
    total = 0.0
    for face in faces:
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = ((q[0] - p[0], q[1] - p[1], q[2] - p[2]) for q in face)
        la, lb, lc = math.sqrt(ax * ax + ay * ay + az * az), math.sqrt(bx * bx + by * by + bz * bz), math.sqrt(cx * cx + cy * cy + cz * cz)
        solid = ax * (by * cz - bz * cy) + ay * (bz * cx - bx * cz) + az * (bx * cy - by * cx)
        total += math.atan2(solid, la * lb * lc + (ax * bx + ay * by + az * bz) * lc + (bx * cx + by * cy + bz * cz) * la + (cx * ax + cy * ay + cz * az) * lb)
    return total / (2 * math.pi)


def sunk(points, faces):
    """How deep the deepest of some points is in a piece that may be open at waist and hem: to the nearest of it straight up or level."""
    corners = [p for face in faces for p in face]
    low, high = ([pick(p[k] for p in corners) for k in range(3)] for pick in (min, max))
    near = [p for p in points if all(low[k] < p[k] < high[k] for k in range(3))]
    if not near:
        return 0.0
    cells = [in_cells(faces, axes[0]) for axes in AXES[:1]]
    deepest = 0.0
    for p in near:
        up = [far for far in met(p, cells[0], AXES[0]) if far > 0]
        if not up or min(up) <= deepest or wound(p, faces) < .5:
            continue
        if len(cells) == 1:
            cells += [in_cells(faces, axes[0]) for axes in AXES[1:]]
        level = [abs(far) for n in (1, 2) for far in met(p, cells[n], AXES[n])]
        deepest = max(deepest, min(up + level))
    return deepest


@unittest.skipUnless(files(), "no GLB has the sleep clips yet")
class HandsInClothes(unittest.TestCase):
    def test_a_box_open_below_covers_what_is_in_it(self):
        """The measure itself: 30 mm under the top of a box without a bottom, and beside it."""
        corners = {(x, y, z): (x * .2, y * .2, z * .2) for x in (0, 1) for y in (0, 1) for z in (0, 1)}
        sides = (((0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)), ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)), ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)),
                 ((0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)), ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)))
        box = [[corners[side[i]] for i in three] for side in sides for three in ((0, 1, 2), (0, 2, 3))]
        self.assertAlmostEqual(sunk([(.09, .17, .11)], box), .03)
        self.assertEqual(sunk([(.25, .17, .11), (.09, .21, .11)], box), 0.0)

    def test_the_hands_stay_out_of_what_is_worn(self):
        for path in files():
            person = Person(path)
            for n, (model, *_) in enumerate(person.outfits):
                clothes = worn(model)
                for side in ("_l", "_r"):
                    self.look(person, n, clothes, side)

    def look(self, person, n, clothes, side):
        """One hand at every key against each piece."""
        model = person.outfits[n][0]
        hand = [i for i, lead in enumerate(model.lead) if lead.startswith(HANDS) and lead.endswith(side)]
        cloth = sorted({i for piece in clothes for face in piece for i in face})
        mine = (*hand, *cloth)
        at = {i: k for k, i in enumerate(mine)}
        faces = [[[at[i] for i in face] for face in piece] for piece in clothes]

        def depth(clip, key):
            points = person.only(clip, key, n, mine)
            return max(sunk(points[:len(hand)], [[points[i] for i in face] for face in piece]) for piece in faces)

        limit = max(IN_SECOND if n else IN_CLOTH, depth("Sit", 0) + .002)
        for clip in CLIPS:
            deepest = max((depth(clip, key), key) for key in range(0, person.keys(clip), 30 if clip == "Sleep" else 1))
            if "-v" in sys.argv:
                print(f"{person.path.stem} {clip} outfit {n} {side}: {deepest[0] * 1000:.0f} mm at {deepest[1]}, may {limit * 1000:.0f}")
            with self.subTest(who=person.path.stem, clip=clip, outfit=n, side=side, key=deepest[1]):
                self.assertLess(deepest[0], limit)


if __name__ == "__main__":
    unittest.main()
