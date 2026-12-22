"""Who floats past: a waving astronaut, an astronaut in a red open sports car and a cow in a bubble."""

import importlib
from math import cos, pi, radians, sin
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

import common
import props_lib
import space_kit as kit
importlib.reload(kit)

COW = Path(__file__).resolve().parent.parent.parent / "site" / "models" / "GN_Cow_faceted_01.glb"
HOSE = "fabric_grey"


def visor(d):
    """A helmet's color: one curved gold pane across the front."""
    return kit.GOLD if -d.y > 0.5 and -0.42 < d.z < 0.55 else kit.SUIT


def helmet(p, at, size=1.0):
    x, y, z = at
    kit.globe(p, at, (0.23 * size, 0.23 * size, 0.23 * size), visor, n=12, rings=8)
    p.cyl(kit.SILVER, (x, y, z - 0.2 * size), 0.15 * size, 0.07, n=6)


def glove_hand(p, wrist, way):
    """A mitten with its thumb, past the wrist along `way`."""
    a, w = Vector(wrist), Vector(way).normalized()
    kit.tube(p, kit.SILVER, [tuple(a - w * 0.02), tuple(a + w * 0.03)], [0.085, 0.085], n=6, ends=False)
    kit.tube(p, kit.PALE, [tuple(a + w * 0.07), tuple(a + w * 0.17)], [0.07, 0.062], n=6)
    side = w.orthogonal().normalized()
    kit.tube(p, kit.PALE, [tuple(a + w * 0.08 + side * 0.05), tuple(a + w * 0.15 + side * 0.1)], [0.028, 0.024], n=4)


def astronaut(name):
    p = props_lib.Prop(name)
    p.loft_rings(kit.SUIT, [common.ring_z(z, 0, 0, hx, hy, n=10, p=2.5) for z, hx, hy in
                            ((-0.2, 0.19, 0.15), (-0.05, 0.22, 0.17), (0.15, 0.25, 0.19), (0.36, 0.29, 0.19), (0.47, 0.2, 0.15))])
    p.cyl(kit.SILVER, (0, 0, -0.04), 0.225, 0.05, n=10)
    p.box("fabric_blue", (0, -0.2, 0.2), (0.2, 0.08, 0.16))
    p.box("glow_red", (-0.05, -0.245, 0.23), (0.035, 0.015, 0.035))
    p.box(kit.PALE, (0, 0.29, 0.18), (0.48, 0.26, 0.66), taper=0.9)
    p.box(kit.SILVER, (0, 0.29, 0.54), (0.36, 0.2, 0.08))
    helmet(p, (0, -0.02, 0.7))
    for side in (-1, 1):
        kit.tube(p, HOSE, [(side * 0.18, 0.2, -0.08), (side * 0.34, 0.04, -0.06), (side * 0.22, -0.13, 0.03), (side * 0.09, -0.19, 0.14)],
                 [0.028] * 4, n=5, ends=False)
    # the legs drift with the knees bent, one more than the other
    for side, knee, ankle in ((-1, (-0.23, -0.27, -0.5), (-0.26, -0.08, -0.84)), (1, (0.22, -0.14, -0.55), (0.3, 0.14, -0.86))):
        kit.tube(p, kit.SUIT, [(side * 0.12, 0, -0.18), knee], [0.125, 0.1], n=6)
        kit.tube(p, kit.SUIT, [knee, ankle], [0.1, 0.085], n=6)
        heel = Vector(ankle)
        kit.tube(p, kit.DARK, [tuple(heel + Vector((0, 0.02, -0.1))), tuple(heel + Vector((0, -0.15, -0.12)))], [0.1, 0.085], n=6)
        kit.tube(p, kit.SILVER, [tuple(heel + Vector((0, 0.01, -0.01))), tuple(heel + Vector((0, 0.015, -0.07)))], [0.095, 0.095], n=6, ends=False)
    kit.tube(p, kit.SUIT, [(-0.26, 0, 0.34), (-0.48, -0.03, 0.08)], [0.11, 0.09], n=6)
    kit.tube(p, kit.SUIT, [(-0.48, -0.03, 0.08), (-0.55, -0.22, -0.1)], [0.09, 0.078], n=6)
    glove_hand(p, (-0.56, -0.25, -0.13), (-0.25, -0.65, -0.7))
    elbow = (0.62, -0.02, 0.36)
    kit.tube(p, kit.SUIT, [(0.26, 0, 0.34), elbow], [0.11, 0.09], n=6)
    with kit.part(p, "Arm_R", elbow, axis="y", limit=45.0):
        kit.tube(p, kit.SUIT, [elbow, (0.72, -0.04, 0.74)], [0.092, 0.078], n=6)
        glove_hand(p, (0.73, -0.04, 0.8), (0.18, 0, 1))
    return p.finish()


