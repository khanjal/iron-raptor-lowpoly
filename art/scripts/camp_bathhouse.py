"""The campground washhouse: two mirrored halves (toilet stalls, showers, basin places) with a utility room between, entered from porches
behind screen walls. Fixtures are slots. Sizes and parts: docs/assets/briefs/campground-buildings.md. x = 0 is the middle, the front is -y."""
import bpy
from mathutils import Vector

import big_building
import big_parts as bp
import building_lamps
import common
import fresh_inlay
import house_caps as hc
import house_parts as hp
import props_lib

NAME = "GB_Bathhouse_01"
FLOOR = 0.05
W, D, T = 6.7, 3.8, 0.15             # half the width, half the depth, the outer walls
TOP, BLOCK = 2.9, FLOOR + 1.2
RIBBON = (2.2, 2.6)
CEILING = 2.78
RIDGE, SLOPE, EAVE = 4.04, 0.3, 4.3  # the roof's underside at the ridge, its fall, how far out it reaches
UTILITY = (0.75, 0.85)               # the inner and outer face of the utility room's side walls
DOOR = (3.5, 4.8)                  # the entrance, from the middle of the house
SCREEN_Y = (-5.42, -5.3)
POSTS = (2.55, 5.75)
FRONT = 4.79                         # the stalls' fronts
PARTITIONS = (-1.07, 0.49, 2.05)
BACK = D - T
JAMB, OPENING, LEAF = 0.13, 1.26, 1.25
SHOWERS = ((0.61, 2.08), (2.18, 3.65))
BASINS = (-1.45, -0.8, -0.15)
DRAIN = (1.6, 0.07)                  # its place from the middle and half its width
TILE = 0.45
SHOWER_TILE = 0.2
PORCH_EAVE, PORCH_HEAD = (-5.65, 2.45), (-D + 0.01, 2.72)      # (y, underside) of the porch roofs
BAND = (FLOOR + 1.2, FLOOR + 1.4)      # the blue row of tiles
BLOCK_LONG, BLOCK_HIGH, JOINT = 0.6, 0.3, 0.012
RAIL = 2.345                          # the shower curtains' rail, from the middle of the house
BENCH = (1.95, -3.43)
MEN, WOMEN = "Men", "Women"

C = {"block": "concrete", "block2": "fur_grey", "mortar": "office_grey", "board": "wood_light", "board2": "tan", "inside": "cream",
     "tile": "porcelain", "tile2": "paint_white", "band": "tile_blue", "floor": "office_grey", "floor2": "metal_galv", "path": "stucco",
     "ceiling": "horn_cream", "ceiling2": "tan_b", "trim": "dark_brown", "glass": "clear_glass", "stall": "pine", "door": "fabric_green",
     "metal": "metal_galv", "iron": "metal_dark", "roof": "roof_green", "plaque": "label_white", "figure": "book_blue", "curtain": "denim"}


def steps(low, high, size):
    """The places every `size` between low and high."""
    return [low + size * i for i in range(1, int((high - low) / size - 1e-6) + 1)]


def band(z, size, cuts_from=FLOOR):
    return int((z - cuts_from) / size) % 2


# ----- walls -------------------------------------------------------------------------------------------------------------
def skin(soup, to3, rows, paint, edge):
    """A closed panel with a face painted row by row: to3(u, v, d) places a point, d = 0 on that face and 1 behind it. rows = [(low, high,
    [u cuts, ends included])]; paint(u, v) colours the face; edge = (the back's colour, the sides' colour)."""
    index = {}

    def vert(u, v, d):
        if (u, v, d) not in index:
            index[u, v, d] = soup._verts([to3(u, v, d)])
        return index[u, v, d]

    low, high = rows[0][0], rows[-1][1]
    u0, u1 = rows[0][2][0], rows[0][2][-1]
    middle = (Vector(to3(u0, low, 0)) + Vector(to3(u1, high, 1))) / 2

    def face(corners, colour):
        quad = [vert(*c) for c in corners]
        a, b, c = (Vector(soup.verts[v]) for v in quad[:3])
        if (b - a).cross(c - a).dot((a + c) / 2 - middle) < 0:
            quad = quad[::-1]
        soup._face(quad, colour)

    for bottom, top, cuts in rows:
        for a, b in zip(cuts, cuts[1:]):
            face([(a, bottom, 0), (b, bottom, 0), (b, top, 0), (a, top, 0)], paint((a + b) / 2, (bottom + top) / 2))
    face([(u0, low, 1), (u1, low, 1), (u1, high, 1), (u0, high, 1)], edge[0])
    for v in (low, high):
        face([(u0, v, 0), (u1, v, 0), (u1, v, 1), (u0, v, 1)], edge[1])
    for u in (u0, u1):
        face([(u, low, 0), (u, high, 0), (u, high, 1), (u, low, 1)], edge[1])


