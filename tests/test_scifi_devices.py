"""The sci-fi gadgets (SG_; docs/assets/briefs/gadgets.md) and alien devices (AD_; alien-devices.md) as they are on the site: closed, held up, free of flicker and slivers, their
brief's size, within their triangles, moving parts clear all the way, lids shut on their rims, grips a hand fits, only the lights and sounds
each one should have, and every light by something that glows; for the alien devices also the moving parts each is meant to have and a way through every gateway.

A further family adds its id prefix to PREFIXES and its rows to SIZES, FITTINGS and, where it has them, GRIPS and SHUT; a new kind of
type adds its ceiling to CEILINGS. The models are checked in a few worker processes, as the moving parts alone take half a minute.
"""
import sys
import unittest
from concurrent.futures import ProcessPoolExecutor
from math import cos, radians, sin
from pathlib import Path

from tests import glbflicker, inworkers, peoplerig, shut_lids
from tests import test_camping as camp
from tests import test_nature as nature
from tests.test_attached import distance
from tests.test_outdoor_doors import load, posed

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import catalog  # noqa: E402
import paints  # noqa: E402

PREFIXES = ("SG_", "AD_")
# width, depth, height in metres, as the briefs' tables have them (moving parts as built)
SIZES = {
    "SG_Scanner_01": (0.10, 0.24, 0.25), "SG_Scanner_02": (0.12, 0.19, 0.17), "SG_Scanner_03": (0.16, 0.05, 0.42),
    "SG_BioScanner_01": (0.09, 0.12, 0.07), "SG_Communicator_01": (0.085, 0.045, 0.175), "SG_Communicator_02": (0.10, 0.06, 0.34),
    "SG_Communicator_03": (0.05, 0.036, 0.06), "SG_EarPiece_01": (0.09, 0.07, 0.10), "SG_Tracker_01": (0.32, 0.09, 0.24),
    "SG_Tracker_02": (0.095, 0.113, 0.117), "SG_TrackerTags_01": (0.20, 0.15, 0.13), "SG_MultiTool_01": (0.11, 0.125, 0.30),
    "SG_MultiTool_02": (0.225, 0.055, 0.17), "SG_PlasmaCutter_01": (0.34, 0.22, 0.28), "SG_GripClamp_01": (0.20, 0.20, 0.30),
    "SG_StunBaton_01": (0.07, 0.07, 0.55), "SG_StunPistol_01": (0.07, 0.26, 0.19), "SG_BeamPistol_01": (0.07, 0.28, 0.21),
    "SG_BeamRifle_01": (0.09, 0.82, 0.32), "SG_NetLauncher_01": (0.20, 0.50, 0.28), "SG_GrappleLauncher_01": (0.16, 0.46, 0.26),
    "SG_Translator_01": (0.12, 0.10, 0.16), "SG_Translator_02": (0.20, 0.175, 0.06), "SG_Implant_01": (0.13, 0.113, 0.10),
    "SG_Implant_02": (0.07, 0.07, 0.12), "SG_Injector_01": (0.056, 0.18, 0.20), "SG_HandCell_01": (0.12, 0.05, 0.12),
    "SG_BlockCell_01": (0.22, 0.16, 0.26), "SG_CellCharger_01": (0.34, 0.20, 0.20), "SG_HoloProjector_01": (0.14, 0.14, 0.30),
    "SG_HoloProjector_02": (0.55, 0.55, 0.75), "SG_WristUnit_01": (0.09, 0.10, 0.132), "SG_WristUnit_02": (0.12, 0.24, 0.124),
    "SG_Grenade_01": (0.07, 0.07, 0.10), "SG_Grenade_02": (0.07, 0.066, 0.15), "SG_Grenade_03": (0.14, 0.14, 0.03),
    "SG_SnareRing_01": (0.43, 0.57, 0.21), "SG_TripBeam_01": (1.50, 0.12, 0.60), "SG_Lure_01": (0.24, 0.24, 0.30),
    "SG_ShieldEmitter_01": (0.70, 0.22, 0.80), "SG_Goggles_01": (0.17, 0.19, 0.09), "SG_FieldKit_01": (0.46, 0.36, 0.36),
    "SG_SampleTubes_01": (0.26, 0.12, 0.24), "SG_RepairDrone_01": (0.62, 0.62, 0.32), "SG_RepairDrone_02": (0.50, 0.50, 0.36),
    "SG_RepairDrone_03": (0.46, 0.60, 0.70), "SG_DroneDock_01": (0.80, 0.80, 0.35),
    # alien devices
    "AD_InsectoidConsole_01": (1.20, 0.80, 1.20), "AD_InsectoidCradle_01": (0.90, 0.90, 1.10),
    "AD_InsectoidResinJar_01": (0.22, 0.22, 0.34), "AD_InsectoidStinger_01": (0.14, 0.46, 0.20),
    "AD_InsectoidBeacon_01": (0.70, 0.70, 1.70), "AD_EnergyLamp_01": (0.60, 0.60, 1.40),
    "AD_EnergyVessel_01": (0.44, 0.44, 0.85), "AD_EnergyConsole_01": (1.10, 0.60, 1.30),
    "AD_EnergyShard_01": (0.12, 0.10, 0.32), "AD_EnergyGate_01": (2.40, 0.70, 3.30), "AD_GreyTable_01": (0.85, 1.90, 1.60),
    "AD_GreyConsole_01": (0.523, 0.55, 0.968), "AD_GreyProbe_01": (0.12, 0.30, 0.12), "AD_GreyCase_01": (0.36, 0.28, 0.34),
    "AD_GreyPod_01": (1.00, 1.10, 1.90), "AD_ReptilianConsole_01": (1.60, 0.90, 1.30),
    "AD_ReptilianBrazier_01": (0.80, 0.80, 1.60), "AD_ReptilianIncubator_01": (1.20, 0.90, 0.90),
    "AD_ReptilianBlaster_01": (0.14, 0.52, 0.26), "AD_ReptilianGate_01": (3.00, 1.00, 3.00),
    "AD_NordicConsole_01": (1.20, 0.60, 1.50), "AD_NordicBed_01": (0.90, 2.10, 1.50), "AD_NordicLamp_01": (0.40, 0.40, 1.60),
    "AD_NordicMedallion_01": (0.18, 0.16, 0.16), "AD_NordicGate_01": (2.60, 0.70, 3.40),
    "AD_ShadowLantern_01": (0.30, 0.30, 0.60), "AD_ShadowCoffin_01": (0.90, 0.80, 2.30),
    "AD_ShadowConsole_01": (1.10, 0.70, 1.50), "AD_ShadowGate_01": (2.60, 0.70, 3.30),
    # handheld map scanners (map-scanners.md)
    "AD_GreyMapScanner_01": (0.25, 0.25, 0.032), "AD_NordicMapScanner_01": (0.28, 0.294, 0.053),
    "AD_ReptilianMapScanner_01": (0.294, 0.297, 0.054), "AD_InsectoidMapScanner_01": (0.296, 0.298, 0.046),
    "AD_ShadowMapScanner_01": (0.287, 0.294, 0.049), "AD_EnergyMapScanner_01": (0.291, 0.291, 0.048),
}
SCANNERS = tuple(f"AD_{race}MapScanner_01" for race in ("Grey", "Nordic", "Reptilian", "Insectoid", "Shadow", "Energy"))
RIM_GRIPS = ("Grip_Rim", "Grip_RimLeft")
# the most triangles, by the type after "sci-fi/"
CEILINGS = {
    **{f"gadget/{kind}": 1200 for kind in ("scanner", "medical", "goggles", "communicator", "earpiece", "translator", "stun", "shield",
                                           "grenade", "trap")},
    "gadget/beam": 1800, "gadget/launcher": 1800,
    **{f"gadget/{kind}": 2000 for kind in ("tracker", "drone", "projector", "wrist", "tool", "kit", "power")},
}
# alien devices: held in a hand, a gateway, or anything else (a floor or table piece)
HAND_KINDS = ("jar", "injector", "shard", "probe", "blaster", "medallion", "map-scanner")
TECH_HAND, TECH_PIECE, TECH_GATEWAY = 1200, 2500, 3000
# the opening a gateway leaves clear, and how high its sill may be
OPENING = (1.0, 2.0)
SILL = 0.3
STOWED = 0.01          # m: how high a slid-away sheet of light may still reach, under every sill
# swatches of the base look that no section paints, by family: screens and soot, a sleeper, eggs and flame
LEFT = {"Grey": ("black", "shadow"), "Reptilian": ("black", "cream", "egg_brown", "food_orange")}
# the grips: (a point inside, Blender axes, metres; the axis the grip runs along)
THICK = (0.028, 0.042)
LENGTH = 0.095
SECTIONS = (-0.02, 0.0007, 0.02)      # m from a grip's point, along its axis: where its thickness is measured
SLACK = 0.002       # m: what a measured grip may miss by; a raked one measures a little off
X, Y, Z = 0, 1, 2
GRIPS = {
    "SG_Scanner_01": [((0.0, 0.023, 0.096), Z)], "SG_Scanner_03": [((0.0, 0.0, 0.087), Z)],
    "SG_StunPistol_01": [((0.0, 0.05, 0.07), Z)], "SG_StunBaton_01": [((0.0, 0.0, 0.12), Z)],
    "SG_BeamPistol_01": [((0.0, 0.072, 0.078), Z)], "SG_Injector_01": [((0.0, 0.023, 0.07), Z)],
    "SG_BeamRifle_01": [((0.0, 0.08, 0.09), Z), ((0.0, -0.13, 0.10), Z)],
    "SG_NetLauncher_01": [((0.0, 0.135, 0.08), Z), ((0.0, -0.065, 0.08), Z)],
    "SG_GrappleLauncher_01": [((0.0, 0.133, 0.08), Z), ((0.0, -0.07, 0.08), Z)],
    "SG_MultiTool_01": [((0.0, 0.0, 0.095), Z)], "SG_PlasmaCutter_01": [((-0.105, 0.006, 0.09), Z)],
    "SG_GripClamp_01": [((0.0, 0.0, 0.282), X)], "SG_ShieldEmitter_01": [((-0.135, 0.064, 0.068), Z)],
    "SG_Tracker_01": [((-0.14, 0.0, 0.08), Z), ((0.14, 0.0, 0.08), Z)],
    "AD_InsectoidStinger_01": [((0.0, 0.076, 0.063), Z)], "AD_GreyProbe_01": [((0.0, 0.04, 0.06), Y)],
    "AD_EnergyShard_01": [((0.0, 0.0, 0.105), Z)], "AD_EnergyVessel_01": [((0.0, 0.0, 0.834), X)],
    "AD_ReptilianBlaster_01": [((0.0, 0.08, 0.098), Z)], "AD_ShadowLantern_01": [((0.0, 0.0, 0.58), X)],
}
# a model whose id says it is aimed and fired must have a row in GRIPS
AIMED = ("Pistol", "Rifle", "Launcher", "Blaster")
# the lids and doors that shut, and the rim each shuts on (tests.shut_lids)
SHUT = {
    "SG_FieldKit_01": {"Lid": shut_lids.box_rim((-0.215, -0.128, 0.0729), (0.215, 0.116, 0.0729))},
    "SG_TrackerTags_01": {"Lid": shut_lids.box_rim((-0.092, -0.047, 0.0377), (0.092, 0.039, 0.0377))},
    "SG_Implant_01": {"Lid": shut_lids.box_rim((-0.06, -0.038, 0.0278), (0.06, 0.022, 0.0278))},
    "SG_WristUnit_01": {"Screen": shut_lids.box_rim((-0.036, -0.0205, 0.068), (0.036, 0.0365, 0.068))},
    "SG_Scanner_02": {"Lid": shut_lids.box_rim((-0.049, -0.0495, 0.0387), (0.049, 0.047, 0.0387))},
    "SG_Tracker_02": {"Lid": shut_lids.ring_rim((0.0, -0.002, 0.04), 0.039)},
    "SG_RepairDrone_03": {"Drawer": shut_lids.box_rim((-0.126, -0.2503, 0.2242), (0.126, -0.2503, 0.318))},
}


