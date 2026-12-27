"""The other animals of test_farm_rest.py: a module of their own so that the runner takes both halves at once."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_farm_rest as whole  # noqa: E402


class FarmRestRest(whole.FarmRest):
    MINE = ("Horse", "Goat", "Pig")


if __name__ == "__main__":
    unittest.main()
