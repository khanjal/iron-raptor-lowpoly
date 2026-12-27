"""Idle, sit, walk, run and carry clips (and, from gp_transitions.py, sitting down and standing up, played once) for the people, on the shared humanoid rig (humanoid_rig.py, the Universal Animation Library skeleton).

Run in Blender:  import runpy; runpy.run_path(r"<repo>/art/scripts/gp_clips.py", run_name="__main__")
Writes Assets/Art/Global/People/Anims/GP_Humanoid@Idle.fbx, @Sit.fbx, @Walk.fbx, @Run.fbx, @Carry.fbx and @CarryOne.fbx (Unity names the clips Idle, Sit, Walk, Run, Carry and
CarryOne from the @). Walk and Run are in place: the game moves the player and the Animator's Speed blends the loops. Play them with Apply Root Motion off
(ArtImportRules bakes the root's height, position and turn into the pose, so the hip bob and the few degrees of yaw stay in the animation). The clips are
Humanoid muscle clips once imported, so they play on every person and humanoid alien, not only the rig they were made on.

Idle, Sit and Walk put their feet where they belong (plant_foot, on clip_kit.plant's two-bone reach), so a planted foot lies flat on the floor and
stays there. The other poses end with ground(): the pelvis is moved so the lowest foot is where it is at rest.

Why these exist: the people are exported in the rig's T-pose, and the Universal Animation Library's own clips are a separate download
that is not in the repo. A person standing in the world needs a relaxed pose, so these are a few hand-made loops of the poses
the farm needs: a standing idle (arms down, breathing, a slow weight shift) and a seated one (thighs forward, hands in the lap).

How the poses are made: the rig faces -Y, +X is its left, Z is up. A bone is turned about a world axis through its own head
(turn), parents first, and the pose is keyed on every bone each frame, so a clip is a function of the loop time.
"""

import functools
import json
import math
import sys
from pathlib import Path
from types import SimpleNamespace

import bpy
from mathutils import Euler, Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import importlib
import clip_kit
import common
import kit_hands
import humanoid_rig
import quadruped_rig
import gp_seat
import seat_palms
import seat_strips
import seat_tail
import gp_transitions
import gp_lie
import grey_moves
import grey_seat
for _m in (common, clip_kit, humanoid_rig, quadruped_rig, seat_tail, gp_seat, grey_seat, seat_palms, seat_strips, gp_transitions, grey_moves, gp_lie):
    importlib.reload(_m)

FPS = 60                                           # every clip is keyed at the rate the GLBs are sampled at
LOOP_FRAMES = 240                                  # a 4 second loop
SLIDES = ("pelvis", "Eye_L", "Eye_R", "HeadTuck", "TailTuck")              # the bones whose place is keyed, not only their turn
SEAT_THIGH = 86.0                                  # degrees the thighs of a sitting person are turned from hanging


def turn(rig, name, x=0.0, y=0.0, z=0.0, shift=(0.0, 0.0, 0.0)):
    """Turn the named bone by (x, y, z) degrees about the armature's axes, through the bone's current head; its children follow."""
    pb = rig.pose.bones[name]
    head = pb.head.copy()
    t = Matrix.Translation(head)
    r = Euler((math.radians(x), math.radians(y), math.radians(z)), "XYZ").to_matrix().to_4x4()
    m = t @ r @ t.inverted() @ pb.matrix
    m.translation += Vector(shift)
    pb.matrix = m
    bpy.context.view_layer.update()


def reset(rig):
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)                       # turn() sets the matrix, which leaves a little scale behind; without this it adds up over a loop
    bpy.context.view_layer.update()


FEET = ("foot_l", "foot_r", "ball_l", "ball_r", "ball_leaf_l", "ball_leaf_r")
REST_LOW = 0.0                                     # the lowest foot point at rest, set by make_clip


def lowest_foot(rig):
    """The lowest point of the feet (bone heads and tails) in armature space."""
    low = 1e9
    for name in FEET:
        pb = rig.pose.bones.get(name)
        if pb is not None:
            low = min(low, pb.head.z, pb.tail.z)
    return low


def ground(rig):
    """Move the pelvis (and everything on it) so the lowest foot is where it is at rest: the feet neither sink into the floor nor float."""
    turn(rig, "pelvis", shift=(0.0, 0.0, REST_LOW - lowest_foot(rig)))


def plant_foot(rig, side, ankle, pitch=0.0, knee=(0, -1, 0)):
    """Put the ankle of one leg at `ankle` (armature space) with the knee forward and the sole flat, or tipped `pitch` degrees toe-down. `knee`: the way the knee points."""
    rest = rig.data.bones[f"foot_{side}"].matrix_local.to_3x3()
    rig.pose.bones[f"ball_{side}"].rotation_quaternion = (1, 0, 0, 0)
    clip_kit.plant(rig, f"thigh_{side}", f"calf_{side}", f"foot_{side}", ankle, Matrix.Rotation(math.radians(pitch), 3, "X") @ rest, knee)


def rest_ankle(rig, side):
    """Where the ankle is when the foot stands flat on the floor."""
    return rig.data.bones[f"foot_{side}"].head_local.copy()


def leg_parts(rig):
    """The lengths of the thigh and the shin."""
    head = {n: rig.data.bones[f"{n}_l"].head_local for n in ("thigh", "calf", "foot")}
    return (head["calf"] - head["thigh"]).length, (head["foot"] - head["calf"]).length


def arm(rig, side, sgn, down, swing=0.0, bend=0.0, twist=0.0):
    """An arm hanging `down` degrees from the T-pose, then swung forward (negative `swing`) or back about the world X axis (two turns: the swing
    after the lowering, so it is a swing and not a twist along the arm), the elbow bent by `bend` (forward is negative), turned in by `twist`."""
    turn(rig, f"upperarm_{side}", y=sgn * down)
    turn(rig, f"upperarm_{side}", x=swing)
    turn(rig, f"lowerarm_{side}", x=bend, z=twist)
    turn(rig, f"hand_{side}", x=-6)


