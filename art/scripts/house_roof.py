"""A gable roof with rooms under it: two slopes over low walls, a flat ceiling, pale edge boards, gable walls and dormers.

Everything is in plan coordinates. The ridge runs along x in the middle of the depth; heights are over `floor`, the floor of the storey under the
roof. A Roof holds the shape; the functions add its solids to a Solids.
"""

import house_parts as hp

K_CEILING, K_TRIM, K_ROOF, K_WALL, K_INSIDE = "ceiling", "trim", "roof", "wall", "inside"
EDGE = 0.04                  # an edge board's thickness
BOARD_W = 0.025              # half the width of the eave's board
COURSE = 0.45                # from one shingle course to the next, along the slope
LIP = 0.018                  # how far a course's lower edge stands off the slope: less than the edge boards do
HALF_OUT = 0.1               # half of the outside wall


class Roof:
    """spec: {"eave": the ceiling's height over the floor at the inner face of the front wall, "slope": rise to run, "flat": the flat ceiling's
    height, "thick": the slab's, "over": the overhang, "low": the height the storey's walls are cut at}."""

    def __init__(self, spec, floor, width, depth):
        self.spec, self.floor, self.width, self.depth = spec, floor, width, depth
        self.slope, self.thick, self.over = spec["slope"], spec["thick"], spec["over"]
        self.eave_y = -HALF_OUT - self.over
        self.ridge = depth / 2

    def under(self, y):
        """The height of the slab's underside at y."""
        return self.floor + self.spec["eave"] + self.slope * (min(y, self.depth - y) - HALF_OUT)

    def over_top(self, y):
        return self.under(y) + self.thick

    def y_of(self, z):
        """Where the front slope's underside is at height z (mirror it for the back)."""
        return HALF_OUT + (z - self.floor - self.spec["eave"]) / self.slope

    def profile(self, y0, y1, cap):
        """[(y, z)] along the top of a wall from y0 to y1: under the slopes, cut flat at `cap` over the floor."""
        top = self.floor + cap
        ys = {y0, y1, self.ridge, self.y_of(top), self.depth - self.y_of(top)}
        return [(y, min(self.under(y), top)) for y in sorted(ys) if y0 - 1e-9 <= y <= y1 + 1e-9]


def _faces(colours, inside, ends):
    """The paint of a slab's prism: the roof on top, `inside` below, the colour `ends` on the upright faces."""
    def paint(normal):
        if normal[2] > 0.3:
            return colours[K_ROOF]
        return inside if normal[2] < -0.3 else ends
    return paint


def _slab(body, roof, ys, xs, paint):
    """The slab of one slope between the heights of ys = (y from, y to), over xs = (x0, x1)."""
    a, b = ys
    outline = [(a, roof.under(a)), (b, roof.under(b)), (b, roof.over_top(b)), (a, roof.over_top(a))]
    hp.prism_x(body, outline, xs, paint)


def _mirror(roof, y, back):
    return roof.depth - y if back else y


def slopes(body, roof, holes, colours):
    """Both slopes, open over `holes` [(x0, x1, y0, y1, back)]: y from the eave of the slope the hole is in. Holes may overlap."""
    outer = -HALF_OUT - roof.over
    x_end = roof.width - outer
    cuts = sorted({outer, -HALF_OUT, roof.width + HALF_OUT, x_end, *[x for h in holes for x in h[:2]]})
    for back in (False, True):
        for span in zip(cuts, cuts[1:]):
            _slope_strip(body, roof, holes, colours, (span, back))


def _slope_strip(body, roof, holes, colours, strip):
    """One slope between two cuts: strip = ((x0, x1), on the back)."""
    (x0, x1), back = strip
    middle = (x0 + x1) / 2
    here = [h for h in holes if h[4] == back and h[0] < middle < h[1]]
    gap = (min(h[2] for h in here), max(h[3] for h in here)) if here else None
    inside = -HALF_OUT < middle < roof.width + HALF_OUT
    stops = [roof.eave_y, -HALF_OUT, roof.ridge]
    if gap:
        stops[2:2] = [gap[0], gap[1]]
    for a, b in zip(stops, stops[1:]):
        if gap and abs(a - gap[0]) < 1e-9:
            continue
        colour = colours[K_CEILING] if inside and a >= -HALF_OUT else colours[K_TRIM]
        _slab(body, roof, (_mirror(roof, a, back), _mirror(roof, b, back)), (x0, x1),
              _faces(colours, colour, colours[K_INSIDE]))              # an end shows only as the side of a dormer's bay


