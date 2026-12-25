"""The people's sleep clips: LieDown (once, from Sit on a bed's side), Sleep (loop) and GetUp (once, back to Sit). gp_clips.py adds them to its CLIPS.

The chain is SitDown, Sit, LieDown, Sleep, GetUp, Sit, StandUp. The root stays where Sit has it: the person sits on the bed's side facing away from it,
swings the legs up to their right and lies down on the back with the head toward their left (the root's +x in the GLB). One convention, not mirrored:
the bed's headboard is on the sitter's left. art/data/lie_moves.json says where the head, the heels and the bed's edge are for each person.

The lying surface in the clips is as high as Sit's seat (gp_seat.SEAT_TOP): for a mattress of another height a game moves the root up by the difference.
The head lies on a pillow PILLOW higher than that. The skirts and coats keep the shape of pressed cloth ("Seated") all through.

Everything is measured from the rig's own meshes, so another body needs no numbers of its own. A state is where the hips, ankles and wrists are (world
metres in the root's frame: +x the person's left, -y ahead, z up), how the trunk and head are turned, and which way hands, feet, knees and elbows point.
"""

import contextlib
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
FINGER_GIVE = .007
BREATHS = 2                     # in one loop of Sleep
LOOP = 7.0                      # seconds
SIDES = (("l", 1), ("r", -1))
ARMS = ("upperarm", "lowerarm", "hand")
DIGITS = ("thumb", "index", "middle", "ring", "pinky")
SPREAD = 8                      # keys either side over which a correction is carried
LIMIT = 7.0                   # degrees an arm bone turns from one key to the next at the most
FASTEST = .064                  # metres a hand or a fingertip moves from one key to the next at the most
REACH = 3                       # keys a fast step's even turn reaches further each way at a time
ELBOW_OUT = 9.0                 # how much an elbow's pole turns out for each metre its wrist is pushed out of the body
CLEAR = .006                    # metres a moving forearm or hand may be in the trunk or a thigh
ARM_BONES = tuple(f"{bone}_{side}" for side in "lr" for bone in ARMS)
END = 14                        # keys over which a move leaves Sit's exact pose, or comes to it
PROPERTY = "lie_fit"
DATA = common.REPO / "art" / "data" / "lie_moves.json"
# the legs asleep, left then right: degrees apart from the middle line, how far the toes turn out, how far the knee is bent
LEGS_APART, TURN_OUT, BEND = (5.0, 8.0), (14.0, 30.0), (4.0, 8.0)
HEAD_TURN = 9.0                 # degrees the sleeping face is turned toward the edge
HEAD_SINK = .014                # how far the back of the head goes into the pillow, which is soft
TILT = 24.0                     # degrees the sleeping hand tilts from flat at the most, to follow the belly
PALM_SINK = .005                # how far the sleeping hand goes into the cloth of the belly
BREATH = {"spine_01": .7, "spine_02": .8, "spine_03": -1.5, "neck_01": -.6}      # degrees a full breath bends: the chest rises, the head stays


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

@contextlib.contextmanager
def _bare(rig):
    """The meshes not deformed in the viewport while poses are tried by the hundred: gp_seat.Body skins them itself."""
    shown = [m for o in clip_kit._meshes(rig) for m in o.modifiers if m.show_viewport]
    for modifier in shown:
        modifier.show_viewport = False
    try:
        yield
    finally:
        for modifier in shown:
            modifier.show_viewport = True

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
    for name, degrees in BREATH.items():
        bend(name, degrees * breath)
    for name, part in (("neck_01", .35), ("Head", .65)):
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
        _fingers(rig, sgn, st["flat"] if side == "r" else 0.0)
        wrist = _wrist(rig, st, n) / s
        hand = Quaternion(st["hand"][n]).to_matrix() @ rig.data.bones[f"hand_{side}"].matrix_local.to_3x3()
        clip_kit.plant(rig, f"upperarm_{side}", f"lowerarm_{side}", f"hand_{side}", wrist, hand, Vector(st["elbow"][n]).normalized())
        for name in (f"{b}_{side}" for b in (*ARMS, "thigh", "calf", "foot")):
            rig.pose.bones[name].location = (0, 0, 0)
            rig.pose.bones[name].scale = (1, 1, 1)
    bpy.context.view_layer.update()
    people_tuck.pose(rig, st["tuck"])
    shut(rig, st["lids"])


def _wrist(rig, st, n):
    """Where wrist n goes (world): where the state says, or, for the right one, `held` of the way to its place against the trunk as that is turned."""
    wrist = Vector(st["wrist"][n])
    if n == 1 and st.get("held", 0.0) > 0:
        near = rig.pose.bones["spine_02"].head * rig.scale.x + _delta(rig, "spine_02") @ Vector(st["rel"])
        wrist = wrist.lerp(near, st["held"])
    if "push" in st:
        wrist += Vector(st["push"][n])
    return wrist


def _rel(rig, wrist):
    """A world point as _wrist takes it: against the trunk as posed."""
    return list(_delta(rig, "spine_02").inverted() @ (Vector(wrist) - rig.pose.bones["spine_02"].head * rig.scale.x))


