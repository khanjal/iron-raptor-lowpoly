"""The sleeves of the first-person hands (fp_hands_looks.SLEEVES): closed shells round the forearm of the built skin, each point standing off the skin
along a ray from the arm's axis and weighted as the skin under it, so that the cloth bends with the arm. The skin itself is not changed."""

import math

from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform

import cage_hands
import fp_hands_looks as looks

N = looks.SLEEVE_SIDES


class Under:
    """The skin of one arm as the sleeve sees it from the arm's axis."""

    def __init__(self, frame, skin):
        self.wrist = frame.head("hand_l")
        self.skin = skin
        self.faces = [ids for ids, _p, _r in skin.faces]
        self.tree = BVHTree.FromPolygons(skin.verts, self.faces)

    def axis(self, x):
        """The point of the arm's axis x mm from the wrist."""
        return Vector((self.wrist.x + x / 1000, self.wrist.y, self.wrist.z))

    def surface(self, x, way):
        """The skin's distance from the axis that way at x, and the weights there."""
        start = self.axis(min(max(x, -266), -19))
        at, _normal, face, distance = self.tree.ray_cast(start, way)
        a, b, c = (self.skin.verts[i] for i in self.faces[face])
        shares = barycentric_transform(at, a, b, c, Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))
        return distance, cage_hands.blend([(self.skin.weights[i], max(share, 0.0)) for i, share in zip(self.faces[face], shares)])


def ring(out, under, x, eases):
    """One ring of the sleeve at x, standing eases = (top, thumb side, under, little side) mm off the skin; returns its point numbers."""
    top, thumb, below, little = eases
    row = []
    for k in range(N):
        a = (k + .5) * math.tau / N                        # from the top toward the thumb: a flat face lies on top, where the markers are
        c, s = math.cos(a), math.sin(a)
        way = Vector((0, -s, c))
        distance, weight = under.surface(x, way)
        ease = (top if c > 0 else below) * c * c + (thumb if s > 0 else little) * s * s
        row.append(out.vert(under.axis(x) + way * (distance + ease / 1000), weight))
    return row


def cap(out, row, x, role, back):
    """A fan that closes the ring at x: the back end, or the one inside the mouth."""
    middle = sum((Vector(out.verts[i]) for i in row), Vector()) / N
    weight = out.weights[row[0]] if x > -40 else {"lowerarm_l": 1.0}
    hub = out.vert(middle + Vector((-.002 if back else 0, 0, 0)), weight)
    for k in range(N):
        t = (k + 1) % N
        out.face((hub, row[t], row[k]) if back else (hub, row[k], row[t]), "sleeve", role)


def left_sleeve(frame, skin, rings):
    """The left sleeve as a cage_hands.Skin. rings: (mm along the arm from the wrist, (top, thumb side, under, little side) mm off the skin, color
    role of the band up to the next ring), from the closed back end round the mouth; the ends are closed by a fan."""
    under = Under(frame, skin)
    out = cage_hands.Skin()
    rows = [ring(out, under, x, eases) for x, eases, _role in rings]
    for (low, high), (_x, _ease, role) in zip(zip(rows, rows[1:]), rings):
        for k in range(N):
            t = (k + 1) % N
            out.face((low[k], low[t], high[t]), "sleeve", role)
            out.face((low[k], high[t], high[k]), "sleeve", role)
    cap(out, rows[0], rings[0][0], rings[0][2], back=True)
    cap(out, rows[-1], rings[-1][0], rings[-1][2], back=False)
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
