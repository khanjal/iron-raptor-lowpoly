"""The lamps a game switches on, the agency vehicles that carry them and the work lamp."""
import json
import struct
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "site" / "models"
BOTH, BAR = ("L", "R"), ("L", "R", "C")
LAMPS = {"GV_Police_MIB_Sedan_01": BOTH, "GV_Police_MIB_SUV_01": BOTH, "GV_Police_FBI_SUV_01": BOTH, "GV_Police_Deputy_01": BAR,
         "GV_Police_StatePolice_01": BAR, "GV_Police_Sheriff_01": BAR, "GV_Ambulance_White_01": BAR + ("Rear_L", "Rear_R", "Rear_C"), "GV_Van_Fbi_01": BAR,
         "RS_TowTruck_01": BAR, "GL_WorkLamp_01": ("C",)}
SMOKED = ("GV_Police_MIB_Sedan_01", "GV_Police_MIB_SUV_01", "GV_Police_FBI_SUV_01")


def sidecar(aid):
    return json.loads((MODELS / f"{aid}.interactions.json").read_text(encoding="utf-8"))


def gltf(aid):
    raw = (MODELS / f"{aid}.glb").read_bytes()
    return json.loads(raw[20:20 + struct.unpack("<I", raw[12:16])[0]])


class Lamps(unittest.TestCase):
    def test_each_lamp_node_is_a_part_with_no_travel_and_has_a_light(self):
        for aid, sides in LAMPS.items():
            doc = sidecar(aid)
            nodes = {name for name, part in doc["parts"].items() if part["kind"] == "lamp"}
            self.assertEqual(nodes, {f"Light_{s}" for s in sides}, aid)
            self.assertEqual([doc["parts"][n]["limit"] for n in nodes], [0.0] * len(nodes), aid)
            self.assertEqual({e["part"] for e in doc["emitters"].values() if e["kind"] == "light"}, nodes, aid)
            self.assertLessEqual(nodes, {n.get("name") for n in gltf(aid)["nodes"]}, aid)

    def test_no_lamp_shines_before_it_is_switched_on(self):
        source = (ROOT / "art" / "scripts" / "common.py").read_text(encoding="utf-8")
        self.assertIn('"glow_red"', source)                     # the swatches that always shine exist: none may be on a lamp
        manifest = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
        shining = {g["index"] for g in manifest["palette"]["glow"]}
        for a in manifest["assets"]:
            if a["id"] in LAMPS:
                self.assertFalse(shining & {p["swatch"] for p in a.get("paintable", [])}, a["id"])

    def test_the_smoked_windows_are_their_own_material(self):
        for aid in LAMPS:
            names = {m["name"] for m in gltf(aid)["materials"]}
            self.assertEqual("GlobalPaletteSmoke" in names, aid in SMOKED, aid)
        for path in MODELS.glob("*V_*.glb"):
            if path.stem not in SMOKED:
                self.assertNotIn("GlobalPaletteSmoke", {m["name"] for m in gltf(path.stem)["materials"]}, path.stem)


if __name__ == "__main__":
    unittest.main()
