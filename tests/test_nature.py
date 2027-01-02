"""The nature and terrain models (NT_ ids), read from their committed GLBs: each stands on the floor or hangs from its mount, every
solid is closed and right side out, nothing floats loose and the size is the brief's (docs/assets/briefs/nature.md)."""
import json
import sys
import unittest
from collections import Counter
from functools import cached_property, lru_cache
from itertools import chain
from math import dist

from tests import glbflicker
from tests.glbrig import accessor, cross, dot, hit, read, sub
from tests.test_furniture_hinges import ROOT, add, rotate
from tools.catalog_park import TREES       # the far park trees: tests/test_park.py measures them

sys.path.insert(0, str(ROOT / "tools"))
import paints  # noqa: E402

SCREEN_CELL = (13, 3)                       # the palette's "screen" swatch, standing for a screen's own picture

MOUNT = 0.002       # m: how near the floor, or a hanging model's mount, a model has to reach
SHARE = 0.15        # how far a size may be from the brief's
HANGING = ("nature/cave/stalactite", "nature/ice/icicles")
SCATTERED = ("NT_Pebbles_01", "NT_LilyPad_01", "NT_LogPile_02",     # loose stones, pads or billets lying apart
             "NT_SteppingStones_01", "NT_SteppingStones_02")
RAY = (0.3713, 0.5571, 0.7431)
# width, depth, height in metres, as the brief's table has them; None where it gives no number
SIZES = {
    "NT_Boulder_01": (1.5, 1.2, 1.0), "NT_Boulder_02": (1.7, 1.2, 1.3), "NT_Boulder_03": (2.0, 1.3, 1.1),
    "NT_RockCluster_01": (1.8, 1.4, 0.7), "NT_RockCluster_02": (1.6, 1.2, 1.3), "NT_FlatStone_01": (0.55, 0.42, 0.07),
    "NT_FlatStone_02": (0.6, 0.5, 0.2), "NT_Pebbles_01": (0.45, None, None), "NT_Pebbles_02": (0.22, 0.2, 0.36),
    "NT_Stalagmite_01": (0.45, 0.45, 1.1), "NT_Stalagmite_02": (0.9, 0.7, 0.8), "NT_Stalactite_01": (0.8, 0.5, 0.9),
    "NT_Stalactite_02": (0.9, 0.2, 0.6), "NT_IceBlock_01": (1.02, 0.51, 0.25), "NT_IceBlock_02": (0.7, 0.5, 0.45),
    "NT_Icicles_01": (1.0, None, 0.55), "NT_Icicles_02": (0.4, None, 0.8),
    "NT_Log_01": (2.4, None, None), "NT_Log_02": (1.7, None, None), "NT_HollowLog_01": (1.6, 0.55, 0.55),
    "NT_HollowLog_02": (1.3, 0.55, 0.55), "NT_Stump_01": (None, None, 0.42), "NT_Stump_02": (None, None, 1.0),
    "NT_Branch_01": (1.5, None, None), "NT_Branch_02": (1.0, None, None), "NT_LogPile_01": (1.3, 0.42, 0.75),
    "NT_LogPile_02": (1.2, 0.8, 0.5), "NT_Driftwood_01": (1.3, None, None), "NT_Driftwood_02": (0.9, 0.7, 0.65),
    "NT_FlyAgaric_01": (0.15, 0.15, 0.17), "NT_FlyAgaric_02": (None, None, None), "NT_Morel_01": (0.045, 0.045, 0.12),
    "NT_Morel_02": (None, None, 0.11), "NT_BracketFungus_01": (0.8, None, None), "NT_BracketFungus_02": (None, None, 0.8),
    "NT_Puffball_01": (0.32, 0.32, 0.26), "NT_Puffball_02": (None, None, 0.06), "NT_MushroomCluster_01": (0.2, None, 0.14),
    "NT_MushroomCluster_02": (0.16, None, 0.18),
    "NT_Fern_01": (1.1, 1.1, 0.9), "NT_Fern_02": (0.5, 0.5, 0.4), "NT_Reeds_01": (None, None, 2.3),
    "NT_Reeds_02": (None, None, 1.5), "NT_Cattail_01": (None, None, 2.0), "NT_Cattail_02": (None, None, 1.4),
    "NT_LilyPad_01": (None, None, None), "NT_LilyPad_02": (0.3, None, None), "NT_Cactus_Saguaro_01": (None, None, 4.5),
    "NT_Cactus_Saguaro_02": (None, None, 1.6), "NT_Cactus_PricklyPear_01": (1.1, None, 0.9),
    "NT_Cactus_PricklyPear_02": (0.8, None, 0.35), "NT_Tumbleweed_01": (0.7, 0.7, 0.7), "NT_Tumbleweed_02": (0.82, 0.76, 0.62),
    "NT_Conifer_01": (4.0, 4.0, 10.5), "NT_ConiferFar_01": (4.0, 4.0, 10.5),
    "NT_BeanRow_01": (2.30, 1.05, 1.81), "NT_Beans_01": (0.90, 0.88, 1.80),
    "NT_CabbageField_01": (4.00, 0.46, 0.29), "NT_CabbageRow_01": (2.00, 0.45, 0.28),
    "NT_Cabbage_01": (0.42, 0.43, 0.27), "NT_CarrotField_01": (4.04, 0.38, 0.34),
    "NT_CarrotRow_01": (2.03, 0.38, 0.38), "NT_CarrotTop_01": (0.31, 0.32, 0.36),
    "NT_CoverBracken_01": (1.39, 1.45, 1.26), "NT_CoverBracken_02": (1.53, 1.46, 1.19),
    "NT_CoverGrass_01": (1.17, 1.03, 1.25), "NT_CoverGrass_02": (1.15, 1.14, 1.24),
    "NT_CoverWeeds_01": (1.05, 1.06, 1.29), "NT_CoverWeeds_02": (1.16, 1.25, 1.20),
    "NT_HayStubble_01": (4.00, 1.00, 0.18), "NT_LettuceField_01": (4.05, 0.48, 0.20),
    "NT_LettuceRow_01": (2.06, 0.42, 0.26), "NT_Lettuce_01": (0.38, 0.39, 0.25),
    "NT_PumpkinPatch_01": (4.00, 2.00, 0.38), "NT_PumpkinRow_01": (2.08, 0.62, 0.36),
    "NT_PumpkinVine_01": (0.99, 0.81, 0.31), "NT_ReedsLight_01": (1.47, 1.50, 2.09),
    "NT_TomatoRow_01": (2.30, 1.01, 1.66), "NT_Tomato_01": (0.83, 0.86, 1.66),
    "NT_FlowerBed_01": (2.00, 0.48, 0.58),
    "NT_Rose_01": (0.83, 0.96, 1.35), "NT_Hydrangea_01": (1.48, 1.59, 1.04),
    "NT_Sunflower_01": (0.57, 0.59, 2.01), "NT_SunflowerClump_01": (1.22, 1.12, 1.98),
    "NT_BushFar_01": (1.48, 1.47, 1.25), "NT_BushFar_02": (1.40, 1.35, 1.39),
    "NT_BushFar_03": (1.38, 1.37, 1.48), "NT_Bush_01": (1.51, 1.50, 1.43),
    "NT_Bush_02": (1.42, 1.43, 1.59), "NT_Bush_03": (1.53, 1.50, 1.72),
    "NT_HedgeFar_01": (2.00, 0.79, 1.25), "NT_HedgeFar_02": (2.00, 0.92, 2.00),
    "NT_Hedge_01": (2.00, 0.97, 1.25), "NT_Hedge_02": (2.00, 1.06, 2.00),
    "NT_CornStalk_01": (None, None, 2.35), "NT_CornStalk_02": (None, None, 2.23), "NT_CornStalk_03": (None, None, 2.47),
    "NT_CornStalk_Young_01": (None, None, 1.2), "NT_CornRow_01": (3.8, None, 2.4), "NT_CornFlat_01": (1.74, 1.32, 0.24),
}
# how far a model that is planted in a slope reaches under its origin
ROOTED = {"NT_Conifer_01": 0.5, "NT_ConiferFar_01": 0.5}


