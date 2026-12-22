"""What every alien model is held to. tests/test_alien_<race>.py runs it on one race, so that the races are looked at side by side."""
import json
import math
import unittest
from itertools import combinations

from tests import aliendepth, alienlimbs, glbrig
from tests.glbflicker import flicker
from tests.test_clean_mesh import shape
from tests.test_flush_marks import triangles

FLOOR = 0.012                    # metres a claw or toe may dip below the floor in a clip
CLEARS = 0.03                    # metres a swinging foot gets off the floor
HOVERS = 0.05                    # metres a floating model keeps between itself and the floor
FLAT = 1e-10                     # m2: a triangle with no area to speak of
SAMPLES = 3                      # poses of each clip looked at for parts coming apart
RINGS = 12                       # every how many keys of a clip the rings are looked at (the files have 60 a second)
STRIDE = 0.08                    # a walking foot travels at least this share of the body's largest measure
FASTER = 1.25                    # a running foot travels at least this many times as far as a walking one
STIR = 0.04                      # some part of a hovering model travels this share of its size against the rest of it
DIFFERS = 0.03                   # and its dash holds its parts this share of its size away from where its hover has them


def planted_steps(model, feet, clip):
    """(forward, sideways) movement of each foot between two keys on which it stands at its resting height."""
    at_rest = model.pose()
    posed = [model.pose(clip, k) for k in range(model.keys(clip))]
    steps = []
    for foot in feet:
        points = [p for part in model.parts if part.bone == foot for p in part.points]
        rest = min(glbrig.apply(at_rest[foot], p)[1] for p in points)
        seen = []
        for pose in posed:
            moved = [glbrig.apply(pose[foot], p) for p in points]
            down = abs(min(p[1] for p in moved) - rest) < 0.001
            seen.append((down, [sum(p[i] for p in moved) / len(moved) for i in range(3)]))
        steps += [(b[2] - a[2], abs(b[0] - a[0])) for (on_a, a), (on_b, b) in zip(seen, seen[1:]) if on_a and on_b]
    return steps


def size(model):
    boxes = glbrig.Posed(model, model.pose()).boxes
    return max(max(b[1][k] for b in boxes) - min(b[0][k] for b in boxes) for k in range(3))


def travel(model, feet, clip):
    """The furthest a foot gets from where it was, along the way the model faces."""
    posed = [model.pose(clip, k) for k in range(model.keys(clip))]
    spans = []
    for foot in feet:
        points = [p for part in model.parts if part.bone == foot for p in part.points]
        at = [sum(glbrig.apply(pose[foot], p)[2] for p in points) / len(points) for pose in posed]
        spans.append(max(at) - min(at))
    return max(spans)


def against_the_rest(model, clip, phases):
    """For each phase (0..1) of the clip, every part's middle and far point measured from the middle of them all."""
    out = []
    for phase in phases:
        pose = model.pose(clip, int(phase * model.keys(clip)) % model.keys(clip))
        points = [glbrig.apply(pose[part.bone], p) for part in model.parts for p in (part.points[0], part.points[-1])]
        middle = [sum(p[i] for p in points) / len(points) for i in range(3)]
        out.append([[p[i] - middle[i] for i in range(3)] for p in points])
    return out


class Models(unittest.TestCase):
    """The three models of one race, and no limb of one through another. A test file names the race as their ids spell it."""

    race = ""
    feet = ""                    # the start of the names of the bones it stands on; none: it hovers

    @classmethod
    def setUpClass(cls):
        cls.models = {aid: alienlimbs.load(aid) for aid in alienlimbs.aliens(cls.race)}

    def test_no_limb_passes_through_another(self):
        for aid, model in self.models.items():
            held = alienlimbs.pairs(model)
            for clip in model.clips:
                with self.subTest(aid, clip=clip):
                    found = {f"{a}/{b}": key for (a, b), key in alienlimbs.crossings(model, clip, held).items()}
                    self.assertEqual(found, {})


