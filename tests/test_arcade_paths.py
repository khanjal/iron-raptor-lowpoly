"""A game machine works only if its ball or puck can travel: roll each one along its written paths through the built GLB.

The ball is a sphere (the puck a ring of small ones) sampled every few millimetres. It may rest on a surface but never pass into one,
and on a pinball table it may never leave the walls. Coordinates are the Blender ones the builders use (Z up, -Y to the player).
"""
import unittest
from math import cos, floor, pi, sin
from pathlib import Path

from tests import glbrig

MODELS = Path(__file__).resolve().parents[1] / "site" / "models"
CELL = 0.05
STEP = 0.004
SLACK = 0.0006                    # a ball lying on a surface touches it


def _mul(m, p):
    return glbrig.apply(m, p)


def load(name, turned=None, without=("Ball",)):
    """The solid triangles of a model, in Blender axes, without the ball at rest. `turned` is {node name: degrees about the vertical
    through its origin}."""
    doc, binary = glbrig.read(MODELS / f"{name}.glb")
    nodes = doc["nodes"]
    out = []

    def walk(index, parent):
        node = nodes[index]
        matrix = glbrig.compose(node.get("translation", (0, 0, 0)), node.get("rotation", (0, 0, 0, 1)), node.get("scale", (1, 1, 1)))
        if turned and node.get("name") in turned:
            half = turned[node["name"]] * pi / 360
            matrix = glbrig.compose(node.get("translation", (0, 0, 0)), (0, sin(half), 0, cos(half)), (1, 1, 1))
        if node.get("name") in without:
            return
        world = glbrig.times(parent, matrix) if parent else matrix
        if "mesh" in node:
            for prim in doc["meshes"][node["mesh"]]["primitives"]:
                if "glass" in doc["materials"][prim["material"]]["name"].lower():
                    continue
                points = [_mul(world, p) for p in glbrig.accessor(doc, binary, prim["attributes"]["POSITION"])]
                points = [(x, -z, y) for x, y, z in points]
                order = [i[0] for i in glbrig.accessor(doc, binary, prim["indices"])]
                out.extend(tuple(points[i] for i in order[k:k + 3]) for k in range(0, len(order), 3))
        for child in node.get("children", []):
            walk(child, world)

    for root in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        walk(root, None)
    return out


def _distance(p, tri):
    """From a point to a triangle (Ericson, Real-Time Collision Detection 5.1.5)."""
    a, b, c = tri
    ab, ac, ap = glbrig.sub(b, a), glbrig.sub(c, a), glbrig.sub(p, a)
    d1, d2 = glbrig.dot(ab, ap), glbrig.dot(ac, ap)
    bp = glbrig.sub(p, b)
    d3, d4 = glbrig.dot(ab, bp), glbrig.dot(ac, bp)
    cp = glbrig.sub(p, c)
    d5, d6 = glbrig.dot(ab, cp), glbrig.dot(ac, cp)
    va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2
    if d1 <= 0 and d2 <= 0:
        v, w = 0.0, 0.0
    elif d3 >= 0 and d4 <= d3:
        v, w = 1.0, 0.0
    elif d6 >= 0 and d5 <= d6:
        v, w = 0.0, 1.0
    elif vc <= 0 and d1 >= 0 and d3 <= 0:
        v, w = d1 / (d1 - d3), 0.0
    elif vb <= 0 and d2 >= 0 and d6 <= 0:
        v, w = 0.0, d2 / (d2 - d6)
    elif va <= 0 and d4 - d3 >= 0 and d5 - d6 >= 0:
        w = (d4 - d3) / ((d4 - d3) + (d5 - d6))
        v = 1 - w
    else:
        total = va + vb + vc
        if total == 0:
            return float("inf")
        v, w = vb / total, vc / total
    near = tuple(a[i] + ab[i] * v + ac[i] * w for i in range(3))
    return sum((p[i] - near[i]) ** 2 for i in range(3)) ** 0.5


