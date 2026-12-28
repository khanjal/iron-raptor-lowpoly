"""How one person lies asleep on the back, solved from their own body (lie_body.py): hips and back on the mattress, the head on the pillow, heels and calves
down, the left arm beside the body, the right hand on the belly with its fingers along it.

A state is how the trunk and the legs are: `hip` where the pelvis starts; yaw, lean (back), roll, curl (forward), neck and head (nodding), look, in
degrees; and per leg `ankle`, `foot` (a turn) and `knee` (the way it points, carried by the pelvis). Arms are solved apart: `Arm`."""

import itertools
import math

import numpy as np

import lie_body
import lie_cloth
from lie_body import DIGITS, DRAWN, LYING, SIDES, across, rot, unit

SURFACE = 0.45                  # the lying surface in the clips, metres: Sit's seat (gp_seat.SEAT_TOP)
PILLOW = 0.08                   # the pillow's top over it
INTO = 0.40                     # from the bed's side edge to the middle of the sleeper
SINK = .008                     # how far the lowest of what bears weight goes into the mattress
THICK_SINK = .014               # the same for a second outfit with more on its back
HEAD_SINK = .020                # and the back of the head, hair and all, into the pillow
HAT_SINK = .022                 # and a hat: the pillow gives round a rim
HAND_SINK = .003                # and a palm
HEEL_SINK = .007                # and the heel of a hand in the cloth of the belly
FACE = 12.0                     # degrees the sleeping face is tipped toward the feet from straight up
LOOK = 9.0                      # and turned toward the edge
NECK = (-20.0, 36.0)            # degrees the neck may bend for the head to rest
NOD = (-12.0, 40.0)             # and the face be tipped, where the neck alone does not reach: a child's large head, the thick back of a vest
ARCH = -22.0                    # and at the most the back straightens for it, an old one its stoop
LEGS_APART, TURN_OUT = (5.0, 8.0), (14.0, 30.0)      # left, right
TRIED = 40                      # this many places on the belly are tried with the fingers down
WRIST, TWIST = 40.0, 70.0       # degrees a wrist bends, and turns on the forearm, with ease
INSIDE = .004                   # metres a forearm may lie in the cloth of the trunk with ease
SPINES = (("spine_01", .3), ("spine_02", .35), ("spine_03", .35))
BREATH = {"spine_01": .7, "spine_02": .8, "spine_03": -1.5, "neck_01": -.6}      # degrees a full breath bends: the chest rises, the head stays
OFF_BACK = .05                 # how far a braid stands off the back it hangs on, against its length
DROOP = -.04                    # and how much its end is lower than its root, lying
SHRUG = 2.4                     # and lifts the shoulders
WALL = np.array(((0.0, 1.0, 0.0), (-1.0, 0.0, 0.0), (0.0, 0.0, 1.0)))            # turned to their right: the yaw of one who lies


