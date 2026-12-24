"""The sleeves of the first-person hands (fp_hands_looks.CLOTH): closed shells round the forearm of the built skin, each point standing off the skin
along a ray from the arm's axis and weighted as the skin under it, so that the cloth bends with the arm. The skin itself is not changed."""

import math

from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform

import cage_hands
import fp_hands_looks as looks

N = looks.SLEEVE_SIDES


def left_sleeve(frame, skin, rings):
    """The left sleeve as a cage_hands.Skin. rings: (mm along the arm from the wrist, (top, thumb side, under, little side) mm off the skin, color
    role of the band up to the next ring), from the closed back end round the mouth; the ends are closed by a fan."""
    wrist = frame.head("hand_l")
    faces = [ids for ids, _p, _r in skin.faces]
    tree = BVHTree.FromPolygons(skin.verts, faces)
    out, rows = cage_hands.Skin(), []

    def under(x, way):
        """The skin's distance from the axis that way at x, and the weights there."""
        start = Vector((wrist.x + min(max(x, -266), -19) / 1000, wrist.y, wrist.z))
        at, _normal, face, distance = tree.ray_cast(start, way)
        a, b, c = (skin.verts[i] for i in faces[face])
        shares = barycentric_transform(at, a, b, c, Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))
        return distance, cage_hands.blend([(skin.weights[i], max(share, 0.0)) for i, share in zip(faces[face], shares)])

    for x, (top, thumb, below, little), _role in rings:
        row = []
        for k in range(N):
            a = (k + .5) * math.tau / N                    # from the top toward the thumb: a flat face lies on top, where the markers are
            c, s = math.cos(a), math.sin(a)
            way = Vector((0, -s, c))
            distance, weight = under(x, way)
            ease = (top if c > 0 else below) * c * c + (thumb if s > 0 else little) * s * s
            row.append(out.vert(Vector((wrist.x + x / 1000, wrist.y, wrist.z)) + way * (distance + ease / 1000), weight))
        rows.append(row)
    for (low, high), (_x, _ease, role) in zip(zip(rows, rows[1:]), rings):
        for k in range(N):
            t = (k + 1) % N
            out.face((low[k], low[t], high[t]), "sleeve", role)
            out.face((low[k], high[t], high[k]), "sleeve", role)
    for row, (x, _ease, role), first in ((rows[0], rings[0], True), (rows[-1], rings[-1], False)):
        middle = sum((Vector(out.verts[i]) for i in row), Vector()) / N
        hub = out.vert(middle + Vector((-.002 if first else 0, 0, 0)), out.weights[row[0]] if x > -40 else {"lowerarm_l": 1.0})
        for k in range(N):
            t = (k + 1) % N
            out.face((hub, row[t], row[k]) if first else (hub, row[k], row[t]), "sleeve", role)
    if cage_hands.volume(out) < 0:
        out.faces = [(ids[::-1], part, role) for ids, part, role in out.faces]
    out.verts = [Vector(v) for v in out.verts]
    return out


def sleeves(frame, skins):
    """{side: Skin} for a look that wears one, else {}; the right mirrors the left."""
    rings = frame.look.get("sleeve")
    if not rings:
        return {}
    left = left_sleeve(frame, skins["l"], rings)
    right = cage_hands.mirrored(left)
    right.verts = [Vector(v) for v in right.verts]
    return {"l": left, "r": right}
