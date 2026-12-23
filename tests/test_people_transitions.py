"""The people's one-shots, SitDown and StandUp: they start and end on the first key of the loops they join, the root stays, a planted foot lies still on
the floor, and nothing sinks further into a chair's seat than sitting does.

Reads the people of site/models/, or the GLBs in the folder LOWPOLY_PEOPLE_GLB names (a trial build). Skipped while none has the clips."""

import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import PEOPLE, ROOT, Skinned  # noqa: E402
from test_people_feet import foot_faults  # noqa: E402

FOLDER = os.environ.get("LOWPOLY_PEOPLE_GLB")
JOINS = {"SitDown": ("Idle", "Sit"), "StandUp": ("Sit", "Idle")}
RATE = 60
# the school chair of the library, its middle at the person's root: the seat's top and bottom, half its width, its back and front edge (+z is ahead)
SEAT = {"top": .444, "bottom": .38, "half": .21, "back": -.18, "front": .224}
ON_SEAT = {"SitDown": (.68, 1.4), "StandUp": (0.0, .92)}      # seconds the feet are clear of where the chair's front is
DEEPER = .012                                                  # metres further into the seat than Sit itself goes


def files():
    found = sorted(Path(FOLDER).glob("GP_*.glb")) if FOLDER else [ROOT / "site" / a["glb"] for a in PEOPLE]
    return [path for path in found if set(JOINS) <= set(glbrig.Model(path).clips)]


def gap(a, b):
    """The furthest any joint's matrix differs between two poses."""
    return max(abs(x - y) for m, n in zip(a, b) for row, other in zip(m, n) for x, y in zip(row, other))


def seat_low(model, matrices):
    """The lowest the trunk, thighs and arms come over the seat (its top where nothing is there)."""
    low = SEAT["top"]
    for i, bone in enumerate(model.lead):
        if bone.startswith(("foot", "ball", "calf")):
            continue
        x, y, z = model.moved(matrices, i)
        if abs(x) < SEAT["half"] and SEAT["back"] < z < SEAT["front"]:
            low = min(low, y)
    return low


class PeopleTransitions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = {path.stem: Skinned(path) for path in files()}
        if not cls.models:
            raise unittest.SkipTest("no person has SitDown and StandUp yet (set LOWPOLY_PEOPLE_GLB to a trial build)")

    def test_the_ends_are_the_loops_first_keys(self):
        for name, model in self.models.items():
            for clip, (start, end) in JOINS.items():
                with self.subTest(name, clip=clip):
                    self.assertLess(gap(model.pose(clip, 0), model.pose(start, 0)), .001, f"does not start as {start} does")
                    self.assertLess(gap(model.pose(clip, model.model.keys(clip) - 1), model.pose(end, 0)), .001, f"does not end as {end} begins")
                    self.assertTrue(1.0 <= (model.model.keys(clip) - 1) / RATE <= 1.4 + 1e-6)

    def test_the_root_does_not_move(self):
        for name, model in self.models.items():
            root = model.model.names.index("root")
            for clip in JOINS:
                first = model.pose(clip, 0)[root]
                for key in range(model.model.keys(clip)):
                    self.assertLess(gap([first], [model.pose(clip, key)[root]]), 1e-4, f"{name} {clip} {key}")

    def test_planted_feet_stay_on_the_floor_and_still(self):
        for name, model in self.models.items():
            for clip in JOINS:
                with self.subTest(name, clip=clip):
                    sunk, lifted, slid = foot_faults(model, clip)
                    self.assertGreaterEqual(sunk, -.002, "a foot goes through the floor")
                    self.assertLessEqual(lifted, .002, "both feet leave the floor")
                    self.assertLessEqual(slid, .005, "a planted foot slides")

    def test_nothing_sinks_further_into_the_seat_than_sitting_does(self):
        for name, model in self.models.items():
            sitting = seat_low(model, model.pose("Sit", 0))
            for clip, (begin, finish) in ON_SEAT.items():
                with self.subTest(name, clip=clip):
                    lows = [seat_low(model, model.pose(clip, key)) for key in range(round(begin * RATE), round(finish * RATE) + 1)]
                    self.assertGreaterEqual(min(lows), sitting - DEEPER)


if __name__ == "__main__":
    unittest.main()