def pod_rim():
    """The sleeping egg's opening, in Blender axes: an egg leaning 17 degrees, its axis from (0, -0.17, 0.3); a point is (t along the
    axis, degrees round from +X through the back, how far inside the shell)."""
    lean = radians(17)
    girth = {0.3402: 0.4301, 0.4: 0.438, 0.55: 0.4581, 0.8: 0.4571, 1.05: 0.4154, 1.2: 0.3754}
    # the two sides, then the bottom edge on the bowl
    spots = [(t, 0.9, s) for t, s in ((0.4, 0.021), (0.55, 0.0214), (0.8, 0.0216), (1.05, 0.0221), (1.2, 0.0223))]
    spots += [(t, 178.9, s) for t, s in ((0.55, 0.0205), (0.8, 0.0207), (1.05, 0.0212), (1.2, 0.0214))] + [(0.4, 179.0, 0.0204)]
    spots += [(0.3402, a, s) for a, s in ((215, 0.008), (240, 0.007), (270, 0.004), (300, 0.007), (325, 0.008))]
    points = []
    for t, angle, inside in spots:
        out = girth[t] - inside
        deep = out * 0.92 * sin(radians(angle))
        points.append((out * cos(radians(angle)), -0.17 + sin(lean) * t + cos(lean) * deep,
                       0.3 + cos(lean) * t - sin(lean) * deep))
    return points


