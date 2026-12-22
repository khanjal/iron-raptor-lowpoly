"""The alien ship's example trophies (docs/assets/briefs/ship-interior.md): a cow in a tractor beam, a bust in a tinfoil hat and a golden
ear of corn, each on a 14 cm foot. The rank metal is the `gold` swatch and nothing else uses it, so bronze, silver and alien are paints
(tools/catalog_ship.py).

The cow is the library's faceted cow, posed with its legs dangling, then thinned, so build the animals (or keep their GLB) first.

    runpy.run_path(r"<repo>/art/scripts/ship_trophies.py", run_name="__main__")
"""
import importlib
import random
import sys
from itertools import product
from math import cos, radians, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "scripts"))

import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import common
import props_lib
import ship_interior_lib as lib
importlib.reload(common)
importlib.reload(props_lib)

METAL = "gold"           # the rank: the only swatch the paints repaint
DARK = "alien_dark"
COW_GLB = ROOT / "site" / "models" / "GN_Cow_faceted_01.glb"
COW_LONG = 0.170         # nose to tail, small enough to hang inside the beam
COW_AT = 0.190           # height of its middle
COW_FLAT = radians(30)   # facets of one colour that bend less than this become one
TINY = 0.0080            # parts of the cow smaller than this become plain stones
# legs dangling, head up a little, tail hanging: bone -> degrees about the cow's side axis
DANGLE = (("FrontUpper_L", -28), ("FrontUpper_R", -12), ("FrontLower_L", 55), ("FrontLower_R", 35), ("HindUpper_L", 22), ("HindUpper_R", 38),
          ("HindLower_L", -30), ("HindLower_R", -45), ("Neck1", -10), ("Tail1", 20))


def foot(p, n=12):
    lib.disc(p, DARK, 0.070, 0.0, 0.022, n)
    lib.hoop(p, METAL, 0.050, 0.068, 0.020, 0.032, n)
    lib.disc(p, DARK, 0.052, 0.022, 0.030, n)


def _posed_cow():
    """The library cow posed, as a mesh in its own units with the palette swatch of every face."""
    before = {name: set(getattr(bpy.data, name)) for name in ("objects", "meshes", "armatures", "actions", "materials", "images")}
    bpy.ops.import_scene.gltf(filepath=str(COW_GLB))
    new = [o for o in bpy.data.objects if o not in before["objects"]]
    rig = next(o for o in new if o.type == "ARMATURE")
    mesh = next(o for o in new if o.type == "MESH" and not o.name.startswith("Icosphere"))
    rig.animation_data_clear()
    for bone in rig.pose.bones:
        bone.location, bone.scale, bone.rotation_quaternion = (0, 0, 0), (1, 1, 1), (1, 0, 0, 0)
    for name, deg in DANGLE:
        bpy.context.view_layer.update()
        bone = rig.pose.bones[name]
        head = bone.matrix.translation.copy()
        bone.matrix = Matrix.Translation(head) @ Matrix.Rotation(radians(deg), 4, "X") @ Matrix.Translation(-head) @ bone.matrix
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.transform(mesh.matrix_world)
    uv = me.uv_layers.active.data
    swatch = []
    for f in me.polygons:
        at = sum((uv[i].uv for i in f.loop_indices), Vector((0, 0))) / f.loop_total
        swatch.append(common.PALETTE[common.swatch_of_uv(at.x, at.y)][0])
    cow = bmesh.new()
    cow.from_mesh(me)
    for o in new:
        bpy.data.objects.remove(o)
    for name, had in before.items():
        data = getattr(bpy.data, name)
        for block in [b for b in data if b not in had and b.users == 0]:
            data.remove(block)
    return cow, swatch


