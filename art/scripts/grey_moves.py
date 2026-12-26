"""How the Greys sit down and get up: the people's moves (gp_transitions.py) with their long hands and short legs in mind.

A long hand is taken round its thigh, not through the air: its place is kept in the thigh's own frame (how far along the bone, how far off it, how far
round it from the front to the outside), so that it goes from hanging beside the leg to lying on it, or back, while the leg itself moves, and stays a
hand's breadth off until the leg is still. Where a finger would still touch cloth or skin the hand is held further off (found key by key, then smoothed).

The worker (1.15 m) stands no higher than it sits, so it cannot sit down by lowering itself: it takes hold of the seat's edge, bends its knees and hops
up onto it, and gets down the same way (HOP_DOWN, HOP_OFF).
"""

import functools
import json
import math
from typing import NamedTuple

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

import clip_kit
import gp_seat
import gp_transitions as people
import grey_seat
from clip_kit import curve

SIDES = (("l", 1), ("r", -1))
ARMS = ("upperarm", "lowerarm", "hand")
HOP = 0.06                # metres: hips that come down no further than this to sit get onto the seat by a hop
HANG_HIPS = 0.17          # seconds before the hips are over the seat's edge at which they are down, so that hanging feet do not leave the floor under high hips
HANG_EARLY = 0.16         # seconds before that from which hanging feet may rise
OFFS = (0.0, 0.01, 0.02, 0.03, 0.045, 0.06, 0.08, 0.1, 0.13)     # metres further off that are tried for a hand that touches something
SPARE = 0.006             # metres added to what is found, for the keys between
SPREAD = 6                # keys either side over which a hand held further off gets there
SETTLE = 18               # keys over which the legs come down from what lifts them over the seat's edge
LEG_IN = 0.002            # metres a hand on its way may be in a leg
FULL, NEARLY = 0.985, 0.88      # the part of an arm's length a hand may be from the shoulder, and from where on a hop's is eased up to that
LEAVE = 0.7               # how far a hand is on its way when the arm has gone over from hanging as posed to being led by the hand


class Hands(NamedTuple):
    """The way of the hands: keys over the seconds of a move, all 0 with the arms hanging and 1 on the lap."""
    round: tuple                      # how far round, along and down onto the thigh
    off: tuple                        # metres held off the thigh besides
    flat: tuple                       # how far the fingers are from hanging loose to lying flat
    edge: tuple = ((0.0, 0.0),)       # how much the hand is on the seat's edge instead (hops)


DOWN_HANDS = Hands(round=((0.3, 0.0), (1.12, 1.0)), off=((0.35, 0.0), (0.75, 0.035), (1.18, 0.035), (1.54, 0.0)), flat=((0.6, 0.0), (1.2, 1.0)))
UP_HANDS = Hands(round=((0.5, 1.0), (1.36, 0.0)), off=((0.02, 0.0), (0.4, 0.03), (0.95, 0.035), (1.3, 0.0)), flat=((0.5, 1.0), (1.15, 0.0)))


class Hop(NamedTuple):
    """The hips and feet of a hop onto the seat or off it. hips: (seconds, metres ahead, metres up) from the standing place, ahead 1.0 = the whole way to
    the sitting one (given as a share), up from the sitting height; feet: (seconds, share of the way, metres ahead, metres up besides, degrees toes down)."""
    hips: tuple
    feet: tuple


# Onto the seat: the hands reach back for its edge, the knees bend, a hop with the knees drawn up, and the weight comes down on the seat.
DOWN_HOP = Hop(
    hips=((0.14, 0.0, 0.015), (0.5, 0.0, -0.024), (0.66, 0.12, 0.012), (0.79, 0.42, 0.048), (0.93, 0.84, 0.02), (1.08, 0.99, 0.004), (1.26, 1.0, 0.0)),
    feet=((0.62, 0.0, 0.0, 0.0, 0.0), (0.76, 0.3, 0.05, 0.04, 12.0), (0.9, 0.85, 0.05, 0.03, 18.0), (1.16, 1.0, 0.0, 0.0, 8.0)))
