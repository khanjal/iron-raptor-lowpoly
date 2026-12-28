"""LieDown and GetUp, solved for one person (lie_sleep.Person): the trunk and the legs go through a few keyed states, kept on the bed and out of it; then each
arm is solved over the whole move at once, from where its hand has to be.

The left hand is planted on the mattress while it carries the trunk: one place, picked so that the arm reaches it all the while, where it does not slide.
The right hand goes with the trunk. Between those a hand's way is free, and the elbow is everywhere: `_through` picks, for every third key, how far the hand
gives way and where the elbow points so that forearm and hand stay out of trunk, thighs, head and bed with the least change from key to key."""

import itertools
import math

import numpy as np

import lie_body
from lie_body import SIDES, across, mix, rot, unit
from lie_sleep import INSIDE, PILLOW, SINK, SURFACE, TWIST, clear_of, drape_flat, over, tried_all

FPS = 60
SECONDS = 3.0
COUNT = round(FPS * SECONDS)
END = 14                        # keys over which a move leaves Sit's exact pose, or comes to it
STEP = 3                        # every so many keys the arms are solved; between them it runs smoothly
SPREAD = 8                      # keys either side over which a correction is carried
PILLOW_SIZE = (.17, .33)       # half its length along the bed and its width across
SOFT = .015                     # how far a moving head or tail of hair may go into the pillow
NUMBERS = ("yaw", "lean", "roll", "curl", "neck", "head", "look", "lids", "tuck", "hang", "cloth")
ELBOWS = np.radians(np.arange(-150.0, 151.0, 12.5))          # how far an elbow may be turned from the way it points by choice
SWIVELS = len(ELBOWS)
WRUNG = 85.0                    # degrees an upper arm turns about its own length with ease
LAIN, TAKEN = (2.30, .45), (.15, .75)        # seconds from which, and in which, a braid gets the last of the way aside; and leaves it
UNHURRIED = .028                # the part of its way aside that hair goes in one key, at the most: it is laid there, and does not swing
SHALLOW = .05                   # metres of cloth over a hand that it is lifted through; under more it has to go another way
BESIDE = 15                     # keys from those the left hand bears at in which it goes round what is worn, and not up out of it
UNROLL = 45                     # keys over which the arm bones leave the roll about their own length that Sit gives them
REFINED = ((.025, .2), (.025, .2), (.012, .1))         # metres and radians of the grids that ease an arm off what it touches, one after the other
LIFTED = 11                     # keys in which it is all the way up
FASTEST = .08                   # metres an elbow may go from one key solved to the next
LIFTS = .1                     # the part of a hand's way in which it only goes up or down
EARLY = 6                       # keys before it bears that the hand is about there
TURNED = 2.0                    # what an elbow that swings a radian between two looks at a planted hand costs
EASY = .95                      # the part of its length an arm that carries weight is stretched to at the most
BOW = (.06, -.12, .03)          # how far the left hand's way between lap and bed bows out: across, ahead, up
RISE = .055                     # and how high it is lifted between bed and side
HELD = 3                        # keys next to those the left hand bears at in which it does not give way
# What is tried for each person, until the arms keep clear: (seconds between which the left hand carries the trunk, how far out it swings between bed and
# side, getting up when they have woken, rolled over and pushed up, and degrees they roll, how the place for that hand is looked for). Long arms, short arms and wide bodies do not get past their
# ribs in the same way.
ROLLS = ((.50, 1.20, 1.65, 22.0), (.40, 1.10, 1.60, 8.0), (.50, 1.20, 1.65, 10.0), (.50, 1.20, 1.65, 16.0), (.40, 1.10, 1.60, 4.0))
# How a place for the left hand is looked for: keys between those looked at, and what the worst of them counts for beside all of them together.
FEW, MANY = (12, 0.0), (6, .2)
TRIALS = {"LieDown": [((.62, stop), out, None, search) for out, search in ((.28, MANY), (.28, FEW), (.20, MANY)) for stop in (1.60, 1.70, 1.50)],
          "GetUp": [((1.0, 2.1), out, roll, search) for out, search in ((.27, FEW), (.27, MANY), (.18, FEW)) for roll in ROLLS]}
# and for who none of those does for: the hand bearing earlier or later, further out or in
TRIALS["GetUp"] += [(seconds, out, roll, FEW) for seconds in ((.9, 1.9), (1.1, 2.2), (1.0, 1.8)) for out in (.33, .12) for roll in ROLLS[:3]]
CLEAR = (.022, .029)            # metres an arm may be in the trunk or the thigh for a trial to do: the first outfit, a thicker one
IN_CLOTH = .009                 # and a hand in what is worn, a skirt or a lap too, or as deep as Sit or Sleep has it
QUICK = .073                    # and a fingertip may go in one key
LIMB_MOST = .0732               # metres a knee, an elbow, a wrist or an ankle may go in one key before the move is eased there
TIP_MOST = .0741                # and the end of its middle finger, whose bone goes on a little past the skin
SLID = .0048                    # and the palm may go while it is as near the bed as that, before it lifts and once it is down
DRIFT = .02                     # how much worse than when it was recorded a recipe may measure (another machine's numbers)
JOLT = .014                     # metres the speed of an elbow, a knee, a wrist or an ankle may change from one key to the next before the move is eased there
EASED = 3                       # keys either side of such a key that are evened out
LIMBS = tuple((f"{a}_{s}", f"{b}_{s}", f"{c}_{s}") for a, b, c in (("upperarm", "lowerarm", "hand"), ("thigh", "calf", "foot")) for s, _ in SIDES)


# ----------------------------------------------------------------------------------------------------------------- the keyed states

def sitting(person):
    """Sit's first pose as a state."""
    body, sat = person.body, person.sat
    st = dict.fromkeys(NUMBERS, 0.0)
    st.update(hip=np.array(person.sit[1]), ankle=[], foot=[], knee=[])
    pelvis = body.turn_of(sat, "pelvis")
    for n, (side, _sgn) in enumerate(SIDES):
        top, mid, end = (body.head_of(sat, f"{b}_{side}") for b in ("thigh", "calf", "foot"))
        st["ankle"].append(end)
        st["foot"].append(body.turn_of(sat, f"foot_{side}"))
        st["knee"].append(pelvis.T @ person.legs[n].side_of(top, mid, end))
    return st


