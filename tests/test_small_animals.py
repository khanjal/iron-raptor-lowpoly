"""A species drawn larger than life (art/scripts/species_small.py) is shrunk wherever a species is built or animated. Without Blender, this reads the sources of
art/scripts and tools: every file that calls quadruped_builder.build or runs a quadruped clip script must hand the animal to species_small. It does not run them,
so it does not measure the FBX files; a new way of building that names neither is not seen. The site's GLB is measured."""
import unittest
from pathlib import Path

from tests import glbrig

ROOT = Path(__file__).resolve().parents[1]
BUILDS, CLIPS = ("quadruped_builder.build(",), ('"quadruped_walk.py"', '"quadruped_idle.py"')
NOT_EXPORTERS = {"quadruped_builder.py", "audit_animals.py"}          # the builder itself, and the audit of the drawn parts, which writes no file


def sources():
    paths = [*(ROOT / "art" / "scripts").glob("*.py"), *(ROOT / "tools").glob("*.py")]
    return {p.name: p.read_text(encoding="utf-8") for p in paths if p.name not in NOT_EXPORTERS}


def users(marks):
    return {name: text for name, text in sources().items() if any(m in text for m in marks)}


class SmallAnimals(unittest.TestCase):
    def test_every_build_is_brought_to_size(self):
        found = users(BUILDS)
        self.assertIn("gn_animals.py", found)
        for name, text in found.items():
            self.assertTrue("species_small.real_size(" in text or "species_small.finish(" in text, name)

    def test_every_clip_is_finished(self):
        found = users(CLIPS)
        self.assertLessEqual({"gn_animal_clips.py", "build_site_assets.py"}, set(found))
        for name, text in found.items():
            by_hand = "species_small.finish(" in text and "species_small.GAIT" in text
            self.assertTrue("species_small.run_clip(" in text or by_hand, name)

    def test_the_sites_hamster_is_its_real_size(self):
        doc, binary = glbrig.read(ROOT / "site" / "models" / "GN_Hamster_01.glb")
        places = [p for mesh in doc["meshes"] for prim in mesh["primitives"] for p in glbrig.accessor(doc, binary, prim["attributes"]["POSITION"])]
        length = max(p[2] for p in places) - min(p[2] for p in places)
        self.assertTrue(0.11 <= length <= 0.15, length)


if __name__ == "__main__":
    unittest.main()
