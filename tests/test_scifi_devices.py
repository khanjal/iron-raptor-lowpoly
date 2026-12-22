"""The sci-fi gadgets (SG_; docs/assets/briefs/gadgets.md) as they are on the site: closed, held up, free of flicker and slivers, their
brief's size, within their triangles, moving parts clear all the way, grips a hand fits, and only the lights and sounds each one should have.

A further family (AD_, ML_) adds its id prefix to PREFIXES and its rows to SIZES, FITTINGS and, where it has them, GRIPS; a new kind of
type adds its ceiling to CEILINGS. The models are checked in a few worker processes, as the moving parts alone take half a minute.
"""
import os
import unittest
from concurrent.futures import ProcessPoolExecutor

from tests import glbflicker
from tests import test_camping as camp
from tests import test_nature as nature
from tests.test_outdoor_doors import load

PREFIXES = ("SG_",)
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
}
# the most triangles, by the type after "sci-fi/"
CEILINGS = {
    **{f"gadget/{kind}": 1200 for kind in ("scanner", "medical", "goggles", "communicator", "earpiece", "translator", "stun", "shield",
                                           "grenade", "trap")},
    "gadget/beam": 1800, "gadget/launcher": 1800,
    **{f"gadget/{kind}": 2000 for kind in ("tracker", "drone", "projector", "wrist", "tool", "kit", "power")},
}
# the grips: (a point inside, Blender axes, metres; the axis the grip runs along)
THICK = (0.028, 0.042)
LENGTH = 0.095
SLACK = 0.002       # m: what a measured grip may miss by; a raked one measures a little off
X, Z = 0, 2
GRIPS = {
    "SG_Scanner_01": [((0.0, 0.023, 0.096), Z)], "SG_Scanner_03": [((0.0, 0.0, 0.087), Z)],
    "SG_StunPistol_01": [((0.0, 0.05, 0.07), Z)], "SG_StunBaton_01": [((0.0, 0.0, 0.12), Z)],
    "SG_BeamPistol_01": [((0.0, 0.072, 0.078), Z)], "SG_Injector_01": [((0.0, 0.023, 0.07), Z)],
    "SG_BeamRifle_01": [((0.0, 0.08, 0.09), Z), ((0.0, -0.13, 0.10), Z)],
    "SG_NetLauncher_01": [((0.0, 0.135, 0.08), Z), ((0.0, -0.065, 0.08), Z)],
    "SG_GrappleLauncher_01": [((0.0, 0.133, 0.08), Z), ((0.0, -0.07, 0.08), Z)],
    "SG_MultiTool_01": [((0.0, 0.0, 0.095), Z)], "SG_PlasmaCutter_01": [((-0.105, 0.006, 0.09), Z)],
    "SG_GripClamp_01": [((0.0, 0.0, 0.282), X)], "SG_ShieldEmitter_01": [((-0.135, 0.064, 0.40), Z)],
    "SG_Tracker_01": [((-0.14, 0.0, 0.08), Z), ((0.14, 0.0, 0.08), Z)],
}
# the lights and sounds of each model (no switches or traits so far); a model not named here has none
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
}
# parts that move with another one (the GLB nests them; the sidecar does not say): {model: ((carrier, rider),)}
RIDDEN = {}
WORKERS = min(4, os.cpu_count() or 1)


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


def hand_fits(points, axis):
    others = [span(points, k) for k in range(3) if k != axis]
    return span(points, axis) >= LENGTH - SLACK and THICK[0] - SLACK <= min(others) <= THICK[1] + SLACK


def surrounds(points, point):
    """Whether the box of `points` holds `point`."""
    return all(min(p[k] for p in points) <= point[k] <= max(p[k] for p in points) for k in range(3))


def grip_faults(tris, grips):
    """The grips no hand fits: tris in glTF axes, a grip being a solid round its point."""
    found = [[(x, -z, y) for t in solid for x, y, z in t] for solid in nature.solids(nature.welded(tris))]
    return [f"no grip a hand fits at {point}" for point, axis in grips
            if not any(hand_fits(s, axis) for s in found if surrounds(s, point))]


def fittings(labels):
    return dict.fromkeys(labels.split()), []


def check(asset):
    """Everything wrong with one model, by rule."""
    model = asset["id"]
    tris, colours = camp.read_model(asset)
    sound = camp.held_faults(tris, colours) + nature.slivers(nature.welded(tris)) + glbflicker.flicker(list(zip(colours, tris)))
    kind = asset["type"].removeprefix("sci-fi/")
    found = camp.sidecar(model)
    points = [(x, -z, y) for t in tris for x, y, z in t]
    return {
        "sound": sound,
        "size": camp.size_and_count_faults(tris, SIZES.get(model, (None, None, None)), CEILINGS.get(kind, 0)),
        "moving": camp.hinge_faults(*load(model), ridden=RIDDEN.get(model, ())) if asset["parts"] else [],
        "grips": grip_faults(tris, GRIPS.get(model, ())),
        "fittings": camp.fitting_faults(found, fittings(FITTINGS.get(model, "")), points),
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
        self.assertEqual(table_faults([a["id"] for a in devices()], SIZES, (GRIPS, FITTINGS, RIDDEN)), [])

    def test_models_are_sound(self):
        self.rule("sound")

    def test_sizes_and_triangles(self):
        self.rule("size")

    def test_moving_parts_clear_their_travel(self):
        self.rule("moving")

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
        def bar(width, height):
            return nature.box((-width / 2, 0.0, -width / 2), (width / 2, height, width / 2))
        self.assertEqual(grip_faults(bar(0.035, 0.11), grips), [])
        self.assertTrue(grip_faults(bar(0.035, 0.07), grips))
        self.assertTrue(grip_faults(bar(0.06, 0.11), grips))
        self.assertTrue(grip_faults(bar(0.012, 0.11), grips))
        self.assertTrue(grip_faults(bar(0.035, 0.11), [((0.3, 0.0, 0.05), Z)]))

    def test_a_light_nobody_meant_and_one_missing(self):
        light = {"kind": "light", "position": [0.0, 0.0, 0.05]}
        points = [(0.0, 0.0, 0.0), (0.1, 0.1, 0.1)]
        self.assertEqual(camp.fitting_faults({"emitters": {"Light_A": light}}, fittings("Light_A"), points), [])
        self.assertTrue(camp.fitting_faults({"emitters": {"Light_A": light}}, fittings(""), points))
        self.assertTrue(camp.fitting_faults({}, fittings("Light_A"), points))

    def test_a_kind_without_a_ceiling_takes_no_triangles(self):
        self.assertTrue(camp.size_and_count_faults(nature.box((0, 0, 0), (1, 1, 1)), (1, 1, 1), CEILINGS.get("gadget/new", 0)))


if __name__ == "__main__":
    unittest.main()
