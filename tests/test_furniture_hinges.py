"""Furniture doors and lids hang on their bodies, and drawers stay in their cases.

A hinge turns about the part's pivot, so the distance from a point on that line to the body and to the part is the same at every angle:
measuring along the line in the exported GLB covers the whole swing.
"""
import json
import struct
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EDGE_GAP = 0.003        # m: between a hinged edge and the body, anywhere along it
SAMPLES = 25
END_MARGIN = 0.02       # m: a part's corners may be rounded
ON_LINE = 0.0006        # m: a hinge's knuckle has its middle on the line
DRAWER_KEPT = 0.25      # the share of a drawer's box that stays in the case at full travel


def every_piece():
    manifest = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
    return [a for a in manifest["assets"] if a["type"].startswith("furniture")]


def furniture_ids():
    return [a["id"] for a in every_piece()]


def furniture():
    """The pieces with moving parts."""
    return [a for a in every_piece() if a.get("parts")]


def read_glb(path):
    data = path.read_bytes()
    length = struct.unpack_from("<I", data, 12)[0]
    return json.loads(data[20:20 + length]), data[28 + length:]


def accessor(doc, blob, index):
    acc = doc["accessors"][index]
    view = doc["bufferViews"][acc["bufferView"]]
    fmt, size = {5126: ("f", 4), 5125: ("I", 4), 5123: ("H", 2), 5121: ("B", 1)}[acc["componentType"]]
    width = {"SCALAR": 1, "VEC3": 3}[acc["type"]]
    start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    stride = view.get("byteStride", size * width)
    return [struct.unpack_from(f"<{width}{fmt}", blob, start + i * stride) for i in range(acc["count"])]


def rotate(q, v):
    x, y, z, w = q
    tx, ty, tz = 2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0])
    return (v[0] + w * tx + y * tz - z * ty, v[1] + w * ty + z * tx - x * tz, v[2] + w * tz + x * ty - y * tx)


def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def triangles(path, roles):
    """{role or "": the triangles in model space}; everything that is not a moving part is the body, under ""."""
    doc, blob = read_glb(path)
    out = {"": []}

    def walk(index, place, owner):
        node = doc["nodes"][index]
        here = lambda v: place(add(rotate(node.get("rotation", (0, 0, 0, 1)), v), node.get("translation", (0, 0, 0))))
        owner = node.get("name") if node.get("name") in roles else owner
        for prim in doc["meshes"][node["mesh"]]["primitives"] if "mesh" in node else []:
            points = [here(v) for v in accessor(doc, blob, prim["attributes"]["POSITION"])]
            order = [i[0] for i in accessor(doc, blob, prim["indices"])]
            out.setdefault(owner, []).extend(tuple(points[i] for i in order[k:k + 3]) for k in range(0, len(order), 3))
        for child in node.get("children", []):
            walk(child, here, owner)

    for root in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        walk(root, lambda v: v, "")
    return out


def to_segment(p, a, b):
    ab = sub(b, a)
    t = max(0.0, min(1.0, dot(sub(p, a), ab) / (dot(ab, ab) or 1.0)))
    d = sub(p, add(a, (ab[0] * t, ab[1] * t, ab[2] * t)))
    return dot(d, d) ** 0.5


def to_triangle(p, tri):
    a, b, c = tri
    u, v, w = sub(b, a), sub(c, a), sub(p, a)
    uu, uv, vv, wu, wv = dot(u, u), dot(u, v), dot(v, v), dot(w, u), dot(w, v)
    det = uu * vv - uv * uv
    if det > 1e-14:
        s, t = (vv * wu - uv * wv) / det, (uu * wv - uv * wu) / det
        if s >= 0 and t >= 0 and s + t <= 1:
            d = sub(w, (u[0] * s + v[0] * t, u[1] * s + v[1] * t, u[2] * s + v[2] * t))
            return dot(d, d) ** 0.5
    return min(to_segment(p, a, b), to_segment(p, b, c), to_segment(p, c, a))


