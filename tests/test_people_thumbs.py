"""The people's hands: the thumb grows out of the palm, so no pose can open a gap between them (one skin joins the two)."""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import glbrig

PEOPLE = [a for a in json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"] if a["type"].startswith("people/")]


def joined(path):
    """The sides ("l", "r") on which a face runs from the hand's own skin to the thumb's middle joint."""
    doc, binary = glbrig.read(path)
    names = [doc["nodes"][j]["name"] for j in doc["skins"][0]["joints"]]
    found = set()
    for prim in (p for mesh in doc["meshes"] for p in mesh["primitives"]):
        attributes = prim["attributes"]
        joints, weights = (glbrig.accessor(doc, binary, attributes[a]) for a in ("JOINTS_0", "WEIGHTS_0"))
        held = [{names[j]: w for j, w in zip(js, ws) if w > 0.0} for js, ws in zip(joints, weights)]
        index = [i[0] for i in glbrig.accessor(doc, binary, prim["indices"])]
        for k in range(0, len(index), 3):
            corners = [held[i] for i in index[k:k + 3]]
            for side in ("l", "r"):
                palm = any(c.get(f"hand_{side}", 0.0) > 0.45 for c in corners)
                thumb = any(c.get(f"thumb_02_{side}", 0.0) > 0.45 for c in corners)
                if palm and thumb:
                    found.add(side)
    return found


class PeopleThumbs(unittest.TestCase):
    def test_every_thumb_grows_out_of_its_palm(self):
        for a in PEOPLE:
            self.assertEqual(joined(ROOT / "site" / a["glb"]), {"l", "r"}, a["id"])


if __name__ == "__main__":
    unittest.main()
