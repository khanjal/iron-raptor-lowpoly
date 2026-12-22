"""The furniture of the ships: what is fixed inside a hull and what stands alone in the catalog (ship_props.py) is drawn by the same functions, so they match.

Every function draws at (x, y, z), z being the floor it stands on, facing -Y until turned by `yaw`.

A pilot station fits a seated person of GP_Farmer_01's size in the Sit clip (head 1.56 m, elbows 0.8 m apart, feet 0.56 m ahead of the hips). Its slot
`Seat_<name>` is the middle of the cushion's top: a sitter's origin is SEAT_HEIGHT below it and SEAT_BACK behind it, facing the station's way.
"""

from mathutils import Vector

from ship_kit import (barrel_z, ACID, AMBER, BLUE, CLEAR, CYAN, DARK, GREY, METAL, RUST, SCREEN, WOOD, YELLOW, At, chain, polar, put, ring, turned_solid, circle, dome)

SEATS = "leather_brown"                                   # every chair and bench, so seats are one paint part
SEAT_HEIGHT = 0.48
SEAT_BACK = 0.04


def seat(p, where, frame=METAL, yaw=180.0):
    """A pilot's chair: pedestal, cushion, leaning-height back."""
    a = At(p, *where, yaw=yaw)
    a.box(frame, (0, 0.07, 0.23), (0.22, 0.22, 0.46))
    a.box(SEATS, (0, 0.04, SEAT_HEIGHT - 0.03), (0.52, 0.42, 0.06))
    a.box(SEATS, (0, 0.28, 0.87), (0.5, 0.1, 0.8))
    a.box(frame, (0, 0.29, 1.31), (0.3, 0.1, 0.08))


def controls(p, where, frame=METAL, glow=CYAN, yaw=180.0):
    """What a seated pilot reaches: a screen on a post ahead of the knees, two side sticks under the hands, two pedals ahead of the toes."""
    a = At(p, *where, yaw=yaw)
    a.box(frame, (0, -0.76, 0.38), (0.34, 0.08, 0.76))
    a.box(DARK, (0, -0.76, 0.86), (0.86, 0.12, 0.2))
    a.inlay(DARK, glow, (0, -0.7, 0.88), (0.6, 0.002, 0.08))                            # the print is colour in the screen
    for sx in (-1, 1):
        a.box(frame, (sx * 0.5, -0.24, 0.32), (0.1, 0.12, 0.64))
        a.rod(frame, (sx * 0.5, -0.27, 0.6), (sx * 0.36, -0.27, 0.6), 0.05)
        a.cyl(AMBER, (sx * 0.36, -0.27, 0.66), 0.04, 0.11, n=6)
        a.box(frame, (sx * 0.11, -0.66, 0.06), (0.11, 0.08, 0.12))


def clip_half(poly, a, b, keep):
    """The part of a convex (u, v) polygon on one side of the line a-b: left of it for keep 1, right for -1."""
    def side(q):
        return keep * ((b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0]))
    out = []
    for k, q in enumerate(poly):
        r = poly[k - 1]
        sq, sr = side(q), side(r)
        if (sq > 0) != (sr > 0) and abs(sq - sr) > 1e-12:
            t = sr / (sr - sq)
            out.append((r[0] + (q[0] - r[0]) * t, r[1] + (q[1] - r[1]) * t))
        if sq > 0:
            out.append(q)
    return out


def area(poly):
    return sum(poly[k - 1][0] * q[1] - q[0] * poly[k - 1][1] for k, q in enumerate(poly)) / 2


def screen_slab(p, at, rect, colour, base, marks):
    """A screen as one slab whose front face IS the picture: cut into the marks' shapes, nothing lies on it. rect = (u0, u1, v0, v1); at(u, v, back)
    is that point on the front face or the back one; marks = [(colour, convex (u, v) corners anticlockwise)], the later ones on top."""
    u0, u1, v0, v1 = rect
    corners = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    front, back = [at(u, v, False) for u, v in corners], [at(u, v, True) for u, v in corners]
    middle = tuple(sum(q[n] for q in front + back) / 8 for n in range(3))
    out = tuple(sum(a[n] - b[n] for a, b in zip(front, back)) for n in range(3))
    p.poly(colour, back, away_from=middle)
    for k in range(4):
        p.poly(colour, [front[k - 1], front[k], back[k], back[k - 1]], away_from=middle)
    for paint, poly in split_shapes(corners, base, marks):
        p.poly(paint, [at(u, v, False) for u, v in poly], facing=out)


