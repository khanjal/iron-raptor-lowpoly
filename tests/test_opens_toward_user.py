"""A thing opens towards the person who uses it (blender-assets, "Is it like the real thing?"): each lid or door of a serving counter
or case is checked in its GLB, so that it is lifted from the user's side and swings out of the user's way."""

import json
import math
import struct
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRONT, BEHIND = 1, -1      # the side of the model the user stands on, along glTF z (+z is the front, the customer's side)

USER_SIDE = {
    "RS_IceCreamFreezer_01": (BEHIND, ("Lid_1", "Lid_2")),       # whoever scoops stands behind the sneeze guard
    "RS_PieCase_01": (BEHIND, ("Door",)),
    "RS_HostStand_01": (BEHIND, ()),                              # its top and drawer, checked below
    "RS_SodaFountain_01": (FRONT, ("Lid",)),
    "SL_MilkCooler_01": (FRONT, ("Lid1", "Lid2")),
    "SL_FoodWarmer_01": (FRONT, ("Door",)),
}


def read_glb(path):
    raw = path.read_bytes()
    size = struct.unpack_from("<I", raw, 12)[0]
    return json.loads(raw[20:20 + size])


def top_ends(path, half_width):
    """The corners of a lectern's top: the body's points at the two ends of its width, as (y, z)."""
    raw = path.read_bytes()
    doc = read_glb(path)
    blob = raw[28 + struct.unpack_from("<I", raw, 12)[0]:]
    found = []
    for prim in (p for m in doc["meshes"] for p in m["primitives"]):
        accessor = doc["accessors"][prim["attributes"]["POSITION"]]
        view = doc["bufferViews"][accessor["bufferView"]]
        start = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
        points = (struct.unpack_from("<3f", blob, start + k * view.get("byteStride", 12)) for k in range(accessor["count"]))
        found += [(y, z) for x, y, z in points if abs(x) > half_width and y > 0.9]
    return found


def middle(doc, node):
    """The centre of a part's bounding box, measured from its pivot."""
    boxes = [doc["accessors"][prim["attributes"]["POSITION"]] for prim in doc["meshes"][node["mesh"]]["primitives"]]
    return [(min(b["min"][k] for b in boxes) + max(b["max"][k] for b in boxes)) / 2 for k in range(3)]


class OpensTowardUser(unittest.TestCase):
    def test_lids_and_doors(self):
        parts = {a["id"]: a["parts"] for a in json.loads((ROOT / "site/manifest.json").read_text(encoding="utf-8"))["assets"]}
        for aid, (user, names) in USER_SIDE.items():
            doc = read_glb(ROOT / "site/models" / f"{aid}.glb")
            nodes = {n.get("name"): n for n in doc["nodes"]}
            for name in names:
                with self.subTest(model=aid, part=name):
                    self.check(parts[aid][name], middle(doc, nodes[name]), user)

    def test_a_lectern_slopes_down_to_its_user(self):
        user = USER_SIDE["RS_HostStand_01"][0]
        ends = top_ends(ROOT / "site/models/RS_HostStand_01.glb", 0.28)
        near = max(y for y, z in ends if z * user > 0.2)
        far = max(y for y, z in ends if z * user < -0.2)
        self.assertLess(near, far)

    def check(self, part, centre, user):
        x, y, z = centre
        turn = math.radians(part["limit"] - part["rest"])
        if part["axis"] == [1, 0, 0]:               # a lid on a level hinge: its free edge is on the user's side and goes up
            self.assertGreater(z * user, 0, "hinged on the user's side")
            self.assertGreater(y * math.cos(turn) - z * math.sin(turn), y, "opens downwards")
        else:                                       # a door on an upright hinge: it swings out towards the user
            self.assertGreater((-x * math.sin(turn) + z * math.cos(turn) - z) * user, 0, "swings away from the user")


if __name__ == "__main__":
    unittest.main()
