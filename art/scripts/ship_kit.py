"""What the ships are built with: colour names, closed solids and cuts, the framed door, the welled landing leg, the walk-in room and placing helpers.

A door is built shut, filling its opening and flush with the face round it; a landing leg's foot is the lid of its own well. A room is cut out of the solid hull,
so every wall has thickness and nothing of the hull reaches inside.
"""

import math
from math import cos, radians, sin

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import common
import props_lib

GREY, DARK, METAL, CYAN, GREEN, AMBER = "alien_grey", "alien_dark", "metal_dark", "glow_cyan", "glow_green", "glow_amber"
VIOLET, GOLD, ACID, GLASS, CLEAR, SCREEN = "alien_violet", "alien_gold", "alien_green", "glass", "clear_glass", "screen"
GALV, CONCRETE, BLUE, RED, YELLOW, RUST = "metal_galv", "concrete", "truck_blue", "barn_red", "paint_yellow", "rust"
WOOD, DIRT, SHADOW, BLACK = "wood_dark", "dirt", "shadow", "black"
RAMP, HINGE, SLIDE = "ShipRamp", "hinge", "slide"
GAP = 0.004
THICK = 0.12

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


def cut(bm, cutters, operation="DIFFERENCE"):
    """bm with every cutter taken out of it (exact boolean), or with "INTERSECT" only what lies inside each."""
    for cutter in cutters:
        a, b = _object(bm, "cut_a"), _object(cutter.copy(), "cut_b")
        mod = a.modifiers.new("cut", "BOOLEAN")
        mod.operation, mod.solver, mod.object = operation, "EXACT", b
        bm = bmesh.new()
        bm.from_object(a, bpy.context.evaluated_depsgraph_get())
        for ob in (a, b):
            me = ob.data
            bpy.data.objects.remove(ob)
            bpy.data.meshes.remove(me)
    return bm


def pieces(f, gate):
    """The face's corners as the polygons to build. Where a warped hull face is cut by a gate at x = +-gate, the cut edge bends within the gate's
    side plane and triangles of the face fold into that plane, flickering against the gate: such a face is built as its triangles, without those."""
    corners = [v.co.copy() for v in f.verts]
    on = [abs(abs(c.x) - gate) < 1e-4 for c in corners] if gate else []
    if sum(on) < 3:
        return [corners]
    from mathutils.geometry import tessellate_polygon          # here: the tests import this file with a stand-in mathutils
    return [[corners[i] for i in tri] for tri in tessellate_polygon([corners]) if not all(on[i] for i in tri)]


def put(p, bm, colour, cutters=(), gate=0.0):
    """Add a solid to the prop, after cutting; colour is a swatch name or fn(centre, normal) -> name; gate is the half width of a gate that cut it."""
    if cutters:
        bm = cut(bm, cutters)
    bm.normal_update()
    for f in bm.faces:
        name = colour(f.calc_center_median(), f.normal) if callable(colour) else colour
        dst = p._bm(name)
        for corners in pieces(f, gate):
            new = dst.faces.new([dst.verts.new(c) for c in corners])
            new.normal_update()
            if new.normal.dot(f.normal) < 0:
                new.normal_flip()
    bm.free()


def inlay(p, base, mark, centre, size, rot=(0, 0, 0)):
    """A flat mark as colour in the surface: the faces of `base` under the box (centre, size, rot: as for p.box, thin along the face's normal) are
    cut along the box's outline and what lies inside takes the colour `mark`. Nothing is added, so nothing stands proud.
    (A tenth of a mark may be missing where an earlier one crosses it.)"""
    frame = Matrix.Translation(centre) @ Euler([radians(a) for a in rot], "XYZ").to_matrix().to_4x4()
    thin = min(range(3), key=lambda k: size[k])
    across = [k for k in range(3) if k != thin]
    bm, back = p._bm(base), frame.inverted()
    for k in across:
        for side in (-1, 1):
            at, way = Vector((0, 0, 0)), Vector((0, 0, 0))
            at[k], way[k] = side * size[k] / 2, 1.0
            found = faces_under(bm, back, size, thin)
            geom = list({v for f in found for v in f.verts}) + list({e for f in found for e in f.edges}) + found
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=frame @ at, plane_no=frame.to_3x3() @ way)
    inside = [f for f in faces_under(bm, back, size, thin) if all(abs((back @ f.calc_center_median())[k]) < size[k] / 2 for k in across)]
    covered = sum(f.calc_area() for f in inside)
    if covered < 0.9 * size[across[0]] * size[across[1]]:
        raise ValueError(f"inlay {mark} on {base} at {tuple(centre)}: only {covered:.5f} m2 of it lies on the surface")
    dst = p._bm(mark)
    for f in inside:
        dst.faces.new([dst.verts.new(v.co) for v in f.verts]).normal_update()
    bmesh.ops.delete(bm, geom=inside, context="FACES")