UP_HOP = Hop(
    hips=((0.26, 1.0, 0.0), (0.52, 0.74, 0.03), (0.72, 0.28, 0.034), (0.88, 0.1, -0.004), (1.02, 0.05, -0.012), (1.42, 0.0, 0.015)),
    feet=((0.3, 1.0, 0.0, 0.0, 8.0), (0.52, 0.95, 0.04, 0.01, 14.0), (0.72, 0.4, 0.05, 0.02, 14.0), (0.88, 0.0, 0.0, 0.0, 0.0)))
HOP_DOWN = people.SIT_DOWN._replace(
    lean=((0.12, 0.0), (0.5, 14.0), (0.78, 26.0), (1.0, 20.0), (1.45, 0.0)), blend=((0.6, 0.0), (1.45, 1.0)), events={"seat": 1.0})
HOP_OFF = people.STAND_UP._replace(
    lean=((0.1, 0.0), (0.5, 24.0), (0.86, 20.0), (1.4, 0.0)), blend=((0.6, 0.0), (1.4, 1.0)), events={"off": 0.6})
HOP_DOWN_HANDS = Hands(round=((0.44, 0.0), (0.72, 1.0)), off=((0.6, 0.0), (0.95, 0.05), (1.25, 0.03), (1.54, 0.0)), flat=((0.2, 0.0), (0.9, 1.0)),
                       edge=((0.02, 0.0), (0.46, 1.0), (0.7, 1.0), (1.2, 0.0)))
HOP_OFF_HANDS = Hands(round=((0.42, 1.0), (0.72, 0.0)), off=((0.0, 0.0), (0.24, 0.05), (0.5, 0.0)), flat=((0.6, 1.0), (1.3, 0.0)),
                      edge=((0.02, 0.0), (0.44, 1.0), (0.7, 1.0), (1.3, 0.0)))
EDGE = (0.150, 0.006, 0.020)          # the wrist holding the seat's edge: metres out from the middle, behind the edge, over the seat's top
EDGE_YAW = 28.0                        # degrees its fingers point outward from straight ahead


def spline(s, keys):
    """The smooth curve (second derivative without steps) through keys [(second, value)], level at both ends and held beyond them."""
    at, value = (np.array(column, float) for column in zip(*keys))
    s = min(max(s, at[0]), at[-1])
    n = len(at)
    gap, slope = np.diff(at), np.diff(value) / np.diff(at)
    left, right = np.zeros((n, n)), np.zeros(n)
    left[0, 0] = left[-1, -1] = 1.0
    for k in range(1, n - 1):
        left[k, k - 1:k + 2] = gap[k], 2.0 * (gap[k - 1] + gap[k]), gap[k - 1]
        right[k] = 3.0 * (gap[k] * slope[k - 1] + gap[k - 1] * slope[k])
    pace = np.linalg.solve(left, right)
    k = min(max(int(np.searchsorted(at, s)) - 1, 0), n - 2)
    u = (s - at[k]) / gap[k]
    return float((2 * u ** 3 - 3 * u * u + 1) * value[k] + (u ** 3 - 2 * u * u + u) * gap[k] * pace[k]
                 + (3 * u * u - 2 * u ** 3) * value[k + 1] + (u ** 3 - u * u) * gap[k] * pace[k + 1])


def hops(rig, gp, fit):
    """Whether this Grey gets onto the seat by a hop: its hips stand hardly higher than they sit."""
    return (rig.data.bones["thigh_l"].head_local.z - gp.seat_hip(rig).z) * rig.scale.x - fit["lift"] < HOP