class Race(Models):
    """The rest of what a race is held to; a walker has feet, the others hover."""

    def walking(self):
        """[(id, model, its feet)] of a race that walks."""
        if not self.feet:
            self.skipTest("hovers")
        return [(aid, m, [i for i, name in enumerate(m.names) if name.startswith(self.feet)]) for aid, m in self.models.items()]

    def test_three_models(self):
        self.assertEqual(len(self.models), 3)

    def test_no_limb_sinks_into_another_or_the_body(self):
        """Every clip over its whole loop, as deep as DEEP or what aliendepth.MEANT allows."""
        for aid, model in self.models.items():
            depths = aliendepth.Depths(model)
            for clip in model.clips:
                with self.subTest(aid, clip=clip):
                    found = depths.clip(clip, known=aliendepth.DEEP)
                    self.assertEqual({f"{a}>{b}": round(deep, 3) for (a, b), (deep, _) in found.items() if deep > aliendepth.allowed(aid, a, b)}, {})

    def test_no_part_of_a_walker_comes_loose(self):
        for aid, model, _ in self.walking():
            seen = {}
            poses = [(None, 0)] + [(c, k) for c in model.clips for k in range(0, model.keys(c), max(1, model.keys(c) // SAMPLES))]
            for clip, key in poses:
                with self.subTest(aid, clip=clip, key=key):
                    posed = glbrig.Posed(model, model.pose(clip, key))
                    self.assertEqual([(model.names[model.parts[i].bone], i) for i in glbrig.loose(posed, seen)], [])

    def test_nothing_sinks_below_the_floor(self):
        """Every key and half way to the next."""
        for aid, model in self.models.items():
            least = -FLOOR if self.feet else HOVERS
            for clip in model.clips:
                with self.subTest(aid, clip=clip):
                    keys = [k / 2 for k in range(2 * model.keys(clip) - 1)]
                    low = min(model.lowest_under(model.pose(clip, k), least + 0.001) for k in keys)
                    self.assertGreater(low, least)

    def test_planted_feet_move_back_at_one_speed_and_never_sideways(self):
        for aid, model, feet in self.walking():
            for clip in ("Walk", "Run"):
                steps = planted_steps(model, feet, clip)
                with self.subTest(aid, clip=clip):
                    forward = sorted(s[0] for s in steps)
                    middle, quarter = forward[len(forward) // 2], len(forward) // 4
                    self.assertLess(middle, 0.0)
                    self.assertLess(forward[-quarter] - forward[quarter], 0.3 * -middle)
                    self.assertLess(sorted(s[1] for s in steps)[len(steps) * 9 // 10], 0.004)

    def test_every_swinging_foot_clears_the_floor(self):
        for aid, model, feet in self.walking():
            for clip in ("Walk", "Run"):
                posed = [model.pose(clip, k) for k in range(model.keys(clip))]
                for foot in feet:
                    parts = [p for p in model.parts if p.bone == foot]
                    highest = max(min(glbrig.apply(pose[foot], q)[1] for p in parts for q in p.points) for pose in posed)
                    with self.subTest(aid, clip=clip, foot=model.names[foot]):
                        self.assertGreater(highest, CLEARS)

    def test_a_walk_and_a_run_stride_out_and_differ(self):
        for aid, model, feet in self.walking():
            length = size(model)
            walk, run = travel(model, feet, "Walk"), travel(model, feet, "Run")
            with self.subTest(aid):
                self.assertGreater(walk, STRIDE * length)
                self.assertGreater(run, FASTER * walk)
                self.assertLess(model.keys("Run"), model.keys("Walk"))

    def test_a_hover_and_a_dash_stir_the_parts_and_differ(self):
        if self.feet:
            self.skipTest("walks")
        phases = [k / 12 for k in range(12)]
        for aid, model in self.models.items():
            length, seen = size(model), {}
            for clip in ("Hover", "Dash"):
                seen[clip] = against_the_rest(model, clip, phases)
                with self.subTest(aid, clip=clip):
                    self.assertGreater(max(math.dist(a_, b_) for frame in seen[clip] for a_, b_ in zip(frame, seen[clip][0])), STIR * length)
            with self.subTest(aid):
                apart = [math.dist(a_, b_) for one, two in zip(seen["Hover"], seen["Dash"]) for a_, b_ in zip(one, two)]
                self.assertGreater(sum(apart) / len(apart), DIFFERS * length)

    def test_clean_meshes(self):
        for aid in self.models:
            tris = triangles(alienlimbs.SITE / "models" / f"{aid}.glb")
            with self.subTest(aid):
                self.assertEqual(sum(shape(*(q for q in t[1]))[0] < FLAT for t in tris), 0, "triangles without area")
                self.assertEqual(flicker(tris), [], "two colours in one plane")
