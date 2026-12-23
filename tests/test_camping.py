"""The camping models (art/scripts/camp_*.py, docs/assets/briefs/camping.md) as they are on the site: closed, held up, free of
flicker, their brief's size, within their triangles, hinged parts clear all the way, seats at sitting height, the tripod's pot free, a bag fitting every tent, doorways a person walks
through, the pad taking every tent, each guy line running from the tent to a peg, poles under the cloth, shut doors without daylight round
them, and lights, sounds, switches, slots and traits that fit the kind of thing each model is.

A further camping group adds its rows to SIZES, and to CEILINGS, SCATTERED, HANGING or SEATS where it needs them.
"""
import itertools
import json
import math
import unittest

from tests import glbflicker
from tests.glbrig import RAY, hit
from tests import test_nature as nature
from tests.test_flush_marks import triangles
from tests.test_furniture_hinges import near
from tests.test_outdoor_doors import load, posed, prepared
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
    "CP_Hammock_01": (None, None, 1.36), "CP_Hammock_02": (3.54, None, 2.0),
    "CP_SitePost_01": (None, None, 1.0), "CP_SitePost_02": (0.12, 0.12, 1.0), "CP_TrailSign_01": (None, None, 1.35),
    "CP_TrailSign_02": (None, None, 1.45), "CP_TrailSign_03": (1.15, None, 0.55), "CP_InfoBoard_01": (1.7, None, 2.1),
    "CP_FoodLocker_01": (1.2, 0.76, 0.95), "CP_TentPad_01": (3.6, 3.0, None), "CP_TrailMarker_01": (0.1, 0.1, 1.1),
    "CP_WaterTap_01": (None, None, 0.9), "CP_TrailCamera_01": (None, None, 1.2),
    "CP_Canoe_01": (4.9, 0.91, 0.55), "CP_CanoeStored_01": (4.9, 1.3, None), "CP_BoatRamp_01": (None, 12.1, None),
}
# the most triangles: by the type's group, then the models that are many small things
GROUP_CEILINGS = {"fire": 1500, "cooking": 900, "light": 900, "gear": 900, "seating": 1200, "tables": 1200, "sleeping": 900, "fishing": 900, "shelter": 1600, "site": 900, "boats": 1500}
CEILINGS = {"CP_Clothesline_01": 1600, "CP_LanternGas_01": 1200, "CP_TentPad_01": 700, "CP_Canoe_01": 1200, "CP_BoatRamp_01": 3500}
# these run below the ground, on a shore that is the map's: their loose stones lie on it, not on each other (tests/test_camp_lake.py)
SUNK_BELOW = {"CP_BoatRamp_01": "the ramp and its piles run down under the water"}
# the models with places for loose things or people
SLOTS = {"CP_Canoe_01": ("Paddle1", "Paddle2", "Seat1", "Seat2")}
SCATTERED = {"CP_EnamelPlate_01": "the cutlery lies beside the plate, not on it"}
HANGING = {"CP_Clothesline_01": "the cord, the towels and the pegs hang between the posts",
           "CP_Hammock_02": "the bed and fly hang between two trunks"}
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
# the dome doors lie in the curve of the fly and lap its seam until they have swung this far (degrees), never deeper than LAP_DEPTH
SEAM_LAP = {"CP_TentDome_01": 10.0, "CP_TentDome_02": 10.0}
LAP_DEPTH = 0.005
DAYLIGHT = 0.005      # m: the widest gap round a shut door
# a side of a door with nothing beside it, and why: (model, role, -1 for its -X side, +1 for +X)
OPEN_SIDES = {("CP_TentTorn_01", "DoorRight", -1): "the other flap is torn off"}
# the tents and tarps and the colour of their poles
POLES = {"CP_TentDome_01": "metal_galv", "CP_TentDome_02": "metal_galv", "CP_TentRidge_01": "metal_galv", "CP_TentSolo_01": "metal_galv",
         "CP_TentCabin_01": "metal_dark", "CP_TentWall_01": "log", "CP_TentCollapsed_01": "metal_galv", "CP_TentTorn_01": "metal_galv",
         "CP_Tarp_01": "log", "CP_Tarp_02": "log"}
