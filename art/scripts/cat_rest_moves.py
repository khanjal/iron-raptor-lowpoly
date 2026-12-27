"""How a cat lies down from its sit and gets up again, worked out from what carries it (numpy only; clips_cat_rest.py keys it in Blender).

The three ends are given: sitting, curled up asleep, standing (Idle's first key). The way between is the one that keeps the hind legs out of the body. The
cat comes up off its seat into a low crouch and sets both hind paws down under itself; then the hips tip over to the right, past the paws and down to
the floor, so that both hind legs are left lying in front of the belly: no leg is ever drawn through or under a body that lies on it. The forepaws
walk out ahead as the chest comes down, and are laid round to the left as the back curls. Getting up is the same way back, the paws gathered first.

Every paw is in a STATE, a place on the floor, and stays there to the millimetre until it is carried to the next one ("step"), or, once the body lies and no
weight is on it, slides over the floor with the leg ("slide"). cat_rest_plans.py says which when. The body follows a few curves; the legs are solved to
the paws. A foreleg has no elbow: it is one rod from the paw's joint to the shoulder, whose end slides along it inside the chest.
"""

import math

import numpy as np

import cat_body as cb
from cat_body import CHAINS, FEET, FRONT, HIND, NECK, TAIL, TRUNK, UP

OVER = (0.18, 0.86)                      # the part of a step in which the paw travels: it is up before, and comes straight down after
FOLD = 78.0                     # degrees between a foreleg and its paw: a carried paw that would fold more hangs down instead
SOFT = 0.07                              # seconds: how far either way a track is evened out
FLOOR = 0.0006                           # metres: what lies on the floor is this far over it
LAID = 0.0004                            # metres more than that the lower hind paw of a sleeper may be
ENDS = ("sit", "sleep", "stand")


# ===== curves =====================================================================================================

def _slope(times, values, k):
    """The slope of the monotone cubic (Fritsch and Carlson) at key k: still at the ends and wherever the way turns or rests."""
    if k in (0, len(times) - 1):
        return 0.0
    h0, h1 = times[k] - times[k - 1], times[k + 1] - times[k]
    d0, d1 = (values[k] - values[k - 1]) / h0, (values[k + 1] - values[k]) / h1
    if d0 * d1 <= 0.0:
        return 0.0
    return 3.0 * (h0 + h1) / ((2.0 * h1 + h0) / d0 + (h1 + 2.0 * h0) / d1)


def curve(times, values, t):
    """The value at t of a smooth curve that never goes past a key."""
    if t <= times[0]:
        return values[0]
    if t >= times[-1]:
        return values[-1]
    i = next(i for i in range(len(times) - 1) if t <= times[i + 1])
    h = times[i + 1] - times[i]
    u = (t - times[i]) / h
    return (values[i] * (1 + 2 * u) * (1 - u) ** 2 + _slope(times, values, i) * h * u * (1 - u) ** 2
            + values[i + 1] * u * u * (3 - 2 * u) + _slope(times, values, i + 1) * h * u * u * (u - 1))


BELL = tuple((x * SOFT / 4.0, math.exp(-0.5 * (x / 2.0) ** 2)) for x in range(-4, 5))


class Track:
    """Rows of numbers over time, evened out so that their speed has no corners either."""

    def __init__(self, keys):
        self.times = [k[0] for k in keys]
        self.rows = [[float(v[c]) for _, v in keys] for c in range(len(keys[0][1]))]

    def __call__(self, t):
        total = sum(w for _, w in BELL)
        return np.array([sum(w * curve(self.times, row, t + x) for x, w in BELL) / total for row in self.rows])


class Paw:
    """A paw's place: where its joint is, how it is turned, and how the bone above it is."""

    def __init__(self, at, turn, shin):
        self.at, self.turn, self.shin = np.array(at, float), turn, shin


# ===== the moves ==================================================================================================