def _down_keys(p, sit, lie, _way):
    """Turn the hips and lean back onto the left hand, bring both legs up and along, let the shoulders and the head down, settle, shut the eyes."""
    s, edge, top = p.size, p.edge, SURFACE
    lay = lie["hip"]
    middle = np.array((0.02, (sit["hip"][1] + lay[1]) * .5 + .02, max(sit["hip"][2], lay[2]) + .02))
    turned = [rot("z", -58) @ rot("x", 16)] * 2
    ahead = [np.array((.1, -1.0, 0.0)), np.array((-.1, -1.0, 0.0))]
    look = dict(sit, look=24.0, neck=2.0, head=4.0)
    lean_on = dict(sit, lean=22.0, roll=12.0, yaw=-14.0, curl=4.0, look=14.0, neck=4.0, head=6.0, hang=1.0, hip=sit["hip"] + (0.0, .07, .012))
    swing = dict(lie, lids=0.0, tuck=0.0, lean=56.0, yaw=-58.0, roll=8.0, curl=14.0, neck=6.0, head=10.0, look=0.0, hip=middle, foot=turned, knee=ahead,
                 ankle=[np.array((-.46 * s, edge - .06, top + .15)), np.array((-.42 * s, edge + .07 + .06 * s, top + .18))])          # side by side
    lifting = dict(swing, cloth=.5, yaw=-36.0, lean=40.0, roll=12.0, curl=10.0, hip=np.array((.01, sit["hip"][1] + .14, sit["hip"][2] + .03)),
                   foot=[rot("z", -28) @ rot("x", 20)] * 2,
                   ankle=[np.array((-.08 * s, edge - .26, top - .02)), np.array((-.28 * s, edge - .14, top + .08))])
    along = dict(lie, lids=0.0, tuck=0.0, lean=56.0, roll=6.0, curl=12.0, neck=8.0, head=14.0, look=0.0,
                 ankle=[lie["ankle"][0] * (.9, 1, 1) + (0, 0, .07), lie["ankle"][1] * (.88, 1, 1) + (0, 0, .09)])
    down = dict(lie, lids=.15, lean=lie["lean"] - 3.0, curl=4.0, neck=lie["neck"] + 5.0, head=lie["head"] + 9.0, look=2.0)
    return [(0.0, sit), (.22, look), (.62, lean_on), (1.02, lifting), (1.38, swing), (1.86, along), (2.34, down), (2.70, dict(lie, lids=.45)), (3.0, lie)]


def _up_keys(p, sit, lie, way):
    """Open the eyes, roll toward the edge, push up on the left arm while the legs go over the edge and down, land the feet, sit."""
    s, edge, top = p.size, p.edge, SURFACE
    woken, turned, pushed, roll = way
    lay = lie["hip"]
    nod = 6.0 if "tail" in p.tuck else 4.0                                 # the chin comes down further where hair is under the head: it lifts off the pillow
    wake = dict(lie, lids=0.0, look=20.0, neck=lie["neck"] + 2.0, head=lie["head"] + nod)
    rolled = dict(lie, lids=0.0, tuck=.85, roll=roll, look=22.0, neck=lie["neck"] + 4.0, head=lie["head"] + 8.0, curl=10.0, hip=lay + (0.0, -.06, .015),
                  ankle=[lie["ankle"][0] * (.82, 1, 1) + (0, -.07, .05), lie["ankle"][1] * (.84, 1, 1) + (0, -.12, .09)])
    push = dict(rolled, tuck=0.0, roll=min(roll, 18.0), yaw=-62.0, lean=52.0, curl=12.0, look=4.0, neck=4.0, head=8.0,
                hip=np.array((lay[0], lay[1] - .12, max(sit["hip"][2], lay[2]) + .02)), foot=[rot("z", -58) @ rot("x", 20)] * 2,
                knee=[np.array((.1, -1.0, 0.0)), np.array((-.1, -1.0, 0.0))],
                ankle=[np.array((-.48 * s, edge - .12, top + .10)), np.array((-.54 * s, edge - .02, top + .15))])
    over_ = dict(sit, yaw=-15.0, lean=14.0, roll=10.0, curl=8.0, neck=3.0, head=5.0, hang=1.0, cloth=.4, hip=sit["hip"] + (0.0, .06, .015),
                 ankle=[sit["ankle"][0] + (-.05 * s, -.02, .06), np.array((-.17 * s, edge - .20, top - .10))])
    land = dict(sit, lean=-4.0, curl=5.0, neck=2.0, head=3.0)
    return [(0.0, lie), (woken, wake), (turned, rolled), (pushed, push), (2.05, over_), (2.55, land), (3.0, sit)]


KEYS = {"LieDown": _down_keys, "GetUp": _up_keys}


def pchip(times, values, t):
    """A smooth curve through the keys that never passes them (monotone cubic), level at both ends."""
    if t <= times[0]:
        return values[0]
    if t >= times[-1]:
        return values[-1]
    k = max(i for i in range(len(times) - 1) if times[i] <= t)

    def slope(i):
        if i in (0, len(times) - 1):
            return np.zeros_like(values[0])
        a = (values[i] - values[i - 1]) / (times[i] - times[i - 1])
        b = (values[i + 1] - values[i]) / (times[i + 1] - times[i])
        both = a * b
        return np.where(both > 0, 2 * both / np.where(np.abs(a + b) > 1e-12, a + b, 1.0), 0.0)

    h = times[k + 1] - times[k]
    u = (t - times[k]) / h
    return (values[k] * (2 * u ** 3 - 3 * u * u + 1) + slope(k) * h * (u ** 3 - 2 * u * u + u)
            + values[k + 1] * (-2 * u ** 3 + 3 * u * u) + slope(k + 1) * h * (u ** 3 - u * u))


def _in_line(turns):
    """The quaternions of turns, each on the near side of the one before."""
    out = []
    for turn in turns:
        q = lie_body.quat(turn)
        out.append(-q if out and q @ out[-1] < 0 else q)
    return out


