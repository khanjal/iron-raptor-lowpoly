"""The roofs of houses with no rooms under them: hipped (a pyramid on a square), gabled (ridge along x or y), and flat behind a parapet with a cornice.
Also the dormer on a hipped roof and the eave brackets.

Plan coordinates. A roof's eave stands on the top of the top storey's ceiling slab at `z`.
"""

from mathutils import Vector

import big_parts as bp
import house_parts as hp
import house_roof as hr

K_CEILING, K_TRIM, K_ROOF, K_WALL, K_INSIDE = "ceiling", "trim", "roof", "wall", "inside"
OUT = 0.1                    # half of the outside wall
FASCIA = 0.14
UNDER = 0.02                 # the soffit hangs this far under the top of the ceiling slab, so that the two do not share a plane
FRIEZE = 0.14
K_SLOPE = "slope"
INSET = 0.002


def courses_on(body, eave, top, colour, step=hr.COURSE, lip=hr.LIP, notches=()):
    """Shingle courses on one flat slope: eave = (p0, p1) its lower edge, top = (q0, q1) its upper edge (q0 == q1 at a point)."""
    p0, p1, q0, q1 = (Vector(p) for p in (*eave, *top))
    n = (p1 - p0).cross(q0 - p0).normalized()
    if n.z < 0:
        n = -n
    along = (p1 - p0).normalized()
    length = ((q0 - p0) - along * (q0 - p0).dot(along)).length
    wide, narrow = (p1 - p0).length, (q1 - q0).length
    stop = 1.0 if narrow > 0.06 else (wide - 0.06) / (wide - narrow)
    f = 0.015
    while f < stop - 0.02:
        g = min(stop, f + step / length)
        a, b = p0.lerp(q0, f), p1.lerp(q1, f)
        c, d = p1.lerp(q1, g), p0.lerp(q0, g)
        for a0, b0, c0, d0 in _round_notches((a, b, c, d), notches):
            left = [a0 - n * 0.002, d0 - n * 0.002, d0 + n * 0.002, a0 + n * lip]
            right = [b0 - n * 0.002, c0 - n * 0.002, c0 + n * 0.002, b0 + n * lip]
            hp.solid(body, [[tuple(v) for v in left], [tuple(v) for v in right]], colour)
        f = g


def _round_notches(course, notches):
    """The pieces of a course (its corners a, b along the lower edge, c, d along the upper) left beside the valleys of the cross gables:
    notches [(middle x, half its width at the eave, the eave's y, the y the valleys meet at)], in order, on a slope that rises along +y."""
    pieces = [course]
    for x, half, front, back in notches:
        a, b, c, d = pieces.pop()
        low, high = (half * max(0.0, min(1.0, (back - p.y) / (back - front))) for p in (a, d))
        if low <= 0.0:
            pieces.append((a, b, c, d))
            continue
        left = (a, Vector((x - low, a.y, a.z)), Vector((x - high, d.y, d.z)), d)
        right = (Vector((x + low, b.y, b.z)), b, c, Vector((x + high, c.y, c.z)))
        pieces += [left, right]
    return pieces


