"""The cut view of every walk-through building: with the storeys above hidden, the tops of a storey's walls, columns and mullions are whole and
single. A missing top shows a black hole into the solid, two tops in one place flicker. Standard library only."""
import unittest
from collections import defaultdict

from tests.glbrig import accessor, apply, compose, read, times
from tests.test_outdoor_doors import IDENTITY, MODELS

BUILDINGS = ("GB_SchoolWing_01", "GB_Hospital_01", "GB_UniversityHall_01", "GB_Skyscraper_01")
CEILING = 2.9
IN = 0.004               # how far behind a wall's face its top is looked for
FLAT = 0.0006
BAND = 0.02              # how far under the cut a top is still seen through the gap: mullions and rails stop a little short of it
CELL = 0.5
SHARED = 2e-5            # square metres of one top lying in another that count


def storeys(model):
    """(name, the height of its cut, its triangles) for every storey, without the moving parts; storeys made of the same meshes are given once."""
    doc, binary = read(MODELS / (model + ".glb"))
    meshes = {}

    def triangles(index):
        if index not in meshes:
            meshes[index] = out = []
            for prim in doc["meshes"][index]["primitives"]:
                pts = [apply(IDENTITY, p) for p in accessor(doc, binary, prim["attributes"]["POSITION"])]
                order = [i[0] for i in accessor(doc, binary, prim["indices"])]
                out.extend(tuple(pts[i] for i in order[k:k + 3]) for k in range(0, len(order), 3))
        return meshes[index]

    seen = set()
    for node in doc["nodes"]:
        name = node.get("name", "")
        if not (name.startswith("Storey") and name[6:].isdigit()):
            continue
        held = [node] + [doc["nodes"][c] for c in node.get("children", ())]
        held = [n for n in held if n is node or n.get("name", "").startswith(name + "_")]
        made = tuple(n.get("mesh") for n in held)
        if made in seen:
            continue
        seen.add(made)
        floor = node.get("translation", (0, 0, 0))[1]
        out = []
        for part in held:
            here = compose(part.get("translation", (0, 0, 0)), part.get("rotation", (0, 0, 0, 1)), (1, 1, 1))
            if part is not node:
                here = times(compose(node.get("translation", (0, 0, 0)), (0, 0, 0, 1), (1, 1, 1)), here)
            if "mesh" in part:
                out.extend(tuple((p[0], -p[2], p[1]) for p in (apply(here, q) for q in t)) for t in triangles(part["mesh"]))
        yield name, floor + CEILING, out


def normal(tri):
    (ax, ay, az), (bx, by, bz), (cx, cy, cz) = tri
    u, v = (bx - ax, by - ay, bz - az), (cx - ax, cy - ay, cz - az)
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    length = sum(c * c for c in n) ** 0.5
    return tuple(c / length for c in n) if length > 1e-9 else None


def covers(tri, x, y):
    """How far inside the triangle, seen from above, the point lies (negative: outside)."""
    least = 1.0
    area = (tri[1][0] - tri[0][0]) * (tri[2][1] - tri[0][1]) - (tri[1][1] - tri[0][1]) * (tri[2][0] - tri[0][0])
    for i in range(3):
        a, b = tri[i], tri[(i + 1) % 3]
        side = (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])
        length = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
        least = min(least, side / length if area > 0 else -side / length)
    return least


def area(points):
    return sum(points[i - 1][0] * p[1] - p[0] * points[i - 1][1] for i, p in enumerate(points)) / 2


def overlap(one, other):
    """The corners of what two level triangles share, seen from above."""
    out = [p[:2] for p in one]
    edges = [p[:2] for p in other]
    if area(edges) < 0:
        edges.reverse()
    for i, b in enumerate(edges):
        a = edges[i - 1]
        sides = [(b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) for p in out]
        kept = []
        for n, p in enumerate(out):
            q, before, here = out[n - 1], sides[n - 1], sides[n]
            if (before < 0) != (here < 0):
                t = before / (before - here)
                kept.append((q[0] + (p[0] - q[0]) * t, q[1] + (p[1] - q[1]) * t))
            if here >= 0:
                kept.append(p)
        out = kept
        if not out:
            break
    return out


def height(tri):
    return tri[0][2]


def level(tri):
    return all(abs(p[2] - tri[0][2]) < FLAT for p in tri)


class Tops:
    """The faces looking up at and just under the cut, level or sloping (a handrail's), by the squares of the plan they reach."""

    def __init__(self, tris, z):
        self.cells = defaultdict(list)
        for tri in tris:
            if z - BAND < max(p[2] for p in tri) < z + FLAT:
                n = normal(tri)
                if n and n[2] > 0.1:
                    for i in range(int(min(p[0] for p in tri) // CELL), int(max(p[0] for p in tri) // CELL) + 1):
                        for j in range(int(min(p[1] for p in tri) // CELL), int(max(p[1] for p in tri) // CELL) + 1):
                            self.cells[i, j].append(tri)

    def covered(self, x, y, z):
        """Whether a top at height z or above (IN lower on a slope) lies over the point."""
        for t in self.cells.get((int(x // CELL), int(y // CELL)), ()):
            if covers(t, x, y) > -0.0002:
                n = normal(t)
                if t[0][2] - (n[0] * (x - t[0][0]) + n[1] * (y - t[0][1])) / n[2] > z - 2 * IN:
                    return True
        return False


def open_edges(tris, z):
    """Points just behind the upright faces that end at or just under the cut, with the height they end at."""
    for tri in tris:
        n = normal(tri)
        if not n or abs(n[2]) > 0.01:
            continue
        high = max(p[2] for p in tri)
        top = [p for p in tri if abs(p[2] - high) < FLAT]
        if len(top) != 2 or not z - BAND < high < z + FLAT:
            continue
        (ax, ay, _), (bx, by, _) = top
        for f in (0.0713, 0.5137, 0.9291):
            yield ax + (bx - ax) * f - n[0] * IN, ay + (by - ay) * f - n[1] * IN, high


def faults(tris, z):
    """(places without a top, places with two)."""
    tops = Tops(tris, z)
    missing = {(round(x, 2), round(y, 2)) for x, y, high in open_edges(tris, z) if not tops.covered(x, y, high)}
    double = set()
    for found in tops.cells.values():
        for i, one in enumerate(found):
            for other in found[i + 1:]:
                if level(one) and level(other) and abs(height(one) - height(other)) < FLAT:
                    shared = overlap(one, other)
                    if len(shared) > 2 and abs(area(shared)) > SHARED:
                        double.add(tuple(round(sum(p[k] for p in shared) / len(shared), 2) for k in (0, 1)))
    return sorted(missing), sorted(double)


class CutViews(unittest.TestCase):
    def test_every_wall_top_at_the_cut_is_whole_and_single(self):
        for model in BUILDINGS:
            for name, z, tris in storeys(model):
                with self.subTest(model=model, storey=name):
                    missing, double = faults(tris, z)
                    self.assertEqual(([], []), (missing[:12], double[:12]), f"missing {len(missing)}, doubled {len(double)}")


if __name__ == "__main__":
    unittest.main()
