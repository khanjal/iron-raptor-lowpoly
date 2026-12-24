"""The people's eyelids: two bones, eyelid_l and eyelid_r (children of Head), each with a thin curved cap in the person's own skin and a dark lash line at
its lower edge. Same names, sense and angle as the dogs' lids.

A cap is a slice of a barrel whose axis is the bone's X (across the eye), so it stays on the same surface as it turns: at rest (open) it lies inside the
skull, above and behind the eye; turned by CLOSE degrees it covers the eye, its ends and top edge sunk in the lids that are already drawn."""

import math

import bpy
from mathutils import Vector

CLOSE = 160.0                  # degrees about the bone's +X that shut the eye; the same on every person
NAMES = {1: "eyelid_l", -1: "eyelid_r"}            # by side (+X is the person's left)
RADIUS = .022                  # m as built: the barrel's radius
OVER = .0075                   # how far in front of the eye's plane the shut lid is where the open eye's upper line ends (that line is .007 proud)
WIDE = 1.34                    # the cap's half width, in half widths of the eye's white
# (share of the half width, of the reach downwards, of the reach upwards): an almond
COLUMNS = ((-1.0, .2, .2), (-.86, .6, .72), (-.52, 1.0, .96), (0.0, 1.0, 1.0), (.52, 1.0, .96), (.86, .6, .72), (1.0, .2, .2))
LINE = .007                    # how far in front of the face the open eye's upper line stands (kit_body.calm_eye, nordic_body.eye)
LASH = 7.0                     # degrees of the barrel: the strip along the lower edge that is the lash line
STEM = .015                    # the bone's length


def mirrored(v):
    return Vector((-v.x, v.y, v.z))


def add(figure, left, right, colours, radius=RADIUS):
    """Draw both lids, open, on the figure's Skin and note their bones. left, right: each eye as (middle on its plane, the way that plane looks, the way
    across it towards +X, half width of the white, half height to cover, height of the upper line above the middle). colours: (skin, lash line).
    radius: the barrel's; a smaller one swings lower over the eye on its way down, for a brow that sits close.
    The two are exact mirrors of one another, on the mean of the two eyes' ways and whichever plane stands further forward."""
    at, way, across, wide, high, line = left
    way = (way.normalized() + mirrored(right[1].normalized())).normalized()
    across = (across - way * across.dot(way)).normalized()
    at = Vector((at.x, min(at.y, right[0].y), at.z))
    front = OVER + radius - math.sqrt(radius ** 2 - line ** 2)
    # the eye's plates stand straight forward from a face that leans away, so the lid is moved across to lie over the line, not over the plane's middle
    hinge = at - way * (radius - front) - across * (LINE * across.y)
    half = math.degrees(math.asin(high / radius))

    def rows(down, up):
        low = -half * down
        return (low, low + LASH, low * .3, half * up * .45, half * up)

    def point(share, angle):
        a = math.radians(angle + CLOSE)
        r = radius if abs(share) < 1.0 else radius - front - .002          # the two ends go back under the face
        return hinge + across * (share * wide * WIDE) + (way * math.cos(a) + way.cross(across) * math.sin(a)) * r

    open_grid = [[point(share, angle) for angle in rows(down, up)] for share, down, up in COLUMNS]
    for sgn in (1, -1):
        axis = across if sgn > 0 else -mirrored(across)                     # towards +X on both sides, so that one sense shuts both
        pivot = hinge if sgn > 0 else mirrored(hinge)
        figure.lids[NAMES[sgn]] = (pivot, way if sgn > 0 else mirrored(way), axis)
        _cap(figure.s, NAMES[sgn], open_grid if sgn > 0 else [[mirrored(p) for p in column] for column in open_grid], (pivot, axis), sgn, colours)


def _cap(s, name, points, hinge, sgn, colours):
    """One lid's faces, columns of points joined, each looking away from the barrel's axis."""
    pivot, axis = hinge
    s.part()
    grid = [[s.vert(p, name) for p in column] for column in points]
    for left, right in zip(grid, grid[1:]):
        for row in range(len(left) - 1):
            face = (left[row], right[row], right[row + 1], left[row + 1])
            s.face(face if sgn > 0 else face[::-1], colours[1] if row == 0 else colours[0])      # mirrored, so wound the other way round
            middle = sum((s.verts[i] for i in face), Vector()) / 4 - pivot
            s.aims[len(s.faces) - 1] = middle - axis * middle.dot(axis)


def bones(rig, lids, grow):
    """The lids' bones under the head of the rig, for a head grown by grow about (0, 0, 1.56); a second mesh on the same rig finds them made."""
    pivot = Vector((0.0, 0.0, 1.56))
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (hinge, way, across) in sorted(lids.items()):
        bone = rig.data.edit_bones.get(name) or rig.data.edit_bones.new(name)
        bone.head = pivot + (hinge - pivot) * grow
        bone.tail = bone.head + way * STEM
        bone.align_roll(across.cross(way))
        bone.parent = rig.data.edit_bones["Head"]
    bpy.ops.object.mode_set(mode="OBJECT")
