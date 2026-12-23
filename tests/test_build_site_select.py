"""What tools/build_site_assets.py builds from --groups, --only and PART. The file imports bpy, so its choosing functions are read out of it."""

import ast
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import argparse
import catalog


def functions(*names):
    tree = ast.parse((ROOT / "tools" / "build_site_assets.py").read_text(encoding="utf-8"))
    tree.body = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    space = {"argparse": argparse}
    exec(compile(tree, "build_site_assets.py", "exec"), space)
    return [space[name] for name in names]


command_line, names_of, select, chosen = functions("command_line", "names_of", "select", "chosen")
BUILD = {"a": {"ids": ["A1", "A2"]}, "b": {"ids": ["B1"]}, "folk": {"kind": "people", "people": {"farmer": "GP_Farmer_01"}}}


class Choosing(unittest.TestCase):
    def test_command_line(self):
        self.assertEqual(command_line(["--groups", "a,b", "--only", "A1", "--background"]), (["a", "b"], ["A1"]))
        self.assertEqual(command_line([]), (None, None))

    def test_all_groups_are_shared_out_without_groups(self):
        self.assertEqual(select(None, None, None, BUILD), ["a", "b", "folk"])
        self.assertEqual(select(None, None, "1/2", BUILD), ["a", "folk"])
        self.assertEqual(select(None, None, "2/2", BUILD), ["b"])
        self.assertEqual(select(["b"], None, "2/2", BUILD), [])

    def test_only_keeps_the_groups_that_hold_a_name(self):
        self.assertEqual(select(None, ["farmer", "B1"], None, BUILD), ["b", "folk"])
        self.assertEqual(select(["a", "b"], ["A2"], "2/2", BUILD), [])      # judged over both groups: the other part builds it

    def test_mistakes_are_refused(self):
        for groups, only in ((["c"], None), ([""], None), (None, ["A3"]), (["a"], ["B1"]), (["folk"], ["GP_Farmer_01"])):
            with self.assertRaises(ValueError, msg=(groups, only)):
                select(groups, only, "1/2", BUILD)

    def test_through_the_mcp_only_is_judged_too(self):
        self.assertEqual(chosen(["a", "folk"], ["farmer"], [], {"PART": "2/2"}, BUILD), (["folk"], ["farmer"]))
        with self.assertRaises(ValueError):
            chosen(["a"], ["cow"], [], {}, BUILD)
        self.assertEqual(chosen(None, None, ["--only", "B1"], {}, BUILD), (["b"], ["B1"]))

    def test_every_group_of_the_catalog_has_names(self):
        for name, group in catalog.BUILD.items():
            self.assertTrue(names_of(group), name)


if __name__ == "__main__":
    unittest.main()