# the coffin's wall round its mouth: halfway between its inner and outer outline, as (x, z)
COFFIN = ((-0.315, 0.18), (0.21, 0.18), (0.33, 1.025), (0.375, 1.485), (0.265, 1.78), (0.13, 1.96), (0.0, 1.885), (-0.16, 1.995),
          (-0.29, 1.71), (-0.355, 1.45))
# the medallion case's outline at 0.86 of its size, as (x, y)
CASE = ((0.0774, 0.0), (0.03956, 0.0344), (0.01892, 0.04816), (-0.01892, 0.04816), (-0.03956, 0.0344), (-0.0774, 0.0),
        (-0.0387, -0.04042), (0.0, -0.05418), (0.0387, -0.04042))


def round_outline(points):
    """The corners of a closed outline and the middle of each side."""
    middles = [tuple((a + b) / 2 for a, b in zip(p, q)) for p, q in zip(points, points[1:] + points[:1])]
    return list(points) + middles


SHUT.update({
    "AD_GreyCase_01": {"Lid": [(x, y * 0.78, z) for x, y, z in shut_lids.ring_rim((0.0, 0.0, 0.1652), 0.1735, 20)]},
    "AD_GreyPod_01": {"Front": pod_rim()},
    "AD_NordicMedallion_01": {"Lid": [(x, y, 0.04235) for x, y in round_outline(CASE)]},
    "AD_EnergyVessel_01": {"Cap": shut_lids.ring_rim((0.0, 0.0, 0.5641), 0.05)},
    "AD_InsectoidResinJar_01": {"Cap": shut_lids.ring_rim((0.0, 0.0, 0.2819), 0.041, 8)},
    "AD_ShadowCoffin_01": {"Lid": [(x, -0.1201, z) for x, z in round_outline(COFFIN)]},
    "AD_ReptilianIncubator_01": {"Hood": shut_lids.box_rim((-0.52, -0.335, 0.5002), (0.52, 0.3, 0.5002))},
})
LIDS = ("Lid", "Door", "Drawer", "Cap", "Hood", "Front")          # a moving part of one of these names must have a row in SHUT
LIT = ("glow_", "clear_")
NEAR_LIGHT = 0.03   # m: how far a light may be from the nearest face that glows or lets it through
# the lights and sounds of each model (no switches or traits so far); a model not named here has none
GATE = "Light_Field Sound_Hum"          # a gateway's sheet of light and its hum
FITTINGS = {
    "SG_Scanner_01": "Light_Sensor", "SG_Scanner_02": "Light_Screen", "SG_Scanner_03": "Light_Pips", "SG_BioScanner_01": "Light_Lens",
    "SG_Communicator_01": "Light_Screen", "SG_Communicator_02": "Light_Screen", "SG_Communicator_03": "Light_Bar",
    "SG_EarPiece_01": "Light_Foot", "SG_Tracker_01": "Light_Screen", "SG_Tracker_02": "Light_Arrow", "SG_TrackerTags_01": "Light_Map",
    "SG_MultiTool_01": "Light_Torch", "SG_MultiTool_02": "Light_Edge", "SG_PlasmaCutter_01": "Light_Flame",
    "SG_GripClamp_01": "Light_Ring", "SG_StunBaton_01": "Light_Spark Sound_Buzz", "SG_StunPistol_01": "Light_Forks",
    "SG_BeamPistol_01": "Light_Crystal", "SG_BeamRifle_01": "Light_Core", "SG_NetLauncher_01": "Light_Sight",
    "SG_Translator_01": "Light_Screen", "SG_Translator_02": "Light_Line", "SG_Implant_01": "Light_Eye", "SG_Implant_02": "Light_Iris",
    "SG_Injector_01": "Light_Vial", "SG_HandCell_01": "Light_Charge", "SG_BlockCell_01": "Light_Window",
    "SG_CellCharger_01": "Light_Lamps", "SG_HoloProjector_01": "Light_Globe", "SG_HoloProjector_02": "Light_Map",
    "SG_WristUnit_01": "Light_Screen", "SG_WristUnit_02": "Light_Cells", "SG_Grenade_01": "Light_Band", "SG_Grenade_03": "Light_Rim",
    "SG_SnareRing_01": "Light_Floor", "SG_TripBeam_01": "Light_Beams", "SG_Lure_01": "Sound_Noise",
    "SG_ShieldEmitter_01": "Light_Shield", "SG_Goggles_01": "Light_Lenses", "SG_FieldKit_01": "Light_Screen",
    "SG_SampleTubes_01": "Light_Readout", "SG_RepairDrone_01": "Light_Beacon Sound_Rotors",
    "SG_RepairDrone_02": "Light_Arc Sound_Steps", "SG_RepairDrone_03": "Light_Mast Sound_Tracks", "SG_DroneDock_01": "Light_Status",
    "AD_EnergyLamp_01": "Light_Crystal", "AD_EnergyVessel_01": "Light_Flame", "AD_EnergyConsole_01": "Light_Rods Sound_Chime",
    "AD_EnergyShard_01": "Light_Shard", "AD_EnergyGate_01": GATE, "AD_GreyTable_01": "Light_Lamp",
    "AD_GreyConsole_01": "Light_Pad", "AD_GreyProbe_01": "Light_Bead", "AD_GreyPod_01": "Light_Bed Sound_Hum",
    "AD_InsectoidCradle_01": "Light_Resin", "AD_InsectoidConsole_01": "Light_Cells", "AD_InsectoidResinJar_01": "Light_Resin",
    "AD_InsectoidBeacon_01": "Light_Comb", "AD_NordicConsole_01": "Light_Strings Sound_Chime",
    "AD_NordicBed_01": "Light_Drop Sound_Hum", "AD_NordicLamp_01": "Light_Drop", "AD_NordicMedallion_01": "Light_Disc",
    "AD_NordicGate_01": "Light_Drop Sound_Hum", "AD_ReptilianConsole_01": "Light_Map",
    "AD_ReptilianBrazier_01": "Light_Fire Sound_Crackle", "AD_ReptilianIncubator_01": "Light_Stones",
    "AD_ReptilianBlaster_01": "Light_Muzzle", "AD_ReptilianGate_01": GATE,
    "AD_ShadowLantern_01": "Light_Slit", "AD_ShadowCoffin_01": "Light_Slit", "AD_ShadowConsole_01": "Light_Slits",
    "AD_ShadowGate_01": GATE,
    **dict.fromkeys(SCANNERS, "Light_Glow"),
}
# parts that move with another one (the GLB nests them; the sidecar does not say): {model: ((carrier, rider),)}
RIDDEN = {}
# the moving parts of each alien device; a model not named here has none
MOVES = {
    "AD_EnergyVessel_01": "Cap", "AD_EnergyGate_01": "Field", "AD_GreyTable_01": "Arm", "AD_GreyCase_01": "Lid",
    "AD_GreyPod_01": "Front", "AD_InsectoidResinJar_01": "Cap", "AD_NordicMedallion_01": "Lid", "AD_NordicGate_01": "Field",
    "AD_ReptilianConsole_01": "LeverLeft LeverRight", "AD_ReptilianIncubator_01": "Hood", "AD_ReptilianBlaster_01": "Trigger",
    "AD_ReptilianGate_01": "Field", "AD_ShadowLantern_01": "Bail", "AD_ShadowCoffin_01": "Lid", "AD_ShadowGate_01": "Field",
    **dict.fromkeys(SCANNERS, "Button1 Button2 Button3 Glow"),
}
# degrees of its travel for which a lid may still lie on the rim it shuts against
LAP = {"AD_GreyPod_01": 2.0, "AD_ReptilianIncubator_01": 2.0}
WORKERS = min(4, inworkers.workers())


