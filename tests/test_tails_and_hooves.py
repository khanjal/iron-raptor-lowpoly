"""A tail passes through no hind leg, and no foot dips into the floor, in any frame of any clip."""
import unittest

from tests.test_paw_slide import Skin, _boxes_meet, _crossed, path_of

FARM = ("Sheep", "Cow", "Horse", "Pig", "Goat")
WILD = ("DeerBuck", "DeerDoe", "DeerFawn", "Bear", "Raccoon", "Opossum", "Skunk", "Hamster")
CATS = ("CatCalico", "CatKitten", "CatSiamese", "CatTabby", "CatTuxedo")
DOGS = ("DogBeagle", "DogBulldog", "DogCollie", "DogCollieMerle", "DogCollieBrindle", "DogDachshund", "DogHusky", "DogRetriever", "DogShepherd", "DogStray", "Fox")


def frames(skin, clip, used):
    """The given vertices placed, frame by frame."""
    for key in range(len(skin.times(clip))):
        pose = skin.model.pose(clip, key)
        yield key, {i: skin.place(pose, skin.vertices[i]) for i in used}


def tail_through_a_leg(name):
    """{clip: the frames in which the tail passes through a hind lower leg or foot}. The thigh's top is left out: the tail's root lies between the two."""
    skin = Skin(path_of(name))
    part = lambda starts: [t for t in skin.triangles if all(skin.bone_of(skin.vertices[i]).startswith(starts) for i in t)]
    tail, legs = part("Tail"), part(("HindLower", "HindFoot"))
    used = sorted({i for t in tail + legs for i in t})
    out = {}
    for clip in skin.model.clips:
        for key, at in frames(skin, clip, used):
            placed = [[at[i] for i in t] for t in tail]
            points = [p for t in placed for p in t]
            near = [leg for leg in ([at[i] for i in t] for t in legs) if _boxes_meet(points, leg)]
            if near and _crossed(placed, near):
                out.setdefault(clip, []).append(key)
    return out


class Tails(unittest.TestCase):
    def test_no_tail_passes_through_a_hind_leg(self):
        for name in (*FARM, *CATS, *DOGS, *WILD):
            with self.subTest(name):
                self.assertEqual({}, tail_through_a_leg(name))


class Hooves(unittest.TestCase):
    def test_no_foot_sinks_more_than_2_mm(self):
        for name in (*FARM, *CATS, *DOGS, *WILD):
            skin = Skin(path_of(name))
            feet = [i for i, v in enumerate(skin.vertices) if "Foot_" in skin.bone_of(v)]
            for clip in skin.model.clips:
                with self.subTest(name, clip=clip):
                    self.assertGreater(min(y for _, at in frames(skin, clip, feet) for _, y, _ in at.values()), -0.002, "a foot sinks into the floor (m)")


if __name__ == "__main__":
    unittest.main()
