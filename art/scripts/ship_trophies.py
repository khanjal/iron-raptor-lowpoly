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
COW_LONG = 0.114         # nose to tail, small enough to hang inside the beam
COW_AT = 0.180           # height of its middle
COW_FLAT = radians(38)   # facets of one colour that bend less than this become one
TINY = 0.0085            # parts of the cow smaller than this become plain stones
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
        if max(h - l for h, l in zip(hi, lo)) >= TINY:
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


def cow(name="SF_TrophyCow_01"):
    p = props_lib.Prop(name)
    foot(p)
    lib.disc(p, "clear_green", 0.047, 0.029, 0.034)                                        # the pool of light, inside the ring
    lib.tube(p, "clear_green", [[lib.pol(i * 30, r, z) for i in range(12)] for r, z in ((0.066, 0.032), (0.046, 0.322))])
    lib.hoop(p, METAL, 0.040, 0.058, 0.320, 0.338)                                         # where the light comes from
    for color, pts in library_cow():
        bm = p._bm(color)
        bm.faces.new([bm.verts.new(q + Vector((0, 0, COW_AT))) for q in pts])
    return p


def _cone_row(rng, row, n):
    """One crinkled ring of the foil cone, square to the cone's middle line (which bends over at the tip)."""
    z, r, shift, tilt = CONE[row]
    lean = Matrix.Rotation(radians(tilt), 3, "Y")
    out = []
    for i in range(n):
        fold = 1.05 if (i + row) % 2 else 0.95
        a = i * 360 / n + rng.uniform(-4, 4)
        rough = rng.uniform(-0.004, 0.004) if row < 3 else 0.0
        out.append(lean @ lib.pol(a, r * fold, rough) + Vector((shift, 0, z)))
    return out


def hat(name="SF_TrophyHat_01"):
    p = props_lib.Prop(name)
    foot(p)
    # a dark dressmaker's stand: turned post, neck, a plain egg of a head
    props_lib.lathe(p, "rubber", [(0.030, 0.030), (0.045, 0.012), (0.075, 0.010), (0.085, 0.022), (0.098, 0.022), (0.110, 0.038),
                                  (0.135, 0.052), (0.170, 0.053), (0.200, 0.040), (0.218, 0.026), (0.228, 0.008)], n=10)
    rng = random.Random(7)     # NOSONAR: seeded modelling variation, not security
    n = 14
    rows = [_cone_row(rng, k, n) for k in range(len(CONE))]
    shades = {c: bmesh.new() for c in ("metal_galv", "office_grey", "paint_white")}
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            quad = (a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])
            for tri in ((quad[0], quad[1], quad[2]), (quad[0], quad[2], quad[3])):
                bm = shades[rng.choice(("metal_galv", "metal_galv", "metal_galv", "office_grey", "paint_white"))]
                bm.faces.new([bm.verts.new(q) for q in tri])
    tip = shades["metal_galv"]
    tip.faces.new([tip.verts.new(q) for q in rows[-1]])
    for color, bm in shades.items():
        put(p, bm, color)
    # the brim: the foil's edge turned out and up, in the rank's metal
    brim = rows[0]
    out = [Vector((q.x * 1.22, q.y * 1.22, q.z + 0.002)) for q in brim]
    lip = [Vector((q.x * 1.27, q.y * 1.27, q.z + 0.016)) for q in brim]
    lib.tube(p, METAL, [lip, out, brim])
    return p


# the foil cone's rows: height, radius, how far the middle has moved over, how far it leans (degrees)
CONE = ((0.166, 0.065, 0.000, 0), (0.200, 0.050, 0.000, 0), (0.234, 0.037, 0.001, 0), (0.266, 0.025, 0.004, 10), (0.291, 0.015, 0.013, 35),
        (0.304, 0.008, 0.028, 65), (0.305, 0.002, 0.045, 95))
COB = ((0.060, 0.022), (0.095, 0.042), (0.150, 0.052), (0.210, 0.051), (0.265, 0.043), (0.310, 0.029), (0.340, 0.004))


def _cob_radius(z):
    for (z0, r0), (z1, r1) in zip(COB, COB[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return 0.004


def corn(name="SF_TrophyCorn_01"):
    p = props_lib.Prop(name)
    foot(p, 8)
    props_lib.lathe(p, DARK, [(0.028, 0.030), (0.068, 0.018)], n=6)
    # one faceted cob: six columns and six rows of flat kernels, parted by shallow grooves
    levels = [(0.060, 0.9)]
    for row in range(6):
        z0 = 0.076 + row * 0.041
        levels += [(z0, 0.82), (z0 + 0.016, 1.02)]
    levels += [(0.340, 0.6)]
    lib.loft(p, METAL, [[lib.pol(i * 30 - 90, _cob_radius(z) * f * (0.80 if i % 2 else 1.0), z) for i in range(12)] for z, f in levels])
    for turn, tall, lean in ((5, 0.285, 14), (175, 0.245, -16), (95, 0.215, 8)):      # thin curved husk leaves, open to the front
        path = [(0.012, 0.052, 0.022), (0.066, 0.084, 0.054), (0.068, 0.140, 0.064), (0.070, tall - 0.040, 0.036), (0.098, tall, 0.004)]
        rings = []
        for j, (r, z, w) in enumerate(path):
            a = turn + lean * j / 4
            side = lib.pol(a + 90, 1)
            mid = lib.pol(a, r, z)
            edge = lib.pol(a, 0.010)
            rings.append([mid - side * (w / 2) - edge, mid, mid + side * (w / 2) - edge, mid - lib.pol(a, 0.012)])
        lib.loft(p, METAL, rings)
    return p


BUILDERS = (cow, hat, corn)


def run():
    for build in BUILDERS:
        prop = build()
        obj, coll = prop.finish()
        print(common.stats(obj))
        common.export_fbx(coll, f"Assets/Art/Global/SciFi/{prop.name}.fbx")


if __name__ == "__main__":
    run()
