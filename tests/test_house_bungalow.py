"""GB_House_Bungalow_01, held to tests/house_checks.py."""
import unittest

from tests.house_checks import HouseChecks


class Bungalow(HouseChecks, unittest.TestCase):
    HOUSE = "GB_House_Bungalow_01"


if __name__ == "__main__":
    unittest.main()
