"""The last third of test_people_transitions.py's people: a module of their own so that the runner walks the thirds at once."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_people_transitions as transitions  # noqa: E402


class PeopleTransitionsLast(transitions.PeopleTransitions):
    FIRST = 2


if __name__ == "__main__":
    unittest.main()
