"""A cat's skeleton and skin as plain numbers (numpy only, no Blender), for working out how it lies down and gets up (cat_rest_moves.py).

Every bone's turn is a 3 x 3 matrix from rest, about the armature's axes; every place is in the armature's units (metres). The model faces -Y, +X is its
left, Z is up. A leg is named by its foot: "LF", "RF", "LH", "RH"."""

import math

import numpy as np

FRONT, HIND = ("LF", "RF"), ("LH", "RH")
FEET = FRONT + HIND
CHAINS = {foot: tuple(f"{end}{piece}_{foot[0]}" for piece in ("Upper", "Lower", "Foot"))
          for foot, end in (("LF", "Front"), ("RF", "Front"), ("LH", "Hind"), ("RH", "Hind"))}
TRUNK, NECK, TAIL = ("Hips", "Spine", "Chest"), ("Neck1", "Neck2", "Head"), ("Tail1", "Tail2", "Tail3")
AHEAD, UP = np.array((0.0, -1.0, 0.0)), np.array((0.0, 0.0, 1.0))


# ===== turns ======================================================================================================

def unit(v):
    return v / max(1e-12, float(np.linalg.norm(v)))


def about(axis, angle):
    """The turn of `angle` radians about an axis (Rodrigues)."""
    x, y, z = unit(np.asarray(axis, float))
    k = np.array(((0.0, -z, y), (z, 0.0, -x), (-y, x, 0.0)))
    return np.eye(3) + math.sin(angle) * k + (1.0 - math.cos(angle)) * k @ k


def turned(heading, pitch, roll):
    """A roll about the body's length, then a pitch (positive lowers the front), then a heading (positive turns the nose to the cat's left); degrees."""
    return about(UP, math.radians(heading)) @ about((1.0, 0.0, 0.0), math.radians(pitch)) @ about((0.0, 1.0, 0.0), math.radians(roll))


def angles(turn):
    """(heading, pitch, roll) of a turn: the reverse of turned()."""
    pitch = math.asin(max(-1.0, min(1.0, float(turn[2, 1]))))
    return tuple(math.degrees(a) for a in (math.atan2(-turn[0, 1], turn[1, 1]), pitch, math.atan2(-turn[2, 0], turn[2, 2])))


def way(heading, elevation):
    """A unit vector: heading 0 is forward, 90 the cat's left, 180 back."""
    h, e = math.radians(heading), math.radians(elevation)
    return np.array((math.cos(e) * math.sin(h), -math.cos(e) * math.cos(h), math.sin(e)))


def part_way(one, two, share):
    """The turn `share` of the way from one turn to another, the short way round."""
    step = two @ one.T
    angle = math.acos(max(-1.0, min(1.0, (float(np.trace(step)) - 1.0) / 2.0)))
    if angle < 1e-6 or share == 0.0:
        return one
    axis = np.array((step[2, 1] - step[1, 2], step[0, 2] - step[2, 0], step[1, 0] - step[0, 1]))
    if np.linalg.norm(axis) < 1e-5:                              # half a turn: the axis is the column that stays
        square = (step + np.eye(3)) / 2.0
        axis = square[:, int(np.argmax(np.diag(square)))]
    return about(axis, angle * share) @ one


def swing(one, two):
    """The least turn that takes one direction to another."""
    one, two = unit(one), unit(two)
    axis = np.cross(one, two)
    size = float(np.linalg.norm(axis))
    return np.eye(3) if size < 1e-9 else about(axis, math.atan2(size, float(one @ two)))


def frame(line, side):
    """The axes of a bone that lies along `line` in a plane whose normal is `side`."""
    x = unit(line)
    z = unit(side - x * float(side @ x))
    return np.stack((x, np.cross(z, x), z), axis=1)


def across(line, v):
    """The unit part of v square to a line."""
    line = unit(line)
    return unit(v - line * float(v @ line))


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * x * (10.0 - 15.0 * x + 6.0 * x * x)