class Person:
    """body; base: {bone: turn} of the settled rest pose (a stoop); sit: (turns, hips) of Sit's first pose; edge: the y of the bed's side edge (the bed is
    behind it); tuck: what people_tuck.py says of a hat or a tail of hair; lids: {bone: (the axis an eyelid turns
    about, degrees it has turned when shut)}."""

    def __init__(self, body, base, sit, edge, tuck, lids):
        self.body, self.base, self.sit, self.edge, self.tuck, self.lids = body, base, sit, edge, tuck, lids
        self.legs = [lie_body.Limb(body, f"thigh_{s}", f"calf_{s}", f"foot_{s}", (0, -1, 0)) for s, _ in SIDES]
        self.arms = [Arm(body, s, sgn) for s, sgn in SIDES]
        self.reach = self.arms[0].limb.a + self.arms[0].limb.b
        self.size = self.reach / .5                                     # against a grown person
        self.sat = body.pose(*sit)

    # ------------------------------------------------------------------------------------------------------------- a state -> turns

    def trunk(self, st, breath=0.0):
        """{bone: turn} of the hips, back, neck and head."""
        base = {name: self.base.get(name, np.eye(3)) for name in ("spine_01", "spine_02", "spine_03", "neck_01", "Head", "clavicle_l", "clavicle_r")}
        bends = {name: st["curl"] * part for name, part in SPINES}
        bends.update({"neck_01": st["neck"], "Head": st["head"]})
        turns = {"pelvis": rot("z", st["yaw"]) @ rot("y", st["roll"]) @ rot("x", -st["lean"])}
        for name, degrees in bends.items():
            turns[name] = rot("x", degrees + BREATH.get(name, 0.0) * breath) @ base[name]
        for name, part in (("neck_01", .4), ("Head", .6)):
            turns[name] = rot("z", st["look"] * part) @ turns[name]
        for side, sgn in SIDES:
            turns[f"clavicle_{side}"] = rot("y", -sgn * SHRUG * breath) @ base[f"clavicle_{side}"]
        for name, (axis, shut) in self.lids.items():
            turns[name] = rot(axis, shut * st["lids"])
        return turns

    def with_legs(self, st, breath=0.0):
        """(turns, slides, posed) of a state: trunk, legs, and hat or hair out of the way; the arms hang from it still unposed."""
        body = self.body
        turns = self.trunk(st, breath)
        posed = body.pose(turns, st["hip"])
        pelvis = body.turn_of(posed, "pelvis")
        for n, (side, _sgn) in enumerate(SIDES):
            upper, lower, _knee, _ankle = self.legs[n].solve(body.head_of(posed, f"thigh_{side}"), np.asarray(st["ankle"][n]), pelvis @ np.asarray(st["knee"][n]))
            turns[f"thigh_{side}"], turns[f"calf_{side}"], turns[f"foot_{side}"] = pelvis.T @ upper, upper.T @ lower, lower.T @ np.asarray(st["foot"][n])
        slides = self.tucked(turns, posed, st)
        if body.settled is not None:
            slides[LYING] = np.array((st["cloth"], 0.0, 0.0))
        if body.drawn is not None:
            slides[DRAWN] = np.array((st.get("drawn", 0.0), 0.0, 0.0))
        return turns, slides, body.pose(turns, st["hip"], slides)

    def tucked(self, turns, posed, st):
        """Put a hat or a tail of hair as far out of the pillow's way as the state has it into the turns; returns the slides."""
        share = st["tuck"]
        hat, tail, hair = (self.tuck.get(name) for name in ("hat", "tail", "hair"))
        slides = {}
        if hair:
            slides["HeadTuck"] = np.array((0.0, -hair["shift"] * share, 0.0))
        if hat:
            turns["HeadTuck"] = rot("x", hat["turn"] * share)
            slides["HeadTuck"] = np.array((0.0, -hat["shift"] * share, 0.0))
            if hat["fold"]:
                turns["BrimTuck"] = rot("x", hat["fold"] * share)
        if tail:
            self._tail(turns, slides, posed, st)
        return slides

    def _tail(self, turns, slides, posed, st):
        """A ponytail turned to one side; a braid hung from the head by its weight, and from there laid out to one side."""
        body, tail, share = self.body, self.tuck["tail"], st["tuck"]
        pivot = body.heads[body.number["HeadTuck"]]
        head, at_head = body.turn_of(posed, "Head"), body.head_of(posed, "Head")
        goal, loose = head @ rot(tail["axis"], tail["turn"]), share
        shift = 1.0
        if tail["axis"] == "y":
            goal, loose, shift = self._hung(head, body.turn_of(posed, "spine_03"), goal, share), st["hang"], share
        to = at_head + head @ (pivot - np.array((0.0, tail["shift"] * shift, 0.0)) - body.heads[body.number["Head"]])
        for name, parent in (("HeadTuck", "Head"), ("TailTuck", "spine_03")):
            own = body.turn_of(posed, parent)
            at = body.head_of(posed, parent) + own @ (pivot - body.heads[body.number[parent]])
            turns[name] = own.T @ lie_body.mix(own, goal, loose)
            slides[name] = own.T @ (to - at) * loose

    @staticmethod
    def _hung(head, chest, aside, share):
        """How a braid is turned that hangs straight down, but not into the back, or `share` of the way from there to where it lies aside."""
        back = chest @ np.array((0.0, 1.0, 0.0))
        way = -np.eye(3)[2]
        way = unit(way + max(0.0, OFF_BACK - way @ back) * back)
        along = head @ -np.eye(3)[2]
        flat = unit(aside @ -np.eye(3)[2] * (1, 1, 0) + (0, 0, DROOP))              # along the pillow, however the head is turned
        lain = lie_body.mix(np.eye(3), lie_body.between(way, flat), share) @ way
        return lie_body.between(along, lain) @ head


# ----------------------------------------------------------------------------------------------------------------- arms

