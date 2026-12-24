"""GB_MobileHome_Double_01, held to tests/mobile_checks.py."""
import unittest

from tests.mobile_checks import MobileChecks


class Double(MobileChecks, unittest.TestCase):
    HOUSE = "GB_MobileHome_Double_01"


if __name__ == "__main__":
    unittest.main()
