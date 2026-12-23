"""The dogs' Sit, LieDown and Sleep: they are there, LieDown goes from Sit to Sleep, no clip snaps, asleep the paws are not in the body, some part of the
dog is on the floor at every key and none under it, the underside of the hips only goes down on the way to lying, the hind paws stay put, Sleep
breathes and is curled (the muzzle turned towards the paws), the root does not move and the head's parts go no deeper into the neck or the legs than
at rest, but for the jaw in the ruff of a curled dog (the horse's grazing head too)."""

import json
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fastskin import Skinning  # noqa: E402
from aliendepth import _nearest  # noqa: E402
from peoplerig import ROOT, Skinned, surfaces  # noqa: E402
from tests.test_planted_feet import depth  # noqa: E402

BREEDS = ("Collie", "CollieMerle", "CollieBrindle", "Husky", "Retriever", "Shepherd", "Beagle", "Bulldog", "Dachshund", "Stray")
DOGS = tuple(f"GN_Dog{breed}_faceted_01" for breed in BREEDS)
HORSE = "GN_Horse_faceted_01"
CLIPS = ("Sit", "LieDown", "Sleep")
SECONDS = {"Sit": 5.0, "LieDown": 2.2, "Sleep": 7.0}
RATE = 60                              # keys a second
SINK = 0.002                           # metres a part may go under the floor
TOUCH = 0.01                           # metres: a part this near the floor rests on it
HOVER = 0.005                          # metres the lowest part of a sitting, lying or sleeping dog may be over the floor
HIP_RISE = 0.01                        # metres the underside of the hips may come up again on the way down
SLIDE = 0.005                          # metres a resting paw may move
DEEPER = 0.01                          # metres a head part may go into the neck or a leg beyond what it does at rest
ROLLING = 0.015                        # and in LieDown, while the dog rolls over
NECK_CURLED = 0.025                    # curled asleep the jaw lies in the ruff: head into NECK only, for a collie (others by their height)
NECK_HEIGHT = 0.759                    # metres: the collie's height with head and ears
SETTLED = 0.9                          # from this share of LieDown on, the dog lies as it sleeps
CURL = 45.0                            # degrees the muzzle is turned from the hip-to-chest line, towards the paws, asleep
NOSE = 0.02                            # metres: the head's points this near its front at rest are the nose
STILL = 0.002
STRETCH = 1.25                         # a toe may be this many times as long as at rest
TOE = 0.02                             # metres: the points of a hind paw this near its front at rest are its toe end
HIND = ("HindFoot_L", "HindFoot_R")
FRONT = ("FrontFoot_L", "FrontFoot_R")
NEAR = 0.04                            # metres: asleep on its side, a collie's waist and shoulder are this near the floor (other dogs by their height)
NEAR_HEIGHT = 0.6                      # metres: about a collie's height
BREATH = (0.035, 0.055)                # how far the ribs rise, as a share of the chest's depth
LYING_STILL = ("Hips", "Head", "FrontFoot_R", "HindFoot_R", "FrontLower_L", "HindLower_L")    # the hip, the cheek, the lower paws, the lower legs
BODY = ("Hips", "Spine", "Chest", "HindUpper")    # the trunk and the thighs, which a sleeping dog's feet lie on or before, never in
IN_BODY = 0.01                         # metres a paw may be in them
GAITS = ("Walk", "Trot", "Run")
# the fastest a bone may turn (degrees a second) and a paw may move (metres a second) from key to key: for the gaits a little over what the
# fastest of them does (the bulldog's Run turns 2395, a Run's paws move 6.45), for all else a little over the fastest Walk (1415 and 2.94)
SNAP = {True: (2500.0, 6.6), False: (1450.0, 3.0)}
PAWS = tuple((bone,) for bone in (*FRONT, *HIND))
RESTS = {"Sit": (("Hips",), *PAWS), "Sleep": (("Hips",), ("Head",))}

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
    """How deep each piece of the head is inside each of the solids, in one flat list: from a point inside to the nearest of the skin, so that
    it reads the same however the dog lies."""
    return [deep(points, piece, faces) for piece in head for faces in solids]


def deep(points, piece, faces):
    triangles = [tuple(points[i] for i in face) for face in faces]
    return max((min(_nearest(points[i], *triangle) for triangle in triangles) for i in depth(points, piece, faces)), default=0.0)


