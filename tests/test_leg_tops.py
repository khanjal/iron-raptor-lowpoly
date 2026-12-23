"""A leg swings from its joint: its top does not slide along the body. Measured on the exported GLB for every four-legged animal, clip by clip: how far the
shoulder's and the hip's joint travel in the body, end to end, as a share of the joint's height over the floor. The dogs' did 56 % (27 cm on a retriever),
so the front leg came off the chest and the hind leg sat behind the rump; feet, floor and loop were all right.

Neither may the top of a leg come out above the back: no vertex that follows an upper leg bone may stand over the trunk's top edge at the same place along
the body, in any key.

`python -m tests.test_leg_tops` prints the figures of every animal."""

import bisect
import itertools
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from fastskin import Skinning  # noqa: E402
from peoplerig import ROOT, Skinned  # noqa: E402
from test_planted_feet import quadrupeds  # noqa: E402

TOPS = {"shoulder": "FrontUpper_L", "hip": "HindUpper_L"}
STEADY = {"shoulder": 0.15, "hip": 0.08}                  # at a walk and a trot: the shoulder blade rocks, the hip hardly does
FAST = {"shoulder": 0.25, "hip": 0.08}                    # at a gallop, where the spine gives the rest of the reach
LIMITS = {"Walk": STEADY, "Trot": STEADY, "Run": FAST, "Bolt": FAST}
SMALL = 0.035                                             # metres: a slide this short does not show (a raccoon's)

# still to be fixed (the table is in NOTES.md, "Legs that swing"): what each may do until then; take an animal out when its clips are redone
KNOWN = {
    "GN_Cow": {"Walk": (0.26, 0.25)}, "GN_Horse": {"Walk": (0.26, 0.24)}, "GN_Goat": {"Walk": (0.23, 0.23)}, "GN_Pig": {"Walk": (0.22, 0.22)},
    "GN_DeerDoe": {"Walk": (0.16, 0.13), "Bolt": (0.44, 0.23)}, "GN_DeerBuck": {"Walk": (0.16, 0.13), "Bolt": (0.44, 0.23)},
    "GN_DeerFawn": {"Walk": (0.15, 0.12), "Bolt": (0.44, 0.23)}, "GN_Bear": {"Run": (0.42, 0.21)},
    "GN_DogBeagle": {"Walk": (0.56, 0.51), "Trot": (0.57, 0.54), "Run": (0.61, 0.63)},
    "GN_DogBulldog": {"Walk": (0.48, 0.42), "Trot": (0.48, 0.43), "Run": (0.53, 0.55)},
    "GN_DogCollieBrindle": {"Walk": (0.57, 0.53), "Trot": (0.59, 0.55), "Run": (0.66, 0.67)},
    "GN_DogCollieMerle": {"Walk": (0.57, 0.53), "Trot": (0.59, 0.55), "Run": (0.66, 0.67)},
    "GN_DogCollie": {"Walk": (0.57, 0.53), "Trot": (0.59, 0.55), "Run": (0.66, 0.67)},
    "GN_DogDachshund": {"Walk": (0.41, 0.36), "Trot": (0.42, 0.38), "Run": (0.45, 0.45)},
    "GN_DogHusky": {"Walk": (0.58, 0.53), "Trot": (0.59, 0.55), "Run": (0.66, 0.67)},
    "GN_DogShepherd": {"Walk": (0.57, 0.57), "Trot": (0.59, 0.60), "Run": (0.64, 0.73)},
    "GN_DogStray": {"Walk": (0.57, 0.53), "Trot": (0.59, 0.55), "Run": (0.65, 0.67)},
}
TRUNK = ("Hips", "Spine", "Chest", "Neck1")
UPPER = ("FrontUpper", "HindUpper")
OVER = 0.002                                              # metres an upper leg may come above the back beyond what it does at rest
BACK_KNOWN = {                                            # {animal: {clip: metres it stands above the back now}}, to be fixed
    "GN_Goat": {"Walk": 0.014},
    "GN_CatKitten": {"Walk": 0.004},
    "GN_DogBeagle": {"Walk": 0.019, "Trot": 0.012, "Run": 0.004},
    "GN_DogBulldog": {"Walk": 0.054, "Trot": 0.055, "Run": 0.064},
    "GN_DogCollieBrindle": {"Walk": 0.016, "Trot": 0.008, "Run": 0.009},
    "GN_DogCollieMerle": {"Walk": 0.015, "Trot": 0.008, "Run": 0.009},
    "GN_DogCollie": {"Walk": 0.015, "Trot": 0.008, "Run": 0.009},
    "GN_DogDachshund": {"Trot": 0.004},
    "GN_DogHusky": {"Walk": 0.018, "Trot": 0.018},
    "GN_DogRetriever": {"Walk": 0.010, "Trot": 0.016, "Run": 0.016},
    "GN_DogShepherd": {"Walk": 0.059, "Trot": 0.022, "Run": 0.050},
    "GN_DogStray": {"Walk": 0.012, "Trot": 0.004, "Run": 0.006},
}