def bar(body, a, b, colour, size=0.06):
    """A square bar from a to b: the cap over a ridge or a hip."""
    a, b = Vector(a), Vector(b)
    way = (b - a).normalized()
    u = way.cross(Vector((0.0, 0.0, 1.0))).normalized()
    v = u.cross(way)
    h = size / 2
    hp.solid(body, [[tuple(p + u * i * h + v * j * h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p in (a, b)], colour)


def frieze(body, width, depth, z, colour, crosses=()):
    """A trim board round the top of the walls under a level eave; on the front it stops at the cross gables."""
    a, far_x, far_y = -OUT - 0.04, width + OUT + 0.04, depth + OUT + 0.04
    stops = [a, *(x for at, wide, _ in sorted(crosses) for x in (at - wide, at + wide)), far_x]
    for x, y in (*(((stops[i], stops[i + 1]), (a, -OUT)) for i in range(0, len(stops), 2)), ((a, far_x), (depth + OUT, far_y)),
                 ((a, -OUT), (-OUT, depth + OUT)), ((width + OUT, far_x), (-OUT, depth + OUT))):
        body.box(x, y, (z - FRIEZE - UNDER, z), colour)


def _hip_points(x0, x1, y0, y1, half, high):
    """The two ends of the ridge of a hipped roof over a rectangle, and whether it runs along x."""
    long_x = x1 - x0 >= y1 - y0
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    if long_x:
        return [(x0 + half, my, high), (x1 - half, my, high)], True
    return [(mx, y0 + half, high), (mx, y1 - half, high)], False


def _hip_eave(body, corners, crosses, levels, colour):
    """The soffit and the fascia of a hipped roof, broken on the front where the cross gables stand: corners = (the bottom ones, the top
    ones), levels = (the soffit's height, the fascia's top, the front edge's y). Returns the vertices where the front fascia stops."""
    (bottom, top), (low, eave, front) = corners, levels
    breaks = [x for at, wide, _ in crosses for x in (at - wide, at + wide)]                  # where the front eave stops and starts
    low_front = [body._verts([(x, front, low)]) for x in breaks]
    top_front = [body._verts([(x, front, eave)]) for x in breaks]
    soffit = [bottom[0]]
    for i, x in enumerate(breaks):
        wall = body._verts([(x, -OUT, low)])
        soffit += [wall, low_front[i]] if i % 2 else [low_front[i], wall]
    body._face((soffit + bottom[1:])[::-1], colour)
    lows, tops = [bottom[0], *low_front, bottom[1]], [top[0], *top_front, top[1]]
    for i in range(0, len(lows), 2):                                                        # the front fascia between the gables
        body._face((lows[i], lows[i + 1], tops[i + 1], tops[i]), colour)
    for k in range(1, 4):
        m = (k + 1) % 4
        body._face((bottom[k], bottom[m], top[m], top[k]), colour)
    return top_front


def _hip_valleys(body, crosses, top_front, slope_of):
    """(the vertices the front slope runs through round its cross gables, the notches its courses stop at): slope_of = (the eave's height,
    the front edge's y, the main roof's rise to run)."""
    eave, front, slope = slope_of
    valleys, notches = [], []
    for i, (x, wide, pitch) in enumerate(crosses):
        back = front + pitch * wide / slope
        peak = body._verts([(x, back, eave + pitch * wide)])
        valleys += [top_front[2 * i], peak, top_front[2 * i + 1]]
        notches.append((x, wide, front, back))
    return valleys, notches


def _hip_faces(body, faces, gables, colour):
    """The four slopes and their courses; gables = (valleys, notches) of the front one."""
    valleys, notches = gables
    for number, face in enumerate(faces):
        idx = list(dict.fromkeys(face))
        front = number == 0
        body._face([idx[0], *valleys, *idx[1:]] if front else idx, colour)
        p = [body.verts[i] for i in idx]
        courses_on(body, (p[0], p[1]), (p[2], p[2]) if len(p) == 3 else (p[3], p[2]), colour, notches=notches if front else ())


def hip(body, width, depth, z, spec, colours):
    """A hipped roof over the whole house, a pyramid where it is square. spec: {K_SLOPE, "over", "crosses": see cross_gable}. Where a cross
    gable stands on the front wall, the eave stops at it and the front slope is open up to the valleys."""
    over, slope = spec["over"], spec[K_SLOPE]
    x0, x1, y0, y1 = -OUT - over, width + OUT + over, -OUT - over, depth + OUT + over
    half = min(x1 - x0, y1 - y0) / 2
    low, eave = z - UNDER, z - UNDER + FASCIA
    ends, long_x = _hip_points(x0, x1, y0, y1, half, eave + slope * half)
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    bottom = [body._verts([(x, y, low)]) for x, y in corners]
    top = [body._verts([(x, y, eave)]) for x, y in corners]
    r0 = body._verts([ends[0]])
    point = (Vector(ends[0]) - Vector(ends[1])).length < 1e-3
    r1 = r0 if point else body._verts([ends[1]])
    crosses = sorted(spec.get("crosses", []))
    top_front = _hip_eave(body, (bottom, top), crosses, (low, eave, y0), colours[K_TRIM])
    e0, e1, e2, e3 = top
    if long_x:
        faces = [(e0, e1, r1, r0), (e1, e2, r1), (e2, e3, r0, r1), (e3, e0, r0)]
    else:
        faces = [(e0, e1, r0), (e1, e2, r1, r0), (e2, e3, r1), (e3, e0, r0, r1)]
    valleys, notches = _hip_valleys(body, crosses, top_front, (eave, y0, slope))
    roof = colours[K_ROOF]
    _hip_faces(body, faces, (valleys, notches), roof)
    lift = Vector((0.0, 0.0, 0.01))
    near = (ends[0], ends[1], ends[1], ends[0]) if long_x else (ends[0], ends[0], ends[1], ends[1])
    for (x, y), end in zip(corners, near):
        bar(body, Vector((x, y, eave)) + lift, Vector(end) + lift, roof)
    if not point:
        bar(body, Vector(ends[0]) + lift, Vector(ends[1]) + lift, roof, 0.09)


def gable_shape(width, depth, floor, spec):
    """The Roof whose underside meets the tops of the outer walls. spec["ridge"]: "x" or "y"; for "y" the shape is in swapped axes."""
    slope = spec[K_SLOPE]
    shape = {"eave": 2 * OUT * slope, K_SLOPE: slope, "flat": 2.4, "thick": 0.2, "over": spec["over"], "low": 0.0}
    if spec["ridge"] == "y":
        width, depth = depth, width
    return hr.Roof(shape, floor, width, depth)


def swapped(soup, part):
    """Add `part` to `soup` with x and y changed over."""
    first = len(soup.verts)
    soup.verts.extend((y, x, z) for x, y, z in part.verts)
    soup.faces.extend(tuple(first + v for v in face[::-1]) for face in part.faces)
    soup.colours.extend(part.colours)


def _extend(soup, part):
    first = len(soup.verts)
    soup.verts.extend(part.verts)
    soup.faces.extend(tuple(first + v for v in face) for face in part.faces)
    soup.colours.extend(part.colours)


def gable(body, roof, ridge, colours, inside):
    """Two slopes, edge boards, shingle courses and the two gable walls with the boards under their slopes. ridge: "x" or "y"."""
    part = bp.Solids()
    paint = dict(colours, inside=inside)
    hr.slopes(part, roof, [], paint)
    hr.edge_boards(part, roof, paint)
    front = bp.Solids()
    hr.courses(front, roof, [], None, paint)
    _extend(part, front)
    hp.mirrored(part, front, roof.depth)
    for x, way in (((-OUT, OUT), 1), ((roof.width - OUT, roof.width + OUT), -1)):
        hr.gable_top(part, roof, x, 0.0, paint, way)
        hr.gable_frieze(part, roof, x[0] if way > 0 else x[1], paint, -way)
    top = roof.over_top(roof.ridge) + 0.015
    edge = -OUT - roof.over
    bar(part, (edge, roof.ridge, top), (roof.width - edge, roof.ridge, top), colours[K_ROOF], 0.09)
    (swapped if ridge == "y" else _extend)(body, part)


def brackets(body, face, places, colour, size=(0.38, 0.44, 0.045)):
    """Braces under an eave. face: a Local with a along the wall and b outwards; places [(a, the height they reach up to)];
    size: (how far out, how far down, half the thickness)."""
    reach, drop, half = size
    for a, top in places:
        section = [(-0.002, top), (reach, top), (reach, top - 0.1), (0.1, top - drop), (-0.002, top - drop)]
        hp.solid(body, [[face.at(a + side, b, z) for b, z in section] for side in (-half, half)], colour)


def dormer(body, roof, d, colours, window_depth):
    """A gabled dormer on the front slope of a hipped roof: its own hollow front and cheeks, so that its window is see-through.
    roof: the Roof whose top is the hip's front slope; d: the Dormer on it."""
    wall, trim = colours[K_WALL], colours[K_TRIM]
    low = roof.over_top(d.face) - 0.06
    end = roof.y_of(d.plate - roof.thick)
    for side in (-1, 1):
        xs = tuple(sorted((d.x + side * d.inner, d.x + side * d.half)))
        hp.prism_x(body, [(d.face, low), (end + 0.04, d.plate - 0.02), (end + 0.04, d.plate), (d.face, d.plate)], xs, wall)
    ys = (d.face, d.face + d.wall)
    a, b = d.x - d.glass, d.x + d.glass
    for x0, x1, z0, z1 in ((d.x - d.inner, a, low, d.plate), (b, d.x + d.inner, low, d.plate), (a, b, low, d.sill), (a, b, d.head, d.plate)):
        hp.prism_y(body, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], ys, wall)
    hp.prism_y(body, [(d.x - d.half, d.plate), (d.x + d.half, d.plate), (d.x, d.ridge)], ys, wall)
    paint = dict(colours, inside=wall)
    hr.dormer_roof(body, d, paint)
    hr.dormer_courses(body, d, paint)
    width, height = 2 * d.glass, d.head - d.sill
    loc = bp.Local((d.x - d.glass, d.face), (1, 0), (0, -1), d.sill)
    hp.sash_window(body, loc, (width, height), window_depth, colours)
    hp.window_trim(body, loc, (width, height), colours)
    for side in (-1, 1):
        edge = d.x + side * d.half
        body.box(tuple(sorted((edge - side * 0.09, edge + side * 0.035))), (d.face - 0.035, d.face), (low, d.plate), trim)


def cross_gable(body, z, spec, cross, colours):
    """A gable standing on the front wall of a hipped roof (hip leaves the eave and the slope open for it): the wall carried up under it, its
    two slopes with the same overhang and eave board as the main roof, running back into it in two valleys. cross = (middle x, half the width of
    what it takes out of the eave, rise to run of its slopes); spec is the hipped roof's."""
    x, wide, pitch = cross
    front, low = -OUT - spec["over"], z - UNDER
    eave = low + FASCIA
    back = front + pitch * wide / spec[K_SLOPE]                      # where the ridge meets the main slope
    ridge = eave + pitch * wide
    inner = wide - (z - low) / pitch                                 # the wall starts over the ceiling slab, under the slopes
    hp.prism_y(body, [(x - inner, z), (x + inner, z), (x, low + pitch * wide)], (-OUT, OUT), colours[K_WALL])
    slab = [(x - wide, low), (x, low + pitch * wide), (x + wide, low), (x + wide, eave), (x, ridge), (x - wide, eave)]
    hp.prism_y(body, slab, (front, back), lambda normal: colours[K_ROOF] if normal[2] > 0.3 else colours[K_TRIM])
    for side in (-1, 1):
        _cross_courses(body, (x, side * wide), (front, back), (eave, ridge), colours[K_ROOF])
    bar(body, (x, front + 0.01, ridge + 0.01), (x, back, ridge + 0.01), colours[K_ROOF], 0.09)


def _cross_courses(body, across, along, heights, colour):
    """Shingle courses on one slope of a cross gable, level and ending on the valley: across = (the ridge's x, from it to the eave),
    along = (the front edge's y, the y where the ridge ends), heights = (the eave's, the ridge's)."""
    (x, reach), (front, back), (low, high) = across, along, heights
    reach -= 0.002 if reach > 0 else -0.002                       # not in the plane of the slab's end
    step = hr.COURSE / ((reach * reach + (high - low) ** 2) ** 0.5)
    start = front + 0.015
    f = 0.0
    while f < 1.0 - 0.02:
        g = min(1.0, f + step)
        lower, upper = ((x + reach * (1.0 - u), max(front + (back - front) * u, start + 0.005), low + (high - low) * u) for u in (f, g))
        near = [(lower[0], start, lower[2] - 0.002), (upper[0], start, upper[2] - 0.002), (upper[0], start, upper[2] + 0.002),
                (lower[0], start, lower[2] + hr.LIP)]
        ends = (lower[1], upper[1], upper[1], lower[1])
        hp.solid(body, [near, [(px, y, pz) for (px, _, pz), y in zip(near, ends)]], colour)
        f = g


def parapet(body, width, depth, z, spec, colours):
    """A flat roof behind a parapet: party walls at the sides (nothing stands out past them), and a heavy cornice on brackets to the street."""
    wall, trim = colours[K_WALL], colours[K_TRIM]
    x0, x1 = -OUT, width + OUT
    a0, a1 = x0 + INSET, x1 - INSET                     # trim ends a little inside the party walls, not in their plane
    front, back, sides = spec["front"], spec["back"], spec["sides"]
    body.box((x0, x1), (-OUT, OUT), (z, z + front), wall)
    body.box((x0, x1), (depth - OUT, depth + OUT), (z, z + back), wall)
    for x in ((x0, x0 + 2 * OUT), (x1 - 2 * OUT, x1)):
        body.box(x, (OUT, depth - OUT), (z, z + sides), wall)
        body.box(x, (OUT, depth - OUT), (z + sides, z + sides + 0.06), trim)
    body.box((a0, a1), (depth - OUT - 0.04, depth + OUT + 0.04), (z + back, z + back + 0.07), trim)
    for reach, low, high in ((0.06, -0.05, 0.12), (0.10, front - 0.30, front - 0.18), (0.26, front - 0.18, front - 0.04),
                             (0.36, front - 0.04, front + 0.09)):
        body.box((a0, a1), (-OUT - reach, -OUT + 0.02), (z + low, z + high), trim)
    body.box((a0, a1), (-OUT + 0.02, OUT + 0.02), (z + front, z + front + 0.09), trim)
    count = int((x1 - x0) / 0.5)
    step = (x1 - x0 - 0.3) / count
    for k in range(count + 1):
        x = x0 + 0.15 + step * k
        section = [(-OUT + 0.002, z + front - 0.18), (-OUT - 0.24, z + front - 0.18), (-OUT - 0.24, z + front - 0.25),
                   (-OUT - 0.08, z + front - 0.52), (-OUT + 0.002, z + front - 0.52)]
        hp.prism_x(body, section, (x - 0.06, x + 0.06), trim)
