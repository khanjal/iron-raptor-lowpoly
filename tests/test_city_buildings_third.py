"""The third quarter of test_city_buildings.py's buildings: a module of its own so that the runner looks at all four at once."""

import unittest

from tests import test_city_buildings as city


class CityBuildingsThird(city.CityBuildings):
    part = 2


if __name__ == "__main__":
    unittest.main()