def block_rows(run, top):
    """The rows of concrete blocks over `run` from the floor to `top`, in running bond: a course, then its joint."""
    out = []
    for k in range(int((top - FLOOR) / BLOCK_HIGH + 0.5)):
        low = FLOOR + BLOCK_HIGH * k
        shift = BLOCK_LONG / 2 * (k % 2)
        joints = [shift + BLOCK_LONG * i for i in range(-13, 13)]
        cuts = [u + e for u in joints if run[0] < u < run[1] - JOINT for e in (0.0, JOINT)]
        out.append((low, low + BLOCK_HIGH - JOINT, sorted({*run, *[c for c in cuts if run[0] < c < run[1]]})))
        out.append((low + BLOCK_HIGH - JOINT, low + BLOCK_HIGH, list(run)))
    return out


def block_paint(u, v):
    k = int((v - FLOOR) / BLOCK_HIGH)
    along = (u - BLOCK_LONG / 2 * (k % 2)) % BLOCK_LONG
    if along < JOINT or (v - FLOOR) % BLOCK_HIGH > BLOCK_HIGH - JOINT:
        return C["mortar"]
    return C["block2" if (int((u + 30 - BLOCK_LONG / 2 * (k % 2)) / BLOCK_LONG) + k) % 2 else "block"]


def blocks(soup, axis, run, faces, top, back):
    """Concrete blocks over `run` along `axis` from the floor to `top`: faces = (the painted face across the wall, the one behind it)."""
    def to3(u, v, d):
        return (u, faces[d], v) if axis == 0 else (faces[d], u, v)
    skin(soup, to3, block_rows(run, top), block_paint, (back, C["trim"]))


def siding_paint(_normal, centre):
    """Boards with a thin line between them."""
    return C["board2" if (centre[2] - BLOCK) % 0.2 > 0.2 - JOINT else "board"]


def inner_paint(_normal, centre):
    return C["tile" if centre[2] < BLOCK else "inside"]


def facing(axis, way):
    """The paint of an outer wall over the blocks, whose outside looks `way` along `axis`: the outside, the inside, and the reveals."""
    def paint(normal, centre):
        if normal[axis] == way:
            return siding_paint(normal, centre)
        if normal[axis] == -way:
            return inner_paint(normal, centre)
        return C["trim"]
    return paint


def spans(run, z, holes):
    """(a, b, low, high) of the solid pieces of a wall over `run` and the heights z, round the holes (a, b, low, high)."""
    breaks = sorted({*run, *[e for h in holes for e in h[:2] if run[0] < e < run[1]]})
    for a, b in zip(breaks, breaks[1:]):
        low = z[0]
        for hole in sorted((h for h in holes if h[0] <= a + 1e-6 and h[1] >= b - 1e-6), key=lambda h: h[2]):
            if min(hole[2], z[1]) - low > 0.001:
                yield a, b, low, min(hole[2], z[1])
            low = max(low, hole[3])
        if z[1] - low > 0.001:
            yield a, b, low, z[1]


def piece(soup, axis, run, cross, z, paint, levels=()):
    x, y = (run, cross) if axis == 0 else (cross, run)
    soup.box(x, y, z, paint, cuts=((), (), levels))


