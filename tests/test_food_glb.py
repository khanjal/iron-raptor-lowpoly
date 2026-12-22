"""Every food GLB holds together, in every choice of every option group: no separate piece hangs in the air, nothing is below the floor, and no
closed shell is wound inside out (an engine that culls back faces would show holes)."""
import itertools
import json
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import paints  # noqa: E402

MODELS = ROOT / "site" / "models"
TOUCH = 0.00075            # the back of a one-sheet leaf stands 0.7 mm behind its front
GLASS = "Glass"
FORMATS = {5121: ("B", 1), 5123: ("H", 2), 5125: ("I", 4), 5126: ("f", 4)}


def read_glb(path):
    raw = path.read_bytes()
    length = struct.unpack("<I", raw[12:16])[0]
    return json.loads(raw[20:20 + length]), raw[28 + length:]


def accessor(doc, blob, index):
    acc = doc["accessors"][index]
    view = doc["bufferViews"][acc["bufferView"]]
    code, size = FORMATS[acc["componentType"]]
    width = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[acc["type"]]
    start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    stride = view.get("byteStride", size * width)
    return [struct.unpack_from(f"<{width}{code}", blob, start + i * stride) for i in range(acc["count"])]


def rotate(q, p):
    x, y, z, w = q
    tx, ty, tz = 2 * (y * p[2] - z * p[1]), 2 * (z * p[0] - x * p[2]), 2 * (x * p[1] - y * p[0])
    return (p[0] + w * tx + y * tz - z * ty, p[1] + w * ty + z * tx - x * tz, p[2] + w * tz + x * ty - y * tx)


def node_triangles(doc, blob, index, move, options=None, inherited=None):
    """[((group, choice) or None, triangle, is glass)] for a node and everything under it. `options` maps the names of the option nodes to their (group, choice)."""
    node = doc["nodes"][index]
    turn, shift = node.get("rotation", (0, 0, 0, 1)), node.get("translation", (0, 0, 0))

    def here(p):
        return move(tuple(a + b for a, b in zip(rotate(turn, p), shift)))

    option = (options or {}).get(node.get("name"), inherited)
    out = []
    for prim in doc["meshes"][node["mesh"]]["primitives"] if "mesh" in node else []:
        points = [here(p) for p in accessor(doc, blob, prim["attributes"]["POSITION"])]
        order = [i[0] for i in accessor(doc, blob, prim["indices"])]
        glass = GLASS in doc["materials"][prim["material"]]["name"]
        out += [(option, tuple(points[i] for i in order[k:k + 3]), glass) for k in range(0, len(order), 3)]
    for child in node.get("children", []):
        out += node_triangles(doc, blob, child, here, options, option)
    return out


def option_nodes(entry):
    """{node name: (group, choice)} from a manifest entry: the GLB itself says nothing about its choices."""
    return {c["node"]: (g["name"], c["name"]) for g in entry.get("options", []) for c in g["choices"] if c.get("node")}


def choices(triangles, groups):
    """Every combination the site can show, one choice of each option group at a time, as (what was chosen, triangles shown)."""
    names = [[(g["name"], c["name"]) for c in g["choices"]] + ([(g["name"], g["none"])] if g.get("none") else []) for g in groups]
    for state in itertools.product(*names):
        label = " ".join(f"{group}={choice}" for group, choice in state)
        yield label, [t for t in triangles if t[0] is None or t[0] in state]


def load(entry):
    """The triangles of a manifest entry's model, each tagged with the choice it belongs to."""
    doc, blob = read_glb(MODELS / f"{entry['id']}.glb")
    nodes = option_nodes(entry)
    return [t for i in doc["scenes"][0]["nodes"] for t in node_triangles(doc, blob, i, lambda p: p, nodes)]


def key(p):
    return tuple(round(v, 4) for v in p)


