"""The animals' eyelids (the dogs first): two bones, eyelid_l and eyelid_r (children of the head), each with a round cap just larger than the eye, in the colour of the
coat round it, a dark line low on it for the shut eye's lashes.

Shutting a lid takes both a turn and a shift. At rest (open) the cap is turned down and back and set back into the head, where nothing of it shows.
To shut it, turn its bone CLOSE degrees about its own +X, the same on every animal, and slide it forward along its own +Y by the bone's length (each
animal's own, `lids` in its drawing), the slide in the second half of the turn. The cap's upper rim comes out first and the cover grows downward,
and no part of it ever stands higher than it does shut, so it does not cut through the brow."""

import math

CM = 0.01
CLOSE = -160.0                 # degrees about the bone's +X that shut the eye; the same on every animal
NAMES = {1: "eyelid_l", -1: "eyelid_r"}            # by side (+X is the dog's left)
SIZE = 1.12                    # the shut cap's radius, as a share of the eye's in every direction
ACROSS = (-1.0, -0.67, -0.34, 0.0, 0.34, 0.67, 1.0)           # the columns, as shares of the radius across
ROWS = (-1.0, -0.45, -0.22, 0.34, 1.0)                        # and the rows, of the radius up; the strip from -0.45 to -0.22 is the lash line


def shut_point(e, u, v, s=1):
    """(across, up, out) of the shut cap's point for a column u and row v, in cm from where the eye sits on the head, for an eye of the drawing e on
    side s: the square of columns and rows drawn into a disc, then into the eye's own outline (its almond and slant), domed just over the eye (over its
    iris too, on an eye that has one), its rim at the face. An eye that is colour in the head (e["inlaid"]) has no dome of its own: its lid is a skin
    e["lid_proud"] thick over the head's surface (e["lid_edge"] at its rim), so `out` is measured from that surface. e["lid_over"] domes a lid further
    over a wide eye whose rim the flat faces would otherwise cut under."""
    rim = e.get("rim", 0.35)
    if e.get("inlaid"):
        proud, edge = e.get("lid_proud", 0.2), e.get("lid_edge", 0.03)
    else:
        proud, edge = e.get("dome", 0.55) + (0.55 if e.get("pupil", (0.6, 0.6))[0] else 0.25) + e.get("lid_over", 0.0), 0.0
    x, y = u * math.sqrt(1.0 - v * v / 2), v * math.sqrt(1.0 - u * u / 2)
    across = x * (e["w"] + rim) * SIZE
    up = y * (e["h"] + rim) * SIZE * (1.0 - e.get("almond", 0.0) * x * x)
    turn = s * math.radians(e.get("slant", 0.0))
    across, up = across * math.cos(turn) - up * math.sin(turn), across * math.sin(turn) + up * math.cos(turn)
    return across, up, edge + (proud - edge) * (1.0 - (x * x + y * y) ** 2)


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


def _surface(tree, q, n):
    """How far the head's surface stands out of the plane through q that faces n, at q, in metres."""
    hit = tree.ray_cast(q + n * 0.05, -n, 0.1)[0]
    if hit is None:
        hit = tree.find_nearest(q)[0]
    return (hit - q).dot(n)


def _cap(bm, at, n, shift, e, s, tree):
    """The lid as it lies open: the shut cap turned back by CLOSE degrees about the eye's seat, then set back by `shift`."""
    from mathutils import Matrix
    def point(u, v):
        # painted eyes: the head's faces under the two eyes need not mirror to the last digit, so the right lid is the left one's mirror image
        if e.get("inlaid") and s < 0:
            return _mirror(drawn(-u, v, 1, _mirror(at), _mirror(n)))
        return drawn(u, v, s, at, n)

    def drawn(u, v, s, at, n):
        side, up = _axes(n)
        undone = Matrix.Rotation(math.radians(-CLOSE), 3, side)
        x, y, z = shut_point(e, u, v, s)
        flat = (side * x + up * y) * CM
        out = z * CM + (_surface(tree, at + flat, n) if e.get("inlaid") else 0.0)
        return at - n * shift + undone @ (flat + n * out)

    grid = [[bm.verts.new(point(u, v)) for u in ACROSS] for v in ROWS]
    for low, high in zip(grid, grid[1:]):
        for i in range(len(ACROSS) - 1):
            bm.faces.new((low[i], low[i + 1], high[i + 1], high[i]))


