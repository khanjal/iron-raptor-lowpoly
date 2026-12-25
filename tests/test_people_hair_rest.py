"""The rest of test_people_hair.py's people, every other one: a module of their own so that the runner walks both halves at once."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_people_hair as hair  # noqa: E402


class PeopleHairRest(hair.PeopleHair):
    walked = hair.LONG_HAIR[1::2]


if __name__ == "__main__":
    unittest.main()
