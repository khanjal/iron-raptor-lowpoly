"""The feet of the four-legged animals: planted paws stay where they landed and lie flat, swinging ones clear the floor, and no foot passes through another.
Measured on the site's GLBs (no Blender).

A paw is the sole of one foot bone: its lowest vertices at rest, skinned at every frame of the clip. It is planted during the stance part of its
leg's cycle (the offsets and stance shares quadruped_walk.py or clips_dogs.py builds the gait with, not a guess from its height). While planted, a paw should move back
along Z at exactly the body's speed (the mean over the four feet), not move sideways (X) and stay on the floor (Y = 0).

    python -m tests.test_paw_slide [ID ...]     prints the numbers for every four-legged animal
"""
import itertools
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
# a dog's own gallop (clips_dogs.py) and the dogs that have it
OWN_GAITS = ("GN_DogRetriever_faceted_01.glb",)
DOG_RUN = ({"HindFoot_L": 0.0, "HindFoot_R": 0.10, "FrontFoot_R": 0.40, "FrontFoot_L": 0.50}, {"Front": 0.20, "Hind": 0.20})
DOG_ROLLS = 0.6                                                     # share of a dog's stance the sole lies flat; then the heel comes up and the toes leave last
# another gallop (clip_gallop.py) with other footfalls; tests/test_wild_clips.py measures it
OTHER_GALLOPS = {"Bear": ("Run",)}
LARGE = ("DogCollie", "DogCollieMerle", "DogCollieBrindle", "DogHusky", "DogRetriever", "DogShepherd", "DogStray", "Sheep", "Cow", "Horse", "Pig", "Goat", "DeerBuck", "DeerDoe", "DeerFawn", "Bear")
SMALL = ("DogBeagle", "DogBulldog", "DogDachshund", "Fox", "Raccoon", "Opossum", "Skunk", "Hamster")
CATS = ("CatCalico", "CatKitten", "CatSiamese", "CatTabby", "CatTuxedo")
HELD = {**{n: 1.0 for n in LARGE}, **{n: 0.5 for n in SMALL}, **{n: 0.2 for n in CATS}}     # cm a planted paw may drift in X or Z
BELOW = {**HELD, **{n: 0.1 for n in CATS}}                          # and dip under the floor
CLEAR = {"Front": 6.0, "Hind": 2.0}                                 # per cent of the leg's length a swinging paw rises clear of the floor, at least
EVERY = (*LARGE, *SMALL, *CATS)


def path_of(animal):
    return MODELS / ("GN_Hamster_01.glb" if animal == "Hamster" else f"GN_{animal}_faceted_01.glb")


def footfalls(path, clip):
    """(when each foot lands, the share it stays down) of an animal's clip."""
    return DOG_RUN if clip == "Run" and path.name in OWN_GAITS else GAITS[clip]


def flat_for(path):
    """The share of its stance an animal's sole lies flat on the floor."""
    return DOG_ROLLS if path.name in OWN_GAITS else 1.0


class Skin:
    """The vertices of one GLB with all their bone weights, and its clips sampled at their keys."""

    def __init__(self, path):
        self.model = glbrig.Model(path)
        doc, binary = self.model.doc, self.model.binary
        self.vertices, self.triangles = [], []
        for mesh in doc["meshes"]:
            for prim in mesh["primitives"]:
                at = prim["attributes"]
                first = len(self.vertices)
                corners = [first + i[0] for i in glbrig.accessor(doc, binary, prim["indices"])]
                self.triangles += [corners[i:i + 3] for i in range(0, len(corners), 3)]
                sets = [glbrig.accessor(doc, binary, at[a]) for a in ("POSITION", "JOINTS_0", "WEIGHTS_0")]
                self.vertices += list(zip(*sets))

    def bone_of(self, vertex):
        """The name of the bone the vertex follows most."""
        return self.model.names[vertex[1][max(range(4), key=vertex[2].__getitem__)]]

    def paw(self, bone):
        """The vertices that follow `bone` most."""
        return [v for v in self.vertices if self.bone_of(v) == bone]

    def height(self, bone):
        """How high the bone's joint stands at rest (m)."""
        ib = glbrig.accessor(self.model.doc, self.model.binary, self.model.doc["skins"][0]["inverseBindMatrices"])[self.model.names.index(bone)]
        (a, d, g), (b, e, h), (c, f, i) = ib[0:3], ib[4:7], ib[8:11]
        det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
        row = ((f * g - d * i) / det, (a * i - c * g) / det, (c * d - a * f) / det)
        return -sum(r * t for r, t in zip(row, ib[12:15]))

    def sole(self, bone):
        """The lowest vertices (within 6 mm) of those that follow `bone` most."""
        mine = self.paw(bone)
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
    offsets, stance = footfalls(path, clip)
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


def swing_and_stance(path, clip):
    """{foot: (clearance, % of the leg's length, lowest cm of any paw vertex while planted, most cm a sole vertex leaves its rest height while the sole is to lie flat)}.
    The clearance is the highest the lowest point of the whole paw gets during its swing."""
    skin = Skin(path)
    offsets, stance = footfalls(path, clip)
    times = skin.times(clip)
    start, stride = times[0], times[-1] - times[0]
    leg = skin.height("FrontUpper_L")
    poses = [skin.model.pose(clip, i) for i in range(len(times) - 1)]
    out = {}
    for foot, offset in offsets.items():
        paw, sole = skin.paw(foot), skin.sole(foot)
        clear, low, tilt = 0.0, 0.0, 0.0
        for i, pose in enumerate(poses):
            phase = ((times[i] - start) / stride - offset + 1e-4) % 1.0 - 1e-4
            lowest = min(skin.place(pose, v)[1] for v in paw)
            share = stance["Front" if foot.startswith("Front") else "Hind"]
            if phase < share - 1e-4:
                low = min(low, lowest)
                if phase <= share * flat_for(path):
                    tilt = max(tilt, max(abs(skin.place(pose, v)[1] - v[0][1]) for v in sole))
            else:
                clear = max(clear, lowest)
        out[foot] = (clear / leg * 100, low * 100, tilt * 100)
    return out