def _fingers(rig, sgn, flat):
    """A hand relaxed, or `flat` of the way to lying flat on something."""
    kit_hands.close(rig, sgn, "relaxed")
    if flat <= 0:
        return
    side = "l" if sgn > 0 else "r"
    digits = [pb for pb in rig.pose.bones if pb.name.startswith(DIGITS) and pb.name.endswith(side)]
    curled = {pb.name: pb.rotation_quaternion.copy() for pb in digits}
    kit_hands.close(rig, sgn, "rest")
    for pb in digits:
        pb.rotation_quaternion = curled[pb.name].slerp(pb.rotation_quaternion.copy(), flat)


def _under(points, triangles):
    """gp_seat.top_under, all points at once: the height of the highest triangle straight under or over each point (-inf where there is none)."""
    out = np.full(len(points), -np.inf)
    low, high = points[:, :2].min(axis=0), points[:, :2].max(axis=0)
    xy = triangles[:, :, :2]
    triangles = triangles[((xy.max(axis=1) >= low) & (xy.min(axis=1) <= high)).all(axis=1)]
    a, b, c = triangles[:, 0], triangles[:, 1], triangles[:, 2]
    det = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
    flat = np.abs(det) > 1e-10
    a, b, c, det = a[flat], b[flat], c[flat], det[flat]
    if not len(det):
        return out
    for start in range(0, len(points), 256):
        p = points[start:start + 256]
        px, py = p[:, 0, None] - c[:, 0], p[:, 1, None] - c[:, 1]
        u = ((b[:, 1] - c[:, 1]) * px + (c[:, 0] - b[:, 0]) * py) / det
        v = ((c[:, 1] - a[:, 1]) * px + (a[:, 0] - c[:, 0]) * py) / det
        height = np.where((u >= 0) & (v >= 0) & (u + v <= 1), u * a[:, 2] + v * b[:, 2] + (1 - u - v) * c[:, 2], -np.inf)
        out[start:start + 256] = height.max(axis=1)
    return out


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
          "flat": 0.0, "ankle": [], "foot": [], "knee": [], "wrist": [], "hand": [], "elbow": []}
    for side, _sgn in SIDES:
        for upper, lower, end, joint, key, carried in (("thigh", "calf", "foot", "ankle", "knee", "pelvis"),
                                                       ("upperarm", "lowerarm", "hand", "wrist", "elbow", f"clavicle_{side}")):
            top, mid, tip = (pose[f"{n}_{side}"].head.copy() for n in (upper, lower, end))
            line = (tip - top).normalized()
            out = (mid - top) - line * (mid - top).dot(line)
            st[joint].append(list(tip * s))
            st[key].append(list(_delta(rig, carried).inverted() @ out.normalized()))
            st["foot" if end == "foot" else "hand"].append(list(_delta(rig, f"{end}_{side}")))
    st["held"], st["rel"] = 0.0, _rel(rig, st["wrist"][1])
    return st


# ----------------------------------------------------------------------------------------------------------------- the sleeping state

class Look:
    """The rig's surface in regions."""

    def __init__(self, rig):
        self.body = gp_seat.Body(rig, cuts=2)
        self.body.press(1.0)
        of = self.body.of
        self.of_mesh = self.body.mesh_faces.repeat(len(self.body.shares))
        self.regions = {
            "back": of("spine", "clavicle"), "bottom": of("pelvis", "thigh"), "calf": of("calf"), "heel": of("foot", "ball"),
            "head": of("Head", "neck", "Eye", "eyelid"),
            "skull": of("Head", "Eye", "eyelid") & ~of("HeadTuck"), "hand_bone": {side: of(f"hand_{side}") for side in "lr"},
            "arm": {side: of(*[f"{n}_{side}" for n in ("lowerarm", "hand")], *[f"{f}_0{k}_{side}" for f in DIGITS for k in (1, 2, 3, 4)]) for side in "lr"},
            "leg": {side: of(*[f"{n}_{side}" for n in ("calf", "foot", "ball")]) for side in "lr"},
            "hand": {side: of(f"hand_{side}", *[f"{f}_0{k}_{side}" for f in DIGITS for k in (1, 2, 3, 4)]) for side in "lr"},
            "trunk": of("pelvis", "spine", "thigh"),
            "palm": of("hand"), "upper": of("upperarm"), "upper_l": of("upperarm_l"),
        }
        rest = np.einsum("sk,fkc->fsc", self.body.shares, self.body.rest[self.body.faces]).reshape(-1, 4)
        right = self.regions["hand_bone"]["r"]                          # at rest the palms face down
        self.regions["palm_under"] = right & (rest[:, 2] < np.median(rest[right, 2]))

    def points(self):
        return self.body.points()

    def low(self, points, mask):
        """The lowest point of each mesh in a region (metres): (the lowest of those, the highest of those)."""
        found = [float(points[mask & (self.of_mesh == m), 2].min()) for m in np.unique(self.of_mesh[mask])]
        return min(found), max(found)


