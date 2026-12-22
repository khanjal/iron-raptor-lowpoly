"""The outside pieces of a house: clapboard walls, sash windows with trim and shutters, a front door, steps and a chimney.

Built like big_parts.py, in plan coordinates out of closed solids; nothing here names a colour, callers pass a colour or the house's `colours`.
"""

from mathutils import Vector

import big_parts as bp

GLASS, SASH, TRIM, CHIMNEY, STONE = "glass", "sash", "trim", "chimney", "stone"
BOARD = 0.2                  # a clapboard row
LIP = 0.022                  # how far a clapboard's lower edge stands off the wall
SINK = 0.002
MIN_LIP = 0.005
SURROUND = 0.09              # the trim boards round a window
PROUD = 0.035                # trim stands this far off the wall, over the clapboards
SHUTTER_T = 0.04
SASH_F = 0.05                # a sash's frame


def normal_of(soup, face):
    """The unit normal of a face of a Solids (Newell's)."""
    pts = [Vector(soup.verts[v]) for v in face]
    total = Vector((0.0, 0.0, 0.0))
    for a, b in zip(pts, pts[1:] + pts[:1]):
        total += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
    return total.normalized()


def solid(soup, rings, paint):
    """A closed solid through the rings; paint is a colour or a function (normal) -> colour."""
    first = len(soup.faces)
    soup.closed_loft(rings, None)
    for i in range(first, len(soup.faces)):
        soup.colours[i] = paint(normal_of(soup, soup.faces[i])) if callable(paint) else paint


def prism_x(soup, outline, x, paint):
    """An outline of (y, z) points pushed along x over x = (x0, x1)."""
    solid(soup, [[(u, y, z) for y, z in outline] for u in x], paint)


def prism_y(soup, outline, y, paint):
    """An outline of (x, z) points pushed along y over y = (y0, y1)."""
    solid(soup, [[(x, u, z) for x, z in outline] for u in y], paint)


def mirrored(soup, part, depth):
    """Add `part` to `soup` mirrored front to back over y in (0, depth)."""
    first = len(soup.verts)
    soup.verts.extend((x, depth - y, z) for x, y, z in part.verts)
    soup.faces.extend(tuple(first + v for v in face[::-1]) for face in part.faces)
    soup.colours.extend(part.colours)


# ===== Clapboards ======================================================================================================
def _lip(z, row):
    """How far the clapboard of the row (low, high) stands off the wall at height z. Never nothing: a row cut at its head still has a top."""
    return max(LIP * (row[1] - z) / (row[1] - row[0]), MIN_LIP)


def _board(soup, face, ends, z, row, colour):
    """The part z = (low, high) of one row's board; ends = ((u0, u1) at low, (u0, u1) at high)."""
    rings = []
    for side in (0, 1):
        low, high = ends[0][side], ends[1][side]
        rings.append([face.at(low, 0.0, z[0]), face.at(low, _lip(z[0], row), z[0]),
                      face.at(high, _lip(z[1], row), z[1]), face.at(high, 0.0, z[1])])
    soup.closed_loft(rings, colour)


def _row_pieces(levels, span, holes):
    """[((u0, u1) at the foot, the same at the head)] of the boards between the two heights `levels`, round the holes."""
    one, two = span(levels[0]), span(levels[1])
    if not one or not two:
        return []
    low, high = max(one[0], two[0]), min(one[1], two[1])
    gaps = [hole[:2] for hole in holes if hole[2] < levels[1] - 1e-6 and hole[3] > levels[0] + 1e-6]
    return [_piece((one, two), (low, high), u0, u1) for u0, u1 in bp.stretches(low, high, gaps) if u1 - u0 > 0.02]


def _piece(walls, ends, u0, u1):
    """A board from u0 to u1: an end on the wall's own end (`ends`) follows its slope, from walls = (at the foot, at the head)."""
    one, two = walls
    first, last = abs(u0 - ends[0]) < 1e-6, abs(u1 - ends[1]) < 1e-6
    return (one[0] if first else u0, one[1] if last else u1), (two[0] if first else u0, two[1] if last else u1)


def clapboards(soup, face, z, base, span, holes, colour, board=BOARD):
    """Rows of boards on a wall's outer face over the heights z = (low, high). face: a Local with a along the wall and b outwards; rows count from
    `base`; span(height) is the (u0, u1) the wall has there or None; holes: [(u0, u1, z0, z1)] left bare."""
    k = int((z[0] - base) / board)
    while base + k * board < z[1] - 1e-4:
        row = (base + k * board, base + (k + 1) * board)
        low, high = max(row[0], z[0]), min(row[1], z[1])
        k += 1
        if high - low < 0.02:
            continue
        cuts = sorted({low, high, *[h for hole in holes for h in hole[2:] if low < h < high]})
        for levels in zip(cuts, cuts[1:]):
            for foot, head in _row_pieces(levels, span, holes):
                _board(soup, face, (foot, head), levels, row, colour)


