"""The alien ship's example trophies (docs/assets/briefs/ship-interior.md): a cow in a tractor beam, a tinfoil hat on a stand and a golden
ear of corn, each on a 14 cm foot. The rank metal is the `gold` swatch and nothing else uses it, so bronze, silver and alien are paints
(tools/catalog_ship.py).

The cow is the library's faceted cow, posed with its legs dangling, then thinned, so build the animals (or keep their GLB) first.

    runpy.run_path(r"<repo>/art/scripts/ship_trophies.py", run_name="__main__")
"""
import importlib
import random
import sys
from math import radians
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
from ship_kit import put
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


def _plain_bits(faces):
    """Eyes, teats and other bits under TINY across become eight-sided stones of the same size: nobody can see more on a 12 cm cow."""
    out = []
    for ids in _islands(faces):
        pts = [q for i in ids for q in faces[i][1]]
        lo, hi = ([pick(q[k] for q in pts) for k in range(3)] for pick in (min, max))
        if len(ids) <= 12 or max(h - l for h, l in zip(hi, lo)) >= TINY:
            out.extend(faces[i] for i in ids)
            continue
        mid = (Vector(lo) + Vector(hi)) / 2
        half = [max((h - l) / 2, 0.0008) for h, l in zip(hi, lo)]
        axis = [Vector([half[k] if j == k else 0.0 for j in range(3)]) for k in range(3)]
        for sx in (1, -1):
            for sy in (1, -1):
                for sz in (1, -1):
                    tri = [mid + axis[0] * sx, mid + axis[1] * sy, mid + axis[2] * sz]
                    out.append((faces[ids[0]][0], tri if sx * sy * sz > 0 else tri[::-1]))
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
HEAD = ((0.030, 0.050, 0.000), (0.044, 0.033, 0.000), (0.092, 0.029, 0.000), (0.104, 0.042, 0.008), (0.126, 0.058, 0.007),
        (0.155, 0.069, 0.002), (0.190, 0.074, 0.000), (0.225, 0.069, 0.000), (0.254, 0.054, 0.000), (0.272, 0.033, 0.000), (0.280, 0.006, 0.000))
HEAD_DEEP = 1.08                  # the head is a little longer than it is wide
FOIL = ("metal_galv", "metal_galv", "metal_galv", "paint_white", "office_grey")
HAT_SIDES = 15
HAT_EDGE, HAT_TOP = 0.190, 0.281  # the foil ends at the forehead and rests on the crown