def _leg_state(st, n, hip_joint, lift, toes, lengths):
    """Put ankle n `lift` degrees up from the hip joint, feet toward -x, the toes pointed `toes` degrees; the knee points up."""
    thigh, shin = lengths
    sgn = SIDES[n][1]
    apart = math.radians(LEGS_APART[n])
    far = math.sqrt(thigh * thigh + shin * shin + 2 * thigh * shin * math.cos(math.radians(BEND[n])))
    up = math.radians(lift)
    way = Vector((-math.cos(up) * math.cos(apart), -sgn * math.cos(up) * math.sin(apart), math.sin(up)))      # lying, their left is toward -y
    body = Matrix.Rotation(math.radians(-90), 3, "Z") @ _rot(x=-90)
    st["ankle"][n] = list(hip_joint + way * far)
    st["knee"][n] = [sgn * math.sin(math.radians(TURN_OUT[n] * .4)), -1.0, 0.0]
    st["foot"][n] = list((body @ _rot(z=sgn * TURN_OUT[n]) @ _rot(x=toes + lift)).to_quaternion())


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
    st["wrist"][1] = [pelvis.x + (spine.x - pelvis.x) * st.get("along", .55), spine.y + st["off"], st["rest"]]
    st["hand"][1] = st.get("hand_set") or _on_bed_hand(112.0)       # palm down, the fingers across the belly
    st["elbow"][1] = [-1.0, 0.55 - st.get("up", 0.0) * .5, st.get("up", 0.0)]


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
    return {"hip": [0.0, 0.0, SURFACE + .13 * s], "yaw": -90.0, "lean": 82.0, "roll": 0.0, "curl": 0.0, "nod": 0.0, "look": HEAD_TURN, "lids": 1.0,
            "tuck": 1.0, "flat": 1.0, "ankle": [[-.8, -.1, .55], [-.8, .1, .55]], "foot": [[1, 0, 0, 0]] * 2, "knee": [[0, -1, 0]] * 2,
            "wrist": [[0, -.3, .5], [0, 0, .75]], "hand": [[1, 0, 0, 0]] * 2, "elbow": [[1, 0, 0], [-1, 0, 0]], "out": .12, "off": .13,
            "rest": SURFACE + .34, "rise": .007, "left": SURFACE + .06, "leg": [[-3.0, 30.0], [-3.0, 30.0]]}


def _pose_lying(rig, gp, st, look_, breath=0.0):
    lengths = [v * rig.scale.x for v in _lens(rig, "thigh_l", "calf_l", "foot_l")]
    apply(rig, gp, st, breath)                                      # the trunk first: the hip joints come from it
    for n, (side, _) in enumerate(SIDES):
        joint = rig.pose.bones[f"thigh_{side}"].head * rig.scale.x
        _leg_state(st, n, joint, *st["leg"][n], lengths)
    _lying_hands(rig, st)
    apply(rig, gp, st, breath)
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
    with _bare(rig):
        _lay_trunk(rig, gp, st, look_)
        _lay_legs(rig, gp, st, look_)
        _settle_hands(rig, gp, st, look_)
    points = _pose_lying(rig, gp, st, look_)
    st["head_at"] = [float(v) for v in points[look_.body.of("Head")].mean(axis=0)]
    st["held"], st["rel"] = 0.0, _rel(rig, st["wrist"][1])
    st["cover"] = _cover(rig, points, look_)
    rig[PROPERTY] = json.dumps(st)
    gp.reset(rig)
    return st


def _miss(rig, gp, st, look_, mask, level):
    """How far over `level` the lowest point of a region of the lying state is."""
    return look_.low(_pose_lying(rig, gp, st, look_), mask)[0] - level


def _lay_trunk(rig, gp, st, look_):
    """Hips and back onto the bed, the back of the head into the pillow with the neck easy."""
    reg = look_.regions

    def hips(z):
        st["hip"][2] = z
        return _miss(rig, gp, st, look_, reg["bottom"], SURFACE - SINK)

    def lean(v):
        st["lean"] = v
        return _miss(rig, gp, st, look_, reg["back"], SURFACE - SINK)

    def nod(v):
        st["nod"] = v
        return _miss(rig, gp, st, look_, reg["skull"], SURFACE + PILLOW - HEAD_SINK)

    for _ in range(3):
        st["hip"][2] = _solve(st["hip"][2], .02, hips)
        st["lean"] = _solve(st["lean"], 4.0, lean, limit=(60.0, 98.0))      # hardly head down
        st["nod"] = _solve(st["nod"], 6.0, nod, limit=(-24.0, 30.0))        # as the pillow has it: the face up, the chin a little down
    for _ in range(2):
        st["hip"][2] = _solve(st["hip"][2], .02, hips)
        st["lean"] = _solve(st["lean"], 2.0, lean, limit=(60.0, 98.0))
        st["nod"] = _solve(st["nod"], 4.0, nod, limit=(-24.0, 30.0))         # again: the trunk has moved under the head
    st["hip"][2] = _solve(st["hip"][2], .02, hips)
    _clear_hat(rig, gp, st, look_)
    print(f"lying: lean {st['lean']:.1f}, nod {st['nod']:.1f}", flush=True)


