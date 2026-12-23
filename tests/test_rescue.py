"""The US ambulances and the pumper in site/: round arches clear of the tyres, nothing hanging loose, lamp colours by side and end, doors that
swing clear, no cross on any ambulance, and the triangle budgets.

The GLBs are read in Blender's axes: x the driver's side, -y forward, z up.
"""
import json
import math
import struct
import unittest

from tests.test_furniture_hinges import ROOT, accessor, add, read_glb, rotate, triangles

MODELS = ROOT / "site" / "models"
BUDGET = {"GV_Ambulance_TypeI_01": 9000, "GV_Ambulance_TypeII_01": 9000, "GV_Ambulance_TypeIII_01": 9000, "GV_Fire_Pumper_01": 10000}
SECOND = {"GV_Fire_Ladder_01": 14000, "GV_Fire_Tanker_01": 10000, "GV_Fire_Brush_01": 6000, "GV_Fire_Chief_01": 6000,
          "GV_Ambulance_Classic_01": 7000, "GV_Fire_Classic_01": 7000}
AMBULANCES = ("GV_Ambulance_White_01", "GV_Ambulance_TypeI_01", "GV_Ambulance_TypeII_01", "GV_Ambulance_TypeIII_01")
NODES = {"Light_L", "Light_R", "Light_C", "Light_Rear_L", "Light_Rear_R", "Light_Rear_C"}
TOUCH = 0.004                                       # m: parts this close hold on to each other


def manifest():
    doc = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
    return {a["id"]: a for a in doc["assets"]}


def sidecar(aid):
    return json.loads((MODELS / f"{aid}.interactions.json").read_text(encoding="utf-8"))


def model(aid):
    """{node: triangles}, "" the body."""
    roles = set(sidecar(aid)["parts"])
    found = triangles(MODELS / f"{aid}.glb", roles)
    return {name: [tuple((p[0], -p[2], p[1]) for p in tri) for tri in tris] for name, tris in found.items()}


def arch_gap(parts, wheel):
    """The nearest body point to a wheel's axle, above it and in the side wall the tyre stands in, less the tyre's radius."""
    points = [p for tri in parts[wheel] for p in tri]
    side = 1 if sum(p[0] for p in points) > 0 else -1
    zs, ys = [p[2] for p in points], [p[1] for p in points]
    radius, z, y = (max(zs) - min(zs)) / 2, (max(zs) + min(zs)) / 2, (max(ys) + min(ys)) / 2
    face = max(side * p[0] for p in points)
    near = [math.hypot(p[1] - y, p[2] - z) for name, tris in parts.items() if not name.startswith("Wheel")
            for tri in tris for p in tri if face - 0.02 < side * p[0] < face + 0.04 and p[2] > z + 0.1 and abs(p[1] - y) < radius + 0.2]
    return min(near) - radius


