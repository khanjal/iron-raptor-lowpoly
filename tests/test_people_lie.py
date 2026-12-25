"""The people's LieDown, Sleep and GetUp (art/scripts/gp_lie.py): the chain joins Sit and itself, the loop closes, the weight of a sleeper rests on the bed
and the pillow, nothing goes into the bed, the hands keep out of the body, the eyes are shut asleep, and art/data/lie_moves.json says what the GLBs hold.

Reads the people of site/models/, or the GLBs in the folder LOWPOLY_PEOPLE_GLB names (a trial build). Skipped while none has the clips.
LOWPOLY_ALL_KEYS=1 looks at the surface on every key instead of every 4th."""

import json
import math
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from fastskin import Skinning  # noqa: E402
from peoplerig import PEOPLE, ROOT, Skinned  # noqa: E402
from test_people_transitions import buried, pressed_points, pressed_share, sorted_into_cells, top_over  # noqa: E402

FOLDER = os.environ.get("LOWPOLY_PEOPLE_GLB")
CLIPS = ("LieDown", "Sleep", "GetUp")
SLEEPERS = tuple(f"GP_{who}_01" for who in ("Farmer", "FarmerSpouse", "FarmerKid", "Sheriff", "Waitress", "Grandparent", "Worker", "Deputy", "FbiAgent",
                                             "FbiAgentF", "Mib"))
DATA = ROOT / "art" / "data" / "lie_moves.json"
STEP = 1 if os.environ.get("LOWPOLY_ALL_KEYS") else 4
SINK = .0101                    # metres anything may be inside the bed or the pillow
REST = .0101                    # metres over it the lowest of a part that bears weight may be, asleep
RESTS = {"calf_l": .02, "calf_r": .031, "back": .015}       # a boot's heel stands further out than the calf, so a straight leg rests on the heel
TURN = 30.0                     # degrees a joint may turn from one key to the next
MOVE = .075                     # metres a joint (a fingertip) may move from one key to the next
CLOSE = 160.0
HANDS = ("hand", "thumb", "index", "middle", "ring", "pinky")
FOREARMS = ("lowerarm", *HANDS)
BELLY_DEEP = .012               # metres a sleeper's forearm or hand may be inside the trunk or a thigh
MOVING_DEEP = .06               # the same while lying down and getting up, where the arm passes close by the body
# what bears the weight of a sleeper: name -> the bones that lead it, per side where there is one
BEARING = {"back": ("spine", "clavicle"), "bottom": ("pelvis", "thigh"), "calf_l": ("calf",), "calf_r": ("calf",), "heel_l": ("foot", "ball"),
           "heel_r": ("foot", "ball"), "head": ("Head", "neck", "Eye", "eyelid")}


def files():
    found = sorted(Path(FOLDER).glob("GP_*.glb")) if FOLDER else [ROOT / "site" / a["glb"] for a in PEOPLE]
    return [path for path in found if set(CLIPS) <= set(glbrig.Model(path).clips)]


class Person:
    """One person's outfits, posed: each point with the bone that leads it, skirts and coats pressed as the clip has them."""

    def __init__(self, path):
        self.path = path
        self.outfits = []
        for mesh in range(len(glbrig.read(path)[0]["meshes"])):
            model = Skinned(path, mesh)
            model.mesh_number = mesh
            flat = pressed_points(model)
            skin = Skinning(model.points, model.held, range(len(model.points)))
            self.outfits.append((model, skin, Skinning(flat, model.held, range(len(model.points))) if flat != model.points else None, mesh))
        self.model = self.outfits[0][0]
        self.posed = {}

    def keys(self, clip):
        return self.model.model.keys(clip)

    def points(self, clip, key):
        if (clip, key) not in self.posed:
            found = []
            for model, skin, flat, mesh in self.outfits:
                matrices = model.pose(clip, key)
                out = skin.place(matrices)
                share = pressed_share(model.model, mesh, clip, key) if flat else 0.0
                if share:
                    out = [tuple(a + share * (b - a) for a, b in zip(here, there)) for here, there in zip(out, flat.place(matrices))]
                found.append(out)
            self.posed[clip, key] = found
        return self.posed[clip, key]

    def joint(self, clip, key, bone):
        n = self.model.model.names.index(bone)
        return glbrig.apply(self.model.pose(clip, key)[n], self.model.at(bone))

    def turn(self, clip, key, bone):
        """The rows of a bone's turn from rest, without its scale."""
        n = self.model.model.names.index(bone)
        rows = [row[:3] for row in self.model.pose(clip, key)[n]]
        columns = [[rows[i][j] for i in range(3)] for j in range(3)]
        lengths = [math.sqrt(sum(v * v for v in c)) for c in columns]
        return [[rows[i][j] / lengths[j] for j in range(3)] for i in range(3)]


