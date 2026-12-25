"""The animals' eyelids (the dogs first): two bones, eyelid_l and eyelid_r (children of the head), each with a round cap just larger than the eye, in the colour of the
coat round it, a dark line low on it for the shut eye's lashes.

Shutting a lid is a turn about its bone's own +X together with a slide along its own +Y. At rest (open) the lid is turned back inside the head, where
nothing of it shows. Each animal's drawing gives the turn (`turn`, CLOSE if not said), the slide (`lids`, cm), how far behind the eye the bone's head
sits beyond the slide (`pivot`, cm: the lid then rolls down about a point inside the head) and how the slide runs with the turn (`slide`):
    none      the second half of the turn (the dogs: their lid comes out upper rim first, then slides forward);
    "even"    along with the turn, the share of the slide that the turn has done (farm animals and fox);
    "ahead"   p (3 - 2p) of the slide at the share p of the turn, a little past its place before it settles (the cats: a flat lid on a flat face).
The manifest's `eyelids` carries all of it, so that a game can shut them."""

import math

CM = 0.01
CLOSE = -160.0                 # degrees about the bone's +X that shut the eye, unless the drawing says otherwise
NAMES = {1: "eyelid_l", -1: "eyelid_r"}            # by side (+X is the dog's left)
LIFT = 0.05                    # cm a painted eye's shut lid stands off the face
LASH_LIFT = 0.03               # cm more for its lash line, which lies on the lid
WELD = 0.07                    # cm: points of a shut lid closer than this are one, so that none of its triangles is a sliver
SIZE = 1.12                    # the shut cap's radius, as a share of the eye's in every direction
ACROSS = (-1.0, -0.67, -0.34, 0.0, 0.34, 0.67, 1.0)           # the columns, as shares of the radius across
ROWS = (-1.0, -0.45, -0.22, 0.34, 1.0)                        # and the rows, of the radius up; the strip from -0.45 to -0.22 is the lash line


def shut_point(e, u, v, s=1):
    """(across, up, out) of the shut cap's point for a column u and row v, in cm from where the eye sits on the head, for an eye of the drawing e on
    side s: the square of columns and rows drawn into a disc, then into the eye's own outline (its almond and slant), domed just over the eye (over its
    iris too, on an eye that has one), its rim at the face. e["lid_over"] domes a lid further over a wide eye whose rim the flat faces would otherwise
    cut under. An eye that is colour in the head takes only the outline from here (_shell)."""
    rim = e.get("rim", 0.35)
    proud = e.get("dome", 0.55) + (0.55 if e.get("pupil", (0.6, 0.6))[0] else 0.25) + e.get("lid_over", 0.0)
    x, y = u * math.sqrt(1.0 - v * v / 2), v * math.sqrt(1.0 - u * u / 2)
    across = x * (e["w"] + rim) * SIZE
    up = y * (e["h"] + rim) * SIZE * (1.0 - e.get("almond", 0.0) * x * x)
    turn = s * math.radians(e.get("slant", 0.0))
    across, up = across * math.cos(turn) - up * math.sin(turn), across * math.sin(turn) + up * math.cos(turn)
    return across, up, proud * (1.0 - (x * x + y * y) ** 2)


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


def _cap(bm, at, n, shift, e, s):
    """The lid as it lies open: the shut cap turned back about its bone's head, which is `shift` and e["pivot"] behind the eye's seat. Returns each face's
    row. e["skirt"] (cm) puts a wall that deep under the rim, so that no edge of the eye shows under it from the side."""
    from mathutils import Matrix
    side, up = _axes(n)
    undone = Matrix.Rotation(math.radians(-e.get("turn", CLOSE)), 3, side)
    pivot = e.get("pivot", 0.0)

    def point(u, v, sunk=0.0):
        x, y, z = shut_point(e, u, v, s)
        return at - n * (shift + pivot * CM) + undone @ ((side * x + up * y + n * (z - sunk + pivot)) * CM)

    grid = [[bm.verts.new(point(u, v)) for u in ACROSS] for v in ROWS]
    rows = []
    for row, (low, high) in enumerate(zip(grid, grid[1:])):
        for i in range(len(ACROSS) - 1):
            bm.faces.new((low[i], low[i + 1], high[i + 1], high[i]))
            rows.append(row)
    if e.get("skirt"):
        _wall(bm, grid, point, e["skirt"], rows)
    return rows


def _wall(bm, grid, point, depth, rows):
    """A wall `depth` cm deep under the cap's rim, its faces in the lid's own colour."""
    rim = [(0, i) for i in range(len(ACROSS) - 1)] + [(j, len(ACROSS) - 1) for j in range(len(ROWS) - 1)]
    rim += [(len(ROWS) - 1, i) for i in range(len(ACROSS) - 1, 0, -1)] + [(j, 0) for j in range(len(ROWS) - 1, 0, -1)]
    low = [bm.verts.new(point(ACROSS[i], ROWS[j], depth)) for j, i in rim]
    for k, (j, i) in enumerate(rim):
        after = (k + 1) % len(rim)
        bm.faces.new((grid[j][i], low[k], low[after], grid[rim[after][0]][rim[after][1]]))
        rows.append(0)