def devices():
    return [a for a in nature.assets("sci-fi/") if a["id"].startswith(PREFIXES)]


def table_faults(ids, sizes, others):
    """A model without a size, a size without a model, and rows of the other tables that name no model with a size."""
    out = [f"{i} has no size" for i in sorted(set(ids) - set(sizes))]
    out += [f"{i} is not on the site" for i in sorted(set(sizes) - set(ids))]
    return out + [f"{i} is named in a table and has no size" for table in others for i in sorted(set(table) - set(sizes))]


def span(points, axis):
    values = [p[axis] for p in points]
    return max(values) - min(values)


def section(solid, axis, at):
    """Where the edges of a solid's triangles cross the plane `axis` = `at`."""
    out = []
    for t in solid:
        for p, q in zip(t, t[1:] + t[:1]):
            if (p[axis] - at) * (q[axis] - at) < 0:
                share = (at - p[axis]) / (q[axis] - p[axis])
                out.append(tuple(c + (d - c) * share for c, d in zip(p, q)))
    return out


def hand_fits(solid, point, axis):
    """Long enough along `axis`, and cut across at SECTIONS both its thinner and its thicker dimension are within THICK. Each cut is
    measured by itself, so that a raked grip counts as thick as it is."""
    if span([p for t in solid for p in t], axis) < LENGTH - SLACK:
        return False
    cuts = [section(solid, axis, point[axis] + off) for off in SECTIONS]
    sizes = [span(cut, k) for cut in cuts if cut for k in range(3) if k != axis]
    return bool(cuts[1]) and all(THICK[0] - SLACK <= size <= THICK[1] + SLACK for size in sizes)


