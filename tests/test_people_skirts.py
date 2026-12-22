"""Skirts and the robe: no edge of a leg crosses the cloth above the hem, in any clip, at keys and between them."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import ROOT, SKIRTED, Skinned  # noqa: E402
from test_people_cloth import LONG, Cloth, garment  # noqa: E402


def pierced(model, cloth, edges, matrices):
    """How many edges of the legs cross the cloth. A leg that leaves a skirt below its hem goes out by the opening and crosses nothing, so any
    crossing is a leg through the cloth, however the cloth has folded."""
    points = {i: model.moved(matrices, i) for i in {i for f in cloth for i in f} | {i for edge in edges for i in edge}}
    worn = Cloth([[points[i] for i in f] for f in cloth])
    return sum(1 for a, b in edges
               if any(0.0 < t < 1.0 for t in worn.met(points[a], glbrig.sub(points[b], points[a]), points[b], True)))


def leg_edges(model, cloth, legs):
    """The edges of the legs above the hem (at rest): below it a shin or a foot is bare, and in a deep crouch the hanging cloth lies against it."""
    hem = min(model.points[i][1] for f in cloth for i in f)
    return sorted({(min(a, b), max(a, b)) for f in legs for a, b in zip(f, (f[1], f[2], f[0])) if min(model.points[a][1], model.points[b][1]) >= hem})


def samples(keys):
    """Some two dozen times through a clip, whole keys and places between keys."""
    step = max(1.5, (keys - 1) / 24)
    return [n * step for n in range(int((keys - 1) / step) + 1)]


def piercings(model, cloth, edges):
    """{clip: the most edges of a leg through the cloth at one time}."""
    found = {}
    for clip in model.model.clips:
        most = max(pierced(model, cloth, edges, model.model.pose(clip, key)) for key in samples(model.model.keys(clip)))
        if most:
            found[clip] = most
    return found


class PeopleSkirts(unittest.TestCase):
    def test_no_leg_goes_through_a_skirt_or_robe(self):
        for person in SKIRTED:
            with self.subTest(person):
                model = Skinned(ROOT / "site" / "models" / f"{person}.glb")
                cloth, legs = garment(model, LONG[f"{person}#0"])
                self.assertEqual(piercings(model, cloth, leg_edges(model, cloth, legs)), {})

    def test_a_skirt_that_does_not_follow_the_legs_is_caught(self):
        model = Skinned(ROOT / "site" / "models" / f"{SKIRTED[-1]}.glb")
        cloth, legs = garment(model, LONG[f"{SKIRTED[-1]}#0"])
        pelvis = model.model.names.index("pelvis")
        for i in {i for f in cloth for i in f}:
            model.held[i] = ((pelvis, 1.0),)
        self.assertGreater(pierced(model, cloth, leg_edges(model, cloth, legs), model.model.pose("Run", model.model.keys("Run") // 3)), 0)


if __name__ == "__main__":
    unittest.main()
