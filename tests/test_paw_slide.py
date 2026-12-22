"""The planted paws of the four-legged animals stay where they landed, measured on the site's GLBs (no Blender).

A paw is the sole of one foot bone: its lowest vertices at rest, skinned at every frame of the clip. It is planted during the stance part of its
leg's cycle (the offsets and stance shares quadruped_walk.py builds the gait with, not a guess from its height). While planted, a paw should move back
along Z at exactly the body's speed (the mean over the four feet), not move sideways (X) and stay on the floor (Y = 0).

    python -m tests.test_paw_slide [ID ...]     prints the numbers for every four-legged animal
"""
import sys
import unittest
from pathlib import Path

from tests import glbrig

MODELS = Path(__file__).resolve().parents[1] / "site" / "models"

# as quadruped_walk.py's GAITS: when in the cycle each foot lands, and the share of the cycle it stays down
GAITS = {
    "Walk": ({"HindFoot_L": 0.0, "FrontFoot_L": 0.25, "HindFoot_R": 0.5, "FrontFoot_R": 0.75}, {"Front": 0.6, "Hind": 0.6}),
    "Trot": ({"HindFoot_L": 0.0, "FrontFoot_R": 0.0, "HindFoot_R": 0.5, "FrontFoot_L": 0.5}, {"Front": 0.46, "Hind": 0.46}),
    "Run": ({"HindFoot_L": 0.0, "HindFoot_R": 0.08, "FrontFoot_L": 0.40, "FrontFoot_R": 0.48}, {"Front": 0.20, "Hind": 0.22}),
}
LARGE = ("DogCollie", "DogHusky", "DogRetriever", "DogShepherd", "DogStray", "Sheep", "Cow", "Horse")
SMALL = ("DogBeagle", "DogBulldog", "DogDachshund", "Fox")
CATS = ("CatCalico", "CatKitten", "CatSiamese", "CatTabby", "CatTuxedo")
OTHERS = ("Pig", "Goat", "DeerBuck", "DeerDoe", "DeerFawn", "Bear", "Raccoon", "Opossum", "Skunk")
HELD = {**{n: 1.0 for n in LARGE}, **{n: 0.5 for n in SMALL}, **{n: 0.2 for n in CATS}}     # cm a planted paw may drift in X or Z
BELOW = {**HELD, **{n: 0.1 for n in CATS}}                          # and dip under the floor


def path_of(animal):
    return MODELS / f"GN_{animal}_faceted_01.glb"


class Skin:
    """The vertices of one GLB with all their bone weights, and its clips sampled at their keys."""

    def __init__(self, path):
        self.model = glbrig.Model(path)
        doc, binary = self.model.doc, self.model.binary
        self.vertices = []
        for mesh in doc["meshes"]:
            for prim in mesh["primitives"]:
                at = prim["attributes"]
                sets = [glbrig.accessor(doc, binary, at[a]) for a in ("POSITION", "JOINTS_0", "WEIGHTS_0")]
                self.vertices += list(zip(*sets))

    def sole(self, bone):
        """The lowest vertices (within 6 mm) of those that follow `bone` most."""
        joint = self.model.names.index(bone)
        mine = [v for v in self.vertices if v[1][max(range(4), key=v[2].__getitem__)] == joint]
        floor = min(v[0][1] for v in mine)
        return [v for v in mine if v[0][1] < floor + 0.006]

    def times(self, clip):
        return max((k for k, _ in self.model.clips[clip].values()), key=len)

    def place(self, pose, vertex):
        point, joints, weights = vertex
        total = sum(weights)
        out = [0.0, 0.0, 0.0]
        for j, w in zip(joints, weights):
            if w:
                q = glbrig.apply(pose[j], point)
                for k in range(3):
                    out[k] += w / total * q[k]
        return out


def measure(path, clip):
    """{foot: (sideways cm, along cm, lowest cm, highest cm)} while planted, and the body's speed (m/s)."""
    skin = Skin(path)
    offsets, stance = GAITS[clip]
    times = skin.times(clip)
    start, stride = times[0], times[-1] - times[0]
    frames = len(times) - 1
    poses = [skin.model.pose(clip, i) for i in range(frames)]
    tracks, slopes = {}, []
    for foot, offset in offsets.items():
        sole = skin.sole(foot)
        down = []
        for i in range(frames):
            phase = ((times[i] - start) / stride - offset + 1e-4) % 1.0 - 1e-4
            share = stance["Front" if foot.startswith("Front") else "Hind"]
            if phase < share - 1e-4:
                placed = [skin.place(poses[i], v) for v in sole]
                centre = [sum(p[k] for p in placed) / len(placed) for k in range(3)]
                down.append((phase * stride, centre[0], centre[2], min(p[1] for p in placed)))
        down.sort()
        tracks[foot] = down
        n = len(down)
        mt, mz = sum(d[0] for d in down) / n, sum(d[2] for d in down) / n
        slopes.append(sum((d[0] - mt) * (d[2] - mz) for d in down) / max(1e-9, sum((d[0] - mt) ** 2 for d in down)))
    speed = sum(slopes) / len(slopes)
    out = {}
    for foot, down in tracks.items():
        xs = [d[1] for d in down]
        along = [d[2] - speed * d[0] for d in down]
        ys = [d[3] for d in down]
        out[foot] = ((max(xs) - min(xs)) * 100, (max(along) - min(along)) * 100, min(ys) * 100, max(ys) * 100)
    return out, abs(speed)


def worst(feet, kind):
    """(sideways, along, lowest, highest) over the Front or Hind feet."""
    mine = [v for f, v in feet.items() if f.startswith(kind)]
    return max(v[0] for v in mine), max(v[1] for v in mine), min(v[2] for v in mine), max(v[3] for v in mine)


def clips_of(animal):
    skin = glbrig.Model(path_of(animal))
    return [c for c in GAITS if c in skin.clips]


class PlantedPaws(unittest.TestCase):
    def test_planted_paws_stay_put(self):
        for animal, limit in HELD.items():
            for clip in clips_of(animal):
                feet, _ = measure(path_of(animal), clip)
                for foot, (side, along, low, high) in feet.items():
                    with self.subTest(animal=animal, clip=clip, foot=foot):
                        self.assertLessEqual(side, limit, "slides sideways (cm)")
                        self.assertLessEqual(along, limit, "slides along (cm)")
                        self.assertGreaterEqual(low, -BELOW[animal], "sinks into the floor (cm)")
                        self.assertLessEqual(high, limit, "stands off the floor (cm)")


def report(names):
    for animal in names:
        for clip in clips_of(animal):
            feet, speed = measure(path_of(animal), clip)
            front, hind = worst(feet, "Front"), worst(feet, "Hind")
            print(f"{animal:13s} {clip:4s} {speed:5.2f} m/s  " + "  ".join(
                f"{k}: x {v[0]:5.2f} along {v[1]:5.2f} y {v[2]:+5.2f}..{v[3]:+5.2f}" for k, v in (("front", front), ("hind", hind))))


if __name__ == "__main__":
    report(sys.argv[1:] or [n for n in (*LARGE, *SMALL, *CATS, *OTHERS) if path_of(n).exists()])