def faces_under(bm, back, size, thin):
    """The faces of bm that lie along a box of `size` (back: the model into the box's frame), where its outline can reach them."""
    bm.normal_update()
    across = [k for k in range(3) if k != thin]
    found = []
    for f in bm.faces:
        pts = [back @ v.co for v in f.verts]
        normal = back.to_3x3() @ f.normal
        if abs(normal[thin]) < 0.99 or abs(normal.dot(pts[0]) / normal[thin]) > 0.006:
            continue
        if all(min(q[k] for q in pts) < size[k] / 2 - 1e-5 and max(q[k] for q in pts) > 1e-5 - size[k] / 2 for k in across):
            found.append(f)
    return found


def face(p, colour, pts, out):
    p.poly(colour, pts, facing=out)


# ===== the door ==================================================================================================================

KNUCKLE, SLIP, SILL = 0.03, 0.0008, 0.004               # hinge barrel radius, the play between barrels, the sill's gap under a door
CANOPY_PIN, LID_PIN = 0.033, 0.03


def barrel_x(x0, x1, y, z, radius=KNUCKLE):
    """A hinge barrel along x."""
    return yz_prism([(y + radius * cos(radians(30 * k)), z + radius * sin(radians(30 * k))) for k in range(12)], x0, x1)


def barrel_z(x, y, z0, z1, radius):
    """A hinge barrel standing upright."""
    return prism([(x + radius * cos(radians(30 * k)), y + radius * sin(radians(30 * k))) for k in range(12)], z0, z1)


def hinge_sockets(hinge_y, hinge_z, width):
    """Cutters that let a ramp's own barrels turn in the sill."""
    w = width / 2
    return [barrel_x(*sorted((sx * (w - 0.245), sx * (w + GAP))), hinge_y, hinge_z, KNUCKLE + 0.003) for sx in (-1, 1)]


def hinge_lugs(p, colour, half, y, z, radius, leaf=0.0):
    """The body's side of a hinge along x: a lug just beyond each end of the moving barrel, with a leaf `leaf` m down into the hull."""
    for sx in (-1, 1):
        span = sorted((sx * (half + SLIP), sx * (half + 0.1)))
        put(p, barrel_x(span[0], span[1], y, z, radius), colour)
        if leaf:
            put(p, box_bm(span[0] + 0.001, span[1] - 0.001, y - radius * 0.7, y + radius * 0.7, z - leaf, z), colour)


def split(x0, x1, u0, u1, window):
    """The rectangle x0..x1 by u0..u1 with the window (u0, u1, half width) taken out of it, as up to four rectangles."""
    if window is None or u1 <= window[0] or u0 >= window[1]:
        return [(x0, x1, u0, u1)]
    low, high, half = window
    a, b = max(u0, low), min(u1, high)
    out = [(x0, x1, u0, a), (x0, x1, b, u1), (x0, min(x1, -half), a, b), (max(x0, half), x1, a, b)]
    return [r for r in out if r[1] - r[0] > 1e-6 and r[3] - r[2] > 1e-6]