# poles that are meant to be seen outside the cloth
OUTSIDE = {"CP_TentDome_01": "the two poles cross over the fly", "CP_TentDome_02": "the poles cross over the fly and hoop the porch",
           "CP_TentRidge_01": "an A of poles stands over each end", "CP_TentSolo_01": "the hoops run over the tunnel",
           "CP_TentCabin_01": "an outside frame", "CP_TentCollapsed_01": "a broken pole pokes up through the heap",
           "CP_TentTorn_01": "the end poles and the fallen ones are bare"}
TIPS = {"CP_Tarp_01": 0.085}     # m: how far a pole's tip stands up through the cloth where that is meant

# what each model with fittings has: {label: the box (low, high; Blender axes, metres) of the part it belongs to, or None for the whole
# model}, and its traits. A model not named here has no light, sound, switch, slot or trait.
FIRE_FITTINGS = ({"Light_Fire": None, "Sound_Crackle": None}, ["noisy"])
GLOBE = ((-0.046, -0.046, 0.05), (0.046, 0.046, 0.17))
BUTTON = ((-0.014, -0.067, 0.018), (0.014, -0.058, 0.034))       # the electric lanterns' button
FITTINGS = {
    **{f"CP_FireRing_{n:02d}": FIRE_FITTINGS for n in range(1, 6)},
    **{f"CP_FireLay_{n:02d}": FIRE_FITTINGS for n in range(1, 4)},
    "CP_FirePit_01": FIRE_FITTINGS,
    "CP_LanternGas_01": ({"Light_Lamp": ((-0.062, -0.062, 0.095), (0.062, 0.062, 0.212))}, []),
    "CP_LanternElectric_01": ({"Light_Lamp": GLOBE, "Switch_Switch": BUTTON}, []),
    "CP_LanternElectric_02": ({"Light_Lamp": GLOBE, "Switch_Switch": BUTTON}, []),
    "CP_Headlamp_01": ({"Light_Lamp": ((-0.036, -0.137, 0.0), (0.036, -0.096, 0.046)),
                        "Switch_Switch": ((-0.012, -0.12, 0.043), (0.012, -0.105, 0.052))}, []),
    "CP_WaterTap_01": ({"Sound_Water": ((-0.022, -0.172, 0.65), (0.022, -0.128, 0.68)),
                        "Switch_Tap": ((-0.05, -0.125, 0.79), (0.05, -0.025, 0.813))}, ["noisy"]),
    "CP_TrailCamera_01": ({}, ["possess", "power"]),
    "CP_Stove_01": ({"Light_Flame": ((-0.035, -0.035, 0.14), (0.035, 0.035, 0.162)),
                     "Switch_Valve": ((0.012, -0.012, 0.094), (0.082, 0.012, 0.12))}, []),
    "CP_Stove_02": ({f"{label}{side}": box for side, x in (("Left", -0.13), ("Right", 0.13))
                     for label, box in (("Light_Flame", ((x - 0.036, -0.036, 0.039), (x + 0.036, 0.036, 0.069))),
                                        ("Switch_Valve", ((x - 0.022, -0.188, 0.033), (x + 0.022, -0.166, 0.077))))}, []),
}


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


def height_on(tri, x, z):
    """The height of the triangle at (x, z), glTF axes, or None beside it."""
    a, b, c = tri
    area = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2])
    if abs(area) < 1e-12:
        return None
    u = ((b[2] - c[2]) * (x - c[0]) + (c[0] - b[0]) * (z - c[2])) / area
    v = ((c[2] - a[2]) * (x - c[0]) + (a[0] - c[0]) * (z - c[2])) / area
    if min(u, v, 1 - u - v) < -1e-9:
        return None
    return u * a[1] + v * b[1] + (1 - u - v) * c[1]


