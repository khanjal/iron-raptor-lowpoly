"""Sheets of the Shadow entity's models, drawn from their GLBs by flat_render.py and written to out/shadow/sheets (git ignores it). No Blender is needed.

    python art/scripts/shadow_sheets.py [folder of the GLBs]        (inside the project; site/models unless told otherwise)

The words on the sheets need Pillow, found in the `python` on the path.
"""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools")]
import flat_render  # noqa: E402
import glbrig  # noqa: E402
import paints  # noqa: E402

OUT = ROOT / "out" / "shadow" / "sheets"
WORK = OUT / "work"
SHADOWS = {"GP_Shadow_02": "Brim", "GP_Shadow_03": "Cowl", "GP_Shadow_04": "Wick", "GP_Shadow_05": "Creep", "GP_Shadow_06": "Plume"}
BESIDE = {"GP_Shadow_01": "today's Shadow", "GP_Grey_01": "Grey"}                    # what the five are held against
WAYS = {"front": (0, -1, .04), "side": (-1, 0, .03), "back": (0, 1, .05), "threequarter": (-.62, -1, .16), "behind": (.62, 1, .20)}
GRID = 16
STUDIO, NIGHT, OUTLINE = "studio", "night", "outline"


def linear(hex_):
    return [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in (int(hex_[k:k + 2], 16) / 255 for k in (1, 3, 5))]


SWATCHES = paints.palette_entries()
COLOURS = np.array([linear(h) for _name, h in SWATCHES])
LIT = np.array([name.startswith("glow_") for name, _h in SWATCHES])


class Figure:
    """The first mesh of a person's GLB, posed by its clips."""

    def __init__(self, path):
        self.rig = glbrig.Model(path)
        doc, binary = self.rig.doc, self.rig.binary
        spots, held, index, swatches = [], [], [], []
        for prim in doc["meshes"][0]["primitives"]:
            place, joints, weights, uv = (np.array(glbrig.accessor(doc, binary, prim["attributes"][n]), float) for n in
                                          ("POSITION", "JOINTS_0", "WEIGHTS_0", "TEXCOORD_0"))
            faces = np.array(glbrig.accessor(doc, binary, prim["indices"])).reshape(-1, 3)
            share = np.zeros((len(place), len(self.rig.names)))
            for k in range(joints.shape[1]):
                np.add.at(share, (np.arange(len(place)), joints[:, k].astype(int)), weights[:, k])
            index.append(faces + sum(len(s) for s in spots))
            spots.append(np.c_[place, np.ones(len(place))])
            held.append(share / share.sum(1)[:, None])
            cell = (uv[faces[:, 0]] * GRID).astype(int)
            swatches.append(cell[:, 1] * GRID + cell[:, 0])
        self.spots, self.held = np.concatenate(spots), np.concatenate(held)
        self.faces, self.swatches = np.concatenate(index), np.concatenate(swatches)

    def posed(self, clip, part=0.0):
        """(triangles, colours, lit) at a part of a clip's loop, Z up."""
        matrices = np.array(self.rig.pose(clip, round(part * (self.rig.keys(clip) - 1))))
        moved = np.einsum("vij,vj->vi", np.tensordot(self.held, matrices, 1), self.spots)
        moved = np.stack((moved[:, 0], -moved[:, 2], moved[:, 1]), 1)
        return moved[self.faces], COLOURS[self.swatches], LIT[self.swatches]


def shoot(model, way, size, kind, name, fine=2):
    """Draw a model from a way in one light; returns the picture's path."""
    triangles, colours, lit = model
    view = flat_render.look(triangles.reshape(-1, 3), WAYS[way], size)
    path = WORK / f"{name}_{kind}_{way}.png"
    flat_render.save_png(path, flat_render.picture(triangles, colours, lit, view, size, flat_render.LIGHTS[kind], fine))
    return str(path)


