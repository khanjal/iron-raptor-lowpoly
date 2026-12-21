"""A from-scratch take on five spaceships, for comparing with the committed ones: crashed saucer, egg ship, freighter, abduction UFO, drop ship.

Run headless:  python art/scripts/fresh_ships.py      (writes out/fresh/<id>.glb and out/fresh/parts.json; site/models is not touched)

What users depend on is kept: ids, origin, facing (-Y), role names (ShipRamp, ShipLeg_n), foot slots, the walk-in shell (deck top 0.5, wall ring 5.2,
ceiling 3.4, doorway in front, two seats, power core) and paint colours. Every door is built SHUT, filling a framed opening and flush with its face; every
sliding leg has a foot that is the lid of its own well.
"""

import json
import math
import sys
from math import cos, radians, sin
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

import bpy
import bmesh
from mathutils import Matrix, Vector

import common
import props_lib

Prop = props_lib.Prop
rod = props_lib.rod
lathe = props_lib.lathe

OUT = _HERE.parents[1] / "out" / "fresh"

# ===== solids and cuts ===========================================================================================================


def solid(rings):
    """A closed bmesh lofted through rings of equal length."""
    bm = bmesh.new()
    common.loft(bm, [[Vector(v) for v in r] for r in rings])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def box_bm(x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    common.add_box(bm, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0))
    return bm


def prism(points, z0, z1):
    """An upright prism over a polygon in x, y."""
    return solid([[(x, y, z0) for x, y in points], [(x, y, z1) for x, y in points]])


def yz_prism(points, x0, x1):
    """A prism along X over a polygon in y, z."""
    return solid([[(x0, y, z) for y, z in points], [(x1, y, z) for y, z in points]])


def ngon(r, n, phase=0.0, front=None):
    """A polygon of circumradius r; front clamps y so that nothing comes further forward than it."""
    pts = [(r * cos(radians(phase) + math.tau * k / n), r * sin(radians(phase) + math.tau * k / n)) for k in range(n)]
    return pts if front is None else [(x, max(y, front)) for x, y in pts]


def round_solid(profile, n, phase=0.0, front=None):
    return solid([[(x, y, z) for x, y in ngon(max(r, 0.03), n, phase, front)] for z, r in profile])


