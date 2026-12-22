"""The other half of test_people_feet.py's people: a module of their own so that the runner walks both halves at once."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_people_feet as whole  # noqa: E402


class PeopleFeetRest(whole.PeopleFeet):
    HALF = 1


if __name__ == "__main__":
    unittest.main()
