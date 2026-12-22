"""Writing on a two-sided thing reads from each side it is seen from (art/scripts/road_*.py).

The exported GLBs are read without Blender: every small flat patch of one color is laid out as its viewer sees it (looking along the
face's inward normal, world up at the top) and compared with the blocky and bold figures of road_lib, as they are and mirrored.
TEXT lists what each roadside model with writing says on each side.
"""
import ast
import functools
import math
import unittest
from pathlib import Path

from tests.test_flush_marks import triangles
from tools import paints

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "site" / "models"
LIB = ROOT / "art" / "scripts" / "road_lib.py"
FIGURE_NAMES = ("SEGMENTS", "_HOLE", "_NINE", "_GLYPHS", "rect", "_digit_shapes")
GRID = (13, 19)                  # sample cells across and up a patch's box
TOLERANCE = 0.06                 # share of the cells that may differ from a figure
SHAPE = 0.12                     # how far a patch's width over height may be from the figure's
SMALL, LARGE = 0.02, 0.8         # the height of a figure, in meters
SURE = 0.03                      # share of differing cells under which a mirrored figure is certainly one

# model -> (side, ink color, the lines of figures read there, top to bottom, left to right); points are not read. A mirrored 2 of the
# bold figures is its 5, so only this table can tell those two apart.
WHITE = "label_white"
TEXT = {
    "CashRegister_01": [("front", "hair_black", ["475"])],
    "CashRegister_02": [("front", "glow_green", ["1250"])],
    "CoinRide_01": [("front", WHITE, ["25"])],
    "CoinViewer_01": [("front", WHITE, ["25"])],
    "DinerClock_01": [("front", "black", ["12", "93", "6"])],
    "HighwayExitSign_01": [("front", WHITE, ["EXIT", "42"])],
    "FirewoodRack_01": [("front", "label_red", ["500"])],
    "FuelPump_01": [(side, "black", ["379", "349", "319"]) for side in ("front", "back")],
    "FuelPump_02": [("front", "black", ["379", "319"])],
    "FuelPump_03": [("front", "egg_white", ["475", "152", "319"])] + [(side, WHITE, ["98"]) for side in ("front", "back")],
    "FuelPump_04": [("front", "black", ["8", "6", "4", "2"])] + [(side, WHITE, ["98"]) for side in ("front", "back")],
    "FuelPump_05": [("front", "glow_green", ["8460", "215"])],
    "FuelTruck_01": [(side, WHITE, ["1203"]) for side in ("back", "right")],
    "GuideSign_01": [("front", WHITE, ["12", "37", "105"])],
    "MenuBoard_01": [("front", "metal_dark", ["325110275", "450145315", "295095250"])],
    "MenuBoard_02": [("front", "paint_yellow", ["495"])],
    "MileMarker_01": [("front", WHITE, ["1", "4", "7"])],
    "MileMarker_02": [("front", "shadow", ["12"])],
    "OverheadSign_01": [("front", WHITE, ["1415"])],
    "Payphone_01": [("front", "label_red", ["25"])],
    "Payphone_02": [("front", "label_red", ["35"])],
    "PriceSign_01": [(side, WHITE, ["345", "379", "409"]) for side in ("front", "back")],
    "PriceSign_02": [(side, WHITE, ["345", "379"]) for side in ("front", "back")],
    "PriceSign_03": [(side, "black", ["319"]) for side in ("front", "back")],
    "RouteMarker_01": [("front", "paint_yellow", ["40"])],
    "RouteMarker_02": [("front", "black", ["66"])],
    "RouteMarker_03": [("front", "black", ["17"])],
    "RouteMarker_04": [("front", "paint_yellow", ["40"]), ("front", "black", ["27"])],
    "SnackMachine_01": [("front", "black", ["557560", "957080", "658550", "756090"])],
    "SodaMachine_01": [("front", "flannel", ["10"])],
}


def _road_figures():
    """road_lib's figure shapes, taken from its source so that the test follows the generator without needing Blender."""
    tree = ast.parse(LIB.read_text(encoding="utf-8"))
    keep = []
    for node in tree.body:
        name = node.name if isinstance(node, ast.FunctionDef) else None
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
        if name in FIGURE_NAMES:
            keep.append(node)
    space = {}
    exec(compile(ast.Module(body=keep, type_ignores=[]), str(LIB), "exec"), space)  # NOSONAR  the project's own source
    return space


