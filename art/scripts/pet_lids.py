"""The dogs' eyelids: two bones, eyelid_l and eyelid_r (children of the head), each with a thin curved cap in the colour of the fur round its eye.

The cap is a slice of an ellipsoid turned about the bone's X axis (across the eye), so it stays on the same surface as it turns: at rest (open) it lies
inside the skull, above and behind the eye; turned by CLOSE degrees it covers the eye, its edges under the skin. A dark line near its lower edge is the
shut eye's lash line."""

import math

CM = 0.01
CLOSE = 160.0                  # degrees about the bone's +X that shut the eye; the same on every dog
NAMES = {1: "eyelid_l", -1: "eyelid_r"}            # by side (+X is the dog's left)
HALF = 58.0                    # degrees: the cap reaches this far above and below the middle of the eye
ACROSS = (-0.92, -0.62, -0.31, 0.0, 0.31, 0.62, 0.92)          # the columns, as shares of the half width
ROWS = (-HALF, -21.0, -11.0, 20.0, HALF)                      # degrees up; the strip from -21 to -11 is the lash line
LASH = 0                                                      # no strip below this one is fur
SLACK = 0.25                   # cm the cap stands over the eye's face
STEM = 1.5 * CM                                               # the bone's length


def _clears(e, across, radius, back):
    """Whether the closed cap passes over the eye's flat face: points round its edge, with room for the cap's flat strips to cut inside the curve."""
    reach = 0.85 if e.get("pupil", (0.6, 0.6))[0] else 0.6              # a bead narrows to a small top, an iris keeps its width
    high = e.get("dome", 0.55) + SLACK
    for k in range(16):
        a = math.tau * k / 16
        x, y = reach * e["w"] * math.cos(a), reach * e["h"] * math.sin(a)
        if radius * radius * (1.0 - (x / across) ** 2) - y * y < (back + high) ** 2:
            return False
    return True


def _size(e):
    """(half width across, the radius, how far behind the eye's foot the hinge is) in cm, for an eye of the drawing e."""
    rim = e.get("rim", 0.35)
    tall = max((e["h"] + rim) * 1.12 + 0.25, 2.25)
    proud = e.get("dome", 0.55) + 0.25
    while True:
        radius = (tall * tall + proud * proud) / (2 * proud)
        size = ((e["w"] + rim) * 1.12 + 0.3) * radius / tall, radius, radius - proud
        if _clears(e, *size) or proud > tall / 2:
            return size
        proud += 0.05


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


def _cap(bm, hinge, n, half, radius):
    """The lid as it lies open: the closed cap turned CLOSE degrees up and back."""
    side, up = _axes(n)

    def at(share, angle):
        a = math.radians(angle + CLOSE)
        out = radius * math.sqrt(1.0 - share * share)
        return hinge + side * (share * half * CM) + (n * math.cos(a) + up * math.sin(a)) * (out * CM)

    grid = [[bm.verts.new(at(share, angle)) for share in ACROSS] for angle in ROWS]
    for low, high in zip(grid, grid[1:]):
        for i in range(len(ACROSS) - 1):
            bm.faces.new((low[i], low[i + 1], high[i + 1], high[i]))


def _bright(name):
    """Whether a palette colour is light enough for the shut eye's dark line to show on it."""
    import common
    rgb = dict(common.PALETTE)[name].lstrip("#")
    return max(int(rgb[i:i + 2], 16) for i in (0, 2, 4)) > 0x50


def _fur(ctx, seats, e):
    """The palette colour of both lids: the commonest fur on a ring of points about each eye, a light one if there is one. One colour for the pair:
    a twisted face can put a marking's edge a little differently on the two sides."""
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
    wanted = [name for name in seen if _bright(name)] or seen
    return max(dict.fromkeys(wanted), key=wanted.count)


def make(ctx, seats, e):
    """The pair of lids on the eyes' seats ((side, point, normal), as pet_shapes._seats gives them)."""
    half, radius, back = _size(e)
    fur = _fur(ctx, seats, e)
    for s, at, n in seats:
        name = NAMES[s]
        hinge = at - n * (back * CM)
        _bone(ctx.rig, name, hinge, n)
        ctx.make(name, lambda bm, hinge=hinge, n=n: _cap(bm, hinge, n, half, radius), _colours(fur), [name], sub=0, smooth=False)


def _colours(fur):
    """The colour of each face in the order _cap makes them: the lash line's strip is dark, the rest the fur's."""
    colours = iter(["rubber" if row == LASH + 1 else fur for row in range(len(ROWS) - 1) for _ in ACROSS[1:]])
    return lambda _centre, _normal: next(colours)
