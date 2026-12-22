"""The other half of test_people_arms.py's people: a module of their own so that the runner walks both halves at once."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_people_arms as whole  # noqa: E402
from peoplerig import PEOPLE  # noqa: E402


class PeopleArmsRest(whole.PeopleArms):
    WHOSE = PEOPLE[1::2]


if __name__ == "__main__":
    unittest.main()