def assets(types):
    """The manifest's entries whose type starts with `types` (a string or a tuple of them)."""
    manifest = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
    return [a for a in manifest["assets"] if a["type"].startswith(types)]


def terrain_tables():
    """The size tables of tests/test_terrain.py: the terrain pieces and the water's edge. Imported here, as that module imports this one."""
    from tests import test_terrain
    return test_terrain.SPEC, test_terrain.WATER_SPEC


def models():
    """Every nature model that is not a plant, except what tests/test_city_view.py measures (clouds have nothing under them) and the trees of tests/test_park.py."""
    from tests import test_city_view
    elsewhere = {*test_city_view.SIZES, *TREES}
    return [a for a in assets("nature/") if not a["type"].startswith(PLANTED) and a["id"].startswith("NT_") and a["id"] not in elsewhere]


@lru_cache(maxsize=None)
def coloured(path):
    """The triangles of a model (glTF axes) and the palette cell of each: the colour is where a corner sits in the palette texture.
    Read once a model, for every rule: do not change what it returns."""
    doc, blob = read(path)
    tris, colours = [], []

    def as_is(v):
        return v

    def walk(index, place):
        node = doc["nodes"][index]
        turn, move = node.get("rotation"), node.get("translation")
        here = (lambda v: place(add(rotate(turn or (0, 0, 0, 1), v), move or (0, 0, 0)))) if turn or move else place
        for prim in doc["meshes"][node["mesh"]]["primitives"] if "mesh" in node else []:
            points = accessor(doc, blob, prim["attributes"]["POSITION"])
            if here is not as_is:
                points = [here(v) for v in points]
            cells = [(int(u * 16), int(v * 16)) for u, v in accessor(doc, blob, prim["attributes"]["TEXCOORD_0"])]
            if not paints.palette_painted(doc, prim):           # a screen's UVs run over its own picture
                cells = [SCREEN_CELL] * len(cells)
            order = [i[0] for i in accessor(doc, blob, prim["indices"])]
            for k in range(0, len(order), 3):
                tris.append(tuple(points[i] for i in order[k:k + 3]))
                colours.append(cells[order[k]])
        for child in node.get("children", []):
            walk(child, here)

    for root in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        walk(root, as_is)
    return tris, colours


def welded(tris):
    """The same triangles with corners that round to one point made that one point."""
    points = dict.fromkeys(chain.from_iterable(tris))
    for x, y, z in points:
        points[x, y, z] = (round(x, 5), round(y, 5), round(z, 5))
    return [(points[a], points[b], points[c]) for a, b, c in tris]


def edges(tri):
    a, b, c = tri
    return ((a, b) if a < b else (b, a)), ((b, c) if b < c else (c, b)), ((c, a) if c < a else (a, c))


def solids(tris):
    """The triangles grouped into the parts that are joined edge to edge."""
    by_edge, sides = {}, [edges(tri) for tri in tris]
    for i, side in enumerate(sides):
        for e in side:
            by_edge.setdefault(e, []).append(i)
    seen, out = set(), []
    for start in range(len(tris)):
        if start in seen:
            continue
        seen.add(start)
        group, todo = [], [start]
        while todo:
            at = todo.pop()
            group.append(tris[at])
            fresh = [j for e in sides[at] for j in by_edge[e] if j not in seen]
            seen.update(fresh)
            todo.extend(fresh)
        out.append(group)
    return out


def closed(solid):
    return set(Counter(chain.from_iterable(map(edges, solid))).values()) <= {2}


def surface_faults(parts):
    """The solids that are open, turned over in part, inside out or flat."""
    shut = [closed(part) for part in parts]
    out = [f"solid {i} is open" for i, whole in enumerate(shut) if not whole]
    out += [f"solid {i} has a face turned over" for i, part in enumerate(parts) if shut[i] and not one_way(part)]
    return out + [f"solid {i} is inside out or flat" for i, part in enumerate(parts) if volume(part) <= 0]


def volume(solid):
    return sum(dot(a, cross(b, c)) for a, b, c in solid) / 6


def inside(point, solid):
    return sum((hit(point, RAY, tri) or -1) > 0 for tri in solid) % 2 == 1


SLACK = 1e-9        # boxes this far apart cannot touch


def box_of(points):
    xs, ys, zs = zip(*points)
    return min(xs) - SLACK, min(ys) - SLACK, min(zs) - SLACK, max(xs) + SLACK, max(ys) + SLACK, max(zs) + SLACK


def boxes_meet(a, b):
    _, y0, z0, _, y1, z1 = a.box
    _, v0, w0, _, v1, w1 = b.box
    return v0 <= y1 and v1 >= y0 and w0 <= z1 and w1 >= z0


def apart(a, b):
    """Whether two boxes (from `box_of`) have nothing in common: then nothing in them can cross."""
    return a[3] < b[0] or b[3] < a[0] or a[4] < b[1] or b[4] < a[1] or a[5] < b[2] or b[5] < a[2]


class Solid:
    """A solid with the boxes round it, its triangles and its edges."""

    def __init__(self, tris):
        self.tris = tris
        self.box = box_of([p for tri in tris for p in tri])

    @cached_property
    def faces(self):
        return [(tri, box_of(tri)) for tri in self.tris]

    @cached_property
    def edges(self):
        return [(p, sub(q, p), box_of((p, q))) for p, q in {e for tri in self.tris for e in edges(tri)}]


def pierces(a, b):
    """Whether an edge of solid a crosses a face of solid b."""
    for p, way, around in a.edges:
        if apart(around, b.box):
            continue
        for tri, face in b.faces:
            if not apart(around, face):
                t = hit(p, way, tri)
                if t is not None and 0 <= t <= 1:
                    return True
    return False


