"""The camping models (art/scripts/camp_*.py, docs/assets/briefs/camping.md) as they are on the site: closed, held up, free of
flicker, their brief's size, within their triangles, hinged parts clear all the way, seats at sitting height, the tripod's pot free, a bag fitting every tent, doorways a person walks
through, the pad taking every tent and each guy line ending at a peg.

A further camping group adds its rows to SIZES, and to CEILINGS, SCATTERED, HANGING or SEATS where it needs them.
"""
import itertools
import math
import unittest

from tests import glbflicker
from tests import test_nature as nature
from tests.test_flush_marks import triangles
from tests.test_outdoor_doors import load
from tests.test_street_joints import crossings, joined, loose, riding, shells, span, surroundings
from tools import paints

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
    "CP_SleepingBag_01": (0.42, 0.22, 0.22), "CP_SleepingBag_02": (0.7, 1.95, None), "CP_SleepingBag_03": (0.7, 1.95, None),
    "CP_SleepingBag_04": (0.84, 1.9, None), "CP_FoamMat_01": (0.56, 1.84, None), "CP_FoamMat_02": (0.56, 0.18, 0.18),
    "CP_AirMattress_01": (1.35, 1.9, 0.21), "CP_Cot_01": (0.7, 1.9, 0.42), "CP_CampPillow_01": (0.46, 0.32, 0.11),
    "CP_CampPillow_02": (0.44, 0.25, 0.17),
    "CP_FishingRod_01": (1.9, None, None), "CP_FishingRod_02": (2.6, None, None), "CP_FishingRod_03": (2.4, None, None),
    "CP_TackleBox_01": (0.44, None, None), "CP_LandingNet_01": (None, 0.4, 0.27), "CP_BaitBucket_01": (0.28, 0.28, None),
    "CP_Creel_01": (0.34, None, 0.22), "CP_RodHolder_01": (None, None, 0.62), "CP_Lures_01": (0.34, 0.22, None),
    "CP_Paddle_01": (1.45, None, None), "CP_LifeJacket_01": (0.43, 0.25, 0.5),
    # a tent's footprint takes in its guy lines, so only its height is held
    "CP_TentDome_01": (None, None, 1.3), "CP_TentDome_02": (None, None, 1.3), "CP_TentRidge_01": (None, None, 1.2),
    "CP_TentSolo_01": (None, None, 0.95), "CP_TentCabin_01": (None, None, 2.25), "CP_TentWall_01": (None, None, 2.2),
    "CP_TentCollapsed_01": (None, None, 0.85), "CP_TentTorn_01": (None, None, 1.2), "CP_Tarp_01": (None, None, 1.7),
    "CP_Tarp_02": (None, None, 1.45), "CP_ScreenHouse_01": (None, None, 2.1), "CP_Canopy_01": (3.0, 3.0, 2.6),
    "CP_Hammock_01": (None, None, 1.36), "CP_Hammock_02": (3.3, None, None),
    "CP_SitePost_01": (None, None, 1.0), "CP_SitePost_02": (0.12, 0.12, 1.0), "CP_TrailSign_01": (None, None, 1.35),
    "CP_TrailSign_02": (None, None, 1.45), "CP_TrailSign_03": (1.15, None, 0.55), "CP_InfoBoard_01": (1.7, None, 2.1),
    "CP_FoodLocker_01": (1.2, 0.76, 0.95), "CP_TentPad_01": (3.6, 3.0, None), "CP_TrailMarker_01": (0.1, 0.1, 1.1),
    "CP_WaterTap_01": (None, None, 0.9), "CP_TrailCamera_01": (None, None, 1.2),
}
# the most triangles: by the type's group, then the models that are many small things
GROUP_CEILINGS = {"fire": 1500, "cooking": 900, "light": 900, "gear": 900, "seating": 1200, "tables": 1200, "sleeping": 900, "fishing": 900, "shelter": 1600, "site": 900}
CEILINGS = {"CP_Clothesline_01": 1600, "CP_LanternGas_01": 1200, "CP_TentPad_01": 700}
SCATTERED = {"CP_EnamelPlate_01": "the cutlery lies beside the plate, not on it"}
HANGING = {"CP_Clothesline_01": "the cord, the towels and the pegs hang between the posts",
           "CP_Hammock_02": "the bed and fly hang from two rings"}
