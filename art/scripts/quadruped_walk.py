"""Quadruped gait cycles (walk, trot, run) for the shared rig (quadruped_rig.py). Works on any animal built from that rig.

Run in Blender after the animal is built (gn_animals.py), with RIG_NAME and ANIM_PREFIX passed via init_globals (gn_animal_clips.py does this):
    import runpy; runpy.run_path(r"<repo>/art/scripts/quadruped_walk.py", run_name="__main__")
Optional globals: GAIT ("walk", the default, "trot" or "run"), TARGET_SPEED (m/s the clip should look right at; trot and run only),
EXPORT (False = build and report, write nothing), REPORT (a dict the script fills with the clip's numbers).
Creates the action "Quadruped_<Gait>" on the rig (the last frame = the first, a whole number of strides) and exports
Assets/Art/Global/Animals/Anims/<ANIM_PREFIX>@<Gait>.fbx (@Walk, @Trot, @Run: Unity names the clip from the @).

The walk (24 fps, 36-frame stride for the cow): a lateral-sequence walk (hind left, front left, hind right, front right, a quarter cycle apart).
Each leg's upper bone swings back through the stance phase (60% of the cycle) and returns in the swing phase with the lower leg folded
to clear the ground. During stance the lower-leg angle is solved every frame so the hoof stays on the ground and flat.

An animal with rig["even_walk"] (legs drawn up the flank, pet_shapes.py's "hide") has its planted hooves placed on a straight line at the body's speed instead
of swung at a constant angle, and its body sinks only as far as the stride needs.

An animal with rig["paw_limit"] (the dogs, the cats, the fox, the sheep) swings its legs as below while a paw is planted, in every gait, but each planted paw is
then turned flat and placed on a straight line at the clip's speed by moving the top of its leg a little; the build fails when one drifts past the limit. In the
swing the wrist folds and the paw is lifted clear (swing_leg). tests/test_paw_slide.py measures both on the GLBs.

The trot (60 fps): diagonal pairs (front left + hind right, front right + hind left) move together, each on the ground for 46% of the cycle,
so there is a brief moment with all four feet in the air; the body bobs twice a stride, the legs fold higher in the swing.

The run (60 fps) is a rotary gallop: hind left, hind right, front left, front right land in turn, each foot on the ground for only a fifth of
the stride; between the front feet leaving and the hind feet landing the legs are gathered under the body and the spine arches, then it
stretches for the next reach (spine and hips pitch once a stride, the body rises in both flight phases).

Every clip is made for a ground speed (the walk's follows from the leg length, the trot's and run's are TARGET_SPEED, lowered when the leg
cannot reach that far): a planted hoof travels, relative to the body, exactly the distance the body covers while it is down, which is what
keeps the feet from skating. The stance of the trot and run is also bent so that the hoof moves at a constant speed along the ground (the
walk's swings at a constant angle, which is slightly faster in the middle). The report at the end prints the ground speed and "foot slide":
how far the planted hoof drifts from where it should be if the body moves at that speed (cm, worst foot), and its height above or below the ground.
"""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import importlib
import common
import quadruped_rig
importlib.reload(common)
importlib.reload(quadruped_rig)

RIG_NAME = globals().get("RIG_NAME", "GN_Cow_Rig")
GAIT = globals().get("GAIT", "walk")
EXPORT = globals().get("EXPORT", True)
KEEP = globals().get("KEEP", False)                        # leave the action on the rig (to look at it in Blender); the caller removes it
REPORT = globals().get("REPORT")
ACTION = "Quadruped_" + GAIT.capitalize()
STRIDE_FRAMES = globals().get("STRIDE_FRAMES")             # frames per stride; default scales with leg length (walk) or follows from the speed
TARGET_SPEED = globals().get("TARGET_SPEED")               # m/s, trot and run
STRIDE_LENGTH = globals().get("STRIDE_LENGTH")            # metres each planted hoof travels per stance; default scales with leg length
BODY_DROP = globals().get("BODY_DROP")                      # the standing legs are near straight, so a walking body sits lower; default scales with leg length

GAITS = {
    "walk": {"fps": 24, "offset": {"HindUpper_L": 0.0, "FrontUpper_L": 0.25, "HindUpper_R": 0.5, "FrontUpper_R": 0.75},
                 "stance": {"Front": 0.6, "Hind": 0.6}, "flex": {"Front": 42.0, "Hind": 38.0}, "linear_stance": False, "max_cadence": None, "slide": 0.0},
    "trot": {"fps": 60, "offset": {"HindUpper_L": 0.0, "FrontUpper_R": 0.0, "HindUpper_R": 0.5, "FrontUpper_L": 0.5},
                 "stance": {"Front": 0.46, "Hind": 0.46}, "flex": {"Front": 58.0, "Hind": 52.0}, "linear_stance": True, "max_cadence": 2.7, "slide": 0.45},
    "run": {"fps": 60, "offset": {"HindUpper_L": 0.0, "HindUpper_R": 0.08, "FrontUpper_L": 0.40, "FrontUpper_R": 0.48},
                "stance": {"Front": 0.20, "Hind": 0.22}, "flex": {"Front": 75.0, "Hind": 70.0}, "linear_stance": True, "max_cadence": 3.3, "slide": 0.55},
}
CFG = dict(GAITS[GAIT])
if GAIT == "walk" and globals().get("SHOULDER_SLIDE"):
    # a walk for an animal whose legs are too short to take a real stride from the elbow (the dogs): the tops of the legs slide too, like the trot and run
    CFG.update(fps=60, slide=SHOULDER_SLIDE, linear_stance=True, max_cadence=1.4)
if GAIT == "walk" and bpy.data.objects[RIG_NAME].get("even_walk"):
    CFG["fps"] = 60                                              # the rate a GLB is sampled at: between keys further apart a placed hoof would leave its line
PAW_LIMIT = bpy.data.objects[RIG_NAME].get("paw_limit", 0.0)     # the dogs, the fox and the sheep: how far a planted paw may drift (m)
STRIDE_SHARE = bpy.data.objects[RIG_NAME].get("stride_share", 1.0)   # quadruped_rig.stride_share
TAIL_SWING = bpy.data.objects[RIG_NAME].get("tail_swing", 1.0)     # quadruped_rig.tail_carry
TAIL_LIFT = bpy.data.objects[RIG_NAME].get("tail_lift", 0.0) * {"walk": 0.4, "trot": 0.65, "run": 1.0}[GAIT]
if GAIT == "trot" and STRIDE_SHARE < 1:
    STRIDE_SHARE -= 0.1                                          # the diagonal pairs' paws pass closer than the walk's
