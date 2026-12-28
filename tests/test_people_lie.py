"""The people's LieDown, Sleep and GetUp (art/scripts/gp_lie.py): the chain joins Sit and itself, the loop closes, the weight of a sleeper rests on the bed
and the pillow, nothing goes far into the bed, a planted palm stays where it is, the hands keep out of the body and the legs and lie along the belly, a hat stays on the
head, the eyes are shut asleep, no joint jerks, and art/data/lie_moves.json says what the GLBs hold. Every key is looked at.

Reads the people of site/models/, or the GLBs in the folder LOWPOLY_PEOPLE_GLB names (a trial build). Skipped while none has the clips."""

import functools
import itertools
import json
import math
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import PEOPLE, ROOT, TUCKS, Skinned  # noqa: E402
import test_people_hair as hair  # noqa: E402
from shapekeys import Shaped, moved_points, names  # noqa: E402
from test_people_transitions import buried, grid, sorted_into_cells, top_over  # noqa: E402

FOLDER = os.environ.get("LOWPOLY_PEOPLE_GLB")
CLIPS = ("LieDown", "Sleep", "GetUp")
SLEEPERS = tuple(f"GP_{who}_01" for who in ("Farmer", "FarmerSpouse", "FarmerKid", "Sheriff", "Waitress", "Grandparent", "Worker", "Deputy", "FbiAgent",
                                             "FbiAgentF", "Mib")) + tuple(f"GP_Nordic_0{n}" for n in range(1, 10) if n not in (5, 7))          # 05 and 07 do not lie down yet (NOTES.md)
SPOTS = grid(8)
# The Nordics' capes and the backs of their coats and gowns are loose cloth: moving, they are held where they can be seen, beside the body
# (test_people_lie_sheet.py), and asleep no part of them is deeper in the mattress than this, under the body either.
BACK_CLOTH = tuple(f"GP_Nordic_0{n}" for n in range(1, 10) if n not in (5, 7))
BACK_ASLEEP = .025              # metres
SKIRTS = ("GP_FarmerSpouse_01", "GP_Waitress_01", "GP_Nordic_04", "GP_Nordic_09")
DATA = ROOT / "art" / "data" / "lie_moves.json"
SINK = .0155                    # metres a body, an arm or a leg may be in the mattress: a soft one gives more than this
THICK = .0185                   # the same for a second outfit, with more on its back
GIVE = .0265                    # and the head, its hair and its hat in the pillow
REST = .0121                    # metres over it the lowest of a part that bears weight may be, asleep
RESTS = {"calf_l": .0151, "calf_r": .0151}
TURN = 30.0                     # degrees a joint may turn from one key to the next
MOVE = .075                     # metres a joint (a fingertip) may move from one key to the next
MOVE_OF = {("GP_Nordic_01", "GetUp", "middle_04_leaf_l"): .0754}      # one long finger's end: slower, and the arm would jerk (accepted)
CHANGE = .015                   # metres by which its speed may change from one key to the next: more is seen as a jerk
CLOSE = 160.0
HANDS = ("hand", "thumb", "index", "middle", "ring", "pinky")
FOREARMS = ("lowerarm", *HANDS)
DEEP = .0225                    # metres a forearm or hand may press into the clothes of the trunk or a thigh
IN_LEG = .011                   # metres a finger may be in a leg, the knee and the calf too, or 2 mm more than Sit has it
COAT = .0305                    # the same for a second outfit: the clips are fitted to the first, and a thicker coat gives way under the arm
PALM_GAP, PALM_SINK = .0051, .0081      # the sleeping palm on the belly: metres over it at the most, and into it
PLANTED = .0051                 # metres a planted palm may be over or in the mattress, and slide while it bears
BEARS = 24                      # keys (0.4 s) it bears at the least
FINGER, THUMB = .0151, .0251    # metres over what is under it the end of a finger on the belly may be, and the thumb, that lies down the side
HAT_SHIFT, HAT_TIP = .045, 25.0         # metres and degrees a hat may move on the head
NECK = 45.0                     # degrees a sleeper's head may be bent on the chest
SETTLED = .045                  # metres from the bed or a leg the hem of a sleeper's skirt may be anywhere: cloth lies down, and does not stand open as a hoop
BRAID_IN = .010                 # metres a braid may be in a shoulder, an arm or the back
BRAID_SWING = .090              # and its end may go in 3 keys
BRAID_HANGS, BRAID_LIES = 30.0, .12    # degrees from straight down it hangs at the most, or metres over the bed or pillow the lowest of its end is
UNDER = .020                    # metres of skirt over a hand that lies beside it: the edge of the fold
SHOE = .010                     # metres a shoe may be in the other leg
FACE_UP = 45.0                  # degrees the sleeping face may look away from straight up
# what bears the weight of a sleeper: name -> the bones that lead it, per side where there is one
BEARING = {"back": ("spine", "clavicle"), "bottom": ("pelvis", "thigh"), "calf_l": ("calf",), "calf_r": ("calf",), "heel_l": ("foot", "ball"),
           "heel_r": ("foot", "ball"), "head": ("Head", "Eye", "eyelid")}
