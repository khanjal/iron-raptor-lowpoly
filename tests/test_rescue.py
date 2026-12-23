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


TEN = tuple(BUDGET) + tuple(SECOND)
EVERY = tuple(dict.fromkeys(TEN + AMBULANCES))


def opening_filled(parts, wheel):
    """Points of the wheel's opening, face on, that a panel of the side wall covers: none where the arch is one clean cut."""
    points = [p for tri in parts[wheel] for p in tri]
    side = 1 if sum(p[0] for p in points) > 0 else -1
    zs, ys = [p[2] for p in points], [p[1] for p in points]
    radius, z, y = (max(zs) - min(zs)) / 2, (max(zs) + min(zs)) / 2, (max(ys) + min(ys)) / 2
    face = max(side * p[0] for p in points)
    wall = [[(p[1], p[2]) for p in tri] for name, tris in parts.items() if not name.startswith("Wheel") for tri in tris
            if all(face - 0.005 < side * p[0] < face + 0.035 for p in tri) and max(p[0] for p in tri) - min(p[0] for p in tri) < 1e-4]
    grid = [(y + radius * u / 10, z + radius * v / 10) for u in range(-10, 11) for v in range(1, 11) if u * u + v * v <= 100]
    return [q for q in grid if _inside(q, wall)]


def pierced(faces):
    """The nodes with a triangle running through a windscreen (glass facing forward), 2 cm or more to both sides of it."""
    hits = set()
    screens = []
    for _, (a, b, c), swatch in faces:
        u, v = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        size = math.sqrt(sum(x * x for x in n))
        if swatch == "glass" and size > 0.05 and abs(n[1]) / size > 0.6 and abs(n[0]) / size < 0.3 and abs(n[2]) / size > 0.15:    # leaning: a windscreen
            screens.append(((a, b, c), tuple(x / size for x in n)))
    panes = [[(p[0], p[2]) for p in tri] for tri, _ in screens]
    for tri, normal in screens:
        for node, other, swatch in faces:
            if swatch == "glass":
                continue
            d = [sum((p[i] - tri[0][i]) * normal[i] for i in range(3)) for p in other]
            for i, j in ((0, 1), (1, 2), (2, 0)):
                if min(d[i], d[j]) < -0.02 and max(d[i], d[j]) > 0.02:
                    t = d[i] / (d[i] - d[j])
                    at = [other[i][k] + (other[j][k] - other[i][k]) * t for k in range(3)]
                    if _inside((at[0], at[2]), [[(p[0], p[2]) for p in tri]]) and all(any(_inside((at[0] + dx, at[2] + dz), [s]) for s in panes) for dx in (-0.05, 0.05) for dz in (-0.05, 0.05)):
                        hits.add(node or "body")
    return hits


