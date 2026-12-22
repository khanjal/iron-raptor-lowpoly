"""No face of an appliance, fixture or game machine flickers against another of a different colour in the same plane, shut or open
(see tests/glbflicker.py)."""
import unittest

from tests import glbrig
from tests.glbflicker import flicker
from tests.test_flush_marks import MODELS, triangles

NAMES = """
    GI_Fridge_01 GI_Fridge_Modern_01 GI_Fridge_Dispenser_01 GI_Fridge_Retro_01 GI_Fridge_Damaged_01 GI_Stove_01 GI_Microwave_01
    GI_Toaster_01 GI_Counter_Kitchen_01 GI_BreadBox_01 GI_Washer_01 GI_Dryer_01 GH_Sink_Kitchen_01 GH_Toilet_01 GH_Tub_01 GH_Sink_Bath_01
    GH_Shower_01 GH_Mirror_01 GH_TowelRail_01 GH_Fireplace_01 GH_WoodStove_01 GH_Boiler_01 GH_WaterHeater_01 GH_Radiator_01
    GH_AirConditioner_01 GI_FuseBox_01 GI_VendingMachine_01 GI_Cooler_01 GI_Dumpster_01 GI_TrashCan_01 GH_CoffeeMachine_01 GH_Jukebox_01
    GH_ArcadeUpright_01 GH_ArcadeCocktail_01 GH_Pinball_01 GH_LabBench_01 GH_ServerRack_01 GH_Microscope_01 GO_Copier_01
    GO_Printer_Desktop_01 GO_WaterCooler_01 GO_Shredder_01 GL_BareBulb_01 GL_PoleLamp_01 GL_FloodlightStand_01 GL_ServiceEntry_01
    GL_UtilityPole_01 GL_UtilityPoleCorner_01 GL_UtilityPoleTransformer_01 GH_ArcadeUpright_02 GH_ArcadeUpright_03 GH_ArcadeUpright_04
    GH_ArcadeUpright_05 GH_ArcadeRacer_01 GH_Pinball_02 GH_Pinball_03 GH_AirHockey_01 GH_ClawMachine_01 GH_SkeeBall_01
""".split()
COVERS = ("Door", "Lid")                                               # left out to look at what they hide


def views(path):
    """The model shut, with its doors and lids gone, with its drawers gone too, and each moving part on its own (as seen pulled out)."""
    names = [node.get("name", "") for node in glbrig.read(path)[0]["nodes"]]
    covers = {name for name in names if name.startswith(COVERS)}
    drawers = covers | {name for name in names if name.startswith("Drawer")}
    yield triangles(path)
    for gone in (covers, drawers):
        if gone:
            yield triangles(path, without=gone)
    for part in names:
        if part != path.stem:
            yield triangles(path, without=set(names) - {part})


class ApplianceFlicker(unittest.TestCase):
    def test_nothing_flickers_shut_or_open(self):
        for aid in NAMES:
            with self.subTest(aid):
                self.assertEqual([found for view in views(MODELS / f"{aid}.glb") for found in flicker(view)], [])


if __name__ == "__main__":
    unittest.main()
