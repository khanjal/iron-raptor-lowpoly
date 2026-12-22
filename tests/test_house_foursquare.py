"""GB_House_Foursquare_01, held to tests/house_checks.py."""
import unittest

from tests.house_checks import HouseChecks


class Foursquare(HouseChecks, unittest.TestCase):
    HOUSE = "GB_House_Foursquare_01"


if __name__ == "__main__":
    unittest.main()
