"""The people's sleep clips: LieDown (once, from Sit on a bed's side), Sleep (loop) and GetUp (once, back to Sit). gp_clips.py adds them to its CLIPS.

The chain is SitDown, Sit, LieDown, Sleep, GetUp, Sit, StandUp. The root stays where Sit has it: the person sits on the bed's side facing away from it,
swings the legs up to their right and lies down on the back with the head toward their left (the root's +x in the GLB). One convention, not mirrored:
the bed's headboard is on the sitter's left. art/data/lie_moves.json says where the head, the heels and the bed's edge are for each person.

The lying surface in the clips is as high as Sit's seat (gp_seat.SEAT_TOP): for a mattress of another height a game moves the root up by the difference.
The head lies on a pillow PILLOW higher than that. The skirts and coats keep the shape of pressed cloth ("Seated") all through.

Everything is measured from the rig's own meshes, so another body needs no numbers of its own. A state is where the hips, ankles and wrists are (world
metres in the root's frame: +x the person's left, -y ahead, z up), how the trunk and head are turned, and which way hands, feet, knees and elbows point.
"""

import json
import math

import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector

import clip_kit
import common
import gp_seat
import kit_hands
import people_tuck

FPS = 60
SURFACE = gp_seat.SEAT_TOP      # the lying surface in the clips, metres
PILLOW = 0.08                   # the pillow's top over it
INTO = 0.40                     # from the bed's side edge (at the seat's front edge) to the middle of the sleeper
SINK = 0.007                    # how far the lowest cloth of what rests goes into the surface
HAND_SINK = 0.004
FINGER_GIVE = 0.006
BREATHS = 2                     # in one loop of Sleep
LOOP = 7.0                      # seconds
SIDES = (("l", 1), ("r", -1))
ARMS = ("upperarm", "lowerarm", "hand")
DIGITS = ("thumb", "index", "middle", "ring", "pinky")
SPREAD = 8                      # keys either side over which a correction is carried
LIMIT = 7.0                    # degrees an arm bone turns from one key to the next at the most
CLEAR = .006                    # metres a moving forearm or hand may be in the trunk or a thigh
ARM_BONES = tuple(f"{bone}_{side}" for side in "lr" for bone in ARMS)
END = 14                        # keys over which a move leaves Sit's exact pose, or comes to it
PROPERTY = "lie_fit"
DATA = common.REPO / "art" / "data" / "lie_moves.json"
# the legs asleep, left then right: degrees apart from the middle line, how far the toes turn out, how far they point
LEGS_APART, TURN_OUT, TOES = (5.0, 8.0), (14.0, 30.0), (22.0, 34.0)
HEAD_TURN = 9.0                 # degrees the sleeping face is turned toward the edge


def _rot(x=0.0, y=0.0, z=0.0):
    return Euler((math.radians(x), math.radians(y), math.radians(z)), "XYZ").to_matrix()


def _delta(rig, name):
    """How a posed bone is turned from rest (armature space)."""
    pb = rig.pose.bones[name]
    return (pb.matrix.to_3x3() @ pb.bone.matrix_local.to_3x3().inverted()).to_quaternion()


def _lens(rig, a, b, c):
    bones = rig.data.bones
    return (bones[b].head_local - bones[a].head_local).length, (bones[c].head_local - bones[b].head_local).length


# ----------------------------------------------------------------------------------------------------------------- one state -> a pose

def apply(rig, gp, st, breath=0.0):
    """Pose the rig as the state has it."""
    gp.reset(rig)
    s = rig.scale.x
    turn = gp.turn
    hip = Vector(st["hip"]) / s
    turn(rig, "pelvis", x=-st["lean"], y=st["roll"], z=st["yaw"])
    turn(rig, "pelvis", shift=hip - rig.pose.bones["pelvis"].head)
    side_axis = Matrix.Rotation(math.radians(st["yaw"]), 3, "Z") @ Vector((1.0, 0.0, 0.0))
    front = _delta(rig, "pelvis") @ Vector((0.0, -1.0, 0.0))

    def bend(name, degrees):
        """Turn a bone forward (+) about the body's own side-to-side axis."""
        pb = rig.pose.bones[name]
        axis = (_delta(rig, pb.parent.name) @ Vector((1.0, 0.0, 0.0))) if pb.parent else side_axis
        _about(rig, name, axis, degrees)

    for name, part in (("spine_01", .3), ("spine_02", .35), ("spine_03", .35)):
        bend(name, st["curl"] * part)
    for name, degrees in (("spine_01", .7), ("spine_02", .8), ("spine_03", -1.5), ("neck_01", -.6)):
        bend(name, degrees * breath)                                   # the chest rises and the head stays where it lies
    for name, part in (("neck_01", .55), ("Head", .45)):
        bend(name, st["nod"] * part)
    for name, part in (("neck_01", .4), ("Head", .6)):
        pb = rig.pose.bones[name]
        _about(rig, name, _delta(rig, pb.parent.name) @ Vector((0.0, 0.0, 1.0)), st["look"] * part)
    for name, sgn in SIDES:
        _about(rig, f"clavicle_{name}", front, -sgn * 2.4 * breath)
    for n, (side, sgn) in enumerate(SIDES):
        ankle = Vector(st["ankle"][n]) / s
        foot = Quaternion(st["foot"][n]).to_matrix() @ rig.data.bones[f"foot_{side}"].matrix_local.to_3x3()
        rig.pose.bones[f"ball_{side}"].rotation_quaternion = (1, 0, 0, 0)
        clip_kit.plant(rig, f"thigh_{side}", f"calf_{side}", f"foot_{side}", ankle, foot, Vector(st["knee"][n]).normalized())
        kit_hands.close(rig, sgn, "relaxed")
        wrist = Vector(st["wrist"][n]) / s
        hand = Quaternion(st["hand"][n]).to_matrix() @ rig.data.bones[f"hand_{side}"].matrix_local.to_3x3()
        clip_kit.plant(rig, f"upperarm_{side}", f"lowerarm_{side}", f"hand_{side}", wrist, hand, Vector(st["elbow"][n]).normalized())
        for name in (f"{b}_{side}" for b in (*ARMS, "thigh", "calf", "foot")):
            rig.pose.bones[name].location = (0, 0, 0)
            rig.pose.bones[name].scale = (1, 1, 1)
    bpy.context.view_layer.update()
    people_tuck.pose(rig, st["tuck"])
    shut(rig, st["lids"])


