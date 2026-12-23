"""From-scratch trial of five road and farm vehicles with real seats, cargo space, glove boxes and engines.

The shared parts and the pickup, ambulance, motorcycle and tractor; the sedans are in fresh_sedans.py. Built by fresh_build.py.

All face -Y, wheels on the ground, 1 unit = 1 m. The driver sits on the left, at +X (the front passenger at -X); role names keep L for +X.
Seat_N markers are the hip point on the cushion, Cargo_N and Glove_1 markers the middle of a floor with its free size.
Parts (shared): wheel (spin), side panel with arch, door (leaning window frame, glass, handle), seat, dashboard with glove box, steering wheel,
pedals, engine bay (engines.py).
"""

import math
import sys
from contextlib import contextmanager
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

import bpy  # noqa: E402  (bpy before mathutils)
from mathutils import Matrix, Vector as V  # noqa: E402
from mathutils.geometry import tessellate_polygon  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import common  # noqa: E402
import engines  # noqa: E402
import vehicle_lamps as lamp  # noqa: E402
import props_lib  # noqa: E402


GLASS = "clear_glass"
TYRE = "rubber"
TRIM = "metal_galv"
DARK = "metal_dark"
BLK = "black"
CABIN = "office_dark"
CUSHION = "fabric_grey"
LAMP = "paint_yellow"
RED = "cloth_red"
WHITE = "paint_white"
AMBER = "orange_cat"
FLOOR = "office_dark"

BODY_BLUE = "truck_blue"
BLUE = "tile_blue"
CARGO = "cargo"
CARGO_1 = "Cargo_1"
CEILING = "ceiling"
CABIN_TAG = "cabin"
ENGINE = "engine"
HINGE = "hinge"
FRONT_DOOR = "Door_F"
BOX_FLOOR = 0.60             # the ambulance's patient floor
SWEEP = 0.045                # how far the outer panes of a windscreen are swept back
GAP = 0.003                  # between a hinge edge and the body
HUG = 0.0003                 # between a knuckle and the body (its flat sides stay under 1 mm from it)
DOOR_R = 0.03                # the rounded front edge of a side door: half its thickness
LID_R = 0.015                # the rounded hinge edge of a hood or lid
SEAT_DROP = 0.445          # hip point above the floor for an upright seat (drive_pose "Upright")
CUSHION_DROP = 0.07        # the cushion's top under the hip point
FACTS = {}                 # model name -> {"tags": {tag: [triangles]}, "tris": {...}, "seats": [...], "cargo": [...]}
_rod = props_lib.rod


# ===== geometry helpers ===========================================================================================================
def hexa(p, colour, near, far):
    """A closed solid between two rings of the same number of points."""
    p.loft_rings(colour, [[V(q) for q in near], [V(q) for q in far]])


def prism(p, colour, yz, x0, x1):
    """A polygon drawn in the side view, extruded from x0 to x1."""
    hexa(p, colour, [(x0, y, z) for y, z in yz], [(x1, y, z) for y, z in yz])


def span(p, colour, x0, x1, y0, y1, z0, z1):
    """A box given by its two ends on each axis."""
    p.box(colour, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)))


def slope(p, colour, x0, x1, a, b, thick):
    """A plate from side point a=(y, z) to b=(y, z), `thick` deep below that line."""
    prism(p, colour, [a, b, (b[0], b[1] - thick), (a[0], a[1] - thick)], x0, x1)


def interp(line, y):
    """The height at y of a side line given as (y, z) points."""
    if y <= line[0][0]:
        return line[0][1]
    for (y0, z0), (y1, z1) in zip(line, line[1:]):
        if y <= y1:
            return z0 + (z1 - z0) * (y - y0) / (y1 - y0)
    return line[-1][1]


def stations(line, y0, y1):
    """y0, y1 and the corners of the side line between them."""
    return [y0] + [y for y, _ in line if y0 + 0.02 < y < y1 - 0.02] + [y1]


def arch_points(yc, zc, r, zb, y0, y1, n=8):
    """The lower edge of a side panel from y0 to y1 with a wheel arch of radius r round (yc, zc)."""
    a = math.asin((zb - zc) / r)
    angles = [math.pi - a + (2 * a - math.pi) * k / n for k in range(n + 1)]
    curve = [(yc + r * math.cos(t), zc + r * math.sin(t)) for t in angles]
    if curve[-1][0] <= y1:
        return [(y0, zb)] + curve + [(y1, zb)]
    edge = zc + math.sqrt(r * r - (y1 - yc) ** 2)          # the panel ends inside the arch: cut the curve there
    return [(y0, zb)] + [(y, z) for y, z in curve if y < y1 - 0.005] + [(y1, edge)]


def side_body(p, colour, x_out, y0, y1, zb, belt, arch=None, drop=0.14, inset=0.06, thick=0.06):
    """One side panel: an upright face up to a shoulder line `drop` under the belt line, then a face leaning in to the belt. x_out is signed."""
    s = 1 if x_out > 0 else -1
    x_in = x_out - s * thick
    lower = arch_points(arch[0], arch[1], arch[2], zb, y0, y1) if arch else [(y0, zb), (y1, zb)]
    ys = stations(belt, y0, y1)
    upper = [(y, interp(belt, y) - drop) for y in reversed(ys)]
    prism(p, colour, lower + upper, x_in, x_out)
    for ya, yb in zip(ys, ys[1:]):
        rings = []
        for y in (ya, yb):
            z = interp(belt, y)
            rings.append([(x_in, y, z - drop), (x_out, y, z - drop), (x_out - s * inset * 0.7, y, z), (x_in - s * 0.001, y, z)])
        hexa(p, colour, rings[0], rings[1])


@contextmanager
def tag(p, name):
    """Remember the triangles added inside, for the clearance checks and the budget."""
    bms = p._cur["parts"] if p._cur is not None else p.parts
    before = {c: len(bm.faces) for c, bm in bms.items()}
    try:
        yield
    finally:
        _keep_triangles(FACTS.setdefault(p.name, {}).setdefault("tags", {}).setdefault(name, []), bms, before)


def _keep_triangles(tris, bms, before):
    """Add to `tris` the triangles of the faces made since `before` (colour -> face count)."""
    for c, bm in bms.items():
        bm.faces.ensure_lookup_table()
        for f in bm.faces[before.get(c, 0):]:
            pts = [list(v.co) for v in f.verts]
            tris.extend([pts[0], pts[k], pts[k + 1]] for k in range(1, len(pts) - 1))


def mark(p, kind, name, pos, size, part=None):
    p.slot(name, pos, size, part)
    FACTS.setdefault(p.name, {}).setdefault(kind, []).append({"name": name, "pos": list(pos), "size": list(size)})


def seat_mark(p, n, hip, facing=0):
    mark(p, "seats", f"Seat_{n}", hip, (0.5, 0.5, 1.08))
    FACTS[p.name]["seats"][-1]["facing"] = facing


def disc(p, colour, axis, centre, radius, n, way, deep=0.0):
    """A flat n-sided face across `axis`, facing `way` (1 or -1) along it: a hub cap, a dial, a lamp's lens.

    deep: how far its sides run back into what carries it, so that a part standing proud is closed seen from the side."""
    k = "xyz".index(axis)
    pts = []
    for i in range(n):
        a = math.radians(360 * i / n)
        q = [radius * math.cos(a), radius * math.sin(a)]
        q.insert(k, 0.0)
        pts.append(tuple(c + d for c, d in zip(centre, q)))
    facing = [0, 0, 0]
    facing[k] = way
    p.poly(colour, pts, facing=tuple(facing))
    if deep:
        _sides(p, colour, pts, k, way * deep, centre)


def _sides(p, colour, rim, k, deep, middle):
    """The walls from a face's rim back along axis k, turned away from the face's middle."""
    back = [tuple(c - (deep if i == k else 0.0) for i, c in enumerate(q)) for q in rim]
    for j in range(len(rim)):
        quad = [rim[j - 1], rim[j], back[j], back[j - 1]]
        away = [c - (deep if i == k else 0.0) / 2 for i, c in enumerate(middle)]
        p.poly(colour, quad, away_from=away)


def plate(p, colour, x0, x1, y, z0, z1, way):
    """A shallow part standing proud of the nose (way -1) or the tail (way 1): a lamp, a grille bar, a number plate. Its face is at y."""
    rim = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
    p.poly(colour, rim, facing=(0, way, 0))
    _sides(p, colour, rim, 1, way * 0.01, ((x0 + x1) / 2, y, (z0 + z1) / 2))


# ===== wheels =====================================================================================================================
def wheel(p, role, x, y, r, w, hub=TRIM, n=10):
    """A road wheel spinning about X: a tyre with chamfered shoulders, rim, dark dish and cap on the outer face."""
    out = 1 if x >= 0 else -1
    with p.part(role, pivot=(x, y, r), kind="spin", axis="x", limit=360.0):
        p.loft_rings(TYRE, _tyre_rings(x, y, r, r, w, n))
        face = x + out * w / 2
        for colour, proud, share, sides in ((hub, 0.001, 0.62, n), (BLK, 0.002, 0.40, 8), (hub, 0.003, 0.14, 6)):
            disc(p, colour, "x", (face + out * proud, y, r), r * share, sides, out)


def _tyre_rings(x, y, z, r, w, n):
    """A tyre's cross-sections along X with chamfered shoulders, turned so that a corner is at the bottom: it stands on the floor, not above it."""
    rings = [common.ring_x(x + dx, y, z, rr, rr, n=n, p=2.0) for dx, rr in
             ((-w / 2, r - 0.04), (-w / 2 + 0.04, r), (w / 2 - 0.04, r), (w / 2, r - 0.04))]
    low = min(rings[1], key=lambda q: q.z)
    turn = Matrix.Rotation(-math.pi / 2 - math.atan2(low.z - z, low.y - y), 3, "X")
    centre = V((0.0, y, z))
    return [[turn @ (q - centre) + centre for q in ring] for ring in rings]


def spare_wheel(p, centre, r, w, way):
    """A spare standing across X with its rim toward `way` (1 or -1)."""
    x, y, z = centre
    p.loft_rings(TYRE, _tyre_rings(x, y, z, r, w, 8))
    disc(p, TRIM, "x", (x + way * (w / 2 + 0.001), y, z), r * 0.6, 8, way)
    disc(p, BLK, "x", (x + way * (w / 2 + 0.002), y, z), r * 0.3, 6, way)


def flat_spare(p, centre, r, w):
    """A spare lying flat, its rim downwards (under a truck's bed)."""
    x, y, z = centre
    p.loft_rings(TYRE, [common.ring_z(z + dz, x, y, rr, rr, n=10) for dz, rr in ((-w / 2, r - 0.04), (-w / 2 + 0.04, r), (w / 2 - 0.04, r), (w / 2, r - 0.04))])
    disc(p, TRIM, "z", (x, y, z - w / 2 - 0.001), r * 0.6, 10, -1)


def rect(y0, y1, z0, z1):
    return [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]


def inlay(p, s, x_out, *marks):
    """Paint markings into the flat side panel at x = s * x_out, so that they are its surface and nothing stands on it.

    Each mark is (outline, fills): outline is a polygon of (y, z) points inside one face of the panel, fills are (colour, polygon, holes)
    that cover the outline between them. All the marks of one face go in one call: the face is cut into triangles round them."""
    x = s * x_out
    faces = {}
    for outline, fills in marks:
        colour, bm, face = _panel_face(p, s, x, outline)
        faces.setdefault(face, (colour, bm, []))[2].append((outline, fills))
    for face, (colour, bm, found) in faces.items():
        edge = [(v.co.y, v.co.z) for v in face.verts]
        bm.faces.remove(face)
        _cut(p, colour, s, x, [edge] + [outline for outline, _ in found])
        for _, fills in found:
            for fill, polygon, holes in fills:
                _cut(p, fill, s, x, [polygon] + holes)


def _cut(p, colour, s, x, rings):
    """The triangles of a polygon in the plane x, with holes."""
    points = [q for ring in rings for q in ring]
    for tri in tessellate_polygon([[V((y, z, 0.0)) for y, z in ring] for ring in rings]):
        p.poly(colour, [(x, *points[i]) for i in tri], facing=(s, 0, 0))


def _holds(point, polygon):
    y, z = point
    crossings = sum(1 for (ya, za), (yb, zb) in zip(polygon, polygon[1:] + polygon[:1])
                    if (za > z) != (zb > z) and y < ya + (z - za) / (zb - za) * (yb - ya))
    return crossings % 2 == 1


def _panel_face(p, s, x, outline):
    """(colour, mesh, face) of the panel face that holds the whole outline, in the part being built."""
    for colour, bm in (p._cur["parts"] if p._cur is not None else p.parts).items():
        bm.normal_update()
        for face in bm.faces:
            if face.normal.x * s > 0.99 and all(abs(v.co.x - x) < 1e-4 for v in face.verts):
                edge = [(v.co.y, v.co.z) for v in face.verts]
                if all(_holds(q, edge) for q in outline):
                    return colour, bm, face
    raise ValueError(f"no panel face at x={x:.3f} holds {outline[0]}")


def wheel_strap(p, centre, r, w, wall):
    """The band that holds a spare wheel to the side of a load space: from the wall over the top of the wheel and down the middle of its face."""
    x, y, z = centre
    out = 1 if x > wall else -1
    face = x + out * w / 2
    low, high, front = z - r, z + r, face + out * 0.018
    outline = [(wall, high + 0.03), (front, high + 0.03), (front, low + 0.05), (face, low + 0.05), (face, high), (wall, high)]
    hexa(p, TRIM, *[[(a, y + dy, b) for a, b in outline] for dy in (-0.035, 0.035)])


def fuel_flap(colour, y, z):
    """The mark of a filler flap on a flank: a dark gap round a painted door with a small catch."""
    gap, door_, catch = rect(y - 0.085, y + 0.085, z - 0.075, z + 0.075), rect(y - 0.07, y + 0.07, z - 0.06, z + 0.06), \
        rect(y + 0.038, y + 0.062, z - 0.025, z + 0.025)
    return gap, [(BLK, gap, [door_]), (colour, door_, [catch]), (TRIM, catch, [])]