class Solid:
    def __init__(self, triangles, reach):
        self.reach = reach
        self.cells = {}
        for tri in triangles:
            lo = [floor((min(v[i] for v in tri) - reach) / CELL) for i in range(3)]
            hi = [floor((max(v[i] for v in tri) + reach) / CELL) for i in range(3)]
            for x in range(lo[0], hi[0] + 1):
                for y in range(lo[1], hi[1] + 1):
                    for z in range(lo[2], hi[2] + 1):
                        self.cells.setdefault((x, y, z), []).append(tri)

    def nearest(self, p):
        near = self.cells.get(tuple(floor(p[i] / CELL) for i in range(3)), [])
        return min((_distance(p, tri) for tri in near), default=float("inf"))


def samples(path):
    for a, b in zip(path, path[1:]):
        length = sum((b[i] - a[i]) ** 2 for i in range(3)) ** 0.5
        n = max(1, int(length / STEP))
        for k in range(n + 1):
            yield tuple(a[i] + (b[i] - a[i]) * k / n for i in range(3))


def hits(solid, path, radius):
    """The first few places where a ball of this radius would be inside something on its way along the path."""
    found = []
    for p in samples(path):
        d = solid.nearest(p)
        if d < radius - SLACK:
            found.append((tuple(round(v, 3) for v in p), round(d, 4)))
    return found[:4]


# ===== Pinball ====================================================================================================
BALL = 0.0135
MID = -0.022


def table(x, y, h=BALL + 0.0005):
    """A ball centre h above the playfield at (x, y)."""
    return (x, y, 0.93 + (y + 0.65) * 0.118 - 0.12 + h)


def pinball_paths():
    arch = [(0.236 * cos(pi * k / 40), 0.22 + 0.181 * sin(pi * k / 40)) for k in range(41)]
    paths = {"launch up the lane and round the arch": [(0.237, -0.60), (0.237, 0.22), *arch, (-0.225, 0.16)],
             "field to the left flipper and off its tip": [(-0.225, 0.16), (-0.225, -0.01), (-0.13, -0.08), (MID - 0.065, -0.36), (MID - 0.065, -0.478),
                                                           (MID - 0.035, -0.4955), (MID - 0.016, -0.511), (MID - 0.004, -0.515), (MID, -0.545), (MID, -0.59)],
             "field to the right flipper and off its tip": [(MID + 0.048, 0.33), (MID + 0.048, 0.29), (MID + 0.11, 0.255), (MID + 0.112, 0.17),
                                                            (MID + 0.075, 0.05), (MID + 0.065, -0.36), (MID + 0.065, -0.478), (MID + 0.035, -0.4955), (MID + 0.016, -0.511),
                                                            (MID + 0.004, -0.515), (MID, -0.545)],
             "between the bumpers": [(MID, 0.33), (MID, 0.22), (MID, 0.175), (MID + 0.052, 0.145), (MID + 0.052, 0.05)]}
    for k, x in enumerate((-0.048, 0.0, 0.048)):
        paths[f"rollover lane {k + 1}"] = [(MID + x, 0.37), (MID + x, 0.29)]
    for name, s in (("left", -1), ("right", 1)):
        at = lambda d, y, s=s: (MID + s * d, y)
        paths[f"{name} out-lane to the drain"] = [at(0.2115, -0.20), at(0.2115, -0.48), at(0.19, -0.524), at(0.03, -0.578), at(0.006, -0.592)]
        paths[f"{name} in-lane to its flipper"] = [at(0.17, -0.285), at(0.17, -0.40), at(0.165, -0.427), at(0.108, -0.4615), at(0.09, -0.4668), at(0.0787, -0.4703), at(0.0354, -0.4953), at(0.016, -0.511)]
    out = {name: [table(x, y) for x, y in path] for name, path in paths.items()}
    out["drain into the trough"] = [table(MID, -0.59), table(MID, -0.62), (MID, -0.625, table(MID, -0.60, -0.04 + BALL + 0.0005)[2])]
    return out


RAMP = [(0.13, -0.2, 0.0025), (0.13, -0.15, 0.0025), (0.13, 0.0, 0.05), (0.12, 0.12, 0.078), (0.075, 0.215, 0.078), (0.0, 0.235, 0.078),
        (-0.075, 0.215, 0.078), (-0.15, 0.15, 0.078), (-0.17, 0.05, 0.062), (-0.17, -0.12, 0.03), (-0.17, -0.27, 0.0025), (-0.17, -0.38, 0.0025)]


