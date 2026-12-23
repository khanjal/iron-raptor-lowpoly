"""The people's one-shots, SitDown and StandUp, and Sit on its chair: the ends meet the loops they join (moved by the offset of art/data/sit_moves.json),
the root stays, a planted foot lies still on the floor, and at every key the chair's seat, the thighs and the hands keep out of each other.

Reads the people of site/models/, or the GLBs in the folder LOWPOLY_PEOPLE_GLB names (a trial build). Skipped while none has the clips."""

import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from fastskin import Skinning  # noqa: E402
from peoplerig import PEOPLE, ROOT, Skinned  # noqa: E402
from test_people_feet import foot_faults  # noqa: E402

FOLDER = os.environ.get("LOWPOLY_PEOPLE_GLB")
JOINS = ("SitDown", "StandUp")
RATE = 60
DATA = ROOT / "art" / "data" / "sit_moves.json"
# the school chair of the library with its seat 0.45 m high: half its width, its back and front edge from its middle (+z is ahead)
SEAT = {"top": .45, "bottom": .39, "half": .21, "back": -.18, "front": .224}
BACKREST = {"front": -.17, "low": .6, "high": .8}       # the backrest's face from the chair's middle, and the heights it covers
HANDS = ("hand", "thumb", "index", "middle", "ring", "pinky")
ARMS = ("upperarm", "lowerarm", *HANDS)
SINK = .01                      # metres cloth or a calf may go into the seat
TOUCH = .006                    # metres over the seat the lowest cloth of one sitting may be
HAND_DEEP = .016                # metres a hand may go into its thigh, and be off it while sitting
CUTS = 4                        # a face is looked at on a grid of this many parts along its edges
STEP = 1 if os.environ.get("LOWPOLY_ALL_KEYS") else 4     # the surface is looked at on every 4th key (every one with LOWPOLY_ALL_KEYS=1)


def files():
    found = sorted(Path(FOLDER).glob("GP_*.glb")) if FOLDER else [ROOT / "site" / a["glb"] for a in PEOPLE]
    return [path for path in found if set(JOINS) <= set(glbrig.Model(path).clips)]


def pressed_points(model):
    """Skinned's points with the morph target of pressed skirts and coats applied (the same points where there is none)."""
    doc, binary = model.model.doc, model.model.binary
    out, moved = list(model.points), {}
    at = {(tuple(round(c, 6) for c in p), skin): i for i, (p, skin) in enumerate(zip(model.points, model.held))}
    for prim in doc["meshes"][0]["primitives"]:
        if not prim.get("targets"):
            continue
        attributes = prim["attributes"]
        position, joints, weights = (glbrig.accessor(doc, binary, attributes[n]) for n in ("POSITION", "JOINTS_0", "WEIGHTS_0"))
        for p, j, w, delta in zip(position, joints, weights, glbrig.accessor(doc, binary, prim["targets"][0]["POSITION"])):
            skin = tuple(sorted((bone, round(share / sum(w), 3)) for bone, share in zip(j, w) if share > 0))
            moved[at[(tuple(round(c, 6) for c in p), skin)]] = tuple(c + d for c, d in zip(p, delta))
    for i, p in moved.items():
        out[i] = p
    return out


def pressed_share(model, clip, key):
    """The morph weight of the first outfit at a key of a clip (keys as the bones', 60 a second)."""
    doc = model.doc
    animation = next(a for a in doc["animations"] if a["name"] == clip)
    mesh_node = next(i for i, node in enumerate(doc["nodes"]) if node.get("mesh") == 0)
    for channel in animation["channels"]:
        if channel["target"] == {"node": mesh_node, "path": "weights"}:
            sampler = animation["samplers"][channel["sampler"]]
            times = [t[0] for t in glbrig.accessor(doc, model.binary, sampler["input"])]
            values = [v[0] for v in glbrig.accessor(doc, model.binary, sampler["output"])]
            now = key / RATE
            return values[min(range(len(times)), key=lambda i: abs(times[i] - times[0] - now))]
    return 0.0


class Surface:
    """One person's faces, posed: the points of those near a place, each with the bone that leads it."""

    def __init__(self, model):
        self.model = model
        self.posed = {}
        self.skin = Skinning(model.points, model.held, range(len(model.points)))
        flat = pressed_points(model)
        self.flat = Skinning(flat, model.held, range(len(model.points))) if flat != model.points else None
        self.mix = [(i / CUTS, j / CUTS, (CUTS - i - j) / CUTS) for i in range(CUTS + 1) for j in range(CUTS + 1 - i)]

    def corners(self, clip, key):
        if (clip, key) not in self.posed:
            self.posed[clip, key] = self._corners(clip, key)
        return self.posed[clip, key]

    def _corners(self, clip, key):
        matrices = self.model.pose(clip, key)
        out = self.skin.place(matrices)
        share = pressed_share(self.model.model, clip, key) if self.flat else 0.0
        if share:
            out = [tuple(a + share * (b - a) for a, b in zip(here, there)) for here, there in zip(out, self.flat.place(matrices))]
        return out

    def near(self, corners, parts, box):
        """The points of the faces led by a bone `parts(name)` accepts that lie in box ((x0, x1), (y0, y1), (z0, z1))."""
        out = []
        for face in self.model.faces:
            a, b, c = (corners[i] for i in face)
            if any(max(a[k], b[k], c[k]) < box[k][0] or min(a[k], b[k], c[k]) > box[k][1] for k in range(3)):
                continue
            leads = [self.model.lead[i] for i in face]
            if not any(map(parts, leads)):
                continue
            for shares in self.mix:
                if not parts(leads[shares.index(max(shares))]):
                    continue
                point = tuple(shares[0] * a[k] + shares[1] * b[k] + shares[2] * c[k] for k in range(3))
                if all(box[k][0] <= point[k] <= box[k][1] for k in range(3)):
                    out.append(point)
        return out