SUPPORT = ("pelvis", "thigh", "spine", "clavicle", "upperarm", "lowerarm", "hand")      # what a body can put its weight on beside a bed
HIPS = ("pelvis", "thigh")


@functools.lru_cache(maxsize=None)
def files():
    found = sorted(Path(FOLDER).glob("GP_*.glb")) if FOLDER else [ROOT / "site" / a["glb"] for a in PEOPLE]
    return [path for path in found if set(CLIPS) <= set(glbrig.Model(path).clips)]


class Person:
    """One person's outfits, posed: each point with the bone that leads it, skirts and coats shaped as the clip has them."""

    def __init__(self, path):
        self.path = path
        self.outfits = []
        for mesh in range(len(glbrig.read(path)[0]["meshes"])):
            model = Skinned(path, mesh)
            model.mesh_number = mesh
            self.outfits.append((model, Shaped(model)))
        self.model = self.outfits[0][0]
        self.posed, self.picked, self.turned = {}, {}, {}
        self.number = {bone: n for n, bone in enumerate(self.model.model.names)}

    def tucked(self, outfit):
        """Which points are a hat or a tail of hair that the pillow moves."""
        model = self.outfits[outfit][0]
        return [any(model.model.names[b] in TUCKS and w > .5 for b, w in model.held[i]) for i in range(len(model.points))]

    def only(self, clip, key, outfit, mine):
        """Some of an outfit's points at a key."""
        out = self.some(outfit, mine).place(clip, key)
        return [out[i] for i in mine]

    def some(self, outfit, mine):
        """An outfit of which only some points are posed, by their numbers: a hand and a thigh take a small part of the time that everything does."""
        if (outfit, mine) not in self.picked:
            self.picked[outfit, mine] = Shaped(self.outfits[outfit][0], mine)
        return self.picked[outfit, mine]

    def keys(self, clip):
        return self.model.model.keys(clip)

    def points(self, clip, key):
        """Every outfit's points at a key; only the latest asked for is kept."""
        if (clip, key) not in self.posed:
            self.posed.clear()
            self.posed[clip, key] = [shaped.place(clip, key) for _model, shaped in self.outfits]
        return self.posed[clip, key]

    def joint(self, clip, key, bone):
        return glbrig.apply(self.model.pose(clip, key)[self.number[bone]], self.model.at(bone))

    def turn(self, clip, key, bone):
        """The rows of a bone's turn from rest, without its scale."""
        if (clip, key, bone) not in self.turned:
            (a, b, c, _x), (d, e, f, _y), (g, h, i, _z) = self.model.pose(clip, key)[self.number[bone]]
            u, v, w = math.sqrt(a * a + d * d + g * g), math.sqrt(b * b + e * e + h * h), math.sqrt(c * c + f * f + i * i)
            self.turned[clip, key, bone] = ((a / u, b / v, c / w), (d / u, e / v, f / w), (g / u, h / v, i / w))
        return self.turned[clip, key, bone]