class PinballRolls(unittest.TestCase):
    def test_every_path_is_clear_and_inside_the_walls(self):
        for number in (1, 2, 3):
            shut = Solid(load(f"GH_Pinball_{number:02d}"), BALL)
            lifted = Solid(load(f"GH_Pinball_{number:02d}", {"Flap": 75}), BALL)
            for name, path in pinball_paths().items():
                solid = lifted if name.startswith("launch") else shut
                with self.subTest(table=number, path=name):
                    self.assertEqual([], hits(solid, path, BALL))
                    for x, y, _ in samples(path):
                        self.assertTrue(abs(x) <= 0.255 - BALL + SLACK and -0.65 + BALL - SLACK <= y <= 0.42 - BALL + SLACK, (x, y))

    def test_the_flap_keeps_a_field_ball_out_of_the_lane(self):
        solid = Solid(load("GH_Pinball_01"), BALL)
        self.assertTrue(hits(solid, [table(0.19, 0.3), table(0.237, 0.23), table(0.237, 0.1)], BALL))

    def test_the_ramp_carries_a_ball_over_the_bumpers(self):
        solid = Solid(load("GH_Pinball_02"), BALL)
        path = [table(MID + x, y, h + 0.0122) for x, y, h in RAMP]                             # between the wires, riding on them
        self.assertEqual([], hits(solid, path, BALL))


# ===== Air hockey =================================================================================================
def puck_hits(solid, path):
    """The puck (84 mm across, 7 mm thick) as its middle and two rings of small spheres."""
    for radius, turns in ((0.0, 1), (0.02, 8), (0.0385, 16)):
        for k in range(turns):
            du, dv = radius * cos(2 * pi * k / turns), radius * sin(2 * pi * k / turns)
            found = hits(solid, [(x + du, y + dv, z) for x, y, z in path], 0.0035)
            if found:
                return found
    return []


class AirHockeyGoals(unittest.TestCase):
    def test_the_puck_drops_into_each_goal_and_can_be_taken_out(self):
        solid = Solid(load("GH_AirHockey_01"), 0.0035)
        for side in (-1, 1):
            path = [(side * x, 0.0, z) for x, z in ((0.9, 0.8025), (1.064, 0.8025), (1.064, 0.7445), (1.17, 0.7445))]
            with self.subTest(end=side):
                self.assertEqual([], puck_hits(solid, path))


# ===== Skee-ball ==================================================================================================
SKEE = 0.0375
HOLES = ((0.0, 0.10), (0.0, 0.245), (0.0, 0.39), (0.0, 0.535), (0.0, 0.68), (-0.17, 0.71), (0.17, 0.71))


def target(u, v, lift=0.0):
    length = (0.6 ** 2 + 0.62 ** 2) ** 0.5
    return (u - 0.07, 0.75 + v * 0.62 / length - lift * 0.6 / length, 0.98 + v * 0.6 / length + lift * 0.62 / length)


def box_floor(x):
    return 0.87 - (x + 0.32) * 0.11


def gutter(y):
    return 0.66 + (y + 1.45) * 0.0519


class SkeeBallReturns(unittest.TestCase):
    def test_a_ball_goes_through_every_hole_and_rolls_back(self):
        solid = Solid(load("GH_SkeeBall_01"), SKEE)
        for number, (u, v) in enumerate(HOLES, 1):
            below = target(u, v, -0.08)
            x, y = below[0], below[1]
            path = [target(u, v, 0.09), below, (x, y, box_floor(x) + SKEE + 0.001), (0.224, y, box_floor(0.186) + SKEE + 0.001),
                    (0.258, y, gutter(y) + SKEE + 0.001), (0.258, -1.0, gutter(-1.0) + SKEE + 0.001)]
            with self.subTest(hole=number):
                self.assertEqual([], hits(solid, path, SKEE))


if __name__ == "__main__":
    unittest.main()