def belt_strap(p, s, low, high):
    """A front seat's belt at rest: the strap down the inside of the pillar from its guide, and the tongue on it. low, high are (x, y, z), x unsigned."""
    a, b = (s * low[0], low[1], low[2]), (s * high[0], high[1], high[2])
    _rod(p, DARK, a, b, 0.004, 0.044)                                  # a flat webbing
    mid = V(a).lerp(V(b), 0.55)
    x = mid.x - s * 0.0025
    p.poly(TRIM, [(x, mid.y - 0.02, mid.z - 0.03), (x, mid.y + 0.02, mid.z - 0.03), (x, mid.y + 0.02, mid.z + 0.03), (x, mid.y - 0.02, mid.z + 0.03)],
           facing=(-s, 0, 0))


def lap_strap(p, x0, x1, y0, y1, z):
    """A belt lying flat on a cushion."""
    p.poly(DARK, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], facing=(0, 0, 1))


def driveline(p, y_front, y_bend, y_axle, z, z_axle):
    """The shaft under the floor from the gearbox to the differential on the rear axle."""
    _rod(p, DARK, (0, y_front, z), (0, y_bend, z), 0.06)
    _rod(p, DARK, (0, y_bend - 0.01, z), (0, y_axle, z_axle), 0.06)
    p.box(DARK, (0, y_axle, z_axle), (0.22, 0.18, 0.15))


def four_wheels(p, x, y_front, y_rear, r, w):
    for s, side in ((1, "L"), (-1, "R")):
        wheel(p, f"Wheel_F{side}", s * x, y_front, r, w)
        wheel(p, f"Wheel_R{side}", s * x, y_rear, r, w)
    for y in (y_front, y_rear):
        p.cyl(BLK, (0, y, r), 0.045, 2 * x - w * 0.5, n=6, axis="x")


# ===== hinges =====================================================================================================================
def _barrel(p, colour, centre, radius, length, axis, n=10):
    """A truly round cylinder: Prop.cyl squares off the ones lying along y, which then rub as they turn."""
    if axis != "y":
        p.cyl(colour, tuple(centre), radius, length, n=n, axis=axis)
        return
    x, y, z = centre
    p.loft_rings(colour, [common.ring_y(y + end * length / 2, x, z, radius, radius, n=n, p=2.0) for end in (-1, 1)])


def hinge(p, role, axis, centre, radius, length, collars, colour, sides=None):
    """The rounded hinge edge of a moving part, centred on its pivot line so that it stays put as the part swings, with darker knuckles.

    The body's face stands GAP from the rounded edge, and HUG from the knuckles. centre is the middle of the line, axis "x", "y" or "z";
    collars are offsets along the line from centre."""
    _barrel(p, colour, centre, radius, length, axis, n=sides or 8)
    k = "xyz".index(axis)
    for off in collars:
        at = list(centre)
        at[k] += off
        wide = radius < 0.035
        knuckle = (radius + GAP - HUG) * (math.cos(math.pi / 16) / math.cos(math.pi / 14) if wide else 1.0)
        _barrel(p, TRIM, at, knuckle, 0.07, axis, n=sides or (14 if wide else 24))
    FACTS[p.name].setdefault("hinges", []).append({"role": role, "axis": axis, "centre": list(centre), "radius": radius,
                                                   "length": length, "collars": list(collars)})


# ===== cabin ======================================================================================================================
def seat_back(p, x, y, z, width, top, head):
    """A leaning back behind the hip point (y, z), from the cushion to z + top, and a headrest to z + head (when there is room for one).

    The front face follows a sitter's back in drive_pose: 0.15 behind the hip at the cushion, 0.31 behind it at z + top."""
    y0, y1, low = y + 0.15, y + 0.31, z - 0.09
    prism(p, CUSHION, [(y0, low), (y0 + 0.09, low), (y1 + 0.075, z + top), (y1, z + top)], x - width / 2, x + width / 2)
    if head > top + 0.05:
        prism(p, CABIN, [(y + 0.375, z + top + 0.04), (y + 0.45, z + top + 0.04), (y + 0.465, z + head), (y + 0.39, z + head)],
              x - 0.11, x + 0.11)
        _rod(p, DARK, (x, y1 + 0.05, z + top - 0.02), (x, y + 0.41, z + top + 0.06), 0.03)


def bucket_seat(p, hip, floor, top, head, width=0.52):
    """A front seat: cushion with a raised front, back, headrest and two runners (feet of the row behind go between them)."""
    x, y, z = hip
    seat = z - CUSHION_DROP
    prism(p, CUSHION, [(y - 0.29, seat - 0.11), (y - 0.29, seat - 0.02), (y - 0.20, seat), (y + 0.22, seat), (y + 0.22, seat - 0.11)],
          x - width / 2, x + width / 2)
    for s in (-1, 1):
        span(p, DARK, x + s * 0.17, x + s * 0.20, y - 0.2, y + 0.18, floor - 0.005, seat - 0.1)
    buckle = x - math.copysign(width / 2 + 0.014, x)                 # the buckle on its stalk, on the side towards the middle
    span(p, BLK, buckle - 0.014, buckle + 0.014, y + 0.10, y + 0.145, floor - 0.003, seat + 0.05)
    span(p, RED, buckle - 0.010, buckle + 0.010, y + 0.105, y + 0.14, seat + 0.049, seat + 0.056)
    seat_back(p, x, y, z, width - 0.04, top, head)


def bench_seat(p, hips, floor, top, head, half_w, base_from=-0.2):
    """A rear bench: one cushion on a closed base and a back and headrest for every place."""
    y, z = hips[0][1], hips[0][2]
    seat = z - CUSHION_DROP
    prism(p, CUSHION, [(y - 0.28, seat - 0.11), (y - 0.28, seat - 0.02), (y - 0.20, seat), (y + 0.22, seat), (y + 0.22, seat - 0.11)],
          -half_w, half_w)
    span(p, CABIN, -half_w + 0.02, half_w - 0.02, y + base_from, y + 0.20, floor - 0.005, seat - 0.10)
    each = 2 * half_w / len(hips)
    for k in range(len(hips)):
        mid = -half_w + each * (k + 0.5)
        seat_back(p, mid, y, z, each - 0.015, top, head)
        lap_strap(p, mid + 0.09, mid + 0.125, y - 0.19, y + 0.14, seat + 0.001)
        p.poly(BLK, [(mid - 0.13, y + 0.05, seat + 0.001), (mid - 0.09, y + 0.05, seat + 0.001), (mid - 0.09, y + 0.11, seat + 0.001),
                     (mid - 0.13, y + 0.11, seat + 0.001)], facing=(0, 0, 1))


@contextmanager
def behind(p, screen):
    """Push back every corner added inside that would reach in front of the windscreen `screen`."""
    (y0, z0), (y1, z1) = screen
    before = {c: len(bm.verts) for c, bm in p.parts.items()}
    try:
        yield
    finally:
        for colour, bm in p.parts.items():
            bm.verts.ensure_lookup_table()
            _push_back(bm.verts[before.get(colour, 0):], (y0, z0), (y1, z1))


def _push_back(verts, foot, head):
    (y0, z0), (y1, z1) = foot, head
    for v in verts:
        if v.co.z > z0 - 0.03:
            v.co.y = max(v.co.y, y0 + (v.co.z - z0) * (y1 - y0) / (z1 - z0) + SWEEP + 0.015)


def closed_ring(p, colour, centre, across, up, radius, thick, n=12):
    """One closed ring of square section in the plane of the unit vectors `across` and `up`."""
    normal = across.cross(up)
    bm = p._bm(colour)
    sections = []
    for k in range(n):
        a = math.tau * k / n
        out = across * math.cos(a) + up * math.sin(a)
        mid = V(centre) + out * radius
        sections.append([bm.verts.new(mid + (out * u + normal * w) * thick / 2) for u, w in ((1, 1), (-1, 1), (-1, -1), (1, -1))])
    for one, two in zip(sections, sections[1:] + sections[:1]):
        for i in range(4):
            bm.faces.new((one[i], two[i], two[(i + 1) % 4], one[(i + 1) % 4]))


def steering_wheel(p, centre, radius, column_to):
    """A closed rim leaning with its top forward, a hub, three spokes to the rim and the column behind."""
    lean = math.radians(25)
    across, up = V((1, 0, 0)), V((0, -math.sin(lean), math.cos(lean)))
    with tag(p, "wheel"):
        closed_ring(p, BLK, centre, across, up, radius, 0.028, n=8)
        for way in (across, -across, -up):
            _rod(p, DARK, centre, tuple(V(centre) + way * (radius - 0.008)), 0.025)
        p.box(DARK, centre, (0.08, 0.04, 0.06), rot=(25, 0, 0))
    _rod(p, DARK, centre, column_to, 0.045)


def instruments(p, x, y_face, z_top):
    """Two dials with their needles in a dark panel on the dash face, low enough to be read through the wheel."""
    span(p, BLK, x - 0.14, x + 0.14, y_face - 0.01, y_face + 0.008, z_top - 0.115, z_top - 0.004)
    for dx, turn in ((-0.065, 55), (0.065, 125)):
        cx, cz = x + dx, z_top - 0.06
        disc(p, TRIM, "y", (cx, y_face + 0.0095, cz), 0.05, 8, 1, deep=0.01)
        disc(p, "label_white", "y", (cx, y_face + 0.0105, cz), 0.043, 8, 1)
        a = math.radians(turn)
        tip = (cx + 0.037 * math.cos(a), cz + 0.037 * math.sin(a))
        side = (0.005 * math.sin(a), -0.005 * math.cos(a))
        p.poly(RED, [(cx + side[0], y_face + 0.0114, cz + side[1]), (tip[0], y_face + 0.0114, tip[1]),
                     (cx - side[0], y_face + 0.0114, cz - side[1])], facing=(0, 1, 0))


def pedals(p, x, y_wall, z_floor):
    """Clutch, brake and accelerator of a left-hand-drive car: the driver's left is +X, so the accelerator is the one at -X."""
    for dx, w in ((0.09, 0.07), (-0.03, 0.06), (-0.11, 0.05)):
        _rod(p, DARK, (x + dx, y_wall, z_floor + 0.16), (x + dx, y_wall + 0.03, z_floor + 0.07), 0.02)
        p.box(BLK, (x + dx, y_wall + 0.035, z_floor + 0.07), (w, 0.025, 0.09), rot=(-25, 0, 0))


def dashboard(p, half_w, y_wall, y_face, z_hip, glove_x, screen):
    """A dash from the firewall (y_wall) to its face, hollow at the glove box, with the box's lid (GloveBox), marker and instruments.

    screen: the windscreen as ((y, z) at its foot, (y, z) at its head); whatever would stick out through it is pushed back behind it."""
    z0, z1 = z_hip + 0.14, z_hip + 0.36
    g0, g1 = glove_x - 0.15, glove_x + 0.15
    floor, ceil = z0 + 0.04, z0 + 0.16
    with tag(p, "dash"), behind(p, screen):
        span(p, CABIN, -half_w, g0 - 0.012, y_wall, y_face, z0, z1)
        span(p, CABIN, g1 + 0.012, half_w, y_wall, y_face, z0, z1)
        span(p, CABIN, g0 - 0.02, g1 + 0.02, y_wall, y_face, ceil, z1 - 0.001)
        span(p, CABIN, g0 - 0.02, g1 + 0.02, y_wall, y_face, z0 + 0.001, floor)
        span(p, DARK, g0 - 0.018, g1 + 0.018, y_wall + 0.001, y_wall + 0.012, floor - 0.005, ceil + 0.005)
        instruments(p, -glove_x, y_face, z1)
        span(p, BLK, -0.11, 0.11, y_face - 0.004, y_face + 0.008, z0 + 0.07, z0 + 0.19)
    pivot = (glove_x, y_face + 0.011, floor - 0.006)
    span(p, CABIN, g0 - 0.02, g1 + 0.02, y_face - 0.01, y_face + 0.012, pivot[2] - 0.006 - GAP - 0.018, pivot[2] - 0.006 - GAP)
    with p.part("GloveBox", pivot=pivot, kind=HINGE, axis="x", limit=-80.0):
        hinge(p, "GloveBox", "x", pivot, 0.006, 0.31, (-0.11, 0.11), DARK)
        span(p, DARK, g0 - 0.008, g1 + 0.008, y_face + 0.005, y_face + 0.017, pivot[2], ceil + 0.008)
        span(p, TRIM, glove_x - 0.04, glove_x + 0.04, y_face + 0.015, y_face + 0.026, ceil - 0.03, ceil - 0.012)
    depth = y_face - y_wall - 0.012
    mark(p, CARGO, "Glove_1", (glove_x, round((y_wall + y_face) / 2 + 0.006, 3), round(floor, 3)), (0.30, round(depth, 3), 0.12))


def mirror(p, colour, s, x, y, z):
    span(p, colour, s * x, s * (x + 0.075), y - 0.05, y + 0.05, z, z + 0.12)
    span(p, TRIM, s * (x + 0.005), s * (x + 0.07), y + 0.045, y + 0.055, z + 0.012, z + 0.108)


def door(p, role, s, colour, pivot, bottom, belt, window, limit=70.0, mirror_at=None, extra=None, sides=None):
    """A door hinged upright at `pivot`: skin with a shoulder, inner card, handle and a window in a leaning frame.

    bottom: the lower edge as (y, z) points from front to back. window: (x_low, x_high, roof_z, [y front low, y front high, y back high,
    y back low]) or None. extra: called with (p, s, x_out, y0, y1) inside the door, for whatever is painted or stuck on it."""
    x_out = s * (abs(pivot[0]) + DOOR_R)
    y0, y1 = bottom[0][0], bottom[-1][0]
    with p.part(role, pivot=pivot, kind=HINGE, axis="z", limit=-limit * s):
        ys = stations(belt, y0, y1)
        upper = [(y, interp(belt, y) - 0.14) for y in reversed(ys)]
        prism(p, colour, bottom + upper, x_out - s * 0.06, x_out)
        for ya, yb in zip(ys, ys[1:]):
            rings = []
            for y in (ya, yb):
                z = interp(belt, y)
                rings.append([(x_out - s * 0.06, y, z - 0.14), (x_out, y, z - 0.14), (x_out - s * 0.042, y, z),
                              (x_out - s * 0.061, y, z)])
            hexa(p, colour, rings[0], rings[1])
        _door_hinge(p, role, s, colour, pivot, bottom[0][1], belt, sides)
        zl = max(z for _, z in bottom) + 0.06
        span(p, CABIN, x_out - s * 0.072, x_out - s * 0.055, y0 + 0.06, y1 - 0.06, zl, interp(belt, (y0 + y1) / 2) - 0.08)
        span(p, CABIN, x_out - s * 0.11, x_out - s * 0.07, (y0 + y1) / 2 - 0.16, (y0 + y1) / 2 + 0.12, zl + 0.12, zl + 0.16)
        if extra:
            extra(p, s, x_out, y0 + DOOR_R, y1)
        span(p, TRIM, x_out - s * 0.008, x_out + s * 0.012, y1 - 0.2, y1 - 0.08, interp(belt, y1) - 0.21, interp(belt, y1) - 0.175)
        if window:
            _window(p, s, window, belt)
        if mirror_at:
            mirror(p, mirror_at[0], s, *mirror_at[1:])
    _jambs(p, s, abs(x_out), bottom, belt, window)


