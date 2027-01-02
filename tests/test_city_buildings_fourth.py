"""The fourth quarter of test_city_buildings.py's models: a module of their own so that the runner walks the quarters at once."""

import unittest

from tests import test_city_buildings as whole


class CityBuildingsFourth(whole.CityBuildings):
    FIRST = 3


if __name__ == "__main__":
    unittest.main()