MONTAGE = """
import json, sys
from PIL import Image, ImageDraw, ImageFont
job = json.load(open(sys.argv[1], encoding="utf-8"))
rows = [[Image.open(p).convert("RGB") for p in row] for row in job["rows"]]
gap = 6
sheet = Image.new("RGB", (max(sum(i.width + gap for i in r) for r in rows), sum(max(i.height for i in r) + gap for r in rows)), (18, 20, 24))
draw, font, y = ImageDraw.Draw(sheet), ImageFont.load_default(size=job["text"]), 0
for row, words in zip(rows, job["words"]):
    x = 0
    for im, word in zip(row, words):
        sheet.paste(im, (x, y))
        draw.text((x + 10, y + 8), word, fill=(240, 242, 248), font=font, stroke_width=2, stroke_fill=(10, 10, 14))
        x += im.width + gap
    y += max(i.height for i in row) + gap
sheet.save(job["path"])
print("SHEET", job["path"], sheet.size)
"""


def montage(rows, words, name, text=20):
    """Rows of pictures on one sheet, a word over each."""
    job = WORK / "montage.json"
    job.write_text(json.dumps({"rows": rows, "path": str(OUT / f"{name}.png"), "words": words, "text": text}), encoding="utf-8")
    done = subprocess.run(["python", "-c", MONTAGE, str(job)], capture_output=True, text=True, check=False)
    print(done.stdout, done.stderr)


def large(figure, pid, name):
    """One model from the front, the side and the back, and at night from in front and behind."""
    model = figure.posed("Idle")
    rows = [[shoot(model, way, (700, 1000), STUDIO, pid) for way in ("front", "side", "back")] + [shoot(model, "threequarter", (700, 1000), NIGHT, pid)]]
    montage(rows, [[f"{name} ({pid}), front", "side", "back", "at night"]], f"{pid}_large")


MOMENTS = (("Walk", 0), ("Walk", .25), ("Walk", .5), ("Walk", .75), ("Run", .1), ("Run", .35), ("Crouch", 0), ("CrouchWalk", 0), ("CrouchWalk", .5), ("Sit", 0),
           ("CrouchCarry", 0), ("Carry", 0))


def moving(figure, pid, name):
    """Moments of the walk, the run and the crouch, each from the side and from behind."""
    models = [figure.posed(*moment) for moment in MOMENTS]
    rows, words = [], []
    for group in (range(0, 6), range(6, 12)):
        for way in ("side", "behind"):
            rows.append([shoot(models[k], way, (400, 460), STUDIO, f"{pid}_{k}") for k in group])
            words.append([f"{MOMENTS[k][0]} {MOMENTS[k][1]:.0%}" for k in group])
    words[0][0] = f"{name}: {words[0][0]}"
    montage(rows, words, f"{pid}_walk_and_crouch", 16)


def outlines(figures, names):
    """Every model as a black shape at the size of a thumbnail, and in the light."""
    models = {pid: figure.posed("Idle") for pid, figure in figures.items()}
    rows = [[shoot(model, way, (256, 256), kind, f"small_{pid}") for pid, model in models.items()]
            for way, kind in (("front", OUTLINE), ("side", OUTLINE), ("threequarter", OUTLINE), ("threequarter", STUDIO), ("threequarter", NIGHT))]
    montage(rows, [names] + [[""] * len(names)] * 4, "outlines", 16)


def main(folder):
    WORK.mkdir(parents=True, exist_ok=True)
    names = {"GP_Shadow_01": BESIDE["GP_Shadow_01"], **SHADOWS, "GP_Grey_01": BESIDE["GP_Grey_01"]}
    figures = {pid: Figure((folder if pid in SHADOWS else ROOT / "site" / "models") / f"{pid}.glb") for pid in names}
    outlines(figures, list(names.values()))
    for pid, name in SHADOWS.items():
        large(figures[pid], pid, name)
        moving(figures[pid], pid, name)


def chosen(words):
    """The folder named on the command line, which must be inside the project, or the site's models."""
    folder = (ROOT / words[0]).resolve() if words else ROOT / "site" / "models"
    if not folder.is_relative_to(ROOT):
        sys.exit(f"{folder} is not inside the project")
    return folder


if __name__ == "__main__":
    main(chosen(sys.argv[1:]))
