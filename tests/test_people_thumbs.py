"""The people's hands: the thumb grows out of the palm, so no pose can open a gap between them (one skin joins the two)."""

import collections
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import glbrig

PEOPLE = [a for a in json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"] if a["id"].startswith("GP_") and a["type"].startswith("people/")]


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
    palm, thumb = ({points[i] for face in faces for i in face if points[i] in root and leads(held[i], f"{bone}_{side}")} for bone in ("hand", "thumb_02"))
    if not palm or not thumb:
        return False
    main = collections.Counter(find(p) for p in palm).most_common(1)[0][0]            # the hand's main skin: a loose thumb's root can be held by the hand too
    return {find(p) for p in thumb} == {main}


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

    def test_a_loose_thumb_is_caught_even_with_its_root_on_the_hand(self):
        def tube(x, bones):
            """Rings of four points along z, one for each bone, joined by triangles."""
            points = [(x + dx, dy, float(z)) for z in range(len(bones)) for dx, dy in ((0, 0), (1, 0), (1, 1), (0, 1))]
            held = [{f"{bone}_l": 1.0} for bone in bones for _ in range(4)]
            faces = [f for z in range(len(bones) - 1) for k in range(4)
                     for a, b in [(4 * z + k, 4 * z + (k + 1) % 4)] for f in ((a, b, b + 4), (a, b + 4, a + 4))]
            return points, held, faces

        thumb = tube(5.0, ("hand", "thumb_01", "thumb_02"))
        self.assertTrue(one_skin(*thumb, "l"))                                # the same thumb, alone: its own skin is the main one
        palm = tube(0.0, ("hand", "hand", "hand"))
        shift = len(palm[0])
        loose = palm[0] + thumb[0], palm[1] + thumb[1], palm[2] + [tuple(i + shift for i in f) for f in thumb[2]]
        self.assertFalse(one_skin(*loose, "l"))
        points, held, faces = loose
        self.assertTrue(one_skin(points, held, [*faces, (0, 1, shift)], "l"))         # and joined to the palm it passes


if __name__ == "__main__":
    unittest.main()