def _bright(name):
    """Whether a palette colour is light enough for the shut eye's dark line to show on it."""
    import common
    rgb = dict(common.PALETTE)[name].lstrip("#")
    return max(int(rgb[i:i + 2], 16) for i in (0, 2, 4)) > 0x50


def _head(ctx):
    """(the head's mesh, a tree of its faces)."""
    from mathutils.bvhtree import BVHTree
    head = next(o for o in ctx._parts if o.name.endswith("_head")).data
    return head, BVHTree.FromPolygons([v.co for v in head.vertices], [list(p.vertices) for p in head.polygons])


def _ring(ctx, seats, e):
    """The palette colour of the head at points on a ring about each of the eyes."""
    import common
    head, tree = _head(ctx)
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


def _lash(fur, e):
    """The swatch of the shut eye's line. e["lash"] is (the dark one, the light one for a lid too dark to show it): swatches of no other part of the
    animal, so that a coat preset can give the line another colour with the lid's (catalog.PAINTS "also"). The dogs have no lash of their own."""
    if "lash" not in e:
        return "rubber"
    dark, light = e["lash"]
    return dark if _bright(fur) else light


def _as_the_head(obj, at, n, shift, tree):
    """Light each face of a lid as the face of the head it shuts over is lit, so a shut lid in dark fur does not stand out as a lighter disc."""
    from mathutils import Matrix
    side = _axes(n)[0]
    shut = Matrix.Rotation(math.radians(CLOSE), 3, side)
    normals = []
    for face in obj.data.polygons:
        _, normal, _, _ = tree.find_nearest(at + shut @ (face.center - (at - n * shift)))
        normals += [(shut.inverted() @ (normal if normal.dot(n) > 0 else -normal)).normalized()] * face.loop_total
        face.use_smooth = True
    obj.data.normals_split_custom_set(normals)


def _fur(ctx, seats, e):
    """{side: the lid's palette colour}. One colour for the pair, the commonest light one round the eyes (a twisted face can put a marking's edge a
    little differently on the two sides), or the commonest of any where the face round the eyes is black (e["any_fur"]); a coat that really differs (e["own_fur"], a patch over one eye) has each lid in the colour round its eye."""
    out = {}
    for seat in seats:
        seen = _ring(ctx, [seat] if e.get("own_fur") else seats, e)
        if not (e.get("own_fur") or e.get("any_fur")):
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
    tree = _head(ctx)[1]
    where = {s: (at, n) for s, at, n in seats}
    middle = (where[1][0] + _mirror(where[-1][0])) / 2
    facing = (where[1][1] + _mirror(where[-1][1])).normalized()
    if e.get("lids_proudest"):                  # a twisted head carries one eye further out than the other: both lids go out as far as that one
        middle += facing * abs((where[1][0] - _mirror(where[-1][0])).dot(facing)) / 2
    for s, name in NAMES.items():
        at, n = (middle, facing) if s > 0 else (_mirror(middle), _mirror(facing))
        _bone(ctx.rig, name, at, n, shift)
        cap = ctx.make(name, lambda bm, s=s, at=at, n=n: _cap(bm, at, n, shift, e, s, tree), _colours(fur[s], _lash(fur[s], e)), [name], sub=0, smooth=False)
        if e.get("lit_as_head"):
            _as_the_head(cap, at, n, shift, tree)


def _colours(fur, lash):
    """The colour of each face in the order _cap makes them: the lash line's strip (the second) is the lash's, the rest the fur's."""
    colours = iter([lash if row == 1 else fur for row in range(len(ROWS) - 1) for _ in ACROSS[1:]])
    return lambda _centre, _normal: next(colours)
