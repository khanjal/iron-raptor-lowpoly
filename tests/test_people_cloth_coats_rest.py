"""The other half of test_people_cloth_coats.py's coats and jackets: a module of their own so that the runner walks both halves at once."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_people_cloth as cloth  # noqa: E402


class PeopleCoatsRest(cloth.PeopleCloth):
    NAMES = tuple(cloth.LONG)[len(cloth.PeopleCloth.NAMES) + 1::2]


if __name__ == "__main__":
    unittest.main()