def _jambs(p, s, x_out, bottom, belt, window):
    """The body's returns behind a shut door's two upright seams, up the panel and beside the window: no daylight round the door."""
    for end, way in ((0, -1), (-1, 1)):
        y, z_low = bottom[end]
        z_belt = interp(belt, y)
        panel = [(x_out, y, z_low), (x_out, y, z_belt - 0.14), (x_out - 0.042, y, z_belt + 0.01)]
        for a, b in zip(panel, panel[1:]):
            _ribbon(p, s, way * 0.055, 0.064, 0.055, a, b, inner=False)
    if window:
        window_jambs(p, s, window, belt)


def window_jambs(p, s, window, belt):
    """The returns beside a side window's two upright edges, set a little towards the pillar, past the frame's own thickness."""
    x_low, x_high, top, (fl, fh, bh, bl) = window
    for way, low, high in ((-1, fl, fh), (1, bl, bh)):
        lean = way * 0.02
        a, b = V((x_low, low + lean, interp(belt, low) - 0.02)), V((x_high, high + lean, top + 0.03))
        a = a.lerp(b, -0.14 / (b.z - a.z))                              # on down into the side panel
        _ribbon(p, s, way * 0.062, 0.034, 0.03, a, b)


def _ribbon(p, s, out, deep, shallow, a, b, inner=True):
    """A strip behind the seam line a..b (x unsigned, the skin there): `deep` under the door's side of it, `shallow` on the body's.

    With `inner` it is a thin wedge, seen from both sides: its two faces share the door's edge and part by 2 mm in the body."""
    for proud, face in ((0.0, s), (0.002, -s))[:2 if inner else 1]:
        quad = [(s * (x - depth - (proud if dy == out else 0.0)), y + dy, z) for (x, y, z), dy, depth in
                ((a, -out, deep), (b, -out, deep), (b, out, shallow), (a, out, shallow))]
        p.poly(BLK, quad, facing=(face, 0, 0))


def _door_hinge(p, role, s, colour, pivot, z_low, belt, sides=None):
    """The rounded front edge of a side door: upright to the shoulder line, then leaning in with the shoulder."""
    x, y = pivot[0], pivot[1]
    z_top = interp(belt, y)
    z_shoulder = z_top - 0.14
    length = z_shoulder - z_low
    hinge(p, role, "z", (x, y, z_low + length / 2), DOOR_R, length, (-length / 2 + 0.07, length / 2 - 0.05), colour, sides)
    p.loft_rings(colour, [common.ring_z(z_shoulder - 0.002, x, y, DOOR_R, DOOR_R, n=8),
                          common.ring_z(z_top, x - s * DOOR_R, y, DOOR_R, DOOR_R, n=8)])


def frame(p, colour, points, w):
    """A square-sectioned seal round a window: one mitred loop through `points`, closed everywhere."""
    pts = [V(q) for q in points]
    middle = sum(pts, V((0.0, 0.0, 0.0))) / len(pts)
    normal = sum(((a - middle).cross(b - middle) for a, b in zip(pts, pts[1:] + pts[:1])), V((0.0, 0.0, 0.0))).normalized()
    inward = [normal.cross(b - a).normalized() for a, b in zip(pts, pts[1:] + pts[:1])]
    rings = []
    for k, at in enumerate(pts):
        before, after = inward[k - 1], inward[k]
        miter = (before + after) * (w / 2 / max(0.3, 1.0 + before.dot(after)))
        rings.append([at + side * miter + lift * normal * (w / 2) for side, lift in ((1, 1), (-1, 1), (-1, -1), (1, -1))])
    for k, (a, b) in enumerate(zip(rings, rings[1:] + rings[:1])):
        core = (pts[k] + pts[(k + 1) % len(pts)]) / 2
        for i in range(4):
            p.poly(colour, [a[i - 1], a[i], b[i], b[i - 1]], away_from=core)


def _window(p, s, window, belt):
    x_low, x_high, top, (fl, fh, bh, bl) = window
    quad = [(s * x_low, fl, interp(belt, fl)), (s * x_high, fh, top), (s * x_high, bh, top), (s * x_low, bl, interp(belt, bl))]
    frame(p, BLK, quad, 0.045)
    p.poly(GLASS, [(x - s * 0.006, y, z) for x, y, z in quad], facing=(s, 0, 0))


def pane(p, x_low, x_high, low, high, facing_y):
    """A windscreen or rear window from (y, z) low to (y, z) high in three panes, the outer two swept back at the foot (so that each catches
    the light differently), with a dark seal round it. The head is one straight line: the edge the roof meets."""
    sweep = -SWEEP * facing_y
    rows = [[(k * x_wide, y + (swept if abs(k) == 1 else 0.0), z) for k in (-1, -0.5, 0.5, 1)]
            for (y, z), x_wide, swept in ((low, x_low, sweep), (high, x_high, 0.0))]
    edge = rows[0] + rows[1][::-1]
    frame(p, BLK, edge, 0.038)
    for k in range(3):
        p.poly(GLASS, [rows[0][k], rows[0][k + 1], rows[1][k + 1], rows[1][k]], facing=(0, facing_y, 0.5))


def screen_pillar(p, body, s, screen, widths, door_edge, depth):
    """The windscreen pillar on side s and the fixed quarter glass behind it, up to the front edge of the door's window, so that no daylight
    is left between windscreen, roof and door frame.

    screen: the windscreen's ((y, z) foot, (y, z) head); widths: its half widths there; door_edge: the low and high front corners of the
    door's window as (x, y, z) on the left side; depth: how far the pillar reaches behind the windscreen's edge."""
    rings, glass = [], []
    for ((y, z), swept, sink), wide, (dx, _, _) in zip(((screen[0], SWEEP, 0.008), (screen[1], 0.0, 0.0)), widths, door_edge):
        z -= sink                                                         # the foot stands in the body, not on it
        inner, outer = s * (wide - 0.02), s * (dx - 0.01)
        back = y + swept + depth
        rings.append([(inner, y - 0.02, z), (outer, y - 0.02, z), (outer, back, z), (inner, back, z)])
        glass.append((s * (wide + dx - 0.03) / 2, back - 0.005, z))
    hexa(p, body, rings[0], rings[1])
    low, high = ((s * x, y, z) for x, y, z in door_edge)
    p.poly(GLASS, [glass[0], glass[1], high, low], facing=(s, 0, 0))


def lamps_front(p, x, y, z, w=0.30, h=0.11):
    for s in (-1, 1):
        span(p, TRIM, s * (x - w / 2 - 0.02), s * (x + w / 2 + 0.02), y - 0.006, y + 0.02, z - h / 2 - 0.02, z + h / 2 + 0.02)
        span(p, LAMP, s * (x - w / 2), s * (x + w / 2), y - 0.018, y - 0.004, z - h / 2, z + h / 2)
        span(p, AMBER, s * (x + w / 2 + 0.03), s * (x + w / 2 + 0.09), y - 0.01, y + 0.02, z - h / 2, z + h / 2)


def grille(p, half_w, y, z0, z1, bars=3):
    span(p, BLK, -half_w, half_w, y - 0.008, y + 0.01, z0, z1)
    for k in range(bars):
        z = z0 + (z1 - z0) * (k + 0.5) / bars
        plate(p, TRIM, -half_w + 0.02, half_w - 0.02, y - 0.012, z - 0.012, z + 0.012, -1)


def arch_lip(p, x_out, yc, zc, r, zb):
    """A narrow dark lip standing just proud of the body round a wheel arch."""
    s = 1 if x_out > 0 else -1
    a = math.asin((zb - zc) / r)
    angles = [math.pi - a + (2 * a - math.pi) * k / 5 for k in range(6)]
    for t0, t1 in zip(angles, angles[1:]):
        inner = [(yc + r * math.cos(t), zc + r * math.sin(t)) for t in (t0, t1)]
        outer = [(yc + (r + 0.035) * math.cos(t), zc + (r + 0.035) * math.sin(t)) for t in (t0, t1)]
        x = x_out + s * 0.008
        p.poly(BLK, [(x, *inner[0]), (x, *inner[1]), (x, *outer[1]), (x, *outer[0])], facing=(s, 0, 0))
        for edge, way in ((inner, -1), (outer, 1)):
            mid = (t0 + t1) / 2
            p.poly(BLK, [(x_out - s * 0.002, *edge[0]), (x_out - s * 0.002, *edge[1]), (x, *edge[1]), (x, *edge[0])],
                   facing=(0, way * math.cos(mid), way * math.sin(mid)))


def wheel_liner(p, x_in, x_out, yc, zc, r, zb):
    """A dark well round the upper half of a wheel: a back wall and a lining under the arch, so nothing shows past the tyre. x_in, x_out signed."""
    a = math.asin(max(-1.0, min(1.0, (zb - zc) / (r + 0.01))))
    pts = [(yc + (r + 0.01) * math.cos(t), zc + (r + 0.01) * math.sin(t))
           for t in (math.pi - a + (2 * a - math.pi) * k / 8 for k in range(9))]
    p.poly(BLK, [(x_in, y, z) for y, z in pts], facing=(1 if x_out > 0 else -1, 0, 0))
    for (y0, z0), (y1, z1) in zip(pts, pts[1:]):
        p.poly(BLK, [(x_in, y0, z0), (x_in, y1, z1), (x_out, y1, z1), (x_out, y0, z0)], toward=(x_in, yc, zc))


def crease(p, colour, s, x_out, line):
    """A narrow raised line along a side through the (y, z) points `line`: the body's shoulder. x_out is the panel's face (unsigned)."""
    for (ya, za), (yb, zb) in zip(line, line[1:]):
        for dz in (-0.022, 0.022):
            p.poly(colour, [(s * (x_out - 0.004), ya, za + dz), (s * (x_out - 0.004), yb, zb + dz),
                            (s * (x_out + 0.012), yb, zb), (s * (x_out + 0.012), ya, za)], facing=(s, 0, 1 if dz > 0 else -1))


def shoulder(belt, y0, y1, drop=0.14):
    """The crease's (y, z) points from y0 to y1: `drop` under the belt line."""
    return [(y, interp(belt, y) - drop) for y in stations(belt, y0, y1)]


def bumper(p, half_w, y_body, way, z0, z1):
    """A separate bumper standing proud of the body on two irons; way is -1 at the nose, 1 at the tail."""
    y_in, y_out = y_body + way * 0.022, y_body + way * 0.075
    span(p, TRIM, -half_w, half_w, min(y_in, y_out), max(y_in, y_out), z0, z1)
    for x in (-0.5, 0.5):
        span(p, DARK, x - 0.05, x + 0.05, min(y_body - way * 0.02, y_in + way * 0.004), max(y_body - way * 0.02, y_in + way * 0.004), z0 + 0.03, z1 - 0.03)


def engine_bay(p, colour, wall_x, y_front, y_fire, z_floor, belt):
    """Inner wheel-well walls, floor, firewall and radiator support: nothing of the road or the cabin shows through."""
    z_top = interp(belt, y_fire)
    ys = stations(belt, y_front, y_fire)
    wall = [(y_front, z_floor), (y_fire, z_floor)] + [(y, interp(belt, y) - 0.06) for y in reversed(ys)]
    for s in (-1, 1):
        prism(p, DARK, wall, s * wall_x, s * (wall_x + 0.02))
        span(p, colour, s * (wall_x - 0.05), s * (wall_x + 0.001), y_front + 0.3, y_fire - 0.1, z_top - 0.2, z_top - 0.17)
    span(p, DARK, -wall_x - 0.01, wall_x + 0.01, y_front, y_fire, z_floor - 0.02, z_floor)
    span(p, DARK, -wall_x - 0.015, wall_x + 0.015, y_fire, y_fire + 0.025, z_floor - 0.01, z_top - 0.1)
    for s in (-1, 1):
        p.cyl(colour, (s * 0.33, y_fire - 0.04, z_top - 0.14), 0.075, 0.09, n=8, axis="y")
    span(p, TRIM, -0.14, 0.02, y_fire - 0.07, y_fire + 0.002, z_top - 0.2, z_top - 0.1)


V8_SIZE = (1.10, 1.00, 1.32)        # engines.py's V8 stretched to 75 x 65 x 70 cm
FOUR_SIZE = (0.98, 1.11, 1.25)      # its inline four, mounted across, to 60 x 55 x 65 cm


def bay_fittings(p, wall_x, y_front, y_fire, z_floor, z_hood, duct_z=None):
    """What stands round an engine: the two suspension towers, a fuse box, a washer bottle, a coolant tank, the air duct."""
    y_tower = (y_front + y_fire) / 2 + 0.05
    for s in (-1, 1):
        p.cyl(DARK, (s * (wall_x - 0.09), y_tower, (z_floor + z_hood - 0.14) / 2), 0.09, z_hood - 0.14 - z_floor, n=8)
        p.cyl(TRIM, (s * (wall_x - 0.09), y_tower, z_hood - 0.135), 0.05, 0.02, n=6)
    span(p, BLK, wall_x - 0.20, wall_x + 0.001, y_fire - 0.28, y_fire - 0.08, z_hood - 0.24, z_hood - 0.13)
    span(p, "label_white", -wall_x - 0.001, -wall_x + 0.16, y_fire - 0.24, y_fire - 0.08, z_hood - 0.30, z_hood - 0.14)
    p.cyl(LAMP, (-wall_x + 0.08, y_fire - 0.16, z_hood - 0.125), 0.028, 0.03, n=6)
    _rod(p, BLK, (-0.12, y_front + 0.62, duct_z or z_hood - 0.11), (-wall_x + 0.02, y_front + 0.50, z_hood - 0.18), 0.09)


