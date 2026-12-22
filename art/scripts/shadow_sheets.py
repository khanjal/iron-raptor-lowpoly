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
SITE = {"today": "GP_Shadow_01", "grey": "GP_Grey_01", "farmer": "GP_Farmer_01"}           # committed models the designs are held against
FOUR = ("threequarter", "front", "side", "back")
COLOURS = np.array([[common._srgb_to_linear(c) for c in common._hex_rgb(h)] for _name, h in common.PALETTE])
GLOWS = {i for i, (name, _hex) in enumerate(common.PALETTE) if name.startswith("glow_")}


def carry(rig, t):
    gp_clips.carrying(rig, t)
    kit_hands.pose(rig, "grip")


def pose(rig, name):
    """Stand the rig in a clip of gp_clips at a part of its loop: "Run@0.25". "Grip" is the carrying pose with the hands closed."""
    clip, _at, t = name.partition("@")
    move = carry if clip == "Grip" else gp_clips.CLIPS[clip][0]
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    gp_clips.reset(rig)
    gp_clips.REST_LOW = gp_clips.lowest_foot(rig)
    move(rig, float(t or 0))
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


def design(key, scheme=None, stance="Idle"):
    """One design (or a committed model of SITE) as (triangles, colours, lit)."""
    if key in SITE:
        return site_model(SITE[key])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    common.configure(reset=True, out=str(ROOT / "out"))
    rig, meshes, _scale = shadows.make(key, common.fresh_collection(key), scheme)
    pose(rig, stance)
    bpy.context.view_layer.update()
    model = soup(meshes)
    print("TRIS", key, shadows.triangles(meshes), [shadows.triangles([m]) for m in meshes], stance, f"lowest {model[0][..., 2].min():.3f}")
    return model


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


def quick(names, stance="Idle"):
    for key in names:
        model = design(key, stance=stance)
        rows = [[shoot(model, way, (440, 680), kind, OUT / "work" / f"{key}_{kind}_{way}.png", fine=1) for way in FOUR] for kind in ("day", "night")]
        montage(rows, OUT / "work" / f"quick_{key}_{stance.replace("@", "")}.png", [[key]])


STEPS = [[f"{clip}@{t}" for t in (0.0, .125, .25, .375)] for clip in ("Walk", "Run")] + [["Sit@0", "Crouch@0", "CrouchWalk@0", "CrouchWalk@0.25"],
                                                                                             ["CarryWalk@0.125", "Grip@0", "Look@0.3", "CrouchCarry@0"]]


def moves(names):
    """Each design in four moments of the walk and run, sitting, crouching and carrying, from behind one side and from the front."""
    for key in names:
        rows = []
        for steps in STEPS:
            models = [design(key, stance=step) for step in steps]
            for way in ("side", "front") if steps[0][0] in "WR" else ("threequarter",):
                rows.append([shoot(m, way, (380, 420), "day", OUT / "work" / f"move_{key}_{step.replace('@', '')}_{way}.png", fine=1) for m, step in zip(models, steps)])
        rows = [rows[0] + rows[1], rows[2] + rows[3], rows[4] + rows[5]]
        words = [STEPS[0] * 2, STEPS[1] * 2, STEPS[2] + STEPS[3]]
        montage(rows, OUT / "work" / f"moves_{key}.png", words, text=16)


def turned(model, degrees, x=0.0):
    """The model turned about its own middle and stood at x."""
    a = np.radians(degrees)
    turn = np.array(((np.cos(a), -np.sin(a), 0), (np.sin(a), np.cos(a), 0), (0, 0, 1)))
    return model[0] @ turn.T + (x, 0, 0), model[1], model[2]


def line_up(models, gap=.16):
    """All the models in one scene, side by side at their real sizes, each turned a little to its left."""
    placed, x = [], 0.0
    for model in models:
        spots = turned(model, -32)
        low, high = spots[0][..., 0].min(), spots[0][..., 0].max()
        placed.append((spots[0] + (x - low, 0, 0), spots[1], spots[2]))
        x += high - low + gap
    return tuple(np.concatenate(part) for part in zip(*placed))


def row_sheet(name, models, kinds, words):
    scene = line_up(models)
    rows = [[shoot(scene, (0, -1, .10), (3600, 960), kind, OUT / "work" / f"{name}_{kind}.png")] for kind in kinds]
    montage(rows, OUT / f"{name}.png", [[words]] * len(kinds), text=26)