# models whose origin is not at their foot: CP_Hammock_02's is midway between the rings it hangs from
HUNG_ORIGIN = ("CP_Hammock_02",)
# the height of the sitting surface at a point (x, z) of the model, and what it should be
SEATS = {
    "CP_CampChair_01": ((0.0, 0.0), 0.43, 0.48), "CP_CampChair_02": ((0.0, 0.0), 0.22, 0.28),
    "CP_CampChair_03": ((0.0, 0.0), 0.43, 0.48), "CP_CampStool_01": ((0.0, 0.0), 0.43, 0.48),
    "CP_LogBench_01": ((0.0, 0.0), 0.43, 0.48), "CP_LogBench_02": ((0.0, 0.0), 0.43, 0.48),
    "CP_PicnicTable_01": ((0.01, 0.55), 0.43, 0.48),
}
UNDER = 0.6          # m: what is higher than this above a seat is a back or an arm, not the seat

# the pitched tents and how many laid-out bags (0.7 x 1.95, the mummy) each floor takes; a collapsed tent has no floor to lie on
BAG = (0.7, 1.95)
BEDS = {"CP_TentDome_01": 2, "CP_TentDome_02": 2, "CP_TentRidge_01": 1, "CP_TentSolo_01": 1, "CP_TentCabin_01": 2,
        "CP_TentWall_01": 1, "CP_TentTorn_01": 1}
PAD = (3.6, 3.0)
# where each doorway's wall or side is, toward +Z; a person needs DOOR[0] x DOOR[1] clear of it
DOORWAYS = {"CP_TentCabin_01": 1.35, "CP_TentWall_01": 1.2, "CP_ScreenHouse_01": 1.47, "CP_Canopy_01": 1.47}
DOOR = (0.6, 1.78)
LEAVES = ("Door", "DoorLeft", "DoorRight", "ZipPull")
GUYED = ("CP_TentDome_01", "CP_TentDome_02", "CP_TentRidge_01", "CP_TentSolo_01", "CP_TentCabin_01", "CP_TentWall_01",
         "CP_TentCollapsed_01", "CP_TentTorn_01", "CP_Tarp_01", "CP_Tarp_02", "CP_ScreenHouse_01")
CORD, PEG = "paint_white", "metal_galv"
# parts that move with another one (the GLB nests them; the sidecar does not say): (carrier, rider)
RIDDEN = {"CP_TentCabin_01": (("Door", "ZipPull"),)}
# the dome doors lie in the curve of the fly and lap its seam until they have swung this far (degrees); it does not show
SEAM_LAP = {"CP_TentDome_01": 31.0, "CP_TentDome_02": 31.0}


def camping():
    return nature.assets("camping/")


def size_and_count_faults(tris, size, ceiling):
    out = nature.size_faults(tris, size)
    return out + [f"{len(tris)} triangles, over {ceiling}"] if len(tris) > ceiling else out


def on_the_ground(tris):
    low = min(p[1] for t in tris for p in t)
    return [tuple((x, y - low, z) for x, y, z in t) for t in tris]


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


def hinge_faults(parts, body, spec, lap=0.0, ridden=()):
    """The moving parts that go through something between shut and open; a flap may lie on its seam for the first `lap` degrees."""
    meshes = {"": body, **parts}
    out = []
    for role in parts:
        riders = [rider for carrier, rider in ridden if carrier == role]
        steps = crossings(riding(meshes, spec, role, riders), surroundings(meshes, spec, role, riders), spec[role])
        steps = [s for s in steps if not s * abs(spec[role]["limit"]) <= lap]
        if steps:
            out.append(f"{role} crosses at {steps[:3]} of its travel")
    return out


