"""The dogs' eyelids: two bones, eyelid_l and eyelid_r (children of the head), each with a thin curved cap in the colour of the fur round its eye.

The cap is a slice of an ellipsoid turned about the bone's X axis (across the eye), so it stays on the same surface as it turns: at rest (open) it lies
inside the skull, above and behind the eye; turned by CLOSE degrees it covers the eye, its edges under the skin. A dark line near its lower edge is the
shut eye's lash line."""

import math

CM = 0.01
CLOSE = 160.0                  # degrees about the bone's +X that shut the eye; the same on every dog
NAMES = {1: "eyelid_l", -1: "eyelid_r"}            # by side (+X is the dog's left)
ACROSS = (-0.92, -0.62, -0.31, 0.0, 0.31, 0.62, 0.92)          # the columns, as shares of the half width
LASH_EDGES = (-21.0, -11.0)                                   # degrees up: the strip between is the lash line
ABOVE = 20.0                                                  # and one more row, so that the cap stays round above it
ROWS = 4                                                      # strips of faces
STEM = 1.5 * CM                                               # the bone's length


def _size(e):
    """(half width across, the radius, how far behind the eye's foot the hinge is, how far below it, half the arc) of an eye's lid, in cm and degrees.
    e["lids"] holds the dog's own numbers: the width and height as shares of the eye's, how far the cap stands over the eye's foot, how far the hinge
    is lowered and how far the cap reaches above and below the eye's middle; found by searching for the least that shows through the brow."""
    wide, tall, proud, down, half = e["lids"]
    rim = e.get("rim", 0.35)
    height = max((e["h"] + rim) * 1.12 + 0.25, 2.25)
    radius = ((height * tall) ** 2 + proud * proud) / (2 * proud)
    return ((e["w"] + rim) * 1.12 + 0.3) * wide * radius / (height * tall), radius, radius - proud, down, half


def _axes(n):
    from mathutils import Vector
    side = Vector((0, 0, 1)).cross(n).normalized()
    return side, n.cross(side)


def _bone(rig, name, hinge, n):
    """Add the lid's bone under the head: from the hinge towards the way the eye looks, its X axis across the eye."""
    import bpy
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    side = _axes(n)[0]
    bone = rig.data.edit_bones.new(name)
    bone.head, bone.tail = hinge, hinge + n * STEM
    bone.align_roll(side.cross(n))
    bone.parent = rig.data.edit_bones["Head"]
    bone.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")


def _cap(bm, hinge, n, size):
    """The lid as it lies open: the closed cap turned CLOSE degrees up and back."""
    across, radius, half = size
    side, up = _axes(n)

    def at(share, angle):
        a = math.radians(angle + CLOSE)
        out = radius * math.sqrt(1.0 - share * share)
        return hinge + side * (share * across * CM) + (n * math.cos(a) + up * math.sin(a)) * (out * CM)

    grid = [[bm.verts.new(at(share, angle)) for share in ACROSS] for angle in (-half, *LASH_EDGES, ABOVE, half)]
    for low, high in zip(grid, grid[1:]):
        for i in range(len(ACROSS) - 1):
            bm.faces.new((low[i], low[i + 1], high[i + 1], high[i]))


def _bright(name):
    """Whether a palette colour is light enough for the shut eye's dark line to show on it."""
    import common
    rgb = dict(common.PALETTE)[name].lstrip("#")
    return max(int(rgb[i:i + 2], 16) for i in (0, 2, 4)) > 0x50


def _ring(ctx, seats, e):
    """The palette colour of the head at points on a ring about each of the eyes."""
    from mathutils.bvhtree import BVHTree
    import common
    head = next(o for o in ctx._parts if o.name.endswith("_head")).data
    tree = BVHTree.FromPolygons([v.co for v in head.vertices], [list(p.vertices) for p in head.polygons])
    out = (max(e["w"], e["h"]) + e.get("rim", 0.35) + 0.5) * CM
    seen = []
    for _, at, n in seats:
        side, up = _axes(n)
        for k in range(12):
            a = math.tau * k / 12
            face = tree.find_nearest(at + (side * math.cos(a) + up * math.sin(a)) * out)[2]
            uv = head.uv_layers.active.data[head.polygons[face].loop_start].uv
            seen.append(common.PALETTE[common.swatch_of_uv(*uv)][0])
    return seen


def _fur(ctx, seats, e):
    """{side: the lid's palette colour}. One colour for the pair, the commonest light one round the eyes (a twisted face can put a marking's edge a
    little differently on the two sides); a coat that really differs (e["own_fur"], a patch over one eye) has each lid in the colour round its eye."""
    out = {}
    for seat in seats:
        seen = _ring(ctx, [seat] if e.get("own_fur") else seats, e)
        if not e.get("own_fur"):
            seen = [name for name in seen if _bright(name)] or seen
        out[seat[0]] = max(dict.fromkeys(seen), key=seen.count)
    return out


def _mirror(v):
    from mathutils import Vector
    return Vector((-v.x, v.y, v.z))


def make(ctx, seats, e):
    """The pair of lids on the eyes' seats ((side, point, normal), as pet_shapes._seats gives them). The two lids mirror each other: they sit
    half way between the left eye's seat and the right one's mirrored."""
    across, radius, back, down, half = _size(e)
    fur = _fur(ctx, seats, e)
    where = {s: (at, n) for s, at, n in seats}
    middle = (where[1][0] + _mirror(where[-1][0])) / 2
    facing = (where[1][1] + _mirror(where[-1][1])).normalized()
    for s, name in NAMES.items():
        at, n = (middle, facing) if s > 0 else (_mirror(middle), _mirror(facing))
        hinge = at - n * (back * CM) + _axes(n)[1] * (down * CM)
        _bone(ctx.rig, name, hinge, n)
        ctx.make(name, lambda bm, hinge=hinge, n=n: _cap(bm, hinge, n, (across, radius, half)), _colours(fur[s]), [name], sub=0, smooth=False)


def _colours(fur):
    """The colour of each face in the order _cap makes them: the lash line's strip (the second) is dark, the rest the fur's."""
    colours = iter(["rubber" if row == 1 else fur for row in range(ROWS) for _ in ACROSS[1:]])
    return lambda _centre, _normal: next(colours)