class Arm:
    """One arm of a body: posed from where its wrist is, how its hand is turned and which way the elbow points."""

    def __init__(self, body, side, sgn):
        self.body, self.side, self.sgn = body, side, sgn
        self.limb = lie_body.Limb(body, f"upperarm_{side}", f"lowerarm_{side}", f"hand_{side}", (0, 1, 0))
        first = body.mesh == 0
        self.fore = np.flatnonzero(body.of(f"lowerarm_{side}") & first)
        self.upper = np.flatnonzero(body.of(f"upperarm_{side}") & first)
        self.hand = np.flatnonzero(body.of(f"hand_{side}", *[f"{d}_0{k}_{side}" for d in DIGITS for k in (1, 2, 3, 4)]) & first)
        self.bones = [body.number[n] for n in self.limb.names]
        self.wrist = body.heads[self.bones[2]]
        palm = np.flatnonzero(body.of(f"hand_{side}") & first)
        at = body.points[palm] - self.wrist
        far = sgn * at[:, 0]
        knuckles = palm[far > .035 * body_scale(body)]
        low = body.points[knuckles, 2]
        self.palm = knuckles[low < np.median(low)]                      # at rest the palms face down
        self.middle = body.points[self.palm].mean(axis=0) - self.wrist

    def digits_at(self, digits):
        """The points of the hand with its digits turned so, from the wrist, the hand as at rest."""
        body = self.body
        posed = self._hand_alone(np.eye(3), np.zeros(3), digits)
        return body.skin(posed, self.hand)

    def _hand_alone(self, turn, wrist, digits):
        body = self.body
        turned, heads = np.tile(turn, (len(body.names), 1, 1)), np.tile(np.asarray(wrist, float), (len(body.names), 1))
        base = self.bones[2]
        for i, parent in enumerate(body.parents):
            if body.names[i] in digits:
                start = base if parent == base else parent
                heads[i] = heads[start] + turned[start] @ (body.heads[i] - body.heads[start])
                turned[i] = turned[start] @ digits[body.names[i]]
        return lie_body.Posed(turned, heads)

    def solved(self, posed, wrist, hand, way, angle=0.0):
        """The world turns of the upper arm, the forearm and the hand: the elbow toward `way`, turned `angle` (radians) on about the line to the wrist."""
        top = posed.heads[self.bones[0]]
        line = unit(wrist - top)
        first = across(way, line)
        upper, lower, _mid, _end = self.limb.solve(top, wrist, first * math.cos(angle) + np.cross(line, first) * math.sin(angle))
        return upper, lower, hand

    def rolled(self, held, posed, wrist, hand, way):
        """How each bone lies about its own length in another pose (`held`) of the same arm: a clip made elsewhere rolls the bones its own way."""
        lines = (self.limb.mid - self.limb.top, self.limb.end - self.limb.mid)
        turns = self.solved(posed, wrist, hand, way)
        return [lie_body.about(line, turn.T @ self.body.turn_of(held, name)) for line, name, turn in zip(lines, self.limb.names, turns)]

    def put(self, turns, posed, wrist, hand, way, digits, angle=0.0, roll=None):
        """Put the arm into the turns of a pose whose trunk is `posed`; roll: a turn of the upper arm and of the forearm about their own lengths."""
        upper, lower, hand = (turn if roll is None or i == 2 else turn @ roll[i] for i, turn in enumerate(self.solved(posed, wrist, hand, way, angle)))
        carrier = self.body.turn_of(posed, self.limb.parent)
        for name, turn in zip(self.limb.names, (carrier.T @ upper, upper.T @ lower, lower.T @ hand)):
            turns[name] = turn
        turns.update(digits)

    def place(self, points, matrices, start):
        """Points of the arm for a stack of poses: matrices, a list of (turns, heads) of the upper bone, the lower and the hand; start: those bones."""
        body = self.body
        index, weight = body.index[points], body.weight[points]
        out = 0.0
        rest = body.points[points]
        used = np.zeros(len(points))
        for (turn, head), bone in zip(matrices, start):
            share = np.where(index == bone, weight, 0.0).sum(axis=1)
            used += share
            out = out + share[None, :, None] * (np.einsum("...ij,nj->...ni", turn, rest - body.heads[bone]) + head[..., None, :])
        return out / np.maximum(used, 1e-6)[None, :, None]


def body_scale(body):
    return body.length("lowerarm_l", "hand_l") / .25


def over(value, ease):
    """How far past its ease a measure is, squared, in units of the ease."""
    return (np.clip(value - ease, 0, None) / ease) ** 2


