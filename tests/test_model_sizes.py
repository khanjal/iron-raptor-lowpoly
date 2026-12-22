"""The size the manifest gives each model is the size of the mesh in its GLB (tools/glb_size.py), to 2 mm. Standard library only."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
sys.path.insert(0, str(ROOT / "tools"))

import glb_size  # noqa: E402


def entries():
    return json.loads((SITE / "manifest.json").read_text(encoding="utf-8"))["assets"]


class ModelSizes(unittest.TestCase):
    def test_the_manifest_size_is_the_mesh(self):
        wrong = []
        for entry in entries():
            mesh = glb_size.size(SITE / entry["glb"], glb_size.hidden_nodes(entry))
            axes = range(3)
            if entry["type"].startswith("people/"):
                axes = (1,)           # a person's size is taken with the arms down, the GLB rests with them out: the height is the same in both
            if glb_size.differs(entry["size"], mesh, axes):
                wrong.append((entry["id"], entry["size"], mesh))
        self.assertEqual(wrong, [], "run `python tools/make_manifest.py --sizes` (a rigged model is rebuilt instead)")

    def test_a_wrong_size_of_a_static_entry_is_corrected(self):
        right = next(e for e in entries() if not e["rigged"])
        wrong = dict(right, size=[right["size"][0] + 0.1, *right["size"][1:]])
        self.assertEqual(glb_size.correct([wrong], SITE), [right["id"]])
        self.assertFalse(glb_size.differs(wrong["size"], right["size"]))
        self.assertEqual(glb_size.correct([wrong], SITE), [])


if __name__ == "__main__":
    unittest.main()
