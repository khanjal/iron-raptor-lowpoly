"""The camping models (art/scripts/camp_*.py, docs/assets/briefs/camping.md) as they are on the site: closed, held up, free of
flicker, their brief's size, within their triangles, hinged parts clear all the way, seats at sitting height and the tripod's pot free.

A further camping group adds its rows to SIZES, and to CEILINGS, SCATTERED, HANGING or SEATS where it needs them.
"""
import unittest

from tests import glbflicker
from tests import test_nature as nature
from tests.test_outdoor_doors import load
from tests.test_street_joints import crossings, joined, loose, shells, span, surroundings

# width, depth, height in metres from the brief's members and parts tables; None where it gives none
SIZES = {
    "CP_FireRing_01": (0.95, 0.95, 0.32), "CP_FireRing_02": (0.95, 0.95, 0.52), "CP_FireRing_03": (0.95, 0.95, 0.17),
    "CP_FireRing_04": (0.95, 0.95, 0.16), "CP_FireRing_05": (0.98, 0.98, 0.19), "CP_FireLay_01": (0.62, 0.62, 0.47),
    "CP_FireLay_02": (0.54, 0.54, 0.23), "CP_FireLay_03": (1.25, 1.25, 0.2), "CP_FireTripod_01": (0.92, 0.85, 1.4),
    "CP_FireGrate_01": (0.6, 0.38, 0.23), "CP_FirePit_01": (0.9, 0.95, 0.38), "CP_MarshmallowStick_01": (0.8, None, None),
    "CP_Stove_01": (0.16, None, 0.19), "CP_Stove_02": (0.56, None, None), "CP_GasCanister_01": (0.11, 0.11, 0.11),
    "CP_GasCanister_02": (0.075, 0.075, 0.26), "CP_CampKettle_01": (0.3, 0.2, 0.27), "CP_CampPot_01": (0.24, 0.22, 0.26),
    "CP_CampPot_02": (0.5, 0.26, 0.13), "CP_FryingPan_01": (0.3, 0.45, 0.06), "CP_FryingPan_02": (0.42, 0.23, 0.06),
    "CP_MessKit_01": (0.5, 0.27, 0.06), "CP_EnamelMug_01": (0.12, 0.085, 0.085), "CP_EnamelMug_02": (0.25, 0.19, 0.4),
    "CP_EnamelPlate_01": (0.4, 0.26, None), "CP_WaterJug_01": (0.3, 0.35, 0.4),
    "CP_LanternGas_01": (0.21, 0.2, 0.35), "CP_LanternElectric_01": (0.13, 0.125, 0.26), "CP_LanternElectric_02": (0.13, 0.125, 0.12),
    "CP_Headlamp_01": (0.17, 0.24, 0.05), "CP_Hatchet_01": (0.43, 0.14, 0.03), "CP_FoldingSaw_01": (0.47, 0.068, 0.027),
    "CP_Canteen_01": (0.19, 0.07, 0.22), "CP_Canteen_02": (0.076, 0.076, 0.28), "CP_Compass_01": (0.068, 0.13, 0.078),
    "CP_Map_01": (0.6, 0.42, None), "CP_Map_02": (0.12, 0.21, None), "CP_Binoculars_01": (0.16, 0.18, 0.07),
    "CP_TrekkingPoles_01": (1.25, 0.19, 0.07), "CP_WalkingStick_01": (1.36, 0.13, 0.06), "CP_BearCanister_01": (0.23, 0.23, 0.31),
    "CP_Clothesline_01": (2.6, None, 1.5), "CP_Carabiner_01": (0.075, 0.12, 0.014), "CP_TentPegs_01": (0.28, 0.33, 0.08),
    "CP_CampChair_01": (0.88, 0.6, 0.93), "CP_CampChair_02": (0.62, 0.67, 0.75), "CP_CampChair_03": (0.61, 0.52, 0.9),
    "CP_CampStool_01": (0.39, 0.4, 0.46), "CP_LogBench_01": (1.6, 0.54, 0.45), "CP_LogBench_02": (1.5, 0.36, 0.46),
    "CP_FoldingTable_01": (0.9, 0.6, 0.7), "CP_FoldingTable_02": (0.87, 0.6, 0.65), "CP_PicnicTable_01": (1.83, 1.52, 0.76),
}
# the most triangles: by the type's group, then the models that are many small things
GROUP_CEILINGS = {"fire": 1500, "cooking": 900, "light": 900, "gear": 900, "seating": 1200, "tables": 1200}
CEILINGS = {"CP_Clothesline_01": 1600, "CP_LanternGas_01": 1200}
SCATTERED = {"CP_EnamelPlate_01": "the cutlery lies beside the plate, not on it"}
HANGING = {"CP_Clothesline_01": "the cord, the towels and the pegs hang between the posts"}
# the height of the sitting surface at a point (x, z) of the model, and what it should be
SEATS = {
    "CP_CampChair_01": ((0.0, 0.0), 0.43, 0.48), "CP_CampChair_02": ((0.0, 0.0), 0.22, 0.28),
    "CP_CampChair_03": ((0.0, 0.0), 0.43, 0.48), "CP_CampStool_01": ((0.0, 0.0), 0.43, 0.48),
    "CP_LogBench_01": ((0.0, 0.0), 0.43, 0.48), "CP_LogBench_02": ((0.0, 0.0), 0.43, 0.48),
    "CP_PicnicTable_01": ((0.01, 0.55), 0.43, 0.48),
}
UNDER = 0.6          # m: what is higher than this above a seat is a back or an arm, not the seat