# ----------------------------------------------------------------------------------------------------------------- the sleeping state

def _level(find, low, high, rounds=14):
    """The value between low and high at which find, which falls as the value rises, is 0 (an end where it is not between)."""
    if find(low) <= 0:
        return low
    if find(high) >= 0:
        return high
    for _ in range(rounds):
        middle = (low + high) / 2
        low, high = (middle, high) if find(middle) > 0 else (low, middle)
    return (low + high) / 2


def sleeping(person):
    """The state asleep: trunk and legs solved, then both arms (`arms`: per side (wrist, hand turn, elbow's way, {digit bone: turn}))."""
    st = {"hip": np.array((0.0, person.edge + INTO, SURFACE + .13 * person.size)), "yaw": -90.0, "lean": 84.0, "roll": 0.0, "curl": 0.0, "neck": 10.0, "head": -8.0,
          "look": LOOK, "lids": 1.0, "tuck": 1.0, "hang": 1.0, "cloth": 1.0,
          "ankle": [None, None], "foot": [None, None], "knee": [None, None]}
    _legs_ahead(person, st)
    for _ in range(3):
        _lay_back(person, st)
        _lay_head(person, st)
    _lay_legs(person, st)
    if person.body.skirt or person.body.loose.any():
        person.body.settled, _draped = lie_cloth.settle(person.body, person.with_legs(st)[2], SURFACE, PILLOW, person.edge)
    posed = person.with_legs(st)[2]
    points = person.body.skin(posed)
    st["arms"] = [_left_on_bed(person, posed, points), _right_on_belly(person, st, posed, points)]
    return st


def _first(person, *starts):
    body = person.body
    return body.of(*starts) & (body.mesh == 0) & ~body.worn & ~body.loose


def _legs_ahead(person, st):
    """A first guess: straight along the bed."""
    for n, (_side, sgn) in enumerate(SIDES):
        far = person.legs[n].a + person.legs[n].b
        st["ankle"][n] = np.array((-far * .98, st["hip"][1] - sgn * .1, SURFACE + .1))
        st["foot"][n], st["knee"][n] = WALL @ rot("x", -90), np.array((0.0, -1.0, 0.0))


def clear_of(person, points, mask):
    """How far a part (its points, posed) is over where it rests on the mattress; a thicker outfit sinks a little more than the first."""
    first = person.body.mesh[mask] == 0
    clear = float(points[first, 2].min()) - (SURFACE - SINK)
    return clear if first.all() else min(clear, float(points[~first, 2].min()) - (SURFACE - THICK_SINK))


def _lay_back(person, st):
    """Hips and shoulder blades down on the mattress."""
    body = person.body
    bottom = body.of("pelvis", "thigh") & (body.points[:, 2] > body.heads[body.number["pelvis"], 2] - .12 * person.size)      # a skirt goes with the thighs
    bottom &= ~body.loose
    back = body.of("spine", "clavicle") & ~body.worn & ~body.loose

    def blades(lean):
        st["lean"] = lean
        posed = body.pose(person.trunk(st), st["hip"])
        st["hip"][2] -= clear_of(person, body.skin(posed, bottom), bottom)
        return clear_of(person, body.skin(body.pose(person.trunk(st), st["hip"]), back), back)

    _level(blades, 62.0, 100.0)


def _lay_head(person, st):
    """The neck bent until the head lies on the pillow, the face where FACE has it."""
    body = person.body
    skull = _first(person, "Head", "Eye", "eyelid")
    hat = body.worn & (body.mesh == 0)
    top = SURFACE + PILLOW

    def rest(neck, face=FACE):
        """How deep the head or its hat is, past what it may."""
        st["neck"], st["head"] = neck, 0.0
        turned = body.turn_of(body.pose(person.trunk(dict(st, look=0.0)), st["hip"]), "Head")
        front = turned @ np.array((0.0, -1.0, 0.0))
        st["head"] = face - math.degrees(math.atan2(-front[0], front[2]))
        _turns, _slides, posed = person.with_legs(st)
        points = body.skin(posed)
        deep = top - HEAD_SINK - points[skull, 2].min()
        return max(deep, top - HAT_SINK - points[hat, 2].min()) if hat.any() else deep

    neck = _level(rest, *NECK)
    face = FACE if abs(rest(neck)) < .001 else _level(lambda way: rest(neck, way), *NOD)
    if rest(neck, face) < -.001:                                       # still over the pillow
        def straightened(curl):
            st["curl"] = curl
            return rest(neck, face)

        _level(straightened, ARCH, 0.0)


