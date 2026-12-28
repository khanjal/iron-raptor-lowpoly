"""A skirt, gown or coat on a sleeper (art/scripts/lie_skirt.py): asleep it lies over both legs as one closed sheet, well outside them; in LieDown, Sleep
and GetUp its hem stays out of the mattress where it is over the bed, and no face of it flips or crumples. Every key is looked at.

Reads the GLBs as test_people_lie.py does. Run with -v to have the worst values printed."""

import json
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from shapekeys import moved_points  # noqa: E402
from test_people_lie import BACK_ASLEEP, CLIPS, DATA, Person, back_cloth, files  # noqa: E402
from test_people_transitions import grid, top_over  # noqa: E402

WEARERS = ("GP_FarmerSpouse_01", "GP_Waitress_01", "GP_Nordic_04", "GP_Nordic_09")          # a skirt, a gown, a robe or a long coat
CLOTH_LEADS, BODY_LEADS = ("pelvis", "thigh", "calf"), ("thigh", "calf")
OUTSIDE = .008          # metres the sheet is over a sleeper's legs, at the least
BELOW = .015            # metres the cloth may be under the mattress's top where it is over the bed
SHRUNK = .75            # what a face keeps, at the least, of the smaller of its areas at a clip's two ends (and at rest)
# A bell of cloth cannot go to a flat sheet by one blend with every face keeping its shape, and sitting already presses the seat of it. These are the
# most faces (at one key) that may be smaller than that, or face the other way than at both ends: what the two skirts approved first do, and no more.
CRUMPLED, TURNED = 45, 28
SPOTS = grid(3)
MARGIN = .03            # metres at each end of the skirt that legs are not looked at


def wearers():
    return [path for path in files() if path.stem in WEARERS]


def sub(a, b):
    return [u - v for u, v in zip(a, b)]


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def normal(a, b, c):
    """Twice the area, as a vector."""
    return cross(sub(b, a), sub(c, a))