def flat_ceiling(body, roof, span, colours):
    """The level ceiling between the slopes over x = span."""
    z = roof.floor + roof.spec["flat"]
    y = roof.y_of(z)
    lap = 0.1
    hp.prism_x(body, [(y, z), (roof.depth - y, z), (roof.depth - y - lap / roof.slope, z + lap), (y + lap / roof.slope, z + lap)], span,
               colours[K_CEILING])


def edge_boards(body, roof, colours):
    """Pale boards on the rakes of both gables and along both eaves."""
    trim = colours[K_TRIM]
    x0, x1 = -HALF_OUT - roof.over, roof.width + HALF_OUT + roof.over
    for back in (False, True):
        ya, yb = _mirror(roof, roof.eave_y, back), roof.ridge
        for x in (x0, x1):
            outline = [(ya, roof.under(ya) - EDGE), (yb, roof.under(yb) - EDGE), (yb, roof.over_top(yb) + 0.02), (ya, roof.over_top(ya) + 0.02)]
            hp.prism_x(body, outline, (x - 0.02, x + 0.02), trim)
        z = (roof.under(ya) - EDGE, roof.over_top(ya) + 0.02)
        body.box((x0 + 0.02, x1 - 0.02), (ya - BOARD_W, ya + BOARD_W), z, trim)
        out = _mirror(roof, roof.eave_y - BOARD_W, back)
        for x in (x0, x1):                                      # the corner, from the end of the rake's board to the face of the eave's
            body.box((x - 0.02, x + 0.02), tuple(sorted((out, ya))), z, trim)


# ===== Gable walls ======================================================================================================
def gable_top(body, roof, x, cap, colours, inward):
    """The gable end's wall over `cap` up to the slopes, x = (x0, x1); inward is the direction into the house."""
    z = roof.floor + cap
    y = roof.y_of(z)
    outline = [(y, z), (roof.depth - y, z), (roof.ridge, roof.under(roof.ridge))]
    hp.prism_x(body, outline, x, lambda normal: colours[K_INSIDE] if normal[0] * inward > 0.5 else colours[K_WALL])


def gable_frieze(body, roof, x, colours, outward):
    """A trim board under the slopes on a gable's outer face at x."""
    face = sorted((x - outward * 0.002, x + outward * 0.04))
    a, b = -HALF_OUT, roof.depth + HALF_OUT
    for y0, y1 in ((a, roof.ridge), (roof.ridge, b)):
        outline = [(y0, roof.under(y0) - 0.14), (y1, roof.under(y1) - 0.14), (y1, roof.under(y1)), (y0, roof.under(y0))]
        hp.prism_x(body, outline, face, colours[K_TRIM])


# ===== Dormers ==========================================================================================================
class Dormer:
    """A gable roofed dormer around x: its front wall at `face` in from the eave side, `outer` wide, walls `wall` thick, `plate` high. It is built
    on the front slope; one on the back (`back`) is that mirrored."""

    def __init__(self, roof, x, spec, back=False):
        self.roof, self.x, self.back = roof, x, back
        self.face, self.wall = spec["face"], spec[K_WALL]
        self.half, self.inner = spec["outer"] / 2, spec["outer"] / 2 - spec[K_WALL]
        self.plate = roof.floor + spec["plate"]
        self.sill, self.head = roof.floor + spec["sill"], roof.floor + spec["head"]
        self.glass = spec["glass"] / 2
        self.pitch, self.over, self.slab = spec["pitch"], spec["over"], spec["slab"]
        self.ridge = self.plate + self.pitch * self.half

    def cheek_end(self):
        """Where the main slope comes over the dormer's roof at its sides: the cheeks end here."""
        return self.roof.y_of(self.plate + self.slab - self.roof.thick)

    def holes(self):
        """The (x0, x1, y0, y1, back) gaps the main slope leaves: the dormer's width up to the cheeks' end, the bay inside up to its ceiling."""
        end = self.cheek_end()
        return [(self.x - self.half, self.x + self.half, self.face, end, self.back),
                (self.x - self.inner, self.x + self.inner, end, self.roof.y_of(self.plate - 0.05), self.back)]

    def valley(self, y):
        """How far from the middle the dormer's roof still stands over the main slope at y."""
        return self.half - (self.roof.over_top(y) - self.slab - self.plate) / self.pitch


