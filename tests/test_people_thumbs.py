"""The people's hands: the thumb grows out of the palm, so no pose can open a gap between them (one skin joins the two)."""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import glbrig

PEOPLE = [a for a in json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"] if a["id"].startswith("GP_")]


def leads(corner, bone):
    return corner.get(bone, 0.0) > 0.45


def one_skin(points, held, faces, side):
    """Whether the palm and the thumb's middle joint are one connected skin of the hand and thumb alone (the Greys' cage hands: a ring at the thumb's
    first joint lies between the two, so no single face reaches from one to the other)."""
    own = {f"{part}_{side}" for part in ("hand", "thumb_01", "thumb_02")}
    root = {}

    def find(p):
        while root.setdefault(p, p) != p:
            p = root[p]
        return p

    for face in faces:
        if all(own & held[i].keys() for i in face):
            first, *rest = (find(points[i]) for i in face)
            for other in rest:
                root[find(other)] = find(first)
    palm, thumb = ({find(points[i]) for face in faces for i in face if points[i] in root and leads(held[i], f"{bone}_{side}")} for bone in ("hand", "thumb_02"))
    return bool(thumb) and thumb <= palm


def joined(path):
    """The sides ("l", "r") on which a face runs from the hand's own skin to the thumb's middle joint, or the two are one skin."""
    doc, binary = glbrig.read(path)
    names = [doc["nodes"][j]["name"] for j in doc["skins"][0]["joints"]]
    found = set()
    for prim in (p for mesh in doc["meshes"] for p in mesh["primitives"]):
        attributes = prim["attributes"]
        joints, weights = (glbrig.accessor(doc, binary, attributes[a]) for a in ("JOINTS_0", "WEIGHTS_0"))
        held = [{names[j]: w for j, w in zip(js, ws) if w > 0.0} for js, ws in zip(joints, weights)]
        points = [tuple(round(c, 5) for c in p) for p in glbrig.accessor(doc, binary, attributes["POSITION"])]
        index = [i[0] for i in glbrig.accessor(doc, binary, prim["indices"])]
        faces = [index[k:k + 3] for k in range(0, len(index), 3)]
        for side in ("l", "r"):
            direct = any(all(any(leads(held[i], f"{bone}_{side}") for i in face) for bone in ("hand", "thumb_02")) for face in faces)
            if direct or one_skin(points, held, faces, side):
                found.add(side)
    return found


class PeopleThumbs(unittest.TestCase):
    def test_every_thumb_grows_out_of_its_palm(self):
        for a in PEOPLE:
            self.assertEqual(joined(ROOT / "site" / a["glb"]), {"l", "r"}, a["id"])


if __name__ == "__main__":
    unittest.main()