def under_frame(p, half_w, line, depth=0.012, ends=(0.09, 0.06)):
    """The inner frame under a hood or boot lid: rails along both sides and across the ends and middle, below the (y, z) points of its top."""
    y0, y1 = line[0][0] + ends[0], line[-1][0] - ends[1]
    for s in (-1, 1):
        ys = stations(line, y0, y1)
        for ya, yb in zip(ys, ys[1:]):
            slope(p, DARK, s * (half_w - 0.05), s * half_w, (ya, interp(line, ya) - depth), (yb, interp(line, yb) - depth), 0.028)
    for y in (y0, (y0 + y1) / 2, y1 - 0.05):
        slope(p, DARK, -half_w + 0.04, half_w - 0.04, (y, interp(line, y) - depth), (y + 0.05, interp(line, y + 0.05) - depth), 0.028)


def hinge_arm(p, x, pivot, reach, z_reach, drop=0.02):
    """The moving arm of a lid's hinge, beside the pivot: down and along to a point under the lid. x is signed, its outer face."""
    _, y, z = pivot
    s = 1 if x > 0 else -1
    a, b = (y + 0.015 * (1 if reach > y else -1), z - drop), (reach, z_reach)
    prism(p, TRIM, [(y, z + 0.008), (a[0], a[1]), (b[0], b[1] - 0.02), (b[0], b[1])], x - s * 0.022, x)


def hinge_bracket(p, x_in, x_out, pivot, top=0.016):
    """The fixed half of that hinge, from 0.6 mm outside the arm (x_in) to the body (x_out), round the pivot."""
    _, y, z = pivot
    span(p, DARK, x_in, x_out, y - 0.02, y + 0.012, z - 0.075, z - top)


def cull_buried(p):
    """Delete the faces of the body that lie wholly inside another closed part of it: nothing sees them, and they count against the budget."""
    solids, faces = [], []
    for bm in p.parts.values():
        bm.normal_update()
        for island in _islands(bm):
            faces += [(bm, f) for f in island]
            if all(len(e.link_faces) == 2 for f in island for e in f.edges):
                solids.append(_solid(island))
    dead = [(bm, f) for bm, f in faces if all(_inside(q, f, solids) for q in _samples(f))]
    for bm, f in dead:
        bm.faces.remove(f)


def _islands(bm):
    seen = set()
    for first in bm.faces:
        if first in seen:
            continue
        yield _flood(first, seen)


def _flood(first, seen):
    """The faces joined to `first` by edges; adds them to `seen`."""
    island, todo = [first], [first]
    seen.add(first)
    while todo:
        for f in [f for e in todo.pop().edges for f in e.link_faces]:
            if f not in seen:
                seen.add(f)
                island.append(f)
                todo.append(f)
    return island


def _solid(island):
    """(low corner, high corner, tree, faces) of a closed island."""
    verts = list({v for f in island for v in f.verts})
    index = {v: i for i, v in enumerate(verts)}
    lo = [min(v.co[i] for v in verts) for i in range(3)]
    hi = [max(v.co[i] for v in verts) for i in range(3)]
    return lo, hi, BVHTree.FromPolygons([v.co.copy() for v in verts], [[index[v] for v in f.verts] for f in island]), set(island)


def _samples(face):
    """Points just in front of a face: its middle, its corners and edge middles drawn a little inwards."""
    c, out = face.calc_center_median(), face.normal * 4e-4
    pts = [v.co.copy() for v in face.verts]
    mids = [(a + b) / 2 for a, b in zip(pts, pts[1:] + pts[:1])]
    return [c + out] + [q.lerp(c, 0.04) + out for q in pts + mids]


def _inside(q, face, solids):
    way = V((0.5341, 0.6173, 0.5773))
    for lo, hi, tree, own in solids:
        if face in own or any(q[i] < lo[i] - 1e-6 or q[i] > hi[i] + 1e-6 for i in range(3)):
            continue
        crossed, at = 0, q.copy()
        while crossed < 20:
            hit = tree.ray_cast(at, way)[0]
            if hit is None:
                break
            crossed, at = crossed + 1, hit + way * 1e-5
        if crossed % 2:
            return True
    return False


def _roof_rails(p, body, half_w, y_front, y_rear, top, drop):
    """The header over the windscreen and the rails over the doors, under the roof panel: no slit of daylight at the corners."""
    span(p, body, -half_w, half_w, y_front, y_front + 0.06, top - drop, top + 0.001)
    for s in (-1, 1):
        span(p, body, s * (half_w - 0.085), s * half_w, y_front + 0.055, y_rear, top - drop, top + 0.001)


def _hood_cowl(p, colour, y_hinge, z_top, half_w):
    """The body's edge behind a hood, standing GAP from the hood's hinge edge."""
    span(p, colour, -half_w - 0.02, half_w + 0.02, y_hinge + LID_R + GAP, y_hinge + LID_R + GAP + 0.03, z_top - 0.035, z_top - 0.004)


def exhaust_run(p, start, down_to, y_end, x_end, lift=None):
    """The pipe from the manifold down through the bay floor, back under the floor to a muffler and tail pipe."""
    a = (start[0], start[1], down_to)
    b = (x_end, start[1] + 0.35, down_to)
    rise_y, high = lift or (y_end, down_to)                        # behind rise_y the pipe runs higher, under a boot floor
    path = [start, a, b, (x_end, rise_y, down_to), (x_end, rise_y + 0.12, high), (x_end, y_end, high)]
    for u, w in zip(path, path[1:]):
        _rod(p, DARK, u, w, 0.055)
    p.cyl(TRIM, (x_end, y_end - 0.55, high), 0.075, 0.45, n=8, axis="y")


# ===== pickup =====================================================================================================================
PICKUP_FLOOR = 0.52
PICKUP_HIP = PICKUP_FLOOR + 0.30
PICKUP_TOP = 1.80                  # the inside of the roof
PICKUP_SCREEN = ((-1.02, 1.215), (-0.72, PICKUP_TOP - 0.008))
PICKUP_SCREEN_W = (0.855, 0.755)   # its half widths at the foot and the head


def pickup(body=BODY_BLUE, name="GV_Pickup_01"):
    p = props_lib.Prop(name)
    belt = [(-2.70, 1.14), (-2.2, 1.20), (-1.05, 1.22), (2.70, 1.22)]
    hw, roof = 0.97, PICKUP_TOP
    four_wheels(p, 0.9, -1.75, 1.7, 0.38, 0.28)
    for s in (-1, 1):
        wheel_liner(p, s * 0.70, s * (hw - 0.05), -1.75, 0.38, 0.48, 0.52)
        wheel_liner(p, s * 0.70, s * (hw - 0.05), 1.70, 0.38, 0.48, 0.52)
    span(p, BLK, -0.45, 0.45, -2.5, 2.55, 0.34, 0.46)
    for s in (-1, 1):
        _pickup_side(p, body, s, hw, belt)
    _pickup_front(p, body, hw, belt)
    _pickup_cabin(p, body)
    _pickup_bed(p, body, hw)
    with tag(p, "roof"):
        hexa(p, body, [(-0.84, -0.73, roof), (0.84, -0.73, roof), (0.84, 1.065, roof), (-0.84, 1.065, roof)],
             [(-0.76, -0.62, roof + 0.025), (0.76, -0.62, roof + 0.025), (0.76, 0.98, roof + 0.025), (-0.76, 0.98, roof + 0.025)])
    for x in (-0.25, 0.0, 0.25):
        span(p, AMBER, x - 0.04, x + 0.04, -0.66, -0.60, roof + 0.02, roof + 0.045)
    _roof_rails(p, body, 0.84, -0.73, 1.065, roof, 0.0275)
    FACTS[name][CEILING] = roof
    return p


def _pickup_side(p, body, s, hw, belt):
    side = "L" if s > 0 else "R"
    side_body(p, body, s * hw, -2.70, -0.93 - DOOR_R - GAP, 0.52, belt, arch=(-1.75, 0.38, 0.48))
    side_body(p, body, s * hw, 0.99, 2.70, 0.52, belt, arch=(1.70, 0.38, 0.48))
    for yc in (-1.75, 1.70):
        inner = arch_points(yc, 0.38, 0.47, 0.54, yc - 0.6, yc + 0.6, n=6)[1:-1]
        outer = arch_points(yc, 0.38, 0.515, 0.54, yc - 0.6, yc + 0.6, n=6)[1:-1]
        for k in range(len(inner) - 1):
            prism(p, BLK, [inner[k], inner[k + 1], outer[k + 1], outer[k]], s * (hw - 0.01), s * (hw + 0.025))
    for ya, yb in ((-2.69, -0.97), (0.99, 2.69)):
        crease(p, body, s, hw, shoulder(belt, ya, yb))
    span(p, BLK, s * 0.84, s * 1.04, -1.20, 1.10, 0.36, 0.43)
    for y in (-0.8, 0.7):
        span(p, DARK, s * 0.44, s * 0.88, y - 0.04, y + 0.04, 0.37, 0.41)
    span(p, BLK, s * 0.85, s * 0.95, -1.0, 0.99, 0.425, 0.5195)
    x_low, x_high, top = hw - 0.05, hw - 0.145, PICKUP_TOP - 0.05

    def paint(p, s, x_out, y0, y1):
        crease(p, body, s, abs(x_out), shoulder(belt, y0 + 0.02, y1 - 0.02))
    door(p, f"{FRONT_DOOR}{side}", s, body, (s * 0.94, -0.93, 0.89), [(-0.93, 0.52), (-0.008, 0.52)], belt,
         (x_low, x_high, top, (-0.89, -0.64, -0.06, -0.06)), mirror_at=(BLK, 0.955, -0.84, 1.12), extra=paint)
    door(p, f"Door_R{side}", s, body, (s * 0.94, 0.06, 0.89), [(0.06, 0.52), (0.985, 0.52)], belt,
         (x_low, x_high, top, (0.12, 0.12, 0.928, 0.953)), extra=paint)
    screen_pillar(p, body, s, PICKUP_SCREEN, PICKUP_SCREEN_W, ((x_low, -0.89, interp(belt, -0.89)), (x_high, -0.64, top)), 0.04)
    side_body(p, body, s * hw, 0.06 - DOOR_R - GAP - 0.03, 0.06 - DOOR_R - GAP, 0.51, belt)
    _rod(p, BLK, (s * 0.82, 0.01, 0.50), (s * 0.82, 0.01, 1.22), 0.06)
    _rod(p, BLK, (s * 0.825, 0.01, 1.21), (s * 0.73, 0.01, PICKUP_TOP), 0.05)
    post = [(0.965, 0.989, 1.215), (0.965, 1.065, 1.215), (0.84, 1.065, PICKUP_TOP), (0.84, 0.956, PICKUP_TOP)]
    hexa(p, body, [(s * x, y, z) for x, y, z in post], [(s * (x - 0.06), y, z) for x, y, z in post])
    belt_strap(p, s, (0.783, 0.01, 0.62), (0.757, 0.01, 1.50))
    if s > 0:
        inlay(p, s, hw, fuel_flap(body, 2.30, 0.92))


def _pickup_front(p, body, hw, belt):
    for s in (-1, 1):
        for ya, yb in ((-2.694, -2.2), (-2.2, -1.06)):
            slope(p, body, s * 0.735, s * (hw - 0.04), (ya, interp(belt, ya) - 0.002), (yb, interp(belt, yb) - 0.002), 0.04)
    _hood_cowl(p, body, -1.075, interp(belt, -1.075), 0.727)
    _pickup_hood(p, body, belt)
    span(p, body, -hw + 0.061, hw - 0.061, -2.70, -2.62, 0.62, 1.105)
    span(p, TRIM, -0.55, 0.55, -2.712, -2.69, 0.74, 1.095)
    grille(p, 0.48, -2.718, 0.77, 1.065, bars=4)
    span(p, body, -0.07, 0.07, -2.745, -2.729, 0.87, 0.97)
    for z in (0.83, 1.015):
        lamps_front(p, 0.70, -2.70, z, w=0.14, h=0.11)
    bumper(p, hw + 0.012, -2.695, -1, 0.53, 0.70)
    plate(p, BLK, -0.45, 0.45, -2.772, 0.58, 0.65, -1)
    span(p, BLK, -0.85, 0.85, -2.70, -2.55, 0.42, 0.53)
    _pickup_engine(p, body, belt)


def _pickup_hood(p, body, belt):
    pivot = (0, -1.075, interp(belt, -1.075) - LID_R)
    for s in (-1, 1):
        hinge_bracket(p, s * 0.6926, s * 0.72, pivot)
    with p.part("Hood", pivot=pivot, kind=HINGE, axis="x", limit=-60.0):
        hinge(p, "Hood", "x", pivot, LID_R, 1.36, (-0.5, 0.5), body)
        for ya, yb in ((-2.70, -2.2), (-2.2, -1.075)):
            for s in (-1, 1):
                rings = [[(0.0, y, z + 0.012 * up), (s * 0.36, y, z + 0.042 * up), (s * 0.727, y, z), (s * 0.727, y, z - 0.03),
                          (0.0, y, z - 0.018)] for y, z, up in ((ya, interp(belt, ya), 1), (yb, interp(belt, yb), int(yb < -1.5)))]
                hexa(p, body, rings[0], rings[1])
        under_frame(p, 0.66, belt[:2] + [(-1.075, interp(belt, -1.075))], 0.016, ends=(0.09, 0.25))
        for s in (-1, 1):
            hinge_arm(p, s * 0.692, pivot, -1.27, interp(belt, -1.27) - 0.035)


def _pickup_engine(p, body, belt):
    at = (0.0, -1.72, 0.40)
    engine_bay(p, body, 0.72, -2.62, -1.31, 0.55, belt)
    span(p, DARK, -0.735, 0.735, -1.29, -1.055, 1.095, 1.12)
    with tag(p, ENGINE):
        engines.place(p, "v8", at, scale=V8_SIZE)
        bay_fittings(p, 0.72, -2.30, -1.31, 0.55, interp(belt, -1.7))
        engines.radiator(p, (0, -2.45, 0.548), 1.00, 0.54)
        engines.battery(p, (0.56, -2.24, 0.82))
        span(p, DARK, 0.42, 0.72, -2.36, -2.12, 0.79, 0.822)
        engines.hose(p, [(0.25, -2.43, 1.07), (0.14, -2.22, 1.06), (0.08, -2.04, 0.96)], 0.07)
    exhaust_run(p, engines.outlet("v8", at, scale=V8_SIZE), 0.31, 2.66, 0.52)


