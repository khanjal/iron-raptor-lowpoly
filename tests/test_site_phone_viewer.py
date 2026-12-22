"""On a phone or a tablet the model stays in view while its settings scroll: the sheet does not scroll, the settings under the model do."""
import re
import unittest
from pathlib import Path

CSS = (Path(__file__).resolve().parents[1] / "site" / "style.css").read_text(encoding="utf-8")


def media(query):
    """The rules inside `@media <query> { ... }`: {selector: declarations}, later rules added to earlier ones."""
    start = CSS.index("@media " + query + " {")
    body = re.sub(r"/\*.*?\*/", "", CSS[start:CSS.index("\n}\n", start)], flags=re.S).split("{", 1)[1]
    rules = {}
    for selectors, declarations in re.findall(r"([^{}]+)\{([^{}]*)\}", body):
        for selector in selectors.split(","):
            rules[selector.strip()] = rules.get(selector.strip(), "") + declarations
    return rules


class PhoneViewer(unittest.TestCase):
    NARROW = media("(max-width: 62rem)")
    LOW = media("(max-width: 62rem) and (max-height: 32rem) and (orientation: landscape)")

    def test_the_settings_scroll_and_the_sheet_does_not(self):
        # .viewer.max too: the desktop rules for an expanded viewer are stronger than a plain .viewer here.
        for selector in (".viewer", ".viewer.max"):
            self.assertRegex(self.NARROW[selector], r"overflow:\s*hidden", selector)
            self.assertRegex(self.NARROW[selector], r"height:\s*100vh;\s*height:\s*100dvh", selector)      # the first for browsers without dvh
            self.assertRegex(self.NARROW[selector], r"display:\s*flex", selector)
        for selector in (".panel", ".viewer.max .panel"):
            self.assertRegex(self.NARROW[selector], r"overflow:\s*auto", selector)
            self.assertRegex(self.NARROW[selector], r"min-height:\s*0", selector)

    def test_the_model_leaves_room_for_the_settings(self):
        for selector, most in ((".stage", 45), (".viewer.max .stage", 60)):
            share = re.findall(r"flex(?:-basis)?:\s*(?:0 0 )?(\d+)%", self.NARROW[selector])[-1]
            self.assertLessEqual(int(share), most, selector)

    def test_the_model_shrinks_again_after_it_was_expanded(self):
        for selector in (".stage", ".viewer.max .stage"):       # without it the canvas holds the stage at its bigger size
            self.assertRegex(self.NARROW[selector], r"min-height:\s*0", selector)

    def test_a_phone_on_its_side_has_the_model_beside_the_settings(self):
        for selector in (".viewer", ".viewer.max"):
            self.assertRegex(self.LOW[selector], r"flex-direction:\s*row", selector)


if __name__ == "__main__":
    unittest.main()
