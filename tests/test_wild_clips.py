"""The clips of the bear and the white-tailed deer: they are there, the runs keep their planted feet on the ground that goes back at the stated speed,
RearUp leaves and returns to Idle, grazing comes within reach of the grass and the alert head is up. The models themselves did not change."""

import itertools
import json
import statistics
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fastskin import Skinning  # noqa: E402
from peoplerig import ROOT, Skinned  # noqa: E402
from tests.test_paw_slide import Skin  # noqa: E402

DEER = ("GN_DeerDoe_faceted_01", "GN_DeerBuck_faceted_01", "GN_DeerFawn_faceted_01")
BEAR = "GN_Bear_faceted_01"
CLIPS = {aid: ("Idle", "Walk", "Graze", "Alert", "Bolt") for aid in DEER} | {BEAR: ("Idle", "Walk", "Run", "Eat", "RearUp")}
RUNS = {aid: "Bolt" for aid in DEER} | {BEAR: "Run"}
TRIANGLES = {"GN_DeerDoe_faceted_01": 1652, "GN_DeerBuck_faceted_01": 1884, "GN_DeerFawn_faceted_01": 2100, BEAR: 1912}
RATE = 60                              # keys a second
DOWN = 0.008                           # metres: a sole this near the floor bears on it
SINK = 0.001                           # metres a foot may go under the floor
RISE = 0.5                             # metres the bear's head goes up in RearUp, at least
CLEAR = 0.02                           # of the leg: how high a whole foot rises in its swing, at least
STRAY = 0.01                           # metres a planted foot may creep over one stay
FEET = tuple(f"{end}Foot_{side}" for end in ("Front", "Hind") for side in "LR")
STANDING = [(aid, "Graze", FEET) for aid in DEER] + [(BEAR, "Eat", FEET), (BEAR, "RearUp", FEET[2:])]          # the feet that do not leave their place