def inside(loop, x, y):
    hit, (ax, ay) = False, loop[-1]
    for bx, by in loop:
        if (ay > y) != (by > y) and x < ax + (y - ay) / (by - ay) * (bx - ax):
            hit = not hit
        ax, ay = bx, by
    return hit


def raster(shapes, holes=()):
    """(width over height, the set of grid cells whose middle is inside a shape and no hole) of 2D polygons."""
    xs = [x for shape in shapes for x, _ in shape]
    ys = [y for shape in shapes for _, y in shape]
    x0, y0, wide, high = min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)
    across = [x0 + wide * (i + 0.5) / GRID[0] for i in range(GRID[0])]
    up = [y0 + high * (j + 0.5) / GRID[1] for j in range(GRID[1])]
    return wide / high, _covered(shapes, across, up) - _covered(holes, across, up)


def _covered(shapes, across, up):
    """The cells, by their middles, that lie inside any of the shapes."""
    cells = set()
    for shape in shapes:
        xs, ys = [x for x, _ in shape], [y for _, y in shape]
        columns = [i for i, x in enumerate(across) if min(xs) <= x <= max(xs)]
        rows = [j for j, y in enumerate(up) if min(ys) <= y <= max(ys)]
        cells.update((i, j) for i in columns for j in rows if inside(shape, across[i], up[j]))
    return cells


def _templates():
    """[(character, mirrored, width over height, cells)] for both fonts."""
    space = _road_figures()
    plain = []
    for ch, loops in space["_GLYPHS"].items():
        if ch != ".":
            scaled = [[(a * 0.155, b / 6) for a, b in loop] for loop in loops]
            plain.append((ch, scaled[:1], scaled[1:]))
    for ch in space["SEGMENTS"]:
        plain.append((ch, space["_digit_shapes"](ch, 1.0), []))
    out = []
    for ch, shapes, holes in plain:
        for mirrored in (False, True):
            sign = -1 if mirrored else 1
            flip = [[(sign * x, y) for x, y in s] for s in shapes]
            out.append((ch, mirrored, *raster(flip, [[(sign * x, y) for x, y in s] for s in holes])))
    return out


TEMPLATES = _templates()
# (least and most width over height, least and most share of the box covered) of each figure
BOXES = sorted({(shape * (1 - SHAPE), shape * (1 + SHAPE), len(cells) / (GRID[0] * GRID[1]) - 2 * TOLERANCE,
                 len(cells) / (GRID[0] * GRID[1]) + 2 * TOLERANCE) for _, _, shape, cells in TEMPLATES})
NAMES = [entry[0] for entry in paints.palette_entries()]         # swatch number -> color name


def like_a_figure(aspect, fill):
    """Whether any figure has about these proportions and covers about this share of its box."""
    for narrow, wide, least, most in BOXES:
        if narrow <= aspect <= wide and least <= fill <= most:
            return True
    return False


def area(tri):
    (ax, ay), (bx, by), (cx, cy) = tri
    return abs((bx - ax) * (cy - ay) - (cx - ax) * (by - ay)) / 2


def recognize(aspect, cells):
    """(character, mirrored, share of differing cells) of the closest figure, or None. A figure that reads as itself wins a tie."""
    best = None
    for ch, mirrored, shape, wanted in TEMPLATES:
        if abs(aspect - shape) <= SHAPE * shape:
            score = (len(cells ^ wanted) / (GRID[0] * GRID[1]), mirrored)
            if score[0] <= TOLERANCE and (best is None or score < best[0]):
                best = (score, ch)
    return None if best is None else (best[1], best[0][1], best[0][0])


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _unit(a):
    size = math.sqrt(_dot(a, a))
    return (a[0] / size, a[1] / size, a[2] / size) if size > 1e-10 else None


def planes(tris):
    """{(swatch, rounded normal, rounded offset): [(normal, triangle)]} of glTF triangles (y up)."""
    out = {}
    for swatch, tri in tris:
        normal = _unit(_cross(_sub(tri[1], tri[0]), _sub(tri[2], tri[0])))
        if normal is None:
            continue
        key = (swatch, tuple(round(c, 2) for c in normal), round(_dot(normal, tri[0]), 3))
        out.setdefault(key, []).append((normal, tri))
    return out


