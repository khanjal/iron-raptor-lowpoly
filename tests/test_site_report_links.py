"""The site's report links name issue forms and prefill their fields by id, so renaming a form or a field must fail here."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORMS = ROOT / ".github" / "ISSUE_TEMPLATE"
APP = (ROOT / "site" / "app.js").read_text(encoding="utf-8")
HTML = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
CALLS = re.findall(r"issueUrl\('(\w+\.yml)',\s*\{([^{}]*)\}\)", APP)


def text_fields(template):
    """Ids of the form's input and textarea fields, the ones GitHub fills from the address."""
    blocks = re.split(r"^  - type: ", (FORMS / template).read_text(encoding="utf-8"), flags=re.M)
    found = (re.match(r"(?:input|textarea)\s+id: (\w+)", block) for block in blocks)
    return {match.group(1) for match in found if match}


class ReportLinks(unittest.TestCase):
    def test_every_template_the_site_names_exists(self):
        named = set(re.findall(r"\b\w+\.yml\b", APP + HTML))
        self.assertEqual({"model_problem.yml", "model_request.yml", "site_problem.yml"}, named)
        for template in named:
            self.assertTrue((FORMS / template).is_file(), template)

    def test_every_prefilled_field_is_in_its_form(self):
        self.assertEqual(3, len(CALLS))
        for template, body in CALLS:
            keys = {part.split(":")[0].strip() for part in body.split(",")} - {"title"}
            self.assertTrue(keys, template)
            self.assertLessEqual(keys, text_fields(template), template)

    def test_the_report_says_what_was_chosen_from_the_pages_state_not_the_address(self):
        body = re.search(r"function chosenWords\(a\) \{(.*?)\n\}", APP.replace("\r", ""), re.S).group(1)
        for source in ("state.optionWords()", "state.lookWords()", "v.clip", "v.partStates()"):
            self.assertIn(source, body)
        self.assertNotIn("location", body)
        self.assertRegex(APP, r"state\.loaded = null;")     # no words from the last model while the next one loads

    def test_new_tab_links_do_not_hand_over_the_opener(self):
        for link in ("v-report", "v-suggest", "site-report"):
            self.assertRegex(HTML, rf'<a id="{link}" [^>]*target="_blank" rel="noopener"')


if __name__ == "__main__":
    unittest.main()