def outer_wall(soup, axis, run, cross, way, holes):
    """An outer wall along `axis` (0 = x, 1 = y), `cross` thick, its outside looking `way`: blocks below, siding above."""
    for a, b, low, high in spans(run, (FLOOR, BLOCK), holes):
        faces = (cross[1], cross[0]) if way > 0 else cross
        blocks(soup, axis, (a, b), faces, high, C["tile"])
    levels = [z for k in range(9) for z in (BLOCK + 0.2 * k - JOINT, BLOCK + 0.2 * k)]
    for a, b, low, high in spans(run, (BLOCK, TOP), holes):
        piece(soup, axis, (a, b), cross, (low, high), facing(1 - axis, way), levels)


def window(soup, axis, run, cross):
    """A ribbon window in a wall: a lining a little proud of both faces, a mullion every 0.8 or so and the pane."""
    low, high = RIBBON
    deep = (cross[0] - 0.012, cross[1] + 0.012)
    middle = sum(cross) / 2
    count = max(1, round((run[1] - run[0]) / 0.8))
    marks = [run[0] + (run[1] - run[0]) * i / count for i in range(count + 1)]
    for i, at in enumerate(marks):
        half = 0.025 if 0 < i < count else 0.04
        piece(soup, axis, (at - half, at + half), deep, (low - 0.015, high + 0.015), C["trim"])
    for z in ((low - 0.03, low + 0.035), (high - 0.035, high + 0.03)):
        piece(soup, axis, (run[0] + 0.02, run[1] - 0.02), (deep[0] - 0.003, deep[1] + 0.003), z, C["trim"])
    piece(soup, axis, (run[0] + 0.01, run[1] - 0.01), (middle - 0.005, middle + 0.005), (low + 0.01, high - 0.01), C["glass"])


def lining(soup, run, cross, head):
    """The frame of a doorway in a front or back wall: two posts and a head, proud of both faces."""
    deep = (cross[0] - 0.015, cross[1] + 0.015)
    for at in run:
        soup.box((at - 0.02, at + 0.012) if at == run[0] else (at - 0.012, at + 0.02), deep, (FLOOR, head + 0.02), C["trim"])
    soup.box((run[0], run[1]), (deep[0] - 0.003, deep[1] + 0.003), (head - 0.012, head + 0.05), C["trim"])


# ----- the right half; the left is its mirror image ----------------------------------------------------------------------
def shell_half(soup):
    """The front, back and side walls of one half with their windows, and the utility room's side wall."""
    head = FLOOR + 2.25
    front, back, side = (-D, -D + T), (D - T, D), (W - T, W)
    front_windows, back_windows = ((0.95, 1.95),), ((1.3, 2.9), (3.9, 6.0))
    side_windows = ((-3.0, -1.6), (-0.8, 0.8), (1.6, 3.0))
    holes = [(*DOOR, FLOOR, head), *[(*w, *RIBBON) for w in front_windows]]
    outer_wall(soup, 0, (0.0, W - T), front, -1, holes)
    outer_wall(soup, 0, (0.0, W - T), back, 1, [(0.0, 0.65, FLOOR, head), *[(*w, *RIBBON) for w in back_windows]])
    outer_wall(soup, 1, (-D, D), side, 1, [(*w, *RIBBON) for w in side_windows])
    for run in front_windows:
        window(soup, 0, run, front)
    for run in back_windows:
        window(soup, 0, run, back)
    for run in side_windows:
        window(soup, 1, run, side)
    lining(soup, DOOR, front, head)
    piece(soup, 1, (-D + T, D - T), UTILITY, (FLOOR, CEILING), inner_paint, (BLOCK,))


def shower_rows(run, high):
    """Rows of small square tiles from the floor to `high`, the row at chest height one blue band."""
    levels = [FLOOR, *steps(FLOOR, high, SHOWER_TILE), high]
    cuts = [run[0], *steps(run[0], run[1], SHOWER_TILE), run[1]]
    return [(a, b, [run[0], run[1]] if BAND[0] < (a + b) / 2 < BAND[1] else cuts) for a, b in zip(levels, levels[1:])]


def shower_paint(u, v):
    if BAND[0] < v < BAND[1]:
        return C["band"]
    return C["tile2" if (int((v - FLOOR) / SHOWER_TILE) + int((u + 30) / SHOWER_TILE)) % 2 else "tile"]


def tiled(soup, axis, run, faces, high):
    """A tiled panel along `axis`: faces = (the tiled face across it, the one behind)."""
    def to3(u, v, d):
        return (u, faces[d], v) if axis == 0 else (faces[d], u, v)
    skin(soup, to3, shower_rows(run, high), shower_paint, (C["tile"], C["tile"]))


