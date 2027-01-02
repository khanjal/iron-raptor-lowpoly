"""Containers and street pieces hold together: nothing floats, nothing goes through its neighbours as it opens, the signs hang right way up.

Read from the exported GLBs with the readers of the furniture and outdoor-door tests, in Blender space (X right, Y back, Z up), metres.
"""
import itertools
import json
import math
import unittest
from bisect import bisect_left, bisect_right

from tests.test_containers_street import CHAIN_GATE, HUNG, PICKET_GATE, PITCHES, RIDERS, SUNK, mesh_of, pieces
from tests.test_flush_marks import triangles as coloured
from tests.test_furniture_hinges import ROOT, dot, near, sub
from tests.test_outdoor_doors import THROUGH, direction, meet, pierces, posed, prepared, shifted
from tools import paints

TOUCH = 0.001                       # m: pieces nearer than this are joined, and so is what is this near the floor
STEPS = (0.025, 0.05, 0.1, 0.15, 0.2, 0.25, 0.5, 0.75, 1.0)
MOVES = (0.0, 0.002, 0.006, 0.012, 0.024)       # m: how far the part's far edge has moved; a latch or a catch is passed within these
KNUCKLE = 0.02                      # m: round its hinge line a part turns inside the knuckles, and a cardboard flap bends
NAMES = [name for name, _ in paints.palette_entries()]
# Each sign: the height of its middle, and a point beside and above it with the colour there, which is another one where that point lands
# when the sign is hung upside down. The no-entry sign is the same both ways up.
SIGNS = {
    "GR_Sign_Stop_01": (2.51, 0.127, 0.084, "label_white"),
    "GR_Sign_Yield_01": (2.524, 0.35, 0.35, "label_red"),
    "GR_Sign_Curve_01": (2.667, 0.161, 0.161, "black"),
    "GR_Sign_SpeedLimit_01": (2.51, -0.136, 0.127, "label_white"),
    "GR_Sign_OneWay_01": (2.28, 0.202, 0.083, "label_white"),
    "GR_Sign_NoParking_01": (2.36, 0.0, 0.051, "black"),
    "GR_Sign_Crossing_01": (2.667, 0.06, 0.239, "black"),
    "GR_Sign_Yard_01": (0.475, 0.018, 0.031, "label_white"),
    "GR_Sign_Warning_01": (0.4239, 0.0, 0.043, "paint_yellow"),
}
SIGNALS = ("GR_TrafficLight_01", "GR_TrafficLight_Arm_01", "GR_TrafficLight_Hanging_01")


def upright(tris):
    return [tuple((x, -z, y) for x, y, z in tri) for tri in tris]


def root_of(parent, n):
    while parent[n] != n:
        parent[n] = parent[parent[n]]
        n = parent[n]
    return n


def shells(tris):
    """The triangles in groups that share corners: each separate piece of the mesh."""
    parent = {}
    keys = [[tuple(round(c, 5) for c in p) for p in tri] for tri in tris]
    for key in keys:
        for p in key:
            parent.setdefault(p, p)
            parent[root_of(parent, p)] = root_of(parent, key[0])
    groups = {}
    for tri, key in zip(tris, keys):
        groups.setdefault(root_of(parent, key[0]), []).append(tri)
    return list(groups.values())


def span(tris):
    """A shell's box, grown by half of TOUCH."""
    return [tuple(pick(p[k] for t in tris for p in t) + grow for k in range(3)) for pick, grow in ((min, -TOUCH / 2), (max, TOUCH / 2))]


def beside(tris, zone):
    """The triangles that reach into a box."""
    return [t for t in tris if all(min(p[k] for p in t) <= zone[1][k] and max(p[k] for p in t) >= zone[0][k] for k in range(3))]


def edges(tris):
    return {tuple(sorted((t[k - 1], t[k]))) for t in tris for k in range(3)}


def edge_gap(one, other):
    """The distance between two edges where their lines pass each other, or infinity if that is beyond an end (a corner is nearest there)."""
    (a, b), (c, d) = one, other
    u, v, w = sub(b, a), sub(d, c), sub(a, c)
    uu, uv, vv, uw, vw = dot(u, u), dot(u, v), dot(v, v), dot(u, w), dot(v, w)
    det = uu * vv - uv * uv
    if det < 1e-9 * uu * vv or det == 0:
        return math.inf
    s, t = (uv * vw - vv * uw) / det, (uu * vw - uv * uw) / det
    if not (0 <= s <= 1 and 0 <= t <= 1):
        return math.inf
    return math.dist([a[k] + u[k] * s for k in range(3)], [c[k] + v[k] * t for k in range(3)])