def tracked(keys, t):
    """The state at t seconds of keyed states."""
    times = [at for at, _ in keys]
    out = {name: float(pchip(times, [np.asarray(k[name], float) for _, k in keys], t)) for name in NUMBERS}
    out["hip"] = pchip(times, [np.asarray(k["hip"], float) for _, k in keys], t)
    for name in ("ankle", "knee"):
        out[name] = [pchip(times, [np.asarray(k[name][n], float) for _, k in keys], t) for n in (0, 1)]
    out["foot"] = [lie_body.matrix(pchip(times, _in_line([k["foot"][n] for _, k in keys]), t)) for n in (0, 1)]
    return out


# ----------------------------------------------------------------------------------------------------------------- trunk and legs on the bed

def _in_bed(points, edge, level=SURFACE - SINK):
    """How far the deepest of the points is in the bed: behind its edge and under its top."""
    under = points[:, 1] > edge + .002
    return max(0.0, float(level - points[under, 2].min())) if under.any() else 0.0


def _moved(st, fix):
    hips, up, left, right = fix
    return dict(st, hip=st["hip"] + (0, 0, hips), lean=st["lean"] - up, ankle=[st["ankle"][0] + (0, 0, left), st["ankle"][1] + (0, 0, right)])


def _corrected(person, st, head_x, masks, first):
    """What a state takes to rest on the bed and not go into it: hips up, degrees the trunk comes up, each ankle up."""
    fix = np.zeros(4)
    for _ in range(12):
        points = person.body.skin(person.with_legs(_moved(st, fix))[2])
        seat = masks["seat"].copy()
        seat[seat] = points[seat, 1] > person.edge + .004
        lift = -clear_of(person, points[seat], seat) if (seat & first).any() else 0.0
        head = points[masks["head"]]
        deep = max(_in_bed(points[masks["upper"]], person.edge), _in_bed(head[np.abs(head[:, 0] - head_x) < .3], person.edge, SURFACE + PILLOW - SOFT))
        legs = [_in_bed(points[mask], person.edge) for mask in masks["legs"]]
        if abs(lift) < .001 and max(deep, *legs) < .0006:
            break
        fix += (lift, min(8.0, deep * 160), 1.15 * legs[0], 1.15 * legs[1])
    return fix


def _spread(values, reach=SPREAD):
    """What covers every one of a row of corrections, evened out."""
    n = len(values)
    wide = np.array([values[max(0, k - reach):k + reach + 1].max() for k in range(n)])
    return np.array([wide[max(0, k - reach):k + reach + 1].mean() for k in range(n)])


def _smooth(values, sigma=2.5):
    """Evened out along the first axis, its ends kept."""
    reach = int(3 * sigma)
    kernel = np.exp(-.5 * (np.arange(-reach, reach + 1) / sigma) ** 2)
    n = len(values)
    out = np.array(values, float)
    for k in range(1, n - 1):
        r = min(reach, k, n - 1 - k)
        part = kernel[reach - r:reach + r + 1]
        out[k] = np.tensordot(part / part.sum(), values[k - r:k + r + 1], axes=(0, 0))
    return out


def cloth_shares(name, t):
    """How much of its lying and of its drawn-up shape hanging cloth has at t seconds: the drawn-up one while the knees are up, then the lying one."""
    if name == "LieDown":
        along = _ease((t - 1.45) / .6)
        return along, _ease((t - .85) / .40) * (1.0 - along)
    up = _ease((t - .50) / .60)
    return 1.0 - up, up * (1.0 - _ease((t - 1.60) / .40))


def drawn_up(person, lie):
    """The state in LieDown with the knees highest."""
    keys = _down_keys(person, sitting(person), lie, None)
    return tracked(keys, 1.2)


def trunk_states(person, name, lie, way):
    """The state at every key of a move, on the bed all the way."""
    keys = KEYS[name](person, sitting(person), lie, way)
    body = person.body
    first = (body.mesh == 0) & ~body.worn & ~body.loose
    masks = {"seat": body.of("pelvis", "thigh") & ~body.loose, "head": body.of("Head", "Eye", "neck") & first,
             "upper": body.of("spine", "clavicle", "upperarm", "Head", "neck") & first,
             "legs": [body.of(f"calf_{s}", f"foot_{s}", f"ball_{s}") & ~body.loose for s, _ in SIDES]}
    masks["upper"] &= ~body.of("upperarm")
    head_x = head_place(person, lie)[0]
    states = [tracked(keys, k / FPS) for k in range(COUNT + 1)]
    fixes = np.array([_corrected(person, st, head_x, masks, first) for st in states])
    ends = np.array([min(1.0, k / END, (COUNT - k) / END) for k in range(COUNT + 1)])
    seated = np.array([min(1.0, (k if name == "LieDown" else COUNT - k) / END) for k in range(COUNT + 1)])       # lying, the hips are right as they are
    fixes = np.stack([_smooth(fixes[:, 0]) * seated, *(_spread(fixes[:, i]) * ends for i in (1, 2, 3))], axis=1)
    states = [_moved(st, fix) for st, fix in zip(states, fixes)]
    if body.drawn is not None:
        for k, st in enumerate(states):
            st["cloth"], st["drawn"] = cloth_shares(name, k / FPS)
    if "tail" in person.tuck:
        _lay_tail(person, name, states, head_x)
    return states


def _lay_tail(person, name, states, head_x):
    """How far aside a tail of hair is at each state. A ponytail turns there with the head; a braid hangs until it meets the bed, lies down along it as the
    head comes nearer, and is all the way aside only with the head on the pillow."""
    if person.tuck["tail"]["axis"] == "y":
        for k, st in enumerate(states):
            t = k / FPS
            st["tuck"] = _ease((t - LAIN[0]) / LAIN[1]) if name == "LieDown" else 1.0 - _ease((t - TAKEN[0]) / TAKEN[1])
    least = np.array([_tail_share(person, st, head_x) for st in states])
    apart = np.abs(np.arange(len(states))[:, None] - np.arange(len(states)))
    shares = _spread((least[None] - UNHURRIED * apart).max(axis=1), 4)
    for st, share in zip(states, shares):
        st["tuck"] = max(st["tuck"], float(share))


def head_place(person, lie):
    """The middle of the sleeping head."""
    body = person.body
    return body.skin(person.with_legs(lie)[2], body.of("Head")).mean(axis=0)