def patches(members):
    """The connected groups (by shared corners) of one plane's triangles."""
    parent = list(range(len(members)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    seen = {}
    for i, (_, tri) in enumerate(members):
        for point in tri:
            parent[root(i)] = root(seen.setdefault(point, i))             # shared corners are the very same numbers
    groups = {}
    for i, member in enumerate(members):
        groups.setdefault(root(i), []).append(member)
    return list(groups.values())


def side_of(normal):
    """The side a face is seen from: front (Blender -Y, glTF +Z), back, left, right, top or bottom."""
    x, y, z = normal
    if abs(y) > 0.85:
        return "top" if y > 0 else "bottom"
    if abs(z) >= abs(x):
        return "front" if z > 0 else "back"
    return "right" if x > 0 else "left"


def laid_out(patch):
    """(2D triangles as seen, center across, center up) of a patch, or None for a floor or ceiling."""
    normal = patch[0][0]
    right = _unit(_cross((0, 1, 0), normal))
    if right is None or abs(normal[1]) > 0.97:
        return None
    up = _cross(normal, right)
    flat = [[(_dot(p, right), _dot(p, up)) for p in tri] for _, tri in patch]
    xs = [x for t in flat for x, _ in t]
    ys = [y for t in flat for _, y in t]
    return flat, (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(ys) - min(ys), max(xs) - min(xs)


def figure_in(patch):
    """(side, character, mirrored, share differing, across, up, height) if the patch reads as a figure, else None."""
    seen = laid_out(patch) if len(patch) <= 120 else None
    if seen is None:
        return None
    flat, across, up, high, wide = seen
    if not SMALL <= high <= LARGE or not like_a_figure(wide / high, sum(area(t) for t in flat) / (wide * high)):
        return None
    found = recognize(*raster(flat))
    return (side_of(patch[0][0]), *found, across, up, high) if found else None


def figures(tris, inks=None):
    """[(side, ink, character, mirrored, share differing, across, up, height)] of every patch that reads as a figure."""
    out = []
    for (ink, _, _), members in planes(t for t in tris if inks is None or t[0] in inks).items():
        if len(members) > 2000:
            continue
        for found in map(figure_in, patches(members)):
            if found:
                out.append((found[0], ink, *found[1:]))
    return out


def lines(found):
    """The figures of one side and ink as strings, rows top to bottom."""
    rows = []
    for item in sorted(found, key=lambda f: -f[6]):
        if rows and abs(rows[-1][0][6] - item[6]) < 0.5 * item[7]:
            rows[-1].append(item)
        else:
            rows.append([item])
    return ["".join(f[2] for f in sorted(row, key=lambda f: f[5])) for row in rows]


def read(found, side, ink):
    return lines([f for f in found if f[0] == side and f[1] == ink])


def backwards(found):
    """The figures that are certainly mirror images."""
    return [f for f in found if f[3] and f[4] <= SURE]


def swatches_of(path):
    """The triangles of a GLB, each with its color name."""
    return [(NAMES[swatch], tri) for swatch, tri in triangles(path)]


@functools.lru_cache(maxsize=None)
def figures_of(name):
    """The figures of a model on the site, found once for all the tests."""
    return figures(swatches_of(MODELS / f"{name}.glb"))


def roadside_files():
    return sorted(MODELS.glob("RS_*.glb"))


class MirroredWriting(unittest.TestCase):
    def test_each_side_says_what_it_should(self):
        for name, faces in TEXT.items():
            found = figures_of(f"RS_{name}")
            for side, ink, expected in faces:
                with self.subTest(model=name, side=side, ink=ink):
                    self.assertEqual(read(found, side, ink), expected)

    def test_no_figure_is_backwards(self):
        for path in roadside_files():
            with self.subTest(model=path.stem):
                wrong = [(f[0], f[1], f[2]) for f in backwards(figures_of(path.stem))]
                self.assertEqual(wrong, [])

    def test_a_mirrored_sign_fails(self):
        tris = swatches_of(MODELS / "RS_PriceSign_01.glb")
        broken = [(swatch, tuple((-x, y, z) for x, y, z in (tri[0], tri[2], tri[1]))) for swatch, tri in tris]
        found = figures(broken, (WHITE,))
        self.assertNotEqual(read(found, "front", WHITE), TEXT["PriceSign_01"][0][2])
        self.assertTrue(backwards(found))


if __name__ == "__main__":
    unittest.main()
