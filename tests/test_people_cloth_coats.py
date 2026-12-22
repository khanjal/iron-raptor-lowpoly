"""The rest of test_people_cloth.py's long garments, the coats and jackets: a module of their own so that the runner walks both halves at once."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_people_cloth as cloth  # noqa: E402
from peoplerig import ROOT, Skinned, surfaces  # noqa: E402

SUITS = {"GP_FbiAgent_01": "navy", "GP_FbiAgentF_01": "navy", "GP_Mib_01": "black"}


def coat_and_seat(model, swatch):
    """(the faces of the suit coat, the corners of the seat of the trousers under it): the coat is the surface of that swatch on the upper back."""
    place = [tuple(round(c, 5) for c in p) for p in model.points]
    coloured = {i for face, colour in zip(model.faces, model.swatches) if colour == swatch for i in face}
    coat = max((s for s in surfaces(model, place.__getitem__) if s & coloured and any(model.lead[i] == "spine_03" for i in s)), key=len)
    hem = min(model.points[i][1] for i in coat)
    seat = [i for i in coloured - coat if model.lead[i] == "pelvis" and hem < model.points[i][1] < 1.0 and model.points[i][2] < -.06]
    return [f for f in model.faces if f[0] in coat], seat


def bare(model, coat, seat, matrices):
    """How many corners of the seat have no coat behind them, behind being as the hips have turned."""
    pelvis = matrices[model.model.names.index("pelvis")]
    back = tuple(-pelvis[row][2] for row in range(3))
    points = {i: model.moved(matrices, i) for i in {*seat, *(i for f in coat for i in f)}}
    worn = cloth.Cloth([[points[i] for i in f] for f in coat])
    starts = [(points[i][0] + .001, *points[i][1:]) for i in seat]          # a millimetre aside: a line along a seam meets neither face of it
    return sum(1 for s in starts if not any(t > 0 for t in worn.met(s, back, tuple(p + d for p, d in zip(s, back)), False)))


class PeopleSeats(unittest.TestCase):
    def test_a_long_coat_lies_over_the_seat_in_a_crouch(self):
        for person, swatch in SUITS.items():
            model = Skinned(ROOT / "site" / "models" / f"{person}.glb")
            coat, seat = coat_and_seat(model, swatch)
            self.assertTrue(seat, person)
            for clip in ("Crouch", "CrouchWalk", "CrouchCarry"):
                with self.subTest(person, clip=clip):
                    keys = model.model.keys(clip)
                    self.assertEqual(max(bare(model, coat, seat, model.pose(clip, k)) for k in range(0, keys, max(1, keys // 8))), 0)


class PeopleCoats(cloth.PeopleCloth):
    NAMES = tuple(cloth.LONG)[len(cloth.PeopleCloth.NAMES):]


if __name__ == "__main__":
    unittest.main()