def _head_radius(z):
    for (z0, r0, _), (z1, r1, _) in zip(HEAD, HEAD[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return 0.006


def _over_head(a, z, gap):
    """A point `gap` outside the head at azimuth `a` and height z."""
    r = _head_radius(z) + gap
    at = lib.pol(a, r, z)
    return Vector((at.x, at.y * HEAD_DEEP, at.z))


def _hat_rows(rng):
    """The foil, from its torn edge to the crown: every point somewhere else, so it creases into uneven flat facets."""
    step = 360 / HAT_SIDES
    rows = [[], [], [], [], []]
    for i in range(HAT_SIDES):
        a = i * step + rng.uniform(-6, 6)
        edge = HAT_EDGE + rng.uniform(-0.012, 0.014)
        rows[0].append(_over_head(a, edge, rng.uniform(0.008, 0.015)))                          # flared and torn
        rows[1].append(_over_head(a + rng.uniform(-4, 4), edge + 0.018, rng.uniform(0.002, 0.007)))
        rows[2].append(_over_head(a + step / 2, 0.231 + rng.uniform(-0.008, 0.008), rng.uniform(0.002, 0.011)))
        rows[3].append(_over_head(a + rng.uniform(-6, 6), 0.256 + rng.uniform(-0.006, 0.006), rng.uniform(0.003, 0.012)))
        rows[4].append(_over_head(a + step / 2, 0.273 + rng.uniform(-0.003, 0.004), rng.uniform(0.003, 0.010)))
    return rows


def _foil(shades, rng, tri):
    bm = shades[rng.choice(FOIL)]
    bm.faces.new([bm.verts.new(q) for q in tri])


def _twist(shades, rng):
    """The pinched twist of foil left on top."""
    rings = [[Vector((0, 0, z)) + lib.pol(turn + i * 120, r) for i in range(3)]
             for z, r, turn in ((HAT_TOP - 0.004, 0.012, 0), (HAT_TOP + 0.006, 0.004, 55), (HAT_TOP + 0.017, 0.008, 110))]
    for a, b in zip(rings, rings[1:]):
        for i in range(3):
            j = (i + 1) % 3
            _foil(shades, rng, (a[i], a[j], b[j]))
            _foil(shades, rng, (a[i], b[j], b[i]))
    _foil(shades, rng, rings[-1])


def _antenna(p, side):
    """A short strip of foil twisted into a bent aerial with a pellet on its end."""
    pts = [Vector((side * x, -0.004, z)) for x, z in ((0.036, 0.262), (0.050, 0.296), (0.046, 0.318), (0.064, 0.336))]
    for (a, wa), (b, wb) in zip(zip(pts, (0.0055, 0.004, 0.0032)), zip(pts[1:], (0.004, 0.0032, 0.0028))):
        d = (b - a).normalized()
        u = d.orthogonal().normalized()
        v = d.cross(u)
        lib.loft(p, "metal_galv", [[a + u * wa, a + v * wa, a - u * wa, a - v * wa], [b + u * wb, b + v * wb, b - u * wb, b - v * wb]])
    c, r = pts[-1], 0.010
    ball = [c + Vector((r, 0, 0)), c + Vector((0, r, 0)), c - Vector((r, 0, 0)), c - Vector((0, r, 0))]
    for i in range(4):
        for tip in (c + Vector((0, 0, r)), c - Vector((0, 0, r))):
            p.poly("paint_white" if i % 2 else "metal_galv", [ball[i], ball[(i + 1) % 4], tip], away_from=c)


def hat(name="SF_TrophyHat_01", antennae=False):
    """A sheet of kitchen foil pressed over the top of a head."""
    p = props_lib.Prop(name)
    foot(p)
    lib.loft(p, "office_dark", [[lib.pol(i * 30 - 90, r, z) for i in range(12)] for z, r, _ in HEAD[:3]])
    under = [(z - 0.006 if z > 0.21 else z, r - 0.007 if z > 0.21 else r, fwd) for z, r, fwd in HEAD[2:]]     # sunk where the foil covers it
    lib.loft(p, "office_dark", [[Vector((q.x, q.y * HEAD_DEEP - fwd, q.z)) for q in (lib.pol(i * 30 - 90, max(r, 0.004), z) for i in range(12))]
                           for z, r, fwd in under])
    for side in (-1, 1):      # plain ears, so that the form reads as a head
        ear = [Vector((side * (_head_radius(z) - 0.002), y, z)) for y, z in ((-0.004, 0.136), (0.013, 0.146), (0.017, 0.170), (0.002, 0.180),
                                                                           (-0.010, 0.162))]
        lib.loft(p, "office_dark", [ear, [q + Vector((side * 0.013, 0.003, 0)) for q in ear]])
    rng = random.Random(11)     # NOSONAR: seeded modelling variation, not security
    rows = _hat_rows(rng)
    shades = {c: bmesh.new() for c in dict.fromkeys(FOIL)}
    crown = Vector((0.004, -0.002, HAT_TOP))
    for k, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(HAT_SIDES):
            j = (i + 1) % HAT_SIDES
            tris = ((a[i], a[j], b[i]), (a[j], b[j], b[i])) if (i + k) % 3 else ((a[i], a[j], b[j]), (a[i], b[j], b[i]))
            for tri in tris:
                _foil(shades, rng, tri)
                if k == 0:      # the flared edge is seen from below too
                    _foil(shades, rng, [q * 0.985 + Vector((0, 0, 0.003)) for q in reversed(tri)])
    for i in range(HAT_SIDES):
        _foil(shades, rng, (rows[-1][i], rows[-1][(i + 1) % HAT_SIDES], crown))
    _twist(shades, rng)
    for color, bm in shades.items():
        put(p, bm, color)
    if antennae:
        for side in (-1, 1):
            _antenna(p, side)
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
