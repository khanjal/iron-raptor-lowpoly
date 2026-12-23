"""Whoever takes a fresh_mesh inlay apart by name takes all of it: a value added there must not stop another family from building."""

import ast
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "art" / "scripts"


def appended():
    """How many values fresh_mesh puts into one inlay."""
    for node in ast.walk(ast.parse((SCRIPTS / "fresh_mesh.py").read_text(encoding="utf-8"))):
        if isinstance(node, ast.Call) and ast.unparse(node.func) == "self.inlays.append":
            return len(node.args[0].elts)
    raise AssertionError("fresh_mesh.py no longer appends to inlays")


class Inlays(unittest.TestCase):
    def test_every_loop_over_inlays_takes_all_of_each(self):
        size = appended()
        for path in sorted(SCRIPTS.glob("*.py")):
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if isinstance(node, (ast.comprehension, ast.For)) and ast.unparse(node.iter).endswith(".inlays") and isinstance(node.target, ast.Tuple):
                    with self.subTest(path.name, line=node.iter.lineno):
                        if not any(isinstance(n, ast.Starred) for n in node.target.elts):
                            self.assertEqual(len(node.target.elts), size)


if __name__ == "__main__":
    unittest.main()