def design_sheet(key, model, letter):
    """One design large: whole from three sides and three quarters, its head from two, and at night from in front and behind."""
    top = model[0][..., 2].max()
    head = {"brim": (.62, (0, -.02), .55), "cowl": (.58, (0, -.05), .42), "wick": (.62, (0, .02), .40), "creep": (.62, (0, -.14), .50), "plume": (.80, (0, 0), .40)}[key]
    size = (640, 920)
    first = [shoot(model, way, size, "day", OUT / "work" / f"{key}_{way}.png") for way in ("front", "side", "back", "threequarter")]
    second = [shoot(model, way, size, "day", OUT / "work" / f"{key}_head_{way}.png", crop=head) for way in ("front", "side")]
    second += [shoot(model, way, size, "night", OUT / "work" / f"{key}_night_{way}.png") for way in ("threequarter", "back")]
    montage([first, second], OUT / f"{letter}_{key}.png", [[f"{key.capitalize()}, {top:.2f} m, front", "side", "back", "three-quarter"],
                                                          ["head", "head, side", "night", "night, from behind"]])


def small_sheet(models, seconds, words):
    """Everything at the size of the site's thumbnails: in light, as an outline, at night, at night from behind, and the second colors."""
    size, rows = (256, 256), []
    second = [f"{key}, {cast[3][1]}" for key, cast in shadows.CAST.items()]
    for kind, way, group in (("day", "threequarter", models), ("outline", "threequarter", models), ("outline", "front", models), ("night", "threequarter", models),
                             ("night", "back", models), ("day", "threequarter", seconds), ("night", "threequarter", seconds)):
        rows.append([shoot(m, way, size, kind, OUT / "work" / f"small_{len(rows)}_{k}.png") for k, m in enumerate(group)])
    montage(rows, OUT / "c_small_outline_night.png", [words, [], [], [], [], second, second], text=18)


DARK = ("shadow", "shadow", "shadow")
TRIALS = {   # ways to keep a black figure readable at night, tried on one design
    "1 one black": {"body": DARK, "cloth": DARK, "void": "shadow", "rim": "shadow", "tip": "shadow", "light": "shadow"},
    "2 black, lit eyes": {"body": DARK, "cloth": DARK, "void": "shadow", "rim": "shadow", "tip": "shadow", "light": "glow_cyan"},
    "3 three tones by plane": {**shadows.SCHEMES["midnight"], "rim": "black", "tip": "screen"},
    "4 tones and cold torn edges": shadows.SCHEMES["midnight"],
    "5 blue all over (too tame)": {"body": ("screen", "navy", "curtain_dark"), "cloth": ("screen", "navy", "curtain_dark"), "void": "shadow", "rim": "curtain_dark",
                                   "tip": "fabric_blue", "light": "glow_cyan"},
}


def black_sheet(key="cowl"):
    rows = [[], []]
    for number, scheme in enumerate(TRIALS.values()):
        model = design(key, scheme)
        for row, way in zip(rows, ("threequarter", "back")):
            row.append(shoot(model, way, (520, 820), "night", OUT / "work" / f"black_{number}_{way}.png"))
    montage(rows, OUT / "d_black_at_night.png", [list(TRIALS)])


def everything():
    keys = list(shadows.CAST)
    models = {key: design(key) for key in ("today", *keys, "grey", "farmer")}
    seconds = [design(key, shadows.CAST[key][3][1]) for key in keys]
    row_sheet("a_row", list(models.values()), ("day", "night"), "today's Shadow, " + ", ".join(k.capitalize() for k in keys) + ", the Grey, the farmer")
    for key in keys:
        design_sheet(key, models[key], "b")
    row_sheet("e_second_colors", seconds, ("day", "night"), "second colors: " + ", ".join(f"{k.capitalize()} ({shadows.CAST[k][3][1]})" for k in keys))
    small_sheet(list(models.values()), seconds, list(models))
    black_sheet()


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "quick"
    if what == "quick":
        quick(sys.argv[2].split(",") if len(sys.argv) > 2 else ["today", *shadows.CAST], *sys.argv[3:4])
    elif what == "moves":
        moves(sys.argv[2].split(",") if len(sys.argv) > 2 else list(shadows.CAST))
    elif what == "all":
        everything()
