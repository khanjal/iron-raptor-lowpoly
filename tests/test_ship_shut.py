"""The ships with everything shut, read straight from the GLBs. Standard library only.

Two things are asked: a shut door, ramp, lid or canopy leaves no daylight wider than 5 mm (the outdoor doors' measure), and from a seated person's eyes on
every seat nothing outside is seen except through glass: every line of sight ends on the front of a face. The lines of sight are the pixels of the six faces
of a cube round the eye, so a slot or a hole between two parts shows however it was built.
"""
import json
import math
import unittest

from tests.glbrig import accessor, apply, compose, cross, dot, read, sub, times
from tests.test_outdoor_doors import IDENTITY, MODELS, SHUT, daylight, posed

SHIPS = tuple(sorted(f.name.split(".")[0] for pattern in ("SH_*", "GV_Ship*", "GV_CrashedShip*") for f in MODELS.glob(pattern + ".interactions.json")))
FURNITURE = ("GV_ShipHelm_01", "GV_ShipMess_01")    # seats that stand in a ship: no hull of their own
TORN = ("GV_CrashedShip_01",)                       # the hull is broken open by design
EYE = 0.62                                          # a seated person's eyes above the seat
BESIDE = 0.02                                                # a locker stands in a room: only what is this near its door is its cupboard
PIXELS = 192                                        # a side of each cube face: 0.6 degrees or finer, so 2 cm at 2 m


def own_cupboard(door, others):
    """The triangles that lie wholly within BESIDE of a locker's door, seen face on: its cupboard, without the floor and what stands next to it."""
    spans = [(min(p[n] for t in door for p in t), max(p[n] for t in door for p in t)) for n in range(3)]
    face = sorted(range(3), key=lambda n: spans[n][1] - spans[n][0])[1:]
    return [t for t in others if all(spans[n][0] - BESIDE <= p[n] <= spans[n][1] + BESIDE for p in t for n in face)]


def load(model):
    """The model as [(role of the moving part or None, triangle, seen from, is glass)] in Blender space, and its sidecar."""
    doc, binary = read(MODELS / (model + ".glb"))
    spec = json.loads((MODELS / (model + ".interactions.json")).read_text(encoding="utf-8"))
    roles = spec.get("parts", {})
    tris = []
    over = spec["over"] = {}                                 # part -> the part it rides on (a door on a pod that lowers)

    def visit(index, above, role):
        node = doc["nodes"][index]
        here = times(above, compose(node.get("translation", (0, 0, 0)), node.get("rotation", (0, 0, 0, 1)), node.get("scale", (1, 1, 1))))
        name = node.get("name", "").split(".")[0]
        if name in roles and role:
            over[name] = role
        role = name if name in roles else role
        for prim in doc["meshes"][node["mesh"]]["primitives"] if "mesh" in node else ():
            material = doc["materials"][prim["material"]]
            pts = [apply(here, p) for p in accessor(doc, binary, prim["attributes"]["POSITION"])]
            pts = [(x, -z, y) for x, y, z in pts]
            order = [i[0] for i in accessor(doc, binary, prim["indices"])]
            glass = "glass" in material.get("name", "").lower()
            both = glass or material.get("doubleSided", False)
            tris.extend((role, tuple(pts[i] for i in order[k:k + 3]), both, glass) for k in range(0, len(order), 3))
        for child in node.get("children", ()):
            visit(child, here, role)

    for root in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        visit(root, IDENTITY, None)
    return tris, spec


def closed(tris, spec, role):
    """A part's triangles shut, carried with whatever it rides on when that is shut too."""
    parts = spec["parts"]
    out = posed(tris, parts[role], 0.0)
    while role in spec["over"]:
        role = spec["over"][role]
        out = posed(out, parts[role], 0.0)
    return out


def shut(tris, spec):
    """The triangles with every moving part at the start of its travel: doors, ramps, lids and canopies shut, legs stowed."""
    parts = spec.get("parts", {})
    out = [(tri, both) for role, tri, both, _ in tris if role is None]
    for name, entry in parts.items():
        mine = [(tri, both) for role, tri, both, _ in tris if role == name]
        out.extend(zip(closed([t for t, _ in mine], spec, name), [b for _, b in mine]))
    return out


def clipped(corners, near=1e-4):
    """The part of a polygon of (w, x, y) points in front of the eye."""
    out = []
    for k, p in enumerate(corners):
        q = corners[k - 1]
        if (p[0] > near) != (q[0] > near):
            f = (near - q[0]) / (p[0] - q[0])
            out.append(tuple(q[n] + (p[n] - q[n]) * f for n in range(3)))
        if p[0] > near:
            out.append(p)
    return out


def paint(rows, shape):
    """Mark the pixels of a cube face that a convex polygon of screen points (-1..1) covers."""
    size = len(rows)
    ys = [y for _, y in shape]
    first = max(0, math.ceil((min(ys) + 1) * size / 2 - 0.5 - 1e-7))
    last = min(size - 1, math.floor((max(ys) + 1) * size / 2 - 0.5 + 1e-7))
    for j in range(first, last + 1):
        y = (j + 0.5) * 2 / size - 1
        xs = []
        for k, (x1, y1) in enumerate(shape):
            x0, y0 = shape[k - 1]
            if min(y0, y1) - 1e-9 <= y <= max(y0, y1) + 1e-9:
                xs.extend((x0, x1) if abs(y1 - y0) < 1e-12 else (x0 + (x1 - x0) * min(1.0, max(0.0, (y - y0) / (y1 - y0))),))
        if xs:
            a = max(0, math.ceil((min(xs) + 1) * size / 2 - 0.5 - 1e-6))
            b = min(size - 1, math.floor((max(xs) + 1) * size / 2 - 0.5 + 1e-6))
            if b >= a:
                rows[j][a:b + 1] = b"\x01" * (b - a + 1)