def own(rig, fit, move):
    """This Grey's version of one of the people's moves."""
    down = move.end == "Sit"
    if rig.get("hops"):
        return HOP_DOWN if down else HOP_OFF
    if not fit["hang"]:
        return move
    middle = move.y[1][0]
    if down:
        return move._replace(through=True, z=(move.z[0], (middle - HANG_HIPS, 1.0)), legs_up=middle - HANG_EARLY)
    return move._replace(through=True, legs_up=middle)


# ------------------------------------------------------------------------------------------------ the body
def _hop_body(rig, gp, move, ends, s, fit):
    """A key of a hop but for the arms."""
    standing, sitting = ends if move.end == "Sit" else ends[::-1]
    hop = DOWN_HOP if move.end == "Sit" else UP_HOP
    scale = rig.scale.x
    gp.reset(rig)
    people._upper(rig, gp, move, ends, s)
    a, b = standing["hip"], sitting["hip"]
    top = (a.z - b.z) * scale
    hips = [(at, share, top if share < 0.001 and n in (0, len(hop.hips) - 1) else up) for n, (at, share, up) in enumerate(hop.hips)]
    share, up = spline(s, [(at, x) for at, x, _ in hips]), spline(s, [(at, z) for at, _, z in hips])
    gp.turn(rig, "pelvis", shift=Vector((0.0, a.y + (b.y - a.y) * share, b.z + up / scale)) - rig.pose.bones["pelvis"].head)
    for n, (side, _sgn) in enumerate(SIDES):
        late = s - 0.02 * n                                                    # one foot a little after the other
        gone, ahead, over, pitch = (spline(late, [(key[0], key[column]) for key in hop.feet]) for column in (1, 2, 3, 4))
        ankle = standing["ankle"][side].lerp(sitting["ankle"][side], gone) + Vector((0.0, -ahead, over)) / scale
        gp.plant_foot(rig, side, ankle, pitch if fit["toe"] else 0.0)


def _body(rig, gp, move, ends, s, fit, ride):
    """Everything but the arms at one key. ride: that key of gp_transitions.ride_table (None: a hop)."""
    if ride is None:
        _hop_body(rig, gp, move, ends, s, fit)
        return
    people._body(rig, gp, move, ends, s, fit, ride["height"])
    people._legs(rig, gp, move, ends, s, fit, ride)


# ------------------------------------------------------------------------------------------------ the hands
def _thigh(rig, side, sgn):
    """(the hip joint, axes) of one thigh as posed: outward, along to the knee, off its front (its top, sitting)."""
    hip, knee = rig.pose.bones[f"thigh_{side}"].head, rig.pose.bones[f"calf_{side}"].head
    along = (knee - hip).normalized()
    front = Vector((0.0, along.z, -along.y)).normalized()
    return hip.copy(), Matrix((along.cross(front) * -1.0 if sgn < 0 else along.cross(front), along, front)).transposed()


def _held(rig, side, sgn):
    """Where a hand is about its thigh as posed: (along it, off its bone, round it from the front to the outside in radians), its turn in the thigh's
    axes, the way the elbow points in the shoulder's, and how far the upper arm and the forearm are rolled from where clip_kit.plant would have them
    (radians)."""
    hip, axes = _thigh(rig, side, sgn)
    hand = rig.pose.bones[f"hand_{side}"]
    at = axes.transposed() @ (hand.head - hip)
    out = at.x if axes.col[0].x * sgn > 0 else -at.x
    shoulder, elbow = rig.pose.bones[f"upperarm_{side}"], rig.pose.bones[f"lowerarm_{side}"].head
    line = (hand.head - shoulder.head).normalized()
    pole = elbow - shoulder.head - line * (elbow - shoulder.head).dot(line)
    carried = shoulder.parent.matrix.to_3x3() @ shoulder.parent.bone.matrix_local.to_3x3().inverted()
    names = [f"{bone}_{side}" for bone in ARMS]
    wrist, turn, pole = hand.head.copy(), hand.matrix.to_3x3(), (carried.inverted() @ pole).normalized()
    posed = [rig.pose.bones[name].matrix.to_3x3() for name in names[:2]]
    kept = (at.y, math.hypot(out, at.z), math.atan2(out, at.z)), (_right(axes).transposed() @ turn).to_quaternion()
    clip_kit.plant(rig, *names, wrist, turn, pole)
    rolls = []
    for name, matrix in zip(names, posed):
        by = (rig.pose.bones[name].matrix.to_3x3().transposed() @ matrix).to_quaternion()
        rolls.append(math.remainder(2.0 * math.atan2(by.y, by.w), math.tau))
    return {"place": kept[0], "turn": kept[1], "pole": pole, "roll": rolls}


