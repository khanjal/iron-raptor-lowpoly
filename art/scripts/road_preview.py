"""Render contact sheets of exported roadside GLBs.

Run: python art/scripts/road_preview.py [--name NAME] id ...; writes out/road/sheets/NAME.png.
One id gives six views in a 3 x 2 grid; several give a row of four views each.
"""

import json
import os
import sys
from math import cos, radians, sin
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

_HERE = Path(__file__).resolve().parent
ROOT = _HERE.parents[1]
GLB = ROOT / "out" / "road" / "glb"
SHEETS = ROOT / "out" / "road" / "sheets"

FRONT_LEFT = "front-left"
# view name: (azimuth from the front -Y towards -X, elevation), degrees
VIEWS = {FRONT_LEFT: (-35, 22), "front": (0, 3), "side": (90, 3), "back-right": (145, 22), "above": (0, 89), "open": (-35, 22)}
ONE = (FRONT_LEFT, "front", "side", "back-right", "above", "open")
MANY = (FRONT_LEFT, "front", "side", "open")
GLYPHS = {
    "A": "01110 10001 11111 10001 10001", "B": "11110 10001 11110 10001 11110", "C": "01111 10000 10000 10000 01111",
    "D": "11110 10001 10001 10001 11110", "E": "11111 10000 11110 10000 11111", "F": "11111 10000 11110 10000 10000",
    "G": "01111 10000 10011 10001 01111", "H": "10001 10001 11111 10001 10001", "I": "11111 00100 00100 00100 11111",
    "J": "00111 00010 00010 10010 01100", "K": "10001 10010 11100 10010 10001", "L": "10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10001 10001", "N": "10001 11001 10101 10011 10001", "O": "01110 10001 10001 10001 01110",
    "P": "11110 10001 11110 10000 10000", "Q": "01110 10001 10101 10010 01101", "R": "11110 10001 11110 10010 10001",
    "S": "01111 10000 01110 00001 11110", "T": "11111 00100 00100 00100 00100", "U": "10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 01010 00100", "W": "10001 10001 10101 11011 10001", "X": "10001 01010 00100 01010 10001",
    "Y": "10001 01010 00100 00100 00100", "Z": "11111 00010 00100 01000 11111", "0": "01110 10011 10101 11001 01110",
    "1": "00100 01100 00100 00100 01110", "2": "11110 00001 01110 10000 11111", "3": "11110 00001 01110 00001 11110",
    "4": "10010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 11110", "6": "01110 10000 11110 10001 01110",
    "7": "11111 00001 00010 00100 00100", "8": "01110 10001 01110 10001 01110", "9": "01110 10001 01111 00001 01110",
    "_": "00000 00000 00000 00000 11111", "-": "00000 00000 11111 00000 00000", " ": "00000 00000 00000 00000 00000",
}


def stamp(image, text, scale=3):
    """Write text in dark blocks at the top left of an RGBA array (rows top down)."""
    x = 8
    for ch in text.upper():
        for row, bits in enumerate(GLYPHS.get(ch, GLYPHS["-"]).split()):
            for col, bit in enumerate(bits):
                if bit == "1":
                    top, left = 8 + row * scale, x + col * scale
                    image[top:top + scale, left:left + scale, :3] = 0.1
        x += 6 * scale


def setup(size):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "Standard"
    scene.eevee.taa_render_samples = 24
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    background = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    background.inputs["Color"].default_value = (0.72, 0.73, 0.75, 1)
    background.inputs["Strength"].default_value = 0.75
    for energy, rot in ((2.4, (48, 0, -30)), (0.7, (60, 0, 110))):
        sun = bpy.data.lights.new("sun", "SUN")
        sun.energy = energy
        sun.angle = radians(25)
        obj = bpy.data.objects.new("sun", sun)
        obj.rotation_euler = [radians(a) for a in rot]
        scene.collection.objects.link(obj)
    camera = bpy.data.cameras.new("cam")
    camera.lens = 85
    cam = bpy.data.objects.new("cam", camera)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam


def floor(radius):
    mesh = bpy.data.meshes.new("floor")
    r = radius * 30
    mesh.from_pydata([(-r, -r, -0.002), (r, -r, -0.002), (r, r, -0.002), (-r, r, -0.002)], [], [(0, 1, 2, 3)])
    mat = bpy.data.materials.new("floor")
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.55, 0.55, 0.56, 1)
    bsdf.inputs["Roughness"].default_value = 1.0
    mesh.materials.append(mat)
    obj = bpy.data.objects.new("floor", mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def load(name):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(GLB / f"{name}.glb"))
    objs = [o for o in bpy.data.objects if o not in before]
    for o in objs:
        for slot in getattr(o, "material_slots", []):
            if slot.material and "Glass" in slot.material.name:
                slot.material.surface_render_method = "BLENDED"
                slot.material.use_backface_culling = True
    return objs