def above(points, upper, edges):
    """The most (m) that a vertex of `upper` stands over the highest of the `edges` at its place along the body (glTF: +y up, +z the front)."""
    order = sorted(upper, key=lambda i: points[i][2])
    along = [points[i][2] for i in order]
    top = [-math.inf] * len(order)
    for first, second in edges:
        low, high = sorted((points[first], points[second]), key=lambda p: p[2])
        length = high[2] - low[2]
        for k in range(bisect.bisect_left(along, low[2]), bisect.bisect_right(along, high[2])):
            share = (along[k] - low[2]) / length if length > 1e-9 else 0.0
            top[k] = max(top[k], low[1] + (high[1] - low[1]) * share)
    return max(points[i][1] - height for i, height in zip(order, top) if height > -math.inf)


def over_the_back(asset):
    """(what an upper leg stands over the back at rest, {clip: the most in any key}) in metres."""
    model = Skinned(ROOT / "site" / asset["glb"])
    upper = [i for i, bone in enumerate(model.lead) if bone.startswith(UPPER)]
    trunk = (face for face in model.faces if all(model.lead[i] in TRUNK for i in face))
    edges = {tuple(sorted((face[k], face[(k + 1) % 3]))) for face in trunk for k in range(3)}
    skin = Skinning(model.points, model.held, {*upper, *(i for edge in edges for i in edge)})
    out = {}
    for clip in (c for c in asset["clips"] if c in LIMITS):
        out[clip] = max(above(skin.place(model.model.pose(clip, key)), upper, edges) for key in range(model.model.keys(clip)))
    return above(model.points, upper, edges), out


def travel(model, clip, bone):
    """How far (m) a bone's joint moves in its parent over a clip, end to end."""
    doc, binary = model.doc, model.binary
    node = model.joints[model.names.index(bone)]
    animation = next(a for a in doc["animations"] if a["name"] == clip)
    channel = next((c for c in animation["channels"] if c["target"] == {"node": node, "path": "translation"}), None)
    if channel is None:
        return 0.0
    places = glbrig.accessor(doc, binary, animation["samplers"][channel["sampler"]]["output"])
    size = max((n["scale"][0] for n in doc["nodes"] if n.get("name", "").endswith("_Rig") and "scale" in n), default=1.0)
    return size * max((math.dist(a, b) for a, b in itertools.combinations(sorted(set(places)), 2)), default=0.0)


def figures(asset):
    """[(clip, {joint: (metres, share of its height)})] of an animal's gaits."""
    skinned = Skinned(ROOT / "site" / asset["glb"])
    high = {joint: skinned.at(bone)[1] for joint, bone in TOPS.items()}
    out = []
    for clip in (c for c in asset["clips"] if c in LIMITS):
        moved = {joint: travel(skinned.model, clip, bone) for joint, bone in TOPS.items()}
        out.append((clip, {joint: (m, m / high[joint]) for joint, m in moved.items()}))
    return out


def allowed(aid, clip):
    known = KNOWN.get(aid.replace("_faceted_01", ""), {}).get(clip)
    return dict(zip(TOPS, known)) if known else LIMITS[clip]


class LegTops(unittest.TestCase):
    def test_a_leg_swings_from_its_joint(self):
        for aid, asset in quadrupeds().items():
            for clip, moved in figures(asset):
                for joint, (metres, share) in moved.items():
                    with self.subTest(aid, clip=clip, joint=joint):
                        self.assertTrue(metres <= SMALL or share <= allowed(aid, clip)[joint],
                                        f"the {joint} slides {metres * 100:.1f} cm, {share:.0%} of the leg")

    def test_the_list_of_exceptions_is_not_stale(self):
        animals = quadrupeds()
        for name, clips in KNOWN.items():
            measured = dict(figures(animals[f"{name}_faceted_01"]))
            for clip in clips:
                with self.subTest(name, clip=clip):
                    self.assertTrue(any(share > LIMITS[clip][joint] for joint, (_metres, share) in measured[clip].items()), "passes now: take it out of KNOWN")


class BackLine(unittest.TestCase):
    def test_no_upper_leg_stands_above_the_back(self):
        for aid, asset in quadrupeds().items():
            rest, clips = over_the_back(asset)
            for clip, most in clips.items():
                with self.subTest(aid, clip=clip):
                    known = BACK_KNOWN.get(aid.replace("_faceted_01", ""), {}).get(clip)
                    limit = known if known is not None else max(0.0, rest) + OVER
                    self.assertLessEqual(most, limit, f"an upper leg stands {most * 1000:.0f} mm above the back ({rest * 1000:.0f} mm at rest)")


def survey():
    for aid, asset in quadrupeds().items():
        for clip, moved in figures(asset):
            print(aid, clip, *(f"{joint} {metres * 100:.1f} cm ({share:.0%})" for joint, (metres, share) in moved.items()))
        rest, clips = over_the_back(asset)
        print(aid, f"above the back: rest {rest * 1000:.0f} mm", *(f"{clip} {most * 1000:.0f}" for clip, most in clips.items()))


if __name__ == "__main__":
    survey()