def height_at(tris, x, z):
    """The highest surface under UNDER at (x, z), glTF axes; None where there is none."""
    found = [y for y in (height_on(t, x, z) for t in tris) if y is not None and y < UNDER]
    return max(found, default=None)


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


def is_peg(shell):
    """A short shell standing on the ground."""
    return extent(shell, 1)[0] < 0.003 and extent(shell, 1)[1] < 0.12


def ends(cord):
    """The two ends of a cord: the corners nearer each of its two farthest-apart corners, with their middle."""
    points = list({p for t in cord for p in t})
    one, other = max(itertools.combinations(points, 2), key=lambda pair: math.dist(*pair))
    groups = [[p for p in points if (math.dist(p, one) <= math.dist(p, other)) == first] for first in (True, False)]
    return [group + [tuple(sum(p[k] for p in group) / max(1, len(group)) for k in range(3))] for group in groups]


def inside(point, shell):
    """Whether the point is within a closed shell: a ray from it goes through the surface an odd number of times."""
    found = (hit(point, RAY, t) for t in shell)
    return sum(1 for t in found if t is not None and t > 0.0) % 2 == 1


def touches(end, tris):
    """Whether a cord's end is within 5 mm of the surface, or its middle is buried in one of the closed shells."""
    return any(near(p, tris) <= 0.005 for p in end) or any(inside(end[-1], shell) for shell in shells(tris))


def guy_faults(cords, metal, rest):
    """Each cord runs from the tent or a pole (`rest`: all that is neither cord nor peg) to a peg: a short metal shell on the ground."""
    pegs = [t for s in shells(metal) if is_peg(s) for t in s]
    out = []
    for cord in shells(cords):
        one, other = ends(cord)
        if not (touches(one, pegs) and touches(other, rest) or touches(other, pegs) and touches(one, rest)):
            out.append(f"the cord from {tuple(round(v, 2) for v in one[-1])} to {tuple(round(v, 2) for v in other[-1])} is loose")
    return out if cords else ["no cords"]


def guyed_model(model):
    """(the cords, the metal, everything that is neither a cord nor a peg) of a model."""
    path = model_path(model)
    cords, metal = of_colour(path, CORD), of_colour(path, PEG)
    pegs = {t for s in shells(metal) if is_peg(s) for t in s}
    cord_set = set(cords)
    return cords, metal, [t for _, t in triangles(path) if t not in pegs and t not in cord_set]


def top_at(tris, x, z):
    """The highest point of the surfaces at (x, z), glTF axes, or None."""
    found = [y for y in (height_on(t, x, z) for t in tris) if y is not None]
    return max(found, default=None)


def pole_faults(poles, cloth, tip=0.0):
    """The corners of the poles that stand up through the cloth, by more than `tip`."""
    out = []
    for point in sorted({p for t in poles for p in t}):
        top = top_at(cloth, point[0], point[2])
        if top is not None and point[1] > top + max(0.0005, tip):
            out.append(tuple(round(v, 3) for v in point))
    return [f"a pole stands out of the cloth at {out[:3]}"] if out else []


def poles_and_cloth(model, colour):
    path = model_path(model)
    cells = [n for n, _ in paints.palette_entries()]
    skip = {cells.index(colour), cells.index(CORD), cells.index("straw")}      # straw: a ridge rope
    return of_colour(path, colour), [t for swatch, t in triangles(path) if swatch not in skip]


def span_on_line(tri, axis, at):
    """Where the triangle, seen from the front, covers the line on which coordinate `axis` (0 x, 1 y) is `at`: (low, high) of the other."""
    hits = []
    for a, b in zip(tri, tri[1:] + tri[:1]):
        if min(a[axis], b[axis]) <= at <= max(a[axis], b[axis]) and a[axis] != b[axis]:
            share = (at - a[axis]) / (b[axis] - a[axis]) if b[axis] - a[axis] else 0.0
            hits.append(a[1 - axis] + (b[1 - axis] - a[1 - axis]) * share)
    return (min(hits), max(hits)) if hits else None


