"""A farm animal's skeleton and skin as plain numbers (numpy only, no Blender), for working out how it lies down and gets up (farm_rest_moves.py).

Every bone's turn is a 3 x 3 matrix from rest, about the armature's axes; every place is in the armature's units (metres on these five). The model faces
-Y, +X is its left, Z is up. A leg is named by its foot: "LF", "RF", "LH", "RH"."""

import math

import numpy as np

FRONT, HIND = ("LF", "RF"), ("LH", "RH")
FEET = FRONT + HIND
CHAINS = {foot: (f"{end}Upper_{foot[0]}", *((f"HindShin_{foot[0]}",) if end == "Hind" else ()), f"{end}Lower_{foot[0]}", f"{end}Foot_{foot[0]}")
          for foot, end in (("LF", "Front"), ("RF", "Front"), ("LH", "Hind"), ("RH", "Hind"))}
AHEAD, UP = np.array((0.0, -1.0, 0.0)), np.array((0.0, 0.0, 1.0))


# ===== turns ======================================================================================================

def unit(v):
    return v / max(1e-12, float(np.linalg.norm(v)))


def about(axis, angle):
    """The turn of `angle` radians about an axis (Rodrigues)."""
    x, y, z = unit(np.asarray(axis, float))
    k = np.array(((0.0, -z, y), (z, 0.0, -x), (-y, x, 0.0)))
    return np.eye(3) + math.sin(angle) * k + (1.0 - math.cos(angle)) * k @ k


def pitch(degrees):
    """A turn about +X: positive lowers the front."""
    return about((1.0, 0.0, 0.0), math.radians(degrees))


def to_matrix(q):
    w, x, y, z = np.asarray(q, float) / np.linalg.norm(q)
    return np.array(((1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)),
                     (2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)),
                     (2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y))))


def axis_angle(turn):
    """The axis times the angle (radians, up to pi) of a turn."""
    angle = math.acos(max(-1.0, min(1.0, (float(np.trace(turn)) - 1.0) / 2.0)))
    if angle < 1e-7:
        return np.zeros(3)
    axis = np.array((turn[2, 1] - turn[1, 2], turn[0, 2] - turn[2, 0], turn[1, 0] - turn[0, 1]))
    if np.linalg.norm(axis) < 1e-6:                              # half a turn: the axis is the column that stays
        square = (turn + np.eye(3)) / 2.0
        axis = square[:, int(np.argmax(np.diag(square)))]
    return unit(axis) * angle


def part_way(one, two, share):
    """The turn `share` of the way from one turn to another, the short way round."""
    step = axis_angle(two @ one.T)
    angle = float(np.linalg.norm(step))
    return one if angle < 1e-9 else about(step, angle * share) @ one


def frame(line, side):
    """The axes of a bone that lies along `line` in a leg that bends towards `side`."""
    x = unit(line)
    z = unit(side - x * float(side @ x))
    return np.stack((x, np.cross(z, x), z), axis=1)


def joint(top, end, upper, lower, pole):
    """The middle joint of two bones from `top` to `end`, bent towards `pole`; out of reach, on the straight line."""
    line = end - top
    d = min(max(float(np.linalg.norm(line)), abs(upper - lower) * 1.0001), (upper + lower) * 0.99999)
    line = unit(line)
    along = (upper * upper - lower * lower + d * d) / (2.0 * d)
    out = unit(pole - line * float(pole @ line))
    return top + line * along + out * math.sqrt(max(0.0, upper * upper - along * along))


# ===== the body ===================================================================================================

class Body:
    """Bones (names, parents, heads at rest) and the skin's points with what holds them."""

    def __init__(self, names, parents, heads, co, index, weight):
        self.names, self.parents = list(names), list(parents)
        self.number = {name: i for i, name in enumerate(self.names)}
        self.heads, self.co = np.asarray(heads, float), np.asarray(co, float)
        self.index, self.weight = np.asarray(index), np.asarray(weight, float)
        self.lead = np.array([self.names[i] for i in self.index[np.arange(len(self.co)), self.weight.argmax(axis=1)]])
        self.order = sorted(range(len(self.names)), key=self._depth)
        self.bones = {foot: self._lengths(foot) for foot in FEET}
        self.soles = {foot: self.co[self.held_by(CHAINS[foot][-1])] - self.head(CHAINS[foot][-1]) for foot in FEET}

    def _depth(self, i):
        return 0 if self.parents[i] < 0 else 1 + self._depth(self.parents[i])

    def _lengths(self, foot):
        heads = [self.head(name) for name in CHAINS[foot]]
        return [float(np.linalg.norm(b - a)) for a, b in zip(heads, heads[1:])]

    def head(self, name):
        return self.heads[self.number[name]]

    def held_by(self, *prefixes):
        """The points whose heaviest bone starts with one of the prefixes."""
        return np.flatnonzero([bone.startswith(prefixes) for bone in self.lead])

    def lowest(self, foot, turn):
        """How far under its joint a hoof turned like this reaches."""
        return -float((self.soles[foot] @ turn.T)[:, 2].min())


class Pose:
    """A body posed: every bone's turn and where its head is."""

    def __init__(self, body, turns, root, shifts=None):
        self.body, self.turns, self.root, self.shifts = body, turns, np.asarray(root, float), dict(shifts or {})
        self.places = np.array(body.heads)
        self.place()

    def place(self):
        """Put every bone's head where its parent takes it (and `shifts` moves it)."""
        body = self.body
        for i in body.order:
            above, name = body.parents[i], body.names[i]
            if name == "Hips":
                self.places[i] = self.root
            elif above >= 0:
                self.places[i] = self.places[above] + self.turns[above] @ (body.heads[i] - body.heads[above])
            if name in self.shifts:
                self.places[i] = self.places[i] + self.shifts[name]

    def at(self, name):
        return self.places[self.body.number[name]]

    def turn(self, name):
        return self.turns[self.body.number[name]]

    def set(self, name, turn):
        self.turns[self.body.number[name]] = turn

    def points(self, which=None):
        """Where the skin's points (or some of them) are."""
        body = self.body
        which = slice(None) if which is None else which
        index, weight, co = body.index[which], body.weight[which], body.co[which]
        local = np.einsum("nkij,nkj->nki", self.turns[index], co[:, None, :] - body.heads[index]) + self.places[index]
        return np.einsum("nki,nk->ni", local, weight)
