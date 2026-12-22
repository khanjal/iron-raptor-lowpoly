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
import kit_pieces
from kit_body import HEAD_SIZE, Figure
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[2]
SKIN_TONES = {"Pale": "skin_pale", "Fair": "skin", "Tan": "skin_tan", "Brown": "skin_dark", "Deep": "skin_deep"}
DARK_SKIN = (SKIN_TONES["Brown"], SKIN_TONES["Deep"])      # lips are lighter on these, so the mouth still reads
CLIPS = ("Idle", "Walk", "Run", "Sit")
WEAR = kit_pieces.load()

# the pieces the farmer lends out, each with its colours
FARMER_CAP = WEAR["cap"]("flannel", "straw")
FARMER_SHIRT = WEAR["work_shirt"]("flannel", "barn_red")
FARMER_BOOTS = WEAR["boots"]("wood_dark", "rubber")
JEANS = WEAR["trousers"]("denim")

# id and height are the committed model's; role gives the build (art/data/content/builds.json)
RECIPES = {
    "farmer": {"id": "GP_Farmer_01", "height": 1.931, "role": "Farmer", "base": "man",
               "look": {"skin": "skin_tan", "brow": "hair_grey"},
               "pieces": [FARMER_CAP, WEAR["short_hair"]("hair_grey"), WEAR["full_beard"]("hair_grey", "wood_dark"), FARMER_SHIRT, JEANS, FARMER_BOOTS]},
    "farmer_spouse": {"id": "GP_FarmerSpouse_01", "height": 1.690, "role": "Spouse", "base": "woman",
                      "look": {"skin": "skin_pale", "brow": "hair_blond", "mouth": "meat_red"},
                      "pieces": [WEAR["braid_hair"]("hair_blond", "wood_dark"), WEAR["dress_top"]("cream", "wood_dark"),
                                 WEAR["long_skirt"]("cream", "wood_dark"), WEAR["boots"]("wood_dark", "wood_dark", size=.80)]},
    "kid": {"id": "GP_FarmerKid_01", "height": 1.382, "role": "Kid", "base": "kid",
            "look": {"skin": "skin_pale", "brow": "hair_blond", "mouth": "meat_red"},
            "pieces": [WEAR["mop_hair"]("hair_blond"), WEAR["tee"]("rust", "cream"), WEAR["trousers"]("denim"),
                       WEAR["boots"]("rubber", "paint_white", top=.22, size=.90)]},
}
# the proof of swapping: the farmer's hat, shirt and boots on the other base
RECIPES["crossed"] = {"id": "GP_Crossed_Test", "height": 1.720, "role": "Spouse", "base": "woman",
                      "look": {"skin": "skin_dark", "brow": "hair_black", "mouth": "meat_red"},
                      "pieces": [FARMER_CAP, WEAR["braid_hair"]("hair_black", "cloth_red"), FARMER_SHIRT, JEANS, FARMER_BOOTS]}
# the proof of the layers: a jacket over the shirt, a hat over the braid, glasses, boots over the trousers
RECIPES["layers"] = {"id": "GP_Layers_Test", "height": 1.720, "role": "Spouse", "base": "woman",
                     "look": {"skin": "skin", "brow": "dark_brown", "mouth": "meat_red"},
                     "pieces": [WEAR["braid_hair"]("dark_brown", "cloth_red"), WEAR["brim_hat"](), WEAR["glasses"](),
                                WEAR["work_shirt"]("cream", "straw"), WEAR["jacket"]("denim", "wood_dark"), WEAR["trousers"]("tan"),
                                WEAR["boots"]("rubber", "wood_dark", top=.30, over=True)]}


class Worn:
    """A recipe's pieces and what a piece may ask about the others."""

    def __init__(self, base, mf, pieces):
        self.figure = Figure(base, mf, pieces)
        self.figure.hidden = set()
        self.figure.has = lambda slot: any(slot in worn.fills for worn in pieces)
        self.figure.rise = max((worn.rise for worn in pieces), default=0.0)


def under_cloth(figure, pieces):
    """The faces of a piece that lie wholly under a piece of a higher layer: they would never be seen, and could poke through."""
    s = figure.s
    order = [0, *[worn.layer for worn in pieces]]
    clothing = range(kit_pieces.LAYERS["under"], kit_pieces.LAYERS["worn"])
    layer = [order[s.layers[face[0]]] for face in s.faces]
    hidden = set()
    for low in sorted(set(layer) & set(clothing)):
        outer = [face for i, face in enumerate(s.faces) if layer[i] in clothing and layer[i] > low and i not in figure.hidden]
        above = {layer[i] for i in range(len(s.faces)) if layer[i] in clothing and layer[i] > low}
        if not outer:
            continue
        tree = BVHTree.FromPolygons(s.verts, outer)
        for i, face in enumerate(s.faces):
            if layer[i] != low:
                continue
            corners = [s.verts[v] for v in face]
            middle = sum(corners, Vector()) / len(corners)
            under = [tree.ray_cast(p, figure.outward(p), .07)[0] is not None for p in corners]
            # outerwear hides what it mostly covers; other cloth only what it covers wholly
            enough = any(under) if kit_pieces.LAYERS["outer"] in above else all(under)
            if enough and tree.ray_cast(middle, figure.outward(middle), .07)[0] is not None:
                hidden.add(i)
    return hidden


def dress(recipe, mf=None, skin=None, body=True):
    """The figure of a recipe, built into its Skin. mf: another build; skin: another tone; body=False leaves the skin out (to picture the pieces)."""
    pieces = recipe["pieces"]
    role = builds.region_mf(recipe["role"], mf)
    if kit_pieces.clashes(pieces):
        raise ValueError(f"two pieces want the same: {kit_pieces.clashes(pieces)}")
    figure = Worn(recipe["base"], role, pieces).figure
    look = dict(recipe["look"])
    if skin:
        look["skin"] = skin
    if look.get("mouth") and look["skin"] in DARK_SKIN:
        look["mouth"] = "pink"
    s = figure.s
    head = figure.face(look)
    head["hat"] = min((worn.hat_line for worn in pieces), default=kit_pieces.NO_HAT)
    figure.skin_body(look["skin"], head["chin"])
    if not body:
        figure.hidden.update(range(len(s.faces)))
    for number, worn in enumerate(pieces, 1):
        s.layer = number
        worn.draw(figure, head)
    s.layer = 0
    figure.hidden.update(under_cloth(figure, pieces))
    return figure


def make(recipe, name, coll, **options):
    """The finished character: (mesh, rig, scale). The height is the committed model's whatever the build. A child is only ever made dressed."""
    dressed = options.get("body", True) and {"top", "bottom"} <= {name for worn in recipe["pieces"] for name in worn.fills}
    if recipe["base"] == "kid" and not dressed:
        raise ValueError("the kid is always fully dressed")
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
