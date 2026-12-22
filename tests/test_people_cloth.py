"""Legs stay inside long clothes: at every second key of every clip (the long, slow ones at two dozen or more keys), no corner or edge of a leg (trousers, stocking or skin) shows through a skirt, a robe
or a coat. A place shows through when the cloth lies between it and the bone it turns on and there is no more cloth beyond it."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import ROOT, SKIRTED, Skinned, surfaces  # noqa: E402

LEG_BONES = ("thigh", "calf", "foot", "ball")
# the long garments, by "id#mesh" (the outfit) and the swatch of their cloth
LONG = {"GP_Waitress_01#0": "cloth_red", "GP_FarmerSpouse_01#0": "cream", "GP_Nordic_01#0": "linen", "GP_FbiAgent_01#0": "navy",
        "GP_FbiAgentF_01#0": "navy", "GP_Mib_01#0": "black", "GP_Grandparent_01#0": "grey_suit", "GP_Worker_01#0": "hi_vis"}


def garment(model, swatch):
    """(the faces of the cloth, the faces of the legs): the cloth is every surface of that swatch that reaches up the back or down past the thighs."""
    place = [tuple(round(c, 5) for c in p) for p in model.points]
    coloured = {i for face, colour in zip(model.faces, model.swatches) if colour == swatch for i in face}
    worn = set()
    for found in surfaces(model, place.__getitem__):
        tall = model.at("Head")[1]
        if found & coloured and (any(model.lead[i] == "spine_03" for i in found) or min(model.points[i][1] for i in found) < .5 * tall):
            worn |= found
    cloth = [f for f in model.faces if all(i in worn for i in f)]
    rest = bones(model, model.model.pose())
    legs = [f for f in model.faces if not any(i in worn for i in f) and all(model.lead[i].startswith(LEG_BONES) and close(model, rest, i) for i in f)]
    return cloth, legs


def close(model, rest, i):
    """Whether a corner is as near its bone as flesh and trousers are (an apron or a tail of cloth hangs further off)."""
    p = model.points[i]
    return min(math.dist(p, along(p, *segment)) for segment in rest[model.lead[i].rsplit("_", 1)[1]]) < .12


def places(legs):
    """The corners and the middles of the edges of the legs, as pairs of vertex numbers."""
    out = set()
    for f in legs:
        for a, b in zip(f, (f[1], f[2], f[0])):
            out |= {(a, a), (min(a, b), max(a, b))}
    return sorted(out)


def along(p, start, end):
    """The point of the segment start-end nearest to p."""
    way = glbrig.sub(end, start)
    t = max(0.0, min(1.0, glbrig.dot(glbrig.sub(p, start), way) / glbrig.dot(way, way)))
    return tuple(s + t * w for s, w in zip(start, way))


def bones(model, matrices):
    """The segments of each leg, posed: thigh, shin and foot."""
    out = {}
    for side in "lr":
        joints = [glbrig.apply(matrices[model.model.names.index(f"{n}_{side}")], model.at(f"{n}_{side}")) for n in LEG_BONES]
        out[side] = list(zip(joints, joints[1:]))
    return out


class Cloth:
    """The cloth's triangles in one pose, sorted into cubes so that only those near a place are tried."""

    def __init__(self, triangles):
        self.all, self.cubes = [], {}
        for tri in triangles:
            low, high = [min(c) for c in zip(*tri)], [max(c) for c in zip(*tri)]
            entry = (low, high, tri)
            for cube in cubes(low, high):
                self.cubes.setdefault(cube, []).append(len(self.all))
            self.all.append(entry)
        self.floor = min(low[1] for low, _high, _tri in self.all)

    def met(self, start, way, end, short):
        """How far along the line (in lengths of way) each face near the stretch start-end crosses it."""
        low = [min(a, b) for a, b in zip(start, end)]
        high = [max(a, b) for a, b in zip(start, end)]
        some = self.all
        if short:
            some = [self.all[i] for i in {i for cube in cubes(low, high) for i in self.cubes.get(cube, ())}]
        near = (tri for lo, hi, tri in some if lo[0] <= high[0] and hi[0] >= low[0] and lo[1] <= high[1] and hi[1] >= low[1]
                and lo[2] <= high[2] and hi[2] >= low[2])
        return [t for t in (glbrig.hit(start, way, tri) for tri in near) if t is not None]

    def shows(self, axis, p):
        """Whether the cloth lies between the bone and the place and nowhere beyond it."""
        way = glbrig.sub(p, axis)
        if not any(.02 < t < 1.0 for t in self.met(axis, way, p, True)):
            return False
        far = tuple(a + 12.0 * w for a, w in zip(axis, way))
        return not any(t >= 1.0 for t in self.met(axis, way, far, False))


def cubes(low, high):
    """The 8 cm cubes a box lies in."""
    x, y, z = (range(int(a // .08), int(b // .08) + 1) for a, b in zip(low, high))
    return [(i, j, k) for i in x for j in y for k in z]


def through(model, cloth, spots, matrices):
    """The places of the legs that show through the cloth in one pose."""
    used = {i for pair in spots for i in pair} | {i for f in cloth for i in f}
    points = {i: model.moved(matrices, i) for i in used}
    worn = Cloth([[points[i] for i in f] for f in cloth])
    legs = bones(model, matrices)
    out = []
    for a, b in spots:
        p = tuple((u + v) / 2 for u, v in zip(points[a], points[b]))
        side = model.lead[a].rsplit("_", 1)[1]
        axis = min((along(p, *segment) for segment in legs[side]), key=lambda q, p=p: sum((u - v) ** 2 for u, v in zip(p, q)))
        if max(p[1], axis[1]) >= worn.floor and worn.shows(axis, p):          # under the lowest of the cloth nothing can lie between
            out.append(p)
    return out


def faults(model, swatch):
    """{clip: (keys with a leg through the cloth, the most places at one key)}."""
    cloth, legs = garment(model, swatch)
    if not cloth or not legs:
        raise AssertionError(f"no cloth or no legs found for {swatch}")
    spots, found = places(legs), {}
    for clip in model.model.clips:
        counts = [len(through(model, cloth, spots, model.pose(clip, key))) for key in range(0, model.model.keys(clip), max(2, model.model.keys(clip) // 24))]
        if any(counts):
            found[clip] = (sum(1 for n in counts if n), max(counts))
    return found


class PeopleCloth(unittest.TestCase):
    def test_no_leg_shows_through_a_long_garment(self):
        for name, swatch in LONG.items():
            person, mesh = name.split("#")
            with self.subTest(name):
                model = Skinned(ROOT / "site" / "models" / f"{person}.glb", int(mesh))
                found = faults(model, swatch)
                # in a squat a shin lies against the back of a skirt below its hem (PeopleSkirts holds what is above it), and a thigh folds up into the
                # belly, through a vest or a cardigan that stops at the hips
                if person in (*SKIRTED, "GP_Grandparent_01", "GP_Worker_01"):
                    found = {clip: seen for clip, seen in found.items() if not clip.startswith("Crouch")}
                self.assertEqual(found, {})


if __name__ == "__main__":
    unittest.main()
