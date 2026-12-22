"""No face of a ship flickers against another of a different colour in the same plane (see tests/glbflicker.py): as exported, and with every door,
ramp, lid and canopy open."""
import json
import struct
import unittest

from tests.glbflicker import flicker
from tests.test_flush_marks import MODELS, triangles
from tests.test_outdoor_doors import posed

SHIP_FILES = tuple(sorted(f.stem for pattern in ("SH_*.glb", "GV_Ship*.glb", "GV_CrashedShip*.glb") for f in MODELS.glob(pattern)))


def node_names(path):
    raw = path.read_bytes()
    return {n.get("name") for n in json.loads(raw[20:20 + struct.unpack_from("<I", raw, 12)[0]])["nodes"]}


def opened(model):
    """The model's (swatch, triangle) with every moving part at the far end of its travel."""
    path = MODELS / f"{model}.glb"
    parts = json.loads((MODELS / f"{model}.interactions.json").read_text(encoding="utf-8")).get("parts", {})
    names = node_names(path)
    out = triangles(path, without=set(parts))
    for role, entry in parts.items():
        mine = triangles(path, without=names - {role})
        in_blender = [tuple((x, -z, y) for x, y, z in tri) for _, tri in mine]           # posed() works with Z up
        out.extend((swatch, tuple((x, z, -y) for x, y, z in tri)) for (swatch, _), tri in zip(mine, posed(in_blender, entry, 1.0)))
    return out


class ShipFlicker(unittest.TestCase):
    def test_no_ship_flickers_as_exported(self):
        for model in SHIP_FILES:
            with self.subTest(model):
                self.assertEqual(flicker(triangles(MODELS / f"{model}.glb")), [])

    def test_no_ship_flickers_with_its_doors_open(self):
        for model in SHIP_FILES:
            if (MODELS / f"{model}.interactions.json").exists():
                with self.subTest(model):
                    self.assertEqual(flicker(opened(model)), [])


if __name__ == "__main__":
    unittest.main()
