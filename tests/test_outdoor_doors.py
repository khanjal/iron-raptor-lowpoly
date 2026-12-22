"""The doors and lids of the outdoor models, moved as interactions.json says and read straight from the GLBs. Standard library only.

Two things are asked: over 21 steps of the swing or slide no edge of the moving part goes through a face of the body (nor the other way round),
and on an undamaged model the shut part leaves no daylight wider than 5 mm between itself and what is round it, seen face on.
Positions are in Blender space (X right, Y back, Z up), metres, like interactions.json.
"""
import itertools
import json
import math
import unittest
from pathlib import Path

from tests.glbrig import accessor, apply, compose, cross, dot, read, sub, times

MODELS = Path(__file__).resolve().parent.parent / "site" / "models"
IDS = ("FM_Barn_01", "FM_Barn_Damaged_01", "FM_ChickenCoop_01", "FM_Farmhouse_01", "FM_Farmhouse_Damaged_01", "FM_Outhouse_01", "FM_Shed_01",
       "FM_Shed_Damaged_01", "FM_Silo_01", "FM_Workshop_01", "FM_Workshop_Damaged_01", "GB_Diner_01", "GB_Diner_Damaged_01", "GB_Garage_01",
       "GB_Garage_Damaged_01", "GB_TownHouse_01", "GB_TownHouse_Damaged_01", "GB_Trailer_01", "GB_Trailer_Damaged_01", "GI_Mailbox_01", "GT_Crate_01")
NOT_A_LID = ("Flag",)
STEPS = 21
THROUGH = 0.0005                  # how far past a face an edge must reach to count: less than this is two things touching
SHUT = 0.0051
CELL = 0.25
DEPTH = {"GB_Garage_01": 0.3}     # how far behind or before a part still shuts it off; the garage floor's edge is 0.23 m off the door
IDENTITY = [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0]]


def load(model):
    """The triangles of a model as ({role: triangles of that moving part}, triangles of the body), and the parts' entries."""
    doc, binary = read(MODELS / (model + ".glb"))
    spec = json.loads((MODELS / (model + ".interactions.json")).read_text(encoding="utf-8"))["parts"]
    parts, body = {role: [] for role in spec}, []

    def visit(index, above, into):
        node = doc["nodes"][index]
        here = times(above, compose(node.get("translation", (0, 0, 0)), node.get("rotation", (0, 0, 0, 1)), node.get("scale", (1, 1, 1))))
        into = parts.get(node.get("name", "").split(".")[0], into)
        if "mesh" in node:
            for prim in doc["meshes"][node["mesh"]]["primitives"]:
                pts = [apply(here, p) for p in accessor(doc, binary, prim["attributes"]["POSITION"])]
                pts = [(x, -z, y) for x, y, z in pts]
                order = [i[0] for i in accessor(doc, binary, prim["indices"])]
                into.extend(tuple(pts[i] for i in order[k:k + 3]) for k in range(0, len(order), 3))
        for child in node.get("children", ()):
            visit(child, here, into)

    for root in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        visit(root, IDENTITY, body)
    return parts, body, spec


def direction(axis):
    """A part's axis as a unit vector: "x", "y", "z" or three numbers for a slanted hinge line."""
    if isinstance(axis, str):
        return tuple(float(n == "xyz".index(axis)) for n in range(3))
    long = math.hypot(*axis)
    return tuple(v / long for v in axis)


def posed(tris, entry, fraction):
    """The part's triangles at `fraction` of its travel; they were exported `rest` of the way along."""
    amount = entry["limit"] * fraction - entry.get("rest", 0.0)
    along = direction(entry["axis"])
    if entry["kind"] in ("slide", "lift"):
        return [tuple(tuple(c + amount * a for c, a in zip(p, along)) for p in t) for t in tris]
    c, s, pivot = math.cos(math.radians(amount)), math.sin(math.radians(amount)), entry["pivot"]
    x, y, z = along

    def turn(p):
        v = [p[n] - pivot[n] for n in range(3)]
        across = (y * v[2] - z * v[1], z * v[0] - x * v[2], x * v[1] - y * v[0])
        on = (x * v[0] + y * v[1] + z * v[2]) * (1 - c)
        return tuple(pivot[n] + v[n] * c + across[n] * s + along[n] * on for n in range(3))

    return [tuple(turn(p) for p in t) for t in tris]


def box(tri):
    return tuple(min(p[k] for p in tri) for k in range(3)), tuple(max(p[k] for p in tri) for k in range(3))


def prepared(tri):
    """(low corner, high corner, corners, unit normal, the plane's offset, one inward plane per edge), or None for a sliver."""
    normal = cross(sub(tri[1], tri[0]), sub(tri[2], tri[0]))
    length = math.sqrt(dot(normal, normal))
    if length < 1e-10:
        return None
    normal = tuple(v / length for v in normal)
    edges = []
    for k in range(3):
        inward = cross(normal, sub(tri[k], tri[k - 1]))
        size = math.sqrt(dot(inward, inward))
        inward = tuple(v / size for v in inward)
        edges.append((inward, dot(inward, tri[k - 1]) + THROUGH))
    return (*box(tri), tri, normal, dot(normal, tri[0]), edges)


def pierces(one, other):
    """Whether an edge of one prepared triangle goes through the inside of another, by more than THROUGH."""
    _, _, corners, _, _, _ = one
    _, _, _, (nx, ny, nz), offset, edges = other
    heights = [nx * x + ny * y + nz * z - offset for x, y, z in corners]
    if min(heights) >= -THROUGH or max(heights) <= THROUGH:
        return False
    for k in range(3):
        d0, d1 = heights[k - 1], heights[k]
        if d0 * d1 >= 0 or min(abs(d0), abs(d1)) <= THROUGH:
            continue
        p, q, f = corners[k - 1], corners[k], d0 / (d0 - d1)
        at = tuple(p[n] + (q[n] - p[n]) * f for n in range(3))
        if all(dot(inward, at) > limit for inward, limit in edges):
            return True
    return False


