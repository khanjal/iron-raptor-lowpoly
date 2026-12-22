"""The school models (art/scripts/school_*.py, docs/assets/briefs/school.md) as they are on the site: their brief's size, within their
triangles, standing on the floor or flat on the wall, moving parts present and hinged on an edge, glass where something shows behind it,
seats at sitting height, part names that say what a thing is and presets that differ. Fast: GLBs and JSON only, no Blender.

A further school model adds its rows to SIZES, and to WALL, CEILING, HIGH, SEATS or GLASS where it needs them.
"""
import json
import re
import unittest

from tests import test_nature as nature
from tests.test_camping import height_at
from tests.test_flush_marks import patches, triangles
from tests.glbrig import cross, dot
from tests.test_outdoor_doors import direction, load, posed
from tools import catalog_school, paints

MODELS = nature.ROOT / "site" / "models"
SCHOOL = nature.assets("school/") + nature.assets("vehicles/road/school-bus")

# width, depth, height in metres, from the brief (or its real-numbers table); None where it gives no number
SIZES = {
    "SL_Desk_02": (0.61, 0.46, 0.74), "SL_Desk_04": (1.2, 0.5, 0.74), "SL_Desk_05": (1.2, 0.52, 0.72),
    "SL_TeacherDesk_01": (1.52, 0.76, 0.75), "SL_Chair_05": (None, None, 0.99), "SL_Chair_06": (0.34, 0.34, 0.55),
    "SL_Blackboard_01": (2.44, None, 1.22), "SL_Blackboard_02": (3.66, None, 1.22), "SL_Blackboard_03": (1.8, 0.6, 1.85),
    "SL_Whiteboard_01": (2.44, None, 1.22), "SL_LunchTable_01": (3.66, 1.5, 0.74), "SL_LunchTable_02": (0.95, 1.5, 2.02),
    "SL_ServingCounter_01": (1.5, 0.85, 1.35), "SL_Locker_01": (0.92, 0.38, 1.83), "SL_Locker_02": (0.92, 0.38, 1.83),
    "SL_Locker_03": (0.61, 0.38, 1.83), "SL_TrophyCase_01": (1.83, 0.42, 1.9), "SL_TrophyCase_02": (1.2, 0.3, 1.0),
    "SL_DrinkingFountain_02": (0.95, 0.48, 1.35), "SL_DrinkingFountain_03": (0.36, 0.36, 0.98), "SL_Bleachers_01": (3.66, 3.11, 2.0),
    "SL_Bleachers_02": (3.66, 0.79, 2.0), "SL_WallBars_01": (0.95, None, 2.6), "SL_WallBars_02": (1.85, None, 2.6),
    "SL_VaultBox_01": (1.5, 0.8, 1.1), "SL_Scoreboard_01": (2.4, None, 1.2), "SL_Piano_01": (1.5, 0.62, 1.22),
    "SL_Clock_01": (0.33, None, 0.33), "SL_ExitSign_01": (0.32, 0.05, 0.2),
    # the mirrors make a bus wider than its 2.44 m body
    "GV_SchoolBus_01": (None, 9.4, 3.35), "GV_SchoolBus_02": (None, 6.7, 3.35),
}
# the most triangles by the type's group, then the models that are many small things, at their measured count rounded up
GROUP_CEILINGS = {
    "art": 1800, "bags": 1200, "boards": 1800, "cafeteria": 1800, "desks": 1800, "equipment": 1800, "geography": 1800, "gym": 1800,
    "hall": 1800, "janitor": 1800, "library": 1800, "music": 1800, "road": 9000, "safety": 1200, "science": 1800, "seating": 1200,
    "supplies": 700, "ventilation": 1200, "wall": 1500,
}
CEILINGS = {
    "GV_SchoolBus_03": 9500, "SL_AVCart_01": 2500, "SL_Abacus_01": 1100, "SL_Backpack_01": 1450, "SL_BallCart_01": 3450,
    "SL_BallCart_02": 3700, "SL_BallRack_01": 2150, "SL_Bibs_01": 1900, "SL_Blackboard_03": 2200, "SL_Bleachers_01": 2500,
    "SL_Bleachers_02": 2500, "SL_BookCart_01": 1850, "SL_Bookshelf_02": 2450, "SL_Bookshelf_03": 3150, "SL_CanteenBin_01": 2050,
    "SL_CardCatalog_01": 2400, "SL_CargoNet_01": 2250, "SL_Cello_01": 2050, "SL_Chair_02": 1300, "SL_Chair_04": 1650,
    "SL_Chair_05": 3750, "SL_ChemCabinet_01": 2400, "SL_CoatHooks_01": 2850, "SL_CondimentStand_01": 2050, "SL_Cones_01": 2300,
    "SL_Desk_01": 1900, "SL_Desk_06": 2000, "SL_DishReturn_01": 2850, "SL_Distillation_01": 2500, "SL_Dodgeballs_01": 2100,
    "SL_DrinkingFountain_02": 1900, "SL_DrumKit_01": 3000, "SL_FireHose_01": 2850, "SL_FloorMixer_01": 2000, "SL_FoodWarmer_01": 3000,
    "SL_FumeCupboard_01": 1850, "SL_Globe_02": 2050, "SL_Guitar_01": 2050, "SL_HamsterCage_01": 2050, "SL_Hoops_01": 2000,
    "SL_InstrumentCase_01": 1850, "SL_JanitorCart_01": 3450, "SL_JanitorShelf_01": 2900, "SL_LabBench_01": 3350, "SL_LabBench_02": 2350,
    "SL_Locker_01": 2350, "SL_Locker_02": 2550, "SL_Locker_03": 3100, "SL_Locker_04": 2350, "SL_Locker_05": 2000,
    "SL_LostFound_01": 2300, "SL_LostFound_02": 3150, "SL_LunchTable_01": 3100, "SL_LunchTable_02": 3250, "SL_MilkCooler_01": 3400,
    "SL_NoticeBoard_01": 1800, "SL_NoticeBoard_02": 1700, "SL_PencilCup_01": 1150, "SL_PeriodicTable_01": 2250, "SL_Piano_01": 2150,
    "SL_PommelHorse_01": 2300, "SL_Ruler_01": 1000, "SL_Scoreboard_01": 2350, "SL_ServingCounter_01": 3600,
    "SL_ServingCounter_02": 3350, "SL_ServingCounter_03": 2450, "SL_Skeleton_01": 4000, "SL_SolarSystem_01": 2500,
    "SL_SoupKettle_01": 2000, "SL_SpecimenJars_01": 1900, "SL_Torso_01": 2850, "SL_TrayRack_01": 2750, "SL_TrayStand_01": 2650,
    "SL_TrophyCase_01": 3500, "SL_TrophyCase_02": 2600, "SL_Tuba_01": 2150, "SL_WallBars_02": 2300, "SL_WallHoop_01": 2700,
}
# hang or are fixed with their back at y = 0 (z = 0 in the GLB); the others stand on the floor unless they hang from the ceiling
WALL = (
    "KidsArt_01", "Blackboard_01", "Blackboard_02", "InteractiveBoard_01", "ProjectorScreen_01", "ProjectorScreen_02", "Whiteboard_01",
    "LadleRack_01", "MenuBoard_01", "WallMap_01", "WallMap_02", "BallRack_01", "Bibs_01", "GymMat_04", "Hoops_01", "JumpRopes_01",
    "PullUpBar_01", "Scoreboard_01", "WallHoop_01", "CoatHooks_01", "DrinkingFountain_01", "Trophy_04", "TrophyCase_02",
    "KeyCabinet_01", "ExitSign_01", "ExitSign_02", "FireAlarm_01", "FireCabinet_01", "FireHose_01", "StopPaddle_01", "BodyChart_01",
    "EyeWash_01", "PeriodicTable_01", "Bell_01", "Clock_01", "Clock_02", "NoticeBoard_01", "NoticeBoard_02", "Pennant_01",
    "ClassPicture_01", "ClassPicture_02", "ClassPicture_03", "ClassPicture_04", "RoomSign_01", "Bell_02",
)
CEILING = ("Projector_01", "CargoNet_01", "ClimbingRope_01", "ClimbingRope_02", "SolarSystem_02", "Vent_03")
RECESSED = ("Vent_01", "Vent_02")      # their duct goes back into the wall
# the sitting surface at (x, z) = (0, 0) of the GLB
SEATS = {
    "SL_Chair_01": (0.43, 0.46), "SL_Chair_02": (0.43, 0.46), "SL_Chair_03": (0.43, 0.46), "SL_Chair_04": (0.43, 0.46),
    "SL_Chair_06": (0.29, 0.31), "SL_HallBench_01": (0.43, 0.46), "SL_HallBench_02": (0.43, 0.46), "SL_LockerBench_01": (0.43, 0.46),
}
# what has something behind its glass
GLASS = (
    "SL_TrophyCase_01", "SL_TrophyCase_02", "SL_Beaker_01", "SL_Beaker_02", "SL_Flask_01", "SL_Flask_02", "SL_Flask_03",
    "SL_Cylinder_01", "SL_TestTubes_01", "SL_ChemCabinet_01", "SL_FumeCupboard_01", "SL_HamsterCage_02", "SL_ClassTank_01",
    "SL_SpecimenJars_01", "SL_JuiceDispenser_01", "SL_FireCabinet_01", "SL_FireHose_01", "SL_NoticeBoard_01", "SL_BrushJar_01",
    "GV_SchoolBus_01", "GV_SchoolBus_02",
)
# pivots that are meant to be inside their part: a kettle on its trunnions, a nodding head, a telescope tube, a blade on the scissors'
# screw, a board that turns over in its stand, a door bent out of true, and the leaning bus, whose hinge lines lean with it
MIDDLE = {"SL_SoupKettle_01": ("Kettle",), "SL_Locker_05": ("Door2",), "SL_Skeleton_01": ("Head",), "SL_Telescope_01": ("Tube",),
          "SL_Scissors_01": ("Blade",), "SL_Blackboard_03": ("Board",), "GV_SchoolBus_03": ("Hood", "Door1", "EmergencyDoor")}
