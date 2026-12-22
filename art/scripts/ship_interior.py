"""Stage 1 concept of the alien ship's inside pieces (docs/assets/briefs/ship-interior.md): builds, checks and draws them into
out/ship_interior. Nothing is exported to the site.

Headless only, with the bpy module:  python art/scripts/ship_interior.py [check] [case styles more carousel belt trophies consoles thumbs]
"""
import ctypes
import math
import sys
from math import cos, sin, radians, pi, tau
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "out" / "ship_interior"
sys.path.insert(0, str(ROOT / "art" / "scripts"))

import bpy
import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import common
import props_lib
import ship_kit
from ship_kit import chain, ngon, prism, put, ring_solid, solid, yz_prism

Prop, rod = props_lib.Prop, props_lib.rod
common.configure(out=str(OUT / "export"))

SHELL, TRIM, GLOW, INSIDE = "alien_dark", "alien_gold", "glow_cyan", "alien_violet"
ACCENT, STYLE = TRIM, "royal"
#            shell          trim          glow          inside         accent
STYLES = {"royal":   ("alien_dark", "alien_gold", "glow_cyan", "alien_violet", "alien_gold"),
          "clean":   ("alien_grey", "alien_grey", "glow_cyan", "alien_dark", "alien_gold"),
          "grown":   ("alien_violet", "horn_cream", "glow_amber", "shadow", "horn_cream"),
          "salvage": ("metal_dark", "metal_galv", "glow_amber", "office_grey", "rust")}


def use_style(style):
    global SHELL, TRIM, GLOW, INSIDE, ACCENT, STYLE
    STYLE = style
    SHELL, TRIM, GLOW, INSIDE, ACCENT = STYLES[style]
RH = 0.45            # ring pitch of the stacking case
BASE_H = 0.38
STACK_R, CAR_R = 0.50, 0.468
STACK_N = 6
CAR_N, CAR_PITCH = 6, 0.456
HOOD_HALF = 95.0     # carousel housing: degrees either side of straight back

TEMPLATES = {}


def pol(a, r, z=0.0):
    return Vector((r * cos(radians(a)), r * sin(radians(a)), z))


def bar(p, color, a, rin, rout, w, z0, z1):
    """A radial box at azimuth a from radius rin to rout, w wide."""
    c = pol(a, (rin + rout) / 2, (z0 + z1) / 2)
    p.box(color, tuple(c), (rout - rin, w, z1 - z0), rot=(0, 0, a))


def loft(p, color, rings):
    put(p, solid(rings), color)


