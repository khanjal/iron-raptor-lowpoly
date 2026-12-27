"""The people's one-shots, SitDown and StandUp, and Sit on its chair: the ends meet the loops they join (moved by the offset of art/data/sit_moves.json),
the root stays, a planted foot lies still on the floor, and at every key the chair's seat, the thighs and the hands keep out of each other.

Reads the people of site/models/, or the GLBs in the folder LOWPOLY_PEOPLE_GLB names (a trial build). Skipped while none has the clips."""

import copy
import json
import math
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
import shapekeys  # noqa: E402
from fastskin import Skinning  # noqa: E402
from peoplerig import PEOPLE, ROOT, TAILED, Skinned, strips, tail_points  # noqa: E402
from test_people_feet import foot_faults  # noqa: E402

FOLDER = os.environ.get("LOWPOLY_PEOPLE_GLB")
JOINS = ("SitDown", "StandUp")
RATE = 60
DATA = ROOT / "art" / "data" / "sit_moves.json"
# the school chair of the library with its seat 0.45 m high: half its width, its back and front edge from its middle (+z is ahead)
SEAT = {"top": .45, "bottom": .39, "half": .21, "back": -.18, "front": .224}
BACKREST = {"front": -.17, "low": .6, "high": .8}       # the backrest's face from the chair's middle, and the heights it covers
HANDS = ("hand", "thumb", "index", "middle", "ring", "pinky")
FOREARMS = ("lowerarm", *HANDS)
BELLY_DEEP = .005               # metres a forearm or hand may be inside the trunk
KNEE_JERK = 1.5                  # degrees a knee's turning may change from one key to the next
BY_IDLE = .45                   # seconds from the Idle end of a transition in which the arms still hang as in Idle
SNAP = .03                      # metres an elbow or hand may move further in one key than in the keys beside it
BOB = .03                       # metres the hand of CarryOne may rise and fall
HANGS = .08                     # feet further off the floor than this dangle
ARMS = ("upperarm", "lowerarm", *HANDS)
SINK = .011                     # metres cloth or a calf may go into the seat (a centimetre, and a mesh's rounding)
SHORT_LEGS = {"GP_Grey_01": .025, "GP_Grey_02": .039, "GP_Grey_06": .030,     # whose feet do not reach the floor from the seat: how far up the hips are as they leave it
              "GP_Reptilian_06": .047}
# A tail cannot be out of a chair that stands where it hangs: beside the Idle end of a move it passes through the chair as it swings aside
# (art/scripts/seat_tail.py). For these seconds the tail alone is left out of what the chair is tried against.
TAIL_SWING = .36
LEGS_FAR = {"GP_Shadow_05": .062}           # it stands crouched, knees bent: the backs of its legs are a millimetre further from the seat
BOTTOM_OVER = {"GP_Shadow_01": .011}        # thighs so thin that the underside ahead of the hip joint clears the seat by this much
BOTTOM_ENDS = {"GP_Shadow_04": .035}        # its bottom ends in the second band, which curves up as the rearmost does on others
SINK_MORE = {"GP_Shadow_04": .0001, "GP_Shadow_06": .003}         # over the centimetre: a tenth of a millimetre in a cape's hem; 3 mm, one key, where a waist trail passes the seat
ALIENS = ("GP_Reptilian_", "GP_Shadow_")
PALM_UP = .030          # metres an alien's palm may be over its thigh
PALMS_APART = .020      # and its two palms' heights may differ
HANGING_DOWN = 35       # degrees from straight down: a loose strip as near to it standing is as near to it sitting
WAIST_HANGS = 42        # ... and a trail from the small of the back, which has the seat under it and goes out past its side
STRIP_KEPT = .9         # what every strip keeps of its length from end to end, and of its area, at every key of a move and sitting
FINGER_DEEP = .010      # metres an alien's finger may lie in its thigh
# The two that cannot: a strip behind the small of a back (the sickle Shadow's trails) or high on one (the horned one's) must be turned far to get
# past the seat or the backrest, and the one shape that does it comes in evenly, each point in a straight line: half-way, a strip turned far is short.
KEEPS_LESS = {("GP_Shadow_05", "spine"): .65, ("GP_Shadow_06", "pelvis"): .84}
RESTS_RISING = ("GP_Shadow_04",)            # gets up as it sat down, backwards: it rests a moment where its hips leave the seat
SLOW_RISE = {"GP_Reptilian_06": .0007}      # metres a key, the least its hips go getting up
TOUCH = .006                    # metres over the seat the lowest cloth of one sitting may be
HAND_DEEP = .015                # metres a hand may go into its thigh, and be off it while sitting
ARM_CUTS = 2                    # the grid on the faces of the forearms and hands
CELL = .08                      # the side of the cells the triangles are sorted into
BAND = .06                      # the bottom: bands this deep, front to back, 12 cm either side of the hip joint
BANDS = (-.12, -.06, 0.0, .06)
HIP_JOLT = .004                 # metres a key squared the hips may change their step: a smooth motion needs no more
RISING = .001                   # metres a key the hips go at least, between setting off and arriving, getting up
SETTING_OFF = 8                 # keys at either end of getting up that are not held to that
HALT = 6                        # keys the hips may be all but still half way through a move
FLICK = .018                    # metres a hand may be faster in one key than in the keys on both sides
ROUNDED = .03                   # the rearmost band: metres a rounded bottom may be over the seat
HOPS = {"GP_Grey_02": {"SitDown": .075, "StandUp": .054}}      # who is too short to sit down by lowering the hips and hops: metres they rise, or drop, on the way
BARE = .05                       # metres over the seat: what hangs this high in the rearmost band is the back, not the bottom
LEAN = ("GP_Grey", "GP_Shadow_04", "GP_Shadow_06")   # bottoms so lean that they end before the rearmost band
SHORT_REACH = {"GP_Grey_02": .245}     # metres ahead the one-hand carry's hand is, where the arm is no longer (the worker Grey, 1.15 m)
BOTTOM_HALF = .15               # and this far either side of the middle
GROWN = 1.7                     # the bands of someone shorter than this are smaller, as they are
HEIGHTS = {a["id"]: a["size"][1] for a in PEOPLE}
CUTS = 4                        # a face is looked at on a grid of this many parts along its edges
STEP = 1 if os.environ.get("LOWPOLY_ALL_KEYS") else 4     # the surface is looked at on every 4th key (every one with LOWPOLY_ALL_KEYS=1)