# An A-frame sign. A leg that meets the floor at a slant, turning on a fixed hinge at its top, passes under the floor on its way upright: no
# pivot, length or limit prevents it, so it is folded after being picked up. The number is how deep, in m, that may go on the way; open and folded it stands clear.
FOLDS_IN_HAND = {"SL_WetFloorSign_01": 0.03}
ON_AN_EDGE = 0.06     # m: how far a hinge line may be from the side of its part
SWEEP_STEPS = 24      # steps a moving part is looked at over its travel, or a turn for a spinning one
HUES = {"red", "orange", "yellow", "green", "blue", "purple", "pink", "brown", "gray", "grey", "black", "white"}
# may reach more than UNDERGROUND below the floor, and why (wall, ceiling and recessed pieces have their origin at the mount: not looked at)
UNDERGROUND = 0.002    # m
BELOW_THE_FLOOR = {}   # id: why; none at present
# what lies on ledges: the swatches of the things, how wide the narrowest thing is and how many there are
ON_LEDGES = {"SL_TrayRack_01": (("straw", "fabric_red"), 0.25, 7), "SL_FoodWarmer_01": (("metal_galv",), 0.5, 5)}
LEDGE = "metal_galv"
BEARING = 0.005        # m: how far a thing reaches onto each ledge, at least


