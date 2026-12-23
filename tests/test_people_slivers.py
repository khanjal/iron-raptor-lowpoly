"""The farmer has no marks that read as a scratch or a spike (seen in the game on the unposed model at night): buttons are cut whole, the moustache has
no upright edges and the hanging ends of the hair are not a thin rim round a hole. Only GP_Farmer_01 for now: the other people who wear these pieces
join when they are rebuilt."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import ROOT, Skinned  # noqa: E402

FARMER = ROOT / "site" / "models" / "GP_Farmer_01.glb"
OUTFITS = (0, 1)                                 # Work, Cold day


def normal(model, face):
    a, b, c = (model.points[i] for i in face)
    way = glbrig.cross(glbrig.sub(b, a), glbrig.sub(c, a))
    size = math.hypot(*way)
    return tuple(x / size for x in way) if size else (0.0, 0.0, 0.0)


def patches(model, swatch):
    """The faces of one swatch in groups that share a corner's place."""
    groups = []
    for face, colour in zip(model.faces, model.swatches):
        if colour != swatch:
            continue
        spots = {tuple(round(c, 4) for c in model.points[i]) for i in face}
        touching = [g for g in groups if g[0] & spots]
        for g in touching:
            groups.remove(g)
        groups.append((spots.union(*(g[0] for g in touching)), [face, *(f for g in touching for f in g[1])]))
    return groups


def filled(model, group):
    """How much of the box round a flat patch, seen from the front, the patch covers."""
    spots, faces = group
    width, height = (max(p[k] for p in spots) - min(p[k] for p in spots) for k in (0, 1))
    area = sum(abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]))
               for a, b, c in ((model.points[i] for i in face) for face in faces)) / 2
    return area / (width * height)


def inside_of_hair(model, yaw, pitch):
    """Rays at the nape from in front (turned yaw round the figure and looking up by -pitch) whose first face is hair seen from behind: not drawn."""
    a, p = math.radians(yaw), math.radians(pitch)
    toward = (math.sin(a) * math.cos(p), math.sin(p), math.cos(a) * math.cos(p))
    across = (math.cos(a), 0.0, -math.sin(a))
    up = glbrig.cross(toward, across)
    chin = model.at("Head")[1]
    triangles = [([model.points[i] for i in face], normal(model, face), colour) for face, colour in zip(model.faces, model.swatches)]
    seen = []
    for u in range(-44, 45):
        for v in range(-20, 25):
            origin = [across[k] * u * .004 + up[k] * v * .004 + toward[k] * 2.0 + (0.0, chin, 0.0)[k] for k in range(3)]
            first = None
            for corners, way, colour in triangles:
                t = glbrig.hit(origin, tuple(-x for x in toward), corners)
                if t is not None and (first is None or t < first[0]):
                    first = (t, way, colour)
            if first and first[2] == "hair_grey" and glbrig.dot(first[1], toward) < -1e-6:
                seen.append((u, v))
    return seen


class FarmerSliverTest(unittest.TestCase):
    def test_the_buttons_are_cut_whole(self):
        model = Skinned(FARMER, 0)
        buttons = patches(model, "straw")
        chest = [g for g in buttons if 1.1 < min(p[1] for p in g[0]) and max(p[1] for p in g[0]) < 1.5]
        self.assertGreaterEqual(len(chest), 4)                       # two pocket flaps and the placket's
        for group in chest:
            self.assertGreater(filled(model, group), .95, sorted(group[0]))

    def test_the_moustache_has_no_upright_edge(self):
        for mesh in OUTFITS:
            model = Skinned(FARMER, mesh)
            chin = model.at("Head")[1]
            front = max(p[2] for p, lead in zip(model.points, model.lead) if lead == "Head" and p[1] < chin + .12)
            walls = [face for face, colour in zip(model.faces, model.swatches)
                     if colour == "hair_grey" and abs(normal(model, face)[2]) < .15
                     and all(abs(model.points[i][0]) < .07 and chin + .04 < model.points[i][1] < chin + .105 and model.points[i][2] > front - .04
                             for i in face)]
            self.assertEqual(walls, [], mesh)

    def test_the_hanging_hair_is_no_rim_round_a_hole(self):
        for mesh in OUTFITS:
            model = Skinned(FARMER, mesh)
            for yaw in (-25, 25):
                self.assertLessEqual(len(inside_of_hair(model, yaw, -12)), 3, (mesh, yaw))


if __name__ == "__main__":
    unittest.main()
