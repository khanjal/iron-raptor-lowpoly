"""The sci-fi gadgets (SG_; docs/assets/briefs/gadgets.md), alien devices (AD_; alien-devices.md) and laboratory
pieces (ML_; mad-lab.md) as they are on the site: closed, held up, free of flicker and slivers, their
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
from tests.test_roadside import wall_faults

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import catalog  # noqa: E402
import paints  # noqa: E402

LAB = "ML_"
PREFIXES = ("SG_", "AD_", LAB)
# those whose moving parts and color sections are tabled here too
TABLED = ("AD_", LAB)
# the names every laboratory piece that glows has: a section and a preset
LIGHTS, UNLIT = "Lights", "Unlit"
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
    # laboratory
    "ML_TeslaCoil_01": (1.10, 1.10, 2.30), "ML_TeslaCoil_02": (0.42, 0.32, 0.62), "ML_JacobsLadder_01": (0.36, 0.30, 1.00),
    "ML_PlasmaGlobe_01": (0.28, 0.28, 0.38), "ML_VanDeGraaff_01": (0.60, 0.30, 0.72), "ML_KnifeSwitch_01": (0.45, 0.39, 0.65),
    "ML_KnifeSwitch_02": (1.20, 0.26, 0.90), "ML_WallLever_01": (0.24, 0.30, 0.60), "ML_FuseBoard_01": (0.70, 0.18, 0.80),
    "ML_GaugePanel_01": (0.90, 0.20, 0.70), "ML_Generator_01": (1.70, 0.90, 1.30), "ML_BatteryBank_01": (1.10, 0.45, 0.95),
    "ML_ValveRack_01": (0.70, 0.40, 1.60), "ML_LightningRod_01": (1.00, 1.00, 3.20),
    "ML_DistillingSet_01": (0.95, 0.35, 0.60), "ML_Flasks_01": (0.40, 0.18, 0.26), "ML_Flasks_02": (0.24, 0.24, 0.40),
    "ML_TestTubes_01": (0.30, 0.10, 0.20), "ML_Retort_01": (0.50, 0.22, 0.42), "ML_Burette_01": (0.24, 0.18, 0.80),
    "ML_Vat_01": (1.20, 1.20, 1.10), "ML_Carboy_01": (0.42, 0.42, 0.62), "ML_Bottles_01": (0.42, 0.16, 0.26),
    "ML_Bottles_02": (0.55, 0.40, 0.18), "ML_ChemShelf_01": (1.10, 0.32, 1.80), "ML_ChemShelf_02": (1.10, 0.60, 1.70),
    "ML_BrainJar_01": (0.30, 0.30, 0.46), "ML_EyesJar_01": (0.18, 0.18, 0.28), "ML_SpecimenTank_01": (1.10, 1.10, 2.40),
    "ML_SpecimenTank_02": (1.10, 1.10, 2.40), "ML_SpecimenTank_03": (1.40, 1.40, 2.40),
    "ML_OperatingTable_01": (0.90, 2.10, 1.10), "ML_ElectrodeHelmet_01": (0.36, 0.34, 0.46),
    "ML_SwapHelmets_01": (2.40, 1.00, 1.70), "ML_HandDome_01": (0.20, 0.20, 0.32), "ML_Cage_01": (0.50, 0.40, 0.55),
    "ML_Cage_02": (1.20, 1.20, 2.20), "ML_BitingPlant_01": (0.60, 0.60, 1.10), "ML_RayGun_01": (0.90, 1.50, 1.60),
    "ML_ShrinkRay_01": (1.10, 1.60, 2.00), "ML_TimeChair_01": (1.40, 1.60, 1.90), "ML_Transporter_01": (1.50, 1.50, 2.60),
    "ML_Transporter_02": (1.50, 1.50, 2.60), "ML_Robot_01": (0.90, 0.90, 1.90), "ML_ControlDesk_01": (1.80, 0.80, 1.35),
    "ML_ControlDesk_02": (0.70, 0.60, 1.25), "ML_ReelComputer_01": (0.80, 0.65, 1.85),
    "ML_Oscilloscope_01": (0.32, 0.44, 0.36), "ML_RadarScope_01": (0.60, 0.60, 1.20), "ML_Periscope_01": (0.70, 0.50, 2.50),
    "ML_WeatherMachine_01": (1.30, 1.10, 2.20), "ML_Chalkboard_01": (1.80, 0.60, 1.90), "ML_Workbench_01": (1.80, 0.75, 0.92),
    "ML_SkullCandle_01": (0.18, 0.22, 0.30), "ML_SecretDoor_01": (1.20, 0.50, 2.20),
}
# the most triangles, by the type after "sci-fi/"
CEILINGS = {
    **{f"gadget/{kind}": 1200 for kind in ("scanner", "medical", "goggles", "communicator", "earpiece", "translator", "stun", "shield",
                                           "grenade", "trap")},
    "gadget/beam": 1800, "gadget/launcher": 1800,
    **{f"gadget/{kind}": 2000 for kind in ("tracker", "drone", "projector", "wrist", "tool", "kit", "power")},
}
# alien devices: held in a hand, a gateway, or anything else (a floor or table piece)
HAND_KINDS = ("jar", "injector", "shard", "probe", "blaster", "medallion")
TECH_HAND, TECH_PIECE, TECH_GATEWAY = 1200, 2500, 3000
# laboratory: the eight big machines, the table and wall pieces; anything else stands on the floor
LAB_BIG = tuple(f"ML_{n}" for n in ("RayGun_01", "ShrinkRay_01", "TimeChair_01", "Transporter_01", "Transporter_02", "Robot_01",
                                   "WeatherMachine_01", "SwapHelmets_01"))
LAB_SMALL = tuple(f"ML_{n}" for n in (
    "TeslaCoil_02", "JacobsLadder_01", "PlasmaGlobe_01", "VanDeGraaff_01", "KnifeSwitch_01", "WallLever_01",
    "DistillingSet_01", "Flasks_01", "Flasks_02", "TestTubes_01", "Retort_01", "Burette_01",
    "Bottles_01", "Bottles_02", "BrainJar_01", "EyesJar_01", "ElectrodeHelmet_01", "HandDome_01", "Cage_01", "Oscilloscope_01",
    "SkullCandle_01"))
LAB_BIG_MOST, LAB_PIECE, LAB_SMALL_MOST = 4000, 2500, 1200
# hung on a wall: the back is at y = 0 and the origin at the mount's middle; the three big boards count as floor pieces for triangles
LAB_WALL = tuple(f"ML_{n}" for n in ("KnifeSwitch_01", "KnifeSwitch_02", "WallLever_01", "FuseBoard_01", "GaugePanel_01"))
# the names a light of each glowing swatch may have
SAME_HUE = {"glow_amber": ("amber", "warm", "flame"), "glow_cyan": ("cool",), "glow_green": ("green",), "glow_red": ("red", "flame"),
            "glow_violet": ("violet",), "glow_white": ("cool", "warm")}
MOST_SECTIONS = 5
# switches may also control the building's own circuits
BUILDING = ("power", "room_lights")
# the opening a gateway leaves clear, and how high its sill may be
OPENING = (1.0, 2.0)
SILL = 0.3
STOWED = 0.01          # m: how high a slid-away sheet of light may still reach, under every sill
# swatches of the base look that no section paints, by family: screens and soot, a sleeper, eggs and flame
LEFT = {"AD_Grey": ("black", "shadow"), "AD_Reptilian": ("black", "cream", "egg_brown", "food_orange"),
        # soil, switched-off screens and the whites of eyes
        "ML_BitingPlant": ("dirt",), "ML_Oscilloscope": ("screen",), "ML_RadarScope": ("screen",), "ML_EyesJar": ("label_white",)}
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
    "ML_Periscope_01": [((-0.295, 0.0, 1.48), X), ((0.295, 0.0, 1.48), X)],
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
# laboratory: points where each shut door, lid and drawer front meets its frame
SHUT.update({
    "ML_Cage_01": {"Door": [(-0.127, -0.191, 0.117), (0.1225, -0.191, 0.317), (0.1225, -0.191, 0.053), (-0.087, -0.191, 0.3184),
        (0.1165, -0.191, 0.185), (0, -0.191, 0.0575), (-0.1165, -0.191, 0.218), (0.029, -0.191, 0.3125), (-0.087, -0.191, 0.0516),
        (0.1195, -0.191, 0.119), (0.1195, -0.191, 0.251), (0.058, -0.191, 0.0516)]},
    "ML_Cage_02": {"Door": [(-0.3418, -0.586, 0.335), (0.315, -0.586, 1.952), (0.315, -0.586, 1.008), (-0.318, -0.586, 1.5),
        (0.318, -0.586, 0.15), (-0.315, -0.586, 0.968), (-0.1575, -0.586, 1.952), (0.304, -0.586, 1.5), (0.304, -0.586, 0.6), (-0,
        -0.586, 0.212), (-0.304, -0.586, 0.6), (-0.3418, -0.586, 1.765)]},
    "ML_SpecimenTank_02": {"Door": [(-0.3472, -0.4119, 0.665), (0.317, -0.3798, 2.015), (0.2729, -0.4105, 1.2), (-0.3264, -0.3959,
        1.6282), (0.317, -0.3798, 0.47), (-0.3467, -0.4114, 1.175), (-0.1167, -0.4789, 2.015), (-0.0428, -0.491, 0.47), (-0.3472,
        -0.3924, 1.945), (0.1167, -0.4789, 1.9345), (-0.2512, -0.4265, 0.471), (0.1478, -0.4706, 0.558)]},
    "ML_EyesJar_01": {"Lid": [(-0.069, 0, 0.2367), (0.069, 0, 0.2367), (-0, -0.069, 0.2367), (0, 0.069, 0.2367), (-0.0471, -0.0471,
        0.2367), (-0.0471, 0.0471, 0.2367), (0.0471, -0.0471, 0.2367), (0.0471, 0.0471, 0.2367), (-0.0621, -0.0259, 0.2367),
        (-0.0621, 0.0259, 0.2367), (-0.0259, -0.0621, 0.2367), (-0.0259, 0.0621, 0.2367)]},
    "ML_Workbench_01": {"Drawer1": [(-0.232, -0.2597, 0.677), (0.258, -0.2597, 0.812), (-0.222, -0.2597, 0.822), (0.2505, -0.2597,
        0.6695), (-0.232, -0.2597, 0.7445), (0.258, -0.2597, 0.7445), (0.258, -0.2597, 0.7107), (-0.232, -0.2597, 0.7107), (-0.232,
        -0.2597, 0.7782), (0.258, -0.2597, 0.7782), (-0.232, -0.2597, 0.7276), (-0.232, -0.2597, 0.7951)], "Drawer2": [(0.262,
        -0.2597, 0.677), (0.742, -0.2597, 0.812), (0.732, -0.2597, 0.667), (0.2695, -0.2597, 0.8195), (0.262, -0.2597, 0.7445),
        (0.742, -0.2597, 0.7445), (0.742, -0.2597, 0.7107), (0.262, -0.2597, 0.7107), (0.262, -0.2597, 0.7782), (0.742, -0.2597,
        0.7782), (0.262, -0.2597, 0.7276), (0.262, -0.2597, 0.7951)]},
    "ML_Robot_01": {"ChestDoor": [(-0.168, -0.3327, 1.02), (0.168, -0.3327, 1.02), (0, -0.3327, 0.852), (0, -0.3327, 1.188),
        (-0.1147, -0.3327, 0.9053), (0.1147, -0.3327, 0.9053), (-0.1147, -0.3327, 1.1347), (0.1147, -0.3327, 1.1347), (-0.1511,
        -0.3327, 1.083), (0.1511, -0.3327, 1.083), (-0.063, -0.3327, 0.8689), (-0.063, -0.3327, 1.1711)]},
    "ML_SecretDoor_01": {"Bookcase": [(-0.495, 0.16, 0.2887), (0.472, 0.16, 1.7513), (-0.495, 0.16, 1.5075), (0.472, 0.16, 0.5325),
        (-0.4731, 0.16, 1.02), (0.457, 0.16, 1.02), (-0.495, 0.16, 0.7762), (-0.4731, 0.16, 0.5325), (-0.4731, 0.16, 1.7512),
        (0.457, 0.16, 1.5075), (0.472, 0.16, 1.2638), (0.457, 0.16, 0.2888)]},
})
LIDS = ("Lid", "Door", "ChestDoor", "Bookcase", "Drawer", "Drawer1", "Drawer2", "Cap", "Hood", "Front")          # a moving part of one of these names must have a row in SHUT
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
    # laboratory
    "ML_Burette_01": "Sound_Drip", "ML_DistillingSet_01": "Light_Flame Sound_Bubble",
    "ML_ElectrodeHelmet_01": "Light_Crown Sound_Hum", "ML_Retort_01": "Light_Flame Sound_Bubble",
    "ML_JacobsLadder_01": "Light_Arc Sound_Buzz Switch_Power", "ML_BatteryBank_01": "Sound_Hum Switch_Power",
    "ML_TeslaCoil_01": "Light_Spark Sound_Zap Switch_Power", "ML_TeslaCoil_02": "Light_Spark Sound_Zap Switch_Power",
    "ML_ControlDesk_01": "Light_Lamps Sound_Hum Switch_Power", "ML_ControlDesk_02": "Light_Ready Switch_Wheel",
    "ML_SkullCandle_01": "Light_Flame", "ML_SecretDoor_01": "Light_Candle Sound_Clunk Switch_Arm",
    "ML_Generator_01": "Light_Spark Sound_Hum Switch_Crank", "ML_VanDeGraaff_01": "Light_Spark Sound_Zap Switch_Power",
    "ML_Flasks_02": "Light_Flame Sound_Bubble", "ML_Oscilloscope_01": "Light_Screen Switch_Power",
    "ML_Periscope_01": "Light_Ready Switch_Handle", "ML_RadarScope_01": "Light_Screen Sound_Hum Switch_Power",
    "ML_PlasmaGlobe_01": "Light_Glow Sound_Hum Switch_Power", "ML_ReelComputer_01": "Light_Lamps Sound_Hum Switch_Power",
    "ML_ShrinkRay_01": "Light_Ray Sound_Hum Switch_Power",
    "ML_SwapHelmets_01": "Light_Arc Sound_Zap Sound_Clunk Switch_Power",
    "ML_TimeChair_01": "Light_Crown Sound_Hum Switch_Power", "ML_WeatherMachine_01": "Light_Fire Sound_Steam Switch_Wheel",
    "ML_LightningRod_01": "Light_Strike Sound_Zap Switch_Winch", "ML_FuseBoard_01": "Switch_Fuse",
    "ML_GaugePanel_01": "Sound_Hiss Switch_Wheel", "ML_BitingPlant_01": "Sound_Snap",
    "ML_ValveRack_01": "Light_Valves Sound_Hum Switch_Power", "ML_Robot_01": "Light_Eyes Sound_Hum Switch_Power",
    "ML_BrainJar_01": "Light_Lamps Sound_Bubble", "ML_HandDome_01": "Light_Sparks Sound_Zap",
    "ML_KnifeSwitch_01": "Switch_Main Sound_Clunk", "ML_KnifeSwitch_02": "Light_Lamp Switch_Main Sound_Clunk",
    "ML_WallLever_01": "Switch_Power Sound_Clunk", "ML_SpecimenTank_01": "Light_Glow Sound_Bubble",
    "ML_SpecimenTank_02": "Light_Line", "ML_SpecimenTank_03": "Sound_Drip Light_Glow",
    "ML_Transporter_01": "Light_Beam Sound_Hum Switch_Power", "ML_Transporter_02": "Light_Arrival Sound_Zap Switch_Power",
    "ML_Vat_01": "Light_Brew Light_Flame Sound_Bubble", "ML_RayGun_01": "Light_Ruby Sound_Hum Switch_Power",
}
# parts that move with another one (the GLB nests them; the sidecar does not say): {model: ((carrier, rider),)}
RIDDEN = {"ML_RayGun_01": (("Yaw", "Barrel"),)}
# the moving parts of each alien device; a model not named here has none
MOVES = {
    "AD_EnergyVessel_01": "Cap", "AD_EnergyGate_01": "Field", "AD_GreyTable_01": "Arm", "AD_GreyCase_01": "Lid",
    "AD_GreyPod_01": "Front", "AD_InsectoidResinJar_01": "Cap", "AD_NordicMedallion_01": "Lid", "AD_NordicGate_01": "Field",
    "AD_ReptilianConsole_01": "LeverLeft LeverRight", "AD_ReptilianIncubator_01": "Hood", "AD_ReptilianBlaster_01": "Trigger",
    "AD_ReptilianGate_01": "Field", "AD_ShadowLantern_01": "Bail", "AD_ShadowCoffin_01": "Lid", "AD_ShadowGate_01": "Field",
    # laboratory
    "ML_Burette_01": "Tap", "ML_Cage_01": "Door", "ML_Cage_02": "Door", "ML_ControlDesk_01": "Lever1 Lever2 Lever3",
    "ML_ControlDesk_02": "Wheel", "ML_SecretDoor_01": "Bookcase CandleArm", "ML_Chalkboard_01": "Board",
    "ML_Workbench_01": "Drawer1 Drawer2 Vise", "ML_Generator_01": "Flywheel", "ML_VanDeGraaff_01": "Crank",
    "ML_Periscope_01": "Handle1 Handle2", "ML_ReelComputer_01": "Reel1 Reel2", "ML_ShrinkRay_01": "Head Lever",
    "ML_SwapHelmets_01": "HelmetLeft HelmetRight Switch", "ML_TimeChair_01": "Dial Lever", "ML_WeatherMachine_01": "Cups",
    "ML_LightningRod_01": "Winch", "ML_GaugePanel_01": "Valve1 Valve2", "ML_BitingPlant_01": "Jaw",
    "ML_Robot_01": "ChestDoor", "ML_EyesJar_01": "Lid", "ML_KnifeSwitch_01": "Blades",
    "ML_KnifeSwitch_02": "Blade1 Blade2 Blade3", "ML_WallLever_01": "Lever", "ML_OperatingTable_01": "Top Wheel",
    "ML_SpecimenTank_02": "Door", "ML_Transporter_01": "Lever", "ML_RayGun_01": "Yaw Barrel",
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


def ceiling_of(model, kind):
    if not model.startswith(LAB):
        return ceiling(kind)
    if model in LAB_BIG:
        return LAB_BIG_MOST
    return LAB_SMALL_MOST if model in LAB_SMALL else LAB_PIECE


def section_faults(shares, spec):
    """A laboratory piece's color sections: no more than MOST_SECTIONS, and where it glows a Lights section and an Unlit preset."""
    out = [] if len(spec["parts"]) <= MOST_SECTIONS else [f"{len(spec['parts'])} sections"]
    if any(name.startswith("glow_") for name in shares):
        out += [] if LIGHTS in spec["parts"] else ["glows and has no Lights section"]
        out += [] if UNLIT in spec["presets"] else ["glows and has no Unlit preset"]
    return out