FINER = 60 / 24 if PAW_LIMIT and CFG["fps"] == 24 else 1        # a placed paw is keyed at the rate a GLB is sampled at, over the same stride time
CFG["fps"] = round(CFG["fps"] * FINER)
FPS = CFG["fps"]
OFFSET = CFG["offset"]
STANCE = CFG["stance"]
FLEX = CFG["flex"]
SWING_ANGLE = {"Front": 22.0, "Hind": 21.0}     # degrees each side of upright (replaced by the fitted angle below)

rig = bpy.data.objects[RIG_NAME]
saved_active = bpy.context.view_layer.objects.active
saved_scene = (bpy.context.scene.render.fps, bpy.context.scene.frame_start, bpy.context.scene.frame_end, bpy.context.scene.frame_current)
rig.hide_viewport = False                       # pose mode needs a visible rig
rig.hide_set(False)
ANIM_PREFIX = globals().get("ANIM_PREFIX", "Quadruped")
LEG_LENGTH = rig.get("gait_leg", rig.data.bones["FrontUpper_L"].head_local.z)     # quadruped_builder.gait_leg (older rigs: the front leg's top)
if BODY_DROP is None:
    BODY_DROP = round(rig.get("walk_drop", 0.098) * LEG_LENGTH, 3)            # 0.09 m for the cow
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="POSE")
SCALE = rig.matrix_world.to_scale().x             # the gait's lengths are the rig's own; what the probes measure is in the world
pb = rig.pose.bones
for b in pb:
    b.rotation_mode = "XYZ"


def smooth(x):
    return x * x * (3 - 2 * x)


def rad(d):
    return math.radians(d)


def set_rot(name, x=None, y=None, z=None):
    r = list(pb[name].rotation_euler)
    for i, v in enumerate((x, y, z)):
        if v is not None:
            r[i] = rad(v)
    pb[name].rotation_euler = r


def foot_tip(side_name):
    return rig.matrix_world @ pb[side_name].tail


def _raise_sign(kind, default):
    """+1 when turning the lower leg by a positive angle (the foot kept flat) lifts the foot from the rest pose, -1 when the negative angle does, `default` when
    neither does by more than half a millimetre (a lower leg straight under the knee). The old hind legs (the 'knee' bone at the hock) fold forward (-1); an
    angled hind leg with the stifle forward and the hock back (the dogs' and cats', issue #125) folds the other way, so a hind leg's sign is measured on the rig."""
    lo, ft = f"{kind}Lower_L", f"{kind}Foot_L"
    heights = []
    for m in (4.0, -4.0):
        set_rot(lo, x=m)
        set_rot(ft, x=-m)
        bpy.context.view_layer.update()
        heights.append(foot_tip(ft).z)
    set_rot(lo, x=0.0)
    set_rot(ft, x=0.0)
    bpy.context.view_layer.update()
    if abs(heights[0] - heights[1]) < 0.0005:
        return default
    return 1.0 if heights[0] > heights[1] else -1.0


quadruped_rig.rest_pose(rig)                                     # the probes below measure the rest pose, whatever clip was keyed before
FLEX_SIGN = {"Front": 1.0, "Hind": _raise_sign("Hind", -1.0)}       # a front leg always folds its foot back (the wrist)


def joint_offset(kind, side="L"):
    """How far the leg's middle joint (the Lower bone's head) stands in front of the line from the leg's top to its ankle, in the current pose (m, + towards the
    head). A mammal's stifle is in front of it and a hock behind it; a joint that crosses the line bends the wrong way."""
    top, mid, ank = (rig.matrix_world @ pb[f"{kind}{part}_{side}"].head for part in ("Upper", "Lower", "Foot"))
    dy, dz = ank.y - top.y, ank.z - top.z
    return -(dy * (mid.z - top.z) - dz * (mid.y - top.y)) / max(1e-9, math.hypot(dy, dz))


def _straight_angle(kind):
    """The lower-leg angle (degrees from rest, in the direction that unfolds the leg) at which the leg is straight, or None when it does not straighten within 90
    degrees: the gait solver may not turn the lower leg past it, or the joint would bend the wrong way (a dog's stifle backwards in the trot, issue #125)."""
    lo, ft = f"{kind}Lower_L", f"{kind}Foot_L"
    unfold = -FLEX_SIGN[kind]

    def side_at(m):
        set_rot(lo, x=m)
        set_rot(ft, x=-m)
        bpy.context.view_layer.update()
        return joint_offset(kind)

    rest = side_at(0.0)
    found = None
    for step in range(1, 91):
        if side_at(unfold * step) * rest <= 0:
            found = unfold * (step - 1)
            break
    set_rot(lo, x=0.0)
    set_rot(ft, x=0.0)
    bpy.context.view_layer.update()
    return found


STRAIGHT = {"Front": None, "Hind": _straight_angle("Hind")}       # a front leg stands nearly straight and may straighten a little in the stance
REST_SIDE = {kind: joint_offset(kind) for kind in ("Front", "Hind")}  # the side each leg's middle joint is on at rest: the clip must keep it


def solve_lower(kind, side, upper_deg, target_z=0.0):
    """Lower-leg angle (degrees) that puts the hoof tip on the ground for this upper-leg angle, hoof kept flat."""
    up, lo, ft = f"{kind}Upper_{side}", f"{kind}Lower_{side}", f"{kind}Foot_{side}"
    set_rot(up, x=upper_deg)

    def height(m):
        set_rot(lo, x=m)
        set_rot(ft, x=-(upper_deg + m))
        bpy.context.view_layer.update()
        return foot_tip(ft).z - target_z

    a, b = -30.0, 85.0                                       # some hyperextension up to a deep fold (an angled hind leg, a dog's or a cat's, needs more than 60 degrees)
    sgn = FLEX_SIGN[kind]
    # flexing in this leg's direction raises the hoof, so height() rises with m*sgn
    lo_m, hi_m = (a, b) if sgn > 0 else (-b, -a)
    if STRAIGHT[kind] is not None:                                # never past straight
        lo_m, hi_m = (max(lo_m, STRAIGHT[kind]), hi_m) if sgn > 0 else (lo_m, min(hi_m, STRAIGHT[kind]))
    for _ in range(14):
        mid = (lo_m + hi_m) / 2
        h = height(mid)
        raising = h > 0
        if (raising and sgn > 0) or (not raising and sgn < 0):
            hi_m = mid
        else:
            lo_m = mid
    return (lo_m + hi_m) / 2


# --- The even walk (rig["even_walk"]: the animals whose legs are drawn up the flank) -----------------------------
# Each planted hoof is placed, not swung: it goes back in a straight line at the body's speed, as far behind its place at rest as it struck ahead of it, and the
# two leg bones are solved for that. Part of the stride comes from the top of the leg (SHOULDER), and the body sits only as low as that stride needs, so the front leg stands nearly straight under the animal, as a horse's does.
EVEN = GAIT == "walk" and bool(rig.get("even_walk"))
SHOULDER = 0.55                                                  # the share of the stride that the top of the leg makes itself: the shoulder blade and the hip rock
REACH = 0.995                                                    # how straight a leg may get: the share of its two bones' length from its top to its ankle


