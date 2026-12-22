import math

from tests import aliencheck, glbrig


class Watcher(aliencheck.Race):
    race = "Watcher"
    feet = "Foot_"
    test_no_limb_passes_through_another = None          # in test_alien_watcher_limbs.py