def escapes(eye, tris, size=PIXELS):
    """The directions from `eye` in which no face is seen, as unit vectors. `tris` are (triangle, seen from both sides)."""
    seen = [sub(tri[0], eye) for tri, both in tris]
    front = [tri for (tri, both), to in zip(tris, seen) if both or dot(cross(sub(tri[1], tri[0]), sub(tri[2], tri[0])), to) < 0]
    out = []
    for axis in range(3):
        u, v = (axis + 1) % 3, (axis + 2) % 3
        for sign in (1.0, -1.0):
            rows = [bytearray(size) for _ in range(size)]
            for tri in front:
                poly = clipped([(sign * (p[axis] - eye[axis]), p[u] - eye[u], p[v] - eye[v]) for p in tri])
                if poly and not any(all(side * p[n] > p[0] for p in poly) for n in (1, 2) for side in (1, -1)):
                    paint(rows, [(x / w, y / w) for w, x, y in poly])
            for j, row in enumerate(rows):
                for i in (i for i, hit in enumerate(row) if not hit):
                    d = [0.0, 0.0, 0.0]
                    d[axis], d[u], d[v] = sign, (i + 0.5) * 2 / size - 1, (j + 0.5) * 2 / size - 1
                    length = math.sqrt(dot(d, d))
                    out.append(tuple(c / length for c in d))
    return out


def first_above(tris, x, y):
    """The height of the lowest face over (x, y), or -inf where nothing is over it."""
    heights = []
    for a, b, c in tris:
        det = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(det) < 1e-9:
            continue
        u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / det
        v = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / det
        if u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6:
            heights.append(u * a[2] + v * b[2] + (1 - u - v) * c[2])
    return min(heights, default=-math.inf)


def seats(spec):
    return {name: s["position"] for name, s in spec.get("slots", {}).items() if name.startswith("Seat")}


class ShipsShut(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = {model: load(model) for model in SHIPS}

    def test_the_ships_are_all_here(self):
        self.assertGreaterEqual(len(SHIPS), 14)

    def test_shut_doors_ramps_lids_and_canopies_leave_no_daylight(self):
        for model, (tris, spec) in self.models.items():
            parts = spec.get("parts", {})
            for role, entry in parts.items():
                if role.startswith("ShipLeg") or role == "LiftDisc":        # a leg and a lift are not doors
                    continue
                mine = closed([t for r, t, _, _ in tris if r == role], spec, role)
                others = [t for r, t, _, _ in tris if r is None]
                others += [t for name in parts if name != role for t in closed([t for r, t, _, _ in tris if r == name], spec, name)]
                with self.subTest(model=model, part=role):
                    self.assertTrue(mine, "interactions.json names a part the GLB does not have")
                    self.assertLessEqual(daylight(mine, own_cupboard(mine, others) if role.startswith("Locker") else others), SHUT)

    def test_nothing_outside_is_seen_from_a_seat_except_through_glass(self):
        for model, (tris, spec) in self.models.items():
            if model in FURNITURE or model in TORN or not seats(spec):
                continue
            closed = shut(tris, spec)
            for name, at in seats(spec).items():
                with self.subTest(model=model, seat=name):
                    out = escapes((at[0], at[1], at[2] + EYE), closed)
                    where = [round(sum(d[k] for d in out) / len(out), 2) for k in range(3)] if out else None
                    self.assertEqual(len(out), 0, f"lines of sight that get out, on average towards {where}")

    def test_the_saucers_pod_is_not_cut_open_from_below(self):
        """A room cut for a moving part's swing must not break through the pod's chamfered foot: from below, the first face is the foot."""
        tris, spec = self.models["SH_GreySaucer_01"]
        pod = closed([t for r, t, _, _ in tris if r == "ShipPod"], spec, "ShipPod")
        foot = first_above(pod, 0.0, 2.0)                                 # the pod's flat underside, beside the beam emitter
        deep = [(x / 20, y / 20) for x in range(-22, 23) for y in range(66, 84) if first_above(pod, x / 20, y / 20) > foot + 0.125]
        self.assertEqual(deep, [], "open from below at these (x, y)")

    def test_the_saucers_lift_and_ramp_move_only_with_the_pod_down(self):
        parts = json.loads((MODELS / "SH_GreySaucer_01.interactions.json").read_text(encoding="utf-8"))["parts"]
        for role in ("LiftDisc", "ShipRamp"):
            self.assertEqual(parts[role].get("under"), ["ShipPod"], role)

    def test_a_hole_in_a_box_is_caught(self):
        def wall(a, b, c, d):
            return [((a, b, c), True), ((a, c, d), True)]
        corner = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        faces = [[0, 1, 3, 2], [4, 5, 7, 6], [0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]]
        box = [t for f in faces for t in wall(*(corner[i] for i in f))]
        self.assertEqual(escapes((0.0, 0.0, 0.0), box, 32), [])
        self.assertTrue(escapes((0.0, 0.0, 0.0), box[1:], 32))


if __name__ == "__main__":
    unittest.main()