def _about(rig, name, axis, degrees):
    pb = rig.pose.bones[name]
    head = pb.head.copy()
    m = Matrix.Translation(head) @ Matrix.Rotation(math.radians(degrees), 4, axis) @ Matrix.Translation(-head) @ pb.matrix
    pb.matrix = m
    bpy.context.view_layer.update()


def shut(rig, share):
    """The eyelids `share` of the way shut (rigs without lids are left as they are)."""
    for name in ("eyelid_l", "eyelid_r"):
        if name in rig.pose.bones:
            rig.pose.bones[name].rotation_quaternion = Quaternion((1.0, 0.0, 0.0), math.radians(rig.get("eyelid_turn", 0.0) * share))
    bpy.context.view_layer.update()


def read_state(rig):
    """The state of the pose the rig is in (Sit's, to start a move from)."""
    s, pose = rig.scale.x, rig.pose.bones
    st = {"hip": list(pose["pelvis"].head * s), "tuck": 0.0, "yaw": 0.0, "lean": 0.0, "roll": 0.0, "curl": 0.0, "nod": 0.0, "look": 0.0, "lids": 0.0,
          "ankle": [], "foot": [], "knee": [], "wrist": [], "hand": [], "elbow": []}
    for side, _sgn in SIDES:
        for upper, lower, end, joint, key, carried in (("thigh", "calf", "foot", "ankle", "knee", "pelvis"),
                                                       ("upperarm", "lowerarm", "hand", "wrist", "elbow", f"clavicle_{side}")):
            top, mid, tip = (pose[f"{n}_{side}"].head.copy() for n in (upper, lower, end))
            line = (tip - top).normalized()
            out = (mid - top) - line * (mid - top).dot(line)
            st[joint].append(list(tip * s))
            st[key].append(list(_delta(rig, carried).inverted() @ out.normalized()))
            st["foot" if end == "foot" else "hand"].append(list(_delta(rig, f"{end}_{side}")))
    return st


# ----------------------------------------------------------------------------------------------------------------- the sleeping state

class Look:
    """The rig's surface in regions."""

    def __init__(self, rig):
        self.body = gp_seat.Body(rig, cuts=3)
        self.body.press(1.0)
        of = self.body.of
        self.of_mesh = self.body.mesh_faces.repeat(len(self.body.shares))
        self.regions = {
            "back": of("spine", "clavicle"), "bottom": of("pelvis", "thigh"), "calf": of("calf"), "heel": of("foot", "ball"),
            "head": of("Head", "neck", "Eye", "eyelid"),
            "arm": {side: of(*[f"{n}_{side}" for n in ("lowerarm", "hand")], *[f"{f}_0{k}_{side}" for f in DIGITS for k in (1, 2, 3, 4)]) for side in "lr"},
            "leg": {side: of(*[f"{n}_{side}" for n in ("calf", "foot", "ball")]) for side in "lr"},
            "hand": {side: of(f"hand_{side}", *[f"{f}_0{k}_{side}" for f in DIGITS for k in (1, 2, 3, 4)]) for side in "lr"},
            "trunk": of("pelvis", "spine", "thigh"),
            "palm": of("hand"), "upper": of("upperarm"), "upper_l": of("upperarm_l"),
        }
        self.cache = None

    def points(self):
        return self.body.points()

    def low(self, points, mask):
        """The lowest point of each mesh in a region (metres): (the lowest of those, the highest of those)."""
        found = [float(points[mask & (self.of_mesh == m), 2].min()) for m in np.unique(self.of_mesh[mask])]
        return min(found), max(found)


