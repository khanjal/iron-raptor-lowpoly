"""The rest of test_people_transitions.py's people, every other one: a module of their own so that the runner walks both halves at once."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_people_transitions as transitions  # noqa: E402


class PeopleTransitionsRest(transitions.PeopleTransitions):
    FIRST = 1


if __name__ == "__main__":
    unittest.main()