def _clear_hat(rig, gp, st, look_):
    """A hat, or a swung tail, further toward the face until it lies on the pillow and not in it, as the head is tipped on this body."""
    worn = look_.body.of("HeadTuck", "TailTuck")
    hat = "tuck_drop" in rig and rig["tuck_drop"] > 0 or "tuck_turn" in rig
    if not worn.any() or not (hat or "tail_turn" in rig):
        return
    give = .012 if hat else .02                                  # hair gives more than a brim
    move = "tuck_shift" if hat else "tail_shift"
    for _ in range(12):
        low = look_.low(_pose_lying(rig, gp, st, look_), worn)[0] - (SURFACE + PILLOW - give)
        if low >= -.001:
            break
        if hat and rig["tuck_drop"] > 0 and rig["tuck_turn"] < 28:
            rig["tuck_turn"] = rig["tuck_turn"] + 4.0
        else:
            rig[move] = rig[move] - low


def _lay_legs(rig, gp, st, look_):
    """Each leg down until it rests, the toes pointed so far that calf and heel rest together."""
    reg = look_.regions

    def lows(n, side, toes):
        st["leg"][n][1] = toes
        points = _pose_lying(rig, gp, st, look_)
        return [look_.low(points, reg[part] & reg["leg"][side])[0] for part in ("calf", "heel")]

    for _ in range(2):
        for n, side in enumerate("lr"):
            apart = {toes: lows(n, side, toes) for toes in range(-10, 65, 8)}
            st["leg"][n][1] = float(min(apart, key=lambda toes: abs(apart[toes][0] - apart[toes][1]) + abs(toes - 20) * .00005))

            def low(v, n=n, side=side):
                st["leg"][n][0] = v
                return min(lows(n, side, st["leg"][n][1])) - (SURFACE - SINK)

            st["leg"][n][0] = _solve(st["leg"][n][0], 3.0, low, rounds=6, limit=(-25.0, 18.0))


def _settle_hands(rig, gp, st, look_):
    """The left hand down onto the bed clear of the body; the right hand down onto the belly."""
    arms = gp_seat.Arms(rig, 1.0, cuts=2)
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
        st["left"] += max(hand, min(2 * sleeve, hand + .008))


def _on_belly(rig, gp, st, look_, arms, breath):
    """(points, how far each point of the right hand is over the belly, which of them are over it) as the hand is."""
    points = _pose_lying(rig, gp, st, look_, breath)
    own = points[look_.regions["hand"]["r"]]
    body = arms.body                        # the first outfit's, which the game shows: a thicker coat gives way under the hand
    top = _under(own, body.skin.world()[body.faces[(body.mesh_faces == 0) & body.face_of("pelvis", "spine", "thigh")]])
    over = np.isfinite(top)
    return own, np.where(over, own[:, 2] - np.where(over, top, 0.0), np.inf), over


def _flatten(rig, gp, st, look_, arms):
    """Turn the right hand toward the slope of what is under its palm, never more than a relaxed wrist would."""
    palm = look_.regions["palm_under"][look_.regions["hand"]["r"]]
    tilt = [0.0, 0.0]
    for _ in range(4):
        own, gap, over = _on_belly(rig, gp, st, look_, arms, 0.0)
        use = palm & over
        if use.sum() < 12:
            return
        slope = np.linalg.lstsq(np.c_[own[use, 0], own[use, 1], np.ones(use.sum())], gap[use], rcond=None)[0]
        step = [.7 * math.degrees(math.atan(float(v))) for v in slope[:2]]
        step = [max(-TILT - t, min(TILT - t, v)) for t, v in zip(tilt, step)]
        tilt = [t + v for t, v in zip(tilt, step)]
        turn = _rot(x=-step[1]) @ _rot(y=step[0])
        st["hand_set"] = list((turn @ Quaternion(st["hand"][1]).to_matrix()).to_quaternion())


def _rest_hand(rig, gp, st, look_, arms, breath):
    """Lower (or raise) the right wrist until the palm lies on the belly and no finger is deep in it; False where the palm is not over the body."""
    palm = look_.regions["palm_under"][look_.regions["hand"]["r"]]
    for _ in range(6):
        _own, gap, over = _on_belly(rig, gp, st, look_, arms, breath)
        if not (over & palm).any():
            return False
        st["rest"] -= float(min(gap[over & palm].min() + PALM_SINK, gap[over].min() + FINGER_GIVE))
    return True


