"""The other three of test_grey_sit.py's six Greys: a module of their own so that the runner takes both halves at once."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_grey_sit as whole  # noqa: E402


class GreysSitRest(whole.GreysSit):
    FIRST = 1


if __name__ == "__main__":
    unittest.main()