def camping():
    return nature.assets("camping/")


def size_and_count_faults(tris, size, ceiling):
    out = nature.size_faults(tris, size)
    return out + [f"{len(tris)} triangles, over {ceiling}"] if len(tris) > ceiling else out


def held_faults(tris, colours, scattered=False, hanging=False):
    """What is wrong with the shells; a model that hangs things is held together instead of standing each on the last."""
    found = nature.faults(tris, (None, None, None), False, scattered, colours)
    if not hanging:
        return found
    upright = [tuple((x, -z, y) for x, y, z in tri) for tri in tris]
    return [f for f in found if "nothing under it" not in f] + [f"nothing holds the shell at {box[0]}" for box in loose(upright, True)]


def height_at(tris, x, z):
    """The highest surface under UNDER at (x, z), glTF axes; None where there is none."""
    best = None
    for a, b, c in tris:
        area = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2])
        if abs(area) < 1e-12:
            continue
        u = ((b[2] - c[2]) * (x - c[0]) + (c[0] - b[0]) * (z - c[2])) / area
        v = ((c[2] - a[2]) * (x - c[0]) + (a[0] - c[0]) * (z - c[2])) / area
        if min(u, v, 1 - u - v) < -1e-9:
            continue
        y = u * a[1] + v * b[1] + (1 - u - v) * c[1]
        if y < UNDER and (best is None or y > best):
            best = y
    return best


def seat_faults(tris, seat):
    (x, z), low, high = seat
    got = height_at(tris, x, z)
    if got is None:
        return ["no seat"]
    return [] if low - 1e-3 <= got <= high + 1e-3 else [f"the seat is at {got:.3f}, not {low} to {high}"]


def extent(shell, axis):
    values = [p[axis] for tri in shell for p in tri]
    return min(values), max(values)


def pot_faults(tris):
    """The pot is the wide shell off the floor; it may not touch a pole, nor anything that starts above its rim."""
    found = shells(tris)
    pots = [s for s in found if 0.2 < extent(s, 1)[0] and extent(s, 1)[1] < 0.8 and extent(s, 0)[1] - extent(s, 0)[0] > 0.2]
    if not pots:
        return ["no pot clear of the floor"]
    pot = pots[0]
    others = [s for s in found if extent(s, 1)[1] - extent(s, 1)[0] > 1.0 or extent(s, 1)[0] > extent(pot, 1)[1] + 0.02]
    return [f"the pot touches the shell from {extent(s, 1)[0]:.2f} up" for s in others if joined(pot, s, (span(pot), span(s)))]