def ring(centre, radius, axis):
    """Eight points round `centre`, square to `axis` (0 = x, 2 = z)."""
    out = []
    for u, v in fresh_inlay.regular(8, radius):
        out.append((centre[0], centre[1] + u, centre[2] + v) if axis == 0 else (centre[0] + u, centre[1] + v, centre[2]))
    return out


def shower_head(soup, y):
    """The pipe up the tiled wall, its arm and rose, and the valve with a lever."""
    face = UTILITY[1]
    soup.box((face + 0.002, face + 0.032), (y - 0.015, y + 0.015), (FLOOR + 1.1, FLOOR + 2.05), C["metal"])
    soup.box((face + 0.02, face + 0.3), (y - 0.012, y + 0.012), (FLOOR + 2.02, FLOOR + 2.044), C["metal"])
    soup.closed_loft([ring((face + 0.28, y, FLOOR + 1.96), 0.075, 2), ring((face + 0.28, y, FLOOR + 2.03), 0.03, 2)], C["metal"])
    soup.closed_loft([ring((face + u, y, FLOOR + 1.15), 0.055, 0) for u in (0.0, 0.05)], C["metal"])
    soup.box((face + 0.045, face + 0.075), (y - 0.012, y + 0.012), (FLOOR + 1.05, FLOOR + 1.16), C["iron"])


def curtain(soup, a, b):
    """The rail across the opening and the curtain pushed to the low end, hanging in soft folds from its hooks."""
    soup.box((RAIL - 0.012, RAIL + 0.012), (a - 0.01, b + 0.01), (FLOOR + 2.06, FLOOR + 2.085), C["metal"])
    folds = [(RAIL + (0.04 if i % 2 else -0.04), a + 0.015 + 0.028 * i) for i in range(9)]
    outline = [(x - 0.007, y) for x, y in folds] + [(x + 0.007, y) for x, y in folds[::-1]]
    soup.closed_loft([[(x, y, z) for x, y in outline] for z in (FLOOR + 0.18, FLOOR + 2.02)], C["curtain"])
    for x, y in folds[::2]:
        soup.box((min(x, RAIL) - 0.004, max(x, RAIL) + 0.004), (y - 0.006, y + 0.006), (FLOOR + 2.01, FLOOR + 2.068), C["iron"])


def showers_half(soup):
    """Two stalls open to the aisle behind their curtains: walls between them, tiles on the walls behind, a head, a soap ledge."""
    face, end = UTILITY[1], 2.405
    for low, high in ((SHOWERS[0][0] - 0.1, SHOWERS[0][0]), (SHOWERS[0][1], SHOWERS[1][0])):
        middle = (low + high) / 2
        for faces in ((low, middle), (high, middle)):
            tiled(soup, 0, (face - 0.01, end), faces, FLOOR + 2.15)
    for a, b in SHOWERS:
        tiled(soup, 1, (a - 0.004, b + 0.004), (face + 0.008, face - 0.004), FLOOR + 2.1)
        shower_head(soup, (a + b) / 2)
        soup.box((face + 0.55, face + 0.85), (b - 0.09, b + 0.004), (FLOOR + 1.12, FLOOR + 1.145), C["tile"])
        curtain(soup, a, b)
    tiled(soup, 0, (face + 0.006, end - 0.053), (BACK - 0.008, BACK + 0.004), FLOOR + 2.1)


def stalls_half(soup):
    """The partitions and fronts on their legs; the doors are parts of their own."""
    z = (FLOOR + 0.25, FLOOR + 1.95)
    for y in PARTITIONS:
        soup.box((FRONT + 0.02, W - T + 0.01), (y - 0.02, y + 0.02), z, C["stall"])
    for y in ((p - 0.028, p + 0.028) for p in PARTITIONS):
        leg(soup, y)
    leg(soup, (BACK - 0.05, BACK + 0.008))
    for a, b in stall_spans():
        for y in ((a - 0.01, a + JAMB), (a + JAMB + OPENING, b + 0.006)):
            soup.box((FRONT + 0.001, FRONT + 0.039), y, (z[0] + 0.002, z[1] + 0.002), C["stall"])