def ring_solid(section, n, cx=0.0, cy=0.0, cz=0.0, phase=0.0):
    """A closed ring: the (radius, z) polygon `section` swept round a vertical axis."""
    bm = bmesh.new()
    rows = []
    for k in range(n):
        a = radians(phase) + math.tau * k / n
        rows.append([bm.verts.new((cx + r * cos(a), cy + r * sin(a), cz + z)) for r, z in section])
    m = len(section)
    for k in range(n):
        a, b = rows[k], rows[(k + 1) % n]
        for i in range(m):
            bm.faces.new((a[i], a[(i + 1) % m], b[(i + 1) % m], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _object(bm, name):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def cut(bm, cutters):
    """bm with every cutter taken out of it (exact boolean)."""
    for cutter in cutters:
        a, b = _object(bm, "cut_a"), _object(cutter.copy(), "cut_b")
        mod = a.modifiers.new("cut", "BOOLEAN")
        mod.operation, mod.solver, mod.object = "DIFFERENCE", "EXACT", b
        bm = bmesh.new()
        bm.from_object(a, bpy.context.evaluated_depsgraph_get())
        for ob in (a, b):
            me = ob.data
            bpy.data.objects.remove(ob)
            bpy.data.meshes.remove(me)
    return bm


def put(p, bm, colour, cutters=()):
    """Add a solid to the prop, after cutting; colour is a swatch name or fn(centre, normal) -> name."""
    if cutters:
        bm = cut(bm, cutters)
    bm.normal_update()
    for f in bm.faces:
        name = colour(f.calc_center_median(), f.normal) if callable(colour) else colour
        dst = p._bm(name)
        dst.faces.new([dst.verts.new(v.co) for v in f.verts])
    bm.free()


def face(p, colour, pts, out):
    p.poly(colour, pts, facing=out)


# ===== the door ==================================================================================================================

def door(p, hinge_y, hinge_z, width, length, thick, front, colours, rest_open, bands=(), treads=7):
    """The part `ShipRamp`, built shut: a slab standing in its frame with its outer face flush at y = hinge_y, hinged on its outer bottom edge.
    front is -1 for a door in the front face, +1 for one in the rear. Returns the opening angle that puts its tip on the ground (z 0).
    colours = (edge, panel, stripe, tread); bands are (u0, u1) heights of the stripe on the outer face."""
    edge, panel, stripe, tread = colours
    angle = math.degrees(math.acos(-hinge_z / length))
    limit = angle if front < 0 else -angle
    y_out, y_in = hinge_y, hinge_y - front * thick
    w = width / 2
    with p.part("ShipRamp", pivot=(0, hinge_y, hinge_z), kind="hinge", axis="x", limit=round(limit, 3), rest=round(limit, 3) if rest_open else 0.0):
        def quad(colour, y, x0, x1, u0, u1, out):
            face(p, colour, [(x0, y, hinge_z + u0), (x1, y, hinge_z + u0), (x1, y, hinge_z + u1), (x0, y, hinge_z + u1)], (0, out, 0))
        rim = 0.14
        cuts = sorted({0.0, rim, length - rim, length, *[u for b in bands for u in b]})
        for u0, u1 in zip(cuts, cuts[1:]):
            mid = (u0 + u1) / 2
            inner = stripe if any(a <= mid <= b for a, b in bands) else panel
            if mid < rim or mid > length - rim:
                quad(edge, y_out, -w, w, u0, u1, front)
            else:
                quad(edge, y_out, -w, -w + rim, u0, u1, front)
                quad(inner, y_out, -w + rim, w - rim, u0, u1, front)
                quad(edge, y_out, w - rim, w, u0, u1, front)
        step = length / (2 * treads + 1)
        for k in range(2 * treads + 1):
            quad(tread if k % 2 else panel, y_in, -w + rim, w - rim, k * step, (k + 1) * step, -front)
        for sx in (-1, 1):                                    # lit kerbs on the walking face
            quad(edge, y_in, *sorted((sx * w, sx * (w - rim))), 0.0, length, -front)
        for x, out in ((-w, -1), (w, 1)):
            face(p, edge, [(x, y_out, hinge_z), (x, y_in, hinge_z), (x, y_in, hinge_z + length), (x, y_out, hinge_z + length)], (out, 0, 0))
        for z, out in ((hinge_z, -1), (hinge_z + length, 1)):
            face(p, edge, [(-w, y_out, z), (w, y_out, z), (w, y_in, z), (-w, y_in, z)], (0, 0, out))
    return angle


# ===== the walk-in shell every landed ship shares ===============================================================================

R_IN, DECK, CEIL = 5.2, 0.5, 3.4
DOOR_Y, DOOR_Z, DOOR_W, DOOR_L, DOOR_T = -5.95, 0.38, 2.4, 3.6, 0.12
GAP = 0.012
PANEL_W = 2 * R_IN * math.tan(radians(15)) + 0.06


def walk_cutters():
    """The room, the doorway (door-sized, as deep as the door) and the passage behind it."""
    room = prism(ngon(R_IN / cos(radians(15)), 12, 15), DECK - 0.05, CEIL + 0.05)
    frame = box_bm(-DOOR_W / 2 - GAP, DOOR_W / 2 + GAP, -9.0, DOOR_Y + DOOR_T + 0.02, DOOR_Z - 0.01, DOOR_Z + DOOR_L + GAP)
    passage = box_bm(-1.425, 1.425, DOOR_Y + DOOR_T, -4.9, DECK - 0.004, 2.9)
    return [room, frame, passage]


def is_inside(c):
    """A face of the hull that looks into the room or the passage."""
    if not DECK - 0.06 <= c.z <= CEIL + 0.06:
        return False
    if abs(c.x) <= 1.43 and -5.84 <= c.y <= -4.9:
        return True
    return all(c.x * cos(radians(k * 30)) + c.y * sin(radians(k * 30)) <= R_IN + 0.02 for k in range(12))


def shell(p, wall, band, glow, seat, cap, floor):
    """Deck, wall ring, ceiling, seats, power core: the same places and sizes as the shell the game's colliders are built for."""
    lathe(p, floor, [(0.18, 3.3), (DECK, 5.9)], n=12, phase=15)
    for k in range(12):
        a = radians(-90 + k * 30)
        rot = (0, 0, math.degrees(a) + 90)
        if k == 0:
            p.box(wall, (0, -R_IN, (DECK + 2.4 + CEIL) / 2), (PANEL_W, 0.06, CEIL - DECK - 2.4), rot=rot)
            continue
        p.box(wall, (R_IN * cos(a), R_IN * sin(a), (DECK + CEIL) / 2), (PANEL_W, 0.06, CEIL - DECK), rot=rot)
        p.box(band, ((R_IN - 0.05) * cos(a), (R_IN - 0.05) * sin(a), DECK + 1.1), (PANEL_W - 0.4, 0.04, 0.5), rot=rot)
    lathe(p, wall, [(CEIL, R_IN + 0.05), (CEIL + 0.15, R_IN + 0.05)], n=12, phase=15)
    lathe(p, glow, [(CEIL - 0.15, R_IN), (CEIL, R_IN)], n=12, cap=False, phase=15)
    p.cyl(glow, (0, 0, CEIL - 0.02), 0.5, 0.04, n=6)
    for sx in (-1, 1):
        p.box(seat, (sx * 1.0, 2.6, DECK + 0.3), (0.7, 0.7, 0.6))
        p.box(seat, (sx * 1.0, 2.25, DECK + 0.9), (0.7, 0.1, 0.8))
    p.cyl(glow, (-3.6, 1.8, DECK + 1.1), 0.3, 2.2, n=6)
    p.cyl(cap, (-3.6, 1.8, DECK + 0.1), 0.45, 0.2, n=6)
    p.cyl(cap, (-3.6, 1.8, DECK + 2.15), 0.45, 0.2, n=6)
    p.box(glow, (0, 0, DECK), (0.05, 6.0, 0.02))


def gate_solid(top=4.4, half=1.65, shoulder=0.45, back=-4.6, low=0.08):
    """The gate block, uncut: the hull is cut by it too, so the two never leave the same face twice in the passage."""
    pts = [(-half, low), (half, low), (half, top - shoulder), (half - shoulder, top), (-half + shoulder, top), (-half, top - shoulder)]
    return solid([[(x, DOOR_Y, z) for x, z in pts], [(x, back, z) for x, z in pts]])


def gatehouse(p, colour, inner, floor, cutters):
    """The framed opening: a gate block whose front face is the door's plane."""
    def col(c, n):
        if abs(c.z - DECK) < 0.02 and n.z > 0.9:
            return floor
        return inner if is_inside(c) else colour
    put(p, gate_solid(), col, cutters)


def walk_door(p, edge, panel, stripe, tread, bands):
    return door(p, DOOR_Y, DOOR_Z, DOOR_W, DOOR_L, DOOR_T, -1, (edge, panel, stripe, tread), True, bands=bands)


# ===== sliding legs ==============================================================================================================

def turned(pts, x, y, angle):
    c, s = cos(angle), sin(angle)
    return [(x + u * c - v * s, y + u * s + v * c) for u, v in pts]


def well(x, y, half, travel, angle=0.0):
    """The cutter of a leg well: a square shaft open downwards, deep enough for the stowed leg."""
    sq = turned([(-half, -half), (half, -half), (half, half), (-half, half)], x, y, angle)
    return prism(sq, -1.0, 2 * travel + 0.25)


def leg(p, index, x, y, half, travel, strut_colour, foot_colour, angle=0.0):
    """ShipLeg_<index>: a foot plate that is the lid of its well, and a strut. Built stowed (`travel` up) and exported down, as the committed ships are."""
    f = half - 0.01
    z0 = travel
    with p.part(f"ShipLeg_{index}", pivot=(x, y, 0.0), kind="slide", axis="z", limit=-travel, rest=-travel):
        put(p, prism(turned([(-f, -f), (f, -f), (f, f), (-f, f)], x, y, angle), z0, z0 + 0.16), foot_colour)
        s = 0.2
        put(p, prism(turned([(-s, -s), (s, -s), (s, s), (-s, s)], x, y, angle), z0 + 0.16, z0 + travel + 0.22), strut_colour)
        put(p, prism(turned([(-s - .08, -s - .08), (s + .08, -s - .08), (s + .08, s + .08), (-s - .08, s + .08)], x, y, angle), z0 + 0.16, z0 + 0.34), strut_colour)
    p.slot(f"ShipFoot_{index}", (x, y, 0.0), size=(2 * half, 2 * half, 0.0))


# ===== 1. crashed saucer =========================================================================================================

TILT = math.tan(radians(21))


def brim_z(x, lift=0.0):
    return 2.0 - x * TILT + lift


def brim_point(r, a, dz=0.0, sag=0.0):
    x, y = r * cos(a), r * sin(a)
    return (x, y, max(0.0 if dz < 0 else 0.56 if dz > 0.2 else 0.22, brim_z(x, dz - sag)))


def crashed():
    """A drum and dome with a wide brim slammed into the ground at a slant: one side buried and crumpled, the other reared up with its skin torn off."""
    p = Prop("GV_CrashedShip_01")
    cutters = walk_cutters()
    front = -5.85
    profile = [(0.0, 4.6), (0.45, 6.0), (1.1, 5.65), (3.4, 5.55), (3.9, 4.75), (4.5, 3.6), (5.0, 2.4), (5.25, 1.7)]
    # the torn hole in the upper hull: a ragged bite, front left, above the ceiling
    hole = solid([
        [(-2.2, -6.5, 3.75), (-1.55, -6.5, 4.25), (-2.1, -6.5, 5.4), (-4.4, -6.5, 5.6), (-5.3, -6.5, 4.2), (-3.9, -6.5, 3.65)],
        [(-2.2, -2.6, 3.75), (-1.55, -2.6, 4.25), (-2.1, -2.6, 5.4), (-4.4, -2.6, 5.6), (-5.3, -2.6, 4.2), (-3.9, -2.6, 3.65)]])

    def hull_colour(c, n):
        if is_inside(c):
            return "alien_grey"
        if c.z > 3.7 and c.y < -2.55 and -5.3 < c.x < -1.5 and math.hypot(c.x, c.y) < 5.4 and (n.y < -0.2 or abs(n.x) > 0.5 or abs(n.z) > 0.9):
            if c.y > -4.9 or n.y < -0.9:
                return "alien_dark"
        return "alien_dark" if c.z < 3.4 else "alien_grey"
    put(p, round_solid(profile, 16, 11.25, front), hull_colour, cutters + [hole, gate_solid()])
    gatehouse(p, "alien_grey", "alien_grey", "alien_grey", cutters)
    # bare ribs across the hole, one of them snapped
    for x, top, y in ((-4.45, (-4.0, -2.7, 5.0), -4.05), (-3.45, (-3.0, -2.5, 5.25), -4.55), (-2.5, (-2.2, -2.3, 5.3), -5.0)):
        mid = (x, y, 4.35)
        rod(p, "alien_grey", (x, y + 0.15, 3.6), mid, 0.16)
        if x != -3.45:
            rod(p, "alien_grey", mid, top, 0.16)
        else:
            rod(p, "alien_grey", mid, (x - 0.5, y - 0.35, 4.9), 0.14)
    rod(p, "metal_dark", (-4.9, -3.6, 4.3), (-2.0, -4.6, 4.45), 0.1)

    # the glass crown, leaning with the wreck, and a mast knocked over
    lean = Matrix.Translation((0, 0, 5.0)) @ Matrix.Rotation(radians(13), 4, "Y") @ Matrix.Translation((0, 0, -5.0))
    for profile_, n_, col_ in (([(4.75, 2.3), (5.45, 1.75)], 12, "metal_dark"), ([(5.4, 1.55), (6.0, 1.2), (6.4, 0.6), (6.5, 0.05)], 12, "glass")):
        bm = round_solid(profile_, n_)
        bmesh.ops.transform(bm, matrix=lean, verts=bm.verts)
        put(p, bm, col_)
    rod(p, "metal_dark", (0.9, 1.6, 4.9), (1.5, 2.2, 6.6), 0.16)
    rod(p, "metal_dark", (1.5, 2.2, 6.6), (3.1, 2.7, 7.1), 0.11)
    p.cyl("glow_cyan", (3.15, 2.72, 7.1), 0.14, 0.2, n=6)

    # the whole upper skin is one slanted saucer: 24 sectors running from the crown to a rim on a tilted plane. The front ones are sheared away for the door,
    # two at front left have lost their skin, and the low side has ploughed into the ground
    r0, r1, crown = 5.45, 6.85, (2.4, 4.95)
    bare = {14, 15}
    gone = {16, 17, 18, 19}
    buried = {22, 23, 0, 1}

    def top_at(r, a):
        """A point on the upper skin at radius r: on the straight line from the crown to the rim."""
        rim = brim_point(r1, a, 0.11)
        t = (r - crown[0]) / (r1 - crown[0])
        return (r * cos(a), r * sin(a), crown[1] + (rim[2] - crown[1]) * t)
    for k in range(24):
        a0, a1 = radians(15 * k), radians(15 * (k + 1))
        if k in gone or k in bare:
            continue
        outer = r1 - (0.0 if k not in buried else (0.55 if k % 2 else 0.05))
        sag = 0.3 if k in buried else 0.0
        pts = []
        for a in (a0, a1):
            pts.append([(crown[0] * cos(a), crown[0] * sin(a), crown[1]), brim_point(r0, a, -0.36), brim_point(outer, a, -0.11, sag),
                        brim_point(outer, a, 0.11, sag)])
        dark = k in (3, 9)

        def col(c, n, dark=dark):
            return "alien_dark" if (dark or n.z < 0.0) else "alien_grey"
        put(p, solid(pts), col, cutters + [hole])
        if k not in buried and k % 2 == 0:
            a = (a0 + a1) / 2
            x, y, z = top_at(6.5, a)
            p.cyl("glow_cyan", (x, y, z + 0.02), 0.24, 0.16, n=6)
    # the bare sectors: radial ribs and what is left of the outer ring
    for i, (deg, length) in enumerate(((217.5, 6.85), (232.5, 6.2))):
        a = radians(deg)
        rod(p, "alien_grey", brim_point(5.55, a), brim_point(length, a), 0.3, 0.34)
        rod(p, "alien_grey", (2.4 * cos(a), 2.4 * sin(a), 4.95), brim_point(length - 0.3, a), 0.2)
    rod(p, "metal_dark", brim_point(6.6, radians(210)), brim_point(6.45, radians(217.5)), 0.14)
    rod(p, "metal_dark", brim_point(6.2, radians(217.5)), brim_point(6.1, radians(232.5)), 0.14)
    rod(p, "metal_dark", brim_point(6.75, radians(210)), brim_point(6.65, radians(226), -0.9), 0.1)
    # a plate ripped up and hanging from the raised edge
    a = radians(183)
    hang = brim_point(6.7, a)
    put(p, yz_prism([(hang[1] - 0.6, hang[2] - 0.05), (hang[1] + 0.7, hang[2] - 0.05), (hang[1] + 0.3, hang[2] - 1.5), (hang[1] - 0.2, hang[2] - 1.0)],
                    hang[0] - 0.05, hang[0] + 0.05), "alien_dark")
    # plates buckled up where the low side ploughed in
    for y, h, lean in ((-3.2, 1.3, 0.5), (-1.0, 1.9, 0.8), (1.4, 1.2, 0.45), (3.3, 0.9, 0.6)):
        put(p, solid([[(5.5, y - 0.55, 0.0), (6.05, y - 0.55, 0.0), (6.05 + lean, y - 0.3, h), (5.85 + lean, y - 0.3, h)],
                      [(5.5, y + 0.55, 0.0), (6.05, y + 0.55, 0.0), (6.05 + lean, y + 0.2, h * 0.7), (5.85 + lean, y + 0.2, h * 0.7)]]),
            "alien_grey" if h > 1.2 else "alien_dark")

    # the four legs, all broken: a pad at each dent mark
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        x, y = 4.5962 * sx, 4.5962 * sy
        p.cyl("metal_dark", (x, y, 0.07), 0.4, 0.14, n=8)
        if sx < 0:
            knee = (x * 0.82 - 0.35, y * 0.98, 1.15)
            rod(p, "metal_dark", (x * 0.74, y * 0.74, brim_z(x * 0.74, -0.1)), knee, 0.24)
            rod(p, "metal_dark", knee, (x, y, 0.14), 0.2)
        else:
            rod(p, "metal_dark", (x * 0.72, y * 0.72, 0.5), (x, y, 0.17), 0.26)
        p.slot(f"ShipFoot_{i + 1}", (x, y, 0.0), size=(0.8, 0.8, 0.0))
    # engines at the back: one still mounted, one wrenched round
    for sx, yaw, z in ((1, 0, 0.9), (-1, -22, 1.7)):
        c = Vector((sx * 2.6, 6.4, z))
        p.cyl("metal_dark", tuple(c), 0.75, 2.0, n=8, axis="y", rot=(0, 0, yaw))
        back = c + Matrix.Rotation(radians(yaw), 3, "Z") @ Vector((0, 1.03, 0))
        p.cyl("black", tuple(back), 0.55, 0.08, n=8, axis="y", rot=(0, 0, yaw))

    shell(p, "alien_grey", "alien_dark", "glow_cyan", "alien_dark", "alien_dark", "alien_grey")
    walk_door(p, "alien_grey", "metal_dark", "glow_cyan", "alien_dark", bands=((2.5, 2.75),))
    return p


# ===== 2. egg ship ===============================================================================================================

EGG = [(0.16, 5.0), (0.45, 6.05), (1.5, 6.35), (3.0, 6.45), (4.4, 6.2), (5.9, 5.55), (7.4, 4.65), (8.9, 3.5), (10.2, 2.35), (11.3, 1.25), (12.0, 0.35)]


def egg_r(z):
    for (z0, r0), (z1, r1) in zip(EGG, EGG[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return EGG[-1][1]


def egg():
    """An egg wearing a wide halo ring, standing on four claws."""
    p = Prop("GV_ShipEgg_01")
    front = -5.85
    travel, half = 1.2, 0.5
    legs = [(5.2, 5.2), (-5.2, 5.2), (-5.2, -5.2), (5.2, -5.2)]
    wells = [well(x, y, half + 0.01, travel, math.atan2(y, x)) for x, y in legs]
    cutters = walk_cutters()

    def hull_colour(c, n):
        if is_inside(c):
            return "alien_gold"
        if abs(c.z - DECK) < 0.02 and n.z > 0.9:
            return "alien_dark"
        if c.z < 1.5:
            return "alien_dark"
        if 4.4 < c.z < 5.9 and int((math.degrees(math.atan2(c.y, c.x)) + 369) // 18) % 2:
            return "glass"
        if c.z > 10.2:
            return "alien_violet"
        return "alien_gold"
    put(p, round_solid(EGG, 20, 9.0, front), hull_colour, cutters + [gate_solid()])
    gatehouse(p, "alien_violet", "alien_gold", "alien_dark", cutters)
    lathe(p, "alien_violet", [(0.09, 3.6), (0.19, 4.3)], n=20, cap=False, phase=9)
    lathe(p, "glow_green", [(0.08, 2.6), (0.18, 2.9)], n=20, phase=9)
    lathe(p, "alien_violet", [(10.1, egg_r(10.1) + 0.14), (10.45, egg_r(10.45) + 0.1)], n=20, phase=9)
    rod(p, "alien_dark", (0, 0, 11.9), (0, 0, 12.9), 0.16)
    p.cyl("glow_green", (0, 0, 12.95), 0.2, 0.26, n=6)

    # the halo: a diamond-section ring on three blades
    put(p, ring_solid([(7.0, 0.0), (7.45, 0.42), (7.95, 0.0), (7.45, -0.42)], 28, cz=6.5),
        lambda c, n: "alien_violet" if n.z > 0 else "alien_dark")
    put(p, ring_solid([(7.9, -0.07), (8.0, -0.07), (8.0, 0.07), (7.9, 0.07)], 28, cz=6.5), "glow_green")
    for deg in (90, 210, 330):
        a = radians(deg)
        u, t = Vector((cos(a), sin(a), 0)), Vector((-sin(a), cos(a), 0)) * 0.12
        pts = [u * 4.7 + Vector((0, 0, 5.6)), u * 7.3 + Vector((0, 0, 6.35)), u * 7.3 + Vector((0, 0, 6.65)), u * 4.2 + Vector((0, 0, 7.6))]
        put(p, solid([[q - t for q in pts], [q + t for q in pts]]), "alien_violet")

    # four claws: each leg's well is in the flat underside of one
    for i, (x, y) in enumerate(legs):
        a = math.atan2(y, x)
        u, t = Vector((cos(a), sin(a), 0)), Vector((-sin(a), cos(a), 0))
        section = [(5.7, travel), (8.2, travel), (8.3, 2.0), (7.9, 2.95), (6.6, 4.0), (5.4, 4.5)]
        widths = [0.85, 0.8, 0.8, 0.75, 0.5, 0.4]
        rings = [[u * r + t * s * w + Vector((0, 0, z)) for (r, z), w in zip(section, widths)] for s in (-1, 1)]
        put(p, solid(rings), lambda c, n: "alien_dark" if c.z < 2.0 else "alien_violet", cutters + [wells[i]])
        leg(p, i + 1, x, y, half, travel, "alien_dark", "alien_violet", angle=a)

    shell(p, "alien_gold", "alien_violet", "glow_green", "alien_violet", "alien_dark", "alien_dark")
    walk_door(p, "alien_violet", "alien_gold", "glow_green", "alien_dark", bands=((1.3, 1.45), (2.7, 2.85)))
    return p


# ===== 3. freighter ==============================================================================================================

def freighter():
    """A hauler: crew block, two long outrigger engine hulls that hold the legs, a bridge on a neck to one side, two big cargo drums slung behind."""
    p = Prop("GV_ShipFreighter_01")
    travel, half = 1.5, 0.55
    legs = [(7.0, -4.2), (-7.0, -4.2), (7.0, 6.0), (-7.0, 6.0)]
    cutters = walk_cutters()

    def octo(f, z):
        return [(x * f, max(y * f, -5.85), z) for x, y in ((-3.3, -5.85), (3.3, -5.85), (5.8, -3.2), (5.8, 3.3), (3.3, 5.8), (-3.3, 5.8), (-5.8, 3.3), (-5.8, -3.2))]

    def hull_colour(c, n):
        if is_inside(c):
            return "concrete"
        if c.z < 1.0:
            return "metal_dark"
        if 2.75 < c.z < 3.35 and abs(n.z) < 0.3:
            return "truck_blue"
        return "metal_galv"
    block = solid([octo(0.9, 0.16), octo(1.0, 0.7), octo(1.0, 2.75), octo(1.0, 3.35), octo(1.0, 3.7), octo(0.78, 4.6)])
    put(p, block, hull_colour, cutters + [gate_solid()])
    gatehouse(p, "truck_blue", "concrete", "metal_galv", cutters)

    for sx in (-1, 1):
        def section(y, f, sx=sx):
            pts = ((-0.45, 1.5), (0.45, 1.5), (0.8, 2.1), (0.8, 3.3), (0.45, 4.0), (-0.45, 4.0), (-0.8, 3.3), (-0.8, 2.1))
            return [(sx * 7.0 + x * f, y, 2.75 + (z - 2.75) * f) for x, z in pts]
        wells = [well(x, y, half + 0.01, travel) for x, y in legs if x * sx > 0]
        # the underside is flat from end to end of the wells; the ends taper beyond them
        hull = solid([section(-6.3, 0.55), section(-5.2, 1.0), section(6.9, 1.0), section(7.7, 0.75)])
        put(p, hull, lambda c, n: "truck_blue" if c.y < -5.1 or c.y > 6.85 else "metal_galv", wells)
        p.cyl("metal_dark", (sx * 7.0, -6.36, 2.75), 0.38, 0.14, n=8, axis="y")
        p.cyl("metal_dark", (sx * 7.0, 7.95, 2.75), 0.55, 0.55, n=8, axis="y", top_radius=0.68)
        p.cyl("glow_amber", (sx * 7.0, 8.25, 2.75), 0.45, 0.06, n=8, axis="y")
        for y in (-2.4, 3.4):
            p.box("metal_dark", (sx * 6.0, y, 3.0), (0.9, 1.1, 0.45))
        for y in (-0.8, 1.0, 2.0):
            p.box("metal_dark", (sx * 7.79, y, 2.7), (0.1, 0.5, 0.8))
    for i, (x, y) in enumerate(legs):
        leg(p, i + 1, x, y, half, travel, "metal_dark", "concrete")

    # the bridge: a neck off the left of the roof carrying a cab with a raked window
    put(p, yz_prism([(-1.3, 4.4), (2.2, 4.4), (-0.2, 6.6), (-2.6, 6.6)], -4.0, -2.1), "metal_galv")
    cab = [(-4.9, 6.9), (-4.3, 6.4), (-0.4, 6.4), (0.0, 7.0), (0.0, 7.9), (-0.5, 8.35), (-3.6, 8.35), (-4.35, 7.85)]
    put(p, yz_prism(cab, -4.7, -1.3), lambda c, n: "glass" if n.y < -0.5 and c.z > 7.0 else ("truck_blue" if c.z > 8.0 else "metal_galv"))
    rod(p, "metal_dark", (-1.8, -0.6, 8.25), (-1.8, -0.6, 8.6), 0.08)
    p.cyl("glow_amber", (-1.8, -0.6, 8.6), 0.1, 0.12, n=6)
    p.box("metal_dark", (2.4, 1.0, 4.7), (2.2, 3.2, 0.35))
    p.cyl("concrete", (2.4, 1.0, 5.1), 0.85, 0.5, n=10)

    # the cargo: two drums on a spine
    p.box("metal_dark", (0, 8.0, 2.7), (1.6, 5.0, 1.6))
    for y in (7.35, 9.95):
        put(p, yz_prism([(y + 1.35 * cos(math.tau * k / 10), 3.45 + 1.35 * sin(math.tau * k / 10)) for k in range(10)], -4.6, 4.6), "metal_galv")
        for x in (-4.75, -2.3, 2.3, 4.75):
            put(p, yz_prism([(y + 1.45 * cos(math.tau * k / 10), 3.45 + 1.45 * sin(math.tau * k / 10)) for k in range(10)], x - 0.2, x + 0.2), "truck_blue" if abs(x) > 3 else "concrete")

    shell(p, "concrete", "metal_dark", "glow_amber", "rust", "metal_dark", "metal_galv")
    walk_door(p, "truck_blue", "metal_galv", "glow_amber", "metal_dark", bands=((0.9, 1.25), (1.65, 2.0), (2.4, 2.75)))
    return p


# ===== 4. abduction UFO ==========================================================================================================

def ufo():
    """A crane-game claw: a thin wide disc with a tall bubble, a flared beam throat under it and three hooked talons."""
    p = Prop("SH_AbductionUfo_01")
    lathe(p, "metal_dark", [(0.0, 1.05), (0.16, 0.95)], n=12)
    p.cyl("glow_cyan", (0, 0, 0.0), 0.8, 0.02, n=12)
    lathe(p, "alien_dark", [(0.14, 0.9), (0.5, 0.55), (1.0, 0.7), (1.45, 1.5)], n=12)
    lathe(p, "glow_cyan", [(0.52, 0.6), (0.66, 0.66)], n=12, cap=False)
    put(p, round_solid([(1.3, 1.6), (1.55, 3.0), (1.72, 3.05), (2.05, 2.1), (2.25, 1.45)], 18),
        lambda c, n: "alien_grey")
    put(p, ring_solid([(2.98, 1.56), (3.1, 1.56), (3.1, 1.7), (2.98, 1.7)], 18), "glow_cyan")
    for k in range(9):
        a = radians(k * 40 + 10)
        p.cyl("glow_cyan", (2.3 * cos(a), 2.3 * sin(a), 1.4), 0.17, 0.08, n=6)
    lathe(p, "metal_dark", [(2.18, 1.55), (2.38, 1.45)], n=12)
    lathe(p, "clear_glass", [(2.35, 1.35), (2.85, 1.2), (3.25, 0.8), (3.45, 0.05)], n=12)
    lathe(p, "alien_grey", [(2.35, 0.45), (2.75, 0.3), (2.95, 0.05)], n=8)        # the pilot's seat hump seen through the glass
    p.cyl("metal_dark", (0, 0, 3.52), 0.06, 0.2, n=6)
    p.cyl("glow_cyan", (0, 0, 3.62), 0.11, 0.08, n=6)
    for deg in (90, 210, 330):
        a = radians(deg)
        u, t = Vector((cos(a), sin(a), 0)), Vector((-sin(a), cos(a), 0))
        # a talon: shoulder on the disc, elbow out and high, a tapering hook down and back under
        spine = [(2.55, 1.9, 0.7, 0.45), (3.5, 2.1, 0.62, 0.5), (3.8, 1.35, 0.5, 0.48), (3.55, 0.6, 0.34, 0.34), (2.85, 0.03, 0.06, 0.07)]
        rings = []
        for i, (r, z, w, h) in enumerate(spine):
            prev, nxt = spine[max(i - 1, 0)], spine[min(i + 1, len(spine) - 1)]
            d = Vector((nxt[0] - prev[0], nxt[1] - prev[1])).normalized()
            nr, nz = -d.y * h / 2, d.x * h / 2
            rings.append([u * (r + s1 * nr) + t * s2 * w / 2 + Vector((0, 0, z + s1 * nz)) for s1, s2 in ((1, -1), (1, 1), (-1, 1), (-1, -1))])
        for i, (a_ring, b_ring) in enumerate(zip(rings, rings[1:])):
            put(p, solid([a_ring, b_ring]), ["alien_grey", "alien_grey", "metal_dark", "metal_dark"][i])
        c = u * 3.55 + Vector((0, 0, 2.02))
        p.cyl("metal_dark", tuple(c), 0.36, 0.74, n=8, axis="x", rot=(0, 0, deg + 90))
    return p


# ===== 5. drop ship ==============================================================================================================

def drop_ship():
    """A squat troop hopper: a bubble cab, a boxy hold with a tail door, four ring fans on stubby shoulders, two skids."""
    p = Prop("SH_DropShip_01")
    hinge_y, hinge_z, width, length, thick, floor = 3.5, 0.5, 1.9, 1.5, 0.1, 0.6
    bay = box_bm(-1.05, 1.05, 0.1, hinge_y - thick - 0.02, floor, 2.02)
    frame = box_bm(-width / 2 - GAP, width / 2 + GAP, hinge_y - thick - 0.02, hinge_y + 1.0, hinge_z - 0.01, hinge_z + length + GAP)

    def hold_section(y, f=1.0):
        pts = ((-1.0, 0.3), (1.0, 0.3), (1.45, 0.75), (1.45, 1.85), (0.9, 2.4), (-0.9, 2.4), (-1.45, 1.85), (-1.45, 0.75))
        return [(x * f, y, 1.35 + (z - 1.35) * f) for x, z in pts]

    def hold_colour(c, n):
        if abs(c.x) <= 1.06 and 0.09 < c.y < hinge_y - 0.05 and floor - 0.01 < c.z < 2.03:
            return "alien_dark" if c.z < floor + 0.01 or n.z < -0.9 else "metal_dark"
        if c.z < 0.75:
            return "alien_dark"
        return "alien_grey"
    put(p, solid([hold_section(-1.4), hold_section(hinge_y)]), hold_colour, [bay, frame])
    # the cab: a chin and a big raked bubble
    nose = [[(x, y, z) for x, z in sec] for y, sec in (
        (-1.4, ((-1.0, 0.35), (1.0, 0.35), (1.4, 0.8), (1.4, 1.7), (0.85, 2.3), (-0.85, 2.3), (-1.4, 1.7), (-1.4, 0.8))),
        (-3.1, ((-0.8, 0.35), (0.8, 0.35), (1.15, 0.7), (1.15, 1.15), (0.6, 1.4), (-0.6, 1.4), (-1.15, 1.15), (-1.15, 0.7))),
        (-4.4, ((-0.3, 0.6), (0.3, 0.6), (0.45, 0.7), (0.45, 0.95), (0.25, 1.05), (-0.25, 1.05), (-0.45, 0.95), (-0.45, 0.7))))]
    put(p, solid(nose), lambda c, n: "alien_dark" if c.z < 0.75 else "alien_grey")
    canopy = [[(x * w, y, zb + (z * h)) for x, z in ((-1, 0), (1, 0), (0.85, 0.65), (0.45, 1), (-0.45, 1), (-0.85, 0.65))]
              for y, w, h, zb in ((-3.95, 0.35, 0.18, 1.05), (-3.0, 0.85, 0.85, 1.3), (-2.0, 0.9, 0.95, 1.55), (-1.35, 0.65, 0.5, 2.0))]
    put(p, solid(canopy), "glass")
    for x in (-0.75, 0.75):
        p.box("glow_cyan", (x * 0.45, -4.38, 0.82), (0.16, 0.08, 0.1))

    # four ring fans
    for sx in (-1, 1):
        for y in (-1.15, 2.35):
            cx = sx * 3.15
            put(p, ring_solid([(0.82, -0.3), (1.08, -0.2), (1.08, 0.2), (0.92, 0.36), (0.78, 0.25)], 14, cx=cx, cy=y, cz=1.8),
                lambda c, n: "metal_dark" if n.z < 0.3 else "alien_grey")
            p.cyl("alien_dark", (cx, y, 1.75), 0.22, 0.34, n=8)
            for k in range(3):
                p.box("alien_dark", (cx + 0.45 * cos(radians(k * 120 + 30)), y + 0.45 * sin(radians(k * 120 + 30)), 1.75), (0.82, 0.22, 0.05), rot=(14, 0, k * 120 + 30))
            p.box("alien_grey", (sx * 1.75, y, 1.82), (0.9, 0.55, 0.22))
        # skids and their struts
        rod(p, "metal_dark", (sx * 1.35, -2.4, 0.07), (sx * 1.35, 2.5, 0.07), 0.2, 0.14)
        rod(p, "metal_dark", (sx * 1.35, -2.4, 0.07), (sx * 1.35, -2.9, 0.34), 0.2, 0.14)
        for y in (-1.6, 1.8):
            rod(p, "metal_dark", (sx * 1.35, y, 0.1), (sx * 0.95, y, 0.5), 0.18)
        # tail fins on the roof
        put(p, yz_prism([(1.9, 2.35), (3.0, 2.35), (3.45, 2.95), (2.9, 2.95)], sx * 0.75 - 0.07, sx * 0.75 + 0.07), "alien_dark")
        p.box("alien_dark", (sx * 1.47, 0.6, 1.4), (0.06, 1.3, 0.55))
        p.box("glow_cyan", (sx * 1.49, 0.6, 1.62), (0.04, 0.9, 0.08))
        # troop benches
        p.box("alien_dark", (sx * 0.86, 1.8, floor + 0.3), (0.36, 2.6, 0.1))
        p.box("alien_dark", (sx * 1.0, 1.8, floor + 0.75), (0.08, 2.6, 0.5))
    p.box("glow_cyan", (0, 1.7, 2.01), (0.3, 2.4, 0.03))
    door(p, hinge_y, hinge_z, width, length, thick, 1, ("metal_dark", "alien_grey", "glow_cyan", "alien_dark"), False, bands=((0.95, 1.08),), treads=4)
    return p


SHIPS = {"crashed": crashed, "egg": egg, "freighter": freighter, "ufo": ufo, "dropship": drop_ship}


def run(names=None):
    OUT.mkdir(parents=True, exist_ok=True)
    data = OUT / "parts.json"
    merged = json.loads(data.read_text(encoding="utf-8")) if data.exists() else {}
    for key in names or SHIPS:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        common.configure(out=str(OUT / "build"), glb=str(OUT), formats="glb", reset=True)
        props_lib.INTERACTIONS.clear()
        prop = SHIPS[key]()
        obj, coll = prop.finish()
        bpy.context.view_layer.update()
        common.export_fbx(coll, f"{prop.name}.fbx")
        tris = sum(len(f.vertices) - 2 for o in coll.all_objects if o.type == "MESH" for f in o.data.polygons)
        print("TRIS", prop.name, tris)
        merged[prop.name] = props_lib.INTERACTIONS.get(prop.name, {})
    data.write_text(json.dumps(merged, indent=1), encoding="utf-8")


if __name__ == "__main__":
    run(sys.argv[1:] or None)
