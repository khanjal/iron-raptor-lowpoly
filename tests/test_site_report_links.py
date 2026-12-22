"""The site's report links name issue forms and prefill their fields by id, so renaming a form or a field must fail here."""
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORMS = ROOT / ".github" / "ISSUE_TEMPLATE"
APP = (ROOT / "site" / "app.js").read_text(encoding="utf-8")
HTML = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
WORDS = (ROOT / "site" / "report.js").read_text(encoding="utf-8")
NODE = shutil.which("node")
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

    def test_the_footer_sends_no_query_and_a_bad_hash_does_not_throw(self):
        self.assertIn("location.origin + location.pathname + (state.current", APP)
        self.assertNotIn("url: location.href", APP)
        self.assertEqual(1, APP.count("decodeURIComponent("))
        self.assertRegex(APP, r"try \{ return decodeURIComponent\(raw\); \} catch")
        self.assertIn("'pointerdown', 'focus', 'click'", APP)

    def test_new_tab_links_do_not_hand_over_the_opener(self):
        for link in ("v-report", "v-suggest", "site-report"):
            self.assertRegex(HTML, rf'<a id="{link}" [^>]*target="_blank" rel="noopener"')


def part(role, is_open, at_start, kind="hinge"):
    return {"role": role, "kind": kind, "open": is_open, "atStart": at_start}


@unittest.skipUnless(NODE, "node is not installed")
class ReportWords(unittest.TestCase):
    def words(self, state, limit=600):
        script = f"{WORDS}\nprocess.stdout.write(JSON.stringify(reportWords({json.dumps(state)}, {limit})));"
        run = subprocess.run([NODE, "--input-type=module"], input=script, capture_output=True, encoding="utf-8", check=True)
        return json.loads(run.stdout)

    def test_an_untouched_model_says_nothing(self):
        self.assertEqual("", self.words({"clip": "Idle", "startClip": "Idle"}))

    def test_a_part_that_rests_open_is_only_told_when_closed(self):
        self.assertEqual("", self.words({"parts": [part("ShipRamp", True, True)]}))
        self.assertEqual("Closed: ShipRamp", self.words({"parts": [part("ShipRamp", False, True)]}))

    def test_a_spinning_part_is_turning_not_open(self):
        self.assertEqual("Turning: Wheel_FR", self.words({"parts": [part("Wheel_FR", True, False, "spin")]}))

    def test_choices_clip_and_open_parts_in_order(self):
        state = {"options": ["Antlers: Spike"], "look": ["Colour: Red"], "clip": "Walk", "startClip": "Idle", "parts": [part("Door_FL", True, False)]}
        self.assertEqual("Antlers: Spike; Colour: Red; Clip: Walk; Open: Door_FL", self.words(state))

    def test_long_text_is_cut_at_a_whole_item(self):
        self.assertEqual("aaaa; bbbb; \u2026", self.words({"look": ["aaaa", "bbbb", "cccc"]}, 14))


if __name__ == "__main__":
    unittest.main()
