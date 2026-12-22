"""The moving parts of the school models as they are on the site: there, hinged on an edge, above the floor closed, open and on the way,
and a wheel big enough for who runs in it. The sizes, ceilings, mounting, paints and catalog are in tests/test_school.py, which also has
the models and the mounting tables used here. GLBs and JSON only, no Blender.

A further school model adds its row to MIDDLE or FOLDS_IN_HAND where it needs one.
"""
import re
import unittest
from functools import lru_cache

from tests import test_nature as nature
from tests.glbrig import cross, dot
from tests.test_outdoor_doors import direction, load, posed
from tests.test_school import CEILING, RECESSED, SCHOOL, UNDERGROUND, WALL, bounds, short

# pivots that are meant to be inside their part: a kettle on its trunnions, a nodding head, a telescope tube, a blade on the scissors'
# screw, a board that turns over in its stand, a door bent out of true, and the leaning bus, whose hinge lines lean with it
MIDDLE = {"SL_SoupKettle_01": ("Kettle",), "SL_Locker_05": ("Door2",), "SL_Skeleton_01": ("Head",), "SL_Telescope_01": ("Tube",),
          "SL_Scissors_01": ("Blade",), "SL_Blackboard_03": ("Board",), "GV_SchoolBus_03": ("Hood", "Door1", "EmergencyDoor")}
# An A-frame sign. A leg that meets the floor at a slant, turning on a fixed hinge at its top, passes under the floor on its way upright: no
# pivot, length or limit prevents it, so it is folded after being picked up. The number is how deep, in m, that may go on the way; open and folded it stands clear.
FOLDS_IN_HAND = {"SL_WetFloorSign_01": 0.03}
ON_AN_EDGE = 0.06     # m: how far a hinge line may be from the side of its part
SWEEP_STEPS = 24      # steps a moving part is looked at over its travel, or a turn for a spinning one


@lru_cache(maxsize=None)
def loaded(aid):
    """tests.test_outdoor_doors.load, read once."""
    return load(aid)


def unit(vector):
    long = dot(vector, vector) ** 0.5
    return tuple(v / long for v in vector)


def across_the_line(axis):
    """Two unit vectors at right angles to a hinge line and to each other: the other two axes, for one that runs along x, y or z."""
    if isinstance(axis, str):
        return [tuple(float(n == k) for n in range(3)) for k in range(3) if k != "xyz".index(axis)]
    along = direction(axis)
    least = min(range(3), key=lambda k: abs(along[k]))
    first = unit(cross(along, tuple(float(n == least) for n in range(3))))
    return [first, cross(along, first)]


def on_an_edge(entry, pts):
    """Whether the hinge line is near a side of the part's box and not far outside it, seen along the line."""
    spans = []
    for way in across_the_line(entry["axis"]):
        at = dot(entry["pivot"], way)
        low, high = min(dot(p, way) for p in pts), max(dot(p, way) for p in pts)
        if not low - ON_AN_EDGE <= at <= high + ON_AN_EDGE:
            return False
        spans.append((at, low, high))
    # a thin part is near both its faces from anywhere in its middle: ask along the directions it is wide in, if it has one
    wide = [span for span in spans if span[2] - span[1] > 2 * ON_AN_EDGE] or spans
    return any(min(abs(at - low), abs(at - high)) <= ON_AN_EDGE for at, low, high in wide)


def floor_faults(parts, spec, allowed=UNDERGROUND):
    """Each moving part stays above the floor, closed, at the end of its travel and on the way, a spinning one all the way round."""
    out = []
    for name, entry in spec.items():
        spins = entry["kind"] == "spin"
        travel = {**entry, "limit": 360.0} if spins else entry
        for fraction in [k / SWEEP_STEPS for k in range(SWEEP_STEPS + 1)]:     # a leg passing upright dips between its ends
            low = min((p[2] for tri in posed(parts[name], travel, fraction) for p in tri), default=0.0)
            if low < -(allowed if 0 < fraction < 1 else UNDERGROUND):
                out.append(f"{name} at {travel['limit'] * fraction:g} reaches {low:.3f}")
                break
    return out