def loose(tris):
    """The number of separate groups the body's pieces make, pieces whose boxes touch counting as one."""
    boxes = []
    for tri in tris:
        boxes.append([min(p[i] for p in tri) - TOUCH / 2 for i in range(3)] + [max(p[i] for p in tri) + TOUCH / 2 for i in range(3)])
    parent = list(range(len(boxes)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    order = sorted(range(len(boxes)), key=lambda i: boxes[i][0])
    live = []
    for i in order:
        a = boxes[i]
        live = [j for j in live if boxes[j][3] >= a[0]]
        for j in live:
            b = boxes[j]
            if all(a[k] <= b[k + 3] and b[k] <= a[k + 3] for k in (1, 2)):
                parent[find(i)] = find(j)
        live.append(i)
    return len({find(i) for i in range(len(boxes))})


def turned(p, pivot, axis, degrees):
    """p turned about a line through pivot along Blender's axis."""
    a, b = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[axis]
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    q = list(p)
    u, v = p[a] - pivot[a], p[b] - pivot[b]
    q[a], q[b] = pivot[a] + c * u - s * v, pivot[b] + s * u + c * v
    return q


def crosses(tris):
    """Flat shapes on the sides and ends that are a plus: of a 3 x 3 grid over the shape, the corners empty and the rest filled."""
    found = []
    for axis in (0, 1):
        planes = {}
        for tri in tris:
            if max(p[axis] for p in tri) - min(p[axis] for p in tri) < 1e-4:
                planes.setdefault(round(tri[0][axis], 3), []).append([(p[1 - axis], p[2]) for p in tri])
        for at, flat in planes.items():
            for shape in _joined(flat):
                us, vs = [p[0] for t in shape for p in t], [p[1] for t in shape for p in t]
                w, h = max(us) - min(us), max(vs) - min(vs)
                if not (0.08 < w < 1.5 and 0.8 < w / h < 1.25):
                    continue
                def filled(u, v):
                    return _inside((min(us) + w * u, min(vs) + h * v), shape)

                arms = all(filled(u, v) for u, v in ((0.5, 0.5), (0.5, 0.06), (0.5, 0.94), (0.06, 0.5), (0.94, 0.5)))
                corners = any(filled(u, v) for a, b in ((0.17, 0.17), (0.28, 0.28)) for u, v in ((a, b), (1 - a, b), (a, 1 - b), (1 - a, 1 - b)))
                if arms and not corners:
                    found.append((axis, at))
    return found


def _joined(flat):
    groups = []
    for tri in flat:
        keys = {(round(u, 3), round(v, 3)) for u, v in tri}
        near = [g for g in groups if g[0] & keys]
        merged = (keys.union(*[g[0] for g in near]), [tri] + [t for g in near for t in g[1]])
        groups = [g for g in groups if not g[0] & keys] + [merged]
    return [g[1] for g in groups]


def _inside(q, shape):
    for a, b, c in shape:
        d = [(y[0] - x[0]) * (q[1] - x[1]) - (y[1] - x[1]) * (q[0] - x[0]) for x, y in ((a, b), (b, c), (c, a))]
        if all(v >= 0 for v in d) or all(v <= 0 for v in d):
            return True
    return False


LETTERED = AMBULANCES + ("GV_Fire_Pumper_01", "GV_Fire_Ladder_01", "GV_Fire_Tanker_01", "GV_Fire_Chief_01", "GV_Ambulance_Classic_01",
                          "GV_Fire_Classic_01")
CLEAR = 0.02                                        # m: between a word and a lamp's bezel or a window's frame


def coloured(aid):
    """[(node, triangle, swatch)]: every triangle in Blender's axes, the swatch told by its place in the palette and the glass."""
    doc, blob = read_glb(MODELS / f"{aid}.glb")
    roles = set(sidecar(aid)["parts"])
    out = []

    def uvs(index):
        acc = doc["accessors"][index]
        view = doc["bufferViews"][acc["bufferView"]]
        start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        stride = view.get("byteStride", 8)
        return [struct.unpack_from("<2f", blob, start + i * stride) for i in range(acc["count"])]

    def walk(index, place, owner):
        node = doc["nodes"][index]

        def here(v, node=node):
            return place(add(rotate(node.get("rotation", (0, 0, 0, 1)), v), node.get("translation", (0, 0, 0))))

        owner = node.get("name") if node.get("name") in roles else owner
        for prim in doc["meshes"][node["mesh"]]["primitives"] if "mesh" in node else ():
            glass = "glass" in doc["materials"][prim["material"]]["name"].lower()
            points = [here(v) for v in accessor(doc, blob, prim["attributes"]["POSITION"])]
            points = [(q[0], -q[2], q[1]) for q in points]
            where = uvs(prim["attributes"]["TEXCOORD_0"])
            order = [i[0] for i in accessor(doc, blob, prim["indices"])]
            for k in range(0, len(order), 3):
                ids = order[k:k + 3]
                swatch = "glass" if glass else tuple(round(c, 3) for c in where[ids[0]])
                out.append((owner, tuple(points[i] for i in ids), swatch))
        for child in node.get("children", ()):
            walk(child, here, owner)

    for top in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        walk(top, lambda v: v, "")
    return out


def words(faces):
    """[(axis, at, low, high)]: rows of four or more letter-sized shapes of one colour, one height and one foot on a flat face.
    low and high are (along, up)."""
    planes = {}
    for _, tri, swatch in faces:
        for axis in (0, 1):
            if swatch != "glass" and max(p[axis] for p in tri) - min(p[axis] for p in tri) < 1e-4:
                planes.setdefault((axis, round(tri[0][axis], 3), swatch), []).append([(p[1 - axis], p[2]) for p in tri])
    found = []
    for (axis, at, _), flat in planes.items():
        rows = {}
        for shape in _joined(flat):
            us, vs = [p[0] for t in shape for p in t], [p[1] for t in shape for p in t]
            h = max(vs) - min(vs)
            if 0.08 < h < 0.3 and max(us) - min(us) < 1.05 * h:
                rows.setdefault((round(min(vs), 2), round(h, 2)), []).append((min(us), max(us), min(vs), max(vs)))
        for letters in rows.values():
            run = []
            for box in sorted(letters) + [(1e9, 1e9, 0, 0)]:
                if run and box[0] - run[-1][1] > 0.6 * (run[-1][3] - run[-1][2]):
                    if len(run) >= 4:
                        found.append((axis, at, (run[0][0], run[0][2]), (run[-1][1], run[0][3])))
                    run = []
                run.append(box)
    return found


def covered(word, things):
    """The names of the things (name, triangle) standing over or cut through a word, seen face on."""
    axis, at, low, high = word
    hit = set()
    for name, tri in things:
        if min(abs(p[axis] - at) for p in tri) > 0.12:
            continue
        us, vs = [p[1 - axis] for p in tri], [p[2] for p in tri]
        if min(us) < high[0] + CLEAR and max(us) > low[0] - CLEAR and min(vs) < high[1] + CLEAR and max(vs) > low[1] - CLEAR:
            hit.add(name)
    return hit


class Rescue(unittest.TestCase):
    def test_the_other_six(self):
        entries = manifest()
        for aid, most in SECOND.items():
            with self.subTest(aid):
                self.assertLessEqual(entries[aid]["triangles"], most)
                self.assertIn("us", entries[aid]["tags"])
                parts = model(aid)
                self.assertEqual(loose(parts[""]), 1)
                if aid != "GV_Fire_Chief_01":                    # the SUV's arches are the agency cars'
                    for wheel in (n for n in parts if n.startswith("Wheel")):
                        self.assertTrue(0.055 <= arch_gap(parts, wheel) <= 0.09, f"{wheel} {arch_gap(parts, wheel):.3f}")
                for e in sidecar(aid)["emitters"].values():
                    if e["kind"] == "light" and e["part"] in NODES:
                        want = {"Light_C": "cool", "Light_Rear_C": "amber"}.get(e["part"], "red")
                        self.assertEqual(e["colour"], want, e["part"])

    def test_no_lamp_or_window_on_the_lettering(self):
        for aid in LETTERED:
            if not (MODELS / f"{aid}.glb").exists():
                continue
            faces = coloured(aid)
            things = [(node if node.startswith("Light") else "window", tri) for node, tri, swatch in faces
                      if node.startswith("Light") or swatch == "glass"]
            found = words(faces)
            self.assertGreaterEqual(len(found), 2, f"{aid}: its lettering was not found")
            if aid.startswith("GV_Ambulance_Type"):
                self.assertTrue(any(axis == 1 and at > 0 for axis, at, _, _ in found), f"{aid}: no lettering at the back")
            for word in found:
                self.assertEqual(covered(word, things), set(), f"{aid} word at {'xy'[word[0]]}={word[1]}")

    def test_a_made_up_lamp_on_a_word_is_caught(self):
        def slab(u0, u1, z0, z1, x=1.0):
            a, b, c, d = (x, u0, z0), (x, u1, z0), (x, u1, z1), (x, u0, z1)
            return [(a, b, c), (a, c, d)]

        faces = [("", tri, "ink") for k in range(4) for tri in slab(0.2 * k, 0.2 * k + 0.1, 1.0, 1.2)]
        word = words(faces)
        self.assertEqual(len(word), 1)
        self.assertEqual(covered(word[0], [("Light_L", slab(0.3, 0.4, 1.3, 1.4, 1.02)[0])]), set())
        self.assertEqual(covered(word[0], [("window", slab(0.3, 0.4, 1.1, 1.4, 0.99)[0])]), {"window"})

    def test_budgets_and_the_us_tag(self):
        entries = manifest()
        for aid, most in BUDGET.items():
            self.assertLessEqual(entries[aid]["triangles"], most, aid)
            self.assertIn("us", entries[aid]["tags"], aid)

    def test_the_arches_clear_the_tyres_by_a_hand(self):
        for aid in BUDGET:
            parts = model(aid)
            wheels = [n for n in parts if n.startswith("Wheel")]
            self.assertEqual(len(wheels), 4, aid)
            for wheel in wheels:
                self.assertTrue(0.055 <= arch_gap(parts, wheel) <= 0.09, f"{aid} {wheel} {arch_gap(parts, wheel):.3f}")

    def test_nothing_of_the_body_hangs_in_the_air(self):
        for aid in BUDGET:
            self.assertEqual(loose(model(aid)[""]), 1, aid)

    def test_a_made_up_floating_bumper_is_caught(self):
        def slab(y):
            return [((0, y, 0), (1, y, 0), (1, y + 0.1, 0.1))]
        self.assertEqual(loose(slab(0) + slab(0.101)), 1)
        self.assertEqual(loose(slab(0) + slab(0.2)), 2)

    def test_lamps_by_side_and_end(self):
        for aid in BUDGET:
            doc = sidecar(aid)
            lights = [e for e in doc["emitters"].values() if e["kind"] == "light"]
            self.assertEqual({e["part"] for e in lights}, NODES, aid)
            for e in lights:
                part, colour = e["part"], e["colour"]
                want = {"Light_C": "cool", "Light_Rear_C": "amber"}.get(part, "red")
                self.assertEqual(colour, want, f"{aid} {part}")
            for name, tris in model(aid).items():
                if name.startswith("Light_"):
                    ys = [p[1] for tri in tris for p in tri]
                    if name == "Light_C":
                        self.assertLess(max(ys), 0.0, f"{aid}: nothing white to the rear")
                    xs = [p[0] for tri in tris for p in tri]
                    if name.endswith("_L"):
                        self.assertGreater(min(xs), 0.0, f"{aid} {name}")
                    if name.endswith("_R"):
                        self.assertLess(max(xs), 0.0, f"{aid} {name}")

    def test_doors_swing_out_of_the_body(self):
        for aid in BUDGET:
            parts, doc = model(aid), sidecar(aid)["parts"]
            for name, info in doc.items():
                if not (name.startswith(("Locker", "RearDoor", "Door_", "SideDoor"))):
                    continue
                pts = [p for tri in parts[name] for p in tri]
                pivot = [sum(f(p[i] for p in pts) for f in (min, max)) / 2 for i in range(3)]
                rear = name.startswith("RearDoor")
                k = 1 if rear else 0
                way = 1 if rear else (1 if sum(p[0] for p in pts) > 0 else -1)
                # the hinge line is the barrel: the door's front edge, or its outer edge at the back
                if rear:
                    side = 1 if pivot[0] > 0 else -1
                    edge = max(side * p[0] for p in pts) - 0.014
                    pivot = [side * edge, max(p[1] for p in pts if abs(side * p[0] - edge) < 0.02) - 0.014, 0]
                else:
                    edge = min(p[1] for p in pts) + 0.012
                    x = max(way * p[0] for p in pts if abs(p[1] - edge) < 0.02)
                    pivot = [way * (x - 0.012), edge, 0]
                before = max(way * p[k] for p in pts)
                after = [turned(p, pivot, info["axis"], info["limit"]) for p in pts]
                self.assertGreater(max(way * p[k] for p in after), before + 0.2, f"{aid} {name} opens outward")

    def test_no_ambulance_wears_a_cross(self):
        for aid in AMBULANCES:
            for name, tris in model(aid).items():
                if not name.startswith("Wheel"):
                    self.assertEqual(crosses(tris), [], f"{aid} {name}")

    def test_a_made_up_cross_is_caught(self):
        def quad(y0, y1, z0, z1):
            a, b, c, d = (1.0, y0, z0), (1.0, y1, z0), (1.0, y1, z1), (1.0, y0, z1)
            return [(a, b, c), (a, c, d)]
        plus = quad(-0.1, 0.1, -0.3, -0.1) + quad(-0.3, -0.1, -0.1, 0.1) + quad(-0.1, 0.1, -0.1, 0.1) + quad(0.1, 0.3, -0.1, 0.1) \
            + quad(-0.1, 0.1, 0.1, 0.3)
        self.assertEqual(len(crosses(plus)), 1)
        self.assertEqual(crosses(quad(-0.3, 0.3, -0.3, 0.3)), [])


if __name__ == "__main__":
    unittest.main()
