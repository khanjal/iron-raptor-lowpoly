"""What test_people_hair.py holds long hair to, at every key of LieDown, Sleep and GetUp, for the Nordics that lie down; and that its measure of hair in the
body finds hair that is put there, and not a spot outside from which a line goes in by the open end of a sleeve."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shapekeys  # noqa: E402
import test_people_hair as hair  # noqa: E402

CLIPS = ("LieDown", "Sleep", "GetUp")


def worn(person):
    """(the model, its hair's pieces, the body's faces, its shapes)."""
    model, pieces = hair.hair_of(next(a for a in hair.PEOPLE if a["id"] == person))
    model.mesh_number = 0
    return model, pieces, hair.body_of(model, pieces), shapekeys.Shaped(model)


class Hair:
    """One person's hair and everything it is held to at a key."""

    def __init__(self, person):
        self.model, self.pieces, self.body, self.shaped = worn(person)
        self.together = hair.joined(self.model.points, self.pieces)
        self.limits = [hair.DEEP_BACK if hair.under_side(self.model, piece) else hair.DEEP for piece in self.pieces]
        self.lies = []
        for people, faces, limit in ((hair.DOWN_THE_BACK, hair.under_side, hair.GAP), (hair.DOWN_THE_CHEST, hair.on_chest, hair.ON_CHEST)):
            if person in people:
                self.lies.append((faces.__name__, [f for piece in self.pieces for f in faces(self.model, piece)], limit))

    def faults(self, clip, key):
        """[what is wrong, and by how much] at a key."""
        points, out = self.shaped.place(clip, key), []
        solid = hair.Solid(points, self.body)
        spots = [hair.spots(points, piece) for piece in self.pieces]
        for n, (mine, limit) in enumerate(zip(spots, self.limits)):
            deep = solid.depth(mine, limit)
            if deep > limit:
                out.append((f"piece {n} in the body", round(deep, 4)))
        out += [("apart", i, j) for i, j in self.together if not hair.near(points, self.pieces[i], self.pieces[j], hair.PARTED, (spots[i], spots[j]))]
        grown = hair.grown(self.model.points, points, self.pieces)
        if grown > hair.GROWN:
            out.append(("grown", round(grown, 4)))
        for name, faces, limit in self.lies:
            off = hair.standing_off(points, faces, self.body)
            if off > limit:
                out.append((name, "stands off", round(off, 4)))
        return out


class HairInBed(unittest.TestCase):
    WHO = ("GP_Nordic_01",)          # the others are in test_people_hair_beds_rest.py, _third, _fourth and _last
    FIRST, STEP = 0, 1               # which of the keys: every one, or a share where another module has the rest

    def test_long_hair_at_every_key(self):
        for person in self.WHO:
            worn_ = Hair(person)
            for clip in CLIPS:
                with self.subTest(person, clip=clip):
                    found = {key: wrong for key in range(self.FIRST, worn_.model.model.keys(clip), self.STEP) if (wrong := worn_.faults(clip, key))}
                    self.assertEqual(found, {})


class Measure(unittest.TestCase):
    """GP_Nordic_01 in GetUp at key 22: lines from a lock beside the trunk go in at the open elbows."""

    @classmethod
    def setUpClass(cls):
        cls.model, cls.pieces, cls.body, shaped = worn("GP_Nordic_01")
        cls.points = shaped.place("GetUp", 22)
        cls.solid = hair.Solid(cls.points, cls.body)
        cls.spots = [p for piece in cls.pieces for p in hair.spots(cls.points, piece)]

    def test_an_open_sleeve_does_not_count(self):
        fooled = [p for p in self.spots if all(self.solid.odd(p)) and self.solid.around(p) < .5]
        self.assertTrue(fooled, "no spot has an odd number of faces on both sides and is outside: another key shows it now")
        self.assertEqual(self.solid.depth(fooled), 0.0)

    def test_hair_put_into_the_body_is_found(self):
        """Every lock moved so that one end is on the middle of the trunk, a shoulder or an upper arm is found in it."""
        for bone, child in (("spine_01", "spine_03"), ("spine_03", "neck_01"), ("upperarm_l", "lowerarm_l"), ("upperarm_r", "lowerarm_r")):
            place = self.model.model.names.index
            matrices = self.model.pose("GetUp", 22)
            start, end = (hair.glbrig.apply(matrices[place(b)], self.model.at(b)) for b in (bone, child))
            middle = tuple((a + b) / 2 for a, b in zip(start, end))
            for n, piece in enumerate(self.pieces):
                tip = self.points[piece[0][0]]
                put = [tuple(c - t + m for c, t, m in zip(p, tip, middle)) for p in hair.spots(self.points, piece)]
                with self.subTest(bone=bone, piece=n):
                    self.assertGreater(self.solid.depth(put), .02)


if __name__ == "__main__":
    unittest.main()