def head_sinks(model, clip, step=None):
    """[(key, the most a piece of the head goes into the neck beyond what it does at rest, the most into a leg or the hips)] in metres."""
    head, solids = head_and_solids(model)
    neck = [any(model.lead[i].startswith("Neck") for i in faces[0]) for faces in solids] * len(head)
    skin = Skinning(model.points, model.held, range(len(model.points)))
    rest = deepest(model.points, head, solids)
    out = []
    for key in range(0, model.model.keys(clip), step or (1 if clip == "LieDown" else 12)):
        over = [a - b for a, b in zip(deepest(skin.place(model.model.pose(clip, key)), head, solids), rest)]
        out.append((key, max((d for d, n in zip(over, neck) if n), default=0.0), max((d for d, n in zip(over, neck) if not n), default=0.0)))
    return out


def rump_heights(model, clip):
    """The height of the lowest point of the hips' skin at every key."""
    skin = Skinning(model.points, model.held, part(model, ("Hips",)))
    return [skin.lowest(model.model.pose(clip, key)) for key in range(model.model.keys(clip))]


def height(model):
    return max(p[1] for p in model.points) - min(p[1] for p in model.points)


def limits(model, clip, key):
    """(how far the head may go into the neck, and into anything else) at a key."""
    share = key / (model.model.keys(clip) - 1)
    other = ROLLING if clip == "LieDown" else DEEPER
    if clip == "Sleep" or (clip == "LieDown" and share >= SETTLED):
        return max(other, NECK_CURLED * height(model) / NECK_HEIGHT), DEEPER
    return other, other


def middle(points, which):
    return [sum(points[i][c] for i in which) / len(which) for c in (0, 2)]      # on the floor: glTF x and z


def muzzle_turn(model):
    """Degrees from the trunk's hip-to-chest line to the line from the skull to the nose, on the floor, positive towards the paws."""
    head, hips, chest = part(model, ("Head",)), part(model, ("Hips",)), part(model, ("Chest",))
    front = max(model.points[i][2] for i in head)
    nose = [i for i in head if model.points[i][2] >= front - NOSE]
    paws = part(model, (*FRONT, *HIND))
    points = Skinning(model.points, model.held, range(len(model.points))).place(model.model.pose("Sleep", 0))
    at = middle(points, hips)
    trunk, ahead, legs = ([b - a for a, b in zip(start, middle(points, end))] for start, end in ((at, chest), (middle(points, head), nose), (at, paws)))

    def cross(a, b):
        return a[0] * b[1] - a[1] * b[0]

    way = 1.0 if cross(trunk, legs) > 0.0 else -1.0
    return math.degrees(math.atan2(cross(trunk, ahead) * way, trunk[0] * ahead[0] + trunk[1] * ahead[1]))


def key_time(model, clip):
    return max(times[-1] for times, _values in model.clips[clip].values()) / (model.keys(clip) - 1)


def fastest_turn(model, clip):
    """Degrees a second: the most that any bone turns on its parent from one key to the next."""
    least = min((abs(sum(a * b for a, b in zip(values[i], values[i - 1])))
                 for (_node, path), (_times, values) in model.clips[clip].items() if path == "rotation" for i in range(1, len(values))), default=1.0)
    return math.degrees(2.0 * math.acos(min(1.0, least))) / key_time(model, clip)


