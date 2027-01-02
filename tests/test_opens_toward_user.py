"""A thing opens towards, and faces, the person who uses it (blender-assets, "Is it like the real thing?"): each lid or door of a serving
counter or case is checked in its GLB, so that it is lifted from the user's side and swings out of the user's way; a computer mouse has its
wheel at the end away from the user's palm; a chair, bench or sofa has its back behind whoever sits on it."""

import json
import math
import re
import struct
import unittest
from pathlib import Path

from tests.test_flush_marks import triangles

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

# The mice: the swatch of the wheel (on some also of the seams between the buttons, which are at the same end), and the box the mouse lies in,
# as left, right, back and front: a mouse that comes with a keyboard or a mat is only a part of its model.
ANYWHERE = (-1, 1, -1, 1)
MICE = {
    "GO_Workstation_01": (7, (0.28, 0.36, 0.12, 0.26)),
    "GO_DeskMat_01": (7, (0.18, 0.25, -0.07, 0.05)),
    "GO_Mouse_Office_01": (7, ANYWHERE),
    "GO_Mouse_Gaming_01": (7, ANYWHERE),
    "GO_Mouse_Vertical_01": (7, ANYWHERE),
}
ON_THE_MAT = 0.0045                                            # metres: what is lower is the desk mat under the mouse
SEAT = re.compile(r"/seating|(chair|bench|stool|couch|sofa|toilet)$")
# Seats without a back, with one all the way round or on both sides, and a workbench. A new one goes in here.
NO_BACK = set("""
    CP_CampStool_01 CP_LogBench_01 CP_LogBench_02 GH_BarStool_01 GH_Bench_01 GH_Pouf_01 GO_Chair_Saddle_01 GR_Bench_Backless_01 GT_Stool_01 RS_BoothSet_01 RS_Booth_02
    RS_Booth_04 RS_DinerStool_01 RS_WaitBench_01 SL_HallBench_02 SL_LabBench_01 SL_LabStool_01 SL_LockerBench_01 SL_PianoStool_01
""".split())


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

    def test_a_mouse_has_its_wheel_away_from_the_user(self):
        for aid, (wheel, (left, right, back, front)) in MICE.items():
            with self.subTest(model=aid):
                found = [(swatch, p[2]) for swatch, tri in triangles(ROOT / "site/models" / f"{aid}.glb") for p in tri
                         if left < p[0] < right and back < p[2] < front and p[1] > ON_THE_MAT]
                body = [z for _swatch, z in found]
                wheels = [z for swatch, z in found if swatch == wheel]
                self.assertTrue(wheels, "no wheel where the mouse should be")
                self.assertLess(max(body) - min(body), 0.13, "more than the mouse is measured")
                self.assertLess(sum(wheels) / len(wheels), (min(body) + max(body)) / 2, "the wheel is under the palm")

    def test_a_seat_has_its_back_behind_whoever_sits_on_it(self):
        assets = json.loads((ROOT / "site/manifest.json").read_text(encoding="utf-8"))["assets"]
        for aid in (a["id"] for a in assets if SEAT.search(a["type"]) and not a["rigged"] and a["id"] not in NO_BACK):
            with self.subTest(model=aid):
                points = [p for _swatch, tri in triangles(ROOT / "site/models" / f"{aid}.glb") for p in tri]
                top = max(y for _x, y, _z in points)
                deep = [z for _x, _y, z in points]
                back = [z for _x, y, z in points if y > top * 0.8]
                self.assertLess(sum(back) / len(back), (min(deep) + max(deep)) / 2, "the back is in front")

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
