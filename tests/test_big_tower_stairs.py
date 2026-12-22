"""Both stairs of the glass tower walked over their whole height; the rest of the walk is test_big_tower.py. Standard library only."""
import unittest

from tests import test_big_buildings as big
from tests import walk
from tests.test_big_tower import CX, CY, NAME, STOREYS, floor_z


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