def surrounds(points, point):
    """Whether the box of `points` holds `point`."""
    return all(min(p[k] for p in points) <= point[k] <= max(p[k] for p in points) for k in range(3))


def grip_faults(tris, grips):
    """The grips no hand fits: tris in glTF axes, a grip being a solid round its point."""
    found = [[tuple((x, -z, y) for x, y, z in t) for t in solid] for solid in nature.solids(nature.welded(tris))]
    return [f"no grip a hand fits at {point}" for point, axis in grips
            if not any(hand_fits(s, point, axis) for s in found if surrounds([p for t in s for p in t], point))]


def ungripped(ids, grips):
    return [f"{i} is aimed and has no grip" for i in ids if any(word in i for word in AIMED) and not grips.get(i)]


def unrimmed(assets, rims):
    """The lids and doors among the models' moving parts that SHUT does not name."""
    return [f"{a['id']}: {role} has no rim" for a in assets for role in a["parts"]
            if role in LIDS and role not in rims.get(a["id"], {})]


def light_faults(tris, cells, found):
    """The lights (`found`: the sidecar) with nothing by them that glows or is clear; tris in glTF axes, a palette cell each."""
    names = [peoplerig.PALETTE[row * 16 + column] for column, row in cells]
    lit = [t for t, name in zip(tris, names) if name.startswith(LIT)]
    out = []
    for label, entry in (found.get("emitters") or {}).items():
        if entry["kind"] == "light":
            x, y, z = entry["position"]
            gap = min((distance((x, z, -y), t) for t in lit), default=float("inf"))
            if gap > NEAR_LIGHT:
                out.append(f"{label} is {gap * 100:.1f} cm from anything that glows")
    return out


