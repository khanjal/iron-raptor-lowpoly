"""What holds a lying head off its pillow gets out of the way, on two bones only the people who need them have.

A hat slides forward over the brow (the sheriff's right over the eyes, the classic nap), its back edge clear of the pillow. A ponytail swings to one
side and a braid comes up beside the head, both whole, at their own thickness. Other hair that stands out behind is pressed in as the pillow has it.

HeadTuck is a child of Head. TailTuck is a child of spine_03 and takes the part of a braid that rides on the back, so that the braid moves as one
with its part on the head. Both bones rest where their parents have them, so every clip but the sleep clips (gp_lie.py) is as it was without them."""

import math

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

NAME = "HeadTuck"
TAIL = "TailTuck"
PIVOT = 1.56                  # the height the head grows about (fresh_mesh.Skin.grow_head)
BRIM = .235                   # the hat line over that, before growing
PAST = .03                    # metres a brim or a tail may stand further back than the skull and stay as it is
KEEP = .012                   # how far past the skull a swung or raised tail may still stand
HAIR = .006                   # and other hair: a pillow presses it flat
CLEARED = .015                # how far in front of the back of the skull a hat's back edge ends: clear of the pillow
CAP, DROP = 18, .022          # degrees any other hat tips forward, and how far it slides down toward the brow
NAP = 55                      # degrees the sheriff's hat tips forward over the face
NAPE = .03                    # over the chin: where a braid leaves the head
RAISED = 115                  # degrees a braid swings from hanging down, up beside the head


def _shares(skin, number):
    """The vertices of one piece that ride on the head: (number, its share)."""
    found = []
    for i, weights in enumerate(skin.weights):
        if skin.layers[i] == number and weights.get("Head", 0.0) > 0:
            found.append((i, weights["Head"] / sum(weights.values())))
    return found


def add(rig, figure, pieces, grow):
    """Hand the vertices that would hold the head up to the bones, and make them. figure: the drawn figure, its head grown; pieces: in drawing order."""
    skin = figure.s
    skull = [v for i, v in enumerate(skin.verts) if skin.layers[i] == 0 and skin.weights[i].get("Head", 0.0) > .99]
    back = max(v.y for v in skull)
    tail = getattr(skin, "tail", None)
    for number, worn in enumerate(pieces, 1):
        found = _shares(skin, number)
        if tail and skin.layers[tail[1]] == number:
            _move_tail(rig, skin, tail, back)
            continue                                                    # the rest of that piece stays on the head, which the pillow holds
        hat = worn.fills[0] == "headwear"
        behind = max((skin.verts[i].y for i, share in found if share > .5), default=back) - back
        if not found or behind <= (-CLEARED if hat else HAIR) or getattr(skin, "soft", None) == number:
            continue
        if hat:
            _slide_hat(rig, skin, found, back, grow, getattr(skin, "nap", None) == number)
        else:
            _press(rig, skin, found, back)


def _slide_hat(rig, skin, found, back, grow, nap):
    """A hat: tipped forward about the brow and moved until its back edge is in front of the pillow, and, napping, until the face is not in it."""
    height = PIVOT + BRIM * grow
    skull = [v for i, v in enumerate(skin.verts) if skin.layers[i] == 0 and skin.weights[i].get("Head", 0.0) > .99]
    pivot = Vector((0.0, min(v.y for v in skull if abs(v.z - height) < .05), height))
    verts = [skin.verts[i] for i, _share in found]
    limit = back - CLEARED
    turn, drop = (NAP, 0.0) if nap else (CAP, DROP)
    turned = [pivot + Matrix.Rotation(math.radians(turn), 3, "X") @ (v - pivot) - Vector((0.0, 0.0, drop)) for v in verts]
    shift = max(0.0, max(v.y for v in turned) - limit)
    if nap:
        shift = max(shift, _off_the_face(skin, turned))
    _make(rig, NAME, "Head", pivot)
    rig["tuck_turn"], rig["tuck_shift"], rig["tuck_drop"] = float(turn), shift, drop
    for i, _share in found:
        skin.weights[i] = _split(skin.weights[i], "Head", NAME, 1.0)                 # a hat moves whole


def _off_the_face(skin, hat):
    """How far forward a tipped hat has to go for none of its points to be inside the head."""
    faces = [f for f in skin.faces if all(skin.layers[i] == 0 and skin.weights[i].get("Head", 0.0) > .5 for i in f)]
    head = BVHTree.FromPolygons([tuple(v) for v in skin.verts], faces)
    for step in range(80):
        shift = step * .005
        inside = 0
        for p in hat:
            point = p - Vector((0.0, shift, 0.0))
            hit = head.ray_cast(point, Vector((0.0, -1.0, 0.0)))                    # is there face in front of it?
            inside += hit[0] is not None and hit[3] > .004
        if not inside:
            return shift
    return shift