def rect_at(c, u, v, w, d):
    """Four corners of a w x d rectangle about c, across the axes u and v."""
    return [c + u * (sx * w / 2) + v * (sy * d / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def horn(p, color, pts, widths):
    """A tapered square beam through pts."""
    rings = []
    for i, (q, w) in enumerate(zip(pts, widths)):
        q = Vector(q)
        d = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        u = d.orthogonal().normalized()
        side = Vector((-q.y, q.x, 0))
        if side.length > 1e-3:
            u = (side - d * side.dot(d)).normalized()
        rings.append(rect_at(q, u, d.cross(u), w, w))
    loft(p, color, rings)


def gem(p, color, c, rx, ry, rz):
    c = Vector(c)
    mid = [c + Vector((rx, 0, 0)), c + Vector((0, ry, 0)), c - Vector((rx, 0, 0)), c - Vector((0, ry, 0))]
    bm = bmesh.new()
    top, bot = bm.verts.new(c + Vector((0, 0, rz))), bm.verts.new(c - Vector((0, 0, rz)))
    vs = [bm.verts.new(q) for q in mid]
    for i in range(4):
        bm.faces.new((vs[i], vs[(i + 1) % 4], top))
        bm.faces.new((vs[(i + 1) % 4], vs[i], bot))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    put(p, bm, color)


def disc(p, color, r, z0, z1, n=12, phase=0.0, cx=0.0, cy=0.0):
    put(p, prism([(cx + x, cy + y) for x, y in ngon(r, n, phase)], z0, z1), color)


def hoop(p, color, r_in, r_out, z0, z1, n=12, phase=0.0, cx=0.0, cy=0.0):
    put(p, ring_solid([(r_in, z0), (r_out, z0), (r_out, z1), (r_in, z1)], n, cx, cy, 0.0, phase), color)


def done(p):
    obj, coll = p.finish()
    TEMPLATES[p.name] = obj
    return obj


# ===== Trophy case ===============================================================================================

def slot_radius(n):
    return 0.315


def niche_ring(name, n=STACK_N, R=STACK_R, H=RH, closed=False, signs=False):
    p = Prop(name)
    step = 360.0 / n
    ph = -90 + step / 2
    core = 0.11
    pn, pph = 24, -90                                    # round plates: the whole 0.30 m stands on the floor
    disc(p, SHELL, R, 0.0, 0.02, pn, pph)
    hoop(p, ACCENT, R - 0.03, R - 0.004, 0.02, 0.032, pn, pph)
    disc(p, INSIDE, R - 0.03, 0.02, 0.032, pn, pph)
    top = H - (0.014 if closed else 0.0)
    if closed:
        disc(p, SHELL, R, top, H, pn, pph)
        disc(p, ACCENT, R - 0.06, H - 0.002, H + 0.002, pn, pph)
    disc(p, INSIDE, core, 0.03, top + 0.001, n, ph)
    core_a = core * cos(pi / n)
    wall = ("office_grey", "rust", "tractor_green", "office_dark", "rust_dark", "metal_galv")
    for k in range(n):
        a = ph + k * step
        panel = wall[k % 6] if STYLE == "salvage" else INSIDE
        bar(p, panel, a, core * 0.9, R - 0.035, 0.016, 0.03, top + 0.001)
        rad, tan = pol(a, 1), pol(a + 90, 1)
        widths = {"royal": (0.050, 0.026, 0.016, 0.026, 0.050), "clean": (0.022,) * 5,
                  "grown": (0.056, 0.022, 0.040, 0.018, 0.046), "salvage": (0.030,) * 5}[STYLE]
        rings = []
        for z, w, r in zip((0.03, H * 0.26, H * 0.55, H * 0.82, top + 0.001), widths, (0.022, 0.024, 0.028, 0.024, 0.022)):
            rings.append(rect_at(rad * (R - r) + Vector((0, 0, z)), rad, tan, 0.030, w))
        post = ("metal_galv", "rust", "metal_galv", "office_dark", "rust_dark", "metal_galv")[k % 6] if STYLE == "salvage" else TRIM
        loft(p, post, rings)
        if STYLE == "salvage":
            bar(p, "paint_yellow" if k % 2 else "metal_dark", a, R - 0.05, R - 0.003, 0.07, 0.03, 0.075)
            bar(p, "black", a, R - 0.009, R + 0.001, 0.016, 0.044, 0.060)
        if STYLE == "grown":
            gem(p, "alien_green" if k % 2 else "glow_amber", rad * (R - 0.008) + Vector((0, 0, H * 0.55)), 0.016, 0.016, 0.030)
        if STYLE in ("royal", "grown"):                       # pointed arches
            for sgn in (-1, 1):
                base_ = rad * (R - 0.05)
                inw = pol(a + sgn * 90, 1)
                tri = [base_ + Vector((0, 0, top)), base_ + inw * 0.085 + Vector((0, 0, top)), base_ + Vector((0, 0, top - 0.11))]
                loft(p, TRIM, [tri, [q + rad * 0.014 for q in tri]])
        c = -90 + k * step
        num = f"{k + 1:02d}"
        sp = pol(c, slot_radius(n))
        hoop(p, GLOW, 0.075, 0.092, 0.030, 0.037, 10, c, sp.x, sp.y)
        disc(p, SHELL, 0.075, 0.030, 0.034, 10, c, sp.x, sp.y)
        p.slot(num, (sp.x, sp.y, 0.037), (0.30, 0.30, 0.36))
        bar(p, TRIM, c, core_a - 0.004, core_a + 0.042, 0.055, top - 0.05, top - 0.035)
        with p.part(f"Lamp_{num}", limit=0):
            gem(p, "glow_white", pol(c, core_a + 0.016, top - 0.082), 0.024, 0.024, 0.036)
        if signs:
            with p.part(f"Sign_{num}", limit=0):
                bar(p, "horn_cream", c, R - 0.022, R - 0.009, 0.14, 0.003, 0.029)
    return done(p)


def widen(obj, k):
    """Scale a finished piece and its parts in x and y."""
    for o in [obj] + list(obj.children_recursive):
        o.location.x *= k
        o.location.y *= k
        if o.type == "MESH":
            for v in o.data.vertices:
                v.co.x *= k
                v.co.y *= k
    return obj


def base(name="TC_Base", turntable=True):
    p = Prop(name)
    ph = -90 + 180 / 7
    disc(p, SHELL, 0.43, 0.0, 0.035, 14)
    props_lib.lathe(p, SHELL, [(0.035, 0.385), (0.10, 0.33), (0.21, 0.30), (0.30, 0.36), (0.34, 0.42)], n=14)
    hoop(p, GLOW, 0.295, 0.318, 0.19, 0.225, 14)
    disc(p, SHELL, 0.448, 0.335, 0.36, 7, ph)
    for k in range(7):
        a = ph + k * 360 / 7
        horn(p, TRIM, [pol(a, 0.42, 0.012), pol(a, 0.36, 0.09), pol(a, 0.32, 0.21), pol(a, 0.37, 0.30), pol(a, 0.425, 0.345)], [0.05, 0.035, 0.022, 0.035, 0.035])
    # counter: a gold frame on a boss, the blank field its own part
    p.box(SHELL, (0, -0.325, 0.135), (0.24, 0.09, 0.10))
    p.box(TRIM, (0, -0.372, 0.135), (0.26, 0.012, 0.12))
    with p.part("Counter", limit=0):
        p.box("screen", (0, -0.381, 0.135), (0.22, 0.008, 0.08))
    if turntable:
        with p.part("Turntable", pivot=(0, 0, 0.36), axis="z", limit=360):
            disc(p, SHELL, 0.43, 0.36, BASE_H, 21)
            hoop(p, ACCENT, 0.43, 0.445, 0.36, 0.374, 21)
    else:
        disc(p, TRIM, 0.11, 0.36, BASE_H, 12)         # the bearing the rings turn on
    return widen(done(p), STACK_R / 0.45)


def honor(name="TC_Honor", R=STACK_R, n=24, ph=None):
    p = Prop(name)
    ph = -90 + 180 / n if ph is None else ph
    disc(p, SHELL, R, 0.0, 0.028, n, ph)
    hoop(p, ACCENT, R - 0.03, R - 0.004, 0.028, 0.040, n, ph)
    props_lib.lathe(p, SHELL, [(0.028, 0.30), (0.052, 0.19)], n=14)
    with p.part("Lamp_Top", limit=0):
        hoop(p, "glow_white", 0.165, 0.200, 0.051, 0.062, 14)
    with p.part("Honor", pivot=(0, 0, 0.052), axis="z", limit=360):
        disc(p, TRIM, 0.155, 0.052, 0.068, 14)
        disc(p, INSIDE, 0.125, 0.066, 0.072, 14)
    for a in (90, 25, 155):
        horn(p, TRIM, [pol(a, R - 0.06, 0.035), pol(a, R - 0.02, 0.14), pol(a, R - 0.06, 0.27), pol(a, 0.29, 0.37), pol(a, 0.235, 0.39)], [0.06, 0.05, 0.036, 0.022, 0.008])
        with p.part(f"Lamp_Horn_{a}", limit=0):
            gem(p, "glow_violet", pol(a, R - 0.043, 0.19), 0.022, 0.022, 0.042)
    p.slot("Top", (0, 0, 0.072), (0.40, 0.40, 0.40), part="Honor")
    return done(p)


def neck(name, L):
    p = Prop(name)
    disc(p, SHELL, 0.30, 0.0, 0.03, 14)
    disc(p, SHELL, 0.30, L - 0.03, L, 14)
    hoop(p, TRIM, 0.29, 0.33, 0.0, 0.018, 14)
    hoop(p, TRIM, 0.29, 0.33, L - 0.018, L, 14)
    props_lib.lathe(p, INSIDE, [(0.02, 0.10), (L * 0.5, 0.045), (L - 0.02, 0.10)], n=8)
    hoop(p, GLOW, 0.042, 0.068, L * 0.5 - 0.02, L * 0.5 + 0.02, 8)
    for k in range(3):
        a0 = 90 + k * 120
        pts = [pol(a0 + 70 * t, 0.29 - 0.15 * sin(pi * t), 0.012 + (L - 0.024) * t) for t in (0, 0.2, 0.4, 0.6, 0.8, 1.0)]
        horn(p, TRIM, pts, [0.06, 0.038, 0.028, 0.028, 0.038, 0.06])
    return done(p)


def tall_center(name="TC_Plinth"):
    p = Prop(name)
    disc(p, SHELL, 0.40, 0.0, 0.05, 14)
    props_lib.lathe(p, SHELL, [(0.05, 0.34), (0.10, 0.24)], n=14)
    hoop(p, GLOW, 0.17, 0.20, 0.098, 0.108, 14)
    p.slot("01", (0, 0, 0.10), (0.55, 0.55, 1.0))
    for a in (90, 25, 155):
        horn(p, TRIM, [pol(a, 0.37, 0.04), pol(a, 0.43, 0.30), pol(a, 0.36, 0.66), pol(a, 0.34, 1.00), pol(a, 0.24, 1.18), pol(a, 0.03, 1.22)], [0.07, 0.055, 0.03, 0.035, 0.04, 0.035])
    disc(p, TRIM, 0.07, 1.19, 1.25, 8)
    with p.part("Lamp_01", limit=0):
        props_lib.lathe(p, "glow_white", [(1.14, 0.02), (1.175, 0.055), (1.195, 0.05)], n=8)
    return done(p)


def wall_case(name="TC_Wall"):
    p = Prop(name)
    num = 0
    for x, zo in zip((-0.32, 0.0, 0.32), (0.0, 0.07, 0.0)):
        hi = 0.41 + zo
        p.box(SHELL, (x, -0.010, -0.03 + zo), (0.322, 0.02, 0.88))
        for row in (1, 0):
            z0 = -0.47 + zo + row * 0.44
            num += 1
            p.box(INSIDE, (x, -0.022, z0 + 0.22), (0.295, 0.008, 0.40))
            p.box(SHELL, (x, -0.155, z0 + 0.010), (0.33, 0.29, 0.020))
            p.box(TRIM, (x, -0.292, z0 + 0.012), (0.336, 0.016, 0.028))
            for sg in (-1, 1):
                ex = x + sg * 0.150
                tri = [Vector((ex, -0.285, z0 + 0.42)), Vector((ex - sg * 0.07, -0.285, z0 + 0.42)), Vector((ex, -0.285, z0 + 0.32))]
                loft(p, TRIM, [tri, [q + Vector((0, 0.014, 0)) for q in tri]])
            hoop(p, GLOW, 0.075, 0.092, z0 + 0.018, z0 + 0.026, 10, 0, x, -0.155)
            p.slot(f"{num:02d}", (x, -0.155, z0 + 0.025), (0.30, 0.25, 0.36))
            p.box(TRIM, (x, -0.048, z0 + 0.400), (0.06, 0.06, 0.012))
            with p.part(f"Lamp_{num:02d}", limit=0):
                gem(p, "glow_white", (x, -0.045, z0 + 0.366), 0.022, 0.020, 0.032)
        p.box(SHELL, (x, -0.155, hi), (0.33, 0.31, 0.022))
        p.box(TRIM, (x, -0.304, hi), (0.336, 0.016, 0.028))
        peak = [Vector((x - 0.165, -0.302, hi + 0.008)), Vector((x + 0.165, -0.302, hi + 0.008)), Vector((x, -0.302, hi + 0.09))]
        loft(p, TRIM, [peak, [q + Vector((0, 0.03, 0)) for q in peak]])
    for x, lo, hi in ((-0.48, -0.48, 0.42), (-0.16, -0.48, 0.49), (0.16, -0.48, 0.49), (0.48, -0.48, 0.42)):
        p.box(SHELL, (x, -0.150, (lo + hi) / 2), (0.022, 0.30, hi - lo))
        horn(p, TRIM, [(x, -0.302, lo), (x, -0.308, (lo + hi) / 2), (x, -0.302, hi)], [0.030, 0.018, 0.030])
    return done(p)


def housing(name, rings):
    """The static back of the carousel, from the base plate to the honor cap, around `rings` rings."""
    p = Prop(name)
    top = rings * CAR_PITCH + 0.002
    ri, ro = CAR_R + 0.020, CAR_R + 0.029
    steps = 18
    angs = [90 - HOOD_HALF + 2 * HOOD_HALF * i / steps for i in range(steps + 1)]
    for a0, a1 in zip(angs, angs[1:]):
        def sec(a):
            return [pol(a, ri, -0.02), pol(a, ro, -0.02), pol(a, ro, top), pol(a, ri, top)]
        loft(p, SHELL, [sec(a0), sec(a1)])
        for z in [0.02] + [k * CAR_PITCH for k in range(1, rings)] + [top - 0.03]:
            def band(a):
                return [pol(a, ro - 0.002, z - 0.012), pol(a, 0.4995, z - 0.012), pol(a, 0.4995, z + 0.012), pol(a, ro - 0.002, z + 0.012)]
            loft(p, TRIM, [band(a0), band(a1)])
    for a in (90 - HOOD_HALF, 90 + HOOD_HALF):
        bar(p, TRIM, a, CAR_R + 0.004, 0.4995, 0.028, -0.02, top)      # a lip into the gap: no grazing look past the mouth
    for a in (45, 90, 135):
        horn(p, TRIM, [pol(a, ro + 0.001, 0.0), pol(a, ro + 0.001, top * 0.5), pol(a, ro + 0.001, top)], [0.008, 0.006, 0.008])
    return done(p)


# ===== Example trophies ==========================================================================================

def foot(p, metal):
    disc(p, SHELL, 0.07, 0.0, 0.022, 12)
    hoop(p, metal, 0.050, 0.068, 0.020, 0.032, 12)
    disc(p, SHELL, 0.052, 0.020, 0.030, 12)


def library_cow():
    """The library's faceted cow, legs dangling and tipped nose up, thinned: [(swatch, corners)], 0.17 long, centerd on the origin."""
    if COW:
        return COW
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ROOT / "site" / "models" / "GN_Cow_faceted_01.glb"))
    new = [o for o in bpy.data.objects if o not in before]
    rig = next(o for o in new if o.type == "ARMATURE")
    mesh = next(o for o in new if o.type == "MESH" and not o.name.startswith("Icosphere"))
    rig.animation_data_clear()
    for pb in rig.pose.bones:
        pb.location, pb.scale, pb.rotation_quaternion = (0, 0, 0), (1, 1, 1), (1, 0, 0, 0)
    for bone, deg in (("FrontUpper_L", -28), ("FrontUpper_R", -12), ("FrontLower_L", 55), ("FrontLower_R", 35), ("HindUpper_L", 22), ("HindUpper_R", 38),
                      ("HindLower_L", -30), ("HindLower_R", -45), ("Neck1", -10), ("Tail1", 20)):
        bpy.context.view_layer.update()
        pb = rig.pose.bones[bone]
        head = pb.matrix.translation.copy()
        pb.matrix = Matrix.Translation(head) @ Matrix.Rotation(radians(deg), 4, "X") @ Matrix.Translation(-head) @ pb.matrix
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.transform(mesh.matrix_world)
    uv = me.uv_layers.active.data
    swatch = []
    for f in me.polygons:
        u = sum((uv[i].uv for i in f.loop_indices), Vector((0, 0))) / f.loop_total
        swatch.append(common.PALETTE[common.swatch_of_uv(u.x, u.y)][0])
    orig = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [list(f.vertices) for f in me.polygons])
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    names = []
    for f in bm.faces:                                             # nearly flat neighbors of one color become one plane
        key = swatch[orig.find_nearest(f.calc_center_median())[2]]
        if key not in names:
            names.append(key)
        f.material_index = names.index(key)
    bmesh.ops.dissolve_limit(bm, angle_limit=COW_FLAT, verts=bm.verts, edges=bm.edges, delimit={"MATERIAL"})
    low = bpy.data.meshes.new("low")
    bm.to_mesh(low)
    bm.free()
    low.calc_loop_triangles()
    co = [v.co for v in low.vertices]
    lo = Vector([min(c[i] for c in co) for i in range(3)])
    hi = Vector([max(c[i] for c in co) for i in range(3)])
    k = 0.205 / (hi.y - lo.y)
    turn = Matrix.Rotation(radians(-14), 4, "Y") @ Matrix.Rotation(radians(90), 4, "Z") @ Matrix.Scale(k, 4) @ Matrix.Translation(-(lo + hi) / 2)
    for t in low.loop_triangles:
        pts = [co[i] for i in t.vertices]
        COW.append((names[low.polygons[t.polygon_index].material_index], [turn @ q for q in pts]))
    for o in new:
        bpy.data.objects.remove(o)
    return COW


