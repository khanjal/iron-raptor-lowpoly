"""Two ends the first Reptilians let out: the neck's lower one, through the upper back, and a heel in a run, into the tail. Both on all seven, in every clip."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import ROOT, Skinned  # noqa: E402
from test_reptilian import DEEP, RAYS, REPTILIANS, off, parts, place  # noqa: E402

TAIL_PLACES, NECK_PLACES, RING = 72, 60, 10      # the tail's and the neck's surfaces, and the corners of one of the neck's rings
NEAR = .16                                       # a point inside the tail is nearer than this to one of its corners


def within(point, triangles):
    """Whether the point is inside the closed surface made of the triangles."""
    return sum(sum(1 for tri in triangles if (t := glbrig.hit(point, way, tri)) is not None and t > 0) % 2 for way in RAYS) >= 2


class Ends(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = [(a["id"], Skinned(ROOT / "site" / a["glb"])) for a in REPTILIANS]

    def test_the_necks_end_stays_in_the_back(self):
        for aid, model in self.models:
            at = place(model)
            neck = next(p for p in parts(model) if len({at[i] for i in p[0]}) == NECK_PLACES and {"neck_01", "spine_03"} <= {model.lead[i] for i in p[0]})
            end = sorted({at[i]: i for i in neck[0]}.values(), key=lambda i: model.points[i][1])[:2 * RING]           # the two rings under the shoulders
            middle = sum(model.points[i][2] for i in end) / len(end)
            back = [i for i in end if model.points[i][2] < middle]
            trunk = max(parts(model), key=lambda p: sum(model.lead[i].startswith("calf") for i in p[0]))[1]
            for clip in model.model.clips:
                keys = model.model.keys(clip)
                for key in range(0, keys, max(1, keys // (30 if clip == "Look" else 4))):          # the neck moves furthest in Look
                    pose = model.pose(clip, key)
                    moved = {i: model.moved(pose, i) for i in {i for f in trunk for i in f}}
                    triangles = [[moved[i] for i in f] for f in trunk]
                    with self.subTest(aid, clip=clip):
                        self.assertEqual([i for i in back if not within(model.moved(pose, i), triangles)], [], f"key {key}: out of the back")

    def test_there_are_tails_to_check(self):
        self.assertEqual(sorted(aid for aid, model in self.models if tails(model)), [f"GP_Reptilian_0{n}" for n in range(1, 7)])

    def test_no_foot_goes_into_the_tail(self):
        for aid, model in self.models:
            feet = list({place(model)[i]: i for i, bone in enumerate(model.lead) if bone.startswith(("calf", "foot", "ball"))}.values())
            for faces in tails(model):
                corners = sorted({i for f in faces for i in f})
                for clip in model.model.clips:
                    keys = model.model.keys(clip)
                    for key in range(0, keys, 8 if keys > 100 else 2):
                        pose = model.pose(clip, key)
                        with self.subTest(aid, clip=clip):
                            self.assertLess(deepest(model, pose, feet, faces, corners), DEEP, f"key {key}")


def tails(model):
    """The tail's faces (none on the one without a tail)."""
    at = place(model)
    return [p[1] for p in parts(model) if len({at[i] for i in p[0]}) == TAIL_PLACES and all(model.lead[i] == "pelvis" or model.lead[i].startswith("tail_") for i in p[0])]


def deepest(model, pose, spots, faces, corners):
    """How far the deepest of the spots is inside the surface of the faces, whose corners are given."""
    moved = {i: model.moved(pose, i) for i in corners}
    triangles = [[moved[i] for i in f] for f in faces]
    worst = 0.0
    for spot in spots:
        point = model.moved(pose, spot)
        if any(sum((p - q) ** 2 for p, q in zip(point, corner)) < NEAR ** 2 for corner in moved.values()) and within(point, triangles):
            worst = max(worst, min(off(point, tri) for tri in triangles))
    return worst


if __name__ == "__main__":
    unittest.main()