def _settle_right(rig, gp, st, look_, arms):
    """Where on the belly the hand lies best: the palm on it, near flat all over, the forearm out of the body."""
    palm = look_.regions["palm_under"][look_.regions["hand"]["r"]]
    best = None
    for off, along, roll in ((off, along, roll) for off in (.09, .13, .05, .17, .21) for along in (.55, .3, .8) for roll in (28.0, 42.0)):
        st.pop("hand_set", None)
        st["off"], st["along"], st["rest"] = off, along, SURFACE + .34
        _pose_lying(rig, gp, st, look_)
        fingers = _rot(z=112.0) @ Vector((-1.0, 0.0, 0.0))                  # rolled about the fingers: the thumb's side up off the belly
        st["hand_set"] = list((Matrix.Rotation(math.radians(-roll), 3, fingers) @ Quaternion(st["hand"][1]).to_matrix()).to_quaternion())
        if not _rest_hand(rig, gp, st, look_, arms, 0.0):
            continue
        _flatten(rig, gp, st, look_, arms)
        if not _rest_hand(rig, gp, st, look_, arms, 0.0):
            continue
        _own, gap, over = _on_belly(rig, gp, st, look_, arms, 0.0)
        under = gap[over & palm]
        score = max(0.0, float(under.min()) - .0035) * 30 + float(np.median(under)) + max(0.0, arms.depth("r")[0] - .007) * 20
        if best is None or score < best[0]:
            best = score, off, along, st["rest"], st["hand"][1]
        if score < .04:
            break
    _, st["off"], st["along"], st["rest"], st["hand_set"] = best
    deep = {}
    for up in (0.0, .35, .7, 1.2, -.35, -.7):                                    # the elbow where the forearm is least in the side
        st["up"] = up
        _rest_hand(rig, gp, st, look_, arms, 0.0)
        deep[up] = arms.depth("r")[0]
    st["up"] = min(deep, key=lambda up: (max(deep[up], .006), abs(up)))
    _rest_hand(rig, gp, st, look_, arms, 0.0)
    still = st["rest"]
    _rest_hand(rig, gp, st, look_, arms, 1.0)
    st["rise"], st["rest"] = st["rest"] - still, still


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
    now["wrist"][1][2] += st["rise"] * breath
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


NUMBERS = ("yaw", "lean", "roll", "curl", "nod", "look", "lids", "tuck", "flat", "held")
VECTORS = ("ankle", "knee", "wrist", "elbow")
TURNS = ("foot", "hand")


def _track(keys, t):
    """The state at t of keys [(seconds, state)]."""
    times = [at for at, _ in keys]
    out = {name: _pchip(times, [k[name] for _, k in keys], t) for name in NUMBERS}
    out["hip"], out["rel"] = ([_pchip(times, [k[name][i] for _, k in keys], t) for i in range(3)] for name in ("hip", "rel"))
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
    out = json.loads(json.dumps({k: base[k] for k in (*NUMBERS, "hip", "rel", *VECTORS, *TURNS)}))
    out.update(changes)
    return out


def _q(m):
    return list(m.to_quaternion())


def _on_bed_hand(yaw):
    """A hand flat on the bed, its fingers pointing `yaw` degrees from the person's own side."""
    return _q(Matrix.Rotation(math.radians(yaw), 3, "Z"))


def _hold(keys):
    """Hold the right hand of each (state, pose to take its place from, metres further out in front of the trunk) against the trunk."""
    for state, like, out in keys:
        state["held"] = 1.0
        share = min(1.0, out / .05)                                     # and its elbow out to the side, clear of the hips: none where it lies as asleep
        state["elbow"] = [state["elbow"][0], [a + share * (b - a) for a, b in zip(like["elbow"][1], (-1.0, 0.4, 0.0))]]
        state["rel"] = [like["rel"][0] - out * .8, like["rel"][1] - out, like["rel"][2]]      # as far out to its side, nearly