def _leg_state(st, n, hip_joint, bend, lift, lengths):
    """Put ankle n where a knee bent `bend` degrees has it, `lift` degrees up from the hip joint, feet toward -x; the knee points up."""
    thigh, shin = lengths
    sgn = SIDES[n][1]
    apart = math.radians(LEGS_APART[n])
    far = math.sqrt(thigh * thigh + shin * shin + 2 * thigh * shin * math.cos(math.radians(bend)))
    up = math.radians(lift)
    way = Vector((-math.cos(up) * math.cos(apart), -sgn * math.cos(up) * math.sin(apart), math.sin(up)))      # lying, their left is toward -y
    body = Matrix.Rotation(math.radians(-90), 3, "Z") @ _rot(x=-90)
    st["ankle"][n] = list(hip_joint + way * far)
    st["knee"][n] = [sgn * math.sin(math.radians(TURN_OUT[n] * .4)), -1.0, 0.0]
    st["foot"][n] = list((body @ _rot(z=sgn * TURN_OUT[n]) @ _rot(x=TOES[n] + lift)).to_quaternion())


def _lying_hands(rig, st):
    """The left arm beside the body on the bed, the right hand on the belly. Positions from the posed shoulders and trunk."""
    s = rig.scale.x
    body = Matrix.Rotation(math.radians(-90), 3, "Z") @ _rot(x=-90)
    pose = rig.pose.bones
    upper, lower = _lens(rig, "upperarm_l", "lowerarm_l", "hand_l")
    reach = (upper + lower) * s
    shoulder = pose["upperarm_l"].head * s
    st["wrist"][0] = [shoulder.x - reach * .93, shoulder.y - st["out"], st["left"]]
    st["hand"][0] = list((body @ _rot(z=-90) @ _rot(y=90 - 8)).to_quaternion())
    st["elbow"][0] = [1.0, 0.25, 0.0]
    pelvis = pose["pelvis"].head * s
    spine = pose["spine_02"].head * s
    st["wrist"][1] = [pelvis.x + (spine.x - pelvis.x) * .55, spine.y + st["off"], st["rest"]]
    st["hand"][1] = list((body @ _rot(y=180 + 20) @ _rot(x=90)).to_quaternion())
    st["elbow"][1] = [-1.0, 0.55, 0.0]


def _solve(value, step, miss, rounds=8, limit=None):
    """The value at which miss(value) is 0, by secant steps (miss must rise or fall steadily near it)."""
    a, fa = value, miss(value)
    b = value + step
    for _ in range(rounds):
        fb = miss(b)
        if abs(fb) < .0008 or abs(fb - fa) < 1e-7:
            break
        c = b - fb * (b - a) / (fb - fa)
        c = max(b - 4 * abs(step), min(b + 4 * abs(step), c))
        if limit:
            c = max(limit[0], min(limit[1], c))
        a, fa, b = b, fb, c
        if abs(a - b) < 1e-5:
            break
    miss(b)
    return b


def _base_lying(rig):
    """A first guess at the sleeping state."""
    s = rig.scale.x
    st = {"hip": [0.0, 0.0, SURFACE + .13 * s], "yaw": -90.0, "lean": 82.0, "roll": 0.0, "curl": 0.0, "nod": 16.0, "look": HEAD_TURN, "lids": 1.0, "tuck": 1.0, "ankle": [[-.8, -.1, .55], [-.8, .1, .55]], "foot": [[1, 0, 0, 0]] * 2, "knee": [[0, -1, 0]] * 2,
          "wrist": [[0, -.3, .5], [0, 0, .75]], "hand": [[1, 0, 0, 0]] * 2, "elbow": [[1, 0, 0], [-1, 0, 0]], "out": .12, "off": .13, "rest": SURFACE + .34, "left": SURFACE + .06}
    st["leg"] = [[10.0, -3.0], [10.0, -3.0]]
    return st


def _pose_lying(rig, gp, st, look_):
    lengths = [v * rig.scale.x for v in _lens(rig, "thigh_l", "calf_l", "foot_l")]
    apply(rig, gp, st)                                              # the trunk first: the hip joints come from it
    for n, (side, _) in enumerate(SIDES):
        joint = rig.pose.bones[f"thigh_{side}"].head * rig.scale.x
        _leg_state(st, n, joint, *st["leg"][n], lengths)
    _lying_hands(rig, st)
    apply(rig, gp, st)
    return look_.points()


def sleeping(rig, gp):
    """The sleeping state of this rig, solved so that bottom, back, head, calves and heels rest on the bed and the pillow; kept on the rig."""
    if PROPERTY in rig:
        return json.loads(rig[PROPERTY])
    look_ = Look(rig)
    fit = gp_seat.fit(rig, gp)
    edge = fit["chair"] + gp_seat.SEAT_FRONT
    st = _base_lying(rig)
    st["hip"][1] = -edge + INTO
    reg = look_.regions

    def measure(mask):
        points = _pose_lying(rig, gp, st, look_)
        return look_.low(points, mask)[0]

    def hips(z):
        st["hip"][2] = z
        return measure(reg["bottom"]) - (SURFACE - SINK)

    def lean(v):
        st["lean"] = v
        return measure(reg["back"]) - (SURFACE - SINK)

    def nod(v):
        st["nod"] = v
        return measure(reg["head"]) - (SURFACE + PILLOW - SINK)

    for _ in range(3):
        st["hip"][2] = _solve(st["hip"][2], .02, hips)
        st["lean"] = _solve(st["lean"], 4.0, lean, limit=(60.0, 100.0))
    st["nod"] = _solve(st["nod"], 8.0, nod, limit=(-20.0, 55.0))
    for _ in range(3):
        for n in (0, 1):
            side = "lr"[n]

            def calf(v, n=n, side=side):
                st["leg"][n][0] = v
                return measure(reg["calf"] & reg["leg"][side]) - (SURFACE - SINK)

            def heel(v, n=n, side=side):
                st["leg"][n][1] = v
                return measure(reg["heel"] & reg["leg"][side]) - (SURFACE - SINK)

            st["leg"][n][0] = _solve(st["leg"][n][0], 4.0, calf, rounds=6, limit=(3.0, 50.0))
            st["leg"][n][1] = _solve(st["leg"][n][1], 4.0, heel, rounds=6, limit=(-22.0, 18.0))
    _settle_hands(rig, gp, st, look_)
    points = _pose_lying(rig, gp, st, look_)
    st["head_at"] = [float(v) for v in points[look_.body.of("Head")].mean(axis=0)]
    st["cover"] = _cover(rig, points, look_)
    rig[PROPERTY] = json.dumps(st)
    gp.reset(rig)
    return st