def meet(a, b):
    """Whether the boxes of two prepared triangles (or of anything that starts with its two corners) overlap."""
    (ax, ay, az), (bx, by, bz), (cx, cy, cz), (dx, dy, dz) = a[0], a[1], b[0], b[1]
    return ax < dx and cx < bx and ay < dy and cy < by and az < dz and cz < bz


def cells(tri, within):
    """The grid cells a prepared triangle's box reaches, as far as it lies inside the box `within`."""
    spans = [range(int(math.floor(max(tri[0][k], within[0][k]) / CELL)), int(math.floor(min(tri[1][k], within[1][k]) / CELL)) + 1) for k in range(3)]
    return itertools.product(*spans)


def goes_through(mine, near, grid, reach):
    """Whether a prepared triangle of the part and one of the body near it go through each other."""
    found = set()
    for cell in cells(mine, reach):
        found.update(grid.get(cell, ()))
    return any(meet(mine, near[n]) and (pierces(mine, near[n]) or pierces(near[n], mine)) for n in found)


def crossing_steps(part, body, entry):
    """The steps of the travel at which the part and the body go through each other."""
    swept = [posed(part, entry, k / (STEPS - 1)) for k in range(STEPS)]
    reach = box([p for step in swept for t in step for p in t])
    near = [t for t in map(prepared, body) if t and meet(t, reach)]
    grid = {}
    for n, tri in enumerate(near):
        for cell in cells(tri, reach):
            grid.setdefault(cell, []).append(n)
    return [k for k, step in enumerate(swept) if any(goes_through(mine, near, grid, reach) for mine in filter(None, map(prepared, step)))]


def covered(tris, u, v, at):
    """The stretches of the line v = `at` that the triangles cover, seen along the third axis, merged and in order."""
    spans = []
    for tri in tris:
        cuts = []
        for k in range(3):
            p, q = tri[k - 1], tri[k]
            if (p[v] - at) * (q[v] - at) < 0:
                cuts.append(p[u] + (q[u] - p[u]) * (at - p[v]) / (q[v] - p[v]))
        if len(cuts) == 2:
            spans.append((min(cuts), max(cuts)))
    merged = []
    for lo, hi in sorted(spans):
        if merged and lo <= merged[-1][1] + 1e-5:
            merged[-1][1] = max(merged[-1][1], hi)
        else:
            merged.append([lo, hi])
    return merged


def widest_hole(spans, edge):
    """The widest uncovered stretch, covered on both sides, that comes within 2 cm of the edge. Open air past the last thing is not a gap."""
    holes = [b[0] - a[1] for a, b in zip(spans, spans[1:]) if a[1] < edge + 0.02 and b[0] > edge - 0.02]
    return max(holes, default=0.0)


def daylight(part, body, depth=0.15):
    """The widest daylight at the edges of a shut part, seen face on, on scan lines across it both ways."""
    facing = [sum(abs(cross(sub(t[1], t[0]), sub(t[2], t[0]))[k]) for t in part) for k in range(3)]
    normal = facing.index(max(facing))
    lo, hi = box([p for t in part for p in t])
    round_it = part + [t for t in body if min(p[normal] for p in t) < hi[normal] + depth and max(p[normal] for p in t) > lo[normal] - depth]
    worst = 0.0
    for u in (k for k in range(3) if k != normal):
        v = 3 - normal - u
        for n in range(9):
            at = lo[v] + (hi[v] - lo[v]) * (0.137 + 0.09 * n)
            own = covered(part, u, v, at)
            if not own:
                continue
            seen = covered(round_it, u, v, at)
            start, end = own[0][0], own[-1][1]
            worst = max(worst, widest_hole(seen, start), widest_hole(seen, end))
    return worst


def shifted(tris, step):
    return [tuple(tuple(c + step[n] for n, c in enumerate(p)) for p in t) for t in tris]


class OutdoorDoors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = {model: load(model) for model in IDS}

    def doors(self):
        for model, (parts, body, spec) in self.models.items():
            for role, tris in parts.items():
                if role in NOT_A_LID:
                    continue
                others = body + [t for other, more in parts.items() if other != role for t in posed(more, spec[other], 0.0)]
                yield model, role, tris, others, spec[role]

    def test_no_door_or_lid_goes_through_the_body(self):
        for model, role, tris, body, entry in self.doors():
            with self.subTest(model=model, part=role):
                self.assertTrue(tris, "interactions.json names a part the GLB does not have")
                self.assertEqual(crossing_steps(tris, body, entry), [], "steps of 21 at which it crosses")

    def test_shut_doors_and_lids_leave_no_daylight(self):
        for model, role, tris, body, entry in self.doors():
            if "_Damaged" not in model:
                with self.subTest(model=model, part=role):
                    self.assertLessEqual(daylight(posed(tris, entry, 0.0), body, DEPTH.get(model, 0.15)), SHUT)

    def test_a_door_2_cm_out_of_place_is_caught(self):
        parts, body, spec = self.models["GB_TownHouse_01"]
        for step in ((0.02, 0, 0), (-0.02, 0, 0), (0, 0, 0.02), (0, 0, -0.02)):
            with self.subTest(shift=step):
                moved = shifted(parts["Door"], step)
                entry = dict(spec["Door"], pivot=[c + s for c, s in zip(spec["Door"]["pivot"], step)])
                self.assertTrue(crossing_steps(moved, body, entry) or daylight(moved, body) > SHUT)


if __name__ == "__main__":
    unittest.main()
