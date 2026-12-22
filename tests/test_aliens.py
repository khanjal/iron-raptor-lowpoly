"""The alien races: three of each, rigged with their clips and within budget, told apart by their black shapes, nothing loose or under the floor,
planted feet moving back at one speed, every
way of moving really moving (and the fast one unlike the slow one), and the Signal Intelligences' rings clear of each other."""
import json
import math
import os
import unittest
from itertools import combinations
from pathlib import Path

from tests import glbrig
from tests.alienlimbs import STEP
from tests.glbflicker import flicker
from tests.test_clean_mesh import shape
from tests.test_flush_marks import triangles

MODELS = Path(__file__).resolve().parents[1] / "site" / "models"
MANIFEST = MODELS.parent / "manifest.json"
RACES = ("energy-being", "insectoid", "crawler", "synthetic-biologic", "signal-intelligence", "watcher", "phase-entity")
WALKERS = ("insectoid", "crawler", "synthetic-biologic", "watcher")          # the rest hover
TRIANGLES = (1500, 3700)
FLOOR = 0.012                    # metres a claw or toe may dip below the floor in a clip
CLEARS = 0.03                    # metres a swinging foot gets off the floor
HOVERS = 0.05                    # metres a floating model keeps between itself and the floor
FLAT = 1e-10                     # m2: a triangle with no area to speak of
SAMPLES = 3                      # poses of each clip looked at for parts coming apart
KEY_STEP = 12 if os.environ.get("CI") else 4 # every how many keys of a clip the rings are looked at (the files have 60 a second)
CELLS = 32                       # the grid a silhouette is drawn on
STRIDE = 0.08                    # a walking foot travels at least this share of the body's largest measure
FASTER = 1.25                    # a running foot travels at least this many times as far as a walking one
STIR = 0.04                      # some part of a hovering model travels this share of its size against the rest of it
DIFFERS = 0.03                   # and its dash holds its parts this share of its size away from where its hover has them
ALIKE = 0.7                      # two silhouettes may not overlap more than this from both the front and the side
OLD_BONES = {"Root", "Hips", "Spine", "Head", "Abdomen"} | {f"{n}_{s}" for n in ("UpperArm", "Fore", "Arm2", "Thigh", "Shin", "Foot") for s in "LR"}


def group():
    assets = json.loads(MANIFEST.read_text(encoding="utf-8"))["assets"]
    return [a for a in assets if a["id"].startswith("GA_")]


def race(asset):
    return asset["type"].rsplit("/", 1)[1]


def silhouette(posed, axis):
    """The cells a model covers seen along glTF `axis` (2: from the front, 0: from the side), scaled to fit and centred."""
    flat = 2 - axis
    lo = [min(box[0][k] for box in posed.boxes) for k in (flat, 1)]
    hi = [max(box[1][k] for box in posed.boxes) for k in (flat, 1)]
    scale = (CELLS - 1) / max(hi[0] - lo[0], hi[1] - lo[1])
    shift = [(CELLS - 1 - (hi[k] - lo[k]) * scale) / 2 for k in (0, 1)]
    cells = set()
    for i, part in enumerate(posed.parts):
        for f in range(len(part.faces)):
            tri = [((p[flat] - lo[0]) * scale + shift[0], (p[1] - lo[1]) * scale + shift[1]) for p in posed.triangle(i, f)]
            cells.update(covered(tri))
    return cells


def covered(tri):
    """The grid points inside a triangle of grid coordinates, and the ones its corners fall on."""
    (ax, ay), (bx, by), (cx, cy) = tri
    out = {(round(x), round(y)) for x, y in tri}
    area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    if abs(area) < 1e-9:
        return out
    for x in range(int(min(ax, bx, cx)), int(max(ax, bx, cx)) + 2):
        for y in range(int(min(ay, by, cy)), int(max(ay, by, cy)) + 2):
            u = ((x - ax) * (cy - ay) - (y - ay) * (cx - ax)) / area
            v = ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / area
            if u >= 0 and v >= 0 and u + v <= 1:
                out.add((x, y))
    return out


def moments(model, clip):
    """Every key of a clip and half way to the next (coarser on GitHub: alienlimbs.STEP)."""
    return [n * STEP for n in range(int((model.keys(clip) - 1) / STEP) + 1)]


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


def feet_of(model, kind):
    start = "Hand" if kind == "crawler" else "Foot_"
    return [i for i, name in enumerate(model.names) if name.startswith(start)]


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