def _settle_hands(rig, gp, st, look_):
    """The left hand down onto the bed clear of the body; the right hand down onto the belly."""
    arms = gp_seat.Arms(rig, 1.0)
    _settle_left(rig, gp, st, look_, arms)
    _settle_right(rig, gp, st, look_, arms)


def _settle_left(rig, gp, st, look_, arms):
    reg = look_.regions
    for _ in range(6):
        _pose_lying(rig, gp, st, look_)
        trunk = arms.depth("l")[0]
        if trunk <= .001:
            break
        st["out"] += max(.02, trunk * 1.2)
    for _ in range(5):
        points = _pose_lying(rig, gp, st, look_)
        hand = SURFACE - HAND_SINK - look_.low(points, reg["arm"]["l"])[0]
        sleeve = SURFACE - SINK - look_.low(points, reg["upper_l"])[0]       # a thick sleeve: lifting the wrist raises the upper arm half as much
        st["left"] += max(hand, 2 * sleeve)


def _settle_right(rig, gp, st, look_, arms):
    reg = look_.regions
    best = None
    for off in (.13, .17, .21, .25, .09, .05):                   # the last two for a narrow body
        st["off"], st["rest"] = off, SURFACE + .34
        over = False
        for _ in range(5):
            points = _pose_lying(rig, gp, st, look_)
            own = points[reg["hand"]["r"]]
            top = gp_seat.top_under(own, arms.body.triangles("pelvis", "spine", "thigh"))
            palm = reg["palm"][reg["hand"]["r"]]
            gap = own[:, 2] - top + np.where(palm, 0.0, FINGER_GIVE)          # the palm rests; the curled fingers may press a little into the cloth
            gap = gap[np.isfinite(gap)]
            over = len(gap) > 0
            if not over:
                break
            st["rest"] -= float(gap.min() + HAND_SINK)
        if not over:                                                # beside the body, not on it
            continue
        _pose_lying(rig, gp, st, look_)
        deep = arms.depth("r")[0]
        if best is None or deep < best[0]:
            best = deep, off, st["rest"]
        if deep <= .006:
            break
    _, st["off"], st["rest"] = best


def _cover(rig, points, look_):
    """What a blanket has to pass over: metres from the lying surface, the most over every outfit."""
    s = rig.scale.x
    pose = rig.pose.bones
    hip = pose["pelvis"].head.x * s
    shoulder = pose["upperarm_l"].head.x * s
    middle = pose["pelvis"].head.y * s
    body = ~look_.regions["head"]

    def band(x0, x1):
        return body & (points[:, 0] >= x0) & (points[:, 0] <= x1)

    def high(mask):
        return round(float(points[mask, 2].max()) - SURFACE, 3) if mask.any() else 0.0

    return {"hip": high(band(hip - .12, hip + .12)), "shoulder": high(band(shoulder - .12, shoulder + .08)),
            "feet": high(look_.regions["heel"]), "all": high(body),
            "width": [round(float(points[body, 1].min()) - middle, 3), round(float(points[body, 1].max()) - middle, 3)],
            "length": [round(float(points[:, 0].min()), 3), round(float(points[:, 0].max()), 3)]}


def sleep(rig, t, gp):
    """Lying asleep on the back: two slow breaths a loop, nothing else moves."""
    st = sleeping(rig, gp)
    breath = .5 - .5 * math.cos(2 * math.pi * BREATHS * t)
    now = dict(st, wrist=[list(w) for w in st["wrist"]])
    now["wrist"][1][2] += .007 * breath
    apply(rig, gp, now, breath)


# ----------------------------------------------------------------------------------------------------------------- the moves

def _pchip(times, values, t):
    """A smooth curve through the keys that never passes them (monotone cubic), level at both ends."""
    n = len(times)
    if t <= times[0]:
        return values[0]
    if t >= times[-1]:
        return values[-1]
    k = max(i for i in range(n - 1) if times[i] <= t)

    def slope(i):
        if i in (0, n - 1):
            return 0.0
        a = (values[i] - values[i - 1]) / (times[i] - times[i - 1])
        b = (values[i + 1] - values[i]) / (times[i + 1] - times[i])
        return 0.0 if a * b <= 0 else 2 * a * b / (a + b)

    h = times[k + 1] - times[k]
    u = (t - times[k]) / h
    return (values[k] * (2 * u ** 3 - 3 * u * u + 1) + slope(k) * h * (u ** 3 - 2 * u * u + u)
            + values[k + 1] * (-2 * u ** 3 + 3 * u * u) + slope(k + 1) * h * (u ** 3 - u * u))