def cow(name, metal="gold"):
    p = Prop(name)
    foot(p, metal)
    disc(p, "clear_green", 0.132, 0.030, 0.035, 20)                      # the pool of light on the foot
    with p.part("Beam", limit=0):                                          # the cone of light, falling from the ring
        rings = [[pol(i * 18, r, z) for i in range(20)] for r, z in ((0.130, 0.034), (0.066, 0.330))]
        loft_open = bmesh.new()
        rows = [[loft_open.verts.new(q) for q in ring] for ring in rings]
        for i in range(20):
            loft_open.faces.new((rows[0][i], rows[0][(i + 1) % 20], rows[1][(i + 1) % 20], rows[1][i]))
        put(p, loft_open, "clear_green")
    hoop(p, metal, 0.054, 0.076, 0.326, 0.344, 20)
    for color, pts in library_cow():
        bm = p._bm(color)
        bm.faces.new([bm.verts.new(q + Vector((0, 0, 0.175))) for q in pts])
    return done(p)


def hat(name, metal="gold"):
    p = Prop(name)
    foot(p, metal)
    # a dark dressmaker's stand: turned post, neck, a plain egg of a head
    props_lib.lathe(p, "rubber", [(0.030, 0.030), (0.045, 0.012), (0.075, 0.010), (0.085, 0.022), (0.098, 0.022), (0.110, 0.040), (0.135, 0.055), (0.170, 0.056), (0.200, 0.044), (0.218, 0.030), (0.228, 0.008)], n=10)
    import random
    rng = random.Random(7)
    bm = bmesh.new()
    spec = ((0.148, 0.086, 0.0), (0.170, 0.065, 0.0), (0.196, 0.056, 0.0), (0.222, 0.040, 0.002), (0.250, 0.032, 0.004), (0.275, 0.022, 0.012), (0.292, 0.013, 0.032), (0.288, 0.006, 0.058))
    n = 14
    rows = []
    for k, (z, r, shift) in enumerate(spec):
        row = []
        for i in range(n):
            fold = 1.16 if (i + k) % 2 else 0.90                       # sharp folds, staggered row by row
            a = i * 360 / n + rng.uniform(-7, 7)
            zz = z + rng.uniform(-0.009, 0.009) * (k < 6)
            row.append(bm.verts.new(pol(a, r * fold * rng.uniform(0.94, 1.06), zz) + Vector((shift, 0, 0))))
        rows.append(row)
    tone = []
    for k, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(n):
            q = (a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])
            for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                tone.append((bm.faces.new(tri), rng.choice(("metal_galv", "metal_galv", "office_grey", "paint_white", "office_dark"))))
    tip = bm.faces.new(rows[-1])
    tone.append((tip, "metal_galv"))
    bm.normal_update()
    for f, color in tone:
        dst = p._bm(color)
        dst.faces.new([dst.verts.new(v.co) for v in f.verts])
    bm.free()
    return done(p)


def corn(name, metal="gold"):
    p = Prop(name)
    foot(p, metal)
    props_lib.lathe(p, SHELL, [(0.03, 0.03), (0.07, 0.018)], n=8)
    # one faceted cob: eight columns and seven rows of flat kernels, parted by shallow grooves
    prof = [(0.062, 0.022), (0.095, 0.042), (0.15, 0.052), (0.21, 0.051), (0.265, 0.043), (0.31, 0.029), (0.34, 0.004)]

    def radius(z):
        for (z0, r0), (z1, r1) in zip(prof, prof[1:]):
            if z0 <= z <= z1:
                return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return 0.004
    levels = [(0.062, 0.9)]
    for row in range(7):
        z0 = 0.074 + row * 0.036
        levels += [(z0, 0.83), (z0 + 0.012, 1.0), (z0 + 0.027, 1.0)] if row % 2 == 0 else [(z0, 0.83), (z0 + 0.019, 1.02)]
    levels += [(0.325, 0.85), (0.34, 0.5)]
    rings = []
    for z, f in levels:
        r = radius(z) * f
        rings.append([pol(i * 22.5 - 90, r * (0.78 if i % 2 else 1.0), z) for i in range(16)])
    loft(p, metal, rings)
    for a0, tall, lean in ((5, 0.285, 14), (175, 0.245, -16), (95, 0.215, 8)):      # thin curved husk leaves, open to the front
        path = [(0.018, 0.055, 0.020), (0.052, 0.085, 0.052), (0.066, 0.130, 0.066), (0.068, 0.185, 0.056), (0.075, tall - 0.035, 0.030), (0.098, tall, 0.003)]
        outer, inner = [], []
        for j, (r, z, w) in enumerate(path):
            a = a0 + lean * j / 5
            u = pol(a + 90, 1)
            mid = pol(a, r, z)
            sec = [mid - u * (w / 2) - pol(a, 0.010), mid, mid + u * (w / 2) - pol(a, 0.010)]
            outer.append(sec + [q - pol(a, 0.004) for q in reversed(sec)])
        loft(p, metal, outer)
    return done(p)


# ===== Upright belt (paternoster) ================================================================================

BELT_R, BELT_Z0, BELT_Z1, BELT_N = 0.20, 0.29, 1.72, 6
BELT_L = 2 * (BELT_Z1 - BELT_Z0) + tau * BELT_R
BELT_P = BELT_L / BELT_N
SH_W, SH_D, SH_CLEAR = 0.78, 0.24, 0.40
WIN_LO, WIN_HI = 0.62, 1.52
CAB_Y = BELT_R + 0.165                                     # half the cabinet's depth


def belt_at(s):
    s %= BELT_L
    run = BELT_Z1 - BELT_Z0
    if s < run:
        return -BELT_R, BELT_Z0 + s
    s -= run
    if s < pi * BELT_R:
        f = s / BELT_R
        return -BELT_R * cos(f), BELT_Z1 + BELT_R * sin(f)
    s -= pi * BELT_R
    if s < run:
        return BELT_R, BELT_Z1 - s
    f = (s - run) / BELT_R
    return BELT_R * cos(f), BELT_Z0 - BELT_R * sin(f)


