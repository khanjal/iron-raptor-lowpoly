"""Searching and counting, and previous and next in the viewer: the order, the keys and the swipe (needs Node), and how the page wires them."""
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

SITE = Path(__file__).resolve().parents[1] / "site"
APP = (SITE / "app.js").read_text(encoding="utf-8")
CSS = (SITE / "style.css").read_text(encoding="utf-8")
HTML = (SITE / "index.html").read_text(encoding="utf-8")
NODE = shutil.which("node")


@unittest.skipUnless(NODE, "node is not installed")
class Logic(unittest.TestCase):
    def run_js(self, expression):
        code = (SITE / "browse.js").read_text(encoding="utf-8").replace("export ", "")
        script = f"{code}\nprocess.stdout.write(JSON.stringify({expression})); process.exit();"
        run = subprocess.run([NODE, "--input-type=module"], input=script, capture_output=True, encoding="utf-8", check=False)
        self.assertEqual(0, run.returncode, run.stderr[-800:])
        return json.loads(run.stdout)

    def place(self, shown, model):
        out = self.run_js(f"placeIn({json.dumps([{'id': i} for i in shown])}, [{{id:'a'}},{{id:'b'}},{{id:'c'}},{{id:'d'}}], '{model}')")
        return out["index"], out["count"], out["prev"] and out["prev"]["id"], out["next"] and out["next"]["id"]

    def test_the_order_is_the_filtered_list_and_the_ends_do_not_wrap(self):
        self.assertEqual((0, 2, None, "d"), self.place(["b", "d"], "b"))
        self.assertEqual((1, 2, "b", None), self.place(["b", "d"], "d"))

    def test_a_model_the_filters_leave_out_is_placed_among_all_models(self):
        self.assertEqual((2, 4, "b", "d"), self.place(["a", "b"], "c"))
        self.assertEqual((2, 4, "b", "d"), self.place([], "c"))

    MODELS = """[
        {id: 'a', type: 'animals/dog/collie', tags: ['red', 'brown'], haystack: 'collie dog red brown', clips: 1},
        {id: 'b', type: 'animals/dog/beagle', tags: ['brown'], haystack: 'beagle dog brown', clips: 0},
        {id: 'c', type: 'vehicle/car', tags: ['red', 'gray'], haystack: 'car red gray', clips: 0}]"""

    def tally(self, filters):
        return self.run_js(f"(() => {{ const r = tally({self.MODELS}, {filters}); return {{ list: r.list.map((a) => a.id), tags: Object.fromEntries(r.tags), "
                           "features: Object.fromEntries(r.features), categories: Object.fromEntries(r.categories) }; })()")

    def test_one_pass_gives_the_list_and_every_count(self):
        found = self.tally("{ features: [{ id: 'animated', has: (a) => a.clips > 0, on: false }] }")
        self.assertEqual(["a", "b", "c"], found["list"])
        self.assertEqual({"red": 2, "brown": 2, "gray": 1}, found["tags"])
        self.assertEqual({"animated": 1}, found["features"])
        self.assertEqual({"": 3, "animals": 2, "animals/dog": 2, "animals/dog/collie": 1, "animals/dog/beagle": 1, "vehicle": 1, "vehicle/car": 1}, found["categories"])

    def test_every_word_tag_and_feature_must_match_in_either_spelling(self):
        self.assertEqual(["c"], self.tally("{ q: 'RED Grey' }")["list"])
        self.assertEqual(["a"], self.tally("{ q: 'dog', tags: new Set(['red']) }")["list"])
        self.assertEqual(["a"], self.tally("{ features: [{ id: 'animated', has: (a) => a.clips > 0, on: true }] }")["list"])
        self.assertEqual([], self.tally("{ q: 'boat' }")["list"])

    def test_the_tree_counts_other_categories_too_and_a_name_is_not_a_prefix(self):
        found = self.tally("{ q: 'red', category: 'animals' }")
        self.assertEqual(["a"], found["list"])
        self.assertEqual(1, found["categories"]["vehicle"])
        self.assertEqual({"red": 1, "brown": 1}, found["tags"])
        self.assertEqual([], self.tally("{ category: 'animal' }")["list"])

    def test_the_arrows_move_on_except_in_fields_and_with_modifiers(self):
        self.assertEqual([-1, 1, 0, 0, 0, 0], self.run_js(
            "[{key:'ArrowLeft'}, {key:'ArrowRight'}, {key:'ArrowDown'}, {key:'ArrowLeft', altKey:true}, {key:'ArrowRight', repeat:true},"
            " {key:'ArrowRight', target:{closest:(s) => s.includes('input') && s.includes('select')}}].map(keyStep)"))

    def test_a_swipe_is_long_and_sideways(self):
        self.assertEqual([1, -1, 0, 0], self.run_js("[swipeStep(-90, 10), swipeStep(90, -10), swipeStep(-30, 0), swipeStep(-90, 70)]"))

    def test_loading_ahead_is_one_file_and_not_when_saving_data(self):
        self.assertEqual({"asked": ["/models/a.glb", "/models/b.glb"], "stopped": True}, self.run_js(
            "(() => { const asked = [], signals = []; globalThis.fetch = (u, o) => { asked.push(new URL(u).pathname); signals.push(o.signal); return new Promise(() => {}); };"
            " loadAhead('models/s.glb', { saveData: true }); loadAhead(undefined, null); loadAhead('https://example.com/x.glb', null); loadAhead('models/../x.glb', null); loadAhead('models/a.glb', null); loadAhead('models/a.glb', null); loadAhead('models/b.glb', {});"
            " return { asked, stopped: signals[0].aborted }; })()"))


class Page(unittest.TestCase):
    def test_typing_reuses_the_cards_and_counts_once(self):
        self.assertEqual(1, APP.count("state.assets.map(card)"))
        self.assertEqual(1, APP.count("tally(state.assets"))
        self.assertIn("urlLater = setTimeout(writeUrlState", APP)
        self.assertIn("$('search').addEventListener('change', () => { clearTimeout(urlLater); writeUrlState(); });", APP)

    def test_the_buttons_are_named_and_large_enough(self):
        for name in ("v-prev", "v-next"):
            self.assertRegex(HTML, rf'<button id="{name}" [^>]*type="button" aria-label="')
        self.assertRegex(CSS, r"\.stage \.step \{[^}]*width: 44px; height: 44px")
        self.assertIn("aria-live", re.search(r'<output id="v-announce"[^>]*>', HTML)[0])

    def test_browsing_replaces_the_address(self):
        body = re.search(r"\nfunction browse\(step\) \{(.*?)\n\}", APP, re.S)[1]
        self.assertIn("history.replaceState(", body)
        self.assertNotIn("pushState", body)
        self.assertNotIn("location.hash =", body)

    def test_colours_asked_for_by_a_link_stay_with_its_model(self):
        body = re.search(r"\nfunction browse\(step\) \{(.*?)\n\}", APP, re.S)[1]
        self.assertIn("state.wantPaint = state.wantTheme = null", body)

    def test_an_overtaken_load_shows_nothing(self):
        body = re.search(r"\nasync function loadModel\(a\) \{(.*?)\n\}", APP, re.S)[1]
        self.assertEqual(2, len(re.findall(r"state\.current !== a\.id\) return", body)))
        self.assertIn(".stage.loading #canvas { visibility: hidden; }", CSS)

    def test_the_swipe_is_on_the_name_strip_only(self):
        self.assertIn("const strip = document.querySelector('.panel-head');", APP)
        self.assertNotIn("$('canvas').addEventListener", APP)


if __name__ == "__main__":
    unittest.main()
