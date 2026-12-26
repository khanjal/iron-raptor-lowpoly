"""The rest of test_people_cloth.py's long garments, the coats and jackets: a module of their own so that the runner walks both halves at once."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_people_cloth as cloth  # noqa: E402
from peoplerig import ROOT, Skinned, people, surfaces  # noqa: E402

# who wears trousers: every top of theirs, in every outfit, has to stay over the seat it covers at rest
TROUSERED = ("GP_Farmer_01#0", "GP_Farmer_01#1", "GP_FarmerKid_01#0", "GP_FarmerKid_01#1", "GP_Sheriff_01#0", "GP_Deputy_01#0", "GP_FbiAgent_01#0",
             "GP_FbiAgentF_01#0", "GP_Mib_01#0", "GP_Worker_01#0", "GP_Grandparent_01#0")
LEG_BONES = cloth.LEG_BONES
# those whose top is tucked in and ends under the belt: no place of the seat is theirs to cover
TUCKED = ("GP_Farmer_01#0", "GP_Sheriff_01#0", "GP_Deputy_01#0", "GP_Worker_01#0")
ARMS = ("upperarm", "lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky")
WEIGHTS = [(a / 6, b / 6, 1 - (a + b) / 6) for a in range(1, 5) for b in range(1, 6 - a)]     # ten places within a triangle
MARGIN = .005              # a place this near a hem is not held to: a hem rides up a little


def trousers(model):
    """The faces of the trousers: the surfaces that reach from the hips down both legs to the ankles."""
    place = [tuple(round(c, 5) for c in p) for p in model.points]
    worn = set()
    for found in surfaces(model, place.__getitem__):
        if {"pelvis", "thigh_l", "thigh_r"} <= {model.lead[i] for i in found} and min(model.points[i][1] for i in found) < .3 * model.at("Head")[1]:
            worn |= found
    return [f for f in model.faces if f[0] in worn]


def blend(points, face, weights):
    return tuple(sum(w * points[i][k] for i, w in zip(face, weights)) for k in range(3))


def behind(cover, start, back, past=0.0):
    """Whether a line backwards from the place meets the cover further off than `past`; started a millimetre aside: a line along a seam meets neither
    face of it."""
    start = (start[0] + .0011, start[1] + .0007, start[2])
    return any(t > past for t in cover.met(start, back, tuple(p + d for p, d in zip(start, back)), False))


def seat_places(model):
    """(the faces over the trousers, [(face, weights)]: the places on the back of the hips that are covered by a top at rest). A shirt tucked in ends under the belt: where the trousers themselves are outermost nothing is held."""
    under = trousers(model)
    corners = {i for f in under for i in f}
    over = [f for f in model.faces if f[0] not in corners and not model.lead[f[0]].startswith(ARMS)]
    cover = cloth.Cloth([[model.points[i] for i in f] for f in over])
    own = cloth.Cloth([[model.points[i] for i in f] for f in under])
    out = []
    for face in under:
        if any(model.lead[i].startswith(LEG_BONES) for i in face):
            continue
        for weights in WEIGHTS:
            p = blend(model.points, face, weights)
            if p[2] < -.05 and behind(cover, p, (0, 0, -1)) and behind(cover, (p[0], p[1] - MARGIN, p[2]), (0, 0, -1)) and not behind(own, p, (0, 0, -1), .002):
                out.append((face, weights))
    return over, out


def bare(model, over, places, matrices):
    """How many of the places have nothing behind them, behind being as the hips have turned."""
    pelvis = matrices[model.model.names.index("pelvis")]
    back = tuple(-pelvis[row][2] for row in range(3))
    points = model.skinned(matrices)
    cover = cloth.Cloth([[points[i] for i in f] for f in over])
    return sum(1 for face, weights in places if not behind(cover, blend(points, face, weights), back))


class PeopleSeats(unittest.TestCase):
    def test_a_top_lies_over_the_seat_in_a_crouch(self):
        worn = dict(people())
        for person in TROUSERED:
            model = worn[person]
            over, places = seat_places(model)
            self.assertEqual(len(places) > 5, person not in TUCKED, f"{person}: {len(places)} places")
            for clip in ("Crouch", "CrouchWalk", "CrouchCarry"):
                with self.subTest(person, clip=clip):
                    keys = model.model.keys(clip)
                    self.assertEqual(max(bare(model, over, places, model.pose(clip, k)) for k in range(0, keys, max(1, keys // 8))), 0)


class PeopleWithout(unittest.TestCase):
    def test_the_one_without_a_long_garment_wears_nothing_over_the_legs(self):
        """The eight Nordic variants are all listed: seven with their long garment, and the Pilot, whose flight suit is one piece to the boots."""
        listed = {name.split("#")[0] for name in cloth.LONG} | {cloth.NO_GARMENT}
        self.assertEqual({f"GP_Nordic_0{n}" for n in range(2, 10)} - listed, set())
        model = Skinned(ROOT / "site" / "models" / f"{cloth.NO_GARMENT}.glb")
        place = [tuple(round(c, 5) for c in p) for p in model.points]
        hanging = [found for found in surfaces(model, place.__getitem__) if all(model.lead[i].startswith(("pelvis", "thigh")) for i in found)
                   and min(model.points[i][1] for i in found) < .4 * model.at("Head")[1]]
        self.assertEqual(hanging, [])


class PeopleCoats(cloth.PeopleCloth):
    NAMES = tuple(cloth.LONG)[len(cloth.PeopleCloth.NAMES)::2]          # the others are in test_people_cloth_coats_rest.py


if __name__ == "__main__":
    unittest.main()