def belt_cabinet(name="TC_Belt", cut=False):
    p = Prop(name)
    H = 2.37
    for sx in (-1, 1):
        if not (cut and sx < 0):
            p.box(SHELL, (sx * 0.450, 0, H / 2), (0.02, 2 * CAB_Y, H))
    p.box(SHELL, (0, CAB_Y - 0.008, H / 2), (0.90, 0.016, H))
    p.box(SHELL, (0, 0, 0.02), (0.90, 2 * CAB_Y, 0.04))
    p.box(SHELL, (0, 0, H - 0.012), (0.90, 2 * CAB_Y, 0.024))
    p.box(SHELL, (0, -CAB_Y + 0.012, WIN_LO / 2), (0.90, 0.024, WIN_LO))
    p.box(SHELL, (0, -CAB_Y + 0.012, (WIN_HI + H) / 2), (0.90, 0.024, H - WIN_HI))
    for sx in (-1, 1):
        p.box(SHELL, (sx * 0.425, -CAB_Y + 0.012, (WIN_LO + WIN_HI) / 2), (0.05, 0.024, WIN_HI - WIN_LO))
        horn(p, TRIM, [(sx * 0.405, -CAB_Y - 0.005, WIN_LO - 0.02), (sx * 0.425, -CAB_Y - 0.01, (WIN_LO + WIN_HI) / 2), (sx * 0.405, -CAB_Y - 0.005, WIN_HI + 0.02)], [0.04, 0.022, 0.04])
    p.box(TRIM, (0, -CAB_Y - 0.005, WIN_LO - 0.012), (0.85, 0.03, 0.034))
    p.box(TRIM, (0, -CAB_Y - 0.005, WIN_HI + 0.012), (0.85, 0.03, 0.034))
    peak = [Vector((-0.45, -CAB_Y, H - 0.30)), Vector((0.45, -CAB_Y, H - 0.30)), Vector((0, -CAB_Y, H - 0.05))]
    loft(p, TRIM, [peak, [q + Vector((0, -0.016, 0)) for q in peak]])
    gem(p, "glow_violet", (0, -CAB_Y - 0.022, H - 0.21), 0.05, 0.016, 0.07)
    lo, hi = BELT_Z0 + 0.31, BELT_Z1 + 0.07            # the loaded shelves cross under and over it
    p.box(INSIDE, (0, 0.0, (lo + hi) / 2), (0.884, 0.012, hi - lo))
    loop = [belt_at(BELT_L * k / 40) for k in range(41)]
    for sx in (-1, 1):
        if not (cut and sx < 0):
            for (ya, za), (yb, zb) in zip(loop, loop[1:]):
                rod(p, "metal_dark", (sx * 0.439, ya, za + 0.045), (sx * 0.439, yb, zb + 0.045), 0.004, 0.022)
    with p.part("Lamp_Belt", limit=0):
        p.box("glow_white", (0, -CAB_Y + 0.030, WIN_HI + 0.02), (0.6, 0.02, 0.02))
    return done(p)


def belt_shelf(name):
    p = Prop(name)
    p.box(SHELL, (0, 0, -0.006), (SH_W, SH_D, 0.012))
    p.box(INSIDE, (0, 0, 0.002), (SH_W - 0.04, SH_D - 0.03, 0.006))
    p.box(TRIM, (0, -SH_D / 2 + 0.008, 0.006), (SH_W, 0.016, 0.014))
    p.box(TRIM, (0, SH_D / 2 - 0.008, 0.006), (SH_W, 0.016, 0.014))
    for sx in (-1, 1):
        p.box(TRIM, (sx * 0.400, 0, 0.035), (0.016, 0.07, 0.07))
        p.cyl("metal_dark", (sx * 0.4165, 0, 0.045), 0.018, 0.033, n=6, axis="x")
    for x in (-0.25, 0.0, 0.25):
        hoop(p, GLOW, 0.05, 0.064, 0.003, 0.009, 8, 0, x, 0)
    return done(p)


# ===== Consoles ==================================================================================================

class Plane:
    def __init__(self, a, b):
        """A surface from (y, z) a to b, running along X."""
        self.o = Vector((0, a[0], a[1]))
        self.tilt = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        self.t = radians(self.tilt)

    def at(self, u, v, h=0.0):
        c, s = cos(self.t), sin(self.t)
        return self.o + Vector((u, v * c - h * s, v * s + h * c))

    def box(self, p, color, u, v, h, size):
        p.box(color, tuple(self.at(u, v, h)), size, rot=(self.tilt, 0, 0))


DECK = Plane((-0.40, 0.860), (0.05, 0.935))
FACE = Plane((0.05, 0.935), (0.375, 1.080))
SCREENS = {"Screen_Heading": (0.0, 0.52), "Screen_Ship": (-0.53, 0.40), "Screen_Scan": (0.53, 0.40)}
DECK_V = 0.19


def screens(p, frame, salvage=False):
    for name, (u, w) in SCREENS.items():
        v, d, dy = 0.18, 0.27, 0.0
        if salvage:
            w, v, d, u = {"Screen_Heading": (0.46, 0.18, 0.28, 0.02), "Screen_Ship": (0.30, 0.16, 0.23, -0.55), "Screen_Scan": (0.42, 0.19, 0.24, 0.52)}[name]
        FACE.box(p, frame, u, v, 0.000, (w + 0.04, d + 0.04, 0.012))
        with p.part(name, limit=0):
            FACE.box(p, "screen", u, v, 0.008, (w, d, 0.008))
            if name == "Screen_Heading":
                hoop_pts = [FACE.at(u + 0.085 * cos(tau * k / 12), v + 0.085 * sin(tau * k / 12), 0.013) for k in range(13)]
                for a, b in zip(hoop_pts, hoop_pts[1:]):
                    rod(p, GLOW, tuple(a), tuple(b), 0.012, 0.004)
                rod(p, "glow_amber", tuple(FACE.at(u, v, 0.014)), tuple(FACE.at(u + 0.055, v + 0.055, 0.014)), 0.016, 0.004)
                for s in (-1, 1):
                    FACE.box(p, GLOW, u + s * 0.17, v, 0.013, (0.09, 0.012, 0.004))
            elif name == "Screen_Ship":                 # height bar and three gear legs
                for k in range(4):
                    FACE.box(p, "glow_green", u - 0.09, v - 0.075 + 0.045 * k, 0.013, (0.05, 0.028, 0.004))
                FACE.box(p, GLOW, u + 0.06, v + 0.03, 0.013, (0.09, 0.03, 0.004))
                for dx in (-0.04, 0.0, 0.04):
                    FACE.box(p, GLOW, u + 0.06 + dx, v - 0.02, 0.013, (0.012, 0.055, 0.004))
            else:                                       # scanner sweep
                for r in (0.04, 0.085):
                    for k in range(10):
                        a = pi * k / 9
                        FACE.box(p, "glow_green", u + r * cos(a), v - 0.06 + r * sin(a), 0.013, (0.018, 0.018, 0.004))
                for du, dv in ((0.11, 0.05), (-0.1, -0.02)):
                    FACE.box(p, "glow_red", u + du, v + dv, 0.013, (0.024, 0.024, 0.004))


def controls(p, style):
    knob = {"clean": TRIM, "grown": "horn_cream", "salvage": "metal_galv"}[style]
    well = {"clean": SHELL, "grown": "shadow", "salvage": "black"}[style]
    D = DECK
    t = D.tilt

    def seat(u, w, d):
        D.box(p, well, u, DECK_V, 0.004, (w, d, 0.012))

    # landing gear: a rocker behind a three-leg mark
    seat(-0.64, 0.14, 0.20)
    for dx in (-0.03, 0.0, 0.03):
        D.box(p, GLOW, -0.64 + dx, 0.055, 0.004, (0.012, 0.045, 0.006))
    with p.part("Control_Gear", pivot=tuple(D.at(-0.64, DECK_V, 0.0)), axis="x", limit=40):
        rod(p, "metal_dark", tuple(D.at(-0.64, DECK_V, 0.005)), tuple(D.at(-0.64, DECK_V + 0.03, 0.085)), 0.028)
        D.box(p, "hi_vis", -0.64, DECK_V + 0.035, 0.095, (0.09, 0.045, 0.035))
    # height: a long throttle
    seat(-0.40, 0.11, 0.28)
    with p.part("Control_Height", pivot=tuple(D.at(-0.40, DECK_V, 0.0)), axis="x", limit=50):
        for s in (-1, 1):
            rod(p, "metal_dark", tuple(D.at(-0.40 + s * 0.028, DECK_V, 0.004)), tuple(D.at(-0.40 + s * 0.028, DECK_V - 0.02, 0.13)), 0.014)
        rod(p, knob, tuple(D.at(-0.458, DECK_V - 0.02, 0.135)), tuple(D.at(-0.342, DECK_V - 0.02, 0.135)), 0.04)
    # heading: a palm orb in a ring
    c = D.at(0.0, DECK_V, 0.008)
    hoop(p, knob, 0.105, 0.135, c.z - 0.028, c.z + 0.022, 12, 0, c.x, c.y)
    with p.part("Control_Heading", pivot=tuple(c), kind="spin", axis="z", limit=360):
        props_lib.ball(p, "glow_violet" if style == "grown" else GLOW, (c.x, c.y, c.z + 0.012), 0.088, n=10, squash=0.85, rings=4)
    for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        D.box(p, knob, dx * 0.175, DECK_V + dy * 0.155, 0.004, (0.03, 0.03, 0.008))
    # scanner: a turning dial
    s = D.at(0.30, DECK_V, 0.0)
    hoop(p, well, 0.062, 0.082, s.z - 0.014, s.z + 0.012, 10, 0, s.x, s.y)
    with p.part("Control_Scanner", pivot=tuple(s), kind="spin", axis="z", limit=360):
        p.cyl(knob, tuple(D.at(0.30, DECK_V, 0.030)), 0.058, 0.05, n=10, rot=(t, 0, 0))
        D.box(p, "glow_green", 0.30, DECK_V + 0.022, 0.058, (0.016, 0.062, 0.012))
    # beam: a button under a guard
    seat(0.48, 0.13, 0.15)
    with p.part("Control_Beam", pivot=tuple(D.at(0.48, DECK_V, 0.0)), kind="slide", axis="z", limit=0.01):
        p.cyl("glow_green", tuple(D.at(0.48, DECK_V, 0.028)), 0.040, 0.04, n=10, rot=(t, 0, 0))
    for sx in (-1, 1):
        a, m, b = D.at(0.48 + sx * 0.056, DECK_V - 0.07, 0.006), D.at(0.48 + sx * 0.056, DECK_V, 0.085), D.at(0.48 + sx * 0.056, DECK_V + 0.07, 0.006)
        rod(p, "hi_vis", tuple(a), tuple(m), 0.016)
        rod(p, "hi_vis", tuple(m), tuple(b), 0.016)
    # power: the big red lever
    seat(0.66, 0.11, 0.26)
    with p.part("Control_Power", pivot=tuple(D.at(0.66, DECK_V, 0.0)), axis="x", limit=70):
        rod(p, "metal_galv", tuple(D.at(0.66, DECK_V, 0.004)), tuple(D.at(0.66, DECK_V + 0.075, 0.125)), 0.028)
        props_lib.ball(p, "glow_red", tuple(D.at(0.66, DECK_V + 0.08, 0.135)), 0.038, n=8, rings=3)


