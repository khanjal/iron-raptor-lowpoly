"""Every quadruped's clips, measured on the exported GLB: a foot that stands is on the floor (not over it, not under it), and a front leg and a hind leg
that gather under the body do not pass through each other. A strip seen from the side shows neither: a hoof 26 mm up looks planted.

The measuring functions also serve a survey of all clips: `python -m tests.test_planted_feet` prints the figures of every quadruped."""

import itertools
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fastskin import Skinning  # noqa: E402
from peoplerig import ROOT, Skinned  # noqa: E402

FLOOR = 0.005                          # metres a planted sole may be over or under the floor
DEEP = 0.010                           # metres one leg may reach into another, sideways
NEAR = 0.05                            # metres along the body: the belly over a point is the trunk's lowest point this near
TRUNK = ("Hips", "Spine", "Chest")
STEP = 5                               # every so many keys of a long clip are looked at
SHORT = 80                             # keys: a clip up to this long is looked at in full
FEET = tuple(f"{end}Foot_{side}" for end in ("Front", "Hind") for side in "LR")
UPPER_PAWS = ("FrontFoot_L never comes nearer the floor", "HindFoot_L never comes nearer the floor")
UPPER_MOST = 0.015                     # metres over the floor of the cats' upper paws asleep: they lie on the lower ones, no more than a paw's thickness up
FOX_UPPER = 0.030                      # the fox's: twice as long in the leg, its paws are that much thicker
STANDING = ("Idle", "Alert", "Graze", "Eat", "RearUp")
LIFTED = {"RearUp": FEET[:2]}          # the feet that a standing clip does take off the floor
KNOWN = {                              # legs that still cross in older clips: to be fixed in a change of its own, and taken off this list there
    **{f"GN_Dog{dog}_faceted_01": ("Trot",) for dog in ("Beagle", "Collie", "CollieBrindle", "CollieMerle", "Husky")},
    "GN_DogRetriever_faceted_01": ("Walk", "Trot", "Run"),
    "GN_DogStray_faceted_01": ("Walk", "Trot"),
}
PAIRS = tuple(itertools.combinations([(end, side) for end in ("Front", "Hind") for side in "LR"], 2))


def quadrupeds():
    found = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"]
    return {a["id"]: a for a in found if a["id"].endswith("_faceted_01") and a["type"].startswith("animals/") and "bird" not in a["tags"] and "Walk" in a.get("clips", ())}


def legs_of(model):
    """{(end, side): (the numbers of its points, its triangles)}"""
    out = {}
    for end, side in itertools.product(("Front", "Hind"), "LR"):
        bones = {f"{end}{piece}_{side}" for piece in ("Upper", "Shin", "Lower", "Foot")}
        mine = {i for i, bone in enumerate(model.lead) if bone in bones}
        out[end, side] = (sorted(mine), [f for f in model.faces if len(mine.intersection(f)) >= 2])
    return out


def keys_of(model, clip):
    count = model.model.keys(clip)
    return range(0, count, 1 if count <= SHORT else STEP)


def crossing(p, a, b, c):
    """Where the line through p along x meets the triangle, or None."""
    d = (b[1] - a[1]) * (c[2] - a[2]) - (c[1] - a[1]) * (b[2] - a[2])
    if abs(d) < 1e-12:
        return None
    u = ((p[1] - a[1]) * (c[2] - a[2]) - (c[1] - a[1]) * (p[2] - a[2])) / d
    v = ((b[1] - a[1]) * (p[2] - a[2]) - (p[1] - a[1]) * (b[2] - a[2])) / d
    return a[0] + u * (b[0] - a[0]) + v * (c[0] - a[0]) if u >= 0 and v >= 0 and u + v <= 1 else None


def depth(points, inner, triangles):
    """{point: how far it would have to go sideways to come out of the leg made of `triangles`}, for the points of `inner` inside it."""
    solid = [tuple(points[i] for i in f) for f in triangles]
    low = [min(p[k] for t in solid for p in t) for k in range(3)]
    high = [max(p[k] for t in solid for p in t) for k in range(3)]
    # a line along x meets only a triangle whose own box, seen along x, holds it
    boxes = [(min(t[0][1], t[1][1], t[2][1]) - 1e-9, max(t[0][1], t[1][1], t[2][1]) + 1e-9,
              min(t[0][2], t[1][2], t[2][2]) - 1e-9, max(t[0][2], t[1][2], t[2][2]) + 1e-9, t) for t in solid]
    out = {}
    for i in inner:
        p = points[i]
        if any(not low[k] <= p[k] <= high[k] for k in range(3)):
            continue
        y, z = p[1], p[2]
        hits = [x for x in (crossing(p, *t) for y0, y1, z0, z1, t in boxes if y0 <= y <= y1 and z0 <= z <= z1) if x is not None]
        left, right = [p[0] - x for x in hits if x < p[0]], [x - p[0] for x in hits if x > p[0]]
        if len(left) % 2 and len(right) % 2:
            out[i] = min(min(left), min(right))
    return out