def short(aid):
    return aid.split("_", 1)[1]


def points(aid):
    return [p for _, tri in triangles(MODELS / f"{aid}.glb") for p in tri]


def bounds(pts):
    return [(min(p[k] for p in pts), max(p[k] for p in pts)) for k in range(3)]


def mounting_faults(aid, pts):
    """Where a model meets what holds it, in the GLB's axes (y up, the front toward +z)."""
    lo_y, hi_y = bounds(pts)[1]
    lo_z = bounds(pts)[2][0]
    if short(aid) in CEILING:
        return [] if abs(hi_y) <= 0.004 else [f"top at {hi_y:.3f}, not at the ceiling"]
    if short(aid) in WALL:
        return [] if abs(lo_z) <= 0.008 else [f"back at {lo_z:.3f}, not on the wall"]
    if short(aid) in RECESSED:
        return [] if lo_z < 0 else ["nothing goes into the wall"]
    return [] if abs(lo_y) <= 0.004 else [f"base at {lo_y:.3f}, not on the floor"]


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


def name_faults(part):
    words = re.findall("[A-Za-z0-9]+", part.lower())
    hues = sorted(HUES.intersection(words))
    return ([f"{part} has more than 4 words"] if len(words) > 4 else []) + ([f"{part} names a colour"] if hues else [])