def _tail_share(person, st, head_x):
    """The least a braid or ponytail has to be out of the way at a state for it not to be in the bed."""
    body = person.body
    for share in np.arange(st["tuck"], 1.0001, .04):
        points = body.skin(person.with_legs(dict(st, tuck=share))[2], body.worn)
        pillow = np.abs(points[:, 0] - head_x) < .3
        if _in_bed(points[~pillow], person.edge) < .004 and _in_bed(points[pillow], person.edge, SURFACE + PILLOW - SOFT) < .004:
            return share
    return 1.0


# ----------------------------------------------------------------------------------------------------------------- where the hands have to be

class Goals:
    """Where one hand has to be at every key: wrist, hand turn and the way the elbow points by choice (world), its digits, whether it may give way and whether it bears."""

    def __init__(self):
        self.wrist, self.hand, self.side, self.digits, self.free = [], [], [], [], []
        self.planted = None


def _ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (6 * u - 15) + 10)


def _stages(name, n, trial, plant):
    """What a hand does from when to when (seconds), and how far each of its two ways between bows out (across, ahead, up)."""
    down = name == "LieDown"
    if n:
        if down:
            return [("sit", 0.0, .15), ("hover", .85, 2.10), ("lie", 2.75, 3.0)], ((-.05, -.08, .02), (0, 0, 0))
        return [("lie", 0.0, .35), ("hover", .85, 2.05), ("sit", 2.95, 3.0)], ((0, 0, 0), (-.05, -.08, .02))
    bears = ("plant", *plant[3])
    if down:
        return [("sit", 0.0, .10), bears, ("lie", 2.75, 3.0)], (BOW, (0, -trial[1], RISE))
    return [("lie", 0.0, .12), bears, ("sit", 2.95, 3.0)], ((0, -trial[1], RISE), BOW)


def _on_the_way(here, there, stage, following, t, rise):
    """Where a hand is at t seconds between two stages: here and there are where they have it."""
    kind, _from, until = stage
    part = (t - until) / (following[1] - until)
    u = _ease((part - LIFTS * (kind == "plant")) / (1 - LIFTS))               # a palm is lifted before it goes, and comes to its place before it is put down
    up = _ease((t - until) * FPS / LIFTED) * _ease((following[1] - t) * FPS / LIFTED)
    wrist = here[0] + (there[0] - here[0]) * u + rise * (*[math.sin(math.pi * u) ** 2] * 2, up)
    return wrist, mix(here[1], there[1], u), unit(here[2] * (1 - u) + there[2] * u), {b: mix(here[3][b], there[3][b], u) for b in here[3]}


def goals(person, name, n, posed, lie, trial, plant=None):
    """The way of hand n (0 left, 1 right) through a move."""
    body = person.body
    sat = _rest_of(person, SIDES[n][0])
    asleep = _in_trunk(person, posed_asleep(person, lie), lie["arms"][n][:4])
    chest, back = (body.number[b] for b in ("spine_03", "spine_02"))
    out = Goals()
    out.planted = np.zeros(COUNT + 1, bool)
    if n:
        plant = None                  # only the left hand is planted
    elif plant is None:
        plant = _planted(person, name, posed, trial[0], trial[3])
    out.plant = plant
    stages, rises = _stages(name, n, trial, plant)
    if plant:
        out.planted[round(plant[3][0] * FPS):round(plant[3][1] * FPS) + 1] = True
    held = {"sit": lambda k: _seated_hand(person, sat, posed[k]), "plant": lambda k: _leaning(posed[k], plant, chest),
            "lie": lambda k: _carried(posed[k], asleep, back) if n else lie["arms"][0][:4], "hover": lambda k: _hovering(posed[k], asleep, back, person.size)}
    for k in range(COUNT + 1):
        t = k / FPS
        i = max(j for j, stage in enumerate(stages) if stage[1] <= t)
        here, between = held[stages[i][0]](k), t > stages[i][2] and i + 1 < len(stages)
        if between:
            here = _on_the_way(here, held[stages[i + 1][0]](k), stages[i], stages[i + 1], t, np.array(rises[i]) * person.size)
        out.free.append(0 < k < COUNT and (between or stages[i][0] in ("hover", "sit")))
        for row, value in zip((out.wrist, out.hand, out.side, out.digits), here):
            row.append(value)
    return out


def _rest_of(person, side):
    """The seated arm, carried by the hips: (wrist, hand, elbow's way, digits)."""
    body, sat = person.body, person.sat
    top, mid, end = (body.head_of(sat, f"{b}_{side}") for b in ("upperarm", "lowerarm", "hand"))
    arm = person.arms["lr".index(side)]
    digits = {name: person.sit[0][name] for name in lie_body.digit_bones(side)}
    return end, body.turn_of(sat, f"hand_{side}"), arm.limb.side_of(top, mid, end), digits


def _seated_hand(_person, sat, _posed):
    """On the thigh as Sit has it."""
    return sat


def posed_asleep(person, lie):
    return person.with_legs(lie)[2]


def _in_trunk(person, posed, arm):
    """A hand's place, turn and elbow's way as the back's middle carries them."""
    i = person.body.number["spine_02"]
    wrist, hand, side, digits = arm
    own = posed.turned[i].T
    return own @ (wrist - posed.heads[i]), own @ hand, own @ side, digits


def _carried(posed, arm, i):
    turn = posed.turned[i]
    return posed.heads[i] + turn @ arm[0], turn @ arm[1], turn @ arm[2], arm[3]


def _hovering(posed, arm, i, size):
    """Over the belly, off it a hand's breadth, to its own side."""
    wrist, hand, _side, digits = _carried(posed, (arm[0] + np.array((-.03, -.07, 0.0)) * size, arm[1], arm[2], arm[3]), i)
    return wrist, hand, unit(posed.turned[i] @ np.array((-.7, .3, 0.0)) + (0, 0, -.8)), digits                # the elbow hangs


def _palms(person, name):
    """The ways a palm may lie on the mattress, its fingers away from the body, and the places for each: (yaw, hand turn, digits, points from the wrist,
    [wrist])."""
    s = person.size
    # getting up, the hand pushes off beside the hip or the ribs, near where it lay; sitting, it reaches back
    down = name == "LieDown"
    west, far_side = (.20, math.inf) if down else (-.04, person.pillow[1] - .15 * s)
    for yaw in (-15.0, 15.0, 45.0) if down else (-75.0, -45.0, -15.0, 15.0):
        hand = rot("z", yaw)
        digits, height = drape_flat(person, hand)
        shape = person.arms[0].digits_at(digits) @ hand.T
        front = float(shape[:, 1].min())
        rows = [y for y in np.arange(.02, .50, .05) * s + person.edge - front if y < far_side]
        yield yaw, hand, digits, shape, [np.array((x, y, height)) for x in np.arange(west, .66, .06) * s for y in rows]


