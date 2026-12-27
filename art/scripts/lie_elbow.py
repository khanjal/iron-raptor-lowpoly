"""The arm a sleeper leans on while lying down and getting up, its elbow turned clear of the back and of what hangs down it.

lie_moves.py keeps the forearm and the hand out of the body; the upper arm may still go through the ribs behind, and with it through a cape or long hair
that lies there, and no shape of the cloth can go round an arm that is inside the back. The hand stays where it is planted and the shoulder where it is:
the elbow is swung about the line between them, by as little as clears the back, smoothly from key to key and not at all at a move's two ends.

Works on lie_body's plain numbers, in metres."""

import numpy as np

import lie_body
import lie_fit
from lie_body import DRAWN, LYING

ANGLES = np.radians(np.arange(-60.0, 91.0, 7.5))
STEP = 2                        # every so many keys are looked at
STILL = 9                       # keys at each end that stay as they are
ROOT = .09                      # metres of the upper arm from the shoulder joint that are in the body on anyone
FAST = .05                      # metres the elbow may go from one key looked at to the next at little cost
EVEN = 3.0                      # keys the swing is evened out over


def about(axis, angle):
    x, y, z = axis
    cross = np.array(((0, -z, y), (z, 0, -x), (-y, x, 0)))
    return np.eye(3) + np.sin(angle) * cross + (1 - np.cos(angle)) * cross @ cross


class Leaning:
    """The left arm of one person and what it has to keep out of."""

    def __init__(self, body, surface, edge, seated):
        self.body, self.surface, self.edge = body, surface, edge
        solid = ~body.loose & (body.mesh == 0)
        upper = solid & body.of("upperarm_l")
        far = np.linalg.norm(body.points - body.heads[body.number["upperarm_l"]], axis=1) > ROOT
        self.upper, self.fore = np.flatnonzero(upper & far), np.flatnonzero(solid & body.of("lowerarm_l"))
        self.arm = body.faces[(solid & body.of("upperarm_l", "lowerarm_l"))[body.faces].all(axis=1)]
        self.trunk, self.thigh = body.faces_of(0, "spine", "pelvis"), body.faces_of(0, "thigh_l")
        up = body.upright
        low = up[:, 2] < body.heads[body.number["neck_01"], 2] - .05
        behind = body.loose & low & (up[:, 1] > body.middle_y(np.arange(len(up))))
        faces = body.faces[behind[body.faces].all(axis=1)]
        # the corners of what hangs behind, the middles of its edges and of its faces
        self.hung = np.concatenate([faces, faces[:, [0, 1, 1]], faces[:, [1, 2, 2]], faces[:, [2, 0, 0]]] + [np.repeat(faces[:, :1], 3, axis=1)]) if len(faces) else faces
        self.gives = np.where(body.hair[self.hung[:, 0]], .012 if body.hair[self.hung[:, 0]].all() else .004, .024) if len(faces) else np.zeros(0)      # a cape has more room to go round an arm
        self.room = .010 if len(faces) and not body.hair[faces].any(axis=1).all() else -.002              # over the bed: a cape lies there under the arm
        still = body.skin(body.pose(*seated))
        self.sat = lie_body.inside(still[self.upper], still[self.trunk]).max()                       # a wide body sits with its arms in its sides

    def swung(self, pose, angle):
        """The pose with the elbow turned about the line from the shoulder to the wrist."""
        if abs(angle) < 1e-6:
            return pose
        turns, hips, slides = pose
        body = self.body
        posed = body.pose(turns, hips, slides)
        top, wrist = (body.head_of(posed, f"{name}_l") for name in ("upperarm", "hand"))
        turn = about(lie_body.unit(wrist - top), angle)
        carried = posed.turned[body.parents[body.number["upperarm_l"]]]
        upper, lower = (turn @ body.turn_of(posed, f"{name}_l") for name in ("upperarm", "lowerarm"))
        hand = body.turn_of(posed, "hand_l")
        return {**turns, "upperarm_l": carried.T @ upper, "lowerarm_l": upper.T @ lower, "hand_l": lower.T @ hand}, hips, slides

    def cost(self, pose, angle):
        """(what an angle costs at a key, where the elbow is)."""
        body = self.body
        turns, hips, slides = self.swung(pose, angle)
        lying = sum((slides[name] for name in (LYING, DRAWN) if name in slides), np.zeros(3))
        posed = body.pose(turns, hips, {**{bone: slide for bone, slide in slides.items() if bone != DRAWN}, LYING: lying})
        points = body.skin(posed)
        out = (angle / 1.2) ** 2
        out += (max(0.0, lie_body.inside(points[self.upper], points[self.trunk]).max() - self.sat) / .010) ** 2
        for faces in (self.trunk, self.thigh):
            out += (max(0.0, lie_body.inside(points[self.fore], points[faces]).max() - .004) / .003) ** 2
        if len(self.hung):
            out += (lie_body.inside(points[self.hung].mean(axis=1), points[self.arm]) / self.gives).max() ** 2
        for part in (points[self.upper], points[self.fore]):
            over = part[part[:, 1] > self.edge + .002]
            if len(over):
                out += (max(0.0, self.surface + self.room - over[:, 2].min()) / .003) ** 2
        return out, body.head_of(posed, "lowerarm_l")