class Slab:
    """A door's slab, standing on its hinge line: flat rectangles on its two faces, with an optional window through it."""

    def __init__(self, p, hinge_y, hinge_z, front, thick, window):
        self.p, self.z, self.front, self.window = p, hinge_z, front, window
        self.y_out, self.y_in = hinge_y, hinge_y - front * thick

    def quad(self, colour, y, x0, x1, u0, u1, out):
        face(self.p, colour, [(x0, y, self.z + u0), (x1, y, self.z + u0), (x1, y, self.z + u1), (x0, y, self.z + u1)], (0, out, 0))

    def outer(self, colour, x0, x1, u0, u1):
        for rect in split(x0, x1, u0, u1, self.window):
            self.quad(colour, self.y_out, *rect, self.front)

    def inner(self, colour, x0, x1, u0, u1):
        for rect in split(x0, x1, u0, u1, self.window):
            self.quad(colour, self.y_in, *rect, -self.front)

    def glaze(self, frame):
        """One clear pane in the window, and the window's four reveals."""
        low, high, half = self.window
        self.quad(CLEAR, (self.y_out + self.y_in) / 2, -half, half, low, high, self.front)
        for x, out in ((-half, 1), (half, -1)):
            face(self.p, frame, [(x, self.y_out, self.z + low), (x, self.y_in, self.z + low), (x, self.y_in, self.z + high), (x, self.y_out, self.z + high)], (out, 0, 0))
        for u, out in ((low, 1), (high, -1)):
            face(self.p, frame, [(-half, self.y_out, self.z + u), (half, self.y_out, self.z + u), (half, self.y_in, self.z + u), (-half, self.y_in, self.z + u)], (0, 0, out))


def door_front(slab, w, length, edge, panel, stripe, bands, rim=0.14):
    cuts = sorted({0.0, rim, length - rim, length, *[u for b in bands for u in b]})
    for u0, u1 in zip(cuts, cuts[1:]):
        mid = (u0 + u1) / 2
        if mid < rim or mid > length - rim:
            slab.outer(edge, -w, w, u0, u1)
            continue
        inner = stripe if any(a <= mid <= b for a, b in bands) else panel
        slab.outer(edge, -w, -w + rim, u0, u1)
        slab.outer(inner, -w + rim, w - rim, u0, u1)
        slab.outer(edge, w - rim, w, u0, u1)


def door_back(slab, w, length, edge, panel, tread, treads, rim=0.14):
    """The walking face: treads, and lit kerbs on both sides."""
    step = length / (2 * treads + 1)
    for k in range(2 * treads + 1):
        slab.inner(tread if k % 2 else panel, -w + rim, w - rim, k * step, (k + 1) * step)
    for sx in (-1, 1):
        slab.inner(edge, *sorted((sx * w, sx * (w - rim))), 0.0, length)


def door_edges(p, slab, w, length, edge):
    y_out, y_in, z0 = slab.y_out, slab.y_in, slab.z
    for x, out in ((-w, -1), (w, 1)):
        face(p, edge, [(x, y_out, z0), (x, y_in, z0), (x, y_in, z0 + length), (x, y_out, z0 + length)], (out, 0, 0))
    for z, out in ((z0, -1), (z0 + length, 1)):
        face(p, edge, [(-w, y_out, z), (w, y_out, z), (w, y_in, z), (-w, y_in, z)], (0, 0, out))


def door(p, hinge_y, hinge_z, width, length, thick, front, colours, rest_open, bands=(), treads=7, window=None):
    """The part `ShipRamp`, built shut: a slab standing in its frame with its outer face flush at y = hinge_y, hinged on its outer bottom edge.
    front is -1 for a door in the front face, +1 for one in the rear. Returns the opening angle that puts its tip on the ground (z 0).
    colours = (edge, panel, stripe, tread); bands are (u0, u1) heights of the stripe on the outer face; window = (u0, u1, half width) of a port."""
    edge, panel, stripe, tread = colours
    angle = math.degrees(math.acos(-hinge_z / length))
    limit = angle if front < 0 else -angle
    w = width / 2
    hinge_lugs(p, edge, w, hinge_y, hinge_z, KNUCKLE)
    with p.part(RAMP, pivot=(0, hinge_y, hinge_z), kind=HINGE, axis="x", limit=round(limit, 3), rest=round(limit, 3) if rest_open else 0.0):
        for sx in (-1, 1):
            put(p, barrel_x(*sorted((sx * (w - 0.24), sx * w)), hinge_y, hinge_z), edge)
        slab = Slab(p, hinge_y, hinge_z, front, thick, window)
        door_front(slab, w, length, edge, panel, stripe, bands)
        door_back(slab, w, length, edge, panel, tread, treads)
        door_edges(p, slab, w, length, edge)
        if window:
            slab.glaze(edge)
    return angle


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
    with p.part(f"ShipLeg_{index}", pivot=(x, y, 0.0), kind=SLIDE, axis="z", limit=-travel, rest=-travel):
        put(p, prism(turned([(-f, -f), (f, -f), (f, f), (-f, f)], x, y, angle), z0, z0 + 0.16), foot_colour)
        s = 0.2
        put(p, prism(turned([(-s, -s), (s, -s), (s, s), (-s, s)], x, y, angle), z0 + 0.16, z0 + travel + 0.22), strut_colour)
        put(p, prism(turned([(-s - .08, -s - .08), (s + .08, -s - .08), (s + .08, s + .08), (-s - .08, s + .08)], x, y, angle), z0 + 0.16, z0 + 0.34), strut_colour)
    p.slot(f"ShipFoot_{index}", (x, y, 0.0), size=(2 * half, 2 * half, 0.0))


