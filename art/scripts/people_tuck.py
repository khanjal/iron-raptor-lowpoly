"""What holds a lying head off its pillow gets out of the way, on bones only the people who need them have.

A hat stays on the head. It is tipped a touch forward about its back edge, so that no bare scalp shows behind it, and the back of a wide brim turns up
against the crown, as a pillow turns it. A ponytail swings to one side. A braid hangs from the head by its weight and is laid out beside the head, to the
side away from the hand they lean on. Both go whole, at their own thickness. Other hair
is what the head lies on; what stands far out behind is pressed in, as a pillow presses it.

HeadTuck is a child of Head and BrimTuck of HeadTuck. TailTuck is a child of spine_03 and takes the part of a braid that rides on the back, so that the
braid moves as one with its part on the head. All rest where their parents have them, so every clip but the sleep clips (lie_sleep.py) is as it was
without them. What they do is kept on the rig (PROPERTY)."""

import json
import math

import bpy
from mathutils import Matrix, Vector

NAME, BRIM, TAIL = "HeadTuck", "BrimTuck", "TailTuck"
BONES = (NAME, BRIM, TAIL)
PROPERTY = "tuck"
KEEP = .012                   # how far past the skull a swung or raised tail may still stand
SOFT = .020                   # and a hat's back edge: the pillow gives round it, a cap needs nothing
TIP = 5.0                     # degrees a hat tips forward
FORWARD = .010                # metres it goes forward with that, off the back of the head
WIDE = .055                   # a brim that stands this far past the skull behind turns up
FOLD = 80.0                   # degrees it turns up
HAIR = .020                   # how far past the skull other hair stands once it is pressed
RAISED = 115                  # degrees a braid lies from where it hangs standing, up beside the head


def _shares(skin, number):
    """The vertices of one piece that ride on the head."""
    return [i for i, weights in enumerate(skin.weights) if skin.layers[i] == number and weights.get("Head", 0.0) > 0]


def add(rig, figure, pieces):
    """Hand the vertices that would hold the head up to the bones, and make them. figure: the drawn figure, its head grown; pieces: in drawing order."""
    skin = figure.s
    back = max(v.y for i, v in enumerate(skin.verts) if skin.layers[i] == 0 and skin.weights[i].get("Head", 0.0) > .99)
    tail = getattr(skin, "tail", None)
    behind = {number: max(skin.verts[i].y for i in _shares(skin, number)) - back for number in range(1, len(pieces) + 1) if _shares(skin, number)}
    slots = {number: worn.fills[0] for number, worn in enumerate(pieces, 1) if number in behind}
    hats = [n for n, slot in slots.items() if slot == "headwear" and getattr(skin, "soft", None) != n and behind[n] > SOFT]
    kept = {}
    if tail:
        kept["tail"] = _move_tail(rig, skin, tail, back)
    elif hats:
        kept["hat"] = _tip_hat(rig, skin, _shares(skin, hats[0]), back, behind[hats[0]], getattr(skin, "nap", TIP))
    else:
        for number in (n for n, slot in slots.items() if slot == "hair" and behind[n] > HAIR + .004):
            kept["hair"] = {"shift": behind[number] - HAIR}
            _press(rig, skin, _shares(skin, number), back + HAIR, behind[number] - HAIR)
    if kept:
        rig[PROPERTY] = json.dumps(kept)


def _tip_hat(rig, skin, found, back, behind, tip):
    """A hat: its vertices to HeadTuck, whole, and what of a wide brim is behind the head to BrimTuck."""
    edge = max((skin.verts[i] for i in found), key=lambda v: v.y)
    line = min(skin.verts[i].z for i in found if skin.verts[i].y > back - .02 and abs(skin.verts[i].x) < .02 and skin.verts[i].y < back + .03)
    _make(rig, NAME, "Head", Vector((0.0, back, line)))
    for i in found:
        skin.weights[i] = {NAME: 1.0}
    if behind > WIDE:
        root = max(skin.verts[i].y for i in found if skin.verts[i].y < back + .03)
        _make(rig, BRIM, NAME, Vector((0.0, root, line)))
        for i in found:
            if skin.verts[i].y > root + .3 * (edge.y - root):
                skin.weights[i] = {BRIM: 1.0}
    return {"turn": float(tip), "shift": FORWARD, "fold": FOLD if behind > WIDE else 0.0}


def _move_tail(rig, skin, tail, back):
    """A ponytail about the head's upright to one side; a braid about its root up beside the head. Whole, so at its own thickness."""
    kind, first, end = tail
    verts = skin.verts[first:end]
    if kind == "swing":
        pivot = Vector((0.0, min(v.y for v in verts) - .07, 0.0))
        axis, way = "Z", -1
        turn = next((d for d in range(20, 100, 5) if max((pivot + Matrix.Rotation(math.radians(-d), 3, "Z") @ (v - pivot)).y for v in verts)
                     <= back + KEEP), 95)
    else:
        root = max(verts, key=lambda v: v.z)
        pivot = Vector((0.0, root.y, root.z))
        axis, way, turn = "Y", 1, RAISED
    turned = [pivot + Matrix.Rotation(math.radians(way * turn), 3, axis) @ (v - pivot) for v in verts]
    _make(rig, NAME, "Head", pivot)
    _make(rig, TAIL, "spine_03", pivot)
    for i in range(first, end):
        skin.weights[i] = _split(_split(skin.weights[i], "Head", NAME), "spine_03", TAIL)
    return {"axis": axis.lower(), "turn": float(way * turn), "shift": max(0.0, max(v.y for v in turned) - (back + KEEP))}


def _press(rig, skin, found, level, shift):
    """Hair that stands out behind: each point goes as far in as brings it to one level."""
    _make(rig, NAME, "Head", Vector((0.0, level, skin.verts[found[0]].z)))
    for i in found:
        part = min(1.0, max(0.0, (skin.verts[i].y - level) / shift))
        if part > 0:
            share = skin.weights[i].pop("Head")
            skin.weights[i] = {**skin.weights[i], NAME: share * part, **({"Head": share * (1 - part)} if part < 1 else {})}


def _split(weights, bone, onto):
    """The weights with one bone's share on another."""
    out = dict(weights)
    if bone in out:
        out[onto] = out.pop(bone)
    return out


def _make(rig, name, parent, pivot):
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    bone = rig.data.edit_bones.get(name) or rig.data.edit_bones.new(name)
    bone.head, bone.tail = pivot, pivot + Vector((0.0, 0.0, .03))
    bone.parent = rig.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")


def read(rig, scale):
    """What add() kept, its lengths in the world's metres ({} for a rig with nothing in the way)."""
    kept = json.loads(rig[PROPERTY]) if PROPERTY in rig else {}
    for what in kept.values():
        what["shift"] *= scale
    return kept
