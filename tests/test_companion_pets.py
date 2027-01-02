"""The rabbit and the macaw (art/scripts/companion_pets.py, docs/assets/briefs/companion-pets.md): their real size, no part adrift or under the floor in any clip,
loops that close, feet that go back with the ground while they are down, and eyes that shut when they sleep (standard library only)."""
import json
import unittest
from functools import lru_cache
from pathlib import Path

from tests import glbrig

ROOT = Path(__file__).resolve().parents[1]
RABBIT, MACAW = "GN_Rabbit_01", "GN_Macaw_01"
CLIPS = {RABBIT: {"Idle", "Walk", "Run", "Sit", "LieDown", "Sleep", "GetUp"}, MACAW: {"Idle", "Walk", "Fly", "Sit", "LieDown", "Sleep", "GetUp"}}
SIZE = {RABBIT: ((0.14, 0.17), (0.29, 0.34), (0.33, 0.40)), MACAW: ((0.11, 0.14), (0.35, 0.41), (0.42, 0.50))}           # wide, high, long
ONCE = ("LieDown", "GetUp")
TRIANGLES = 3000
SINK = 0.003                    # metres a point may be under the floor
DOWN = 0.0035                   # a foot lower than this stands on it
PACE = 0.05                     # the share by which a planted foot may miss the ground's way
SAMPLES = 12                    # poses looked at in each clip where looking at one is slow
JERK = {"Walk": 0.027, "Run": 0.055}                   # metres by which the way of a haunch may change from one key to the next (a foot stops dead as it lands)
HIDDEN = 0.5                    # the share of a hind foot that may be inside the rest of the rabbit
GAITS = json.loads((ROOT / "art" / "data" / "gaits.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def model(name):
    return glbrig.Model(ROOT / "site" / "models" / f"{name}.glb")


def sampled(m, clip):
    last = m.keys(clip) - 1
    return sorted({round(last * k / SAMPLES) for k in range(SAMPLES + 1)})


def corners(m, pose, bone=None):
    joint = m.names.index(bone) if bone else None
    return [glbrig.skinned(pose, shares, p) for part in m.parts if joint is None or part.bone == joint for shares, p in zip(part.shares, part.points)]


def steps(m, clip, foot):
    """For each pair of keys with the foot on the floor in both: how far its lowest point went back."""
    joint, out = m.names.index(foot), []
    points = [(shares, p) for part in m.parts if part.bone == joint for shares, p in zip(part.shares, part.points)]
    poses = [m.pose(clip, k) for k in range(m.keys(clip))]
    for now, then in zip(poses, poses[1:]):
        here = [glbrig.skinned(now, *q) for q in points]
        low = min(range(len(here)), key=lambda i: here[i][1])
        there = glbrig.skinned(then, *points[low])
        if here[low][1] < DOWN and there[1] < DOWN:
            out.append(here[low][2] - there[2])
    return out


def stands(m, clip, foot, start, duty):
    """How high the foot's lowest point is at each key at which it should be planted."""
    last = m.keys(clip) - 1
    return [min(p[1] for p in corners(m, m.pose(clip, k), foot)) for k in range(last) if 0.0 <= (k / last - start) % 1.0 < duty]


def inside(posed, i, point):
    hits = (glbrig.hit(point, glbrig.RAY, posed.triangle(i, f)) for f in range(len(posed.parts[i].faces)))
    return sum(1 for t in hits if t is not None and t > 0.0) % 2 == 1


class CompanionPets(unittest.TestCase):
    def test_clips_size_and_budget(self):
        for name, clips in CLIPS.items():
            with self.subTest(name):
                m = model(name)
                self.assertEqual(set(m.clips), clips)
                self.assertLessEqual(sum(len(part.faces) for part in m.parts), TRIANGLES)
                at = corners(m, m.pose("Idle", 0))
                for axis, (low, high) in enumerate(SIZE[name]):
                    extent = max(p[axis] for p in at) - min(p[axis] for p in at)
                    self.assertTrue(low <= extent <= high, (axis, extent))

    def test_nothing_goes_through_the_floor_or_comes_loose(self):
        for name, clips in CLIPS.items():
            m, seen = model(name), {}
            for clip in clips:
                slow = sampled(m, clip)
                for key in range(m.keys(clip)):
                    with self.subTest(f"{name} {clip} {key}"):
                        pose = m.pose(clip, key)
                        self.assertGreaterEqual(m.lowest(pose), -SINK)
                        if key in slow:
                            self.assertEqual(glbrig.loose(glbrig.Posed(m, pose), seen), [])

    def test_the_rabbit_hops_without_a_jerk(self):
        m = model(RABBIT)
        for clip in ("Walk", "Run"):
            keys = [corners(m, pose, "HindUpper_L") + corners(m, pose, "HindUpper_R") for pose in (m.pose(clip, k) for k in range(m.keys(clip) - 1))]
            for k, now in enumerate(keys):
                before, after = keys[k - 1], keys[(k + 1) % len(keys)]
                worst = max(sum((a - 2 * b + c) ** 2 for a, b, c in zip(*p)) for p in zip(before, now, after)) ** 0.5
                with self.subTest(f"{clip} {k}"):
                    self.assertLess(worst, JERK[clip])

    def test_hind_feet_stay_out_of_the_body(self):
        m = model(RABBIT)
        foot = m.names.index("HindFoot_L")
        for clip in ("Walk", "Run"):
            for key in range(m.keys(clip)):
                posed = glbrig.Posed(m, m.pose(clip, key))
                points = [p for i, part in enumerate(m.parts) if part.bone == foot for p in posed.points[i]]
                others = [i for i, part in enumerate(m.parts) if part.bone != foot and len(part.points) > 40]
                within = sum(any(inside(posed, i, p) for i in others) for p in points)
                with self.subTest(f"{clip} {key}"):
                    self.assertLessEqual(within / len(points), HIDDEN)

    def test_the_rabbit_sleeps_with_its_chin_down(self):
        m = model(RABBIT)
        self.assertLess(min(p[1] for p in corners(m, m.pose("Sleep", 0), "Head")), 0.025)

    def test_loops_close_and_the_rest_joins_up(self):
        for name, clips in CLIPS.items():
            m = model(name)
            pairs = [((clip, 0), (clip, m.keys(clip) - 1)) for clip in clips if clip not in ONCE]
            pairs += [(("LieDown", m.keys("LieDown") - 1), ("Sleep", 0)), (("GetUp", 0), ("Sleep", 0)), (("LieDown", 0), ("Idle", 0)), (("GetUp", m.keys("GetUp") - 1), ("Idle", 0))]
            for one, two in pairs:
                with self.subTest(f"{name} {one} {two}"):
                    for a, b in zip(corners(m, m.pose(*one)), corners(m, m.pose(*two))):
                        self.assertLess(max(abs(x - y) for x, y in zip(a, b)), 0.0015)

    def test_planted_feet_go_with_the_ground(self):
        for name, clip, feet in ((RABBIT, "Walk", ("FrontFoot_L", "HindFoot_L", "HindFoot_R")), (RABBIT, "Run", ("HindFoot_L",)), (MACAW, "Walk", ("LegFoot_L", "LegFoot_R"))):
            m = model(name)
            way = GAITS[name][clip]["speed"] * GAITS[name][clip]["seconds"] / (m.keys(clip) - 1)
            for foot in feet:
                with self.subTest(f"{name} {clip} {foot}"):
                    went = steps(m, clip, foot)
                    self.assertGreaterEqual(len(went), 2)
                    self.assertLess(abs(sorted(went)[len(went) // 2] / way - 1.0), PACE)             # the middle one: the first and the last key lift or land

    def test_feet_reach_the_floor_while_they_should_stand(self):
        m = model(RABBIT)
        for clip, side, start, duty in (("Walk", "L", 0.75, 0.28), ("Walk", "R", 0.69, 0.28), ("Run", "L", 0.69, 0.10), ("Run", "R", 0.63, 0.10)):
            with self.subTest(f"{clip} {side}"):
                self.assertLess(max(stands(m, clip, f"FrontFoot_{side}", start, duty)), 0.006)

    def test_head_and_wings_are_joined_deep_enough(self):
        """Parts that only graze each other look apart: count the corners of one that are inside the other."""
        for name, bone, least in ((RABBIT, "Head", 6), (MACAW, "Wing1_L", 4)):
            m = model(name)
            posed = glbrig.Posed(m, m.pose("Idle", 0))
            hips = m.names.index("Hips")
            trunk = next(i for i, part in enumerate(m.parts) if any(bone == hips for shares in part.shares for bone, _ in shares) and len(part.points) > 60)
            deep = sum(inside(posed, trunk, p) for i, part in enumerate(m.parts) if i != trunk and any(j == m.names.index(bone) for shares in part.shares for j, _ in shares) for p in posed.points[i])
            if name == RABBIT:                                                          # and the neck's end in the skull
                skull = max((i for i, part in enumerate(m.parts) if part.bone == m.names.index(bone)), key=lambda i: len(m.parts[i].points))
                deep += sum(inside(posed, skull, p) for p in posed.points[trunk])
            self.assertGreaterEqual(deep, least, name)

    def test_the_macaw_flies_at_its_owners_shoulder(self):
        m = model(MACAW)
        for key in sampled(m, "Fly"):
            self.assertGreater(m.lowest(m.pose("Fly", key)), 0.75)

    def test_eyes_shut_in_sleep_only(self):
        for name in CLIPS:
            m = model(name)

            def shown(clip, m=m):                                     # how many of the left lid's corners are outside the head
                posed = glbrig.Posed(m, m.pose(clip, 0))
                head, lid = (m.names.index(bone) for bone in ("Head", "Lid_L"))
                skull = [i for i, part in enumerate(m.parts) if part.bone == head]
                return sum(not any(inside(posed, k, p) for k in skull) for i, part in enumerate(m.parts) if part.bone == lid for p in posed.points[i])

            with self.subTest(name):
                self.assertEqual(shown("Idle"), 0)
                self.assertGreater(shown("Sleep"), 20)


if __name__ == "__main__":
    unittest.main()
