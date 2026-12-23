"""The dogs' Sit, LieDown and Sleep: they are there, LieDown goes from Idle to Sleep, the body rests on the floor and never under it, the hind paws
stay put, the root does not move and the head's parts go no deeper into the neck or the legs than at rest (the horse's grazing head too)."""

import json
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fastskin import Skinning  # noqa: E402
from peoplerig import ROOT, Skinned, surfaces  # noqa: E402
from tests.test_planted_feet import depth  # noqa: E402

BREEDS = ("Collie", "CollieMerle", "CollieBrindle", "Husky", "Retriever", "Shepherd", "Beagle", "Bulldog", "Dachshund", "Stray")
DOGS = tuple(f"GN_Dog{breed}_faceted_01" for breed in BREEDS)
HORSE = "GN_Horse_faceted_01"
CLIPS = ("Sit", "LieDown", "Sleep")
SECONDS = {"Sit": 5.0, "LieDown": 2.2, "Sleep": 5.0}
RATE = 60                              # keys a second
SINK = 0.002                           # metres a part may go under the floor
TOUCH = 0.01                           # metres: a part this near the floor rests on it
SLIDE = 0.005                          # metres a resting paw may move
DEEPER = 0.01                          # metres a head part may go into the neck or a leg beyond what it does at rest
STILL = 0.002
STRETCH = 1.25                         # a toe may be this many times as long as at rest
TOE = 0.02                             # metres: the points of a hind paw this near its front at rest are its toe end
HIND = ("HindFoot_L", "HindFoot_R")
FRONT = ("FrontFoot_L", "FrontFoot_R")
BELLY = ("Hips", "Spine", "Chest")     # the trunk as a whole: its lowest point is the belly (the brisket in front of it stays a little up)
PAWS = tuple((bone,) for bone in (*FRONT, *HIND))
RESTS = {"Sit": (("Hips",), *PAWS), "Sleep": (("Hips",), BELLY, ("Head",), *PAWS)}

