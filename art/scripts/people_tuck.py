"""What holds a lying head off its pillow gets out of the way: one bone, HeadTuck (a child of Head), for a wide hat brim or a thick tail of hair.

A brimmed hat tips forward about the brow, over the eyes, as the pillow pushes it; a braid or a ponytail presses in against the neck. Only the people
who need it have the bone. It is still in every clip but the sleep clips (gp_lie.py)."""

import math

import bpy
from mathutils import Matrix, Vector

NAME = "HeadTuck"
TAIL = "TailTuck"               # a child of spine_03: the length of a braid that hangs down the back
TAIL = "TailTuck"               # a child of spine_03: the length of a braid that hangs down the back
PIVOT = 1.56                  # the height the head grows about (fresh_mesh.Skin.grow_head)
BRIM = .235                   # the hat line over that, before growing
PAST = .03                    # metres a brim or a tail may stand further back than the skull and stay as it is
KEEP = .012                   # how far past the skull what has been moved may still stand
NAPE = .03                    # over the chin: where a braid leaves the head
NECK = .14                    # metres further a tail's head end is pressed in than its length on the back
DEEP = .015                   # and its length on the back, so that it does not lie under the back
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
        _move_aside(rig, skin, number, worn, found, skull, back, grow)


def _move_aside(rig, skin, number, worn, found, skull, back, grow):
    """One piece's vertices `found` onto the bone, and how far the bone has to take them."""
    height = PIVOT + BRIM * grow
    brow = min(v.y for v in skull if abs(v.z - height) < .05)
    pivot = Vector((0.0, brow, height))
    turn, shift, down, deeper = 0.0, 0.0, 0.0, 0.0
    if worn.fills[0] == "headwear":
        turn = _tip(pivot, [skin.verts[i] for i, _share in found], back + KEEP)
    else:
        shift = max(skin.verts[i].y for i, share in found if share > .5) - (back + KEEP)
        down = _hand_down(rig, skin, number)
        deeper = NECK if down else 0.0              # the top of a braid lies under the neck: into the neck, not the pillow
        shift = max(shift, down + deeper)
    _make(rig, NAME, "Head", pivot)
    rig["tuck_turn"] = max(turn, rig.get("tuck_turn", 0.0))
    rig["tuck_shift"] = max(shift, rig.get("tuck_shift", 0.0))
    for i, _share in found:
        v = skin.verts[i]
        braid = down and v.z < PIVOT + NAPE and v.y > 0.0          # the length of a braid from the nape down goes whole
        part = 1.0 if turn or braid else _part(v.y - (back + KEEP), shift)                         # a hat tips whole
        skin.weights[i] = _split(skin.weights[i], "Head", NAME, part)


def _part(excess, shift):
    """The share of the bone's move a point of a tail takes: none in front of the back of the head, else what brings it up to it."""
    if excess <= 0 or shift <= 0:
        return 0.0
    return min(1.0, excess / shift)


def _split(weights, bone, onto, part):
    """The weights with `part` of the bone's share on `onto`."""
    out = dict(weights)
    share = out.pop(bone, 0.0)
    for name, value in ((onto, share * part), (bone, share * (1.0 - part))):
        if value > 0:
            out[name] = value
    return out


def _tip(pivot, verts, limit):
    """The least turn forward about the pivot that brings every point of a hat in front of `limit`."""
    for degrees in range(5, MOST + 1):
        turned = Matrix.Rotation(math.radians(degrees), 3, "X")
        if max((pivot + turned @ (v - pivot)).y for v in verts) <= limit:
            return float(degrees)
    return float(MOST)


def _hand_down(rig, skin, number):
    """The part of a tail that rides on the back goes to TAIL, to be pressed in until it stands no further back than the back it hangs on."""
    hung = [i for i, weights in enumerate(skin.weights) if skin.layers[i] == number and weights.get("spine_03", 0.0) > 0]
    under = [v.y for i, v in enumerate(skin.verts) if skin.layers[i] != number and skin.weights[i].get("spine_03", 0.0) > .99]
    if not hung or not under:
        return 0.0
    out = max(skin.verts[i].y for i in hung) - (max(under) + KEEP - DEEP)
    if out <= 0:
        return 0.0
    _make(rig, TAIL, "spine_03", Vector((0.0, max(under), min(skin.verts[i].z for i in hung))))
    rig["tuck_tail"] = max(out, rig.get("tuck_tail", 0.0))
    for i in hung:
        skin.weights[i] = _split(skin.weights[i], "spine_03", TAIL, 1.0)
    return out


def _make(rig, name, parent, pivot):
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    bone = rig.data.edit_bones.get(name) or rig.data.edit_bones.new(name)
    bone.head, bone.tail = pivot, pivot + Vector((0.0, 0.0, .03))
    bone.parent = rig.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")


def pose(rig, share):
    """The bones `share` of the way out of the pillow's way (rigs without them are left as they are)."""
    tail = rig.pose.bones.get(TAIL)
    if tail is not None:
        tail.location = tail.bone.matrix_local.to_3x3().inverted() @ Vector((0.0, -rig["tuck_tail"] * share, 0.0))
    bone = rig.pose.bones.get(NAME)
    if bone is None:
        return
    rest = bone.bone.matrix_local.to_3x3()
    turned = Matrix.Rotation(math.radians(rig.get("tuck_turn", 0.0) * share), 3, "X")
    bone.rotation_quaternion = (rest.inverted() @ turned @ rest).to_quaternion()
    bone.location = rest.inverted() @ Vector((0.0, -rig.get("tuck_shift", 0.0) * share, 0.0))
