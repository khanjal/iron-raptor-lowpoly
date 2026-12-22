"""Every moving part of the manifest has a label, a short label and a group a person can read (tools/part_labels.py)."""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import part_labels  # noqa: E402


def faults(parts):
    """What is wrong with the labels of one model's `parts` entries."""
    out, seen = [], set()
    for role, p in parts.items():
        for key in ("label", "short"):
            text = p.get(key) or ""
            if not text or "_" in text or re.search(r"[a-z][A-Z]", text):
                out.append(f"{role}: {key} {text!r}")
        if p.get("group") not in part_labels.GROUP_NAMES:
            out.append(f"{role}: group {p.get('group')!r}")
        if (p.get("label") or "").lower() in seen:
            out.append(f"{role}: label {p.get('label')!r} is not unique")
        seen.add((p.get("label") or "").lower())
    return out


def labels(**pivots):
    return {role: names["label"] for role, names in part_labels.part_labels({r: {"pivot": v} for r, v in pivots.items()}).items()}


class Manifest(unittest.TestCase):
    def test_every_part_is_labelled_as_the_module_says(self):
        doc = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
        for a in doc["assets"]:
            self.assertEqual(faults(a["parts"]), [], a["id"])
            for role, names in part_labels.part_labels(a["parts"]).items():
                self.assertEqual({k: a["parts"][role][k] for k in names}, names, f"{a['id']}: run make_manifest.py --part-names")


class Rules(unittest.TestCase):
    def test_bad_labels_are_found(self):
        for bad in ({"label": "Door_FL"}, {"short": "frontLeft"}, {"group": "Hoods"}, {"label": ""}):
            good = {"label": "Door", "short": "Door", "group": "Doors"}
            self.assertTrue(faults({"Door": {**good, **bad}}), bad)
        same = {"label": "Door", "short": "Door", "group": "Doors"}
        self.assertEqual(len(faults({"A": same, "B": same})), 1)

    def test_sides_numbers_and_fixed_names(self):
        got = labels(Door_FL=None, DoorUL=None, DoorLeft=None, RearDoor_L=None, DoorFreezer=None, ShipLeg_1=None, FlipperL=None, Prong1=None,
                     LockerDoor_2=None, GloveBox=None, ShipRamp=None)
        self.assertEqual(list(got.values()), ["Front left door", "Upper left door", "Left door", "Rear left door", "Freezer door", "Landing leg 1",
                                              "Left flipper", "Prong 1", "Locker door 2", "Glove box", "Ramp"])

    def test_drawers_are_named_by_height_then_from_the_left(self):
        self.assertEqual(labels(Drawer1=[0, 0.1, 0], Drawer2=[0, 0.5, 0]), {"Drawer1": "Bottom drawer", "Drawer2": "Top drawer"})
        self.assertEqual(labels(Drawer1=[1, 0.5, 0], Drawer2=[-1, 0.5, 0]), {"Drawer1": "Right drawer", "Drawer2": "Left drawer"})
        four = labels(**{f"Drawer{n}": [0, n / 10, 0] for n in range(1, 5)})
        self.assertEqual((four["Drawer4"], four["Drawer1"]), ("Drawer 1 (top)", "Drawer 4"))

    def test_the_short_label_leaves_out_the_heading(self):
        got = part_labels.part_labels({"Door_RR": {}, "Door": {}, "Hood": {}})
        self.assertEqual([(g["short"], g["group"]) for g in got.values()], [("Rear right", "Doors"), ("Door", "Doors"), ("Hood", "Other")])


if __name__ == "__main__":
    unittest.main()
