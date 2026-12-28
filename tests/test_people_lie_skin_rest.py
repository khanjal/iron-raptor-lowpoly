"""The other half of test_people_lie_skin.py, in a file of its own for the time it takes."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_people_lie_skin  # noqa: E402


class SkinRunsSmooth(test_people_lie_skin.SkinRunsSmooth):
    PART = 1


if __name__ == "__main__":
    unittest.main()
