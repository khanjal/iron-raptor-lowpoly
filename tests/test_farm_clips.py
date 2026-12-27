"""The clips of the farm animals: Graze (the pig: Root) and Run of the cow, horse, goat, sheep and pig, the hen's Idle, Walk and Peck. They are there,
planted feet stay put on ground that goes back at the stated speed, muzzles, snouts and the beak come down to the ground, and the legs swing from their
joints. The models did not change."""

import bisect
import itertools
import json
import math
import statistics
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import glbrig  # noqa: E402
from fastskin import Skinning  # noqa: E402
from peoplerig import ROOT, Skinned, surfaces  # noqa: E402
from tests.test_planted_feet import depth, legs_of  # noqa: E402
from tests.test_wild_clips import DOWN, FEET, RATE, SINK, STRAY, foot_states, part, placed, stays  # noqa: E402

COW, HEN = "GN_Cow_faceted_01", "GN_ChickenHen_faceted_01"
HORSE = "GN_Horse_faceted_01"
GOAT, SHEEP, PIG = "GN_Goat_faceted_01", "GN_Sheep_faceted_01", "GN_Pig_faceted_01"
REST = ("LieDown", "Sleep", "GetUp")                                                   # tests/test_farm_rest.py measures them
CLIPS = {COW: ("Idle", "Walk", "Graze", "Run", *REST), HEN: ("Idle", "Walk", "Peck"), HORSE: ("Idle", "Walk", "Graze", "Run", *REST),
         GOAT: ("Idle", "Walk", "Graze", "Run", *REST), SHEEP: ("Idle", "Walk", "Graze", "Run", *REST), PIG: ("Idle", "Walk", "Root", "Run", *REST)}
TRIANGLES = {COW: 2408, HEN: 930, HORSE: 2054, GOAT: 2348, SHEEP: 2088, PIG: 1934}       # the four-footed ones with their eyelids
BONES = {COW: 29, HEN: 18, HORSE: 28, GOAT: 28, SHEEP: 28, PIG: 28}                # the four-footed ones with their two eyelids and two shins, the cow with her udder's bone
FEEDS = {COW: "Graze", HORSE: "Graze", GOAT: "Graze", SHEEP: "Graze", PIG: "Root"}
SMALL = {GOAT: 5.0, SHEEP: 4.5, PIG: 4.0}                     # the least speed (m/s) of their gallops
TOES = ("Foot_L", "Foot_R")
HEN_STRAY = 0.005                      # metres a planted toe of the hen may creep
HEN_DOWN = 0.004                       # metres: a toe of the hen this near the floor bears on it
TOPS = {"shoulder": "FrontUpper_L", "hip": "HindUpper_L"}
FAST = {"shoulder": 0.25, "hip": 0.08}                    # how far the top of a leg may travel, a share of its height, at a run
TRUNK = ("Hips", "Spine", "Chest", "Neck1")
UPPER = ("FrontUpper", "HindUpper")
OVER = 0.002                                              # metres an upper leg may come above the back beyond what it does at rest
HORNS = {COW: 30, GOAT: 48}                               # each horn is one closed skin of this many points
BODY_POINTS = 40                                          # the hen's trunk is one closed skin of this many points
POKE = 0.002                                              # metres a thigh may come out of the trunk, or show higher on its side, over rest

MANIFEST = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
ASSETS = {a["id"]: a for a in MANIFEST["assets"] if a["id"] in CLIPS}


def above(points, upper, edges):
    """The most (m) that a vertex of `upper` stands over the highest of the `edges` at its place along the body (glTF: +y up, +z the front)."""
    order = sorted(upper, key=lambda i: points[i][2])
    along = [points[i][2] for i in order]
    top = [-math.inf] * len(order)
    for first, second in edges:
        low, high = sorted((points[first], points[second]), key=lambda p: p[2])
        length = high[2] - low[2]
        for k in range(bisect.bisect_left(along, low[2]), bisect.bisect_right(along, high[2])):
            share = (along[k] - low[2]) / length if length > 1e-9 else 0.0
            top[k] = max(top[k], low[1] + (high[1] - low[1]) * share)
    return max(points[i][1] - height for i, height in zip(order, top) if height > -math.inf)


