"""Containers and street pieces stand on the floor, their hinged parts reach their hinge lines and their drawers stay in.

The models are read from the exported GLBs with the readers of the furniture test.
"""
import json
import unittest
from math import cos, radians, sin

from tests.test_furniture_hinges import DRAWER_KEPT, ROOT, SAMPLES, drawer_kept, near, triangles

FLOOR = 0.001       # m: how far the lowest point may be from the floor
REACH = 0.005       # m: from the hinge line to the body and to the part
TYPES = ("containers/", "street/")
# Hung pieces: their origin is where they are held (the signal's on its span wire), so they are below it, not on the floor.
HUNG = ("GR_TrafficLight_Hanging_01",)
# Road pieces have their origin at road level, so their slabs, shaft and chamber are below it: the lowest point of each.
_SLABS = ("Road_Straight", "Road_Straight_Worn", "Road_Crosswalk", "Road_Corner", "Road_T", "Road_Crossroads", "Road_RailCrossing",
          "Sidewalk", "Sidewalk_Ramp", "Sidewalk_Driveway", "Sidewalk_RailCrossing", "Sidewalk_Inner", "Sidewalk_Outer", "Drive_Gravel")
SUNK = {"GR_BookStallFar_01": -0.256,          # it hangs on a wall, whose top is its floor
        **{f"GR_{name}_01": -0.15 for name in _SLABS}, "GR_Road_Manhole_01": -1.6, "GR_Sidewalk_Drain_01": -0.83,
        "GC_Pegboard_01": -0.45, "GC_ToolRack_01": -0.06}     # hung on a wall, the origin at the mount's middle

# Fence and rail panels that repeat along X, and the pitch their scripts state.
PITCHES = {"GR_Fence_Picket_01": 2.4, "GR_Fence_Privacy_01": 2.4, "GR_Fence_ChainLink_01": 3.0, "GR_GuardRail_01": 3.8}
PICKET_GATE = "GR_Fence_Picket_Gate_01"
CHAIN_GATE = "GR_Fence_ChainLink_Gate_01"
GATES = (PICKET_GATE, CHAIN_GATE)
RIDERS = {PICKET_GATE: {"Latch": "Gate"}}         # parts that ride on another part, and which
TURNSTILE = "GR_Turnstile_01"
GATE, ROTOR = "Gate", "Rotor"

FLAPS = ("FlapLeft", "FlapRight", "FlapFront", "FlapBack")
# The moving parts the brief names.
PARTS = {
    "GC_Hamper_01": ("Lid",), "GC_CompostBin_01": ("Lid", "Hatch"), "GC_NewsBox_01": ("Door",),
    "GC_PropaneTank_Large_01": ("Dome",), "GC_AmmoCan_01": ("Lid",), "GC_StorageBox_01": ("LatchLeft", "LatchRight"),
    "GC_ShippingContainer_Rusty_01": ("DoorLeft", "DoorRight"),
    "GC_Tote_01": ("LidFront", "LidBack"),
    "GC_Box_Small_Open_01": FLAPS,
    "GC_Box_Medium_Open_01": FLAPS,
    "GC_Box_Large_Open_01": FLAPS,
    "GC_Footlocker_01": ("Lid",),
    "GC_ToolChest_01": ("Drawer1", "Drawer2", "Drawer3", "Drawer4", "Drawer5", "Lid"),
    "GC_RecyclingBin_01": ("Lid",),
    "GC_ShippingContainer_01": ("DoorLeft", "DoorRight"),
    "GR_CollectionBox_01": ("Hopper", "CollectionDoor"),
    PICKET_GATE: (GATE, "Latch"),
    CHAIN_GATE: (GATE,),
    TURNSTILE: (ROTOR,),
    "GR_Road_Manhole_01": ("Cover",),
    "GR_RailGate_01": ("Arm",),
}


def pieces():
    manifest = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
    return {a["id"]: a for a in manifest["assets"] if a["type"].startswith(TYPES)}


def mesh_of(asset):
    return triangles(ROOT / "site" / "models" / f"{asset['id']}.glb", asset.get("parts", {}))


def moving(kind):
    """(asset, role, part) for every moving part of one kind."""
    return [(a, role, part) for a in pieces().values() for role, part in a.get("parts", {}).items() if part["kind"] == kind]


def turned(point, part, degrees):
    """A point of a moving part turned about the part's axis through its pivot."""
    rel = [a - b for a, b in zip(point, part["pivot"])]
    u = part["axis"]
    c, s = cos(radians(degrees)), sin(radians(degrees))
    along = sum(a * b for a, b in zip(rel, u))
    cross = (u[1] * rel[2] - u[2] * rel[1], u[2] * rel[0] - u[0] * rel[2], u[0] * rel[1] - u[1] * rel[0])
    return tuple(part["pivot"][k] + rel[k] * c + cross[k] * s + u[k] * along * (1 - c) for k in range(3))


def corners(tris):
    return [c for tri in tris for c in tri]


