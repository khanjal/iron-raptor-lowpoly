"""The panel's pure logic (site/panel.js): rows of ready-made presets, their dots, which hand colors a preset clears, names for moving parts (needs Node)."""
import json
import shutil
import subprocess
import unittest
from pathlib import Path

PANEL = (Path(__file__).resolve().parents[1] / "site" / "panel.js").read_text(encoding="utf-8")
NODE = shutil.which("node")


def preset(name, *swatches, hex_="#111111"):
    return {"name": name, "swap": {str(s): hex_ for s in swatches}}


PEOPLE = [preset("As drawn"), preset("Pale skin", 24), preset("Deep skin", 24), preset("Black hair", 31), preset("Red hair", 31),
          preset("Blue clothes", 28, 12), preset("Dark clothes", 12)]
CAR = [preset("Original"), preset("Red paint", 1), preset("Two tone", 1, 2), preset("Black trim", 3)]


@unittest.skipUnless(NODE, "node is not installed")
class PanelLogic(unittest.TestCase):
    def run_js(self, expression):
        script = f"{PANEL}\nprocess.stdout.write(JSON.stringify({expression}));"
        run = subprocess.run([NODE, "--input-type=module"], input=script, capture_output=True, encoding="utf-8", check=True)
        return json.loads(run.stdout)

    def rows(self, paints):
        return self.run_js(f"presetRows({json.dumps(paints)}).map((r) => [r.label, r.presets.map((p) => p.label)])")

    def test_separate_things_named_alike_make_a_row_each(self):
        self.assertEqual([["Skin", ["As drawn", "Pale", "Deep"]], ["Hair", ["As drawn", "Black", "Red"]], ["Clothes", ["As drawn", "Blue", "Dark"]]], self.rows(PEOPLE))

    def test_otherwise_one_row_with_full_names(self):
        self.assertEqual([["Ready-made", ["Original", "Red paint", "Two tone", "Black trim"]]], self.rows(CAR))
        self.assertEqual([], self.run_js("presetRows(undefined)"))

    def test_a_preset_clears_only_the_hand_colors_of_its_row(self):
        hand = {"24": "#AAAAAA", "31": "#BBBBBB", "99": None}
        self.assertEqual({"31": "#BBBBBB", "99": None}, self.run_js(f"handAfterPreset({json.dumps(hand)}, presetRows({json.dumps(PEOPLE)})[0])"))

    def test_shown_colors_are_presets_under_hand_colors(self):
        self.assertEqual({"2": "#C"}, self.run_js("shownSwap({}, { 1: '#A', 2: '#B' }, { 1: null, 2: '#C' })"))

    def test_dots_are_the_colors_of_the_changed_parts_that_can_be_seen(self):
        paints = [preset("Pink"), {"name": "Maple", "swap": {"66": "#A8641E", "104": "#EBDDB5"}}]
        parts = [{"part": "Icing", "swatch": 66, "hex": "#D9A0A8"}, {"part": "Dough", "swatch": 95, "hex": "#C98A4B"}, {"part": "Sprinkles", "swatch": 104, "hex": "#F0EFE8"}]
        dots = lambda i, seen: self.run_js(f"presetDots(presetRows({json.dumps(paints)})[0], {i}, {json.dumps(parts)}, new Set({seen}))")
        self.assertEqual(["#A8641E", "#EBDDB5"], dots(1, [66, 95, 104]))
        self.assertEqual(["#D9A0A8", "#F0EFE8"], dots(0, [66, 95, 104]))
        self.assertEqual(["#A8641E"], dots(1, [66, 95]))
        self.assertFalse(self.run_js(f"presetShown(presetRows({json.dumps(paints)})[0], 1, new Set([95]))"))

    def test_the_partner_takes_its_own_swatches_and_the_rest_go_back_with_it(self):
        body = [{"part": "Robe", "swatch": 130}, {"part": "Shawl", "swatch": 19}, {"part": "Skin", "swatch": 43, "with": [44]}]
        hands = [body[0], body[2]]
        hand = {"130": "#111111", "44": None, "19": "#222222"}
        mine, aside = self.run_js(f"splitHand({json.dumps(hand)}, {json.dumps(hands)})")
        self.assertEqual(({"130": "#111111", "44": None}, {"19": "#222222"}), (mine, aside))
        self.assertEqual([hand, {}], self.run_js(f"splitHand({json.dumps({**aside, **mine})}, {json.dumps(body)})"))
        self.assertEqual([{}, {}], self.run_js("splitHand(undefined, [])"))

    def test_a_part_without_a_label_is_named_from_its_role(self):
        self.assertEqual(["Door FL", "Door freezer", "Glove box"], self.run_js("['Door_FL', 'DoorFreezer', 'GloveBox'].map(roleWords)"))
        self.assertEqual({"label": "Door FL", "group": "Door", "short": "Door FL"}, self.run_js("partNames('Door_FL')"))
        self.assertEqual({"label": "Front left door", "group": "Doors", "short": "Front left"},
                         self.run_js("partNames('Door_FL', { label: 'Front left door', group: 'Doors', short: 'Front left' })"))

    def test_moving_parts_come_in_the_order_people_look_for(self):
        def order(group, *shorts):
            parts = json.dumps([{"group": g, "short": s} for g, s in [("Wheels", "Rear"), *((group, s) for s in shorts)]])
            return self.run_js(f"partOrder({parts}).map((n) => n.short)")
        self.assertEqual(["Front left", "Front right", "Rear left", "Rear right", "Rear"], order("Doors", "Front right", "Rear right", "Front left", "Rear left"))
        self.assertEqual(["Top", "Middle", "Bottom", "Rear"], order("Drawers", "Bottom", "Middle", "Top"))
        self.assertEqual(["1 (top)", "2", "10", "Rear"], order("Drawers", "10", "2", "1 (top)"))


if __name__ == "__main__":
    unittest.main()