APART_HEEL = .014               # metres of difference between calf and heel that needs no further looking


def _lay_legs(person, st):
    """Each leg down, bent and pointed so that calf and heel rest together."""
    body = person.body
    posed = body.pose(person.trunk(st), st["hip"])
    for n, (side, sgn) in enumerate(SIDES):
        leg, joint = person.legs[n], body.head_of(posed, f"thigh_{side}")
        calf, heel = body.of(f"calf_{side}") & ~body.cloth & ~body.hair, body.of(f"foot_{side}", f"ball_{side}")
        best = None

        def put(lift, bent, toes, n=n, sgn=sgn, leg=leg, joint=joint):
            apart, up = math.radians(LEGS_APART[n]), math.radians(lift)
            far = math.sqrt(leg.a ** 2 + leg.b ** 2 + 2 * leg.a * leg.b * math.cos(math.radians(bent)))
            st["ankle"][n] = joint + far * np.array((-math.cos(up) * math.cos(apart), -sgn * math.cos(up) * math.sin(apart), math.sin(up)))
            st["knee"][n] = np.array((sgn * math.sin(math.radians(TURN_OUT[n] * .5)), -1.0, 0.0))
            st["foot"][n] = WALL @ rot("x", -90) @ rot("z", sgn * TURN_OUT[n]) @ rot("x", toes)

        tries = list(itertools.product((3.0, 7.0, 11.0, 15.0, 19.0), (12.0, 20.0, 28.0)))
        more = list(itertools.product((-2.0, 1.0, 3.0, 7.0), (-25.0, -12.0, 0.0, 40.0, 52.0))) if body.loose.any() else []
        for number, (bent, toes) in enumerate(tries + more):
            if number == len(tries) and abs(best[5]) < APART_HEEL:          # heel and calf rest together well enough
                break
            def low(lift, bent=bent, toes=toes):
                put(lift, bent, toes)
                points = body.skin(person.with_legs(st)[2])
                low.parts = clear_of(person, points[calf], calf), clear_of(person, points[heel], heel)
                return -min(low.parts)

            lift = _level(low, -25.0, 15.0, 11)
            low(lift)
            score = abs(low.parts[0] - low.parts[1]) + .0002 * bent + .0001 * abs(toes - 20)
            if best is None or score < best[0]:
                best = score, lift, bent, toes, 0, low.parts[0] - low.parts[1]
        put(*best[1:4])


def breathing(person, st, breath):
    """The whole pose asleep, `breath` (0..1) of a breath drawn: (turns, hips, slides)."""
    turns, slides, posed = person.with_legs(st, breath)
    for n, arm in enumerate(person.arms):
        wrist, hand, side, digits = st["arms"][n][:4]
        if n == 1:
            wrist = wrist + (0, 0, st["arms"][n][4] * breath)             # the right hand rides on the belly
        arm.put(turns, posed, wrist, hand, side, digits)
    return turns, st["hip"], slides


# ----------------------------------------------------------------------------------------------------------------- the sleeping arms

def _swivels(line, count=36):
    """Ways an elbow may point round a line (a stack of them), from straight down."""
    down = across(np.array((0.0, 0.0, -1.0)) + np.array((1e-3, 1e-3, 0)), line)
    turn = np.linspace(0, 2 * math.pi, count, endpoint=False)[:, None]
    return down * np.cos(turn) + np.cross(line, down) * np.sin(turn)


def _trunk_of(person, points):
    """The triangles of the first outfit's trunk, and of trunk and thighs, posed."""
    body = person.body
    return points[body.faces_of(0, "pelvis", "spine")], points[body.faces_of(0, "pelvis", "spine", "thigh")]


def tried_all(arm, top, wrists, hand, sides):
    """A stack of wrists and elbow ways: (the forearm's points, the upper arm's, the wrist's bend and twist, where the elbow is, where the wrist comes)."""
    upper, lower, mid, end = arm.limb.solve(top, wrists, sides)
    count = len(sides)
    hands = np.broadcast_to(hand, (count, 3, 3))
    matrices = [(upper, np.broadcast_to(top, (count, 3))), (lower, mid), (hands, end)]
    swing, twist = lie_body.off_line(lower, hands, arm.limb.end - arm.limb.mid)
    return arm.place(arm.fore, matrices, arm.bones), arm.place(arm.upper, matrices[:2], arm.bones[:2]), swing, twist, mid, end