def holds(solid, point):
    return not apart(box_of((point,)), solid.box) and inside(point, solid.tris)


def touches(a, b):
    if apart(a.box, b.box):
        return False
    return pierces(a, b) or pierces(b, a) or holds(b, a.tris[0][0]) or holds(a, b.tris[0][0])


def heights(solid):
    return [p[1] for tri in solid for p in tri]


def supported(solid, hanging):
    """On the floor, or at the mount."""
    return max(heights(solid)) > -MOUNT if hanging else min(heights(solid)) < MOUNT


def one_way(solid):
    """Whether every edge is run once in each direction by the two faces on it: a face turned over runs it the same way as its neighbour."""
    run = [(tri[i], tri[(i + 1) % 3]) for tri in solid for i in range(3)]
    ways = set(run)
    return len(ways) == len(run) and all((b, a) in ways for a, b in ways)


def loose(boxed, hanging, scattered):
    """What hangs in the air: {number of the solid: why}. A solid has to reach the floor (or mount) through solids that touch, and,
    except for the loose stones of a scattered model, touch a neighbour."""
    if len(boxed) == 1:
        return {}
    held = {i for i, a in enumerate(boxed) if supported(a.tris, hanging)}
    todo, free, met = list(held), set(range(len(boxed))) - held, set()
    while todo:
        i = todo.pop()
        found = {j for j in free if touches(boxed[i], boxed[j])}
        if found:
            met |= found | {i}
            free -= found
            todo.extend(found)
    out = {i: "has nothing under it" for i in free}
    if not scattered:                                   # the rest that have met nothing yet: the floor alone is not enough
        for i in set(range(len(boxed))) - met:
            if not any(touches(boxed[i], other) for j, other in enumerate(boxed) if j != i):
                out[i] = "touches nothing"
    return out


FLAT = 1e-4          # m: faces this near one plane are in it (less for a model under half a metre)
FACING = 0.999       # cosine of the widest angle between the normals of faces in one plane
PATCH = 1e-6         # m2: an overlap smaller than this is not seen (less, by the square, for a small model)


class Face:
    def __init__(self, tri, solid, colour):
        a, b, c = tri
        n = cross(sub(b, a), sub(c, a))
        size = dot(n, n) ** 0.5
        self.tri, self.solid, self.colour, self.area = tri, solid, colour, size / 2
        self.normal = tuple(v / size for v in n) if size else (0.0, 0.0, 0.0)
        self.box = box_of(tri)
        self.low, self.high = self.box[:3], self.box[3:]


def shared(a, b):
    """The polygon that triangle b, laid into the plane of triangle a, has in common with it."""
    out = list(b.tri)
    for i in range(3):
        p, q = a.tri[i], a.tri[(i + 1) % 3]
        inward = cross(a.normal, sub(q, p))
        length = dot(inward, inward) ** 0.5
        depths = [dot(sub(v, p), inward) / length for v in out]
        clipped = []
        for k, (v, d) in enumerate(zip(out, depths)):
            w, e = out[(k + 1) % len(out)], depths[(k + 1) % len(out)]
            if d >= 0:
                clipped.append(v)
            if d * e < 0:
                t = d / (d - e)
                clipped.append(tuple(x + (y - x) * t for x, y in zip(v, w)))
        out = clipped
        if len(out) < 3:
            return []
    return out


def area_of(polygon, normal):
    return abs(sum(dot(cross(sub(p, polygon[0]), sub(q, polygon[0])), normal) for p, q in zip(polygon[1:], polygon[2:]))) / 2


def seen(point, normal, boxed, tol):
    """Whether either side of a point of a surface is in the open: not inside any solid."""
    for way in (2 * tol, -2 * tol):
        at = tuple(p + n * way for p, n in zip(point, normal))
        if not any(holds(solid, at) for solid in boxed):
            return True
    return False


def clashes(a, b, tol):
    """Whether two faces lie in one plane in a way that could flicker: two colours, or one colour on two solids facing the same way."""
    facing = dot(a.normal, b.normal)
    if abs(facing) < FACING or (a.colour == b.colour and (a.solid == b.solid or facing < 0)):
        return False
    return all(abs(dot(sub(v, a.tri[0]), a.normal)) <= tol for v in b.tri)


def flicker(parts, colours, boxed):
    """Overlapping coplanar faces that can be seen: (solid, solid, area in mm2, middle). tests/glbflicker.py looks for the same in
    models of furniture size, from 1 cm2 of overlap up; a mushroom's spots are smaller than that, so this one goes by the model's size."""
    points = [p for part in parts for tri in part for p in tri]
    scale = min(1.0, max(max(p[k] for p in points) - min(p[k] for p in points) for k in range(3)) / 0.5)
    tol, least = max(2e-5, FLAT * scale), PATCH * scale * scale
    faces = [Face(tri, i, colours.get(tri)) for i, part in enumerate(parts) for tri in part]
    faces = sorted((f for f in faces if f.area > least), key=lambda f: f.box[0])
    near = sorted((i, j) for j, second, earlier in glbflicker.in_reach(faces, FACING, 0, 0.0, either=True)
                  for i in earlier if boxes_meet(faces[i], second))
    out = []
    for i, j in near:
        first, second = faces[i], faces[j]
        a, b = (first, second) if first.area >= second.area else (second, first)
        if not clashes(a, b, tol):
            continue
        common = shared(a, b)
        if len(common) < 3 or area_of(common, a.normal) <= least:
            continue
        middle = tuple(sum(v[k] for v in common) / len(common) for k in range(3))
        if abs(middle[1]) > tol and seen(middle, a.normal, boxed, tol):      # a face in the floor or the mount is never seen
            out.append((a.solid, b.solid, area_of(common, a.normal) * 1e6, tuple(round(v, 3) for v in middle)))
    return out


def size_faults(tris, size):
    points = [p for tri in tris for p in tri]
    spans = [max(p[k] for p in points) - min(p[k] for p in points) for k in (0, 2, 1)]       # glTF has y up
    return [f"{axis} is {got:.3f}, not {want}" for axis, got, want in zip("wdh", spans, size) if want and abs(got - want) > SHARE * want]


# the pieces of a heap or a stack lie on each other; clusters and mounds are meant to grow into one another and are not listed
LOOSE = ("NT_LogPile_01", "NT_LogPile_02", "NT_FlatStone_02", "NT_Pebbles_01", "NT_Pebbles_02")
SUNK = 0.005          # m: how far one piece may go into another; those that rest well measure up to 2 mm
SLENDER = 2000        # a triangle longer than a fiftieth of the model and thinner than a 2000th of it shows as a hair


def directions(tris):
    """The face normals and the edge directions of a piece, each once."""
    normals, ways = {}, {}
    for a, b, c in tris:
        for store, v in ((normals, cross(sub(b, a), sub(c, a))), (ways, sub(b, a)), (ways, sub(c, b)), (ways, sub(a, c))):
            length = dot(v, v) ** 0.5
            if length > 1e-9:
                unit = tuple(x / length for x in v)
                store[tuple(round(abs(x), 3) for x in unit)] = unit
    return list(normals.values()), list(ways.values())