def standing(rig, t):
    """Relaxed standing: arms hanging with a bend at the elbow, a breath and a slow shift of weight."""
    w = 2 * math.pi * t
    breath = math.sin(2 * w)                       # two breaths per loop
    sway = math.sin(w)
    turn(rig, "pelvis", z=1.5 * sway, shift=(0.012 * sway, 0, -0.008))
    turn(rig, "spine_01", x=0.6 * breath, z=-0.8 * sway)
    turn(rig, "spine_02", x=0.9 * breath)
    turn(rig, "spine_03", x=1.2 * breath, z=-0.7 * sway)
    turn(rig, "Head", x=1.5 * math.sin(w - 0.8), z=3.0 * math.sin(w - 0.4))
    for side, sgn in (("l", 1), ("r", -1)):
        turn(rig, f"clavicle_{side}", y=sgn * 2.5 * breath)
        kit_hands.close(rig, sgn, "relaxed")
        arm(rig, side, sgn, 72 + 1.5 * breath, swing=-4 + 2 * sway * sgn, bend=-14 + 2 * breath)
        plant_foot(rig, side, rest_ankle(rig, side))


def seat_hip(rig):
    """Where the hip joint of a free Sit is (armature space): the hips as low as lets the shins hang straight to the floor, a little back."""
    thigh, shin = leg_parts(rig)
    hip = rig.data.bones["thigh_l"].head_local
    low = rest_ankle(rig, "l").z + shin + thigh * math.cos(math.radians(SEAT_THIGH)) - hip.z
    return Vector((0.0, hip.y + 0.04, hip.z + low))


def _curled(fit, sgn):
    """The further bend of each finger of one sitting hand, where the fit measured one."""
    return fit["curl"][sgn < 0] if fit and "curl" in fit else None


def _sitting_feet(rig, fit):
    """The feet of one sitting: where gp_seat.fit measured them, or out ahead under the thighs."""
    thigh, _shin = leg_parts(rig)
    for side in ("l", "r"):
        ankle = rest_ankle(rig, side)
        if fit:
            ankle.y, ankle.z = -fit["ankle"][0] / rig.scale.x, fit["ankle"][1] / rig.scale.x
        else:
            ankle.y += 0.04 - thigh * math.sin(math.radians(SEAT_THIGH))
        plant_foot(rig, side, ankle, fit["toe"] if fit else 0.0)


def seated(rig, t):
    """Sitting upright on a chair SEAT_TOP high (gp_seat.fit measures how for each body): thighs forward, feet on the floor or hanging, the palms on
    the thighs, a breath."""
    w = 2 * math.pi * t
    breath = math.sin(2 * w)
    sway = math.sin(w)
    fit = gp_seat.fit(rig, SEATING)
    scale = rig.scale.x
    low = seat_hip(rig).z - rig.data.bones["thigh_l"].head_local.z + (fit["lift"] / scale if fit else 0.0)
    turn(rig, "pelvis", z=0.8 * sway, shift=(0, 0.04, low))
    _sitting_feet(rig, fit)
    lean = fit["lean"] if fit else 0                          # forward, for the forearms to get past a belly
    turn(rig, "spine_01", x=0.5 * breath)                    # the lean is above the waist: the hem of a vest stays over the thighs
    turn(rig, "spine_02", x=0.6 * lean + 1.0 * breath)
    turn(rig, "spine_03", x=0.4 * lean + 1.4 * breath, z=-0.6 * sway)
    turn(rig, "Head", x=-0.8 * lean + 2.0 * math.sin(w - 0.8), z=4.0 * math.sin(w - 0.4))
    for side, sgn in (("l", 1), ("r", -1)):
        turn(rig, f"clavicle_{side}", y=sgn * 2.0 * breath)
        kit_hands.close(rig, sgn, rig.get("lap", "relaxed"), _curled(fit, sgn))
    for n, side in enumerate("lr"):
        rise = 0.0 if rig.get("long_hands") or rig.get("flat_hands") else 0.003 * breath          # long ones lie flat on a lap that stays where it is
        gp_seat.lay_hand(rig, side, gp_seat.depths(rig)[n], breath=rise, place=fit["arm"][n] if fit else gp_seat.REST)
    if fit:
        seat_tail.pose(rig, 1.0, -fit["chair"])


# where the wrists are with a crate held at the belly: out from the middle, ahead of the hip, over the hip joint
CRATE = (0.215, -0.30, 0.12)


def held_crate(rig, t, chest=None):
    """The arms round a crate at the belly: the wrists at its two sides, the fingers ahead and closed, the elbows out and back, the trunk leaning a
    little away from the load."""
    breath = math.sin(4 * math.pi * t)
    if chest is None:
        for spine, lean in (("spine_01", -1.0), ("spine_02", -1.5), ("spine_03", -1.5)):
            turn(rig, spine, x=lean + 0.6 * breath)
    out, ahead, over = CRATE
    for side, sgn in (("l", 1), ("r", -1)):
        kit_hands.close(rig, sgn, rig.get("grip", "grip"))
        at = Vector((0.0, ahead, rig.pose.bones["thigh_l"].head.z + over)) if chest is None else rig.pose.bones["spine_03"].head + chest
        wrist = Vector((sgn * out, at.y, at.z + 0.004 * breath))
        forward = Matrix.Rotation(math.radians(sgn * 80), 3, "Y") @ Matrix.Rotation(math.radians(-sgn * 90), 3, "Z")     # palms facing each other
        clip_kit.plant(rig, f"upperarm_{side}", f"lowerarm_{side}", f"hand_{side}", wrist,
                       forward @ rig.data.bones[f"hand_{side}"].matrix_local.to_3x3(), (sgn, 1.0 - 17 * rig.get("girth", 0.0), 0.0))


def carrying(rig, t):
    """Standing with a crate held in both hands."""
    sway = math.sin(2 * math.pi * t)
    turn(rig, "pelvis", z=1.0 * sway, shift=(0.008 * sway, 0, -0.008))
    for side in "lr":
        plant_foot(rig, side, rest_ankle(rig, side))
    held_crate(rig, t)


