"""The right hand of someone who gets up from a bed goes over the thigh and is put down on it flat (gp_lie.py). lie_moves.py carries it there edge down from
the belly while the leg swings under it, and on a long thigh the little finger went in by the knee. Here the palm is turned down before the hand is over the
leg, the fingers are stretched until it is above it, and the wrist is carried as much higher as keeps every finger out. Only the keys FROM to UNTIL of
GetUp change, and only of a person whose fingers go in deeper than MAY."""

import itertools

import numpy as np

import lie_body
import lie_elbow

SIDE, SGN = "r", -1
FROM, UNTIL = 120, 164          # keys between which the hand is taken another way
TURNS = tuple(itertools.product((123, 126, 129, 132), (16, 20, 24)))          # from which it may turn palm down, and in how many
SETTLES = 147                   # from which it comes to what the move has there
OPEN = (-9.0, -5.0, -3.0)       # degrees each segment of a finger points down while it is carried: a little up
MAY = .011                      # metres a finger may be in the leg before anything is done (the tests' limit)
CLEAR = .0015                   # and by which it goes over it, where the move ends no deeper
RAISES = np.arange(0.0, .1601, .004)      # metres the wrist is tried higher
UP, DOWN = range(134, 147, 2), range(138, 153, 2)       # keys by which it may be all the way up, and from which it may come down
HURRY = 9.0                     # how much a short way up or down costs: keys
LOW = .15                       # how much a metre higher costs, against a metre a fingertip's speed changes by in a key
STARTS = 5                      # keys at the beginning in which it may be as deep as it was
TIPS = [f"{digit}_03_{SIDE}" for digit in ("index", "middle", "pinky")]


def _ease(u):
    u = np.clip(u, 0.0, 1.0)
    return u * u * u * (u * (6 * u - 15) + 10)


def _hump(k, up, down, start=FROM):
    """0 to 1 and back between `start` and UNTIL, all the way from `up` to `down`."""
    return float(_ease((k - start) / (up - start)) * (1 - _ease((k - down) / (UNTIL - down))))


def _distance(points, triangles):
    """How far each point is from the nearest of the triangles."""
    a, b, c = (triangles[None, :, i] for i in range(3))
    p = points[:, None]
    normal = np.cross(b - a, c - a)
    normal = normal / np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-12)
    off = ((p - a) * normal).sum(axis=-1)
    foot, over, best = p - off[..., None] * normal, np.ones(off.shape, bool), np.full(off.shape, np.inf)
    for start, end in ((a, b), (b, c), (c, a)):
        side = end - start
        over &= (np.cross(side, foot - start) * normal).sum(axis=-1) >= 0
        along = np.clip(((p - start) * side).sum(axis=-1) / np.maximum((side * side).sum(axis=-1), 1e-12), 0, 1)
        best = np.minimum(best, np.linalg.norm(p - start - side * along[..., None], axis=-1))
    return np.where(over, np.abs(off), best).min(axis=1)


class Carried:
    """The right hand of one person over the right leg, knee and calf too."""

    def __init__(self, body, poses):
        self.body, self.poses = body, poses
        own = body.of(f"thigh_{SIDE}", f"calf_{SIDE}") & ~body.loose
        more = own | (body.of("pelvis", f"foot_{SIDE}") & ~body.loose)
        self.leg = body.faces[(body.mesh_faces == 0) & more[body.faces].all(axis=1) & own[body.faces].any(axis=1)]
        self.hand = np.flatnonzero((body.mesh == 0) & body.of(f"hand_{SIDE}", *lie_body.digit_bones(SIDE)))
        last = body.pose(*poses[-1])
        self.rest, self.bent = body.turn_of(last, f"hand_{SIDE}"), poses[-1][0][f"hand_{SIDE}"]
        self.open = {bone: turn for digit in lie_body.DIGITS[1:] for bone, turn in lie_body.finger_turns(digit, SGN, OPEN).items()}

    def deep(self, pose):
        """How deep the hand is in the leg."""
        points = self.body.skin(self.body.pose(*pose))
        hand, leg = points[self.hand], points[self.leg]
        hand = hand[((hand > leg.min(axis=(0, 1))) & (hand < leg.max(axis=(0, 1)))).all(axis=1)]
        hand = hand[lie_body.wound(hand, leg) > .5] if len(hand) else hand
        return float(_distance(hand, leg).max()) if len(hand) else 0.0

    def turned(self, k, start, takes):
        """The pose of a key with the palm turned down and the fingers stretched; the forearm rolls with it, so that the wrist is not wrung."""
        turns, hips, slides = self.poses[k]
        body, share = self.body, _hump(k, start + takes, max(SETTLES, start + takes), start)
        posed = body.pose(turns, hips, slides)
        fore, hand = (body.turn_of(posed, f"{bone}_{SIDE}") for bone in ("lowerarm", "hand"))
        line = lie_body.unit(body.head_of(posed, f"hand_{SIDE}") - body.head_of(posed, f"lowerarm_{SIDE}"))
        new = lie_body.mix(hand, self.rest, share)
        rolled = lie_body.about(line, new @ lie_body.mix(turns[f"hand_{SIDE}"], self.bent, share).T @ fore.T) @ fore
        carrier = body.turn_of(posed, f"upperarm_{SIDE}")
        digits = {bone: lie_body.mix(turns[bone], turn, share) for bone, turn in self.open.items()}
        return {**turns, **digits, f"lowerarm_{SIDE}": carrier.T @ rolled, f"hand_{SIDE}": rolled.T @ new}, hips, slides

    def raised(self, pose, by):
        return lie_elbow.moved(self.body, pose, np.array((0.0, 0.0, by)), SIDE)

    def jerk(self, poses):
        """The most that the way a fingertip goes changes by from one key to the next."""
        ends = np.array([self.body.pose(*pose).heads[[self.body.number[tip] for tip in TIPS]] for pose in poses])
        return float(np.linalg.norm(np.diff(ends, 2, axis=0), axis=2).max())

    def needed(self, pose, may):
        """The least the wrist has to be higher for the hand to be clear of the leg."""
        return next((by for by in RAISES if self.deep(self.raised(pose, by)) <= may), RAISES[-1])


def over_thigh(body, poses):
    """(the poses of GetUp with the right hand carried over the thigh, how many metres higher it goes at the most); as they are where no finger goes in."""
    arm = Carried(body, poses)
    was = [arm.deep(pose) for pose in poses[:UNTIL]]
    if max(was[FROM:]) <= MAY:
        return poses, 0.0
    may = {k: max(CLEAR, was[k] + .0005 if k < FROM + STARTS else 0.0) for k in range(FROM + 1, UNTIL)}
    return min((_way(arm, may, *turn) for turn in TURNS), key=lambda way: arm.jerk(way[0]) + LOW * way[1])


def _way(arm, may, start, takes):
    """The same for a palm turned down from one key on: the lowest and least hurried way that keeps it out of the leg."""
    turned = {k: arm.turned(k, start, takes) for k in may}
    need = {k: arm.needed(pose, may[k]) for k, pose in turned.items()}
    ways = []
    for up, down in itertools.product(UP, DOWN):
        if up <= down:
            most = max(need[k] / max(_hump(k, up, down), 1e-3) for k in may)
            ways.append((most * (1 + HURRY / (up - FROM) + HURRY / (UNTIL - down)), most, up, down))
    _cost, most, up, down = min(ways)
    return [arm.raised(turned[k], most * _hump(k, up, down)) if k in turned else pose for k, pose in enumerate(arm.poses)], most