# ===== a walk-in room behind a framed door ========================================================================================

class Entry:
    """A doorway in the front (front=-1, faces -Y) or the back (front=+1) of a hull: the face at y, a floor, a door `width` x `length`."""

    def __init__(self, y, floor, width, length, front=-1):
        self.y, self.floor, self.width, self.length, self.front = y, floor, width, length, front
        self.hinge = floor - 0.06

    def gate(self, depth, margin=0.25):
        """The gate block, uncut: cut the hull by it too, so the two never leave one face twice."""
        half, low, top = self.width / 2 + margin, max(0.02, self.floor - 0.4), self.hinge + self.length + margin
        chamfer = margin
        pts = [(-half, low), (half, low), (half, top - chamfer), (half - chamfer, top), (-half + chamfer, top), (-half, top - chamfer)]
        back = self.y - self.front * depth
        return solid([[(x, self.y, z) for x, z in pts], [(x, back, z) for x, z in pts]])

    def cutters(self, reach):
        """The door's own recess and the passage from behind it, `reach` m into the hull."""
        inner = self.y - self.front * (THICK + 0.02)
        ys = sorted((self.y + self.front * 3.0, inner))
        frame = box_bm(-self.width / 2 - GAP, self.width / 2 + GAP, ys[0], ys[1], self.hinge - SILL, self.hinge + self.length + GAP)
        deep = sorted((self.y - self.front * THICK, self.y - self.front * reach))
        passage = box_bm(-self.width / 2 - 0.02, self.width / 2 + 0.02, deep[0], deep[1], self.floor, self.hinge + self.length - 0.02)
        return [frame, passage, *hinge_sockets(self.y, self.hinge, self.width)]

    def door(self, p, colours, rest_open=False, bands=(), treads=5, window=None):
        return door(p, self.y, self.hinge, self.width, self.length, THICK, self.front, colours, rest_open, bands=bands, treads=treads, window=window)


def lined(inside, wall, floor, ceiling, outside):
    """A colour function for a hull with a room in it: the room's floor, walls and ceiling, and `outside` (a name or fn) elsewhere."""
    def colour(c, n):
        if inside(c):
            if n.z > 0.7:
                return floor
            return ceiling if n.z < -0.7 else wall
        return outside(c, n) if callable(outside) else outside
    return colour


def in_box(x, y0, y1, z0, z1):
    """Is a point inside |x|, y0..y1, z0..z1 (a little generous, so the room's own faces count)."""
    def test(c):
        return abs(c.x) <= x + 0.02 and y0 - 0.02 <= c.y <= y1 + 0.02 and z0 - 0.02 <= c.z <= z1 + 0.02
    return test


def any_of(*tests):
    return lambda c: any(t(c) for t in tests)


# ===== placing ===================================================================================================================

class At:
    """Draw in a frame of its own: origin (x, y, z) in the prop, turned `yaw` degrees about Z."""

    def __init__(self, p, x=0.0, y=0.0, z=0.0, yaw=0.0):
        self.p, self.o, self.yaw = p, Vector((x, y, z)), yaw

    def v(self, point):
        return tuple(self.o + Matrix.Rotation(radians(self.yaw), 3, "Z") @ Vector(point))

    def box(self, colour, centre, size, tilt=(0.0, 0.0), taper=1.0):
        self.p.box(colour, self.v(centre), size, rot=(tilt[0], tilt[1], self.yaw), taper=taper)

    def inlay(self, base, mark, centre, size, tilt=(0.0, 0.0)):
        inlay(self.p, base, mark, self.v(centre), size, rot=(tilt[0], tilt[1], self.yaw))

    def rod(self, colour, a, b, width, height=None):
        props_lib.rod(self.p, colour, self.v(a), self.v(b), width, height)

    def cyl(self, colour, centre, radius, height, n=8, top=None):
        self.p.cyl(colour, self.v(centre), radius, height, n=n, top_radius=top)