def tried(arm, top, wrist, hand, sides, trunk):
    """The same for one wrist, measured: (how deep the forearm is in the trunk, the lowest of forearm, of upper arm, bend, twist, elbow)."""
    fore, high, swing, twist, mid, _end = tried_all(arm, top, np.broadcast_to(wrist, sides.shape), hand, sides)
    deep = lie_body.inside(fore.reshape(-1, 3), trunk).reshape(len(sides), -1).max(axis=1)
    return deep, fore[:, :, 2].min(axis=1), high[:, :, 2].min(axis=1), swing, twist, mid


def on_mattress(points):
    return np.full(len(points), SURFACE)


def drape_flat(person, hand, most=(6.0, 8.0, 8.0)):
    """A left hand flat on the mattress, turned `hand`: ({digit bone: turn}, how high its wrist is)."""
    arm, body = person.arms[0], person.body
    height = SURFACE - HAND_SINK - ((body.points[arm.palm] - arm.wrist) @ hand.T)[:, 2].min()
    digits = lie_body.drape(body, "l", 1, hand, np.array((0.0, 0.0, height)), on_mattress, HAND_SINK, most)
    return digits, SURFACE - HAND_SINK - (arm.digits_at(digits) @ hand.T)[:, 2].min()


CUFF, CUFF_SINK = .05, .01      # a sleeve's end this far round its arm is a wide one, and may be this far in the mattress


def _cuff(body):
    """The radius of a flared sleeve's end about the left forearm, at rest; 0 for a close one."""
    elbow, wrist = body.heads[body.number["lowerarm_l"]], body.heads[body.number["hand_l"]]
    way = (wrist - elbow) / np.linalg.norm(wrist - elbow)
    points = body.points[body.of("lowerarm_l")] - wrist
    near = points[np.abs(points @ way) < .05]
    radius = float(np.linalg.norm(near - np.outer(near @ way, way), axis=1).max()) if len(near) else 0.0
    return radius if radius > CUFF else 0.0


ROOT_OF_ARM, UPPER_INSIDE = .09, .015      # metres of an upper arm from the shoulder that are in the body on anyone, and that the rest may be in the ribs
IN_WORN = .008                  # metres of a resting hand that may be under what is worn over hip and thigh


def _over_cuff(body, height):
    """A resting wrist's height, raised for a flared sleeve. The Nordics only (they have loose points), so the others' recorded moves stay."""
    return max(height, SURFACE - CUFF_SINK + _cuff(body)) if body.loose.any() else height


def _hand_hits(person, placed, trunk, skirt, hits):
    """How deep a resting hand counts as in the body, with what is over it: a skirt, and on the Nordics anything worn at the hip."""
    if len(skirt):                                         # open at the hem: what is under it is not inside it
        hits = max(hits, .5 * float((lie_body.under(placed, skirt) - placed[:, 2]).max()))
    if person.body.loose.any():                            # the Nordics only: a hand under a tunic's hip is in what is worn
        above = lie_body.under(placed, trunk) - placed[:, 2]
        worn = max(0.0, float(above[np.isfinite(above)].max(initial=0.0)) - IN_WORN)
        hits = max(hits, INSIDE + worn) if worn else hits
    return hits


def _upper_in(arm, top, wrist, hand, sides, ribs):
    """What it costs, for each way the elbow may point, that the upper arm and what is worn on it is in the ribs."""
    far = np.linalg.norm(arm.body.points[arm.upper] - arm.body.heads[arm.bones[0]], axis=1) > ROOT_OF_ARM
    high = tried_all(arm, top, np.broadcast_to(wrist, sides.shape), hand, sides)[1][:, far]
    deep = lie_body.inside(high.reshape(-1, 3), ribs).reshape(len(sides), -1).max(axis=1)
    return over(deep, UPPER_INSIDE)


