"""The second quarter of test_city_buildings.py's models: a module of their own so that the runner walks the quarters at once."""

import unittest

from tests import test_city_buildings as whole


class CityBuildingsSecond(whole.CityBuildings):
    FIRST = 1


if __name__ == "__main__":
    unittest.main()