def carrying_one(rig, t):
    """Standing with something held by its handle in the right hand, at the side; the left arm free."""
    if "carry" not in rig:                                    # found where the sway brings the belly furthest over the carrying arm
        _one_arm_body(rig, 0.75)
        carry_ahead(rig)
        settled(rig)
    _one_arm_body(rig, t)
    carry_ahead(rig)


def _one_arm_body(rig, t):
    """carrying_one but for bringing the hand ahead."""
    w = 2 * math.pi * t
    breath = math.sin(2 * w)
    sway = math.sin(w)
    turn(rig, "pelvis", z=1.0 * sway, shift=(0.008 * sway, 0, -0.008))
    for side in "lr":
        plant_foot(rig, side, rest_ankle(rig, side))
    turn(rig, "spine_01", x=0.6 * breath)
    turn(rig, "spine_02", x=0.9 * breath)
    turn(rig, "spine_03", x=1.2 * breath, z=3.0)           # a little weight against the load
    turn(rig, "clavicle_l", y=2.5 * breath)
    kit_hands.close(rig, 1, "relaxed")
    arm(rig, "l", 1, 72 + 1.5 * breath, swing=-4 + 2 * sway, bend=-14 + 2 * breath)
    turn(rig, "clavicle_r", y=-2.5 * breath)
    kit_hands.close(rig, -1, rig.get("grip", "grip"))
    arm(rig, "r", -1, 74, swing=-3, bend=-8)


ONE_AHEAD = 0.27                                   # the carrying hand in front of the free one, metres at any size


SHORT = 0.004                                      # metres the carrying wrist may miss its place by
# The ways a carrying arm is tried, the plainest first: (the wrist out from under its shoulder, armature units; the part of the reach it hangs below the
# shoulder; which way the elbow turns, 0 straight out)
CARRY = tuple((out, low, elbow) for low in (0.8, 0.65, 0.5) for out in (0.04, 0.09, 0.14, 0.2, 0.26) for elbow in (0.25, -0.5, 1.0))


def carry_ahead(rig):
    """Bring the right hand (as posed, hanging) ONE_AHEAD in front of the left one, its grip turned as it was, in the plainest way that keeps the
    forearm out of the body (found once a rig). The height comes from the arm's own rest lengths, not from the pose, so a held thing stays calm."""
    hand, free = rig.pose.bones["hand_r"], rig.pose.bones["hand_l"].head.copy()
    turned = hand.matrix.to_3x3()
    bones = rig.data.bones
    rest = bones["upperarm_r"].head_local
    reach = 0.95 * (bones["upperarm_r"].length + bones["lowerarm_r"].length)
    ahead = ONE_AHEAD / rig.scale.x
    drop = math.sqrt(max(0.04, reach ** 2 - ahead ** 2))
    posed = {name: rig.pose.bones[name].rotation_quaternion.copy() for name in ("upperarm_r", "lowerarm_r", "hand_r")}

    def lay(way):
        out, low, elbow = way
        for name, turn in posed.items():
            rig.pose.bones[name].rotation_quaternion = turn
        bpy.context.view_layer.update()
        shoulder = rig.pose.bones["upperarm_r"].head
        wrist = Vector((rest.x - out, free.y - ahead, shoulder.z - min(drop, low * reach)))
        missed = clip_kit.plant(rig, "upperarm_r", "lowerarm_r", "hand_r", wrist, turned, (-1.0, elbow, 0.0))
        for name in posed:
            rig.pose.bones[name].location = (0, 0, 0)
            rig.pose.bones[name].scale = (1, 1, 1)
        bpy.context.view_layer.update()
        return missed

    if "carry" not in rig:
        rig["carry"] = _clearest_carry(rig, lay)
    lay(CARRY[rig["carry"]])


def _clearest_carry(rig, lay):
    """Which of CARRY the arm can reach and keeps the forearm out of the belly: the first that does, else the one that goes in least."""
    arms = gp_seat.Arms(rig, 0.0) if clip_kit._meshes(rig) else None
    best = None
    for number, way in enumerate(CARRY):
        short = lay(way) > SHORT                            # an arm at full stretch falls short in front, and bobs
        depth = (arms.depth("r")[0] if arms else 0.0) + short
        if best is None or depth < best[0]:
            best = depth, number
        if depth <= gp_seat.BELLY:
            break
    return best[1]


# Every clip is one and the same for every person: they share the skeleton and differ only in uniform size. A gait's speed is for one at scale 1
# (`_people` in art/data/gaits.json; the manifest gives each person its own, times its size; the game scales its playback a little), its frames are one cycle at FPS.
_GAITS = json.loads((common.REPO / "art" / "data" / "gaits.json").read_text(encoding="utf-8"))
SPEEDS = _GAITS["_people"]
CARRIAGE = _GAITS["_carriage"]                     # {id: {"stoop", "stride"}}: set on that person's rig (fresh_people.assemble), read by the clips
# walks: the share of the cycle each foot is down, how far the arms swing and how bent they are, how far the trunk leans (degrees)
WALKS = {"Walk": {"frames": 54, "duty": 0.57, "swing": 22.0, "elbow": 17.0, "lean": 2.0},
         "WalkFast": {"frames": 42, "duty": 0.52, "swing": 30.0, "elbow": 38.0, "lean": 5.0}}
# The foot's shoe, the same for all: points of the sole from the ankle (x, y back, z) and how much of each turns with the toes; and the toe joint
# (measured on the people's shoes: flat from under the ankle to the ball, the heel and the toe rounded up)
SOLE = tuple((Vector((0.0, y, z)), toes) for y, z, toes in ((0.045, -0.095, 0.0), (0.034, -0.102, 0.0), (0.003, -0.107, 0.0), (-0.095, -0.107, 0.0), (-0.142, -0.102, 0.0),
                                                            (-0.16, -0.097, 1.0), (-0.24, -0.102, 1.0)))
TOE_JOINT = Vector((0.0, -0.149, -0.089))
# a walking foot's pitch (degrees, toes down) through the time it is down, as parts of that time: heel strike, flat, heel off, toe off
STANCE = ((0.0, -14.0), (0.24, 0.0), (0.58, 0.0), (0.8, 14.0), (1.0, 42.0))