NUMBERS = ("yaw", "lean", "roll", "curl", "nod", "look", "lids", "tuck")
VECTORS = ("ankle", "knee", "wrist", "elbow")
TURNS = ("foot", "hand")


def _track(keys, t):
    """The state at t of keys [(seconds, state)]."""
    times = [at for at, _ in keys]
    out = {name: _pchip(times, [k[name] for _, k in keys], t) for name in NUMBERS}
    out["hip"] = [_pchip(times, [k["hip"][i] for _, k in keys], t) for i in range(3)]
    for name in VECTORS:
        out[name] = [[_pchip(times, [k[name][n][i] for _, k in keys], t) for i in range(3)] for n in (0, 1)]
    for name in TURNS:
        out[name] = []
        for n in (0, 1):
            quats = []
            for _, k in keys:
                q = Quaternion(k[name][n])
                if quats and q.dot(quats[-1]) < 0:
                    q.negate()
                quats.append(q)
            q = Quaternion([_pchip(times, [q[i] for q in quats], t) for i in range(4)])
            out[name].append(list(q.normalized()))
    return out


def _state(base, **changes):
    out = json.loads(json.dumps({k: base[k] for k in (*NUMBERS, "hip", *VECTORS, *TURNS)}))
    out.update(changes)
    return out


def _q(m):
    return list(m.to_quaternion())


def _on_bed_hand(yaw):
    """A hand flat on the bed, its fingers pointing `yaw` degrees from the person's own side."""
    return _q(Matrix.Rotation(math.radians(yaw), 3, "Z"))


def _down_keys(rig, sit, lie, y_edge):
    """LieDown: turn the hips and lean back onto the left hand, bring both legs up and along, let the shoulders and the head down, settle, shut the eyes."""
    s = rig.scale.x
    lay, top = lie["hip"], SURFACE                             # behind y_edge (greater y) is the bed
    plant = [.36 * s, max(sit["hip"][1] + .20, y_edge + .14), top + .045]
    hand_l = _on_bed_hand(40.0)
    mid_hip = [0.02, (sit["hip"][1] + lay[1]) * .5 + .02, max(sit["hip"][2], lay[2]) + .02]
    k0 = _state(sit)
    look = _state(sit, look=24.0, nod=6.0)
    lean_on = _state(sit, lean=22.0, roll=12.0, yaw=-14.0, curl=4.0, look=14.0, nod=10.0,
                     hip=[0.0, sit["hip"][1] + .07, sit["hip"][2] + .012])
    lean_on["wrist"] = [plant, [sit["wrist"][1][0] + .02, sit["wrist"][1][1] - .02, sit["wrist"][1][2] + .03]]
    lean_on["hand"] = [hand_l, sit["hand"][1]]
    lean_on["elbow"] = [[1.0, 0.45, 0.0], sit["elbow"][1]]
    swing = _state(lie, lids=0.0, tuck=0.0, lean=46.0, yaw=-58.0, roll=8.0, curl=14.0, nod=16.0, look=0.0, hip=mid_hip)
    # knees drawn up, the feet over the edge of the bed, before they go along it
    swing["ankle"] = [[-.22 * s, y_edge - .06, top + .24], [-.10 * s, y_edge + .08, top + .27]]
    swing["knee"] = [[0.1, -1.0, 0.0], [-0.1, -1.0, 0.0]]
    swing["foot"] = [_q(Matrix.Rotation(math.radians(-58), 3, "Z") @ _rot(x=16))] * 2
    swing["wrist"] = [plant, [mid_hip[0] - .16 * s, mid_hip[1] - .05, mid_hip[2] + .20]]
    swing["hand"] = [hand_l, lie["hand"][1]]
    swing["elbow"] = [[1.0, 0.45, 0.0], [-1.0, 0.6, 0.0]]
    lifting = _state(swing, yaw=-36.0, lean=34.0, roll=12.0, curl=10.0,
                     hip=[0.01, sit["hip"][1] + .14, sit["hip"][2] + .03])
    lifting["ankle"] = [[.02, y_edge - .26, top - .02], [.14 * s, y_edge - .12, top + .08]]
    lifting["foot"] = [_q(Matrix.Rotation(math.radians(-28), 3, "Z") @ _rot(x=20))] * 2
    lifting["wrist"] = [plant, [sit["wrist"][1][0], sit["wrist"][1][1] + .06, sit["wrist"][1][2] + .08]]
    along = _state(lie, lids=0.0, tuck=0.3, lean=56.0, roll=6.0, curl=12.0, nod=22.0, look=0.0)
    along["ankle"] = [[lie["ankle"][0][0] * .9, lie["ankle"][0][1], lie["ankle"][0][2] + .07],
                      [lie["ankle"][1][0] * .88, lie["ankle"][1][1], lie["ankle"][1][2] + .09]]
    along["wrist"] = [[lie["hip"][0] + .18 * s, lie["hip"][1] - .34, top + .05], [lie["wrist"][1][0], lie["wrist"][1][1] + .02, lie["wrist"][1][2] + .14]]
    along["elbow"] = [[1.0, 0.4, 0.0], [-1.0, 0.55, 0.0]]
    down = _state(lie, lids=0.15, lean=lie["lean"] - 3.0, curl=4.0, nod=lie["nod"] + 14.0, look=2.0)
    down["wrist"] = [[lie["wrist"][0][0], lie["wrist"][0][1] - .03, lie["wrist"][0][2] + .03],
                     [lie["wrist"][1][0], lie["wrist"][1][1], lie["wrist"][1][2] + .06]]
    head = _state(lie, lids=0.45)
    head["wrist"] = [lie["wrist"][0], [lie["wrist"][1][0], lie["wrist"][1][1], lie["wrist"][1][2] + .012]]
    end = _state(lie)
    return [(0.0, k0), (.22, look), (.62, lean_on), (1.02, lifting), (1.38, swing), (1.86, along), (2.34, down), (2.70, head), (3.0, end)]