def _joints(kind, side="L"):
    """Top, middle joint, ankle and hoof tip of a leg as (y, z) in the current pose."""
    chain = [rig.matrix_world @ pb[f"{kind}{part}_{side}"].head for part in ("Upper", "Lower", "Foot")]
    return [Vector((v.y, v.z)) for v in (*chain, foot_tip(f"{kind}Foot_{side}"))]


REST_LEG = {kind: _joints(kind) for kind in ("Front", "Hind")}


def even_drop(half_stride):
    """The least the body must sink (m) for both pairs of legs to reach half a stride ahead of and behind their place at rest."""
    drop = 0.0
    for top, mid, ankle, _ in REST_LEG.values():
        reach_y = abs(ankle.x - top.x) + half_stride
        longest = REACH * ((mid - top).length + (ankle - mid).length)
        drop = max(drop, top.y - ankle.y - math.sqrt(max(0.0, longest ** 2 - reach_y ** 2)))
    return drop


REST_X = {(kind, side): foot_tip(f"{kind}Foot_{side}").x for kind in ("Front", "Hind") for side in ("L", "R")}


def _hoof_miss(kind, side, u, l, y):
    """How far (x, y, z) the flat hoof is from its place on the ground at y with these leg angles."""
    set_rot(f"{kind}Upper_{side}", x=u)
    set_rot(f"{kind}Lower_{side}", x=l)
    set_rot(f"{kind}Foot_{side}", x=-(u + l))
    bpy.context.view_layer.update()
    return foot_tip(f"{kind}Foot_{side}") - Vector((REST_X[(kind, side)], y, 0.0))


def _bend_leg(kind, side, aim):
    """(upper, lower) angles in degrees that take the hoof to aim (y, z) for a body that is not turned: a front leg's middle joint ahead of the leg, a hind
    leg's on the side it has at rest (a front leg can stand a hair past straight, which says nothing about how it folds)."""
    ahead = kind == "Front" or REST_SIDE[kind] > 0
    top, _, _, _ = _joints(kind, side)
    r_top, r_mid, r_ankle, r_tip = REST_LEG[kind]
    a, b = (r_mid - r_top).length, (r_ankle - r_mid).length
    reach = aim + (r_ankle - r_tip) - top
    far = min(reach.length, 0.999 * (a + b))
    bend = math.acos(max(-1.0, min(1.0, (a * a + far * far - b * b) / (2 * a * far))))
    line = math.atan2(reach.y, reach.x) + (-bend if ahead else bend)
    knee = Vector((math.cos(line), math.sin(line))) * a
    shin = reach - knee
    turn = line - math.atan2(r_mid.y - r_top.y, r_mid.x - r_top.x)
    turn_shin = math.atan2(shin.y, shin.x) - math.atan2(r_ankle.y - r_mid.y, r_ankle.x - r_mid.x)
    return math.degrees(turn), math.degrees(turn_shin - turn)


def place_hoof(kind, side, y, dy):
    """(upper, lower, dx) that put the flat hoof on the ground at y with the top of the leg slid dy: the leg's two angles, and how far its top gives sideways
    so that the hoof stays put under the swaying body."""
    aim, dx = Vector((y, 0.0)), 0.0
    for _ in range(16):                                          # the body is turned a little: aim off by what the hoof misses, on the same side of the leg
        set_slide(kind, side, dy, dx)
        bpy.context.view_layer.update()
        u, l = _bend_leg(kind, side, aim)
        miss = _hoof_miss(kind, side, u, l, y)
        if miss.length < 5e-5:
            return u, l, dx
        dx -= miss.x / SCALE
        aim -= Vector((miss.y, miss.z))
    raise RuntimeError(f"even walk: the {kind.lower()} {side} hoof cannot reach its place at y {y:+.3f} m (misses it by {miss.length * 100:.1f} cm)")


def hoof_y(kind, x):
    """Where the hoof is a fraction x of the way through the stance."""
    return REST_LEG[kind][3].x + STRIDE_LENGTH * (x - 0.5)


hips_rest = pb["Hips"].bone.matrix_local.to_3x3().inverted()
SLIDE = {k: CFG["slide"] * LEG_LENGTH for k in ("Front", "Hind")}   # how far (m) the top of a leg moves along the body, forward and back: the shoulder blade and the hip
upper_rest = {n: pb[n].bone.matrix_local.to_3x3().inverted() for n in pb.keys() if "Upper" in n}


def set_slide(kind, side, dy, dx=0.0):
    """Move the top of the leg along the body by dy metres (+Y is towards the tail), and sideways by dx."""
    name = f"{kind}Upper_{side}"
    pb[name].location = upper_rest[name] @ Vector((dx, dy, 0))


def stance_direction(kind):
    """+1 if the planted hoof moves towards +Y as the upper leg swings from -A to +A (it should: the body walks towards -Y), else -1."""
    solve_lower(kind, "L", -10.0)
    y0 = foot_tip(f"{kind}Foot_L").y
    solve_lower(kind, "L", 10.0)
    return 1.0 if foot_tip(f"{kind}Foot_L").y > y0 else -1.0


def bump(t, centre, width):
    """A smooth pulse of height 1 at `centre` (cycle time) that wraps around the stride."""
    d = (t - centre + 0.5) % 1.0 - 0.5
    return math.exp(-(d * d) / (2 * width * width))