def _planes(head, at, n):
    """The faces of the head that look the way the eye does, flat neighbours as one, as triangles: (corners, normal)."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(head)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.1), verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.normal_update()
    out = [([v.co.copy() for v in f.verts], f.normal.copy()) for f in bm.faces
           if f.normal.dot(n) > 0.2 and abs((f.calc_center_median() - at).dot(n)) < 0.04]
    bm.free()
    return out


def _inside(p, a, b):
    """Positive where p is left of the edge from a to b."""
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def _clipped(polygon, cell):
    """The part of a flat polygon inside a convex cell, both as (across, up) points, the cell's anticlockwise."""
    for start, end in zip(cell, cell[1:] + cell[:1]):
        kept = []
        for p, q in zip(polygon, polygon[1:] + polygon[:1]):
            a, b = _inside(p, start, end), _inside(q, start, end)
            if a >= 0:
                kept.append(p)
            if (a >= 0) != (b >= 0):
                t = a / (a - b)
                kept.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        polygon = kept
        if not polygon:
            break
    return polygon


def _area(polygon):
    return sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(polygon, polygon[1:] + polygon[:1])) / 2


def _hull(points):
    """The convex outline round flat points, anticlockwise."""
    from mathutils.geometry import convex_hull_2d
    hull = [points[i] for i in convex_hull_2d(points)]
    return hull if _area(hull) > 0 else hull[::-1]


def _cut(faces, grid):
    """The head's flat faces cut by the eye's outline, and again by each column of the lash line that lies on them: (row, part, corners, normal) for each
    piece with an area. Row 0 is the lid, row 1 the lash line."""
    outline = _hull([p for line in grid for p in line])
    low, high = grid[1], grid[2]
    cells = [(0, outline)] + [(1, [low[i], low[i + 1], high[i + 1], high[i]]) for i in range(len(ACROSS) - 1)]
    for row, cell in cells:
        for flat, corners, normal in faces:
            part = _clipped(flat, cell)
            if len(part) >= 3 and _area(part) >= 1e-7:
                yield row, part, corners, normal


def _welded(made, p):
    """The key of a point already made within WELD of p, or p itself."""
    return next((q for q in made if math.dist(p, q) < WELD * CM), p)


def _shell(bm, at, n, shift, e, s, planes):
    """The lid of an eye that is colour in the head, as it lies open: shut, it is the head's own faces within the eye's outline, lifted LIFT off them, so
    nothing of it cuts through the face and it is lit as the face is. Returns each face's row. The right lid is the left one's mirror image."""
    from mathutils import Matrix
    if s < 0:
        rows = _shell(bm, _mirror(at), _mirror(n), shift, e, 1, (planes[1], planes[0]))
        for v in bm.verts:
            v.co.x = -v.co.x
        import bmesh
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        return rows
    side, up = _axes(n)
    undone = Matrix.Rotation(math.radians(-e.get("turn", CLOSE)), 3, side)
    grid = [[tuple(c * CM for c in shut_point(e, u, v, s)[:2]) for u in ACROSS] for v in ROWS]
    made, rows = {}, []

    def vert(row, corners, normal, p):
        key = row, _welded([q for layer, q in made if layer == row], p)
        if key not in made:
            flat = at + side * p[0] + up * p[1]
            on = flat + n * ((corners[0] - flat).dot(normal) / n.dot(normal) + (LIFT + row * LASH_LIFT) * CM)
            made[key] = bm.verts.new(at - n * shift + undone @ (on - at))
        return made[key]

    faces = [([((c - at).dot(side), (c - at).dot(up)) for c in corners], corners, normal) for corners, normal in planes[0]]
    for row, part, corners, normal in _cut(faces, grid):
        verts = list(dict.fromkeys(vert(row, corners, normal, p) for p in part))
        if len(verts) > 2 and bm.faces.get(verts) is None:
            bm.faces.new(verts)
            rows.append(row)
    return rows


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


def _note(bone, shift, e):
    """What the manifest says of a lid's bone (common._eyelids)."""
    bone["turn"], bone["slide"] = e.get("turn", CLOSE), shift
    if e.get("pivot"):
        bone["pivot"] = e["pivot"] * CM
    if e.get("slide"):
        bone["law"] = e["slide"]


def make(ctx, seats, e):
    """The pair of lids on the eyes' seats ((side, point, normal), as pet_shapes._seats gives them). The two lids mirror each other: they sit
    half way between the left eye's seat and the right one's mirrored. e["lids"] is the slide, in cm (see the top of this file)."""
    shift = e["lids"] * CM
    fur = _fur(ctx, seats, e)
    head = _head(ctx)[0]
    where = {s: (at, n) for s, at, n in seats}
    middle = (where[1][0] + _mirror(where[-1][0])) / 2
    facing = (where[1][1] + _mirror(where[-1][1])).normalized()
    if e.get("lids_proudest"):                  # a twisted head carries one eye further out than the other: both lids go out as far as that one
        middle += facing * abs((where[1][0] - _mirror(where[-1][0])).dot(facing)) / 2
    for s, name in NAMES.items():
        at, n = (middle, facing) if s > 0 else (_mirror(middle), _mirror(facing))
        _bone(ctx.rig, name, at, n, shift + e.get("pivot", 0.0) * CM)
        _note(ctx.rig.data.bones[name], shift, e)
        rows = []
        if e.get("inlaid"):
            planes = _planes(head, at, n), _planes(head, _mirror(at), _mirror(n))          # this lid's side and the other
            build = lambda bm, s=s, at=at, n=n, rows=rows, planes=planes: rows.extend(_shell(bm, at, n, shift, e, s, planes))
        else:
            build = lambda bm, s=s, at=at, n=n, rows=rows: rows.extend(_cap(bm, at, n, shift, e, s))
        ctx.make(name, build, _colours(rows, fur[s], _lash(fur[s], e)), [name], sub=0, smooth=False)


def _colours(rows, fur, lash):
    """The colour of each face in the order the lid's faces were made (`rows`, filled as they are): the lash line's strip (the second) is the lash's."""
    colours = (lash if row == 1 else fur for row in rows)
    return lambda _centre, _normal: next(colours)