# ===== the body ===================================================================================================

class Body:
    """Bones (names, parents, heads at rest) and the skin's points with what holds them."""

    def __init__(self, names, parents, heads, co, index, weight):
        self.names, self.parents = [str(n) for n in names], [int(p) for p in parents]
        self.number = {name: i for i, name in enumerate(self.names)}
        self.heads, self.co = np.asarray(heads, float), np.asarray(co, float)
        self.index, self.weight = np.asarray(index), np.asarray(weight, float)
        self.lead = np.array(self.names)[self.index[np.arange(len(self.co)), self.weight.argmax(axis=1)]]
        self.order = sorted(range(len(self.names)), key=self._depth)
        self.offset = np.array([self.heads[i] - self.heads[p] if p >= 0 else self.heads[i] for i, p in enumerate(self.parents)])
        self.leg = float(self.head(CHAINS["LF"][0])[2])           # its size: the height of the shoulder
        self.soles = {foot: self.co[self.held_by(CHAINS[foot][-1])] - self.head(CHAINS[foot][-1]) for foot in FEET}

    def _depth(self, i):
        return 0 if self.parents[i] < 0 else 1 + self._depth(self.parents[i])

    def head(self, name):
        return self.heads[self.number[name]]

    def held_by(self, *names):
        """The points whose heaviest bone is one of these."""
        return np.flatnonzero(np.isin(self.lead, names))

    def borne_by(self, *names):
        """The points that these bones hold at least half of between them."""
        share = np.where(np.isin(np.array(self.names)[self.index], names), self.weight, 0.0).sum(axis=1)
        return np.flatnonzero(share >= 0.5 * self.weight.sum(axis=1))

    def low(self, foot, turn):
        """How far under its joint a paw turned like this reaches."""
        return -float((self.soles[foot] @ turn.T)[:, 2].min())


class Pose:
    """A body posed: every bone's turn, where its head is, and how far that is (in its parent's axes) from where the parent holds it at rest."""

    def __init__(self, body, turns, shifts):
        self.body, self.turns, self.shifts = body, np.array(turns, float), np.array(shifts, float)
        self.places = np.array(body.heads)
        self.place()

    @classmethod
    def of(cls, body, turns, places):
        """From the bones' turns and places."""
        turns, places = np.asarray(turns, float), np.asarray(places, float)
        shifts = np.zeros_like(places)
        for i, p in enumerate(body.parents):
            shifts[i] = (turns[p].T @ (places[i] - places[p]) if p >= 0 else places[i]) - body.offset[i]
        return cls(body, turns, shifts)

    def copy(self):
        return Pose(self.body, self.turns, self.shifts)

    def moved(self, by):
        """The whole body somewhere else on the floor."""
        out = self.copy()
        out.shifts[self.body.number["Hips"]] += by
        out.place()
        return out

    def place(self):
        body = self.body
        for i in body.order:
            p = body.parents[i]
            held = body.offset[i] + self.shifts[i]
            self.places[i] = self.places[p] + self.turns[p] @ held if p >= 0 else held

    def at(self, name):
        return self.places[self.body.number[name]]

    def turn(self, name):
        return self.turns[self.body.number[name]]

    def shift(self, name):
        return self.shifts[self.body.number[name]]

    def set(self, name, turn):
        self.turns[self.body.number[name]] = turn

    def put(self, name, at):
        """Set a bone's head down at a place."""
        i = self.body.number[name]
        p = self.body.parents[i]
        self.shifts[i] = self.turns[p].T @ (at - self.places[p]) - self.body.offset[i]
        self.place()

    def points(self, which=None):
        """Where the skin's points (or some of them) are."""
        body = self.body
        which = slice(None) if which is None else which
        index = body.index[which]
        local = np.einsum("nkij,nkj->nki", self.turns[index], body.co[which][:, None, :] - body.heads[index]) + self.places[index]
        return np.einsum("nki,nk->ni", local, body.weight[which])