def hue_faults(tris, cells, found):
    """The lights whose color is not that of a glowing face beside them; arguments as light_faults has them."""
    names = [peoplerig.PALETTE[row * 16 + column] for column, row in cells]
    glowing = [(t, name) for t, name in zip(tris, names) if name in SAME_HUE]
    out = []
    for label, entry in (found.get("emitters") or {}).items():
        if entry["kind"] == "light":
            x, y, z = entry["position"]
            near = {name for t, name in glowing if distance((x, z, -y), t) <= NEAR_LIGHT}
            if near and not any(entry["colour"] in SAME_HUE[name] for name in near):
                out.append(f"{label} is {entry['colour']} beside {sorted(near)}")
    return out


def without_building(found):
    """The sidecar with the building's circuits out of what each switch controls, as they are no emitter of the model."""
    emitters = {label: {**entry, "controls": [c for c in entry.get("controls", ()) if c not in BUILDING]}
                for label, entry in (found.get("emitters") or {}).items()}
    return {**found, "emitters": emitters}


def on_floor(tris):
    """A wall piece turned over onto its back, so that the wall is its floor; glTF axes."""
    return [tuple((x, z, -y) for x, y, z in t) for t in tris]


def sound_faults(tris, colours):
    return camp.held_faults(tris, colours) + nature.slivers(nature.welded(tris)) + glbflicker.flicker(list(zip(colours, tris)))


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
    """What a tabled device's color sections and presets leave as built and should not."""
    model = asset["id"]
    if model not in catalog.PAINTS:
        return ["has no paints"]
    area = paints.surface_by_swatch(nature.ROOT / "site" / asset["glb"])
    total = sum(area.values())
    shares = {peoplerig.PALETTE[swatch]: size / total for swatch, size in area.items()}
    family = next((name for name in LEFT if model.startswith(name)), None)
    spec = catalog.PAINTS[model]
    extra = section_faults(shares, spec) if model.startswith(LAB) else []
    return left_behind(shares, spec, LEFT.get(family, ())) + lights_left_on(shares, spec) + extra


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