def preset_faults(spec):
    """No preset repeats the model's own colours or another preset's."""
    own = spec["parts"]
    looks = [tuple(p["set"].get(part, swatch) for part, swatch in own.items()) for p in spec["presets"].values()]
    return [] if len(set(looks) - {tuple(own.values())}) == len(looks) else ["two presets look the same"]


def extents(aid, swatches):
    """The bounds, and the bounds of the lowest 2 mm, of each connected piece of those swatches."""
    names = [name for name, _ in paints.palette_entries()]
    tris = triangles(MODELS / f"{aid}.glb")
    out = []
    for swatch in swatches:
        for patch in patches([tri for index, tri in tris if names[index] == swatch]):
            pts = [p for tri in patch for p in tri]
            box = bounds(pts)
            out.append((box, bounds([p for p in pts if p[1] < box[1][0] + 0.002])))
    return out


def is_ledge(box):
    """A runner: long from front to back, narrow and flat."""
    return box[2][1] - box[2][0] > 0.25 and box[0][1] - box[0][0] < 0.06 and box[1][1] - box[1][0] < 0.02


def is_thing(box, width):
    """A tray or a pan: at least `width` wide and shallow."""
    return box[0][1] - box[0][0] > width and box[1][1] - box[1][0] < 0.08


def lowest(things):
    """Each thing once: a piece that starts inside another's height (a tray's body over its flat underside) is part of it."""
    return [foot for box, foot in things
            if not any(other[1][0] < box[1][0] <= other[1][1] for other, _ in things)]


def bearing(foot, ledges):
    """How far the foot of a thing reaches onto the ledges under it, on the left and on the right, in m; 0 where there is none."""
    (left, right), bottom = foot[0], foot[1][0]
    under = [box[0] for box in ledges if abs(box[1][1] - bottom) < 0.004]
    return (max([hi - left for lo, hi in under if lo < left < hi] or [0.0]),
            max([right - lo for lo, hi in under if lo < right < hi] or [0.0]))


