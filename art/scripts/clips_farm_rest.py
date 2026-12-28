"""The farm animals' resting clips (tools/build_site_assets.py adds them after their own clips): LieDown (once, from the standing Idle pose to the
sleeping one), Sleep (a loop, on the breastbone, rolled onto one hip) and GetUp (once, back to Idle), for the cow, horse, goat, sheep and pig.

How the bodies move is worked out in farm_rest_moves.py from the plans in farm_rest_plans.py, without Blender; here the hind legs get the bone they need to
fold, and the poses are put on the rig, with the eyelids and the breathing.
"""

import functools
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import clip_gallop as gallop
import clip_kit as kit
import clips_wild
import farm_body
import farm_rest_moves as moves
import pet_lids
from farm_rest_plans import PLANS

RATE = 60
ASLEEP = 7.0                            # seconds of Sleep
BREATHS = 2
SHUTS, OPENS = (0.71, 0.98), (0.0, 0.14)                # shares of LieDown in which the eyes shut, and of GetUp in which they open
# Shares shut between which a lid goes from one key to the next: as it leaves the horse's, the goat's or the pig's head there, a piece of it stands by itself.
LEAPS = {"horse": (0.13, 0.30), "goat": (0.16, 0.35), "pig": (0.18, 0.33)}


# ===== the stifle =================================================================================================
# The rigs these five are built with have two bones from hip to hoof behind the hip (HindUpper to the hock, HindLower to the hoof). A leg cannot fold
# under the belly like that, so a third is added here: HindShin_L/R, from the stifle to the hock, between the two. It is added after the other clips are
# keyed and they do not key it, so they pose every vertex as before.

SHIN = "HindShin_{}"
INFLUENCES = 4                          # the bones a point can follow in a GLB
STIFLE = 0.14                           # how far forward of the hip-to-hock line the stifle stands, as a share of that line
SPLIT = (0.3, 0.35)                     # along hip to hock, where the thigh's weights start going to the shin, and over how much of it


def _split(rig):
    """Cut each HindUpper in two at the stifle: the bone and, by position along the leg, its weights."""
    if SHIN.format("L") in rig.data.bones:
        return
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    bones, ends = rig.data.edit_bones, {}
    for side in "LR":
        hip, hock = bones[f"HindUpper_{side}"].head.copy(), bones[f"HindLower_{side}"].head.copy()
        shin = bones.new(SHIN.format(side))
        shin.head, shin.tail, shin.roll = hip.lerp(hock, 0.5) + Vector((0.0, -STIFLE * (hock - hip).length, 0.0)), hock, 0.0
        shin.parent = bones[f"HindUpper_{side}"]
        bones[f"HindLower_{side}"].parent = shin
        ends[side] = (hip, hock)
    bpy.ops.object.mode_set(mode="OBJECT")
    for obj in rig.children_recursive:
        if obj.type == "MESH":
            for side, (hip, hock) in ends.items():
                _share_weights(obj, rig.matrix_world.inverted() @ obj.matrix_world, side, hip, hock - hip)
    gallop._MEASURED.pop((rig.name, rig.as_pointer()), None)          # measured before the bone was there


def _share_weights(obj, to_rig, side, hip, axis):
    upper = obj.vertex_groups.get(f"HindUpper_{side}")
    if upper is None:
        return
    shin = obj.vertex_groups.new(name=SHIN.format(side))
    for v in obj.data.vertices:
        weight = next((g.weight for g in v.groups if g.group == upper.index), 0.0)
        if weight <= 0.0:
            continue
        along = (to_rig @ v.co - hip).dot(axis) / axis.length_squared
        share = min(1.0, max(0.0, (along - SPLIT[0]) / SPLIT[1]))
        if sum(g.weight > 0.0 for g in v.groups) >= INFLUENCES:
            share = round(share)            # no room for one more bone: the export would drop another, and every clip would move the point
        upper.add([v.index], weight * (1.0 - share), "REPLACE")
        shin.add([v.index], weight * share, "REPLACE")