def cloth(name):
    return not name.startswith(("foot", "ball", "calf", *ARMS))


def calf(name):
    return name.startswith("calf")


def legs(name):
    return name.startswith(("calf", "thigh"))


def seat_box(chair, low, high):
    """The space over the plan of the seat of a chair whose middle is at z = chair, from height low to high."""
    return (-SEAT["half"], SEAT["half"]), (low, high), (chair + SEAT["back"], chair + SEAT["front"])


def looked_at(model, clip):
    """The keys of a clip its surface is looked at: the first, the last and every STEPth between (Sit, which only breathes, every 24th)."""
    last = model.keys(clip) - 1
    return sorted({*range(0, last + 1, 24 if clip == "Sit" else STEP), last})


def top_over(point, triangles):
    """The height of the highest triangle straight under or over the point, or None."""
    x, _y, z = point
    best = None
    for a, b, c in triangles:
        det = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2])
        if abs(det) < 1e-10:
            continue
        u = ((b[2] - c[2]) * (x - c[0]) + (c[0] - b[0]) * (z - c[2])) / det
        v = ((c[2] - a[2]) * (x - c[0]) + (a[0] - c[0]) * (z - c[2])) / det
        if u >= 0 and v >= 0 and u + v <= 1:
            height = u * a[1] + v * b[1] + (1 - u - v) * c[1]
            best = height if best is None else max(best, height)
    return best


def hand_gap(surface, corners, side, sign):
    """The least height of one hand over its thigh (negative: in it)."""
    model = surface.model
    half = (0.0, 1.0) if sign > 0 else (-1.0, 0.0)
    hand = surface.near(corners, lambda name: name.startswith(HANDS), (half, (0.0, 2.0), (-2.0, 2.0)))      # all over its faces, as fitted
    lo, hi = [min(p[k] for p in hand) for k in (0, 2)], [max(p[k] for p in hand) for k in (0, 2)]
    under = []
    for face in model.faces:
        if any(model.lead[i] in (f"thigh_{side}", "pelvis") for i in face):          # a coat's flap over the thigh too
            three = [corners[i] for i in face]
            if all(max(p[k] for p in three) >= lo[n] and min(p[k] for p in three) <= hi[n] for n, k in enumerate((0, 2))):
                under.append(three)
    gaps = [point[1] - top for point in hand if (top := top_over(point, under)) is not None]
    return min(gaps, default=1.0)


