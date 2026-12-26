"""Render the clips of a GLB as film strips to look at: one PNG per clip and view, eight frames in a 4 x 2 montage, over a checker floor at z = 0.

Run headless:  python art/scripts/film_strip.py file.glb outdir [--clips Run,Attack] [--size 480] [--views side,angle] [--frames 8] [--single T] [--engine cycles]

Writes <outdir>/<id>_<clip>_<view>.png. Frames run left to right, top to bottom, numbered from 0: a loop shows t = k / frames, a one-shot t = k /
(frames - 1) so its last pose shows. The camera (orthographic) is the same for every frame of a clip. "side" looks from the model's left, a little
above; "angle" is a 3/4 view of its front and left; "front" looks at its face. --single T renders one 900 px picture at time T (0..1) per clip and view instead
(<id>_<clip>_<view>_t<T>.png). Pictures are Workbench ones (they need a graphics card or a software OpenGL); --engine cycles renders on the processor with a sun. A floor square is about a quarter of the model's length; its size is printed.
"""

import argparse
import math
import shutil
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import catalog

FPS = 60                                     # common.GLB_FPS: the importer places key times on this frame rate
VIEWS = {"side": (1.0, 0.0, 0.08), "angle": (0.65, -1.0, 0.38), "front": (0.0, -1.0, 0.08)}        # the direction from the model to the camera (+X is its left, -Y its front)
FLOOR_TONES = ((0.80, 0.82, 0.76, 1.0), (0.52, 0.58, 0.52, 1.0))
BACKGROUND = (0.36, 0.44, 0.56)
EXPOSURE = 0.6                               # the studio light alone is dim
FILL = 1.08                                  # the frame is this much wider than what it must hold
COLUMNS = 4
GUTTER = 4
CYCLES_SAMPLES = 32
SUN_ENERGY, SUN_TURN = 3.0, (math.radians(45), 0.0, math.radians(30))
FRAME_FILE = "frame.png"
SINGLE_SIZE = 900
DIGITS = ("111101101101111", "010110010010111", "111001111100111", "111001111001111", "101101111001001",
          "111100111001111", "111100111101111", "111001001001001", "111101111101111", "111101111001111")


def load(path):
    """An empty scene holding the GLB, at FPS; returns its armatures."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = FPS
    bpy.ops.import_scene.gltf(filepath=str(path))
    rigs = [o for o in bpy.context.scene.objects if o.type == "ARMATURE"]
    shapes = [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.find_armature() and o.parent is None]
    for o in shapes:
        bpy.data.objects.remove(o)                    # the importer's bone shape
    return rigs


def clips_of(rig):
    """{clip name: (action, slot)} from the NLA tracks the importer made."""
    return {t.name: (t.strips[0].action, t.strips[0].action_slot) for t in rig.animation_data.nla_tracks}


def _drive(keys, clip):
    """Have a mesh's shape keys move as the clip has them, and rest at 0 where it does not (left alone, every clip's track plays at once)."""
    for block in keys.key_blocks:
        block.value = 0.0
    ad = keys.animation_data
    if not ad:
        return
    own = next((t.strips[0] for t in ad.nla_tracks if t.name == clip), None)
    for track in ad.nla_tracks:
        track.mute = True
    ad.action = own.action if own else None
    if own:
        ad.action_slot = own.action_slot


def play(rig, clip):
    """Make the clip the only thing that moves the rig and its meshes' shape keys (the pressed seat); returns its (first, last) frame."""
    for obj in rig.children_recursive:
        keys = obj.data.shape_keys if obj.type == "MESH" else None
        if keys:
            _drive(keys, clip)
    action, slot = clips_of(rig)[clip]
    ad = rig.animation_data
    for track in ad.nla_tracks:
        track.mute = True
    for pb in rig.pose.bones:
        pb.matrix_basis.identity()
    ad.action = action
    ad.action_slot = slot
    return tuple(action.frame_range)


def pose_at(span, t):
    frame = span[0] + (span[1] - span[0]) * t
    bpy.context.scene.frame_set(int(frame), subframe=frame - int(frame))
    bpy.context.view_layer.update()


