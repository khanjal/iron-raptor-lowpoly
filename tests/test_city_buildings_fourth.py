"""The fourth quarter of test_city_buildings.py's buildings: a module of its own so that the runner looks at all four at once."""

import unittest

from tests import test_city_buildings as city


class CityBuildingsFourth(city.CityBuildings):
    part = 3


if __name__ == "__main__":
    unittest.main()
