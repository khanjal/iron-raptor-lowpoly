"""GB_MobileHome_Single_03, held to tests/mobile_checks.py, its wheels and hitch too."""
import unittest

from tests.mobile_checks import MobileChecks, WheelChecks


class Single3(WheelChecks, MobileChecks, unittest.TestCase):
    HOUSE = "GB_MobileHome_Single_03"


if __name__ == "__main__":
    unittest.main()