def closest_on_line(tris, part_tris, part):
    """The nearest a mesh comes to the hinge line, looking along the stretch the moving part covers."""
    k = max(range(3), key=lambda i: abs(part["axis"][i]))
    along = [c[k] for tri in part_tris for c in tri]
    lo, hi = min(along), max(along)
    point = list(part["pivot"])
    best = float("inf")
    for i in range(SAMPLES):
        point[k] = lo + (hi - lo) * i / (SAMPLES - 1)
        best = min(best, near(point, tris))
    return best


class ContainersAndStreet(unittest.TestCase):
    def test_every_piece_stands_on_the_floor(self):
        for asset in pieces().values():
            if asset["id"] in HUNG:
                continue
            with self.subTest(model=asset["id"]):
                lowest = min(c[1] for tris in mesh_of(asset).values() for tri in tris for c in tri)
                self.assertAlmostEqual(lowest, SUNK.get(asset["id"], 0.0), delta=FLOOR)

    def test_the_parts_the_brief_names_exist(self):
        found = pieces()
        for model, roles in PARTS.items():
            with self.subTest(model=model):
                self.assertIn(model, found)
                self.assertLessEqual(set(roles), set(found[model].get("parts", {})))
                mesh = mesh_of(found[model])
                for role in roles:
                    self.assertTrue(mesh.get(role), f"{role} has no triangles")

    def test_hinged_parts_and_bodies_reach_the_hinge_line(self):
        for asset, role, part in moving("hinge"):
            with self.subTest(model=asset["id"], part=role):
                mesh = mesh_of(asset)
                carrier = RIDERS.get(asset["id"], {}).get(role, "")
                self.assertLessEqual(closest_on_line(mesh[carrier], mesh[role], part), REACH, "what carries it misses the hinge line")
                self.assertLessEqual(closest_on_line(mesh[role], mesh[role], part), REACH, "the part misses the hinge line")

    def test_a_boxs_short_flaps_wait_for_the_long_ones(self):
        boxes = [a for a in pieces().values() if "FlapLeft" in a.get("parts", {})]
        self.assertEqual(len(boxes), 3)
        for asset in boxes:
            for role, part in asset["parts"].items():
                with self.subTest(model=asset["id"], part=role):
                    self.assertEqual(part.get("under", []), ["FlapFront", "FlapBack"] if role in ("FlapLeft", "FlapRight") else [])

    def test_drawers_stay_in_their_cases(self):
        for asset, role, part in moving("slide"):
            with self.subTest(model=asset["id"], part=role):
                mesh = mesh_of(asset)
                self.assertGreaterEqual(drawer_kept(mesh[""], mesh[role], part["limit"]), DRAWER_KEPT)

    def test_panels_are_as_long_as_their_pitch(self):
        found = pieces()
        for model, pitch in PITCHES.items():
            with self.subTest(model=model):
                xs = [c[0] for tris in mesh_of(found[model]).values() for c in corners(tris)]
                self.assertAlmostEqual(min(xs), -pitch / 2, delta=FLOOR)
                self.assertAlmostEqual(max(xs), pitch / 2, delta=FLOOR)

    def test_gates_swing_to_the_front_between_their_posts(self):
        found = pieces()
        for model in GATES:
            with self.subTest(model=model):
                part = found[model]["parts"][GATE]
                shut = corners(mesh_of(found[model])[GATE])
                lo, hi = min(c[0] for c in shut), max(c[0] for c in shut)
                for step in range(1, 11):
                    swung = [turned(c, part, part["limit"] * step / 10) for c in shut]
                    self.assertGreaterEqual(min(c[0] for c in swung), lo - REACH, "back over the hinge post")
                    self.assertLessEqual(max(c[0] for c in swung), hi + REACH, "into the latch post")
                    self.assertGreater(max(c[2] for c in swung), max(c[2] for c in shut), "not toward the front")

    def test_the_rotor_bars_the_passage_and_clears_the_cabinet_all_the_way_round(self):
        asset = pieces()[TURNSTILE]
        part, mesh = asset["parts"][ROTOR], mesh_of(asset)
        body = corners(mesh[""])
        side = max(c[0] for c in body if c[1] < 0.69)
        overhang = min(c[1] for c in body if c[0] > 0.12)
        arms = [c for c in corners(mesh[ROTOR]) if sum((a - b) ** 2 for a, b in zip(c, part["pivot"])) > 0.1 ** 2]
        reach = max(arms, key=lambda c: c[0])
        self.assertAlmostEqual(reach[1], part["pivot"][1], delta=0.02, msg="no arm lies level across the passage")
        for angle in range(0, 360, 5):
            swung = [turned(c, part, angle) for c in arms]
            self.assertGreater(min(c[0] for c in swung), side, f"an arm is in the cabinet at {angle}")
            self.assertLess(max(c[1] for c in swung), overhang, f"an arm hits the cabinet's top at {angle}")
            self.assertGreater(min(c[1] for c in swung), 0.1, f"an arm hits the floor at {angle}")


if __name__ == "__main__":
    unittest.main()