class PeopleTransitions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = {path.stem: Skinned(path) for path in files()}
        if not cls.models:
            raise unittest.SkipTest("no person has SitDown and StandUp yet (set LOWPOLY_PEOPLE_GLB to a trial build)")
        cls.data = json.loads(DATA.read_text(encoding="utf-8"))
        cls.surfaces = {name: Surface(model) for name, model in cls.models.items()}

    def chair_at(self, name, clip):
        """The chair's middle from the root of a clip."""
        fit = self.data[name]
        return fit["chair"] - (0.0 if clip == "Sit" else fit["offset"])

    def test_the_ends_meet_the_loops_after_the_offset(self):
        for name, model in self.models.items():
            offset = self.data[name]["offset"]
            last = {clip: model.model.keys(clip) - 1 for clip in JOINS}
            for clip, key, loop, behind in (("SitDown", 0, "Idle", 0.0), ("SitDown", last["SitDown"], "Sit", offset),
                                            ("StandUp", 0, "Sit", offset), ("StandUp", last["StandUp"], "Idle", 0.0)):
                with self.subTest(name, clip=clip, key=key):
                    there, here = model.pose(loop, 0), model.pose(clip, key)
                    for n, joint in enumerate(model.model.names):
                        if joint == "root":
                            continue
                        want, got = glbrig.apply(there[n], model.at(joint)), glbrig.apply(here[n], model.at(joint))
                        self.assertLess(max(abs(got[0] - want[0]), abs(got[1] - want[1]), abs(got[2] + behind - want[2])), .001, joint)
                        turned = max(abs(x - y) for a, b in zip(there[n], here[n]) for x, y in zip(a[:3], b[:3]))
                        self.assertLess(turned, .002, f"{joint} is turned otherwise")
                    self.assertTrue(1.0 <= last[clip] / RATE <= 1.4 + 1e-6)

    def test_the_root_does_not_move(self):
        for name, model in self.models.items():
            root = model.model.names.index("root")
            for clip in JOINS:
                first = model.pose(clip, 0)[root]
                for key in range(model.model.keys(clip)):
                    moved = max(abs(x - y) for a, b in zip(first, model.pose(clip, key)[root]) for x, y in zip(a, b))
                    self.assertLess(moved, 1e-4, f"{name} {clip} {key}")

    def test_planted_feet_stay_on_the_floor_and_still(self):
        for name, model in self.models.items():
            for clip in JOINS:
                with self.subTest(name, clip=clip):
                    sunk, lifted, slid = foot_faults(model, clip)
                    self.assertGreaterEqual(sunk, -.002, "a foot goes through the floor")
                    if not self.data[name]["dangle"]:
                        self.assertLessEqual(lifted, .002, "both feet leave the floor")
                        self.assertLessEqual(slid, .005, "a planted foot slides")

    def test_nobody_stands_in_the_chair(self):
        for name, surface in self.surfaces.items():
            with self.subTest(name):
                points = surface.near(surface.corners("SitDown", 0), legs, ((-1, 1), (.38, .47), (-1, 1)))
                gap = min(p[2] for p in points) - (self.chair_at(name, "SitDown") + SEAT["front"])
                self.assertTrue(.03 <= gap <= .06, f"the legs are {gap:.3f} m from the seat's edge")

    def test_cloth_and_calves_keep_out_of_the_seat(self):
        for name, surface in self.surfaces.items():
            for clip in ("Sit", *JOINS):
                box = seat_box(self.chair_at(name, clip), SEAT["bottom"], SEAT["top"])
                keys = looked_at(surface.model.model, clip)
                posed = [(key, surface.corners(clip, key)) for key in keys]
                for part, which in (("cloth", cloth), ("calf", calf)):
                    with self.subTest(name, clip=clip, part=part):
                        deep, key = max((max((SEAT["top"] - p[1] for p in surface.near(corners, which, box)), default=0.0), key)
                                        for key, corners in posed)
                        self.assertLessEqual(deep, SINK, f"at {key / RATE:.2f} s")

    def test_nothing_goes_through_the_backrest(self):
        for name, surface in self.surfaces.items():
            for clip in ("Sit", *JOINS):
                with self.subTest(name, clip=clip):
                    face = self.chair_at(name, clip) + BACKREST["front"]
                    box = (-SEAT["half"], SEAT["half"]), (BACKREST["low"], BACKREST["high"]), (-2.0, face)
                    deep = 0.0
                    for key in looked_at(surface.model.model, clip):
                        points = surface.near(surface.corners(clip, key), lambda _bone: True, box)
                        deep = max([deep, *[face - p[2] for p in points]])
                    self.assertLessEqual(deep, SINK)

    def test_the_carrying_hand_is_in_front(self):
        for name, model in self.models.items():
            with self.subTest(name):
                if "CarryOne" not in model.model.clips:
                    continue
                matrices = model.pose("CarryOne", 0)
                ahead = {side: glbrig.apply(matrices[model.model.names.index(f"hand_{side}")], model.at(f"hand_{side}"))[2] for side in "lr"}
                self.assertGreaterEqual(ahead["r"] - ahead["l"], .25)

    def test_sitting_is_on_the_seat(self):
        for name, surface in self.surfaces.items():
            with self.subTest(name):
                box = seat_box(self.chair_at(name, "Sit"), 0.0, .7)
                low = min(p[1] for p in surface.near(surface.corners("Sit", 0), cloth, box))
                # a person with outfits has one lift for all of them: the lowest of them rests on the seat, so the one shown first may sit a little high
                outfits = len(surface.model.model.doc["meshes"])
                self.assertTrue(SEAT["top"] - SINK <= low <= SEAT["top"] + (TOUCH if outfits == 1 else .015), f"the lowest cloth over the seat is at {low:.3f}")

    def test_hands_rest_on_the_thighs(self):
        """Sit at its keys, and the transitions while the hands are held there (from the landing to the end; from the start to the push)."""
        held = {"Sit": (0, 4.0), "SitDown": (.86, 1.4), "StandUp": (0.0, .64)}
        for name, surface in self.surfaces.items():
            for clip, (begin, finish) in held.items():
                keys = [k for k in looked_at(surface.model.model, clip) if begin * RATE <= k <= finish * RATE]
                posed = [surface.corners(clip, key) for key in keys]
                for side, sign in (("l", 1), ("r", -1)):
                    with self.subTest(name, clip=clip, side=side):
                        gaps = [hand_gap(surface, corners, side, sign) for corners in posed]
                        self.assertGreaterEqual(min(gaps), -HAND_DEEP, "a hand is in its thigh")
                        if clip == "Sit":
                            self.assertLessEqual(max(gaps), HAND_DEEP, "a hand floats")


if __name__ == "__main__":
    unittest.main()