def leg(soup, y):
    soup.box((FRONT - 0.008, FRONT + 0.048), y, (FLOOR, FLOOR + 1.97), C["metal"])


def stall_spans():
    ends = [*[p - 0.02 for p in PARTITIONS[1:]], BACK]
    return [(p + 0.02, end) for p, end in zip(PARTITIONS, ends)]


def stall_door(a):
    """(leaf, hinge) of the door of the stall that starts at y = a, on the right half, shut."""
    hinge = (FRONT, a + JAMB + 0.005, FLOOR)
    leaf = bp.Solids()
    y = (hinge[1], hinge[1] + LEAF)
    leaf.box((FRONT + 0.004, FRONT + 0.034), y, (FLOOR + 0.27, FLOOR + 1.93), C["door"])
    leaf.box((FRONT - 0.028, FRONT + 0.062), (y[1] - 0.13, y[1] - 0.08), (FLOOR + 0.98, FLOOR + 1.04), C["iron"])
    return leaf, hinge


def porch_under(y):
    """The height of a porch roof's underside at y."""
    (ya, za), (yb, zb) = PORCH_EAVE, PORCH_HEAD
    return za + (zb - za) * (y - ya) / (yb - ya)


def screen_half(soup):
    """The screen before the entrance with its two posts, and the beams that carry the porch roof."""
    middle = sum(SCREEN_Y) / 2
    for face in SCREEN_Y:
        blocks(soup, 0, POSTS, (face, middle), BLOCK, C["mortar"])
    levels = [z for k in range(5) for z in (BLOCK + 0.2 * k - JOINT, BLOCK + 0.2 * k)]
    piece(soup, 0, POSTS, SCREEN_Y, (BLOCK, FLOOR + 2.0), siding_paint, levels)
    soup.box((POSTS[0], POSTS[1]), (SCREEN_Y[0] - 0.025, SCREEN_Y[1] + 0.025), (FLOOR + 1.99, FLOOR + 2.05), C["trim"])
    for x in POSTS:
        soup.box((x - 0.07, x + 0.07), (middle - 0.07, middle + 0.07), (FLOOR, 2.4), C["trim"])
        wall = -D + 0.02                        # the rafter's top 6 mm into the roof
        hp.prism_x(soup, [(middle, porch_under(middle) - 0.144), (wall, porch_under(wall) - 0.144), (wall, porch_under(wall) + 0.006),
                          (middle, porch_under(middle) + 0.006)], (x - 0.05, x + 0.05), C["trim"])
    near, far = middle - 0.06, middle + 0.06
    hp.prism_x(soup, [(near, 2.31), (far, 2.31), (far, porch_under(far) + 0.004), (near, porch_under(near) + 0.004)],
               (POSTS[0] - 0.12, POSTS[1] + 0.12), C["trim"])


def mirrored(soup, part):
    """Add `part` and its mirror image in x to the soup."""
    for way in (1, -1):
        first = len(soup.verts)
        soup.verts.extend((way * x, y, z) for x, y, z in part.verts)
        soup.faces.extend(tuple(first + v for v in face[::way]) for face in part.faces)
        soup.colours.extend(part.colours)


# ----- plaques -----------------------------------------------------------------------------------------------------------
HEAD = fresh_inlay.regular(10, 0.055, 0.0, 0.17)
FIGURES = {MEN: [(-0.09, 0.095), (-0.09, -0.06), (-0.06, -0.06), (-0.06, -0.23), (-0.01, -0.23), (-0.01, -0.07), (0.01, -0.07),
                   (0.01, -0.23), (0.06, -0.23), (0.06, -0.06), (0.09, -0.06), (0.09, 0.095)],
           WOMEN: [(-0.055, 0.095), (-0.13, -0.11), (-0.05, -0.11), (-0.05, -0.23), (-0.012, -0.23), (-0.012, -0.11), (0.012, -0.11),
                     (0.012, -0.23), (0.05, -0.23), (0.05, -0.11), (0.13, -0.11), (0.055, 0.095)]}