def floor_points(tris):
    """The corners of the floor sheet: what looks up, just off the ground, and is not small."""
    out = []
    for a, b, c in tris:
        up = (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2])
        if up / 2 >= 0.05 and all(0.004 <= p[1] <= 0.02 for p in (a, b, c)):
            out.extend((a, b, c))
    return out


def floor_size(points):
    """(width at the narrower end, length) of a floor that may taper along Z."""
    ends = (min(p[2] for p in points), max(p[2] for p in points))
    widths = [[p[0] for p in points if abs(p[2] - end) < 0.02] for end in ends]
    return min(max(w) - min(w) for w in widths), ends[1] - ends[0]


def bed_faults(size, beds):
    """Whether that many bags lie side by side on a floor, one way round or the other."""
    width, length = BAG
    if any(beds * width <= a and length <= b for a, b in (size, size[::-1])):
        return []
    return [f"{beds} bags do not fit the {size[0]:.2f} x {size[1]:.2f} floor"]


def pad_faults(points, pad=PAD):
    wide = [max(p[k] for p in points) - min(p[k] for p in points) for k in (0, 2)]
    if any(wide[0] <= a and wide[1] <= b for a, b in (pad, pad[::-1])):
        return []
    return [f"the {wide[0]:.2f} x {wide[1]:.2f} floor is bigger than the pad"]


def covers(tri, x, y):
    turns = [(tri[k][0] - tri[k - 1][0]) * (y - tri[k - 1][1]) - (tri[k][1] - tri[k - 1][1]) * (x - tri[k - 1][0]) for k in range(3)]
    return all(t >= 0 for t in turns) or all(t <= 0 for t in turns)


def under(tri, across, up):
    """The points of a grid that lie in a triangle's box, seen from the front."""
    xs, ys = [p[0] for p in tri], [p[1] for p in tri]
    return itertools.product([x for x in across if min(xs) <= x <= max(xs)], [y for y in up if min(ys) <= y <= max(ys)])


def door_faults(tris, front):
    """The points of the doorway with something of the body across them, within 15 cm of the front."""
    near = [t for t in tris if min(p[2] for p in t) <= front + 0.15 and max(p[2] for p in t) >= front - 0.15]
    wide, high = DOOR
    across = [wide * (i / 12 - 0.5) for i in range(13)]
    up = [0.03 + (high - 0.03) * j / 25 for j in range(26)]
    blocked = sorted({spot for t in near for spot in under(t, across, up) if covers(t, *spot)})
    return [f"the doorway is blocked at {len(blocked)} points, first {blocked[0]}"] if blocked else []


def of_colour(path, name):
    cell = [n for n, _ in paints.palette_entries()].index(name)
    return [tri for swatch, tri in triangles(path) if swatch == cell]


def peg_heads(metal):
    """The points at the top of each peg."""
    pegs = [s for s in shells(metal) if extent(s, 1)[0] < 0.003 and extent(s, 1)[1] < 0.12]
    return [p for s in pegs for t in s for p in t if p[1] > 0.05]


def reaches(cord, points):
    return any(math.dist(q, p) < 0.03 for t in cord for q in t for p in points)


def guy_faults(cords, metal):
    """Each cord has an end at the head of a peg: a short metal shell standing on the ground."""
    heads = peg_heads(metal)
    loose_cords = [cord for cord in shells(cords) if not reaches(cord, heads)]
    lows = [min((p for t in cord for p in t), key=lambda p: p[1]) for cord in loose_cords]
    out = [f"a cord ends at {tuple(round(v, 2) for v in low)} with no peg" for low in lows]
    return out if cords else ["no cords"]


