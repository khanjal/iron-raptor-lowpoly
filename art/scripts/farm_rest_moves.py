"""How the farm animals lie down and get up, worked out from what carries them (numpy only; clips_farm_rest.py keys it in Blender).

The two ends are given: the standing pose (Idle's first key) and the sleeping one (art/data/farm_sleep.json, approved by eye). Between them every hoof is
in a STATE, a place on the floor, and stays there to the millimetre until it is carried to the next one ("step": lifted, taken over, put down) or rolls
where it stands ("roll": from its sole onto its heel or side, turning about the point that touches). farm_rest_plans.py says which when. At every moment
enough of these hold the body up:

    front feet: stand -> kneel (on the knee, the cannon flat behind it) -> asleep; "ahead": flat, in front of the chest, to push up on
    hind feet:  stand -> under (flat, half way to where it will lie) -> flat (where it will lie, still on its sole) -> asleep (rolled over)

The body follows a few curves of its own (the plan's tracks), in shares of the way from standing (0) to asleep (1), or degrees. The legs are then solved
to the hoofs; a knee that is down is pinned too, and the shoulder blade slides the few centimetres that asks.
"""

import json
import math
from pathlib import Path

import numpy as np

import farm_body as fb
from farm_body import AHEAD, CHAINS, FEET, FRONT, HIND, UP

DATA = Path(__file__).resolve().parents[1] / "data" / "farm_sleep.json"
OVER = (0.15, 0.85)               # the part of a step in which the hoof travels: it is up before and comes straight down after
LOOSE = 0.35                      # seconds after standing (or before) in which the knees come round to point straight ahead
PIN = 0.14                        # seconds over which a knee takes the weight or gives it up
FLOOR = 0.001                     # metres: what lies on the floor is this far over it
THIN = 0.065                      # of the hip's height: how far over the floor the end of a tail bone that lies on it is
TRUNK = ("Hips", "Spine", "Chest")
TAIL = ("Tail1", "Tail2", "Tail3")


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * x * (10.0 - 15.0 * x + 6.0 * x * x)


def _slope(times, values, k):
    """The slope of the monotone cubic (Fritsch and Carlson) at key k: still at the ends and wherever the way turns or rests."""
    if k in (0, len(times) - 1):
        return 0.0
    h0, h1 = times[k] - times[k - 1], times[k + 1] - times[k]
    d0, d1 = (values[k] - values[k - 1]) / h0, (values[k + 1] - values[k]) / h1
    if d0 * d1 <= 0.0:
        return 0.0
    return 3.0 * (h0 + h1) / ((2.0 * h1 + h0) / d0 + (h1 + 2.0 * h0) / d1)


def curve(keys, t):
    """The value at t of keys [(time, value), ...]: smooth, and never past a key."""
    times, values = [k[0] for k in keys], [k[1] for k in keys]
    if t <= times[0]:
        return values[0]
    if t >= times[-1]:
        return values[-1]
    i = next(i for i in range(len(times) - 1) if t <= times[i + 1])
    h = times[i + 1] - times[i]
    u = (t - times[i]) / h
    return (values[i] * (1 + 2 * u) * (1 - u) ** 2 + _slope(times, values, i) * h * u * (1 - u) ** 2
            + values[i + 1] * u * u * (3 - 2 * u) + _slope(times, values, i + 1) * h * u * u * (u - 1))


# ===== the two ends ===============================================================================================

def asleep(body, key):
    """The approved sleeping pose of an animal."""
    kept = json.loads(DATA.read_text(encoding="utf-8"))[key]
    turns = np.array([fb.to_matrix(kept["turns"].get(name, (1, 0, 0, 0))) for name in body.names])
    for lid in ("eyelid_l", "eyelid_r"):
        turns[body.number[lid]] = turns[body.number["Head"]]
    return fb.Pose(body, turns, kept["hips"], {name: np.array(shift) for name, shift in kept.get("shifts", {}).items()})


class Hoof:
    """A hoof's place: its joint and how it is turned."""

    def __init__(self, at, turn):
        self.at, self.turn = np.asarray(at, float), turn