class Group(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.assets = group()
        cls.models = {a["id"]: glbrig.Model(MODELS / f"{a['id']}.glb") for a in cls.assets}

    def test_three_of_each_race(self):
        self.assertEqual(sorted(race(a) for a in self.assets), sorted(RACES * 3))

    def test_rigged_with_an_idle_and_two_ways_of_moving_within_budget(self):
        for a in self.assets:
            with self.subTest(a["id"]):
                moving = {"Walk", "Run"} if race(a) in WALKERS else {"Hover", "Dash"}
                self.assertTrue(a["rigged"])
                self.assertLessEqual(moving | {"Idle"}, set(a["clips"]))
                self.assertTrue(TRIANGLES[0] <= a["triangles"] <= TRIANGLES[1], a["triangles"])

    def test_the_insectoid_keeps_the_first_ones_bones_and_clips(self):
        self.assertLessEqual(OLD_BONES, set(self.models["GA_Insectoid_01"].names))
        self.assertLessEqual({"Idle", "Walk", "Run", "Carry"}, set(self.models["GA_Insectoid_01"].clips))

    def test_every_silhouette_is_its_own(self):
        shapes = {name: [silhouette(glbrig.Posed(m, m.pose()), axis) for axis in (2, 0)] for name, m in self.models.items()}
        for a, b in combinations(shapes, 2):
            with self.subTest(a=a, b=b):
                overlap = [len(x & y) / len(x | y) for x, y in zip(shapes[a], shapes[b])]
                self.assertLess(min(overlap), ALIKE)

    def test_no_part_of_a_walker_comes_loose(self):
        for a in self.assets:
            if race(a) not in WALKERS:
                continue
            model, seen = self.models[a["id"]], {}
            poses = [(None, 0)] + [(c, k) for c in model.clips for k in range(0, model.keys(c), max(1, model.keys(c) // SAMPLES))]
            for clip, key in poses:
                with self.subTest(a["id"], clip=clip, key=key):
                    posed = glbrig.Posed(model, model.pose(clip, key))
                    self.assertEqual([(model.names[model.parts[i].bone], i) for i in glbrig.loose(posed, seen)], [])

    def test_nothing_sinks_below_the_floor(self):
        for a in self.assets:
            model, least = self.models[a["id"]], -FLOOR if race(a) in WALKERS else HOVERS
            for clip in model.clips:
                with self.subTest(a["id"], clip=clip):
                    self.assertGreater(min(model.lowest(model.pose(clip, k)) for k in moments(model, clip)), least)

    def test_planted_feet_move_back_at_one_speed_and_never_sideways(self):
        for a in self.assets:
            if race(a) not in WALKERS:
                continue
            model = self.models[a["id"]]
            for clip in ("Walk", "Run"):
                steps = planted_steps(model, feet_of(model, race(a)), clip)
                with self.subTest(a["id"], clip=clip):
                    forward = sorted(s[0] for s in steps)
                    middle, quarter = forward[len(forward) // 2], len(forward) // 4
                    self.assertLess(middle, 0.0)
                    self.assertLess(forward[-quarter] - forward[quarter], 0.3 * -middle)
                    self.assertLess(sorted(s[1] for s in steps)[len(steps) * 9 // 10], 0.004)

    def test_every_swinging_foot_clears_the_floor(self):
        for a in self.assets:
            if race(a) not in WALKERS:
                continue
            model = self.models[a["id"]]
            for clip in ("Walk", "Run"):
                posed = [model.pose(clip, k) for k in range(model.keys(clip))]
                for foot in feet_of(model, race(a)):
                    parts = [p for p in model.parts if p.bone == foot]
                    highest = max(min(glbrig.apply(pose[foot], q)[1] for p in parts for q in p.points) for pose in posed)
                    with self.subTest(a["id"], clip=clip, foot=model.names[foot]):
                        self.assertGreater(highest, CLEARS)

    def test_clean_meshes(self):
        for a in self.assets:
            tris = triangles(MODELS / f"{a['id']}.glb")
            with self.subTest(a["id"]):
                self.assertEqual(sum(shape(*(q for q in t[1]))[0] < FLAT for t in tris), 0, "triangles without area")
                self.assertEqual(flicker(tris), [], "two colours in one plane")

    def test_a_walk_and_a_run_stride_out_and_differ(self):
        for a in self.assets:
            if race(a) not in WALKERS:
                continue
            model = self.models[a["id"]]
            feet, length = feet_of(model, race(a)), size(model)
            walk, run = travel(model, feet, "Walk"), travel(model, feet, "Run")
            with self.subTest(a["id"]):
                self.assertGreater(walk, STRIDE * length)
                self.assertGreater(run, FASTER * walk)
                self.assertLess(model.keys("Run"), model.keys("Walk"))

    def test_a_hover_and_a_dash_stir_the_parts_and_differ(self):
        phases = [k / 12 for k in range(12)]
        for a in self.assets:
            if race(a) in WALKERS:
                continue
            model = self.models[a["id"]]
            length, seen = size(model), {}
            for clip in ("Hover", "Dash"):
                seen[clip] = against_the_rest(model, clip, phases)
                with self.subTest(a["id"], clip=clip):
                    self.assertGreater(max(math.dist(a_, b_) for frame in seen[clip] for a_, b_ in zip(frame, seen[clip][0])), STIR * length)
            with self.subTest(a["id"]):
                apart = [math.dist(a_, b_) for one, two in zip(seen["Hover"], seen["Dash"]) for a_, b_ in zip(one, two)]
                self.assertGreater(sum(apart) / len(apart), DIFFERS * length)

    def test_signal_rings_never_touch_each_other(self):
        for name, model in self.models.items():
            rings = [i for i, p in enumerate(model.parts) if model.names[p.bone].startswith("Ring")]
            pairs = [(i, j) for i, j in combinations(rings, 2) if model.parts[i].bone != model.parts[j].bone]
            for clip in model.clips if pairs else ():
                seen = {}
                for key in range(0, model.keys(clip), KEY_STEP * 3):
                    with self.subTest(name, clip=clip, key=key):
                        posed = glbrig.Posed(model, model.pose(clip, key))
                        self.assertEqual([(i, j) for i, j in pairs if posed.touch(i, j, seen)], [])


if __name__ == "__main__":
    unittest.main()
