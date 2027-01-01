"""The panel and the viewer together: a tap does one thing, lamps stay on while a color is picked, the model stays in view (needs Node for the first two)."""
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

SITE = Path(__file__).resolve().parents[1] / "site"
NODE = shutil.which("node")

# The viewer without three.js and the panel without a page: enough to run the methods that decide what a tap and an open color row do.
SETUP = """
const nodes = {};
globalThis.document = { getElementById: (id) => (nodes[id] ??= {}) };
const viewer = Object.create(Viewer.prototype);
Object.assign(viewer, { lightsOn: true, evenLight: false, highlight: null, root: null, onPartsChanged() {},
  ambient: [[{ intensity: 0 }, 1]], lights: [{ when: 'door_open', base: 10, light: {} }, { when: 'on', base: 10, light: {} }],
  parts: { Door: { role: 'Door', kind: 'hinge', under: [], target: 0 } } });
const row = { part: { part: 'Body', swatch: 5 }, quick: {}, button: { setAttribute() {} },
  node: { hidden: false, classList: { toggle() {} }, parentElement: null } };
const panel = Object.create(Panel.prototype);
Object.assign(panel, { viewer, colorRows: [row], openRow: null, pointed: null, evenOff: false, hasLights: true });
viewer.onPick = (swatch) => panel.pick(swatch);
const extra = {};
const state = () => ({ ...extra, open: panel.openRow === row, door: viewer.parts.Door.target, room: viewer.ambient[0][0].intensity,
  doorLamp: viewer.lights[0].light.visible, lamp: viewer.lights[1].light.visible });
"""


def without_imports(name):
    return re.sub(r"^(import .*|export (?=class|function|const))", lambda m: "" if m[0].startswith("export") else "//", (SITE / name).read_text(encoding="utf-8"), flags=re.M)


@unittest.skipUnless(NODE, "node is not installed")
class Taps(unittest.TestCase):
    def after(self, actions):
        panel = without_imports("panel.js")
        viewer = without_imports("viewer.js")
        script = (f"const {{ Panel }} = (() => {{ {panel}\nreturn {{ Panel }}; }})();\n"
                  f"const {{ Viewer }} = (() => {{ class GLTFLoader {{ setMeshoptDecoder() {{}} }}\n{viewer}\nreturn {{ Viewer }}; }})();\n"
                  f"{SETUP}\n{actions}\nprocess.stdout.write(JSON.stringify(state())); process.exit();")
        run = subprocess.run([NODE, "--input-type=module"], input=script, capture_output=True, encoding="utf-8", check=False)
        self.assertEqual(0, run.returncode, run.stderr[-800:])
        return json.loads(run.stdout)

    def test_a_tap_on_a_door_opens_it_and_picks_no_color(self):
        self.assertEqual({"open": False, "door": 1, "room": 0.28, "doorLamp": True, "lamp": True}, self.after("viewer._tap({ role: 'Door', swatch: 5 });"))

    def test_a_tap_elsewhere_picks_the_color_and_leaves_the_door(self):
        self.assertEqual({"open": True, "door": 0, "room": 1, "doorLamp": False, "lamp": True}, self.after("viewer._tap({ role: null, swatch: 5 });"))

    def test_the_lamps_stay_on_while_a_color_row_is_open(self):
        self.assertEqual({"open": True, "door": 1, "room": 1, "doorLamp": True, "lamp": True},
                         self.after("viewer.togglePart('Door'); panel.showRow(row);"))

    def test_an_open_color_row_weakens_the_lamps_only_while_it_is_open(self):
        self.assertEqual({"open": False, "door": 1, "room": 0.28, "doorLamp": True, "lamp": True, "weak": True},
                         self.after("viewer.togglePart('Door'); panel.showRow(row); extra.weak = viewer.lights[0].light.intensity < 10; panel.showRow(null);"
                                    " extra.weak &&= viewer.lights[0].light.intensity === 10;"))

    def test_the_lamps_go_out_with_the_lights(self):
        self.assertEqual({"open": True, "door": 1, "room": 1, "doorLamp": False, "lamp": False},
                         self.after("viewer.togglePart('Door'); panel.showRow(row); viewer.setLights(false);"))


