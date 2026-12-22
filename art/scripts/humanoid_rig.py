"""The shared humanoid rig: the 65-bone skeleton of Quaternius's Universal Animation Library (CC0).

The bone names, hierarchy, positions and rolls are stored in art/data/ual_skeleton.json (read once from the
library's FBX), so this rig can be rebuilt without the download. Because every bone matches the library, its
clips (idle, walk, jog, sprint, crouch, sit, drive, push, interact...) play on any mesh skinned to this rig, in
Blender or through Unity's Humanoid retargeting.

Coordinates are the armature's local space: the character faces -Y, +X is its left (_l), Z is up, feet on z = 0,
about 1.83 m tall, arms out in a T-pose. Use weights() and bind() from quadruped_rig.py to skin a mesh to it.
"""

import json

import bpy
from mathutils import Vector

import common

DATA = common.REPO / "art" / "data" / "ual_skeleton.json"


def add_eyes(rig, places):
    """Append the bones Eye_L and Eye_R, children of Head, from places (side -> (head, tail)): each starts on its eye and stands square to the face.
    The bones of the library keep their names and order."""
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    bones = rig.data.edit_bones
    for side, (head, tail) in sorted(places.items()):
        eb = bones.get(f"Eye_{side}") or bones.new(f"Eye_{side}")
        eb.head, eb.tail = head, tail
        eb.parent = bones["Head"]
    bpy.ops.object.mode_set(mode="OBJECT")


# where a held handle sits in the left hand at rest (the palm's middle, under it); the right is its mirror
HAND_SLOT = Vector((0.865, 0.064, 1.398))


def add_hand_slots(rig):
    """Append the bones HandSlot_L and HandSlot_R, children of the hands, with no weights: a thing put in one sits in the closed hand and points
    forward (the bone's own +Y)."""
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    bones = rig.data.edit_bones
    for side, sgn in (("L", 1), ("R", -1)):
        eb = bones.get(f"HandSlot_{side}") or bones.new(f"HandSlot_{side}")
        eb.head = Vector((sgn * HAND_SLOT.x, HAND_SLOT.y, HAND_SLOT.z))
        eb.tail = eb.head + Vector((0.0, -0.06, 0.0))
        eb.roll = 0.0
        eb.parent = bones[f"hand_{side.lower()}"]
    bpy.ops.object.mode_set(mode="OBJECT")


def build(rig_name, collection):
    """Create the armature object in collection from the stored skeleton; returns it."""
    spec = json.loads(DATA.read_text())["bones"]
    old = bpy.data.objects.get(rig_name)
    if old is not None:
        bpy.data.objects.remove(old, do_unlink=True)
    arm = bpy.data.armatures.new(rig_name)
    obj = bpy.data.objects.new(rig_name, arm)
    collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")
    made = {}
    for b in spec:                                              # parents always precede children in the file
        eb = arm.edit_bones.new(b["name"])
        eb.head, eb.tail = Vector(b["head"]), Vector(b["tail"])
        eb.roll = b["roll"]
        made[b["name"]] = eb
    for b in spec:
        if b["parent"]:
            made[b["name"]].parent = made[b["parent"]]
            made[b["name"]].use_connect = False                 # keep the stored heads exactly
    bpy.ops.object.mode_set(mode="OBJECT")
    for bone in arm.bones:
        bone.use_deform = bone.name != "root"
    arm.display_type = "OCTAHEDRAL"
    return obj