def plaque(soup, who, x):
    """A plate on the screen's outer face, the figure as colour in its surface."""
    outline = fresh_inlay.rect(-0.25, -0.3, 0.25, 0.3)
    marks = [(C["figure"], HEAD), (C["figure"], FIGURES[who])]
    points, triangles = fresh_inlay.triangulate(outline, marks)
    count = len(points)
    first = soup._verts([(x + p[0], y, FLOOR + 1.45 + p[1]) for y in (SCREEN_Y[0] - 0.02, SCREEN_Y[0] + 0.004) for p in points])
    for i, j, k, mid in triangles:
        soup._face((first + i, first + j, first + k), fresh_inlay.paint_at(mid, C["plaque"], marks))
        soup._face((first + count + k, first + count + j, first + count + i), C["trim"])
    at = {(round(p[0], 4), round(p[1], 4)): n for n, p in enumerate(points)}
    ring = [first + at[(round(u, 4), round(v, 4))] for u, v in outline]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        soup._face((a, a + count, b + count, b), C["trim"])


# ----- the slab, the middle and the roof ----------------------------------------------------------------------------------
def drains():
    return [(way * DRAIN[0], sum(span) / 2) for way in (-1, 1) for span in SHOWERS]


def floor_paint(x, y):
    if abs(x) > W - T or abs(y) > BACK:
        return C["path"]
    if any(abs(x - u) < DRAIN[1] and abs(y - v) < DRAIN[1] for u, v in drains()):
        return C["iron"]
    return C["floor2" if (int((x + W) / TILE) + int((y + D) / TILE)) % 2 else "floor"]


def slab(soup):
    front = SCREEN_Y[0] - 0.3
    holes = [(u + e, v + f) for u, v in drains() for e, f in ((-DRAIN[1], -DRAIN[1]), (DRAIN[1], DRAIN[1]))]
    ys = sorted({front, D, -BACK, BACK, *steps(-BACK, BACK, TILE), *[v for _, v in holes]})
    tiles = [-W, -W + T, *steps(-W + T, W - T, TILE), W - T, W]
    rows = []
    for a, b in zip(ys, ys[1:]):
        inside = -BACK - 0.001 < a and b < BACK + 0.001
        drained = [u for u, v in holes if abs(v - (a + b) / 2) < 3 * DRAIN[1]]
        rows.append((a, b, sorted({*tiles, *drained}) if inside else [-W, W]))

    def to3(u, v, d):
        return (u, v, -0.05 if d else FLOOR)
    skin(soup, to3, rows, floor_paint, (C["path"], C["path"]))


def under(y):
    """The height of the roof's underside at y."""
    return RIDGE - SLOPE * abs(y)


def slope(soup, x, near_y, far_y, thick):
    """A flat slope of the roof over x, from (y, underside) `far_y` at the eave up to `near_y`, with its shingle courses."""
    (ya, za), (yb, zb) = near_y, far_y
    outline = [(ya, za), (yb, zb), (yb, zb + thick), (ya, za + thick)]
    hp.prism_x(soup, outline if yb > ya else outline[::-1], x, lambda normal: C["roof"] if normal[2] > 0.5 else C["trim"])
    hc.courses_on(soup, ((x[0] + 0.03, yb, zb + thick), (x[1] - 0.03, yb, zb + thick)),
                  ((x[0] + 0.03, ya, za + thick), (x[1] - 0.03, ya, za + thick)), C["roof"], 0.36)


def roof(soup):
    """The ceiling boards, the gables, two slopes with their courses, the ridge and the porch roofs."""
    joints = [e for u in steps(-W + T, W - T, 0.25) for e in (u - JOINT, u)]

    def boards(_normal, centre):
        return C["ceiling2" if (centre[0] + W - T + JOINT) % 0.25 < JOINT else "ceiling"]
    soup.box((-W + T - 0.01, W - T + 0.01), (-BACK - 0.01, BACK + 0.01), (CEILING, CEILING + 0.025), boards, cuts=(joints, (), ()))
    for x in ((-W, -W + T), (W - T, W)):
        hp.prism_x(soup, [(-D, TOP), (D, TOP), (D, under(D) + 0.02), (0.0, RIDGE + 0.02), (-D, under(D) + 0.02)], x, C["board"])
    for way in (1, -1):
        slope(soup, (-W - 0.3, W + 0.3), (0.0, RIDGE), (way * EAVE, under(EAVE)), 0.11)
    soup.box((-W - 0.32, W + 0.32), (-0.1, 0.1), (RIDGE + 0.07, RIDGE + 0.17), C["trim"])
    for x in ((POSTS[0] - 0.25, POSTS[1] + 0.25), (-POSTS[1] - 0.25, -POSTS[0] + 0.25)):
        slope(soup, x, PORCH_HEAD, PORCH_EAVE, 0.08)