class School(unittest.TestCase):
    def test_every_catalog_model_is_on_the_site(self):
        self.assertEqual(sorted(a["id"] for a in SCHOOL), sorted(catalog_school.PAINTS_SCHOOL))

    def test_sizes_are_the_brief_s(self):
        for aid, size in SIZES.items():
            with self.subTest(aid):
                tris = [tri for _, tri in triangles(MODELS / f"{aid}.glb")]
                self.assertEqual(nature.size_faults(tris, size), [])

    def test_triangles_stay_under_the_ceiling(self):
        for a in SCHOOL:
            with self.subTest(a["id"]):
                self.assertLessEqual(a["triangles"], CEILINGS.get(a["id"], GROUP_CEILINGS[a["type"].split("/")[1]]))

    def test_each_stands_on_the_floor_or_hangs_flat(self):
        for a in SCHOOL:
            with self.subTest(a["id"]):
                self.assertEqual(mounting_faults(a["id"], points(a["id"])), [])

    def test_nothing_reaches_below_the_floor(self):
        for a in SCHOOL:
            if short(a["id"]) not in WALL + CEILING + RECESSED and a["id"] not in BELOW_THE_FLOOR:
                with self.subTest(a["id"]):
                    self.assertGreaterEqual(bounds(points(a["id"]))[1][0], -UNDERGROUND)

    def test_no_moving_part_goes_below_the_floor(self):
        for a in SCHOOL:
            if a["interactive"] and short(a["id"]) not in WALL + CEILING + RECESSED:
                with self.subTest(a["id"]):
                    parts, _, spec = load(a["id"])
                    self.assertEqual(floor_faults(parts, spec, FOLDS_IN_HAND.get(a["id"], UNDERGROUND)), [])

    def test_moving_parts_are_there_and_hinged_on_an_edge(self):
        for a in SCHOOL:
            if a["interactive"]:
                with self.subTest(a["id"]):
                    parts, _, spec = load(a["id"])
                    self.assertEqual(hinge_faults(parts, spec, MIDDLE.get(a["id"], ())), [])
                    self.assertEqual([n for n in spec if not re.fullmatch(r"[A-Z][A-Za-z]*\d*(_[A-Z]{2}|_\d+)?", n)], [])

    def test_there_is_glass_where_something_shows_behind_it(self):
        glass = [name for name, _ in paints.palette_entries()].index("clear_glass")
        for aid in GLASS:
            with self.subTest(aid):
                self.assertIn(glass, {swatch for swatch, _ in triangles(MODELS / f"{aid}.glb")})

    def test_seats_are_at_sitting_height(self):
        for aid, (low, high) in SEATS.items():
            with self.subTest(aid):
                got = height_at([tri for _, tri in triangles(MODELS / f"{aid}.glb")], 0.0, 0.0)
                self.assertTrue(got is not None and low <= got <= high, got)

    def test_paint_parts_say_what_they_are_and_presets_differ(self):
        for aid, spec in catalog_school.PAINTS_SCHOOL.items():
            with self.subTest(aid):
                names = list(spec["parts"])
                self.assertEqual(len(names), len(set(names)))
                self.assertEqual([f for n in names for f in name_faults(n)] + preset_faults(spec), [])


class Fits(unittest.TestCase):
    def test_the_serving_counters_join(self):
        boxes = {n: bounds([p for p in points(f"SL_ServingCounter_0{n}") if p[1] < 0.79]) for n in (1, 2, 3, 4)}
        for n, box in boxes.items():
            with self.subTest(n):
                self.assertAlmostEqual(box[2][0], boxes[1][2][0], delta=0.005)
                self.assertAlmostEqual(box[2][1], boxes[1][2][1], delta=0.005)

    def test_the_ducts_share_their_flange(self):
        for aid in ("SL_Vent_04", "SL_Vent_05", "SL_Vent_06"):
            with self.subTest(aid):
                self.assertAlmostEqual(bounds(points(aid))[1][1], 0.726, delta=0.002)
        self.assertAlmostEqual(bounds(points("SL_Vent_04"))[0][1], bounds(points("SL_Vent_06"))[0][1], delta=0.002)

    def test_every_thing_on_ledges_reaches_both(self):
        for aid, (swatches, width, count) in ON_LEDGES.items():
            with self.subTest(aid):
                ledges = [box for box, _ in extents(aid, (LEDGE,)) if is_ledge(box)]
                things = lowest([(box, foot) for box, foot in extents(aid, swatches) if is_thing(box, width)])
                self.assertEqual(len(things), count)
                for foot in things:
                    self.assertGreaterEqual(min(bearing(foot, ledges)), BEARING, f"at {foot[1][0]:.3f}")

    def test_a_thing_hanging_between_its_ledges_is_caught(self):
        ledges = [((-0.2, -0.15), (0.10, 0.11), (-0.3, 0.3)), ((0.15, 0.2), (0.10, 0.11), (-0.3, 0.3))]
        self.assertGreater(min(bearing(((-0.16, 0.16), (0.11, 0.13)), ledges)), BEARING)
        self.assertEqual(min(bearing(((-0.14, 0.14), (0.11, 0.13)), ledges)), 0.0)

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
                parts, _, _ = load(aid)
                box = bounds([p for tri in parts["Wheel"] for p in tri])
                self.assertGreater(box[2][1] - box[2][0], length)


if __name__ == "__main__":
    unittest.main()
