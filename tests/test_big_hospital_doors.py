"""The door tests of test_big_buildings.py, run on the hospital. Standard library only."""
import unittest

from tests import test_big_buildings as big
from tests.test_big_hospital import HOSPITAL


class Doors(big.Doors):
    IDS = HOSPITAL


if __name__ == "__main__":
    unittest.main()
