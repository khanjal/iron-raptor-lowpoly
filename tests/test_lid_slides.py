"""Every model whose clips move its eyelids: at every key of every clip a lid has slid as far as the manifest's law says for how far it has turned, so that it
covers the eye little by little. The slide of a lid that is keyed by another law comes all at once, and the eye snaps shut."""

import json
import math
import sys
import unittest
from bisect import bisect_right
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import glbrig  # noqa: E402

ASSETS = {a["id"]: a for a in json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"] if a.get("eyelids") and a.get("clips")}
MODELS = ROOT / "site"
BONES = ("eyelid_l", "eyelid_r")
NEAR = 0.0003                   # metres a lid may be from where its turn says it is
LAWS = {"ahead": lambda p: p * (3.0 - 2.0 * p), None: lambda p: max(0.0, 2.0 * p - 1.0)}           # the slide, of `shift`, at the share p of the turn


def spun(rest, q):
    """The degrees a bone is turned about its own +X from its rest."""
    x, y, z, w = rest
    rx, rw = w * q[0] - x * q[3] - y * q[2] + z * q[1], w * q[3] + x * q[0] + y * q[1] + z * q[2]
    return math.degrees(2.0 * math.atan2(math.copysign(rx, rx * rw), abs(rw)))


def at(channel, t):
    """The channel's value at a time, between its keys on the straight line."""
    times, values = channel
    k = bisect_right(times, t)
    if k in (0, len(times)):
        return values[0 if k == 0 else -1]
    part = (t - times[k - 1]) / (times[k] - times[k - 1])
    return [a + part * (b - a) for a, b in zip(values[k - 1], values[k])]


def rows(model, clip, bone, scale):
    """[(degrees turned, metres slid along the bone's own +Y)] at every key of a clip."""
    node = model.joints[model.names.index(bone)]
    doc = model.doc["nodes"][node]
    x, y, z, w = turn = doc.get("rotation", (0.0, 0.0, 0.0, 1.0))
    rest, forward = doc.get("translation", (0.0, 0.0, 0.0)), (2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w))
    turns = model.clips[clip].get((node, "rotation"), ([0.0], [turn]))
    slides = model.clips[clip].get((node, "translation"), ([0.0], [rest]))
    return [(spun(turn, at(turns, t)), scale * sum((a - b) * c for a, b, c in zip(at(slides, t), rest, forward))) for t in sorted({*turns[0], *slides[0]})]


def farthest(lids, found):
    """(metres, key, degrees): where a lid is farthest from the place that its turn gives it."""
    law = LAWS[lids.get("slide")]
    return max((abs(slid - lids["shift"] * law(min(1.0, max(0.0, turn / lids["turn"])))), key, turn) for key, (turn, slid) in enumerate(found))


class LidSlides(unittest.TestCase):
    def test_at_every_key_a_lid_has_slid_as_far_as_its_turn_says(self):
        shut, sleepers = set(), set()
        for aid, asset in ASSETS.items():
            model = glbrig.Model(MODELS / asset["glb"])
            scale = next((n.get("scale", (1.0,))[0] for n in model.doc["nodes"] if n.get("name", "").endswith("_Rig")), 1.0)
            if "Sleep" in model.clips:
                sleepers.add(aid)
            for clip in model.clips:
                for bone in BONES:
                    found = rows(model, clip, bone, scale)
                    if max(turn / asset["eyelids"]["turn"] for turn, _ in found) > 0.99:
                        shut.add(aid)
                    off, key, turn = farthest(asset["eyelids"], found)
                    with self.subTest(aid, clip=clip, bone=bone):
                        self.assertLessEqual(off, NEAR, f"key {key}, turned {turn:.0f} degrees")
        self.assertEqual(shut, sleepers)                    # every one that sleeps shuts its eyes, and none was passed over
        self.assertGreaterEqual(len(sleepers), 24)          # the people, dogs, cats and farm animals

    def test_a_slide_kept_for_the_second_half_of_the_turn_is_caught(self):
        lids = {"turn": -40.0, "shift": 0.016, "slide": "ahead"}
        late = [(-40.0 * p, 0.016 * LAWS[None](p)) for p in (k / 20 for k in range(21))]
        self.assertGreater(farthest(lids, late)[0], 0.01)


if __name__ == "__main__":
    unittest.main()