def _right(axes):
    """The axes as a turn: the first column flipped where they are a mirror's."""
    if axes.determinant() > 0:
        return axes
    turned = axes.copy()
    turned.col[0] = -turned.col[0]
    return turned


def _edge(rig, side, sgn, fit):
    """(the wrist, the hand's turn) that holds the front edge of the seat beside the hips."""
    scale = rig.scale.x
    out, behind, over = EDGE
    front = fit["chair"] - fit["offset"] + gp_seat.SEAT_FRONT
    flat = Matrix.Rotation(math.radians(-sgn * (90 - EDGE_YAW)), 3, "Z") @ rig.data.bones[f"hand_{side}"].matrix_local.to_3x3()
    return Vector((sgn * out, behind - front, gp_seat.SEAT_TOP + over)) / scale, flat.to_quaternion()


def _reach(rig, side, wrist, ease):
    """The wrist brought in to where the arm reaches; ease (0..1): how much it slows down on the way there."""
    bones = rig.data.bones
    top = rig.pose.bones[f"upperarm_{side}"].head
    longest = FULL * sum((bones[a].head_local - bones[b].head_local).length for a, b in ((f"upperarm_{side}", f"lowerarm_{side}"), (f"lowerarm_{side}", f"hand_{side}")))
    way = wrist - top
    far, near = way.length, longest * NEARLY / FULL
    held = min(far, longest)
    if ease and far > near:
        held += (near + (longest - near) * math.tanh((far - near) / (longest - near)) - held) * ease
    return top + way * (held / far)


def _rolled(rig, names, rolls, hand):
    """Turn the upper arm and the forearm about their own length, the hand staying as it is."""
    turned = [rig.pose.bones[name].matrix @ Matrix.Rotation(angle, 4, "Y") for name, angle in zip(names, rolls)]
    for name, matrix in zip(names, (*turned, hand)):                     # (each carries the next with it)
        rig.pose.bones[name].matrix = matrix
        bpy.context.view_layer.update()


def _lead(rig, side, sgn, ways, hands, s, off, fit):
    """Pose one arm at s, its hand `off` metres further off than its way has it. ways: _held of the hand hanging and on the lap."""
    names = [f"{bone}_{side}" for bone in ARMS]
    posed = {name: rig.pose.bones[name].rotation_quaternion.copy() for name in names}
    hanging, lap = ways
    gone, edge = curve(s, list(hands.round)), curve(s, list(hands.edge))
    hip, axes = _thigh(rig, side, sgn)
    along, far, angle = (a + (b - a) * gone for a, b in zip(hanging["place"], lap["place"]))
    far += (curve(s, list(hands.off)) + off) / rig.scale.x
    outward = axes.col[0] * (1 if axes.col[0].x * sgn > 0 else -1)
    wrist = hip + axes.col[1] * along + (outward * math.sin(angle) + axes.col[2] * math.cos(angle)) * far
    turn = _right(axes).to_quaternion() @ hanging["turn"].slerp(lap["turn"], gone)
    pole = hanging["pole"].lerp(lap["pole"], gone)
    if edge:
        held, flat = _edge(rig, side, sgn, fit)
        wrist = wrist.lerp(held, edge) + Vector((0.0, 0.0, off * edge / rig.scale.x))
        turn = turn.slerp(flat, edge)
        pole = pole.lerp(Vector((0.5 * sgn, 1.0, 0.0)), edge)
    clip_kit.plant(rig, *names, _reach(rig, side, wrist, min(1.0, 3.0 * edge)), turn.to_matrix(), pole)
    _rolled(rig, names, [a + (b - a) * gone for a, b in zip(hanging["roll"], lap["roll"])], rig.pose.bones[names[2]].matrix.copy())
    share = min(1.0, max(gone, edge) / LEAVE)                   # beside Idle the arm hangs from the trunk, which may already lean and turn
    share = share * share * (3.0 - 2.0 * share)
    for name in names:
        bone = rig.pose.bones[name]
        bone.rotation_quaternion = posed[name].slerp(bone.rotation_quaternion.copy(), share)
        bone.location, bone.scale = (0, 0, 0), (1, 1, 1)
    return posed