def files():
    found = sorted(Path(FOLDER).glob("GP_*.glb")) if FOLDER else [ROOT / "site" / a["glb"] for a in PEOPLE]
    return [path for path in found if set(JOINS) <= set(glbrig.Model(path).clips)]


def pressed_points(model):
    """Skinned's points with the shape of pressed skirts and coats applied (the same points where there is none)."""
    return shapekeys.moved_points(model, "Seated")


def pressed_share(model, mesh, clip, key):
    """The weight of that shape for one outfit at a key of a clip."""
    return shapekeys.shares(model, mesh, clip, key).get("Seated", 0.0)


def keys_weights(model, mesh, clip):
    """Whether a clip has a track for one outfit's morph weight."""
    node = next(i for i, item in enumerate(model.doc["nodes"]) if item.get("mesh") == mesh)
    animation = next(a for a in model.doc["animations"] if a["name"] == clip)
    return any(channel["target"] == {"node": node, "path": "weights"} for channel in animation["channels"])


def grid(cuts):
    """The shares of the corners at the places a face is looked at."""
    return [(i / cuts, j / cuts, (cuts - i - j) / cuts) for i in range(cuts + 1) for j in range(cuts + 1 - i)]


class Surface:
    """One person's faces, posed: the points of those near a place, each with the bone that leads it."""

    def __init__(self, path, mesh):
        model = Skinned(path, mesh)
        self.mesh = mesh
        self.model = model
        self.posed = {}
        self.skin = Skinning(model.points, model.held, range(len(model.points)))
        model.mesh_number = mesh
        flat = pressed_points(model)
        self.flat = Skinning(flat, model.held, range(len(model.points))) if flat != model.points else None
        self.mix = grid(CUTS)

    def corners(self, clip, key):
        if (clip, key) not in self.posed:
            self.posed[clip, key] = self._corners(clip, key)
        return self.posed[clip, key]

    def _corners(self, clip, key):
        matrices = self.model.pose(clip, key)
        out = self.skin.place(matrices)
        share = pressed_share(self.model.model, self.mesh, clip, key) if self.flat else 0.0
        if share:
            out = [tuple(a + share * (b - a) for a, b in zip(here, there)) for here, there in zip(out, self.flat.place(matrices))]
        return out

    def near(self, corners, parts, box, cuts=None):
        """The points of the faces led by a bone `parts(name)` accepts that lie in box ((x0, x1), (y0, y1), (z0, z1))."""
        out = []
        for face in self.model.faces:
            a, b, c = (corners[i] for i in face)
            if any(max(a[k], b[k], c[k]) < box[k][0] or min(a[k], b[k], c[k]) > box[k][1] for k in range(3)):
                continue
            leads = [self.model.lead[i] for i in face]
            if not any(map(parts, leads)):
                continue
            for shares in (self.mix if cuts is None else grid(cuts)):
                if not parts(leads[shares.index(max(shares))]):
                    continue
                point = tuple(shares[0] * a[k] + shares[1] * b[k] + shares[2] * c[k] for k in range(3))
                if all(box[k][0] <= point[k] <= box[k][1] for k in range(3)):
                    out.append(point)
        return out


