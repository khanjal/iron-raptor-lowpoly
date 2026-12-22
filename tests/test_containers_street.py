"""Containers and street pieces stand on the floor, their hinged parts reach their hinge lines and their drawers stay in.

The models are read from the exported GLBs with the readers of the furniture test.
"""
import json
import unittest

from tests.test_furniture_hinges import DRAWER_KEPT, ROOT, SAMPLES, drawer_kept, near, triangles

FLOOR = 0.001       # m: how far the lowest point may be from the floor
REACH = 0.005       # m: from the hinge line to the body and to the part
TYPES = ("containers/", "street/")
# Hung pieces: their origin is where they are held (the signal's on its span wire), so they are below it, not on the floor.
HUNG = ("GR_TrafficLight_Hanging_01",)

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
}


def pieces():
    manifest = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
    return {a["id"]: a for a in manifest["assets"] if a["type"].startswith(TYPES)}


def mesh_of(asset):
    return triangles(ROOT / "site" / "models" / f"{asset['id']}.glb", asset.get("parts", {}))


def moving(kind):
    """(asset, role, part) for every moving part of one kind."""
    return [(a, role, part) for a in pieces().values() for role, part in a.get("parts", {}).items() if part["kind"] == kind]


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
                self.assertAlmostEqual(lowest, 0.0, delta=FLOOR)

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
                self.assertLessEqual(closest_on_line(mesh[""], mesh[role], part), REACH, "the body misses the hinge line")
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


if __name__ == "__main__":
    unittest.main()