# ===== small shapes ===============================================================================================================

def chain(p, colour, points, width, height=None):
    """A bent bar: straight beams from point to point (a cable, a strap, a leg)."""
    for a, b in zip(points, points[1:]):
        props_lib.rod(p, colour, a, b, width, height)


def ring(p, colour, centre, r_in, r_out, height, n=8, phase=0.0):
    """A flat closed ring standing on centre."""
    put(p, ring_solid([(r_in, 0.0), (r_out, 0.0), (r_out, height), (r_in, height)], n, *centre, phase=phase), colour)


def turned_solid(profile, centre=(0.0, 0.0, 0.0), n=8, axis="z", phase=0.0):
    """A solid of revolution from (height, radius) pairs, about an axis through centre along z, y or x."""
    bm = round_solid(profile, n, phase)
    turn = {"z": Matrix.Identity(4), "y": Matrix.Rotation(radians(-90), 4, "X"), "x": Matrix.Rotation(radians(90), 4, "Y")}[axis]
    bmesh.ops.transform(bm, matrix=Matrix.Translation(centre) @ turn, verts=bm.verts)
    return bm


def polar(radius, degrees):
    return radius * cos(radians(degrees)), radius * sin(radians(degrees))


def around(count, radius, phase=0.0):
    """(angle in degrees, x, y) of `count` places evenly round a circle."""
    for k in range(count):
        deg = phase + 360 * k / count
        yield deg, radius * cos(radians(deg)), radius * sin(radians(deg))


# ===== the size each model had ====================================================================================================

def fit(p, box):
    """Stretch the finished body to exactly the box (x0, y0, z0, x1, y1, z1) the model has always had: same size, same origin, same back face."""
    def settle(obj):
        verts = obj.data.vertices
        lo = [min(v.co[i] for v in verts) for i in range(3)]
        hi = [max(v.co[i] for v in verts) for i in range(3)]
        for v in verts:
            for i in range(3):
                v.co[i] = box[i] + (v.co[i] - lo[i]) * (box[i + 3] - box[i]) / (hi[i] - lo[i])
    p.post = settle


# ===== cockpits ===================================================================================================================

COAMING = 0.85                                           # the cockpit's rim above its floor


def tub(x, y, floor):
    """The cutter of a cockpit whose sitter's origin is at (x, y, floor): footwell, elbow room, open upwards."""
    return box_bm(x - 0.62, x + 0.62, y - 0.88, y + 0.46, floor, floor + 3.0)


def in_tub(x, y, floor):
    return lambda c: abs(c.x - x) <= 0.63 and y - 0.89 <= c.y <= y + 0.47 and floor - 0.01 <= c.z <= floor + COAMING + 0.01