def _pickup_cabin(p, body):
    floor, hip_z, top = PICKUP_FLOOR, PICKUP_HIP, PICKUP_TOP
    span(p, FLOOR, -0.895, 0.895, -1.31, 1.03, floor - 0.02, floor)
    y_front, y_rear, x = -0.36, 0.60, 0.45
    with tag(p, CABIN_TAG):
        dashboard(p, 0.874, -1.056, -0.892, hip_z, -x, PICKUP_SCREEN)
        steering_wheel(p, (x, -0.76, hip_z + 0.31), 0.165, (x, -0.90, hip_z + 0.21))
        pedals(p, x, -1.31, floor)
        for s in (-1, 1):
            bucket_seat(p, (s * x, y_front, hip_z), floor, 0.48, 0.70, width=0.56)
        rear = [(k * x, y_rear, hip_z) for k in (1, 0, -1)]
        bench_seat(p, rear, floor, 0.46, 0.0, 0.78, base_from=-0.19)
        span(p, CABIN, -0.09, 0.09, -0.75, -0.1, floor - 0.002, hip_z - 0.09)
    for n, hip in enumerate([(x, y_front, hip_z), (-x, y_front, hip_z)] + rear, 1):
        seat_mark(p, n, hip)
    span(p, body, -0.945, 0.945, 1.02, 1.065, 0.50, 1.20)
    for x0, x1 in ((-0.86, -0.5), (0.5, 0.86)):
        span(p, body, x0, x1, 1.02, 1.06, 1.195, top)
    span(p, BLK, -0.505, 0.505, 1.023, 1.053, 1.196, 1.23)
    p.poly(GLASS, [(-0.5, 1.04, 1.22), (0.5, 1.04, 1.22), (0.5, 1.04, top - 0.04), (-0.5, 1.04, top - 0.04)], facing=(0, 1, 0))
    span(p, body, -0.505, 0.505, 1.02, 1.06, top - 0.045, top)
    pane(p, *PICKUP_SCREEN_W, *PICKUP_SCREEN, -1)


def _pickup_bed(p, body, hw):
    span(p, DARK, -0.912, 0.912, 1.07, 2.617, 0.79, 0.83)
    for x in (-0.55, -0.18, 0.18, 0.55):
        span(p, BLK, x - 0.03, x + 0.03, 1.11, 2.55, 0.828, 0.833)
    span(p, body, -0.915, 0.915, 1.068, 1.11, 0.82, 1.20)
    for s in (-1, 1):
        span(p, BLK, s * 0.895, s * (hw + 0.005), 1.07, 2.705, 1.212, 1.245)
        span(p, BLK, s * 0.895, s * (hw + 0.008), 2.66, 2.71, 0.88, 1.12)
        plate(p, RED, s * 0.90, s * (hw + 0.012), 2.718, 0.90, 1.10, 1)
    with p.part("Tailgate", pivot=(0, 2.66, 0.79), kind=HINGE, axis="x", limit=-88.0):
        hinge(p, "Tailgate", "x", (0, 2.66, 0.79), 0.04, 1.77, (-0.65, 0.65), body)
        span(p, body, -0.885, 0.885, 2.62, 2.70, 0.79, 1.215)
        span(p, BLK, -0.6, 0.6, 2.698, 2.708, 0.90, 1.07)
        span(p, TRIM, -0.14, 0.14, 2.70, 2.725, 1.09, 1.13)
    span(p, body, -hw + 0.02, hw - 0.02, 2.62, 2.695, 0.52, 0.79 - 0.04 - GAP)
    span(p, TRIM, -hw - 0.006, hw + 0.006, 2.72, 2.86, 0.46, 0.62)
    for x in (-0.6, 0.6):
        span(p, DARK, x - 0.05, x + 0.05, 2.66, 2.73, 0.50, 0.58)
    plate(p, WHITE, -0.2, 0.2, 2.866, 0.49, 0.59, 1)
    span(p, DARK, -0.06, 0.06, 2.84, 3.04, 0.48, 0.54)
    p.cyl(TRIM, (0, 3.05, 0.565), 0.04, 0.06, n=8)
    flat_spare(p, (0, 2.22, 0.69), 0.36, 0.20)
    span(p, DARK, -0.03, 0.03, 2.19, 2.25, 0.58, 0.80)                # the winch bolt that holds it up to the bed
    driveline(p, -1.55, 1.40, 1.70, 0.30, 0.38)
    mark(p, CARGO, CARGO_1, (0, 1.86, 0.833), (1.78, 1.50, 0.45))


# ===== ambulance ==================================================================================================================
AMBULANCE_SCREEN = ((-1.975, 1.305), (-1.56, 2.07))
AMBULANCE_SCREEN_W = (0.90, 0.86)
CAB_WINDOW_W = (0.935, 0.89)        # the cab door window's half widths at the belt and the top


def ambulance(body="paint_white", name="GV_Ambulance_White_01"):
    p = props_lib.Prop(name)
    belt = [(-2.78, 1.14), (-2.0, 1.30), (-0.9, 1.30)]
    hw, floor = 0.98, 0.55
    hip_z = floor + SEAT_DROP
    four_wheels(p, 0.9, -1.75, 1.75, 0.36, 0.28)
    span(p, BLK, -0.45, 0.45, -2.6, 2.6, 0.33, 0.47)
    for s in (-1, 1):
        _ambulance_cab_side(p, body, s, hw, belt)
        _ambulance_box_side(p, body, s, hw)
        _ambulance_paint(p, body, s, hw)
    _truck_front(p, body, hw, belt, _ambulance_face)
    _ambulance_cab(p, body, floor, hip_z)
    _ambulance_box(p, body)
    _ambulance_rear(p, body)
    FACTS[name][CEILING] = 2.38
    driveline(p, -1.60, 1.45, 1.75, 0.30, 0.36)
    return p


def _cab_side(p, body, s, hw, belt, top=2.38, extra=None):
    side = "L" if s > 0 else "R"
    side_body(p, body, s * hw, -2.78, -1.874 - DOOR_R - GAP, 0.50, belt, arch=(-1.75, 0.36, 0.45), drop=0.18)
    arc = [(-1.75 + 0.46 * math.cos(math.radians(a)), 0.36 + 0.46 * math.sin(math.radians(a))) for a in (104, 85, 65, 45, 25, 13)]
    door(p, f"{FRONT_DOOR}{side}", s, body, (s * (hw - DOOR_R), -1.874, 0.755), [(-1.874, arc[0][1])] + arc + [(-0.93, 0.47)], belt,
         (CAB_WINDOW_W[0], CAB_WINDOW_W[1], 1.98, (-1.72, -1.38, -0.97, -0.97)), limit=70.0,
         mirror_at=(BLK, 0.97, -1.80, 1.18), extra=extra, sides=8)
    belt_strap(p, s, (0.893, -0.912, 0.70), (0.893, -0.912, 1.68))
    prism(p, body, [(-1.30, 0.34), (-0.915, 0.34), (-0.915, 0.4695), (-1.28, 0.4695)], s * 0.90, s * 0.975)
    span(p, BLK, s * 0.80, s * 1.0, -1.26, -0.92, 0.30, 0.345)
    for y in (-1.20, -0.98):                                          # the step's irons, off the chassis
        span(p, DARK, s * 0.43, s * 0.81, y - 0.025, y + 0.025, 0.332, 0.346)
    screen_pillar(p, body, s, AMBULANCE_SCREEN, AMBULANCE_SCREEN_W, ((CAB_WINDOW_W[0], -1.72, interp(belt, -1.72)), (CAB_WINDOW_W[1], -1.38, 1.98)), 0.06)
    span(p, body, s * 0.90, s * hw, -0.918, -0.857, 0.46, top - 0.02)
    span(p, body, s * 0.86, s * 0.94, -1.58, -0.89, 2.0025, 2.13)


def _ambulance_paint(p, body, s, hw):
    """The stripe on a side of the box, and on the left the filler flap under it. (The word is cut into the band above the windows.)"""
    stripe = rect(-0.85, 2.68, 0.82, 0.945)
    marks = [(stripe, [(RED, stripe, [])])]
    if s > 0:
        marks.append(fuel_flap(body, 2.45, 0.70))
    inlay(p, s, hw, *marks)


def _cab_stripe(p, s, x_out, y0, y1):
    stripe = rect(y0 + 0.004, y1 - 0.004, 0.82, 0.945)
    inlay(p, s, abs(x_out), (stripe, [(RED, stripe, [])]))


def _ambulance_cab_side(p, body, s, hw, belt):
    """A cab side with the box's stripe carried on over the pillar, the door and the wing."""
    _cab_side(p, body, s, hw, belt, extra=_cab_stripe)
    for x, y0, y1 in ((hw, -0.914, -0.861), (hw, -2.775, -1.874 - DOOR_R - GAP - 0.004)):
        stripe = rect(y0, y1, 0.82, 0.945)
        inlay(p, s, x, (stripe, [(RED, stripe, [])]))


def _ambulance_box_side(p, body, s, hw):
    low = arch_points(1.75, 0.36, 0.45, 0.45, -0.858, 2.69)
    prism(p, body, low + [(2.69, 1.05), (-0.858, 1.05)], s * (hw - 0.06), s * hw)
    span(p, body, s * (hw - 0.06), s * hw, -0.858, 2.69, 1.05, 1.62)
    w0, w1 = (-0.25, 0.45) if s > 0 else (-0.80, -0.18)           # the kerb side's window is ahead of the seats' head pads
    span(p, body, s * (hw - 0.06), s * hw, -0.858, w0, 1.62, 2.02)
    span(p, body, s * (hw - 0.06), s * hw, w1, 2.69, 1.62, 2.02)
    import rescue_parts                                          # (it builds on this module, so it is taken when it is wanted)
    rescue_parts.panel(p, body, "+x" if s > 0 else "-x", s * hw, -0.858, 2.69, 2.02, 2.38, deep=0.06,
                       text=rescue_parts.US["words"]["ambulance"], ink=RED, h=0.22, foot=2.05)
    quad = [(s * (hw - 0.03), y, z) for y, z in ((w0, 1.623), (w1, 1.623), (w1, 2.017), (w0, 2.017))]
    frame(p, BLK, quad, 0.04)
    p.poly(GLASS, quad, facing=(s, 0, 0))
    span(p, DARK, s * 0.73, s * 0.925, 1.28, 2.22, BOX_FLOOR, 0.86)
    for y in (-0.4, 2.3):
        span(p, AMBER, s * hw, s * (hw + 0.02), y - 0.09, y + 0.09, 2.17, 2.28)


def _ambulance_face(p):
    grille(p, 0.50, -2.785, 0.72, 1.00, bars=4)
    lamps_front(p, 0.70, -2.78, 0.92, w=0.24, h=0.16)


def _truck_front(p, body, hw, belt, face):
    """The short nose of a cab-over-engine chassis: wings, hood, a diesel under it; face(p) adds the grille and lamps."""
    for s in (-1, 1):
        for ya, yb in ((-2.774, -2.0),):
            slope(p, body, s * 0.735, s * (hw - 0.04), (ya, interp(belt, ya) - 0.002), (yb, interp(belt, yb) - 0.012), 0.045)
    _hood_cowl(p, body, -2.015, interp(belt, -2.015), 0.727)
    pivot = (0, -2.015, interp(belt, -2.015) - LID_R)
    for s in (-1, 1):
        hinge_bracket(p, s * 0.6926, s * 0.72, pivot, top=0.024)
    with p.part("Hood", pivot=pivot, kind=HINGE, axis="x", limit=-60.0):
        hinge(p, "Hood", "x", pivot, LID_R, 1.36, (-0.5, 0.5), body)
        under_frame(p, 0.66, [(-2.78, interp(belt, -2.78)), (-2.015, interp(belt, -2.015))], 0.016, ends=(0.09, 0.25))
        for s in (-1, 1):
            hinge_arm(p, s * 0.692, pivot, -2.21, interp(belt, -2.21) - 0.035, drop=0.032)
        a, b = (-2.78, interp(belt, -2.78)), (-2.015, interp(belt, -2.015))
        for s in (-1, 1):
            rings = [[(0.0, y, z + 0.03 * up), (s * 0.727, y, z), (s * 0.727, y, z - 0.03), (0.0, y, z - 0.012)]
                     for (y, z), up in ((a, 1), (b, 0))]
            hexa(p, body, rings[0], rings[1])
    span(p, body, -hw + 0.061, hw - 0.061, -2.78, -2.72, 0.62, 1.105)
    face(p)
    span(p, TRIM, -hw - 0.02, hw + 0.02, -2.85, -2.68, 0.46, 0.66)
    span(p, BLK, -0.85, 0.85, -2.80, -2.66, 0.38, 0.47)
    at, size = (0.0, -2.34, 0.43), (1.30, 1.05, 1.15)
    engine_bay(p, body, 0.72, -2.72, -2.0, 0.50, belt)
    with tag(p, ENGINE):
        engines.place(p, engines.DIESEL, at, scale=size)
        bay_fittings(p, 0.72, -2.60, -2.0, 0.50, interp(belt, -2.34))
        engines.radiator(p, (0, -2.66, 0.498), 0.94, 0.56)
        engines.battery(p, (0.54, -2.50, 0.68))
        span(p, DARK, 0.38, 0.72, -2.62, -2.38, 0.65, 0.682)
        engines.hose(p, [(-0.28, -2.64, 1.02), (-0.15, -2.56, 1.06), (0.0, -2.52, 1.0)])
        span(p, BLUE, -0.701, -0.50, -2.18, -2.03, 0.82, 0.98)
    exhaust_run(p, engines.outlet(engines.DIESEL, at, scale=size), 0.30, 2.84, 0.62)