def overlap_along(axis, first, second):
    length = dot(axis, axis) ** 0.5
    a, b = [dot(p, axis) / length for p in first], [dot(p, axis) / length for p in second]
    return min(max(a) - min(b), max(b) - min(a))


def too_deep(a, b):
    """Whether two convex pieces go more than SUNK into each other: they do when no direction parts them to within that."""
    points = [list({p for tri in solid for p in tri}) for solid in (a, b)]
    (first, first_ways), (second, second_ways) = directions(a), directions(b)
    if any(overlap_along(axis, *points) <= SUNK for axis in first + second):
        return False
    crossed = (cross(u, v) for u in first_ways for v in second_ways)
    return not any(dot(axis, axis) > 1e-9 and overlap_along(axis, *points) <= SUNK for axis in crossed)


def middle_height(solid):
    ys = heights(solid)
    return sum(ys) / len(ys)


def heap_faults(tris):
    """What is wrong with a heap of loose pieces: one inside another, or one that nothing under it carries."""
    boxed = [Solid(part) for part in solids(welded(tris))]
    middles = [middle_height(a.tris) for a in boxed]
    out = [f"piece {i} is inside piece {j}" for i, a in enumerate(boxed) for j in range(i + 1, len(boxed))
           if not apart(a.box, boxed[j].box) and too_deep(a.tris, boxed[j].tris)]
    carried = set()
    for i in sorted(range(len(boxed)), key=middles.__getitem__):        # from the floor up
        if supported(boxed[i].tris, False) or any(touches(boxed[i], boxed[j]) for j in carried):
            carried.add(i)
    return out + [f"piece {i} is carried by nothing" for i in range(len(boxed)) if i not in carried]


def slivers(tris):
    """The long hair-thin triangles that can be seen (one flat on the floor or the mount never is)."""
    points = [p for tri in tris for p in tri]
    extent = max(max(p[k] for p in points) - min(p[k] for p in points) for k in range(3))
    out = []
    for a, b, c in tris:
        n = cross(sub(b, a), sub(c, a))
        longest = max(dist(a, b), dist(b, c), dist(c, a))
        if longest > extent / 50 and dot(n, n) ** 0.5 / longest < extent / SLENDER and any(abs(p[1]) > 1e-4 for p in (a, b, c)):
            out.append((round(longest * 1000), a))
    return out


def faults(tris, size, hanging=False, scattered=False, colours=None, root=0.0, leafy=False):
    """What is wrong with a model made of `tris` (glTF axes), each with its colour."""
    tris = welded(tris)
    colour_of = dict(zip(tris, colours or [0] * len(tris)))
    end = max(heights(tris)) if hanging else min(heights(tris))
    out = [f"the {'mount' if hanging else 'foot'} is at {end:.3f}"] if abs(end + root) > MOUNT else []
    parts = solids(tris)
    if leafy:           # a leaf is an open pair of triangles, and leaves, cores and blossom need not touch
        parts = [part for part in parts if closed(part) or len(part) > 2]
    boxed = [Solid(part) for part in parts]
    out += surface_faults(parts)
    if not leafy:
        out += [f"solid {i} {why}" for i, why in sorted(loose(boxed, hanging, scattered).items())]
    found = flicker(parts, colour_of, boxed)
    if found:
        worst = max(found, key=lambda f: f[2])
        out.append(f"{len(found)} overlapping coplanar faces, the worst {worst[2]:.0f} mm2 of solids {worst[0]} and {worst[1]} at {worst[3]}")
    return out + size_faults(tris, size)


def has_leaves(path):
    """Whether the model wears the double-sided leaf material (art/scripts/leaf_lib.py)."""
    return any(m.get("name") == "GlobalPaletteLeaf" for m in read(path)[0].get("materials", []))


def box(lo, hi):
    """The twelve triangles of a box, facing out."""
    p = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    quads = ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))
    return [tri for a, b, c, d in quads for tri in ((p[a], p[b], p[c]), (p[a], p[c], p[d]))]


class NatureModels(unittest.TestCase):
    def test_open_leaves_pass_only_on_a_leafy_model(self):
        block = box((-0.5, 0, -0.5), (0.5, 1, 0.5))
        leaf = [((0, 1.2, 0), (0.2, 1.3, 0), (0.1, 1.2, 0.1)), ((0, 1.2, 0), (0.1, 1.2, -0.1), (0.2, 1.3, 0))]
        self.assertTrue(any("open" in f for f in faults(block + leaf, (1.0, 1.0, 1.3))))
        self.assertEqual(faults(block + leaf, (1.0, 1.0, 1.3), leafy=True), [])

    def test_every_model_has_its_size(self):
        tabled = [aid for table in (SIZES, *terrain_tables()) for aid in table]
        self.assertEqual(sorted(a["id"] for a in models()), sorted(tabled))          # each in exactly one table

    def test_models_are_sound(self):
        elsewhere = {aid for table in terrain_tables() for aid in table}             # their sizes are checked there
        for a in models():
            with self.subTest(a["id"]):
                tris, colours = coloured(ROOT / "site" / a["glb"])
                size = (None, None, None) if a["id"] in elsewhere else SIZES[a["id"]]
                found = faults(tris, size, a["type"] in HANGING, a["id"] in SCATTERED, colours, ROOTED.get(a["id"], 0.0),
                               has_leaves(ROOT / "site" / a["glb"]))
                self.assertEqual(found, [])
                self.assertEqual(slivers(welded(tris)), [])
                if a["id"] in LOOSE:
                    self.assertEqual(heap_faults(tris), [])
                self.assertEqual(glbflicker.flicker(list(zip(colours, tris))), [])


