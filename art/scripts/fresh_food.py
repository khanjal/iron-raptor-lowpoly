"""A from-scratch take on the food models: trial of ten.

    python art/scripts/fresh_food.py            builds GLBs into out/fresh/

Every model is one object named for its id, origin on the floor at the centre of its base, front -Y.
"""

import math
import random
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common

TAU = math.tau
V = Vector


class Food:
    """Faces gathered per palette swatch, then turned into one object."""

    def __init__(self, name):
        self.name = name
        self.faces = {}                                   # swatch -> list of point lists (counter-clockwise from outside)
        self.matrix = Matrix.Identity(4)

    def face(self, swatch, pts):
        self.faces.setdefault(swatch, []).append([self.matrix @ V(p) for p in pts])

    def loft(self, swatch, rings, bottom=True, top=True):
        """Skin rings that run counter-clockwise about the direction they advance in. swatch may be fn(band, column)."""
        pick = swatch if callable(swatch) else (lambda _i, _k: swatch)
        n = len(rings[0])
        for i, (a, b) in enumerate(zip(rings, rings[1:])):
            for k in range(n):
                quad = [a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]]
                uniq = [p for j, p in enumerate(quad) if all((V(p) - V(q)).length > 1e-6 for q in quad[:j])]
                if len(uniq) > 2:
                    self.face(pick(i, k), uniq)
        if bottom:
            self.face(pick(0, 0), rings[0][::-1])
        if top:
            self.face(pick(len(rings) - 2, 0), rings[-1])

    def lathe(self, swatch, profile, n=12, centre=(0, 0), bottom=True, top=True, wave=None, sx=1.0, sy=1.0, phase=0.0):
        """profile: (z, radius) pairs going up the outside. wave(i, k) scales ring i's radius at column k."""
        rings = []
        for i, (z, r) in enumerate(profile):
            ring = []
            for k in range(n):
                a = TAU * k / n + phase
                s = r * (wave(i, k) if wave else 1.0)
                ring.append(V((centre[0] + sx * s * math.cos(a), centre[1] + sy * s * math.sin(a), z)))
            rings.append(ring)
        self.loft(swatch, rings, bottom, top)

    def prism(self, swatch, poly, z0, z1, side=None):
        """A counter-clockwise outline in XY pushed from z0 to z1."""
        lo = [V((x, y, z0)) for x, y in poly]
        hi = [V((x, y, z1)) for x, y in poly]
        n = len(poly)
        for k in range(n):
            self.face(side if side is not None else swatch, [lo[k], lo[(k + 1) % n], hi[(k + 1) % n], hi[k]])
        self.face(swatch, lo[::-1])
        self.face(swatch, hi)

    def tube(self, swatch, path, radii, n=6, bottom=True, top=True):
        """A round tube along a polyline."""
        rings = []
        side = None
        for i, p in enumerate(path):
            t = (V(path[min(i + 1, len(path) - 1)]) - V(path[max(i - 1, 0)])).normalized()
            if side is None:
                side = t.orthogonal().normalized()
            side = (side - t * side.dot(t)).normalized()
            up = t.cross(side)
            rings.append([V(p) + (side * math.cos(TAU * k / n) + up * math.sin(TAU * k / n)) * radii[i] for k in range(n)])
        self.loft(swatch, rings, bottom, top)

    def ico(self, swatch, centre, radius, sub=1, scale=(1, 1, 1), turn=0.0):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=radius)
        m = Matrix.Translation(V(centre)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Diagonal((*scale, 1.0)) @ Matrix.Rotation(turn * 1.7, 4, "X")
        for f in bm.faces:
            self.face(swatch, [m @ v.co for v in f.verts])
        bm.free()

    def build(self):
        coll = common.fresh_collection(self.name)
        pts = [p for faces in self.faces.values() for f in faces for p in f]
        mid = V([(min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in range(2)] + [min(p.z for p in pts)])
        objs = []
        for swatch, faces in self.faces.items():
            bm = bmesh.new()
            for f in faces:
                bm.faces.new([bm.verts.new(p - mid) for p in f])
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
            objs.append(common.new_mesh_object(f"{self.name}_{swatch}", bm, coll, swatch))
        obj = common.join(objs, self.name) if len(objs) > 1 else objs[0]
        obj.name = obj.data.name = self.name
        common.export_glb(coll, self.name)
        return common.describe(coll)


# ===== The ten =================================================================================================

def hamburger():
    """Reads by: a seeded dome, and a ragged stack of green, yellow, red and brown under it."""
    p = Food("FD_Hamburger_01")
    p.lathe("crust", [(0, .043), (.005, .050), (.016, .048)], n=12)
    p.lathe("fabric_brown", [(.0145, .045), (.019, .0505), (.027, .0495), (.031, .044)], n=12, wave=lambda i, k: 1 + .035 * ((k * 5 + i) % 3 - 1))
    # one slice of cheese: its corners hang over the patty
    ring = []
    for k in range(8):
        a = TAU * k / 8 + .25
        corner = k % 2 == 0
        r, z = (.0575, .0145) if corner else (.037, .0325)
        ring.append((r * math.cos(a), r * math.sin(a), z, a, corner))
    top = [V((x, y, z + .0022)) for x, y, z, _, _ in ring]
    low = [V((x, y, z - .0006)) for x, y, z, _, _ in ring]
    mid = [V((.047 * math.cos(a), .047 * math.sin(a), .0338)) for _, _, _, a, _ in ring]
    mid_low = [V((v.x, v.y, .031)) for v in mid]
    for k in range(8):
        j = (k + 1) % 8
        p.face("paint_yellow", [mid[k], top[k], top[j], mid[j]])
        p.face("paint_yellow", [low[k], mid_low[k], mid_low[j], low[j]])
        p.face("paint_yellow", [low[k], low[j], top[j], top[k]])
    p.face("paint_yellow", mid)
    p.face("paint_yellow", mid_low[::-1])
    p.lathe("berry_red", [(.033, .050), (.0405, .050)], n=10, phase=.3)
    # lettuce: a frilled skirt
    n = 18
    out = [V(((.054 if k % 2 == 0 else .046) * math.cos(TAU * k / n), (.054 if k % 2 == 0 else .046) * math.sin(TAU * k / n),
              .0385 + (.0045 if k % 4 == 0 else -.0035 if k % 4 == 2 else .001))) for k in range(n)]
    inner = [V((.040 * math.cos(TAU * k / n), .040 * math.sin(TAU * k / n), .041)) for k in range(n)]
    p.loft("plant_green", [inner, [v + V((0, 0, -.002)) for v in inner], out, [v + V((0, 0, .0028)) for v in out], [v + V((0, 0, .004)) for v in inner]],
           bottom=False, top=True)
    dome = [(.0425, .046), (.048, .053), (.060, .049), (.071, .036), (.077, .020), (.0795, .005)]
    p.lathe("crust", dome, n=14)
    # sesame
    rng = random.Random(3)
    for i, (ring_i, count, turn) in enumerate([(2, 9, .1), (3, 6, .5), (4, 3, 1.0)]):
        z0, r0 = dome[ring_i]
        z1, r1 = dome[ring_i + 1] if ring_i < 4 else dome[5]
        for k in range(count):
            a = TAU * k / count + turn + rng.uniform(-.12, .12)
            t = rng.uniform(.25, .65)
            z, r = z0 + (z1 - z0) * t, (r0 + (r1 - r0) * t) * math.cos(math.pi / 14) ** .5
            radial = V((math.cos(a), math.sin(a), 0))
            normal = (radial * (z1 - z0) + V((0, 0, r0 - r1))).normalized()
            along = normal.cross(V((-math.sin(a), math.cos(a), 0))).normalized()
            across = normal.cross(along)
            c = radial * r + V((0, 0, z)) + normal * .0004
            quad = [c + along * .0042, c + across * .0022, c - along * .0042, c - across * .0022]
            apex = c + normal * .0022
            for j in range(4):
                p.face("paint_white", [quad[j], quad[(j + 1) % 4], apex])
    return p


def hotdog():
    """Reads by: a sausage too long for its split bun, and a yellow zigzag."""
    p = Food("FD_HotDog_01")
    section = [(-.011, 0), (.011, 0), (.020, .010), (.021, .022), (.015, .031), (.008, .027), (.004, .017), (-.004, .017), (-.008, .027), (-.015, .031),
               (-.021, .022), (-.020, .010)]
    rings = []
    for x, s in [(-.069, .55), (-.062, .86), (-.045, 1), (0, 1.02), (.045, 1), (.062, .86), (.069, .55)]:
        rings.append([V((x, y * s, .014 + (z - .014) * s + 2.0 * x * x)) for y, z in section])
    p.loft(lambda i, k: "crust" if k in (3, 4, 8, 9) else "dough", rings)
    xs = [-.085, -.080, -.062, -.03, 0, .03, .062, .080, .085]
    path = [(x, 0, .0265 + 2.3 * x * x) for x in xs]
    p.tube("meat_red", path, [.004, .0095, .0115, .0115, .0115, .0115, .0115, .0095, .004], n=8)
    zig = [(-.060 + .012 * i, (.0068 if i % 2 else -.0068), 0) for i in range(11)]
    zig = [zig[0]] + [((a[0] + b[0]) / 2 if j else b[0], (a[1] + b[1]) / 2 if j else b[1], 0) for a, b in zip(zig, zig[1:]) for j in (1, 0)]
    zig = [(x, y, .0265 + 2.3 * x * x + math.sqrt(.0116 ** 2 - y * y)) for x, y, _ in zig]
    p.tube("paint_yellow", zig, [.0033] * len(zig), n=4)
    return p


def donut():
    """Reads by: a fat ring, pink icing that drips, coloured sprinkles."""
    p = Food("FD_Donut_01")
    n, R = 18, .029
    drip = [0, 0, 1, 0, 0, .5, 0, 0, .9, 0, 0, 0, .7, 0, 0, 0, .4, 0]

    def circle(r, z_of):
        return [V((r * math.cos(TAU * k / n), r * math.sin(TAU * k / n), z_of(k))) for k in range(n)]

    def level(r, z):
        return circle(r, lambda _k: z)

    # the cake of it: underside out, up the side to the icing, then the icing over the top and down the hole
    dough = [level(R - .007, .000), level(R + .010, .006), level(R + .015, .017)]
    p.loft("crust", [level(R - .013, .010), level(R - .007, .000)], bottom=False, top=False)
    p.loft("crust", dough, bottom=False, top=False)
    edge = circle(.0455, lambda k: .027 - .014 * drip[k])
    p.loft("crust", [dough[-1], edge], bottom=False, top=False)
    crown = [edge, circle(.042, lambda k: .033), level(R + .006, .041), level(R - .003, .042), level(R - .011, .036), level(R - .014, .027)]
    p.loft("fabric_pink", crown, bottom=False, top=False)
    p.loft("black", [crown[-1], level(R - .013, .010)], bottom=False, top=False)
    rng = random.Random(7)
    colours = ["paint_white", "paint_yellow", "glow_cyan", "paint_white", "cloth_red"]
    for i in range(22):
        a = TAU * i / 22 + rng.uniform(-.1, .1)
        r = R + rng.choice([-.004, .003, .008])
        z = .0416 if r < R + .007 else .0386
        c = V((r * math.cos(a), r * math.sin(a), z))
        t = rng.uniform(0, math.pi)
        d = V((math.cos(t), math.sin(t), 0)) * .0042
        p.tube(colours[i % 5], [c - d, c + d], [.0013, .0013], n=3)
    return p


def cheese():
    """Reads by: a triangle of bright yellow full of holes, orange rind on the round end."""
    p = Food("FD_CheeseWedge_01")
    h = .052
    tip = V((-.049, -.004, 0))
    arc = [V((.047 - .016 * (s * s), .045 * s, 0)) for s in (-1, -.5, 0, .5, 1)]
    up = V((0, 0, h))

    def holed(corners, holes, depth=.006):
        """A flat face (counter-clockwise from outside) with round dents: holes are (a, b, radius) in the face's own (0..1 along, up) frame."""
        o = corners[0]
        ex = (corners[1] - o).normalized()
        normal = (corners[1] - o).cross(corners[2] - o).normalized()
        ey = normal.cross(ex)
        flat = [V(((c - o).dot(ex), (c - o).dot(ey), 0)) for c in corners]
        loops = [flat]
        for hx, hy, r in holes:
            loops.append([V((hx + r * math.cos(-TAU * k / 7), hy + r * math.sin(-TAU * k / 7), 0)) for k in range(7)])
        every = [v for loop in loops for v in loop]

        def world(v):
            return o + ex * v.x + ey * v.y

        for tri in tessellate_polygon(loops):
            a, b, c = (every[i] for i in tri)
            if (b - a).cross(c - a).z < 0:
                b, c = c, b
            p.face("cheese_cut", [world(a), world(b), world(c)])
        for loop, (hx, hy, _r) in zip(loops[1:], holes):
            centre = V((hx, hy, 0))
            floor = [world(centre + (v - centre) * .6) - normal * depth for v in loop]
            rim = [world(v) for v in loop]
            for k in range(7):
                j = (k + 1) % 7
                p.face("cheese_hole", [rim[j], rim[k], floor[k], floor[j]])
            p.face("cheese_hole", floor[::-1])

    front = [tip, arc[0], arc[0] + up, tip + up]
    back = [arc[-1], tip, tip + up, arc[-1] + up]
    holed(front, [(.030, .022, .010), (.062, .035, .0085), (.073, .013, .0065), (.050, .010, .0045)])
    holed(back, [(.020, .030, .007), (.052, .018, .011), (.078, .036, .006)])
    # the top: tip and the arc, seen from above; its first edge gives the face its axes
    top = [tip + up] + [a + up for a in arc]
    holed(top, [(.052, .022, .008), (.072, .048, .0095), (.040, .009, .0045), (.078, .016, .005)])
    for a, b in zip(arc, arc[1:]):
        p.face("cheese_rind", [a, b, b + up, a + up])
    p.face("cheese_rind", ([tip] + arc)[::-1])
    return p


def grapes():
    """Reads by: a tapering heap of round berries, a woody stalk and a leaf."""
    p = Food("FD_Grapes_01")
    rng = random.Random(11)
    br = .0142
    p.matrix = Matrix.Rotation(math.pi, 4, "Z")                      # stalk to -X, as the model has always lain
    for x, count, ring, turn, lift in [(-.069, 1, 0, 0, .004), (-.050, 4, .012, .75, 0), (-.029, 6, .019, .2, 0), (-.006, 7, .023, .55, 0),
                                       (.017, 7, .023, .05, 0), (.040, 5, .018, .4, 0)]:
        for k in range(count):
            a = TAU * k / count + turn
            c = (x + rng.uniform(-.004, .004), ring * math.cos(a), br + ring * (1 + math.sin(a)) + lift)
            p.ico("grape_green", c, br * rng.uniform(.93, 1.05), sub=1, scale=(1.1, 1, 1), turn=rng.uniform(0, 3))
    p.ico("grape_green", (.052, .002, .030), br, turn=1.0)
    p.tube("bark", [(.040, 0, .040), (.060, 0, .048), (.069, .004, .062), (.082, .010, .068)], [.0052, .0045, .0036, .0034], n=5)
    # the leaf lies over the back of the shoulder, two faces each side of a midrib
    base = V((.056, -.006, .056))
    rim = [(.052, .036, .056), (.026, .028, .072), (.012, .050, .046), (-.008, .024, .064), (-.022, .006, .066), (.006, -.012, .074), (.034, -.030, .052)]
    pts = [V((x, -y, z)) for x, y, z in rim][::-1]                    # on the far side, clear of the berries in front
    mid = V((.018, -.010, .075))
    ring = [base] + pts
    for i, a in enumerate(ring):
        b = ring[(i + 1) % len(ring)]
        p.face("leaf_dark", [mid, a, b])
        p.face("leaf_dark", [mid - V((0, 0, .002)), b - V((0, 0, .002)), a - V((0, 0, .002))])
        p.face("leaf_dark", [a - V((0, 0, .002)), b - V((0, 0, .002)), b, a])
    return p


def watermelon():
    """Reads by: red flesh with black seeds inside a striped green skin, shown twice: the cut melon and one slice."""
    p = Food("FD_Watermelon_01")
    a, b, c = .225, .100, .120
    n = 20
    x0 = -.104
    xs = [x0, -.045, .025, .100, .160, .200, a - .0005]
    centre_y = .030

    def ring(x, jag):
        s = math.sqrt(max(1 - (x / a) ** 2, .0004))
        out = []
        for k in range(n):
            t = TAU * k / n + jag
            # rings run counter-clockwise about +X
            out.append(V((x, centre_y + b * s * math.cos(t), max(c + c * s * math.sin(t), .004))))
        return out

    rings = [ring(x, .06 if i % 2 else -.06) for i, x in enumerate(xs)]
    p.loft(lambda _i, k: "leaf_dark" if k % 4 in (0, 1) and k % 2 == 0 else "grass", rings, bottom=False, top=True)
    outer = rings[0]
    mid = V((x0, centre_y, c))

    def shrink(f, dx):
        return [mid + (v - mid) * f + V((dx, 0, 0)) for v in outer]

    pith, flesh = shrink(.92, -.0005), shrink(.80, -.001)
    for k in range(n):
        j = (k + 1) % n
        p.face("grass", [outer[j], outer[k], pith[k], pith[j]])
        p.face("lettuce_heart", [pith[j], pith[k], flesh[k], flesh[j]])
        p.face("berry_red", [flesh[j], flesh[k], mid + V((-.006, 0, 0))])

    def seed(at, up, side, normal):
        pts = [at + up * .0085, at - side * .0045 - up * .003, at - up * .006, at + side * .0045 - up * .003]
        apex = at + normal * .003
        for i in range(4):
            face = [pts[i], pts[(i + 1) % 4], apex]
            if (face[1] - face[0]).cross(face[2] - face[0]).dot(normal) < 0:
                face.reverse()
            p.face("black", face)

    for k in range(8):
        t = TAU * k / 8 + .3
        radial = V((0, math.cos(t), math.sin(t)))
        at = mid + V((-.0052, b * .45 * math.cos(t), c * .45 * math.sin(t)))
        seed(at, -radial, radial.cross(V((1, 0, 0))), V((-1, 0, 0)))
    p.tube("bark", [(a - .006, centre_y, c), (a + .012, centre_y, c + .004), (a + .018, centre_y - .010, c + .016)], [.006, .0045, .0035], n=5)
    # one slice, standing on its rind in front
    apex = V((.062, 0, .150))
    angles = [math.radians(d) for d in (-38, -25.3, -12.7, 0, 12.7, 25.3, 38)]
    y0, y1 = -.128, -.088

    def arc(r):
        return [V((apex.x + r * math.sin(t), 0, apex.z - r * math.cos(t))) for t in angles]

    bands = [arc(.150), arc(.135), arc(.123)]
    colours = ["grass", "lettuce_heart"]

    def at_y(v, y):
        return V((v.x, y, v.z))

    for i, colour in enumerate(colours):
        for k in range(6):
            quad = [bands[i][k], bands[i][k + 1], bands[i + 1][k + 1], bands[i + 1][k]]
            p.face(colour, [at_y(v, y0) for v in quad])
            p.face(colour, [at_y(v, y1) for v in quad[::-1]])
    for k in range(6):
        p.face("berry_red", [at_y(bands[2][k], y0), at_y(bands[2][k + 1], y0), at_y(apex, y0)])
        p.face("berry_red", [at_y(bands[2][k + 1], y1), at_y(bands[2][k], y1), at_y(apex, y1)])
        p.face("leaf_dark", [at_y(bands[0][k], y0), at_y(bands[0][k], y1), at_y(bands[0][k + 1], y1), at_y(bands[0][k + 1], y0)])
    for end, order in ((0, (1, 0)), (6, (0, 1))):
        chain = [bands[0][end], bands[1][end], bands[2][end], apex]
        for i, colour in enumerate(colours + ["berry_red"]):
            quad = [at_y(chain[i], (y0, y1)[order[0]]), at_y(chain[i], (y0, y1)[order[1]]), at_y(chain[i + 1], (y0, y1)[order[1]]),
                    at_y(chain[i + 1], (y0, y1)[order[0]])]
            p.face(colour, quad)
    for dx, z in [(-.030, .050), (0, .042), (.030, .050), (-.016, .078), (.016, .078), (0, .105)]:
        seed(V((apex.x + dx, y0 - .0002, z)), V((0, 0, 1)), V((1, 0, 0)), V((0, -1, 0)))
    return p


def cake():
    """Reads by: two tiers with dripping icing on a stand, lit candles, a cherry."""
    p = Food("FD_Cake_01")
    n = 16
    p.lathe("metal_galv", [(0, .075), (.010, .060), (.018, .026), (.036, .022), (.044, .070), (.048, .150), (.058, .160)], n=12)
    p.lathe("paint_white", [(.057, .120), (.128, .120)], n=n)

    def drips(colour, radius, z_top, lengths, turn=0.0):
        """An icing cap whose lower edge runs down the side here and there."""
        count = len(lengths)
        ang = [TAU * k / count + turn for k in range(count)]

        def ring(r, zs):
            return [V((r * math.cos(t), r * math.sin(t), z)) for t, z in zip(ang, zs)]

        low = ring(radius + .003, [z_top - d for d in lengths])
        p.loft(colour, [ring(radius - .001, [z_top - d - .002 for d in lengths]), low, ring(radius + .004, [z_top + .001] * count),
                        ring(radius - .006, [z_top + .007] * count)], bottom=False, top=True)

    drips("fabric_pink", .120, .126, [.012, .040, .012, .018, .012, .030, .010, .014, .046, .012, .020, .012, .034, .012])
    p.lathe("fabric_pink", [(.130, .078), (.188, .078)], n=12, bottom=False, top=False)
    drips("paint_white", .078, .186, [.008, .028, .008, .036, .008, .010, .022, .008, .016, .008, .030, .010], turn=.15)
    # piped rosettes round the foot
    for k in range(8):
        a = TAU * k / 8
        p.lathe("fabric_pink", [(.056, .019), (.066, .015), (.072, .004)], n=5, centre=(.129 * math.cos(a), .129 * math.sin(a)), bottom=False, phase=a)
    p.ico("cloth_red", (0, 0, .208), .021, sub=1)
    p.tube("leaf_dark", [(0, 0, .222), (.006, 0, .236), (.018, 0, .242)], [.0022, .002, .002], n=4)
    for k in range(5):
        a = TAU * k / 5 + .6
        x, y = .050 * math.cos(a), .050 * math.sin(a)
        p.lathe("paint_yellow", [(.190, .007), (.232, .007)], n=4, bottom=False, centre=(x, y))
        p.lathe("glow_amber", [(.232, .002), (.239, .007), (.256, .0004)], n=4, top=False, centre=(x, y))
    return p


def pie():
    """Reads by: a fluted crust round a lattice over red filling, in a flared tin."""
    p = Food("FD_Pie_01")
    p.lathe("metal_galv", [(0, .088), (.032, .109), (.034, .120), (.037, .120)], n=20)
    n = 36

    def ring(radius, z, amp=0.0, rise=0.0):
        return [V(((radius + (amp if k % 2 == 0 else -amp)) * math.cos(TAU * k / n), (radius + (amp if k % 2 == 0 else -amp)) * math.sin(TAU * k / n),
                   z + (rise if k % 2 == 0 else -rise))) for k in range(n)]

    p.loft("crust", [ring(.110, .035), ring(.114, .046, .0045), ring(.106, .057, .004, .0035), ring(.095, .051), ring(.093, .042)], bottom=False, top=False)
    p.lathe("berry_red", [(.036, .096), (.0485, .096), (.052, .060)], n=20, bottom=False)
    w = .0085

    def strip(axis, offset, z):
        half = math.sqrt(.099 ** 2 - (abs(offset) + w) ** 2)
        if axis == 0:
            poly = [(-half, offset - w), (half, offset - w), (half, offset + w), (-half, offset + w)]
        else:
            poly = [(offset - w, -half), (offset + w, -half), (offset + w, half), (offset - w, half)]
        p.prism("dough", poly, z, z + .0055, side="crust")

    for off in (-.062, -.021, .021, .062):
        strip(0, off, .0515)
        strip(1, off, .0545)
    return p


def turkey():
    """Reads by: a golden domed breast and two drumsticks up in the air with white paper frills, on an oval platter."""
    p = Food("FD_TurkeyRoast_01")
    p.lathe("metal_galv", [(0, .140), (.010, .170), (.024, .212), (.030, .220), (.027, .198), (.016, .172)], n=16, sy=.95)
    # the bird, breast up, along X: tail end (with the legs) at -X
    n = 10

    def section(x, hw, z0, z1):
        cz, hh = (z0 + z1) / 2, (z1 - z0) / 2
        out = []
        for k in range(n):
            t = TAU * k / n + math.pi / n
            c, s = math.cos(t), math.sin(t)
            out.append(V((x, hw * abs(c) ** .8 * (1 if c >= 0 else -1), cz + hh * abs(s) ** .85 * (1 if s >= 0 else -1))))
        return out

    shape = [(-.100, .040, .030, .085), (-.075, .085, .018, .125), (-.030, .110, .015, .158), (.030, .112, .015, .172), (.085, .095, .018, .162),
             (.125, .065, .025, .130), (.147, .028, .040, .092)]
    p.matrix = Matrix.Rotation(math.radians(128), 4, "Z")              # legs to the front, turned a little so both show
    p.loft("crust", [section(*s) for s in shape])
    for side in (-1, 1):
        # thigh, then the drumstick swinging up and in
        p.ico("crust", (-.045, side * .090, .065), .050, sub=1, scale=(1.35, .8, .95), turn=side * .2)
        path = [(-.040, side * .095, .060), (-.082, side * .096, .086), (-.118, side * .070, .125), (-.142, side * .044, .158)]
        p.tube("crust", path, [.030, .040, .024, .0115], n=7)
        d = (V(path[-1]) - V(path[-2])).normalized()
        end = V(path[-1])
        p.tube("paint_white", [end - d * .004, end + d * .030], [.0085, .0085], n=5, bottom=False)
        # the frill: a pleated paper cuff
        perp = d.orthogonal().normalized()
        perp2 = d.cross(perp)
        rings = []
        for at, r in [(.008, .011), (.022, .024), (.040, .015)]:
            rings.append([end + d * at + (perp * math.cos(TAU * k / 10) + perp2 * math.sin(TAU * k / 10)) * (r if k % 2 == 0 else r * .66) for k in range(8)])
        p.loft("paint_white", rings)
        # wing tucked against the side
        p.tube("crust", [(.092, side * .086, .082), (.052, side * .122, .060), (.012, side * .124, .036), (.052, side * .128, .030)],
               [.024, .023, .014, .006], n=5)
    p.matrix = Matrix.Identity(4)
    # greens and cranberries round the bird
    rng = random.Random(5)
    for k in range(9):
        a = TAU * k / 9 + .2
        c = V((.172 * math.cos(a), .160 * math.sin(a), .024))
        d = V((math.cos(a), math.sin(a), 0))
        s = V((-d.y, d.x, 0))
        tip = c + d * .040 + V((0, 0, .016))
        l, r, base = c + s * .030 + V((0, 0, .006)), c - s * .030 + V((0, 0, .006)), c - d * .030
        ridge = c + d * .004 + V((0, 0, .016))
        for tri in ([base, r, ridge], [r, tip, ridge], [tip, l, ridge], [l, base, ridge]):
            p.face("plant_green", tri)
        p.face("plant_green", [base, l, tip, r])
        if k % 3 == 0 and k:
            for j in range(2):
                q = c - d * .006 + s * (j - .5) * .020
                p.ico("berry_red", (q.x, q.y, .040 + .008 * (j == 1)), .011, turn=rng.uniform(0, 3))
    return p


def sandwich():
    """Reads by: triangles of bread with a stripy, overfilled cut side."""
    p = Food("FD_Sandwich_01")

    def half(length, thick, m, seed):
        """Cut face on local v = 0 looking -v, apex at v = length / 2, layers stacked in w over 0..thick."""
        p.matrix = m
        hl = length / 2
        rng = random.Random(seed)

        def slab(colour, w0, w1, out=0.0, wavy=0.0, side=None):
            xs = [-hl + length * i / 6 for i in range(7)]
            edge = [(x, -out + (wavy * (1 if i % 2 else -1) if 0 < i < 6 else 0)) for i, x in enumerate(xs)]
            poly = edge + [(0, hl)]
            lift = [rng.uniform(-wavy, wavy) * .5 if 0 < i < 6 else 0 for i in range(7)] + [0]
            lo = [V((x, y, w0 + d)) for (x, y), d in zip(poly, lift)]
            hi = [V((x, y, w1 + d)) for (x, y), d in zip(poly, lift)]
            n = len(poly)
            for k in range(n):
                p.face(side if side and k >= 6 else colour, [lo[k], lo[(k + 1) % n], hi[(k + 1) % n], hi[k]])
            for tri in tessellate_polygon([[V((x, y, 0)) for x, y in poly]]):
                a, b, c = tri
                if (lo[b] - lo[a]).cross(lo[c] - lo[a]).z < 0:
                    b, c = c, b
                p.face(colour, [hi[a], hi[b], hi[c]])
                p.face(colour, [lo[a], lo[c], lo[b]])

        t = thick / .050
        slab("dough", 0, .0125 * t, side="crust")
        slab("plant_green", .0120 * t, .0185 * t, out=.0035, wavy=.0028)
        slab("meat_red", .0188 * t, .0280 * t, out=.0012, wavy=.0014)
        slab("cheese_cut", .0280 * t, .0312 * t, out=.0030, wavy=.0008)
        slab("berry_red", .0312 * t, .0374 * t, out=.0004, wavy=.0008)
        slab("dough", .0374 * t, .050 * t, side="crust")
        p.matrix = Matrix.Identity(4)

    half(.112, .032, Matrix.Translation((0, -.044, 0)) @ Matrix.Rotation(math.radians(-5), 4, "Z"), 2)
    half(.112, .032, Matrix.Translation((.004, -.018, .0322)) @ Matrix.Rotation(math.radians(27), 4, "Z"), 9)
    return p


MODELS = [hamburger, hotdog, donut, cheese, grapes, watermelon, cake, pie, turkey, sandwich]


def main():
    repo = Path(__file__).resolve().parents[2]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    common.configure(out=repo / "out" / "fresh_build", glb=repo / "out" / "fresh", formats="glb")
    common.setup_scene()
    only = sys.argv[1].split(",") if len(sys.argv) > 1 else None
    for fn in MODELS:
        if only and fn.__name__ not in only:
            continue
        info = fn().build()
        size = [round(info["bbox_max"][i] - info["bbox_min"][i], 3) for i in (0, 2, 1)]
        print("BUILT", fn.__name__, info["triangles"], size)


if __name__ == "__main__":
    main()