def stooped(rig):
    """An old back under every clip: the spine bent forward more the higher up, the neck forward with it, the head lifted again to see ahead. Laid on
    the rest pose before a clip's own pose."""
    lean = rig.get("stoop", 0.0)
    if not lean:
        return
    for bone, share in (("spine_01", .2), ("spine_02", .35), ("spine_03", .45), ("neck_01", .7)):
        turn(rig, bone, x=share * lean)
    turn(rig, "Head", x=-1.4 * lean)
    for side in "lr":                       # an arm out in the T-pose lies along the axis of the lean, which only twists it: taken out again, so that
        turn(rig, f"upperarm_{side}", x=-lean)          # the arms hang as anybody's do, from shoulders further forward


def smooth(keys, x):
    """The value at x of keys [(x, value)], easing from each to the next."""
    for (x0, v0), (x1, v1) in zip(keys, keys[1:]):
        if x <= x1:
            f = max(0.0, (x - x0) / (x1 - x0))
            return v0 + (v1 - v0) * f * f * (3 - 2 * f)
    return keys[-1][1]


def posed_sole(sole, pitch):
    """The points of a sole with the foot tipped `pitch` degrees toes-down and, the heel up, the toes left flat."""
    points, joint = sole
    tip = Matrix.Rotation(math.radians(pitch), 3, "X")
    toes = Matrix.Rotation(math.radians(min(pitch, 0.0)), 3, "X")
    return [(tip @ at).lerp(tip @ joint + toes @ (at - joint), share) for at, share in points]


def sole_of(rig):
    """(the left foot's own sole, its toe joint), as SOLE and TOE_JOINT: every corner of the shoe or bare foot of the body in its first outfit, from
    the ankle, with the part of it the toes carry. So each one stands on what it wears; a rig with no body yet has the plain shoe."""
    bodies = sorted((child for child in rig.children if child.type == "MESH"), key=lambda child: child.name)
    if not bodies:
        return SOLE, TOE_JOINT
    ankle = rig.data.bones["foot_l"].head_local
    groups = {bodies[0].vertex_groups.find(name): name for name in ("foot_l", "ball_l")}
    corners = []
    for vertex in bodies[0].data.vertices:
        held = {groups[g.group]: g.weight for g in vertex.groups if g.group in groups}
        whole = sum(held.values())
        if whole > 0.5:
            corners.append((vertex.co - ankle, held.get("ball_l", 0.0) / whole))
    return tuple(corners), rig.data.bones["ball_l"].head_local - ankle


def resting_point(now, low, was, was_low):
    """The number of the sole's point that stays on the floor between two keys: the lowest at both."""
    return min(range(len(now)), key=lambda i: max(now[i].z - low, was[i].z - was_low))


def planted(rig, sole, down, pace, pitch_at):
    """A foot while it is down, keys 0 to `down`: (the floor's height under the ankle, [(y gone back, ankle height, pitch)], the last key's sole and its
    lowest). Whatever part of the sole is on the floor goes back with it, `pace` a key, so that the foot rolls from the heel to the toes without sliding."""
    floor = rest_ankle(rig, "l").z + min(p.z for p in posed_sole(sole, 0.0))
    path, before, y = [], None, 0.0
    for key in range(down + 1):
        pitch = pitch_at(key)
        now = posed_sole(sole, pitch)
        low = min(p.z for p in now)
        if before is not None:
            was, was_low = before
            contact = resting_point(now, low, was, was_low)
            y += pace - (now[contact].y - was[contact].y)
        # a rolling sole dips a hair between two keys, most as the heel comes up: the keys there stand that much higher
        lift = smooth(((-1.0, 0.0013), (0.0, 0.0), (1.0, 0.0017), (20.0, 0.0009), (42.0, 0.0013)), pitch)
        path.append((y, floor - low + lift, pitch))
        before = now, low
    return floor, path, before


def foot_path(rig, gait, stride, stance=STANCE):
    """[(ankle y from its rest place, ankle height, pitch)] at each key of one leg's walking cycle; while it is down the floor goes back `stride` a cycle."""
    keys = gait["frames"]
    sole = sole_of(rig)
    down = int(round(gait["duty"] * keys))
    floor, path, _before = planted(rig, sole, down, stride / keys, lambda key: smooth(stance, key / down))
    middle = (path[0][0] + path[-1][0]) / 2
    path = [(at - middle, height, pitch) for at, height, pitch in path]
    (y0, z0, p0), (y1, z1, p1) = path[-1], path[0]
    air = keys - down
    speed = stride / keys * air                                      # the pace it leaves and meets the floor with
    for key in range(1, air):
        q = key / air
        at = (y0 * (2 * q ** 3 - 3 * q ** 2 + 1) + y1 * (3 * q ** 2 - 2 * q ** 3) + speed * (2 * q ** 3 - 3 * q ** 2 + q))
        pitch = p0 + (p1 - p0) * smooth(((0.0, 0.0), (0.75, 1.0)), q)
        leg = sum(leg_parts(rig))
        arc = gait.get("lift", 0.12)                                  # None: no arc of its own, only the clearance under the sole
        clear = floor - min(p.z for p in posed_sole(sole, pitch)) + gait.get("clear", 0.018) * leg * math.sin(math.pi * q) ** 0.5
        height = clear if arc is None else max(z0 + (z1 - z0) * q + arc * leg * math.sin(math.pi * q ** 0.8), clear)
        path.append((at, height, pitch))
    return path[:keys]


def reach(rig, bend):
    """From hip to ankle with the knee bent `bend` degrees."""
    thigh, shin = leg_parts(rig)
    return math.sqrt(thigh ** 2 + shin ** 2 + 2 * thigh * shin * math.cos(math.radians(bend)))