def set_body(t):
    """Everything except the legs, for cycle time t in [0, 1): body bob, sway, head nod, tail and ears."""
    w = 2 * math.pi * t
    if GAIT == "walk":
        pb["Hips"].location = hips_rest @ Vector((0, 0, -BODY_DROP + 0.013 * LEG_LENGTH * math.cos(2 * w)))
        set_rot("Hips", z=-2.0 * math.sin(w), y=1.2 * math.sin(w))
        set_rot("Spine", z=2.5 * math.sin(w), y=-1.0 * math.sin(w))
        set_rot("Chest", z=1.5 * math.sin(w - 0.4))
        set_rot("Neck1", x=2.0 * math.sin(w - 0.8))
        set_rot("Neck2", x=2.5 * math.sin(w - 1.4), z=1.5 * math.sin(w))
        set_rot("Head", x=-3.0 * math.sin(w - 1.4))
        set_rot("Ear_L", z=4.0 * math.sin(2 * w + 0.5))
        set_rot("Ear_R", z=-4.0 * math.sin(2 * w + 2.1))
        cat = globals().get("TAIL_MOTION") == "cat"                # a cat's tail trails the hips in a wave that grows towards the tip
        set_rot("Tail1", z=TAIL_SWING * 10.0 * math.sin(w - 1.0), x=(3.0 if cat else 2.0) * math.sin(2 * w) + TAIL_LIFT)
        set_rot("Tail2", z=TAIL_SWING * (16.0 if cat else 13.0) * math.sin(w - 1.8), x=4.0 * math.sin(2 * w - 0.8) if cat else 0.0)
        set_rot("Tail3", z=TAIL_SWING * (22.0 if cat else 15.0) * math.sin(w - 2.6), x=7.0 * math.sin(2 * w - 1.6) if cat else 0.0)
    elif GAIT == "trot":
        # highest in the brief flights (t = 0.48, 0.98), lowest in mid stance; the diagonal pairs make the hips and shoulders roll against each other
        bob = 0.5 * math.cos(2 * w - 2 * math.pi * 0.98)
        pb["Hips"].location = hips_rest @ Vector((0, 0, -BODY_DROP + 0.034 * LEG_LENGTH * (bob - 0.5)))
        set_rot("Hips", z=-2.5 * math.sin(w), y=2.0 * math.sin(w), x=-1.5 * math.cos(2 * w))
        set_rot("Spine", z=3.0 * math.sin(w), y=-1.5 * math.sin(w), x=1.0 * math.cos(2 * w))
        set_rot("Chest", z=2.0 * math.sin(w - 0.4), x=-1.0 * math.cos(2 * w))
        set_rot("Neck1", x=3.0 * math.cos(2 * w - 0.8))
        set_rot("Neck2", x=3.5 * math.cos(2 * w - 1.4), z=1.5 * math.sin(w))
        set_rot("Head", x=-4.5 * math.cos(2 * w - 1.4))
        set_rot("Ear_L", z=6.0 * math.sin(2 * w + 0.5), x=5.0 * math.cos(2 * w))
        set_rot("Ear_R", z=-6.0 * math.sin(2 * w + 2.1), x=5.0 * math.cos(2 * w))
        set_rot("Tail1", z=TAIL_SWING * 8.0 * math.sin(w - 1.0), x=-10.0 + 2.0 * math.sin(2 * w) + TAIL_LIFT)
        set_rot("Tail2", z=TAIL_SWING * 10.0 * math.sin(w - 1.8), x=-4.0)
        set_rot("Tail3", z=TAIL_SWING * 12.0 * math.sin(w - 2.6), x=-3.0)
    else:
        # gathered (back arched, legs under the body) in the long flight, t = 0.68-1.0, stretched (back hollow, reaching) in the short one, t = 0.30-0.40.
        # The back only bends while no foot is under load, so the planted hooves keep their line.
        gather = bump(t, 0.84, 0.09) - 0.55 * bump(t, 0.35, 0.04)
        bob = bump(t, 0.84, 0.12) + 0.8 * bump(t, 0.35, 0.06)
        pb["Hips"].location = hips_rest @ Vector((0, 0, -BODY_DROP + 0.06 * LEG_LENGTH * (bob - 0.2)))
        set_rot("Hips", x=RUN_SPINE["Hips"] * gather, z=-1.0 * math.sin(w))
        set_rot("Spine", x=RUN_SPINE["Spine"] * gather, z=1.5 * math.sin(w))
        set_rot("Chest", x=RUN_SPINE["Chest"] * gather, z=1.0 * math.sin(w - 0.4))
        set_rot("Neck1", x=-6.0 * gather + 2.0 * math.cos(w))
        set_rot("Neck2", x=-5.0 * gather)
        set_rot("Head", x=4.0 * gather)
        set_rot("Ear_L", z=10.0 * math.sin(w + 0.5), x=-14.0)
        set_rot("Ear_R", z=-10.0 * math.sin(w + 2.1), x=-14.0)
        set_rot("Tail1", z=TAIL_SWING * 6.0 * math.sin(w - 1.0), x=-14.0 + 6.0 * gather + TAIL_LIFT)
        set_rot("Tail2", z=TAIL_SWING * 8.0 * math.sin(w - 1.8), x=-8.0)
        set_rot("Tail3", z=TAIL_SWING * 10.0 * math.sin(w - 2.6), x=-6.0)


# A placed paw's swing (swing_leg): how far the wrist (hind: the stifle) folds at its most, degrees, and how far the paw clears the floor, m.
FOLD = dict(zip(("Front", "Hind"), {"walk": (65.0, 30.0), "trot": (72.0, 28.0), "run": (78.0, 40.0)}[GAIT]))
_CANNON = rig.data.bones["FrontLower_L"].length / rig.data.bones["FrontUpper_L"].length
FOLD["Front"] *= min(1.0, 0.3 / _CANNON)                         # a long bone below the wrist (a sheep's cannon) lifts the hoof far with a small fold
LIFT = {kind: share * (rig.matrix_world @ rig.data.bones["FrontUpper_L"].head_local).z for kind, share in (("Front", 0.075), ("Hind", 0.042))}


RUN_SPINE = globals().get("RUN_SPINE", {"Hips": -4.0, "Spine": 8.0, "Chest": 3.0})      # degrees of pitch at the gathered moment (the back arching; the stretch is the opposite)


CURL = 0.0 if rig.get("flat_paw") else 0.45                     # a long flat paw stays level in the swing: curled, its toes go into the floor


def leg_angles(kind, side, p):
    """(upper, lower, foot, slide, sideways) for one leg at gait phase p in [0, 1); p = 0 is hoof strike. Angles in degrees, slides in metres."""
    A = SWING_ANGLE[kind]
    stance = STANCE[kind]
    d = leg_angles.direction[kind] * SLIDE[kind]
    if EVEN and p < stance:
        x = p / stance
        dy = SLIDE[kind] * (2 * x - 1)
        u, l, dx = place_hoof(kind, side, hoof_y(kind, x), dy)
        return u, l, -(u + l), dy, dx
    if p < stance:
        x = p / stance
        dy = d * (2 * x - 1)
        set_slide(kind, side, dy)
        u = stance_upper(kind, side, x, dy)
        l = solve_lower(kind, side, u)
        return u, l, -(u + l), dy, 0.0
    s = (p - stance) / (1 - stance)
    u_start, u_end = leg_angles.swing.get((kind, side), (A, -A))
    dx_start, dx_end = leg_angles.sideways.get((kind, side), (0.0, 0.0))
    l_start = leg_angles._ends[(kind, side)][1]            # lower angle at lift-off
    l_end = leg_angles._ends[(kind, side)][0]              # lower angle at the next strike
    u = u_start + (u_end - u_start) * smooth(s)
    l = l_start + (l_end - l_start) * smooth(s) + FLEX_SIGN[kind] * FLEX[kind] * math.sin(math.pi * s) ** 1.2
    c = 1.0 - CURL * math.sin(math.pi * s)                  # let the hoof curl a little while it is lifted
    dy = d * (1 - 2 * smooth(s))                            # the top of the leg comes forward again
    return u, l, -(u + l) * c, dy, dx_start + (dx_end - dx_start) * smooth(s)