def joined(one, other, zones):
    """Whether two shells touch: a corner of one within TOUCH of a face of the other, two edges that near where they cross, or an edge of
    one through a face of the other."""
    zone = [tuple(max(a[k], b[k]) - TOUCH for k in range(3)) if low else tuple(min(a[k], b[k]) + TOUCH for k in range(3))
            for low, a, b in ((True, zones[0][0], zones[1][0]), (False, zones[0][1], zones[1][1]))]
    a, b = beside(one, zone), beside(other, zone)
    for mine, theirs in ((a, b), (b, a)):
        if any(near(p, theirs, TOUCH) < TOUCH for p in {p for t in mine for p in t}):
            return True
    if any(edge_gap(e, f) < TOUCH for e in edges(a) for f in edges(b)):
        return True
    mine, theirs = [[t for t in map(prepared, tris) if t] for tris in (a, b)]
    return any(meet(s, t) and (pierces(s, t) or pierces(t, s)) for s in mine for t in theirs)


def loose(tris, floor):
    """The shells that hang on nothing: not joined, straight or through others, to the floor (or, where there is none, to the largest shell)."""
    found = sorted(shells(tris), key=len, reverse=True)
    zones = [span(s) for s in found]
    start = [n for n, z in enumerate(zones) if floor and z[0][2] <= TOUCH] or [0]
    held, queue = set(start), list(start)
    while queue:
        n = queue.pop()
        for m in range(len(found)):
            if m not in held and meet(zones[n], zones[m]) and joined(found[n], found[m], (zones[n], zones[m])):
                held.add(m)
                queue.append(m)
    return [[tuple(round(c, 3) for c in corner) for corner in zones[n]] for n in range(len(found)) if n not in held]


def spec_of(asset):
    if not asset.get("parts"):
        return {}
    path = ROOT / "site" / "models" / f"{asset['id']}.interactions.json"
    return json.loads(path.read_text(encoding="utf-8"))["parts"]


def surroundings(meshes, spec, role, riders=()):
    """The body and the other parts as they are while `role` moves: shut, except those lying over it, which are open."""
    over = spec[role].get("under", ())
    return meshes[""] + [t for other, tris in meshes.items() if other not in ("", role, *riders)
                         for t in posed(tris, spec[other], float(other in over))]


def riding(meshes, spec, role, riders):
    """The part with what rides on it, each rider open if the part has to wait for it."""
    over = spec[role].get("under", ())
    return meshes[role] + [t for other in riders for t in posed(meshes[other], spec[other], float(other in over))]


def early(part, entry):
    """The shares of its travel at which the part's far edge has moved by each of MOVES."""
    travel = abs(entry["limit"])
    if entry["kind"] == "hinge":
        travel = math.radians(travel) * max(off_hinge(p, entry) for tri in part for p in tri)
    return [move / travel for move in MOVES if move < travel]


def cuts(one, other):
    """Where the edges of one prepared triangle go through the inside of another."""
    corners, (normal, offset, sides) = one[2], other[3:]
    found = []
    for k in range(3):
        p, q = corners[k - 1], corners[k]
        d0, d1 = dot(normal, p) - offset, dot(normal, q) - offset
        if d0 * d1 < 0 and min(abs(d0), abs(d1)) > THROUGH:
            at = tuple(p[n] + (q[n] - p[n]) * d0 / (d0 - d1) for n in range(3))
            if all(dot(inward, at) > limit for inward, limit in sides):
                found.append(at)
    return found


def off_hinge(point, entry):
    """How far a point is from the hinge line; a slide has none."""
    if entry["kind"] != "hinge":
        return math.inf
    along = direction(entry["axis"])
    off = sub(point, entry["pivot"])
    on = dot(off, along)
    return math.hypot(*(o - on * a for o, a in zip(off, along)))


def crossings(part, others, entry):
    """How far along its travel (0..1) the part goes through what is round it, its knuckles about their own pin aside."""
    still = sorted((t for t in map(prepared, others) if t), key=low_x)     # prepared once for every step
    lows = [low_x(t) for t in still]
    return [step for step in (*early(part, entry), *STEPS) if crosses(posed(part, entry, step), still, lows, entry)]


def low_x(triangle):
    """The low x of a prepared triangle's box."""
    return triangle[0][0]


def crosses(tris, still, lows, entry):
    """Whether the part's triangles, where they are now, go through any of `still` (prepared, in order of their low x)."""
    mine = [t for t in map(prepared, tris) if t]
    zone = [tuple(pick(t[side][k] for t in mine) for k in range(3)) for side, pick in enumerate((min, max))]
    theirs = [t for t in still[:bisect_right(lows, zone[1][0])] if meet_or_touch(t, zone)]
    keys = [low_x(t) for t in theirs]
    return any(off_hinge(at, entry) > KNUCKLE
               for s in mine for t in theirs[:bisect_left(keys, s[1][0])] if meet(s, t) for at in cuts(s, t) + cuts(t, s))


def meet_or_touch(triangle, zone):
    """Whether a prepared triangle's box reaches into a box."""
    return all(triangle[0][k] <= zone[1][k] and triangle[1][k] >= zone[0][k] for k in range(3))


def colour_at(tris, x, y):
    """The name of the colour seen from the front at (x, height y), or None beside the model."""
    best, seen = -math.inf, None
    for swatch, t in tris:
        if all((t[k][0] - t[k - 1][0]) * (y - t[k - 1][1]) - (t[k][1] - t[k - 1][1]) * (x - t[k - 1][0]) >= 0 for k in range(3)):
            z = sum(p[2] for p in t) / 3
            if z > best:
                best, seen = z, swatch
    return None if seen is None else NAMES[seen]