def hinge_faults(parts, body, spec):
    """The moving parts that go through something between shut and open."""
    meshes = {"": body, **parts}
    out = []
    for role in parts:
        steps = crossings(parts[role], surroundings(meshes, spec, role), spec[role])
        if steps:
            out.append(f"{role} crosses at {steps[:3]} of its travel")
    return out


def read_model(asset):
    return nature.coloured(nature.ROOT / "site" / asset["glb"])


class CampingModels(unittest.TestCase):
    def test_every_model_has_its_size(self):
        self.assertEqual(sorted(a["id"] for a in camping()), sorted(SIZES))

    def test_models_are_sound(self):
        for a in camping():
            with self.subTest(a["id"]):
                tris, colours = read_model(a)
                self.assertEqual(held_faults(tris, colours, a["id"] in SCATTERED, a["id"] in HANGING), [])
                self.assertEqual(nature.slivers(nature.welded(tris)), [])
                self.assertEqual(glbflicker.flicker(list(zip(colours, tris))), [])

    def test_sizes_and_triangles(self):
        for a in camping():
            with self.subTest(a["id"]):
                ceiling = CEILINGS.get(a["id"]) or GROUP_CEILINGS[a["type"].split("/")[1]]
                self.assertEqual(size_and_count_faults(read_model(a)[0], SIZES[a["id"]], ceiling), [])

    def test_hinged_parts_swing_clear(self):
        for a in camping():
            if a["parts"]:
                with self.subTest(a["id"]):
                    self.assertEqual(hinge_faults(*load(a["id"])), [])

    def test_seats_are_at_sitting_height(self):
        for model, seat in SEATS.items():
            with self.subTest(model):
                self.assertEqual(seat_faults(nature.coloured(nature.ROOT / "site" / "models" / f"{model}.glb")[0], seat), [])

    def test_the_pot_hangs_free(self):
        tris = nature.coloured(nature.ROOT / "site" / "models" / "CP_FireTripod_01.glb")[0]
        self.assertEqual(pot_faults(tris), [])


class TheCampingChecksFail(unittest.TestCase):
    """Each rule on an input made to break it."""

    def test_wrong_size_and_too_many_triangles(self):
        found = size_and_count_faults(nature.box((0, 0, 0), (1, 1, 1)), (2.0, 1.0, 1.0), 11)
        self.assertEqual(len(found), 2, found)

    def test_a_hanging_model_still_has_to_be_held(self):
        tris = nature.box((0, 0, 0), (0.2, 1, 0.2)) + nature.box((0.5, 0.5, 0), (0.7, 0.7, 0.2))
        found = held_faults(tris, [0] * len(tris), hanging=True)
        self.assertTrue(any("nothing holds" in f for f in found), found)

    def test_a_seat_too_low_and_none_at_all(self):
        seat = ((0.0, 0.0), 0.43, 0.48)
        self.assertTrue(seat_faults(nature.box((-0.2, 0, -0.2), (0.2, 0.3, 0.2)), seat))
        self.assertEqual(seat_faults(nature.box((1, 0, 1), (2, 0.45, 2)), seat), ["no seat"])

    def test_a_pot_against_a_pole(self):
        pot = nature.box((-0.12, 0.4, -0.12), (0.12, 0.55, 0.12))
        self.assertTrue(pot_faults(pot + nature.box((0.11, 0, -0.02), (0.15, 1.4, 0.02))))
        self.assertEqual(pot_faults(pot + nature.box((0.4, 0, -0.02), (0.44, 1.4, 0.02))), [])

    def test_a_lid_that_swings_into_a_post(self):
        lid = nature.box((0.05, -0.02, 0.1), (0.3, 0.02, 0.12))
        post = nature.box((-0.02, 0.15, 0.0), (0.02, 0.2, 0.3))
        spec = {"Lid": {"kind": "hinge", "axis": "z", "pivot": [0, 0, 0.11], "limit": 120, "rest": 0.0}}
        self.assertTrue(hinge_faults({"Lid": lid}, post, spec))


if __name__ == "__main__":
    unittest.main()