def _leg_triangles(skin):
    """{(Front or Hind, side): the triangles of its lower leg and foot}."""
    legs = {}
    for corners in skin.triangles:
        bones = [skin.bone_of(skin.vertices[i]) for i in corners]
        names = {(b[:-6] if "Foot_" in b else b[:-7], b[-1]) for b in bones if "Foot_" in b or "Lower_" in b}
        if len(names) == 1 and all("Foot_" in b or "Lower_" in b for b in bones):
            legs.setdefault(names.pop(), []).append(corners)
    return legs


def _boxes_meet(first, second):
    return all(min(p[k] for p in first) <= max(p[k] for p in second) and min(p[k] for p in second) <= max(p[k] for p in first) for k in range(3))


def crossings(path, clip):
    """The most triangle pairs, over the frames of the clip, in which the lower leg or foot of one leg runs through that of another; and the frame."""
    skin = Skin(path)
    legs = _leg_triangles(skin)
    used = sorted({i for tris in legs.values() for t in tris for i in t})
    most, when = 0, 0
    for frame in range(len(skin.times(clip)) - 1):
        pose = skin.model.pose(clip, frame)
        at = {i: skin.place(pose, skin.vertices[i]) for i in used}
        placed = [[[at[i] for i in t] for t in legs[name]] for name in sorted(legs)]
        count = sum(_crossed(a, b) for a, b in itertools.combinations(placed, 2) if _boxes_meet([p for t in a for p in t], [p for t in b for p in t]))
        if count > most:
            most, when = count, frame
    return most, when


def _crossed(first, second):
    """How many pairs of triangles from the two lists cross: an edge of one passes through the other."""
    def bounds(t):
        return [(min(c), max(c)) for c in zip(*t)]

    def pierces(a, b):
        for i in range(3):
            along = glbrig.sub(a[(i + 1) % 3], a[i])
            t = glbrig.hit(a[i], along, b)
            if t is not None and 0.0 < t < 1.0:
                return True
        return False

    others = [(t, bounds(t)) for t in second]
    count = 0
    for a in first:
        box = bounds(a)
        for b, other in others:
            if all(box[k][0] <= other[k][1] and other[k][0] <= box[k][1] for k in range(3)) and (pierces(a, b) or pierces(b, a)):
                count += 1
    return count


def worst(feet, kind):
    """(sideways, along, lowest, highest) over the Front or Hind feet."""
    mine = [v for f, v in feet.items() if f.startswith(kind)]
    return max(v[0] for v in mine), max(v[1] for v in mine), min(v[2] for v in mine), max(v[3] for v in mine)


def clips_of(animal):
    skin = glbrig.Model(path_of(animal))
    return [c for c in GAITS if c in skin.clips and c not in OTHER_GALLOPS.get(animal, ())]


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


class SwingingPaws(unittest.TestCase):
    def test_swinging_paws_clear_the_floor_and_planted_ones_lie_flat(self):
        for animal, limit in HELD.items():
            for clip in clips_of(animal):
                for foot, (clear, low, tilt) in swing_and_stance(path_of(animal), clip).items():
                    with self.subTest(animal=animal, clip=clip, foot=foot):
                        self.assertGreaterEqual(clear, CLEAR["Front" if foot.startswith("Front") else "Hind"], "drags its paw (% of leg)")
                        self.assertGreaterEqual(low, -BELOW[animal], "a toe sinks into the floor (cm)")
                        self.assertLessEqual(tilt, limit, "the sole is not flat (cm)")


class SeparateFeet(unittest.TestCase):
    def test_no_foot_passes_through_another(self):
        for animal in EVERY:
            for clip in clips_of(animal) if path_of(animal).exists() else []:
                if clip == "Run":                                    # a gallop's hind feet pass between and beside the front ones
                    continue
                with self.subTest(animal=animal, clip=clip):
                    count, frame = crossings(path_of(animal), clip)
                    self.assertEqual(0, count, f"legs cross at frame {frame}")


def report(names):
    for animal in names:
        for clip in clips_of(animal):
            feet, speed = measure(path_of(animal), clip)
            front, hind = worst(feet, "Front"), worst(feet, "Hind")
            print(f"{animal:13s} {clip:4s} {speed:5.2f} m/s  " + "  ".join(
                f"{k}: x {v[0]:5.2f} along {v[1]:5.2f} y {v[2]:+5.2f}..{v[3]:+5.2f}" for k, v in (("front", front), ("hind", hind))))
            paws = swing_and_stance(path_of(animal), clip)
            print(" " * 19 + "clear " + " ".join(f"{f.replace('Foot', '')} {v[0]:4.1f}%" for f, v in paws.items())
                  + f"  sunk {min(v[1] for v in paws.values()):+.2f}  tilt {max(v[2] for v in paws.values()):.2f}"
                  + ("" if clip == "Run" else f"  crossing {crossings(path_of(animal), clip)}"))


if __name__ == "__main__":
    report(sys.argv[1:] or [n for n in EVERY if path_of(n).exists()])