def model_path(model):
    return nature.ROOT / "site" / "models" / f"{model}.glb"


def read_model(asset):
    return nature.coloured(nature.ROOT / "site" / asset["glb"])


class CampingModels(unittest.TestCase):
    def test_every_model_has_its_size(self):
        self.assertEqual(sorted(a["id"] for a in camping()), sorted(SIZES))

    def test_models_are_sound(self):
        for a in camping():
            with self.subTest(a["id"]):
                tris, colours = read_model(a)
                if a["id"] in HUNG_ORIGIN:
                    tris = on_the_ground(tris)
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
                    self.assertEqual(hinge_faults(*load(a["id"]), lap=SEAM_LAP.get(a["id"], 0.0), ridden=RIDDEN.get(a["id"], ())), [])

    def test_seats_are_at_sitting_height(self):
        for model, seat in SEATS.items():
            with self.subTest(model):
                self.assertEqual(seat_faults(nature.coloured(nature.ROOT / "site" / "models" / f"{model}.glb")[0], seat), [])

    def test_the_pot_hangs_free(self):
        tris = nature.coloured(nature.ROOT / "site" / "models" / "CP_FireTripod_01.glb")[0]
        self.assertEqual(pot_faults(tris), [])


    def test_a_bag_fits_every_tent_and_the_pad_takes_it(self):
        for model, beds in BEDS.items():
            with self.subTest(model):
                points = floor_points(nature.coloured(model_path(model))[0])
                self.assertTrue(points, "no floor")
                self.assertEqual(bed_faults(floor_size(points), beds) + pad_faults(points), [])

    def test_doorways_take_a_person(self):
        for model, front in DOORWAYS.items():
            with self.subTest(model):
                body = [tri for _, tri in triangles(model_path(model), LEAVES)]
                self.assertEqual(door_faults(body, front), [])

    def test_guy_lines_end_at_pegs(self):
        for model in GUYED:
            with self.subTest(model):
                self.assertEqual(guy_faults(of_colour(model_path(model), CORD), of_colour(model_path(model), PEG)), [])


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

    def test_a_flap_on_a_slanted_hinge(self):
        flap = nature.box((0.01, -0.01, 0.1), (0.3, 0.01, 0.2))
        post = nature.box((-0.02, 0.1, 0.0), (0.02, 0.15, 0.4))
        spec = {"Door": {"kind": "hinge", "axis": [0.2, 0.0, 0.98], "pivot": [0, 0, 0], "limit": 130, "rest": 0.0}}
        self.assertTrue(hinge_faults({"Door": flap}, post, spec))

    def test_a_floor_too_small_for_its_bags_and_too_big_for_the_pad(self):
        points = floor_points(nature.box((-0.5, 0.0, -1.0), (0.5, 0.012, 1.0)))
        self.assertTrue(bed_faults(floor_size(points), 2))
        self.assertEqual(bed_faults(floor_size(points), 1), [])
        self.assertTrue(pad_faults(floor_points(nature.box((-2.0, 0.0, -1.0), (2.0, 0.012, 1.0)))))

    def test_a_bar_across_a_doorway(self):
        self.assertTrue(door_faults(nature.box((-0.5, 1.6, 0.95), (0.5, 1.7, 1.05)), 1.0))
        self.assertEqual(door_faults(nature.box((-0.5, 1.8, 0.95), (0.5, 1.9, 1.05)), 1.0), [])

    def test_a_cord_that_ends_in_the_air(self):
        peg = nature.box((-0.01, 0.0, -0.01), (0.01, 0.09, 0.01))
        self.assertEqual(guy_faults(nature.box((-0.004, 0.07, -0.004), (0.004, 0.6, 0.004)), peg), [])
        self.assertTrue(guy_faults(nature.box((0.2, 0.3, 0.0), (0.21, 0.6, 0.01)), peg))


if __name__ == "__main__":
    unittest.main()
