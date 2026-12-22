"""The size the manifest gives each model is the size of the mesh in its GLB (tests/glbsize.py), to 2 mm. Standard library only."""
import unittest
from pathlib import Path

from tests import glbsize

ROOT = Path(__file__).resolve().parents[1]
TOLERANCE = 0.0021                    # 2 mm, and the float noise of a difference of two rounded numbers


class ModelSizes(unittest.TestCase):
    def test_the_manifest_size_is_the_mesh(self):
        wrong = []
        for entry in glbsize.manifest_entries(ROOT):
            mesh = glbsize.size(ROOT / "site" / entry["glb"], glbsize.hidden_nodes(entry))
            axes = range(3)
            if entry["type"].startswith("people/"):
                axes = (1,)           # a person's size is taken with the arms down, the GLB rests with them out: the height is the same in both
            if any(abs(entry["size"][i] - mesh[i]) > TOLERANCE for i in axes):
                wrong.append((entry["id"], entry["size"], mesh))
        self.assertEqual(wrong, [], "rebuild these (tools/build_site_assets.py, then make_manifest.py)")


if __name__ == "__main__":
    unittest.main()