def cloth(name):
    return not name.startswith(("foot", "ball", "calf", *ARMS))


def cloth_but_head(name):
    return cloth(name) and not name.startswith("Head")


def cloth_and_sleeves(name):
    """cloth, and on a Shadow what hangs from its arms too (an arm over a seat is nowhere near as low)."""
    return cloth(name) or name.startswith(("upperarm", "lowerarm"))


def calf(name):
    return name.startswith("calf")


def legs(name):
    return name.startswith(("calf", "thigh"))


def seat_box(chair, low, high):
    """The space over the plan of the seat of a chair whose middle is at z = chair, from height low to high."""
    return (-SEAT["half"], SEAT["half"]), (low, high), (chair + SEAT["back"], chair + SEAT["front"])


def hip_heights(model, clip):
    """The pelvis's height at every key."""
    n = model.model.names.index("pelvis")
    return [glbrig.apply(model.pose(clip, key)[n], model.at("pelvis"))[1] for key in range(model.model.keys(clip))]


def looked_at(model, clip, step=STEP):
    """The keys of a clip its surface is looked at: the first, the last and every STEPth between (Sit, which only breathes, every 24th)."""
    last = model.keys(clip) - 1
    return sorted({*range(0, last + 1, 24 if clip == "Sit" else step), last})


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