leg_angles.direction = {}
leg_angles.swing = {}                                            # the even walk's upper angles at lift-off and at the next strike
leg_angles.sideways = {}                                         # and how far the top of the leg has given sideways at both


def stance_upper(kind, side, x, dy=0.0):
    """Upper-leg angle a fraction x of the way through the stance: linear in the angle for the walk, bent so the hoof moves evenly for the others."""
    A = SWING_ANGLE[kind]
    if not CFG["linear_stance"] or kind not in stance_upper.table:
        return -A + 2 * A * x
    ys, us = stance_upper.table[kind]                       # hoof y at upper-leg angles us (from -A to A), the top of the leg at rest
    d = leg_angles.direction[kind] * SLIDE[kind]
    y = (ys[0] - d) + ((ys[-1] + d) - (ys[0] - d)) * x - dy        # where the hoof should be, less where the top of the leg already is
    for i in range(len(ys) - 1):
        if (ys[i] - y) * (ys[i + 1] - y) <= 0 and ys[i] != ys[i + 1]:
            return us[i] + (us[i + 1] - us[i]) * (y - ys[i]) / (ys[i + 1] - ys[i])
    return -A + 2 * A * x


stance_upper.table = {}


def stance_travel(kind, swing_deg):
    """How far the planted hoof moves along Y between hoof strike and lift-off for a swing of +-swing_deg degrees."""
    o = OFFSET[f"{kind}Upper_L"]
    ft = f"{kind}Foot_L"
    d = leg_angles.direction[kind] * SLIDE[kind]
    set_body(o % 1.0)
    set_slide(kind, "L", -d)
    solve_lower(kind, "L", -swing_deg)
    y_strike = foot_tip(ft).y
    set_body((o + STANCE[kind]) % 1.0)
    set_slide(kind, "L", d)
    solve_lower(kind, "L", swing_deg)
    y_lift = foot_tip(ft).y
    set_slide(kind, "L", 0.0)
    return abs(y_lift - y_strike)


# The legs are different lengths, so pick each pair's swing angle so every planted hoof moves the same
# distance per stride (= the body's speed), otherwise the hooves slide on the ground. Each leg can only reach so
# far before the contact solver runs out of leg (travel jumps), so find that limit first and cap the stride to it.
reach = {}
for kind in ("Front", "Hind"):
    leg_angles.direction[kind] = stance_direction(kind)
for kind in ("Front", "Hind"):
    prev = stance_travel(kind, 2.0)
    best = (2.0, prev)
    for A in range(4, 40, 2):
        t = stance_travel(kind, float(A))
        if t - prev > 0.12 * LEG_LENGTH or t < prev - 1e-6:        # a jump or a reversal: the solver lost the ground
            break
        best, prev = (float(A), t), t
    reach[kind] = best
max_travel = 0.97 * min(t for _, t in reach.values())

if GAIT == "walk" and math.isclose(CFG["slide"], 0.0, abs_tol=1e-9):
    STRIDE_FRAMES = STRIDE_FRAMES or round(FINER * max(round(FPS / FINER * 2 / 3), round(FPS / FINER * 1.5 * (LEG_LENGTH / 0.92) ** 0.5)) * STRIDE_SHARE)   # small animals step faster
    if STRIDE_LENGTH is None:
        STRIDE_LENGTH = round(0.57 * LEG_LENGTH * STRIDE_SHARE, 3)         # 0.52 m for the cow (leg 0.92 m)
else:
    # the stride is as long as the legs reach, the speed is the target unless the cadence would pass what a body of this size can do
    if STRIDE_LENGTH is None:
        STRIDE_LENGTH = round(max_travel, 3)
    STRIDE_LENGTH = min(STRIDE_LENGTH, max_travel)
    STRIDE_LENGTH *= STRIDE_SHARE                            # shorter, quicker steps where a long one would take a hind paw through a front one
    mean_stance = (STANCE["Front"] + STANCE["Hind"]) / 2
    # the speeds are for the collie (legs 0.28 m); a smaller or larger dog goes slower or faster by the square root of its leg (Froude)
    speed = TARGET_SPEED or {"walk": 1.1, "trot": 3.0, "run": 7.0}[GAIT] * (LEG_LENGTH / 0.28) ** 0.5
    cadence = speed * mean_stance / STRIDE_LENGTH           # strides per second for the planted hoof to cover STRIDE_LENGTH while the body goes at `speed`
    cadence_limit = CFG["max_cadence"] / STRIDE_SHARE * (0.28 / max(LEG_LENGTH, 0.1)) ** 0.5   # smaller legs can turn over faster (Froude: cadence ~ leg ** -0.5; the collie's leg is 0.28 m)
    if cadence > cadence_limit:
        print(f"{GAIT}: {speed:.2f} m/s would need {cadence:.2f} strides/s (limit {cadence_limit:.2f}): slowed to fit the legs")
        cadence = cadence_limit
    STRIDE_FRAMES = STRIDE_FRAMES or max(8, round(FPS / cadence))
    # with the frame count rounded, shorten the stride so the planted hoof's speed is exactly the target (or as close as the cap allows)
    STRIDE_LENGTH = min(STRIDE_LENGTH, speed * mean_stance * STRIDE_FRAMES / FPS)

if EVEN:
    STRIDE_LENGTH *= SCALE                                       # the hooves are placed in the world
    max_travel = STRIDE_LENGTH                                   # the body sinks as far as this stride needs
    for kind in ("Front", "Hind"):
        SLIDE[kind] = SHOULDER * STRIDE_LENGTH / 2 / SCALE
        leg_angles.direction[kind] = 1.0
    BODY_DROP = even_drop((1 - SHOULDER) * STRIDE_LENGTH / 2) / SCALE + 0.013 * LEG_LENGTH    # and stays that low at the top of its bob
    print(f"even walk: the body sits {BODY_DROP * 100:.1f} cm low")
stride = min(STRIDE_LENGTH, max_travel)
if stride < STRIDE_LENGTH:
    print(f"stride capped to {stride:.3f} m by leg reach {reach}")
STRIDE_LENGTH = stride
for kind in () if EVEN else ("Front", "Hind"):
    t0 = stance_travel(kind, 0.0)
    if t0 > STRIDE_LENGTH:                                   # the slide alone already goes further than the stride: shorten it
        SLIDE[kind] *= STRIDE_LENGTH / t0 * 0.98
        t0 = stance_travel(kind, 0.0)
    lo, hi = 0.0, reach[kind][0]
    for _ in range(14):
        mid = (lo + hi) / 2
        if stance_travel(kind, mid) < STRIDE_LENGTH:
            lo = mid
        else:
            hi = mid
    SWING_ANGLE[kind] = (lo + hi) / 2
print("swing angles (deg):", {k: round(v, 1) for k, v in SWING_ANGLE.items()},
      "stance travel:", {k: round(stance_travel(k, SWING_ANGLE[k]), 3) for k in SWING_ANGLE})