def stroll(rig, t, name):
    """A walk in place: heel, sole, toes on a floor that moves back under them; the legs nearly straight under the body, which rises over each foot;
    hips and shoulders turning against each other and the arms swinging."""
    w = 2 * math.pi * t
    gait = WALKS[name]
    keys, duty, lean = gait["frames"], gait["duty"], gait["lean"]
    leg = sum(leg_parts(rig))
    stride = SPEEDS[name] * rig.get("stride", 1.0) * keys / FPS
    path = foot_path(rig, gait, stride)
    lead = math.cos(w)                                              # +1 as the left foot lands in front, -1 as the right does
    turn(rig, "pelvis", z=-5 * lead, shift=(0.014 * math.sin(w), 0, 0))
    turn(rig, "spine_01", x=0.4 * lean, z=4.2 * lead)
    turn(rig, "spine_02", x=0.35 * lean, z=3.2 * lead)
    turn(rig, "spine_03", x=0.25 * lean, z=2.6 * lead)
    turn(rig, "Head", x=-0.8 * lean, z=-2.5 * lead)
    ankles, rise = {}, []
    for side, offset in (("l", 0.0), ("r", 0.5)):
        phase = (t + offset) % 1.0
        y, height, pitch = path[int(round(phase * keys)) % keys]
        ankle = rest_ankle(rig, side)
        ankle.y += y
        ankle.z = height
        ankles[side] = (ankle, pitch)
        hip = rig.pose.bones[f"thigh_{side}"].head
        flat = math.hypot(ankle.x - hip.x, ankle.y - hip.y)
        down = phase <= duty
        rise.append(ankle.z + math.sqrt(max(0.0, reach(rig, 6 if down else 3) ** 2 - flat ** 2)) - hip.z)
    # highest as the body passes over a foot, lowest with both down; never so high that a leg has to stretch
    stand = path[int(round(duty / 2 * keys))][1]                     # the ankle's height under the body
    hips = rig.pose.bones["thigh_l"].head.z
    high = stand + reach(rig, 13)
    over = high - 0.04 * leg * (1 - math.cos(4 * math.pi * (t - duty / 2))) / 2 - hips     # duty / 2: the body over the left foot
    turn(rig, "pelvis", shift=(0, 0, min(over, *rise)))
    for side, sgn in (("l", 1), ("r", -1)):
        turn(rig, f"clavicle_{side}", y=sgn * 2)
        forward = sgn * lead                                        # an arm goes forward with the other side's leg
        kit_hands.close(rig, sgn, "relaxed")
        arm(rig, side, sgn, 76, swing=3 + gait["swing"] * forward, bend=-gait["elbow"] - 7 * max(0.0, -forward))
        ankle, pitch = ankles[side]
        plant_foot(rig, side, ankle, pitch)
        if pitch > 0:
            turn(rig, f"ball_{side}", x=-pitch)


def spline(keys, x):
    """The values at x of keys [(x, value, ...)], on a smooth curve through all of them."""
    for i in range(len(keys) - 1):
        if x <= keys[i + 1][0] or i == len(keys) - 2:
            (x0, *v0), (x1, *v1) = keys[i], keys[i + 1]
            before, after = keys[max(i - 1, 0)], keys[min(i + 2, len(keys) - 1)]
            f, span = (x - x0) / (x1 - x0), x1 - x0
            out = []
            for n, (p0, p1) in enumerate(zip(v0, v1), 1):
                m0 = (p1 - before[n]) / (x1 - before[0]) * span
                m1 = (after[n] - p0) / (after[0] - x0) * span
                out.append(p0 * (2 * f ** 3 - 3 * f * f + 1) + m0 * (f ** 3 - 2 * f * f + f) + p1 * (3 * f * f - 2 * f ** 3) + m1 * (f ** 3 - f * f))
            return out
    return list(keys[-1][1:])


def leg_angles(rig, hip, ankle):
    """(thigh forward of hanging, knee bend) in degrees of a leg from `hip` to `ankle`, seen from the side."""
    thigh, shin = leg_parts(rig)
    back, down = ankle.y - hip.y, hip.z - ankle.z
    d = min(math.hypot(back, down), thigh + shin - 1e-6)
    knee = math.acos(max(-1.0, min(1.0, (d * d - thigh * thigh - shin * shin) / (2 * thigh * shin))))
    lead = math.acos(max(-1.0, min(1.0, (thigh * thigh + d * d - shin * shin) / (2 * thigh * d))))
    return math.degrees(math.atan2(-back, down) + lead), math.degrees(knee)


def leg_end(rig, hip, thigh_angle, knee):
    """(y, z) of the ankle of a leg hanging from `hip` with these angles."""
    thigh, shin = leg_parts(rig)
    a, b = math.radians(thigh_angle), math.radians(thigh_angle - knee)
    return hip.y - thigh * math.sin(a) - shin * math.sin(b), hip.z - thigh * math.cos(a) - shin * math.cos(b)


# The runs. Each foot is down `down` of the cycle's keys, so both are off the floor for the rest; `land`: how far ahead of the hip the ankle lands;
# `hips`: height from standing (m) landing, in mid-support, leaving and in mid-flight; `lean`: the trunk; `arm`: its swing each way and the elbow;
# `swing`: the leg through the air as (part of the way, thigh, knee, foot pitch), its ends wherever it left the floor and lands
JOG_SWING = ((0.1, -27.0, 66.0, 62.0), (0.22, -14.0, 90.0, 52.0), (0.36, 4.0, 98.0, 32.0), (0.52, 24.0, 90.0, 14.0), (0.67, 40.0, 72.0, 0.0),
             (0.8, 46.0, 54.0, -5.0), (0.9, 45.0, 34.0, -7.0))
RUN_SWING = ((0.1, -31.0, 70.0, 65.0), (0.22, -18.0, 96.0, 55.0), (0.36, 6.0, 108.0, 34.0), (0.52, 34.0, 106.0, 14.0), (0.67, 55.0, 90.0, 0.0),
             (0.8, 60.0, 66.0, -5.0), (0.9, 54.0, 40.0, -7.0))
SPRINT_SWING = ((0.1, -34.0, 76.0, 68.0), (0.22, -20.0, 96.0, 58.0), (0.36, 10.0, 106.0, 36.0), (0.52, 42.0, 110.0, 14.0), (0.67, 62.0, 100.0, 0.0),
                (0.8, 64.0, 74.0, -5.0), (0.9, 56.0, 44.0, -7.0))
