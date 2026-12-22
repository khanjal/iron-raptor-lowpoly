"""damage() drops small loose parts; a part that others hang from stays (props_lib._Contacts). Runs without Blender."""
import ast
import unittest
from pathlib import Path

SOURCE = Path(__file__).resolve().parent.parent / "art" / "scripts" / "props_lib.py"


def contacts(near):
    """The _Contacts class of props_lib with a hand-made touching graph; vert n stands for part n."""
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    node = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "_Contacts")
    scope = {}
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(SOURCE), "exec"), scope)  # NOSONAR: our own source
    made = scope["_Contacts"].__new__(scope["_Contacts"])
    made.of = {i: i for i in near}
    made.near = {i: set(v) for i, v in near.items()}
    return made


class Supports(unittest.TestCase):
    def test_a_stick_with_a_knob_on_it_stays(self):
        broom = contacts({0: [1], 1: [0, 2], 2: [1]})            # head - stick - knob
        self.assertFalse(broom.drop(1))
        self.assertTrue(broom.drop(2))
        self.assertTrue(broom.drop(1))                           # nothing hangs from it any more

    def test_one_of_two_supports_can_go(self):
        ring = contacts({0: [1, 2], 1: [0, 3], 2: [0, 3], 3: [1, 2]})
        self.assertTrue(ring.drop(1))
        self.assertFalse(ring.drop(2))


if __name__ == "__main__":
    unittest.main()
