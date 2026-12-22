"""Walking the glass tower (GB_Skyscraper_01). Storeys 1 to 4, the restaurant, the plant storey and the roof are walked in full; both stairs are
walked over their whole height; that the storeys between are copies is checked in test_big_tower_plan.py. Standard library only."""
import copy
import unittest

from tests import test_big_buildings as big
from tests import walk

NAME = "GB_Skyscraper_01"
GROUND, RISE = 0.15, 3.96
CX, CY = 16.5, 16.5
STOREYS = 24
LOW, HIGH = (0, 1, 2, 3), (22, 23, STOREYS)          # the storeys walked, from 0; STOREYS is the roof


def floor_z(k):
    return GROUND + k * RISE


def storey_of(z):
    return int((z - GROUND + 0.5) // RISE)


def subset(building, storeys):
    """The building with only what belongs to these storeys: the same interface as big.Building, much quicker to search."""
    low, high = floor_z(min(storeys)) - 1.2, floor_z(max(storeys)) + RISE + 0.2
    if 0 in storeys:
        low = -1.0
    if STOREYS in storeys:
        high = floor_z(STOREYS) + 9.0
    out = copy.copy(building)
    out.body = [t for t in building.body if min(p[2] for p in t) < high - 0.2 and max(p[2] for p in t) > low + 0.2]
    keep = {r for r, e in building.spec.items() if e["kind"] == "lift" or storey_of(e["pivot"][2]) in storeys}
    out.parts = {r: t for r, t in building.parts.items() if r in keep}
    out.spec = {r: e for r, e in building.spec.items() if r in keep}
    out.shut = {r: t for r, t in building.shut.items() if r in keep}
    out.slots = {n: s for n, s in building.slots.items() if storey_of(s["position"][2]) in storeys}
    out._tiles = {}
    for owner, tris in ((None, out.body), *out.shut.items()):
        for tri in tris:
            a, b = big.box(tri)
            for tile in out._over(a, b):
                out._tiles.setdefault(tile, []).append((owner, tri, a, b))
    return out


def revolving(role):
    return role.startswith("Revolving")


class LowerStoreys(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.building = subset(big.loaded(NAME), LOW)
        still = walk.Grid(cls.building.body)
        body = len(cls.building.body)
        cls.open = still.plus(cls.building.triangles(lambda role: not revolving(role))[body:])
        cls.shut = still.plus(cls.building.triangles(lambda role: False)[body:])
        cls.inner = still.plus(cls.building.triangles(lambda role: not role.startswith("MainDoor") and not revolving(role))[body:])

    def outside(self, grid):
        return 0.0, grid.y0 + 0.5, 0.0

    def test_every_room_is_reached_from_the_street_by_the_swing_doors(self):
        found = self.open.flood(self.outside(self.open))
        rooms = self.building.rooms()
        self.assertGreater(len(rooms), 40)
        self.assertEqual([], [n for n, at in rooms.items() if not self.open.reaches(found, at)])

    def test_no_room_is_reached_with_the_doors_shut_so_the_drum_is_no_way_in(self):
        found = self.shut.flood(self.outside(self.shut))
        self.assertEqual([], [n for n, at in self.building.rooms().items() if self.shut.reaches(found, at)])

    def test_the_back_exits_lead_out(self):
        found = self.inner.flood(self.building.slots["Room_BackCorridor"]["position"] if "Room_BackCorridor" in self.building.slots else
                                 (0.0, 25.5 - CY, GROUND))
        for x in (-1.2 - CX, 34.2 - CX):
            self.assertTrue(self.inner.reaches(found, (x, 25.5 - CY, 0.0), near=1.5) or self.inner.reaches(found, (x, 25.5 - CY, GROUND), near=1.5),
                            f"no way out at {x}")


class UpperStoreys(unittest.TestCase):
    def test_the_restaurant_the_plant_and_the_roof_are_reached_and_shut_off(self):
        building = subset(big.loaded(NAME), HIGH)
        still = walk.Grid(building.body)
        body = len(building.body)
        start = building.slots["Room_Passage22" if "Room_Passage22" in building.slots else "Room_ServicePassage"]["position"]
        for is_open, expected in ((True, True), (False, False)):
            grid = still.plus(building.triangles(lambda role, o=is_open: o)[body:])
            found = grid.flood(start)
            rooms = {n: at for n, at in building.rooms().items() if storey_of(at[2]) in HIGH and storey_of(at[2]) >= 22}
            if expected:
                self.assertIn("Room_Terrace", rooms)
                self.assertIn("Room_Roof", rooms)
                self.assertEqual([], [n for n, at in rooms.items() if not grid.reaches(found, at)])
            else:
                shut_off = [n for n in ("Room_Terrace", "Room_Roof", "Room_Kitchen", "Room_PrivateDiningA", "Room_MachineW24")
                            if n in rooms and grid.reaches(found, rooms[n])]
                self.assertEqual([], shut_off)


class StairsAllTheWay(unittest.TestCase):
    HALLS = {"W": (9.0, 12.4), "E": (20.6, 24.0)}

    def test_each_stair_is_walked_from_storey_1_to_24_and_the_west_one_to_the_roof(self):
        building = big.loaded(NAME)
        for name, (x0, x1) in self.HALLS.items():
            low, high = (x0 - CX - 0.3, 9.0 - CY - 0.3), (x1 - CX + 0.3, 15.9 - CY + 0.3)
            tris = [t for t in building.body if all(min(p[k] for p in t) < high[k] and max(p[k] for p in t) > low[k] for k in (0, 1))]
            grid = walk.Grid(tris).plus([])
            slots = [(k, building.slots[f"Room_Stair{name}_{k}"]["position"]) for k in range(1, STOREYS + 1)]
            found = grid.flood(slots[0][1])
            self.assertEqual([], [k for k, at in slots if not grid.reaches(found, at)], f"stair {name}")
            over = any(abs(z - floor_z(STOREYS)) < 0.01 for _, z in found)
            self.assertEqual(name == "W", over, f"stair {name} and the roof")


if __name__ == "__main__":
    unittest.main()
