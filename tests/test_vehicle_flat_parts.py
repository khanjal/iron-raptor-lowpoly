"""Nothing flat floats on a vehicle: a lamp, a bar or a disc that stands proud has sides back to what carries it.

In a flat piece (triangles joined by shared corners, all in one plane) every triangle must have two corners within 1.6 mm of some
other piece, or inside one: it is held along an edge (a pane of glass in its seal, a shard of broken glass along its base).
"""
import unittest
from collections import defaultdict

from tests.test_furniture_hinges import ROOT, triangles
from tests.test_vehicle_seams import cross, dot, hit, minus, vehicles_all

REACH = 0.0016
CELL = 0.1
MARGIN = 0.05                        # m: a piece this close to a corner may be one the corner lies inside
SKEW = (0.5312, 0.3571, 0.7681)     # a direction that runs along no face


def key(p):
    return tuple(round(c, 4) for c in p)


def pieces(tris):
    """The triangles grouped into pieces that share corners."""
    parent = {}

    def find(a):
        while parent.setdefault(a, a) != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for a, b, c in tris:
        parent[find(key(b))] = find(key(a))
        parent[find(key(c))] = find(key(a))
    out = defaultdict(list)
    for tri in tris:
        out[find(key(tri[0]))].append(tri)
    return list(out.values())


def normal(tri):
    n = cross(minus(tri[1], tri[0]), minus(tri[2], tri[0]))
    length = dot(n, n) ** 0.5
    return (n, length) if length > 1e-9 else (n, 0.0)


def flat(piece):
    n, length = max((normal(t) for t in piece), key=lambda pair: pair[1])
    return length > 0 and all(abs(dot(minus(p, piece[0][0]), n)) / length < 2e-4 for t in piece for p in t)


def distance(p, tri):
    """From a point to a triangle."""
    a, b, c = tri
    n, length = normal(tri)
    if length:
        h = dot(minus(p, a), n) / length
        foot = tuple(p[i] - h * n[i] / length for i in range(3))
        if all(dot(cross(minus(v, u), minus(foot, u)), n) >= 0 for u, v in ((a, b), (b, c), (c, a))):
            return abs(h)
    best = 1e9
    for u, v in ((a, b), (b, c), (c, a)):
        uv = minus(v, u)
        t = max(0.0, min(1.0, dot(minus(p, u), uv) / (dot(uv, uv) or 1.0)))
        gap = tuple(p[i] - u[i] - t * uv[i] for i in range(3))
        best = min(best, dot(gap, gap) ** 0.5)
    return best


def cells(tri):
    spans = [range(int((min(p[i] for p in tri) - MARGIN) // CELL), int((max(p[i] for p in tri) + MARGIN) // CELL) + 1) for i in range(3)]
    return ((x, y, z) for x in spans[0] for y in spans[1] for z in spans[2])


def middle(piece):
    corners = {key(p): p for t in piece for p in t}.values()
    return tuple(sum(p[k] for p in corners) / len(corners) for k in range(3))


def same_outline(a, b):
    """Whether every corner of each piece is within 5 mm of a corner of the other."""
    one, other = ({key(p): p for t in piece for p in t}.values() for piece in (a, b))
    return all(min(dot(minus(p, q), minus(p, q)) for q in ys) < 0.005 ** 2 for xs, ys in ((one, other), (other, one)) for p in xs)


def twins(all_pieces):
    """{piece: the pieces that are its other face}: a sheet seen from both sides is one sheet, and does not hold itself up."""
    middles = [middle(piece) for piece in all_pieces]
    by_middle = defaultdict(list)
    for i, m in enumerate(middles):
        by_middle[tuple(int(c // CELL) for c in m)].append(i)
    out = {}
    for i, m in enumerate(middles):
        close = (j for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1)
                 for j in by_middle.get(tuple(int(c // CELL) + d for c, d in zip(m, (dx, dy, dz))), ()))
        out[i] = {j for j in close if flat(all_pieces[j]) and same_outline(all_pieces[i], all_pieces[j])}
    return out


def held(p, mine, near, all_pieces):
    """Whether a corner touches a piece other than those in `mine`, or lies inside one; near is the (piece, triangle)s of its cell."""
    if any(j not in mine and distance(p, tri) <= REACH for j, tri in near):
        return True
    return any(sum(hit(p, SKEW, tri) is not None for tri in all_pieces[j]) % 2 for j in {j for j, _ in near} - mine)


def floating(asset):
    """The middles of the flat pieces of a vehicle that touch nothing round their edge."""
    tris = [t for part in triangles(ROOT / "site" / asset["glb"], set(asset.get("parts") or {})).values() for t in part]
    grid = defaultdict(list)
    all_pieces = pieces(tris)
    for i, piece in enumerate(all_pieces):
        for tri in piece:
            for cell in cells(tri):
                grid[cell].append((i, tri))
    found, same = [], twins(all_pieces)
    for i, piece in enumerate(all_pieces):
        if not flat(piece):
            continue
        mine = same[i] | {i}
        if any(sum(held(p, mine, grid[tuple(int(c // CELL) for c in p)], all_pieces) for p in tri) < 2 for tri in piece):
            found.append(tuple(round(c, 2) for c in middle(piece)))
    return found


class VehicleFlatParts(unittest.TestCase):
    def test_no_flat_piece_floats(self):
        for asset in vehicles_all():
            with self.subTest(asset["id"]):
                self.assertEqual(floating(asset), [])


if __name__ == "__main__":
    unittest.main()