def solid_piece(poly):
    """A polygon with some area, not a sliver left by a cut along its edge."""
    return len(poly) > 2 and abs(area(poly)) > 1e-8


def cut_piece(old, poly, paint, shape):
    """One (u, v) piece cut by one mark (anticlockwise): what lies outside keeps the colour `old`, what lies inside takes `paint`."""
    kept, inside = [], poly
    for k, b in enumerate(shape):
        outside = clip_half(inside, shape[k - 1], b, -1)
        if solid_piece(outside):
            kept.append((old, outside))
        inside = clip_half(inside, shape[k - 1], b, 1)
        if len(inside) < 3:
            break
    if solid_piece(inside):
        kept.append((paint, inside))
    return kept


def split_shapes(corners, base, marks):
    """A convex (u, v) polygon cut by the marks: [(colour, convex polygon)] that cover it once."""
    pieces = [(base, corners)]
    for paint, shape in marks:
        if area(shape) < 0:
            shape = shape[::-1]
        pieces = [new for old, poly in pieces for new in cut_piece(old, poly, paint, shape)]
    return pieces


def oblong(u0, u1, v0, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def stroke(a, b, width):
    """The corners of a line from a to b on a screen."""
    du, dv = b[0] - a[0], b[1] - a[1]
    k = width / 2 / (du * du + dv * dv) ** 0.5
    return [(a[0] + dv * k, a[1] - du * k), (b[0] + dv * k, b[1] - du * k), (b[0] - dv * k, b[1] + du * k), (a[0] - dv * k, a[1] + du * k)]


def viewscreen(p, where, width=1.3, yaw=0.0, reach=0.98, frame=METAL, broken=False):
    """A large glossy view screen at a seated pilot's eye height, `reach` m ahead of the station at `where`, on two posts: a picture of what lies
    ahead (ground, horizon, stars) under one clear pane, which is what makes it glossy. broken leaves the picture dark and cracked."""
    a = At(p, *where, yaw=yaw)
    half, y, low, high = width / 2, -reach, 1.06, 1.76
    for sx in (-1, 1):
        a.box(frame, (sx * (half - 0.04), y, low / 2), (0.06, 0.06, low))
    for z in (low, high):
        a.box(frame, (0, y + 0.015, z), (width + 0.06, 0.09, 0.05))
    for sx in (-1, 1):
        a.box(frame, (sx * (half + 0.005), y + 0.015, (low + high) / 2), (0.05, 0.09, high - low - 0.05))

    inner = half - 0.015                                                     # the picture and its pane reach into the frame
    if broken:
        marks = [(SCREEN, oblong(-inner, inner, low + 0.04, high - 0.04))]
        for x0, z0, x1, z1 in ((-0.3, 1.2, 0.02, 1.45), (0.02, 1.45, 0.3, 1.68), (0.02, 1.45, -0.18, 1.7)):
            marks.append((GREY, stroke((x0 * width / 1.3, z0), (x1 * width / 1.3, z1), 0.008)))
    else:
        marks = [(SCREEN, oblong(-inner, inner, 1.38, high - 0.04)), (BLUE, oblong(-inner, inner, low + 0.04, 1.34)),
                 (CYAN, oblong(-inner, inner, 1.34, 1.38))]
        for dx, z in ((-0.7, 1.62), (-0.35, 1.5), (0.1, 1.68), (0.45, 1.55), (0.72, 1.66)):
            marks.append((GREY, oblong(dx * inner - 0.012, dx * inner + 0.012, z, z + 0.024)))
    screen_slab(p, lambda u, v, back: a.v((u, y - 0.035 if back else y + 0.015, v)), (-half, half, low, high), DARK, DARK, marks)
    a.p.poly(CLEAR, [a.v((x, y + 0.045, z)) for x, z in oblong(-inner, inner, low + 0.02, high - 0.02)],
             facing=tuple(Vector(a.v((0, 1, 0))) - Vector(a.v((0, 0, 0)))))


def seat_at(a, local_y=SEAT_BACK, height=SEAT_HEIGHT, size=(0.52, 0.42, 0.0)):
    """Remember a sitting spot (the hip point on the cushion) in the frame `a`; number_seats() turns them into slots."""
    spots = getattr(a.p, "seat_spots", [])
    spots.append((tuple(a.v((0, local_y, height))), size, a.yaw))
    a.p.seat_spots = spots


def number_seats(p):
    """Slots Seat_1 (the pilot), Seat_2 ... front to back (the model faces -Y), left (+X) to right. p.seat_spots keeps the facing."""
    p.seat_spots = sorted(getattr(p, "seat_spots", []), key=lambda s: (round(s[0][1], 1), -s[0][0]))
    for k, (where, size, _) in enumerate(p.seat_spots):
        p.slot(f"Seat_{k + 1}", where, size=size)
    return p


def station(p, where, frame=METAL, glow=CYAN, yaw=0.0):
    """A whole pilot station and its sitting spot."""
    seat(p, where, frame, yaw)
    controls(p, where, frame, glow, yaw)
    seat_at(At(p, *where, yaw=yaw))


def mess(p, where, top=GREY, frame=METAL):
    """A small table on one post with a crew chair each side of it, facing each other."""
    x, y, z = where
    p.box(frame, (x, y, z + 0.34), (0.12, 0.12, 0.68))
    p.box(frame, (x, y, z + 0.03), (0.4, 0.4, 0.06))
    p.box(top, (x, y, z + 0.71), (0.6, 0.8, 0.06))
    p.cyl(AMBER, (x, y - 0.18, z + 0.79), 0.06, 0.1, n=6)
    for sx in (-1, 1):
        spot = (x + sx * 1.02, y, z)
        seat(p, spot, frame, yaw=sx * -90.0)
        seat_at(At(p, *spot, yaw=sx * -90.0))


def cabinet(p, where, width, depth, height, colour, inner=DARK, yaw=0.0, door_role="LockerDoor", open_degrees=90.0, shelf=True):
    """A hollow locker or bay with a door that opens: thin walls, a door on a side hinge (part `door_role`, shut in the model) and a
    Cargo spot on its floor (and its shelf)."""
    a = At(p, *where, yaw=yaw)
    half, deep, t = width / 2, depth / 2, 0.04
    a.box(colour, (0, deep - t / 2, height / 2), (width, t, height))
    for sx in (-1, 1):
        a.box(colour, (sx * (half - t / 2), -t / 2, height / 2), (t, depth - t, height))
    for z in (t / 2, height - t / 2):
        a.box(colour, (0, -t / 2, z), (width - 2 * t, depth - t, t))
    inner_w, inner_d, inner_h = width - 2 * t, depth - t, height - 2 * t
    levels = [t, t + inner_h / 2] if shelf else [t]
    if shelf:
        a.box(inner, (0, -t / 2, t + inner_h / 2 - 0.015), (inner_w, depth - t, 0.03))
        inner_h = inner_h / 2 - 0.03
    for z in levels:
        cargo_at(a, (0, -t / 2, z), (inner_w, inner_d, inner_h))
    hinge = a.v((-half, -deep - 0.02, height / 2))        # on the door's own edge: it is notched for the body's barrels
    notches = [(z + s * 0.0758 - 0.025, z + s * 0.0758 + 0.025) for z in (height * 0.22, height * 0.78) for s in (-1, 1)]

    def barrel(z0, z1):
        x, y, _ = a.v((-half, -deep - 0.02, 0.0))
        put(p, barrel_z(x, y, where[2] + z0, where[2] + z1, 0.0195), METAL)

    for low, high in notches:
        barrel(low, high)
        a.box(METAL, (-half - 0.002, -deep + 0.0135, (low + high) / 2), (0.034, 0.033, high - low - 0.002))
    strip = 0.0205
    with p.part(door_role, pivot=tuple(hinge), kind="hinge", axis="z", limit=-open_degrees, rest=0.0):
        a.box(colour, (strip / 2, -deep - 0.02, height / 2), (width - strip, 0.032, height - 0.01))
        cuts = [0.005, *[v for low, high in notches for v in (low - 0.0008, high + 0.0008)], height - 0.005]
        for low, high in zip(cuts[::2], cuts[1::2]):
            a.box(colour, (-half + strip / 2, -deep - 0.02, (low + high) / 2), (strip, 0.032, high - low))
        a.box(METAL, (half - 0.09, -deep - 0.052, height / 2), (0.05, 0.034, 0.22))
        for z in (height * 0.22, height * 0.78):
            barrel(z - 0.05, z + 0.05)


def cargo_at(a, local, size):
    """Remember an empty spot a game can put items on: the middle of its floor, and its free width, depth and height."""
    spots = getattr(a.p, "cargo_spots", [])
    quarter = round(a.yaw / 90.0) % 2
    w, d, h = size
    spots.append((tuple(a.v(local)), (d, w, h) if quarter else (w, d, h)))
    a.p.cargo_spots = spots


def hold(p, centre, size):
    """A clear patch of deck (nothing is built on it): size is the free width (x), depth (y) and height."""
    cargo_at(At(p, *centre), (0, 0, 0), size)


def number_cargo(p):
    for k, (where, size) in enumerate(getattr(p, "cargo_spots", [])):
        p.slot(f"Cargo_{k + 1}", where, size=size)
    return p


def done(p):
    """Name the sitting and storage spots of a finished craft."""
    number_cargo(number_seats(p))
    print("seats", p.name, [round(yaw) for _, _, yaw in p.seat_spots])
    return p


def bunk(p, where, frame=METAL, lower=BLUE, upper=GREY, yaw=0.0, length=1.95, depth=0.85):
    """Two berths on four posts, with pillows and a ladder."""
    a = At(p, *where, yaw=yaw)
    half, deep = length / 2, depth / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            a.box(frame, (sx * (half - 0.04), sy * (deep - 0.04), 0.9), (0.08, 0.08, 1.8))
    for z, cloth in ((0.35, lower), (1.35, upper)):
        a.box(DARK, (0, 0, z), (length - 0.04, depth - 0.04, 0.1))
        a.box(cloth, (0.1, 0, z + 0.1), (length - 0.4, depth - 0.1, 0.1))
        a.box(GREY, (-half + 0.24, 0, z + 0.11), (0.28, depth - 0.2, 0.12))
    for z in (0.6, 0.9, 1.2):
        a.box(frame, (half - 0.25, -deep, z), (0.34, 0.05, 0.05))


def crate(p, where, size, colour, strap=DARK, yaw=0.0):
    """A cargo crate with corner posts and two straps over it."""
    a = At(p, *where, yaw=yaw)
    w, d, h = size
    a.box(colour, (0, 0, h / 2), (w - 0.04, d - 0.04, h - 0.04))
    for sx in (-1, 1):
        for sy in (-1, 1):
            a.box(strap, (sx * (w / 2 - 0.05), sy * (d / 2 - 0.05), h / 2), (0.1, 0.1, h))
        a.box(strap, (sx * w / 4, 0, h / 2), (0.08, d + 0.02, h + 0.02))


def net(p, where, width, height, colour=WOOD, yaw=0.0):
    """A cargo net hung from two hooks: diagonal cords between a top and a bottom rail."""
    a = At(p, *where, yaw=yaw)
    half = width / 2
    for z in (0.0, height):
        a.rod(METAL, (-half, 0, z), (half, 0, z), 0.05)
    cells = 5
    step = width / cells
    for k in range(cells):
        x = -half + k * step
        a.rod(colour, (x, 0, 0), (x + step, 0, height), 0.025)
        a.rod(colour, (x + step, 0.012, 0), (x, 0.012, height), 0.025)


def tube(p, where, height=1.7, radius=0.34, specimen=ACID, base=METAL):
    """A specimen tube: base and cap, a clear pane round it, four bars, something floating inside."""
    x, y, z = where
    p.cyl(base, (x, y, z + 0.14), radius, 0.28, n=8)
    p.cyl(base, (x, y, z + height - 0.08), radius, 0.16, n=8)
    a = At(p, x, y, z)
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        a.box(DARK, (sx * radius * 0.82, sy * radius * 0.82, height / 2), (0.05, 0.05, height - 0.3))
    put(p, turned_solid([(0.0, 0.04), (0.2, radius * 0.45), (0.45, radius * 0.3), (0.7, 0.04)], (x, y, z + height * 0.3), n=6), specimen)
    p.cyl(CYAN, (x, y, z + 0.29), radius * 0.7, 0.02, n=8)
    dome(p, [circle(radius * 0.92, z + 0.29, 8, x, y, 22.5), circle(radius * 0.92, z + height - 0.17, 8, x, y, 22.5)])


def table(p, where, top=GREY, frame=METAL, yaw=0.0):
    """An examination table: a narrow padded top on one column, a scanner hoop over its head end."""
    a = At(p, *where, yaw=yaw)
    a.box(frame, (0, 0, 0.04), (0.5, 0.9, 0.08))
    a.box(frame, (0, 0, 0.42), (0.18, 0.4, 0.72))
    a.box(top, (0, 0, 0.82), (0.6, 1.7, 0.1))
    a.box(DARK, (0, 0.66, 0.9), (0.42, 0.3, 0.07))
    chain_points = [(-0.34, 0.45, 0.78), (-0.34, 0.45, 1.3), (0, 0.45, 1.5), (0.34, 0.45, 1.3), (0.34, 0.45, 0.78)]
    chain(p, frame, [a.v(q) for q in chain_points], 0.06)
    a.box(CYAN, (0, 0.45, 1.45), (0.14, 0.1, 0.05))


def core(p, where, glow=CYAN, cap=DARK, height=1.9):
    """A power core: a glowing column between two caps, three rings round it."""
    x, y, z = where
    p.cyl(cap, (x, y, z + 0.11), 0.4, 0.22, n=6)
    p.cyl(cap, (x, y, z + height - 0.11), 0.4, 0.22, n=6)
    p.cyl(glow, (x, y, z + height / 2), 0.2, height - 0.3, n=6)
    for k in (0.32, 0.5, 0.68):
        ring(p, METAL, (x, y, z + height * k), 0.22, 0.3, 0.06, n=6)


def arc_bench(p, centre, radius, start, stop, base=DARK, seats=4):
    """A curved bench: `seats` straight seats round `centre` from angle `start` to `stop`, backs outward."""
    step = (stop - start) / seats
    for k in range(seats):
        deg = start + step * (k + 0.5)
        x, y = polar(radius, deg)
        a = At(p, centre[0] + x, centre[1] + y, centre[2], yaw=deg - 90)
        width = radius * step * 0.0165
        a.box(base, (0, 0, 0.2), (width - 0.14, 0.34, 0.4))
        a.box(SEATS, (0, 0.0, 0.44), (width, 0.54, 0.08))
        a.box(SEATS, (0, 0.3, 0.74), (width - 0.06, 0.1, 0.55))
        seat_at(a, size=(width, 0.48, 0.0))


def fold_seat(p, where, yaw=0.0):
    """A fold-down seat hinged to the wall behind it, on a prop, with a back pad."""
    a = At(p, *where, yaw=yaw)
    a.box(SEATS, (0, -0.02, 0.45), (0.56, 0.4, 0.07))
    a.box(SEATS, (0, 0.2, 0.95), (0.5, 0.08, 0.6))
    a.rod(METAL, (0, -0.14, 0.43), (0, 0.19, 0.12), 0.05)
    a.box(METAL, (0, 0.205, 0.45), (0.56, 0.05, 0.1))
    seat_at(a, local_y=-0.04, height=0.485, size=(0.56, 0.4, 0.0))


def rack(p, where, width=0.9, height=1.6, frame=METAL, yaw=0.0):
    """A gear rack of three shelves with canisters and boxes (no weapons)."""
    a = At(p, *where, yaw=yaw)
    half = width / 2
    for sx in (-1, 1):
        a.box(frame, (sx * (half - 0.03), 0, height / 2), (0.06, 0.34, height))
    for k, z in enumerate((0.35, 0.85, 1.35)):
        a.box(frame, (0, 0, z), (width - 0.06, 0.32, 0.05))
        for j, colour in enumerate((YELLOW, RUST, GREY)):
            x = (j - 1) * width * 0.27
            if (j + k) % 2:
                a.cyl(colour, (x, 0, z + 0.165), 0.1, 0.28, n=6)
            else:
                a.box(colour, (x, 0, z + 0.135), (0.22, 0.24, 0.22))


def locker(p, where, colour, yaw=0.0, lit=CYAN, height=1.9):
    a = At(p, *where, yaw=yaw)
    a.box(colour, (0, 0, height / 2), (0.6, 0.5, height), taper=0.96)
    front = -0.25 * (1 - 0.04 * 0.78)                                                   # the tapered front, at the slit's height
    a.inlay(colour, lit, (0, front, height * 0.78), (0.3, 0.002, 0.05))
    a.box(METAL, (0.2, -0.265, height * 0.5), (0.05, 0.04, 0.3))


def hanging(p, top, points, colour=METAL, spark=AMBER):
    """Cables torn out of a ceiling, the last one sparking."""
    chain(p, colour, [top, *points], 0.04)
    x, y, z = points[-1]
    for dx, dz in ((0.09, -0.07), (-0.08, -0.09), (0.02, -0.14)):
        chain(p, spark, [(x, y, z), (x + dx, y, z + dz)], 0.018)