def ceiling(kind):
    """The most triangles for the type after "sci-fi/"; 0 for a kind nobody set one for."""
    maker, _, what = kind.partition("/")
    if not maker.endswith("-tech"):
        return CEILINGS.get(kind, 0)
    if what == "gateway":
        return TECH_GATEWAY
    return TECH_HAND if what in HAND_KINDS else TECH_PIECE


def part_faults(found, meant):
    """The moving parts that are missing, or that nobody meant."""
    return [] if sorted(found) == sorted(meant.split()) else [f"moves {sorted(found)}, not {sorted(meant.split())}"]


def overlaps(tri, low, high):
    """Whether a triangle of (x, height) points reaches inside the rectangle from `low` to `high`."""
    ways = [(1.0, 0.0), (0.0, 1.0)] + [(b[1] - a[1], a[0] - b[0]) for a, b in zip(tri, tri[1:] + tri[:1])]
    corners = [(x, y) for x in (low[0], high[0]) for y in (low[1], high[1])]
    for u, v in ways:
        one, two = [x * u + y * v for x, y in tri], [x * u + y * v for x, y in corners]
        if max(one) <= min(two) + 1e-6 or max(two) <= min(one) + 1e-6:
            return False
    return True


def section_swatches(spec):
    """{swatch: section} of one model's paints."""
    return {s: part for part, value in spec["parts"].items() for s in ((value,) if isinstance(value, str) else value)}


def left_behind(shares, spec, kept):
    """The body colors of the base look that no section paints; `shares` is {swatch: share of the surface}."""
    painted = {*section_swatches(spec), *kept}
    return [f"{name} covers {share:.0%} and no section paints it" for name, share in shares.items()
            if share >= paints.MIN_SHARE and not name.startswith(LIT) and name not in painted]


def lights_left_on(shares, spec):
    """The glowing swatches with no section, and those the Unlit preset does not put out."""
    sections = section_swatches(spec)
    unlit = spec["presets"].get("Unlit")
    out = []
    for name in sorted(n for n in shares if n.startswith("glow_")):
        if name not in sections:
            out.append(f"{name} has no section")
        elif not unlit:
            out.append(f"no Unlit preset for {name}")
        elif unlit.get("also", {}).get(name, unlit["set"].get(sections[name], name)).startswith("glow_"):
            out.append(f"Unlit leaves {name} lit")
    return out


def paint_faults(asset):
    """What an alien device's color sections and presets leave as built and should not."""
    model = asset["id"]
    if model not in catalog.PAINTS:
        return ["has no paints"]
    area = paints.surface_by_swatch(nature.ROOT / "site" / asset["glb"])
    total = sum(area.values())
    shares = {peoplerig.PALETTE[swatch]: size / total for swatch, size in area.items()}
    family = next((name for name in LEFT if model.startswith(f"AD_{name}")), None)
    return left_behind(shares, catalog.PAINTS[model], LEFT.get(family, ())) + lights_left_on(shares, catalog.PAINTS[model])


def opening_faults(tris, opened=()):
    """Nothing when the sheet, slid open (`opened`), is down under the sill and some OPENING above a low sill is empty from front to
    back; `tris` are what stays put. Both in Blender axes."""
    top = max((p[2] for t in opened for p in t), default=0.0)
    if top > STOWED:
        return [f"the open sheet still stands {top:.3f} m above the floor"]
    half, high = OPENING[0] / 2, OPENING[1]
    flat = [[(x, z) for x, _, z in t] for t in tris]
    for step in range(int(SILL / 0.005) + 1):
        low = step * 0.005
        if not any(overlaps(t, (-half, low), (half, low + high)) for t in flat):
            return []
    return [f"no {OPENING[0]} x {OPENING[1]} m way through"]


def held_places(found):
    """Where a game finds things on a map scanner (`found`: the sidecar): the map slot, the two rim grips and the three buttons."""
    places = {name: found["emitters"][name]["position"] for name in RIM_GRIPS}
    places["Slot_Map"] = found["slots"]["Map"]["position"]
    places.update({name: found["parts"][name]["pivot"] for name in ("Button1", "Button2", "Button3")})
    return places


def fittings(labels):
    return dict.fromkeys(labels.split()), []