def _borne(person, tops, wrist, start, stop):
    """The keys between start and stop in which the arm reaches a wrist with ease, the longest run of them (None: too few)."""
    easy = np.flatnonzero(np.linalg.norm(tops[start:stop + 1] - wrist, axis=1) < EASY * person.reach) + start
    return max(np.split(easy, np.flatnonzero(np.diff(easy) > 1) + 1), key=len) if len(easy) >= 24 else None


def _bearing(person, palm, looks, base, best, search):
    """What it costs the arm to bear on a planted hand at some keys: palm (wrist, hand turn, digits, keys it bears); looks: (key, trunk, points, shoulder).
    It stops where it is over the best."""
    body, arm = person.body, person.arms[0]
    wrist, hand, digits, span = palm
    head = np.flatnonzero(body.of("Head") & (body.mesh == 0))[::6]
    (step, wary), cost, total, worst = search, base, None, 0.0
    for k, trunk, points, top in looks:
        if cost >= best:
            break
        if not span[0] - EARLY <= k <= span[-1]:
            continue
        way = _leaning(trunk, (wrist, hand, digits), body.number["spine_03"])[2]
        line = unit(wrist - top)
        first = across(way, line)
        sides = first * np.cos(ELBOWS)[:, None] + np.cross(line, first) * np.sin(ELBOWS)[:, None]
        found = _cost(person, arm, top, np.tile(wrist, (SWIVELS, 1)), hand, sides, digits, trunk, points, head)[0]
        worst = max(worst, float(found.min()))
        before = 0.0 if total is None else (total[None] + TURNED * (ELBOWS[:, None] - ELBOWS[None]) ** 2).min(axis=1)       # the elbow goes from where it was
        total = before + found + .25 * (ELBOWS / .7) ** 2
        cost = base + float(total.min()) * step / len(span) + wary * worst           # one bad key is seen, however good the others are
    return cost


def _planted(person, name, posed, bears, search):
    """The place on the mattress where the left hand carries the trunk, by what the arm has to do at every key it does: (wrist, hand turn, digits, (from,
    until) in seconds). It may bear for less than `bears` has it, where the arm is too short to reach the bed from an upright back."""
    start, stop = (round(t * FPS) for t in bears)
    tops = np.array([pose.heads[person.arms[0].bones[0]] for pose in posed])
    looks = [(k, posed[k], person.body.skin(posed[k]), tops[k]) for k in range(start - EARLY, stop + 1, search[0])]
    best = (math.inf,)
    for yaw, hand, digits, shape, wrists in _palms(person, name):
        for wrist in wrists:
            span = _borne(person, tops, wrist, start, stop)
            if span is None or (bed_under(person, shape + wrist) > SURFACE).any():
                continue
            base = 6.0 * (1 - (len(span) - 1) / (stop - start)) + abs(yaw - 15) * .004
            cost = _bearing(person, (wrist, hand, digits, span), looks, base, best[0], search)
            if cost < best[0]:
                best = cost, wrist, hand, digits, (span[0] / FPS, span[-1] / FPS), yaw
    print("%s: the left hand planted at %.2f %.2f from %.2f to %.2f s, cost %.2f" % (name, *best[1][:2], *best[4], best[0]), flush=True)
    return best[1:]


def _leaning(posed, plant, i):
    """The planted hand, the elbow pointing back and out from the trunk."""
    way = posed.turned[i] @ np.array((.45, .9, 0.0))
    return plant[0], plant[1], unit(way * (1, 1, .2)), plant[2]


# ----------------------------------------------------------------------------------------------------------------- the arms through a move

def _gives(sgn):
    """How far a hand may give way (metres of a grown person; first: across to its own side, ahead, up, as the chest has them)."""
    out = [(0, 0, 0)]
    for far in (.04, .08, .13):
        out += [(far, 0, 0), (0, far, 0), (0, 0, far), (far * .7, far * .7, 0), (0, far * .7, far * .7), (far * .7, 0, far * .7)]
    return np.array([(sgn * a, -b, c) for a, b, c in out])


def _through(person, n, way, posed):
    """How each key's hand gives way and where the elbow points: [(give, elbow's way)] for every key."""
    arm, body = person.arms[n], person.body
    side, sgn = SIDES[n]
    ks = sorted({*range(0, COUNT + 1, STEP), COUNT})
    gives = _gives(sgn) * person.size
    costs, places = [], []
    chest = body.number["spine_03"]
    head = np.flatnonzero(body.of("Head") & (body.mesh == 0))[::3]
    for k in ks:
        top = posed[k].heads[body.number[f"upperarm_{side}"]]
        fixed = not way.free[k]
        offered = gives[:1] if fixed else gives @ posed[k].turned[chest].T
        offered = np.array(offered)
        wrists = np.repeat(way.wrist[k] + offered, SWIVELS, axis=0)
        line = unit(wrists - top)
        first = across(np.broadcast_to(way.side[k], line.shape), line)
        turn = np.tile(ELBOWS, len(offered))[:, None]
        sides = first * np.cos(turn) + np.cross(line, first) * np.sin(turn)
        cost, elbow = _cost(person, arm, top, wrists, way.hand[k], sides, way.digits[k], posed[k], body.skin(posed[k]), head)
        off = np.abs(turn[:, 0])
        cost += .25 * (off / .7) ** 2 + .4 * (np.linalg.norm(np.repeat(offered, SWIVELS, axis=0), axis=1) / (.06 * person.size)) ** 2
        if k in (0, COUNT):
            cost = np.where(off < 1e-6, 0.0, 1e9)
        costs.append(cost)
        places.append((np.repeat(offered, SWIVELS, axis=0), turn[:, 0], elbow - top))
    chosen = _cheapest(costs, places, person.size)
    give = np.array([places[i][0][c] for i, c in enumerate(chosen)])
    angle = [places[i][1][c] for i, c in enumerate(chosen)]
    every = np.arange(COUNT + 1)
    give = _smooth(np.stack([np.interp(every, ks, give[:, i]) for i in range(3)], axis=1), 3.0)
    angle = _smooth(np.interp(every, ks, angle), 4.0)
    worst = max(costs[i][c] for i, c in enumerate(chosen))
    print("  arm %s: dearest key %.1f, gives way up to %.3f, elbow up to %.0f degrees" % (side, worst, np.linalg.norm(give, axis=1).max(), np.degrees(np.abs(angle)).max()), flush=True)
    room = _room(np.array(way.free), way.planted)
    give *= room[:, None]
    for far, bent in REFINED:                                             # what is left between the keys solved, and where the way was evened out
        more, turn = _refined(person, arm, way, posed, (give, angle, room), head, (far * person.size, bent))
        give += more * room[:, None]
        angle += turn
    for _ in range(3):                                                    # up out of the bed and the clothes
        up = _spread(np.array([_sunk(person, arm, way, posed[k], k, give[k], angle[k]) for k in every])) * room
        if up.max() < .002:
            break
        give[:, 2] += up
    return give, angle