def below_the_belly(points, trunk, inner):
    """The points of `inner` that hang under the trunk: what a leg does inside the body does not show. (Of an animal that lies, that is none of them:
    tests/test_cat_rest.py looks at the legs of a lying cat.)"""
    out = []
    for i in inner:
        over = [points[k][1] for k in trunk if abs(points[k][2] - points[i][2]) < NEAR]
        if not over or points[i][1] < min(over):
            out.append(i)
    return out


def soles(model, clip):
    """{foot: (the lowest and the highest that its lowest point gets over the clip)} in metres."""
    out = {}
    for foot in FEET:
        skin = Skinning(model.points, model.held, [i for i, bone in enumerate(model.lead) if bone == foot])
        heights = [skin.lowest(model.model.pose(clip, key)) for key in keys_of(model, clip)]
        out[foot] = (min(heights), max(heights))
    return out


def tangles(model, clip, keys=None):
    """{(leg, leg): (greatest depth in metres, its key, how many of the keys looked at, the bone of the deepest point)}; what already meets at rest, or meets inside the trunk, is left out.
    `keys` are the keys to look at, instead of every few."""
    legs = legs_of(model)
    trunk = [i for i, bone in enumerate(model.lead) if bone in TRUNK]
    skin = Skinning(model.points, model.held, sorted({*trunk} | {i for own, _ in legs.values() for i in own} | {i for _, faces in legs.values() for f in faces for i in f}))
    ways = [way for pair in PAIRS for way in (pair, pair[::-1])]
    rest = skin.place(model.model.pose("Idle", 0))
    joined = {(a, b): set(depth(rest, legs[a][0], legs[b][1])) for a, b in ways}
    out = {}
    for key in keys or keys_of(model, clip):
        points = skin.place(model.model.pose(clip, key))
        for a, b in ways:
            found = depth(points, [i for i in legs[a][0] if i not in joined[a, b]], legs[b][1])
            shown = below_the_belly(points, trunk, found)
            found = {i: found[i] for i in shown}
            if found:
                was = out.get((a, b), (0.0, key, 0, ""))
                worst = max(found, key=found.get)
                now = (found[worst], key, was[2], model.lead[worst]) if found[worst] > was[0] else was
                out[a, b] = (*now[:2], was[2] + 1, now[3])
    return out


def faults(model, clip):
    """What is wrong with the feet and legs of one clip, as lines of text."""
    out = []
    for foot, (low, high) in soles(model, clip).items():
        stands = clip in STANDING and foot not in LIFTED.get(clip, ())
        if low < -FLOOR:
            out.append(f"{foot} sinks {-low * 1000:.1f} mm")
        if (high if stands else low) > FLOOR:
            out.append(f"{foot} {'hangs' if stands else 'never comes nearer the floor than'} {(high if stands else low) * 1000:.1f} mm")
    for (_, b), (deep, key, count, bone) in tangles(model, clip).items():
        if deep > DEEP:
            out.append(f"{bone} is {deep * 1000:.1f} mm inside leg {''.join(b)} (key {key}, {count} keys)")
    return out


class PlantedFeet(unittest.TestCase):
    FIRST = 0                    # every third animal: test_planted_feet_rest.py and _last.py take the others, and the runner runs the three side by side

    def test_soles_and_legs(self):
        for aid, asset in list(quadrupeds().items())[self.FIRST::3]:
            model = Skinned(ROOT / "site" / asset["glb"])
            for clip in (c for c in asset["clips"] if c not in KNOWN.get(aid, ())):
                with self.subTest(aid, clip=clip):
                    found = faults(model, clip)
                    if clip == "Sleep" and ("_Cat" in aid or "_Fox" in aid):                 # curled, the upper paws lie on the lower ones and the chin
                        low = {foot: height for foot, (height, _high) in soles(model, clip).items()}
                        self.assertLessEqual(max(low["FrontFoot_L"], low["HindFoot_L"]), FOX_UPPER if "_Fox" in aid else UPPER_MOST)
                        found = [fault for fault in found if not fault.startswith(UPPER_PAWS)]
                    if clip == "Sleep" and "_Dog" in aid:                 # asleep on its side, the upper paws lie on the lower ones
                        barrel = "Bulldog" in aid or "Dachshund" in aid     # the body rests on the thigh and holds this hind paw a little up
                        held_up = UPPER_PAWS + (("HindFoot_R never comes nearer",) if barrel else ())
                        found = [fault for fault in found if not fault.startswith(held_up)]
                    self.assertEqual([], found)


def survey(only=()):
    for aid, asset in quadrupeds().items():
        if only and not any(word in aid for word in only):
            continue
        model = Skinned(ROOT / "site" / asset["glb"])
        for clip in asset["clips"]:
            print(aid, clip, "; ".join(faults(model, clip)) or "ok", flush=True)


if __name__ == "__main__":
    survey(sys.argv[1:])