def fittings(labels):
    return dict.fromkeys(labels.split()), []


def check(asset):
    """Everything wrong with one model, by rule."""
    model = asset["id"]
    tris, colours = camp.read_model(asset)
    if model in LAB_WALL:
        sound = sound_faults(on_floor(tris), colours) + wall_faults(tris)
    else:
        sound = sound_faults(tris, colours)
    kind = asset["type"].removeprefix("sci-fi/")
    found = camp.sidecar(model)
    points = [(x, -z, y) for t in tris for x, y, z in t]
    gate = kind.endswith("/gateway")
    parts, body, spec = load(model) if asset["parts"] or gate else ({}, [], {})          # a still model may have no sidecar
    return {
        "sound": sound,
        "size": camp.size_and_count_faults(tris, SIZES.get(model, (None, None, None)), ceiling_of(model, kind)),
        "parts": part_faults(parts, MOVES.get(model, "")) if model.startswith(TABLED) else [],
        "opening": opening_faults(body, [t for role in parts for t in posed(parts[role], spec[role], 1.0)]) if gate else [],
        "paint": paint_faults(asset) if model.startswith(TABLED) else [],
        "moving": camp.hinge_faults(parts, body, spec, lap=LAP.get(model, 0.0), ridden=RIDDEN.get(model, ())) if asset["parts"] else [],
        "lids": shut_lids.shut_faults(*load(model), SHUT[model]) if model in SHUT else [],
        "lights": light_faults(tris, colours, found) + (hue_faults(tris, colours, found) if model.startswith(LAB) else []),
        "grips": grip_faults(tris, GRIPS.get(model, ())),
        "fittings": camp.fitting_faults(without_building(found), fittings(FITTINGS.get(model, "")), points),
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

    def test_a_laboratory_piece_has_its_own_ceiling(self):
        self.assertEqual(ceiling_of("ML_Robot_01", "laboratory/robot"), LAB_BIG_MOST)
        self.assertEqual(ceiling_of("ML_Flasks_01", "laboratory/glassware"), LAB_SMALL_MOST)
        self.assertEqual(ceiling_of("ML_Vat_01", "laboratory/vat"), LAB_PIECE)

    def test_too_many_sections_and_a_glow_that_cannot_be_put_out(self):
        many = {"parts": dict.fromkeys("abcdef", "pine"), "presets": {}}
        self.assertEqual(len(section_faults({"pine": 1.0}, many)), 1)
        self.assertEqual(len(section_faults({"glow_red": 1.0}, {"parts": {"Eye": "glow_red"}, "presets": {}})), 2)
        self.assertEqual(section_faults({"glow_red": 1.0}, {"parts": {LIGHTS: "glow_red"}, "presets": {UNLIT: {}}}), [])

    def test_a_light_of_another_color_than_its_face(self):
        cell = peoplerig.PALETTE.index("glow_green")
        tris = nature.box((0.0, 0.0, 0.0), (0.01, 0.01, 0.01))
        cells = [(cell % 16, cell // 16)] * len(tris)

        def found(colour):
            return {"emitters": {"Light_A": {"kind": "light", "position": [0.02, 0.0, 0.005], "colour": colour}}}
        self.assertEqual(hue_faults(tris, cells, found("green")), [])
        self.assertTrue(hue_faults(tris, cells, found("cool")))

    def test_a_wall_piece_is_turned_onto_its_back(self):
        board = nature.box((-0.2, -0.3, 0.0), (0.2, 0.3, 0.05))
        self.assertEqual(sound_faults(on_floor(board), [(0, 0)] * len(board)), [])
        self.assertTrue(sound_faults(board, [(0, 0)] * len(board)))

    def test_the_building_circuits_are_no_emitters(self):
        found = {"emitters": {"Switch_A": {"kind": "switch", "controls": ["power", "Arc"]}}}
        self.assertEqual(without_building(found)["emitters"]["Switch_A"]["controls"], ["Arc"])

    def test_a_kind_without_a_ceiling_takes_no_triangles(self):
        self.assertTrue(camp.size_and_count_faults(nature.box((0, 0, 0), (1, 1, 1)), (1, 1, 1), ceiling("gadget/new")))


if __name__ == "__main__":
    unittest.main()
