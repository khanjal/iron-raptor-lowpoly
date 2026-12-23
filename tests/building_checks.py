"""Checks of any building one walks into, read from its exported GLB: each takes a model id with the rooms, openings or stairs to look at and
returns what is wrong, so that an empty list is a pass. Nothing here assumes a ceiling height, a wall thickness or a part's name.

Positions are in Blender space (X right, Y back, Z up), metres. Standard library only.

rooms     [(name, (x0, x1), (y0, y1), floor)]
openings  [(axis, line, thickness, from, to, floor, head)]: a doorway's clear width along `axis` in a wall centred on `line`, head over the floor
flights   [{"at": (x, y) of the middle of the first riser, "way": (dx, dy) up the flight, "floor", "risers", "riser", "tread", "width"}]
"""
import itertools

from tests import walk
from tests.glbflicker import flicker
from tests.glbrig import accessor, apply, compose, read, times
from tests.test_flush_marks import triangles as coloured
from tests.test_outdoor_doors import IDENTITY, MODELS, load

GLASS_MATERIAL = "GlobalPaletteGlass"
GLASS_DEPTH = 0.3           # how far behind and before a pane nothing solid may stand
PANE_AREA = 0.02            # the smallest triangle of a pane that is looked through (its edges are thinner)
PANE_SEEN = 0.5             # the share of a pane's samples that are clear: the rest meet its glazing bars
FLOOR_STEP = 0.4            # between the samples of a room's floor
INSET = 0.3                 # and how far in from the room's lines the first stands
HEAD = 1.8                  # a ceiling or a roof is at least this high over the floor
ACROSS = 0.05               # between the rays through a doorway across its width
UP = 0.05                   # and up its height
LOWEST = 0.02               # the first of those over the floor
HAND = (0.8, 1.02)          # where a handrail runs over a tread
ABOVE_HAND = 1.4            # where only a wall goes on
DROP = 0.6                  # an edge higher than this needs a guard
GUARD = (0.35, 1.3)         # the heights at which one is met
STAND = 0.08                # half the width of what one can stand on
REACH = 0.22                # how far past an edge one looks down
PASSAGE = 0.95              # the narrowest a hall or a landing may be on the way to anything off it
CELL = 0.025                # of the plan a passage is looked for on
BODY = (0.1, 1.8)           # the heights over the floor at which something is in the way