def _room(free, planted):
    """How much each key's hand may give way: not where it is held, and little just before and after, longer where it bears."""
    held = [(np.flatnonzero(where), keys) for where, keys in ((~free, 0), (planted, HELD))]
    return np.array([min(_ease((np.abs(at - k).min() - keys) / (5 + keys)) if len(at) else 1.0 for at, keys in held) for k in range(len(free))])


def _refined(person, arm, way, posed, now, head, by):
    """What each key's give and elbow should change by for the arm to touch less, of a small grid of changes, changing little from key to key."""
    give, angle, room = now
    steps = np.array(sorted(itertools.product((0, -1, 1), repeat=3), key=lambda d: sum(map(abs, d))), float) * by[0]
    turns = np.array((-2, -1, 0, 1, 2)) * by[1]
    change, bent = np.repeat(steps, len(turns), axis=0), np.tile(turns, len(steps))
    ks = [*range(0, COUNT + 1, 2)]
    away = (np.linalg.norm(change, axis=1) / (.05 * person.size)) ** 2 + (bent / .6) ** 2
    apart = (np.linalg.norm(change[:, None] - change[None], axis=2) / (.012 * person.size)) ** 2 + ((bent[:, None] - bent[None]) / .12) ** 2
    total, back = None, []
    for k in ks:
        top = posed[k].heads[arm.bones[0]]
        wrists = way.wrist[k] + give[k] + change * room[k]
        line = unit(wrists - top)
        first = across(np.broadcast_to(way.side[k], line.shape), line)
        at = (angle[k] + bent)[:, None]
        cost = away + _cost(person, arm, top, wrists, way.hand[k], first * np.cos(at) + np.cross(line, first) * np.sin(at), way.digits[k], posed[k],
                            person.body.skin(posed[k]), head)[0]
        if k in (0, COUNT):                                               # the clips before and after hold these
            cost = np.where(away < 1e-9, 0.0, 1e9)
        if total is None:
            total = cost
            continue
        sums = total[None] + apart
        back.append(sums.argmin(axis=1))
        total = sums.min(axis=1) + cost
    row = [int(total.argmin())]
    for came in reversed(back):
        row.append(int(came[row[-1]]))
    row = row[::-1]
    every = np.arange(COUNT + 1)
    more = np.stack([np.interp(every, ks, change[row, i]) for i in range(3)], axis=1)
    return _smooth(more, 2.5), _smooth(np.interp(every, ks, bent[row]), 2.5)


def _sunk(person, arm, way, pose, k, give, angle):
    """How far up a hand has to go for its arm to come out of the bed (twice what the elbow is in it) and out of what is worn at one key."""
    top = pose.heads[arm.bones[0]]
    wrist = way.wrist[k] + give
    line = unit(wrist - top)
    first = across(way.side[k], line)
    side = first * math.cos(angle) + np.cross(line, first) * math.sin(angle)
    fore, high, _swing, _twist, _mid, end = tried_all(arm, top, wrist[None], way.hand[k], side[None])
    parts = ((np.concatenate((fore[0], high[0])), 1.6), (arm.digits_at(way.digits[k]) @ way.hand[k].T + end[0], 1.0))
    out = max(share * np.where(p[:, 1] > person.edge + .002, bed_under(person, p) - SINK - p[:, 2], 0).max() for p, share in parts)
    bears = way.planted[max(0, k - BESIDE):k + BESIDE + 1].any()                       # beside the skirt then: up would be into it
    return out if bears else max(out, _covered(person, pose, parts[1][0]))


def _covered(person, pose, hand):
    """How far up a hand has to go to come out of what is worn, where that is the short way out."""
    points, out = person.body.skin(pose), 0.0
    for piece in person.body.worn_on():
        far = lie_body.over_by(hand[lie_body.sunk(hand, points[piece]) > INSIDE], points[piece])
        out = max(out, float(far[far < SHALLOW].max(initial=0.0)))
    return out


def _cost(person, arm, top, wrists, hand, sides, digits, posed, points, head):
    """What each of a stack of wrists and elbow ways costs."""
    body = person.body
    fore, high, swing, twist, mid, end = tried_all(arm, top, wrists, hand, sides)
    shape = arm.digits_at(digits) @ hand.T
    hands = shape[None] + end[:, None]
    both = np.concatenate((fore, hands), axis=1)
    count = len(wrists)
    cost = np.zeros(count)
    for faces in (body.faces_of(0, "pelvis", "spine"), body.faces_of(0, "thigh_l"), body.faces_of(0, "thigh_r")):
        cost += 2 * over(lie_body.inside(both.reshape(-1, 3), points[faces]).reshape(count, -1).max(axis=1), INSIDE)
    places, which = np.unique(end.round(5), axis=0, return_inverse=True)       # the elbow does not move the hand
    spots = (shape[None, ::2] + places[:, None]).reshape(-1, 3)
    for piece in body.worn_on():
        cost += 2 * over(lie_body.sunk(spots, points[piece]).reshape(len(places), -1).max(axis=1), INSIDE)[which.reshape(-1)]
    for part in (both, high):
        deep = np.where(part[:, :, 1] > person.edge + .002, bed_under(person, part) - SINK * .6 - part[:, :, 2], 0).max(axis=1)
        cost += (np.clip(deep, 0, None) / .004) ** 2
    near = np.linalg.norm(hands[:, ::3, None] - points[head][None, None], axis=3).min(axis=(1, 2))
    cost += (np.clip(.07 - near, 0, None) / .015) ** 2
    missed = np.linalg.norm(end - wrists, axis=1)
    upper = arm.limb.solve(top, wrists, sides)[0]                              # an upper arm is not wrung about its own length
    _, wrung = lie_body.off_line(np.broadcast_to(body.turn_of(posed, f"clavicle_{arm.side}"), upper.shape), upper, arm.limb.mid - arm.limb.top)
    cost += (np.clip(wrung - WRUNG, 0, None) / 20) ** 2
    return cost + (np.clip(swing - 75, 0, None) / 15) ** 2 + (np.clip(twist - TWIST, 0, None) / 20) ** 2 + (missed / .004) ** 2, mid