def vertices():
    """The evaluated world vertices of every mesh, (n, 3)."""
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and not o.get("floor"):
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            co = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get("co", co)
            m = np.array(ev.matrix_world)
            out.append(co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3])
            ev.to_mesh_clear()
    return np.concatenate(out)


def round_size(x):
    """The nearest 1, 2 or 5 times a power of ten."""
    base = 10.0 ** math.floor(math.log10(x))
    return min((base * s for s in (1, 2, 5, 10)), key=lambda v: abs(math.log(v / x)))


def checker(cell, reach):
    """A floor of squares of side `cell` covering +-reach."""
    n = int(math.ceil(reach / cell))
    mats = []
    for i, tone in enumerate(FLOOR_TONES):
        mat = bpy.data.materials.new(f"floor{i}")
        mat.diffuse_color = tone                              # what Workbench shows; Cycles reads the shader
        for node in mat.node_tree.nodes if mat.node_tree else ():
            if node.type == "BSDF_PRINCIPLED":
                node.inputs["Base Color"].default_value = tone
        mats.append(mat)
    verts, faces, tones = [], [], []
    for i in range(-n, n):
        for j in range(-n, n):
            k = len(verts)
            verts += [((i + a) * cell, (j + b) * cell, -cell * 0.002) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
            faces.append((k, k + 1, k + 2, k + 3))
            tones.append((i + j) % 2)
    mesh = bpy.data.meshes.new("floor")
    mesh.from_pydata(verts, [], faces)
    for mat in mats:
        mesh.materials.append(mat)
    mesh.polygons.foreach_set("material_index", tones)
    floor = bpy.data.objects.new("floor", mesh)
    floor["floor"] = True
    bpy.context.scene.collection.objects.link(floor)


def studio(size):
    """Workbench with the palette texture, studio light, plain colours; returns the camera."""
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "TEXTURE"
    scene.view_settings.view_transform = "Standard"       # the palette's own colours (the default, AgX, washes them out)
    scene.view_settings.exposure = EXPOSURE
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.image_settings.file_format = "PNG"
    scene.world = bpy.data.worlds.new("sky")
    scene.world.color = BACKGROUND
    data = bpy.data.cameras.new("cam")
    data.type = "ORTHO"
    cam = bpy.data.objects.new("cam", data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam


def use_cycles(scene):
    """The same scene rendered on the processor: a sun, and the sky colour as the light from all round."""
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = CYCLES_SAMPLES
    scene.view_settings.exposure = 0.0
    for node in scene.world.node_tree.nodes:
        if node.type == "BACKGROUND":
            node.inputs["Color"].default_value = (*BACKGROUND, 1.0)
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = SUN_ENERGY
    lamp = bpy.data.objects.new("sun", sun)
    lamp.rotation_euler = SUN_TURN
    scene.collection.objects.link(lamp)


def frame_camera(cam, points, direction):
    """Point the orthographic camera along -direction so that every point is in the picture."""
    back = Vector(direction).normalized()
    turn = back.to_track_quat("Z", "Y")
    axes = np.array(turn.to_matrix())                     # columns: right, up, back
    seen = points @ axes
    lo, hi = seen.min(axis=0), seen.max(axis=0)
    centre = axes @ ((lo + hi) / 2)
    width = max(hi[0] - lo[0], hi[1] - lo[1]) * FILL
    far = float(np.linalg.norm(hi - lo)) * 4
    cam.rotation_euler = turn.to_euler()
    cam.location = Vector(centre) + back * far
    cam.data.ortho_scale = width
    cam.data.clip_start, cam.data.clip_end = far * 0.01, far * 4


def render(path):
    """The current view as an (h, w, 4) array, bottom row first."""
    bpy.context.scene.render.filepath = str(path.resolve())
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(str(path), check_existing=False)
    w, h = img.size
    pixels = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(pixels)
    bpy.data.images.remove(img)
    return pixels.reshape(h, w, 4).copy()


def number(picture, n):
    """Draw n in the top left corner."""
    scale = max(2, picture.shape[0] // 96)
    top = picture.shape[0] - scale
    for place, char in enumerate(str(n)):
        for i, bit in enumerate(DIGITS[int(char)]):
            if bit == "1":
                x = scale * (2 + place * 4 + i % 3)
                y = top - scale * (2 + i // 3)
                picture[y:y + scale, x:x + scale] = (0.0, 0.0, 0.0, 1.0)


def montage(pictures, path):
    """Save the pictures left to right, top to bottom, COLUMNS across."""
    h, w = pictures[0].shape[:2]
    rows = math.ceil(len(pictures) / COLUMNS)
    height, width = rows * h + (rows - 1) * GUTTER, COLUMNS * w + (COLUMNS - 1) * GUTTER
    sheet = np.zeros((height, width, 4), np.float32)
    sheet[:, :] = (0.1, 0.1, 0.1, 1.0)
    for k, picture in enumerate(pictures):
        row, col = divmod(k, COLUMNS)
        y = height - (row + 1) * h - row * GUTTER
        x = col * (w + GUTTER)
        sheet[y:y + h, x:x + w] = picture
    img = bpy.data.images.new("sheet", width, height, alpha=True)
    img.pixels.foreach_set(sheet.ravel())
    img.filepath_raw = str(path)
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def times(clip, frames):
    if clip in catalog.ONE_SHOT_CLIPS:
        return [k / (frames - 1) for k in range(frames)]
    return [k / frames for k in range(frames)]


def framed(spans, clip, frames):
    """Every vertex of the clip's sampled poses, and the floor under them (so that contact shows)."""
    points = []
    for t in times(clip, frames):
        pose_at(spans[0], t)
        points.append(vertices())
    points = np.concatenate(points)
    return np.concatenate([points, points * (1, 1, 0)])


def strip(span, ts, out, temp):
    """The montage of the poses at times ts."""
    pictures = []
    for k, t in enumerate(ts):
        pose_at(span, t)
        pictures.append(render(temp / FRAME_FILE))
        number(pictures[-1], k)
    montage(pictures, out)


def strips(rigs, cam, args, temp):
    """Render every asked clip and view."""
    model = Path(args.glb).stem
    for clip in args.clips or list(clips_of(rigs[0])):
        spans = [play(rig, clip) for rig in rigs]
        points = framed(spans, clip, args.frames)
        for view in args.views:
            frame_camera(cam, points, VIEWS[view])
            if args.single is None:
                out = args.outdir / f"{model}_{clip}_{view}.png"
                strip(spans[0], times(clip, args.frames), out, temp)
            else:
                out = args.outdir / f"{model}_{clip}_{view}_t{args.single:.2f}.png"
                pose_at(spans[0], args.single)
                render(temp / FRAME_FILE)
                shutil.copyfile(temp / FRAME_FILE, out)
            print("WROTE", out)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("glb", type=Path)
    ap.add_argument("outdir", type=Path)
    ap.add_argument("--clips", type=lambda s: s.split(","))
    ap.add_argument("--size", type=int, default=480)
    ap.add_argument("--views", type=lambda s: s.split(","), default=["side", "angle"])
    ap.add_argument("--frames", type=int, default=8)
    ap.add_argument("--single", type=float)
    ap.add_argument("--engine", choices=["workbench", "cycles"], default="workbench")
    args = ap.parse_args(argv)
    args.outdir = args.outdir.resolve()
    args.outdir.mkdir(parents=True, exist_ok=True)
    rigs = load(args.glb.resolve())
    rest = vertices()
    length = float(max(np.ptp(rest[:, 1]), np.ptp(rest[:, 2])))
    cell = round_size(length / 4)
    checker(cell, length * 6)
    cam = studio(SINGLE_SIZE if args.single is not None else args.size)
    if args.engine == "cycles":
        use_cycles(bpy.context.scene)
    print(f"FLOOR squares are {cell:g} m")
    with tempfile.TemporaryDirectory() as temp:
        strips(rigs, cam, args, Path(temp))


if __name__ == "__main__":
    main(sys.argv[1:])