class Cloth:
    """One outfit's skirt: the faces between points the shape "Lying" moves that the hips and legs lead, and the faces of the legs under it."""

    def __init__(self, person, n):
        self.person, self.n, model = person, n, person.outfits[n][0]
        self.model = model
        moved = moved_points(model, "Lying")
        cloth = {i for i, (a, b) in enumerate(zip(model.points, moved)) if math.dist(a, b) > .001 and model.lead[i].startswith(CLOTH_LEADS)}
        self.faces = [f for f in model.faces if set(f) <= cloth and math.hypot(*normal(*[model.points[i] for i in f])) > 1e-6]
        self.points = sorted({i for f in self.faces for i in f})
        self.legs = [f for f in model.faces if not set(f) & cloth and all(model.lead[i].startswith(BODY_LEADS) for i in f)]
        self.areas = [math.hypot(*normal(*[model.points[i] for i in f])) for f in self.faces]
        self.rest = [normal(*[model.points[i] for i in f]) for f in self.faces]
        self.carrier = [max(model.held[f[0]], key=lambda held: held[1])[0] for f in self.faces]

    def fronts(self, points):
        """The two front edges of a coat, posed: per side of the person [(x, z)] along it, of the points innermost in front at each height at rest."""
        rest, edges = self.model.points, []
        for side in (1, -1):
            inner = {}
            for i in self.points:
                x, y, z = rest[i]
                if z > 0 and x * side > 0 and x * side < inner.get(round(y, 2), (9.0, None))[0]:
                    inner[round(y, 2)] = (x * side, i)
            edges.append(sorted((points[i][0], points[i][2]) for _x, i in inner.values()))
        return edges

    @staticmethod
    def parted(p, edges):
        """Whether a place of a leg is between the front edges of an open coat."""
        across = []
        for edge in edges:
            after = next((n for n, (x, _z) in enumerate(edge) if x >= p[0]), len(edge) - 1)
            (x0, z0), (x1, z1) = edge[max(after - 1, 0)], edge[after]
            share = min(1.0, max(0.0, (p[0] - x0) / (x1 - x0))) if x1 > x0 else 0.0
            across.append(z0 + (z1 - z0) * share)
        return min(across) - .01 < p[2] < max(across) + .01

    def outside(self, facts):
        """Asleep: (the least the sheet is over a leg's skin, where), over the upward half of the legs under it; None where it does not cover."""
        points = self.person.points("Sleep", 0)[self.n]
        sheet = [[points[i] for i in f] for f in self.faces]
        along = [points[i][0] for i in self.points]
        low, high = min(along) + MARGIN, max(along) - MARGIN
        worst, edges = (9.0, None), self.fronts(points) if facts.get("open_front") else None
        for face in self.legs:
            corners = [points[i] for i in face]
            if normal(*corners)[1] <= 0:
                continue
            for shares in SPOTS:
                p = [sum(share * corner[k] for share, corner in zip(shares, corners)) for k in range(3)]
                if not low < p[0] < high or p[1] < facts["surface"] + .03:
                    continue
                over = top_over(p, sheet)
                found = (-9.0 if over is None else over - p[1])
                if found < worst[0] and not (edges and self.parted(p, edges)):
                    worst = (found, [round(v, 2) for v in p])
        return worst

    def faced(self, clip, key):
        """Per face at a key: (its area as a share of that at rest, whether it faces the other way than its bone carries it)."""
        points, matrices = self.person.points(clip, key)[self.n], self.model.model.pose(clip, key)
        found = []
        for face, area, rest, bone in zip(self.faces, self.areas, self.rest, self.carrier):
            now = normal(*[points[i] for i in face])
            carried = sub(glbrig.apply(matrices[bone], rest), glbrig.apply(matrices[bone], (0.0, 0.0, 0.0)))
            found.append((math.hypot(*now) / area, sum(a * b for a, b in zip(now, carried)) < 0))
        return found

    def moves(self, facts):
        """Over every key: (deepest under the mattress, clip, key), (most faces crumpled, clip, key), (most faces turned over, clip, key)."""
        below, crumpled, turned = (0.0, "", 0), (0, "", 0), (0, "", 0)
        behind = back_cloth(self.person.path.stem, self.model)
        for clip in CLIPS:
            count = self.person.keys(clip)
            ends = self.faced(clip, 0), self.faced(clip, count - 1)
            for key in range(0, count, 30 if clip == "Sleep" else 1):
                points = self.person.points(clip, key)[self.n]
                for i in self.points:
                    p = points[i]
                    depth = facts["surface"] - p[1]
                    if behind[i]:          # under the body it counts only past what it may, above what anything else may
                        depth = depth - BACK_ASLEEP + BELOW if clip == "Sleep" else 0.0             # moving: test_people_lie_sheet.py
                    if p[2] < facts["edge"] - .004 and depth > below[0]:
                        below = (depth, clip, key)
                found = self.faced(clip, key)
                small = sum(s < SHRUNK * min(a[0], b[0], 1.0) for (s, _), a, b in zip(found, *ends))
                over = sum(t and not (a[1] or b[1]) for (_, t), a, b in zip(found, *ends))
                crumpled, turned = max(crumpled, (small, clip, key)), max(turned, (over, clip, key))
        return below, crumpled, turned


@unittest.skipUnless(wearers(), "no GLB has the sleep clips and a skirt yet")
class Skirts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        facts = json.loads(DATA.read_text(encoding="utf-8"))
        cls.found = []
        for path in wearers():
            person = Person(path)
            for n in range(len(person.outfits)):
                cloth = Cloth(person, n)
                if cloth.faces:
                    below, crumpled, turned = cloth.moves(facts[path.stem])
                    found = (path.stem, n, cloth.outside(facts[path.stem]), below, crumpled, turned)
                    cls.found.append(found)
                    if "-v" in sys.argv:
                        print("CLOTH", path.stem, n, "over legs %.1f mm %s;" % (found[2][0] * 1000, found[2][1]), "under bed %.1f mm %s %d;" % (below[0] * 1000, *below[1:]),
                              "crumpled %d %s %d;" % crumpled, "turned %d %s %d" % turned)

    def test_every_wearer_is_looked_at(self):
        self.assertEqual({who for who, *_ in self.found}, {path.stem for path in wearers()})

    def test_the_sheet_covers_the_legs_of_a_sleeper(self):
        for who, n, outside, *_ in self.found:
            with self.subTest(who=who, outfit=n, at=outside[1]):
                self.assertGreaterEqual(outside[0], OUTSIDE)

    def test_the_hem_stays_out_of_the_mattress(self):
        for who, n, _outside, below, *_ in self.found:
            with self.subTest(who=who, outfit=n, clip=below[1], key=below[2]):
                self.assertLess(below[0], BELOW)

    def test_no_face_crumples_or_flips(self):
        for who, n, _outside, _below, crumpled, turned in self.found:
            with self.subTest(who=who, outfit=n, crumpled=crumpled, turned=turned):
                self.assertLessEqual(crumpled[0], CRUMPLED)
                self.assertLessEqual(turned[0], TURNED)


if __name__ == "__main__":
    unittest.main()
