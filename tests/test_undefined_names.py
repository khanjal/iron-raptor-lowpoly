"""Every global name a script reads exists: nothing in CI runs the scripts that solve poses or render, so a lost import shows only here."""

import builtins
import dis
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODULE_NAMES = {"__file__", "__name__", "__doc__", "__package__", "__spec__"}
HANDED_IN = {"quadruped_walk.py": ["SHOULDER_SLIDE"]}       # set by the script that runs it (gn_animal_clips.py)


def codes(code):
    yield code
    for const in code.co_consts:
        if isinstance(const, types.CodeType):
            yield from codes(const)


def undefined(source, name):
    """The global names read in a source that neither the module nor Python defines; None where a star import hides them."""
    if "import *" in source:
        return None
    top = compile(source, name, "exec")
    steps = [(code is top, step) for code in codes(top) for step in dis.get_instructions(code)]
    known = {step.argval for at_top, step in steps if step.opname == "STORE_GLOBAL" or (at_top and step.opname == "STORE_NAME")}
    read = {step.argval for at_top, step in steps if step.opname == "LOAD_GLOBAL" or (at_top and step.opname == "LOAD_NAME")}
    return sorted(read - known - MODULE_NAMES - set(dir(builtins)))


class UndefinedNames(unittest.TestCase):
    def test_the_check_finds_a_lost_name(self):
        self.assertEqual(undefined("def f(a):\n    return a.cross(Z)\n", "sample"), ["Z"])
        self.assertEqual(undefined("import os\nZ = 1\ndef f():\n    return os, Z, len\n", "sample"), [])

    def test_no_script_reads_an_undefined_name(self):
        for folder in ("art/scripts", "tools"):
            for path in sorted((ROOT / folder).rglob("*.py")):
                with self.subTest(script=path.relative_to(ROOT).as_posix()):
                    self.assertIn(undefined(path.read_text(encoding="utf-8"), path.name), (None, HANDED_IN.get(path.name, [])))


if __name__ == "__main__":
    unittest.main()