def marked(model, found):
    """The sidecar without a map scanner's rim grips, which have a test of their own."""
    if model not in SCANNERS:
        return found
    return {**found, "emitters": {k: v for k, v in found["emitters"].items() if k not in RIM_GRIPS}}


def check(asset):
    """Everything wrong with one model, by rule."""
    model = asset["id"]
    tris, colours = camp.read_model(asset)
    sound = camp.held_faults(tris, colours) + nature.slivers(nature.welded(tris)) + glbflicker.flicker(list(zip(colours, tris)))
    kind = asset["type"].removeprefix("sci-fi/")
    found = camp.sidecar(model)
    points = [(x, -z, y) for t in tris for x, y, z in t]
    gate = kind.endswith("/gateway")
    parts, body, spec = load(model) if asset["parts"] or gate else ({}, [], {})          # a still model may have no sidecar
    return {
        "sound": sound,
        "size": camp.size_and_count_faults(tris, SIZES.get(model, (None, None, None)), ceiling(kind)),
        "parts": part_faults(parts, MOVES.get(model, "")) if model.startswith("AD_") else [],
        "opening": opening_faults(body, [t for role in parts for t in posed(parts[role], spec[role], 1.0)]) if gate else [],
        "paint": paint_faults(asset) if model.startswith("AD_") else [],
        "moving": camp.hinge_faults(parts, body, spec, lap=LAP.get(model, 0.0), ridden=RIDDEN.get(model, ())) if asset["parts"] else [],
        "lids": shut_lids.shut_faults(*load(model), SHUT[model]) if model in SHUT else [],
        "lights": light_faults(tris, colours, found),
        "grips": grip_faults(tris, GRIPS.get(model, ())),
        "fittings": camp.fitting_faults(marked(model, found), fittings(FITTINGS.get(model, "")), points),
    }


class DeviceModels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        models = devices()
        with ProcessPoolExecutor(WORKERS) as pool:
            cls.found = dict(zip((a["id"] for a in models), pool.map(check, models)))

    def rule(self, name):
        for model, faults in self.found.items():
            with self.subTest(model):
                self.assertEqual(faults[name], [])

    def test_the_tables_name_the_models(self):
        self.assertEqual(table_faults([a["id"] for a in devices()], SIZES, (GRIPS, FITTINGS, RIDDEN, SHUT, MOVES)), [])
        self.assertEqual(ungripped([a["id"] for a in devices()], GRIPS), [])
        self.assertEqual(unrimmed(devices(), SHUT), [])

    def test_models_are_sound(self):
        self.rule("sound")

    def test_sizes_and_triangles(self):
        self.rule("size")

    def test_moving_parts_clear_their_travel(self):
        self.rule("moving")

    def test_the_moving_parts_are_there(self):
        self.rule("parts")

    def test_a_way_through_each_gateway(self):
        self.rule("opening")

    def test_no_preset_leaves_a_body_color_or_a_light(self):
        self.rule("paint")

    def test_shut_lids_sit_on_their_rims(self):
        self.rule("lids")

    def test_every_light_has_something_that_glows(self):
        self.rule("lights")

    def test_a_hand_fits_each_grip(self):
        self.rule("grips")

    def test_lights_and_sounds_are_the_ones_meant(self):
        self.rule("fittings")

    def test_the_map_scanners_are_held_alike(self):
        first = held_places(camp.sidecar(SCANNERS[0]))
        right, left = (first[name] for name in RIM_GRIPS)
        self.assertEqual((right[0], right[1:]), (-left[0], left[1:]))
        self.assertGreater(right[0], 0.0)
        for model in SCANNERS[1:]:
            with self.subTest(model):
                self.assertEqual(held_places(camp.sidecar(model)), first)


