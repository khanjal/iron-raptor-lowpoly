"""The door tests of test_big_buildings.py, run on the university hall. Standard library only."""
import unittest

from tests import test_big_buildings as big
from tests.test_big_university import UNIVERSITY


class Doors(big.Doors):
    IDS = UNIVERSITY


if __name__ == "__main__":
    unittest.main()
