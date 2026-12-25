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
BUDGET = {"GV_Ambulance_TypeI_01": 10000, "GV_Ambulance_TypeII_01": 10000, "GV_Ambulance_TypeIII_01": 10000, "GV_Fire_Pumper_01": 10500}
SECOND = {"GV_Fire_Ladder_01": 14000, "GV_Fire_Tanker_01": 7800, "GV_Fire_Brush_01": 6500, "GV_Fire_Chief_01": 6000,
          "GV_Ambulance_Classic_01": 7100, "GV_Fire_Classic_01": 7000}
AMBULANCES = ("GV_Ambulance_White_01", "GV_Ambulance_TypeI_01", "GV_Ambulance_TypeII_01", "GV_Ambulance_TypeIII_01")
NODES = {"Light_L", "Light_R", "Light_C", "Light_Rear_L", "Light_Rear_R", "Light_Rear_C", "Light_Head_L", "Light_Head_R"}
WHITE_LAMPS = {"Light_C": "cool", "Light_Head_L": "cool", "Light_Head_R": "cool", "Light_Rear_C": "amber"}      # the others red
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
                        want = WHITE_LAMPS.get(e["part"], "red")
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
                want = WHITE_LAMPS.get(part, "red")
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


# ----- what moves, what the wheels and the lamps show -----------------------------------------------------------------------------
TOUCHING = 0.006                                    # m: a cut this near the face's own edge is two parts meeting
BITE = 0.008                                        # m: an edge this far through a face on both sides of it is a cut, not a touch
AT_HINGE = 0.09                                     # m: round a hinge's own line its barrel and knuckles sit in the body


def cuts(edges, tris):
    """Where an edge (a, b) runs through one of the triangles, BITE or more to both sides of it."""
    boxes = [([min(p[i] for p in t) for i in range(3)], [max(p[i] for p in t) for i in range(3)], t) for t in tris]
    for a, b in edges:
        lo, hi = [min(a[i], b[i]) for i in range(3)], [max(a[i], b[i]) for i in range(3)]
        for low, high, (p, q, r) in boxes:
            if any(lo[i] > high[i] or hi[i] < low[i] for i in range(3)):
                continue
            u, v = [q[i] - p[i] for i in range(3)], [r[i] - p[i] for i in range(3)]
            n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
            size = math.sqrt(sum(x * x for x in n))
            if size < 1e-9:
                continue
            da, db = (sum((c[i] - p[i]) * n[i] for i in range(3)) / size for c in (a, b))
            if not (min(da, db) < -BITE and max(da, db) > BITE):
                continue
            at = [a[i] + (b[i] - a[i]) * da / (da - db) for i in range(3)]
            drop = max(range(3), key=lambda i: abs(n[i]))
            i, j = [k for k in range(3) if k != drop]
            if _inside((at[i], at[j]), [[(c[i], c[j]) for c in (p, q, r)]]) and min(off_line(at, *e) for e in ((p, q), (q, r), (r, p))) > TOUCHING:
                yield at


def off_line(at, a, b):
    """How far `at` is from the line through a and b."""
    along = [b[i] - a[i] for i in range(3)]
    size = sum(x * x for x in along) or 1.0
    share = sum((at[i] - a[i]) * along[i] for i in range(3)) / size
    return math.dist(at, [a[i] + share * along[i] for i in range(3)])


def edges_of(tris):
    return list({tuple(sorted((tuple(round(c, 4) for c in a), tuple(round(c, 4) for c in b)))) for t in tris
                 for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))})


def posed(tris, info, share):
    """The part's triangles `share` of the way through its travel."""
    k = "xyz".index(info["axis"])
    if info["kind"] == "slide":
        return [[[p[i] + (info["limit"] * share if i == k else 0.0) for i in range(3)] for p in t] for t in tris]
    return [[turned(p, info["pivot"], info["axis"], info["limit"] * share) for p in t] for t in tris]