def merged(spans):
    out = []
    for low, high in sorted(spans):
        if out and low <= out[-1][1] + 1e-6:
            out[-1][1] = max(out[-1][1], high)
        else:
            out.append([low, high])
    return out


def side_gap(covered, backing, edge, side):
    """The width of the open stretch right beyond a door's `edge` on a line, toward `side` (-1 or 1); 0 where something covers on,
    or where nothing follows and the body (`backing`) lies behind the edge, as at the corner of a cupboard."""
    for low, high in covered:
        if low - 1e-6 <= edge <= high + 1e-6 and ((high - edge) if side > 0 else (edge - low)) > 1e-6:
            return 0.0
    beyond = [(low - edge) if side > 0 else (edge - high) for low, high in covered if (low > edge if side > 0 else high < edge)]
    if not beyond and any(low <= edge - side * 0.005 <= high for low, high in backing):
        return 0.0
    return min(beyond, default=math.inf)


def line_gaps(doors, body, axis, at, skip):
    """The open stretches wider than DAYLIGHT beside the doors on one line."""
    spans = {role: [s for s in (span_on_line(t, axis, at) for t in tris) if s] for role, tris in doors.items()}
    ground = [(-1.0, 0.0)] if axis == 0 else []       # on an upright line the ground closes what is under a door
    backing = [s for s in (span_on_line(t, axis, at) for t in body) if s]
    covered = merged(ground + [s for found in spans.values() for s in found] + backing)
    out = []
    for role, found in spans.items():
        if not found:
            continue
        for side, edge in ((-1, min(low for low, _ in found)), (1, max(high for _, high in found))):
            gap = side_gap(covered, backing, edge, side)
            if gap > DAYLIGHT + 1e-4 and not (axis == 1 and (role, side) in skip):
                out.append(f"{gap * 1000:.0f} mm beside {role} at {'xy'[axis]} {at:.2f}")
    return out


def daylight_faults(doors, body, skip=()):
    """Daylight round shut doors, looked for along level and upright lines 7 cm apart, seen from the front (glTF axes)."""
    every = [t for tris in doors.values() for t in tris]
    depth = extent(every, 2)
    close = [t for t in body if min(p[2] for p in t) <= depth[1] + 0.05 and max(p[2] for p in t) >= depth[0] - 0.05]
    out = []
    for axis in (0, 1):
        low, high = extent(every, axis)
        at = low + 0.03
        while at < high - 0.03:
            out.extend(line_gaps(doors, close, axis, at, skip))
            at += 0.07
    return out[:4]


def doors_of(model, roles):
    """({door role: its triangles}, the rest) of a model with these parts."""
    path = model_path(model)
    everything = [t for _, t in triangles(path)]
    doors = {}
    for role in roles:
        others = {tuple(t) for _, t in triangles(path, (role,))}
        doors[role] = [t for t in everything if tuple(t) not in others]
    held = {tuple(t) for tris in doors.values() for t in tris}
    return doors, [t for _, t in triangles(path, ("ZipPull",)) if tuple(t) not in held]


def lap_faults(door, body, entry, angles, depth=LAP_DEPTH):
    """How deep the door's surface goes behind the cloth it laps as it swings (Blender axes, as load() gives them)."""
    faces = [f for f in map(prepared, body) if f and abs(f[3][2]) < 0.999 and min(f[0][2], f[1][2]) >= 0.02]
    out = []
    for angle in angles:
        moved = posed(door, entry, angle / max(1.0, abs(entry["limit"])))
        worst = max(behind(p, faces) for t in moved for p in itertools.chain(t, [middle(t)]))
        if worst > depth:
            out.append(f"{worst * 1000:.1f} mm into the cloth at {angle} degrees")
    return out


def middle(tri):
    return tuple(sum(p[k] for p in tri) / 3 for k in range(3))