def islands(triangles):
    owner = list(range(len(triangles)))

    def find(i):
        while owner[i] != i:
            owner[i] = owner[owner[i]]
            i = owner[i]
        return i

    seen = {}
    for i, (_, tri, _) in enumerate(triangles):
        for p in tri:
            other = seen.setdefault(key(p), i)
            owner[find(i)] = find(other)
    out = {}
    for i, t in enumerate(triangles):
        out.setdefault(find(i), []).append(t)
    return list(out.values())


def inside_out(island):
    edges, volume, origin = {}, 0.0, island[0][1][0]
    for _, triangle, _ in island:
        a, b, c = (sub(p, origin) for p in triangle)
        for p, q in ((a, b), (b, c), (c, a)):
            edge = frozenset((key(p), key(q)))
            edges[edge] = edges.get(edge, 0) + 1
        volume += (a[0] * (b[1] * c[2] - b[2] * c[1]) + a[1] * (b[2] * c[0] - b[0] * c[2]) + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6
    return all(n == 2 for n in edges.values()) and volume < -1e-10


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def segment_distance(p, a, b):
    ab, ap = sub(b, a), sub(p, a)
    t = max(0.0, min(1.0, dot(ap, ab) / (dot(ab, ab) or 1.0)))
    d = (ap[0] - ab[0] * t, ap[1] - ab[1] * t, ap[2] - ab[2] * t)
    return dot(d, d) ** 0.5


def point_distance(p, tri):
    a, b, c = tri
    n = cross(sub(b, a), sub(c, a))
    area = dot(n, n)
    if area > 1e-20 and all(dot(cross(sub(v, u), sub(p, u)), n) >= 0 for u, v in ((a, b), (b, c), (c, a))):
        return abs(dot(sub(p, a), n)) / area ** 0.5
    return min(segment_distance(p, a, b), segment_distance(p, b, c), segment_distance(p, c, a))


def pierces(p, q, tri):
    a, b, c = tri
    n = cross(sub(b, a), sub(c, a))
    dp, dq = dot(sub(p, a), n), dot(sub(q, a), n)
    if dp * dq >= 0:
        return False
    hit = tuple(p[i] + (q[i] - p[i]) * dp / (dp - dq) for i in range(3))
    return all(dot(cross(sub(v, u), sub(hit, u)), n) >= 0 for u, v in ((a, b), (b, c), (c, a)))


def box(island):
    points = [p for _, tri, _ in island for p in tri]
    return tuple(min(p[i] for p in points) for i in range(3)), tuple(max(p[i] for p in points) for i in range(3))


def meet(a, b, reach):
    return all(a[0][i] <= b[1][i] + reach and b[0][i] <= a[1][i] + reach for i in range(3))


def spans(island):
    """Each triangle of an island with its own bounds."""
    return [(tri, (tuple(map(min, *tri)), tuple(map(max, *tri)))) for _, tri, _ in island]


def corner_contacts(island, box_of_other, near):
    """The corners of `island` within TOUCH of the other."""
    corners = {p for _, tri, _ in island for p in tri}
    reach = (p for p in corners if meet((p, p), box_of_other, TOUCH))
    return {key(p) for p in reach if any(meet((p, p), b, TOUCH) and point_distance(p, tri) <= TOUCH for tri, b in near)}


def crossing(u, v, tri):
    """Where the segment u-v goes through the plane of a triangle it pierces."""
    a, b, c = tri
    n = cross(sub(b, a), sub(c, a))
    du, dv = dot(sub(u, a), n), dot(sub(v, a), n)
    return tuple(u[i] + (v[i] - u[i]) * du / (du - dv) for i in range(3))


def edge_contacts(island, box_of_other, near):
    """Where edges of `island` pass through the other."""
    edges = (edge for _, (p, q, r), _ in island for edge in ((p, q), (q, r), (r, p)))
    spanned = ((u, v, (tuple(map(min, u, v)), tuple(map(max, u, v)))) for u, v in edges)
    return {key(crossing(u, v, tri)) for u, v, span in spanned if meet(span, box_of_other, 0)
            for tri, b in near if meet(span, b, 0) and pierces(u, v, tri)}


def enough(points, size):
    """Whether contact at `points` holds a piece up: one touching point only does for a mark under 12 mm, two only well apart (a hinge line)."""
    if len(points) > 2 or (points and size < 0.012):
        return True
    return any(sum(x * x for x in sub(a, b)) > 0.003 ** 2 for a, b in itertools.combinations(points, 2))


def meeting(one, other, one_box, other_box, near_one, near_other):
    """The places where two islands meet."""
    points = corner_contacts(one, other_box, near_other) | corner_contacts(other, one_box, near_one)
    return points | edge_contacts(one, other_box, near_other) | edge_contacts(other, one_box, near_one)


def grounded(parts, boxes):
    """The islands that need nothing under them: on the floor, glass, or shut inside glass."""
    glass = [j for j in range(len(parts)) if parts[j][0][2]]
    low = {i for i in range(len(parts)) if boxes[i][0][1] <= TOUCH or i in glass}
    return low | {i for i in range(len(parts)) if any(j != i and part_box_inside(boxes[i], boxes[j]) for j in glass)}


def held_pieces(parts, boxes, near, seen):
    """The islands that stand on the floor, or are glass, or are inside glass, and everything resting on those in turn: a piece is held once it
    meets what is already held in enough places."""
    def contacts(i, j):                                            # the same two pieces recur in every choice: ask once
        pair = frozenset((frozenset(t[1] for t in parts[i]), frozenset(t[1] for t in parts[j])))
        if pair not in seen:
            seen[pair] = meeting(parts[i], parts[j], boxes[i], boxes[j], near[i], near[j])
        return seen[pair]

    held = grounded(parts, boxes)
    size = [max(sub(box_of[1], box_of[0])) for box_of in boxes]
    points = [set() for _ in parts]
    frontier = list(held)
    while frontier:
        j = frontier.pop()
        for i in range(len(parts)):
            if i not in held and meet(boxes[i], boxes[j], TOUCH):
                points[i] |= contacts(i, j)
                if enough(points[i], size[i]):
                    held.add(i)
                    frontier.append(i)
    return held


def faults(triangles, seen):
    parts = islands(triangles)
    boxes = [box(part) for part in parts]
    near = [spans(part) for part in parts]
    held = held_pieces(parts, boxes, near, seen)
    out = []
    for i, part in enumerate(parts):
        low = boxes[i][0]
        if low[1] < -TOUCH:
            out.append(f"{-low[1] * 1000:.1f} mm below the floor")
        if inside_out(part):
            out.append(f"a shell of {len(part)} triangles is inside out")
        if i not in held:
            out.append(f"a piece of {len(part)} triangles {low[1] * 1000:.0f} mm up rests on nothing")
    return out


def part_box_inside(inner, outer):
    return all(inner[0][i] >= outer[0][i] - 0.001 and inner[1][i] <= outer[1][i] + 0.001 for i in range(3))


def food_entries():
    manifest = json.loads((MODELS.parent / "manifest.json").read_text(encoding="utf-8"))
    return [a for a in manifest["assets"] if a["id"].startswith("FD_")]


class FoodHoldsTogether(unittest.TestCase):
    def test_no_floating_sunken_or_inside_out_pieces(self):
        entries = food_entries()
        self.assertGreater(len(entries), 50)
        bad = []
        for entry in entries:
            seen = {}
            for choice, shown in choices(load(entry), entry.get("options", [])):
                bad += [f"{entry['id']} {choice}: {fault}" for fault in faults(shown, seen)]
        self.assertEqual(bad, [])

    def test_every_option_node_is_told_apart(self):
        for entry in food_entries():
            tagged = {t[0] for t in load(entry) if t[0]}
            self.assertEqual(tagged, set(option_nodes(entry).values()), entry["id"])

    def test_a_floating_topping_is_found(self):
        def tetrahedron(x, y, size):
            a, b, c, d = (x, y, 0), (x + size, y, 0), (x, y + size, 0), (x, y, size)
            return [(a, c, b), (a, b, d), (b, c, d), (a, d, c)]

        def tagged(option, triangles):
            return [(option, t, False) for t in triangles]

        groups = [{"name": "Topping", "choices": [{"name": "Near"}, {"name": "Far"}], "none": "Plain"}]
        body = tagged(None, tetrahedron(0.0, 0.0, 0.02))
        model = body + tagged(("Topping", "Near"), tetrahedron(0.004, 0.014, 0.004)) + tagged(("Topping", "Far"), tetrahedron(0.004, 0.05, 0.004))
        found = {label for label, shown in choices(model, groups) if faults(shown, {})}
        self.assertEqual(found, {"Topping=Far"})


class FoodStaysWhereItIsPut(unittest.TestCase):
    def test_nothing_goes_through_the_floor(self):
        below = []
        for entry in food_entries():
            triangles = load(entry)
            low = min(point[1] for _, triangle, _ in triangles for point in triangle)
            if low < -0.001:
                below.append(f"{entry['id']}: {low * 1000:.1f} mm")
        self.assertEqual(below, [])

    def test_no_fry_pokes_through_the_carton(self):
        entry = next(entry for entry in food_entries() if entry["id"] == "FD_Fries_01")
        triangles = load(entry)
        fresh = [point for tag, triangle, _ in triangles if tag == ("Condition", "Fresh") for point in triangle]
        # the carton (the body) is 8.6 cm wide at its mouth and narrower below; a standing fry stays inside that taper
        half = lambda height: 0.030 + 0.013 * height / 0.062
        self.assertEqual([p for p in fresh if p[1] < 0.062 and abs(p[0]) > half(p[1])], [])


def needles(triangles):
    """How many triangles are over 15 mm long and more than 12 times as long as they are tall."""
    count = 0
    for a, b, c in triangles:
        longest = max(dot(sub(p, q), sub(p, q)) for p, q in ((a, b), (b, c), (c, a)))
        area = cross(sub(b, a), sub(c, a))
        count += longest > 0.015 ** 2 and longest > 12 * dot(area, area) ** 0.5
    return count


class FoodGoneOff(unittest.TestCase):
    def test_blocks_of_dairy_slump_in_broad_planes(self):
        entries = [e for e in food_entries() if e["id"] in ("FD_Butter_01", "FD_CheeseWedge_01")]
        self.assertEqual(len(entries), 2)
        for entry in entries:                    # fans of needle-thin triangles read as torn paper
            rotten = [tri for tag, tri, _ in load(entry) if tag == ("Condition", "Rotten")]
            self.assertLess(needles(rotten), 20, entry["id"])


def corners(triangles):
    return {p for tri in triangles for p in tri}


def gap(points, triangles):
    """The median distance from `points` to the nearest of `triangles`."""
    spanned = [(tri, (tuple(map(min, *tri)), tuple(map(max, *tri)))) for tri in triangles]

    def nearest(p):
        near = [point_distance(p, tri) for tri, b in spanned if meet((p, p), b, 0.012)]
        return min(near, default=0.012)

    found = sorted(nearest(p) for p in points)
    return found[len(found) // 2]


def condition_of(triangles, choice):
    return [tri for tag, tri, _ in triangles if tag == ("Condition", choice)]


class FoodOnTheTurn(unittest.TestCase):
    def test_every_topping_lies_on_the_rotten_food_too(self):
        hovering = []
        for entry in food_entries():
            triangles = load(entry)
            body = [tri for tag, tri, _ in triangles if tag is None]
            toppings = {tag for tag, _, _ in triangles if tag and tag[0] == "Topping" and tag[1] != "Plain"}
            if not condition_of(triangles, "Rotten"):
                continue
            for tag in sorted(toppings):
                points = corners([tri for t, tri, _ in triangles if t == tag])
                fresh, rotten = (gap(points, body + condition_of(triangles, c)) for c in ("Fresh", "Rotten"))
                if rotten > fresh + 0.0015:
                    hovering.append(f"{entry['id']} {tag[1]}: {rotten * 1000:.1f} mm, {fresh * 1000:.1f} fresh")
        self.assertEqual(hovering, [])

    def test_rotten_changes_shape_not_only_colour(self):
        def places(triangles):
            return {tuple(round(v * 2000) for v in p) for p in corners(triangles)}

        for entry in food_entries():
            triangles = load(entry)
            fresh, rotten = (places(condition_of(triangles, c)) for c in ("Fresh", "Rotten"))
            if rotten:
                self.assertLess(len(rotten & fresh), 0.8 * len(rotten), entry["id"])

    def test_plates_tins_and_stands_do_not_rot(self):
        dishes = ("FD_Pie_01", "FD_Cake_01", "FD_Steak_01", "FD_Sausages_01", "FD_TurkeyRoast_01", "FD_TVDinner_01")
        entries = [e for e in food_entries() if e["id"] in dishes]
        self.assertEqual(len(entries), len(dishes))
        for entry in entries:
            triangles = load(entry)
            fresh, rotten = (condition_of(triangles, c) for c in ("Fresh", "Rotten"))
            floor = {key(p) for p in corners(fresh) if p[1] < 0.0005}
            self.assertEqual(floor - {key(p) for p in corners(rotten)}, set(), entry["id"])


class FoodNames(unittest.TestCase):
    def test_no_mesh_is_numbered(self):
        numbered = []
        for entry in food_entries():
            doc, _ = read_glb(MODELS / f"{entry['id']}.glb")
            numbered += [f"{entry['id']} {m['name']}" for m in doc["meshes"] + doc["nodes"] if m.get("name", "")[-4:-3] == "."]
        self.assertEqual(numbered, [])


# half width and half depth inside each serving of fries: (at its floor, at its rim, the rim's height)
FRY_ROOM = {
    "FD_Fries_Tray_01": ((0.056, 0.038), (0.078, 0.056), 0.026),
    "FD_Fries_Plate_01": ((0.074, 0.074), (0.108, 0.108), 0.015),
    "FD_Fries_Clamshell_01": ((0.083, 0.060), (0.092, 0.066), 0.030),
}


class FoodStaysInItsDish(unittest.TestCase):
    def test_no_fry_leaves_its_tray_plate_or_box_in_any_state(self):
        out = []
        for entry in food_entries():
            if entry["id"] not in FRY_ROOM:
                continue
            low, high, rim = FRY_ROOM[entry["id"]]
            for tag, triangle, _ in load(entry):
                for x, up, deep in triangle if tag else ():
                    share = min(max(up / rim, 0.0), 1.0)
                    wide, far = (a + (b - a) * share for a, b in zip(low, high))
                    if abs(x) > wide or abs(deep) > far:
                        out.append(f"{entry['id']} {tag}: {x * 1000:.0f}, {up * 1000:.0f}, {deep * 1000:.0f} mm")
        self.assertEqual(out[:8], [])


class FoodPartLists(unittest.TestCase):
    def test_every_listed_part_is_on_its_model(self):
        entries = paints.palette_entries()
        names = [name for name, _ in entries]
        for aid, listed in paints.part_lists().items():
            on_model = {names[swatch] for swatch in paints.surface_by_swatch(MODELS / f"{aid}.glb") if swatch < len(names)}
            self.assertEqual([sw for sw in listed if sw not in on_model], [], aid)


if __name__ == "__main__":
    unittest.main()
