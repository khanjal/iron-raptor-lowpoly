"""Every model in site/models/ is painted from the palette image: each of its materials carries a base-colour texture.

A GLB whose material lost its texture (a Blender file shared with other work can export an empty image node) shows flat white in the viewer, and the colour
pickers, which repaint that texture, cannot change it.
"""
import json
import re
import struct
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "site" / "models"


def gltf_json(path):
    raw = path.read_bytes()
    length = struct.unpack("<I", raw[12:16])[0]
    return json.loads(raw[20:20 + length])


class PaletteTextures(unittest.TestCase):
    def test_every_material_has_a_base_colour_texture(self):
        files = sorted(MODELS.glob("*.glb"))
        self.assertGreater(len(files), 100)
        bad = []
        for f in files:
            doc = gltf_json(f)
            for m in doc.get("materials", []):
                if "baseColorTexture" not in m.get("pbrMetallicRoughness", {}):
                    bad.append(f"{f.name}:{m.get('name')}")
            for i, mesh in enumerate(doc.get("meshes", [])):
                if any("material" not in p for p in mesh.get("primitives", [])):
                    bad.append(f"{f.name}: mesh {i} has a primitive without a material")
        self.assertEqual(bad, [], "materials without the palette texture render white")


class Glass(unittest.TestCase):
    """The site draws the glass its own way, so what it says about the glass material must be what the exporter says."""

    def test_the_site_and_the_exporter_agree(self):
        common = (ROOT / "art" / "scripts" / "common.py").read_text(encoding="utf-8")
        viewer = (ROOT / "site" / "viewer.js").read_text(encoding="utf-8")
        name = re.search(r'^GLASS_MATERIAL_NAME = "(\w+)"', common, re.M)[1]
        roughness = re.search(r"^GLASS_ROUGHNESS = ([0-9.]+)", common, re.M)[1]
        self.assertEqual(re.search(r"^const GLASS = '(\w+)';", viewer, re.M)[1], name)
        self.assertEqual(float(re.search(r"^const GLASS_ROUGHNESS = ([0-9.]+);", viewer, re.M)[1]), float(roughness))
        self.assertIn(f"const GLASS = '{name}';", (ROOT / "site" / "stress.js").read_text(encoding="utf-8"))

    def test_the_vendored_shader_has_the_lines_the_glass_shader_replaces(self):
        three = (ROOT / "site" / "vendor" / "three" / "build" / "three.module.js").read_text(encoding="utf-8")
        for chunk in ("lights_fragment_maps", "opaque_fragment", "premultiplied_alpha_fragment"):
            self.assertIn(f"#include <{chunk}>", three)
        for name in ("iblIrradiance", "vec3 radiance", "totalDiffuse", "totalEmissiveRadiance", "vViewPosition"):
            self.assertIn(name, three)


if __name__ == "__main__":
    unittest.main()