def behind(point, faces):
    """How far the point is behind the outward face it lies over (within 3.5 cm), or 0. Outward is away from the tent's middle."""
    best = None
    for low, high, corners, normal, offset, edges in faces:
        if any(point[k] < low[k] - 0.04 or point[k] > high[k] + 0.04 for k in range(3)):
            continue
        away = sum(normal[k] * (sum(c[k] for c in corners) / 3 - (0.0, 0.0, 0.3)[k]) for k in range(3))
        over = sum(n * p for n, p in zip(normal, point)) - offset
        if away > 0 and abs(over) < 0.035 and all(sum(e[k] * point[k] for k in range(3)) > limit - 0.0005 for e, limit in edges):
            best = over if best is None or abs(over) < abs(best) else best
    return max(0.0, -best) if best is not None else 0.0


def fitting_faults(found, expected, points, places=()):
    """What is wrong with a model's lights, sounds, switches, slots and traits (`found`: its sidecar) against its row of FITTINGS."""
    labels, traits = expected
    emitters = found.get("emitters") or {}
    out = []
    if sorted(emitters) != sorted(labels):
        out.append(f"has {sorted(emitters)}, not {sorted(labels)}")
    if sorted(found.get("slots") or []) != sorted(places):
        out.append(f"has slots {sorted(found['slots'])}")
    if sorted(found.get("traits") or []) != traits:
        out.append(f"has traits {found.get('traits')}, not {traits}")
    for label, entry in emitters.items():
        low, high = labels.get(label) or tuple(tuple(pick(p[k] for p in points) for k in range(3)) for pick in (min, max))
        if entry["kind"] != label.split("_")[0].lower():
            out.append(f"{label} is a {entry['kind']}")
        if not all(low[k] - 0.05 <= entry["position"][k] <= high[k] + 0.05 for k in range(3)):
            out.append(f"{label} is more than 5 cm from its part")
        if labels.get(label) and not any(all(low[k] - 0.002 <= p[k] <= high[k] + 0.002 for k in range(3)) for p in points):
            out.append(f"there is no part at {label}")
        out.extend(f"{label} controls {name}, which it has not" for name in entry.get("controls", ())
                   if not any(other.split("_", 1)[1] == name for other in emitters))
        if label.startswith("Switch_Valve"):                          # each burner's valve turns its own flame
            own = [f"Flame{label.removeprefix('Switch_Valve')}"]
            if entry.get("controls") != own:
                out.append(f"{label} controls {entry.get('controls')}, not {own}")
    return out