class TheCheckFails(unittest.TestCase):
    """Each fault on an input made to have it."""

    def check(self, tris, expect, hanging=False):
        found = faults(tris, (1.0, 1.0, 1.0), hanging)
        self.assertTrue(any(expect in f for f in found), found)

    def test_a_sound_box_passes(self):
        self.assertEqual(faults(box((-0.5, 0, -0.5), (0.5, 1, 0.5)), (1.0, 1.0, 1.0)), [])

    def test_floating(self):
        self.check(box((-0.5, 0.1, -0.5), (0.5, 1.1, 0.5)), "foot")
        self.check(box((-0.5, -1.1, -0.5), (0.5, -0.1, 0.5)), "mount", hanging=True)

    def test_open(self):
        self.check(box((-0.5, 0, -0.5), (0.5, 1, 0.5))[1:], "open")

    def test_inside_out(self):
        self.check([tri[::-1] for tri in box((-0.5, 0, -0.5), (0.5, 1, 0.5))], "inside out")

    def test_loose_solid(self):
        self.check(box((-0.5, 0, -0.5), (0.2, 1, 0.5)) + box((0.3, 0.4, 0), (0.5, 0.6, 0.2)), "touches nothing")

    def test_a_floating_pair(self):
        pair = box((0.0, 0.5, 0.0), (0.2, 0.7, 0.2)) + box((0.1, 0.6, 0.1), (0.3, 0.8, 0.3))
        self.check(box((-0.5, 0, -0.5), (-0.2, 1, 0.5)) + pair, "nothing under it")

    def test_one_face_turned_over(self):
        tris = box((-0.5, 0, -0.5), (0.5, 1, 0.5))
        self.check([tris[0][::-1]] + tris[1:], "turned over")

    def test_two_colours_in_one_plane(self):
        big, small = box((-0.5, 0, -0.5), (0.5, 1, 0.5)), box((0.0, 0.5, 0.0), (0.4, 1, 0.4))
        size = (1.0, 1.0, 1.0)
        for second in (2, 1):                                   # another colour, or the same one on another solid
            found = faults(big + small, size, colours=[1] * 12 + [second] * 12)
            self.assertTrue(any("coplanar" in f for f in found), found)
        stacked = box((-0.5, 0, -0.5), (0.5, 0.5, 0.5)) + box((-0.4, 0.5, -0.4), (0.4, 1, 0.4))
        self.assertEqual(faults(stacked, size, colours=[1] * 12 + [2] * 12), [])        # face to face: hidden

    def test_a_split_face_that_runs_over(self):
        """The inner colour of a split face reaching past the face folds the ring round it over its neighbour."""
        for corner, expect in ((0.3, False), (0.7, True)):
            tris = box((-0.5, 0, -0.5), (0.5, 1, 0.5))
            top = [t for t in tris if all(p[1] == 1 for p in t)]
            outer = [(-0.5, 1, -0.5), (-0.5, 1, 0.5), (0.5, 1, 0.5), (0.5, 1, -0.5)]
            inner = [(-0.3, 1, -0.3), (-0.3, 1, 0.3), (corner, 1, 0.3), (0.3, 1, -0.3)]
            ring = [t for k in range(4) for t in ((outer[k], outer[(k + 1) % 4], inner[(k + 1) % 4]), (outer[k], inner[(k + 1) % 4], inner[k]))]
            middle = [(inner[0], inner[1], inner[2]), (inner[0], inner[2], inner[3])]
            made = [t for t in tris if t not in top] + ring + middle
            found = faults(made, (1.0, 1.0, 1.0), colours=[1] * (len(made) - 2) + [2] * 2)
            self.assertEqual(any("coplanar" in f for f in found), expect, found)

    def test_open_and_loose_at_a_centimetre(self):
        """The fungi are centimetres across: the rounding of `welded` must not hide a fault of that size."""
        stem = box((-0.005, 0, -0.005), (0.005, 0.02, 0.005))
        cap = box((-0.01, 0.019, -0.01), (0.01, 0.028, 0.01))
        size = (None, None, None)
        self.assertEqual(faults(stem + cap, size), [])
        self.assertTrue(any("open" in f for f in faults(stem + cap[1:], size)))
        apart = box((-0.01, 0.0201, -0.01), (0.01, 0.028, 0.01))                                  # 0.1 mm over the stem
        self.assertTrue(any("touches nothing" in f for f in faults(stem + apart, size)))

    def test_a_piece_inside_another(self):
        low = box((0.0, 0.0, 0.0), (0.4, 0.2, 0.2))
        self.assertEqual(heap_faults(low + box((0.398, 0.0, 0.0), (0.7, 0.2, 0.2))), [])          # 2 mm: resting
        found = heap_faults(low + box((0.36, 0.0, 0.0), (0.7, 0.2, 0.2)))                         # 4 cm
        self.assertTrue(any("inside" in f for f in found), found)

    def test_a_lifted_billet(self):
        low = box((0.0, 0.0, 0.0), (0.4, 0.1, 0.2))
        self.assertEqual(heap_faults(low + box((0.1, 0.099, 0.0), (0.3, 0.2, 0.2))), [])
        found = heap_faults(low + box((0.1, 0.129, 0.0), (0.3, 0.23, 0.2)))                       # 3 cm up
        self.assertTrue(any("carried by nothing" in f for f in found), found)

    def test_a_sliver(self):
        fan = [((0.0, 0.5, 0.0), (1.0, 0.5, 0.0), (0.5, 0.5, 0.3))]
        self.assertEqual(slivers(fan), [])
        hair = ((0.0, 0.5, 0.0), (1.0, 0.5, 0.0), (0.5, 0.5, 0.0002))
        self.assertEqual(len(slivers(fan + [hair])), 1)
        floor = tuple((x, 0.0, z) for x, _y, z in hair)
        self.assertEqual(slivers(fan + [floor]), [])

    def test_wrong_size(self):
        self.check(box((-0.5, 0, -0.5), (0.5, 2, 0.5)), "h is")


# ---- grass (docs/assets/briefs/nature-ground.md): many blades that go into the ground, so it has rules of its own
GRASS = "nature/grass/"
GRASS_HEIGHTS = {"lawn": (0.06, 0.09), "medium": (0.18, 0.28), "meadow": (0.45, 0.7), "dry": (0.25, 0.4), "wind": (0.3, 0.45),
                 "tussock": (0.35, 0.5), "seed": (0.5, 0.8), "wheat": (0.6, 0.8), "marsh": (0.6, 0.9)}
PATCHES = {"01": (0.5, 0.08), "02": (1.0, 0.08), "03": (2.0, 0.12)}        # nominal size across, depth of the roots
DENSE_MOST = {"01": 800, "02": 800, "03": 1200}                        # a dense patch's mat takes triangles of its own
STRIPS = {"01": 1.0, "02": 2.0, "03": 1.0, "04": 2.0, "05": 2.0, "06": 2.0}  # length
TUFT_ROOTS, STRIP_ROOTS = 0.05, 0.12
# triangles of the kinds that take more than the rest: {kind: {(form, number) or "tuft": most}}
GRASS_MOST = {"Marsh": {"tuft": 190, ("Patch", "02"): 1000, ("Patch", "03"): 1150, ("Dense", "01"): 1190, ("Dense", "02"): 1150,
                        ("Dense", "03"): 1700},
              "Tussock": {"tuft": 185, ("Patch", "03"): 950, ("Dense", "01"): 930, ("Dense", "02"): 960,
                          ("Dense", "03"): 1400}}
SHORTEST, TALLEST = 0.85, 1.12        # how far a height may be from the kind's range
FOOTPRINT, GROUND = 0.1, 0.05         # a patch's or strip's size is its extent below GROUND, within this share of the nominal size