RUNS = {"Jog": {"frames": 40, "down": 15, "land": 0.14, "hips": (-0.030, -0.055, -0.012, 0.020), "lean": 6.5, "arm": (34.0, 90.0), "swing": JOG_SWING},
        "PlayerWalk": {"frames": 38, "down": 12, "land": 0.16, "hips": (-0.035, -0.055, -0.012, 0.022), "lean": 5.0, "arm": (30.0, 86.0), "swing": JOG_SWING},
        "Run": {"frames": 38, "down": 9, "land": 0.19, "hips": (-0.050, -0.065, -0.025, 0.015), "lean": 14.0, "arm": (48.0, 90.0), "swing": RUN_SWING},
        "Sprint": {"frames": 32, "down": 7, "land": 0.21, "hips": (-0.055, -0.070, -0.030, 0.010), "lean": 18.0, "arm": (55.0, 92.0), "swing": SPRINT_SWING}}
# a running foot's pitch while down, as parts of that time: lands a little heel first, flat, then up onto the toes
RUN_STANCE = ((0.0, -6.0), (0.16, 0.0), (0.42, 0.0), (0.64, 22.0), (0.82, 45.0), (1.0, 65.0))
SPREAD = 0.025                                     # running, the feet go this much wider than the hips: past a tail
SKIRT_REACH = 0.8                                  # how far the legs swing in a long skirt or a robe, as a part of the others' swing
FINGERS = ("index", "middle", "ring", "pinky")


def run_hip(rig, gait, phase):
    """The height of the hip joint at this part of the cycle."""
    duty = gait["down"] / gait["frames"]
    land, support, leave, fly = gait["hips"]
    keys = ((0.0, land), (duty / 2, support), (duty, leave), ((duty + 0.5) / 2, fly), (0.5, land))
    return rig.data.bones["thigh_l"].head_local.z + spline(keys, phase % 0.5)[0]


def run_path(rig, name):
    """[(ankle y from the hip, ankle height, pitch)] at each key of one leg's running cycle."""
    gait = RUNS[name]
    keys, down, leg = gait["frames"], gait["down"], sum(leg_parts(rig))
    sole = sole_of(rig)
    share = rig.get("stride", 1.0)                                 # a short step: the floor goes slower and the legs swing less
    floor, path, _last = planted(rig, sole, down, SPEEDS[name] * share / FPS, lambda k: spline(RUN_STANCE, k / down)[0])
    reach_ = SKIRT_REACH if rig.get("skirted") else share
    first = -gait["land"] * reach_ - path[0][0]
    path = [(first + y, height, pitch) for y, height, pitch in path]
    ends = [leg_angles(rig, Vector((0.0, 0.0, run_hip(rig, gait, key / keys))), Vector((0.0, path[key][0], path[key][1]))) for key in (down, 0)]
    fold = 0.4 + 0.6 * reach_
    through = ((q, thigh * reach_, knee * fold, pitch) for q, thigh, knee, pitch in gait["swing"])
    swing = [(0.0, *ends[0], path[down][2]), *through, (1.0, *ends[1], path[0][2])]
    for key in range(down + 1, keys):
        thigh, knee, pitch = spline(swing, (key - down) / (keys - down))
        y, z = leg_end(rig, Vector((0.0, 0.0, run_hip(rig, gait, key / keys))), thigh, knee)
        clear = floor - min(p.z for p in posed_sole(sole, pitch)) + 0.012 * leg
        path.append((y, max(z, clear), pitch))
    return path[:keys]


def run(rig, t, name):
    """A run in place: land under the hips, sink onto a bent knee, push off the toes and fly, the other thigh lifted and the heel coming up behind; the
    trunk leaning, the arms bent and swinging against the legs, the hands loosely closed."""
    gait = RUNS[name]
    keys, lean = gait["frames"], gait["lean"]
    reach_, elbow = gait["arm"]
    path = run_path(rig, name)
    peak = 1.0 - 0.3 * (1.0 - gait["down"] / keys)                  # the part of the cycle at which the left thigh is furthest forward
    lead = math.cos(2 * math.pi * (t - peak))                       # +1 then
    turn(rig, "pelvis", z=-4 * lead)
    turn(rig, "spine_01", x=0.45 * lean, z=4.0 * lead)
    turn(rig, "spine_02", x=0.32 * lean, z=3.0 * lead)
    turn(rig, "spine_03", x=0.23 * lean, z=2.5 * lead)
    turn(rig, "Head", x=-0.8 * lean, z=-5.5 * lead)
    turn(rig, "pelvis", shift=(0, 0, run_hip(rig, gait, t) - rig.pose.bones["thigh_l"].head.z))
    for side, sgn, offset in (("l", 1, 0.0), ("r", -1, 0.5)):
        y, height, pitch = path[int(round(((t + offset) % 1.0) * keys)) % keys]
        ankle = rest_ankle(rig, side)
        ankle.x += sgn * SPREAD
        ankle.y, ankle.z = rig.data.bones[f"thigh_{side}"].head_local.y + y, height
        plant_foot(rig, side, ankle, pitch)
        if pitch > 0:
            turn(rig, f"ball_{side}", x=-pitch)
        for finger in FINGERS:
            for joint in (1, 2, 3):
                turn(rig, f"{finger}_0{joint}_{side}", y=sgn * 40)
        turn(rig, f"clavicle_{side}", y=sgn * 2)
        back = sgn * lead                                           # an arm goes back as its own leg goes forward
        # the hand in front comes no higher than the chest: that arm goes forward half as far as the other goes back
        arm(rig, side, sgn, 74 - 80 * rig.get("girth", 0.0), swing=8 + reach_ * back * (1.0 if back > 0 else 0.45), bend=-elbow)


# crouched: the hip joint over the floor, how far it sits back of its place standing, and the trunk's lean (degrees); the head is lifted to look ahead
CROUCH = {"hips": 0.35, "back": 0.23, "lean": 73.0, "out": 0.35, "up": 0.0, "feet": ((-0.07, 0.0), (0.11, 26.0)), "creep_rise": 0.0}
# one in a long skirt or a robe squats less deeply, the feet nearly side by side and the knees together, so that the cloth hangs between them and does
# not fold into corners
CROUCH_LONG = {"hips": 0.52, "back": 0.17, "lean": 62.0, "out": 0.08, "up": 0.0, "feet": ((-0.02, 0.0), (0.06, 14.0)), "creep_rise": 0.09}