def laid(pose, plan):
    """The curled pose as LieDown leaves it: its hind legs loosened, its forepaws flat on the floor side by side, its chin so much higher and its tail swung so far aside
    as the plan says, and where on the floor the plan has it."""
    out = pose.moved(np.array((*plan["lie"], 0.0)) * pose.body.leg)
    for name, turn in plan["loose"].items():
        size = math.sqrt(sum(a * a for a in turn))
        out.set(name, cb.about(turn, math.radians(size)) @ out.turn(name))
    aside = cb.about(UP, math.radians(plan.get("aside", 0.0)))
    for name in TAIL[1:]:
        out.set(name, aside @ out.turn(name))
    out.place()
    if "chin" in plan:
        out.put("Head", out.at("Head") + UP * plan["chin"] * pose.body.leg)
        out.place()
    for foot, arm in plan.get("arms", {}).items():
        _lay_arm(out, foot, *arm)
    return out


def _lay_arm(out, foot, x, y, heading, along, rise, bend, roll):
    """A foreleg on the floor: its paw flat at (x, y) legs from the hips, toes to `heading`; the leg comes to it from the chest along (`along`, `rise`) degrees,
    turned `roll` about its length; the short bone between them leans `bend` of the way from upright to the leg's own line."""
    body, (upper, lower, paw) = out.body, CHAINS[foot]
    flat = cb.about(UP, math.radians(heading))
    at = np.array((x, y, 0.0)) * body.leg + out.at("Hips") * np.array((1.0, 1.0, 0.0))
    at[2] = body.low(foot, flat) + FLOOR
    rest, line = body.offset[body.number[lower]], cb.way(along, rise)
    arm = cb.about(line, math.radians(roll)) @ cb.swing(flat @ rest, line) @ flat
    shin = cb.part_way(flat, arm, bend)
    wrist = at - shin @ body.offset[body.number[paw]]
    out.set(upper, arm)
    out.put(upper, wrist - arm @ rest)
    out.shifts[body.number[lower]] = out.shifts[body.number[paw]] = 0.0
    out.set(lower, shin)
    out.set(paw, flat)
    out.place()


