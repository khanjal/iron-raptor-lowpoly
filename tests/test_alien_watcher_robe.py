"""A Watcher's legs stay inside its robe: no leg vertex outside the cloth above the hem, at every second key of every clip."""
import math
import unittest

from tests import alienlimbs, glbrig, inworkers

ROBE = ("Body", "Skirt", "Hem", "Train")        # the bones a robe's cloth goes by
LEGS = ("Thigh_", "Shin_")                        # the feet are meant to show under the hem
HIP = 0.9                                       # metres: above this the legs are inside the body of the robe
CHUNK = 20                                      # keys a worker is given at a time
SECTORS = 24                                    # the hem's height is taken in slices round the robe, and the two beside
LAYER = 0.05                                    # metres: the cloth is sorted into layers this high
THROUGH = 0.05                                  # metres over the hem before a point counts: lower is the ankle of a lifted foot


def robe_and_legs(model):
    robe, legs = [], []
    for part in model.parts:
        name = model.names[part.bone]
        if part.soft or name.startswith(ROBE):
            robe.append(part)
        elif name.startswith(LEGS):
            legs.append(part)
    return robe, legs


class Robe:
    """The robe of one pose, its cloth sorted by height so that each point of a leg is held against little of it."""

    def __init__(self, parts, pose):
        self.points, self.layers, self.middles, self.slices = [], {}, {}, {}
        for part in parts:
            placed = [glbrig.skinned(pose, shares, p) for shares, p in zip(part.shares, part.points)]
            self.points.extend(placed)
            for face in part.faces:
                t = [placed[v] for v in face]
                low, high = min(p[1] for p in t), max(p[1] for p in t)
                for n in range(int(low / LAYER), int(high / LAYER) + 1):
                    self.layers.setdefault(n, []).append((low, high, t))

    def middle(self, height):
        """(x, z) of the middle of the robe about this height and, to each of SECTORS sides, how low its cloth hangs; None below it all."""
        n = int(height / LAYER)
        if n not in self.middles:
            level = [q for q in self.points if abs(q[1] - (n + 0.5) * LAYER) < 3 * LAYER]
            if not level:
                self.middles[n] = None
            else:
                x, z = sum(q[0] for q in level) / len(level), sum(q[2] for q in level) / len(level)
                low = [math.inf] * SECTORS
                for q in self.points:
                    k = math.floor(math.atan2(q[0] - x, q[2] - z) / math.tau * SECTORS) % SECTORS
                    low[k] = min(low[k], q[1])
                self.middles[n] = x, z, low
        return self.middles[n]

    def towards(self, n, x, z):
        """The cloth of layer n sorted by the side of the middle (x, z) it is on, so that a ray is held against that side only."""
        if n not in self.slices:
            sides = [[] for _ in range(SECTORS)]
            for found in self.layers.get(n, ()):
                for k in _covered(found[2], x, z):
                    sides[k].append(found)
            self.slices[n] = sides
        return self.slices[n]

    def bare(self, p):
        """Whether p is above the hem with no cloth beyond it, going out from the middle of the robe."""
        found = self.middle(p[1])
        if found is None:
            return False
        x, z, low = found
        way = (p[0] - x, 0.0, p[2] - z)
        k = math.floor(math.atan2(way[0], way[2]) / math.tau * SECTORS) % SECTORS
        if p[1] < min(low[(k + step) % SECTORS] for step in (-1, 0, 1)) + THROUGH:
            return False
        for bottom, top, t in self.towards(int(p[1] / LAYER), x, z)[k]:
            if bottom <= p[1] <= top:
                out = glbrig.hit((x, p[1], z), way, t)
                if out is not None and out >= 1.0:
                    return False
        return True


def _covered(t, x, z):
    """The sectors round (x, z) that the triangle t is seen in from there: all of them when it goes round that point."""
    turns = sorted(math.atan2(q[0] - x, q[2] - z) / math.tau % 1.0 for q in t)
    gap, start = max((turns[(i + 1) % 3] - turns[i] + (1.0 if i == 2 else 0.0), turns[(i + 1) % 3]) for i in range(3))
    if gap <= 0.5:
        return range(SECTORS)
    first, last = math.floor(start * SECTORS), math.floor((start + 1.0 - gap) * SECTORS)
    return [k % SECTORS for k in range(first, last + 1)]


def _along(part, placed):
    """The corners of a leg and points a tenth of the way apart along its edges: a long shank has corners only at its ends."""
    yield from placed
    for a, b in part.edges:
        for k in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9):
            yield tuple(x + (y - x) * k for x, y in zip(placed[a], placed[b]))


def outside(model, pose):
    """The leg points above the hem that are not within the robe."""
    robe, legs = robe_and_legs(model)
    cloth, found = Robe(robe, pose), []
    for part in legs:
        for p in _along(part, [glbrig.skinned(pose, shares, rest) for shares, rest in zip(part.shares, part.points)]):
            if p[1] < HIP and cloth.bare(p):
                found.append(tuple(round(c, 3) for c in p))
    return found


def _shown(job):
    """A worker's job: {key: leg points outside the robe} of every second key of a run of a clip."""
    aid, clip, (first, end) = job
    model = alienlimbs.load(aid)
    return {k: found for k in range(first, end, 2) if (found := outside(model, model.pose(clip, k)))}


class WatcherRobe(unittest.TestCase):
    race = "Watcher"

    @classmethod
    def setUpClass(cls):
        cls.models = {aid: alienlimbs.load(aid) for aid in alienlimbs.aliens(cls.race)}

    def test_no_leg_shows_outside_the_robe(self):
        jobs = [(aid, clip, span) for aid, model in self.models.items() for clip in model.clips
                for span in inworkers.spans(model.keys(clip), 2, CHUNK)]
        shown = {}
        for (aid, clip, _), part in zip(jobs, inworkers.each(_shown, jobs)):
            shown.setdefault((aid, clip), {}).update(part)
        for (aid, clip), bare in shown.items():
            with self.subTest(aid, clip=clip):
                self.assertEqual(len(bare), 0, f"keys {sorted(bare)[:6]}: {next(iter(bare.values()), [])[:3]}")
