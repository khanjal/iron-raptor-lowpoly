"""GB_House_Colonial_01, held to tests/house_checks.py."""
import unittest

from tests.house_checks import HouseChecks


class Colonial(HouseChecks, unittest.TestCase):
    HOUSE = "GB_House_Colonial_01"


if __name__ == "__main__":
    unittest.main()