def over_the_back(model, clip):
    """(what an upper leg stands over the back at rest, the most in any key of the clip) in metres."""
    upper = [i for i, bone in enumerate(model.lead) if bone.startswith(UPPER)]
    trunk = (face for face in model.faces if all(model.lead[i] in TRUNK for i in face))
    edges = {tuple(sorted((face[k], face[(k + 1) % 3]))) for face in trunk for k in range(3)}
    skin = Skinning(model.points, model.held, {*upper, *(i for edge in edges for i in edge)})
    most = max(above(placed(model, skin, clip, key), upper, edges) for key in range(model.model.keys(clip)))
    return above(model.points, upper, edges), most


def travel(model, clip, bone):
    """How far (m) a bone's joint moves in its parent over a clip, end to end."""
    doc, binary = model.doc, model.binary
    node = model.joints[model.names.index(bone)]
    animation = next(a for a in doc["animations"] if a["name"] == clip)
    channel = next((c for c in animation["channels"] if c["target"] == {"node": node, "path": "translation"}), None)
    if channel is None:
        return 0.0
    places = glbrig.accessor(doc, binary, animation["samplers"][channel["sampler"]]["output"])
    size = max((n["scale"][0] for n in doc["nodes"] if n.get("name", "").endswith("_Rig") and "scale" in n), default=1.0)
    return size * max((math.dist(a, b) for a, b in itertools.combinations(sorted(set(places)), 2)), default=0.0)


def to_triangle(p, a, b, c):
    """The distance from p to the triangle abc."""
    edges = ((a, b), (b, c), (c, a))
    u, v = glbrig.sub(b, a), glbrig.sub(c, a)
    normal = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    size = math.hypot(*normal)
    if size > 1e-12:
        normal = tuple(n / size for n in normal)
        height = sum(x * y for x, y in zip(glbrig.sub(p, a), normal))
        foot = tuple(x - height * n for x, n in zip(p, normal))
        sides = []
        for first, second in edges:
            e, w = glbrig.sub(second, first), glbrig.sub(foot, first)
            sides.append(sum(n * x for n, x in zip(normal, (e[1] * w[2] - e[2] * w[1], e[2] * w[0] - e[0] * w[2], e[0] * w[1] - e[1] * w[0]))))
        if min(sides) >= 0 or max(sides) <= 0:
            return abs(height)
    far = []
    for first, second in edges:
        e = glbrig.sub(second, first)
        share = max(0.0, min(1.0, sum(x * y for x, y in zip(glbrig.sub(p, first), e)) / max(1e-12, sum(x * x for x in e))))
        far.append(math.dist(p, tuple(x + share * y for x, y in zip(first, e))))
    return min(far)


def as_at_rest(matrix, p):
    """A posed point as the bone of `matrix` (a turn and a shift) sees it: where it was before that bone moved."""
    return tuple(sum(matrix[j][i] * (p[j] - matrix[j][3]) for j in range(3)) for i in range(3))


def highest_out(points, legs, faces, steps=8):
    """The height of the highest point of the `legs` triangles (sampled) that is not inside the trunk `faces`."""
    samples = [tuple((a * points[i][n] + b * points[j][n] + (steps - a - b) * points[k][n]) / steps for n in range(3))
               for i, j, k in legs for a in range(steps + 1) for b in range(steps + 1 - a)]
    every = [*points, *samples]
    ids = range(len(points), len(every))
    inside = depth(every, ids, faces)
    return max(every[i][1] for i in ids if i not in inside)


def toe_states(model, clip):
    """[{foot: its posed toes}] at every key of the loop: the toes are what follows the foot bone alone (the ankle belongs partly to the shank)."""
    toes = {f: [i for i in part(model, (f,)) if len(model.held[i]) == 1] for f in TOES}
    skin = Skinning(model.points, model.held, [i for own in toes.values() for i in own])
    out = []
    for key in range(model.model.keys(clip) - 1):
        points = placed(model, skin, clip, key)
        out.append({f: [points[i] for i in own] for f, own in toes.items()})
    return out