def _truck_cab(p, floor, hip_z):
    """The inside of that cab: floor, dash, wheel on the left (+X), pedals, two seats and the windscreen."""
    span(p, FLOOR, -0.912, 0.912, -1.97, -0.875, floor - 0.035, floor)
    for s in (-1, 1):
        span(p, CABIN, s * 0.74, s * 0.90, -1.975, -1.33, floor - 0.002, 0.87)
    y_seat, x = -1.33, 0.46
    with tag(p, CABIN_TAG):
        dashboard(p, 0.893, -1.978, -1.842, hip_z, -x, AMBULANCE_SCREEN)
        steering_wheel(p, (x, -1.72, hip_z + 0.35), 0.18, (x, -1.83, hip_z + 0.25))
        pedals(p, x, -1.975, floor)
        for s in (-1, 1):
            bucket_seat(p, (s * x, y_seat, hip_z), floor, 0.58, 0.95, width=0.56)
    for n, s in ((1, 1), (2, -1)):
        seat_mark(p, n, (s * x, y_seat, hip_z))
    pane(p, *AMBULANCE_SCREEN_W, *AMBULANCE_SCREEN, -1)


AMBULANCE_FRONT_LAMPS = (("R", -0.55, -0.11, RED, "red", 0.05), ("L", 0.11, 0.55, RED, "red", 0.05),
                         ("C", -0.09, 0.09, TRIM, "cool", 0.03))
AMBULANCE_REAR_LAMPS = (("Rear_R", -0.76, -0.46, RED, "red", 0.05), ("Rear_L", 0.46, 0.76, RED, "red", 0.05),
                        ("Rear_C", -0.13, 0.13, AMBER, "amber", 0.05))


def _ambulance_cab(p, body, floor, hip_z):
    _truck_cab(p, floor, hip_z)
    with tag(p, "roof"):
        hexa(p, body, [(-0.91, -1.60, 2.06), (0.91, -1.60, 2.06), (0.91, -1.555, 2.13), (-0.91, -1.555, 2.13)],
             [(-0.95, -1.22, 2.38), (0.95, -1.22, 2.38), (0.95, -1.19, 2.42), (-0.95, -1.19, 2.42)])
        span(p, body, -0.975, 0.975, -1.22, 2.75, 2.38, 2.43)
    for s in (-1, 1):
        prism(p, body, [(-1.58, 2.13), (-0.90, 2.13), (-0.90, 2.385), (-1.22, 2.385)], s * 0.90, s * 0.945)
    _ambulance_lamps(p)


def _ambulance_lamps(p):
    """US ambulance lamps: red with a clear one between them in front, two red and an amber along the roof's rear edge."""
    for side, x0, x1, colour, glow, strength in AMBULANCE_FRONT_LAMPS:
        _roof_lamp(p, side, (x0, x1), (-1.12, -0.92), colour, glow, strength)
    for side, x0, x1, colour, glow, strength in AMBULANCE_REAR_LAMPS:
        _roof_lamp(p, side, (x0, x1), (2.55, 2.72), colour, glow, strength)


def _roof_lamp(p, side, across, along, colour, glow, strength):
    """One lamp standing on the box's roof, with its light just above it."""
    x, y = sum(across) / 2, sum(along) / 2
    with lamp.node(p, side, (x, y, 2.43)):
        span(p, colour, *across, *along, 2.43, 2.52)
    lamp.marker(p, "Roof", side, (x, y, 2.55), glow, 1.0, strength)


def _ambulance_box(p, body):
    z = BOX_FLOOR
    span(p, FLOOR, -0.925, 0.925, -0.875, 2.705, z - 0.04, z)
    span(p, body, -0.92, 0.92, -0.905, -0.865, z - 0.039, 1.55)
    for x0, x1 in ((-0.92, -0.35), (0.35, 0.92)):
        span(p, body, x0, x1, -0.90, -0.868, 1.545, 2.38)
    span(p, body, -0.355, 0.355, -0.90, -0.868, 2.0, 2.38)
    p.poly(GLASS, [(-0.35, -0.884, 1.55), (0.35, -0.884, 1.55), (0.35, -0.884, 2.0), (-0.35, -0.884, 2.0)], facing=(0, 1, 0))
    hip_z = z + SEAT_DROP
    seat = hip_z - CUSHION_DROP
    with tag(p, CABIN_TAG):
        span(p, CUSHION, -0.90, -0.42, -0.45, 1.32, seat - 0.12, seat)
        span(p, CABIN, -0.921, -0.50, -0.43, 1.30, z - 0.002, seat - 0.11)
        span(p, CUSHION, -0.921, -0.875, -0.45, 1.32, seat - 0.002, hip_z + 0.55)
        span(p, CUSHION, -0.921, -0.87, -0.12, 0.12, hip_z + 0.62, hip_z + 0.95)
        span(p, CUSHION, -0.921, -0.87, 0.73, 0.97, hip_z + 0.62, hip_z + 0.95)
        _stretcher(p, z)
        _cabinets(p, z)
        span(p, WHITE, -0.921, -0.66, 1.75, 2.55, 1.72, 2.20)
        band = rect(2.05, 2.25, 1.92, 1.99)
        inlay(p, 1, -0.66, (band, [(RED, band, [])]))
        span(p, TRIM, -0.02, 0.02, -0.5, 2.3, 2.33, 2.381)
    for n, y in ((3, 0.0), (4, 0.86)):
        seat_mark(p, n, (-0.72, y, hip_z), facing=90)
        lap_strap(p, -0.86, -0.43, y + 0.09, y + 0.125, seat + 0.001)
        span(p, BLK, -0.60, -0.54, y - 0.13, y - 0.09, seat - 0.002, seat + 0.022)
    mark(p, "slots", "Stretcher_1", (0.24, 0.70, 1.04), (0.55, 1.85, 0.5))
    mark(p, CARGO, CARGO_1, (-0.31, 2.02, z), (0.84, 1.30, 1.00))


def _stretcher(p, z):
    for y in (0.34, 1.45):                                           # clear of the feet of whoever sits in Seat_3
        for x in (0.02, 0.46):
            _rod(p, TRIM, (x, y, z - 0.005), (x, y + 0.12, 0.90), 0.035)
    span(p, TRIM, -0.04, 0.52, -0.26, 1.66, 0.88, 0.93)
    span(p, BODY_BLUE, -0.02, 0.50, -0.22, 1.62, 0.925, 1.01)
    span(p, WHITE, 0.04, 0.44, -0.20, 0.14, 1.005, 1.08)
    for y in (0.55, 1.15):
        span(p, BLK, -0.028, 0.508, y - 0.03, y + 0.03, 0.96, 1.018)


def _cabinets(p, z):
    """On the driver's-side wall: an upper cupboard with two doors that open, over a counter of drawers."""
    face, back = 0.655, 0.921
    y0, y1, z0, z1 = 0.55, 1.95, 1.66, 2.22
    for za, zb in ((z0 - 0.02, z0), (z1, z1 + 0.02)):
        span(p, CABIN, face, back, y0 - 0.02, y1 + 0.02, za, zb)
    for y in (y0 - 0.02, y1):
        span(p, CABIN, face, back, y - (0.012 if y > y0 else 0.0), y + (0.032 if y < y0 else 0.02), z0 - 0.001, z1 + 0.001)
    span(p, DARK, back - 0.012, back, y0, y1, z0, z1)
    span(p, TRIM, face + 0.02, back - 0.011, y0, y1, 1.93, 1.945)
    for y, colour in ((0.70, RED), (0.98, WHITE), (1.42, BODY_BLUE), (1.72, WHITE)):
        span(p, colour, 0.72, 0.88, y - 0.09, y + 0.09, 1.944, 2.07)
        span(p, WHITE, 0.72, 0.88, y - 0.08, y + 0.08, z0 - 0.001, z0 + 0.11)
    hx, radius = face - GAP - 0.012, 0.012
    for n, (hy, way) in enumerate(((y0, 1), (y1, -1)), 1):
        role, pivot = f"CabinetDoor_{n}", (hx, hy, (z0 + z1) / 2)
        with p.part(role, pivot=pivot, kind=HINGE, axis="z", limit=95.0 * way):
            hinge(p, role, "z", pivot, radius, z1 - z0, (-0.18, 0.18), CABIN)
            far = hy + way * ((y1 - y0) / 2 - 0.003)
            span(p, CABIN, hx - radius, hx + radius, hy, far, z0 + 0.003, z1 - 0.003)
            span(p, TRIM, hx - radius - 0.014, hx - radius + 0.001, far - way * 0.09, far - way * 0.05, 1.86, 2.02)
    span(p, CABIN, 0.62, back, 1.20, 2.55, z - 0.002, 1.02)
    span(p, TRIM, 0.61, back, 1.19, 2.56, 1.018, 1.045)
    for y in (1.43, 1.875, 2.32):
        for h in (0.70, 0.88):
            span(p, DARK, 0.612, 0.621, y - 0.2, y + 0.2, h - 0.004, h + 0.004)
            span(p, TRIM, 0.604, 0.621, y - 0.06, y + 0.06, h + 0.04, h + 0.065)
    mark(p, CARGO, "Cargo_2", (0.79, 1.25, z0), (0.24, 1.30, 0.26))


def _ambulance_rear(p, body):
    z = BOX_FLOOR
    for s in (-1, 1):
        side = "L" if s > 0 else "R"
        span(p, body, s * (0.935 + 0.021 + GAP), s * 0.98, 2.685, 2.734, z - 0.04, 2.39)
        span(p, BLK, s * 0.90, s * 0.978, 2.688, 2.704, z - 0.04, 2.39)          # the return behind the hinge edge
        with p.part(f"RearDoor_{side}", pivot=(s * 0.935, 2.729, 1.45), kind=HINGE, axis="z", limit=-100.0 * s):
            hinge(p, f"RearDoor_{side}", "z", (s * 0.935, 2.729, (z - 0.01 + 2.375) / 2), 0.021, 2.385 - z, (-0.6, 0.0, 0.6), body, sides=8)
            span(p, BLK, 0.0, s * 0.008, 2.708, 2.75, z - 0.01, 2.375)           # the seals meet: shut is shut
            span(p, body, s * 0.008, s * 0.935, 2.708, 2.75, z - 0.01, 0.82)     # the stripe is a band of the skin itself
            span(p, RED, s * 0.008, s * 0.90, 2.708, 2.75, 0.82, 0.945)
            span(p, body, s * 0.90, s * 0.935, 2.708, 2.75, 0.82, 0.945)
            span(p, body, s * 0.008, s * 0.935, 2.708, 2.75, 0.945, 1.62)
            for x0, x1 in ((0.008, 0.22), (0.76, 0.935)):
                span(p, body, s * x0, s * x1, 2.708, 2.75, 1.62, 2.10)
            span(p, body, s * 0.008, s * 0.935, 2.708, 2.75, 2.10, 2.375)
            span(p, BLK, s * 0.215, s * 0.765, 2.712, 2.745, 1.612, 1.635)
            span(p, BLK, s * 0.215, s * 0.765, 2.712, 2.745, 2.085, 2.108)
            p.poly(GLASS, [(s * 0.22, 2.73, 1.63), (s * 0.76, 2.73, 1.63), (s * 0.76, 2.73, 2.09), (s * 0.22, 2.73, 2.09)], facing=(0, 1, 0))
            span(p, TRIM, s * 0.06, s * 0.10, 2.748, 2.775, 1.25, 1.45)
            span(p, RED, s * 0.68, s * 0.90, 2.748, 2.765, 1.14, 1.40)
    span(p, body, -0.955, 0.955, 2.71, 2.748, z - 0.075, z - 0.013)         # the sill: no slit under the shut doors
    span(p, TRIM, -0.95, 0.95, 2.64, 2.88, 0.40, 0.52)
    span(p, BLK, -0.97, 0.97, 2.63, 2.70, 0.51, 0.556)
    span(p, WHITE, -0.2, 0.2, 2.876, 2.886, 0.42, 0.50)


# ===== van ========================================================================================================================
VAN_TOP = 2.20                     # the underside of the roof
SLIDE_Y0, SLIDE_Y1 = -0.80, 0.52   # the side door's opening
SLIDE_RUN = 0.85                   # how far it slides: 0.84 m open, and its rear edge stops short of the rear wheel
SLIDE_TOP = 1.98


def van(body="fabric_brown", name="GV_Van_01"):
    p = props_lib.Prop(name)
    belt = [(-2.78, 1.14), (-2.0, 1.30), (-0.9, 1.30)]
    hw, floor = 0.98, 0.55
    four_wheels(p, 0.9, -1.75, 1.75, 0.36, 0.28)
    span(p, BLK, -0.45, 0.45, -2.6, 2.6, 0.33, 0.47)
    for s in (-1, 1):
        _cab_side(p, body, s, hw, belt, top=VAN_TOP + 0.02)
    _van_left(p, body, hw)
    _van_right(p, body, hw)
    _van_side_door(p, body, hw)
    _truck_front(p, body, hw, belt, _van_face)
    _truck_cab(p, floor, floor + SEAT_DROP)
    _van_roof(p, body)
    _van_cargo(p, body)
    _van_rear(p, body)
    driveline(p, -1.60, 1.45, 1.75, 0.30, 0.36)
    FACTS[name][CEILING] = VAN_TOP
    return p


def _van_face(p):
    """A chrome grille frame with three bars and a pair of round lamps each side."""
    span(p, TRIM, -0.48, 0.48, -2.795, -2.775, 0.72, 1.04)
    grille(p, 0.43, -2.80, 0.75, 1.01, bars=3)
    for s in (-1, 1):
        for x in (0.60, 0.79):
            disc(p, TRIM, "y", (s * x, -2.787, 0.91), 0.085, 10, -1, deep=0.012)
            disc(p, LAMP, "y", (s * x, -2.7885, 0.91), 0.062, 10, -1)
        span(p, AMBER, s * 0.60, s * 0.82, -2.79, -2.775, 0.74, 0.80)


def _van_left(p, body, hw):
    """The whole driver's side: one panel over the rear wheel, with two pressed ribs and a fuel flap."""
    low = arch_points(1.75, 0.36, 0.45, 0.45, -0.858, 2.69)
    prism(p, body, low + [(2.69, 1.05), (-0.858, 1.05)], hw - 0.06, hw)
    span(p, body, hw - 0.06, hw, -0.858, 2.69, 1.05, VAN_TOP + 0.02)
    for z in (0.93, 1.78):
        span(p, body, hw - 0.001, hw + 0.012, -0.80, 2.60, z, z + 0.05)
    inlay(p, 1, hw, fuel_flap(body, -0.62, 0.83))