def buried(points, triangles):
    """How deep the deepest point lies inside the surface of the triangles (0: none inside): inside is met by a ray both ways along all three axes."""
    corners = [p for cell in triangles[0].values() for tri in cell for p in tri] + [p for cell in triangles[1].values() for tri in cell for p in tri]
    if not corners:
        return 0.0
    low, high = [min(p[k] for p in corners) for k in range(3)], [max(p[k] for p in corners) for k in range(3)]
    deepest = 0.0
    for point in points:
        if not all(low[k] < point[k] < high[k] for k in range(3)):
            continue
        nearest = None
        for axis in range(3):
            u, v = (k for k in range(3) if k != axis)
            hits = []
            for a, b, c in triangles[axis].get((int(point[u] // CELL), int(point[v] // CELL)), ()):
                det = (b[v] - c[v]) * (a[u] - c[u]) + (c[u] - b[u]) * (a[v] - c[v])
                if abs(det) < 1e-12:
                    continue
                s = ((b[v] - c[v]) * (point[u] - c[u]) + (c[u] - b[u]) * (point[v] - c[v])) / det
                t = ((c[v] - a[v]) * (point[u] - c[u]) + (a[u] - c[u]) * (point[v] - c[v])) / det
                if s >= 0 and t >= 0 and s + t <= 1:
                    hits.append(s * a[axis] + t * b[axis] + (1 - s - t) * c[axis] - point[axis])
            ahead, back = [h for h in hits if h > 0], [-h for h in hits if h < 0]
            if not ahead or not back:
                nearest = None
                break
            nearest = min(ahead + back + ([] if nearest is None else [nearest]))
        if nearest is not None:
            deepest = max(deepest, nearest)
    return deepest


def sorted_into_cells(triangles):
    """For a ray along each axis: the triangles by the cells of the plane across it that their boxes touch."""
    out = []
    for axis in range(3):
        u, v = (k for k in range(3) if k != axis)
        cells = {}
        for tri in triangles:
            for i in range(int(min(p[u] for p in tri) // CELL), int(max(p[u] for p in tri) // CELL) + 1):
                for j in range(int(min(p[v] for p in tri) // CELL), int(max(p[v] for p in tri) // CELL) + 1):
                    cells.setdefault((i, j), []).append(tri)
        out.append(cells)
    return out


def arm_depths(surface, clip, key, side=""):
    """(into the trunk, into a thigh) of the forearms and hands (of one side, "_l" or "_r", or both) at one key."""
    corners, model = surface.corners(clip, key), surface.model
    points = surface.near(corners, lambda name: name.startswith(FOREARMS) and name.endswith(side), ((-2.0, 2.0), (-1.0, 3.0), (-2.0, 2.0)), ARM_CUTS)
    depths = []
    for parts in (("pelvis", "spine"), ("thigh_l",), ("thigh_r",)):
        under = [[corners[i] for i in face] for face in model.faces if any(model.lead[i].startswith(parts) for i in face)]
        depths.append(buried(points, sorted_into_cells(under)))
    return depths[0], max(depths[1:])


def beside_idle(clip, key, last):
    """Seconds a key of a transition is from its Idle end (inf in Sit)."""
    return {"SitDown": key, "StandUp": last - key}.get(clip, math.inf) / RATE


class PeopleTransitions(unittest.TestCase):
    FIRST = 0          # every third person: test_people_transitions_rest.py and _last.py walk the others, and the runner runs the three side by side

    @classmethod
    def setUpClass(cls):
        cls.models = {path.stem: Skinned(path) for path in files()[cls.FIRST::3]}
        if not cls.models:
            raise unittest.SkipTest("no person has SitDown and StandUp yet (set LOWPOLY_PEOPLE_GLB to a trial build)")
        cls.data = json.loads(DATA.read_text(encoding="utf-8"))
        cls.surfaces = {f"{name}#{mesh}": Surface(model.path, mesh)          # every outfit
                        for name, model in cls.models.items() for mesh in range(len(model.model.doc["meshes"]))}
        cls.tailless = {}
        for name, surface in cls.surfaces.items():
            if name.split("#")[0] not in TAILED:
                continue
            tail = tail_points(surface.model)
            bare = copy.copy(surface)
            bare.model = copy.copy(surface.model)
            bare.model.faces = [f for f in surface.model.faces if f[0] not in tail]
            cls.tailless[name] = bare

    def seen(self, name, clip, key):
        """The surface held to the chair and the arms at a key: without the tail while it swings."""
        surface = self.surfaces[name]
        if name in self.tailless and beside_idle(clip, key, surface.model.model.keys(clip) - 1) < TAIL_SWING:
            return self.tailless[name]
        return surface

    def step(self, name):
        """Every key of one with a tail or loose strips: either swings past the chair and is in it, or not, for a key or two only."""
        return 1 if name in self.tailless or name.startswith("GP_Shadow_") else STEP

    def chair_at(self, name, clip):
        """The chair's middle from the root of a clip."""
        fit = self.data[name.split("#")[0]]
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
                    self.assertTrue(1.0 <= last[clip] / RATE <= 1.7 + 1e-6)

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
                    if not self.data[name]["dangle"]:           # self.data: of the person
                        self.assertLessEqual(lifted, .002, "both feet leave the floor")
                        self.assertLessEqual(slid, .005, "a planted foot slides")

    def test_the_hips_go_one_way(self):
        """Down in SitDown; up in StandUp from the moment they leave the seat's height."""
        for name, model in self.models.items():
            for clip, way in (("SitDown", -1), ("StandUp", 1)):
                with self.subTest(name, clip=clip):
                    heights = hip_heights(model, clip)
                    seat = heights[0] if clip == "StandUp" else heights[-1]
                    best, against = heights[0], 0.0
                    for height in heights:
                        if way > 0 and height < seat + .02:
                            best = height                    # still on the seat
                        against = max(against, way * (best - height))
                        best = height if way * (height - best) > 0 else best
                    self.assertLessEqual(against, HOPS.get(name, {}).get(clip, .002))

    def test_feet_stay_on_the_floor_until_the_hips_are_at_the_seats_height(self):
        for name, model in self.models.items():
            with self.subTest(name):
                feet = {side: [i for i, bone in enumerate(model.lead) if bone in (f"foot_{side}", f"ball_{side}")] for side in "lr"}
                soles = {side: min(model.points[i][1] for i in own) for side, own in feet.items()}
                heights = hip_heights(model, "SitDown")
                for key, height in enumerate(heights):
                    pose = model.pose("SitDown", key)
                    if min(min(model.moved(pose, i)[1] for i in own) - soles[side] for side, own in feet.items()) > .03:
                        self.assertLessEqual(height, heights[-1] + SHORT_LEGS.get(name, .02), f"in the air at {key / RATE:.2f} s")
                        break

    def test_the_hips_move_evenly(self):
        """No jolt of the hips, and no halt half way."""
        for name, model in self.models.items():
            for clip in JOINS:
                with self.subTest(name, clip=clip):
                    n = model.model.names.index("pelvis")
                    at = [glbrig.apply(model.pose(clip, k)[n], model.at("pelvis")) for k in range(model.model.keys(clip))]
                    steps = [math.dist(a, b) for a, b in zip(at, at[1:])]
                    jolts = [math.dist([2 * c for c in b], [p + q for p, q in zip(a, c)]) for a, b, c in zip(at, at[1:], at[2:])]
                    self.assertLessEqual(max(jolts), HIP_JOLT)
                    moving = [k for k, step in enumerate(steps) if step > .002]
                    still = "".join("s" if step < .001 else "m" for step in steps[moving[0]:moving[-1] + 1])
                    self.assertNotIn("s" * (HALT + 1), still, "the hips halt")
                    if clip == "StandUp" and name not in RESTS_RISING:  # sitting down, the hips may rest a moment where they touch the seat
                        least = SLOW_RISE.get(name, RISING * min(1.0, HEIGHTS[name] / GROWN))      # a child has as much less far to go
                        self.assertGreaterEqual(min(steps[moving[0] + SETTING_OFF:moving[-1] - SETTING_OFF]), least, "the hips all but stop")

    def test_the_hands_do_not_flick(self):
        for name, model in self.models.items():
            for clip in JOINS:
                with self.subTest(name, clip=clip):
                    for bone in ("hand_l", "hand_r"):
                        n = model.model.names.index(bone)
                        at = [glbrig.apply(model.pose(clip, k)[n], model.at(bone)) for k in range(model.model.keys(clip))]
                        steps = [math.dist(a, b) for a, b in zip(at, at[1:])]
                        for k in range(1, len(steps) - 1):
                            spike = min(steps[k] - steps[k - 1], steps[k] - steps[k + 1])
                            self.assertLessEqual(spike, FLICK, f"{bone} at {k / RATE:.2f} s")

    def test_the_arms_do_not_snap(self):
        for name, model in self.models.items():
            for clip in JOINS:
                with self.subTest(name, clip=clip):
                    for bone in ("lowerarm_l", "lowerarm_r", "hand_l", "hand_r"):
                        n = model.model.names.index(bone)
                        at = [glbrig.apply(model.pose(clip, k)[n], model.at(bone)) for k in range(model.model.keys(clip))]
                        steps = [math.dist(p, q) for p, q in zip(at, at[1:])]
                        for k, step in enumerate(steps):
                            beside = max(steps[max(0, k - 1):k] + steps[k + 1:k + 2])
                            self.assertLessEqual(step - beside, SNAP, f"{bone} at {k / RATE:.2f} s")

    def test_the_knees_ease_into_straight(self):
        """StandUp's knees: no sudden stop where they reach straight."""
        for name, model in self.models.items():
            with self.subTest(name):
                angles = []
                for key in range(model.model.keys("StandUp")):
                    pose = model.pose("StandUp", key)
                    hip, knee, ankle = (glbrig.apply(pose[model.model.names.index(f"{b}_l")], model.at(f"{b}_l")) for b in ("thigh", "calf", "foot"))
                    a, b = [h - k for h, k in zip(hip, knee)], [f - k for f, k in zip(ankle, knee)]
                    cos = sum(x * y for x, y in zip(a, b)) / (sum(x * x for x in a) * sum(x * x for x in b)) ** .5
                    angles.append(math.degrees(math.acos(max(-1.0, min(1.0, cos)))))
                jerk = max((abs(angles[k + 1] - 2 * angles[k] + angles[k - 1]), k) for k in range(60, len(angles) - 1))
                self.assertLessEqual(jerk[0], KNEE_JERK, f"at key {jerk[1]}")

    def test_the_carrying_arm_keeps_out_of_the_belly(self):
        for name, surface in self.surfaces.items():
            with self.subTest(name):
                for key in range(0, surface.model.model.keys("CarryOne"), 12):
                    into = arm_depths(surface, "CarryOne", key, "_r")[0]
                    self.assertLessEqual(into, BELLY_DEEP, f"at {key / RATE:.2f} s")

    def test_the_held_thing_stays_calm(self):
        for name, model in self.models.items():
            with self.subTest(name):
                if "CarryOne" not in model.model.clips:
                    continue
                n = model.model.names.index("hand_r")
                heights = [glbrig.apply(model.pose("CarryOne", k)[n], model.at("hand_r"))[1] for k in range(0, model.model.keys("CarryOne"), 4)]
                self.assertLessEqual(max(heights) - min(heights), BOB)

    def test_nobody_stands_in_the_chair(self):
        for name, surface in self.surfaces.items():
            with self.subTest(name):
                points = surface.near(surface.corners("SitDown", 0), legs, ((-1, 1), (.38, .47), (-1, 1)))
                gap = min(p[2] for p in points) - (self.chair_at(name, "SitDown") + SEAT["front"])
                self.assertTrue(.03 <= gap <= LEGS_FAR.get(name.split("#")[0], .06), f"the legs are {gap:.3f} m from the seat's edge")

    def test_cloth_and_calves_keep_out_of_the_seat(self):
        for name, surface in self.surfaces.items():
            for clip in ("Sit", *JOINS):
                box = seat_box(self.chair_at(name, clip), SEAT["bottom"], SEAT["top"])
                keys = looked_at(surface.model.model, clip, self.step(name))
                posed = [(key, surface.corners(clip, key)) for key in keys]
                hanging_too = cloth_and_sleeves if name.startswith("GP_Shadow_") else cloth
                for part, which in (("cloth", hanging_too), ("calf", calf)):
                    with self.subTest(name, clip=clip, part=part):
                        deep, key = max((max((SEAT["top"] - p[1] for p in self.seen(name, clip, key).near(corners, which, box)), default=0.0), key)
                                        for key, corners in posed)
                        more = .001 if name.startswith("GP_Grey") else SINK_MORE.get(name.split("#")[0], 0.0)
                        self.assertLessEqual(deep, SINK + more, f"at {key / RATE:.2f} s")

    def test_nothing_goes_through_the_backrest(self):
        for name, surface in self.surfaces.items():
            for clip in ("Sit", *JOINS):
                with self.subTest(name, clip=clip):
                    face = self.chair_at(name, clip) + BACKREST["front"]
                    box = (-SEAT["half"], SEAT["half"]), (BACKREST["low"], BACKREST["high"]), (-2.0, face)
                    deep = 0.0
                    for key in looked_at(surface.model.model, clip, self.step(name)):
                        points = self.seen(name, clip, key).near(surface.corners(clip, key), lambda _bone: True, box)
                        deep = max([deep, *[face - p[2] for p in points]])
                    self.assertLessEqual(deep, SINK)

    def test_the_carrying_hand_is_in_front(self):
        for name, model in self.models.items():
            with self.subTest(name):
                if "CarryOne" not in model.model.clips:
                    continue
                matrices = model.pose("CarryOne", 0)
                ahead = {side: glbrig.apply(matrices[model.model.names.index(f"hand_{side}")], model.at(f"hand_{side}"))[2] for side in "lr"}
                self.assertGreaterEqual(ahead["r"] - ahead["l"], SHORT_REACH.get(name.split("#")[0], .25))

    def test_sitting_is_on_the_seat(self):
        """One lift serves all of a person's outfits: the lowest of them rests on the seat, none hangs far over it."""
        for person in self.models:
            with self.subTest(person):
                lows = [min(p[1] for p in surface.near(surface.corners("Sit", 0), cloth, seat_box(self.chair_at(name, "Sit"), 0.0, .7)))
                        for name, surface in self.surfaces.items() if name.split("#")[0] == person]
                self.assertTrue(SEAT["top"] - SINK <= min(lows) <= SEAT["top"] + TOUCH, f"the lowest cloth over the seat is at {min(lows):.3f}")
                self.assertLessEqual(max(lows), SEAT["top"] + .015)

    def test_the_bottom_rests_on_the_seat(self):
        """Contact is where the weight is: under the hip joint and beside it, band by band from front to back, not wherever the lowest vertex is."""
        for name, surface in self.surfaces.items():
            with self.subTest(name):
                model = surface.model
                hip = glbrig.apply(model.pose("Sit", 0)[model.model.names.index("thigh_l")], model.at("thigh_l"))[2]
                corners = surface.corners("Sit", 0)
                size = min(1.0, HEIGHTS[name.split("#")[0]] / GROWN)             # a child's bottom is as much smaller
                for start in BANDS:
                    box = (-BOTTOM_HALF, BOTTOM_HALF), (0.0, SEAT["top"] + .2), (hip + start * size, hip + (start + BAND) * size)
                    low = min((p[1] for p in surface.near(corners, cloth_but_head, box)), default=None)
                    over = BOTTOM_ENDS.get(name.split("#")[0]) if start == BANDS[1] else None
                    if start == BANDS[0] and name.startswith(LEAN) and (low is None or low > SEAT["top"] + BARE):   # only its back is there
                        continue
                    self.assertIsNotNone(low, f"nothing {start * 100:+.0f} cm from the hip")
                    top = SEAT["top"] + (over or (ROUNDED if start == BANDS[0] else BOTTOM_OVER.get(name.split("#")[0], .002)))   # behind, it curves up
                    self.assertTrue(SEAT["top"] - SINK <= low <= top, f"{start * 100:+.0f} cm from the hip: {low:.3f}")

    def test_forearms_and_hands_keep_out_of_the_belly_and_the_legs(self):
        """From the first frame to the last. A big belly already meets the hanging arms of Idle, which is left as it was: beside that end of a
        transition, and only there, a forearm may be as deep as it is in Idle."""
        for name, surface in self.surfaces.items():
            model = surface.model.model
            idle = max(BELLY_DEEP, arm_depths(surface, "Idle", 0)[0])
            for clip in ("Sit", *JOINS):
                with self.subTest(name, clip=clip):
                    over, leg, when, last = 0.0, 0.0, 0, model.keys(clip) - 1
                    for key in looked_at(model, clip):
                        into, thigh = arm_depths(surface, clip, key)
                        hanging = {"SitDown": key, "StandUp": last - key}.get(clip, last) / RATE < BY_IDLE
                        if into - (idle if hanging else BELLY_DEEP) > over:
                            over, when = into - (idle if hanging else BELLY_DEEP), key
                        leg = max(leg, thigh)
                    self.assertEqual(over, 0.0, f"a forearm in the belly at {when / RATE:.2f} s")
                    self.assertLessEqual(leg, HAND_DEEP, "a hand in a thigh")

    def test_hands_rest_on_the_thighs_sitting(self):
        for name, surface in self.surfaces.items():
            if name.startswith(ALIENS):                    # held to their palms: see below
                continue
            model = surface.model
            corners = surface.corners("Sit", 0)
            for side, sign in (("l", 1), ("r", -1)):
                with self.subTest(name, side=side):
                    half = (0.0, 1.0) if sign > 0 else (-1.0, 0.0)
                    hand = surface.near(corners, lambda bone: bone.startswith(HANDS), (half, (0.0, 2.0), (-2.0, 2.0)))
                    under = [[corners[i] for i in face] for face in model.faces if any(model.lead[i] in (f"thigh_{side}", "pelvis") for i in face)]
                    gaps = [point[1] - top for point in hand if (top := top_over(point, under)) is not None]
                    self.assertLessEqual(min(gaps, default=1.0), HAND_DEEP, "a hand floats")


    def test_both_palms_of_an_alien_rest_on_the_thighs(self):
        """The heel of each hand, not one fingertip with the palm in the air over it; and left as right."""
        for name, surface in self.surfaces.items():
            if not name.startswith(ALIENS):
                continue
            model = surface.model
            corners = surface.corners("Sit", 0)
            lap = [[corners[i] for i in face] for face in model.faces if any(model.lead[i].startswith(("thigh", "calf", "pelvis")) for i in face)]
            heights, deep = [], 0.0
            for side in "lr":
                gaps = [p[1] - top for i, p in enumerate(corners) if model.lead[i] == f"hand_{side}" and (top := top_over(p, lap)) is not None]
                heights.append(min(gaps, default=1.0))
                for i, p in enumerate(corners):
                    if model.lead[i].startswith(HANDS[1:]) and model.lead[i].endswith(f"_{side}") and (top := top_over(p, lap)) is not None and top - p[1] < .05:
                        deep = max(deep, top - p[1])
            with self.subTest(name):
                self.assertLessEqual(deep, FINGER_DEEP, "a finger in a thigh")
                self.assertTrue(all(-HAND_DEEP <= h <= PALM_UP for h in heights), f"left {heights[0]:.3f}, right {heights[1]:.3f} m over the thigh")
                self.assertLessEqual(abs(heights[0] - heights[1]), PALMS_APART, "one hand is not as the other")

    def test_a_tail_does_not_flick(self):
        for name, surface in self.surfaces.items():
            if name.split("#")[0] not in TAILED:
                continue
            tail = sorted(tail_points(surface.model))
            for clip in JOINS:
                with self.subTest(name, clip=clip):
                    posed = [surface.corners(clip, key) for key in range(surface.model.model.keys(clip))]
                    spike, at = 0.0, 0
                    for i in tail:
                        steps = [math.dist(a[i], b[i]) for a, b in zip(posed, posed[1:])]
                        for k in range(1, len(steps) - 1):
                            jump = min(steps[k] - steps[k - 1], steps[k] - steps[k + 1])
                            if jump > spike:
                                spike, at = jump, k
                    self.assertLessEqual(spike, FLICK, f"at {at / RATE:.2f} s")

    def test_a_tail_keeps_its_length_and_stays_over_the_floor(self):
        for name, surface in self.surfaces.items():
            if name.split("#")[0] not in TAILED:
                continue
            model = surface.model
            names = model.model.names
            chain = [n for n in names if n.startswith("tail_")]

            def length(clip, key):
                pose = model.model.pose(clip, key)
                at = [glbrig.apply(pose[names.index(bone)], model.at(bone)) for bone in chain]
                return sum(math.dist(a, b) for a, b in zip(at, at[1:]))

            tail, whole = tail_points(model), length("Idle", 0)
            for clip in ("Sit", *JOINS):
                with self.subTest(name, clip=clip):
                    low, when, short = 1.0, 0, whole
                    for key in range(model.model.keys(clip)):
                        corners = surface.corners(clip, key)
                        deepest = min(corners[i][1] for i in tail)
                        if deepest < low:
                            low, when = deepest, key
                        short = min(short, length(clip, key))
                    self.assertGreaterEqual(low, 0.0, f"through the floor at {when / RATE:.2f} s")
                    self.assertGreaterEqual(short, .98 * whole, "the tail draws in")

    def test_a_strip_that_hangs_standing_hangs_sitting(self):
        for name, surface in self.surfaces.items():
            if not name.startswith("GP_Shadow_"):
                continue
            model = surface.model
            found = strips(model)
            loose = set().union(*found)
            others = [p for i, p in enumerate(model.points) if i not in loose]
            standing, seated = surface.corners("Idle", 0), surface.corners("Sit", 0)
            for group in found:
                ends = hanging(model, group, others)
                if from_down(standing, ends) > HANGING_DOWN or model.lead[ends[0]].startswith("thigh"):
                    continue                                    # a flame on a thigh has the seat right under it: held clear of it, not hung
                with self.subTest(name, bone=model.lead[ends[0]], at=[round(c, 2) for c in model.points[ends[0]]]):
                    most = WAIST_HANGS if model.lead[ends[0]] == "pelvis" else HANGING_DOWN + 1
                    self.assertLessEqual(from_down(seated, ends), most, "it stands out, sitting")
                    long = math.dist(standing[ends[0]], standing[ends[1]])
                    for clip in JOINS:
                        for key in looked_at(model.model, clip):
                            at = surface.corners(clip, key)
                            self.assertGreaterEqual(math.dist(at[ends[0]], at[ends[1]]), KEEPS_LESS.get((name.split("#")[0], model.lead[ends[0]].split("_")[0]), STRIP_KEPT) * long, f"{clip} at {key / RATE:.2f} s")

    def test_loose_strips_keep_their_length_and_area_sitting(self):
        for name, surface in self.surfaces.items():
            if not name.startswith("GP_Shadow_"):
                continue
            model = surface.model
            found = [(group, [f for f in model.faces if f[0] in group]) for group in strips(model)]
            posed = [surface.corners("Sit", 0)] + [surface.corners(clip, key) for clip in JOINS for key in looked_at(model.model, clip)]

            def size(at, group, faces, ends):
                return math.dist(at[ends[0]], at[ends[1]]), sum(area([at[i] for i in f]) for f in faces)

            shrunk = []
            for group, faces in found:
                ends = max(((i, j) for i in group for j in group), key=lambda e: math.dist(model.points[e[0]], model.points[e[1]]))
                before = size(model.points, group, faces, ends)
                kept = [min(size(at, group, faces, ends)[n] for at in posed) / max(before[n], 1e-9) for n in (0, 1)]
                bone = model.lead[min(group)]
                if min(kept) < KEEPS_LESS.get((name.split("#")[0], bone.split("_")[0]), STRIP_KEPT):
                    shrunk.append((bone, *[round(k, 2) for k in kept]))
            with self.subTest(name):
                self.assertEqual(shrunk, [], "(bone, share of its length, of its area)")


def hanging(model, group, others):
    """(root, tip) of a loose strip: the point of it nearest the rest of the model at rest, and the one furthest from that."""
    root = min(group, key=lambda i: min(math.dist(model.points[i], p) for p in others))
    return root, max(group, key=lambda i: math.dist(model.points[i], model.points[root]))


def from_down(at, ends):
    """Degrees the line from a strip's root to its tip is from straight down."""
    root, tip = ends
    return math.degrees(math.acos(max(-1.0, min(1.0, (at[root][1] - at[tip][1]) / math.dist(at[root], at[tip])))))


def area(corners):
    a, b, c = corners
    u, v = [y - x for x, y in zip(a, b)], [y - x for x, y in zip(a, c)]
    return math.hypot(u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]) / 2


class MorphsRest(unittest.TestCase):
    """A skirt pressed flat for sitting is so only while sitting: off in the mesh as loaded, and keyed in every clip."""

    def test_every_model_with_morph_targets_loads_unmorphed(self):
        for path in sorted((ROOT / "site" / "models").glob("*.glb")):
            raw = path.read_bytes()
            doc = json.loads(raw[20:20 + int.from_bytes(raw[12:16], "little")])
            for item in [*doc.get("meshes", []), *doc.get("nodes", [])]:
                self.assertEqual(set(item.get("weights", [])) - {0}, set(), path.name)

    def test_every_clip_keys_the_pressed_shape(self):
        for path in files():
            model = glbrig.Model(path)
            shaped = [mesh for mesh, m in enumerate(model.doc["meshes"]) if "Seated" in m.get("extras", {}).get("targetNames", [])]
            for mesh in shaped:
                for clip in model.clips:
                    with self.subTest(path.stem, mesh=mesh, clip=clip):
                        values = [pressed_share(model, mesh, clip, key) for key in range(model.keys(clip))]
                        self.assertTrue(keys_weights(model, mesh, clip), "no weights track")
                        first, last = values[0], values[-1]
                        worn = [shapekeys.shares(model, mesh, clip, key) for key in range(model.keys(clip))]
                        lying = [share.get("Lying", 0.0) + share.get("Drawn", 0.0) for share in worn]           # Drawn: a cape with the knees up
                        if clip in ("Sit", "LieDown", "Sleep", "GetUp"):          # a skirt goes from the one shape to the other
                            self.assertEqual({round(v + more, 3) for v, more in zip(values, lying)}, {1.0})
                        elif clip == "SitDown":
                            self.assertAlmostEqual(first, 0.0, places=3)
                        elif clip == "StandUp":
                            self.assertAlmostEqual(last, 0.0, places=3)
                        else:
                            self.assertEqual({round(v, 3) for v in values}, {0.0})
                        self.assertTrue(clip in ("LieDown", "Sleep", "GetUp") or not any(lying))


if __name__ == "__main__":
    unittest.main()
