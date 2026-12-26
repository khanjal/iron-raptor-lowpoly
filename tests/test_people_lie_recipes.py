"""Every sleeper has a recorded recipe for LieDown and GetUp (art/data/lie_recipes.json), so that a build does not search for one."""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import catalog  # noqa: E402

GROUP = next(group for group in catalog.BUILD.values() if isinstance(group, dict) and "sleepers" in group)


class Recipes(unittest.TestCase):
    def test_every_sleeper_has_a_recorded_recipe(self):
        recipes = json.loads((ROOT / "art" / "data" / "lie_recipes.json").read_text(encoding="utf-8"))
        for key in GROUP["sleepers"]:
            who = GROUP["people"][key]
            for move in ("LieDown", "GetUp"):
                with self.subTest(who=who, move=move):
                    self.assertEqual(set(recipes.get(who, {}).get(move, {})), {"trial", "plant", "worst"})


if __name__ == "__main__":
    unittest.main()