def _van_right(p, body, hw):
    """The kerb side: the door opening, the panel behind it, and the three rails the sliding door rides on."""
    low = arch_points(1.75, 0.36, 0.45, 0.45, SLIDE_Y1, 2.69)
    prism(p, body, low + [(2.69, 1.05), (SLIDE_Y1, 1.05)], -hw + 0.06, -hw)
    span(p, body, -hw, -hw + 0.06, SLIDE_Y1, 2.69, 1.05, VAN_TOP + 0.02)
    span(p, body, -hw, -hw + 0.06, -0.858, SLIDE_Y0, BOX_FLOOR - 0.04, SLIDE_TOP)
    span(p, body, -hw, -hw + 0.06, -0.858, SLIDE_Y1, SLIDE_TOP, VAN_TOP + 0.02)
    span(p, body, -hw, -hw + 0.06, -0.858, SLIDE_Y1, 0.45, BOX_FLOOR - 0.041)
    for z, y0, y1 in ((SLIDE_TOP + 0.02, SLIDE_Y0, 1.95), (1.20, SLIDE_Y1 + 0.02, 1.95), (0.50, SLIDE_Y0, 1.95)):
        span(p, TRIM, -hw - 0.0054, -hw + 0.001, y0, y1, z, z + 0.035)


def _van_side_door(p, body, hw):
    """Outside the skin, so that it can run back along it; its back face stands on the rails."""
    x_in, x_out = -hw - 0.006, -hw - 0.045
    y0, y1 = SLIDE_Y0 - 0.01, SLIDE_Y1 + 0.01
    with p.part("SideDoor", pivot=(x_in, y0, 0.50), kind="slide", axis="y", limit=SLIDE_RUN):
        span(p, body, x_in, x_out, y0, y1, 0.49, SLIDE_TOP + 0.06)
        for z in (0.93, 1.78):
            span(p, body, x_out + 0.001, x_out - 0.012, y0 + 0.05, y1 - 0.05, z, z + 0.05)
        span(p, BLK, x_out + 0.001, x_out - 0.02, y0 + 0.08, y0 + 0.24, 1.20, 1.25)
        low, high, front, back = 0.491, SLIDE_TOP + 0.059, y0 + 0.001, y1 - 0.001
        for ya, yb, za, zb in ((front, front + 0.018, low, high), (back - 0.018, back, low, high),
                               (front, back, high - 0.018, high), (front, back, low, low + 0.018)):
            span(p, BLK, x_out + 0.001, x_out - 0.006, ya, yb, za, zb)     # a hair inside the door's edges: no shared faces


def _van_roof(p, body):
    z = VAN_TOP
    with tag(p, "roof"):
        hexa(p, body, [(-0.91, -1.60, 2.06), (0.91, -1.60, 2.06), (0.91, -1.555, 2.11), (-0.91, -1.555, 2.11)],
             [(-0.95, -1.22, z), (0.95, -1.22, z), (0.95, -1.19, z + 0.05), (-0.95, -1.19, z + 0.05)])
        span(p, body, -0.975, 0.975, -1.22, 2.75, z, z + 0.05)
    for s in (-1, 1):
        prism(p, body, [(-1.58, 2.11), (-0.90, 2.11), (-0.90, z + 0.005), (-1.22, z + 0.005)], s * 0.90, s * 0.945)
        for y in (-0.9, 0.4, 1.7):
            span(p, TRIM, s * 0.78, s * 0.84, y, y + 0.7, z + 0.048, z + 0.072)


def _van_cargo(p, body):
    z = BOX_FLOOR
    span(p, FLOOR, -0.925, 0.925, -0.875, 2.705, z - 0.04, z)
    for x in (-0.6, -0.3, 0.0, 0.3, 0.6):
        span(p, BLK, x - 0.02, x + 0.02, -0.82, 2.66, z - 0.002, z + 0.008)
    for s in (-1, 1):
        span(p, DARK, s * 0.66, s * 0.925, 1.30, 2.20, z - 0.002, 0.90)
        span(p, "wood_light", s * 0.895, s * 0.922, 0.60, 2.65, 1.18, 1.34)
    span(p, body, -0.92, 0.92, -0.90, -0.865, z - 0.039, 1.35)
    for x in (-0.91, -0.46, 0.0, 0.46, 0.91):
        _rod(p, DARK, (x, -0.882, 1.34), (x, -0.882, VAN_TOP), 0.025)
    for h in (1.62, 1.91):
        _rod(p, DARK, (-0.92, -0.882, h), (0.92, -0.882, h), 0.02)
    spare_wheel(p, (0.81, 1.75, 1.239), 0.34, 0.18, -1)                # standing on the wheel box, strapped to the wall
    wheel_strap(p, (0.81, 1.75, 1.239), 0.34, 0.18, 0.925)
    mark(p, CARGO, CARGO_1, (-0.30, 1.92, z + 0.008), (0.70, 1.40, 1.20))
    mark(p, CARGO, "Cargo_2", (0.33, 1.92, z + 0.008), (0.56, 1.40, 1.20))
    mark(p, CARGO, "Cargo_3", (0.20, 0.30, z + 0.008), (1.30, 1.70, 1.20))


def _van_rear(p, body):
    z, top = BOX_FLOOR, VAN_TOP
    for s in (-1, 1):
        side = "L" if s > 0 else "R"
        span(p, body, s * (0.935 + 0.021 + GAP), s * 0.98, 2.685, 2.734, z - 0.04, top + 0.015)
        span(p, BLK, s * 0.90, s * 0.978, 2.688, 2.704, z - 0.04, top + 0.015)          # the return behind the hinge edge
        with p.part(f"RearDoor_{side}", pivot=(s * 0.935, 2.729, 1.45), kind=HINGE, axis="z", limit=-100.0 * s):
            hinge(p, f"RearDoor_{side}", "z", (s * 0.935, 2.729, (z - 0.01 + top - 0.005) / 2), 0.021, top + 0.005 - z, (-0.55, 0.0, 0.55), body)
            span(p, BLK, 0.0, s * 0.008, 2.708, 2.75, z - 0.01, top - 0.005)      # the seals meet: shut is shut
            span(p, body, s * 0.008, s * 0.935, 2.708, 2.75, z - 0.01, 1.55)
            for x0, x1 in ((0.008, 0.22), (0.76, 0.935)):
                span(p, body, s * x0, s * x1, 2.708, 2.75, 1.55, 1.95)
            span(p, body, s * 0.008, s * 0.935, 2.708, 2.75, 1.95, top - 0.005)
            span(p, BLK, s * 0.215, s * 0.765, 2.712, 2.745, 1.542, 1.565)
            span(p, BLK, s * 0.215, s * 0.765, 2.712, 2.745, 1.935, 1.958)
            p.poly(GLASS, [(s * 0.22, 2.73, 1.56), (s * 0.76, 2.73, 1.56), (s * 0.76, 2.73, 1.94), (s * 0.22, 2.73, 1.94)], facing=(0, 1, 0))
            span(p, TRIM, s * 0.06, s * 0.10, 2.748, 2.775, 1.20, 1.40)
            span(p, RED, s * 0.68, s * 0.90, 2.748, 2.765, 1.08, 1.34)
    span(p, TRIM, -0.95, 0.95, 2.64, 2.88, 0.40, 0.52)
    span(p, BLK, -0.97, 0.97, 2.63, 2.70, 0.51, 0.556)
    span(p, WHITE, -0.2, 0.2, 2.876, 2.886, 0.42, 0.50)


# ===== motorcycle =================================================================================================================
def motorcycle(body="cloth_red", name="GV_Motorcycle_01"):
    p = props_lib.Prop(name)
    wheel_r = 0.32
    for role, y, w in (("Wheel_Front", -0.7, 0.12), ("Wheel_Rear", 0.7, 0.155)):
        _moto_wheel(p, role, y, wheel_r, w)
    _moto_frame(p)
    _moto_body(p, body)
    at = (0.0, -0.11, 0.24)
    with tag(p, ENGINE):
        engines.place(p, "twin", at)
    _moto_exhausts(p)
    _moto_drive(p)
    _moto_stand(p)
    for n, hip in enumerate([(0.0, 0.24, 0.89), (0.0, 0.87, 0.97)], 1):
        seat_mark(p, n, hip)
    FACTS[name][CEILING] = None
    return p


def _moto_exhausts(p):
    """Both silencers on the right, one over the other; the chain has the left. The left cylinder's pipe crosses under the engine."""
    _rod(p, TRIM, (-0.16, 0.02, 0.29), (-0.14, 0.42, 0.32), 0.045)
    for a, b in (((0.16, 0.02, 0.29), (0.10, 0.05, 0.19)), ((0.10, 0.05, 0.19), (-0.16, 0.08, 0.21)), ((-0.16, 0.08, 0.21), (-0.17, 0.44, 0.47))):
        _rod(p, TRIM, a, b, 0.045)
    for z in (0.35, 0.485):
        p.cyl(TRIM, (-0.15 if z < 0.4 else -0.17, 0.66, z), 0.055, 0.52, n=8, axis="y", rot=(5, 0, 0))
    _rod(p, DARK, (-0.09, 0.62, 0.36), (-0.15, 0.60, 0.35), 0.025)
    _rod(p, DARK, (-0.09, 0.57, 0.70), (-0.17, 0.58, 0.49), 0.025)


def _moto_drive(p):
    """The gearbox sprocket, and the chain round it and the rear wheel's sprocket."""
    x = 0.13
    _rod(p, DARK, (0.08, 0.16, 0.34), (x, 0.16, 0.34), 0.035)
    p.cyl(TRIM, (x, 0.16, 0.34), 0.055, 0.012, n=10, axis="x")

    def on(y, z, r, deg):
        return (x, y + r * math.cos(math.radians(deg)), z + r * math.sin(math.radians(deg)))
    loop = [on(0.16, 0.34, 0.06, a) for a in (90, 135, 180, 225, 270)] + [on(0.70, 0.32, 0.112, a) for a in (270, 315, 0, 45, 90)]
    for a, b in zip(loop, loop[1:] + loop[:1]):
        _rod(p, BLK, a, b, 0.014)


def _moto_stand(p):
    """The side stand, folded back along the left side."""
    _rod(p, DARK, (0.05, 0.08, 0.29), (0.17, 0.07, 0.24), 0.03)
    _rod(p, DARK, (0.17, 0.06, 0.24), (0.19, 0.42, 0.17), 0.028)
    span(p, BLK, 0.165, 0.235, 0.39, 0.46, 0.155, 0.175)


def _moto_wheel(p, role, y, r, w):
    with p.part(role, pivot=(0, y, r), kind="spin", axis="x", limit=360.0):
        outer = [common.ring_x(x, y, r, rr, rr, n=16, p=2.0) for x, rr in            # the beads are tucked into the rim all round
                 ((-0.40 * w, r - 0.074), (-w / 2, r - 0.06), (-w / 4, r), (w / 4, r), (w / 2, r - 0.06), (0.40 * w, r - 0.074))]
        p.loft_rings(TYRE, outer, cap=False)
        for k in range(16):
            a, b = (math.radians(360 * i / 16) for i in (k, k + 1))
            _rod(p, TRIM, (0, y + (r - 0.078) * math.cos(a), r + (r - 0.078) * math.sin(a)),
                 (0, y + (r - 0.078) * math.cos(b), r + (r - 0.078) * math.sin(b)), w * 0.85, 0.028)
        for k in range(7):
            a = math.radians(360 * k / 7)
            _rod(p, TRIM, (0, y, r), (0, y + (r - 0.075) * math.cos(a), r + (r - 0.075) * math.sin(a)), 0.016)
        p.cyl(DARK, (0, y, r), 0.055, w + 0.09, n=8, axis="x")
        if y < 0:
            p.cyl(TRIM, (0.056, y, r), 0.13, 0.006, n=12, axis="x")    # the brake disc
        else:
            p.cyl(TRIM, (0.128, y, r), 0.11, 0.012, n=12, axis="x")    # the chain's sprocket


def _moto_frame(p):
    for s in (-1, 1):
        _rod(p, TRIM, (s * 0.088, -0.70, 0.32), (s * 0.088, -0.46, 0.96), 0.04)
        _rod(p, DARK, (s * 0.102, 0.16, 0.34), (s * 0.102, 0.70, 0.32), 0.04)
        _rod(p, TRIM, (s * 0.104, 0.68, 0.33), (s * 0.09, 0.56, 0.74), 0.038)
        _rod(p, BLK, (s * 0.04, -0.40, 0.86), (s * 0.09, 0.16, 0.36), 0.035)
        _rod(p, BLK, (s * 0.07, 0.10, 0.70), (s * 0.075, 0.95, 0.78), 0.035)
        _rod(p, DARK, (s * 0.085, -0.27, 0.34), (s * 0.19, -0.27, 0.33), 0.03)
        span(p, BLK, s * 0.09, s * 0.20, -0.33, -0.20, 0.318, 0.345)
        _rod(p, DARK, (s * 0.072, 0.36, 0.725), (s * 0.15, 0.48, 0.41), 0.03)
        span(p, BLK, s * 0.11, s * 0.20, 0.43, 0.55, 0.40, 0.425)
        _rod(p, DARK, (s * 0.07, -0.44, 0.97), (s * 0.16, -0.20, 1.12), 0.035)
        _rod(p, TRIM, (s * 0.16, -0.20, 1.12), (s * 0.34, -0.13, 1.13), 0.028)
        _rod(p, BLK, (s * 0.31, -0.142, 1.129), (s * 0.44, -0.09, 1.133), 0.04)
        _rod(p, DARK, (s * 0.30, -0.15, 1.13), (s * 0.40, -0.20, 1.30), 0.014)
        p.cyl(BLK, (s * 0.40, -0.20, 1.31), 0.05, 0.03, n=8, axis="y")
        _rod(p, DARK, (s * 0.30, -0.146, 1.129), (s * 0.30, -0.19, 1.129), 0.022)     # the clutch (left) and brake levers
        _rod(p, TRIM, (s * 0.30, -0.186, 1.129), (s * 0.43, -0.145, 1.131), 0.016)
    span(p, BLK, 0.040, 0.072, -0.66, -0.59, 0.40, 0.47)             # the brake caliper, on the left fork leg
    p.box(DARK, (0, -0.46, 0.94), (0.24, 0.09, 0.05))
    p.box(DARK, (0, -0.51, 0.76), (0.22, 0.07, 0.05))
    _rod(p, BLK, (0, -0.46, 0.78), (0, -0.40, 0.94), 0.07)
    _rod(p, BLK, (0, -0.42, 0.88), (0, 0.12, 0.74), 0.07)
    _rod(p, BLK, (-0.09, 0.16, 0.34), (0.09, 0.16, 0.34), 0.05)