PROFILE = [(-0.40, 0.860), (0.05, 0.935), (0.375, 1.080), (0.400, 1.040), (0.300, 0.840), (-0.02, 0.760), (-0.34, 0.780), (-0.40, 0.820)]
USE = (0.0, -0.62, 0.0)


def body_loft(p, color, stations, profile=None):
    profile = profile or PROFILE
    cy = sum(y for y, z in profile) / len(profile)
    cz = sum(z for y, z in profile) / len(profile)
    loft(p, color, [[(x, cy + (y - cy) * k, cz + (z - cz) * k) for y, z in profile] for x, k in stations])


def console_clean(name="CS_Clean"):
    p = Prop(name)
    body_loft(p, "alien_grey", [(-0.80, 0.72), (-0.77, 0.95), (-0.72, 1.0), (0.72, 1.0), (0.77, 0.95), (0.80, 0.72)])
    DECK.box(p, SHELL, 0.0, 0.205, -0.004, (1.50, 0.39, 0.012))
    for sx in (-1, 1):
        rings = []
        for z, x, y, w, d in ((0.0, 0.56, 0.02, 0.34, 0.66), (0.05, 0.55, 0.03, 0.24, 0.52), (0.30, 0.50, 0.08, 0.13, 0.26), (0.55, 0.50, 0.07, 0.14, 0.28), (0.79, 0.58, 0.05, 0.26, 0.52)):
            rings.append([(sx * x + w / 2 * cos(tau * k / 10), y + d / 2 * sin(tau * k / 10), z) for k in range(10)])
        loft(p, "alien_grey", rings)
        hoop(p, TRIM, 0.05, 0.078, 0.34, 0.37, 10, 0, sx * 0.50, 0.08)
    p.box("alien_grey", (0, 0.20, 0.79), (1.0, 0.08, 0.09))
    rod(p, TRIM, (-0.73, -0.391, 0.842), (0.73, -0.391, 0.842), 0.018)
    with p.part("Lamp_Strip", limit=0):
        rod(p, GLOW, (-0.62, -0.352, 0.786), (0.62, -0.352, 0.786), 0.016)
    screens(p, SHELL)
    controls(p, "clean")
    p.slot("Use", USE, (0.6, 0.45, 2.1))
    return done(p)


GROWN_PROFILE = [(-0.40, 0.860), (0.05, 0.935), (0.375, 1.080), (0.400, 1.040), (0.300, 0.850), (-0.02, 0.750), (-0.397, 0.755)]


def resin_cell(p, x, z, r, color):
    """A hexagonal cell let into the front: a bone rim standing 5 mm out, the glowing resin 3 mm back inside it."""
    def hexa(rr, y):
        return [Vector((x + rr * cos(tau * k / 6), y, z + rr * sin(tau * k / 6))) for k in range(6)]
    out, inn = hexa(r, -0.403), hexa(r * 0.72, -0.403)
    for k in range(6):
        quad = [out[k], out[(k + 1) % 6], inn[(k + 1) % 6], inn[k]]
        loft(p, "horn_cream", [quad, [q + Vector((0, 0.03, 0)) for q in quad]])
    with p.part("Lamp_Strip", limit=0):
        loft(p, color, [hexa(r * 0.74, -0.400), hexa(r * 0.74, -0.390)])


def console_grown(name="CS_Grown"):
    p = Prop(name)
    body_loft(p, "alien_violet", [(-0.73, 0.90), (-0.62, 0.99), (0.62, 0.99), (0.73, 0.90)], GROWN_PROFILE)
    DECK.box(p, "shadow", 0.0, 0.205, -0.006, (1.40, 0.38, 0.014))
    for sx in (-1, 1):
        for front in (-1, 1):
            y = front * 0.30
            knee = (sx * 0.56, front * 0.13, 0.56)
            horn(p, "horn_cream", [(sx * 0.70, y, 0.045), (sx * 0.64, y * 0.82, 0.13), (sx * 0.52, front * 0.15, 0.34), knee], [0.12, 0.085, 0.07, 0.095])
            disc(p, "horn_cream", 0.085, 0.0, 0.05, 8, 0, sx * 0.70, y)
            if front < 0:                                   # front legs branch into the ribs under the deck and round the ends
                for pts, w in (([knee, (sx * 0.70, -0.24, 0.68), (sx * 0.765, -0.345, 0.775), (sx * 0.735, -0.385, 0.865)], (0.085, 0.065, 0.048, 0.022)),
                               ([knee, (sx * 0.44, -0.24, 0.69), (sx * 0.36, -0.33, 0.752), (sx * 0.33, -0.372, 0.772)], (0.075, 0.055, 0.040, 0.024)),
                               ([knee, (sx * 0.34, -0.06, 0.66), (sx * 0.12, -0.16, 0.730), (sx * 0.05, -0.30, 0.760)], (0.065, 0.048, 0.040, 0.026))):
                    horn(p, "horn_cream", pts, w)
            else:
                for pts, w in (([knee, (sx * 0.70, 0.24, 0.70), (sx * 0.765, 0.350, 0.87), (sx * 0.730, 0.375, 1.055)], (0.085, 0.065, 0.045, 0.020)),
                               ([knee, (sx * 0.38, 0.22, 0.70), (sx * 0.22, 0.28, 0.84)], (0.075, 0.055, 0.035))):
                    horn(p, "horn_cream", pts, w)
    for x, z, r, c in ((-0.56, 0.808, 0.034, "glow_amber"), (-0.475, 0.806, 0.046, "alien_green"), (-0.20, 0.806, 0.046, "alien_green"), (-0.115, 0.800, 0.034, "glow_amber"),
                       (0.0, 0.808, 0.030, "alien_green"), (0.14, 0.806, 0.046, "glow_amber"), (0.225, 0.814, 0.032, "alien_green"), (0.50, 0.806, 0.046, "alien_green"), (0.585, 0.800, 0.032, "glow_amber")):
        resin_cell(p, x, z, r, c)
    screens(p, "shadow")
    controls(p, "grown")
    p.slot("Use", USE, (0.6, 0.45, 2.1))
    return done(p)


