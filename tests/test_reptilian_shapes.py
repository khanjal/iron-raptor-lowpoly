"""The other shapes of the Reptilian (GP_Reptilian_02 to _07, docs/assets/briefs/reptilian.md): the first one's rig and clips, an outline and a stride
of their own, and nothing of the head (a long snout, a frill) passing into the chest or an arm."""

import json
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import ROOT, TAILED, Skinned  # noqa: E402
from test_reptilian import DEEP, REPTILIANS, parts, sunk  # noqa: E402

IDS = [f"GP_Reptilian_0{n}" for n in range(1, 8)]
CLOSE = ("Crouch", "CrouchWalk", "CrouchCarry", "Carry", "CarryWalk", "Sit")     # the clips that bring the chin, chest and hands together
FRILL = "GP_Reptilian_04"


def rig_of(path):
    """(joint names in order, clip names) of a GLB."""
    doc = glbrig.read(path)[0]
    return [doc["nodes"][j]["name"] for j in doc["skins"][0]["joints"]], [a["name"] for a in doc["animations"]]


def lean(model, clip="Idle"):
    """Degrees the head is carried ahead of the hips (0: straight above them)."""
    pose = model.pose(clip, 0)
    head, hips = (glbrig.apply(pose[model.model.names.index(bone)], model.at(bone)) for bone in ("Head", "pelvis"))
    return math.degrees(math.atan2(head[2] - hips[2], head[1] - hips[1]))


def reach(model):
    """The furthest the surface reaches ahead (+z) on the head, and behind anywhere."""
    front = sorted((i for i, bone in enumerate(model.lead) if bone == "Head"), key=lambda i: -model.points[i][2])
    return front, min(p[2] for p in model.points)


def near_spots(model, aid):
    """The points of the head that could reach the chest or an arm: the front of the muzzle, and of the frill its faces out to the sides."""
    front, _back = reach(model)
    spots = list(front[:12])
    if aid == FRILL:
        neck = model.at("Head")[1]
        spots += [f for f in model.faces
                  if all(model.lead[i] == "Head" for i in f) and sum(abs(model.points[i][0]) for i in f) > .3 and min(model.points[i][1] for i in f) < neck]
    return spots


def chest_and_arms(model):
    """The closed surfaces the head must stay out of: the trunk's skin and each arm."""
    lead = model.lead
    skin = max(parts(model), key=lambda p: sum(1 for i in p[0] if lead[i].startswith("calf")))
    arms = [next(p for p in parts(model) if any(lead[i] == f"lowerarm_{s}" for i in p[0]) and any(lead[i] == f"upperarm_{s}" for i in p[0])) for s in "lr"]
    return [("the chest", skin[1]), ("the left arm", arms[0][1]), ("the right arm", arms[1][1])]


class Shapes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = {a["id"]: a for a in REPTILIANS}
        cls.models = {aid: Skinned(ROOT / "site" / a["glb"]) for aid, a in cls.entries.items()}

    def test_all_seven_are_there(self):
        self.assertEqual(IDS, sorted(self.entries))

    def test_they_share_the_first_ones_rig_and_clips(self):
        first = rig_of(ROOT / "site" / self.entries[IDS[0]]["glb"])
        self.assertLessEqual({"Eye_L", "Eye_R", "HandSlot_L", "HandSlot_R"}, set(json.dumps(glbrig.read(ROOT / "site" / self.entries[IDS[0]]["glb"])[0]["nodes"]).split('"')))
        tail = [f"tail_{n:02}" for n in range(1, 9)]
        for aid, a in self.entries.items():
            with self.subTest(aid):
                names, clips = rig_of(ROOT / "site" / a["glb"])
                self.assertEqual([n for n in names if n.startswith("tail_")], tail if aid in TAILED else [])     # a tail's own bones
                self.assertEqual(([n for n in first[0] if n not in tail], first[1]), ([n for n in names if n not in tail], clips))

    def test_the_triangle_budget(self):
        for aid, a in self.entries.items():
            with self.subTest(aid):
                self.assertTrue(2000 <= a["triangles"] <= (2500 if aid == IDS[0] else 2600), a["triangles"])

    def test_the_head_stays_out_of_the_chest_and_the_arms(self):
        for aid, model in self.models.items():
            spots, hosts = near_spots(model, aid), chest_and_arms(model)
            rest = model.pose("Idle", 0)
            for what, faces in hosts:
                before = sunk(model, rest, spots, faces)
                for clip in CLOSE:
                    for key in range(0, model.model.keys(clip), 8):
                        with self.subTest(aid, what=what, clip=clip):
                            self.assertLess(sunk(model, model.pose(clip, key), spots, faces) - before, DEEP, f"key {key}")

    def test_the_elder_stoops(self):
        self.assertGreater(lean(self.models["GP_Reptilian_05"]) - lean(self.models[IDS[0]]), 10.0)

    def test_each_walks_at_its_own_size(self):
        """The young one takes a child's steps and the elder short ones, shorter than their sizes alone would give."""
        pace = {aid: a["gaits"]["Walk"]["speed"] / a["size"][1] for aid, a in self.entries.items()}
        self.assertLess(pace["GP_Reptilian_05"], pace[IDS[0]] * .85)
        self.assertLess(self.entries["GP_Reptilian_06"]["gaits"]["Walk"]["speed"], self.entries[IDS[0]]["gaits"]["Walk"]["speed"] * .8)

    def test_only_the_smooth_one_has_no_tail(self):
        for aid, model in self.models.items():
            with self.subTest(aid):
                behind = -reach(model)[1]
                if aid == "GP_Reptilian_07":
                    self.assertLess(behind, .30)
                else:
                    self.assertGreater(behind, .45)


if __name__ == "__main__":
    unittest.main()