def run_into(part, info, body, shares):
    """The places where the part cuts the body anywhere along its travel."""
    found = []
    k = "xyz".index(info["axis"])
    i, j = [n for n in range(3) if n != k]
    for share in shares:
        moved = posed(part, info, share)
        low = [min(p[n] for t in moved for p in t) for n in range(3)]
        high = [max(p[n] for t in moved for p in t) for n in range(3)]
        near = [t for t in body if all(min(p[n] for p in t) <= high[n] and max(p[n] for p in t) >= low[n] for n in range(3))]
        for at in list(cuts(edges_of(moved), near)) + list(cuts(edges_of(near), moved)):
            if info["kind"] == "slide" or math.hypot(at[i] - info["pivot"][i], at[j] - info["pivot"][j]) > AT_HINGE:
                found.append((share, tuple(round(c, 2) for c in at)))
    return found


def front_first(faces, origin, way, swatch=False):
    """The node (swatch: its colour) of the first face met from `origin` along the unit axis `way` = (axis, +1 or -1), faces seen from behind not there."""
    axis, sign = way
    i, j = [k for k in range(3) if k != axis]
    best, found = 1e9, None
    for node, (a, b, c), colour in faces:
        det = (b[i] - a[i]) * (c[j] - a[j]) - (c[i] - a[i]) * (b[j] - a[j])
        if abs(det) < 1e-10:
            continue
        normal = (b[i] - a[i]) * (c[j] - a[j]) - (b[j] - a[j]) * (c[i] - a[i])      # the normal's component along `axis`
        if axis == 1:
            normal = -normal
        if normal * sign >= 0:
            continue
        u = ((origin[i] - a[i]) * (c[j] - a[j]) - (c[i] - a[i]) * (origin[j] - a[j])) / det
        v = ((b[i] - a[i]) * (origin[j] - a[j]) - (origin[i] - a[i]) * (b[j] - a[j])) / det
        if u >= 0 and v >= 0 and u + v <= 1:
            far = sign * (a[axis] + u * (b[axis] - a[axis]) + v * (c[axis] - a[axis]) - origin[axis])
            if 0 <= far < best:
                best, found = far, colour if swatch else node
    return found