def _left_on_bed(person, posed, points):
    """The left arm beside the body: palm down on the mattress, forearm and elbow resting on it, clear of the hip."""
    arm = person.arms[0]
    top = person.body.head_of(posed, "upperarm_l")
    trunk = _trunk_of(person, points)[1]
    ribs = points[person.body.faces_of(0, "pelvis", "spine")]
    skirt = points[person.body.faces[person.body.cloth[person.body.faces].all(axis=1)]]
    best = None
    for out in (4.0, 10.0, 16.0, 22.0):
        hand = rot("z", 180.0 + out)                                   # palm down, the fingers toward the feet and a little out
        digits, height = drape_flat(person, hand, (8.0, 12.0, 14.0))
        shape = arm.digits_at(digits)
        height = _over_cuff(person.body, height)
        for far in (.86, .91, .95):
            for wide in np.arange(.02, .26, .03) * person.size:
                flat = math.sqrt(max((person.reach * far) ** 2 - wide ** 2 - (top[2] - height) ** 2, .01))
                wrist = np.array((top[0] - flat, top[1] - wide, height))
                sides = _swivels(unit(wrist - top))
                deep, fore, high, swing, twist, _mid = tried(arm, top, wrist, hand, sides, trunk)
                placed = shape @ hand.T + wrist
                hits = lie_body.inside(placed, trunk).max()
                hits = _hand_hits(person, placed, trunk, skirt, hits)
                low = np.minimum(fore, high) - (SURFACE - SINK)
                cost = (over(deep, INSIDE) + 4 * over(np.full(len(sides), hits), INSIDE) + (np.clip(-low, 0, None) / .003) ** 2 + (np.clip(low, 0, None) / .007) ** 2
                        + (np.clip(high - SURFACE, 0, None) / .03) ** 2 + over(swing, WRIST) + over(twist, TWIST) + wide * 1.5 + abs(far - .91) * 2)
                if person.body.keeps_out:
                    cost = cost + _upper_in(arm, top, wrist, hand, sides, ribs)
                k = int(cost.argmin())
                if best is None or cost[k] < best[0]:
                    best = cost[k], wrist, hand, sides[k], digits, (deep[k], hits, fore[k] - SURFACE, high[k] - SURFACE, swing[k], twist[k])
    print("left arm on the bed: cost %.2f; in the trunk %.3f %.3f, low %.3f %.3f, wrist %.0f %.0f" % (best[0], *best[5]), flush=True)
    return best[1:5]


def _right_on_belly(person, st, posed, points):
    """The right hand on the belly: palm down along the cloth, the fingers draped over it, the elbow down beside the body."""
    arm, body = person.arms[1], person.body
    trunk, faces = _trunk_of(person, points)

    def height(p):
        return lie_body.under(p, faces)

    def bed_too(p):
        found = height(p)
        return np.where(np.isfinite(found), found, SURFACE)

    found = sorted(_places_on_belly(person, posed, points, height), key=lambda place: place[0])[:TRIED]
    best = None
    for cost, wrist, hand, side, facts in found:                                # the best few with their fingers down
        digits = lie_body.drape(body, "r", -1, hand, wrist, bed_too, .003)
        deep = float(lie_body.inside(arm.digits_at(digits) @ hand.T + wrist, trunk).max())
        cost += (max(0.0, deep - HEEL_SINK) / .003) ** 2 * .1 + (max(0.0, _highest_end(arm, digits, hand, wrist, bed_too) - .008) / .006) ** 2 * .3
        cost += body.loose.any() * (max(0.0, _highest_thumb(arm, digits, hand, wrist, bed_too) - .0245) / .003) ** 2
        if best is None or cost < best[0]:
            best = cost, wrist, hand, side, digits, (*facts, deep)
    print("right hand on the belly: cost %.2f; the forearm in the trunk %.3f, over the bed %.3f, wrist %.0f %.0f; along %.2f aside %.2f heading %.0f roll %.0f; "
          "another outfit over it %.3f, a finger in it %.3f" % (best[0], *best[5]), flush=True)
    _, wrist, hand, side, digits, _facts = best
    full = body.skin(person.with_legs(st, 1.0)[2])[body.faces_of(0, "pelvis", "spine", "thigh")]                 # a full breath under the hand
    palm = (body.points[arm.palm] - arm.wrist) @ hand.T + wrist
    now, then = (palm[:, 2] - lie_body.under(palm, under) for under in (faces, full))
    rise = float(now[np.isfinite(now)].min() - then[np.isfinite(then)].min())
    return wrist, hand, side, digits, rise


def _highest_end(arm, digits, hand, wrist, height):
    """How far over what is under it the end of a finger is, the worst of the four."""
    body = arm.body
    shape = arm.digits_at(digits) @ hand.T + wrist
    ends = [np.isin(arm.hand, np.flatnonzero(body.of(f"{digit}_03_{arm.side}"))) for digit in DIGITS[1:]]
    return max(float((shape[end, 2] - height(shape[end])).min()) for end in ends)