# ===== Windows ==========================================================================================================
def sash_window(body, loc, size, depth, colours):
    """A six over six double hung window filling size = (width, height). loc: a, b = 0 the wall's outer face, negative inwards, z from the sill."""
    width, height = size
    frame, f = colours[SASH], SASH_F
    mid = -depth - f / 2
    loc.ring(body, (0.0, width, 0.0, height), (f, width - f, f, height - f), (-depth - f, -depth), frame)
    loc.box(body, (f - 0.015, width - f + 0.015), (mid - 0.004, mid + 0.004), (f - 0.015, height - f + 0.015), colours[GLASS])
    loc.box(body, (f - 0.005, width - f + 0.005), (mid - 0.022, mid + 0.022), (height / 2 - 0.022, height / 2 + 0.022), frame)
    for k in (1, 2):
        a = width * k / 3
        loc.box(body, (a - 0.011, a + 0.011), (mid - 0.014, mid + 0.014), (f - 0.005, height - f + 0.005), frame)
    for z in (height / 4, 3 * height / 4):
        loc.box(body, (f - 0.004, width - f + 0.004), (mid - 0.011, mid + 0.011), (z - 0.011, z + 0.011), frame)


def picture_window(body, loc, size, depth, colours):
    """A wide fixed pane between two narrow side lights. As sash_window."""
    width, height = size
    frame, f = colours[SASH], SASH_F
    mid = -depth - f / 2
    loc.ring(body, (0.0, width, 0.0, height), (f, width - f, f, height - f), (-depth - f, -depth), frame)
    loc.box(body, (f - 0.015, width - f + 0.015), (mid - 0.004, mid + 0.004), (f - 0.015, height - f + 0.015), colours[GLASS])
    for a in (width / 4, 3 * width / 4):
        loc.box(body, (a - 0.025, a + 0.025), (mid - 0.022, mid + 0.022), (f - 0.005, height - f + 0.005), frame)


def window_trim(body, loc, size, colours, head=True, proud=PROUD):
    """Boards round a window and a sill under it. loc as for the window; proud: how far they stand off the wall."""
    width, height = size
    for a in ((-SURROUND, 0.0), (width, width + SURROUND)):
        loc.box(body, a, (0.0, proud), (0.0, height), colours[TRIM])
    if head:
        window_head(body, loc, size, colours, proud)
    bp.window_sill(body, loc, width, 0.14, colours)


def window_head(body, loc, size, colours, proud=PROUD):
    width, height = size
    loc.box(body, (-SURROUND - 0.02, width + SURROUND + 0.02), (0.0, proud + 0.012), (height, height + 0.11), colours[TRIM])


def shutter_spans(u0, width):
    """The (u0, u1) of the two shutters beside a window starting at u0, each half as wide as the window."""
    return ((u0 - SURROUND - width / 2, u0 - SURROUND), (u0 + width + SURROUND, u0 + width + SURROUND + width / 2))


def shutters(body, loc, size, colour):
    """Two flat shutters with battens, open against the wall. loc as for the window."""
    width, height = size
    for a0, a1 in shutter_spans(0.0, width):
        loc.box(body, (a0, a1), (-SINK, SHUTTER_T), (0.0, height), colour)
        for z in (0.07, height / 2 - 0.035, height - 0.14):
            loc.box(body, (a0 + 0.025, a1 - 0.025), (SHUTTER_T - SINK, SHUTTER_T + 0.01), (z, z + 0.07), colour)


# ===== Doors ============================================================================================================
def front_leaf(leaf, loc, colours):
    """A painted front door: three small lights across the top, raised panels below."""
    a = (bp.GAP, bp.GAP + loc.width)
    b = (-bp.KNUCKLE - bp.LEAF_T, -bp.KNUCKLE)
    top, paint = bp.UNDER + loc.height, colours["front_door"]
    lights = (a[0] + 0.13, a[1] - 0.13, top - 0.45, top - 0.17)
    loc.box(leaf, a, b, (bp.UNDER, lights[2]), paint)
    loc.ring(leaf, (a[0], a[1], lights[2], top), lights, b, paint)
    mid = (b[0] + b[1]) / 2
    loc.box(leaf, (lights[0] - 0.008, lights[1] + 0.008), (mid - 0.004, mid + 0.004), (lights[2] - 0.008, lights[3] + 0.008), colours[GLASS])
    for k in (1, 2):
        u = lights[0] + (lights[1] - lights[0]) * k / 3
        loc.box(leaf, (u - 0.01, u + 0.01), (mid - 0.012, mid + 0.012), (lights[2] - 0.008, lights[3] + 0.008), paint)
    half = (a[0] + a[1]) / 2
    for u in ((a[0] + 0.14, half - 0.05), (half + 0.05, a[1] - 0.14)):
        for face in ((b[1] - SINK, b[1] + 0.008), (b[0] - 0.008, b[0] + SINK)):
            for low, high in ((0.25, 0.85), (1.15, top - 0.6)):
                loc.box(leaf, u, face, (low, high), paint)
    bp.lever(leaf, loc, colours)


