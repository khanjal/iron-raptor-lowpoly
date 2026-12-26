"""A tail passes through no hind leg, and no foot dips into the floor, in any frame of any clip."""
import functools
import unittest

from tests.fastskin import Skinning
from tests.test_paw_slide import Skin, _crossed, path_of

FARM = ("Sheep", "Cow", "Horse", "Pig", "Goat")
WILD = ("DeerBuck", "DeerDoe", "DeerFawn", "Bear", "Raccoon", "Opossum", "Skunk", "Hamster")
CATS = ("CatBlack", "CatCalico", "CatGrey", "CatKitten", "CatOrange", "CatSiamese", "CatTabby", "CatTuxedo")
DOGS = ("DogBeagle", "DogBulldog", "DogCollie", "DogCollieMerle", "DogCollieBrindle", "DogDachshund", "DogHusky", "DogRetriever", "DogShepherd", "DogStray", "Fox")


class Animal:
    """One animal's GLB, read once, and the joint matrices of every key of its clips, worked out once."""

    def __init__(self, name):
        self.skin = Skin(path_of(name))
        self.points = [point for point, _joints, _weights in self.skin.vertices]
        self.shares = [tuple((j, w / sum(weights)) for j, w in zip(joints, weights) if w) for _point, joints, weights in self.skin.vertices]
        self.bones = [self.skin.bone_of(vertex) for vertex in self.skin.vertices]

    @functools.cached_property
    def poses(self):
        """{clip: the joint matrices, key by key}."""
        return {clip: [self.skin.model.pose(clip, key) for key in range(len(self.skin.times(clip)))] for clip in self.skin.model.clips}

    def skinning(self, which):
        return Skinning(self.points, self.shares, which)


@functools.lru_cache(maxsize=None)
def animal(name):
    return Animal(name)


def box(points):
    """(lowest x, y, z, highest x, y, z)."""
    xs, ys, zs = zip(*points)
    return min(xs), min(ys), min(zs), max(xs), max(ys), max(zs)


def meet(a, b):
    return a[0] <= b[3] and b[0] <= a[3] and a[1] <= b[4] and b[1] <= a[4] and a[2] <= b[5] and b[2] <= a[5]


def tail_crosses(at, tail, legs, leg_vertices):
    """Whether a face of the tail and one of a leg cross, the vertices placed at `at`."""
    around = box([at[i] for i in leg_vertices])
    reach = box([at[i] for t in tail for i in t])
    if not meet(reach, around):
        return False
    near = [leg for leg in ([at[i] for i in t] for t in legs) if meet(reach, box(leg))]
    if not near:
        return False
    close = box([p for leg in near for p in leg])
    placed = [face for face in ([at[i] for i in t] for t in tail) if meet(box(face), close)]
    return any(_crossed([face], near) for face in placed)


def tail_through_a_leg(name):
    """{clip: the frames in which the tail passes through a hind lower leg or foot}. The thigh's top is left out: the tail's root lies between the two."""
    one = animal(name)
    part = lambda starts: [t for t in one.skin.triangles if all(one.bones[i].startswith(starts) for i in t)]
    tail, legs = part("Tail"), part(("HindLower", "HindFoot"))
    leg_vertices = sorted({i for t in legs for i in t})
    skinning = one.skinning(sorted({i for t in tail + legs for i in t}))
    out = {}
    for clip, poses in one.poses.items():
        for key, pose in enumerate(poses):
            if tail_crosses(skinning.place(pose), tail, legs, leg_vertices):
                out.setdefault(clip, []).append(key)
    return out


def lowest_feet(name):
    """{clip: the height (m) of the lowest point of any foot over its frames}."""
    one = animal(name)
    feet = one.skinning([i for i, bone in enumerate(one.bones) if "Foot_" in bone])
    return {clip: min(feet.lowest(pose) for pose in poses) for clip, poses in one.poses.items()}


class Tails(unittest.TestCase):
    def test_no_tail_passes_through_a_hind_leg(self):
        for name in (*FARM, *CATS, *DOGS, *WILD):
            with self.subTest(name):
                self.assertEqual({}, tail_through_a_leg(name))


class Hooves(unittest.TestCase):
    def test_no_foot_sinks_more_than_2_mm(self):
        for name in (*FARM, *CATS, *DOGS, *WILD):
            for clip, low in lowest_feet(name).items():
                with self.subTest(name, clip=clip):
                    self.assertGreater(low, -0.002, "a foot sinks into the floor (m)")


if __name__ == "__main__":
    unittest.main()
