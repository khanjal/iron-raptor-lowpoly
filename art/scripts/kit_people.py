"""The people, as recipes: a base body, a build, a skin and a list of pieces, exported as one finished rigged character with the shared clips.

Run headless:  python art/scripts/kit_people.py [farmer,farmer_spouse]      (writes out/fresh/<id>.glb; site/models is not touched)
"""

import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import builds
import common
import fresh_people
import gp_clips
import humanoid_rig
import quadruped_rig
from kit_body import HEAD_SIZE, Figure
from kit_pieces import boots, braid_hair, cap, dress_top, full_beard, long_skirt, short_hair, trousers, work_shirt

ROOT = Path(__file__).resolve().parents[2]
SKIN_TONES = {"Pale": "skin_pale", "Fair": "skin", "Tan": "skin_tan", "Brown": "skin_dark", "Deep": "skin_deep"}
CLIPS = ("Idle", "Walk", "Run", "Sit")

# the pieces, each with the colours it is given
FARMER_CAP = cap("flannel", "straw")
FARMER_SHIRT = work_shirt("flannel", "barn_red")
FARMER_BOOTS = boots("wood_dark", "rubber")
JEANS = trousers("denim")

# id and height are the committed model's; role gives the build (art/data/content/builds.json)
RECIPES = {
    "farmer": {"id": "GP_Farmer_01", "height": 1.931, "role": "Farmer", "base": "man",
               "look": {"skin": "skin_tan", "brow": "hair_grey", "mouth": "cloth_red"},
               "pieces": [FARMER_CAP, short_hair("hair_grey"), full_beard("hair_grey", "terracotta"), FARMER_SHIRT, JEANS, FARMER_BOOTS]},
    "farmer_spouse": {"id": "GP_FarmerSpouse_01", "height": 1.690, "role": "Spouse", "base": "woman",
                      "look": {"skin": "skin_pale", "brow": "hair_blond", "mouth": "cloth_red"},
                      "pieces": [braid_hair("hair_blond", "wood_dark"), dress_top("cream", "wood_dark"), long_skirt("cream", "wood_dark"),
                                 boots("wood_dark", "wood_dark", size=.80)]},
}
# the proof of swapping: the farmer's hat, shirt and boots on the other base
RECIPES["crossed"] = {"id": "GP_Crossed_Test", "height": 1.720, "role": "Spouse", "base": "woman",
                      "look": {"skin": "skin_dark", "brow": "hair_black", "mouth": "cloth_red"},
                      "pieces": [FARMER_CAP, braid_hair("hair_black", "cloth_red"), FARMER_SHIRT, JEANS, FARMER_BOOTS]}


class Worn:
    """A recipe's pieces and what a piece may ask about the others."""

    def __init__(self, base, mf, pieces):
        self.figure = Figure(base, mf, pieces)
        self.figure.hidden = set()
        self.figure.has = lambda slot: any(piece.slot == slot for piece in pieces)


def dress(recipe, mf=None, skin=None, body=True):
    """The figure of a recipe, built into its Skin. mf: another build; skin: another tone; body=False leaves the skin out (to picture the pieces)."""
    pieces = recipe["pieces"]
    role = builds.role_mf(recipe["role"]) if mf is None else mf
    figure = Worn(recipe["base"], role, pieces).figure
    look = dict(recipe["look"])
    if skin:
        look["skin"] = skin
    s = figure.s
    head = figure.face(look)
    head["end"] = len(s.faces)
    figure.skin_body(look["skin"], head["chin"])
    if not body:
        figure.hidden.update(range(len(s.faces)))
    for number, piece in enumerate(pieces, 1):
        s.layer = number
        piece.draw(figure, head)
    s.layer = 0
    return figure


def make(recipe, name, coll, **options):
    """The finished character: (mesh, rig, scale). The height is the committed model's whatever the build."""
    rig = humanoid_rig.build(f"{name}_Rig", coll)
    figure = dress(recipe, **options)
    figure.s.grow_head(HEAD_SIZE[recipe["base"]])
    mesh = figure.s.make(name, coll, figure.hidden)
    quadruped_rig.bind(mesh, rig)
    tall = figure.s.verts
    top, low = max(v.z for v in tall), min(v.z for v in tall)
    scale = recipe["height"] / (top - low)
    rig.scale = (scale, scale, scale)
    return mesh, rig, scale


def export(recipe, out, file_name=None, **options):
    """Build one character in an empty file and write its GLB; returns its triangle count."""
    name = file_name or recipe["id"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    common.configure(reset=True, out=str(ROOT / "out"), glb=str(out), formats="glb", only={name})
    coll = common.fresh_collection(name)
    mesh, rig, scale = make(recipe, name, coll, **options)
    for clip in CLIPS:
        fresh_people.key_clip(rig, clip, *gp_clips.CLIPS[clip])
    common.export_glb(coll, name)
    mesh.data.calc_loop_triangles()
    tris = len(mesh.data.loop_triangles)
    print(f"BUILT {name} tris={tris} height={recipe['height']} scale={scale:.3f}")
    return tris


if __name__ == "__main__":
    for key in (sys.argv[1].split(",") if len(sys.argv) > 1 else RECIPES):
        export(RECIPES[key], ROOT / "out" / "fresh")
