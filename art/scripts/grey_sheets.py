"""Draws the Greys' concept pictures: each design from the front, side, back and close on the head, and the row beside GP_Grey_01 and GP_Farmer_01, in day
light, as black outlines and by night, all standing as the shared Idle clip has them.

    python art/scripts/grey_sheets.py [out folder] [worker,elder...|row|moves] [scheme 0 or 1] [bare]"""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import fresh_people
import gp_clips
import grey_cast
import kit_people

ROOT = Path(__file__).resolve().parents[2]
TALL = 900
VIEWS = {"three": (-.50, -1.0, .16), "front": (0, -1.0, .04), "side": (-1.0, 0, .03), "back": (.25, 1.0, .10)}


def light(name, kind, energy, way, colour, size=.2):
    data = bpy.data.lights.new(name, kind)
    data.energy, data.color = energy, colour
    if kind == "SUN":
        data.angle = size
    lamp = bpy.data.objects.new(name, data)
    lamp.rotation_euler = (-Vector(way)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(lamp)
    return lamp


def stage(night=False):
    """The lights: a soft day (key from the front left, fill, rim) or a night (a blue moon behind, a warm window from one side)."""
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 8
    scene.view_settings.view_transform = "Standard"
    for lamp in [o for o in scene.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(lamp, do_unlink=True)
    world = scene.world or bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    back = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    if night:
        back.inputs[0].default_value, back.inputs[1].default_value = (.010, .016, .034, 1), 1.0
        light("Moon", "SUN", 1.6, (.6, .7, 1.0), (.45, .62, 1.0))
        light("Sky", "SUN", .34, (-.4, -1.0, .9), (.45, .60, 1.0))
        light("Window", "SUN", .55, (-1.0, -.35, .12), (1.0, .62, .28))
    else:
        back.inputs[0].default_value, back.inputs[1].default_value = (.30, .32, .35, 1), 1.0
        light("Key", "SUN", 2.6, (-.65, -1.0, 1.1), (1.0, .97, .92))
        light("Fill", "SUN", .55, (1.0, -.7, .3), (.85, .92, 1.0))
        light("Rim", "SUN", .9, (.5, 1.0, .8), (1.0, 1.0, 1.0))


def pose(rig, clip="Idle", t=0.0):
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    gp_clips.reset(rig)
    gp_clips.REST_LOW = gp_clips.lowest_foot(rig)
    if clip:
        gp_clips.CLIPS[clip][0](rig, t)
    bpy.ops.object.mode_set(mode="OBJECT")


def drawn(objs):
    graph = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in objs:
        if o.type == "MESH":
            seen = o.evaluated_get(graph)
            pts += [seen.matrix_world @ v.co for v in seen.data.vertices]
    return pts


def shoot(path, pts, way, wide, tall, margin=1.04):
    """A picture straight along `way`, the points filling it (an orthographic camera: sizes compare)."""
    scene = bpy.context.scene
    data = bpy.data.cameras.new("Cam")
    data.type = "ORTHO"
    cam = bpy.data.objects.new("Cam", data)
    scene.collection.objects.link(cam)
    d = Vector(way).normalized()
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    turn = cam.rotation_euler.to_matrix()
    right, up = turn @ Vector((1, 0, 0)), turn @ Vector((0, 1, 0))
    a, b = [p.dot(right) for p in pts], [p.dot(up) for p in pts]
    w, h = max(a) - min(a), max(b) - min(b)
    if wide is None:
        wide = int(tall * w / h) + 40
    data.ortho_scale = max(h * margin * max(1.0, wide / tall), w * margin * max(1.0, tall / wide))
    mid = sum(pts, Vector()) / len(pts)
    cam.location = right * (max(a) + min(a)) / 2 + up * (max(b) + min(b)) / 2 + d * (mid.dot(d) + 10)
    data.clip_end = 60
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = wide, tall, 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(path.resolve())
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    common.configure(reset=True, out=str(ROOT / "out"), glb=str(ROOT / "out" / "grey" / "glb"), formats="glb")


def one(out, key, scheme, dressed):
    fresh()
    coll = common.fresh_collection(key)
    mesh, rig, scale = grey_cast.draw(key, coll, scheme, dressed)
    meshes = [mesh]
    mesh.data.calc_loop_triangles()
    print("FACTS", key, f"scale {scale:.3f} triangles {len(mesh.data.loop_triangles)}", flush=True)
    pose(rig)
    stage()
    pts = drawn(meshes)
    tag = f"{key}_{scheme}" + ("" if dressed else "_bare")
    for view, way in VIEWS.items():
        shoot(out / f"{tag}_{view}.png", pts, way, None, TALL)
    low = (grey_cast.FORMS[key]["head"]["place"][1] - .07) * scale
    head = [p for p in pts if p.z > low and abs(p.x) < .30 * scale]
    for view, way in {"hfront": VIEWS["front"], "hside": VIEWS["side"], "hthree": VIEWS["three"], "hback": (.7, 1.0, .1)}.items():
        shoot(out / f"{tag}_{view}.png", head, way, TALL, TALL, 1.02)
    hand = [p for p in pts if p.x > .20 * scale and .60 * scale < p.z < .98 * scale]
    if hand:
        shoot(out / f"{tag}_hand.png", hand, (.8, -1.0, .1), TALL, TALL)


def black(meshes):
    ink = bpy.data.materials.new("Ink")
    ink.use_nodes = True
    ink.node_tree.nodes.clear()
    glow = ink.node_tree.nodes.new("ShaderNodeEmission")
    glow.inputs[0].default_value = (0, 0, 0, 1)
    ink.node_tree.links.new(glow.outputs[0], ink.node_tree.nodes.new("ShaderNodeOutputMaterial").inputs[0])
    for mesh in meshes:
        for slot in mesh.material_slots:
            slot.material = ink


def row(out, scheme, dressed=True):
    """Everyone side by side; also one by one for the small pictures."""
    fresh()
    order = ["GREY01", *grey_cast.FORMS, "FARMER"]
    groups, x = {}, 0.0
    for key in order:
        coll = common.fresh_collection(key)
        if key == "GREY01":
            rig = fresh_people.assemble("grey", coll)[1]
        elif key == "FARMER":
            rig = kit_people.build_into("farmer", coll)
        else:
            rig = grey_cast.draw(key, coll, scheme, dressed)[1]
        pose(rig)
        rig.location.x = x
        x += .92
        bpy.context.view_layer.update()
        groups[key] = [o for o in coll.all_objects if o.type == "MESH"]
    everyone = [m for ms in groups.values() for m in ms]
    ways = {"day": (-.50, -1.0, .10), "night": (-.42, -1.0, .10)}
    for name, way in ways.items():
        stage(night=name == "night")
        shoot(out / f"row_{scheme}{'' if dressed else '_bare'}_{name}.png", drawn(everyone), way, None, 1300)
        singles(out, groups, everyone, f"{scheme}{'' if dressed else '_bare'}_{name}", way)
    black(everyone)
    back = next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == "BACKGROUND")
    back.inputs[0].default_value = (1, 1, 1, 1)
    singles(out, groups, everyone, f"{scheme}{'' if dressed else '_bare'}_ink", ways["day"])


def moves(out, scheme):
    """How the shared clips sit on them: a stride, a run, a load in both arms, a seat and the crouches."""
    for clip, t in (("Walk", .0), ("Run", .25), ("Carry", .0), ("Sit", .0), ("Crouch", .0), ("CrouchWalk", .0), ("CrouchCarry", .0)):
        fresh()
        meshes, x = [], 0.0
        for key in grey_cast.FORMS:
            coll = common.fresh_collection(key)
            mesh, rig, _scale = grey_cast.draw(key, coll, scheme)
            pose(rig, clip, t)
            rig.location.x = x
            x += 1.0
            meshes.append(mesh)
        bpy.context.view_layer.update()
        stage()
        shoot(out / f"moves_{clip}.png", drawn(meshes), (-.75, -1.0, .16), None, TALL)


def singles(out, groups, everyone, tag, way):
    for key, meshes in groups.items():
        for m in everyone:
            m.hide_render = m not in meshes
        pts = drawn(meshes)
        middle = sum((p.x for p in pts)) / len(pts)
        frame = [*pts, Vector((middle, 0, 0)), Vector((middle, 0, 1.86))]          # all at one scale, so that height counts
        shoot(out / f"small_{key}_{tag}.png", frame, way, 256, 256)
    for m in everyone:
        m.hide_render = False


if __name__ == "__main__":
    folder = (ROOT / (sys.argv[1] if len(sys.argv) > 1 else "out/grey")).resolve()
    if not folder.is_relative_to((ROOT / "out").resolve()):
        raise SystemExit("the pictures go into a folder in out/")
    folder.mkdir(parents=True, exist_ok=True)
    who = sys.argv[2].split(",") if len(sys.argv) > 2 else [*grey_cast.FORMS, "row"]
    number = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    for name in who:
        if name == "row":
            row(folder, number, "bare" not in sys.argv)
        elif name == "moves":
            moves(folder, number)
        else:
            one(folder, name, number, "bare" not in sys.argv)
