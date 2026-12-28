"""How a cat runs, worked out from its paws (numpy only; clips_cat_run.py keys it in Blender): one stride of a rotary gallop, on the spot.

The order is that of a cat in flight: the hind paws land close together, one a moment after the other, and push; the body flies stretched; the forepaws land one
after the other, the one on the other side first; the body flies gathered, the back round, while the hind paws are carried forward outside the forepaws. A paw that
is down goes back in a straight line at the ground's speed, flat; one in the air leaves and lands with a share of that speed (`trail`), so that it is slowed evenly
and does not swing too far past. The trunk follows a few waves with one or two crests a stride, so the loop closes by itself. The legs are solved to the paws: thigh and shank by
their two lengths; a foreleg, which has no elbow, is one rod whose upper end slides in the chest as a cat's shoulder blade does.

Lengths are shares of the foreleg's height, times shares of the stride (0: the first hind paw lands), angles degrees."""

import math

import numpy as np

import cat_body as cb
from cat_body import CHAINS, FEET, FRONT, HIND, NECK, TAIL, TRUNK, UP

RATE = 60                                # keys a second

RUN = {
    "speed": 3.5, "keys": 16,            # metres a second over the ground; keys in one stride
    "lands": {"LH": 0 / 16, "RH": 1 / 16, "RF": 7 / 16, "LF": 9 / 16},
    "down": {"Front": 0.20, "Hind": 0.20},             # share of the stride a paw is on the ground
    "middle": {"Front": 0.06, "Hind": -0.12},           # where, from its place standing, a paw is halfway through its time on the ground (+ is back)
    "trail": {"Front": 0.5, "Hind": 0.5},                # the share of the ground's speed a paw keeps as it leaves and has again as it lands: how far it swings past
    "apart": {"Front": 0.110, "Hind": 0.330},            # how far from the middle line a paw lands
    "swing_apart": {"Front": -0.01, "Hind": 0.06},       # and how much farther out it is halfway through the air
    "lift": {"Front": 0.08, "Hind": 0.17},               # how high the lowest point of a paw is carried
    # metres a planted sole is over the floor at a key: halfway to the next, where the joints are turned in between, it is as far under it
    "floor": 0.0016,
    "drop": 0.055, "bob": 0.030, "high": 0.90,            # how much lower than standing the trunk is; how far up and down it goes, twice; when it is highest
    # each (mean, half the way between its ends, when it is at the greatest); positive lowers the front
    "pitch": (0.0, 4.0, 0.62),             # the whole trunk: the front is lifted while the hind paws push and sinks onto the forepaws
    "Hips": (-9.0, 18.0, 0.41), "Spine": (0.0, 5.0, 0.55), "Chest": (4.0, 14.0, 0.90),
    "neck": (12.0, 44.0), "head": 3.0, "steady": 0.7,    # the two bones of the neck held lower than standing; the head's own pitch; the share of the trunk's bob they take out
    "foot": 0.4,                         # the share of the chest's pitch that the foot of the neck goes along with: its end lies in the breast
    "ears": -38.0,
    "blade": 0.18,                       # the share of a forepaw's way that the top of the leg goes along with
    "hip_in": 0.04,                      # how far the tops of the hind legs are drawn towards each other
    "hip_way": 0.12,                     # the same of a hind paw's way
    "knee": (0.12, -1.0, 0.10),          # the way a knee points: out, ahead, up
    # the turn of a paw in the air, (share of the way, degrees; positive points the toes down)
    "turns": {"Front": ((0.0, 0.0), (0.32, 100.0), (0.46, 92.0), (0.86, 0.0), (1.0, 0.0)), "Hind": ((0.0, 0.0), (0.22, 52.0), (0.50, 38.0), (0.80, -4.0), (1.0, 0.0))},
    "wrist": 0.6,                        # the share of a forepaw's turn that the short bone over it takes, on the way from the leg to the paw
    "tail": ((16.0, 7.0, 0.55), (4.0, 10.0, 0.65), (6.0, 14.0, 0.76)),           # elevation of each bone: (mean, half its way, when highest)
    "tail_side": (0.0, 5.0, 10.0),
}
KITTEN = {"speed": 2.4, "keys": 12, "floor": 0.0013, "lands": {"LH": 0 / 12, "RH": 1 / 12, "RF": 5 / 12, "LF": 7 / 12},
          "lift": {"Front": 0.11, "Hind": 0.17}, "apart": {"Front": 0.11, "Hind": 0.40}, "middle": {"Front": 0.08, "Hind": -0.16}, "trail": {"Front": 0.3, "Hind": 0.3},
          "blade": 0.10, "hip_in": 0.03, "knee": (0.20, -1.0, 0.10)}


def plan_of(key):
    """The run of one cat, by its key in species_pets.CATS."""
    return {**RUN, **KITTEN} if key == "cat_kitten" else RUN