class Moves:
    """One cat's way down or up. ends: {"sit", "sleep", "stand": Pose}, the sleeping one already where it is to lie."""

    def __init__(self, body, ends, plan, way):
        self.body, self.ends, self.plan, self.way = body, ends, plan, plan[way]
        self.first, self.last = self.way["ends"]
        self.seconds = self.way["seconds"]
        self.states = {foot: self._states(foot) for foot in FEET}
        self.middle = sum(self.states[foot]["under"].at for foot in HIND) / 2 * np.array((1.0, 1.0, 0.0))
        self.trunk = {name: Track([(t, self._angles(name, v)) for t, v in self.way["turns"][name]]) for name in TRUNK + NECK}
        self.hips = Track([(t, self._place(v)) for t, v in self.way["hips"]])
        self.held = {name: Track([(t, [1.0 if v == end else 0.0 for end in ENDS]) for t, v in keys]) for name, keys in self.way["held"].items()}
        self.tail = [Track([(t, self._tail_way(n, v if isinstance(v, str) else v[n])) for t, v in self.way["tail"]]) for n in range(3)]
        self.twists = {name: self._twists(pose) for name, pose in ends.items()}
        self.knee = {foot: Track([(t, self._knee(foot, v)) for t, v in self.way["knees"][foot]]) for foot in HIND}
        self.arms = {foot: self._arms(foot) for foot in FRONT}
        self.thighs = {foot: self._thighs(foot) for foot in HIND}
        self.belly = body.borne_by("Hips", "Spine")
        self.breast = body.held_by("Chest", "Neck1")
        self.shanks = {foot: body.held_by(*CHAINS[foot][:2]) for foot in HIND}
        self.miss = 0.0                                            # the farthest (metres) a hind paw was from where it should be: a leg too short
        self.chin = body.held_by("Head", "Neck2")
        self.tails = [body.held_by(*TAIL[n:]) for n in range(3)]

    # ----- what the plan's words mean -----------------------------------------------------------------------------

    def _angles(self, name, value):
        if not isinstance(value, str):
            return value
        found = cb.angles(self.ends[value].turn(name))
        return found

    def _place(self, value):
        """The hips' place: an end's own, or (left, back, up) in legs from between the hind paws set down under the body."""
        if isinstance(value, str):
            return self.ends[value].at("Hips")
        return self.middle + np.array(value) * self.body.leg

    def _tail_way(self, n, value):
        """The way a tail bone points: an end's own, or (heading, elevation). A direction, not two angles: straight up has no heading."""
        if isinstance(value, str):
            return self.ends[value].turn(TAIL[n]) @ self._tail_line(n)
        return cb.way(*value)

    def _tail_line(self, n):
        """Which way a tail bone goes at rest: to the next one, the last to its farthest points."""
        if n < 2:
            return cb.unit(self.body.head(TAIL[n + 1]) - self.body.head(TAIL[n]))
        away = self.body.co[self.body.held_by(TAIL[2])] - self.body.head(TAIL[2])
        far = np.linalg.norm(away, axis=1)
        return cb.unit(away[far > far.max() * 0.8].mean(axis=0))

    def _bent(self, above, n, goal):
        """The turn of a tail bone that points along `goal`: the bone before it bent the least way, so that the tail never spins about its own length."""
        return cb.swing(above @ self._tail_line(n), goal) @ above

    def _twists(self, pose):
        """What each bone of an end's tail is turned from that, about its own length."""
        above, out = pose.turn("Hips"), []
        for n, name in enumerate(TAIL):
            above = self._bent(above, n, pose.turn(name) @ self._tail_line(n))
            out.append(above.T @ pose.turn(name))
        return out

    def _states(self, foot):
        _, lower, paw = CHAINS[foot]
        out = {name: Paw(pose.at(paw), pose.turn(paw), pose.turn(lower)) for name, pose in self.ends.items()}
        flat, asleep = self.ends["stand"], out["sleep"]
        floor = self.body.low(foot, asleep.turn) + FLOOR
        asleep.at[2] = min(max(asleep.at[2], floor), floor + LAID if foot == "RH" else math.inf)          # loosened, the lower paw still lies on the floor
        if foot in HIND:
            out["level"] = self._levelled(foot, out["sit"], out["stand"])
        for name, (x, y, heading) in self.plan["places"][foot].items():
            turn = cb.about(UP, math.radians(heading))
            at = np.array((x, y, 0.0)) * self.body.leg + self.ends["sleep"].at("Hips") * np.array((1.0, 1.0, 0.0))
            at[2] = flat.at(paw)[2]
            out[name] = Paw(at, turn @ flat.turn(paw), turn @ flat.turn(lower))
        return out

    def _levelled(self, foot, tipped, flat):
        """A sitting hind paw rests on its heel, toes up: where it stands once it has come down flat about that heel."""
        sole = self.body.soles[foot]
        heel = sole[int((sole @ tipped.turn.T)[:, 2].argmin())]
        at = tipped.at + (tipped.turn - flat.turn) @ heel
        at[2] = flat.at[2]
        return Paw(at, flat.turn, flat.shin)

    def _knee(self, foot, value):
        """Which way a hind knee points, in the hips' own axes."""
        if not isinstance(value, str):
            return np.array(value) * np.array((1.0 if foot == "LH" else -1.0, 1.0, 1.0))
        pose = self.ends[value]
        hip, knee, hock = (pose.at(name) for name in CHAINS[foot])
        return pose.turn("Hips").T @ cb.across(hock - hip, knee - hip)

    def _arms(self, foot):
        """How each end holds a foreleg: (its line, its turn)."""
        upper, lower, _ = CHAINS[foot]
        return {name: (pose.at(lower) - pose.at(upper), pose.turn(upper)) for name, pose in self.ends.items()}

    def _thighs(self, foot):
        """How each end holds thigh and shank: their turns, taken out of the plane the leg bends in."""
        out = {}
        for name, pose in self.ends.items():
            hip, knee, hock = (pose.at(bone) for bone in CHAINS[foot])
            normal = np.cross(hock - hip, knee - hip)
            out[name] = tuple(cb.frame(line, normal).T @ pose.turn(bone) for line, bone in ((knee - hip, CHAINS[foot][0]), (hock - knee, CHAINS[foot][1])))
        return out

    # ----- the paws -----------------------------------------------------------------------------------------------

    def paw(self, foot, t):
        """Where a paw is at t."""
        state, moves = self.way["feet"][foot][0], self.way["feet"][foot][1:]
        here = self.states[foot][state]
        for start, end, how, name, *more in moves:
            after = self.states[foot][name]
            if t <= start:
                break
            if t < end:
                return self._step(foot, here, after, (t - start) / (end - start), how == "step", more)
            here = after
        return here

    def _step(self, foot, one, two, u, lifted, more):
        over = cb.smooth((u - OVER[0]) / (OVER[1] - OVER[0])) if lifted else cb.smooth(u)
        turn, shin = cb.part_way(one.turn, two.turn, over), cb.part_way(one.shin, two.shin, over)
        at = one.at + (two.at - one.at) * over
        gap = [paw.at[2] - self.body.low(foot, paw.turn) for paw in (one, two)]
        up = more[0] * self.body.leg * cb.smooth(u / 0.4) * cb.smooth((1.0 - u) / 0.4) if more else 0.0
        at[2] = self.body.low(foot, turn) + gap[0] + (gap[1] - gap[0]) * over + up
        if len(more) > 1:                                          # a way round: so far off the straight line at its middle
            at[:2] += np.array(more[1]) * self.body.leg * math.sin(math.pi * over) ** 2
        return Paw(at, turn, shin)

    def _laid(self, foot, t):
        """How far (0 to 1) a leg is in its lying state."""
        state, moves = self.way["feet"][foot][0], self.way["feet"][foot][1:]
        share = 1.0 if state == "sleep" else 0.0
        for start, end, _how, name, *_more in moves:
            if t > start:
                u = min(1.0, (t - start) / (end - start))
                share += ((1.0 if name == "sleep" else 0.0) - share) * cb.smooth(u)
        return share

    # ----- the body -----------------------------------------------------------------------------------------------

    def pose(self, t):
        """The pose at t seconds."""
        body = self.body
        out = self.ends[self.first].copy()
        self._body(out, t)
        self._tail(out, t)
        for foot in FEET:
            (self._fore if foot in FRONT else self._hind)(out, foot, t)
        for name in ("eyelid_l", "eyelid_r"):                     # open: the clip's own code shuts them
            out.set(name, out.turn("Head"))
            out.shifts[body.number[name]] = 0.0
        for name in ("Ear_L", "Ear_R"):
            ears = [end.turn("Head").T @ end.turn(name) for end in (self.ends[self.first], self.ends[self.last])]
            out.set(name, out.turn("Head") @ cb.part_way(*ears, cb.smooth(t / self.seconds)))
            out.shifts[body.number[name]] = 0.0
        out.place()
        return out

    def _hold(self, name, bone, t):
        """A bone's shift in its parent's axes, as the ends have it in the shares of the track `name`."""
        return sum(share * self.ends[end].shift(bone) for end, share in zip(ENDS, self.held[name](t)))

    def _body(self, out, t):
        for name in TRUNK + NECK:
            out.set(name, cb.turned(*self.trunk[name](t)))
            if name != "Hips":
                out.shifts[self.body.number[name]] = self._hold("trunk" if name in TRUNK else "neck", name, t)
        out.shifts[self.body.number["Hips"]] = self.hips(t) - self.body.offset[self.body.number["Hips"]]
        out.place()
        for bone, points in (("Hips", self.belly), ("Chest", self.breast), ("Head", self.chin)):
            up = _clear(out.points(points))
            if up > 1e-6:
                out.put(bone, out.at(bone) + UP * up)

    def _tail(self, out, t):
        """The tail's own ways; no bone of it lower than the floor allows."""
        share = cb.smooth(t / self.seconds)
        above = out.turn("Hips")
        for n, name in enumerate(TAIL):
            above = self._bent(above, n, cb.unit(self.tail[n](t)))
            out.set(name, above @ cb.part_way(self.twists[self.first][n], self.twists[self.last][n], share))
            out.shifts[self.body.number[name]] = 0.0
        out.place()
        for n in range(3):
            points = self.tails[n]
            for _ in range(20):
                now = out.points(points)
                up = _clear(now)
                if up < 2e-5:
                    break
                low = now[int(now[:, 2].argmin())] - out.at(TAIL[n])
                turn = cb.about(np.cross(low, UP), min(0.3, up / max(0.2 * self.body.leg, math.hypot(low[0], low[1]))))
                for name in TAIL[n:]:
                    out.set(name, turn @ out.turn(name))
                out.place()

    # ----- the legs -----------------------------------------------------------------------------------------------

    def _fore(self, out, foot, t):
        upper, lower, paw = CHAINS[foot]
        hold = self.paw(foot, t)
        laid = self._laid(foot, t)
        joint = hold.at - hold.shin @ self.body.offset[self.body.number[paw]]
        sit_or_stand = self.last if self.first == "sleep" else self.first
        socket = self._hold("arms", upper, t) if "arms" in self.held else self.ends[sit_or_stand].shift(upper) * (1 - laid) + self.ends["sleep"].shift(upper) * laid
        chest = self.body.number["Chest"]
        shoulder = out.places[chest] + out.turns[chest] @ (self.body.offset[self.body.number[upper]] + socket)
        line = cb.unit(joint - shoulder)
        turns = [cb.swing(self.arms[foot][end][0], line) @ self.arms[foot][end][1] for end in (sit_or_stand, "sleep")]
        out.set(upper, cb.part_way(*turns, laid))
        out.put(upper, joint - out.turn(upper) @ self.body.offset[self.body.number[lower]])
        out.shifts[self.body.number[lower]] = 0.0
        out.shifts[self.body.number[paw]] = 0.0
        out.set(lower, hold.shin)
        out.set(paw, self._drooped(foot, t, hold, line))
        out.place()

    def _drooped(self, foot, t, hold, line):
        """The turn of a forepaw: one that is carried hangs from the wrist, so that the wrist never folds back on the leg."""
        down = hold.turn @ -UP
        over = math.degrees(math.acos(max(-1.0, min(1.0, float(down @ line))))) - FOLD
        carried = max((cb.smooth((t - start) / (0.3 * (end - start))) * cb.smooth((end - t) / (0.3 * (end - start)))
                       for start, end, how, *_more in self.way["feet"][foot][1:] if how == "step" and start < t < end), default=0.0)
        if over <= 0.0 or carried <= 0.0:
            return hold.turn
        return cb.about(np.cross(down, line), math.radians(over * carried)) @ hold.turn

    def _hind(self, out, foot, t):
        upper, lower, paw = CHAINS[foot]
        number = self.body.number
        hold = self.paw(foot, t)
        for name in (upper, lower, paw):
            out.shifts[number[name]] = self._hold("haunch", name, t)
        out.place()
        hip = out.at(upper).copy()
        thigh, shank = (self.body.offset[number[name]] + out.shifts[number[name]] for name in (lower, paw))
        a, b = float(np.linalg.norm(thigh)), float(np.linalg.norm(shank))
        line = hold.at - hip
        far = min(max(float(np.linalg.norm(line)), abs(a - b) * 1.001), (a + b) * 0.9995)
        self.miss = max(self.miss, abs(far - float(np.linalg.norm(line))))
        along = (a * a - b * b + far * far) / (2.0 * far)
        out_by = math.sqrt(max(0.0, a * a - along * along))
        side = cb.across(line, out.turn("Hips") @ self.knee[foot](t))
        out.set(paw, hold.turn)
        for _ in range(5):
            self._bend(out, foot, line, side, hip + cb.unit(line) * along + side * out_by, self.held["haunch"](t))
            up = _clear(out.points(self.shanks[foot]))
            lift = np.cross(cb.unit(line), side)
            if up < 1e-5 or abs(lift[2]) < 0.1:
                break
            side = cb.about(cb.unit(line), up / (max(out_by, 0.1 * self.body.leg) * lift[2])) @ side      # a knee that would be in the floor turns up

    def _bend(self, out, foot, line, side, knee, shares):
        """Thigh and shank with the knee here; how each is turned about its own length: as the ends have it, in their shares."""
        upper, lower, paw = CHAINS[foot]
        rest = {bone: self.body.offset[self.body.number[after]] + out.shifts[self.body.number[after]] for bone, after in ((upper, lower), (lower, paw))}
        normal = np.cross(line, side)
        hip = out.at(upper).copy()
        for n, (bone, way) in enumerate(((upper, knee - hip), (lower, hip + line - knee))):
            now = cb.frame(way, normal)
            turns = [(now @ self.thighs[foot][end][n], share) for end, share in zip(ENDS, shares) if share > 1e-9]
            turn, weight = turns[0]
            for other, share in turns[1:]:
                weight += share
                turn = cb.part_way(turn, other, share / weight)
            out.set(bone, cb.swing(turn @ rest[bone], way) @ turn)
        out.place()


def _clear(points):
    """How far up these points must go to be on the floor and not in it (softly, so that nothing starts with a jerk)."""
    over = float(points[:, 2].min()) - FLOOR
    return 0.5 * (math.hypot(over, 0.0012) - over) if over < 0.01 else 0.0