def _up_keys(rig, sit, lie, y_edge):
    """GetUp: open the eyes, roll toward the edge, push up on the left arm while the legs go over the edge and down, land the feet, sit."""
    s = rig.scale.x
    lay, top = lie["hip"], SURFACE
    hand_l = _on_bed_hand(-6.0)
    start = _state(lie)
    wake = _state(lie, lids=0.0, look=20.0, nod=lie["nod"] + 6.0)
    roll = _state(lie, lids=0.0, tuck=0.85, roll=34.0, look=26.0, nod=lie["nod"] + 12.0, curl=10.0,
                  hip=[lay[0], lay[1] - .06, lay[2] + .015])
    roll["wrist"] = [[lay[0] + .40 * s, max(lay[1] - .34, y_edge + .08), top + .045], [lay[0] + .30 * s, lay[1] - .22, top + .25]]
    roll["hand"] = [hand_l, lie["hand"][1]]
    roll["elbow"] = [[1.0, 0.5, 0.0], [-0.4, -0.4, -1.0]]
    roll["ankle"] = [[lie["ankle"][0][0] * .82, lie["ankle"][0][1] - .07, lie["ankle"][0][2] + .05],
                     [lie["ankle"][1][0] * .84, lie["ankle"][1][1] - .12, lie["ankle"][1][2] + .09]]
    push = _state(roll, tuck=0.0, roll=20.0, yaw=-62.0, lean=42.0, curl=12.0, look=4.0, nod=12.0,
                  hip=[lay[0], lay[1] - .12, max(sit["hip"][2], lay[2]) + .02])
    push["ankle"] = [[-.30 * s, y_edge - .12, top + .16], [-.36 * s, y_edge - .02, top + .24]]
    push["knee"] = [[0.1, -1.0, 0.0], [-0.1, -1.0, 0.0]]
    push["foot"] = [_q(Matrix.Rotation(math.radians(-58), 3, "Z") @ _rot(x=20))] * 2
    push["wrist"] = [roll["wrist"][0], [sit["hip"][0] - .24 * s, sit["hip"][1] - .10, sit["hip"][2] + .26]]
    over = _state(sit, yaw=-24.0, lean=14.0, roll=10.0, curl=8.0, nod=8.0,
                  hip=[0.0, sit["hip"][1] + .06, sit["hip"][2] + .015])
    over["ankle"] = [[sit["ankle"][0][0], sit["ankle"][0][1] - .02, sit["ankle"][0][2] + .06], [.02, y_edge - .20, top - .10]]
    over["wrist"] = [[.38 * s, y_edge + .12, top + .05], sit["wrist"][1]]
    over["hand"] = [hand_l, sit["hand"][1]]
    over["elbow"] = [[1.0, 0.45, 0.0], sit["elbow"][1]]
    land = _state(sit, lean=-12.0, curl=6.0, nod=6.0)
    land["wrist"] = [[sit["wrist"][0][0] + .06, sit["wrist"][0][1] + .02, sit["wrist"][0][2] + .07], sit["wrist"][1]]
    end = _state(sit)
    return [(0.0, start), (.40, wake), (.95, roll), (1.50, push), (2.05, over), (2.55, land), (3.0, end)]


def _over_edge(points, mask, edge):
    """How far (metres) the deepest of a region's points is inside the bed: behind its edge and under its top."""
    inside = mask & (points[:, 1] > edge + .004) & (points[:, 2] < SURFACE - .0085)
    return float(SURFACE - .0085 - points[inside, 2].min()) if inside.any() else 0.0


