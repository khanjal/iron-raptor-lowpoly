"""More of test_people_hair_beds.py, the six with shorter hair: a module of their own so that the runner walks them side by side."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_people_hair_beds as beds  # noqa: E402


class HairInBedLast(beds.HairInBed):
    WHO = ("GP_Nordic_03", "GP_Nordic_04", "GP_Nordic_05", "GP_Nordic_06", "GP_Nordic_08", "GP_Nordic_09")


if __name__ == "__main__":
    unittest.main()