def bed_under(person, points):
    """How high the mattress, or the pillow on it, is at some points."""
    x, y = person.pillow
    on = (np.abs(points[..., 0] - x) < PILLOW_SIZE[0]) & (np.abs(points[..., 1] - y) < PILLOW_SIZE[1])
    return SURFACE + PILLOW * on


def _cheapest(costs, places, size):
    """The row of choices, one a key, that costs least with what changes from one to the next."""
    total, back = costs[0], []
    for i in range(1, len(costs)):
        gone = np.linalg.norm(places[i][2][:, None] - places[i - 1][2][None], axis=2) / size                      # of the elbow, against the shoulder
        step = np.clip(gone / .03 - .5, 0, None) ** 2 * 1.2 + (np.clip(gone - FASTEST, 0, None) / .01) ** 2 * 40            # so fast it would pass through things unseen
        step += (np.linalg.norm(places[i][0][:, None] - places[i - 1][0][None], axis=2) / (.02 * size)) ** 2 * .4
        step += ((places[i][1][:, None] - places[i - 1][1][None]) / .45) ** 2 * 1.2
        sums = total[None] + step
        came = sums.argmin(axis=1)
        back.append(came)
        total = sums[np.arange(len(came)), came] + costs[i]
    row = [int(total.argmin())]
    for came in reversed(back):
        row.append(int(came[row[-1]]))
    return row[::-1]


# ----------------------------------------------------------------------------------------------------------------- a whole move

def move(person, name, lie, asleep, recipe=None):
    """([(turns, hips, slides)] of every key of LieDown or GetUp, the recipe that gave them). With a recipe, the move is made from it and measured, and it
    is an error if it no longer passes. Without one the trials are searched: the first whose arms keep clear, or the best. asleep: the same for the first
    pose of Sleep."""
    person.pillow = head_place(person, lie)[:2]
    best = None
    for trial in [recipe["trial"]] if recipe else TRIALS[name]:
        poses, planted, plant = _tried(person, name, lie, asleep, trial, recipe and _recorded(person, recipe["plant"]))
        worst = max(_faults(person, poses, 0 if name == "LieDown" else COUNT), _slid(person, poses, planted))
        print("  tried %s: %.2f of what an arm may" % (trial, worst), flush=True)
        if best is None or worst < best[0]:
            best = worst, poses, planted, trial, plant
        if worst <= 1.0:
            break
    worst, poses, planted, trial, (wrist, _hand, _digits, span, yaw) = best
    poses = _eased(person, poses, planted)                                # what is keyed is held to the same limits as what was tried
    eased = max(_faults(person, poses, 0 if name == "LieDown" else COUNT), _slid(person, poses, planted))
    print("  %s as keyed: %.2f of what an arm may" % (name, eased), flush=True)
    if recipe and max(worst, eased) > max(1.0, recipe["worst"]) + DRIFT:
        raise ValueError(f"{name}: the recorded recipe no longer passes ({max(worst, eased):.2f} of what an arm may); search again (build_site_assets.py --search-lie)")
    if not recipe and max(worst, eased) > 1.0:
        print(f"WARNING: {name}: NO TRIAL KEEPS WITHIN THE LIMITS, the best is at {max(worst, eased):.2f} of what an arm may", flush=True)
    found = {"trial": trial, "plant": [yaw, *map(float, wrist), *map(float, span)], "worst": round(float(max(worst, eased)), 3)}
    return poses, found


def _recorded(person, plant):
    """A recorded place for the left hand as _planted gives it."""
    yaw, x, y, z, start, stop = plant
    hand = rot("z", yaw)
    return np.array((x, y, z)), hand, drape_flat(person, hand)[0], (start, stop), yaw


def _jolts(person, poses, limb):
    """By how much the speed of a limb's middle joint or end changes at each key, the more of the two."""
    body = person.body
    at = np.array([body.pose(*pose).heads[[body.number[name] for name in limb[1:]]] for pose in poses])
    speed = np.linalg.norm(np.diff(at, axis=0), axis=2)
    out = np.zeros(len(poses))
    if body.keeps_out or body.loose.any():                             # and of any place of its skin and what is worn on it: it may turn about its own length
        skin = body.of(*limb[:2]) & ~body.loose & (body.mesh == 0)
        on = np.array([body.skin(body.pose(*pose), skin) for pose in poses])
        speed = np.concatenate((speed, np.linalg.norm(np.diff(on, axis=0), axis=2)), axis=1)
    out[1:-1] = np.abs(np.diff(speed, axis=0)).max(axis=1)
    return out


def _speeds(person, poses, limb):
    """The metres a limb's middle joint or end goes into or out of each key, the more of the two; a fingertip's count for the less, as it may go faster."""
    body = person.body
    posed = [body.pose(*pose) for pose in poses]
    at = np.array([pose.heads[[body.number[name] for name in limb[1:]]] for pose in posed])
    speed = np.linalg.norm(np.diff(at, axis=0), axis=2).max(axis=1)
    if body.loose.any() and limb[2].startswith("hand"):                # the Nordics only
        finger = np.flatnonzero(body.of(f"middle_03{limb[2][-2:]}") & (body.mesh == 0))
        tip = finger[[np.linalg.norm(body.points[finger] - body.heads[body.number[limb[2]]], axis=1).argmax()]]
        ends = np.array([body.skin(pose, tip)[0] for pose in posed])
        speed = np.maximum(speed, np.linalg.norm(np.diff(ends, axis=0), axis=1) * LIMB_MOST / TIP_MOST)
    return np.maximum(np.r_[speed, 0.0], np.r_[0.0, speed])