def angle(a, b):
    """Degrees between two turns."""
    trace = sum(p[0] * q[0] + p[1] * q[1] + p[2] * q[2] for p, q in zip(a, b))
    return math.degrees(math.acos(max(-1.0, min(1.0, (trace - 1) / 2))))


def back_cloth(who, model):
    """Which points are loose cloth behind the body (moved by the shape "Lying", behind the middle at rest, not the head's)."""
    if who not in BACK_CLOTH:
        return [False] * len(model.points)
    moved = moved_points(model, "Lying")
    return [p[2] < 0 and math.dist(p, q) > .001 and not lead.startswith((*BEARING["head"], "neck")) for p, q, lead in zip(model.points, moved, model.lead)]


def bed_top(facts, point, head_zone):
    """The height of the bed or the pillow under a point, or None off the bed. The pillow is 0.6 m along the bed round the head."""
    if point[2] > facts["edge"] - .004:
        return None
    on_pillow = head_zone and abs(point[0] - facts["head"]) < .3
    return facts["surface"] + (facts["pillow"] if on_pillow else 0.0)


def close_to(arm, body, points):
    """The points of an arm within the box round the body's: only those can be inside it."""
    if not body:
        return []
    low, high = ([pick(points[i][k] for i in body) for k in range(3)] for pick in (min, max))
    return [p for p in arm if all(low[k] < p[k] < high[k] for k in range(3))]


def facing(points, faces):
    """What buried() has to look at: the points with a face straight over them and one under, and the faces a ray from one of those can meet."""
    flat = [(min(a[0], b[0], c[0]), max(a[0], b[0], c[0]), min(a[2], b[2], c[2]), max(a[2], b[2], c[2]), min(a[1], b[1], c[1]), max(a[1], b[1], c[1]))
            for a, b, c in faces]
    inner = []
    for p in points:
        over = [f for f in flat if f[0] <= p[0] <= f[1] and f[2] <= p[2] <= f[3]]
        if any(f[5] > p[1] for f in over) and any(f[4] < p[1] for f in over):
            inner.append(p)
    if not inner:
        return [], sorted_into_cells([])
    low, high = ([pick(p[k] for p in inner) for k in range(3)] for pick in (min, max))
    met = [face for face, (x0, x1, z0, z1, y0, y1) in zip(faces, flat)
           if (x0 <= high[0] and x1 >= low[0]) + (y0 <= high[1] and y1 >= low[1]) + (z0 <= high[2] and z1 >= low[2]) >= 2]
    return inner, sorted_into_cells(met)


def leg_of(model, side):
    """The faces of one leg from the hip down to the foot, with those between two bones, at the knee, the hip and the ankle."""
    own = [lead in (f"thigh_{side}", f"calf_{side}") for lead in model.lead]
    more = [mine or lead in ("pelvis", f"foot_{side}") for mine, lead in zip(own, model.lead)]
    return [face for face in model.faces if all(more[i] for i in face) and any(own[i] for i in face)]


def deep_in(points, hand, leg):
    """How deep the deepest place of a hand is in a leg. The leg is open at the waist: asked for faces to all sides, a finger by the knee passes as outside."""
    near = close_to([points[i] for i in hand], {i for face in leg for i in face}, points)
    return hair.Solid(points, leg).depth(near) if near else 0.0


def hem_of(model):
    """(the edges of a skirt's hem, the faces of the legs below it): the lowest ring of what the shape "Lying" moves."""
    moved = moved_points(model, "Lying")
    cloth = {i for i, (a, b) in enumerate(zip(model.points, moved)) if math.dist(a, b) > .001}
    level = min(model.points[i][1] for i in cloth) + .002
    hem = {i for i in cloth if model.points[i][1] < level}
    edges = {tuple(sorted(pair)) for face in model.faces for pair in zip(face, (*face[1:], face[0])) if set(pair) <= hem}
    return sorted(edges), [face for face in model.faces if not cloth & set(face) and all(model.lead[i].startswith(("calf", "foot")) for i in face)]


def from_face(p, face):
    """How far a point is from a face, by the nearest of the places all over it."""
    return min(math.dist(p, [sum(share * corner[k] for share, corner in zip(shares, face)) for k in range(3)]) for shares in SPOTS)


