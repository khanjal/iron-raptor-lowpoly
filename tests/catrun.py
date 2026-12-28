"""Measurements of the cats' Run on the exported GLBs, for tests/test_cat_run.py: which paws are down at each key and how they go,
what is inside what, how evenly every point moves. Works on any row of poses, so a test can hand it a broken one. glTF axes: +y up, +z the cat's front.
Standard library only."""

import math
import statistics

import catrest
import glbrig
from catrest import FRONT, HIND, LEGS, TAIL, Solid, box, crossed, deepest, meet

RATE = 60                       # keys a second in the GLB
CONTACT = 0.002                 # metres: a paw whose lowest point is nearer the floor than this is down
CAP = 0.93                      # of a leg's height: what is above it is the end in the shoulder or the hip
CORE = (*catrest.TRUNK, "Neck1", "Neck2", "Head")
ROOT = 0.02                     # metres (grown): what of the tail is nearer its first joint than this is its root, which is in the rump


def back_step(before, after, which):
    """How far each of these points went (sideways, up, back) between two keys."""
    return [(after[i][0] - before[i][0], after[i][1] - before[i][1], before[i][2] - after[i][2]) for i in which]


def runs(down):
    """The rows of neighbouring keys in a loop at which `down` is true."""
    count = len(down)
    if all(down):
        return [list(range(count))]
    out = []
    for start in range(count):
        if down[start] and not down[start - 1]:
            out.append([(start + i) % count for i in range(next(i for i in range(1, count + 1) if not down[(start + i) % count]))])
    return out


