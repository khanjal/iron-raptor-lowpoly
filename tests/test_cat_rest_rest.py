"""The other half of test_cat_rest.py's cats: a module of their own so that the runner walks both halves at once."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_cat_rest as whole  # noqa: E402


class CatRestRest(whole.CatRest):
    HALF = 1


if __name__ == "__main__":
    unittest.main()