ASSETS = {a["id"]: a for a in json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"] if a["id"] in CLIPS}


def part(model, bones):
    return [i for i, bone in enumerate(model.lead) if bone in bones]


def placed(model, skin, clip, key):
    return skin.place(model.model.pose(clip, key))


def foot_states(model, clip):
    """[{foot: its posed points}] at every key of the loop."""
    feet = {f: part(model, (f,)) for f in FEET}
    skin = Skinning(model.points, model.held, [i for own in feet.values() for i in own])
    out = []
    for key in range(model.model.keys(clip) - 1):
        points = placed(model, skin, clip, key)
        out.append({f: [points[i] for i in own] for f, own in feet.items()})
    return out


def stays(states, foot, down=DOWN):
    """[[(step back, step sideways) of the lowest point, per key]] for each stay of the foot on the floor (glTF: +z is the front)."""
    out, run = [], []
    for was, now in zip(states, states[1:]):
        a, b = was[foot], now[foot]
        at = min(range(len(a)), key=lambda i: max(a[i][1], b[i][1]))
        if max(a[at][1], b[at][1]) > down:
            out.append(run)
            run = []
        else:
            run.append((a[at][2] - b[at][2], b[at][0] - a[at][0]))
    return [r for r in [*out, run] if r]


class WildClips(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = {aid: Skinned(ROOT / "site" / asset["glb"]) for aid, asset in ASSETS.items()}

    def test_every_clip_is_there_and_the_model_is_unchanged(self):
        for aid, clips in CLIPS.items():
            with self.subTest(aid):
                self.assertEqual(set(clips), set(ASSETS[aid]["clips"]))
                self.assertLessEqual(set(clips), set(self.models[aid].model.clips))
                self.assertEqual(TRIANGLES[aid], ASSETS[aid]["triangles"])

    def test_the_runs_do_not_slide_or_sink(self):
        for aid, clip in RUNS.items():
            with self.subTest(aid):
                model, gait = self.models[aid], ASSETS[aid]["gaits"][clip]
                states = foot_states(model, clip)
                self.assertGreaterEqual(min(p[1] for s in states for own in s.values() for p in own), -SINK, "a foot goes through the floor")
                leg = Skin(ROOT / "site" / ASSETS[aid]["glb"]).height("FrontUpper_L")
                for foot in FEET:
                    self.assertGreaterEqual(max(min(p[1] for p in s[foot]) for s in states), CLEAR * leg, f"{foot} drags in its swing")
                self.assertAlmostEqual((model.model.keys(clip) - 1) / RATE, gait["seconds"], delta=0.001)
                pace = gait["speed"] / RATE
                landings = {f: stays(states, f) for f in FEET}
                for foot, runs in landings.items():
                    self.assertGreaterEqual(len(runs), 1, f"{foot} never lands")
                every = [run for runs in landings.values() for run in runs]
                self.assertAlmostEqual(statistics.median(step for run in every for step, _ in run) / pace, 1.0, delta=0.05)
                for run in every:
                    for way, ground in ((0, pace), (1, 0.0)):
                        gone = 0.0
                        for step in run:
                            gone += step[way] - ground
                            self.assertLessEqual(abs(gone), STRAY, "a planted foot slides")

    def test_rear_up_starts_and_ends_at_idle(self):
        model = self.models[BEAR].model
        first = model.pose("Idle", 0)
        for key in (0, model.keys("RearUp") - 1):
            for a, b in zip(first, model.pose("RearUp", key)):
                for row_a, row_b in zip(a, b):
                    for x, y in zip(row_a, row_b):
                        self.assertAlmostEqual(x, y, delta=0.002)

    def test_rear_up_leaves_idle(self):
        model = self.models[BEAR]
        head = part(model, ("Head",))
        skin = Skinning(model.points, model.held, head)
        keys = model.model.keys("RearUp")
        start, middle = (statistics.mean(placed(model, skin, "RearUp", key)[i][1] for i in head) for key in (0, keys // 2))
        self.assertGreaterEqual(middle - start, RISE)

    def test_standing_clips_keep_their_feet_planted(self):
        for aid, clip, feet in STANDING:
            with self.subTest(aid, clip=clip):
                states = foot_states(self.models[aid], clip)
                for foot in feet:
                    runs = stays(states, foot)
                    self.assertEqual([len(run) for run in runs], [len(states) - 1], f"{foot} leaves the floor")
                    for way in (0, 1):
                        gone = list(itertools.accumulate(step[way] for step in runs[0]))
                        self.assertLessEqual(max(map(abs, gone)), STRAY, f"{foot} slides")

    def test_standing_clips_do_not_sink(self):
        for aid, clip, _feet in STANDING:
            with self.subTest(aid, clip=clip):
                model = self.models[aid]
                skin = Skinning(model.points, model.held, range(len(model.points)))
                low = min(skin.lowest(model.model.pose(clip, key)) for key in range(0, model.model.keys(clip), 5))
                self.assertGreaterEqual(low, -SINK)

    def test_grazing_reaches_the_ground(self):
        for aid in DEER:
            with self.subTest(aid):
                model = self.models[aid]
                head = part(model, ("Head",))
                skin = Skinning(model.points, model.held, head)
                lows = [min(placed(model, skin, "Graze", key)[i][1] for i in head) for key in range(0, model.model.keys("Graze") - 1, 10)]
                self.assertLessEqual(min(lows), 0.065)
                self.assertGreaterEqual(min(lows), -0.005)

    def test_alert_holds_the_head_higher_than_idle(self):
        for aid in DEER:
            with self.subTest(aid):
                model = self.models[aid]
                head = part(model, ("Head",))
                skin = Skinning(model.points, model.held, head)
                high = {clip: statistics.mean(placed(model, skin, clip, 0)[i][1] for i in head) for clip in ("Idle", "Alert")}
                self.assertGreater(high["Alert"], high["Idle"] + 0.02)


if __name__ == "__main__":
    unittest.main()