# ----- the model ----------------------------------------------------------------------------------------------------------
def utility_door():
    hinge = (-0.645, D + 0.017, FLOOR)
    leaf = bp.Solids()
    leaf.box((hinge[0] + 0.011, 0.634), (hinge[1] - 0.045, hinge[1]), (FLOOR + 0.006, FLOOR + 2.23), C["door"])
    leaf.box((0.46, 0.58), (hinge[1] - 0.1, hinge[1] + 0.055), (FLOOR + 1.0, FLOOR + 1.04), C["iron"])
    return leaf, hinge


def doors():
    """[(name, leaf, hinge, limit in degrees)]."""
    out = []
    for n, (a, _) in enumerate(stall_spans(), 1):
        leaf, hinge = stall_door(a)
        other = bp.Solids()
        other.verts = [(-x, y, z) for x, y, z in leaf.verts]
        other.faces = [face[::-1] for face in leaf.faces]
        other.colours = list(leaf.colours)
        out.append((f"Door{WOMEN}{n}", leaf, hinge, 90.0))
        out.append((f"Door{MEN}{n}", other, (-hinge[0], hinge[1], hinge[2]), -90.0))
    out.append(("DoorUtility", *utility_door(), 90.0))
    return out


# the storage and utility room's things, all backed to its west wall, from the door inwards: (slot, x, y, size as it then lies)
STORAGE = (("Shelf1", -0.515, 2.415, (0.46, 1.21, 1.85)), ("Shelf2", -0.515, 1.165, (0.46, 1.21, 1.85)),
           ("Shelf3", -0.537, 0.052, (0.42, 0.94, 1.9)), ("Boxes", -0.515, -0.707, (0.5, 0.5, 0.9)),
           ("Broom", -0.748, -1.308, (0.53, 0.64, 1.38)), ("MopBucket", -0.58, -1.986, (0.34, 0.53, 0.94)),
           ("MopSink", -0.422, -2.643, (0.65, 0.65, 1.3)), ("WaterHeater", -0.415, -3.385, (0.62, 0.56, 1.56)))


def slots():
    """{name: (position, size, facing)} of the fixtures' places and the rooms. A fixture's model (GH_Toilet_01, GH_Sink_Bath_01,
    GH_Mirror_01, GH_Bench_01) is put at the position and turned by `facing`, degrees about Z from -Y; the size is as it then lies. A room
    has no facing."""
    out = {}
    for way, who in ((1, WOMEN), (-1, MEN)):
        inward, outward = (90, 270) if way > 0 else (270, 90)         # looking from the utility wall, and from the outer wall
        for n, (a, b) in enumerate(stall_spans(), 1):
            out[f"Toilet{who}{n}"] = ((way * (W - T - 0.31), (a + b) / 2, FLOOR), (0.58, 0.42, 0.66), outward)
        for n, y in enumerate(BASINS, 1):
            out[f"Basin{who}{n}"] = ((way * (UTILITY[1] + 0.214), y, FLOOR), (0.43, 0.55, 1.05), inward)
            out[f"Mirror{who}{n}"] = ((way * (UTILITY[1] + 0.018), y, FLOOR + 1.5), (0.036, 0.5, 0.7), inward)
        out[f"Bench{who}"] = ((way * BENCH[0], BENCH[1], FLOOR), (1.5, 0.43, 0.48), 180)
        middle = way * (UTILITY[1] + W - T) / 2
        out[f"Room_{who}"] = ((middle, 0.0, FLOOR), (W - T - UTILITY[1], 2 * BACK, CEILING - FLOOR), None)
    out["Room_Utility"] = ((0.0, 0.0, FLOOR), (2 * UTILITY[0], 2 * BACK, CEILING - FLOOR), None)
    for name, x, y, size in STORAGE:
        out[name] = ((x, y, FLOOR), size, 90)
    return out