def grass_rules(aid):
    """(roots' depth, most triangles, footprint (width, depth; None where free)) of a grass model."""
    number = aid[-2:]
    words = aid.removeprefix("NT_Grass").split("_")                 # kind, form (none for a tuft), number
    form = words[1] if len(words) == 3 else "tuft"
    more = GRASS_MOST.get(words[0], {})
    if "Dense" in aid:
        across, depth = PATCHES[number]
        return depth, more.get((form, number), DENSE_MOST[number]), (across, across)
    if "Strip" in aid:
        return STRIP_ROOTS, 800, (STRIPS[number], None)
    if "Patch" in aid:
        across, depth = PATCHES[number]
        return depth, more.get((form, number), 800), (across, across)
    return TUFT_ROOTS, more.get("tuft", 150), (None, None)


def floating(boxed):
    """The solids that are not held: a solid is held by the ground when its foot is below it, or by touching a held one."""
    held = {i for i, a in enumerate(boxed) if min(heights(a.tris)) < 0}
    todo, free = list(held), set(range(len(boxed))) - held
    while todo:
        i = todo.pop()
        found = {j for j in free if touches(boxed[i], boxed[j])}
        free -= found
        todo.extend(found)
    return sorted(free)


def planted_faults(tris, depth, most, footprint):
    """What is wrong with a plant that goes into the ground, or a thing that lies on it (glTF axes, welded): roots, triangles,
    footprint, solids. `depth` is (the least, the most) its lowest point is under the ground."""
    low = min(heights(tris))
    shallow, deep = depth
    out = [] if -deep - MOUNT <= low <= MOUNT - shallow else [f"the roots are at {low:.3f}, not {-shallow} to {-deep}"]
    if len(tris) > most:
        out.append(f"{len(tris)} triangles")
    near = [p for tri in tris for p in tri if p[1] < GROUND]
    for axis, k, want in (("w", 0, footprint[0]), ("d", 2, footprint[1])):
        got = max(p[k] for p in near) - min(p[k] for p in near)
        if want and abs(got - want) > FOOTPRINT * want:
            out.append(f"{axis} at the ground is {got:.3f}, not {want}")
    parts = solids(tris)
    out += surface_faults(parts)
    return out + [f"solid {i} touches nothing that stands in the ground" for i in floating([Solid(part) for part in parts])]


def grass_faults(tris, depth, most, footprint, height):
    """What is wrong with a grass model made of `tris` (glTF axes)."""
    tris = welded(tris)
    top = max(heights(tris))
    out = planted_faults(tris, (depth, depth), most, footprint)
    if not height[0] * SHORTEST <= top <= height[1] * TALLEST:
        out.append(f"h is {top:.3f}, not {height}")
    return out


class GrassModels(unittest.TestCase):
    def test_every_grass_is_there(self):
        self.assertEqual(len(assets(GRASS)), 87)

    def test_grass_is_sound(self):
        for a in assets(GRASS):
            with self.subTest(a["id"]):
                low, high = GRASS_HEIGHTS[a["type"].removeprefix(GRASS)]
                if "Strip" in a["id"]:
                    low = 0.0                     # a strip's edge may be all short blades
                tris, colours = coloured(ROOT / "site" / a["glb"])
                self.assertEqual(glbflicker.flicker(list(zip(colours, tris))), [])
                self.assertEqual(grass_faults(tris, *grass_rules(a["id"]), (low, high)), [])

    def test_the_grass_check_fails(self):
        blade = box((-0.01, -0.05, -0.01), (0.01, 0.3, 0.01))
        rules = (0.05, 150, (None, None), (0.25, 0.4))
        self.assertEqual(grass_faults(blade, *rules), [])
        head = box((0.1, 0.2, 0), (0.12, 0.25, 0.02))
        self.assertTrue(any("touches nothing" in f for f in grass_faults(blade + head, *rules)))
        self.assertTrue(any("open" in f for f in grass_faults(blade[1:], *rules)))
        self.assertTrue(any("roots" in f for f in grass_faults(blade, 0.08, *rules[1:])))
        self.assertTrue(any("triangles" in f for f in grass_faults(blade, 0.05, 6, *rules[2:])))
        self.assertTrue(any("at the ground" in f for f in grass_faults(blade, 0.05, 150, (0.5, None), rules[3])))


# ---- weeds and wildflowers (groups 6 and 7 of the same brief): single plants, clumps and patches, rooted like the grass
WEEDS, FLOWERS = "nature/weeds/", "nature/flowers/"
CLUTTER = "nature/clutter/"
PLANTED = (GRASS, WEEDS, FLOWERS, CLUTTER)
PLANT_ROOTS = 0.05
# (width over x and y, height above the ground); None where the brief gives none
WEED_SIZES = {
    "Dandelion_01": (0.2, 0.215), "Dandelion_02": (0.2, 0.215), "Dandelion_03": (0.2, 0.215), "Dandelion_04": (0.2, None),
    "Thistle_01": (None, 1.0), "Thistle_02": (None, 0.6), "Thistle_03": (None, 0.12), "Dock_01": (None, 0.9),
    "Dock_02": (None, 0.3), "Plantain_01": (0.2, None), "Plantain_02": (0.2, None), "Nettle_01": (None, 0.8),
    "Nettle_02": (None, 0.45), "Burdock_01": (None, 1.2), "Burdock_02": (None, 0.35), "Ragweed_01": (None, 0.8),
    "Ragweed_02": (None, 0.4), "Chickweed_01": (0.3, 0.06), "Chickweed_02": (0.5, 0.06), "Bindweed_01": (None, 1.1),
    "Bindweed_02": (0.6, None), "Crabgrass_01": (0.4, None), "Crabgrass_02": (0.6, None),
}
CRACKS = ("CrackWeeds_01", "CrackWeeds_02", "CrackWeeds_03")
CRACK_LONG = (0.5, 1.0)
PLANT_MOST = 150                      # triangles, unless named below
WEED_MOST = {220: ("Dandelion_04",), 250: ("Thistle_02",),
             300: ("Dock_01", "Nettle_01", "Burdock_01", "Ragweed_01", "Crabgrass_01"), 400: ("Dandelion_01", "Dandelion_02"),
             450: ("Dandelion_03", "Thistle_01", "Bindweed_01", "Bindweed_02", "Crabgrass_02"),
             600: ("Nettle_02", "Chickweed_01", "Chickweed_02", *CRACKS)}


def size_of(tris):
    """(width over x and y, height above the ground) as the brief counts them; the glTF has y up."""
    points = [p for tri in tris for p in tri]
    return max(max(p[k] for p in points) - min(p[k] for p in points) for k in (0, 2)), max(heights(tris))


def plant_faults(tris, depth, most, footprint, size):
    """What is wrong with a weed or a flower made of `tris`."""
    tris = welded(tris)
    out = planted_faults(tris, depth, most, footprint)
    for axis, got, want in zip("wh", size_of(tris), size):
        if want and abs(got - want) > SHARE * want:
            out.append(f"{axis} is {got:.3f}, not {want}")
    return out


def weed_rules(name):
    most = next((most for most, names in WEED_MOST.items() if name in names), PLANT_MOST)
    return (PLANT_ROOTS, PLANT_ROOTS), most, (None, None), WEED_SIZES.get(name, (None, None))