def first_hit(faces, side, y, z):
    """The swatch met first looking at the side (1 or -1) at (y, z)."""
    best, found = -1e9, None
    for _, tri, swatch in faces:
        a, b, c = ((p[1], p[2]) for p in tri)
        det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(det) < 1e-9:
            continue
        u = ((y - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (z - a[1])) / det
        v = ((b[0] - a[0]) * (z - a[1]) - (y - a[0]) * (b[1] - a[1])) / det
        if u >= 0 and v >= 0 and u + v <= 1:
            x = side * (tri[0][0] + u * (tri[1][0] - tri[0][0]) + v * (tri[2][0] - tri[0][0]))
            if x > best:
                best, found = x, swatch
    return found


class Rescue(unittest.TestCase):
    def test_each_wheel_opening_is_one_clean_arch(self):
        for aid in TEN:
            if aid == "GV_Fire_Chief_01":
                continue
            parts = model(aid)
            for wheel in (n for n in parts if n.startswith("Wheel")):
                self.assertEqual(len(opening_filled(parts, wheel)), 0, f"{aid} {wheel}")

    def test_nothing_runs_through_a_windscreen(self):
        for aid in EVERY:
            self.assertEqual(pierced(coloured(aid)), set(), aid)

    def test_a_made_up_wheel_through_the_screen_is_caught(self):
        screen = [("", ((-1, -0.1, 0), (1, -0.1, 0), (1, 0.1, 1)), "glass")]
        rim = ((0.4, -0.12, 0.4), (0.4, 0.12, 0.4), (0.45, 0.12, 0.45))
        self.assertEqual(pierced(screen + [("", rim, "ink")]), {"body"})
        self.assertEqual(pierced(screen + [("", tuple((p[0], p[1] + 0.3, p[2]) for p in rim), "ink")]), set())

    def test_no_slit_under_the_rear_doors(self):
        for aid in EVERY:
            if "Ambulance" not in aid:
                continue
            parts = model(aid)
            doors = [n for n in parts if n.startswith("RearDoor")]
            self.assertEqual(len(doors), 2, aid)
            for door in doors:
                pts = [p for tri in parts[door] for p in tri]
                back = max(p[1] for tri in parts[door] for p in tri if max(q[1] for q in tri) - min(q[1] for q in tri) < 0.05)
                foot = min(p[2] for p in pts)
                xs = [abs(p[0]) for p in pts]
                sill = [[(p[0], p[2]) for p in tri] for name, tris in parts.items() if not name.startswith(("RearDoor", "Wheel"))
                        for tri in tris if all(abs(p[1] - back) < 0.035 for p in tri)]
                side = 1 if sum(p[0] for p in pts) > 0 else -1
                for k in range(1, 10):
                    x = side * (min(xs) + (max(xs) - min(xs)) * k / 10)
                    for drop in (0.006, 0.02, 0.04, 0.055):
                        self.assertTrue(_inside((x, foot - drop), sill), f"{aid} {door}: open at x={x:.2f}, {drop} under the door")

    def test_each_side_door_keeps_its_window(self):
        for aid in EVERY:
            if "SideDoor" in sidecar(aid)["parts"]:
                self.assertTrue(any(node == "SideDoor" and swatch == "glass" for node, _, swatch in coloured(aid)), aid)

    def test_the_tankers_word_stands_on_no_slab(self):
        faces = coloured("GV_Fire_Tanker_01")
        found = [w for w in words(faces) if w[0] == 0]
        self.assertEqual(len(found), 2)
        for _, at, low, high in found:
            side = 1 if at > 0 else -1
            for node, tri, _ in faces:
                flat = max(p[0] for p in tri) - min(p[0] for p in tri) < 1e-4
                near = all(low[0] - 0.5 < p[1] < high[0] + 0.5 and low[1] - 0.15 < p[2] < high[1] + 0.15 for p in tri)
                edge = sum(abs(p[0] - at) < 1e-3 for p in tri) == 2 and all(side * p[0] <= side * at + 1e-3 for p in tri)
                ledge = max(p[2] for p in tri) - min(p[2] for p in tri) < 1e-4
                self.assertFalse(not node and not flat and near and edge and ledge, f"a slab's side under the word at x={at}")

    def test_the_tankers_and_brush_trucks_bodies_are_boxes(self):
        for aid, front, floor in (("GV_Fire_Tanker_01", -1.23, 0.62), ("GV_Fire_Brush_01", -0.43, 0.62)):
            body = model(aid)[""]
            floors = [[(p[0], p[1]) for p in tri] for tri in body if all(floor - 0.01 < p[2] < floor + 0.05 for p in tri)]
            ends = [[(p[0], p[2]) for p in tri] for tri in body if all(abs(p[1] - front) < 0.035 for p in tri)]
            for x in (-0.8, 0.0, 0.8):
                self.assertTrue(_inside((x, front + 0.3), floors), f"{aid}: no floor at x={x}")
                self.assertTrue(_inside((x, floor + 0.3), ends), f"{aid}: no front bulkhead at x={x}")

    def test_the_outriggers_tuck_up_and_reach_the_ground(self):
        parts, doc = model("GV_Fire_Ladder_01"), sidecar("GV_Fire_Ladder_01")["parts"]
        stowed = [p[2] for n, tris in parts.items() if n.startswith(("Outrigger_", "Jack_")) for tri in tris for p in tri]
        self.assertGreaterEqual(min(stowed), 0.299)
        jacks = [n for n in parts if n.startswith("Jack_")]
        self.assertEqual(len(jacks), 4)
        for n in jacks:
            beam = [p[2] for tri in parts[n.replace("Jack_", "Outrigger_")] for p in tri]
            self.assertGreaterEqual(max(p[2] for tri in parts[n] for p in tri) + doc[n]["limit"], min(beam) - 0.001, f"{n} comes apart")
            self.assertAlmostEqual(min(p[2] for tri in parts[n] for p in tri) + doc[n]["limit"], 0.0, delta=0.01)

    def test_the_ladders_step_is_at_the_body(self):
        body = model("GV_Fire_Ladder_01")[""]
        end = max(p[1] for tri in body for p in tri if p[2] > 1.5 and abs(p[0]) < 1.0)
        wall = min(p[2] for tri in body for p in tri if abs(p[1] - end) < 0.06 and abs(p[0]) > 1.2)
        step = max(p[2] for tri in body for p in tri if p[1] > end + 0.2 and p[2] < 1.0)
        self.assertLessEqual(wall - step, 0.01)

    def test_the_ladder_clears_the_cab_and_body_as_it_rises_and_turns(self):
        parts, doc = model("GV_Fire_Ladder_01"), sidecar("GV_Fire_Ladder_01")["parts"]
        body = [p for tri in parts[""] for p in tri]
        cab = max(p[2] for p in body if p[1] < -2.0 and abs(p[0]) < 1.3)
        deck = max(p[2] for p in body if -0.6 < p[1] < 3.0 and abs(p[0]) > 0.7)
        def centre(n, k):
            vals = [p[k] for tri in parts[n] for p in tri]
            return (min(vals) + max(vals)) / 2
        axle = (0.0, centre("Turntable", 1), 0.0)
        ring = [p for tri in parts["LadderBed"] for p in tri]
        hinge = (0.0, axle[1] + 0.35, 3.2)
        moving = []
        for name, reach in (("LadderBed", 0.0), ("Fly_1", 1.0), ("Fly_2", 2.0)):
            for tri in parts[name]:
                for u, v in ((0, 0), (1, 0), (0, 1), (0.5, 0.5), (0.5, 0), (0, 0.5), (0.25, 0.25)):
                    moving.append((reach, [tri[0][i] + u * (tri[1][i] - tri[0][i]) + v * (tri[2][i] - tri[0][i]) for i in range(3)]))
        self.assertTrue(ring)
        for raised in (0.0, 0.25, 0.5, 1.0):
            for out in (0.0, 1.0):
                lifted = []
                for reach, p in moving:
                    q = [p[0], p[1] + out * reach * doc["Fly_1"]["limit"], p[2]]
                    lifted.append(turned(q, hinge, "x", raised * doc["LadderBed"]["limit"]))
                for turn in range(0, 360, 15):
                    for p in lifted:
                        x, y, z = turned(p, axle, "z", turn)
                        over_cab = abs(x) < 1.26 and -4.6 < y < -2.0
                        over_deck = abs(x) < 1.26 and -2.0 <= y < 5.65 and math.hypot(x, y - axle[1]) > 1.0
                        self.assertFalse(over_cab and z < cab or over_deck and z < deck,
                                         f"raised {raised}, out {out}, turned {turn}: at {x:.2f} {y:.2f} {z:.2f}")

    def test_round_fenders_over_the_old_engines_rear_wheels(self):
        parts = model("GV_Fire_Classic_01")
        for side in (1, -1):
            proud = [p for tri in parts[""] for p in tri if side * p[0] > 1.2 and 1.2 < p[1] < 2.8 and p[2] < 1.25]
            self.assertGreater(len(proud), 30)
            self.assertGreater(max(p[2] for p in proud), 1.1)

    def test_the_chiefs_middle_post_is_red(self):
        faces = coloured("GV_Fire_Chief_01")
        area = {}
        for _, (u, v, w), swatch in faces:
            e, g = [v[i] - u[i] for i in range(3)], [w[i] - u[i] for i in range(3)]
            area[swatch] = area.get(swatch, 0.0) + math.hypot(e[1] * g[2] - e[2] * g[1], e[2] * g[0] - e[0] * g[2], e[0] * g[1] - e[1] * g[0])
        red = max(area, key=area.get)
        doors = [p for n, t, _ in faces if n.startswith("Door_F") for p in t]
        back = max(p[1] for p in doors)
        for side in (1, -1):
            for z in (1.3, 1.55):
                for d in (0.012, 0.028, 0.044, 0.06):
                    self.assertEqual(first_hit(faces, side, back + d, z), red, f"side {side} at {back + d:.2f} {z}")

    def test_no_emergency_light_is_blue(self):
        for aid in EVERY:
            lights = [e for e in sidecar(aid)["emitters"].values() if e["kind"] == "light"]
            self.assertTrue(lights, aid)
            self.assertLessEqual({e["colour"] for e in lights}, {"red", "cool", "amber", "warm"}, aid)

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