def wave(t, mean, half, crest):
    return mean + half * math.cos(2 * math.pi * (t - crest))


def through(u, keys):
    """The value at u of a smooth curve through (u, value) pairs that is level at both ends and turns only at its keys."""
    for (a, one), (b, two) in zip(keys, keys[1:]):
        if u <= b:
            return one + (two - one) * cb.smooth((u - a) / (b - a))
    return keys[-1][1]


def carried(u, start, stop, pace):
    """The way of a paw through the air, u from 0 to 1: from one place to another, at both ends with the speed `pace`
    (per whole swing), so that it is slowed and turned round evenly."""
    return start + pace * u + (stop - start - pace) * u * u * (3.0 - 2.0 * u)


def hump(u):
    """0 at both ends, 1 halfway; it leaves and arrives level."""
    return math.sin(math.pi * u) ** 2


class Run:
    """One cat's stride. stand: its pose standing (Idle's first key)."""

    def __init__(self, body, stand, plan):
        self.body, self.stand, self.plan = body, stand, plan
        self.seconds = plan["keys"] / RATE
        self.stride = plan["speed"] * self.seconds
        self.head_height = None                                    # settle() finds it
        self.short = 0.0                                           # metres: how much a hind leg has been too short for its paw's place
        self.middle = (self._joint(stand, "Hind") + self._joint(stand, "Front")) / 2
        self.thighs = {foot: self._thigh(foot) for foot in HIND}
        self.rods = {foot: (stand.at(CHAINS[foot][1]) - stand.at(CHAINS[foot][0]), stand.turn(CHAINS[foot][0])) for foot in FRONT}

    # ----- the paws -----------------------------------------------------------------------------------------------

    def paw(self, foot, t):
        """Where a paw's joint is, how far its toes point down (degrees), how far it is from the middle of its way (+ back)."""
        plan, leg = self.plan, self.body.leg
        end = "Front" if foot in FRONT else "Hind"
        down = plan["down"][end]
        way = self.stride * down                                   # what the ground covers under a planted paw
        middle = plan["middle"][end] * leg
        side = 1.0 if foot[0] == "L" else -1.0
        since = (t - plan["lands"][foot] + 1e-9) % 1.0
        turn, lift, out = 0.0, 0.0, plan["apart"][end]
        if since <= down:
            back = way * (since / down - 0.5)
        else:
            u = (since - down) / (1.0 - down)
            back = carried(u, way / 2, -way / 2, self.stride * (1.0 - down) * plan["trail"][end])
            turn = through(u, plan["turns"][end])
            lift = plan["lift"][end] * leg * math.sin(math.pi * u) ** 0.9
            out += plan["swing_apart"][end] * hump(u)
        pitch = cb.about((1.0, 0.0, 0.0), math.radians(turn))
        flat = self.stand.turn(CHAINS[foot][2])
        at = np.array((side * out * leg, self.stand.at(CHAINS[foot][2])[1] + middle + back, 0.0))
        at[2] = self.body.low(foot, pitch @ flat) + plan["floor"] + lift
        return at, pitch @ flat, middle + back

    # ----- the body -----------------------------------------------------------------------------------------------

    def pose(self, t):
        """The pose at t (0 to 1) of the stride."""
        out = self.stand.copy()
        self._trunk(out, t)
        self._neck(out, t)
        self._tail(out, t)
        for foot in FEET:
            (self._fore if foot in FRONT else self._hind)(out, foot, t)
        for name in ("eyelid_l", "eyelid_r"):
            out.set(name, out.turn("Head") @ self.stand.turn("Head").T @ self.stand.turn(name))
        out.place()
        return out

    @staticmethod
    def _joint(pose, end):
        """The middle between the two hips, or the two shoulders, as the trunk carries them."""
        carrier = "Hips" if end == "Hind" else "Chest"
        body = pose.body
        return pose.at(carrier) + pose.turn(carrier) @ (body.offset[body.number[f"{end}Upper_L"]] * np.array((0.0, 1.0, 1.0)))

    def _trunk(self, out, t):
        plan = self.plan
        for name in TRUNK:
            out.set(name, cb.turned(0.0, wave(t, *plan[name]) + wave(t, *plan["pitch"]), 0.0))
        out.place()
        height = plan["bob"] * math.cos(4 * math.pi * (t - plan["high"])) - plan["drop"]
        wanted = self.middle + UP * height * self.body.leg
        out.shifts[self.body.number["Hips"]] += wanted - (self._joint(out, "Hind") + self._joint(out, "Front")) / 2
        out.place()

    def _neck(self, out, t):
        """The neck low and ahead, and a head that stays level and nearly still however the chest goes."""
        plan = self.plan
        low, high = plan["neck"]
        low += plan["foot"] * wave(t, *plan["Chest"])
        for name, pitch in zip(NECK, (low, high, plan["head"])):
            out.set(name, cb.turned(0.0, pitch, 0.0))
        out.place()
        if self.head_height is None:
            return
        reach = -(out.at("Head") - out.at("Neck2"))[1]
        nod = math.degrees((out.at("Head")[2] - self.head_height) * plan["steady"] / reach)
        for name, pitch in zip(NECK, (low, high)):
            out.set(name, cb.turned(0.0, pitch + (nod if name == NECK[1] else 0.0), 0.0))
        for side in "LR":
            ear = f"Ear_{side}"
            out.set(ear, out.turn("Head") @ cb.about((1.0, 0.0, 0.0), math.radians(plan["ears"])) @ self.stand.turn("Head").T @ self.stand.turn(ear))
        out.place()

    def settle(self):
        """Find the height the head keeps: its mean over the stride."""
        keys = [k / self.plan["keys"] for k in range(self.plan["keys"])]
        heights = []
        for t in keys:
            out = self.stand.copy()
            self._trunk(out, t)
            self._neck(out, t)
            heights.append(out.at("Head")[2])
        self.head_height = sum(heights) / len(heights)
        return self

    def _tail_line(self, n):
        if n < 2:
            return cb.unit(self.body.head(TAIL[n + 1]) - self.body.head(TAIL[n]))
        away = self.body.co[self.body.held_by(TAIL[2])] - self.body.head(TAIL[2])
        far = np.linalg.norm(away, axis=1)
        return cb.unit(away[far > far.max() * 0.8].mean(axis=0))

    def _tail(self, out, t):
        """Each bone bent the least way from the one before it, so that the tail never spins about its own length."""
        above = out.turn("Hips")
        for n, name in enumerate(TAIL):
            side = self.plan["tail_side"][n] * math.sin(2 * math.pi * (t - 0.12 * n))
            goal = cb.way(180.0 + side, wave(t, *self.plan["tail"][n]))
            above = cb.swing(above @ self._tail_line(n), goal) @ above
            out.set(name, above)
        out.place()

    # ----- the legs -----------------------------------------------------------------------------------------------

    def _fore(self, out, foot, t):
        plan, number, offset = self.plan, self.body.number, self.body.offset
        upper, lower, paw = CHAINS[foot]
        at, turn, back = self.paw(foot, t)
        chest = number["Chest"]
        shoulder = out.places[chest] + out.turns[chest] @ offset[number[upper]]
        shoulder = shoulder + np.array((0.0, plan["blade"] * back, 0.0))
        shin = self.stand.turn(lower)
        for _ in range(6):                                         # the short bone over the paw lies part of the way between the leg's own line and the paw
            wrist = at - shin @ offset[number[paw]]
            line, arm = self.rods[foot]
            rod = cb.swing(line, wrist - shoulder) @ arm
            shin = cb.part_way(rod, turn, plan["wrist"])
        out.set(upper, rod)
        out.put(upper, wrist - rod @ offset[number[lower]])
        for name, way in ((lower, shin), (paw, turn)):
            out.shifts[number[name]] = 0.0
            out.set(name, way)
        out.place()

    def _thigh(self, foot):
        """The turns of thigh and shank, standing, out of the plane the leg bends in."""
        hip, knee, hock = (self.stand.at(bone) for bone in CHAINS[foot])
        normal = np.cross(hock - hip, knee - hip)
        return tuple(cb.frame(line, normal).T @ self.stand.turn(bone) for line, bone in ((knee - hip, CHAINS[foot][0]), (hock - knee, CHAINS[foot][1])))

    def _hind(self, out, foot, t):
        number, offset = self.body.number, self.body.offset
        upper, lower, paw = CHAINS[foot]
        at, turn, back = self.paw(foot, t)
        out.put(upper, out.at("Hips") + out.turn("Hips") @ offset[number[upper]] + np.array(((-1.0 if foot == "LH" else 1.0) * self.plan["hip_in"] * self.body.leg, self.plan["hip_way"] * back, 0.0)))
        hip = out.at(upper).copy()
        a, b = (float(np.linalg.norm(offset[number[name]])) for name in (lower, paw))
        line = at - hip
        far = min(max(float(np.linalg.norm(line)), abs(a - b) * 1.001), (a + b) * 0.9995)
        self.short = max(self.short, float(np.linalg.norm(line)) - far)
        along = (a * a - b * b + far * far) / (2.0 * far)
        side = cb.across(line, np.array(self.plan["knee"]) * np.array((1.0 if foot == "LH" else -1.0, 1.0, 1.0)))
        knee = hip + cb.unit(line) * along + side * math.sqrt(max(0.0, a * a - along * along))
        normal = np.cross(line, side)
        for n, (bone, way, after) in enumerate(((upper, knee - hip, lower), (lower, at - knee, paw))):
            turned = cb.frame(way, normal) @ self.thighs[foot][n]
            out.set(bone, cb.swing(turned @ offset[number[after]], way) @ turned)
            out.shifts[number[after]] = 0.0
        out.set(paw, turn)
        out.place()
