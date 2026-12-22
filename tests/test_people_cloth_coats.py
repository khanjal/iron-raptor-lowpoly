"""The rest of test_people_cloth.py's long garments, the coats and jackets: a module of their own so that the runner walks both halves at once."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_people_cloth as cloth  # noqa: E402


class PeopleCoats(cloth.PeopleCloth):
    NAMES = tuple(cloth.LONG)[len(cloth.PeopleCloth.NAMES):]


if __name__ == "__main__":
    unittest.main()