def _eased(person, poses, planted):
    """A limb that jumps in speed (it straightens all at once, or its elbow swings round into the pose the next clip begins with) is evened out over
    the keys next to the jump. The first and last key stay, and so does the left arm where its hand bears."""
    for limb in LIMBS:
        held = planted if limb[2] == "hand_l" else np.zeros(len(poses), bool)
        for _ in range(40):
            fast = _speeds(person, poses, limb) > (LIMB_MOST if person.body.loose.any() else math.inf)
            near = np.flatnonzero((_jolts(person, poses, limb) > JOLT) | fast)
            keys = sorted({k for at in near for k in range(at - EASED, at + EASED + 1) if 0 < k < COUNT and not held[k]})
            if not keys:
                break
            evened = {k: {bone: _between(*(poses[j][0].get(bone, np.eye(3)) for j in (k - 1, k, k + 1))) for bone in limb} for k in keys}
            for k in keys:
                poses[k] = ({**poses[k][0], **evened[k]}, *poses[k][1:])
    return poses


def _between(before, here, after):
    """A turn evened with the one before it and the one after."""
    return mix(mix(before, after, .5), here, .5)


def _faults(person, poses, sits):
    """The worst of how deep an arm goes into trunk or thigh and how fast a fingertip goes, each against what it may. A wide body sits with its arms in its
    sides, and may keep them there."""
    body = person.body
    places = [(np.flatnonzero((body.mesh == mesh) & body.of(f"lowerarm_{side}", f"hand_{side}", *lie_body.digit_bones(side))), body.faces_of(mesh, *part), CLEAR[min(mesh, 1)])
              for mesh in range(int(body.mesh.max()) + 1) for side, _ in SIDES for part in (("pelvis", "spine"), (f"thigh_{side}",))]
    places = [place for place in places if len(place[0]) and len(place[1])]
    hands = [np.flatnonzero((body.mesh == 0) & body.of(f"hand_{side}", *lie_body.digit_bones(side))) for side, _ in SIDES]
    tips = [body.number[f"{digit}_03_{side}"] for digit in ("index", "pinky") for side, _ in SIDES]
    deep, ends = [], []
    for pose in poses:
        posed = body.pose(*pose)
        points = body.skin(posed)
        deep.append([lie_body.inside(points[arm], points[faces]).max() for arm, faces, _ in places]
                    + [max(lie_body.sunk(points[hand], points[piece]).max() for piece in body.worn_on()) for hand in hands])
        ends.append(posed.heads[tips])
    deep = np.array(deep)
    may = np.maximum([limit for *_, limit in places] + [IN_CLOTH] * 2, deep[sits] + .002)
    may[-2:] = np.maximum(may[-2:], deep[COUNT - sits][-2:] + .002)              # a hand lies on a sleeper's belly as deep as Sleep has it
    return max(float((deep / may).max()), float(np.linalg.norm(np.diff(ends, axis=0), axis=2).max()) / QUICK)


def _slid(person, poses, planted):
    """How far the left palm goes along the bed in the keys around those it bears at in which it is still on it, against what it may."""
    body = person.body
    palm = body.of("hand_l", "thumb_01_l") & (body.mesh == 0)
    points = [body.skin(body.pose(*pose), palm) for pose in poses]
    down = [abs(float(p[:, 2].min()) - SURFACE) < SLID + .0006 for p in points]
    first, last = np.flatnonzero(planted)[[0, -1]]
    while first > 0 and down[first - 1]:
        first -= 1
    while last < COUNT and down[last + 1]:
        last += 1
    places = np.array([p[:, :2].mean(axis=0) for p in points[first:last + 1]])
    return float(np.linalg.norm(places - places[len(places) // 2], axis=1).max()) / SLID


def _tried(person, name, lie, asleep, trial, plant=None):
    """The whole move as one of TRIALS has it, at which keys the left hand bears, and the place it bears on."""
    states = trunk_states(person, name, lie, trial[2])
    parts = [person.with_legs(st) for st in states]
    posed = [part[2] for part in parts]
    planted = None
    for n, arm in enumerate(person.arms):
        way = goals(person, name, n, posed, lie, trial, plant)
        if n == 0:
            planted, place = way.planted, way.plant
        give, angle = _through(person, n, way, posed)
        sits = 0 if name == "LieDown" else COUNT
        roll = arm.rolled(person.sat, posed[sits], way.wrist[sits], way.hand[sits], way.side[sits])
        for k in range(COUNT + 1):
            share = 1 - _ease(abs(k - sits) / UNROLL)
            arm.put(parts[k][0], posed[k], way.wrist[k] + give[k], way.hand[k], way.side[k], way.digits[k], angle[k], [mix(np.eye(3), turn, share) for turn in roll])
    out = [(turns, st["hip"], slides) for (turns, slides, _), st in zip(parts, states)]
    ends = {"LieDown": (person.sit, asleep), "GetUp": (asleep, person.sit)}[name]
    return [_faded(out[k], ends, k, name) for k in range(COUNT + 1)], planted, place


def _faded(pose, ends, k, name):
    """A pose near an end of a move brought into the pose the next clip begins with."""
    turns, hips, slides = pose
    before, after = (END, END // 2) if name == "LieDown" else (END // 2, END)       # longer where it meets Sit
    for goal, far, reach in ((ends[0], k, before), (ends[1], COUNT - k, after)):
        share = _ease(far / reach)
        if share >= 1.0:
            continue
        there, place = goal[0], goal[1]
        slid = goal[2] if len(goal) > 2 else {}
        turns = {bone: mix(there.get(bone, np.eye(3)), turns.get(bone, np.eye(3)), share) for bone in {*turns, *there}}
        hips = place + (hips - place) * share
        slides = {bone: slid.get(bone, np.zeros(3)) * (1 - share) + slides.get(bone, np.zeros(3)) * share for bone in {*slides, *slid}}
    return turns, hips, slides