def squat(rig):
    """How this one crouches."""
    return CROUCH_LONG if rig.get("skirted") else CROUCH
CREEP = {"frames": 30, "duty": 0.6, "lift": None, "clear": 0.052}    # the swinging foot passes 3 to 5 cm over the floor, no higher
CREEP_STANCE = ((0.0, -6.0), (0.2, 0.0), (0.55, 0.0), (0.8, 16.0), (1.0, 36.0))


def splay(rig, side):
    """The way a crouched knee points: ahead, out and up, which keeps it (and a skirt over it) off the floor."""
    return (squat(rig)["out"] * (1 if side == "l" else -1), -1.0, squat(rig)["up"])


def hunch(rig, t, twist=0.0, rise=0.0):
    """The trunk of a crouch: hips low and back, the back bent well over, the head up, the arms forward and loose."""
    breath = math.sin(4 * math.pi * t)
    how = squat(rig)
    lean = how["lean"] - rig.get("stoop", 0.0)                     # one already stooped bends that much less
    turn(rig, "pelvis", x=0.25 * lean, z=twist)
    turn(rig, "pelvis", shift=(0, how["back"], how["hips"] + rise - rig.pose.bones["thigh_l"].head.z))
    for spine, share in (("spine_01", 0.3), ("spine_02", 0.2), ("spine_03", 0.1)):          # the chest up, so the neck need not bend back far
        turn(rig, spine, x=share * lean + 0.6 * breath, z=-0.8 * twist)
    turn(rig, "neck_01", x=-0.2 * lean)
    turn(rig, "Head", x=-0.5 * lean, z=1.4 * twist)


def crouch_arms(rig, swing=0.0):
    """Arms bent, the hands just ahead of the leading knee and ready to steady or grab, the right a little higher; swing: metres each hand goes forward
    against the other."""
    knee = min(rig.pose.bones[f"calf_{side}"].head.y for side in "lr")
    for side, sgn, over in (("l", 1, -0.21), ("r", -1, -0.13)):
        kit_hands.close(rig, sgn, "relaxed")
        turn(rig, f"clavicle_{side}", y=sgn * 2)
        shoulder = rig.pose.bones[f"upperarm_{side}"].head
        girth = rig.get("girth", 0.0)                                 # a broad one holds its arms further from its chest
        wrist = Vector((sgn * (0.25 + girth), min(knee - 0.05, shoulder.y - 0.06) - sgn * swing, shoulder.z + over + sgn * 0.3 * swing))
        ahead = Matrix.Rotation(math.radians(22), 3, "X") @ Matrix.Rotation(math.radians(-sgn * 90), 3, "Z")     # fingers ahead and a little down
        clip_kit.plant(rig, f"upperarm_{side}", f"lowerarm_{side}", f"hand_{side}", wrist,
                       ahead @ rig.data.bones[f"hand_{side}"].matrix_local.to_3x3(), (sgn, 0.7 - 6 * girth, -0.2))


def chest_to_crate(rig):
    """Where the wrists are from the chest (the head of spine_03) for one standing with a crate: a crouched carry keeps them there, so the crate stays
    level and below the chin."""
    hip = rig.data.bones["thigh_l"].head_local
    return Vector((0.0, CRATE[1], hip.z + CRATE[2])) - rig.data.bones["spine_03"].head_local


def crouching(rig, t, carry=False):
    """Down on bent legs and quite still but for a breath and a slow shift: one foot a little ahead, the other on its toes."""
    sway = math.sin(2 * math.pi * t)
    hunch(rig, t, twist=1.5 * sway, rise=0.006 * math.sin(4 * math.pi * t))
    sole = sole_of(rig)
    for side, (ahead, pitch) in zip("lr", squat(rig)["feet"]):
        ankle = rest_ankle(rig, side)
        flat = min(p.z for p in posed_sole(sole, 0.0))
        ankle.y += ahead
        ankle.z += flat - min(p.z for p in posed_sole(sole, pitch))
        plant_foot(rig, side, ankle, pitch, splay(rig, side))
        if pitch > 0:
            turn(rig, f"ball_{side}", x=-pitch)
    if carry:
        held_crate(rig, t, chest_to_crate(rig))
    else:
        crouch_arms(rig)


def creeping(rig, t):
    """A crouched walk in place: short quick steps under a level back."""
    keys, duty = CREEP["frames"], CREEP["duty"]
    path = foot_path(rig, CREEP, SPEEDS["CrouchWalk"] * rig.get("stride", 1.0) * keys / FPS, CREEP_STANCE)
    lead = math.cos(2 * math.pi * t)
    hunch(rig, t, twist=-3 * lead, rise=squat(rig)["creep_rise"] - 0.012 * math.cos(4 * math.pi * (t - duty / 2)))
    for side, offset in (("l", 0.0), ("r", 0.5)):
        y, height, pitch = path[int(round(((t + offset) % 1.0) * keys)) % keys]
        ankle = rest_ankle(rig, side)
        ankle.y += y
        ankle.z = height
        plant_foot(rig, side, ankle, pitch, splay(rig, side))
        if pitch > 0:
            turn(rig, f"ball_{side}", x=-pitch)
    crouch_arms(rig, swing=0.04 * lead)


def carry_walking(rig, t):
    """The walk with a crate held at the belly."""
    stroll(rig, t, "Walk")
    held_crate(rig, t)


walking = functools.partial(stroll, name="Walk")
running = functools.partial(run, name="Run")


def glance(t, keys):
    """The (yaw, pitch) at t from keys [(time, yaw, pitch)], easing from each to the next."""
    for (t0, y0, p0), (t1, y1, p1) in zip(keys, keys[1:]):
        if t <= t1:
            f = max(0.0, min(1.0, (t - t0) / (t1 - t0)))
            f = f * f * (3 - 2 * f)
            return y0 + (y1 - y0) * f, p0 + (p1 - p0) * f
    return keys[-1][1:]