@unittest.skipUnless(NODE, "node is not installed")
class EmptiedGroups(unittest.TestCase):
    """A choice that leaves another group empty (the wardrobe's hoodie: no jacket) shows in that group's buttons too."""
    OPTIONS = [{"name": "Top", "none": None, "default": "Shirt", "choices": [{"name": "Shirt"}, {"name": "Hoodie", "without": ["Jacket"]}]},
               {"name": "Jacket", "none": "None", "default": "Blazer", "choices": [{"name": "Blazer"}]}]

    def jacket(self, top):
        script = (f"const {{ Panel }} = (() => {{ {without_imports('panel.js')}\nreturn {{ Panel }}; }})();\n"
                  f"const panel = Object.create(Panel.prototype);\nObject.assign(panel, {{ options: {json.dumps(self.OPTIONS)}, picked: new Map([['Top', '{top}']]) }});\n"
                  "process.stdout.write(JSON.stringify([panel.choiceName(panel.options[1]), panel.optionWords()])); process.exit();")
        run = subprocess.run([NODE, "--input-type=module"], input=script, capture_output=True, encoding="utf-8", check=False)
        self.assertEqual(0, run.returncode, run.stderr[-800:])
        return json.loads(run.stdout)

    def test_a_group_left_empty_says_so(self):
        self.assertEqual(["None", ["Top: Hoodie"]], self.jacket("Hoodie"))

    def test_it_comes_back_with_another_choice(self):
        self.assertEqual(["Blazer", []], self.jacket("Shirt"))


class ModelInView(unittest.TestCase):
    CSS = re.sub(r"/\*.*?\*/", "", (SITE / "style.css").read_text(encoding="utf-8"), flags=re.S).split("@media (max-width: 62rem)")[0]

    def rule(self, selector):
        return re.search(r"^" + re.escape(selector) + r" \{([^}]*)\}", self.CSS, flags=re.M)[1]

    def test_beside_the_grid_only_the_settings_scroll(self):
        self.assertRegex(self.rule(".viewer"), r"display:\s*flex")
        self.assertRegex(self.rule(".viewer"), r"overflow:\s*hidden")
        self.assertRegex(self.rule(".panel"), r"overflow:\s*auto")
        self.assertRegex(self.rule(".panel"), r"min-height:\s*0")
        self.assertRegex(self.rule(".stage"), r"flex:\s*none")
        self.assertRegex(self.rule(".stage"), r"max-height:\s*\d+vh")

    def test_on_a_wide_window_the_page_never_scrolls(self):
        css = re.sub(r"/\*.*?\*/", "", (SITE / "style.css").read_text(encoding="utf-8"), flags=re.S)
        wide = re.search(r"@media \(min-width: 62\.01rem\) \{(.*?)\n\}", css, flags=re.S)[1]
        self.assertRegex(wide, r"html, body \{[^}]*height:\s*100dvh;\s*min-height:\s*0;\s*overflow:\s*hidden")
        self.assertRegex(wide, r"\.layout, \.layout\.has-viewer \{[^}]*min-height:\s*0;[^}]*grid-template-rows:\s*minmax\(0, 1fr\)")
        self.assertRegex(wide, r"main \{[^}]*overflow:\s*auto")
        self.assertRegex(self.rule("#filters"), r"overscroll-behavior:\s*contain")

    def test_the_list_takes_the_scroll_keys_and_goes_back_to_its_top(self):
        app = (SITE / "app.js").read_text(encoding="utf-8")
        self.assertIn('<main tabindex="-1">', (SITE / "index.html").read_text(encoding="utf-8"))
        self.assertRegex(app, r"e\.target === document\.body && \[[^]]*'PageDown'[^]]*\]\.includes\(e\.key\)\) document\.querySelector\('main'\)\.focus")
        self.assertIn("if (clickedColumn || (state.current && state.max) || matchMedia('(max-width: 62rem)').matches) return;", app)
        self.assertIn("document.querySelector('main').scrollTo(0, 0);", app)

    def test_the_page_behind_a_drawer_or_a_model_stays_put(self):
        css = (SITE / "style.css").read_text(encoding="utf-8")
        self.assertIn("html:has(#filters.open), html:has(.viewer:not([hidden])) { overflow: hidden; }", css)

    def test_a_new_model_takes_the_even_light_note_away(self):
        render = re.search(r"\n  render\(.*?\n  }\n", (SITE / "panel.js").read_text(encoding="utf-8"), flags=re.S)[0]
        self.assertIn("this.syncEven();", render)


if __name__ == "__main__":
    unittest.main()
