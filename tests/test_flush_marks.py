"""Print, paint and labels are colour in the surface, not blocks standing on it: read from the exported GLBs, without Blender.

A mark is one connected patch of a listed colour. Where it has an edge (a flat mark), every point of the edge must lie on or within 2 mm of
another colour; where it is closed (a solid), every one of its corners must.
"""
import json
import struct
import unittest
from collections import Counter
from math import acos, pi
from pathlib import Path

from tools import paints

MODELS = Path(__file__).resolve().parents[1] / "site" / "models"
LIMIT = 0.002

# model -> the colours of what is printed, painted or stuck on it
MARKS = {
    "GD_Doll_01": ("black", "pink"),
    "GD_PicnicBasket_01": ("paint_white",),
    "GD_BookStack_01": ("paint_yellow",),
    "GD_BulletinBoard_01": ("paper", "paint_yellow", "fabric_pink"),
    "GD_NewspaperClippings_01": ("black", "fabric_grey"),
    "GD_FireExtinguisher_01": ("horn_cream",),
    "GD_Lunchbox_01": ("horn_cream",),
    "GH_Mug_01": ("horn_cream",),
    "GD_Suitcase_01": ("label_red",),
    "GD_ToyBlocks_01": ("paint_white",),
    "GD_FirstAidKit_01": ("cloth_red",),
    "GD_Doormat_01": ("fabric_mustard",),
    "GD_HandLetteredSign_01": ("black", "cloth_red"),
    "GD_TinfoilPane_01": ("fabric_grey",),
}


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _along(a, edge, t):
    return (a[0] + edge[0] * t, a[1] + edge[1] * t, a[2] + edge[2] * t)


def _to_segment(p, a, b):
    ab = _sub(b, a)
    t = max(0.0, min(1.0, _dot(_sub(p, a), ab) / (_dot(ab, ab) or 1.0)))
    d = _sub(p, _along(a, ab, t))
    return _dot(d, d) ** 0.5


def _distance(p, tri):
    """From a point to a triangle: to its plane where the point is over the face, else to the nearest side."""
    a, b, c = tri
    u, v, w = _sub(b, a), _sub(c, a), _sub(p, a)
    uu, uv, vv, wu, wv = _dot(u, u), _dot(u, v), _dot(v, v), _dot(w, u), _dot(w, v)
    det = uu * vv - uv * uv
    if det > 1e-18:
        s, t = (vv * wu - uv * wv) / det, (uu * wv - uv * wu) / det
        if s >= 0 and t >= 0 and s + t <= 1:
            d = _sub(w, (u[0] * s + v[0] * t, u[1] * s + v[1] * t, u[2] * s + v[2] * t))
            return _dot(d, d) ** 0.5
    return min(_to_segment(p, a, b), _to_segment(p, b, c), _to_segment(p, c, a))


def _turned(q, v):
    """v turned by the quaternion (x, y, z, w)."""
    x, y, z, w = q
    tx, ty, tz = 2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0])
    return (v[0] + w * tx + y * tz - z * ty, v[1] + w * ty + z * tx - x * tz, v[2] + w * tz + x * ty - y * tx)


def triangles(path):
    """[(swatch, three points)] of a GLB, each node in its place."""
    raw = path.read_bytes()
    length = struct.unpack_from("<I", raw, 12)[0]
    doc, blob = json.loads(raw[20:20 + length]), raw[20 + length + 8:]
    nodes = doc.get("nodes", [])
    out = []

    def walk(i, chain):
        node = nodes[i]
        chain = [node] + chain
        for prim in doc["meshes"][node["mesh"]]["primitives"] if "mesh" in node else []:
            pos = paints.read_column(doc, blob, path, prim["attributes"]["POSITION"])
            uv = paints.read_column(doc, blob, path, prim["attributes"]["TEXCOORD_0"])
            points = [tuple(pos[k * 3:k * 3 + 3]) for k in range(len(pos) // 3)]
            for step in chain:
                s, q, t = step.get("scale", (1, 1, 1)), step.get("rotation", (0, 0, 0, 1)), step.get("translation", (0, 0, 0))
                points = [tuple(a + b for a, b in zip(_turned(q, [p[0] * s[0], p[1] * s[1], p[2] * s[2]]), t)) for p in points]
            idx = paints.read_column(doc, blob, path, prim["indices"]) if "indices" in prim else range(len(points))
            for k in range(0, len(idx) - 2, 3):
                corner = idx[k]
                swatch = int(uv[corner * 2] * paints.GRID) + paints.GRID * int(uv[corner * 2 + 1] * paints.GRID)
                out.append((swatch, tuple(points[j] for j in idx[k:k + 3])))
        for child in node.get("children", []):
            walk(child, chain)

    for root in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        walk(root, [])
    return out


def _key(p):
    return tuple(round(c, 5) for c in p)


def patches(tris):
    """The triangles grouped into connected patches (shared corners)."""
    parent = {}

    def find(k):
        while parent.setdefault(k, k) != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k

    for tri in tris:
        for p in tri[1:]:
            parent[find(_key(p))] = find(_key(tri[0]))
    out = {}
    for tri in tris:
        out.setdefault(find(_key(tri[0])), []).append(tri)
    return list(out.values())


def _surrounded(p, patch):
    """Whether the patch goes all round a point of it: a corner that only looks like an edge because a neighbour's side passes through it."""
    total = 0.0
    for tri in patch:
        keys = [_key(q) for q in tri]
        if p in keys:
            here = keys.index(p)
            u, v = _sub(tri[here - 1], tri[here]), _sub(tri[here - 2], tri[here])
            total += acos(max(-1.0, min(1.0, _dot(u, v) / ((_dot(u, u) * _dot(v, v)) ** 0.5 or 1.0))))
        elif any(_to_segment(p, tri[i - 1], tri[i]) < 2e-5 for i in range(3)):
            total += pi
    return total > 2 * pi - 0.02


def stands_off(patch, others):
    """How far the patch's edge (or, for a solid, its corners) is from the nearest other colour, at worst."""
    edges = Counter(frozenset((_key(tri[i - 1]), _key(tri[i]))) for tri in patch for i in range(3))
    points = {p for edge, n in edges.items() if n == 1 for p in edge} or {_key(p) for tri in patch for p in tri}
    worst = 0.0
    for p in points:
        near = [t for t in others if all(min(c[i] for c in t) - LIMIT * 5 <= p[i] <= max(c[i] for c in t) + LIMIT * 5 for i in range(3))]
        off = min((_distance(p, t) for t in near), default=LIMIT * 5)
        if off > worst and not (off > LIMIT and _surrounded(p, patch)):
            worst = off
    return worst


class FlushMarks(unittest.TestCase):
    def test_marks_lie_on_the_surface_they_mark(self):
        names = [name for name, _ in paints.palette_entries()]
        for model, colours in MARKS.items():
            tris = triangles(MODELS / f"{model}.glb")
            for colour in colours:
                swatch = names.index(colour)
                mine = [t for s, t in tris if s == swatch]
                others = [t for s, t in tris if s != swatch]
                with self.subTest(model=model, colour=colour):
                    self.assertTrue(mine, "no such colour on the model")
                    off = max(stands_off(patch, others) for patch in patches(mine))
                    self.assertLessEqual(off, LIMIT, f"a mark stands {off * 1000:.1f} mm off the surface")


if __name__ == "__main__":
    unittest.main()
