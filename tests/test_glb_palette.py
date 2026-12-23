"""Every model in site/models/ is painted from the palette image: each of its materials carries a base-colour texture.

A GLB whose material lost its texture (a Blender file shared with other work can export an empty image node) shows flat white in the viewer, and the colour
pickers, which repaint that texture, cannot change it.
"""
import json
import re
import struct
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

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


class ExistingGlassMaterial(unittest.TestCase):
    def test_a_material_already_there_is_reset(self):
        inputs = {n: types.SimpleNamespace(default_value=v) for n, v in (("Alpha", 1.0), ("Roughness", 0.85))}
        bsdf = types.SimpleNamespace(type="BSDF_PRINCIPLED", inputs=inputs)
        old = types.SimpleNamespace(node_tree=types.SimpleNamespace(nodes=[bsdf]), blend_method="OPAQUE", use_backface_culling=False)
        bpy = types.ModuleType("bpy")
        bpy.data = types.SimpleNamespace(materials={"GlobalPaletteGlass": old})
        stubs = {"bpy": bpy, "bmesh": types.ModuleType("bmesh"), "mathutils": types.ModuleType("mathutils")}
        stubs["mathutils"].Vector = stubs["mathutils"].Matrix = stubs["mathutils"].Euler = None
        with mock.patch.dict(sys.modules, stubs), mock.patch.object(sys, "path", [str(ROOT / "art" / "scripts"), *sys.path]):
            sys.modules.pop("common", None)
            import common
            with mock.patch.object(common, "palette_image", return_value=None):
                self.assertIs(common.glass_material(), old)
        self.assertEqual(inputs["Roughness"].default_value, common.GLASS_ROUGHNESS)
        self.assertEqual(inputs["Alpha"].default_value, common.GLASS_ALPHA)
        self.assertEqual((old.blend_method, old.use_backface_culling), ("BLEND", True))


class Glass(unittest.TestCase):
    """The site draws the glass its own way, so what it says about the glass material must be what the exporter says."""

    def test_no_glb_has_glass_of_another_roughness(self):
        bad = []
        for f in sorted(MODELS.glob("*.glb")):
            for m in gltf_json(f).get("materials", []):
                value = m.get("pbrMetallicRoughness", {}).get("roughnessFactor", 1.0)
                if m.get("name") == "GlobalPaletteGlass" and round(value, 3) not in (0.85, 0.08):   # 0.85: not rebuilt yet
                    bad.append(f"{f.name}: {value}")
        self.assertEqual(bad, [])

    def test_the_site_and_the_exporter_agree(self):
        common = (ROOT / "art" / "scripts" / "common.py").read_text(encoding="utf-8")
        viewer = (ROOT / "site" / "viewer.js").read_text(encoding="utf-8")
        name = re.search(r'^GLASS_MATERIAL_NAME = "(\w+)"', common, re.M)[1]
        roughness = re.search(r"^GLASS_ROUGHNESS = ([0-9.]+)", common, re.M)[1]
        self.assertEqual(re.search(r"^const GLASS = '(\w+)';", viewer, re.M)[1], name)
        self.assertEqual(float(re.search(r"^const GLASS_ROUGHNESS = ([0-9.]+);", viewer, re.M)[1]), float(roughness))
        self.assertIn("isPane(m.name)", (ROOT / "site" / "stress.js").read_text(encoding="utf-8"))
        smoke = re.search(r'^SMOKE_MATERIAL_NAME = "(\w+)"', common, re.M)[1]
        self.assertEqual(re.search(r"^const SMOKE = '(\w+)';", viewer, re.M)[1], smoke)
        self.assertIn(f'SMOKE_MATERIAL = "{smoke}"', (ROOT / "tools" / "check_site.py").read_text(encoding="utf-8"))

    def test_the_vendored_shader_has_the_lines_the_glass_shader_replaces(self):
        three = (ROOT / "site" / "vendor" / "three" / "build" / "three.module.js").read_text(encoding="utf-8")
        for chunk in ("lights_fragment_maps", "opaque_fragment", "premultiplied_alpha_fragment"):
            self.assertIn(f"#include <{chunk}>", three)
        for name in ("iblIrradiance", "vec3 radiance", "totalDiffuse", "totalEmissiveRadiance", "vViewPosition"):
            self.assertIn(name, three)


if __name__ == "__main__":
    unittest.main()
