"""Sheets of the Shadow concepts (shadow_variations.py), written to out/shadow/ (git ignores it).

    python art/scripts/shadow_sheets.py quick [names]      working sheets: each design from four sides, by day and by night
    python art/scripts/shadow_sheets.py all                the sheets of docs/assets/briefs/shadow.md

The models are built and posed in Blender (headless) and drawn by flat_render.py; the words on the sheets need Pillow, found in the `python` on the path.
"""

import json
import subprocess
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import flat_render
import gp_clips
import kit_hands
import shadow_variations as shadows

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "out" / "shadow"
WAYS = {"threequarter": (-.62, -1.0, .16), "front": (0, -1, .04), "side": (-1, 0, .03), "back": (.35, 1, .10), "above": (.35, 1.0, .55)}
FOUR = ("threequarter", "front", "side", "back")
COLOURS = np.array([[common._srgb_to_linear(c) for c in common._hex_rgb(h)] for _name, h in common.PALETTE])
GLOWS = {i for i, (name, _hex) in enumerate(common.PALETTE) if name.startswith("glow_")}


def carry(rig, t):
    gp_clips.carrying(rig, t)
    kit_hands.pose(rig, "grip")


def sneak(rig, t):
    """A low creeping step, to try the hems: there is no such clip yet."""
    gp_clips.turn(rig, "pelvis", x=14, shift=(0, .05, -.30))
    for side, sgn in (("l", 1), ("r", -1)):
        ankle = gp_clips.rest_ankle(rig, side)
        ankle.y -= .22 * sgn
        gp_clips.plant_foot(rig, side, ankle)
        gp_clips.arm(rig, side, sgn, 58, swing=-34, bend=-52)
    gp_clips.turn(rig, "spine_02", x=16)
    gp_clips.turn(rig, "Head", x=-24)


POSES = {"idle": (gp_clips.standing, 0.0), "walk": (gp_clips.walking, .05), "run": (gp_clips.running, .10), "run2": (gp_clips.running, .45),
         "sit": (gp_clips.seated, 0.0), "carry": (carry, 0.0), "sneak": (sneak, 0.0)}


def pose(rig, name):
    move, t = POSES[name]
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    gp_clips.reset(rig)
    gp_clips.REST_LOW = gp_clips.lowest_foot(rig)
    move(rig, t)
    bpy.ops.object.mode_set(mode="OBJECT")


def soup(meshes):
    """The posed meshes as (triangles, colours, lit)."""
    graph = bpy.context.evaluated_depsgraph_get()
    corners, swatches = [], []
    for o in meshes:
        ev = o.evaluated_get(graph)
        me = ev.data
        me.calc_loop_triangles()
        spots = np.array([ev.matrix_world @ v.co for v in me.vertices])
        uv = me.uv_layers.active.data
        for t in me.loop_triangles:
            corners.append(spots[list(t.vertices)])
            swatches.append(common.swatch_of_uv(*uv[t.loops[0]].uv))
    swatches = np.array(swatches)
    return np.array(corners), COLOURS[swatches], np.isin(swatches, list(GLOWS))


def site_model(name):
    """A committed model of the site, in the first frame of its Idle."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(ROOT / "site" / "models" / f"{name}.glb"))
    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    rig.animation_data.action = None
    for track in rig.animation_data.nla_tracks:
        track.mute = "Idle" not in track.name
    bpy.context.scene.frame_set(1)
    return soup([o for o in bpy.data.objects if o.type == "MESH" and o.vertex_groups and ("Outfit" not in o.name or o.name.endswith("Outfit1"))])


def design(key, scheme=None, stance="idle"):
    """One design ("today" is the committed Shadow, "farmer" the person beside it) as (triangles, colours, lit)."""
    if key in ("today", "farmer"):
        return site_model({"today": "GP_Shadow_01", "farmer": "GP_Farmer_01"}[key])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    common.configure(reset=True, out=str(ROOT / "out"))
    rig, meshes, _scale = shadows.make(key, common.fresh_collection(key), scheme)
    pose(rig, stance)
    bpy.context.view_layer.update()
    print("TRIS", key, shadows.triangles(meshes), [shadows.triangles([m]) for m in meshes])
    return soup(meshes)


def shoot(model, way, size, kind, path, *, crop=None, view=None, fine=2):
    """Draw a model from a way in one light. crop: keep only what is higher than this many meters below its top (a head)."""
    triangles, colours, lit = model
    points = triangles.reshape(-1, 3)
    if crop:
        held = points[points[:, 2] > points[:, 2].max() - crop[0]]
        points = held[np.linalg.norm(held[:, :2] - np.array(crop[1]), axis=1) < crop[2]]
    view = view or flat_render.look(points, WAYS[way] if isinstance(way, str) else way, size)
    image = flat_render.picture(triangles, colours, lit, view, size, flat_render.LIGHTS[kind], fine)
    flat_render.save_png(Path(path), image)
    return str(path)


MONTAGE = """
import json, sys
from PIL import Image, ImageDraw, ImageFont
job = json.load(open(sys.argv[1], encoding="utf-8"))
rows = [[Image.open(p).convert("RGB") for p in row] for row in job["rows"]]
gap = 6
sheet = Image.new("RGB", (max(sum(i.width + gap for i in r) for r in rows), sum(max(i.height for i in r) + gap for r in rows)), tuple(job["ground"]))
draw, font, y = ImageDraw.Draw(sheet), ImageFont.load_default(size=job["text"]), 0
for r, row in enumerate(rows):
    x = 0
    for k, im in enumerate(row):
        sheet.paste(im, (x, y))
        words = job["labels"][r][k] if r < len(job["labels"]) and k < len(job["labels"][r]) else ""
        draw.multiline_text((x + 10, y + 8), words, fill=(240, 242, 248), font=font, stroke_width=2, stroke_fill=(10, 10, 14))
        x += im.width + gap
    y += max(i.height for i in row) + gap
sheet.save(job["path"])
print("SHEET", job["path"], sheet.size)
"""


def montage(rows, path, labels=(), text=22):
    """Rows of pictures on one sheet with words over them."""
    OUT.mkdir(parents=True, exist_ok=True)
    job = OUT / "work" / "montage.json"
    job.write_text(json.dumps({"rows": rows, "path": str(path), "labels": list(labels), "text": text, "ground": (18, 20, 24)}), encoding="utf-8")
    done = subprocess.run(["python", "-c", MONTAGE, str(job)], capture_output=True, text=True, check=False)
    print(done.stdout, done.stderr)


def quick(names, stance="idle"):
    for key in names:
        model = design(key, stance=stance)
        rows = [[shoot(model, way, (440, 680), kind, OUT / "work" / f"{key}_{kind}_{way}.png", fine=1) for way in FOUR] for kind in ("day", "night")]
        montage(rows, OUT / "work" / f"quick_{key}_{stance}.png", [[key]])


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "quick"
    if what == "quick":
        quick(sys.argv[2].split(",") if len(sys.argv) > 2 else ["today", *shadows.CAST], *sys.argv[3:4])