ASSETS = {a["id"]: a for a in json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"] if a["id"] in (*DOGS, HORSE)}


def part(model, bones):
    return [i for i, bone in enumerate(model.lead) if bone in bones]


def head_and_solids(model):
    """(the point numbers of each separate piece of the head, the triangles of each neck, leg and trunk piece)"""
    pieces = surfaces(model, lambda i: i)
    head = [p for p in pieces if model.lead[min(p)].startswith(("Head", "Ear_"))]
    solid = ("Neck", "FrontUpper", "HindUpper", "Hips")
    others = [p for p in pieces if p not in head and any(model.lead[i].startswith(solid) for i in p)]
    return head, [[f for f in model.faces if f[0] in p] for p in others]


def deepest(points, head, solids):
    """How deep each piece of the head is inside each of the solids, in one flat list."""
    return [max(depth(points, piece, faces).values(), default=0.0) for piece in head for faces in solids]


def head_sinks(model, clip, step=12):
    """(the most a piece of the head goes into a solid beyond what it does at rest, in metres, its key)"""
    head, solids = head_and_solids(model)
    skin = Skinning(model.points, model.held, range(len(model.points)))
    rest = deepest(model.points, head, solids)
    worst = (0.0, 0)
    for key in range(0, model.model.keys(clip), step):
        now = deepest(skin.place(model.model.pose(clip, key)), head, solids)
        worst = max(worst, (max(a - b for a, b in zip(now, rest)), key))
    return worst


def toes(model):
    """The point numbers of each separate toe."""
    return [p for p in surfaces(model, lambda i: i) if len(p) < 30 and model.lead[min(p)] in (*FRONT, *HIND)]


def length(points, piece):
    return max(math.dist(points[a], points[b]) for a in piece for b in piece)


def same_pose(test, first, second):
    for a, b in zip(first, second):
        for row_a, row_b in zip(a, b):
            for x, y in zip(row_a, row_b):
                test.assertAlmostEqual(x, y, delta=STILL)


class DogRest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = {aid: Skinned(ROOT / "site" / ASSETS[aid]["glb"]) for aid in (*DOGS, HORSE)}

    def test_every_clip_is_there_and_lasts_as_said(self):
        for aid in DOGS:
            with self.subTest(aid):
                self.assertLessEqual(set(CLIPS), set(ASSETS[aid]["clips"]))
                for clip in CLIPS:
                    self.assertAlmostEqual((self.models[aid].model.keys(clip) - 1) / RATE, SECONDS[clip], delta=0.05)

    def test_lying_down_goes_from_idle_to_sleep(self):
        for aid in DOGS:
            with self.subTest(aid):
                model = self.models[aid].model
                same_pose(self, model.pose("Idle", 0), model.pose("LieDown", 0))
                same_pose(self, model.pose("Sleep", 0), model.pose("LieDown", model.keys("LieDown") - 1))

    def test_the_root_stays_still(self):
        for aid in DOGS:
            model = self.models[aid].model
            root = model.names.index("Root")
            with self.subTest(aid):
                for clip in CLIPS:
                    for key in range(0, model.keys(clip), 15):
                        same_pose(self, [model.pose(None, 0)[root]], [model.pose(clip, key)[root]])

    def test_nothing_is_under_the_floor(self):
        for aid in DOGS:
            model = self.models[aid]
            skin = Skinning(model.points, model.held, range(len(model.points)))
            for clip in CLIPS:
                with self.subTest(aid, clip=clip):
                    low = min(skin.lowest(model.model.pose(clip, key)) for key in range(0, model.model.keys(clip), 6))
                    self.assertGreaterEqual(low, -SINK)

    def test_the_body_rests_on_the_floor(self):
        for aid in DOGS:
            model = self.models[aid]
            for clip, rests in RESTS.items():
                for bones in rests:
                    skin = Skinning(model.points, model.held, part(model, bones))
                    with self.subTest(aid, clip=clip, bones=bones):
                        high = max(skin.lowest(model.model.pose(clip, key)) for key in range(0, model.model.keys(clip), 30))
                        self.assertLessEqual(high, TOUCH, "hangs over the floor")

    def test_resting_paws_do_not_slide(self):
        for aid in DOGS:
            model = self.models[aid]
            feet = part(model, (*HIND, *FRONT))
            skin = Skinning(model.points, model.held, feet)
            for clip in ("Sit", "Sleep"):
                first = skin.place(model.model.pose(clip, 0))
                with self.subTest(aid, clip=clip):
                    moved = 0.0
                    for key in range(0, model.model.keys(clip), 10):
                        now = skin.place(model.model.pose(clip, key))
                        moved = max(moved, max(math.dist(first[i], now[i]) for i in feet))
                    self.assertLessEqual(moved, SLIDE)

    def test_sitting_hind_toes_are_on_the_floor(self):
        for aid in DOGS:
            model = self.models[aid]
            for bone in HIND:
                paw = part(model, (bone,))
                front = max(model.points[i][2] for i in paw)
                skin = Skinning(model.points, model.held, [i for i in paw if model.points[i][2] >= front - TOE])
                with self.subTest(aid, bone=bone):
                    high = max(skin.lowest(model.model.pose("Sit", key)) for key in range(0, model.model.keys("Sit"), 30))
                    self.assertLessEqual(high, TOUCH, "the toes are in the air")

    def test_toes_are_not_pulled_long(self):
        for aid in DOGS:
            model = self.models[aid]
            found = toes(model)
            self.assertGreaterEqual(len(found), 12, aid)
            skin = Skinning(model.points, model.held, [i for piece in found for i in piece])
            rest = [length(model.points, piece) for piece in found]
            for clip in CLIPS:
                with self.subTest(aid, clip=clip):
                    worst = 0.0
                    for key in range(0, model.model.keys(clip), 12):
                        points = skin.place(model.model.pose(clip, key))
                        worst = max(worst, max(length(points, piece) / was for piece, was in zip(found, rest)))
                    self.assertLessEqual(worst, STRETCH)

    def test_the_head_goes_no_deeper_than_at_rest(self):
        for aid, clips in (*((aid, CLIPS) for aid in DOGS), (HORSE, ("Graze",))):
            for clip in clips:
                with self.subTest(aid, clip=clip):
                    deep, key = head_sinks(self.models[aid], clip)
                    self.assertLessEqual(deep, DEEPER, f"a piece of the head at key {key}")


if __name__ == "__main__":
    unittest.main()