def fastest_paw(model, clip):
    """Metres a second: the most that the middle of any paw moves from one key to the next."""
    worst = 0.0
    for bone in (*FRONT, *HIND):
        paw = part(model, (bone,))
        skin = Skinning(model.points, model.held, paw)
        was = None
        for key in range(model.model.keys(clip)):
            points = skin.place(model.model.pose(clip, key))
            now = [sum(points[i][c] for i in paw) / len(paw) for c in range(3)]
            worst = max(worst, math.dist(was, now) if was else 0.0)
            was = now
    return worst / key_time(model.model, clip)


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

    def test_lying_down_goes_from_sitting_to_sleep(self):
        for aid in DOGS:
            with self.subTest(aid):
                model = self.models[aid].model
                same_pose(self, model.pose("Sit", 0), model.pose("LieDown", 0))
                same_pose(self, model.pose("Sit", model.keys("Sit") - 1), model.pose("LieDown", 0))
                self.assertIn("LieDown", ASSETS[aid].get("once", ()))
                same_pose(self, model.pose("Sleep", 0), model.pose("LieDown", model.keys("LieDown") - 1))

    def test_the_root_stays_still(self):
        for aid in DOGS:
            model = self.models[aid].model
            root = model.names.index("Root")
            with self.subTest(aid):
                for clip in CLIPS:
                    for key in range(0, model.keys(clip), 15):
                        same_pose(self, [model.pose(None, 0)[root]], [model.pose(clip, key)[root]])

    def test_the_dog_is_on_the_floor_at_every_key(self):
        for aid in DOGS:
            model = self.models[aid]
            skin = Skinning(model.points, model.held, range(len(model.points)))
            for clip in CLIPS:
                with self.subTest(aid, clip=clip):
                    lows = [skin.lowest(model.model.pose(clip, key)) for key in range(model.model.keys(clip))]
                    self.assertGreaterEqual(min(lows), -SINK, "a part is under the floor")
                    self.assertLessEqual(max(lows), HOVER, "nothing touches the floor")

    def test_lying_down_the_hips_only_go_down(self):
        for aid in DOGS:
            with self.subTest(aid):
                lowest, rise = math.inf, 0.0
                for at in rump_heights(self.models[aid], "LieDown"):
                    lowest = min(lowest, at)
                    rise = max(rise, at - lowest)
                self.assertLessEqual(rise, HIP_RISE, "the hips bounce")

    def test_the_body_rests_on_the_floor(self):
        for aid in DOGS:
            model = self.models[aid]
            for clip, rests in RESTS.items():
                for bones in rests:
                    skin = Skinning(model.points, model.held, part(model, bones))
                    with self.subTest(aid, clip=clip, bones=bones):
                        high = max(skin.lowest(model.model.pose(clip, key)) for key in range(0, model.model.keys(clip), 30))
                        self.assertLessEqual(high, TOUCH, "hangs over the floor")

    def test_the_waist_and_shoulder_are_near_the_floor_asleep(self):
        for aid in DOGS:
            model = self.models[aid]
            near = NEAR * max(1.0, height(model) / NEAR_HEIGHT)
            for bone in ("Spine", "Chest"):
                skin = Skinning(model.points, model.held, part(model, (bone,)))
                with self.subTest(aid, bone=bone):
                    self.assertLessEqual(skin.lowest(model.model.pose("Sleep", 0)), near)

    def test_asleep_the_ribs_breathe(self):
        for aid in DOGS:
            model = self.models[aid]
            chest = part(model, ("Chest",))
            deep = max(model.points[i][1] for i in chest) - min(model.points[i][1] for i in chest)
            skin = Skinning(model.points, model.held, chest)
            first = skin.place(model.model.pose("Sleep", 0))
            rise = 0.0
            for key in range(0, model.model.keys("Sleep"), 7):
                now = skin.place(model.model.pose("Sleep", key))
                rise = max(rise, max(now[i][1] - first[i][1] for i in chest))
            with self.subTest(aid):
                self.assertGreaterEqual(rise / deep, BREATH[0])
                self.assertLessEqual(rise / deep, BREATH[1])

    def test_resting_paws_do_not_slide(self):
        for aid in DOGS:
            model = self.models[aid]
            for clip, bones in (("Sit", (*HIND, *FRONT)), ("Sleep", LYING_STILL)):
                feet = part(model, bones)
                skin = Skinning(model.points, model.held, feet)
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
                model = self.models[aid]
                with self.subTest(aid, clip=clip):
                    for key, neck, other in head_sinks(model, clip):
                        most_neck, most_other = limits(model, clip, key)
                        self.assertLessEqual(neck, most_neck, f"the head in the neck at key {key}")
                        self.assertLessEqual(other, most_other, f"the head in a leg or the hips at key {key}")

    def test_asleep_the_feet_are_not_in_the_body(self):
        for aid in DOGS:
            model = self.models[aid]
            solids = [(p, [f for f in model.faces if f[0] in p]) for p in surfaces(model, lambda i: i)
                      if any(model.lead[i].startswith(BODY) for i in p)]
            skin = Skinning(model.points, model.held, range(len(model.points)))
            points = skin.place(model.model.pose("Sleep", 0))
            for bone in (*FRONT, *HIND):
                paw = set(part(model, (bone,)))
                with self.subTest(aid, bone=bone):
                    others = [faces for piece, faces in solids if not paw & piece]        # not the surface the paw is part of
                    self.assertLessEqual(max(deep(points, paw, faces) for faces in others), IN_BODY, "the paw is in the body")

    def test_no_clip_snaps(self):
        for aid in DOGS:
            model = self.models[aid]
            for clip in ASSETS[aid]["clips"]:
                turn, move = SNAP[clip in GAITS]
                with self.subTest(aid, clip=clip):
                    self.assertLessEqual(fastest_turn(model.model, clip), turn, "a bone snaps round (degrees a second)")
                    self.assertLessEqual(fastest_paw(model, clip), move, "a paw jumps (metres a second)")

    def test_asleep_the_dog_is_curled(self):
        for aid in DOGS:
            with self.subTest(aid):
                self.assertGreaterEqual(muzzle_turn(self.models[aid]), CURL, "the head lies thrown back or straight out")


if __name__ == "__main__":
    unittest.main()
