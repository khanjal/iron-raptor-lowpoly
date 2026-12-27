"""Capes, cloaks and drapes: no arm swings through one, and on a chair with a backrest one stays between the sitter and the backrest and ends on the
seat, nothing of it through either."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shapekeys  # noqa: E402
import test_people_transitions as transitions  # noqa: E402
from fastskin import Skinning  # noqa: E402
from peoplerig import ROOT, Skinned, surfaces  # noqa: E402

CAPED = ("GP_Nordic_05", "GP_Nordic_07", "GP_Nordic_08")
FOREARM = ("lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky")
SITTING = ("Sit", "SitDown", "StandUp")
LYING = ("LieDown", "Sleep", "GetUp")
BACKREST_TOP, BACKREST_DEEP = 1.0, .06          # m: how high a chair's back may stand over the floor, and how far behind its face it is looked in


def cape_of(model):
    """The faces of what hangs from the shoulders to below the hips, free of the arms and the head."""
    place = [tuple(round(c, 5) for c in p) for p in model.points]
    tall = model.at("Head")[1]
    worn = set()
    for found in surfaces(model, place.__getitem__):
        heights = [model.points[i][1] for i in found]
        if max(heights) > .8 * tall and min(heights) < .55 * tall and not any(model.lead[i].startswith((*FOREARM, "upperarm", "Head")) for i in found):
            worn |= found
    return [face for face in model.faces if face[0] in worn]


def boxed(points):
    return tuple(tuple(edge(p[k] for p in points) for k in range(3)) for edge in (min, max))


def meet(one, two):
    return all(one[0][k] <= two[1][k] and two[0][k] <= one[1][k] for k in range(3))


def pierces(a, b, tri):
    """Whether the line from a to b goes through the triangle."""
    p, q, r = tri
    way = [b[k] - a[k] for k in range(3)]
    u, v = [q[k] - p[k] for k in range(3)], [r[k] - p[k] for k in range(3)]
    across = (way[1] * v[2] - way[2] * v[1], way[2] * v[0] - way[0] * v[2], way[0] * v[1] - way[1] * v[0])
    size = sum(x * y for x, y in zip(u, across))
    if abs(size) < 1e-12:
        return False
    start = [a[k] - p[k] for k in range(3)]
    first = sum(x * y for x, y in zip(start, across)) / size
    if not 0.0 <= first <= 1.0:
        return False
    other = (start[1] * u[2] - start[2] * u[1], start[2] * u[0] - start[0] * u[2], start[0] * u[1] - start[1] * u[0])
    second = sum(x * y for x, y in zip(way, other)) / size
    return second >= 0.0 and first + second <= 1.0 and 0.0 < sum(x * y for x, y in zip(v, other)) / size < 1.0


def crossings(points, edges, cape):
    """How many of the edges go through the cape."""
    cloth = [(boxed(tri), tri) for tri in ([points[i] for i in face] for face in cape)]
    whole = boxed([p for _box, tri in cloth for p in tri])
    count = 0
    for i, j in edges:
        ends = (points[i], points[j])
        box = boxed(ends)
        if meet(box, whole) and any(meet(box, other) and pierces(*ends, tri) for other, tri in cloth):
            count += 1
    return count


class PeopleCapes(unittest.TestCase):
    def test_no_arm_goes_through_a_cape(self):
        for person in CAPED:
            model = Skinned(ROOT / "site" / "models" / f"{person}.glb")
            cape = cape_of(model)
            self.assertTrue(cape, f"{person}: no cape found")
            arm = [face for face in model.faces if all(model.lead[i].startswith(FOREARM) for i in face)]
            edges = sorted({tuple(sorted(pair)) for a, b, c in arm for pair in ((a, b), (b, c), (c, a))})
            skin = Skinning(model.points, model.held, range(len(model.points)))
            model.mesh_number = 0
            shaped = shapekeys.Shaped(model)          # on a bed a cape has shapes of its own, and it is drawn with them
            for clip in model.model.clips:
                if clip in SITTING:          # the chair's test holds those
                    continue
                with self.subTest(person, clip=clip):
                    place = (lambda key: shaped.place(clip, key)) if clip in LYING else (lambda key: skin.place(model.pose(clip, key)))
                    through = [key for key in range(model.model.keys(clip)) if crossings(place(key), edges, cape)]
                    self.assertEqual(through, [], "keys with the forearm or hand through the cape")

    def test_a_cape_sits_between_the_back_and_the_backrest(self):
        data = json.loads(transitions.DATA.read_text(encoding="utf-8"))
        floor, top = transitions.SEAT["top"] - transitions.SINK, transitions.SEAT["top"]
        half = transitions.SEAT["half"]
        for person in CAPED:
            surface = transitions.Surface(ROOT / "site" / "models" / f"{person}.glb", 0)
            model = surface.model
            cape, mix = cape_of(model), transitions.grid(transitions.CUTS)
            self.assertTrue(cape, f"{person}: no cape found")
            for clip in SITTING:
                chair = data[person]["chair"] - (0.0 if clip == "Sit" else data[person]["offset"])
                face = chair + transitions.BACKREST["front"]
                with self.subTest(person, clip=clip):
                    for key in transitions.looked_at(model.model, clip):
                        corners = surface.corners(clip, key)
                        places = [tuple(sum(s * corners[i][k] for s, i in zip(shares, tri)) for k in range(3)) for tri in cape for shares in mix]
                        slab = [p for p in places if abs(p[0]) <= half and transitions.SEAT["bottom"] <= p[1] < floor
                                and chair + transitions.SEAT["back"] <= p[2] <= chair + transitions.SEAT["front"]]
                        rest = [p for p in places if abs(p[0]) <= half and top <= p[1] <= BACKREST_TOP
                                and face - BACKREST_DEEP <= p[2] < face - transitions.SINK]
                        self.assertEqual((len(slab), len(rest)), (0, 0), f"(through the seat, through the backrest) at key {key}")
                        if clip == "Sit":
                            self.assertGreaterEqual(min(p[1] for p in places), floor, "the cape ends on the seat")
                            self.assertGreaterEqual(min(p[2] for p in places), face - transitions.SINK, "none of it is behind the backrest")


if __name__ == "__main__":
    unittest.main()