def angle(a, b):
    """Degrees between two turns."""
    trace = sum(a[i][j] * b[i][j] for i in range(3) for j in range(3))
    return math.degrees(math.acos(max(-1.0, min(1.0, (trace - 1) / 2))))


def sampled(person, clip):
    last = person.keys(clip) - 1
    return sorted({*range(0, last + 1, STEP if clip != "Sleep" else 30), last})


def bed_top(facts, point, head_zone):
    """The height of the bed or the pillow under a point, or None off the bed. The pillow is 0.6 m along the bed round the head."""
    if point[2] > facts["edge"] - .004:
        return None
    on_pillow = head_zone and abs(point[0] - facts["head"]) < .3
    return facts["surface"] + (facts["pillow"] if on_pillow else 0.0)


@unittest.skipUnless(files(), "no GLB has the sleep clips yet")
class Sleeping(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.people = {path.stem: Person(path) for path in files()}
        cls.facts = json.loads(DATA.read_text(encoding="utf-8"))

    def test_every_person_has_the_clips_and_the_facts(self):
        if not FOLDER:
            self.assertEqual(sorted(self.people), sorted(SLEEPERS))
        for who in self.people:
            self.assertIn(who, self.facts)

    def test_the_chain_meets_end_to_end(self):
        joins = (("Sit", 0, "LieDown", 0), ("LieDown", -1, "Sleep", 0), ("Sleep", -1, "Sleep", 0), ("Sleep", 0, "GetUp", 0), ("GetUp", -1, "Sit", 0))
        for who, person in self.people.items():
            for a, i, b, j in joins:
                i, j = (k % person.keys(c) for c, k in ((a, i), (b, j)))
                for bone in person.model.model.names:
                    with self.subTest(who=who, join=f"{a}>{b}", bone=bone):
                        self.assertLess(math.dist(person.joint(a, i, bone), person.joint(b, j, bone)), .002)
                        self.assertLess(angle(person.turn(a, i, bone), person.turn(b, j, bone)), 1.0)

    def test_nothing_jumps(self):
        for who, person in self.people.items():
            bones = [b for b in person.model.model.names if not b.startswith("eyelid")]
            for clip in CLIPS:
                for bone in bones:
                    turns = [person.turn(clip, key, bone) for key in range(person.keys(clip))]
                    places = [person.joint(clip, key, bone) for key in range(person.keys(clip))]
                    with self.subTest(who=who, clip=clip, bone=bone):
                        self.assertLess(max(angle(a, b) for a, b in zip(turns, turns[1:])), TURN)
                        self.assertLess(max(math.dist(a, b) for a, b in zip(places, places[1:])), MOVE)

    def test_the_weight_of_a_sleeper_rests_on_the_bed(self):
        for who, person in self.people.items():
            facts = self.facts[who]
            for (model, *_), points in zip(person.outfits, person.points("Sleep", 0)):
                for name, bones in BEARING.items():
                    side = name[-2:] if name[-2:] in ("_l", "_r") else ""
                    mine = [p for p, lead in zip(points, model.lead) if lead.startswith(bones) and lead.endswith(side)]
                    on = facts["surface"] + (facts["pillow"] if name == "head" else 0.0)
                    with self.subTest(who=who, outfit=model.path.name, part=name):
                        low = min(p[1] for p in mine) - on
                        self.assertGreater(low, -SINK)
                        self.assertLess(low, RESTS.get(name, REST))

    def test_nothing_goes_into_the_bed_or_the_pillow(self):
        for who, person in self.people.items():
            facts = self.facts[who]
            for clip in CLIPS:
                for key in sampled(person, clip):
                    for (model, *_), points in zip(person.outfits, person.points(clip, key)):
                        deep = 0.0
                        for point, lead in zip(points, model.lead):
                            top = bed_top(facts, point, lead.startswith(BEARING["head"]))
                            if top is not None:
                                deep = max(deep, top - point[1])
                        with self.subTest(who=who, clip=clip, key=key):
                            self.assertLess(deep, SINK)

    def test_the_hands_keep_out_of_the_body(self):
        for who, person in self.people.items():
            for clip in CLIPS:
                for key in sampled(person, clip)[::2]:
                    for (model, *_), points in zip(person.outfits, person.points(clip, key)):
                        for side in ("_l", "_r"):
                            arm = [p for p, lead in zip(points, model.lead) if lead.startswith(FOREARMS) and lead.endswith(side)]
                            for part in (("pelvis", "spine"), ("thigh",)):        # apart: the crook between lap and chest is not inside
                                body = [[points[i] for i in face] for face in model.faces
                                        if all(model.lead[i].startswith(part) and (part != ("thigh",) or model.lead[i].endswith(side)) for i in face)]
                                with self.subTest(who=who, clip=clip, key=key, side=side, part=part[0]):
                                    self.assertLess(buried(arm, sorted_into_cells(body)), BELLY_DEEP if clip == "Sleep" else MOVING_DEEP)

    def test_the_right_hand_rests_on_the_belly(self):
        for who, person in self.people.items():
            for (model, *_), points in zip(person.outfits, person.points("Sleep", 0)):
                trunk = [[points[i] for i in face] for face in model.faces if all(model.lead[i].startswith(("pelvis", "spine", "thigh")) for i in face)]
                gaps = [p[1] - top for p, lead in zip(points, model.lead) if lead.startswith(HANDS) and lead.endswith("_r")
                        for top in [top_over(p, trunk)] if top is not None]
                with self.subTest(who=who, outfit=model.path.name):
                    self.assertTrue(gaps, "the right hand is not over the body")
                    self.assertLess(min(gaps), .025)

    def test_hair_stays_on_the_head(self):
        """What is pressed aside is behind the head: the hair in front of it stays where the head has it."""
        for who, person in self.people.items():
            if who not in ("GP_FarmerSpouse_01", "GP_Waitress_01"):                     # the braid and the ponytail
                continue
            for (model, *_), points in zip(person.outfits, person.points("Sleep", 0)):
                head = model.pose("Sleep", 0)[model.model.names.index("Head")]
                front = [i for i, lead in enumerate(model.lead) if lead == "Head" and model.points[i][2] > 0]
                with self.subTest(who=who, outfit=model.path.name):
                    self.assertLess(max(math.dist(points[i], glbrig.apply(head, model.points[i])) for i in front), .01)

    def test_the_eyes_are_shut_asleep_and_open_at_the_ends(self):
        for who, person in self.people.items():
            def shut(clip, key, side, person=person):
                return angle(person.turn(clip, key, f"eyelid_{side}"), person.turn(clip, key, "Head"))
            for side in "lr":
                with self.subTest(who=who, side=side):
                    for key in range(0, person.keys("Sleep"), 30):
                        self.assertAlmostEqual(shut("Sleep", key, side), CLOSE, delta=1.0)
                    self.assertLess(shut("LieDown", 0, side), 1.0)
                    self.assertLess(shut("GetUp", person.keys("GetUp") - 1, side), 1.0)

    def test_the_facts_are_where_the_sleeper_is(self):
        for who, person in self.people.items():
            facts = self.facts[who]
            model, points = person.outfits[0][0], person.points("Sleep", 0)[0]
            head = [p for p, lead in zip(points, model.lead) if lead == "Head"]
            with self.subTest(who=who):
                self.assertAlmostEqual(sum(p[0] for p in head) / len(head), facts["head"], delta=.02)
                self.assertAlmostEqual(-person.joint("Sleep", 0, "pelvis")[2], facts["lie"], delta=.02)
                self.assertAlmostEqual(-min(p[0] for p in points), facts["feet"], delta=.02)
                body = [p[1] for p, lead in zip(points, model.lead) if not lead.startswith(BEARING["head"])]
                self.assertAlmostEqual(max(body) - facts["surface"], facts["cover"]["all"], delta=.02)


if __name__ == "__main__":
    unittest.main()