def _islands(faces):
    """The face numbers of every part of the thinned cow (faces that share a corner)."""
    parent = list(range(len(faces)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    seen = {}
    for i, (_, pts) in enumerate(faces):
        for q in pts:
            j = seen.setdefault(tuple(round(v, 5) for v in q), i)
            parent[find(i)] = find(j)
    out = {}
    for i in range(len(faces)):
        out.setdefault(find(i), []).append(i)
    return out.values()


def _stone(swatch, lo, hi):
    """The eight faces of a stone filling the box from lo to hi."""
    mid = (Vector(lo) + Vector(hi)) / 2
    half = [max((h - l) / 2, 0.0008) for h, l in zip(hi, lo)]
    axis = [Vector([half[k] if j == k else 0.0 for j in range(3)]) for k in range(3)]
    out = []
    for sx, sy, sz in product((1, -1), repeat=3):
        tri = [mid + axis[0] * sx, mid + axis[1] * sy, mid + axis[2] * sz]
        out.append((swatch, tri if sx * sy * sz > 0 else tri[::-1]))
    return out


def _plain_bits(faces):
    """Eyes, teats and other bits under TINY across become eight-sided stones of the same size: nobody can see more on a 12 cm cow."""
    out = []
    for ids in _islands(faces):
        pts = [q for i in ids for q in faces[i][1]]
        lo, hi = ([pick(q[k] for q in pts) for k in range(3)] for pick in (min, max))
        if len(ids) <= 12 or max(h - l for h, l in zip(hi, lo)) >= TINY:
            out.extend(faces[i] for i in ids)
            continue
        out.extend(_stone(faces[ids[0]][0], lo, hi))
    return out


def library_cow():
    """[(swatch, corners)] of the thinned cow, COW_LONG long, nose up, centred on the origin."""
    cow, swatch = _posed_cow()
    bmesh.ops.remove_doubles(cow, verts=cow.verts, dist=1e-4)
    names = []
    original = cow.copy()
    original.faces.ensure_lookup_table()
    colors = BVHTree.FromBMesh(original)
    for f in cow.faces:
        key = swatch[colors.find_nearest(f.calc_center_median())[2]]
        if key not in names:
            names.append(key)
        f.material_index = names.index(key)
    original.free()
    bmesh.ops.dissolve_limit(cow, angle_limit=COW_FLAT, verts=cow.verts, edges=cow.edges, delimit={"MATERIAL"})
    lo = Vector([min(v.co[i] for v in cow.verts) for i in range(3)])
    hi = Vector([max(v.co[i] for v in cow.verts) for i in range(3)])
    turn = (Matrix.Rotation(radians(-14), 4, "Y") @ Matrix.Rotation(radians(90), 4, "Z")
            @ Matrix.Scale(COW_LONG / (hi.y - lo.y), 4) @ Matrix.Translation(-(lo + hi) / 2))
    faces = [(names[tri[0].face.material_index], [turn @ loop.vert.co for loop in tri]) for tri in cow.calc_loop_triangles()]
    cow.free()
    return _plain_bits(faces)


BEAM_LOW, BEAM_TOP = 0.062, 0.336      # the light ends 3 cm above the foot and starts at the ring
BEAM_R = (0.100, 0.068)                # its radius at the two ends: it widens downward
BEAM_SIDES = 16


def cow(name="SF_TrophyCow_01"):
    p = props_lib.Prop(name)
    foot(p)
    # an open cone of light (no lid, no floor) with a soft, uneven lower edge
    low = [lib.pol(i * 360 / BEAM_SIDES, BEAM_R[0] - 0.0015 * (i % 2), BEAM_LOW + 0.006 * (i % 2)) for i in range(BEAM_SIDES)]
    top = [lib.pol(i * 360 / BEAM_SIDES, BEAM_R[1], BEAM_TOP) for i in range(BEAM_SIDES)]
    lib.tube(p, "clear_green", [low, top])
    lib.hoop(p, METAL, 0.056, 0.076, BEAM_TOP - 0.002, BEAM_TOP + 0.018, BEAM_SIDES)           # where the light comes from
    for color, pts in library_cow():
        bm = p._bm(color)
        bm.faces.new([bm.verts.new(q + Vector((0, 0, COW_AT))) for q in pts])
    return p


# the dark head-and-neck form, no face: height, half width, how far the ring sits to the front (the chin)
# the bust that wears the hat, in the rank metal: (height, half width, half depth, how far forward), bottom to top
SHOULDERS = ((0.030, 0.060, 0.038, 0.0), (0.058, 0.076, 0.044, 0.0), (0.076, 0.068, 0.040, 0.0), (0.090, 0.034, 0.030, 0.0),
             (0.097, 0.027, 0.028, 0.0), (0.126, 0.027, 0.029, 0.0))
HEAD = ((0.107, 0.022, 0.030, 0.017), (0.120, 0.041, 0.048, 0.009), (0.140, 0.051, 0.057, 0.004), (0.165, 0.055, 0.061, 0.002),
        (0.190, 0.058, 0.064, 0.0), (0.215, 0.054, 0.060, 0.0), (0.234, 0.042, 0.047, 0.0), (0.246, 0.018, 0.020, 0.0))
FOIL, FOIL_SHINE, FOIL_SHADE = "porcelain", "enamel_white", "office_grey"      # light enough to stand off the silver rank
CAP_SIDES = 16
SHADOW = "office_dark"
CAP_EDGE, CAP_TOP = 0.179, 0.255          # the foil ends just above the brow and ears and rests on the crown


def _head_at(z):
    """The head's half width, half depth and forward shift at height z."""
    for low, high in zip(HEAD, HEAD[1:]):
        if low[0] <= z <= high[0]:
            t = (z - low[0]) / (high[0] - low[0])
            return tuple(low[i] + (high[i] - low[i]) * t for i in (1, 2, 3))
    return HEAD[-1][1:]


def _over_head(a, z, gap):
    """A point `gap` outside the head at azimuth `a` (-90 is the face) and height z."""
    wide, deep, forward = _head_at(z)
    return Vector(((wide + gap) * cos(radians(a)), (deep + gap) * sin(radians(a)) - forward, z))


def _oval(z, wide, deep, forward, sides=12):
    return [Vector((wide * cos(radians(i * 360 / sides - 90)), deep * sin(radians(i * 360 / sides - 90)) - forward, z)) for i in range(sides)]


def _bust(p):
    """A plain human bust: short shoulders, neck, a smooth head with ears, brow and nose."""
    lib.loft(p, METAL, [_oval(*row) for row in SHOULDERS])
    sunk = [(z, w - 0.006, d - 0.006, f) if z > CAP_EDGE else (z, w, d, f) for z, w, d, f in HEAD]      # under the foil
    lib.loft(p, METAL, [_oval(*row) for row in sunk])
    for side in (-1, 1):
        wide = _head_at(0.158)[0]
        ear = [Vector((side * (wide - 0.004), y, z)) for y, z in ((-0.006, 0.141), (0.012, 0.149), (0.018, 0.171), (0.004, 0.178),
                                                                  (-0.010, 0.166))]
        lib.loft(p, METAL, [ear, [q + Vector((side * 0.015, 0.004, 0)) for q in ear]])
    brow = [-140 + 20 * i for i in range(6)]
    for a, b in zip(brow, brow[1:]):
        quad = [_over_head(a, 0.164, -0.002), _over_head(b, 0.164, -0.002), _over_head(b, 0.175, -0.002), _over_head(a, 0.175, -0.002)]
        lib.loft(p, METAL, [quad, [_over_head(a, 0.166, 0.006), _over_head(b, 0.166, 0.006), _over_head(b, 0.174, 0.006),
                                   _over_head(a, 0.174, 0.006)]])
    bridge, tip = Vector((0, -0.060, 0.170)), Vector((0, -0.080, 0.141))
    left, right, under = Vector((-0.012, -0.058, 0.139)), Vector((0.012, -0.058, 0.139)), Vector((0, -0.060, 0.134))
    middle = Vector((0, -0.062, 0.148))
    for tri in ((bridge, left, tip), (bridge, tip, right), (tip, left, under), (tip, under, right)):
        p.poly(METAL, list(tri), away_from=middle)


def _edge(a):
    """The height of the cap's lower edge: lower at the nape than over the brow."""
    return CAP_EDGE - 0.016 * max(0.0, sin(radians(a))) ** 2


def _dome_rows(angles):
    """The rings of points the creases run through, from the rim up."""
    rows = [[] for _ in range(4)]
    for i, a in enumerate(angles):
        ridge = 0.0095 if i % 2 else 0.0030                        # ridge and valley in turn: a crease each
        low = _edge(a)
        for k, (share, turn) in enumerate(((0.0, 0), (0.42, 3), (0.72, -3), (0.93, 2))):
            rows[k].append(_over_head(a + turn, low + (CAP_TOP - 0.004 - low) * share, ridge * (1.0, 1.1, 0.9, 0.7)[k] + 0.001))
    return rows


def _dome(p, rows):
    crown = Vector((0.002, -0.002, CAP_TOP))
    for i in range(CAP_SIDES):
        j = (i + 1) % CAP_SIDES
        shade = FOIL if i % 2 else FOIL_SHADE
        for k, (low, high) in enumerate(zip(rows, rows[1:])):
            color = FOIL_SHINE if (i * 3 + k) % 7 == 1 else shade
            p.poly(color, [low[i], low[j], high[j]], away_from=(0, 0, 0.17))
            p.poly(shade, [low[i], high[j], high[i]], away_from=(0, 0, 0.17))
        p.poly(shade, [rows[-1][i], rows[-1][j], crown], away_from=(0, 0, 0.17))


def _rim(p, angles, rng):
    """The foil folded back up over itself all round; returns the points of its torn lower edge."""
    lows, tops, inner_low, inner_top = [], [], [], []
    for a in angles:
        low, high = _edge(a) - 0.003, _edge(a) + (0.034 if len(tops) % 2 else 0.020) + rng.uniform(-0.004, 0.004)
        out = rng.uniform(0.011, 0.019)
        lows.append(_over_head(a, low + rng.uniform(-0.006, 0.004), out))
        tops.append(_over_head(a + rng.uniform(-5, 5), high, out + rng.uniform(-0.003, 0.007)))
        inner_low.append(_over_head(a, low + 0.002, -0.001))
        inner_top.append(_over_head(a, high - 0.006, 0.002))
    for i in range(CAP_SIDES):
        j = (i + 1) % CAP_SIDES
        p.poly(FOIL_SHINE if i % 3 == 0 else FOIL, [lows[i], lows[j], tops[j], tops[i]][:3], away_from=(0, 0, 0.19))
        p.poly(FOIL, [lows[i], tops[j], tops[i]], away_from=(0, 0, 0.19))
        p.poly(FOIL_SHADE, [tops[i], tops[j], inner_top[j], inner_top[i]], facing=(0, 0, 1))
        p.poly(FOIL_SHADE, [inner_low[i], inner_low[j], lows[j], lows[i]], facing=(0, 0, -1))
    return lows


def _rim_line(p, angles, lows):
    """A dark line along the rim's own torn edge: the foil stands off the pale alien metal too."""
    drop = Vector((0, 0, 0.0065))
    for i in range(CAP_SIDES):
        j = (i + 1) % CAP_SIDES
        foot_i, foot_j = lows[i] - drop, lows[j] - drop
        p.poly(SHADOW, [lows[i], lows[j], foot_j, foot_i], away_from=(0, 0, lows[i].z))
        p.poly(SHADOW, [foot_i, foot_j, _over_head(angles[j], foot_j.z, 0.0008), _over_head(angles[i], foot_i.z, 0.0008)], facing=(0, 0, -1))


def _cap(p, rng):
    """Kitchen foil pressed over the skull: broad creases from the rim to the crown, and a rough folded-up rim all round."""
    step = 360 / CAP_SIDES
    angles = [-90 + i * step + rng.uniform(-3, 3) for i in range(CAP_SIDES)]
    _dome(p, _dome_rows(angles))
    _rim_line(p, angles, _rim(p, angles, rng))


def _rod(p, color, pts, widths):
    """A strip of foil twisted into a square rod through pts."""
    for (a, wa), (b, wb) in zip(zip(pts, widths), zip(pts[1:], widths[1:])):
        d = (b - a).normalized()
        u = d.orthogonal().normalized()
        v = d.cross(u)
        lib.loft(p, color, [[a + u * wa, a + v * wa, a - u * wa, a - v * wa], [b + u * wb, b + v * wb, b - u * wb, b - v * wb]])


def _pellet(p, c, r):
    ring = [c + Vector((r, 0, 0)), c + Vector((0, r, 0)), c - Vector((r, 0, 0)), c - Vector((0, r, 0))]
    for i in range(4):
        for tip in (c + Vector((0, 0, r)), c - Vector((0, 0, r))):
            p.poly(FOIL_SHINE if i % 2 else FOIL_SHADE, [ring[i], ring[(i + 1) % 4], tip], away_from=c)


def _aerials(p):
    """Two bent aerials with balls, leaning apart: a taller one and a drooping one."""
    for xz in (((-0.020, 0.246), (-0.050, 0.282), (-0.046, 0.298), (-0.072, 0.314)),
               ((0.020, 0.246), (0.036, 0.286), (0.064, 0.296), (0.080, 0.264))):
        pts = [Vector((x, 0.0, z)) for x, z in xz]
        _rod(p, FOIL_SHADE, pts, (0.0065, 0.0055, 0.0048, 0.0042))
        _pellet(p, pts[-1], 0.0145)


def _side_aerial(p):
    """One crooked aerial out of the side of the cap."""
    pts = [Vector((x, 0.0, z)) for x, z in ((0.058, 0.210), (0.084, 0.232), (0.070, 0.256), (0.084, 0.290))]
    _rod(p, FOIL_SHADE, pts, (0.0065, 0.0055, 0.0048, 0.0042))
    _pellet(p, pts[-1], 0.0145)


def _round(x, y, z, r, sides=8):
    """A ring of points in an upright plane facing the front."""
    return [Vector((x + r * cos(radians(i * 360 / sides + 90)), y, z + r * sin(radians(i * 360 / sides + 90)))) for i in range(sides)]


def _glasses(p):
    """Round staring glasses: thick dark rims, pale lenses, a bridge over the nose and arms back to the ears."""
    for side in (-1, 1):
        x, z = side * 0.029, 0.151
        front, back = -0.079, -0.068
        outer = [_round(x, back, z, 0.024), _round(x, front, z, 0.024)]
        inner = [_round(x, front, z, 0.015), _round(x, back, z, 0.015)]
        rings = outer + inner
        for one, two in zip(rings, rings[1:]):
            for i in range(8):
                j = (i + 1) % 8
                quad = [one[i], one[j], two[j], two[i]]
                mid = sum(quad, Vector()) / 4
                core = Vector((x, (front + back) / 2, z)) + (mid - Vector((x, mid.y, z))).normalized() * 0.0195
                p.poly(SHADOW, quad, away_from=core)
        p.poly("paint_white", _round(x, -0.076, z, 0.016), facing=(0, -1, 0))
        _rod(p, SHADOW, [Vector((side * 0.050, -0.072, 0.158)), Vector((side * 0.064, -0.036, 0.164)), Vector((side * 0.066, 0.006, 0.166))],
             (0.0042,) * 3)
    _rod(p, SHADOW, [Vector((-0.009, -0.078, 0.158)), Vector((0.0, -0.082, 0.165)), Vector((0.009, -0.078, 0.158))], (0.0040,) * 3)


def hat(name="SF_TrophyHat_01", antennae=False):
    """A plain bust in the rank metal wearing a tinfoil cap: with two aerials, or with round glasses and one aerial at the side."""
    p = props_lib.Prop(name)
    foot(p)
    _bust(p)
    _cap(p, random.Random(11))     # seeded, so every build creases the same way
    if antennae:
        _aerials(p)
    else:
        _glasses(p)
        _side_aerial(p)
    return p


def hat_antennae(name="SF_TrophyHat_02"):
    return hat(name, antennae=True)


COB = ((0.050, 0.020), (0.085, 0.040), (0.140, 0.050), (0.205, 0.049), (0.265, 0.041), (0.310, 0.027), (0.342, 0.006))
KERNELS_AROUND, KERNEL_ROWS = 11, 9
ROWS_FROM, ROWS_TO = 0.062, 0.326


def _cob_radius(z):
    for (z0, r0), (z1, r1) in zip(COB, COB[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return 0.004


def _kernels(p):
    """Rows of single kernels, each a low four-sided pyramid sunk a little into the core, every other row moved over."""
    high = (ROWS_TO - ROWS_FROM) / KERNEL_ROWS
    step = 360 / KERNELS_AROUND
    for row in range(KERNEL_ROWS):
        z0, z1 = ROWS_FROM + row * high, ROWS_FROM + (row + 1) * high
        for i in range(KERNELS_AROUND):
            mid = i * step + (step * 0.3 if row % 2 else 0.0)
            base = [lib.pol(mid + side * step * 0.48, _cob_radius(z) * 0.91, z) for side, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))]
            zm = (z0 + z1) / 2
            apex = lib.pol(mid, _cob_radius(zm) * 1.05, zm)
            for a, b in zip(base, base[1:] + base[:1]):
                p.poly(METAL, [a, b, apex], away_from=(0, 0, zm))


def _husk(p, turn, tall):
    """One broad leaf curved round the lower cob, its tip bent outwards."""
    path = ((0.030, 0.038, 20), (0.056, 0.072, 52), (0.064, 0.130, 44), (0.067, tall - 0.038, 26), (0.092, tall, 3))   # radius, height, half width (deg)
    grid = [[lib.pol(turn + spread * f, r - 0.007 * abs(f), z) for f in (-1, -0.34, 0.34, 1)] for r, z, spread in path]
    p.quads(METAL, grid, thick=0.004, away_from=(0, 0, 0.14))


def corn(name="SF_TrophyCorn_01"):
    p = props_lib.Prop(name)
    foot(p, 8)
    props_lib.lathe(p, DARK, [(0.028, 0.030), (0.060, 0.016)], n=6)
    levels = (0.050, 0.085, 0.140, 0.205, 0.265, 0.310, 0.342)
    lib.loft(p, METAL, [[lib.pol(i * 36, _cob_radius(z) * 0.90, z) for i in range(10)] for z in levels])
    _kernels(p)
    for turn, tall in ((90, 0.225), (208, 0.190), (332, 0.170)):      # open to the front
        _husk(p, turn, tall)
    return p


BUILDERS = (cow, hat, hat_antennae, corn)


def run():
    for build in BUILDERS:
        prop = build()
        obj, coll = prop.finish()
        print(common.stats(obj))
        common.export_fbx(coll, f"Assets/Art/Global/SciFi/{prop.name}.fbx")


if __name__ == "__main__":
    run()