def near(p, tris, reach=0.02):
    best = reach
    for tri in tris:
        if all(min(c[k] for c in tri) - reach < p[k] < max(c[k] for c in tri) + reach for k in range(3)):
            best = min(best, to_triangle(p, tri))
    return best


def on_line(tris, pivot, k):
    """The places along axis k where a mesh has a corner on the hinge line."""
    others = [i for i in range(3) if i != k]
    return {round(c[k], 3) for tri in tris for c in tri if all(abs(c[i] - pivot[i]) < ON_LINE for i in others)}


def case_front(body, drawer):
    """How far forward (+z) the body reaches around a drawer: its front face, or the lip of its opening."""
    x0, x1 = min(c[0] for tri in drawer for c in tri) - 0.03, max(c[0] for tri in drawer for c in tri) + 0.03
    y0, y1 = min(c[1] for tri in drawer for c in tri) + 0.02, max(c[1] for tri in drawer for c in tri) - 0.02
    return max(c[2] for tri in body for c in tri
               if min(v[0] for v in tri) < x1 and max(v[0] for v in tri) > x0 and min(v[1] for v in tri) < y1 and max(v[1] for v in tri) > y0)


def is_drawer(part):
    """Whether a part slides out of a case. A desk top that slides straight up is none: tests.test_standing_desks looks after those."""
    return part["kind"] == "slide" and not part["axis"][1]


def drawer_kept(body, drawer, travel):
    """The share of a drawer's run inside the case that is still inside when it is pulled out by `travel`."""
    front = case_front(body, drawer)
    back = min(c[2] for tri in drawer for c in tri)                      # drawers come out towards +z
    return (front - (back + abs(travel))) / (front - back)


class Hinges(unittest.TestCase):
    def test_doors_and_lids_hang_on_the_body(self):
        for asset in furniture():
            mesh = triangles(ROOT / "site" / "models" / f"{asset['id']}.glb", asset["parts"])
            for role, part in asset["parts"].items():
                if part["kind"] != "hinge":
                    continue
                with self.subTest(model=asset["id"], part=role):
                    k = max(range(3), key=lambda i: abs(part["axis"][i]))
                    pivot = part["pivot"]
                    along = [c[k] for tri in mesh[role] for c in tri]
                    lo, hi = min(along) + END_MARGIN, max(along) - END_MARGIN
                    worst = 0.0
                    for i in range(SAMPLES):
                        point = list(pivot)
                        point[k] = lo + (hi - lo) * i / (SAMPLES - 1)
                        worst = max(worst, near(point, mesh[""]) + near(point, mesh[role]))
                    self.assertLessEqual(worst, EDGE_GAP, "a gap along the hinge edge")
                    self.assertGreaterEqual(len(on_line(mesh[""], pivot, k)), 2, "no hinge on the body")
                    self.assertGreaterEqual(len(on_line(mesh[role], pivot, k)), 2, "no hinge on the door")

    def test_drawers_stay_in_their_cases(self):
        for asset in furniture():
            mesh = triangles(ROOT / "site" / "models" / f"{asset['id']}.glb", asset["parts"])
            for role, part in asset["parts"].items():
                if not is_drawer(part):
                    continue
                with self.subTest(model=asset["id"], part=role):
                    self.assertGreaterEqual(drawer_kept(mesh[""], mesh[role], part["limit"]), DRAWER_KEPT)

    def test_a_drawer_that_has_left_its_case_is_caught(self):
        asset, role, part = next((a, r, p) for a in furniture() for r, p in a["parts"].items() if is_drawer(p))
        mesh = triangles(ROOT / "site" / "models" / f"{asset['id']}.glb", asset["parts"])
        out = [[(x, y, z + abs(part["limit"])) for x, y, z in tri] for tri in mesh[role]]
        self.assertLess(drawer_kept(mesh[""], out, part["limit"]), DRAWER_KEPT)


if __name__ == "__main__":
    unittest.main()