def wheel_box(tris):
    lo, hi = ([f(p[i] for t in tris for p in t) for i in range(3)] for f in (min, max))
    return lo, hi, (hi[2] - lo[2]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2


def covered_from(faces, point, way):
    """Whether, going from `point` along `way` = (axis, +1 or -1), a face of the body is passed that is seen from beyond it: what hides
    the point from someone looking back at it."""
    axis, sign = way
    i, j = [k for k in range(3) if k != axis]
    for node, (a, b, c), _ in faces:
        det = (b[i] - a[i]) * (c[j] - a[j]) - (c[i] - a[i]) * (b[j] - a[j])
        if node.startswith("Wheel") or abs(det) < 1e-10 or (-det if axis == 1 else det) * sign <= 0:
            continue
        u = ((point[i] - a[i]) * (c[j] - a[j]) - (c[i] - a[i]) * (point[j] - a[j])) / det
        v = ((b[i] - a[i]) * (point[j] - a[j]) - (point[i] - a[i]) * (b[j] - a[j])) / det
        if u >= 0 and v >= 0 and u + v <= 1 and sign * (a[axis] + u * (b[axis] - a[axis]) + v * (c[axis] - a[axis]) - point[axis]) >= 0:
            return True
    return False


def tyre_seen(faces, tris):
    """Points of a wheel that show from inside the vehicle: of its top, from above, and of its inner face, from between the frame rails."""
    lo, hi, r, y, z = wheel_box(tris)
    side = 1 if lo[0] + hi[0] > 0 else -1
    inner = min(abs(lo[0]), abs(hi[0]))
    seen = []
    for f in (-0.7, -0.35, 0.0, 0.35, 0.7):
        for x in (inner + 0.05, inner + 0.12):
            if not covered_from(faces, (side * x, y + f * r, z + r * math.sqrt(1 - f * f)), (2, 1)):
                seen.append(("above", round(x, 2), round(y + f * r, 2)))
        for h in (0.45, 0.6):
            if not covered_from(faces, (side * inner, y + f * r * 0.8, z + h * r), (0, -side)):
                seen.append(("inboard", round(y + f * r * 0.8, 2), round(z + h * r, 2)))
    return seen


def boxes_of(tris):
    """The bounding boxes of the separate solids of a node: one per lens."""
    found = []
    for t in tris:
        keys = {tuple(round(c, 3) for c in p) for p in t}
        near = [f for f in found if f[0] & keys]
        found = [f for f in found if not f[0] & keys] + [(keys.union(*[f[0] for f in near]), [t] + [q for f in near for q in f[1]])]
    return [([min(p[i] for p in k) for i in range(3)], [max(p[i] for p in k) for i in range(3)]) for k, _ in found]


def lens_share(faces, box, way):
    """How much of a lens shows to someone looking along `way` at it: the part of a 5 x 5 grid of rays that meets a lamp first."""
    lo, hi = box
    axis, sign = way
    i, j = [k for k in range(3) if k != axis]
    hits = 0
    for u in range(5):
        for v in range(5):
            origin = [0.0, 0.0, 0.0]
            origin[axis] = (lo[axis] if sign > 0 else hi[axis]) - sign * 0.5
            origin[i], origin[j] = lo[i] + (hi[i] - lo[i]) * (u + 0.5) / 5, lo[j] + (hi[j] - lo[j]) * (v + 0.5) / 5
            node = front_first(faces, origin, way)
            hits += bool(node and node.startswith("Light"))
    return hits / 25


def rod_end(doc, side, end, share):
    """Where the viewer puts the rod's end (`end` at rest) with the bed `share` of the way up: its `_follow`, from the data as it is."""
    bed, ram, rod = doc["LadderBed"], doc[f"Ram_{side}"], doc[f"RamRod_{side}"]
    foot, pin = ram["pivot"], ram["follow"]["pin"]
    moved = turned(pin, bed["pivot"], "x", bed["limit"] * share)
    was, now = [[q[i] - foot[i] for i in range(3)] for q in (pin, moved)]
    swung = math.degrees(math.atan2(was[1] * now[2] - was[2] * now[1], sum(a * b for a, b in zip(was, now))))
    out = (math.hypot(*now) - math.hypot(*was)) * math.copysign(1.0, rod["limit"])
    slid = list(end)
    slid["xyz".index(rod["axis"])] += out
    return turned(slid, foot, "x", swung)


def side_holes(tris, z0, z1, cell=0.01):
    """Places seen clean through from the side between heights z0 and z1: cells no triangle covers, shut in by ones that are."""
    ys = [q[1] for t in tris for q in t]
    lo, hi = min(ys), max(ys)
    wide, high = int((hi - lo) / cell) + 1, int((z1 - z0) / cell) + 1
    filled = set()
    for t in tris:
        a, b, c = ((q[1], q[2]) for q in t)
        us, vs = (a[0], b[0], c[0]), (a[1], b[1], c[1])
        for i in range(max(0, int((min(us) - lo) / cell)), min(wide, int((max(us) - lo) / cell) + 1)):
            for j in range(max(0, int((min(vs) - z0) / cell)), min(high, int((max(vs) - z0) / cell) + 1)):
                if (i, j) not in filled and _inside((lo + (i + 0.5) * cell, z0 + (j + 0.5) * cell), [[a, b, c]]):
                    filled.add((i, j))
    open_to = [(i, j) for i in range(wide) for j in range(high) if (i in (0, wide - 1) or j in (0, high - 1)) and (i, j) not in filled]
    seen = set(open_to)
    while open_to:
        i, j = open_to.pop()
        for q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= q[0] < wide and 0 <= q[1] < high and q not in filled and q not in seen:
                seen.add(q)
                open_to.append(q)
    return [(round(lo + (i + 0.5) * cell, 2), round(z0 + (j + 0.5) * cell, 2))
            for i in range(wide) for j in range(high) if (i, j) not in filled and (i, j) not in seen]


# a point (y, z) of each vehicle's stripe on the driver's side: the stripe's colour is whatever shows there from the road
STRIPED = {"GV_Ambulance_TypeI_01": (0.0, 1.14), "GV_Ambulance_TypeII_01": (1.3, 0.9), "GV_Ambulance_TypeIII_01": (0.0, 1.05),
           "GV_Ambulance_Classic_01": (1.0, 0.85), "GV_Fire_Pumper_01": (0.0, 1.43), "GV_Fire_Ladder_01": (0.0, 1.43),
           "GV_Fire_Tanker_01": (2.0, 1.28), "GV_Fire_Brush_01": (1.5, 1.18)}


def stripes_inside(faces, colour):
    """Faces in the stripe's colour that someone inside looks at: turned to the middle, with nothing of another colour before them."""
    found = []
    for _, tri, swatch in faces:
        if swatch != colour:
            continue
        for axis in (0, 1):
            i = 1 - axis
            if max(p[axis] for p in tri) - min(p[axis] for p in tri) > 1e-4:
                continue
            if min(max(p[k] for p in tri) - min(p[k] for p in tri) for k in (i, 2)) < 0.01:          # the stripe's own thin edge
                continue
            u, v = [tri[1][k] - tri[0][k] for k in range(3)], [tri[2][k] - tri[0][k] for k in range(3)]
            normal = u[(axis + 1) % 3] * v[(axis + 2) % 3] - u[(axis + 2) % 3] * v[(axis + 1) % 3]
            centre = [sum(p[k] for p in tri) / 3 for k in range(3)]
            if normal * centre[axis] >= 0 or abs(centre[axis]) < 0.6:
                continue
            way = 1 if centre[axis] > 0 else -1
            origin = list(centre)
            origin[axis] -= way * 0.06
            if front_first(faces, origin, (axis, way), swatch=True) == colour:
                found.append(tuple(round(c, 2) for c in centre))
    return found


def sill_gaps(faces, parts, doc):
    """Daylight under a shut side door: seen from its side, rays that meet nothing within 5 cm below the door's foot."""
    found = []
    for name, info in doc.items():
        if info["kind"] != "hinge" or info["axis"] != "z" or "Door" not in name or name.startswith("RearDoor"):
            continue
        points = [p for t in parts[name] for p in t]
        side = 1 if sum(p[0] for p in points) > 0 else -1
        y0, y1, z0 = min(p[1] for p in points), max(p[1] for p in points), min(p[2] for p in points)
        near = [f for f in faces if max(p[1] for p in f[1]) >= y0 and min(p[1] for p in f[1]) <= y1
                and max(p[2] for p in f[1]) >= z0 - 0.1 and min(p[2] for p in f[1]) <= z0 + 0.1]
        for k in range(5):
            y = y0 + (y1 - y0) * (k + 0.5) / 5
            heights = [z0 - 0.048 + 0.006 * n for n in range(8)]
            seen = [front_first(near, (side * 5.0, y, z), (0, -side)) is not None for z in heights]
            found += [(name, round(y, 2), round(heights[n], 3)) for n in range(7) if not seen[n] and not seen[n + 1]][:1]
    return found


class RescueMoving(unittest.TestCase):
    def test_no_daylight_under_a_side_door(self):
        for aid in TEN:
            with self.subTest(aid):
                self.assertEqual(sill_gaps(coloured(aid), model(aid), sidecar(aid)["parts"])[:4], [])

    def test_no_stripe_shows_inside(self):
        for aid, (y, z) in STRIPED.items():
            faces = coloured(aid)
            with self.subTest(aid):
                colour = front_first(faces, (5.0, y, z), (0, -1), swatch=True)
                body = front_first(faces, (5.0, y, z + 0.2), (0, -1), swatch=True)
                self.assertNotEqual(colour, body, "the point is not on the stripe")
                self.assertEqual(stripes_inside(faces, colour)[:4], [])

    def test_no_daylight_under_a_raised_roof(self):
        for aid, low in (("GV_Ambulance_TypeI_01", 2.1), ("GV_Ambulance_TypeII_01", 2.1), ("GV_Ambulance_TypeIII_01", 2.1),
                         ("GV_Ambulance_Classic_01", 1.6), ("GV_Fire_Pumper_01", 2.6), ("GV_Fire_Ladder_01", 2.6)):
            with self.subTest(aid):
                holes = side_holes(model(aid)[""], low, low + 0.6)
                self.assertEqual([q for q in holes if q[0] < 0.0][:4], [])              # the cab's end: no ladder, no hose bed

    def test_a_made_up_gap_under_a_roof_is_caught(self):
        def slab(y0, y1, z0, z1):
            a, b, c, d = (0, y0, z0), (0, y1, z0), (0, y1, z1), (0, y0, z1)
            return [(a, b, c), (a, c, d)]
        frame = slab(0, 1, 0.0, 0.1) + slab(0, 1, 0.3, 0.4) + slab(0, 0.1, 0.1, 0.3)
        self.assertEqual(side_holes(frame, -0.1, 0.5), [])                      # open at one end: a notch, not a hole
        self.assertTrue(side_holes(frame + slab(0.9, 1, 0.1, 0.3), -0.1, 0.5))

    def test_nothing_runs_into_a_shut_locker_door(self):
        for aid in TEN:
            parts, doc = model(aid), sidecar(aid)["parts"]
            for name, info in doc.items():
                if name.startswith("Locker"):
                    with self.subTest(f"{aid} {name}"):
                        self.assertEqual(run_into(parts[name], info, parts[""], (0.0,))[:4], [])

    def test_nothing_that_moves_cuts_the_body(self):
        for aid in TEN:
            parts, doc = model(aid), sidecar(aid)["parts"]
            body = parts[""]
            for name, info in doc.items():
                if info["kind"] not in ("hinge", "slide") or name not in parts or info.get("follow"):
                    continue
                if name.startswith(("LadderBed", "Fly_", "Jack_", "Outrigger_")):       # their own tests: they ride on, or in, other things
                    continue
                with self.subTest(f"{aid} {name}"):
                    self.assertEqual(run_into(parts[name], info, body, (0.25, 0.5, 0.75, 1.0))[:4], [])

    def test_a_made_up_lid_through_a_screen_is_caught(self):
        def slab(a, b, c, d):
            return [(a, b, c), (a, c, d)]
        screen = slab((-1, 0.5, 0.0), (1, 0.5, 0.0), (1, 0.5, 2.0), (-1, 0.5, 2.0))
        lid = slab((-0.5, -0.5, 1.0), (0.5, -0.5, 1.0), (0.5, 0.45, 1.0), (-0.5, 0.45, 1.0))
        info = {"kind": "hinge", "axis": "x", "pivot": [0, 0.45, 1.0], "limit": -55.0}
        self.assertEqual(run_into(lid, info, screen, (1.0,)), [])
        self.assertTrue(run_into(lid, dict(info, kind="slide", axis="y", limit=0.4), screen, (1.0,)))

    def test_no_tyre_shows_from_inside_a_wheel_well(self):
        for aid in TEN:
            if aid == "GV_Fire_Chief_01":
                continue
            faces = coloured(aid)
            for name, tris in model(aid).items():
                if name.startswith("Wheel"):
                    with self.subTest(f"{aid} {name}"):
                        self.assertEqual(tyre_seen(faces, tris)[:4], [])

    def test_a_made_up_open_well_is_caught(self):
        def wall(x, way):
            a, b, c, d = (x, -1, 0), (x, 1, 0), (x, 1, 1), (x, -1, 1)
            return [("", t, "") for t in (((a, b, c), (a, c, d)) if way > 0 else ((a, c, b), (a, d, c)))]
        self.assertFalse(covered_from(wall(0.8, 1), (1.0, 0.0, 0.5), (0, -1)), "a lining one face thick, turned to the road")
        self.assertTrue(covered_from(wall(0.8, -1), (1.0, 0.0, 0.5), (0, -1)))

    def test_every_lens_shows_from_where_it_faces(self):
        for aid in TEN:
            faces = coloured(aid)
            lights = [e for e in sidecar(aid)["emitters"].values() if e["kind"] == "light"]
            for name, tris in model(aid).items():
                if not name.startswith("Light_"):
                    continue
                for box in boxes_of(tris):
                    lo, hi = box
                    mid = [(lo[k] + hi[k]) / 2 for k in range(3)]
                    near = min((e for e in lights if e["part"] == name), key=lambda e: math.dist(e["position"], mid))
                    off = [near["position"][k] - mid[k] for k in range(3)]
                    axis = max(range(3), key=lambda k: abs(off[k]))
                    ways = [(axis, -1 if off[axis] > 0 else 1)]
                    if axis == 2:                                       # a lamp on a roof: from the front and from behind
                        ways = [(1, 1), (1, -1)]
                    shares = [lens_share(faces, box, way) for way in ways]
                    with self.subTest(f"{aid} {name} at {[round(c, 2) for c in mid]}"):
                        self.assertGreaterEqual(max(shares) if axis == 2 else min(shares), 0.55, shares)

    def test_headlamps_are_white_and_lit(self):
        for aid in TEN:
            lights = [e for e in sidecar(aid)["emitters"].values() if e["kind"] == "light"]
            for part in ("Light_Head_L", "Light_Head_R"):
                found = [e for e in lights if e["part"] == part]
                self.assertEqual([(e["colour"], e["aim"][1] < 0) for e in found], [("cool", True)], f"{aid} {part}")

    def test_the_lift_rams_stay_on_their_pins(self):
        parts, doc = model("GV_Fire_Ladder_01"), sidecar("GV_Fire_Ladder_01")["parts"]
        bed = doc["LadderBed"]
        for side in "LR":
            ram, rod = doc[f"Ram_{side}"], doc[f"RamRod_{side}"]
            foot, pin = ram["pivot"], ram["follow"]["pin"]
            for name in ("", "LadderBed"):
                at = foot if name == "" else pin
                body = parts["Turntable"] if name == "" else parts[name]
                self.assertLess(min(math.dist(p[1:], at[1:]) for t in body for p in t if abs(p[0] - at[0]) < 0.2), 0.06, f"no pin {name}")
            reach = max(math.dist(p[1:], foot[1:]) for t in parts[f"Ram_{side}"] for p in t)
            tail = min(math.dist(p[1:], foot[1:]) for t in parts[f"RamRod_{side}"] for p in t)
            tip = max(p[1] for t in parts[f"RamRod_{side}"] for p in t), min(p[1] for t in parts[f"RamRod_{side}"] for p in t)
            self.assertAlmostEqual(tip[1], pin[1], delta=0.06, msg="the rod's end is not on its pin at rest")
            length = math.dist(pin[1:], foot[1:])
            moved = turned(pin, bed["pivot"], "x", bed["limit"])
            self.assertAlmostEqual(-ram["limit"], abs(math.degrees(math.atan2(moved[2] - foot[2], moved[1] - foot[1])
                                                                   - math.atan2(pin[2] - foot[2], pin[1] - foot[1]))), delta=0.5)
            stretch = math.dist(moved[1:], foot[1:]) - length
            self.assertAlmostEqual(abs(rod["limit"]), stretch, delta=0.02, msg="full up, the rod's end is off its pin")
            for share in (0.0, 0.25, 0.5, 0.75, 1.0):
                out = math.dist(turned(pin, bed["pivot"], "x", bed["limit"] * share)[1:], foot[1:]) - length
                self.assertLess(tail + out, reach - 0.05, f"the rod leaves its cylinder at {share}")

    def test_the_rod_ends_stay_on_their_pins(self):
        parts, doc = model("GV_Fire_Ladder_01"), sidecar("GV_Fire_Ladder_01")["parts"]
        bed = doc["LadderBed"]
        for side, sign in (("L", 1), ("R", -1)):
            rod = f"RamRod_{side}"
            end = min((p for t in parts[rod] for p in t), key=lambda p: p[1])
            lug = [doc[f"Ram_{side}"]["pivot"][0], end[1], doc[f"Ram_{side}"]["follow"]["pin"][2]]
            self.assertEqual(lug[0] * sign > 0, True)
            for share in (0.0, 0.5, 1.0):
                gap = math.dist(rod_end(doc, side, lug, share), turned(lug, bed["pivot"], "x", bed["limit"] * share))
                self.assertLess(gap, 0.01, f"{rod} at {share}: {gap:.3f} m off its pin")

    def test_the_outrigger_beams_stay_in_their_housing(self):
        parts, doc = model("GV_Fire_Ladder_01"), sidecar("GV_Fire_Ladder_01")["parts"]
        for name in (n for n in parts if n.startswith("Outrigger_")):
            side = 1 if name.endswith("L") else -1
            beam = [side * p[0] for t in parts[name] for p in t]
            self.assertLess(min(beam) + abs(doc[name]["limit"]), 0.45, f"{name} comes out of its housing")
            self.assertGreater(max(beam), 1.0)

if __name__ == "__main__":
    unittest.main()