def _down_keys(rig, sit, lie, y_edge):
    """LieDown: turn the hips and lean back onto the left hand, bring both legs up and along, let the shoulders and the head down, settle, shut the eyes."""
    s = rig.scale.x
    lay, top = lie["hip"], SURFACE                             # behind y_edge (greater y) is the bed
    plant = [.36 * s, max(sit["hip"][1] + .20, y_edge + .14), top + .045]
    hand_l = _on_bed_hand(40.0)
    mid_hip = [0.02, (sit["hip"][1] + lay[1]) * .5 + .02, max(sit["hip"][2], lay[2]) + .02]
    k0 = _state(sit)
    look = _state(sit, look=24.0, nod=6.0)
    look["wrist"][0] = [sit["wrist"][0][0] + .07, sit["wrist"][0][1], sit["wrist"][0][2] + .06]       # out round the hip on its way back
    lean_on = _state(sit, lean=22.0, roll=12.0, yaw=-14.0, curl=4.0, look=14.0, nod=10.0,
                     hip=[0.0, sit["hip"][1] + .07, sit["hip"][2] + .012])
    lean_on["wrist"] = [plant, [sit["wrist"][1][0] + .02, sit["wrist"][1][1] - .02, sit["wrist"][1][2] + .03]]
    lean_on["hand"] = [hand_l, sit["hand"][1]]
    lean_on["elbow"] = [[1.0, 0.45, 0.0], sit["elbow"][1]]
    swing = _state(lie, lids=0.0, tuck=0.0, lean=56.0, yaw=-58.0, roll=8.0, curl=14.0, nod=16.0, look=0.0, hip=mid_hip)
    # knees drawn up, the feet over the edge of the bed, before they go along it
    swing["ankle"] = [[-.46 * s, y_edge - .06, top + .15], [-.36 * s, y_edge + .08, top + .18]]
    swing["knee"] = [[0.1, -1.0, 0.0], [-0.1, -1.0, 0.0]]
    swing["foot"] = [_q(Matrix.Rotation(math.radians(-58), 3, "Z") @ _rot(x=16))] * 2
    swing["wrist"] = [plant, [mid_hip[0] - .16 * s, mid_hip[1] - .05, mid_hip[2] + .20]]
    swing["hand"] = [hand_l, lie["hand"][1]]
    swing["elbow"] = [[1.0, 0.45, 0.0], [-1.0, 0.6, 0.0]]
    lifting = _state(swing, yaw=-36.0, lean=40.0, roll=12.0, curl=10.0,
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
    # the right hand goes with the trunk, off it while the body turns, so that it never passes through it
    _hold(((look, sit, .05), (lean_on, sit, .09), (lifting, sit, .09), (swing, lie, .07), (along, lie, .05), (down, lie, .02), (head, lie, .01),
           (end, lie, 0.0)))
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
    push = _state(roll, tuck=0.0, roll=20.0, yaw=-62.0, lean=52.0, curl=12.0, look=4.0, nod=12.0,
                  hip=[lay[0], lay[1] - .12, max(sit["hip"][2], lay[2]) + .02])
    push["ankle"] = [[-.48 * s, y_edge - .12, top + .10], [-.54 * s, y_edge - .02, top + .15]]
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
    _hold(((start, lie, 0.0), (wake, lie, .01), (roll, lie, .05), (push, lie, .07), (over, lie, .07), (land, sit, .03)))
    return [(0.0, start), (.40, wake), (.95, roll), (1.50, push), (2.05, over), (2.55, land), (3.0, end)]


def _over_edge(points, mask, edge, level=SURFACE - .0085):
    """How far (metres) the deepest of a region's points is inside the bed: behind its edge and under its top."""
    inside = mask & (points[:, 1] > edge + .004) & (points[:, 2] < level)
    return float(level - points[inside, 2].min()) if inside.any() else 0.0


def _moved(st, hips, ankles, wrists, up):
    """A state with what keeps it out of the bed and on it: hips, ankles and wrists higher, the trunk `up` degrees less far back."""
    return dict(st, hip=[st["hip"][0], st["hip"][1], st["hip"][2] + hips], lean=st["lean"] - up,
                ankle=[[a[0], a[1], a[2] + ankles[n]] for n, a in enumerate(st["ankle"])],
                wrist=[[w[0], w[1], w[2] + wrists[n]] for n, w in enumerate(st["wrist"])])


def _correct(rig, gp, look_, st, edge, head_x):
    """What this state takes to rest on the bed without going into it: (hips up, [ankles up], [wrists up], degrees the trunk comes up)."""
    hips, up, ankles, wrists = 0.0, 0.0, [0.0, 0.0], [0.0, 0.0]
    reg = look_.regions
    upper = reg["back"] | reg["head"] | reg["upper"]
    for _ in range(12):
        apply(rig, gp, _moved(st, hips, ankles, wrists, up))
        points = look_.points()
        seated = reg["bottom"] & (points[:, 1] > edge + .004)
        over = float(points[seated, 2].min()) - (SURFACE - SINK) if seated.any() else 0.0        # the weight is on the hips all the way
        pillow = reg["skull"] & (np.abs(points[:, 0] - head_x) < .3)
        high = max(_over_edge(points, upper, edge), _over_edge(points, pillow, edge, SURFACE + PILLOW - .022))
        deep = [_over_edge(points, reg["leg"][side], edge) for side in "lr"] + [_over_edge(points, reg["arm"][side], edge) for side in "lr"]
        if max(deep) <= .0006 and abs(over) <= .0015 and high <= .0006:
            break
        hips -= over
        up += min(8.0, high * 160)
        for n in (0, 1):
            ankles[n] += 1.15 * deep[n]
            wrists[n] += 1.15 * deep[2 + n]
    return hips, ankles, wrists, up


def _spread(values):
    wide = [max(values[max(0, k - SPREAD):k + SPREAD + 1]) for k in range(len(values))]
    return [sum(part) / len(part) for part in (wide[max(0, k - SPREAD):k + SPREAD + 1] for k in range(len(wide)))]


def _even(values, reach=3):
    """The mean over `reach` keys either side: for what goes down as well as up."""
    return [sum(part) / len(part) for part in (values[max(0, k - reach):k + reach + 1] for k in range(len(values)))]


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
    """(the keys of a move, the bed edge's y, Sit's turns and slide), worked out once and kept on the rig: it is asked for at every key."""
    key = f"moves_{name}"
    if key not in rig:
        sit, lie, edge, turns, slide = _ends(rig, gp)
        rig[key] = json.dumps([KEYS[name](rig, sit, lie, edge), edge, {bone: list(q) for bone, q in turns.items()}, list(slide)])
    keys, edge, turns, slide = json.loads(rig[key])
    return keys, edge, {bone: Quaternion(q) for bone, q in turns.items()}, Vector(slide)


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


def _exit(points, triangles):
    """gp_seat.buried with the way out: the move that brings the deepest of the points to the surface along the nearest of the six axis directions."""
    if not len(points) or not len(triangles):
        return Vector((0.0, 0.0, 0.0))
    low, high = points.min(axis=0), points.max(axis=0)
    depth, out = np.full(len(points), np.inf), np.zeros((len(points), 3))
    inside_all = np.ones(len(points), dtype=bool)
    for axis in range(3):
        u, v = [k for k in range(3) if k != axis]
        near = ((triangles[:, :, u].max(axis=1) >= low[u]) & (triangles[:, :, u].min(axis=1) <= high[u])
                & (triangles[:, :, v].max(axis=1) >= low[v]) & (triangles[:, :, v].min(axis=1) <= high[v]))
        a, b, c = triangles[near, 0], triangles[near, 1], triangles[near, 2]
        det = (b[:, v] - c[:, v]) * (a[:, u] - c[:, u]) + (c[:, u] - b[:, u]) * (a[:, v] - c[:, v])
        keep = np.abs(det) > 1e-12
        a, b, c, det = a[keep], b[keep], c[keep], det[keep]
        if not len(det):
            return Vector((0.0, 0.0, 0.0))
        pu, pv = points[:, u, None] - c[:, u], points[:, v, None] - c[:, v]
        s = ((b[:, v] - c[:, v]) * pu + (c[:, u] - b[:, u]) * pv) / det
        t = ((c[:, v] - a[:, v]) * pu + (a[:, u] - c[:, u]) * pv) / det
        along = s * a[:, axis] + t * b[:, axis] + (1 - s - t) * c[:, axis] - points[:, axis, None]
        hit = (s >= 0) & (t >= 0) & (s + t <= 1)
        for way in (1, -1):
            first = np.where(hit & (along * way > 0), along * way, np.inf).min(axis=1)
            inside_all &= np.isfinite(first)
            better = first < depth
            depth = np.where(better, first, depth)
            out[better] = 0.0
            out[better, axis] = way * first[better]
    if not inside_all.any():
        return Vector((0.0, 0.0, 0.0))
    return Vector(out[np.where(inside_all, depth, -1.0).argmax()])


def _away(arms, side):
    """(how deep the forearm and hand of one side are in the trunk or a thigh, where the wrist goes to come out)."""
    corners = arms.body.skin.world()[arms.body.faces]
    points = np.einsum("sk,fkc->fsc", arms.body.shares, corners).reshape(-1, 3)[arms.arm[side]]
    worst, push = 0.0, Vector((0.0, 0.0, 0.0))
    for part in (*arms.trunks, *arms.thighs):
        way = _exit(points, corners[part])
        worst = max(worst, way.length)
        if way.length > CLEAR and way.length > push.length:
            push = way
    return worst, push


def _spread_ways(ways):
    """Like _spread, for the wrists' pushes: the longest within reach, then evened out."""
    wide = [max(ways[max(0, k - SPREAD):k + SPREAD + 1], key=lambda w: w.length) for k in range(len(ways))]
    return [sum(part, Vector((0.0, 0.0, 0.0))) / len(part) for part in (wide[max(0, k - SPREAD):k + SPREAD + 1] for k in range(len(wide)))]


def _arms_of(rig):
    return [list(rig.pose.bones[bone].rotation_quaternion) for bone in ARM_BONES]


def _turn_arms(rig, table, k):
    for bone, turns in zip(ARM_BONES, table["arm"]):
        rig.pose.bones[bone].rotation_quaternion = turns[k]
    bpy.context.view_layer.update()


def _even_arms(rig, gp, name, table):
    """The arms' turns over a move as its table's pushes have them, evened out, into the table."""
    rig[f"lie_{name}"] = json.dumps(table)
    count = len(table["hips"]) - 1
    frames = []
    for k in range(count + 1):
        _framed(rig, k / count, gp, name)
        frames.append(_arms_of(rig))
    table["arm"] = [_calmed([frame[n] for frame in frames]) for n in range(len(ARM_BONES))]


def _push_on(rig, gp, name, table, arms, soon, pushes):
    """Play the move, add to the wrists' pushes what brings each arm out of the body, and give how deep the worst was (metres)."""
    count = len(soon) - 1
    worst = 0.0
    for k in range(0, count + 1, 2):                            # every other key: the pushes are spread over more than that
        if soon[k] <= 0:
            continue
        _framed(rig, k / count, gp, name)
        _turn_arms(rig, table, k)
        for n, (side, _sgn) in enumerate(SIDES):
            deep, push = _away(arms, side)
            worst = max(worst, deep)
            for near in range(k, min(k + 2, count + 1)):
                pushes[n][near] += push * (1.2 / soon[k])
    return worst


def _keep_arms_out(rig, gp, name, table, ramp):
    """The wrists' pushes and the arms' evened turns: pushed the way out until the arms as they are played keep out of the body."""
    count = len(ramp) - 1
    soon = [min(1.0, k / END, (count - k) / END) for k in range(count + 1)]      # an arm is pushed clear sooner than the rest leaves Sit's pose
    arms = gp_seat.Arms(rig, 1.0, cuts=2)
    pushes = [[Vector((0.0, 0.0, 0.0)) for _ in ramp] for _ in SIDES]
    best = None
    for round_ in range(10):
        table["push"] = [[list(v * r) for v, r in zip(_spread_ways(p) if round_ else p, soon)] for p in pushes]
        _even_arms(rig, gp, name, table)
        worst = _push_on(rig, gp, name, table, arms, soon, pushes)
        print(f"{name}: arms in the body by {worst * 1000:.0f} mm after round {round_}", flush=True)
        if best is None or worst < best[0]:
            best = worst, json.dumps(table)
        if worst <= CLEAR + .003:
            break
    table.update(json.loads(best[1]))
    _slow_hands(rig, gp, name, table)
    rig[f"lie_{name}"] = json.dumps(table)


def _tips(rig, gp, name, table, k):
    """Where the hands and the first fingers' ends are at key k of a move as the table has it."""
    _framed(rig, k / (len(table["hips"]) - 1), gp, name)
    _turn_arms(rig, table, k)
    pose = rig.pose.bones
    return [point for side, _sgn in SIDES for point in (pose[f"hand_{side}"].head * rig.scale.x, pose[f"index_03_{side}"].tail * rig.scale.x)]


def _bridge(turns, first, last):
    """One bone's turns between two keys as an even turn from the one to the other."""
    a, b = Quaternion(turns[first]), Quaternion(turns[last])
    for k in range(first + 1, last):
        turns[k] = list(a.slerp(b, (k - first) / (last - first)))


def _step(places, k, n):
    """How far the hand or the fingertip of side n moves from key k to the next."""
    return max((places[k + 1][i] - places[k][i]).length for i in (2 * n, 2 * n + 1))


def _slow_side(rig, gp, name, table, places, n):
    """Wherever hand n or its fingertip would move further than FASTEST in one key, turn that arm evenly over as many keys about it as that takes."""
    count = len(table["hips"]) - 1
    arm = table["arm"][n * len(ARMS):(n + 1) * len(ARMS)]
    for _ in range(40):
        fast = [k for k in range(count) if _step(places, k, n) > FASTEST]
        if not fast:
            return
        first, last = fast[0], fast[0] + 1
        while (first, last) != (0, count):
            first, last = max(0, first - REACH), min(count, last + REACH)
            for turns in arm:
                _bridge(turns, first, last)
            places[first:last + 1] = [_tips(rig, gp, name, table, k) for k in range(first, last + 1)]
            if max(_step(places, k, n) for k in range(first, last)) <= FASTEST:
                break


def _slow_hands(rig, gp, name, table):
    """Where a hand or a fingertip would move further than FASTEST from one key to the next, spread the arm's turn over the keys about it."""
    rig[f"lie_{name}"] = json.dumps(table)
    count = len(table["hips"]) - 1
    places = [_tips(rig, gp, name, table, k) for k in range(count + 1)]
    for n in range(len(SIDES)):
        _slow_side(rig, gp, name, table, places, n)
    steps = [(max(_step(places, k, n) for n in range(len(SIDES))), k) for k in range(count)]
    print(f"{name}: a hand or fingertip moves {max(steps)[0] * 1000:.0f} mm at the most, from key {max(steps)[1]}", flush=True)


def _table(rig, gp, name, keys, edge):
    if f"lie_{name}" in rig:
        return json.loads(rig[f"lie_{name}"])
    with _bare(rig):
        return _corrections(rig, gp, name, keys, edge)


def _corrections(rig, gp, name, keys, edge):
    """The corrections at every key of a move, smoothed over the whole of it, kept on the rig."""
    look_ = Look(rig)
    head_x = sleeping(rig, gp)["head_at"][0]
    count = round(SECONDS[name] * FPS)
    found = [_correct(rig, gp, look_, _track(keys, k / count * SECONDS[name]), edge, head_x) for k in range(count + 1)]
    ramp = [min(1.0, k / END, (count - k) / END) for k in range(count + 1)]
    sat = [min(1.0, (k if name == "LieDown" else count - k) / END) for k in range(count + 1)]       # none at Sit's end; asleep it is solved
    table = {"hips": [v * r for v, r in zip(_even([f[0] for f in found]), sat)],
             "ankle": [[v * r for v, r in zip(_spread([f[1][n] for f in found]), ramp)] for n in (0, 1)],
             "wrist": [[v * r for v, r in zip(_spread([f[2][n] for f in found]), ramp)] for n in (0, 1)],
             "up": [v * r for v, r in zip(_spread([f[3] for f in found]), ramp)]}
    _keep_arms_out(rig, gp, name, table, ramp)
    return table


def _framed(rig, t, gp, name):
    """The pose at t of a move, before its arms are evened out."""
    keys, _edge, sit_turns, sit_slide = _moves(rig, gp, name)
    table = json.loads(rig[f"lie_{name}"])
    count = len(table["hips"]) - 1
    k = round(t * count)
    st = _track(keys, t * SECONDS[name])
    st["hip"][2] += table["hips"][k]
    st["lean"] -= table["up"][k]
    for n in (0, 1):
        st["ankle"][n][2] += table["ankle"][n][k]
        st["wrist"][n][2] += table["wrist"][n][k]
    st["push"] = [table["push"][n][k] for n in (0, 1)]
    for n, (_side, sgn) in enumerate(SIDES):                 # a wrist pushed far takes its elbow out and up with it: the forearm's near end follows
        far = Vector(st["push"][n]).length
        st["elbow"][n] = [st["elbow"][n][0] + sgn * far * ELBOW_OUT, st["elbow"][n][1], st["elbow"][n][2] + far * ELBOW_OUT * .5]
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
    _turn_arms(rig, table, round(t * (len(table["hips"]) - 1)))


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