def facing(model):
    """[(swatch, triangle)] of the faces of a model that look to the front, in the GLB's space (Y up, front +Z)."""
    tris = coloured(ROOT / "site" / "models" / f"{model}.glb")
    return [(s, t) for s, t in tris if (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0]) > 1e-9]


def height_of(tris, name):
    heights = [sum(p[1] for p in t) / 3 for s, t in tris if NAMES[s] == name]
    return sum(heights) / len(heights)


class StreetJoints(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.meshes = {aid: {role: upright(tris) for role, tris in mesh_of(a).items()} for aid, a in pieces().items()}

    def test_nothing_floats(self):
        for aid, meshes in self.meshes.items():
            for role, tris in meshes.items():
                with self.subTest(model=aid, part=role or "body"):
                    self.assertEqual(loose(tris, not role and aid not in HUNG and aid not in SUNK), [], "boxes of pieces that touch nothing")

    def test_moving_parts_clear_what_is_round_them(self):
        found = pieces()
        for aid, meshes in self.meshes.items():
            spec = spec_of(found[aid])
            for role, entry in spec.items():
                if entry["kind"] == "spin" or (entry["kind"] == "lamp" and entry["limit"] == 0):
                    continue                        # a rotor has no travel (its own test turns it all the way round), nor has a lamp that only lights up
                with self.subTest(model=aid, part=role):
                    riders = [r for r, carrier in RIDERS.get(aid, {}).items() if carrier == role]
                    mine, others = riding(meshes, spec, role, riders), surroundings(meshes, spec, role, riders)
                    self.assertEqual(crossings(mine, others, entry), [], "shares of its travel at which it crosses")

    def test_signs_are_the_right_way_up_and_round(self):
        for model, (axis_height, x, up, colour) in SIGNS.items():
            with self.subTest(model=model):
                tris = facing(model)
                self.assertEqual(colour_at(tris, x, axis_height + up), colour)
                self.assertNotEqual(colour_at(tris, -x, axis_height - up), colour, "it would look the same upside down")

    def test_the_red_lamp_is_on_top(self):
        for model in SIGNALS:
            with self.subTest(model=model):
                heights = [height_of(facing(model), name) for name in ("label_red", "copper", "book_green")]
                self.assertEqual(heights, sorted(heights, reverse=True))

    def test_a_raised_handle_and_a_lid_that_opens_too_far_are_caught(self):
        lid = self.meshes["GC_Hamper_01"]["Lid"]
        handle = min(shells(lid), key=lambda tris: max(p[1] for t in tris for p in t))
        rest = [t for t in lid if t not in handle]
        self.assertEqual(len(loose(rest + shifted(handle, (0, 0, 0.012)), False)), 1)
        spec = spec_of(pieces()["GC_RecyclingBin_01"])
        cart = self.meshes["GC_RecyclingBin_01"]
        self.assertEqual(crossings(cart["Lid"], cart[""], dict(spec["Lid"], limit=-235)), [1.0])

    def test_a_gate_with_its_latch_down_is_caught(self):
        spec, meshes = spec_of(pieces()[PICKET_GATE]), self.meshes[PICKET_GATE]
        self.assertTrue(crossings(meshes["Gate"] + meshes["Latch"], meshes[""], spec["Gate"]), "the keeper does not hold the latch")

    def test_gates_stand_between_two_panels(self):
        for gate, panel, wide in ((PICKET_GATE, "GR_Fence_Picket_01", 1.2), (CHAIN_GATE, "GR_Fence_ChainLink_01", 1.5)):
            half, posts = PITCHES[panel] / 2, self.meshes[gate][""]
            for side in (-1, 1):
                laid = shifted(self.meshes[panel][""], (side * (half + wide / 2), 0.0, 0.0))
                ends = [s for s in shells(laid) if min(side * p[0] for t in s for p in t) < wide / 2 + TOUCH]
                with self.subTest(gate=gate, side=side):
                    self.assertGreaterEqual(len(ends), 2, "the panel's rails do not end here")
                    apart = [span(s) for s in ends if not any(joined(s, post, (span(s), span(post))) for post in shells(posts))]
                    self.assertEqual(apart, [], "rails or wires that stop short of the gate's post")

    def test_pickets_stand_evenly_across_the_joint(self):
        tris = self.meshes["GR_Fence_Picket_01"][""]
        spans = sorted((min(p[0] for t in s for p in t), max(p[0] for t in s for p in t)) for s in shells(tris)
                       if max(p[2] for t in s for p in t) - min(p[2] for t in s for p in t) > 0.8)
        spans.append((spans[0][0] + 2.4, spans[0][1] + 2.4))
        gaps = [b[0] - a[1] for a, b in zip(spans, spans[1:])]
        self.assertEqual(len(gaps), 18)
        self.assertLess(max(gaps) - min(gaps), 0.001)


if __name__ == "__main__":
    unittest.main()
