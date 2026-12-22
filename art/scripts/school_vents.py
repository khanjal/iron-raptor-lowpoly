"""School ventilation: wall, ceiling and crawl-size duct pieces.

Run:  blender --python art/scripts/school_vents.py
Sheet metal is a closed solid 6 mm thick, so every duct has a real inside. Sheets have cross-break creases (each bay is a
very shallow pyramid). Front is -Y.

Sizes and joins (meters). Duct bore 0.80 wide x 0.65 high, clear along the whole run, its floor at z = BORE_Z (0.038).
Flanges are 0.876 x 0.726 (one outline on every end), their bottom on the floor, bolts on the duct side only, so two end planes
butt together exactly.
  Vent_04 straight: end planes y = -0.75 and y = +0.75, origin in the middle of the base.
  Vent_05 elbow:    end planes y = -0.559 (bore middle x = -0.121) and x = +0.559 (bore middle y = +0.121).
  Vent_06 end:      joining end plane y = +0.75; the grille closes the y = -0.75 end, facing -Y.
Wall vents (Vent_01, Vent_02) have the wall plane at y = 0: the duct goes back into the wall (+Y), frame and cover in front.

Parts (size, place, what each touches):
  duct sheet: one shell per piece, flanges overlap its ends by 3 mm, seam bands round the middle.
  wall frame: flat ring on y 0..-0.012, its hole overlapping the duct sheet.
  cover: frame plus slanted louver blades whose ends sink into the side bars, four screws, hinge knuckles or runners.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import school_lib as lib
import bmesh
from mathutils import Vector

kit = lib.kit
SHEET, INSIDE, FLANGE, BOLT = "metal_galv", "office_dark", "office_grey", "metal_dark"
COVER, FRAME, SCREW = "paint_white", "office_grey", "metal_dark"
T = 0.006
BORE_HX, BORE_HZ = 0.40, 0.325
FLANGE_W, FLANGE_T = 0.032, 0.014
BORE_Z = FLANGE_W + T
BORE_MID = BORE_Z + BORE_HZ
BULGE = (0.011, 0.02, 0.02, 0.02)        # bottom, right, top, left
NORMALS = (Vector((0, 0, -1)), Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((-1, 0, 0)))

COVER_ROLE = "Cover"

PIECES, piece = lib.registry()


# ---- sheet metal shells -----------------------------------------------------------------------------------------------------------

def _solid(p, faces):
    """One closed surface given as (colour, points), welded, its normals turned out and copied into the prop by colour."""
    bm = bmesh.new()
    index = {}
    made = []
    for colour, points in faces:
        corners = []
        for point in points:
            key = tuple(round(c, 5) for c in point)
            if key not in index:
                index[key] = bm.verts.new(Vector(point))
            corners.append(index[key])
        made.append((bm.faces.new(corners), colour))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    copies = {}
    for face, colour in made:
        target = p._bm(colour)
        for v in face.verts:
            if (colour, v) not in copies:
                copies[colour, v] = target.verts.new(v.co)
        target.faces.new([copies[colour, v] for v in face.verts])
    bm.free()


def _corners(hx, z0, z1, y):
    return [Vector((-hx, y, z0)), Vector((hx, y, z0)), Vector((hx, y, z1)), Vector((-hx, y, z1))]


def _bay(colour, low, high, bulge):
    """The four sides of one bay, each a pyramid: the cross-break crease."""
    faces = []
    for k in range(4):
        quad = [low[k], low[(k + 1) % 4], high[(k + 1) % 4], high[k]]
        mid = sum(quad, Vector()) / 4 + NORMALS[k] * bulge[k]
        faces += [(colour, [quad[i], quad[(i + 1) % 4], mid]) for i in range(4)]
    return faces


def _annulus(colour, outer, inner):
    n = len(outer)
    return [(colour, [outer[k], outer[(k + 1) % n], inner[(k + 1) % n], inner[k]]) for k in range(n)]


def straight_shell(p, stations, hx, z0, z1, bulge=BULGE):
    """A straight duct of bays between the y values `stations`, bore half width hx and z0..z1, its ends open."""
    outer = [_corners(hx + T, z0 - T, z1 + T, y) for y in stations]
    inner = [_corners(hx, z0, z1, y) for y in stations]
    faces = []
    for i in range(len(stations) - 1):
        faces += _bay(SHEET, outer[i], outer[i + 1], bulge)
        faces += _bay(INSIDE, inner[i], inner[i + 1], bulge)
    for end in (0, -1):
        faces += _annulus(FLANGE, outer[end], inner[end])
    _solid(p, faces)


def _band(p, axis, at, center, width=0.022, out=0.011):
    """A seam band (or standing seam) round the duct, centered on the bore."""
    hx, hz = BORE_HX + T, BORE_HZ + T
    outer = kit.rrect(center - hx - out, center + hx + out, BORE_MID - hz - out, BORE_MID + hz + out, 0.004, seg=1)
    hole = kit.rrect(center - hx + 0.003, center + hx - 0.003, BORE_MID - hz + 0.003, BORE_MID + hz - 0.003, 0.002, seg=1)
    kit.frame(p, FLANGE, outer, hole, axis, at - width / 2, at + width / 2, bev=0.003)


def _spread(lo, hi, count):
    return [lo + (hi - lo) * i / (count - 1) for i in range(count)]


def flange(p, axis, end, inward, center=0.0):
    """A bolted end flange in the plane across `axis` at `end`; `inward` (+1 or -1) points into the duct, where the nuts are."""
    hx, hz = BORE_HX + T, BORE_HZ + T
    outer = kit.rrect(center - hx - FLANGE_W, center + hx + FLANGE_W, 0.0, BORE_MID + hz + FLANGE_W, 0.006, seg=1)
    hole = kit.rrect(center - hx + T / 2, center + hx - T / 2, BORE_Z - T / 2, BORE_MID + BORE_HZ + T / 2, 0.002, seg=1)
    back = end + inward * FLANGE_T
    kit.frame(p, FLANGE, outer, hole, axis, end, back, bev=0.003)
    bolt_x, bolt_lo, bolt_hi = hx + FLANGE_W / 2, FLANGE_W / 2, BORE_MID + hz + FLANGE_W / 2
    spots = [(center + u, z) for u in _spread(-bolt_x, bolt_x, 4) for z in (bolt_lo, bolt_hi)]
    spots += [(center + s * bolt_x, z) for s in (-1, 1) for z in _spread(bolt_lo, bolt_hi, 4)[1:-1]]
    for u, z in spots:
        at = (u, back + inward * 0.002, z) if axis == "y" else (back + inward * 0.002, u, z)
        kit.disc(p, BOLT, at, 0.0105, 0.014, n=6, axis=axis)


# ---- grilles ----------------------------------------------------------------------------------------------------------------------

def _blade(p, x0, x1, yc, zc, depth, angle=36.0, thick=0.004):
    """A louver blade along x: its outer (-Y) edge hangs low, its inner edge high."""
    a = angle * pi / 180
    along = Vector((cos(a), sin(a))) * depth / 2
    over = Vector((-sin(a), cos(a))) * thick / 2
    mid = Vector((yc, zc))
    outline = [tuple(mid - along - over), tuple(mid + along - over), tuple(mid + along + over), tuple(mid - along + over)]
    lib.lib.prism(p, COVER, outline, x0, x1, plane="x")


def grille(p, size, y_front, depth, bar, pitch, center_z=0.0, center_x=0.0, screws=True):
    """A louvered cover: size (w, h), its front face at y_front, `depth` thick, frame bars `bar` wide, blades every `pitch`."""
    w, h = size
    outer = kit.rrect(center_x - w / 2, center_x + w / 2, center_z - h / 2, center_z + h / 2, 0.008, seg=1)
    hole = kit.rrect(center_x - w / 2 + bar, center_x + w / 2 - bar, center_z - h / 2 + bar, center_z + h / 2 - bar, 0.003, seg=1)
    kit.frame(p, COVER, outer, hole, "y", y_front, y_front + depth, bev=0.004)
    open_h = h - 2 * bar
    count = max(int(round(open_h / pitch)), 3)
    step = open_h / count
    reach = w / 2 - bar + 0.004
    for i in range(count):
        _blade(p, center_x - reach, center_x + reach, y_front + depth / 2, center_z - open_h / 2 + step * (i + 0.5),
               depth * 1.12)
    if screws:
        for sx in (-1, 1):
            for sz in (-1, 1):
                at = (center_x + sx * (w / 2 - bar / 2), y_front, center_z + sz * (h / 2 - bar / 2))
                _screw(p, at)


def _screw(p, at):
    """A slotted screw head standing on a front face."""
    x, y, z = at
    kit.disc(p, SCREW, (x, y - 0.001, z), 0.011, 0.008, n=8, axis="y")
    p.box(FLANGE, (x, y - 0.0052, z), (0.016, 0.0016, 0.0035), rot=(0, 35, 0))


# ---- wall and ceiling vents -------------------------------------------------------------------------------------------------------

def _wall_frame(p, outer_size, hx, hz, depth):
    w, h = outer_size
    outer = kit.rrect(-w / 2, w / 2, -h / 2, h / 2, 0.006, seg=1)
    hole = kit.rrect(-hx - T / 2, hx + T / 2, -hz - T / 2, hz + T / 2, 0.002, seg=1)
    kit.frame(p, FRAME, outer, hole, "y", -depth, 0.0, bev=0.003)


@piece("Vent01")
def wall_vent():
    """Crawl-size wall vent: duct into the wall, frame on the wall, louvered cover hinged at the top."""
    p = lib.Prop("SL_Vent_01")
    hx, hz, deep = 0.36, 0.285, 0.45
    straight_shell(p, [-0.006, deep], hx, -hz, hz, (0.006, 0.014, 0.014, 0.014))
    _wall_frame(p, (0.80, 0.65), hx, hz, 0.012)
    pivot = (0.0, -0.017, 0.319)
    for x in (-0.22, 0.22):
        kit.disc(p, BOLT, (x - 0.036, pivot[1], pivot[2]), 0.007, 0.035, n=8, axis="x")
        kit.disc(p, BOLT, (x + 0.036, pivot[1], pivot[2]), 0.007, 0.035, n=8, axis="x")
    with p.part(COVER_ROLE, pivot=pivot, kind="hinge", axis="x", limit=-95):
        grille(p, (0.78, 0.63), -0.034, 0.023, 0.038, 0.047)
        for x in (-0.22, 0.22):
            kit.disc(p, BOLT, (x, pivot[1], pivot[2]), 0.007, 0.036, n=8, axis="x")
    return p


@piece("Vent02")
def small_grille():
    """Small wall grille on two runners: the cover slides out of the duct stub."""
    p = lib.Prop("SL_Vent_02")
    hx, hz = 0.19, 0.115
    straight_shell(p, [-0.004, 0.12], hx, -hz, hz, (0.0, 0.004, 0.004, 0.004))
    _wall_frame(p, (0.45, 0.30), hx, hz, 0.008)
    with p.part(COVER_ROLE, pivot=(0, -0.018, 0), kind="slide", axis="y", limit=-0.09):
        grille(p, (0.424, 0.274), -0.028, 0.021, 0.028, 0.032)
        for s in (-1, 1):
            lib.block(p, COVER, (s * hx - 0.01, -0.012, -hz + 0.02), (s * hx - 0.001, 0.10, -hz + 0.035))
        kit.disc(p, BOLT, (0.0, -0.032, -0.122), 0.012, 0.012, n=8, axis="y")
    return p


def _square(half, z):
    return [Vector((-half, -half, z)), Vector((half, -half, z)), Vector((half, half, z)), Vector((-half, half, z))]


def _step_ring(p, outer, z_outer, inner, z_inner, thick=0.005):
    lib.lib.skin(p, COVER, [_square(outer, z_outer), _square(inner, z_inner), _square(inner, z_inner + thick),
                            _square(outer, z_outer + thick)], wrap=True)


def _flat_ring(p, colour, half, hole, z0, z1):
    outer = kit.rrect(-half, half, -half, half, 0.01, seg=1)
    inner = kit.rrect(-hole, hole, -hole, hole, 0.002, seg=1)
    kit.frame(p, colour, outer, inner, "z", z0, z1, bev=0.003)


def _neck(p, half, z0, z1):
    """The square sheet neck above the ceiling diffuser, open at both ends."""
    faces = []
    outer = [_square(half + T, z) for z in (z0, z1)]
    inner = [_square(half, z) for z in (z0, z1)]
    faces += [(SHEET, [outer[0][k], outer[0][(k + 1) % 4], outer[1][(k + 1) % 4], outer[1][k]]) for k in range(4)]
    faces += [(INSIDE, [inner[0][k], inner[0][(k + 1) % 4], inner[1][(k + 1) % 4], inner[1][k]]) for k in range(4)]
    for level in (0, 1):
        faces += _annulus(FLANGE, outer[level], inner[level])
    _solid(p, faces)


@piece("Vent03")
def ceiling_diffuser():
    """Stepped square ceiling diffuser: neck into the ceiling (z = 0), frame, and a core that hinges down."""
    p = lib.Prop("SL_Vent_03")
    _neck(p, 0.22, -0.186, 0.0)
    _flat_ring(p, FRAME, 0.30, 0.222, -0.19, -0.168)
    pivot = (0.0, 0.265, -0.195)
    for x in (-0.14, 0.14):
        for d in (-0.036, 0.036):
            kit.disc(p, BOLT, (x + d, pivot[1], pivot[2]), 0.008, 0.035, n=8, axis="x")
    with p.part(COVER_ROLE, pivot=pivot, kind="hinge", axis="x", limit=90):
        _flat_ring(p, COVER, 0.262, 0.215, -0.203, -0.189)
        _step_ring(p, 0.219, -0.203, 0.170, -0.226)
        _step_ring(p, 0.160, -0.213, 0.110, -0.238)
        _step_ring(p, 0.100, -0.223, 0.058, -0.246)
        lib.lib.prism(p, COVER, lib.lib.chamfered(0, 0, 0.042, 0.042, 0.008), -0.25, -0.238, bevel=0.003)
        for sx in (-1, 1):
            for sy in (-1, 1):
                lib.lib.sweep(p, COVER, [(sx * 0.222, sy * 0.222, -0.198), (sx * 0.03, sy * 0.03, -0.243)], 0.006, n=4)
                kit.disc(p, SCREW, (sx * 0.24, sy * 0.24, -0.203), 0.01, 0.007, n=8, axis="z")
        for x in (-0.14, 0.14):
            kit.disc(p, BOLT, (x, pivot[1], pivot[2]), 0.008, 0.036, n=8, axis="x")
    return p


# ---- duct run ---------------------------------------------------------------------------------------------------------------------

def _straight_run(p):
    straight_shell(p, [-0.748, 0.0, 0.748], BORE_HX, BORE_Z, BORE_Z + 2 * BORE_HZ)
    _band(p, "y", 0.0, 0.0)
    flange(p, "y", -0.75, 1)
    flange(p, "y", 0.75, -1)


@piece("Vent04")
def duct_straight():
    p = lib.Prop("SL_Vent_04")
    _straight_run(p)
    return p


def _elbow_path(collar, radius, steps):
    """(point, lateral, creased) stations: a straight collar, a quarter turn toward +X, a second collar. Inlet at (0, 0)."""
    out = [(Vector((0, 0.002, 0)), Vector((1, 0, 0)), False), (Vector((0, collar, 0)), Vector((1, 0, 0)), False)]
    for i in range(1, steps + 1):
        phi = pi - (pi / 2) * i / steps
        radial = Vector((cos(phi), sin(phi), 0))
        out.append((Vector((radius, collar, 0)) + radial * radius, -radial, i < steps))
    out.append((Vector((radius + collar - 0.002, collar + radius, 0)), Vector((0, -1, 0)), False))
    return out


def _elbow_ring(station, shift, hx, z0, z1, crease):
    point, lateral, creased = station
    bump = crease if creased else 0.0
    spots = ((-hx, z0), (0.0, z0 - bump * 0.5), (hx, z0), (hx, z1), (0.0, z1 + bump), (-hx, z1))
    return [point + shift + lateral * u + Vector((0, 0, z)) for u, z in spots]


def _strip(colour, low, high):
    n = len(low)
    faces = []
    for k in range(n):
        a, b, c, d = low[k], low[(k + 1) % n], high[(k + 1) % n], high[k]
        if abs((b - a).cross(c - a).dot(d - a)) > 1e-7:
            faces += [(colour, [a, b, c]), (colour, [a, c, d])]
        else:
            faces.append((colour, [a, b, c, d]))
    return faces


@piece("Vent05")
def duct_elbow():
    """A quarter-turn elbow: in at the -Y side, out at the +X side, flanged and as wide as the straight pieces."""
    p = lib.Prop("SL_Vent_05")
    collar, radius = 0.08, 0.60
    shift = Vector((-0.121, -0.559, 0))
    path = _elbow_path(collar, radius, 6)
    z0, z1 = BORE_Z, BORE_Z + 2 * BORE_HZ
    outer = [_elbow_ring(s, shift, BORE_HX + T, z0 - T, z1 + T, 0.022) for s in path]
    inner = [_elbow_ring(s, shift, BORE_HX, z0, z1, 0.022) for s in path]
    faces = []
    for i in range(len(path) - 1):
        faces += _strip(SHEET, outer[i], outer[i + 1])
        faces += _strip(INSIDE, inner[i], inner[i + 1])
    for end in (0, -1):
        faces += _annulus(FLANGE, outer[end], inner[end])
    _solid(p, faces)
    _band(p, "y", collar + shift.y, shift.x)
    _band(p, "x", radius + shift.x, collar + radius + shift.y)
    flange(p, "y", shift.y, 1, center=shift.x)
    flange(p, "x", radius + collar + shift.x, -1, center=collar + radius + shift.y)
    return p


@piece("Vent06")
def duct_end():
    """A duct run that ends in a removable louvered grille."""
    p = lib.Prop("SL_Vent_06")
    _straight_run(p)
    with p.part(COVER_ROLE, pivot=(0, -0.762, BORE_MID), kind="slide", axis="y", limit=-0.30):
        grille(p, (0.868, 0.718), -0.775, 0.026, 0.055, 0.05, center_z=0.363)
    return p


# ---- the loose cover --------------------------------------------------------------------------------------------------------------

def _lay_and_bend(p, normal, reach, angle):
    """Lay the upright cover flat (face up) on the floor and fold the corner past `reach` along `normal` up by `angle`."""
    n = Vector((normal[0], normal[1], 0)).normalized()
    turn = angle * pi / 180
    for bm in p.parts.values():
        for v in bm.verts:
            x, y, z = v.co
            v.co = Vector((x, z, 0.0145 - y))
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=n * reach, plane_no=n)
        for v in bm.verts:
            past = v.co.dot(n) - reach
            if past > 1e-6:
                height = v.co.z
                flat = v.co - n * past
                new = flat + n * (past * cos(turn) - height * sin(turn))
                new.z = past * sin(turn) + height * cos(turn)
                v.co = new


@piece("VentCover01")
def loose_cover():
    """A cover lying on the floor with one corner bent up, its screws still in."""
    p = lib.Prop("SL_VentCover_01")
    grille(p, (0.80, 0.65), -0.0125, 0.027, 0.04, 0.047)
    _lay_and_bend(p, (1.0, -1.0), 0.30, 38.0)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "School")