class TheDeviceChecksFail(unittest.TestCase):
    """Each rule of this module on an input made to break it (the shared ones are broken in their own modules)."""

    def test_a_model_and_a_row_that_do_not_meet(self):
        self.assertEqual(table_faults(["SG_A"], {"SG_A": ()}, ({"SG_A": 1},)), [])
        self.assertEqual(len(table_faults(["SG_New"], {"SG_Gone": ()}, ({"SG_Typo": 1},))), 3)

    def test_grips_too_short_too_thick_and_not_there(self):
        grips = [((0.0, 0.0, 0.05), Z)]
        def bar(width, height, deep=None):
            half = (deep or width) / 2
            return nature.box((-width / 2, 0.0, -half), (width / 2, height, half))
        self.assertEqual(grip_faults(bar(0.035, 0.11), grips), [])
        self.assertTrue(grip_faults(bar(0.035, 0.07), grips))
        self.assertTrue(grip_faults(bar(0.06, 0.11), grips))
        self.assertTrue(grip_faults(bar(0.012, 0.11), grips))
        self.assertTrue(grip_faults(bar(0.035, 0.11, deep=0.07), grips))
        self.assertTrue(grip_faults(bar(0.035, 0.11), [((0.3, 0.0, 0.05), Z)]))

    def test_a_pistol_without_a_grip_and_a_lid_without_a_rim(self):
        self.assertEqual(len(ungripped(["SG_BeamPistol_09", "SG_Scanner_09"], {})), 1)
        self.assertEqual(len(unrimmed([{"id": "SG_A", "parts": {"Lid": {}, "Fan": {}}}], {})), 1)

    def test_a_lid_that_floats_and_a_rim_on_one_side(self):
        rim = shut_lids.box_rim((-0.04, -0.04, 0.02), (0.04, 0.04, 0.02))

        def slab(low, high):
            return [tuple((x, -z, y) for x, y, z in t) for t in nature.box((-0.05, low, -0.05), (0.05, high, 0.05))]

        def faults(height, points):
            entry = {"kind": "hinge", "axis": "x", "limit": -90, "rest": 0, "pivot": (0.0, 0.05, 0.02)}
            return shut_lids.shut_faults({"Lid": slab(height, height + 0.01)}, slab(0.0, 0.02), {"Lid": entry}, {"Lid": points})

        self.assertEqual(faults(0.0198, rim), [])
        self.assertTrue(faults(0.023, rim))
        self.assertTrue(faults(0.0198, [(x / 4, y, z) for x, y, z in rim]))
        self.assertTrue(faults(0.0198, rim[:3]))

    def test_a_light_with_nothing_lit_by_it(self):
        cell = peoplerig.PALETTE.index("glow_cyan")
        tris = nature.box((0.0, 0.0, 0.0), (0.01, 0.01, 0.01))
        cells = [(cell % 16, cell // 16)] * len(tris)
        def found(x):
            return {"emitters": {"Light_A": {"kind": "light", "position": [x, 0.0, 0.005]}}}
        self.assertEqual(light_faults(tris, cells, found(0.02)), [])
        self.assertTrue(light_faults(tris, cells, found(0.2)))

    def test_a_light_nobody_meant_and_one_missing(self):
        light = {"kind": "light", "position": [0.0, 0.0, 0.05]}
        points = [(0.0, 0.0, 0.0), (0.1, 0.1, 0.1)]
        self.assertEqual(camp.fitting_faults({"emitters": {"Light_A": light}}, fittings("Light_A"), points), [])
        self.assertTrue(camp.fitting_faults({"emitters": {"Light_A": light}}, fittings(""), points))
        self.assertTrue(camp.fitting_faults({}, fittings("Light_A"), points))

    def test_a_moving_part_missing(self):
        self.assertEqual(part_faults({"Lid": []}, "Lid"), [])
        self.assertTrue(part_faults({}, "Lid"))

    def test_a_gateway_with_no_way_through(self):
        post = nature.box((0.6, -0.1, 0.0), (0.8, 0.1, 2.5))
        self.assertEqual(opening_faults(post + nature.box((-0.8, -0.1, 0.0), (0.8, 0.1, 0.1))), [])
        self.assertTrue(opening_faults(post + nature.box((-0.8, -0.1, 1.0), (0.8, 0.1, 1.2))))
        self.assertTrue(opening_faults(nature.box((-0.2, -0.1, 0.0), (0.2, 0.1, 2.5))))

    def test_a_sheet_that_stays_in_the_way(self):
        def sheet(top):
            return nature.box((-0.5, -0.01, top - 2.5), (0.5, 0.01, top))
        self.assertEqual(opening_faults([], sheet(0.0)), [])
        self.assertTrue(opening_faults([], sheet(0.16)))

    def test_a_body_color_and_a_light_left_as_built(self):
        shares = {"pine": 0.1, "black": 0.2, "glow_red": 0.3, "rust_dark": 0.01}
        spec = {"parts": {"Hide": "leaf_dark"}, "presets": {}}
        self.assertEqual(len(left_behind(shares, spec, ("black",))), 1)
        self.assertEqual(left_behind(shares, {"parts": {"Hide": ("leaf_dark", "pine")}}, ("black",)), [])
        self.assertEqual(len(lights_left_on(shares, spec)), 1)
        lit = {"parts": {"Lights": "glow_red"}, "presets": {"Unlit": {"set": {"Lights": "glow_red"}}}}
        self.assertEqual(len(lights_left_on(shares, lit)), 1)
        lit["presets"]["Unlit"]["set"]["Lights"] = "screen"
        self.assertEqual(lights_left_on(shares, lit), [])

    def test_a_kind_without_a_ceiling_takes_no_triangles(self):
        self.assertTrue(camp.size_and_count_faults(nature.box((0, 0, 0), (1, 1, 1)), (1, 1, 1), ceiling("gadget/new")))


if __name__ == "__main__":
    unittest.main()