def sidecar(model):
    path = nature.ROOT / "site" / "models" / f"{model}.interactions.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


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
                found = held_faults(tris, colours, a["id"] in SCATTERED, a["id"] in HANGING)
                if a["id"] in SUNK_BELOW:
                    found = [f for f in found if not f.startswith("the foot is at -") and not f.endswith(("touches nothing", "under it"))]
                self.assertEqual(found, [])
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
                self.assertEqual(guy_faults(*guyed_model(model)), [])

    def test_poles_stay_under_the_cloth(self):
        for model, colour in POLES.items():
            if model not in OUTSIDE:
                with self.subTest(model):
                    self.assertEqual(pole_faults(*poles_and_cloth(model, colour), tip=TIPS.get(model, 0.0)), [])

    def test_shut_doors_show_no_daylight(self):
        for a in camping():
            roles = [r for r in a["parts"] if r.startswith("Door")]
            if roles:
                with self.subTest(a["id"]):
                    skip = {(role, side) for model, role, side in OPEN_SIDES if model == a["id"]}
                    self.assertEqual(daylight_faults(*doors_of(a["id"], roles), skip), [])

    def test_the_dome_doors_only_brush_their_seam(self):
        for model, angle in SEAM_LAP.items():
            with self.subTest(model):
                parts, body, spec = load(model)
                self.assertEqual(lap_faults(parts["Door"], body, spec["Door"], (0, angle / 2, angle)), [])

    def test_fittings_fit_the_kind(self):
        for a in camping():
            with self.subTest(a["id"]):
                found = sidecar(a["id"])
                points = [(x, -z, y) for t in read_model(a)[0] for x, y, z in t] if found.get("emitters") else []
                self.assertEqual(fitting_faults(found, FITTINGS.get(a["id"], ({}, [])), points, SLOTS.get(a["id"], ())), [])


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
        wall = nature.box((-0.1, 0.6, -0.1), (0.1, 0.7, 0.1))
        self.assertEqual(guy_faults(nature.box((-0.004, 0.09, -0.004), (0.004, 0.6, 0.004)), peg, wall), [])
        self.assertTrue(guy_faults(nature.box((0.2, 0.3, 0.0), (0.21, 0.6, 0.01)), peg, wall))

    def test_a_cord_pulled_off_the_ridge_tent(self):
        cords, metal, rest = guyed_model("CP_TentRidge_01")
        first = shells(cords)[0]
        high = max((p for t in first for p in t), key=lambda p: p[1])[1]
        moved = [tuple((x + 0.4, y, z) if y > high - 0.05 else (x, y, z) for x, y, z in t) for t in first]
        self.assertEqual(guy_faults([t for s in shells(cords) for t in s], metal, rest), [])
        self.assertTrue(guy_faults(moved, metal, rest))

    def test_a_pole_through_the_roof(self):
        roof = nature.box((-1, 0.98, -1), (1, 1.0, 1))
        self.assertTrue(pole_faults(nature.box((-0.02, 0, -0.02), (0.02, 1.004, 0.02)), roof))
        self.assertEqual(pole_faults(nature.box((-0.02, 0, -0.02), (0.02, 0.97, 0.02)), roof), [])

    def test_daylight_over_a_door(self):
        frame = nature.box((-0.6, 0, 0), (-0.5, 2, 0.05)) + nature.box((0.5, 0, 0), (0.6, 2, 0.05))
        frame += nature.box((-0.6, 1.9, 0), (0.6, 2, 0.05)) + nature.box((-0.6, -0.1, 0), (0.6, 0, 0.05))
        self.assertEqual(daylight_faults({"Door": nature.box((-0.497, 0.003, 0), (0.497, 1.897, 0.02))}, frame), [])
        self.assertTrue(daylight_faults({"Door": nature.box((-0.497, 0.003, 0), (0.497, 1.87, 0.02))}, frame))

    def test_a_door_sunk_in_its_cloth(self):
        cloth = [((-1.0, -0.5, 0.1), (1.0, -0.5, 0.1), (0.0, -0.5, 1.5))]
        door = nature.box((-0.1, -0.49, 0.3), (0.1, -0.48, 0.5))
        entry = {"kind": "hinge", "axis": "z", "pivot": [0, 0, 0], "limit": 90, "rest": 0.0}
        self.assertTrue(lap_faults(door, cloth, entry, (0,)))

    def test_valves_turned_to_the_other_burner(self):
        expected = FITTINGS["CP_Stove_02"]
        emitters = {}
        for label, (low, high) in expected[0].items():
            kind, name = label.split("_")
            middle = [(a + b) / 2 for a, b in zip(low, high)]
            emitters[label] = {"kind": kind.lower(), "position": middle,
                               "controls": [name.replace("Valve", "Flame")] if kind == "Switch" else []}
        found = {"emitters": emitters, "traits": []}
        points = [corner for box in expected[0].values() for corner in box]
        self.assertEqual(fitting_faults(found, expected, points), [])
        left, right = emitters["Switch_ValveLeft"], emitters["Switch_ValveRight"]
        left["controls"], right["controls"] = right["controls"], left["controls"]
        self.assertEqual(len(fitting_faults(found, expected, points)), 2)

    def test_a_cooker_fitting_on_a_camp_stove(self):
        found = {"emitters": {"Light_OvenLight": {"kind": "light", "position": [0, 0, 0.07]}}, "traits": ["power"]}
        self.assertTrue(fitting_faults(found, FITTINGS["CP_Stove_01"], [(0.0, 0.0, 0.15)]))


if __name__ == "__main__":
    unittest.main()