def _moto_body(p, body):
    p.loft_rings(body, [common.ring_y(y, 0, z, w, h, n=10, p=2.0) for y, z, w, h in
                        ((-0.42, 0.90, 0.09, 0.055), (-0.32, 0.905, 0.19, 0.12), (-0.16, 0.865, 0.205, 0.12), (0.03, 0.775, 0.11, 0.065))])
    p.cyl(TRIM, (0, -0.30, 1.024), 0.04, 0.025, n=8)
    hexa(p, BLK, [(-0.12, -0.02, 0.76), (0.12, -0.02, 0.76), (0.09, -0.02, 0.815), (-0.09, -0.02, 0.815)],
         [(-0.14, 0.55, 0.76), (0.14, 0.55, 0.76), (0.12, 0.55, 0.82), (-0.12, 0.55, 0.82)])
    prism(p, BLK, [(0.55, 0.77), (0.64, 0.895), (0.98, 0.895), (0.98, 0.79)], -0.125, 0.125)
    prism(p, body, [(0.40, 0.66), (0.55, 0.775), (1.0, 0.792), (0.95, 0.70)], -0.10, 0.10)
    span(p, RED, -0.05, 0.05, 0.985, 1.015, 0.72, 0.78)
    span(p, WHITE, -0.09, 0.09, 1.0, 1.02, 0.57, 0.68)
    _rod(p, DARK, (0, 0.96, 0.74), (0, 1.01, 0.66), 0.03)
    for x in (-0.10, 0.10):
        p.box(AMBER, (x, 0.985, 0.72), (0.09, 0.035, 0.035))
    p.cyl(TRIM, (0, -0.57, 0.86), 0.105, 0.11, n=10, axis="y")
    p.cyl(LAMP, (0, -0.632, 0.86), 0.082, 0.02, n=10, axis="y")
    _rod(p, DARK, (-0.09, -0.54, 0.86), (0.09, -0.54, 0.86), 0.035)
    for x in (-0.055, 0.055):
        p.cyl(BLK, (x, -0.48, 1.0), 0.048, 0.06, n=8, rot=(30, 0, 0))
    _rod(p, DARK, (0, -0.48, 0.95), (0, -0.53, 0.89), 0.05)
    for yc, angles in ((-0.7, (50, 80, 110, 140)), (0.7, (25, 60, 95, 130))):
        pts = [(yc + 0.36 * math.cos(math.radians(a)), 0.32 + 0.36 * math.sin(math.radians(a))) for a in angles]
        for a, b in zip(pts, pts[1:]):
            slope(p, body if yc < 0 else BLK, -0.065, 0.065, b, a, 0.022)
    for s in (-1, 1):
        _rod(p, DARK, (s * 0.06, -0.70, 0.67), (s * 0.085, -0.58, 0.66), 0.022)
    p.box(body, (0, 0.035, 0.62), (0.21, 0.16, 0.13))


# ===== tractor ====================================================================================================================
def tractor(body="tractor_green", name="GV_Tractor_01"):
    p = props_lib.Prop(name)
    for s, side in ((1, "L"), (-1, "R")):
        _tractor_rear_wheel(p, body, s, f"Wheel_R{side}")
        _tractor_front_wheel(p, body, s, f"Wheel_F{side}")
    _tractor_nose(p, body)
    _tractor_chassis(p, body)
    _tractor_station(p, body)
    _tractor_rear(p, body)
    FACTS[name][CEILING] = 2.83
    return p


def _tyre(p, x, y, r, w, n, lugs):
    rings = [common.ring_x(x + dx, y, r, rr, rr, n=n, p=2.0) for dx, rr in
             ((-w / 2, r - 0.12), (-w / 2 + 0.06, r - 0.05), (w / 2 - 0.06, r - 0.05), (w / 2, r - 0.12))]
    p.loft_rings(TYRE, rings)
    at = r - (0.0495 if r > 0.6 else 0.035)     # the lugs' middle line: the lowest stands on the ground
    for k in range(lugs):
        a = math.radians(k * 360 / lugs + 270)
        for s in (-1, 1):
            b = a + s * math.radians(180 / lugs)
            _rod(p, TYRE, (x, y + at * math.cos(a), r + at * math.sin(a)),
                 (x + s * w * 0.42, y + at * math.cos(b), r + at * math.sin(b)), 0.08 if r > 0.6 else 0.05)


def _tractor_rear_wheel(p, body, s, role):
    x, y, r, w = s * 1.12, 0.5, 0.85, 0.55
    with p.part(role, pivot=(x, y, r), kind="spin", axis="x", limit=360.0):
        _tyre(p, x, y, r, w, 14, 10)
        face = x + s * w / 2
        p.cyl(body, (face + s * 0.006, y, r), 0.46, 0.022, n=12, axis="x")
        p.cyl(DARK, (face + s * 0.022, y, r), 0.24, 0.02, n=8, axis="x")
        p.cyl(TRIM, (face + s * 0.036, y, r), 0.10, 0.04, n=8, axis="x")
    arc = [(y + 0.97 * math.cos(math.radians(a)), r + 0.97 * math.sin(math.radians(a))) for a in (28, 62, 90, 118, 152)]
    for a, b in zip(arc, arc[1:]):
        slope(p, body, s * 0.79, s * 1.34, b, a, 0.05)
    prism(p, body, [(0.0, 1.15), (1.0, 1.15), arc[1], arc[2], arc[3]], s * 0.785, s * 0.815)


def _tractor_front_wheel(p, body, s, role):
    x, y, r, w = s * 0.85, -1.55, 0.5, 0.26
    with p.part(role, pivot=(x, y, r), kind="spin", axis="x", limit=360.0):
        _tyre(p, x, y, r, w, 12, 7)
        face = x + s * w / 2
        p.cyl(body, (face + s * 0.005, y, r), 0.27, 0.018, n=10, axis="x")
        p.cyl(TRIM, (face + s * 0.02, y, r), 0.08, 0.03, n=8, axis="x")


def _tractor_nose(p, body):
    hexa(p, body, [(-0.30, -2.08, 0.86), (0.30, -2.08, 0.86), (0.36, -2.08, 1.50), (0.22, -2.08, 1.63), (-0.22, -2.08, 1.63), (-0.36, -2.08, 1.50)],
         [(-0.44, -1.93, 0.84), (0.44, -1.93, 0.84), (0.50, -1.93, 1.52), (0.34, -1.93, 1.70), (-0.34, -1.93, 1.70), (-0.50, -1.93, 1.52)])
    span(p, BLK, -0.25, 0.25, -2.095, -2.07, 0.93, 1.45)
    for k in range(5):
        x = -0.2 + 0.1 * k
        span(p, TRIM, x - 0.012, x + 0.012, -2.108, -2.09, 0.95, 1.43)
    for s in (-1, 1):
        p.cyl(LAMP, (s * 0.20, -2.09, 1.53), 0.055, 0.04, n=8, axis="y")
    p.box(DARK, (0, -2.05, 0.765), (0.66, 0.14, 0.18))
    hexa(p, body, [(x, -1.93, z) for x, z in ((-0.50, 1.50), (0.50, 1.50), (0.34, 1.70), (-0.34, 1.70))],
         [(x, -0.36, z) for x, z in ((-0.50, 1.50), (0.50, 1.50), (0.36, 1.74), (-0.36, 1.74))])
    for s in (-1, 1):
        _tractor_panel(p, body, s)
    at = (0.0, -1.20, 0.855)
    with tag(p, ENGINE):
        engines.place(p, engines.DIESEL, at)
        engines.radiator(p, (0, -1.80, 0.858), 0.62, 0.58)
        engines.battery(p, (0.0, -0.66, 0.858), size=(0.34, 0.18, 0.2))
        engines.hose(p, [(0.0, -1.78, 1.40), (0.0, -1.55, 1.47), (0.0, -1.42, 1.38)])
        span(p, DARK, -0.45, 0.45, -0.41, -0.37, 0.88, 1.52)
    _rod(p, "rust", engines.outlet(engines.DIESEL, at), (0.34, -1.40, 1.30), 0.075)
    _rod(p, "rust", (0.34, -1.40, 1.30), (0.30, -1.45, 1.66), 0.08)
    p.cyl(BLK, (0.30, -1.45, 2.26), 0.055, 1.22, n=8)
    p.cyl(DARK, (0.30, -1.45, 2.18), 0.085, 0.46, n=8)
    p.cyl(BLK, (-0.20, -0.62, 1.84), 0.10, 0.22, n=8)


def _tractor_panel(p, body, s):
    side = "L" if s > 0 else "R"
    z = 1.50 - LID_R - GAP
    with p.part(f"Engine_{side}", pivot=(s * 0.485, -1.1, z), kind=HINGE, axis="y", limit=-95.0 * s):
        hinge(p, f"Engine_{side}", "y", (s * 0.485, -1.14, z), LID_R, 1.40, (-0.5, 0.5), body)
        span(p, body, s * 0.47, s * 0.50, -1.84, -0.44, 1.02, z)
        for z in (1.11, 1.21, 1.31):
            span(p, BLK, s * 0.498, s * 0.512, -1.60, -0.95, z - 0.018, z + 0.018)
        coach = rect(-1.70, -0.60, 1.38, 1.43)
        inlay(p, s, 0.50, (coach, [(WHITE, coach, [])]))


def _tractor_chassis(p, body):
    span(p, BLK, -0.24, 0.24, -2.02, -0.10, 0.64, 0.86)
    span(p, DARK, -0.73, 0.73, -1.60, -1.50, 0.46, 0.56)
    span(p, DARK, -0.10, 0.10, -1.63, -1.47, 0.55, 0.65)
    span(p, BLK, -0.45, 0.45, -0.20, 1.10, 0.66, 1.142)
    p.cyl(DARK, (0, 0.5, 0.85), 0.17, 1.72, n=8, axis="x")
    span(p, body, -0.30, 0.30, -0.38, -0.10, 0.86, 1.145)


def _tractor_station(p, body):
    floor = 1.18
    hip = (0.0, 0.42, floor + SEAT_DROP)
    z = hip[2]
    with tag(p, CABIN_TAG):
        span(p, DARK, -0.80, 0.80, -0.34, 0.95, floor - 0.04, floor)
        span(p, BLK, -0.24, 0.24, -0.36, -0.22, 1.48, 1.74)
        for x in (-0.09, 0.09):
            p.cyl("label_white", (x, -0.217, 1.66), 0.035, 0.012, n=8, axis="y")
        steering_wheel(p, (0, -0.03, z + 0.36), 0.20, (0, -0.28, 1.68))
        top = z - CUSHION_DROP
        p.box(DARK, (0, 0.50, (floor + top - 0.08) / 2), (0.14, 0.16, top - 0.08 - floor))
        prism(p, BLK, [(0.15, top - 0.05), (0.17, top), (0.66, top), (0.66, top - 0.09), (0.20, top - 0.09)], -0.23, 0.23)
        seat_back(p, 0, 0.43, z, 0.44, 0.36, 0.0)
        for s in (-1, 1):
            span(p, BLK, s * 0.26, s * 0.36, -0.22, -0.14, floor - 0.002, floor + 0.10)
        _rod(p, DARK, (0.30, 0.45, floor), (0.34, 0.20, floor + 0.42), 0.035)
        p.cyl(RED, (0.34, 0.20, floor + 0.43), 0.035, 0.05, n=8)
    seat_mark(p, 1, hip)
    with tag(p, "roof"):
        span(p, body, -0.72, 0.72, -0.50, 1.25, 2.85, 2.93)
        span(p, DARK, -0.62, 0.62, -0.42, 1.15, 2.832, 2.852)
    for s in (-1, 1):
        _rod(p, DARK, (s * 0.62, -0.30, floor - 0.02), (s * 0.62, -0.38, 2.86), 0.07)
        _rod(p, DARK, (s * 0.62, 0.90, floor - 0.02), (s * 0.62, 1.0, 2.86), 0.07)
        span(p, LAMP, s * 0.40, s * 0.56, 1.24, 1.29, 2.86, 2.92)


def _tractor_rear(p, body):
    for s in (-1, 1):
        _rod(p, DARK, (s * 0.34, 1.0, 0.82), (s * 0.40, 1.72, 0.60), 0.08)
        _rod(p, DARK, (s * 0.38, 1.45, 0.68), (s * 0.34, 1.02, 1.12), 0.05)
    _rod(p, DARK, (0, 1.05, 1.10), (0, 1.72, 0.90), 0.05)
    p.cyl(TRIM, (0, 1.20, 0.82), 0.05, 0.22, n=8, axis="y")
    p.box(DARK, (0, 1.42, 0.67), (0.12, 0.74, 0.07))
    span(p, RED, -0.3, 0.3, 1.09, 1.12, 1.00, 1.10)
    x0, x1, y0, y1, z0, z1 = -0.77, -0.45, 0.45, 0.80, 1.18, 1.38
    span(p, body, x0, x1, y0, y1, z0 - 0.002, z0 + 0.02)
    for a, b in ((x0, x0 + 0.02), (x1 - 0.02, x1)):
        span(p, body, a, b, y0, y1, z0 + 0.019, z1)
    for a, b in ((y0, y0 + 0.02), (y1 - 0.02, y1)):
        span(p, body, x0 + 0.019, x1 - 0.019, a, b, z0 + 0.019, z1)
    pivot = (-0.61, y1 - 0.009, z1 + LID_R + GAP)
    with p.part("ToolLid", pivot=pivot, kind=HINGE, axis="x", limit=-100.0):
        hinge(p, "ToolLid", "x", pivot, LID_R, 0.33, (-0.09, 0.09), body)
        span(p, body, x0 - 0.006, x1 + 0.006, y0 - 0.006, pivot[1], z1 + 0.004, z1 + 0.034)
        span(p, TRIM, -0.66, -0.56, y0 - 0.02, y0 - 0.004, z1 + 0.008, z1 + 0.026)
    mark(p, CARGO, CARGO_1, (-0.61, 0.625, z0 + 0.02), (0.28, 0.31, 0.18))


MODELS = {"GV_Pickup_01": pickup, "GV_Ambulance_White_01": ambulance, "GV_Van_01": van, "GV_Motorcycle_01": motorcycle, "GV_Tractor_01": tractor}