def open_parts(objs, name):
    """Move every moving part to its limit; returns a function that shuts them again."""
    spec = json.loads((GLB / f"{name}.interactions.json").read_text(encoding="utf-8"))["parts"]
    saved = []
    for role, entry in spec.items():
        obj = next((o for o in objs if o.name.split(".")[0] == role), None)
        if obj is None:
            continue
        saved.append((obj, obj.matrix_basis.copy()))
        axis = Vector([1 if entry["axis"] == a else 0 for a in "xyz"])
        if entry["kind"] == "slide":
            obj.matrix_basis = Matrix.Translation(axis * entry["limit"]) @ obj.matrix_basis
        else:
            limit = 70 if entry["kind"] == "spin" else entry["limit"]
            location = obj.matrix_basis.to_translation()
            turn = Matrix.Rotation(radians(limit), 4, axis)
            obj.matrix_basis = Matrix.Translation(location) @ turn @ Matrix.Translation(-location) @ obj.matrix_basis

    def shut():
        for obj, basis in saved:
            obj.matrix_basis = basis

    return shut


def bounds(objs):
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == "MESH" for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    return lo, hi, pts


def aim(cam, lo, hi, pts, view):
    """Put the camera at the view's angles, far enough that every corner is inside."""
    azimuth, elevation = (radians(a) for a in VIEWS[view])
    out = Vector((sin(azimuth) * cos(elevation), -cos(azimuth) * cos(elevation), sin(elevation)))
    middle = (lo + hi) / 2
    rotation = out.to_track_quat("Z", "Y").to_matrix()
    right, up = rotation.col[0], rotation.col[1]
    half = 18 / cam.data.lens * 0.93
    distance = max(max(abs((p - middle).dot(right)), abs((p - middle).dot(up))) / half + (p - middle).dot(out) for p in pts)
    cam.location = middle + out * distance
    cam.rotation_euler = rotation.to_euler()
    cam.data.clip_start = distance / 100
    cam.data.clip_end = distance * 10


def render(path):
    bpy.context.scene.render.filepath = str(path.resolve())
    bpy.ops.render.render(write_still=True)
    image = bpy.data.images.load(str(path.resolve()))
    width, height = image.size
    pixels = np.empty(width * height * 4, dtype=np.float32)
    image.pixels.foreach_get(pixels)
    bpy.data.images.remove(image)
    return pixels.reshape(height, width, 4)[::-1].copy()


def save(array, path):
    height, width, _ = array.shape
    image = bpy.data.images.new("sheet", width, height, alpha=True)
    image.pixels.foreach_set(np.ascontiguousarray(array[::-1], dtype=np.float32).ravel())
    image.filepath_raw = str(path.resolve())
    image.file_format = "PNG"
    image.save()


def shoot(cam, name, views, size):
    objs = load(name)
    lo, hi, _ = bounds(objs)
    ground = floor((hi - lo).length)
    ground.location.z = min(0.0, lo.z) - 0.001 * (lo.z < 0)      # a wall piece hangs below its origin
    cells = []
    for view in views:
        shut = open_parts(objs, name) if view == "open" else None
        open_lo, open_hi, open_pts = bounds(objs)
        aim(cam, open_lo, open_hi, open_pts, view)
        cell = render(SHEETS / f"_cell{os.getpid()}.png")
        stamp(cell, f"{name} {view}", 3 if size > 500 else 2)
        cell[-2:, :, :3] = 0.3
        cell[:, -2:, :3] = 0.3
        cells.append(cell)
        if shut:
            shut()
    for o in objs + [ground]:
        bpy.data.objects.remove(o, do_unlink=True)
    return cells


def main(args):
    name = None
    if args and args[0] == "--name":
        name, args = args[1], args[2:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    single = len(args) == 1
    size = 640 if single else 480
    cam = setup(size)
    SHEETS.mkdir(parents=True, exist_ok=True)
    rows = []
    for model in args:
        cells = shoot(cam, model, ONE if single else MANY, size)
        if single:
            rows += [np.hstack(cells[:3]), np.hstack(cells[3:])]
        else:
            rows.append(np.hstack(cells))
    target = SHEETS / f"{name or args[0]}.png"
    save(np.vstack(rows), target)
    (SHEETS / f"_cell{os.getpid()}.png").unlink()
    print("SHEET", target)


if __name__ == "__main__":
    main(sys.argv[1:])