def _highest_thumb(arm, digits, hand, wrist, height):
    """How far over what is under it the end of the thumb is."""
    shape = arm.digits_at(digits) @ hand.T + wrist
    end = np.isin(arm.hand, np.flatnonzero(arm.body.of(f"thumb_03_{arm.side}")))
    return float((shape[end, 2] - height(shape[end])).min())


def _places_on_belly(person, posed, points, height):
    """[(cost, wrist, hand turn, elbow's way, what it is made of)] for the places on the belly where the palm lies flat."""
    arm, body = person.arms[1], person.body
    top = body.head_of(posed, "upperarm_r")
    trunk = _trunk_of(person, points)[0]
    pelvis, chest = body.head_of(posed, "pelvis"), body.head_of(posed, "spine_03")
    thick = [points[body.faces_of(m, "pelvis", "spine", "thigh")] for m in body.meshes if m]
    for along, aside, heading, roll in itertools.product((.25, .4, .55, .7, .85), (.0, .03, .06, .09, .12), (-20.0, 0.0, 20.0, 40.0), (0.0, 12.0)):
        spot = np.array((pelvis[0] + (chest[0] - pelvis[0]) * along, pelvis[1] + aside * person.size, 0.0))
        normal = _slope(spot, height, .035 * person.size)
        if normal is None:
            continue
        fingers = across(np.array((math.sin(math.radians(heading)), -math.cos(math.radians(heading)), 0.0)), normal)       # across, to their left
        normal = rot(fingers, roll) @ normal                                    # the thumb's side up a little
        hand = np.stack((-fingers, np.cross(normal, -fingers), normal), axis=-1)
        wrist, gap = _palm_down(arm, body, spot, hand, height)
        if wrist is None:
            continue
        palm = (body.points[arm.palm] - arm.wrist) @ hand.T + wrist
        coat = max([0.0, *(float((lie_body.under(palm, faces) - palm[:, 2]).max()) for faces in thick)])          # what another outfit has over it
        sides = _swivels(unit(wrist - top))
        deep, fore, high, swing, twist, mid = tried(arm, top, wrist, hand, sides, trunk)
        low = np.minimum(fore, high) - (SURFACE - SINK)
        cost = (over(deep, INSIDE) + (np.clip(-low, 0, None) / .003) ** 2 + (np.clip(mid[:, 2] - SURFACE - .06, 0, None) / .10) ** 2
                + 1.5 * over(swing, WRIST * .7) + over(twist, TWIST) + (np.linalg.norm(wrist - top) > person.reach * .98) * 50 + (max(0.0, gap) / .003) ** 2
                + max(0.0, coat - .012) * 40 + abs(along - .5) * .5 + abs(heading - 10) * .004 + aside * 1.5 + roll * .004)
        k = int(cost.argmin())
        yield float(cost[k]), wrist, hand, sides[k], (deep[k], low[k], swing[k], twist[k], along, aside, heading, roll, coat)


def _slope(spot, height, size):
    """The way the cloth faces about a spot, or None off the body."""
    grid = np.array([(x, y) for x in (-1, -.5, 0, .5, 1) for y in (-1, -.5, 0, .5, 1)]) * size
    points = np.c_[spot[:2] + grid, np.zeros(len(grid))]
    z = height(points)
    if not np.isfinite(z).all():
        return None
    a, b, _c = np.linalg.lstsq(np.c_[grid, np.ones(len(grid))], z, rcond=None)[0]
    return unit(np.array((-a, -b, 1.0)))


def _palm_down(arm, body, spot, hand, height):
    """(where the wrist is with the middle of the palm over a spot and the hand down on the cloth, how far the palm is then over it), or (None, 0) where it
    is not over the body. The heel of the hand and the ball of the thumb may press in a little."""
    palm = (body.points[arm.palm] - arm.wrist) @ hand.T
    wrist = np.array((*(spot[:2] - (hand @ arm.middle)[:2]), 0.0))
    gap = palm[:, 2] - height(palm + wrist)
    if np.isfinite(gap).mean() < .7:
        return None, 0.0
    own = np.flatnonzero(body.of(f"hand_{arm.side}") & (body.mesh == 0))
    whole = (body.points[own] - arm.wrist) @ hand.T
    all_gap = whole[:, 2] - height(whole + wrist)
    palm_z, heel_z = -HAND_SINK - gap[np.isfinite(gap)].min(), -HEEL_SINK - all_gap[np.isfinite(all_gap)].min()
    wrist[2] = max(palm_z, heel_z)
    return wrist, wrist[2] - palm_z