@unittest.skipUnless(files(), "no GLB has the sleep clips yet")
class Sleeping(unittest.TestCase):
    PART = 0                                                       # every fifth person; the others are in test_people_lie_rest.py, _third.py, _fourth.py and _last.py

    @classmethod
    def setUpClass(cls):
        cls.people = {path.stem: Person(path) for path in files()[cls.PART::5]}
        cls.facts = json.loads(DATA.read_text(encoding="utf-8"))

    def test_every_person_has_the_clips_and_the_facts(self):
        if not FOLDER:
            self.assertEqual(sorted(path.stem for path in files()), sorted(SLEEPERS))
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
                        speeds = [math.dist(a, b) for a, b in zip(places, places[1:])]
                        self.assertLess(max(speeds), MOVE_OF.get((who, clip, bone), MOVE))
                        jerk, key = max((abs(b - a), k) for k, (a, b) in enumerate(zip(speeds, speeds[1:]), 1))
                        self.assertLess(jerk, CHANGE, f"at key {key}")

    def test_the_weight_of_a_sleeper_rests_on_the_bed(self):
        for who, person in self.people.items():
            facts = self.facts[who]
            for n, ((model, *_), points) in enumerate(zip(person.outfits, person.points("Sleep", 0))):
                tucked, hidden = person.tucked(n), back_cloth(who, model)
                for name, bones in BEARING.items():
                    side = name[-2:] if name[-2:] in ("_l", "_r") else ""
                    held = [(p, behind) for p, lead, worn, behind in zip(points, model.lead, tucked, hidden) if lead.startswith(bones) and lead.endswith(side) and not worn]
                    mine = [p for p, _behind in held]
                    on = facts["surface"] + (facts["pillow"] if name == "head" else 0.0)
                    with self.subTest(who=who, outfit=model.path.name, part=name):
                        low = min(p[1] for p in mine) - on
                        solid = min((p[1] for p, behind in held if not behind), default=on) - on
                        self.assertGreater(solid, -(GIVE if name == "head" else THICK if n else SINK))
                        self.assertGreater(low, -(GIVE if name == "head" else BACK_ASLEEP if any(b for _p, b in held) else THICK if n else SINK))
                        self.assertLess(low, RESTS.get(name, REST))

    def test_a_sleeper_lies_face_up_with_an_easy_neck(self):
        for who, person in self.people.items():
            head, chest = person.turn("Sleep", 0, "Head"), person.turn("Sleep", 0, "spine_03")
            with self.subTest(who=who):
                self.assertLess(angle(head, chest), NECK)
                self.assertGreater(head[1][2], math.cos(math.radians(FACE_UP)))          # the face (+z at rest) looks up (+y)

    def test_nothing_goes_into_the_bed_or_the_pillow(self):
        for who, person in self.people.items():
            for n, (model, *_) in enumerate(person.outfits):
                parts = ["head" if worn or lead.startswith((*BEARING["head"], "neck")) else "back cloth" if behind else "body"
                         for lead, worn, behind in zip(model.lead, person.tucked(n), back_cloth(who, model))]
                for clip in CLIPS:
                    deepest = {part: (0.0, 0) for part in parts}
                    for key in range(0, person.keys(clip), 30 if clip == "Sleep" else 1):
                        for point, part in zip(person.points(clip, key)[n], parts):
                            top = bed_top(self.facts[who], point, part == "head")
                            if top is not None and top - point[1] > deepest[part][0]:
                                deepest[part] = (top - point[1], key)
                    limits = {"head": GIVE, "body": THICK if n else SINK, "back cloth": BACK_ASLEEP if clip == "Sleep" else math.inf}
                    for part, (depth, key) in deepest.items():
                        with self.subTest(who=who, clip=clip, outfit=n, part=part, key=key):
                            self.assertLess(depth, limits[part])

    def test_a_planted_palm_bears_without_sliding(self):
        """Going down and coming up the left palm is on the mattress for a while, apart from where it lies asleep, and stays in its place."""
        for who, person in self.people.items():
            facts, palm = self.facts[who], tuple(i for i, lead in enumerate(person.model.lead) if lead in ("hand_l", "thumb_01_l"))          # the ball of the thumb is the palm's
            for clip in ("LieDown", "GetUp"):
                runs, run = [], []
                for key in range(person.keys(clip)):
                    at = person.only(clip, key, 0, palm)
                    if abs(min(p[1] for p in at) - facts["surface"]) < PLANTED and max(p[2] for p in at) < facts["edge"]:
                        run.append([sum(p[k] for p in at) / len(at) for k in (0, 2)])
                    else:
                        runs.append(run)
                        run = []
                planted = max(runs[clip == "GetUp":], key=len, default=[])            # the first of GetUp and the last of LieDown (never closed) are the sleeper's
                with self.subTest(who=who, clip=clip):
                    self.assertGreaterEqual(len(planted), BEARS)
                    self.assertLess(max(math.dist(planted[len(planted) // 2], place) for place in planted), PLANTED)

    def test_the_weight_is_borne_all_the_way_down_and_up(self):
        """Every key of LieDown and GetUp: something that can carry the body is on the bed, and the hips have not left it."""
        for who, person in self.people.items():
            facts = self.facts[who]
            model = person.model
            for name, bones in (("support", SUPPORT), ("hips", HIPS)):
                mine = tuple(i for i, lead in enumerate(model.lead) if lead.startswith(bones))
                for clip in ("LieDown", "GetUp"):
                    worst = -1.0
                    for key in range(person.keys(clip)):
                        on = [p[1] for p in person.only(clip, key, 0, mine) if p[2] < facts["edge"] - .004]
                        worst = max(worst, (min(on) if on else 9.0) - facts["surface"])
                    with self.subTest(who=who, clip=clip, part=name):
                        self.assertLess(worst, REST)

    def test_the_hands_keep_out_of_the_body(self):
        for who, person in self.people.items():
            for n, (model, *_) in enumerate(person.outfits):
                for side, part in itertools.product(("_l", "_r"), (("pelvis", "spine"), ("thigh",))):        # apart: the crook of lap and chest is not inside
                    arm = [i for i, lead in enumerate(model.lead) if lead.startswith(FOREARMS) and lead.endswith(side)]
                    ends = side if part == ("thigh",) else ""
                    faces = [face for face in model.faces if all(model.lead[i].startswith(part) and model.lead[i].endswith(ends) for i in face)]
                    posed = person.some(n, tuple(sorted({*arm, *(i for face in faces for i in face)})))
                    seat = posed.place("Sit", 0)                  # a wide body sits with its arms in its sides: the clips begin and end there
                    limit = max(COAT if n else DEEP, buried(*facing([seat[i] for i in arm], [[seat[i] for i in face] for face in faces])) + .003)
                    for clip in CLIPS:
                        deepest = (0.0, 0)
                        for key in range(0, person.keys(clip), 30 if clip == "Sleep" else 1):
                            points = posed.place(clip, key)
                            near = close_to([points[i] for i in arm], {i for face in faces for i in face}, points)
                            if near:
                                deepest = max(deepest, (buried(*facing(near, [[points[i] for i in face] for face in faces])), key))
                        with self.subTest(who=who, clip=clip, outfit=n, side=side, part=part[0], key=deepest[1]):
                            self.assertLess(deepest[0], limit)

    def test_no_finger_goes_into_a_leg(self):
        """Both hands against both legs, knee and calf too, at every key: a finger in the knee is seen as a stub."""
        for who, person in self.people.items():
            for n, (model, *_) in enumerate(person.outfits):
                hands = [[i for i, lead in enumerate(model.lead) if lead.startswith(HANDS) and lead.endswith(side)] for side in ("_l", "_r")]
                pairs = list(itertools.product(hands, [leg_of(model, side) for side in "lr"]))
                posed = person.some(n, tuple(sorted({i for hand, leg in pairs for some in (hand, *leg) for i in some})))
                sat = posed.place("Sit", 0)
                limits = [max(IN_LEG, deep_in(sat, *pair) + .002) for pair in pairs]
                for clip in CLIPS:
                    over = (0.0, 0, 0.0)
                    for key in range(0, person.keys(clip), 30 if clip == "Sleep" else 1):
                        points = posed.place(clip, key)
                        depths = [deep_in(points, *pair) for pair in pairs]
                        over = max(over, *((depth - limit, key, depth) for depth, limit in zip(depths, limits)))
                    with self.subTest(who=who, clip=clip, outfit=n, key=over[1]):
                        self.assertLessEqual(over[0], 0.0, f"a finger {over[2] * 1000:.1f} mm in a leg")

    def test_the_right_palm_lies_on_the_belly_as_it_breathes(self):
        for who, person in self.people.items():
            for n, (model, *_) in enumerate(person.outfits):
                palm = tuple(i for i, lead in enumerate(model.lead) if lead == "hand_r")
                under = tuple(i for i, lead in enumerate(model.lead) if lead.startswith(("pelvis", "spine", "thigh")))
                at = {i: k for k, i in enumerate(under)}
                faces = [[at[i] for i in face] for face in model.faces if all(i in at for i in face)]
                for key in range(0, person.keys("Sleep"), 21):
                    trunk = person.only("Sleep", key, n, under)
                    body = [[trunk[i] for i in face] for face in faces]
                    gaps = [p[1] - top for p in person.only("Sleep", key, n, palm) for top in [top_over(p, body)] if top is not None]
                    with self.subTest(who=who, outfit=model.path.name, key=key):
                        self.assertTrue(gaps, "the right palm is not over the body")
                        self.assertLess(min(gaps), PALM_GAP)
                        self.assertGreater(min(gaps), -(COAT if n else PALM_SINK))

    def test_the_fingers_lie_along_the_belly(self):
        """No finger stands up: the end of each is near what is under it, the body or the bed."""
        for who, person in self.people.items():
            model, points = person.model, person.points("Sleep", 0)[0]
            body = [[points[i] for i in face] for face in model.faces if all(model.lead[i].startswith(("pelvis", "spine", "thigh")) for i in face)]
            for digit in HANDS[1:]:
                end = [points[i] for i, lead in enumerate(model.lead) if lead == f"{digit}_03_r"]
                gaps = [p[1] - (top_over(p, body) or self.facts[who]["surface"]) for p in end]
                with self.subTest(who=who, digit=digit):
                    self.assertLess(min(gaps), THUMB if digit == "thumb" else FINGER)

    def test_a_hat_stays_on_the_head(self):
        for who, person in self.people.items():
            if "HeadTuck" not in person.model.model.names or "TailTuck" in person.model.model.names:               # a tail of hair is meant to move
                continue
            for clip in CLIPS:
                for key in range(0, person.keys(clip), 10 if clip == "Sleep" else 1):
                    head = person.model.pose(clip, key)[person.model.model.names.index("Head")]
                    with self.subTest(who=who, clip=clip, key=key):
                        self.assertLess(math.dist(person.joint(clip, key, "HeadTuck"), glbrig.apply(head, person.model.at("HeadTuck"))), HAT_SHIFT)
                        self.assertLess(angle(person.turn(clip, key, "HeadTuck"), person.turn(clip, key, "Head")), HAT_TIP)

    def test_a_braid_hangs_or_lies_and_does_not_swing(self):
        """Lying down and getting up, a braid hangs by its weight or lies on the bed; it is not carried through the air to its place, nor into the body."""
        for who, person in self.people.items():
            if who != "GP_FarmerSpouse_01":
                continue
            model, bones = person.model, person.model.model.names
            braid = [i for i, held in enumerate(model.held) if any(bones[bone] in ("HeadTuck", "TailTuck") for bone, _share in held)]
            tip = min(braid, key=lambda i: model.points[i][1])
            body = [face for face in model.faces if all(model.lead[i].startswith(("clavicle", "upperarm", "lowerarm", "hand", "spine")) and i not in braid for i in face)]
            for clip in ("LieDown", "GetUp"):
                start = person.points("Sit", 0)[0]
                worn = buried(*facing([start[i] for i in braid], [[start[i] for i in face] for face in body]))                 # on the back, as every clip has it
                ends = []
                for key in range(person.keys(clip)):
                    points, root = person.points(clip, key)[0], person.joint(clip, key, "HeadTuck")
                    end = points[tip]
                    ends.append(end)
                    leans = math.degrees(math.acos((root[1] - end[1]) / math.dist(root, end)))
                    with self.subTest(who=who, clip=clip, key=key):
                        self.assertTrue(leans < BRAID_HANGS or end[1] - (bed_top(self.facts[who], end, True) or 0.0) < BRAID_LIES, (leans, end))
                        self.assertLess(buried(*facing([points[i] for i in braid], [[points[i] for i in face] for face in body])), max(BRAID_IN, worn + .002))
                with self.subTest(who=who, clip=clip):
                    self.assertLess(max(math.dist(a, b) for a, b in zip(ends, ends[3:])), BRAID_SWING)

    def test_a_skirt_settles_round_the_legs(self):
        """The hem of a sleeper's skirt lies on the legs or on the bed all the way round: from the foot of the bed one does not look into a hoop."""
        for who, person in self.people.items():
            for n, (model, _shaped) in enumerate(person.outfits):
                with self.subTest(who=who, outfit=n):
                    self.assertEqual("Lying" in names(model), who in SKIRTS or who.startswith("GP_Nordic"))       # theirs lays their long hair too
                if who not in SKIRTS:
                    continue
                hem, legs = hem_of(model)
                points = person.points("Sleep", 0)[n]
                shins = [[points[i] for i in face] for face in legs]
                for a, b in hem:
                    # an edge from over a leg down to the bed is the cloth's side falling beside that leg: its ends are measured, not its middle
                    # (the Nordics' gown and coats lie over boots, which stand higher than the eleven's shins)
                    falls = who in BACK_CLOTH and abs(points[a][1] - points[b][1]) > SETTLED
                    for p in (points[a], points[b] if falls else tuple((u + v) / 2 for u, v in zip(points[a], points[b]))):
                        away = min(abs(p[1] - self.facts[who]["surface"]), min(from_face(p, face) for face in shins))
                        with self.subTest(who=who, outfit=n, at=[round(v, 2) for v in p]):
                            self.assertLess(away, SETTLED)

    def test_the_left_hand_lies_beside_the_skirt_and_not_under_it(self):
        for who, person in self.people.items():
            if who not in SKIRTS:
                continue
            points, moved = person.points("Sleep", 0)[0], moved_points(person.model, "Lying")
            cloth = [math.dist(a, b) > .001 for a, b in zip(person.model.points, moved)]
            skirt = [[points[i] for i in face] for face in person.model.faces if all(cloth[i] for i in face)]
            hand = [points[i] for i, lead in enumerate(person.model.lead) if lead.startswith(HANDS) and lead.endswith("_l")]
            over = [top_over(p, skirt) - p[1] for p in hand if top_over(p, skirt) is not None]
            with self.subTest(who=who):
                self.assertLess(max(over, default=0.0), UNDER)

    def test_the_shoes_keep_out_of_the_other_leg(self):
        for who, person in self.people.items():
            for n, (model, *_) in enumerate(person.outfits):
                for side, other in (("l", "r"), ("r", "l")):
                    shoe = [i for i, lead in enumerate(model.lead) if lead in (f"foot_{side}", f"ball_{side}")]
                    faces = [face for face in model.faces if all(model.lead[i] in (f"calf_{other}", f"foot_{other}", f"ball_{other}") for i in face)]
                    posed = person.some(n, tuple(sorted({*shoe, *(i for face in faces for i in face)})))
                    for clip in ("LieDown", "GetUp"):
                        deepest = (0.0, 0)
                        for key in range(person.keys(clip)):
                            points = posed.place(clip, key)
                            near = close_to([points[i] for i in shoe], {i for face in faces for i in face}, points)
                            if near:
                                deepest = max(deepest, (buried(*facing(near, [[points[i] for i in face] for face in faces])), key))
                        with self.subTest(who=who, clip=clip, outfit=n, shoe=side, key=deepest[1]):
                            self.assertLess(deepest[0], SHOE)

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