if CFG["linear_stance"]:
    # tabulate the hoof's y against the upper-leg angle through the stance (the body at the middle of its bob), to bend the angle so y is linear in time
    for kind in ("Front", "Hind"):
        o = OFFSET[f"{kind}Upper_L"]
        A = SWING_ANGLE[kind]
        set_body((o + STANCE[kind] / 2) % 1.0)
        ys, us = [], []
        set_slide(kind, "L", 0.0)
        for i in range(25):
            u = -A + 2 * A * i / 24
            solve_lower(kind, "L", u)
            ys.append(foot_tip(f"{kind}Foot_L").y)
            us.append(u)
        if all(ys[i + 1] > ys[i] for i in range(24)) or all(ys[i + 1] < ys[i] for i in range(24)):
            stance_upper.table[kind] = (ys, us)
        else:
            print(f"{kind}: hoof y is not monotonic in the leg angle: linear angle used")

leg_angles._ends = {}
for kind in ("Front", "Hind"):
    for side in ("L", "R"):
        A = SWING_ANGLE[kind]
        o = OFFSET[f"{kind}Upper_{side}"]
        set_body(o % 1.0)
        strike = solve_lower(kind, side, -A)
        set_body((o + STANCE[kind]) % 1.0)
        liftoff = solve_lower(kind, side, A)
        if EVEN:
            set_body(o % 1.0)
            u_strike, strike, dx_strike = place_hoof(kind, side, hoof_y(kind, 0.0), -SLIDE[kind])
            set_body((o + STANCE[kind]) % 1.0)
            u_lift, liftoff, dx_lift = place_hoof(kind, side, hoof_y(kind, 1.0), SLIDE[kind])
            leg_angles.swing[(kind, side)] = (u_lift, u_strike)
            leg_angles.sideways[(kind, side)] = (dx_lift, dx_strike)
        leg_angles._ends[(kind, side)] = (strike, liftoff)
        set_rot(f"{kind}Upper_{side}", x=0)
        set_rot(f"{kind}Lower_{side}", x=0)
        set_rot(f"{kind}Foot_{side}", x=0)

# --- Placed paws (rig["paw_limit"]) ------------------------------------------------------------------------------
# A planted leg swings as above, but the top of each turns about an axis square to the body: it splays outwards, so its own X axis leans and carries the paw sideways. Then each planted paw is turned flat to the floor and the top of its leg is moved by what the paw misses its place by: a straight line
# back along the floor at the clip's speed, level with where it stands at rest. In the swing the leg passes from its pose at lift-off to the one at the next strike (swing_leg).
LEGS = [(kind, side) for kind in ("Front", "Hind") for side in ("L", "R")]


def paw_points(kind, side):
    """A paw at rest, in the armature's space: all the vertices that follow its foot bone, and the lowest of them (the sole)."""
    name = f"{kind}Foot_{side}"
    found = []
    for o in rig.children:
        group = o.vertex_groups.get(name) if o.type == "MESH" else None
        if group is None:
            continue
        to_rig = rig.matrix_world.inverted() @ o.matrix_world
        found += [to_rig @ v.co for v in o.data.vertices if any(g.group == group.index and g.weight > 0.5 for g in v.groups)]
    low = min(p.z for p in found)
    return found, [p for p in found if p.z < low + 0.006 / SCALE]


def lowest_paw(kind, side, points=None):
    name = f"{kind}Foot_{side}"
    m = rig.matrix_world @ pb[name].matrix @ pb[name].bone.matrix_local.inverted()
    return min((m @ p).z for p in (points or SOLE[(kind, side)]))


def shift_top(kind, side, delta):
    """Move the top of a leg by delta metres in the world."""
    bone = pb[f"{kind}Upper_{side}"]
    turn = (bone.parent.matrix @ bone.parent.bone.matrix_local.inverted() @ bone.bone.matrix_local).to_3x3()
    bone.location = bone.location + turn.inverted() @ (rig.matrix_world.to_3x3().inverted() @ delta)
    bpy.context.view_layer.update()


def swung(kind, side, p):
    """Pose one leg as the gait swings it at phase p."""
    set_rot(f"{kind}Upper_{side}", y=0.0, z=0.0)
    u, l, f, dy, dx = leg_angles(kind, side, p)
    set_slide(kind, side, dy, dx)
    set_rot(f"{kind}Upper_{side}", x=u)
    set_rot(f"{kind}Lower_{side}", x=l)
    set_rot(f"{kind}Foot_{side}", x=f, y=0.0, z=0.0)
    bpy.context.view_layer.update()
    return l


def square_up(kind, side):
    """Turn the top of a leg by the same angle about the axis across it that is as near the world's X as one can be."""
    top = pb[f"{kind}Upper_{side}"]
    along = (top.bone.tail_local - top.bone.head_local).normalized()
    across = (Vector((1, 0, 0)) - along * along.x).normalized()
    top.rotation_euler = Quaternion(top.bone.matrix_local.to_3x3().inverted() @ across, top.rotation_euler.x).to_euler("XYZ")
    bpy.context.view_layer.update()


def plant(kind, side, x):
    """Turn the paw flat and move it to its place a fraction x of the way through the stance; returns how the top of the leg moved."""
    foot = pb[f"{kind}Foot_{side}"]
    before = foot.rotation_euler.copy()
    flat = Matrix.Translation(foot.head) @ foot.bone.matrix_local.to_3x3().to_4x4()
    basis = rig.convert_space(pose_bone=foot, matrix=flat, from_space="POSE", to_space="LOCAL")
    foot.rotation_euler = basis.to_euler("XYZ", before)
    bpy.context.view_layer.update()
    centre, speed = PLACE[(kind, side)]
    target = Vector((REST_X[(kind, side)], centre + speed * (x - 0.5) * STANCE[kind] * STRIDE_SECONDS, REST_Z[(kind, side)]))
    move = target - foot_tip(f"{kind}Foot_{side}")
    shift_top(kind, side, move)
    return move


def leg_key(kind, side):
    """The pose of one leg: its three bones' angles and where its top is."""
    bones = [pb[f"{kind}{part}_{side}"] for part in ("Upper", "Lower", "Foot")]
    return [Vector(b.rotation_euler) for b in bones] + [bones[0].location.copy()]