def clear(body, poses, surface, edge, seated):
    """The poses of a move (seated: the one of them that is Sit's) with the leaning arm's elbow swung clear of the back; and the most it is swung, in degrees."""
    arm, last = Leaning(body, surface, edge, seated), len(poses) - 1
    keys = [k for k in range(0, last + 1, STEP)]
    looked = [[arm.cost(poses[k], a) if STILL <= k <= last - STILL else ((0.0 if abs(a) < 1e-6 else 1e6), None) for a in ANGLES] for k in keys]
    costs = np.array([[cost for cost, _ in row] for row in looked])
    total, came = costs[0], []
    for i in range(1, len(keys)):
        gone = np.abs(ANGLES[:, None] - ANGLES[None]) * .13                  # about how far off the line an elbow is
        if looked[i][0][1] is not None and looked[i - 1][0][1] is not None:
            here, there = (np.array([place for _, place in looked[j]]) for j in (i, i - 1))
            gone = np.linalg.norm(here[:, None] - there[None], axis=2) - np.linalg.norm(here[len(ANGLES) * 2 // 5] - there[len(ANGLES) * 2 // 5])
        turned = ((ANGLES[:, None] - ANGLES[None]) / .35) ** 2
        way = total[None] + (np.maximum(gone, 0.0) / FAST) ** 2 + turned
        came.append(way.argmin(axis=1))
        total = way.min(axis=1) + costs[i]
    at = [int(total.argmin())]
    for back in reversed(came):
        at.append(int(back[at[-1]]))
    swing = np.interp(np.arange(last + 1), keys, ANGLES[at[::-1]])
    reach = np.arange(-int(3 * EVEN), int(3 * EVEN) + 1)
    share = np.exp(-.5 * (reach / EVEN) ** 2)
    swing = np.convolve(np.pad(swing, len(reach) // 2, mode="edge"), share / share.sum(), mode="valid")
    swing *= np.clip(np.minimum(np.arange(last + 1), last - np.arange(last + 1)) / STILL, 0, 1)
    return [arm.swung(pose, float(angle)) for pose, angle in zip(poses, swing)], np.degrees(swing)


# ---------------------------------------------------------------------------------------------------- after the cloth is fitted

WIDE = 9.0                      # keys over which a hand gives way and comes back
MOST = .08                      # and the most in all
AMOUNTS = (.004, .007, .010, .014, .018, .023, .028)     # metres it is tried to give way


def moved(body, pose, by, side="l"):
    """The pose with a wrist so many metres further on: the shoulder stays, the elbow bends in the plane it bends in, the hand keeps its turn."""
    if not np.abs(by).max() > 1e-7:
        return pose
    turns, hips, slides = pose
    posed = body.pose(turns, hips, slides)
    top, elbow, wrist = (body.head_of(posed, f"{name}_{side}") for name in ("upperarm", "lowerarm", "hand"))
    upper, lower = np.linalg.norm(elbow - top), np.linalg.norm(wrist - elbow)
    line = wrist + by - top
    far = min(np.linalg.norm(line), upper + lower - 1e-4)
    line = lie_body.unit(line)
    along = (upper ** 2 - lower ** 2 + far ** 2) / (2 * far)
    bend = elbow - top
    bend = lie_body.unit(bend - (bend @ line) * line)
    joint = top + along * line + np.sqrt(max(upper ** 2 - along ** 2, 0.0)) * bend
    carried = posed.turned[body.parents[body.number[f"upperarm_{side}"]]]
    first = lie_body.between(elbow - top, joint - top) @ body.turn_of(posed, f"upperarm_{side}")
    second = lie_body.between(wrist - elbow, top + far * line - joint) @ body.turn_of(posed, f"lowerarm_{side}")
    hand = body.turn_of(posed, f"hand_{side}")
    return {**turns, f"upperarm_{side}": carried.T @ first, f"lowerarm_{side}": first.T @ second, f"hand_{side}": second.T @ hand}, hips, slides


def give_way(body, poses, shown, edges, capes, bed, side="l", rounds=8):
    """The poses of a move with the arm a little aside where it still goes through a cape. A cape has few points and cannot go round a finger: there it is
    the hand that is held a few millimetres off. shown(k, pose): where all points are at a key, the fitted cloth's too. Also how far each key gives.
    edges: the arm's, capes: their faces, bed: (its surface, its edge). It gives way neither into the bed nor into the body, and not where the palm bears."""
    given, keys = np.zeros((len(poses), 3)), np.arange(len(poses))
    ends = np.clip(np.minimum(keys, keys[-1] - keys) / STILL, 0, 1)

    def through(k, by):
        points = shown(k, moved(body, poses[k], by, side))
        return len(np.unique(lie_fit.across(points[edges[:, 0]], points[edges[:, 1]], points[capes])[0]))

    surface, edge = bed
    own, trunk = np.unique(edges), body.faces_of(0, "spine", "pelvis")
    palm = own[body.of(f"hand_{side}")[own]]

    def placed(k, by):
        """(how low the arm is over the bed, how deep in the trunk) at a key."""
        points = body.skin(body.pose(*moved(body, poses[k], by, side)))
        over = points[own][points[own, 1] > edge + .002]
        return (over[:, 2].min() if len(over) else 9.0), lie_body.inside(points[own], points[trunk]).max(), points[palm, 2].min()

    was = [placed(k, given[k]) for k in keys] if len(capes) else []
    bears = np.array([low < surface + .030 for _over, _deep, low in was])

    def allowed(tried, near):
        if (np.linalg.norm(tried[near], axis=1)[bears[near]] > .003).any() or np.linalg.norm(tried, axis=1).max() > MOST:
            return False
        for k in near[::2]:
            low, deep, _palm = placed(k, tried[k])
            if low < min(was[k][0], surface + .002) - .001 or deep > max(was[k][1], .010) + .001:
                return False
        return True

    met = {k: n for k in keys[1:-1] if len(capes) and (n := through(k, given[k]))}
    for _ in range(rounds):
        if not met:
            break
        run = [k for k in met if k - min(met) <= 12]
        near = np.arange(max(1, run[0] - 9), min(keys[-1], run[-1] + 10))
        frame = body.turn_of(body.pose(*poses[run[len(run) // 2]]), "spine_03")
        ways = [lie_body.unit(np.array(w, float)) @ frame.T for w in np.ndindex(3, 3, 3) if w != (1, 1, 1) for w in [np.array(w) - 1]]
        away = np.maximum(np.maximum(run[0] - keys, keys - run[-1]), 0)
        bump = np.exp(-.5 * (away / WIDE) ** 2) * ends
        best = sum(met.get(k, 0) for k in near), 0.0, None
        for far in AMOUNTS:
            for way in ways:
                tried = given + (far * bump)[:, None] * way
                left = 0
                for k in near:
                    left += through(k, tried[k])
                    if left >= best[0]:
                        break
                if left < best[0] and allowed(tried, near):
                    best = left, far, tried
            if best[0] == 0:
                break
        if best[2] is None:
            break
        given = best[2]
        met = {k: n for k in keys[1:-1] if (n := through(k, given[k]))}
    return [moved(body, pose, by, side) for pose, by in zip(poses, given)], given
