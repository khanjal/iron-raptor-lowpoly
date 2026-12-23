"""The farmer has no marks that read as a scratch or a spike (seen in the game on the unposed model at night): buttons are cut whole, the moustache has
no upright edges and lies wholly in front of the beard, and the hanging ends of the hair are not a thin rim round a hole. Only GP_Farmer_01: he alone
wears the shag and the full beard; other people's shirts may still have cut buttons until they are rebuilt."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import ROOT, Skinned  # noqa: E402

FARMER = ROOT / "site" / "models" / "GP_Farmer_01.glb"
OUTFITS = (0, 1)                                 # Work, Cold day
CELL = .02
SAMPLES = [((i + 1 / 3) / 6, (j + 1 / 3) / 6) for i in range(6) for j in range(6 - i)] + [((i + 2 / 3) / 6, (j + 2 / 3) / 6)
                                                                                          for i in range(5) for j in range(5 - i)]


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


class View:
    """A model seen from in front, turned `yaw` round the figure and tilted `pitch` (degrees): what a ray meets first at (across, up)."""

    def __init__(self, model, yaw=0.0, pitch=0.0):
        a, p = math.radians(yaw), math.radians(pitch)
        self.toward = (math.sin(a) * math.cos(p), math.sin(p), math.cos(a) * math.cos(p))
        self.across = (math.cos(a), 0.0, -math.sin(a))
        self.up = glbrig.cross(self.toward, self.across)
        self.model, self.cells = model, {}

    def flat(self, point):
        """(across, up, nearness) of a point."""
        return tuple(glbrig.dot(point, way) for way in (self.across, self.up, self.toward))

    def add(self, number):
        """Put face `number` in the cells its box covers."""
        corners = [self.flat(self.model.points[i]) for i in self.model.faces[number]]
        lows, highs = ([int(math.floor(pick(c[k] for c in corners) / CELL)) for k in (0, 1)] for pick in (min, max))
        for i in range(lows[0], highs[0] + 1):
            for j in range(lows[1], highs[1] + 1):
                self.cells.setdefault((i, j), []).append((number, corners))

    def first(self, u, v):
        """(nearness, face number) of the nearest face at (u, v), or None."""
        found = None
        for number, (a, b, c) in self.cells.get((int(math.floor(u / CELL)), int(math.floor(v / CELL))), ()):
            area = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if not area:
                continue
            s = ((u - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (v - a[1])) / area
            t = ((b[0] - a[0]) * (v - a[1]) - (u - a[0]) * (b[1] - a[1])) / area
            if s < 0 or t < 0 or s + t > 1:
                continue
            near = a[2] + s * (b[2] - a[2]) + t * (c[2] - a[2])
            if found is None or near > found[0]:
                found = (near, number)
        return found


def inside_of_hair(model, yaw, pitch):
    """Rays at the nape from in front whose first face is hair seen from behind, which is not drawn."""
    view, chin = View(model, yaw, pitch), model.at("Head")[1]
    for number, face in enumerate(model.faces):
        if any(chin - .2 < model.points[i][1] < chin + .25 for i in face):
            view.add(number)
    middle = view.flat((0.0, chin, 0.0))
    seen = []
    for u in range(-22, 23):
        for v in range(-10, 13):
            found = view.first(middle[0] + u * .008, middle[1] + v * .008)
            if found and model.swatches[found[1]] == "hair_grey" and glbrig.dot(normal(model, model.faces[found[1]]), view.toward) < -1e-6:
                seen.append((u, v))
    return seen


def moustache(model):
    """The numbers of its faces: the small hair_grey patches of their own on the front of the face."""
    chin = model.at("Head")[1]
    front = max(p[2] for p, lead in zip(model.points, model.lead) if lead == "Head" and p[1] < chin + .12)
    low, high = (-.075, chin + .04, front - .09), (.075, chin + .11, front + .05)
    small = [faces for spots, faces in patches(model, "hair_grey") if all(low[k] < p[k] < high[k] for p in spots for k in range(3))]
    return {i for i, face in enumerate(model.faces) if any(face in faces for faces in small)}


def hidden_share(model):
    """The share of the moustache's front, as seen from straight ahead, that the beard covers."""
    view, own = View(model), moustache(model)
    for number in range(len(model.faces)):
        if number not in own and model.swatches[number] == "hair_grey":
            view.add(number)
    hidden = total = 0.0
    for number in own:
        a, b, c = (view.flat(model.points[i]) for i in model.faces[number])
        area = abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])) / 2
        if normal(model, model.faces[number])[2] < .2:
            continue
        for s, t in SAMPLES:
            u, v, near = (a[k] + s * (b[k] - a[k]) + t * (c[k] - a[k]) for k in range(3))
            found = view.first(u, v)
            hidden += area * bool(found and found[0] > near + 1e-5)
            total += area
    return hidden / total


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
                self.assertLessEqual(len(inside_of_hair(model, yaw, -12)), 1, (mesh, yaw))

    def test_the_beard_covers_no_part_of_the_moustache(self):
        for mesh in OUTFITS:
            model = Skinned(FARMER, mesh)
            self.assertTrue(moustache(model), mesh)
            self.assertLess(hidden_share(model), .001, mesh)


if __name__ == "__main__":
    unittest.main()