def hit(tri, origin, direction, far):
    """Where along the ray the triangle is met within `far` (and not at its very start), or None."""
    a, b, c = tri
    u, v = [b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]
    p = _cross(direction, v)
    det = sum(u[k] * p[k] for k in range(3))
    if abs(det) < 1e-12:
        return None
    s = [origin[k] - a[k] for k in range(3)]
    q = _cross(s, u)
    first, second = sum(s[k] * p[k] for k in range(3)) / det, sum(direction[k] * q[k] for k in range(3)) / det
    along = sum(v[k] * q[k] for k in range(3)) / det
    return along if first >= 0 and second >= 0 and first + second <= 1 and 0.001 < along < far else None


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _cells(tri, axes, size):
    """The squares (or cubes) of `size` that a triangle's box touches, over `axes` of its three."""
    return itertools.product(*(range(int(min(p[k] for p in tri) // size), int(max(p[k] for p in tri) // size) + 1) for k in range(axes)))


def bucketed(tris, size=0.5):
    """near(at, reach): the triangles whose boxes touch the cube of `reach` round `at`."""
    cells = {}
    for tri in tris:
        for key in _cells(tri, 3, size):
            cells.setdefault(key, []).append(tri)

    def near(at, reach):
        spans = [range(int((at[k] - reach) // size), int((at[k] + reach) // size) + 1) for k in range(3)]
        return {t for key in itertools.product(*spans) for t in cells.get(key, ())}
    return near


def columns(tris, size=0.5):
    """heights(x, y): [(height, how level it is)] of every surface over or under (x, y), from the bottom."""
    cells = {}
    for tri in tris:
        n = walk._normal(tri)
        if n and abs(n[2]) >= 0.01:
            for key in _cells(tri, 2, size):
                cells.setdefault(key, []).append((tri, n))

    def heights(x, y):
        out = []
        for tri, n in cells.get((int(x // size), int(y // size)), ()):
            if walk._inside(tri, x, y):
                out.append(((sum(n[k] * tri[0][k] for k in range(3)) - n[0] * x - n[1] * y) / n[2], n[2]))
        return sorted(out)
    return heights


def body_of(model):
    """The triangles of everything but the moving parts."""
    return load(model)[1]


def surfaces(model):
    """(glass triangles, all the others) of everything in the model, shut."""
    doc, binary = read(MODELS / (model + ".glb"))
    glass, solid = [], []

    def visit(index, above):
        node = doc["nodes"][index]
        here = times(above, compose(node.get("translation", (0, 0, 0)), node.get("rotation", (0, 0, 0, 1)), node.get("scale", (1, 1, 1))))
        for prim in doc["meshes"][node["mesh"]]["primitives"] if "mesh" in node else ():
            pts = [(x, -z, y) for x, y, z in (apply(here, p) for p in accessor(doc, binary, prim["attributes"]["POSITION"]))]
            order = [i[0] for i in accessor(doc, binary, prim["indices"])]
            into = glass if doc["materials"][prim["material"]]["name"] == GLASS_MATERIAL else solid
            into.extend(tuple(pts[i] for i in order[k:k + 3]) for k in range(0, len(order), 3))
        for child in node.get("children", ()):
            visit(child, here)

    for root in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        visit(root, IDENTITY)
    return glass, solid


def _spaced(low, high, step):
    count = max(1, int((high - low) / step))
    return [low + (high - low) * k / count for k in range(count + 1)]


# ----- floors and what is over them ------------------------------------------------------------------------------------
def uncovered_rooms(model, rooms, voids=(), body=None):
    """[(room, "floor" or "ceiling", x, y)]: where a room lacks a floor at its height or anything over head. voids [((x0, x1), (y0, y1),
    floor)] are the stairwells, which have no floor on the storey named."""
    heights = columns(body if body is not None else body_of(model))
    out = []
    for name, (x0, x1), (y0, y1), floor in rooms:
        for x, y in itertools.product(_spaced(x0 + INSET, x1 - INSET, FLOOR_STEP), _spaced(y0 + INSET, y1 - INSET, FLOOR_STEP)):
            if any(a < x < b and c < y < d and abs(z - floor) < 0.01 for (a, b), (c, d), z in voids):
                continue
            x, y = x + 0.0113, y + 0.0071                 # off the lines where faces meet
            found = heights(x, y)
            if not any(abs(h - floor) <= walk.ON_FLOOR for h, _ in found):
                out.append((name, "floor", round(x, 2), round(y, 2)))
            if not any(h >= floor + HEAD for h, _ in found):
                out.append((name, "ceiling", round(x, 2), round(y, 2)))
    return out


def roof_holes(model, rect, lowest, step=0.2, body=None):
    """[(x, y, what shows)] over rect = ((x0, x1), (y0, y1)) where the first thing from the sky lies under `lowest`."""
    heights = columns(body if body is not None else body_of(model))
    out = []
    for x, y in itertools.product(*(_spaced(*span, step) for span in rect)):
        x, y = x + 0.0113, y + 0.0071
        found = heights(x, y)
        top = found[-1][0] if found else None
        if top is None or top < lowest:
            out.append((round(x, 2), round(y, 2), None if top is None else round(top, 2)))
    return out


# ----- stairs ------------------------------------------------------------------------------------------------------------
def _on_flight(flight, k):
    """The middle of tread k, counted from 1."""
    along = flight["tread"] * (k - 0.5)
    return (flight["at"][0] + flight["way"][0] * along, flight["at"][1] + flight["way"][1] * along, flight["floor"] + flight["riser"] * k)


def _sideways(near, at, way, height, far):
    start = (at[0], at[1], at[2] + height)
    return min((d for d in (hit(t, start, way, far) for t in near(start, far)) if d is not None), default=far)


def _handrail(near, at, way, far):
    """Whether something met sideways at hand height stands nearer than what is met above it."""
    wall = _sideways(near, at, way, ABOVE_HAND, far)
    return any(_sideways(near, at, way, h, far) < wall - 0.02 for h in _spaced(*HAND, 0.02))


def missing_handrails(model, flights, body=None):
    """[(flight, tread)] with a handrail on neither side."""
    near = bucketed(body if body is not None else body_of(model))
    out = []
    for n, flight in enumerate(flights):
        dx, dy = flight["way"]
        far = flight["width"] / 2 + 0.15
        for k in range(2, flight["risers"] - 1):
            at = _on_flight(flight, k)
            if not any(_handrail(near, at, way, far) for way in ((dy, -dx, 0.0), (-dy, dx, 0.0))):
                out.append((n, k))
    return out


def _level(heights, x, y, z):
    """Whether a level surface lies at z under (x, y) and round it, wide enough to stand on."""
    return all(any(abs(h - z) < 0.005 and up > 0.99 for h, up in heights(x + a, y + b))
               for a, b in ((0.0, 0.0), (STAND, 0.0), (-STAND, 0.0), (0.0, STAND), (0.0, -STAND)))


def _standing(heights, x, y, span):
    """The heights within span = (z0, z1) at which one can stand over (x, y)."""
    found = heights(x, y)
    for z in sorted({round(h, 3) for h, up in found if up > 0.99 and span[0] <= h <= span[1]}):
        if not any(z + 0.05 < h < z + 1.3 for h, _ in found) and _level(heights, x, y, z):
            yield z


def open_edges(model, areas, body=None, step=0.1):
    """[(x, y, height, way)] where one can walk off an edge higher than DROP with nothing in the way. areas [((x0, x1), (y0, y1),
    (z0, z1))] are looked over: a stair with the floors round it."""
    tris = body if body is not None else body_of(model)
    heights, near = columns(tris), bucketed(tris)
    out = []
    for across, deep, up in areas:
        for x, y in itertools.product(_spaced(*across, step), _spaced(*deep, step)):
            x, y = x + 0.0113, y + 0.0071
            for z in _standing(heights, x, y, up):
                out.extend((round(x, 2), round(y, 2), z, way) for way in ((1, 0), (-1, 0), (0, 1), (0, -1))
                           if _unguarded(heights, near, (x, y, z), way))
    return out


def _unguarded(heights, near, at, way):
    x, y, z = at
    below = [h for h, _ in heights(x + way[0] * REACH, y + way[1] * REACH) if h <= z + 0.25]
    if below and z - max(below) <= DROP:
        return False
    for height in _spaced(*GUARD, 0.03):
        start = (x, y, z + height)
        if any(hit(t, start, (way[0], way[1], 0.0), REACH) is not None for t in near(start, REACH)):
            return False
    return True


# ----- halls and landings ------------------------------------------------------------------------------------------------
def _cell_of(x, y):
    return int(x // CELL), int(y // CELL)


def _outline(tris, low, high):
    """The cells under what of the triangles lies between the heights low and high: its edges, and what a level face covers."""
    out = set()
    for tri in tris:
        poly = walk._clip(walk._clip(list(tri), 2, low, True) or [], 2, high, False) if _meets(tri, low, high) else None
        if not poly:
            continue
        for a, b in zip(poly, poly[1:] + poly[:1]):
            steps = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) / CELL) * 2 + 1
            out.update(_cell_of(a[0] + (b[0] - a[0]) * k / steps, a[1] + (b[1] - a[1]) * k / steps) for k in range(steps + 1))
    return out


def _meets(tri, low, high):
    return min(p[2] for p in tri) < high and max(p[2] for p in tri) > low


def _room_for(area, blocked, width):
    """The cells of `area` where the middle of something `width` across can be: nothing blocked and nothing outside the area in reach."""
    reach = int(width / 2 / CELL)
    disk = [(i, j) for i in range(-reach, reach + 1) for j in range(-reach, reach + 1) if (i * i + j * j) * CELL * CELL < (width / 2) ** 2]
    free = area - blocked
    edge = {(i + a, j + b) for i, j in free for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))} - free
    taken = {(i + a, j + b) for i, j in edge for a, b in disk}
    return free - taken


def _joined(cells, seeds):
    """The cells of `cells` that are walked to from those of `seeds`."""
    found = set(seeds) & cells
    todo = list(found)
    while todo:
        i, j = todo.pop()
        for at in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if at in cells and at not in found:
                found.add(at)
                todo.append(at)
    return found


def narrow_passages(model, floor, rects, goals, body=None):
    """[the names of the goals not reached] in the hall made of rects [((x0, x1), (y0, y1))] on `floor`, from the first goal, keeping
    PASSAGE wide all the way. goals [(name, [points (x, y) any of which will do])]."""
    tris = body if body is not None else body_of(model)
    area = set()
    for (x0, x1), (y0, y1) in rects:
        a, b = _cell_of(x0, y0), _cell_of(x1, y1)
        area.update(itertools.product(range(a[0], b[0] + 1), range(a[1], b[1] + 1)))
    low, high = floor + BODY[0], floor + BODY[1]
    room = _room_for(area, _outline(tris, low, high), PASSAGE - CELL)
    ways = [(name, {_cell_of(*p) for p in points} & room) for name, points in goals]
    for _, seeds in ways[:1]:
        found = _joined(room, seeds)
        return [name for name, cells in ways if not cells & found]
    return []


# ----- windows, doorways and faces ---------------------------------------------------------------------------------------
def panes(glass):
    """The glass triangles gathered into panes: those that share a corner."""
    parent = {}

    def top(p):
        while parent.setdefault(p, p) != p:
            parent[p] = p = parent[parent[p]]
        return p

    keys = [[tuple(round(c, 3) for c in p) for p in tri] for tri in glass]
    for a, b, c in keys:
        parent[top(b)] = top(a)
        parent[top(c)] = top(a)
    out = {}
    for tri, key in zip(glass, keys):
        out.setdefault(top(key[0]), []).append(tri)
    return list(out.values())


def _area(tri):
    u, v = [tri[1][k] - tri[0][k] for k in range(3)], [tri[2][k] - tri[0][k] for k in range(3)]
    return sum(c * c for c in _cross(u, v)) ** 0.5 / 2


def _clear_share(pane, near):
    """The share of samples over a pane's faces with nothing solid within GLASS_DEPTH on either side; None for a pane lying flat."""
    weights = [(a / 6, b / 6, 1 - (a + b) / 6) for a in range(1, 5) for b in range(1, 6 - a)]
    clear = total = 0
    for tri in pane:
        n = walk._normal(tri)
        if not n or abs(n[2]) > 0.1 or _area(tri) < PANE_AREA:
            continue
        both = (n, tuple(-c for c in n))
        for w in weights:
            at = [sum(w[i] * tri[i][k] for i in range(3)) for k in range(3)]
            close = near(at, GLASS_DEPTH)
            total += 1
            clear += all(hit(t, at, way, GLASS_DEPTH) is None for way in both for t in close)
    return clear / total if total else None


def blind_panes(model, found=None):
    """[(the middle of the pane, the share of it that is seen through)] of the upright panes with something solid behind them."""
    glass, solid = found or surfaces(model)
    near = bucketed(solid)
    out = []
    for pane in panes(glass):
        share = _clear_share(pane, near)
        if share is not None and share < PANE_SEEN:
            out.append((tuple(round(sum(p[k] for t in pane for p in t) / (3 * len(pane)), 2) for k in range(3)), round(share, 2)))
    return out


def blocked_doorways(model, openings, body=None):
    """[(opening, x, y, z)] where something stands in a doorway's clear width, anywhere from the floor to its head."""
    near = bucketed(body if body is not None else body_of(model))
    out = []
    for opening in openings:
        found = _block(near, opening)
        if found:
            out.append((opening, *found))
    return out


def _block(near, opening):
    """The first place a ray through the wall meets something in the doorway, or None."""
    axis, line, thick, u0, u1, floor, head = opening
    along, across = (0, 1) if axis == "x" else (1, 0)
    reach = thick + 0.06
    way = [0.0, 0.0, 0.0]
    way[across] = 1.0
    for u, z in itertools.product(_spaced(u0 + 0.008, u1 - 0.008, ACROSS), _spaced(floor + LOWEST, floor + head - 0.008, UP)):
        origin = [0.0, 0.0, z]
        origin[along], origin[across] = u, line - reach / 2
        middle = list(origin)
        middle[across] = line
        if any(hit(t, origin, way, reach) is not None for t in near(middle, reach / 2 + 0.01)):
            return tuple(round(v, 2) for v in origin)
    return None


def flickering(model):
    """The faces of two colours that lie in one plane, where it can be seen (tests/glbflicker.py)."""
    return flicker(coloured(MODELS / (model + ".glb")))