def _move_tail(rig, skin, tail, back):
    """A ponytail about the head's upright to one side; a braid about its root up beside the head. Whole, so at its own thickness."""
    kind, first, end = tail
    verts = skin.verts[first:end]
    if kind == "swing":
        pivot = Vector((0.0, min(v.y for v in verts) - .07, 0.0))
        axis, way = "Z", -1
        turn = next((d for d in range(20, 100, 5) if max((pivot + Matrix.Rotation(math.radians(-d), 3, "Z") @ (v - pivot)).y for v in verts)
                     <= back + KEEP), 95)
        turned = [pivot + Matrix.Rotation(math.radians(way * turn), 3, axis) @ (v - pivot) for v in verts]
    else:
        root = max(verts, key=lambda v: v.z)
        pivot = Vector((0.0, root.y, root.z))
        axis, way, turn = "Y", -1, RAISED
        turned = [pivot + Matrix.Rotation(math.radians(way * turn), 3, axis) @ (v - pivot) for v in verts]
    _make(rig, NAME, "Head", pivot)
    _make(rig, TAIL, "spine_03", pivot)
    rig["tail_axis"], rig["tail_turn"] = axis, float(way * turn)
    rig["tail_shift"] = max(0.0, max(v.y for v in turned) - (back + KEEP))
    for i in range(first, end):
        skin.weights[i] = _split(_split(skin.weights[i], "Head", NAME, 1.0), "spine_03", TAIL, 1.0)


def _press(rig, skin, found, back):
    """Hair that stands out behind: each point as far in as brings it up to the back of the head."""
    shift = max(skin.verts[i].y for i, share in found if share > .5) - (back + HAIR)
    _make(rig, NAME, "Head", Vector((0.0, back, PIVOT + BRIM)))
    rig["tuck_shift"] = max(shift, rig.get("tuck_shift", 0.0))
    for i, _share in found:
        skin.weights[i] = _split(skin.weights[i], "Head", NAME, _part(skin.verts[i].y - (back + HAIR), shift))


def _part(excess, shift):
    """The share of the bone's move a point of the hair takes: none in front of the back of the head, else what brings it up to it."""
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


def _make(rig, name, parent, pivot):
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    bone = rig.data.edit_bones.get(name) or rig.data.edit_bones.new(name)
    bone.head, bone.tail = pivot, pivot + Vector((0.0, 0.0, .03))
    bone.parent = rig.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")


def pose(rig, share):
    """The bones `share` of the way out of the pillow's way (rigs without them are left as they are)."""
    bone = rig.pose.bones.get(NAME)
    if bone is None:
        return
    if "tail_turn" in rig:
        _pose_tail(rig, share)
        return
    rest = bone.bone.matrix_local.to_3x3()
    turned = Matrix.Rotation(math.radians(rig.get("tuck_turn", 0.0) * share), 3, "X")
    bone.rotation_quaternion = (rest.inverted() @ turned @ rest).to_quaternion()
    bone.location = rest.inverted() @ Vector((0.0, -rig.get("tuck_shift", 0.0) * share,
                                             -rig.get("tuck_drop", 0.0) * share))


def _pose_tail(rig, share):
    """Both of a tail's bones carry it the same way: with the head, swung about the bone's head."""
    bones = [rig.pose.bones[NAME], rig.pose.bones[TAIL]]
    for bone in bones:
        bone.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    head = rig.pose.bones["Head"]
    with_head = head.matrix @ head.bone.matrix_local.inverted()
    pivot = bones[0].bone.head_local
    swing = (Matrix.Translation((0.0, -rig["tail_shift"], 0.0)) @ Matrix.Translation(pivot)
             @ Matrix.Rotation(math.radians(rig["tail_turn"]), 4, rig["tail_axis"]) @ Matrix.Translation(-pivot))
    goal = with_head @ swing
    for bone in bones:
        parent = bone.parent
        own = parent.matrix @ parent.bone.matrix_local.inverted()                  # where its parent has it
        at = own @ pivot
        to = goal @ pivot
        turn = own.to_quaternion().slerp(goal.to_quaternion(), share)
        place = at.lerp(to, share)
        moved = Matrix.Translation(place) @ turn.to_matrix().to_4x4() @ Matrix.Translation(-pivot)
        bone.matrix = moved @ bone.bone.matrix_local
    bpy.context.view_layer.update()