def dormer_base(body, dormer, knee, colours):
    """What stands of a dormer below its sill: the front wall and the sides of its bay, back to the knee wall's far face at y = knee."""
    d, z = dormer, (dormer.roof.floor, dormer.sill - 0.05)
    out, ins = colours[K_WALL], colours[K_INSIDE]
    hp.prism_y(body, [(d.x - d.inner, z[0]), (d.x + d.inner, z[0]), (d.x + d.inner, z[1]), (d.x - d.inner, z[1])], (d.face, d.face + d.wall),
               lambda normal: ins if normal[1] > 0.5 else out)
    for side in (-1, 1):
        xs = sorted((d.x + side * d.inner, d.x + side * d.half))
        body.box(tuple(xs), (d.face, knee), z, lambda normal, centre, side=side: out if normal[0] * side > 0.5 or normal[1] < -0.5 else ins)


def _cheek_paint(colours, normal, side):
    """Outside to the roof and the front; underneath it is part of the sloping ceiling."""
    if normal[0] * side > 0.5 or normal[1] < -0.5:
        return colours[K_WALL]
    return colours[K_CEILING] if normal[2] < -0.3 else colours[K_INSIDE]


def dormer_walls(body, dormer, knee, colours):
    """The dormer over its base: cheeks along the slope, the front wall round its window, the little gable and the ceiling."""
    d, roof = dormer, dormer.roof
    out, ins, low = colours[K_WALL], colours[K_INSIDE], d.sill - 0.05
    end = d.cheek_end()
    cheek = [(d.face, low), (knee, low), (knee, roof.under(knee)), (end, roof.under(end)), (end, d.plate), (d.face, d.plate)]
    for side in (-1, 1):
        xs = tuple(sorted((d.x + side * d.inner, d.x + side * d.half)))
        hp.prism_x(body, cheek, xs, lambda normal, side=side: _cheek_paint(colours, normal, side))

    def front(normal):
        return ins if normal[1] > 0.5 else out

    ys = (d.face, d.face + d.wall)
    a, b = d.x - d.glass, d.x + d.glass
    for x0, x1, z0, z1 in ((d.x - d.inner, a, low, d.plate), (b, d.x + d.inner, low, d.plate), (a, b, low, d.sill), (a, b, d.head, d.plate)):
        hp.prism_y(body, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], ys, front)
    hp.prism_y(body, [(d.x - d.half, d.plate), (d.x + d.half, d.plate), (d.x, d.ridge)], ys, front)
    under = d.plate - 0.05                                      # the ceiling ends flush with the slope it meets
    outline = [(d.face + d.wall, under), (roof.y_of(under), under), (roof.y_of(under), d.plate), (d.face + d.wall, d.plate)]
    hp.prism_x(body, outline, (d.x - d.inner - 0.002, d.x + d.inner + 0.002), colours[K_CEILING])


def _dormer_slab(body, dormer, side, colours):
    """One slope of a dormer's roof, from its front overhang back into the main slope."""
    d, roof = dormer, dormer.roof
    eave = d.x + side * (d.half + d.over)
    front = d.face - d.over
    rings = []
    for x in (eave, d.x):
        z = d.plate + d.pitch * (d.half - abs(x - d.x))
        low = (x, roof.y_of(z - roof.thick + 0.01), z)                  # both ends 1 cm under the main slope: the valley
        high = (x, roof.y_of(z + d.slab - roof.thick + 0.01), z + d.slab)
        rings.append([(x, front, z), low, high, (x, front, z + d.slab)])
    paint = _faces(colours, colours[K_TRIM], colours[K_TRIM])
    hp.solid(body, rings, paint)


def dormer_roof(body, dormer, colours):
    """The two slopes of a dormer's roof with pale boards on their front edges."""
    d = dormer
    for side in (-1, 1):
        _dormer_slab(body, d, side, colours)
        eave = d.x + side * (d.half + d.over)
        z = d.plate - d.pitch * d.over
        outline = [(eave, z - 0.03), (d.x, d.ridge - 0.03), (d.x, d.ridge + d.slab + 0.02), (eave, z + d.slab + 0.02)]
        hp.prism_y(body, outline, (d.face - d.over - 0.03, d.face - d.over + 0.012), colours[K_TRIM])


