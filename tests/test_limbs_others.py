import unittest

from tests import alienlimbs


class Others(alienlimbs.Limbs):
    group = "others"


class Dealt(unittest.TestCase):
    def test_every_alien_is_in_a_group(self):
        dealt = [i for g in alienlimbs.GROUPS for i in alienlimbs.aliens(g)]
        self.assertEqual(sorted(dealt), sorted(alienlimbs.aliens()))