class Stride:
    """One loop of a gait. poses: the joints' matrices at every key, the last one that of the first again."""

    def __init__(self, cat, poses, halves=()):
        """halves: the poses halfway from each key to the next, as a player shows them (every joint turned half the way)."""
        self.cat, self.poses = cat, poses
        self.halfway = [cat.skin.place(pose) for pose in halves]
        self.points = [cat.skin.place(pose) for pose in poses]
        self.count = len(poses) - 1
        self.paws = {foot: cat.led[LEGS[foot][2]] for foot in LEGS}
        self.feet = {foot: self._faces(foot) for foot in LEGS}
        self.caps = {foot: self._cap(foot) for foot in LEGS}
        trunk = Solid(cat.idle, cat.trunk)
        self.root = [i for bone in ("Neck1", "Neck2") for i in cat.led[bone] if trunk.holds(cat.idle[i])]        # the foot of the neck lies in the breast
        self.low = {foot: [min(self.points[k][i][1] for i in paw) for k in range(self.count)] for foot, paw in self.paws.items()}

    @classmethod
    def of(cls, cat, clip):
        keys = cat.model.model.keys(clip)
        return cls(cat, [cat.pose(clip, key) for key in range(keys)], [cat.pose(clip, key + 0.5) for key in range(keys - 1)])

    def _cap(self, foot):
        """The very end of a leg, which turns in the shoulder or the hip."""
        top = max(self.cat.idle[i][1] for i in self.cat.whole[foot][0])
        return [i for i in self.cat.whole[foot][0] if self.cat.idle[i][1] > CAP * top]

    def _faces(self, foot):
        """The triangles of a leg below its wrist or hock."""
        mine = {i for bone in LEGS[foot][1:] for i in self.cat.led[bone]} if foot in FRONT else set(self.paws[foot])
        return [face for face in self.cat.model.faces if mine.issuperset(face)]

    # ----- the paws -----------------------------------------------------------------------------------------------

    def landings(self, foot):
        """The rows of keys a paw is down."""
        return runs([low < CONTACT for low in self.low[foot]])

    def flights(self):
        """The rows of keys at which no paw is down."""
        return runs([all(self.low[foot][k] >= CONTACT for foot in LEGS) for k in range(self.count)])

    def steps(self, foot):
        """(key, how far each point of the sole goes) for every key at which the paw is down and still is at the next."""
        for row in self.landings(foot):
            for a, b in zip(row, row[1:]):
                yield a, back_step(self.points[a], self.points[b], self.cat.soles[foot])

    def speed(self):
        """Metres a second over the ground: the middle one of all the steps back of the soles that are down (in a walk a paw also skims the floor as it swings)."""
        return statistics.median(step[2] for foot in LEGS for _, steps in self.steps(foot) for step in steps) * RATE

    def drift(self, pace):
        """{foot: (the most a point of the sole misses the ground's way in one step along, as a share of it; the most sideways over a landing, metres; the
        most any point of the sole is off its height at rest, metres)}."""
        out = {}
        for foot, sole in ((foot, self.cat.soles[foot]) for foot in LEGS):
            along = max(abs(step[2] * RATE / pace - 1.0) for _, steps in self.steps(foot) for step in steps)
            rows = self.landings(foot)
            side = max(max(self.points[k][i][0] for k in row) - min(self.points[k][i][0] for k in row) for row in rows for i in sole)
            height = max(abs(self.points[k][i][1] - self.cat.idle[i][1]) for row in rows for k in row for i in sole)
            out[foot] = (along, side, height)
        return out

    def between(self, pace):
        """The same halfway between the keys at which a paw stays down: (how far a point of the sole misses the ground's way in half a step, as a share of it;
        how far it is off its height at rest, metres; how far the lowest point of the cat is under the floor at any half key, metres)."""
        along = height = 0.0
        for foot in LEGS:
            sole = self.cat.soles[foot]
            for a, _ in self.steps(foot):
                half = self.halfway[a]
                ways = [step[2] for one, two in ((self.points[a], half), (half, self.points[a + 1])) for step in back_step(one, two, sole)]
                along = max(along, max(abs(way * 2 * RATE / pace - 1.0) for way in ways))
                height = max(height, max(abs(half[i][1] - self.cat.idle[i][1]) for i in sole))
        return along, height, max((-min(p[1] for p in points) for points in self.halfway), default=0.0)

    def under(self):
        """How far the lowest point of the cat is under the floor."""
        return max(-min(p[1] for p in points) for points in self.points)

    # ----- evenness -----------------------------------------------------------------------------------------------

    def gap(self):
        """How far any point is, at the last key, from where it was at the first."""
        return max(math.dist(a, b) for a, b in zip(self.points[0], self.points[-1]))

    def jump(self, bones):
        """The most the step of any point of these bones changes from one key to the next, over the seam of the loop too."""
        which = [i for bone in bones for i in self.cat.led.get(bone, ())]
        rows = ((self.points[(k - 1) % self.count], self.points[k], self.points[(k + 1) % self.count]) for k in range(self.count))
        return max(math.dist([a + c for a, c in zip(one[i], three[i])], [2 * b for b in two[i]]) for one, two, three in rows for i in which)

    def twitch(self):
        """The most a point of a paw is, at one key, off the smooth curve through the two keys before and the two after it."""
        worst = 0.0
        for k in range(self.count):
            far, near, after, last = (self.points[(k + d) % self.count] for d in (-2, -1, 1, 2))
            for i in (i for paw in self.paws.values() for i in paw):
                curve = [(4 * (b + c) - a - d) / 6 for a, b, c, d in zip(far[i], near[i], after[i], last[i])]
                worst = max(worst, math.dist(self.points[k][i], curve))
        return worst

    def order(self):
        """The paws in the order they land, from the left hind one on; those that never land are left out."""
        first = {foot: self.landings(foot)[0][0] for foot in LEGS if self.landings(foot)}
        return tuple(sorted(first, key=lambda foot: (first[foot] - first.get("LH", 0)) % self.count))

    def level(self):
        """How far (degrees) the head tips up or down over the stride, and how far (metres) it goes up and down."""
        head = self.cat.model.model.names.index("Head")
        at = (*self.cat.model.at("Head"), 1.0)
        tips = [math.degrees(math.asin(max(-1.0, min(1.0, pose[head][1][2])))) for pose in self.poses]
        heights = [sum(m * c for m, c in zip(pose[head][1], at)) for pose in self.poses]
        return max(tips) - min(tips), max(heights) - min(heights)

    def face(self, other):
        """How far any point of the lids or the head is, seen from the head, from where another stride has it."""
        names = self.cat.model.model.names
        which = [i for bone in ("Head", "eyelid_l", "eyelid_r") for i in self.cat.led[bone] if len(self.cat.model.held[i]) == 1]

        def seen(stride, key):
            turn = stride.poses[key][names.index("Head")]
            return [[sum(turn[r][c] * (stride.points[key][i][r] - turn[r][3]) for r in range(3)) for c in range(3)] for i in which]

        still = seen(other, 0)
        return max(math.dist(a, b) for key in range(self.count) for a, b in zip(seen(self, key), still))

    def _out(self, points, i):
        """How far a point is from the skin of the trunk."""
        return catrest.to_skin(points[i], [[points[k] for k in face] for face in self.cat.trunk])

    # ----- what is inside what ------------------------------------------------------------------------------------

    def insides(self):
        """{what: (the worst value, its key)}: metres, percent of the points of a leg, or the number of edges that go through a skin."""
        worst = catrest.Worst()
        for key in range(self.count):
            self._at(self.points[key], self.poses[key], worst, key)
        return worst.found

    def tops(self):
        """The same for the tops of the legs alone."""
        worst = catrest.Worst()
        for key in range(self.count):
            self._tops(self.points[key], Solid(self.points[key], self.cat.trunk), worst, key)
        return {what: value for what, (value, _key) in worst.found.items()}

    def _tops(self, points, trunk, worst, key):
        """How far the upper part of each leg, and the very end that turns in the shoulder or the hip, stand out of the trunk."""
        for foot in LEGS:
            end = "foreleg" if foot in FRONT else "hind leg"
            worst.note(f"top of a {end} out of the body", self.cat.shoulder_out(points, foot, trunk), key)
            worst.note(f"end of a {end} out of the body", max((self._out(points, i) for i in self.caps[foot] if not trunk.holds(points[i])), default=0.0), key)

    def _at(self, points, matrices, worst, key):
        cat = self.cat
        trunk, head = Solid(points, cat.trunk), Solid(points, cat.head)

        def share(which, solid):
            return 100.0 * sum(solid.holds(points[i]) for i in which) / len(which)

        self._tops(points, trunk, worst, key)
        for foot in LEGS:
            end = "foreleg" if foot in FRONT else "hind leg"
            worst.note(f"joint of a {end} out of the body", cat.joint_out(points, matrices, foot, trunk), key)
            worst.note(f"{end} in the trunk", share(cat.legs[foot], trunk), key)
            worst.note("paw in the trunk", share(self.paws[foot], trunk), key)
            worst.note("leg in the head", share(cat.legs[foot], head), key)
        for feet, name in ((FRONT, "forelegs"), (HIND, "hind legs")):
            for one, other in (feet, feet[::-1]):
                worst.note(f"{name} in each other", deepest(points, cat.whole[one][0], cat.whole[other][1]), key)
        for fore in FRONT:
            for hind in HIND:
                pairs = [(a, b) for a in cat.pieces[fore] for b in cat.pieces[hind] if meet(box(points, a[0]), box(points, b[0]))]
                deep = max((deepest(points, inner[0], outer[1]) for pair in pairs for inner, outer in (pair, pair[::-1])), default=0.0)
                worst.note("a foreleg and a hind leg in each other", deep, key)
                worst.note("a forepaw and a hind paw touch", crossed(points, self.feet[fore], self.feet[hind]) + crossed(points, self.feet[hind], self.feet[fore]), key)
        worst.note("foot of the neck out of the breast", max((self._out(points, i) for i in self.root if not trunk.holds(points[i])), default=0.0), key)
        worst.note("tail in the trunk", share(self.tail(), trunk), key)
        worst.note("tail and a leg touch", sum(crossed(points, self._tail_faces(), faces) for leg in cat.pieces.values() for _, faces in leg), key)

    def tail(self):
        """The points of the tail past its root."""
        root = self.cat.model.at(TAIL[0])
        return [i for bone in TAIL for i in self.cat.led[bone] if math.dist(self.cat.model.points[i], root) > ROOT * self.cat.size + 0.03 * self.cat.size]

    def _tail_faces(self):
        mine = set(self.tail())
        return [face for face in self.cat.model.faces if mine.issuperset(face)]


def about_x(centre, degrees):
    """A turn about the sideways axis through a point, positive the front down."""
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    turn = [[1.0, 0.0, 0.0, 0.0], [0.0, c, -s, 0.0], [0.0, s, c, 0.0]]
    for row in (1, 2):
        turn[row][3] = centre[row] - turn[row][1] * centre[1] - turn[row][2] * centre[2]
    return turn


__all__ = ["CONTACT", "CORE", "RATE", "Stride", "about_x", "glbrig", "runs"]
