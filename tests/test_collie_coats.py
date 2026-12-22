"""The collie's patterned coats are its mesh painted differently: a game swaps one for another on the dog in the scene."""
import json
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import paints

MODELS = ROOT / "site" / "models"
COATS = ("GN_DogCollieMerle_faceted_01", "GN_DogCollieBrindle_faceted_01")


def shape(model):
    """Everything of a GLB but its colours: the vertices and faces in order, the skinning, the bones and the clips."""
    raw = (MODELS / f"{model}.glb").read_bytes()
    length = struct.unpack_from("<I", raw, 12)[0]
    doc, blob = json.loads(raw[20:20 + length]), raw[20 + length + 8:]

    def data(i):
        view = doc["bufferViews"][doc["accessors"][i]["bufferView"]]
        return blob[view.get("byteOffset", 0):view.get("byteOffset", 0) + view["byteLength"]]

    prims = [p for m in doc["meshes"] for p in m["primitives"]]
    out = {name: [data(p["attributes"][name]) for p in prims] for name in ("POSITION", "NORMAL", "JOINTS_0", "WEIGHTS_0")}
    out["indices"] = [data(p["indices"]) for p in prims]
    out["bones"] = [[doc["nodes"][j]["name"] for j in s["joints"]] for s in doc["skins"]]
    out["inverse bind matrices"] = [data(s["inverseBindMatrices"]) for s in doc["skins"]]
    out["rest pose"] = [{k: v for k, v in doc["nodes"][j].items() if k != "extras"} for s in doc["skins"] for j in s["joints"]]
    out["clips"] = sorted((a["name"], [data(s["output"]) for s in a["samplers"]]) for a in doc["animations"])
    return out


class CollieCoats(unittest.TestCase):
    def test_the_coats_are_the_collie_s_own_mesh_and_clips(self):
        collie = shape("GN_DogCollie_faceted_01")
        for model in COATS:
            coat = shape(model)
            for key, value in collie.items():
                with self.subTest(model, key=key):
                    self.assertTrue(coat[key] == value, f"{key} differs from the collie's")

    def test_each_pattern_is_on_the_coat(self):
        names = [n for n, _ in paints.palette_entries()]
        for model, mark in zip(COATS, ("black", "dark_brown")):
            area = paints.surface_by_swatch(MODELS / f"{model}.glb")
            self.assertGreater(area.get(names.index(mark), 0.0) / sum(area.values()), 0.15, model)


if __name__ == "__main__":
    unittest.main()
