"""The six Greys are one race with six bodies: the same hands and bones, but each its own height, head and build."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import GREYS, ROOT, Skinned  # noqa: E402

FINGERS = ("thumb", "index", "middle", "ring", "pinky")


def finger_points(model):
    """The corners of the left fingers from the wrist, in units of the distance from the shoulder to the wrist: the same for bodies of any size."""
    wrist, shoulder = model.at("hand_l"), model.at("upperarm_l")
    size = math.dist(wrist, shoulder)
    return sorted(tuple(round((a - b) / size, 3) for a, b in zip(p, wrist)) for p, lead in zip(model.points, model.lead) if lead.startswith(FINGERS) and lead.endswith("_l"))


def build(model):
    """(the head's width and height, how far it is carried in front of the hips, the widest part of the shoulders and of the hips), as parts of the height."""
    tall = max(p[1] for p in model.points)
    head = [p for p, lead in zip(model.points, model.lead) if lead == "Head"]
    wide = [2 * max(abs(p[0]) for p, lead in zip(model.points, model.lead) if lead in bones) / tall for bones in (("spine_03",), ("pelvis",))]
    ahead = (max(p[2] for p in head) - model.at("pelvis")[2]) / tall                        # from the bone: a sash or a skirt would hide a stoop
    return (2 * max(abs(p[0]) for p in head) / tall, (max(p[1] for p in head) - min(p[1] for p in head)) / tall, ahead, *wide)


def came_out(edge, tri):
    """How far (meters) an edge comes out of a face it crosses, square to the face, on the side the face looks to."""
    start, end = edge
    t = glbrig.hit(start, glbrig.sub(end, start), tri)
    if t is None or not 0 < t < 1:
        return 0.0
    normal = glbrig.cross(glbrig.sub(tri[1], tri[0]), glbrig.sub(tri[2], tri[0]))
    return max(glbrig.dot(glbrig.sub(p, tri[0]), normal) for p in edge) / math.hypot(*normal)


def lining_outside(model, lining, sleeve, slack=.002):
    """(the left sleeve's lining faces, {clip: how far the lining comes out through the sleeve}), over all clips."""
    elbow = model.at("lowerarm_l")[0]
    arm = [(face, swatch) for face, swatch in zip(model.faces, model.swatches) if all(model.points[i][0] > elbow * .4 for i in face)]
    inner, outer = ([face for face, swatch in arm if swatch == wanted] for wanted in (lining, sleeve))
    edges = {tuple(sorted(pair)) for a, b, c in inner for pair in ((a, b), (b, c), (c, a))}
    found = {}
    for clip in model.model.clips:
        for key in range(0, model.model.keys(clip), 4):
            pose = model.pose(clip, key)
            now = {i: model.moved(pose, i) for i in {i for some in (*edges, *outer) for i in some}}
            out = max(came_out((now[a], now[b]), tuple(now[i] for i in face)) for a, b in edges for face in outer)
            if out > slack:
                found[clip] = max(out, found.get(clip, 0))
    return len(inner), found


class GreyFamily(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = {pid: Skinned(ROOT / "site" / "models" / f"{pid}.glb") for pid in GREYS}

    def test_all_have_the_same_hands(self):
        first = finger_points(self.models[GREYS[0]])
        self.assertGreater(len(first), 50)
        for pid in GREYS[1:]:
            with self.subTest(pid):
                own = finger_points(self.models[pid])
                self.assertEqual(len(own), len(first))
                for some, others in ((own, first), (first, own)):            # nearest, not by sorted place: a glove is a hair larger and sorts otherwise
                    self.assertLess(max(min(math.dist(p, q) for q in others) for p in some), .004)

    def test_all_have_the_same_bones_and_clips(self):
        first = self.models[GREYS[0]].model
        for pid in GREYS[1:]:
            with self.subTest(pid):
                self.assertEqual(self.models[pid].model.names, first.names)
                self.assertEqual(list(self.models[pid].model.clips), list(first.clips))

    def test_no_two_have_the_same_body(self):
        bodies = {pid: build(model) for pid, model in self.models.items()}
        for n, one in enumerate(GREYS):
            for other in GREYS[n + 1:]:
                with self.subTest(f"{one} and {other}"):
                    self.assertGreater(max(abs(a - b) for a, b in zip(bodies[one], bodies[other])), .03)

    def test_the_elders_sleeve_keeps_its_lining_inside(self):
        count, found = lining_outside(self.models["GP_Grey_04"], "shadow", "fabric_red")
        self.assertGreater(count, 9)
        self.assertEqual(found, {})


if __name__ == "__main__":
    unittest.main()
