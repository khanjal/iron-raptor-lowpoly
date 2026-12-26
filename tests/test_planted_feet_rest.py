"""The other half of test_planted_feet.py's animals: a module of their own so that the runner walks both halves at once."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_planted_feet as whole  # noqa: E402


class PlantedFeetRest(whole.PlantedFeet):
    HALF = 1


if __name__ == "__main__":
    unittest.main()
