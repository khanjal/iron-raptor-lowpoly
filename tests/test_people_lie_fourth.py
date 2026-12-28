"""The fourth fifth of test_people_lie.py's people: a module of their own so that the runner walks the parts at once."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_people_lie as whole  # noqa: E402


@unittest.skipUnless(whole.files(), "no GLB has the sleep clips yet")
class SleepingFourth(whole.Sleeping):
    PART = 3


if __name__ == "__main__":
    unittest.main()