def canopy(p, x, y, floor, frame=METAL, open_degrees=65.0):
    """The part `Canopy`: a clear bubble with a frame, hinged along its back edge on the coaming; it lifts to let the pilot in."""
    base = floor + COAMING + 0.036
    stations = ((-0.98, 0.52, 0.18), (-0.62, 0.7, 0.6), (-0.14, 0.72, 0.8), (0.34, 0.72, 0.8), (0.56, 0.66, 0.36))

    def shell_at(shrink):
        rings = []
        for dy, half, high in stations:
            w, h = half - shrink, high - shrink
            rings.append([(x + u * w, y + dy, base + v * h) for u, v in ((-1, 0), (1, 0), (0.93, 0.62), (0.5, 1), (-0.5, 1), (-0.93, 0.62))])
        return rings
    pivot = (x, y + 0.56, base)
    edge = stations[-2][1] + 0.027                       # half the back edge, rails included
    with p.part("Canopy", pivot=pivot, kind=HINGE, axis="x", limit=-open_degrees, rest=0.0):
        outer = shell_at(0.0)
        for a, b in zip(outer, outer[1:]):
            for i in range(1, 6):
                p.poly(CLEAR, [a[i], a[(i + 1) % 6], b[(i + 1) % 6], b[i]], away_from=(x, (a[0][1] + b[0][1]) / 2, base))
        for end, out in ((outer[0], -1), (outer[-1], 1)):
            p.poly(CLEAR, end, facing=(0, out, 0))
        for i in (0, 1):                                 # the sill rails, and a hoop behind the pilot's head
            chain(p, frame, [r[i] for r in outer], 0.05)
        chain(p, frame, [outer[3][i] for i in (0, 5, 4, 3, 2, 1)], 0.05)
        put(p, barrel_x(x - edge, x + edge, pivot[1], base, CANOPY_PIN), frame)
    for sx in (-1, 1):
        lug = sorted((x + sx * (edge + SLIP), x + sx * (edge + 0.09)))
        put(p, barrel_x(lug[0], lug[1], pivot[1], base, CANOPY_PIN), METAL)
        put(p, box_bm(lug[0] + 0.001, lug[1] - 0.001, pivot[1] - 0.02, pivot[1] + 0.02, base - 0.07, base), METAL)


def dome(p, rings, colour=CLEAR):
    """One outward layer of panes between rings of equal length (no caps), so nothing blended lies behind it."""
    for a, b in zip(rings, rings[1:]):
        pts = [Vector(q) for q in a + b]
        middle = sum(pts, Vector()) / len(pts)
        for i in range(len(a)):
            j = (i + 1) % len(a)
            p.poly(colour, [a[i], a[j], b[j], b[i]], away_from=middle)


def circle(radius, z, n, x=0.0, y=0.0, phase=0.0):
    return [(x + radius * cos(radians(phase + 360 * k / n)), y + radius * sin(radians(phase + 360 * k / n)), z) for k in range(n)]


# ===== registry and hulls with rooms ==============================================================================================

PIECES = {}                                              # name -> (builder, group); ships.py and ship_parts.py fill it


def piece(group, name):
    def add(fn):
        PIECES[name] = (fn, group)
        return fn
    return add


def passage_test(entry, reach):
    ys = sorted((entry.y - entry.front * THICK, entry.y - entry.front * reach))
    return in_box(entry.width / 2 + 0.02, ys[0], ys[1], entry.floor, entry.hinge + entry.length - 0.02)


def hull_with_door(p, entry, hulls, room, colours, gate_depth, reach, margin=0.25, extra=()):
    """Put solids round a walk-in room behind a framed door. room = (cutter, inside test); colours = (wall, floor, ceiling, gate);
    hulls = [(solid, outside colour)]; extra = more (cutter, inside test) pairs, open to the room."""
    wall, floor, ceiling, frame = colours
    inside = any_of(room[1], passage_test(entry, reach), *(test for _, test in extra))
    cutters = [room[0], *(c for c, _ in extra), *entry.cutters(reach)]
    gate = entry.gate(gate_depth, margin)
    for bm, outside in hulls:
        put(p, bm, lined(inside, wall, floor, ceiling, outside), cutters + [gate.copy()], entry.width / 2 + margin)
    put(p, gate, lined(inside, wall, floor, ceiling, frame), cutters)


def box_room(half, y0, y1, z0, z1):
    return box_bm(-half, half, y0, y1, z0, z1), in_box(half, y0, y1, z0, z1)


def in_bm(bm):
    """Is a point in the box of a cutter (its faces count)."""
    low = [min(v.co[i] for v in bm.verts) - 0.02 for i in range(3)]
    high = [max(v.co[i] for v in bm.verts) + 0.02 for i in range(3)]
    return lambda c: all(a <= v <= b for a, v, b in zip(low, c, high))


def cockpit_hull(p, hull, x, y, floor, outside, frame=METAL, extra=(), open_degrees=65.0):
    """Put a craft's hull with a cockpit tub in it (and any bay cutters), and the canopy over the tub."""
    inside = any_of(in_tub(x, y, floor), *(in_bm(b) for b in extra))
    put(p, hull, lined(inside, DARK, frame, DARK, outside), [tub(x, y, floor), *extra])
    canopy(p, x, y, floor, frame, open_degrees)