def swing_leg(kind, side, s):
    """A leg in the air, a fraction s of the way from lift-off to the next strike. It passes from the one planted pose to the other; on the way the wrist (hind:
    the stifle) folds, so that the paw trails with its pads facing back, and the top of the leg rises until the whole paw is LIFT clear of the floor."""
    off, on = ENDS[(kind, side)]
    e = smooth(s)
    for part, i in (("Upper", 0), ("Lower", 1), ("Foot", 2)):
        pb[f"{kind}{part}_{side}"].rotation_euler = off[i].lerp(on[i], e)
    pb[f"{kind}Upper_{side}"].location = off[3].lerp(on[3], e)
    fold = math.sin(math.pi * s ** 0.8)                          # quickest to fold after the push off, open again as it lands
    pb[f"{kind}Lower_{side}"].rotation_euler.x += FLEX_SIGN[kind] * rad(FOLD[kind]) * fold
    bpy.context.view_layer.update()
    short = REST_LOW[(kind, side)] + LIFT[kind] * math.sin(math.pi * s) - lowest_paw(kind, side, PAW[(kind, side)])
    if short > 0:
        shift_top(kind, side, Vector((0, 0, short)))
    return math.degrees(pb[f"{kind}Lower_{side}"].rotation_euler.x)


def pose_leg(kind, side, t):
    """One leg at cycle time t, the body already set; returns the lower leg's angle."""
    p = (t - OFFSET[f"{kind}Upper_{side}"]) % 1.0
    if PAW_LIMIT and p >= STANCE[kind] - 1e-6:
        return swing_leg(kind, side, max(0.0, (p - STANCE[kind]) / (1 - STANCE[kind])))
    lower = swung(kind, side, p)
    if PAW_LIMIT:
        square_up(kind, side)
        move = plant(kind, side, p / STANCE[kind])
        top_moved[(kind, side)] = max(top_moved.get((kind, side), 0.0), move.length)
    return lower


STRIDE_SECONDS = STRIDE_FRAMES / FPS
PLACE, ENDS, SOLE, PAW, REST_Z, REST_LOW, top_moved = {}, {}, {}, {}, {}, {}, {}
if PAW_LIMIT:
    quadruped_rig.rest_pose(rig)
    bpy.context.view_layer.update()
    for kind, side in LEGS:
        PAW[(kind, side)], SOLE[(kind, side)] = paw_points(kind, side)
        REST_Z[(kind, side)] = foot_tip(f"{kind}Foot_{side}").z
        REST_LOW[(kind, side)] = lowest_paw(kind, side)
    lines = {}
    for kind, side in LEGS:                                      # the swung gait's own line for each paw: where it stands, and how fast it goes back
        times, ys = [], []
        for i in range(STRIDE_FRAMES):
            t = i / STRIDE_FRAMES
            p = (t - OFFSET[f"{kind}Upper_{side}"]) % 1.0
            if p < STANCE[kind] - 1e-6:
                set_body(t)
                swung(kind, side, p)
                times.append(p * STRIDE_SECONDS)
                ys.append(foot_tip(f"{kind}Foot_{side}").y)
        mt, my = sum(times) / len(times), sum(ys) / len(ys)
        slope = sum((a - mt) * (b - my) for a, b in zip(times, ys)) / sum((a - mt) ** 2 for a in times)
        lines[(kind, side)] = (my + slope * (STANCE[kind] * STRIDE_SECONDS / 2 - mt), slope)
    speed = sum(v[1] for v in lines.values()) / len(lines)       # one speed for all four: the body's
    for kind in ("Front", "Hind"):
        centre = (lines[(kind, "L")][0] + lines[(kind, "R")][0]) / 2
        PLACE[(kind, "L")] = PLACE[(kind, "R")] = (centre, speed)
    for kind, side in LEGS:
        ends = []
        for p, x in ((STANCE[kind], 1.0), (0.0, 0.0)):
            set_body((OFFSET[f"{kind}Upper_{side}"] + p) % 1.0)
            swung(kind, side, p)
            square_up(kind, side)
            plant(kind, side, x)
            ends.append(leg_key(kind, side))
        ENDS[(kind, side)] = ends

# --- Keyframe the whole cycle -------------------------------------------------------------------------------
# Only this clip's action is replaced: the Blender file is shared with other work, so no other action is touched.
for stale in [a for a in bpy.data.actions if a.name == ACTION or a.name.startswith(ACTION + ".")]:
    bpy.data.actions.remove(stale)
rig.animation_data_create()
action = bpy.data.actions.new(ACTION)
rig.animation_data.action = action
bpy.context.scene.render.fps = FPS
bpy.context.scene.frame_start = 1
bpy.context.scene.frame_end = STRIDE_FRAMES + 1

KEYED = ["Hips", "Spine", "Chest", "Neck1", "Neck2", "Head", "Ear_L", "Ear_R", "Tail1", "Tail2", "Tail3"] + \
        [f"{k}{p}_{s}" for k in ("Front", "Hind") for p in ("Upper", "Lower", "Foot") for s in ("L", "R")]
knee_log = {f"{k}Lower_{s}": [] for k in ("Front", "Hind") for s in ("L", "R")}      # the lower legs' angles, to find a knee that snaps
foot_log = {n: [] for n in ("FrontFoot_L", "FrontFoot_R", "HindFoot_L", "HindFoot_R")}
paw_log = {n: [] for n in foot_log}                             # a placed paw's x, and the lowest point of its sole
for frame in range(1, STRIDE_FRAMES + 2):
    t = ((frame - 1) % STRIDE_FRAMES) / STRIDE_FRAMES
    set_body(t)
    for kind, side in LEGS:
        knee_log[f"{kind}Lower_{side}"].append(pose_leg(kind, side, t))
    bpy.context.view_layer.update()
    for n in foot_log:
        tip = foot_tip(n)
        foot_log[n].append((tip.y, tip.z))
        if PAW_LIMIT:
            paw_log[n].append((tip.x, lowest_paw(*n.split("Foot_"))))
    for name in KEYED:
        b = pb[name]
        if name == "Hips" or ((SLIDE["Front"] > 0 or PAW_LIMIT) and "Upper" in name):
            b.keyframe_insert("location", frame=frame)
        b.keyframe_insert("rotation_euler", frame=frame)

# --- Report: ground contact and ground speed ---------------------------------------------------------------
print("hoof clearance (m) per foot: min z, max z during swing")
for n, pts in foot_log.items():
    zs = [z for _, z in pts]
    print(f"  {n}: min {min(zs):+.3f}  max {max(zs):.3f}")
stride_seconds = STRIDE_FRAMES / FPS
slide = {}
for n, pts in foot_log.items():                              # planted-hoof travel per stance = ground speed check
    kind = n.replace("Foot_L", "").replace("Foot_R", "")
    o = OFFSET[n.replace("Foot", "Upper")]
    stance = sorted(((((i / STRIDE_FRAMES) - o) % 1.0, i, y, z) for i, (y, z) in enumerate(pts[:-1]) if ((i / STRIDE_FRAMES) - o) % 1.0 < STANCE[kind]))
    travel = abs(stance[0][2] - stance[-1][2])
    print(f"  {n}: planted hoof moves {travel:.3f} m per stance = {travel / (STANCE[kind] * stride_seconds):.2f} m/s")
    # foot slide: the world position of the planted hoof if the body moves at the clip's ground speed (a line fitted to the hoof's y in the stance);
    # its drift from the straight line, and its height above the ground, in centimetres
    n_s = len(stance)
    xs = [ph * stride_seconds for ph, _, _, _ in stance]
    ys = [y for _, _, y, _ in stance]
    mx, my = sum(xs) / n_s, sum(ys) / n_s
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / max(1e-9, sum((x - mx) ** 2 for x in xs))
    height = max(abs(z) for _, _, _, z in stance) * 100.0
    slide[n] = [abs(slope), 0.0, height, xs, ys]