def panel_leaf(leaf, loc, colours):
    """An inside door with two raised panels on both faces."""
    a = (bp.GAP, bp.GAP + loc.width)
    b = (-bp.KNUCKLE - bp.LEAF_T, -bp.KNUCKLE)
    loc.box(leaf, a, b, (bp.UNDER, bp.UNDER + loc.height), colours["door"])
    for face in ((b[1] - SINK, b[1] + 0.006), (b[0] - 0.006, b[0] + SINK)):
        for z in ((0.25, 0.85), (1.15, loc.height - 0.15)):
            loc.box(leaf, (a[0] + 0.13, a[1] - 0.13), face, z, colours["door"])
    bp.lever(leaf, loc, colours)


bp.LEAVES["front"] = front_leaf
bp.LEAVES["panel"] = bp.LEAVES["bath"] = panel_leaf


def door_trim(body, loc, half, height, colours, proud=PROUD):
    """Flat pilasters and a head with a cap round a front door's opening, `half` wide each side of a = 0; z from the floor."""
    trim = colours[TRIM]
    for side in (-1, 1):
        loc.box(body, tuple(sorted((side * half, side * (half + 0.14)))), (-SINK, proud + 0.01), (0.0, height), trim)
    loc.box(body, (-half - 0.14, half + 0.14), (-SINK, proud + 0.02), (height, height + 0.16), trim)
    loc.box(body, (-half - 0.19, half + 0.19), (-SINK, proud + 0.05), (height + 0.16, height + 0.22), trim)


# ===== Chimney ==========================================================================================================
def fireplace(body, spec, z, colours):
    """The chimney breast on the first floor with a hollow niche for the fire, a hearth before it and a shelf over it.
    spec: {"x": (front, back), "y": (y0, y1), "niche": (y0, y1, height)}, the niche open towards -x."""
    x0, x1 = spec["x"]
    y0, y1 = spec["y"]
    a, b, high = spec["niche"]
    brick, soot = colours[CHIMNEY], colours["soot"]
    back = x1 - 0.3
    top = z[0] + high
    for lo, hi, way in ((y0, a, 1), (b, y1, -1)):
        def jamb(normal, way=way):
            return soot if normal[1] * way > 0.5 else brick
        prism_y(body, [(x0, z[0]), (x1, z[0]), (x1, top), (x0, top)], (lo, hi), jamb)
    prism_y(body, [(x0, top), (x1, top), (x1, z[1]), (x0, z[1])], (y0, y1), lambda normal: soot if normal[2] < -0.5 else brick)
    prism_y(body, [(back, z[0]), (x1, z[0]), (x1, top), (back, top)], (a, b), lambda normal: soot if normal[0] < -0.5 else brick)
    body.box((x0 - 0.36, x0 + 0.01), (a - 0.2, b + 0.2), (z[0], z[0] + 0.05), colours[STONE])
    body.box((x0 + 0.01, back + 0.002), (a - 0.002, b + 0.002), (z[0], z[0] + 0.05), colours[STONE])     # the floor of the firebox
    body.box((x0 - 0.09, x0 + 0.01), (y0 + 0.08, y1 - 0.08), (top + 0.28, top + 0.36), colours[TRIM])


def chimney_top(body, spec, z, colours):
    """The shaft over the roof with its cap and two flues."""
    x0, x1 = spec["x"]
    y0, y1 = spec["y"]
    body.box((x0, x1), (y0, y1), z, colours[CHIMNEY])
    body.box((x0 - 0.06, x1 + 0.06), (y0 - 0.06, y1 + 0.06), (z[1], z[1] + 0.09), colours[STONE])
    for y in (y0 + 0.22, y1 - 0.22):
        body.box(((x0 + x1) / 2 - 0.13, (x0 + x1) / 2 + 0.13), (y - 0.12, y + 0.12), (z[1] + 0.09, z[1] + 0.27), colours[CHIMNEY])
