"""The US ambulances and the pumper in site/: round arches clear of the tyres, nothing hanging loose, lamp colours by side and end, doors that
swing clear, no cross on any ambulance, and the triangle budgets.

The GLBs are read in Blender's axes: x the driver's side, -y forward, z up.
"""
import json
import math
import unittest

from tests.test_furniture_hinges import ROOT, triangles

MODELS = ROOT / "site" / "models"
BUDGET = {"GV_Ambulance_TypeI_01": 9500, "GV_Ambulance_TypeII_01": 9000, "GV_Ambulance_TypeIII_01": 9500, "GV_Fire_Pumper_01": 10000}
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


class Rescue(unittest.TestCase):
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