class PlantCase(unittest.TestCase):
    def assert_sound(self, a, rules, hairless=True):
        tris, colours = coloured(ROOT / "site" / a["glb"])
        self.assertEqual(glbflicker.flicker(list(zip(colours, tris))), [])
        self.assertEqual(plant_faults(tris, *rules), [])
        if hairless:
            self.assertEqual(slivers(welded(tris)), [])


class WeedModels(PlantCase):
    def test_every_weed_is_there(self):
        self.assertEqual(sorted(a["id"][3:] for a in assets(WEEDS)), sorted((*WEED_SIZES, *CRACKS)))

    def test_weeds_are_sound(self):
        for a in assets(WEEDS):
            with self.subTest(a["id"]):
                name = a["id"][3:]
                self.assert_sound(a, weed_rules(name))
                if name in CRACKS:
                    long = size_of(coloured(ROOT / "site" / a["glb"])[0])[0]
                    self.assertTrue(CRACK_LONG[0] <= long <= CRACK_LONG[1], long)

    def test_the_plant_check_fails(self):
        stem = box((-0.01, -0.05, -0.01), (0.01, 0.3, 0.01))
        rules = ((0.05, 0.05), 150, (None, None), (None, 0.3))
        self.assertEqual(plant_faults(stem, *rules), [])
        pair = box((0.1, 0.1, 0.0), (0.14, 0.14, 0.04)) + box((0.12, 0.12, 0.02), (0.16, 0.16, 0.06))     # touch only each other
        self.assertTrue(any("stands in the ground" in f for f in plant_faults(stem + pair, *rules)))
        self.assertTrue(any("h is" in f for f in plant_faults(stem, *rules[:3], (None, 0.5))))
        self.assertTrue(any("w is" in f for f in plant_faults(stem, *rules[:3], (0.2, None))))
        self.assertTrue(any("roots" in f for f in plant_faults(stem, (0.0, 0.02), *rules[1:])))


# width (the wider of x and z) over height: the two singles and the clump of each kind, and each mixed patch. The brief gives only the
# heights, so these are what the approved models measure, with a quarter or a third either way
FLOWER_SHAPES = {"daisy": ((0.45, 0.9), (0.7, 1.25)), "poppy": ((0.43, 0.77), (0.68, 1.2)), "clover": ((0.93, 1.75), (1.35, 2.35)),
                 "cornflower": ((0.26, 0.8), (0.6, 1.05)), "buttercup": ((0.57, 1.05), (0.69, 1.2)),
                 "lupin": ((0.4, 0.76), (0.57, 1.0)), "goldenrod": ((0.24, 0.8), (0.35, 0.62)), "yarrow": ((0.4, 0.76), (0.64, 1.12))}
PATCH_SHAPES = {"01": (1.1, 1.9), "02": (1.7, 3.0), "03": (3.2, 5.4), "04": (1.25, 2.2)}


def shape_faults(tris, proportion):
    """What is wrong with the proportions of a model: its width over its height outside the range."""
    spans = [max(p[k] for tri in tris for p in tri) - min(p[k] for tri in tris for p in tri) for k in range(3)]
    got = max(spans[0], spans[2]) / max(heights(tris))
    return [] if proportion[0] <= got <= proportion[1] else [f"width over height is {got:.2f}, not {proportion}"]


# height of a kind's three forms; (roots, most triangles, size across) of the mixed patches
FLOWER_HEIGHTS = {"daisy": 0.3, "poppy": 0.45, "clover": 0.12, "cornflower": 0.55, "buttercup": 0.35, "lupin": 0.8,
                  "goldenrod": 0.9, "yarrow": 0.5}
FLOWER_PATCHES = {"01": (0.08, 800, 0.5), "02": (0.08, 1000, 1.0), "03": (0.12, 1600, 2.0), "04": (0.08, 1000, 1.0)}
CLUMP = "03"


def flower_rules(a):
    kind, number = a["type"].removeprefix(FLOWERS), a["id"][-2:]
    if kind == "patch":
        depth, most, across = FLOWER_PATCHES[number]
        return (depth, depth), most, (across, across), (None, None)
    clump, single = (800, 350) if kind == "goldenrod" else (600, 220)
    return (PLANT_ROOTS, PLANT_ROOTS), clump if number == CLUMP else single, (None, None), (None, FLOWER_HEIGHTS[kind])


def flower_shape(a):
    kind, number = a["type"].removeprefix(FLOWERS), a["id"][-2:]
    return PATCH_SHAPES[number] if kind == "patch" else FLOWER_SHAPES[kind][number == CLUMP]


class FlowerModels(PlantCase):
    def test_flowers_have_their_proportions(self):
        for a in assets(FLOWERS):
            with self.subTest(a["id"]):
                self.assertEqual(shape_faults(coloured(ROOT / "site" / a["glb"])[0], flower_shape(a)), [])

    def test_a_wide_flower_fails(self):
        stem = box((-0.05, 0, -0.05), (0.05, 0.2, 0.05))
        self.assertEqual(shape_faults(stem, (0.4, 0.8)), [])
        wide = [tuple((3 * x, y, 3 * z) for x, y, z in tri) for tri in stem]
        self.assertTrue(shape_faults(wide, (0.4, 0.8)))

    def test_every_flower_is_there(self):
        ids = [f"NT_{kind.title()}_{n:02d}" for kind in FLOWER_HEIGHTS for n in (1, 2, 3)]
        ids += [f"NT_FlowerPatch_{n}" for n in FLOWER_PATCHES]
        self.assertEqual(sorted(a["id"] for a in assets(FLOWERS)), sorted(ids))

    def test_flowers_are_sound(self):
        for a in assets(FLOWERS):
            with self.subTest(a["id"]):
                self.assert_sound(a, flower_rules(a))