def lowest_of_all(model, clip, step=1):
    skin = Skinning(model.points, model.held, range(len(model.points)))
    return min(skin.lowest(model.model.pose(clip, key)) for key in range(0, model.model.keys(clip), step))


class FarmClips(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = {aid: Skinned(ROOT / "site" / asset["glb"]) for aid, asset in ASSETS.items()}

    def test_every_clip_is_there_and_the_model_is_unchanged(self):
        for aid, clips in CLIPS.items():
            with self.subTest(aid):
                self.assertEqual(list(clips), ASSETS[aid]["clips"])
                self.assertLessEqual(set(clips), set(self.models[aid].model.clips))
                self.assertEqual(TRIANGLES[aid], ASSETS[aid]["triangles"])
                self.assertEqual(BONES[aid], len(self.models[aid].model.names))

    def check_gait(self, aid, clip, states, stray, down=DOWN):
        """The clip lasts what the manifest says, every foot lands, and a planted foot goes back with the ground."""
        model, gait = self.models[aid], ASSETS[aid]["gaits"][clip]
        self.assertAlmostEqual((model.model.keys(clip) - 1) / RATE, gait["seconds"], delta=0.001)
        pace = gait["speed"] / RATE
        landings = {f: stays(states, f, down) for f in states[0]}
        for foot, runs in landings.items():
            self.assertGreaterEqual(len(runs), 1, f"{foot} never lands")
        every = [run for runs in landings.values() for run in runs]
        self.assertAlmostEqual(statistics.median(step for run in every for step, _ in run) / pace, 1.0, delta=0.05)
        for run in every:
            for way, ground in ((0, pace), (1, 0.0)):
                gone = 0.0
                for step in run:
                    gone += step[way] - ground
                    self.assertLessEqual(abs(gone), stray, "a planted foot slides")

    def test_the_cow_runs_without_sliding_or_sinking(self):
        states = foot_states(self.models[COW], "Run")
        self.assertGreaterEqual(min(p[1] for s in states for own in s.values() for p in own), -SINK, "a foot goes through the floor")
        for foot in FEET:
            self.assertGreaterEqual(max(min(p[1] for p in s[foot]) for s in states), 0.05, f"{foot} drags in its swing")
        self.check_gait(COW, "Run", states, STRAY)

    def test_the_horse_gallops_without_sliding_or_sinking(self):
        states = foot_states(self.models[HORSE], "Run")
        self.assertGreaterEqual(min(p[1] for s in states for own in s.values() for p in own), -SINK, "a foot goes through the floor")
        for foot in FEET:
            self.assertGreaterEqual(max(min(p[1] for p in s[foot]) for s in states), 0.1, f"{foot} drags in its swing")
        self.check_gait(HORSE, "Run", states, STRAY)
        self.assertGreaterEqual(ASSETS[HORSE]["gaits"]["Run"]["speed"], 9.0)

    def test_the_feeding_clips_keep_the_feet_planted_and_the_muzzle_on_the_ground(self):
        for aid, clip in FEEDS.items():
            with self.subTest(aid):
                model = self.models[aid]
                states = foot_states(model, clip)
                for foot in states[0]:
                    self.assertEqual([len(run) for run in stays(states, foot)], [len(states) - 1], f"{foot} leaves the floor")
                head = part(model, ("Head",))
                skin = Skinning(model.points, model.held, head)
                lows = [min(placed(model, skin, clip, key)[i][1] for i in head) for key in range(0, model.model.keys(clip) - 1, 3)]
                self.assertLessEqual(min(lows), 0.03)
                self.assertGreaterEqual(min(lows), -0.002)
                self.assertGreaterEqual(lowest_of_all(model, clip, step=3), -SINK)

    def test_the_small_ones_gallop_without_sliding_or_sinking(self):
        for aid, speed in SMALL.items():
            with self.subTest(aid):
                states = foot_states(self.models[aid], "Run")
                self.assertGreaterEqual(min(p[1] for s in states for own in s.values() for p in own), -SINK, "a foot goes through the floor")
                for foot in FEET:
                    self.assertGreaterEqual(max(min(p[1] for p in s[foot]) for s in states), 0.05, f"{foot} drags in its swing")
                self.check_gait(aid, "Run", states, STRAY)
                self.assertGreaterEqual(ASSETS[aid]["gaits"]["Run"]["speed"], speed)

    def test_the_legs_swing_from_their_joints_and_stay_under_the_back(self):
        for aid in (HORSE, *SMALL):
            model = self.models[aid]
            for joint, bone in TOPS.items():
                with self.subTest(aid, joint=joint):
                    self.assertLessEqual(travel(model.model, "Run", bone) / model.at(bone)[1], FAST[joint])
            with self.subTest(aid):
                rest, most = over_the_back(model, "Run")
                self.assertLessEqual(most, max(0.0, rest) + OVER)

    def test_the_hen_walks_without_sliding_or_sinking(self):
        self.assertGreaterEqual(lowest_of_all(self.models[HEN], "Walk"), -SINK)
        states = toe_states(self.models[HEN], "Walk")
        for foot in TOES:
            self.assertGreaterEqual(max(min(p[1] for p in s[foot]) for s in states), 0.01, f"{foot} drags in its swing")
        self.check_gait(HEN, "Walk", states, HEN_STRAY, HEN_DOWN)

    def test_standing_clips_keep_their_feet_planted(self):
        for aid, clip, states_of, stray in ((COW, "Graze", foot_states, STRAY), (GOAT, "Graze", foot_states, STRAY), (SHEEP, "Graze", foot_states, STRAY),
                                            (PIG, "Root", foot_states, STRAY), (HEN, "Idle", toe_states, HEN_STRAY), (HEN, "Peck", toe_states, HEN_STRAY)):
            with self.subTest(aid, clip=clip):
                states = states_of(self.models[aid], clip)
                for foot in states[0]:
                    runs = stays(states, foot)
                    self.assertEqual([len(run) for run in runs], [len(states) - 1], f"{foot} leaves the floor")
                    for way in (0, 1):
                        gone = list(itertools.accumulate(step[way] for step in runs[0]))
                        self.assertLessEqual(max(map(abs, gone)), stray, f"{foot} slides")
                self.assertGreaterEqual(lowest_of_all(self.models[aid], clip, step=3), -SINK)

    def test_the_ears_and_head_stay_out_of_the_front_legs(self):
        for aid, clip in FEEDS.items():
            model = self.models[aid]
            head = [i for i, bone in enumerate(model.lead) if bone == "Head" or bone.startswith("Ear_")]
            legs = [legs_of(model)["Front", side] for side in "LR"]
            skin = Skinning(model.points, model.held, {*head, *(i for _, faces in legs for f in faces for i in f)})
            for key in range(0, model.model.keys(clip), 1 if aid == COW else 3):
                points = placed(model, skin, clip, key)
                for _, faces in legs:
                    with self.subTest(aid, key=key):
                        self.assertEqual(depth(points, head, faces), {}, "in a front leg")

    def test_the_horns_stay_out_of_the_neck(self):
        """The horns are no deeper in the body's skin (trunk and neck in one) at any key of Graze and Run than at rest."""
        for aid, size in HORNS.items():
            model = self.models[aid]
            parts = surfaces(model, lambda i: i)
            body = max(parts, key=len)
            horns = [i for own in parts if len(own) == size and max(model.points[k][1] for k in own) > 0.95 * max(p[1] for p in model.points)
                     for i in own]
            self.assertEqual(len(horns), 2 * size)
            faces = [f for f in model.faces if f[0] in body]
            at_rest = max((min(to_triangle(model.points[i], *(model.points[k] for k in f)) for f in faces) for i in depth(model.points, horns, faces)),
                          default=0.0)
            if aid == COW:
                self.assertEqual(at_rest, 0.0, "the cow's horns stand free at rest")
            skin = Skinning(model.points, model.held, {*horns, *body})
            for clip in ("Graze", "Run"):
                for key in range(0, model.model.keys(clip), 3):
                    points = placed(model, skin, clip, key)
                    deep = [min(to_triangle(points[i], *(points[k] for k in f)) for f in faces) for i in depth(points, horns, faces)]
                    with self.subTest(aid, clip=clip, key=key):
                        self.assertLessEqual(max(deep, default=0.0), at_rest + POKE, "a horn is in the neck")

    def test_the_hens_thighs_stay_in_the_body(self):
        """The top of a thigh (inside the trunk at rest) stays in, and at a walk no more of a leg shows high on the side than at rest."""
        model = self.models[HEN]
        body = next(c for c in surfaces(model, lambda i: i) if len(c) == BODY_POINTS)
        faces = [f for f in model.faces if f[0] in body]
        lower = [f for f in model.faces if all(model.lead[i].startswith(("LegUpper", "LegLower")) for i in f)]
        legs = [f for f in lower if any(model.lead[i].startswith("LegUpper") for i in f)]
        thigh = [i for i, bone in enumerate(model.lead) if bone.startswith("LegUpper")]
        top = depth(model.points, thigh, faces)
        self.assertEqual(len(top), 8, "the two rings at the top of the thighs")
        skin = Skinning(model.points, model.held, {*body, *(i for f in legs for i in f)})
        for clip in ("Walk", "Peck"):
            for key in range(model.model.keys(clip)):
                points = placed(model, skin, clip, key)
                inside = depth(points, top, faces)
                for i in top:
                    if i not in inside:
                        most = min(to_triangle(points[i], *(points[k] for k in f)) for f in faces)
                        self.assertLessEqual(most, POKE, f"{clip} key {key}: the top of a thigh is {most * 1000:.1f} mm out of the body")
        hips = model.model.names.index("Hips")
        rest = highest_out(model.points, legs, faces)
        for key in range(model.model.keys("Walk")):
            pose = model.model.pose("Walk", key)
            points = [None if p is None else as_at_rest(pose[hips], p) for p in skin.place(pose)]
            out = highest_out(points, legs, faces)
            self.assertLessEqual(out, rest + POKE, f"Walk key {key}: a leg shows {(out - rest) * 1000:.1f} mm higher on the side than at rest")

    def test_the_beak_pecks_at_the_floor(self):
        model = self.models[HEN]
        head = part(model, ("Head",))
        front = max(model.points[i][2] for i in head)
        beak = [i for i in head if model.points[i][2] >= front - 0.003]
        skin = Skinning(model.points, model.held, beak)
        lows = [min(placed(model, skin, "Peck", key)[i][1] for i in beak) for key in range(model.model.keys("Peck"))]
        pecks = sum(1 for was, now, then in zip(lows, lows[1:], lows[2:]) if now < 0.01 and now <= was and now < then)
        self.assertGreaterEqual(min(lows), 0.0)
        self.assertLessEqual(min(lows), 0.005)
        self.assertGreaterEqual(pecks, 3)
        all_head = Skinning(model.points, model.held, head)
        for key, low in enumerate(lows):
            lowest = min(placed(model, all_head, "Peck", key)[i][1] for i in head)
            self.assertGreaterEqual(lowest, 0.0, "the comb or wattle goes under the floor")
            if low < 0.01:
                self.assertGreaterEqual(lowest, low, f"key {key}: the wattle or the comb lands before the beak")

    def test_the_peck_starts_and_ends_as_the_idle_starts(self):
        model = self.models[HEN].model
        first = model.pose("Idle", 0)
        for key in (0, model.keys("Peck") - 1):
            for a, b in zip(first, model.pose("Peck", key)):
                for row_a, row_b in zip(a, b):
                    for x, y in zip(row_a, row_b):
                        self.assertAlmostEqual(x, y, delta=0.002)

    def test_the_cows_legs_swing_from_their_joints(self):
        model = self.models[COW]
        for joint, bone in TOPS.items():
            with self.subTest(joint):
                self.assertLessEqual(travel(model.model, "Run", bone) / model.at(bone)[1], FAST[joint])

    def test_no_upper_leg_stands_above_the_back(self):
        rest, most = over_the_back(self.models[COW], "Run")
        self.assertLessEqual(most, max(0.0, rest) + OVER)


if __name__ == "__main__":
    unittest.main()