speed_measured = sum(v[0] for v in slide.values()) / 4          # the clip's ground speed: what the body moves at
for n, v in slide.items():                                       # a hoof is planted if it moves back at exactly that speed; its drift from such a line
    direction = 1.0 if sum(y1 - y0 for y0, y1 in zip(v[4][:-1], v[4][1:])) > 0 else -1.0
    dev = [y - direction * speed_measured * x for x, y in zip(v[3], v[4])]
    v[1] = (max(dev) - min(dev)) / 2 * 100.0
worst_drift = max(v[1] for v in slide.values())
worst_height = max(v[2] for v in slide.values())
if PAW_LIMIT:
    worst_side, worst_along, worst_low = 0.0, 0.0, 0.0
    for kind, side in LEGS:
        n = f"{kind}Foot_{side}"
        down = []
        for i in range(STRIDE_FRAMES):
            p = (i / STRIDE_FRAMES - OFFSET[f"{kind}Upper_{side}"]) % 1.0
            if p < STANCE[kind] - 1e-6:
                down.append((paw_log[n][i][0], foot_log[n][i][0] - PLACE[(kind, side)][1] * p * STRIDE_SECONDS))
        for k, column in enumerate(zip(*down)):
            spread = max(column) - min(column)
            worst_side, worst_along = (max(worst_side, spread), worst_along) if k == 0 else (worst_side, max(worst_along, spread))
        worst_low = max(worst_low, max(REST_LOW[(kind, side)] - low for _, low in paw_log[n]))
    print(f"{GAIT}: placed paws drift {worst_side * 100:.2f} cm sideways, {worst_along * 100:.2f} cm along, sink {worst_low * 100:.2f} cm;"
          f" the tops of the legs give up to {max(top_moved.values()) * 100:.1f} cm")
    if max(worst_side, worst_along, worst_low) > PAW_LIMIT:
        raise RuntimeError(f"{GAIT}: a planted paw drifts {worst_side * 100:.2f} cm sideways, {worst_along * 100:.2f} cm along or sinks {worst_low * 100:.2f} cm"
                           f" (limit {PAW_LIMIT * 100:.1f} cm)")


def joint_side(kind):
    """joint_offset over the clip: (least, most). A joint that crosses the line mid-clip, or stays on the other side of it from the rest pose, bends the wrong
    way (issue #125); the clip then fails with a RuntimeError and leaves the rig as it is (tools/build_site_assets.py's SceneGuard restores the scene's settings)."""
    seen = []
    for frame in range(bpy.context.scene.frame_start, bpy.context.scene.frame_end + 1):
        bpy.context.scene.frame_set(frame)
        seen.append(joint_offset(kind))
    return min(seen), max(seen)


if EVEN:
    snap = max(abs(b - a) for angles in knee_log.values() for a, b in zip(angles, angles[1:])) * FPS
    print(f"even walk: a knee turns at most {snap:.0f} degrees a second")
    if snap > 900.0:                                             # the goat, the quickest of the four, reaches about 320; the pig whose knee flipped, 1,140
        raise RuntimeError(f"even walk: a knee snaps: {snap:.0f} degrees a second")
    if max(worst_drift, worst_height) > 0.1:
        raise RuntimeError(f"even walk: a planted hoof slides {worst_drift:.2f} cm or stands {worst_height:.2f} cm off the ground")
for kind in ("Front", "Hind"):
    lo_side, hi_side = joint_side(kind)
    # a straight leg stands a little either side of the line (a front leg locks a little past straight under load); the offsets are in world units, so is this
    tolerance = (0.10 if kind == "Front" else 0.05) * LEG_LENGTH * rig.matrix_world.to_scale().x
    rest_side = REST_SIDE[kind]
    if lo_side < -tolerance < tolerance < hi_side:
        raise RuntimeError(f"{GAIT}: the {kind.lower()} leg's middle joint crosses its top-to-ankle line ({lo_side:+.3f} to {hi_side:+.3f} m): it bends the wrong way")
    if abs(rest_side) > tolerance and rest_side * (lo_side + hi_side) < 0:
        raise RuntimeError(f"{GAIT}: the {kind.lower()} leg's middle joint is on the other side of its line from the rest pose ({rest_side:+.3f} m at rest)")
    print(f"{GAIT}: {kind.lower()} leg's middle joint {'in front of' if lo_side + hi_side > 0 else 'behind'} the line throughout ({lo_side:+.3f} to {hi_side:+.3f} m)")
print(f"{GAIT}: ground speed {speed_measured:.2f} m/s (feet {', '.join(f'{k.replace("Foot_", "")} {v[0]:.2f}' for k, v in slide.items())}); {STRIDE_FRAMES} frames at {FPS} fps"
      f" = {1 / stride_seconds:.2f} strides/s")
print(f"{GAIT}: foot slide: planted hoof drifts at most {worst_drift:.1f} cm from its line, {worst_height:.1f} cm off the ground"
      f" (leg {LEG_LENGTH * 100:.0f} cm; stride {STRIDE_LENGTH * 100:.0f} cm)")
if REPORT is not None:
    REPORT[ANIM_PREFIX + "@" + GAIT] = {"speed": round(speed_measured, 3), "drift_cm": round(worst_drift, 2), "height_cm": round(worst_height, 2),
                                           "frames": STRIDE_FRAMES, "fps": FPS, "stride_m": round(STRIDE_LENGTH, 3), "leg_m": round(LEG_LENGTH, 3)}

bpy.context.scene.frame_set(1)
if EXPORT:
    bpy.ops.object.mode_set(mode="OBJECT")
    out = common.export_anim_fbx(rig, f"Assets/Art/Global/Animals/Anims/{ANIM_PREFIX}@{GAIT.capitalize()}.fbx", only_active=True)
    print("exported", out)

if not KEEP:
    # leave the shared file as found: the rig back at rest, no leftover action on it, the scene settings and the selected object as they were
    quadruped_rig.rest_pose(rig)
    bpy.ops.object.mode_set(mode="OBJECT")
    rig.animation_data.action = None
    bpy.data.actions.remove(action)
    bpy.context.scene.render.fps, bpy.context.scene.frame_start, bpy.context.scene.frame_end = saved_scene[:3]
    bpy.context.scene.frame_set(saved_scene[3])
    if saved_active is not None:
        bpy.context.view_layer.objects.active = saved_active
