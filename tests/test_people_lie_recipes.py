"""Every sleeper has a recorded recipe for LieDown and GetUp (art/data/lie_recipes.json), so that a build does not search for one, and none was recorded
over the limits, but for the one known.

Whether a recipe is stale is not checked here. What it was searched from is the body as the Blender scripts draw it and the solver itself: a hash of those
would need Blender or would change with every harmless edit, and art/data/lie_moves.json only says where the sleeper ends up. The build measures every
recipe against the limits and stops if one no longer passes."""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import catalog  # noqa: E402

OVER = {("GP_Worker_01", "GetUp"): 1.17}        # no trial keeps the worker's arm within the limit getting up: the best is recorded
GROUP = next(group for group in catalog.BUILD.values() if isinstance(group, dict) and "sleepers" in group)


class Recipes(unittest.TestCase):
    def test_every_sleeper_has_a_recorded_recipe(self):
        recipes = json.loads((ROOT / "art" / "data" / "lie_recipes.json").read_text(encoding="utf-8"))
        for key in GROUP["sleepers"]:
            who = GROUP["people"][key]
            for move in ("LieDown", "GetUp"):
                with self.subTest(who=who, move=move):
                    self.assertEqual(set(recipes.get(who, {}).get(move, {})), {"trial", "plant", "worst"})
                    self.assertLessEqual(recipes[who][move]["worst"], OVER.get((who, move), 1.0))


if __name__ == "__main__":
    unittest.main()