def _fingers(rig, ends, move, share):
    """Every finger `share` of the way from hanging to lying on the lap."""
    hanging, lap = ends if move.end == "Sit" else ends[::-1]
    for bone in rig.pose.bones:
        if bone.name.startswith(gp_seat.FINGERS):
            bone.rotation_quaternion = hanging["turns"][bone.name].slerp(lap["turns"][bone.name], share)


def _off(rig, arms, lead, side):
    """The least of OFFS that keeps one hand and its forearm out of the belly, the legs and all cloth (else the one that comes nearest to it)."""
    best = None
    for off in OFFS:
        posed = lead(off)
        belly, leg = arms.depth(side)
        fault = grey_seat.crossings(rig, arms.body, side) + 1000.0 * (max(0.0, belly - gp_seat.BELLY) + max(0.0, leg - LEG_IN))
        for name, turn in posed.items():
            rig.pose.bones[name].rotation_quaternion = turn
        bpy.context.view_layer.update()
        if best is None or fault < best[0]:
            best = fault, off
        if not fault:
            break
    return best[1]


def _smooth(values):
    """Never less than the values, without jumps: the largest within SPREAD keys, averaged twice over as many."""
    wide = [max(values[max(0, k - SPREAD):k + SPREAD + 1]) for k in range(len(values))]
    for _ in range(2):
        wide = [sum(part) / len(part) for part in (wide[max(0, k - SPREAD // 2):k + SPREAD // 2 + 1] for k in range(len(wide)))]
    return wide


def _arms(rig, gp, move, hands, ends, fit, rides):
    """side -> how much further off (metres) each hand is held at every key."""
    at, _ramp = people.key_times(move)
    found = {side: [] for side, _ in SIDES}
    ways = _ways(rig, gp)
    for k, s in enumerate(at):
        _body(rig, gp, move, ends, s, fit, rides and rides[k])
        _fingers(rig, ends, move, curve(s, list(hands.flat)))
        bpy.context.view_layer.update()
        arms = gp_seat.Arms(rig, curve(s, list(move.pressed)))
        for side, sgn in SIDES:
            busy = max(curve(s, list(hands.round)), curve(s, list(hands.edge)))
            resting = curve(s, list(hands.round)) >= 1.0 and curve(s, list(hands.off)) <= 0.0
            free = busy <= 0.0 or resting
            found[side].append(0.0 if free else _off(rig, arms, lambda off, side=side, sgn=sgn: _lead(rig, side, sgn, ways[side], hands, s, off, fit), side))
    sit = len(at) - 1 if move.end == "Sit" else 0
    out = {}
    for side, _ in SIDES:
        spare = _smooth([value + SPARE * (value > 0) for value in found[side]])
        out[side] = [value * min(1.0, abs(k - sit) / people.EASE) for k, value in enumerate(spare)]
    return out


def _ways(rig, gp):
    """side -> (_held of the hand hanging in Idle, _held of it on the lap in Sit)."""
    found = {}
    for clip in ("Idle", "Sit"):
        gp.reset(rig)
        gp.CLIPS[clip][0](rig, 0.0)
        bpy.context.view_layer.update()
        for side, sgn in SIDES:
            found.setdefault(side, []).append(_held(rig, side, sgn))
    return found


def _stored(ways):
    """_ways as plain lists, and back."""
    return {side: [{"place": list(w["place"]), "turn": list(w["turn"]), "pole": list(w["pole"]), "roll": list(w["roll"])} for w in both] for side, both in ways.items()}


def _read(ways):
    return {side: [{"place": w["place"], "turn": Quaternion(w["turn"]), "pole": Vector(w["pole"]), "roll": w["roll"]} for w in both] for side, both in ways.items()}


def play(rig, t, gp, move, fit):
    """Pose a Grey at t (0..1) of one of the people's moves."""
    if "hops" not in rig:
        rig["hops"] = hops(rig, gp, fit)
    down = move.end == "Sit"
    move = own(rig, fit, move)
    settling, rising = (HOP_DOWN_HANDS, HOP_OFF_HANDS) if rig["hops"] else (DOWN_HANDS, UP_HANDS)
    hands = settling if down else rising
    behind = fit["offset"] / rig.scale.x
    ends = people._snapshot(rig, gp, move.start, behind), people._snapshot(rig, gp, move.end, behind)
    name = f"grey_{move.end}"
    if name not in rig:
        rides = None if rig["hops"] else _rides(people.ride_table(rig, gp, move, ends, fit), down)
        rig[name] = json.dumps({"rides": rides, "off": _arms(rig, gp, move, hands, ends, fit, rides), "ways": _stored(_ways(rig, gp))})
    table = json.loads(rig[name])
    s, k = t * move.seconds, round(t * move.seconds * people.FPS)
    _body(rig, gp, move, ends, s, fit, table["rides"] and table["rides"][k])
    _fingers(rig, ends, move, curve(s, list(hands.flat)))
    bpy.context.view_layer.update()
    ways = _read(table["ways"])
    for side, sgn in SIDES:
        _lead(rig, side, sgn, ways[side], hands, s, table["off"][side][k], fit)
    bpy.context.view_layer.update()
    gp.look_to(rig, curve(s, list(move.head)), curve(s, list(move.eyes)))


def moves(rig):
    """{name: this Grey's version of each move}, once its clips are made."""
    return {name: own(rig, gp_seat.read(rig), move) for name, move in people.MOVES.items()}


def clips(gp, shared):
    """`shared` (gp_transitions.clips) with the Greys going their own way."""
    shared = {name: shared[name] for name in people.MOVES}

    def pose(rig, t, name):
        fit = gp_seat.fit(rig, gp) if rig.get("long_hands") else None
        if fit:
            play(rig, t, gp, people.MOVES[name], fit)
        else:
            shared[name][0](rig, t)
    return {name: (functools.partial(pose, name=name), shared[name][1]) for name in people.MOVES}


def _settled(values, sit):
    """What a correction of the legs comes to at every key with its last linear drop to nothing at the key `sit` drawn out over SETTLE keys and
    rounded: over a few keys the knees, and the hands on them, would drop with a jolt."""
    full = [value / min(1.0, abs(k - sit) / people.EASE) if k != sit else None for k, value in enumerate(values)]
    full[sit] = full[sit - 1 if sit else 1]
    shares = [min(1.0, abs(k - sit) / SETTLE) for k in range(len(full))]
    return [value * share * share * (3.0 - 2.0 * share) for value, share in zip(full, shares)]


def _rides(table, down):
    """gp_transitions.ride_table key by key."""
    sit = len(table["height"]) - 1 if down else 0
    table = {**table, **{part: [_settled(side, sit) for side in table[part]] for part in ("lift", "push")}}
    return [{"height": height, "lift": [side[k] for side in table["lift"]], "push": [side[k] for side in table["push"]]} for k, height in enumerate(table["height"])]
