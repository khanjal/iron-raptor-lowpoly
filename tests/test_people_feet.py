"""The people's feet in their clips: on the floor, still where planted, and a walk on a straight leg."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import people  # noqa: E402


class PeopleFeet(unittest.TestCase):
    HALF = 0                     # every other one: test_people_feet_rest.py takes the others, and the runner runs the two side by side

    @classmethod
    def setUpClass(cls):
        cls.models = dict(list(people().items())[cls.HALF::2])

    def test_a_walk_lands_and_stands_on_a_straight_leg(self):
        for name, model in self.models.items():
            for side in "lr":
                strikes, under = knees(model, side)
                self.assertTrue(strikes, f"{name} {side}")
                self.assertLess(max(*strikes, 0.0), 20.0, f"{name} {side} knee at heel strike")
                self.assertLess(under, 20.0, f"{name} {side} knee at mid-stance")

    def test_planted_feet_stay_on_the_floor_and_still(self):
        """Idle, Sit and Look (the gaits are in test_people_moves.py)."""
        for name, model in self.models.items():
            for clip in ("Idle", "Sit", "Look"):
                with self.subTest(name, clip=clip):
                    sunk, lifted, slid = foot_faults(model, clip)
                    self.assertGreaterEqual(sunk, -.002, "a foot goes through the floor")
                    if clip == "Sit" and lifted > .02:
                        continue                                    # short legs on a chair: the feet hang (gp_seat.py)
                    self.assertLessEqual(lifted, .002, "both feet leave the floor")
                    self.assertLessEqual(slid, .005, "a planted foot slides")


def foot_faults(model, clip):
    """(the lowest any foot point goes, the highest the lower foot's lowest point gets, how far a planted foot's contact slides), in metres."""
    feet = {side: [i for i, bone in enumerate(model.lead) if bone in (f"foot_{side}", f"ball_{side}")] for side in "lr"}
    soles = {side: min(model.points[i][1] for i in own) for side, own in feet.items()}
    keys = model.model.keys(clip)
    sunk, lifted, down = 0.0, 0.0, {side: [] for side in "lr"}
    for key in range(keys - 1):
        matrices = model.pose(clip, key)
        points = {i: model.moved(matrices, i) for own in feet.values() for i in own}
        low = {side: min(points[i][1] for i in own) - soles[side] for side, own in feet.items()}
        sunk, lifted = min(sunk, *low.values()), max(lifted, min(low.values()))
        for side in "lr":
            if low[side] < .0015:
                down[side].append((key, [(points[i][0], points[i][1] - soles[side], points[i][2]) for i in feet[side]]))
    return sunk, lifted, max(slid(run) for run in down.values())


def slid(samples):
    """How far the sole's contact with the floor moves over it, from [(key, the foot's points)] of the keys the foot is down. From one key to the next the
    contact is the point nearest the floor at both."""
    if not samples:
        return 1.0
    moves = []
    for (before, was), (after, now) in zip(samples, samples[1:]):
        if after != before + 1:
            continue
        at = min(range(len(was)), key=lambda i: max(was[i][1], now[i][1]))
        moves.append((now[at][0] - was[at][0], now[at][2] - was[at][2], after))
    worst, x, z, last = 0.0, 0.0, 0.0, None
    for side_step, along, key in moves:
        if last is None or key != last + 1:
            x, z = 0.0, 0.0
        x, z, last = x + side_step, z + along, key
        worst = max(worst, abs(x), abs(z))
    return worst


def knees(model, side):
    """The knee's bend (degrees) at each heel strike and mid-stance of a walk."""
    feet = [i for i, bone in enumerate(model.lead) if bone in (f"foot_{side}", f"ball_{side}")]
    sole = min(model.points[i][1] for i in feet)
    keys = model.model.keys("Walk") - 1
    states = []
    for key in range(keys):
        matrices = model.pose("Walk", key)
        joint = {name: glbrig.apply(matrices[model.model.names.index(f"{name}_{side}")], model.at(f"{name}_{side}")) for name in ("thigh", "calf", "foot")}
        thigh = [b - a for a, b in zip(joint["thigh"], joint["calf"])]
        shin = [b - a for a, b in zip(joint["calf"], joint["foot"])]
        cos = sum(a * b for a, b in zip(thigh, shin)) / math.hypot(*thigh) / math.hypot(*shin)
        down = model.lowest(matrices, feet) - sole < .004
        states.append((down, joint["foot"][2] - joint["thigh"][2], math.degrees(math.acos(min(1.0, cos)))))
    strikes = [bend for k, (down, ahead, bend) in enumerate(states) if down and ahead > 0 and not states[k - 1][0]]
    stance = [state for state in states if state[0]]
    under = min(stance, key=lambda state: abs(state[1]))[2]
    return strikes, under


if __name__ == "__main__":
    unittest.main()