def console_salvage(name="CS_Salvage"):
    p = Prop(name)
    body_loft(p, "metal_dark", [(-0.76, 0.93), (0.76, 0.93)])
    for x0, x1, col, lift in ((-0.80, -0.51, "rust", 0.004), (-0.52, -0.21, "office_grey", -0.002), (-0.22, 0.20, "metal_galv", 0.002), (0.19, 0.585, "tractor_green", -0.001), (0.575, 0.80, "office_dark", 0.006)):
        DECK.box(p, col, (x0 + x1) / 2, 0.215, lift - 0.006, (x1 - x0, 0.43, 0.016))
        for u in (x0 + 0.03, x1 - 0.03):
            for v in (0.03, 0.39):
                DECK.box(p, "black", u, v, lift + 0.003, (0.016, 0.016, 0.008))
    for x0, x1, z0, col in ((-0.74, -0.30, 0.775, "paint_yellow"), (-0.29, 0.16, 0.768, "office_grey"), (0.20, 0.72, 0.782, "rust_dark")):
        p.box(col, ((x0 + x1) / 2, -0.392, z0 + 0.035), (x1 - x0, 0.03, 0.09))
    for k in range(5):
        p.box("black", (-0.68 + k * 0.085, -0.409, 0.81), (0.03, 0.006, 0.075), rot=(0, 30, 0))
    with p.part("Lamp_Strip", limit=0):
        for k, col in enumerate(("glow_amber", "glow_red", "glow_green", "glow_amber")):
            p.box(col, (0.30 + k * 0.07, -0.412, 0.818), (0.035, 0.014, 0.035 if k != 1 else 0.022))
    for x in (-0.66, -0.56):
        rod(p, "metal_galv", (x, -0.28, 0.045), (x + 0.06, -0.05, 0.80), 0.055)
        rod(p, "metal_galv", (x, 0.30, 0.045), (x + 0.06, 0.05, 0.80), 0.055)
    p.box("metal_dark", (-0.575, 0.01, 0.30), (0.17, 0.40, 0.035))
    for y in (-0.28, 0.30):
        p.box("black", (-0.61, y, 0.028), (0.25, 0.15, 0.056))
    p.box("tractor_green", (0.52, 0.04, 0.28), (0.40, 0.46, 0.44))
    for y in (-0.16, 0.24):
        p.box("black", (0.52, y, 0.032), (0.46, 0.12, 0.064))
    p.box("office_dark", (0.52, -0.195, 0.27), (0.32, 0.016, 0.34))
    for z in (0.20, 0.27, 0.34):
        p.box("black", (0.52, -0.206, z), (0.22, 0.010, 0.025))
    p.box("metal_dark", (0.52, 0.05, 0.64), (0.14, 0.14, 0.30))
    for col, pts, w in (("black", [(-0.56, 0.20, 0.80), (-0.45, 0.26, 0.50), (-0.10, 0.28, 0.34), (0.20, 0.26, 0.40), (0.40, 0.20, 0.42)], 0.028),
                        ("barn_red", [(-0.30, 0.22, 0.82), (-0.12, 0.30, 0.58), (0.15, 0.30, 0.62), (0.40, 0.22, 0.48)], 0.018),
                        ("paint_yellow", [(0.10, 0.20, 0.80), (0.22, 0.24, 0.55), (0.36, 0.16, 0.45)], 0.018)):
        chain(p, col, pts, w)
    # mismatched switches along the back of the deck
    for k, (u, col, h) in enumerate(((-0.27, "glow_red", 0.035), (-0.215, "paint_white", 0.055), (-0.165, "black", 0.02), (0.165, "brass" if False else "gold", 0.04), (0.215, "glow_green", 0.018), (0.262, "cloth_red", 0.05))):
        DECK.box(p, "black", u, 0.355, 0.004, (0.036, 0.05, 0.016))
        DECK.box(p, col, u, 0.355 + (0.01 if k % 2 else -0.01), 0.012 + h / 2, (0.018, 0.018, h))
    screens(p, "rust_dark", salvage=True)
    FACE.box(p, "paint_yellow", -0.335, 0.30, 0.004, (0.09, 0.05, 0.012))
    controls(p, "salvage")
    p.slot("Use", USE, (0.6, 0.45, 2.1))
    return done(p)


# ===== Scene =====================================================================================================

STAGE = None
LIB = {}
COW = []
COW_FLAT = radians(22)


def library(mid):
    """The model as one static mesh (rigs baked at rest), feet at z 0, centerd; kept off the stage and unrendered."""
    if mid not in LIB:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(ROOT / "site" / "models" / f"{mid}.glb"))
        new = [o for o in bpy.data.objects if o not in before]
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        parts = []
        for o in new:
            if o.type != "MESH" or o.name.startswith("Icosphere"):
                continue
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
            me.transform(o.matrix_world)
            parts.append(me)
        for o in new:
            bpy.data.objects.remove(o)
        co = [v.co for me in parts for v in me.vertices]
        lo = Vector([min(c[i] for c in co) for i in range(3)])
        hi = Vector([max(c[i] for c in co) for i in range(3)])
        for me in parts:
            me.transform(Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))
        LIB[mid] = parts
        print("LIB", mid, "size", [round(v, 3) for v in hi - lo])
    return LIB[mid]


def copy_tree(src, parent=None):
    o = src.copy()
    bpy.context.scene.collection.objects.link(o)
    o.hide_render = src.name.startswith("Icosphere")
    if parent is not None:
        o.parent = parent
        o.matrix_parent_inverse = src.matrix_parent_inverse.copy()
    for ch in src.children:
        copy_tree(ch, o)
    return o


def clear_stage():
    for o in list(STAGE.objects):
        bpy.data.objects.remove(o)


def to_stage(o):
    for x in [o] + list(o.children_recursive):
        for c in list(x.users_collection):
            c.objects.unlink(x)
        STAGE.objects.link(x)


def place(tname, loc=(0, 0, 0), rz=0.0, turn=None):
    """A copy of a built piece on the stage; turn = {role prefix: degrees} turns its moving parts."""
    o = copy_tree(TEMPLATES[tname])
    o.location = loc
    o.rotation_euler = (0, 0, radians(rz))
    for ch in o.children:
        for role, deg in (turn or {}).items():
            if ch.name.startswith(role):
                ch.rotation_euler = (0, 0, radians(deg))
    to_stage(o)
    return o


def put_lib(mid, loc, rz=0.0):
    root = bpy.data.objects.new("inst_" + mid, None)
    STAGE.objects.link(root)
    for me in library(mid):
        o = bpy.data.objects.new("lib", me)
        STAGE.objects.link(o)
        o.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, radians(rz))
    return root


def figures(x=0.95, y=0.05):
    for mid, sx in (("GP_Grey_01", -1), ("GP_Farmer_01", 1)):
        put_lib(mid, (sx * x, y, 0))


SIX = ["SH_Translator_01", "SL_Skull_01", "GD_Radio_CB_01", "SH_SpecimenJar_01", "SH_Scanner_01", "SL_Trophy_05"]
CAR_SIX = SIX


def niche_xy(n, R, k, turn=0.0):
    rs = slot_radius(n)
    a = -90 + k * 360 / n + turn
    return pol(a, rs), a + 90


def fill_ring(z, n, R, turn=0.0, start=0, items=SIX):
    for k in range(n):
        s, rz = niche_xy(n, R, k, turn)
        put_lib(items[(start + k) % len(items)], (s.x, s.y, z + 0.037), rz)


def case(rings, filled=True, turn=0.0, top="TR_Cow_gold", style="royal"):
    """The stacking case. The honor place stays at one height: a neck fills in for the rings not there yet."""
    end = "" if style == "royal" else "_" + style
    place("TC_Base" + end, turn={"Turntable": turn})
    for k in range(rings):
        z = BASE_H + k * RH
        place("TC_Ring" + end, (0, 0, z), turn)
        if filled:
            fill_ring(z, STACK_N, STACK_R, turn, start=2 * k)
    if rings < 3:
        place(f"TC_Neck{3 - rings}" + end, (0, 0, BASE_H + rings * RH), turn)
    zt = BASE_H + 3 * RH
    place("TC_Honor" + end, (0, 0, zt), 0)
    if top:
        place(top, (0, 0, zt + 0.072), 0)


def carousel(turn=0.0, filled=True, rings=3, cap=True, ceiling=True):
    place("TC_CarBase")
    for k in range(rings):
        z = BASE_H + k * CAR_PITCH + 0.003
        d = turn if k % 2 == 0 else -turn
        o = place("TC_CarRing" if ceiling else "TC_CarRingOpen", (0, 0, z), d)
        if filled:
            fill_ring(z, CAR_N, CAR_R, d, start=2 * k, items=CAR_SIX)
    place(f"TC_Housing{rings}", (0, 0, BASE_H))
    zt = BASE_H + rings * CAR_PITCH + 0.003
    if cap:
        place("TC_CarCap", (0, 0, zt))
        if filled:
            place("TR_Cow_gold", (0, 0, zt + 0.072))


def belt(phase=0.0, filled=True, cut=False):
    place("TC_BeltCut" if cut else "TC_Belt")
    items = ["SL_Skull_01", "SH_SpecimenJar_01", "GD_Radio_CB_01", "SH_PowerCell_01", "SH_Translator_01", "SL_Trophy_05"]
    for i in range(BELT_N):
        y, z = belt_at(i * BELT_P + phase)
        place("TC_Shelf", (0, y, z))
        if filled:
            for j, x in enumerate((-0.25, 0.0, 0.25)):
                put_lib(items[(i + j * 2) % 6], (x, y, z + 0.006), 0)


# ===== Build =====================================================================================================

def build_all():
    scene = bpy.context.scene
    scene.collection.children.link(STAGE)
    for style in ("clean", "grown", "salvage", "royal"):
        use_style(style)
        end = "" if style == "royal" else "_" + style
        niche_ring("TC_Ring" + end)
        base("TC_Base" + end, True)
        widen(neck("TC_Neck1" + end, RH), 1.1)
        widen(neck("TC_Neck2" + end, 2 * RH), 1.1)
        honor("TC_Honor" + end)
    base("TC_CarBase", False)
    widen(tall_center(), STACK_R / 0.45)
    wall_case()
    niche_ring("TC_CarRing", CAR_N, CAR_R, CAR_PITCH - 0.006, closed=True, signs=True)
    niche_ring("TC_CarRingOpen", CAR_N, CAR_R, CAR_PITCH - 0.006, closed=False, signs=True)
    for k in (1, 2, 3):
        housing(f"TC_Housing{k}", k)
    honor("TC_CarCap", R=0.4995, n=36, ph=0)
    for metal in ("gold",):
        cow("TR_Cow_" + metal, metal)
        hat("TR_Hat_" + metal, metal)
        corn("TR_Corn_" + metal, metal)
    for rank, metal in (("bronze", "copper"), ("silver", "metal_galv"), ("alien", "glow_white")):
        cow("TR_Cow_" + rank, metal)
        hat("TR_Hat_" + rank, metal)
        corn("TR_Corn_" + rank, metal)
    belt_cabinet("TC_Belt")
    belt_cabinet("TC_BeltCut", cut=True)
    belt_shelf("TC_Shelf")
    console_clean()
    console_grown()
    console_salvage()
    bpy.context.view_layer.update()
    # templates are never drawn
    for root in TEMPLATES.values():
        for o in [root] + list(root.children_recursive):
            o.hide_render = True
    for name, root in TEMPLATES.items():
        tris, lo, hi = 0, Vector((1e9,) * 3), Vector((-1e9,) * 3)
        for o in [root] + list(root.children_recursive):
            if o.type != "MESH":
                continue
            o.data.calc_loop_triangles()
            tris += len(o.data.loop_triangles)
            for v in o.data.vertices:
                w = o.matrix_world @ v.co
                lo = Vector(map(min, lo, w))
                hi = Vector(map(max, hi, w))
        d = hi - lo
        print(f"PIECE {name}: {tris} tris  {d.x:.3f} x {d.y:.3f} x {d.z:.3f}  z {lo.z:.3f}..{hi.z:.3f}")


