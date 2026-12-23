"""GB_MobileHome_Single_02, held to tests/mobile_checks.py."""
import unittest

from tests.mobile_checks import MobileChecks


class Single2(MobileChecks, unittest.TestCase):
    HOUSE = "GB_MobileHome_Single_02"


if __name__ == "__main__":
    unittest.main()