# ---- ground clutter (group 8 of the same brief): loose things, earth and moss, climbers and shrubs
# (the least, the most) a model is below the ground: loose things lie on it, earth and moss have their edges under it,
# stems go 5 cm down and a bramble's canes 7 to 10
LYING, EARTH, STEMS, CANES, CLIMBING = (0.0, 0.035), (0.02, 0.05), (0.05, 0.05), (0.07, 0.1), (0.05, 0.08)
# (below the ground, most triangles, width over x and y, height above the ground); None where the brief gives none
CLUTTER_RULES = {
    "LeafLitter_01": (LYING, 800, 0.5, None), "LeafLitter_02": (LYING, 800, 1.0, None), "LeafLitter_03": (LYING, 800, 0.6, None),
    "Twigs_01": (LYING, 300, 0.5, None), "Twigs_02": (LYING, 800, 0.9, None),
    "Gravel_01": (LYING, 800, 0.5, None), "Gravel_02": (LYING, 800, 1.0, None),
    "PineNeedles_01": (LYING, 800, 0.5, None), "PineNeedles_02": (LYING, 1000, 1.0, None),
    "SmallFern_01": (STEMS, 300, 0.35, None), "SmallFern_02": (STEMS, 300, 0.35, None), "SmallFern_03": (STEMS, 300, 0.35, None),
    "Moss_01": (EARTH, 800, 0.3, None), "Moss_02": (EARTH, 800, 0.6, None), "Moss_03": (EARTH, 1000, 1.0, None),
    "Ivy_01": (STEMS, 800, 0.8, None), "Ivy_02": (CLIMBING, 1400, 1.0, 1.2), "Ivy_03": (CLIMBING, 1200, None, 1.1),
    "Ivy_04": (CLIMBING, 1400, None, None),
    "Bramble_01": (CANES, 1000, 0.6, None), "Bramble_02": (CANES, 1500, 1.2, None), "Bramble_03": (CANES, 1800, 2.0, None),
    "LowShrub_01": (EARTH, 900, 0.6, 0.28), "LowShrub_02": (STEMS, 600, 0.9, 0.25), "LowShrub_03": (STEMS, 900, 0.75, 0.5),
    "LowShrub_04": (STEMS, 600, None, 0.5),
    "DirtPatch_01": (EARTH, 800, 0.6, None), "DirtPatch_02": (EARTH, 800, 1.2, None), "DirtPatch_03": (EARTH, 1200, 2.0, None),
    "WornPath_01": (EARTH, 1200, 2.0, None), "WornPath_02": (EARTH, 1200, None, None), "WornPath_03": (EARTH, 1200, None, None),
}
# a few needle-thin triangles lie flat within these surfaces (a sheet of shaded leaves, a heap of earth): no hair sticks out
FLAT_SLIVERS = ("Moss_01", "Ivy_04", "DirtPatch_03")
# where each path piece joins another: (axis, coordinate) in glTF axes, the bend's second side being Blender's +y
JOINTS = {"WornPath_01": ((0, -1.0), (0, 1.0)), "WornPath_02": ((0, -1.0), (2, -1.0)), "WornPath_03": ((0, -1.0),)}


def joint(tris, axis, at):
    """The cross section of a path piece on the plane where it joins: its points as (across, height)."""
    across = 2 - axis
    return sorted({(round(p[across], 3), round(p[1], 3)) for tri in tris for p in tri if abs(p[axis] - at) < 1e-4})


class ClutterModels(PlantCase):
    def test_every_piece_is_there(self):
        self.assertEqual(sorted(a["id"][3:] for a in assets(CLUTTER)), sorted(CLUTTER_RULES))

    def test_clutter_is_sound(self):
        for a in assets(CLUTTER):
            with self.subTest(a["id"]):
                name = a["id"][3:]
                depth, most, width, height = CLUTTER_RULES[name]
                self.assert_sound(a, (depth, most, (None, None), (width, height)), name not in FLAT_SLIVERS)

    def test_the_path_pieces_join(self):
        ends = [joint(coloured(ROOT / "site" / "models" / f"NT_{name}.glb")[0], *side)
                for name, sides in JOINTS.items() for side in sides]
        self.assertGreaterEqual(len(ends[0]), 7)
        for end in ends[1:]:
            self.assertEqual(end, ends[0])

    def test_a_joint_that_differs_shows(self):
        piece = box((-1.0, -0.05, -0.36), (1.0, 0.02, 0.36))
        self.assertEqual(joint(piece, 0, -1.0), joint(piece, 0, 1.0))
        self.assertNotEqual(joint(piece, 0, -1.0), joint(box((-1.0, -0.05, -0.3), (1.0, 0.02, 0.3)), 0, -1.0))


# ---- every model sits over its origin
# how far the middle may be off the origin, as a share of the wider of x and z: a planted model is judged by what is in the ground (a
# tuft may lean any way from its root), a thing that stands or hangs by all of it
OFF_ROOTS, OFF_WHOLE = 0.11, 0.06
OFF_LEANING = 0.21
LEANING = ("NT_GrassLawn_03", "NT_Thistle_03", "NT_Plantain_02")     # few or one-sided roots: a small foot beside the middle
CORNERS = ("NT_Ivy_04",)                                            # in the corner of the walls x = 0 and z = 0 (glTF)
PATHS = ("NT_WornPath_01", "NT_WornPath_02", "NT_WornPath_03")      # each inside its own 2 m grid cell
EDGE = 0.02


def centre_faults(aid, tris, planted):
    """What is wrong with where a model sits about its origin."""
    points = [p for tri in tris for p in tri]
    low, high = ([end(p[k] for p in points) for k in (0, 2)] for end in (min, max))
    if aid in CORNERS:
        ok = high[0] <= EDGE and low[0] < -0.3 and low[1] >= -EDGE and high[1] > 0.3
        return [] if ok else ["not in its corner"]
    if aid in PATHS:
        ok = max(map(abs, (*low, *high))) <= 1.0 + EDGE and low[0] <= -1.0 + EDGE
        return [] if ok else ["not in its grid cell"]
    share = OFF_WHOLE
    if planted:
        share = OFF_LEANING if aid in LEANING else OFF_ROOTS
    size = max(high[0] - low[0], high[1] - low[1])
    foot = [p for p in points if p[1] < 0.005] if planted else points
    off = max(abs(min(p[k] for p in foot) + max(p[k] for p in foot)) / 2 for k in (0, 2))
    return [f"{off:.3f} off its origin"] if off > size * share else []


class Centres(unittest.TestCase):
    def test_every_model_is_centred(self):
        for a in assets("nature/"):
            if a["id"].startswith("NT_"):
                with self.subTest(a["id"]):
                    tris = coloured(ROOT / "site" / a["glb"])[0]
                    self.assertEqual(centre_faults(a["id"], tris, a["type"].startswith(PLANTED) or a["id"] in TREES), [])      # a tree by its foot

    def test_a_model_off_centre_fails(self):
        rock, moved = box((-0.5, 0, -0.5), (0.5, 1, 0.5)), box((-0.4, 0, -0.5), (0.6, 1, 0.5))
        self.assertEqual(centre_faults("a", rock, False), [])
        self.assertTrue(centre_faults("a", moved, False))
        self.assertEqual(centre_faults("a", box((-0.5, -0.05, -0.5), (0.5, 1, 0.5)) + moved, True), [])
        self.assertTrue(centre_faults("a", box((0.2, -0.05, -0.5), (0.8, 1, 0.5)), True))
        shifted = box((-0.35, -0.05, -0.5), (0.65, 1, 0.5))         # 15 % of its width
        self.assertTrue(centre_faults("a", shifted, True))
        self.assertEqual(centre_faults(LEANING[0], shifted, True), [])
        self.assertTrue(centre_faults(CORNERS[0], rock, True))
        self.assertTrue(centre_faults(PATHS[0], box((0.0, 0, -0.5), (2.0, 0.1, 0.5)), True))


if __name__ == "__main__":
    unittest.main()