# ===== Checks ====================================================================================================

def world_tris(objs):
    vs, fs = [], []
    for o in objs:
        if o.type != "MESH" or o.hide_render:
            continue
        o.data.calc_loop_triangles()
        n = len(vs)
        vs += [o.matrix_world @ v.co for v in o.data.vertices]
        fs += [[n + i for i in t.vertices] for t in o.data.loop_triangles]
    return vs, fs


def tree_of(objs):
    bpy.context.view_layer.update()
    return BVHTree.FromPolygons(*world_tris(objs))


def family(o):
    return [o] + list(o.children_recursive)


EYES = [(h, az, d) for h in (1.2, 1.4, 1.6, 1.75, 1.9) for az in range(-90, 91, 6) for d in (0.75, 1.3, 2.5)]


def seen(tree, points):
    count = 0
    for h, az, d in EYES:
        eye = pol(-90 + az, d, h)
        for q in points:
            v = q - eye
            hit = tree.ray_cast(eye, v.normalized(), v.length - 0.003)
            if hit[0] is None:
                count += 1
    return count


def check_fit():
    for label, n, R, items, H in (("stack", STACK_N, STACK_R, SIX, RH), ("carousel", CAR_N, CAR_R, CAR_SIX, CAR_PITCH - 0.006)):
        clear_stage()
        ring = place("TC_Ring" if label == "stack" else "TC_CarRing")
        body = tree_of([ring])
        for k, mid in enumerate(items):
            s, rz = niche_xy(n, R, k)
            o = put_lib(mid, (s.x, s.y, 0.0375), rz)
            bpy.context.view_layer.update()
            over = tree_of(family(o)).overlap(body)
            top = max((v.z for v in world_tris(family(o))[0]), default=0)
            print(f"FIT {label} {mid}: {len(over)} touching faces, top {top:.3f} of {H:.3f}")


def check_carousel():
    worst, hidden_min, vis = 0, 99, 0
    step = 360 / CAR_N
    for turn in range(0, 60, 3):
        clear_stage()
        carousel(turn, filled=False)
        bpy.context.view_layer.update()
        rings = [o for o in STAGE.objects if o.parent is None and o.name.startswith("TC_CarRing")]
        static = [o for o in STAGE.objects if o.type == "MESH" and o.name.startswith("TC_Housing")]
        cap = [o for o in STAGE.objects if o.parent is None and o.name.startswith("TC_CarCap")]
        st = tree_of(static + [x for c in cap for x in family(c)])
        trees = [tree_of(family(r)) for r in rings]
        worst += sum(len(t.overlap(st)) for t in trees)
        worst += sum(len(a.overlap(b)) for a, b in zip(trees, trees[1:]))
        everything = tree_of(list(STAGE.objects))
        for i, r in enumerate(rings):
            d = degrees_of(r)
            hidden = []
            for k in range(CAR_N):
                c = (-90 + k * step + d - 90) % 360
                c = c - 360 if c > 180 else c
                if abs(c) + step / 2 <= HOOD_HALF + 0.01:
                    hidden.append(k)
            hidden_min = min(hidden_min, len(hidden))
            if turn % 6 == 0:
                z = r.location.z
                pts = [pol(-90 + k * step + d + da, rr, z + hz) for k in hidden for da in (-20, 0, 20) for rr in (0.16, 0.30, 0.44) for hz in (0.06, 0.22, 0.40)]
                vis += seen(everything, pts)
    air = 0.020
    print(f"CAROUSEL touching faces over a 60 deg turn: {worst}; fewest fully hidden niches: {hidden_min}; rays that see into a hidden niche: {vis}; air ring-to-housing {air:.3f}")


def degrees_of(o):
    return math.degrees(o.rotation_euler.z)


def check_belt():
    # shelf against shelf with a full load, all phases
    bad = 0
    closest = 9.0
    for k in range(200):
        ph = BELT_P * k / 200
        pos = [belt_at(i * BELT_P + ph) for i in range(BELT_N)]
        for i in range(BELT_N):
            for j in range(i + 1, BELT_N):
                gy = abs(pos[i][0] - pos[j][0]) - SH_D
                lo, hi = sorted((pos[i][1], pos[j][1]))
                gz = (hi - 0.012) - (lo + 0.02 + SH_CLEAR)
                g = max(gy, gz)
                closest = min(closest, g)
                bad += g < 0
    worst, vis, hid_min = 0, 0, 9
    for k in range(20):
        clear_stage()
        ph = BELT_P * k / 20
        belt(ph, filled=False)
        bpy.context.view_layer.update()
        cab = [o for o in STAGE.objects if o.name.startswith("TC_Belt") or (o.parent and o.parent.name.startswith("TC_Belt"))]
        ct = tree_of(cab)
        shelves = [o for o in STAGE.objects if o.name.startswith("TC_Shelf")]
        worst += sum(len(tree_of(family(s)).overlap(ct)) for s in shelves)
        everything = tree_of(list(STAGE.objects))
        hidden = []
        for i in range(BELT_N):
            s = (i * BELT_P + ph) % BELT_L
            run = BELT_Z1 - BELT_Z0
            if run + pi * BELT_R <= s <= 2 * run + pi * BELT_R and 0.57 <= belt_at(s)[1] <= 1.43:      # the swap zone
                hidden.append(belt_at(s))
        hid_min = min(hid_min, len(hidden))
        pts = [Vector((x, y + dy, z + dz)) for y, z in hidden for x in (-0.33, -0.12, 0.12, 0.33) for dy in (-0.09, 0, 0.09) for dz in (0.03, 0.2, 0.39)]
        vis += seen(everything, pts)
    print(f"BELT shelf-shelf hits {bad} (closest air {closest:.3f} m), touching the cabinet {worst}, fewest shelves in the back run {hid_min}, rays that see them {vis}, pitch {BELT_P:.3f}")


def check_loose():
    """Connected clumps of each piece that neither touch another clump nor the floor."""
    for name, root in TEMPLATES.items():
        parts = []
        for o in family(root):
            if o.type != "MESH":
                continue
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bm.verts.ensure_lookup_table()
            left = set(bm.verts)
            while left:
                v = left.pop()
                isle, todo = {v}, [v]
                while todo:
                    a = todo.pop()
                    for e in a.link_edges:
                        b = e.other_vert(a)
                        if b not in isle:
                            isle.add(b)
                            left.discard(b)
                            todo.append(b)
                faces = {f for x in isle for f in x.link_faces}
                index = {x: i for i, x in enumerate(isle)}
                vs = [o.matrix_world @ x.co for x in index]
                fs = [[index[x] for x in f.verts] for f in faces]
                lo = Vector([min(v[i] for v in vs) for i in range(3)])
                hi = Vector([max(v[i] for v in vs) for i in range(3)])
                parts.append((lo, hi, vs, BVHTree.FromPolygons(vs, fs)))
            bm.free()

        def touch(a, b):
            if any(a[0][i] > b[1][i] + 0.006 or b[0][i] > a[1][i] + 0.006 for i in range(3)):
                return False
            if a[3].overlap(b[3]):
                return True
            return any(b[3].find_nearest(v, 0.006)[0] is not None for v in a[2]) or any(a[3].find_nearest(v, 0.006)[0] is not None for v in b[2])

        seen_, todo = {0}, [0]
        while todo:
            i = todo.pop()
            for j in range(len(parts)):
                if j not in seen_ and touch(parts[i], parts[j]):
                    seen_.add(j)
                    todo.append(j)
        loose = [parts[j] for j in range(len(parts)) if j not in seen_]
        if loose:
            print(f"LOOSE {name}: {len(loose)} of {len(parts)}", [[round(x, 3) for x in (l[0] + l[1]) / 2] for l in loose[:6]])


# ===== Render ====================================================================================================

def render_setup():
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light, sh.color_type = "STUDIO", "TEXTURE"
    sh.show_specular_highlight = False
    sh.show_cavity = True
    sh.cavity_type = "WORLD"
    sh.show_shadows = False
    sc.display.render_aa = "8"
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w")
    w.color = (0.36, 0.38, 0.40)
    sc.world = w
    cam = bpy.data.cameras.new("cam")
    ob = bpy.data.objects.new("cam", cam)
    sc.collection.objects.link(ob)
    sc.camera = ob
    return ob, cam


