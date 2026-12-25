"""What holds a lying head off its pillow gets out of the way: one bone, HeadTuck (a child of Head), for a wide hat brim or a thick tail of hair.

A brimmed hat tips forward about the brow, over the eyes, as the pillow pushes it; a braid or a ponytail presses in against the neck. Only the people
who need it have the bone. It is still in every clip but the sleep clips (gp_lie.py)."""

import math

import bpy
from mathutils import Matrix, Vector

NAME = "HeadTuck"
PIVOT = 1.56                  # the height the head grows about (fresh_mesh.Skin.grow_head)
BRIM = .235                   # the hat line over that, before growing
PAST = .03                    # metres a brim or a tail may stand further back than the skull and stay as it is
KEEP = .012                   # how far past the skull what has been moved may still stand
MOST = 60                     # degrees a hat tips at the most


def _shares(skin, number):
    """The vertices of one piece that ride on the head: (number, its share)."""
    found = []
    for i, weights in enumerate(skin.weights):
        if skin.layers[i] == number and weights.get("Head", 0.0) > 0:
            found.append((i, weights["Head"] / sum(weights.values())))
    return found


def add(rig, figure, pieces, grow):
    """Hand the vertices that would hold the head up to the bone, and make it. figure: the drawn figure, its head grown; pieces: in drawing order."""
    skin = figure.s
    skull = [v for i, v in enumerate(skin.verts) if skin.layers[i] == 0 and skin.weights[i].get("Head", 0.0) > .99]
    back = max(v.y for v in skull)
    for number, worn in enumerate(pieces, 1):
        found = _shares(skin, number)
        if not found or max(skin.verts[i].y for i, share in found if share > .5) <= back + PAST:
            continue
        height = PIVOT + BRIM * grow
        brow = min(v.y for v in skull if abs(v.z - height) < .05)
        pivot = Vector((0.0, brow, height))
        turn, shift = 0.0, 0.0
        if worn.fills[0] == "headwear":
            turn = _tip(pivot, [skin.verts[i] for i, _share in found], back + KEEP)
        else:
            shift = max(skin.verts[i].y for i, share in found if share > .5) - (back + KEEP)
        _make(rig, pivot)
        rig["tuck_turn"] = max(turn, rig.get("tuck_turn", 0.0))
        rig["tuck_shift"] = max(shift, rig.get("tuck_shift", 0.0))
        for i, _share in found:
            weights = skin.weights[i]
            skin.weights[i] = {NAME if bone == "Head" else bone: w for bone, w in weights.items()}


def _tip(pivot, verts, limit):
    """The least turn forward about the pivot that brings every point of a hat in front of `limit`."""
    for degrees in range(5, MOST + 1):
        turned = Matrix.Rotation(math.radians(degrees), 3, "X")
        if max((pivot + turned @ (v - pivot)).y for v in verts) <= limit:
            return float(degrees)
    return float(MOST)


def _make(rig, pivot):
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    bone = rig.data.edit_bones.get(NAME) or rig.data.edit_bones.new(NAME)
    bone.head, bone.tail = pivot, pivot + Vector((0.0, 0.0, .03))
    bone.parent = rig.data.edit_bones["Head"]
    bpy.ops.object.mode_set(mode="OBJECT")


def pose(rig, share):
    """The bone `share` of the way out of the pillow's way (rigs without it are left as they are)."""
    bone = rig.pose.bones.get(NAME)
    if bone is None:
        return
    rest = bone.bone.matrix_local.to_3x3()
    turned = Matrix.Rotation(math.radians(rig.get("tuck_turn", 0.0) * share), 3, "X")
    bone.rotation_quaternion = (rest.inverted() @ turned @ rest).to_quaternion()
    bone.location = rest.inverted() @ Vector((0.0, -rig.get("tuck_shift", 0.0) * share, 0.0))
