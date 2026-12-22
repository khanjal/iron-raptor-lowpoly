"""The walk-through tests of test_big_buildings.py, run on the hospital: walking it, its stairs and its storeys. Its doors are in
test_big_hospital_doors.py, to keep each module quick. Standard library only."""
import unittest

from tests import test_big_buildings as big

HOSPITAL = ("GB_Hospital_01",)


class Walk(big.Walk):
    IDS = HOSPITAL


class Guards(big.Guards):
    IDS = HOSPITAL


class Stairs(big.Stairs):
    IDS = HOSPITAL


class PanesAndStoreys(big.PanesAndStoreys):
    IDS = HOSPITAL


if __name__ == "__main__":
    unittest.main()