def shot(cam, name, size=900, eye=(0, -4.0, 1.6), target=None, frame=2.5, mid=1.15, ortho=None):
    """eye-height shot: level camera with a shifted lens so uprights stay upright; with target, a plain look-at camera."""
    ob, data = cam
    eye = Vector(eye)
    ob.location = eye
    data.type = "PERSP"
    data.shift_y = 0
    if ortho:
        data.type = "ORTHO"
        data.ortho_scale = ortho
        ob.rotation_euler = (Vector(target) - eye).to_track_quat("-Z", "Y").to_euler()
    elif target is None:
        d = Vector((-eye.x, -eye.y, 0))
        ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        data.lens = 36.0 * d.length / frame
        data.shift_y = (mid - eye.z) / frame
    else:
        d = Vector(target) - eye
        ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        data.lens = 36.0 * d.length / frame
    sc = bpy.context.scene
    sc.render.resolution_x = sc.render.resolution_y = size
    sc.render.filepath = str((OUT / "shots" / f"{name}.png").resolve())
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)
    beams = [o for o in STAGE.objects if o.name.startswith("Beam") and not o.hide_render]
    if beams:
        solid_ = pixels(sc.render.filepath)
        for o in beams:
            o.hide_render = True
        bpy.ops.render.render(write_still=True)
        bare = pixels(sc.render.filepath)
        for o in beams:
            o.hide_render = False
        out = bpy.data.images.new("blend", size, size, alpha=True)
        out.pixels.foreach_set(bare * 0.80 + solid_ * 0.20)
        out.filepath_raw, out.file_format = sc.render.filepath, "PNG"
        out.save()
        bpy.data.images.remove(out)


def pixels(path):
    import numpy
    im = bpy.data.images.load(path, check_existing=False)
    a = numpy.empty(len(im.pixels), dtype=numpy.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a


def floor():
    me = bpy.data.meshes.new("floor")
    bm = bmesh.new()
    common.add_box(bm, (0, 0, -0.02), (8, 8, 0.02))
    common.new_mesh_object("floorbox", bm, STAGE, "concrete")


def stage(fn):
    clear_stage()
    floor()
    fn()


def render(which):
    cam = render_setup()

    def go(name, fn, **kw):
        stage(fn)
        shot(cam, name, **kw)

    front = dict(eye=(0, -4.2, 1.6), frame=2.65, mid=1.17)
    if "case" in which:
        for r, top in ((1, "TR_Corn_gold"), (2, "TR_Hat_gold"), (3, "TR_Cow_gold")):
            for filled in (True, False):
                go(f"case{r}_{'full' if filled else 'empty'}", lambda: (case(r, filled, top=top if filled else None), figures()), **front)
    if "styles" in which:
        for style in ("royal", "clean", "salvage", "grown"):
            go(f"style_{style}", lambda: (case(2, True, style=style, top="TR_Hat_gold" if style == "clean" else "TR_Corn_alien" if style == "salvage" else "TR_Cow_gold"), figures()), **front)
            go(f"style_{style}_close", lambda: case(2, True, style=style, top="TR_Cow_gold"), eye=(-0.9, -2.2, 1.6), target=(0, -0.1, 1.05), frame=1.65)
    if "more" in which:
        go("turned", lambda: (case(3, True, turn=180 / 7), figures()), **front)
        go("above", lambda: case(3, True), eye=(0.0, -2.2, 3.6), target=(0, 0, 1.25), frame=1.9)
        go("wall", lambda: wall_scene(), **front)
        go("tall", lambda: (place("TC_Base"), place("TC_Plinth", (0, 0, BASE_H)), put_lib("SH_NavCrystal_01", (0, 0, BASE_H + 0.10)), figures()), **front)
        go("close", lambda: case(3, True), eye=(-0.9, -1.9, 1.65), target=(0, -0.1, 1.45), frame=1.35)
        go("close_empty", lambda: case(3, False, top=None), eye=(-0.6, -1.7, 1.55), target=(0, -0.1, 1.25), frame=1.25)
    if "carousel" in which:
        for i, t in enumerate((0, 15, 30, 45)):
            go(f"car{i}", lambda: (carousel(t), figures()), **front)
        go("car_side", lambda: carousel(10), eye=(-3.6, 0.0, 1.6), frame=2.65, mid=1.17)
        go("car_back", lambda: carousel(10), eye=(-2.2, 3.0, 1.9), target=(0, 0, 1.1), frame=2.4)
        go("car_cut", lambda: carousel(0, rings=1, cap=False, ceiling=False), eye=(0, -0.01, 4.0), target=(0, 0, 0.6), frame=1.12)
        go("car_three", lambda: carousel(10), eye=(-1.6, -3.0, 1.9), target=(0, 0, 1.1), frame=2.3)
    if "belt" in which:
        for i in range(4):
            go(f"belt{i}", lambda: (belt(BELT_P * i / 4), figures()), **front)
        for i in (0, 2):
            go(f"belt_cut{i}", lambda: belt(BELT_P * i / 4, cut=True), eye=(-5.0, 0.0, 1.2), target=(0, 0, 1.2), ortho=2.55)
        go("belt_high", lambda: belt(0.1), eye=(-0.5, -1.25, 1.9), target=(0, 0, 1.0), frame=1.5)
        go("belt_low", lambda: belt(0.1), eye=(0.4, -1.25, 1.2), target=(0, 0, 1.25), frame=1.5)
    if "trophies" in which:
        def ranks(kind):
            for i, rank in enumerate(("bronze", "silver", "gold", "alien")):
                place(f"TR_{kind}_{rank}", (-0.36 + 0.24 * i, 0, 0))
        for kind in ("Cow", "Hat", "Corn"):
            go(f"tr_{kind}", lambda: ranks(kind), eye=(-0.35, -1.9, 0.75), target=(0, 0, 0.19), frame=1.0)
            go(f"tr_{kind}_big", lambda: place(f"TR_{kind}_gold"), eye=(-0.55, -1.0, 0.55), target=(0, 0, 0.19), frame=0.45)
    if "consoles" in which:
        for n in ("Clean", "Grown", "Salvage"):
            go(f"{n}_front", lambda: place(f"CS_{n}"), eye=(0, -4.0, 0.75), target=(0, 0, 0.60), frame=1.8)
            go(f"{n}_side", lambda: place(f"CS_{n}"), eye=(-4.0, 0.0, 0.75), target=(0, 0, 0.56), frame=1.75)
            go(f"{n}_crew", lambda: place(f"CS_{n}"), eye=(0, -1.15, 1.95), target=(0, -0.02, 0.80), frame=1.75)
            go(f"{n}_scale", lambda: (place(f"CS_{n}"), put_lib("GP_Grey_01", (-1.1, -0.35, 0)), put_lib("GP_Farmer_01", (1.1, -0.35, 0))), eye=(-1.8, -3.4, 1.6), target=(0, 0, 0.9), frame=2.9)
    if "thumbs" in which:
        views = dict(eye=(-1.6, -3.2, 2.2), target=(0, 0, 1.1), frame=2.45)
        go("th_case", lambda: case(3, True), size=256, **views)
        go("th_car", lambda: carousel(10), size=256, **views)
        go("th_wall", lambda: place("TC_Wall", (0, 0, 0.6)), size=256, eye=(-0.9, -2.0, 1.2), target=(0, 0, 0.6), frame=1.2)
        for n in ("Clean", "Grown", "Salvage"):
            go(f"th_{n}", lambda: place(f"CS_{n}"), size=256, eye=(-1.1, -2.3, 1.9), target=(0, 0, 0.6), frame=1.85)
        for kind in ("Cow", "Hat", "Corn"):
            go(f"th_{kind}", lambda: place(f"TR_{kind}_gold"), size=256, eye=(-0.5, -1.0, 0.5), target=(0, 0, 0.19), frame=0.45)


def wall_scene():
    wall = bpy.data.meshes.new("w")
    bm = bmesh.new()
    common.add_box(bm, (0, 0.04, 1.2), (1.3, 0.06, 2.4))
    common.new_mesh_object("wallbox", bm, STAGE, "grey_suit")
    place("TC_Wall", (0, 0.009, 1.30))
    items = ["SL_Skull_01", "SH_SpecimenJar_01", "GD_Radio_CB_01", "TR_Cow", "SH_Translator_01", "TR_Corn"]
    num = 0
    for x, zo in zip((-0.32, 0.0, 0.32), (0.0, 0.07, 0.0)):
        for row in (1, 0):
            z = 1.30 - 0.47 + zo + row * 0.44 + 0.02
            m = items[num]
            if m.startswith("TR_"):
                place(m + "_gold", (x, -0.146, z))
            else:
                put_lib(m, (x, -0.146, z))
            num += 1
    figures(1.05)


if __name__ == "__main__":
    if sys.platform == "win32":                                   # below normal priority: other work shares the machine
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    bpy.ops.wm.read_factory_settings(use_empty=True)               # headless only: never run this in a shared Blender
    STAGE = bpy.data.collections.new("stage")
    args = sys.argv[1:]
    build_all()
    if "check" in args:
        check_loose()
        check_fit()
        check_carousel()
        check_belt()
    render(args)