BODY_ROWS = ((-2.05, 0.55, -0.2, 0.02), (-1.9, 0.76, -0.28, 0.13), (-1.5, 0.87, -0.32, 0.24), (-1.0, 0.9, -0.33, 0.3), (-0.55, 0.88, -0.33, 0.31))
TAIL_ROWS = ((0.82, 0.9, -0.33, 0.33), (1.25, 0.92, -0.32, 0.36), (1.7, 0.86, -0.28, 0.28), (2.0, 0.64, -0.18, 0.13))


def car_ring(row):
    y, half, low, high = row
    return [Vector((x, y, z)) for x, z in ((-half * 0.8, low), (half * 0.8, low), (half, low + 0.16), (half * 0.95, high - 0.08), (half * 0.7, high),
                                           (-half * 0.7, high), (-half * 0.95, high - 0.08), (-half, low + 0.16))]


def car_body(p):
    """A rounded open two-seater: the nose and hood, low sides about the cockpit and a rear deck."""
    red = "cloth_red"
    p.loft_rings(red, [car_ring(r) for r in BODY_ROWS])
    p.loft_rings(red, [car_ring(r) for r in TAIL_ROWS])
    p.box(kit.DARK, (0, 0.13, -0.27), (1.56, 1.45, 0.12))
    for side in (-1, 1):
        p.box(red, (side * 0.79, 0.13, -0.08), (0.17, 1.42, 0.46))
        p.box(kit.SILVER, (side * 0.79, 0.13, 0.16), (0.19, 1.3, 0.03))
        for y in (-1.3, 1.3):
            p.cyl("rubber", (side * 0.86, y, -0.3), 0.38, 0.28, n=10, axis="x")
            p.cyl(kit.SILVER, (side * 1.01, y, -0.3), 0.22, 0.05, n=6, axis="x")
    p.box(kit.DARK, (0, -0.5, 0.17), (1.42, 0.14, 0.2))
    kit.tube(p, kit.SILVER, [(-0.76, -0.55, 0.27), (-0.66, -0.32, 0.72), (0.66, -0.32, 0.72), (0.76, -0.55, 0.27)], [0.035] * 4, n=4, ends=False)
    for y in (-2.04, 2.0):
        p.box(kit.SILVER, (0, y, -0.14), (1.0, 0.08, 0.08))


LEATHER = "leather_brown"


def seat(p, x):
    p.box(LEATHER, (x, 0.25, -0.1), (0.52, 0.55, 0.14))
    p.box(LEATHER, (x, 0.64, 0.2), (0.5, 0.14, 0.72), rot=(-12, 0, 0))
    p.box(LEATHER, (x, 0.74, 0.62), (0.26, 0.12, 0.18), rot=(-12, 0, 0))


def driver(p):
    """The astronaut at the wheel, the left arm resting along the door."""
    x = -0.38
    p.loft_rings(kit.SUIT, [common.ring_z(z, x, y, hx, hy, n=8, p=2.5) for z, y, hx, hy in
                            ((-0.05, 0.38, 0.17, 0.14), (0.25, 0.42, 0.21, 0.16), (0.52, 0.47, 0.23, 0.15), (0.63, 0.48, 0.14, 0.11))])
    kit.globe(p, (x, 0.42, 0.84), (0.23, 0.23, 0.23), visor, n=10, rings=6)
    for side in (-1, 1):
        knee = (x + side * 0.17, -0.12, 0.1)
        kit.tube(p, kit.SUIT, [(x + side * 0.11, 0.34, -0.02), knee], [0.1, 0.085], n=5)
    kit.tube(p, kit.SUIT, [(x + 0.23, 0.45, 0.48), (x + 0.3, 0.16, 0.28), (x + 0.11, -0.16, 0.38)], [0.085, 0.075, 0.062], n=5)
    kit.tube(p, kit.SUIT, [(x - 0.23, 0.45, 0.48), (-0.8, 0.3, 0.26), (-0.82, -0.06, 0.24)], [0.085, 0.078, 0.065], n=5)
    for wrist in ((x + 0.09, -0.19, 0.39), (-0.82, -0.13, 0.245)):
        kit.tube(p, kit.PALE, [wrist, (wrist[0] - 0.01, wrist[1] - 0.09, wrist[2])], [0.062, 0.055], n=5)


def car_astronaut(name):
    p = props_lib.Prop(name)
    car_body(p)
    for x in (-0.38, 0.38):
        seat(p, x)
    around = [(-0.38 + 0.19 * cos(k * pi / 4), -0.3, 0.33 + 0.19 * sin(k * pi / 4)) for k in range(9)]
    kit.tube(p, kit.BLACK, around, [0.025] * 9, n=4, ends=False)
    kit.tube(p, kit.BLACK, [(-0.57, -0.3, 0.33), (-0.19, -0.3, 0.33)], [0.02, 0.02], n=4, ends=False)
    kit.tube(p, kit.DARK, [(-0.38, -0.3, 0.33), (-0.38, -0.48, 0.18)], [0.035, 0.035], n=6, ends=False)
    driver(p)
    for side, role in ((-1, "Lamp_Head_L"), (1, "Lamp_Head_R")):
        with kit.lamp(p, role, (side * 0.5, -1.93, 0.05)):
            kit.globe(p, (side * 0.5, -1.9, 0.07), (0.15, 0.13, 0.1), lambda d: "glow_white", n=8, rings=4)
    made = p.finish()
    kit.unlist(name)
    return made


