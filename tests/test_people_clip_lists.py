"""Who has which clips: lying down, sleeping and getting up only the people tools/catalog.py calls sleepers. The clips in gp_clips.CLIPS are keyed on every
race (art/scripts/gp_people.py and shadow_variations.py go through all of them), and a sleep clip is solved on the sleeper's own body, which stops with an
error on one it does not know."""

import ast
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools")]
import catalog  # noqa: E402
import glbrig  # noqa: E402

GROUP = next(group for group in catalog.BUILD.values() if isinstance(group, dict) and "sleepers" in group)
SLEEP = set(GROUP["sleep_clips"])


def feeds(source, name):
    """The names of all that a dictionary of a module is made of or added to with, outside its functions."""
    out = set()
    for node in ast.parse(source).body:
        value = getattr(node, "value", None)
        made = isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id == name for target in node.targets)
        added = isinstance(value, ast.Call) and ast.unparse(value.func) == f"{name}.update"
        if made or added:
            out |= {part.id for part in ast.walk(value) if isinstance(part, ast.Name)}
            out |= {part.value for part in ast.walk(value) if isinstance(part, ast.Constant)}
    return out


class ClipLists(unittest.TestCase):
    def test_only_the_sleepers_have_the_sleep_clips(self):
        sleepers = {GROUP["people"][key] for key in GROUP["sleepers"]}
        for path in sorted((ROOT / "site" / "models").glob("GP_*.glb")):
            with self.subTest(path.stem):
                self.assertEqual(SLEEP & set(glbrig.Model(path).clips), SLEEP if path.stem in sleepers else set())

    def test_the_clips_of_every_race_hold_no_sleep_clip(self):
        source = (ROOT / "art" / "scripts" / "gp_clips.py").read_text(encoding="utf-8")
        self.assertIn("gp_transitions", feeds(source, "CLIPS"))                    # (what adds to it is found)
        self.assertEqual(feeds(source, "CLIPS") & {"gp_lie", *SLEEP}, set())
        self.assertIn("gp_lie", feeds(source, "SLEEP"))

    def test_only_those_who_make_the_sleepers_ask_for_them(self):
        asking = {path.name for folder in ("art/scripts", "tools") for path in (ROOT / folder).glob("*.py") if "gp_clips.SLEEP" in path.read_text(encoding="utf-8")}
        self.assertEqual(asking - {"gp_lie.py"}, {"gp_people.py", "build_site_assets.py"})


if __name__ == "__main__":
    unittest.main()
