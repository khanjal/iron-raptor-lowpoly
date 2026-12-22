"""Back and Esc leave an expanded viewer: it shrinks first, and a closed viewer is never left on screen."""
import re
import unittest
from pathlib import Path

SITE = Path(__file__).resolve().parents[1] / "site"
APP = (SITE / "app.js").read_text(encoding="utf-8")
CSS = (SITE / "style.css").read_text(encoding="utf-8")


class ViewerBack(unittest.TestCase):
    def test_a_closed_viewer_is_hidden_when_it_was_expanded(self):
        # .viewer.max sets display, so .viewer[hidden] alone loses to it.
        self.assertRegex(CSS, r"\.viewer\.max\[hidden\][^{]*\{\s*display:\s*none")

    def test_back_and_escape_shrink_before_they_close(self):
        body = re.search(r"function backOut\(\) \{(.*?)\n\}", APP, re.S)
        self.assertIsNotNone(body)
        self.assertIn("if (shrinksFirst()) setMax(false); else closeViewer();", body.group(1))
        self.assertIn("shrinksFirst = () => state.max && !matchMedia('(max-width: 62rem)').matches", APP)
        self.assertIn("@media (max-width: 62rem)", CSS)
        self.assertIn("$('close').addEventListener('click', backOut)", APP)
        self.assertRegex(APP, r"'Escape' && state\.current\) backOut\(\)")


if __name__ == "__main__":
    unittest.main()