def hinge_faults(parts, spec, middle=()):
    """Every moving part has triangles; a hinge line lies on a side of its part, unless the part turns about its middle."""
    out = []
    for name, entry in spec.items():
        if not parts[name]:
            out.append(f"{name} has no mesh")
            continue
        if entry["kind"] != "hinge" or name in middle:
            continue
        if not on_an_edge(entry, [p for tri in parts[name] for p in tri]):
            out.append(f"{name} turns about a line that is not on its edge")
    return out


class Moving(unittest.TestCase):
    def test_no_moving_part_goes_below_the_floor(self):
        for a in SCHOOL:
            if a["interactive"] and short(a["id"]) not in WALL + CEILING + RECESSED:
                with self.subTest(a["id"]):
                    parts, _, spec = loaded(a["id"])
                    self.assertEqual(floor_faults(parts, spec, FOLDS_IN_HAND.get(a["id"], UNDERGROUND)), [])

    def test_moving_parts_are_there_and_hinged_on_an_edge(self):
        for a in SCHOOL:
            if a["interactive"]:
                with self.subTest(a["id"]):
                    parts, _, spec = loaded(a["id"])
                    self.assertEqual(hinge_faults(parts, spec, MIDDLE.get(a["id"], ())), [])
                    self.assertEqual([n for n in spec if not re.fullmatch(r"[A-Z][A-Za-z]*\d*(_[A-Z]{2}|_\d+)?", n)], [])

    def test_a_leg_that_folds_into_the_floor_is_caught(self):
        leg = [((0.0, 0.0, 1.0), (0.1, 0.0, 1.0), (0.0, 0.5, 0.0))]
        entry = {"kind": "hinge", "axis": "x", "pivot": [0.0, 0.0, 1.0], "limit": -30.0}
        self.assertEqual(len(floor_faults({"Leg": leg}, {"Leg": entry})), 1)
        self.assertEqual(floor_faults({"Leg": leg}, {"Leg": {**entry, "limit": 0.0}}), [])
        long = [((0.0, 0.5, 0.0), (0.1, 0.5, 0.0), (0.0, 0.5, 1.0))]     # clear at both ends, under the floor on the way
        self.assertEqual(len(floor_faults({"Leg": long}, {"Leg": {**entry, "limit": -60.0}})), 1)
        self.assertEqual(len(floor_faults({"Wheel": leg}, {"Wheel": {**entry, "kind": "spin"}})), 1)

    def test_a_hinge_line_off_its_part_is_caught(self):
        door = [((0.0, 0.0, 0.0), (0.5, 0.0, 0.0), (0.5, 0.0, 1.0))]
        for axis in ("z", [0.0, 0.1, 1.0]):
            entry = {"kind": "hinge", "axis": axis, "pivot": [0.0, 0.0, 0.0]}
            self.assertEqual(hinge_faults({"Door": door}, {"Door": entry}), [], axis)
            for pivot in ([-0.4, 0.0, 0.0], [0.25, 0.0, 0.0]):
                self.assertEqual(len(hinge_faults({"Door": door}, {"Door": {**entry, "pivot": pivot}})), 1, (axis, pivot))

    def test_the_hamster_fits_the_wheels(self):
        length = max(next(a for a in nature.assets("animals/") if a["id"] == "GN_Hamster_01")["size"])
        for aid in ("SL_HamsterCage_01", "SL_HamsterCage_02"):
            with self.subTest(aid):
                parts, _, _ = loaded(aid)
                box = bounds([p for tri in parts["Wheel"] for p in tri])
                self.assertGreater(box[2][1] - box[2][0], length)


if __name__ == "__main__":
    unittest.main()