def _correct(rig, gp, look_, st, edge):
    """What keeping out of the bed takes of this state: (hips up, [ankles up], [wrists up]), metres."""
    hips, ankles, wrists = 0.0, [0.0, 0.0], [0.0, 0.0]
    for _ in range(10):
        now = dict(st, hip=[st["hip"][0], st["hip"][1], st["hip"][2] + hips],
                   ankle=[[a[0], a[1], a[2] + ankles[n]] for n, a in enumerate(st["ankle"])],
                   wrist=[[w[0], w[1], w[2] + wrists[n]] for n, w in enumerate(st["wrist"])])
        apply(rig, gp, now)
        points = look_.points()
        deep = [_over_edge(points, look_.regions["trunk"] | look_.regions["back"] | look_.regions["head"] | look_.regions["upper"], edge)]
        deep += [_over_edge(points, look_.regions["leg"][side], edge) for side in "lr"]
        deep += [_over_edge(points, look_.regions["arm"][side], edge) for side in "lr"]
        if max(deep) <= .0006:
            break
        hips += deep[0]
        for n in (0, 1):
            ankles[n] += 1.15 * deep[1 + n]
            wrists[n] += 1.15 * deep[3 + n]
    return hips, ankles, wrists


def _spread(values):
    wide = [max(values[max(0, k - SPREAD):k + SPREAD + 1]) for k in range(len(values))]
    return [sum(part) / len(part) for part in (wide[max(0, k - SPREAD):k + SPREAD + 1] for k in range(len(wide)))]


SECONDS = {"LieDown": 3.0, "GetUp": 3.0}
KEYS = {"LieDown": _down_keys, "GetUp": _up_keys}


def _ends(rig, gp):
    """(Sit's first pose as a state, the sleeping state, the edge's y)."""
    lie = sleeping(rig, gp)
    fit = gp_seat.fit(rig, gp)
    gp.reset(rig)
    gp.seated(rig, 0.0)
    bpy.context.view_layer.update()
    sit = read_state(rig)
    turns = {pb.name: pb.rotation_quaternion.copy() for pb in rig.pose.bones}
    slide = rig.pose.bones["pelvis"].location.copy()
    return sit, lie, -(fit["chair"] + gp_seat.SEAT_FRONT), turns, slide


def _moves(rig, gp, name):
    sit, lie, edge, turns, slide = _ends(rig, gp)
    return KEYS[name](rig, sit, lie, edge), edge, turns, slide


def _calmed(turns):
    """One bone's turns over a move, with every step larger than LIMIT degrees evened out with its neighbors; the ends stay."""
    out = [Quaternion(turns[0])]
    for turn in turns[1:]:
        q = Quaternion(turn)
        if q.dot(out[-1]) < 0:
            q.negate()
        out.append(q)
    for _ in range(3000):
        fast = {i for k, (a, b) in enumerate(zip(out, out[1:])) if a.dot(b) < math.cos(math.radians(LIMIT / 2)) for i in (k, k + 1)}
        fast -= {0, len(out) - 1}
        if not fast:
            break
        for i in sorted(fast):
            out[i] = Quaternion([(out[i - 1][c] + 2 * out[i][c] + out[i + 1][c]) / 4 for c in range(4)]).normalized()
    return [list(q) for q in out]


def _out_of_body(rig, gp, arms, st):
    """How far each wrist has to move (world, metres) for its forearm and hand to stay out of the trunk (out to the chest's front) and the thighs (up)."""
    pushes = [Vector((0.0, 0.0, 0.0)), Vector((0.0, 0.0, 0.0))]
    for _ in range(10):
        apply(rig, gp, dict(st, wrist=[list(Vector(w) + push) for w, push in zip(st["wrist"], pushes)]))
        front = _delta(rig, "spine_02") @ Vector((0.0, -1.0, 0.0))
        depths = [arms.depth(side) for side, _ in SIDES]
        if max(max(d) for d in depths) <= CLEAR:
            break
        for push, (trunk, thigh) in zip(pushes, depths):
            if trunk > CLEAR:
                push += front * min(trunk, .08)
            if thigh > CLEAR:
                push.z += min(thigh, .08)
    return pushes


def _spread_ways(ways):
    """Like _spread, for the wrists' pushes: the longest within reach, then evened out."""
    wide = [max(ways[max(0, k - SPREAD):k + SPREAD + 1], key=lambda w: w.length) for k in range(len(ways))]
    return [sum(part, Vector((0.0, 0.0, 0.0))) / len(part) for part in (wide[max(0, k - SPREAD):k + SPREAD + 1] for k in range(len(wide)))]


def _table(rig, gp, name, keys, edge):
    """The corrections at every key of a move, smoothed over the whole of it, kept on the rig."""
    key = f"lie_{name}"
    if key in rig:
        return json.loads(rig[key])
    look_ = Look(rig)
    count = round(SECONDS[name] * FPS)
    found = [_correct(rig, gp, look_, _track(keys, k / count * SECONDS[name]), edge) for k in range(count + 1)]
    ramp = [min(1.0, k / END, (count - k) / END) for k in range(count + 1)]
    arms = gp_seat.Arms(rig, 1.0)
    pushes = []
    for k, (hips, _ankles, wrists) in enumerate(found):
        st = _track(keys, k / count * SECONDS[name])
        st["hip"][2] += hips
        for n in (0, 1):
            st["wrist"][n][2] += wrists[n]
        pushes.append(_out_of_body(rig, gp, arms, st))
    table = {"hips": [v * r for v, r in zip(_spread([f[0] for f in found]), ramp)],
             "ankle": [[v * r for v, r in zip(_spread([f[1][n] for f in found]), ramp)] for n in (0, 1)],
             "wrist": [[v * r for v, r in zip(_spread([f[2][n] for f in found]), ramp)] for n in (0, 1)],
             "push": [[list(v * r) for v, r in zip(_spread_ways([p[n] for p in pushes]), ramp)] for n in (0, 1)]}
    rig[key] = json.dumps(table)
    arms = []
    for k in range(count + 1):
        _framed(rig, k / count, gp, name)
        arms.append([list(rig.pose.bones[bone].rotation_quaternion) for bone in ARM_BONES])
    table["arm"] = [_calmed([frame[n] for frame in arms]) for n in range(len(ARM_BONES))]
    rig[key] = json.dumps(table)
    return table