# the cow adrift: bone, the world axis it turns about, degrees
ADRIFT = (("Neck1", "z", 22), ("Neck2", "z", 16), ("Head", "z", 22), ("Head", "y", 14),
          ("FrontUpper_L", "x", -32), ("FrontUpper_L", "y", 16), ("FrontLower_L", "x", 28), ("FrontUpper_R", "x", -12), ("FrontUpper_R", "y", -20),
          ("HindUpper_L", "x", 26), ("HindUpper_L", "y", 18), ("HindUpper_R", "x", 40), ("HindUpper_R", "y", -14), ("HindLower_R", "x", -30),
          ("Tail1", "x", 30), ("Tail2", "y", 25))


def turn_bone(rig, name, axis, degrees):
    """Turn a posed bone about its own head, around a world axis."""
    bone = rig.pose.bones[name]
    at = rig.matrix_world @ bone.head
    spin = Matrix.Translation(at) @ Matrix.Rotation(radians(degrees), 4, axis.upper()) @ Matrix.Translation(-at)
    bone.matrix = rig.matrix_world.inverted() @ spin @ rig.matrix_world @ bone.matrix
    bpy.context.view_layer.update()


def posed_cow():
    """The library's cow posed as if floating, its skeleton dropped: its mesh, doubles welded."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(COW))
    new = [o for o in bpy.data.objects if o not in before]
    rig = next(o for o in new if o.type == "ARMATURE")
    cow = max((o for o in new if o.type == "MESH"), key=lambda o: len(o.data.vertices))
    rig.animation_data_clear()
    for bone in rig.pose.bones:
        bone.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    for name, axis, degrees in ADRIFT:
        turn_bone(rig, name, axis, degrees)
    posed = bpy.data.meshes.new_from_object(cow.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    posed.transform(cow.matrix_world)
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)
    bm = bmesh.new()
    bm.from_mesh(posed)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.to_mesh(posed)
    bm.free()
    return posed


def drop_slivers(mesh):
    """The reducing leaves slivers that the GLB export drops: take them out here."""
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges)
    bm.to_mesh(mesh)
    bm.free()
    mesh.validate()


def adrift_cow(triangles):
    """The posed cow as an object of about `triangles`."""
    posed = posed_cow()
    out = bpy.data.objects.new("Cow", posed)
    bpy.context.scene.collection.objects.link(out)
    mod = out.modifiers.new("thin", "DECIMATE")
    mod.ratio = min(1.0, triangles / sum(len(f.vertices) - 2 for f in posed.polygons))
    bpy.context.view_layer.objects.active = out
    bpy.ops.object.modifier_apply(modifier=mod.name)
    drop_slivers(out.data)
    corners = [v.co for v in out.data.vertices]
    mid = Vector(tuple((min(c[i] for c in corners) + max(c[i] for c in corners)) / 2 for i in range(3)))
    out.data.transform(Matrix.Translation(-mid))
    return out


# the arcs of light on the bubble: (from, to) in degrees round the circle facing the best view, and the thickest radius
GLEAMS = ((95, 175, 0.06), (190, 205, 0.04), (-60, -15, 0.045), (20, 50, 0.025))


def gleam(p, span, thick, radius=1.75):
    """One curved stroke of light on the bubble's rim, tapered to both ends."""
    face = Vector((0.55, -0.82, 0.15)).normalized()
    right = Vector((0, 0, 1)).cross(face).normalized()
    up = face.cross(right)
    steps = 7
    turns = [radians(span[0] + (span[1] - span[0]) * k / (steps - 1)) for k in range(steps)]
    points = [tuple((right * cos(a) + up * sin(a)) * radius) for a in turns]
    radii = [thick * max(0.2, sin(pi * k / (steps - 1))) for k in range(steps)]
    kit.tube(p, "clear_white", points, radii, n=5, ends=False)


def cow_bubble(name):
    """The bubble is drawn by the light on it alone, so that the cow shows at any size."""
    p = props_lib.Prop(name)
    for low, high, thick in GLEAMS:
        gleam(p, (low, high), thick)
    obj, coll = p.finish()
    cow = adrift_cow(700)
    cow.name = "Cow"
    for c in list(cow.users_collection):
        c.objects.unlink(cow)
    coll.objects.link(cow)
    cow.parent = obj
    turn = {"kind": "spin", "axis": "z", "pivot": [0.0, 0.0, 0.0], "limit": 360.0, "rest": 0.0}     # the game may tumble the cow
    props_lib.INTERACTIONS[name] = {"parts": {"Cow": turn}, "slots": {}}
    return obj, coll
