"""A game machine works only if its ball or puck can travel: let balls go all over each built GLB and see where they end.

The ball is a sphere that rolls downhill over the triangles (Roller); it must end in a drain or a return, whatever it met on the way.
The puck is a ring of small spheres slid along a path. Coordinates are the Blender ones the builders use (Z up, -Y to the player).
"""
import unittest
from math import cos, floor, pi, sin
from pathlib import Path
from random import Random

from tests import glbrig

MODELS = Path(__file__).resolve().parents[1] / "site" / "models"
CELL = 0.05
STEP = 0.004
SLACK = 0.0006                    # a ball lying on a surface touches it


def _mul(m, p):
    return glbrig.apply(m, p)


def load(name, turned=None, without=()):
    """The solid triangles of a model, in Blender axes, without the balls at rest. `turned` is {node name: degrees about the vertical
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
        if node.get("name") in without or (node.get("name") or "").startswith("Ball"):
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


def _closest(p, tri):
    """The point of a triangle nearest p (Ericson, Real-Time Collision Detection 5.1.5)."""
    a, b, c = tri
    ab, ac = glbrig.sub(b, a), glbrig.sub(c, a)
    d = [glbrig.dot(edge, glbrig.sub(p, corner)) for corner in tri for edge in (ab, ac)]
    v, w = _on_corner(*d) or _on_side(*d) or _on_face(*d)
    return tuple(a[i] + ab[i] * v + ac[i] * w for i in range(3))


def _on_corner(d1, d2, d3, d4, d5, d6):
    """(v, w) along ab and ac when a corner is nearest, else None."""
    if d1 <= 0 and d2 <= 0:
        return 0.0, 0.0
    if d3 >= 0 and d4 <= d3:
        return 1.0, 0.0
    if d6 >= 0 and d5 <= d6:
        return 0.0, 1.0
    return None


def _on_side(d1, d2, d3, d4, d5, d6):
    """The same when a point on a side is nearest."""
    if d1 * d4 - d3 * d2 <= 0 and d1 >= 0 >= d3:
        return d1 / (d1 - d3), 0.0
    if d5 * d2 - d1 * d6 <= 0 and d2 >= 0 >= d6:
        return 0.0, d2 / (d2 - d6)
    if d3 * d6 - d5 * d4 <= 0 and min(d4 - d3, d5 - d6) >= 0:
        w = (d4 - d3) / ((d4 - d3) + (d5 - d6))
        return 1 - w, w
    return None


def _on_face(d1, d2, d3, d4, d5, d6):
    va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2
    total = va + vb + vc
    return (vb / total, vc / total) if total else (0.0, 0.0)


class Solid:
    def __init__(self, triangles, reach):
        self.cells = {}
        for tri in triangles:
            lo = [min(v[i] for v in tri) - reach for i in range(3)]
            hi = [max(v[i] for v in tri) + reach for i in range(3)]
            entry = (tri, lo, hi)
            for x in range(floor(lo[0] / CELL), floor(hi[0] / CELL) + 1):
                for y in range(floor(lo[1] / CELL), floor(hi[1] / CELL) + 1):
                    for z in range(floor(lo[2] / CELL), floor(hi[2] / CELL) + 1):
                        self.cells.setdefault((x, y, z), []).append(entry)

    def touching(self, p, radius):
        """[(distance, unit normal towards p)] of the surfaces within `radius` of p, nearest first. A further point on the plane of a nearer
        one is the same surface (the next triangle of a flat bed) and is left out: its edge would hold a ball that rolls past it."""
        found = []
        x, y, z = p
        for tri, lo, hi in self.cells.get((floor(x / CELL), floor(y / CELL), floor(z / CELL)), ()):
            if lo[0] <= x <= hi[0] and lo[1] <= y <= hi[1] and lo[2] <= z <= hi[2]:
                q = _closest(p, tri)
                d = ((x - q[0]) ** 2 + (y - q[1]) ** 2 + (z - q[2]) ** 2) ** 0.5
                if 1e-9 < d < radius:
                    found.append((d, ((x - q[0]) / d, (y - q[1]) / d, (z - q[2]) / d), q))
        kept = []
        for d, n, q in sorted(found):
            if all(glbrig.dot(glbrig.sub(q, other), m) > 2e-5 for _, m, other in kept):
                kept.append((d, n, q))
        return [(d, n) for d, n, _ in kept]


def _push_out(solid, p, radius):
    for _ in range(6):
        found = solid.touching(p, radius - SLACK)
        if not found:
            break
        d, n = min(found)
        p = tuple(p[i] + n[i] * (radius - SLACK - d) for i in range(3))
    return p


def _slide(d, found):
    """What is left of the wish d once it may not go into any surface touched."""
    for _ in range(12):
        for _, n in found:
            into = glbrig.dot(d, n)
            if into < 0:
                d = tuple(d[i] - into * n[i] for i in range(3))
    return d


def _near(a, b, reach):
    return sum((a[i] - b[i]) ** 2 for i in range(3)) < reach ** 2


class Roller:
    """A ball that rolls wherever gravity takes it, a few millimetres at a time, shaken a little when it stops. `done(p)` says where it may
    end; anything else it cannot leave is a trap. Paths that meet end the same way, so an ending is remembered for every point on the way."""

    def __init__(self, solid, radius, done):
        self.solid, self.radius, self.done = solid, radius, done
        self.seen = {}

    def step(self, p, wish):
        met = self.solid.touching(p, self.radius + 0.0005)
        for _ in range(4):
            d = _slide(wish, met)
            length = (d[0] ** 2 + d[1] ** 2 + d[2] ** 2) ** 0.5
            if length < 0.004:
                break
            to = tuple(p[i] + d[i] / length * STEP for i in range(3))
            q = _push_out(self.solid, to, self.radius)
            if self.free(q) and sum((q[i] - p[i]) ** 2 for i in range(3)) > (STEP / 4) ** 2:
                return q
            met = met + self.solid.touching(to, self.radius)              # something new in the way: slide along that too
        return None

    def shake(self, p, rng):
        a = rng.uniform(0.0, 2 * pi)
        q = _push_out(self.solid, (p[0] + 0.003 * cos(a), p[1] + 0.003 * sin(a), p[2] + 0.0005), self.radius)
        for _ in range(12):
            q = self.step(q, (0.0, 0.0, -1.0)) or q
        return q

    def roll(self, start):
        """"out" when a ball let go at `start` ends where it should, else the place where it stays."""
        rng = Random(0)
        p, trail, mark, shakes = start, [], start, 0
        for count in range(1, 2500):
            key = tuple(round(c / 0.002) for c in p)
            end = self.seen.get(key) or ("out" if self.done(p) else None)
            if end:
                return self.remember(trail, end)
            trail.append(key)
            q = self.step(p, (0.0, 0.0, -1.0))
            check = count % 30 == 0
            if q is None or (check and _near(p, mark, 0.012)):
                shakes += 1
                q = self.shake(p, rng)
            mark = p if check else mark
            if shakes > 14:
                break
            p = q
        return self.remember(trail, tuple(round(c, 3) for c in p))

    def remember(self, trail, end):
        self.seen.update(dict.fromkeys(trail, end))
        return end

    def thrown(self, start, heading, steps):
        """Where a ball sent off along `heading` gets to: it keeps going the way it was going, turned by what it meets."""
        p, way = start, heading
        for _ in range(steps):
            q = self.step(p, (way[0], way[1], way[2] - 0.05))
            if q is None:
                break
            way, p = tuple((q[i] - p[i]) / STEP for i in range(3)), q
            yield p

    def free(self, p):
        return not self.solid.touching(p, self.radius - 0.001)


def traps(roller, starts):
    """Where balls let go at the free ones of `starts` get stuck, one example per place."""
    found = {}
    tried = 0
    for start in starts:
        if roller.free(start):
            tried += 1
            end = roller.roll(start)
            if end != "out":
                found.setdefault(tuple(round(c / 0.03) for c in end), (tuple(round(c, 3) for c in start), end))
    return tried, sorted(found.values())


def samples(path):
    for a, b in zip(path, path[1:]):
        length = sum((b[i] - a[i]) ** 2 for i in range(3)) ** 0.5
        n = max(1, int(length / STEP))
        for k in range(n + 1):
            yield tuple(a[i] + (b[i] - a[i]) * k / n for i in range(3))


def parts(name):
    doc, _ = glbrig.read(MODELS / f"{name}.glb")
    return {node.get("name") for node in doc["nodes"]}


# ===== Pinball ====================================================================================================
BALL = 0.0135
MID = -0.022


def bed(y):
    return 0.93 + (y + 0.65) * 0.118 - 0.12


def table(x, y, h=BALL + 0.001):
    """A ball centre h above the playfield at (x, y)."""
    return (x, y, bed(y) + h)


def drained(p):
    """In the trough past the flippers, or back against the plunger."""
    return p[1] < -0.603 or (p[0] > 0.217 and p[1] < -0.55)


def behind_the_rail(x, y):
    """In a corner outside the arched rail, where no ball in play can be."""
    return y > 0.22 and (x / 0.253) ** 2 + ((y - 0.22) / 0.198) ** 2 > 1.0


FIELD = [table(x, y) for x, y in ((-0.24 + 0.027 * i, -0.56 + 0.041 * j) for i in range(19) for j in range(24)) if not behind_the_rail(x, y)]
# on the wire ramp of the second table: (about MID, up, above the bed)
ON_RAMP = ((0.13, -0.1, 0.019), (0.13, -0.02, 0.044), (0.0, 0.235, 0.078), (-0.17, 0.0, 0.053), (-0.17, -0.12, 0.03), (-0.17, -0.2, 0.015))


class PinballRolls(unittest.TestCase):
    def test_every_ball_on_the_table_reaches_the_drain(self):
        for number in (1, 2, 3):
            roller = Roller(Solid(load(f"GH_Pinball_{number:02d}"), BALL + 0.001), BALL, drained)
            starts = list(FIELD)
            if number == 2:
                starts += [table(MID + x, y, h + 0.0135) for x, y, h in ON_RAMP]
            with self.subTest(table=number):
                tried, stuck = traps(roller, starts)
                self.assertGreater(tried, 250)
                self.assertEqual([], stuck[:6], f"{len(stuck)} places hold a ball (start, rest)")

    def test_a_launched_ball_goes_round_the_arch_into_the_field(self):
        for number in (1, 2, 3):
            lifted = Roller(Solid(load(f"GH_Pinball_{number:02d}", {"Flap": 75}), BALL + 0.001), BALL, drained)
            with self.subTest(table=number):
                way = list(lifted.thrown(table(0.237, -0.59), (0.0, 1.0, 0.1), 420))
                self.assertTrue(any(x < -0.12 and y > 0.2 for x, y, _ in way), way[-1])
                self.assertTrue(all(abs(x) <= 0.256 - BALL and y <= 0.42 - BALL + SLACK for x, y, _ in way))

    def test_the_flap_keeps_a_field_ball_out_of_the_lane(self):
        solid = Solid(load("GH_Pinball_01"), BALL + 0.001)
        path = [table(0.19, 0.3), table(0.237, 0.23), table(0.237, 0.1)]
        self.assertTrue(any(solid.touching(p, BALL - SLACK) for p in samples(path)))

    def test_flippers_and_plunger_are_parts(self):
        for number in (1, 2, 3):
            with self.subTest(table=number):
                self.assertLessEqual({"FlipperL", "FlipperR", "Plunger", "Flap"}, parts(f"GH_Pinball_{number:02d}"))


class PlayersParts(unittest.TestCase):
    def test_what_a_player_moves_is_a_part(self):
        wanted = {"GH_AirHockey_01": {"MalletL", "MalletR", "Puck"}, "GH_ClawMachine_01": {"Stick", "Claw"},
                  "GH_SkeeBall_01": {f"Ball{k}" for k in range(1, 6)}, "GH_ArcadeUpright_01": {"Stick"},
                  "GH_ArcadeUpright_02": {"StickL", "StickR"}, "GH_ArcadeUpright_03": {"GunL", "GunR"},
                  "GH_ArcadeUpright_04": {"Trackball", "Spinner"}, "GH_ArcadeUpright_05": {"Stick"},
                  "GH_ArcadeCocktail_01": {"StickL", "StickR"}, "GH_ArcadeRacer_01": {"Wheel", "PedalL", "PedalR", "Shifter"}}
        for model, roles in wanted.items():
            with self.subTest(model=model):
                self.assertLessEqual(roles, parts(model))


# ===== Air hockey =================================================================================================
def puck_hits(solid, path):
    """The puck (84 mm across, 7 mm thick) as its middle and two rings of small spheres."""
    for radius, turns in ((0.0, 1), (0.02, 8), (0.0385, 16)):
        for k in range(turns):
            du, dv = radius * cos(2 * pi * k / turns), radius * sin(2 * pi * k / turns)
            for p in samples([(x + du, y + dv, z) for x, y, z in path]):
                if solid.touching(p, 0.0035 - SLACK):
                    return [tuple(round(v, 3) for v in p)]
    return []


class AirHockeyGoals(unittest.TestCase):
    def test_the_puck_slides_into_each_goal_from_anywhere_before_it_and_can_be_taken_out(self):
        solid = Solid(load("GH_AirHockey_01", without=("Ball", "Puck", "MalletL", "MalletR")), 0.004)
        for side in (-1, 1):
            for y in (-0.3, -0.1, 0.0, 0.1, 0.3):
                path = [(side * x, v, z) for x, v, z in ((0.7, y, 0.8025), (1.0, 0.0, 0.8025), (1.064, 0.0, 0.8025),
                                                         (1.064, 0.0, 0.7445), (1.17, 0.0, 0.7445))]
                with self.subTest(end=side, start=y):
                    self.assertEqual([], puck_hits(solid, path))


# ===== Skee-ball ==================================================================================================
SKEE = 0.0375


def target(u, v, lift=0.0):
    length = (0.6 ** 2 + 0.62 ** 2) ** 0.5
    return (u - 0.07, 0.75 + v * 0.62 / length - lift * 0.6 / length, 0.98 + v * 0.6 / length + lift * 0.62 / length)


class SkeeBallReturns(unittest.TestCase):
    def test_every_ball_thrown_at_the_targets_comes_back_down_the_return(self):
        roller = Roller(Solid(load("GH_SkeeBall_01"), SKEE + 0.001), SKEE, lambda p: p[0] > 0.19 and p[1] < -0.9)
        starts = [target(-0.2 + 0.05 * i, 0.02 + 0.055 * j, SKEE + 0.004) for i in range(9) for j in range(14)]
        starts += [(-0.3 + 0.06 * i, 0.69 + 0.012 * j, 1.1) for i in range(10) for j in range(3)]      # dropped at the board's foot
        tried, stuck = traps(roller, starts)
        self.assertGreater(tried, 90)
        self.assertEqual([], stuck[:6], f"{len(stuck)} places hold a ball (start, rest)")


if __name__ == "__main__":
    unittest.main()