def _framed(rig, t, gp, name):
    """The pose at t of a move, before its arms are evened out."""
    keys, _edge, sit_turns, sit_slide = _moves(rig, gp, name)
    table = json.loads(rig[f"lie_{name}"])
    count = len(table["hips"]) - 1
    k = round(t * count)
    st = _track(keys, t * SECONDS[name])
    st["hip"][2] += table["hips"][k]
    for n in (0, 1):
        st["ankle"][n][2] += table["ankle"][n][k]
        st["wrist"][n][2] += table["wrist"][n][k]
        st["wrist"][n] = list(Vector(st["wrist"][n]) + Vector(table["push"][n][k]))
    apply(rig, gp, st)
    from_sit = (t if name == "LieDown" else 1.0 - t) * count / END          # out of Sit's exact pose, or into it
    if from_sit < 1.0:
        share = from_sit * from_sit * (3 - 2 * from_sit)
        for pb in rig.pose.bones:
            pb.rotation_quaternion = sit_turns[pb.name].slerp(pb.rotation_quaternion.copy(), share)
        pelvis = rig.pose.bones["pelvis"]
        pelvis.location = sit_slide.lerp(pelvis.location.copy(), share)
        bpy.context.view_layer.update()


def play(rig, t, gp, name):
    """Pose the rig at t (0..1) of LieDown or GetUp."""
    keys, edge = _moves(rig, gp, name)[:2]
    table = _table(rig, gp, name, keys, edge)
    _framed(rig, t, gp, name)
    k = round(t * (len(table["hips"]) - 1))
    for bone, turns in zip(ARM_BONES, table["arm"]):
        rig.pose.bones[bone].rotation_quaternion = turns[k]
    bpy.context.view_layer.update()


def clips(gp):
    """{name: (pose(rig, t), frames)} as gp_clips.CLIPS has them; gp: gp_clips' own names."""
    out = {name: (lambda rig, t, name=name: play(rig, t, gp, name), round(SECONDS[name] * FPS)) for name in SECONDS}
    out["Sleep"] = (lambda rig, t: sleep(rig, t, gp), round(LOOP * FPS))
    return out


NAMES = ("LieDown", "Sleep", "GetUp")

ABOUT = {
    "what": "How each person lies down on a bed, sleeps and gets up, one entry per model id. Clips LieDown (once), Sleep (loop) and GetUp (once).",
    "chain": "SitDown, Sit (on the bed's side), LieDown, Sleep, GetUp, Sit, StandUp: each clip starts on the last pose of the one before",
    "units": "metres in the world, at the model's own size; the root is the Sit root (sit_moves.json) and never moves",
    "direction": "sitting, the bed is behind the person and its headboard on their LEFT (+x in the GLB, +z is the way they face). They swing the legs up "
                 "to their right and lie on the back with the head toward +x. Not mirrored.",
    "surface": "the height the clips lie on. For a mattress of another height, move the root up by (mattress height - surface) before LieDown and back "
               "after GetUp (or during the clips' first and last second).",
    "pillow": "the pillow's top over the surface",
    "edge": "the bed's side edge, measured forward from the root",
    "lie": "the line the body lies along, measured BACK from the root (negative z in the GLB)",
    "head": "the middle of the sleeping head, toward the person's left (+x) from the root: put the pillow's middle there",
    "feet": "the far end of the feet, toward the person's right (-x) from the root; head side end: top (hat or hair included)",
    "cover": "what a blanket over the sleeper must pass over, over the surface: hip, shoulder, feet (toes), the highest of the body but the head (all), "
             "and width: from the lie line toward the edge (+z) and toward the wall side (-z)",
}


def record(rig, gp, who):
    """Write what a game needs about this person's lying into art/data/lie_moves.json, under its model id."""
    st = sleeping(rig, gp)
    fit = gp_seat.fit(rig, gp)
    cover = st["cover"]
    data = json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else {}
    data[who] = {"surface": SURFACE, "pillow": PILLOW, "edge": round(fit["chair"] + gp_seat.SEAT_FRONT, 3), "lie": round(st["hip"][1], 3),
                 "head": round(st["head_at"][0], 3), "feet": round(-cover["length"][0], 3), "top": cover["length"][1],
                 "cover": {"hip": cover["hip"], "shoulder": cover["shoulder"], "feet": cover["feet"], "all": cover["all"],
                           "width": [round(-cover["width"][0], 3), round(cover["width"][1], 3)]}}
    data["_about"] = ABOUT
    DATA.write_text(json.dumps(dict(sorted(data.items(), key=lambda item: (item[0] != "_about", item[0]))), indent=1) + "\n", encoding="utf-8", newline="\n")