def lamps():
    """The electric lamps: a caged one in each room's ceiling, a strip over each row of basins, a porch lamp at each outer door. Each
    room's switch is a metal box on the block wall beside its entrance or door; the porch lamps' is beside the storage room's own."""
    out = building_lamps.Lamps()
    high = FLOOR + 1.2
    by_door = UTILITY[0], BACK - 0.2              # the storage room's side wall on the door's latch side
    for way, who in ((1, WOMEN), (-1, MEN)):
        out.add(who, "caged", (way * 2.82, 0.0, CEILING), switch=(way * (DOOR[0] - 0.165), -D + T, high), switch_face="+y", switch_box=True)
        out.add(who, "strip", (way * UTILITY[1], BASINS[1], FLOOR + 2.38), "+x" if way > 0 else "-x", length=1.6)
        out.add("Porch", "wall", (way * 3.15, -D, FLOOR + 2.35), "-y")
    out.add("Porch", "wall", (0.95, D, FLOOR + 2.35), "+y", switch=(by_door[0], by_door[1] - 0.105, high), switch_face="-x",
            switch_box=True)
    out.add("Utility", "caged", (0.0, 0.0, CEILING), switch=(*by_door, high), switch_face="-x", switch_box=True)
    return out


class Bathhouse:
    """The slab (the root), the storey (walls, stalls, screens), the roof and the doors."""

    def __init__(self):
        self.ground, self.storey, self.roof = bp.Solids(), bp.Solids(), bp.Solids()
        slab(self.ground)
        half = bp.Solids()
        for part in (shell_half, showers_half, stalls_half, screen_half):
            part(half)
        mirrored(self.storey, half)
        lining(self.storey, (-0.65, 0.65), (D - T, D), FLOOR + 2.25)
        for way, who in ((-1, MEN), (1, WOMEN)):
            plaque(self.storey, who, way * sum(DOOR) / 2)
        roof(self.roof)

    def finish(self):
        coll = common.fresh_collection(NAME)
        common.setup_scene()
        pre = common.name_prefix()

        def thing(name, soup, origin=(0.0, 0.0, 0.0), parent=None, base=(0.0, 0.0, 0.0)):
            points = [Vector(v) - Vector(origin) for v in soup.verts]
            obj = bpy.data.objects.new(pre + name, big_building.Building._mesh(pre + name, points, soup))
            coll.objects.link(obj)
            obj.parent, obj.location = parent, Vector(origin) - Vector(base)
            return obj
        root = thing(NAME, self.ground)
        floor = thing("Storey1", self.storey, (0.0, 0.0, FLOOR), root)
        top = thing("Roof", self.roof, (0.0, 0.0, TOP), root)
        for k, (obj, label) in enumerate(((floor, "Floor 1"), (top, "Roof"))):
            obj["storey"], obj["storey_name"] = k, label
        parts = {}
        for name, leaf, hinge, limit in doors():
            thing(name, leaf, hinge, floor, (0.0, 0.0, FLOOR))
            parts[name] = {"kind": "hinge", "axis": "z", "pivot": [round(v, 4) for v in hinge], "limit": limit, "rest": 0.0}
        places = {}
        for name, (at, size, turn) in slots().items():
            slot = bpy.data.objects.new(f"{pre}Slot_{name}", None)
            coll.objects.link(slot)
            slot.parent, slot.location = root, at
            places[name] = {"position": [round(v, 4) for v in at], "size": [round(v, 4) for v in size]}
            if turn is not None:
                places[name]["facing"] = turn
        props_lib.INTERACTIONS[NAME] = {"parts": parts, "slots": places}
        lamps().place(coll, root, props_lib.INTERACTIONS[NAME], walls=floor, ceiling=top)
        return root, coll


def build():
    return Bathhouse()


if __name__ == "__main__":
    if common.wanted(NAME):
        _, built = build().finish()
        common.export_fbx(built, f"Assets/Art/Global/Buildings/Camp/{NAME}.fbx")
    props_lib.write_interactions()
    print("camp bathhouse done")