# ===== the poses on the rig =======================================================================================

def _body(rig):
    """The rig and its skin as farm_body wants them."""
    skin, bones = kit.Skin(rig), rig.data.bones
    held = np.where(skin.index < len(skin.names), skin.index, 0)          # the slots a point does not use point past the last bone
    parents = [skin.names.index(b.parent.name) if b.parent else -1 for b in bones]
    return farm_body.Body(skin.names, parents, [b.head_local for b in bones], skin.co[:, :3], held, skin.weight)


def _standing(rig, body):
    """Idle's first pose."""
    kit.reset(rig)
    for name, (turn, place) in kit.clip_pose(rig, "Idle", 0.0).items():
        rig.pose.bones[name].rotation_quaternion, rig.pose.bones[name].location = turn, place
    kit.update()
    turns = [np.array((pb.matrix @ pb.bone.matrix_local.inverted()).to_3x3().normalized()) for pb in rig.pose.bones]
    return farm_body.Pose(body, np.array(turns), rig.pose.bones["Hips"].head)


def _put(rig, pose):
    """Pose the rig."""
    placed = {}
    for name in pose.body.names:
        matrix = (Matrix(pose.turn(name).tolist()) @ rig.data.bones[name].matrix_local.to_3x3()).to_4x4()
        matrix.translation = pose.at(name)
        placed[name] = matrix
    for pb in rig.pose.bones:
        above = pb.parent
        rest, now = pb.bone.matrix_local, placed[pb.name]
        if above:
            rest, now = above.bone.matrix_local.inverted() @ rest, placed[above.name].inverted() @ now
        pb.matrix_basis = rest.inverted() @ now
    kit.update()


def _lids(rig, shut):
    """Shut both eyelids `shut` of the way."""
    if "eyelid_turn" in rig:
        pet_lids.shut(rig, shut)


def _breathe(rig, rise):
    """The ribs and back rise; the breast, belly, legs and head stay."""
    kit.turn(rig, "Spine", shift=(0.0, 0.0, rise))
    kit.turn(rig, "Chest", shift=(0.0, 0.0, -rise))


def _drawn_out(share, leap):
    """`share` with no value between the two of `leap`: the way before and after them is drawn out to fill the time."""
    low, high = leap
    kept = share * (1.0 - (high - low))
    return kept + (high - low if kept > low else 0.0)


def _down(way, leap, rig, t):
    _put(rig, way.pose(t * way.seconds))
    _lids(rig, _drawn_out(gallop.smooth((t - SHUTS[0]) / (SHUTS[1] - SHUTS[0])), leap))


def _up(way, leap, rig, t):
    _put(rig, way.pose(t * way.seconds))
    _lids(rig, _drawn_out(1.0 - gallop.smooth((t - OPENS[0]) / (OPENS[1] - OPENS[0])), leap))


def _asleep(pose, breath, rig, t):
    _put(rig, pose)
    _lids(rig, 1.0)
    _breathe(rig, breath * (0.5 - 0.5 * math.cos(2 * math.pi * BREATHS * t)))


def add(key, rig):
    """Key a farm animal's resting clips (any other animal is left as it was)."""
    if key not in PLANS:
        return
    _split(rig)
    body = _body(rig)
    stand, sleep = _standing(rig, body), moves.asleep(body, key)
    down, up = (moves.Moves(body, stand, sleep, PLANS[key], way) for way in ("down", "up"))
    leap = LEAPS.get(key, (0.0, 0.0))
    clips_wild.add(key, rig, {key: {
        "LieDown": (functools.partial(_down, down, leap), down.seconds, RATE, False),
        "Sleep": (functools.partial(_asleep, down.pose(down.seconds), PLANS[key]["breath"]), ASLEEP, RATE, True),
        "GetUp": (functools.partial(_up, up, leap), up.seconds, RATE, False),
    }})
