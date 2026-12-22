"""No furniture face looks into its own part: engines that cull back faces would show a hole there."""
import unittest

from tests.test_furniture_hinges import ROOT, add, dot, furniture_ids, sub, triangles

OUT = 2e-5      # m: the ray starts this far in front of its face


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def key(p):
    return tuple(round(c, 5) for c in p)


def edges(tri):
    k = [key(p) for p in tri]
    return [tuple(sorted((k[i], k[(i + 1) % 3]))) for i in range(3)]


def closed_parts(tris):
    """Groups of triangles joined edge to edge, keeping those with no open edge (each a closed shell)."""
    by_edge = {}
    for i, tri in enumerate(tris):
        for e in edges(tri):
            by_edge.setdefault(e, []).append(i)
    seen = set()
    for start in range(len(tris)):
        if start in seen:
            continue
        group, todo, shut = [], [start], True
        seen.add(start)
        while todo:
            i = todo.pop()
            group.append(tris[i])
            for e in edges(tris[i]):
                shut = shut and len(by_edge[e]) % 2 == 0
                fresh = [j for j in by_edge[e] if j not in seen]
                seen.update(fresh)
                todo.extend(fresh)
        if shut:
            yield group


def hits(origin, way, tri):
    a, b, c = tri
    e1, e2 = sub(b, a), sub(c, a)
    h = cross(way, e2)
    det = dot(e1, h)
    if abs(det) < 1e-12:
        return False
    s = sub(origin, a)
    u = dot(s, h) / det
    q = cross(s, e1)
    v = dot(way, q) / det
    return u >= 0 and v >= 0 and u + v <= 1 and dot(e2, q) / det > 0


def buried(shell, start, way):
    """Whether a ray from start crosses the shell an odd number of times, so it starts inside."""
    return sum(hits(start, way, other) for other in shell) % 2 == 1


def inward(shell):
    """The triangles of a closed shell that are inside out: the front looks into the shell and the back is open air.
    (A face buried on both sides, like the two ends of a bent rod that meets itself, is never seen.)"""
    bad = []
    for tri in shell:
        n = cross(sub(tri[1], tri[0]), sub(tri[2], tri[0]))
        size = dot(n, n) ** 0.5
        if size < 1e-9:
            continue
        n = tuple(c / size for c in n)
        mid = tuple((tri[0][k] * 0.5 + tri[1][k] * 0.3 + tri[2][k] * 0.2) for k in range(3))
        way = add(n, (0.0137, 0.0071, 0.0113))            # off the axes, so the ray does not run along edges
        front = buried(shell, add(mid, tuple(c * OUT for c in n)), way)
        if front and not buried(shell, add(mid, tuple(-c * OUT for c in n)), tuple(-c for c in way)):
            bad.append(mid)
    return bad


class Faces(unittest.TestCase):
    def test_no_face_is_inside_out(self):
        for model in furniture_ids():
            mesh = triangles(ROOT / "site" / "models" / f"{model}.glb", ())
            with self.subTest(model=model):
                bad = [p for shell in closed_parts(mesh[""]) for p in inward(shell)]
                first = [round(c, 3) for c in bad[0]] if bad else []
                self.assertEqual(len(bad), 0, f"faces that look into their own part, the first at {first}")


if __name__ == "__main__":
    unittest.main()