# ===== Shingle courses ==================================================================================================
def _course_ring(roof, x, p, q, lips):
    """The cross section of a course at one end: x = (x at y = p, x at y = q), lips = how far it stands off the slope at p and q."""
    return [(x[0], p, roof.over_top(p) - 0.002), (x[1], q, roof.over_top(q) - 0.002),
            (x[1], q, roof.over_top(q) + lips[1]), (x[0], p, roof.over_top(p) + lips[0])]


def _kept_out(dormers, chimney, y):
    """[(x0, x1)] the front slope does not show at y, in order: inside a dormer's valley, and where the chimney stands."""
    out = [(d.x - cut, d.x + cut) for d in dormers if y >= d.face for cut in (max(0.0, min(d.half, d.valley(y))),)]
    if chimney and y >= chimney[2]:
        out.append((chimney[0] + 0.002, chimney[1] - 0.002))
    return sorted(out)


def _breaks(roof, dormers, chimney):
    """The heights up the slope at which what is kept out changes its shape."""
    out = [chimney[2]] if chimney else []
    for d in dormers:
        level = d.plate + d.slab - roof.thick
        out += [d.face, roof.y_of(level), roof.y_of(level + d.half * d.pitch)]
    return out


def courses(body, roof, dormers, chimney, colours):
    """The shingle courses of the front slope (mirror them for the back), round its dormers and the chimney = (x0, x1, y from) or None."""
    x0, x1 = -HALF_OUT - roof.over + 0.02, roof.width + HALF_OUT + roof.over - 0.02
    step = COURSE / (1 + roof.slope ** 2) ** 0.5
    breaks, a = _breaks(roof, dormers, chimney), roof.eave_y + BOARD_W
    while a < roof.ridge - 0.05:
        b = min(a + step, roof.ridge)
        marks = sorted({a, b, *[y for y in breaks if a + 1e-4 < y < b - 1e-4]})
        for p, q in zip(marks, marks[1:]):
            _course_piece(body, roof, (dormers, chimney), (x0, x1), ((p, q), (a, b)), colours[K_ROOF])
        a = b


def _course_piece(body, roof, round_, span, rows, colour):
    """The part of one course between two breaks: round_ = (dormers, chimney), rows = ((p, q), the course's (a, b))."""
    (p, q), (a, b) = rows
    x0, x1 = span
    lips = [LIP * (b - y) / (b - a) + 0.002 for y in (p, q)]
    low, high = _kept_out(*round_, p + 1e-6), _kept_out(*round_, q - 1e-6)
    starts = zip([x0] + [e for _, e in low], [x0] + [e for _, e in high])
    stops = zip([s for s, _ in low] + [x1], [s for s, _ in high] + [x1])
    for left, right in zip(starts, stops):
        if right[0] - left[0] > 0.02 or right[1] - left[1] > 0.02:
            hp.solid(body, [_course_ring(roof, left, p, q, lips), _course_ring(roof, right, p, q, lips)], colour)


def dormer_courses(body, dormer, colours):
    """The shingle courses of a dormer's two slopes, from behind its front board to the valley."""
    d, roof = dormer, dormer.roof
    front, step = d.face - d.over + 0.012, COURSE / (1 + d.pitch ** 2) ** 0.5
    for side in (-1, 1):
        s = d.half + d.over - 0.002                  # not in the plane of the slab's end
        while s > 0.05:
            t = max(0.0, s - step)
            ends = [(d.x + side * u, d.plate + d.pitch * (d.half - u) + d.slab, lift) for u, lift in ((s, LIP), (t, 0.002))]
            ring = [(ends[0][0], ends[0][1] - 0.002), (ends[1][0], ends[1][1] - 0.002), (ends[1][0], ends[1][1] + ends[1][2]),
                    (ends[0][0], ends[0][1] + ends[0][2])]
            hp.solid(body, [[(x, front, z) for x, z in ring], [(x, roof.y_of(z - roof.thick), z) for x, z in ring]], colours[K_ROOF])
            s = t