class Leg:
    """What one leg's solution takes from the two ends: which way its joints bend, and how its bones are rolled about their length."""

    def __init__(self, body, foot, pose, straight=False):
        chain = CHAINS[foot]
        self.joints = [pose.at(name) for name in chain]
        top, end = self.joints[0], self.joints[-1]
        hock = self.joints[-2]
        self.fold = self._off(top, end, hock)
        self.stifle = self._off(top, hock, self.joints[1]) if foot in HIND else self.fold
        self.length = float(np.linalg.norm(hock - top))
        rest = [body.head(name) for name in chain]
        self.rest = [(rest[i + 1] - rest[i]) for i in range(len(chain) - 1)]
        self.side = np.array((0.0, -1.0, 0.0)) if foot in FRONT else np.array((0.0, 1.0, 0.0))
        lines = [self.joints[i + 1] - self.joints[i] for i in range(len(self.rest))]
        sides = [AHEAD] * len(lines) if straight else self.sides(self.joints)
        self.roll = [aim(self.rest[i], self.side, lines[i], sides[i]).T @ pose.turn(chain[i]) for i in range(len(lines))]

    @staticmethod
    def _off(top, end, middle):
        line = fb.unit(end - top)
        return fb.unit(middle - top - line * float((middle - top) @ line))

    @classmethod
    def sides(cls, joints):
        """For each bone of a bent leg the way its outer side faces: square to the bone, in the plane it bends in. (The way the joint stands off the leg's
        line will not do: a cannon folded past a right angle lies along it, and the leg would turn over.) The stifle's bones face back, like the hock."""
        top, hock, end = joints[0], joints[-2], joints[-1]
        out = [cls._facing(end - top, cls._off(top, end, hock), end - hock)]
        if len(joints) == 4:
            stifle = joints[1]
            back = -cls._off(top, hock, stifle)
            return [cls._facing(hock - top, back, stifle - top), cls._facing(hock - top, back, hock - stifle), *out]
        return [cls._facing(end - top, cls._off(top, end, hock), hock - top), *out]

    @staticmethod
    def _facing(line, off, bone):
        return np.cross(fb.unit(np.cross(line, off)), fb.unit(bone))


def aim(rest, rest_side, line, side):
    """The turn that takes a bone lying along `rest`, bending to `rest_side`, to `line` and `side`."""
    return fb.frame(line, side) @ fb.frame(rest, rest_side).T


# ===== the moves ==================================================================================================