# where the eyes and then the head go: left, right, up, back to the front. +yaw is to the character's left, +pitch is up
EYES_LOOK = ((0, 0, 0), (.04, 0, 0), (.09, 25, 0), (.22, 0, 0), (.30, 0, 0), (.35, -25, 0), (.48, 0, 0), (.62, 0, 0), (.67, 0, 15), (.78, 0, 0), (1, 0, 0))
HEAD_LOOK = ((0, 0, 0), (.09, 0, 0), (.22, 55, 0), (.30, 55, 0), (.35, 55, 0), (.48, -55, 0), (.62, -55, 0), (.67, 0, 0), (.78, 0, 28), (.86, 0, 28), (.96, 0, 0),
             (1, 0, 0))


def look_to(rig, head, eyes):
    """Turn the head (yaw, pitch in degrees; the turn shared with the neck) and slide the eyes (the same, for where they look within the head: 25 to
    a side and 15 up or down stay inside the lids). The body is not moved."""
    for name, share in (("neck_01", .4), ("Head", .6)):
        turn(rig, name, x=-head[1] * share, z=head[0] * share)
    for name in ("Eye_L", "Eye_R"):
        if name in rig.pose.bones:
            bone = rig.pose.bones[name]
            out = (bone.bone.tail_local - bone.bone.head_local).normalized()      # square to the face; the eye slides across it
            across = Vector((-out.y, out.x, 0.0)).normalized()
            along = (rig.pose.bones["Head"].matrix @ rig.data.bones["Head"].matrix_local.inverted()).to_3x3()
            slide = across * math.sin(math.radians(eyes[0])) + out.cross(across) * math.sin(math.radians(eyes[1]))
            turn(rig, name, shift=along @ slide * bone.bone.length)


def looking(rig, t):
    """Standing quite still and looking about: the eyes lead, the head follows."""
    for side, sgn in (("l", 1), ("r", -1)):
        kit_hands.close(rig, sgn, "relaxed")
        arm(rig, side, sgn, down=78, bend=8)
    look_to(rig, glance(t, HEAD_LOOK), glance(t, EYES_LOOK))
    ground(rig)


CLIPS = {"Look": (looking, 360), "Idle": (standing, 240), "Sit": (seated, 240),
         **{name: (functools.partial(stroll, name=name), gait["frames"]) for name, gait in WALKS.items()},
         **{name: (functools.partial(run, name=name), gait["frames"]) for name, gait in RUNS.items()},
         "Crouch": (crouching, 240), "CrouchCarry": (functools.partial(crouching, carry=True), 240), "CrouchWalk": (creeping, CREEP["frames"]),
         "Carry": (carrying, 240), "CarryWalk": (carry_walking, WALKS["Walk"]["frames"]), "CarryOne": (carrying_one, 240)}   # the pose, and the frames


def settled(rig):
    """The pose a sitting or a move is built on: the rest pose with this person's stoop in it."""
    reset(rig)
    stooped(rig)


SEATING = SimpleNamespace(CLIPS=CLIPS, reset=settled, turn=turn, leg_parts=leg_parts, plant_foot=plant_foot, look_to=look_to,
                          standing=standing, seated=seated, seat_hip=seat_hip)
CLIPS.update(gp_transitions.clips(SEATING))
CLIPS.update(grey_moves.clips(SEATING, CLIPS))
SLEEP = gp_lie.clips(SEATING)                                    # not in CLIPS, which every race is given: only who has a bed's clips asks for these
ONCE = (*gp_transitions.MOVES, *gp_lie.SECONDS)                  # played once: keyed to t = 1, never looped


def clip_time(name, frame, frames):
    """t of a key: a loop's last key is its first, a one-shot's is its end."""
    return (frame - 1) / frames if name in ONCE else ((frame - 1) % frames) / frames


def straighten(action):
    """Run straight from key to key: eased curves would let a planted foot swim where its path turns."""
    for _curves, curve in clip_kit.fcurves(action):
        for point in curve.keyframe_points:
            point.interpolation = "LINEAR"


def tidy(rig):
    """Remove the rig, its data, its collection and the actions, so repeated runs do not pile up orphans (GP_Humanoid_Rig.001 ...)."""
    coll = rig.users_collection[0] if rig.users_collection else None
    data = rig.data
    bpy.data.objects.remove(rig, do_unlink=True)
    if data is not None and data.users == 0:
        bpy.data.armatures.remove(data)
    if coll is not None and coll.name == "GP_Humanoid_Clips":
        bpy.data.collections.remove(coll)
    # the loop removes from the live collection, so it iterates a copy
    for action in list(bpy.data.actions):  # NOSONAR
        bpy.data.actions.remove(action)


def make_clip(name, pose, loop_frames=LOOP_FRAMES, keep=False):
    """Build the rig, key the loop, export it. keep=True leaves the rig and the action in the file (to look at them)."""
    global REST_LOW
    coll = common.fresh_collection("GP_Humanoid_Clips")
    rig = humanoid_rig.build("GP_Humanoid_Rig", coll)
    rig.hide_viewport = False
    rig.hide_set(False)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    reset(rig)
    REST_LOW = lowest_foot(rig)
    quadruped_rig.fresh_action(rig, name)
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, loop_frames + 1
    for frame in range(1, loop_frames + 2):
        reset(rig)
        pose(rig, clip_time(name, frame, loop_frames))
        for pb in rig.pose.bones:
            pb.keyframe_insert("rotation_quaternion", frame=frame)
            if pb.name in SLIDES:
                pb.keyframe_insert("location", frame=frame)
    bpy.context.scene.frame_set(1)
    bpy.ops.object.mode_set(mode="OBJECT")
    out = common.export_anim_fbx(rig, f"Assets/Art/Global/People/Anims/GP_Humanoid@{name}.fbx")
    print("exported", out)
    if keep:
        return rig
    tidy(rig)
    return None


if __name__ == "__main__":
    for clip, (fn, frames) in CLIPS.items():
        make_clip(clip, fn, frames)
    print("clips done", list(CLIPS))
