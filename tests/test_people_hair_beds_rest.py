"""More of test_people_hair_beds.py, every other key of the pilot: a module of its own so that the runner walks them side by side."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_people_hair_beds as beds  # noqa: E402


class HairInBedRest(beds.HairInBed):
    WHO = ("GP_Nordic_02",)
    FIRST, STEP = 0, 2


if __name__ == "__main__":
    unittest.main()