class Moves:
    """One animal's way down or up."""

    def __init__(self, body, stand, sleep, plan, way):
        self.body, self.stand, self.sleep, self.plan, self.way = body, stand, sleep, plan, plan[way]
        self.seconds = self.way["seconds"]
        self.legs = {foot: (Leg(body, foot, stand, foot in FRONT), Leg(body, foot, sleep)) for foot in FEET}
        self.up_shoulder, self.up_hip = self._tops(stand)
        self.down_shoulder, self.down_hip = self._tops(sleep)
        self.lean = stand.turn("Hips"), sleep.turn("Hips")
        self.states, self.knees = {}, {}
        for foot in FEET:
            self.states[foot] = self._states_of(foot)
        self.tracks = {name: self._keys(keys) for name, keys in self.way["tracks"].items()}
        self.rolls = {}
        self.tail = self._tips(sleep)
        self.belly = np.concatenate([body.held_by(name) for name in TRUNK])

    @staticmethod
    def _tops(pose):
        return ((pose.at("FrontUpper_L") + pose.at("FrontUpper_R")) / 2, (pose.at("HindUpper_L") + pose.at("HindUpper_R")) / 2)

    # ----- the places the hoofs know ------------------------------------------------------------------------------

    def _states_of(self, foot):
        paw = CHAINS[foot][-1]
        stand, sleep = (Hoof(pose.at(paw), pose.turn(paw)) for pose in (self.stand, self.sleep))
        out = {"stand": stand, "asleep": sleep}
        if foot in FRONT:
            out["kneel"] = self._kneel(foot, sleep)
        else:
            out["flat"] = self._unrolled(foot, sleep)
            share = self.plan["under"][foot]
            turn = fb.part_way(stand.turn, out["flat"].turn, 0.5)
            out["under"] = Hoof([*(stand.at[:2] + (out["flat"].at[:2] - stand.at[:2]) * np.array(share)), stand.at[2]], turn)
        for name, (x, y) in self.plan.get("places", {}).get(foot, {}).items():
            out[name] = Hoof(stand.at + np.array((x, y, 0.0)), stand.turn)
        return out

    def _kneel(self, foot, sleep):
        """On the knee: it touches the floor `knee` under its joint and the cannon lies behind it, the hoof where it lies asleep or `kneel` from there."""
        x, y = self.plan["kneel"][foot]
        hoof = Hoof(sleep.at + np.array((x, y, 0.0)), sleep.turn)
        ahead = fb.unit((self.sleep.at(CHAINS[foot][1]) - sleep.at) * np.array((1.0, 1.0, 0.0)))
        drop = hoof.at[2] - self.plan["knee"]
        self.knees[foot] = hoof.at + ahead * math.sqrt(self.body.bones[foot][1] ** 2 - drop ** 2) - UP * drop
        return hoof

    def _unrolled(self, foot, sleep):
        """Where the hoof stood flat before it rolled onto its heel to lie as it does asleep: turned out, not tipped."""
        toe = sleep.turn @ AHEAD
        sole = sleep.turn @ -UP
        ahead = toe if abs(toe[2]) < 0.5 else sole
        flat = fb.about(UP, math.atan2(ahead[0], -ahead[1]))
        at = self._rolled(foot, sleep, flat)[-1]
        return Hoof(at, flat)

    def _rolled(self, foot, start, turn, count=60):
        """The joint's places while a hoof turns from `start` to `turn` without slipping: the point that touches stays where it is."""
        sole = self.body.soles[foot]
        hover = start.at[2] - self.body.lowest(foot, start.turn)
        at, before, out = start.at.copy(), start.turn, [start.at.copy()]
        for n in range(1, count + 1):
            now = fb.part_way(start.turn, turn, n / count)
            low = int((sole @ before.T)[:, 2].argmin())
            at = at + (before - now) @ sole[low]
            at[2] = self.body.lowest(foot, now) + hover
            out.append(at.copy())
            before = now
        return out

    # ----- the curves ---------------------------------------------------------------------------------------------

    def _keys(self, keys):
        """A track's keys, "knees" replaced by the height at which both knees carry the shoulders."""
        return [(t, self._over_knees(curve(self.way["tracks"]["sy"], t)) if value == "knees" else value) for t, value in keys]

    def _over_knees(self, share):
        y = self.up_shoulder[1] + (self.down_shoulder[1] - self.up_shoulder[1]) * share
        heights = []
        for foot in FRONT:
            knee = self.knees[foot]
            level = math.hypot(knee[1] - y, knee[0] - self.stand.at(CHAINS[foot][0])[0])
            heights.append(knee[2] + math.sqrt(max(0.0, self.body.bones[foot][0] ** 2 - level ** 2)))
        return (self.up_shoulder[2] - sum(heights) / 2) / (self.up_shoulder[2] - self.down_shoulder[2])

    def track(self, name, t, default=0.0):
        return curve(self.tracks[name], t) if name in self.tracks else default

    # ----- the hoofs ----------------------------------------------------------------------------------------------

    def hoof(self, foot, t):
        """Where a hoof is at t."""
        events = self.way["feet"][foot]
        state = self.states[foot][events[0]]
        for start, end, how, name, *more in events[1:]:
            after = self.states[foot][name]
            if t <= start:
                return state
            if t < end:
                u = (t - start) / (end - start)
                if how == "step":
                    return self._step(foot, state, after, u, more[0])
                return self._roll(foot, state, after, u) if how == "roll" else after
            state = after
        return state

    def _step(self, foot, one, two, u, lift):
        turn = fb.part_way(one.turn, two.turn, smooth((u - 0.1) / 0.8))
        over = smooth((u - OVER[0]) / (OVER[1] - OVER[0]))
        at = one.at + (two.at - one.at) * over
        gap = [h.at[2] - self.body.lowest(foot, h.turn) for h in (one, two)]
        up = lift * smooth(u / 0.45) * smooth((1.0 - u) / 0.45)
        at[2] = self.body.lowest(foot, turn) + gap[0] + (gap[1] - gap[0]) * over + up
        return Hoof(at, turn)

    def _roll(self, foot, one, two, u):
        lying, back = (two, False) if self._tipped(two) else (one, True)
        key = (foot, back)
        flat = one if lying is two else two
        if key not in self.rolls:
            self.rolls[key] = self._rolled(foot, lying, flat.turn)
        places = self.rolls[key]
        share = smooth(u) if back else 1.0 - smooth(u)                  # from lying to flat
        n = share * (len(places) - 1)
        i = min(int(n), len(places) - 2)
        at = places[i] + (places[i + 1] - places[i]) * (n - i)
        turn = fb.part_way(lying.turn, flat.turn, share)
        return Hoof(at, turn)

    @staticmethod
    def _tipped(hoof):
        return float((hoof.turn @ UP)[2]) < 0.7

    def _since(self, foot, names, t, ramp):
        """How far (0 to 1) a foot is in one of the states `names`, the change spread over `ramp` seconds before it is there and after it leaves."""
        events = self.way["feet"][foot]
        inside, value = events[0] in names, None
        value = 1.0 if inside else 0.0
        for start, end, _how, name, *_more in events[1:]:
            if name in names and not inside:
                value = smooth((t - end + ramp) / ramp)
                inside = True
            elif name not in names and inside:
                if t > start:
                    value = 1.0 - smooth((t - start) / ramp)
                inside = False
            if t <= end:
                break
        return value

    # ----- the body -----------------------------------------------------------------------------------------------

    def pose(self, t):
        """The pose at t seconds."""
        body = self.body
        pose = fb.Pose(body, self.stand.turns.copy(), self.stand.root)
        self._trunk(pose, t)
        self._neck(pose, t)
        self._lay_tail(pose, t)
        for ear in ("Ear_L", "Ear_R"):
            self._follow(pose, ear, "Head", self.track("ears", t))
        for lid in ("eyelid_l", "eyelid_r"):
            pose.set(lid, pose.turn("Head"))
        pose.place()
        for foot in FEET:
            (self._fore if foot in FRONT else self._hind)(pose, foot, t)
        pose.place()
        if "Udder" in body.number:
            self._udder(pose, t)
            pose.place()
        return pose

    def _follow(self, pose, name, above, share):
        """A bone turned `share` of the way from how it stands on the one above it to how it lies on it."""
        one, two = (end.turn(above).T @ end.turn(name) for end in (self.stand, self.sleep))
        pose.set(name, pose.turn(above) @ fb.part_way(one, two, share))

    def _trunk(self, pose, t):
        lean = fb.part_way(*self.lean, self.track("roll", t))
        shoulder = self.up_shoulder[1:] + (self.down_shoulder[1:] - self.up_shoulder[1:]) * np.array((self.track("sy", t), self.track("sz", t)))
        hip_z = self.up_hip[2] + (self.down_hip[2] - self.up_hip[2]) * self.track("hz", t)
        bend = self.track("bend", t)
        low, high = -60.0, 60.0
        for _ in range(26):                                     # the pitch that puts the shoulders as far under the hips as they are to be
            middle = (low + high) / 2
            pose.set("Hips", fb.pitch(middle) @ lean)
            self._follow(pose, "Spine", "Hips", bend)
            self._follow(pose, "Chest", "Spine", bend)
            pose.place()
            tops = self._tops(pose)
            low, high = (low, middle) if tops[1][2] - tops[0][2] > hip_z - shoulder[1] else (middle, high)
        x = self.stand.root[0] + (self.sleep.root[0] - self.stand.root[0]) * self.track("roll", t)
        pose.root = pose.root + np.array((x - pose.root[0], shoulder[0] - tops[0][1], shoulder[1] - tops[0][2]))
        pose.place()
        pose.root = pose.root + UP * _clear(pose.points(self.belly))
        pose.place()

    def _near_standing(self, t):
        return (t < self.seconds / 2) == (self.way["tracks"]["sz"][0][1] == 0)

    def _tips(self, pose):
        """Where each tail bone ends: at the next one, the last at its farthest points."""
        last = self.body.held_by(TAIL[-1])
        away = np.linalg.norm(self.body.co[last] - self.body.head(TAIL[-1]), axis=1)
        return [pose.at(TAIL[1]), pose.at(TAIL[2]), pose.points(last[away > away.max() * 0.8]).mean(axis=0)]

    def _lay_tail(self, pose, t):
        """The tail hangs from the hips, and comes to lie as it does asleep (in the room, however the hips are tipped). No bone of it ends lower than it
        does asleep: what would go into the floor lies out along it."""
        shares = self.track("tail", t), self.track("tail", t), self.track("tail2", t)
        tipped = pose.turn("Hips") @ self.stand.turn("Hips").T
        for name, share in zip(TAIL, shares):
            pose.set(name, fb.part_way(np.eye(3), tipped, 1.0 - share) @ fb.part_way(self.stand.turn(name), self.sleep.turn(name), share))
        for n, name in enumerate(TAIL):
            pose.place()
            head, tip, lies = pose.at(name), self._tips(pose)[n], self.tail[n]
            over = float(tip[2]) - min(float(lies[2]), THIN * self.up_hip[2])
            up = 0.5 * (math.hypot(over, 0.2 * shares[n] * (1.0 - shares[n])) - over)
            if up < 1e-5:
                continue
            length = float(np.linalg.norm(tip - head))
            rise = max(-length, min(length, float(tip[2] - head[2]) + up))
            level = (tip - head) * np.array((1.0, 1.0, 0.0)) + (lies - self.sleep.at(name)) * np.array((1.0, 1.0, 0.0)) * min(0.3, up / length)
            goal = fb.unit(level) * math.sqrt(length ** 2 - rise ** 2) + UP * rise
            axis = np.cross(tip - head, goal)
            if np.linalg.norm(axis) > 1e-9:
                angle = math.atan2(float(np.linalg.norm(axis)), float((tip - head) @ goal))
                for later in TAIL[n:]:
                    pose.set(later, fb.about(axis, angle) @ pose.turn(later))

    def _neck(self, pose, t):
        """The neck and head turn in the room, not with the trunk: `neck` is the share of the way to how they lie, `nod` and `face` degrees further down."""
        share, nod, face = self.track("neck", t), self.track("nod", t), self.track("face", t)
        for name, more in (("Neck1", nod), ("Neck2", nod * 1.3), ("Head", face)):
            pose.set(name, fb.pitch(more) @ fb.part_way(self.stand.turn(name), self.sleep.turn(name), share))

    def _udder(self, pose, t):
        """The udder keeps between the thighs: as they swing forward under the belly it goes forward and up with them (`tuck` metres for each radian),
        and `udder` of the way from there to where it lies asleep, pushed up into the belly."""
        hips, lies, share = pose.turn("Hips"), self.sleep.turn("Hips").T, self.track("udder", t)
        pose.set("Udder", hips @ lies @ self.sleep.turn("Udder"))
        ahead, up = self.plan["tuck"]
        stands, asleep = self._swing(self.stand), self._swing(self.sleep)
        tucked = (AHEAD * ahead + UP * up) * (self._swing(pose) - stands - (asleep - stands) * share)
        pose.shifts["Udder"] = hips @ (tucked + lies @ self.sleep.shifts["Udder"] * share)
        pose.place()
        pose.shifts["Udder"] = pose.shifts["Udder"] + UP * _clear(pose.points(self.body.held_by("Udder")))

    @staticmethod
    def _swing(pose):
        """How far forward of straight down from the hips the thighs point, on the average (radians)."""
        thighs = [pose.turn("Hips").T @ (pose.at(CHAINS[foot][1]) - pose.at(CHAINS[foot][0])) for foot in HIND]
        return sum(math.atan2(-thigh[1], -thigh[2]) for thigh in thighs) / len(thighs)

    # ----- the legs -----------------------------------------------------------------------------------------------

    def _fore(self, pose, foot, t):
        upper, lower, paw = CHAINS[foot]
        l1, l2 = self.body.bones[foot]
        hoof = self.hoof(foot, t)
        top = pose.at(upper).copy()
        lying = self._since(foot, ("kneel", "asleep"), t, 0.4)
        rest = self._since(foot, ("asleep",), t, 0.5)
        one, two = self.legs[foot]
        away = smooth(min(t, self.seconds - t) / LOOSE) if self._near_standing(t) else 1.0      # nearly straight, a knee has no side of its own
        out = np.array((self.plan.get("out", 0.15) * (1.0 if foot == "LF" else -1.0), 0.0, 0.0))
        pole = one.fold * (1.0 - away) + (AHEAD + out) * away
        if foot in self.knees:
            to_knee = self._since(foot, ("kneel",), t, 0.4)
            pole = pole * (1.0 - to_knee) + fb.unit(self.knees[foot] - top) * to_knee
        pole = pole * (1.0 - rest) + two.fold * rest
        pin = self._since(foot, ("kneel",), t, PIN)
        if pin > 0.0:
            knee = self.knees[foot]
            pose.shifts[upper] = (knee + fb.unit(top - knee) * l1 - top) * pin
            top = top + pose.shifts[upper]
            pole = fb.unit(fb.joint(top, hoof.at, l1, l2, pole) - top) * (1.0 - pin) + fb.unit(knee - top) * pin
        knee = fb.joint(top, hoof.at, l1, l2, pole)
        end = knee + fb.unit(hoof.at - knee) * l2
        joints = (top, knee, end)
        sides = [side * away + AHEAD * (1.0 - away) for side in Leg.sides(joints)]
        for i, name in enumerate((upper, lower)):
            roll = fb.part_way(one.roll[i], two.roll[i], lying)
            pose.set(name, aim(one.rest[i], one.side, joints[i + 1] - joints[i], sides[i]) @ roll)
        pose.set(paw, hoof.turn)

    def _hind(self, pose, foot, t):
        chain, bones = CHAINS[foot], self.body.bones[foot]
        hoof = self.hoof(foot, t)
        top = pose.at(chain[0]).copy()
        one, two = self.legs[foot]
        over = self.track("over", t, self.track("roll", t))
        fold = one.fold * (1.0 - over) + two.fold * over
        stifle_way = one.stifle * (1.0 - over) + two.stifle * over
        length = self._hock_reach(foot, float(np.linalg.norm(hoof.at - top)))
        hock = fb.joint(top, hoof.at, length, bones[2], fold)
        stifle = fb.joint(top, hock, bones[0], bones[1], stifle_way)
        joints = (top, stifle, hock, hoof.at)
        sides = Leg.sides(joints)
        for i, name in enumerate(chain[:-1]):
            roll = fb.part_way(one.roll[i], two.roll[i], over)
            pose.set(name, aim(one.rest[i], one.side, joints[i + 1] - joints[i], sides[i]) @ roll)
        pose.set(chain[-1], hoof.turn)

    def _hock_reach(self, foot, reach):
        """How far the hock is from the hip when the hoof is `reach` from it: stifle and hock fold together, as they are tied to in these animals."""
        thigh, gaskin, cannon = self.body.bones[foot]
        ends = []
        for leg in self.legs[foot]:
            total = float(np.linalg.norm(leg.joints[-1] - leg.joints[0]))
            ends.append((_corner(thigh, gaskin, leg.length), _corner(leg.length, cannon, total)))
        low, high = -1.5, 2.5                                      # 0: as standing, 1: as asleep; the reach falls as it rises
        for _ in range(30):
            f = (low + high) / 2
            stifle, hock = (min(math.pi * 0.995, max(0.15, a + (b - a) * f)) for a, b in zip(*ends))
            length = _across(thigh, gaskin, stifle)
            low, high = (f, high) if _across(length, cannon, hock) > reach else (low, f)
        return length


def _clear(points):
    """How far up these points must go to be on the floor and not in it (softly, so that nothing starts with a jerk)."""
    over = float(points[:, 2].min()) - FLOOR
    return 0.5 * (math.hypot(over, 0.002) - over)


def _corner(a, b, across):
    """The angle between two sides whose far ends are `across` apart."""
    return math.acos(max(-1.0, min(1.0, (a * a + b * b - across * across) / (2 * a * b))))


def _across(a, b, angle):
    return math.sqrt(max(0.0, a * a + b * b - 2 * a * b * math.cos(angle)))
