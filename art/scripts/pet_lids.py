"""The dogs' eyelids: two bones, eyelid_l and eyelid_r (children of the head), each with a round cap just larger than the eye, in the colour of the
fur round it, a dark line low on it for the shut eye's lashes.

Shutting a lid takes both a turn and a shift. At rest (open) the cap is turned down and back and set back into the head, where nothing of it shows.
To shut it, turn its bone CLOSE degrees about its own +X, the same on every dog, and slide it forward along its own +Y by the bone's length (each
dog's own, `lids` in species_farm_dog), the slide in the second half of the turn. The cap's upper rim comes out first and the cover grows downward,
and no part of it ever stands higher than it does shut, so it does not cut through the brow."""

import math

CM = 0.01
CLOSE = -160.0                 # degrees about the bone's +X that shut the eye; the same on every dog
NAMES = {1: "eyelid_l", -1: "eyelid_r"}            # by side (+X is the dog's left)
SIZE = 1.12                    # the shut cap's radius, as a share of the eye's in every direction
ACROSS = (-1.0, -0.67, -0.34, 0.0, 0.34, 0.67, 1.0)           # the columns, as shares of the radius across
ROWS = (-1.0, -0.45, -0.22, 0.34, 1.0)                        # and the rows, of the radius up; the strip from -0.45 to -0.22 is the lash line


def shut_point(e, u, v):
    """(across, up, out) of the shut cap's point for a column u and row v, in cm from where the eye sits on the head, for an eye of the drawing e:
    the square of columns and rows drawn into a disc, domed just over the eye (over its iris too, on an eye that has one), its rim at the face."""
    rim = e.get("rim", 0.35)
    proud = e.get("dome", 0.55) + (0.55 if e.get("pupil", (0.6, 0.6))[0] else 0.25)
    x, y = u * math.sqrt(1.0 - v * v / 2), v * math.sqrt(1.0 - u * u / 2)
    return x * (e["w"] + rim) * SIZE, y * (e["h"] + rim) * SIZE, proud * (1.0 - (x * x + y * y) ** 2)


def _axes(n):
    from mathutils import Vector
    side = Vector((0, 0, 1)).cross(n).normalized()
    return side, n.cross(side)


def _bone(rig, name, at, n, shift):
    """Add the lid's bone under the head, `shift` long: from its hinge, set back that far, to where the eye sits, its X axis across the eye."""
    import bpy
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    side = _axes(n)[0]
    bone = rig.data.edit_bones.new(name)
    bone.head, bone.tail = at - n * shift, at
    bone.align_roll(side.cross(n))
    bone.parent = rig.data.edit_bones["Head"]
    bone.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    rig["eyelid_turn"], rig["eyelid_shift"] = CLOSE, shift        # how this dog's lids shut (common._eyelids)


def _cap(bm, at, n, shift, e):
    """The lid as it lies open: the shut cap turned back by CLOSE degrees about the eye's seat, then set back by `shift`."""
    from mathutils import Matrix
    side, up = _axes(n)
    undone = Matrix.Rotation(math.radians(-CLOSE), 3, side)

    def point(u, v):
        x, y, z = shut_point(e, u, v)
        return at - n * shift + undone @ ((side * x + up * y + n * z) * CM)

    grid = [[bm.verts.new(point(u, v)) for u in ACROSS] for v in ROWS]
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
    half way between the left eye's seat and the right one's mirrored. e["lids"] is how far the open lid is set back, in cm."""
    shift = e["lids"] * CM
    fur = _fur(ctx, seats, e)
    where = {s: (at, n) for s, at, n in seats}
    middle = (where[1][0] + _mirror(where[-1][0])) / 2
    facing = (where[1][1] + _mirror(where[-1][1])).normalized()
    for s, name in NAMES.items():
        at, n = (middle, facing) if s > 0 else (_mirror(middle), _mirror(facing))
        _bone(ctx.rig, name, at, n, shift)
        ctx.make(name, lambda bm, at=at, n=n: _cap(bm, at, n, shift, e), _colours(fur[s]), [name], sub=0, smooth=False)


def _colours(fur):
    """The colour of each face in the order _cap makes them: the lash line's strip (the second) is dark, the rest the fur's."""
    colours = iter(["rubber" if row == 1 else fur for row in range(len(ROWS) - 1) for _ in ACROSS[1:]])
    return lambda _centre, _normal: next(colours)
