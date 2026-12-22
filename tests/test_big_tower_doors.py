"""The doors, stairs, guards and lifts of the glass tower, on the storeys that differ (the others are copies: test_big_tower_plan.py). Standard library
only."""
import unittest

from tests import test_big_buildings as big
from tests.test_big_tower import HIGH, LOW, NAME, storeys_of

PARTS = ("LiftCarA", "LiftCarD")


class Doors(big.Doors):
    IDS = (NAME,)

    @classmethod
    def setUpClass(cls):
        building = big.loaded(NAME)
        cls.whole = building
        cls.buildings = [storeys_of(LOW), storeys_of(HIGH)]

    def test_a_door_crosses_nothing_on_its_way(self):
        for building in self.buildings:
            for role in building.parts:
                if not role.startswith(big.CAR):
                    self.check_door(building, role)

    def test_the_lift_cars_and_their_doors_cross_nothing(self):
        cars = [c for c in self.whole.cars() if c in PARTS]
        self.assertEqual(len(PARTS), len(cars))
        for car in cars:
            self.check_car(self.whole, car)
        for role in (r for r in self.whole.parts if r.startswith(big.CAR_DOOR)):
            own = self.whole.spec[role]
            self.assertEqual([], big.once(big.crossing_steps, self.whole.parts[role], big.near_swing(self.whole, role), own), role)

    def turning(self, role):
        return role.startswith("Revolving")

    def test_a_shut_door_leaves_no_daylight(self):
        for building in self.buildings:
            for role in building.parts:
                if building.spec[role]["kind"] != "lift" and not self.turning(role):
                    close = big.near_swing(building, role)
                    self.assertLess(big.once(big.shut_daylight, building.shut[role], close, building.spec[role]), big.SHUT, role)

    def test_an_open_door_leaves_room_to_pass(self):
        for building in self.buildings:
            for name, roles in big.doors(building).items():
                if not self.turning(name):
                    self.assertGreaterEqual(big.clear_width(building, roles), big.CLEAR, name)


if __name__ == "__main__":
    unittest.main()
