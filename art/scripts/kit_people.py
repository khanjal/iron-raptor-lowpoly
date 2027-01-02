"""The people, as recipes: a base body, a build, a skin and a list of pieces, exported as one finished rigged character with the shared clips.

Run headless:  python art/scripts/kit_people.py [farmer,farmer_spouse]      (writes out/fresh/<id>.glb; site/models is not touched)
"""

import json
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import builds
import common
import fresh_people
import gp_clips
import gp_seat
import humanoid_rig
import lie_body
import quadruped_rig
import kit_pieces
import people_lids
import people_tuck
from kit_body import HEAD_SIZE, Figure
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[2]
SKIN_TONES = {"Pale": "skin_pale", "Fair": "skin", "Tan": "skin_tan", "Brown": "skin_dark", "Deep": "skin_deep"}
DARK_SKIN = (SKIN_TONES["Brown"], SKIN_TONES["Deep"])      # lips are lighter on these, so the mouth still reads
CLIPS = ("Idle", "Walk", "WalkFast", "Jog", "PlayerWalk", "Run", "Sprint", "Sit", "Crouch", "CrouchWalk", "CrouchCarry", "Carry", "CarryWalk", "CarryOne",
         "SitDown", "StandUp")

from kit_cast import OUTFITS, RECIPES, WEAR, outfit_recipes

# the pieces the farmer lends out
FARMER_CAP, _HAIR, _BEARD, FARMER_SHIRT, JEANS, FARMER_BOOTS = RECIPES["farmer"]["pieces"]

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
        self.figure.lined = set()          # faces seen from inside, which what lies over them does not hide
        self.figure.has = lambda slot: any(slot in worn.fills for worn in pieces)
        self.figure.rise = max((worn.rise for worn in pieces), default=0.0)


def spread(corners):
    """Points all over a face: its corners, the middles of its edges and of its halves."""
    middle = sum(corners, Vector()) / len(corners)
    edges = [(a + b) / 2 for a, b in zip(corners, corners[1:] + corners[:1])]
    return [*corners, *edges, middle, *[(p + middle) / 2 for p in [*corners, *edges]]]


def by_the_opening(corners):
    """Whether a face lies just inside an open coat, where one can look in past the edge and must find the shirt."""
    middle = sum(corners, Vector()) / len(corners)
    return abs(middle.x) < .17 and middle.y < 0 and .9 < middle.z < 1.55


def covered_faces(figure, numbers, tree, coated):
    """Which of these faces have every part of them under the surface in tree (but, under a coat, not those by its opening)."""
    out = []
    for i in numbers:
        corners = [figure.s.verts[v] for v in figure.s.faces[i]]
        if coated and by_the_opening(corners):
            continue
        # hidden only if every part of it is under: a narrow piece over its middle (a tie) does not cover the rest
        if all(tree.ray_cast(p, figure.outward(p), .07)[0] is not None for p in spread(corners)):
            out.append(i)
    return out


def under_cloth(figure, pieces):
    """The faces of a piece that lie wholly under a piece of a higher layer: they would never be seen, and could poke through."""
    s = figure.s
    order = [0, *[worn.layer for worn in pieces]]
    clothing = range(kit_pieces.LAYERS["under"], kit_pieces.LAYERS["worn"])
    layer = [order[s.layers[face[0]]] for face in s.faces]
    hidden = set()
    for low in sorted(set(layer) & set(clothing)):
        over = [i for i in range(len(s.faces)) if layer[i] in clothing and layer[i] > low]
        outer = [s.faces[i] for i in over if i not in figure.hidden]
        if outer:
            coated = kit_pieces.LAYERS["outer"] in {layer[i] for i in over}
            own = [i for i in range(len(s.faces)) if layer[i] == low]
            hidden.update(covered_faces(figure, own, BVHTree.FromPolygons(s.verts, outer), coated))
    return hidden


def dress(recipe, mf=None, skin=None, body=True):
    """The figure of a recipe, built into its Skin. mf: another build; skin: another tone; body=False leaves the skin out (to picture the pieces)."""
    pieces = recipe["pieces"]
    role = builds.region_mf(recipe["role"], recipe.get("mf") if mf is None else mf)
    if kit_pieces.clashes(pieces):
        raise ValueError(f"two pieces want the same: {kit_pieces.clashes(pieces)}")
    figure = Worn(recipe["base"], role, pieces).figure
    figure.draws_hand = recipe.get("hand", figure.draws_hand)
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
    figure.loose = set()                                  # the layers of skirts and coats
    for number, worn in enumerate(pieces, 1):
        s.layer = number
        figure.hangs = False
        worn.draw(figure, head)
        if figure.hangs:
            figure.loose.add(number)
    s.layer = 0
    figure.hidden.update(under_cloth(figure, pieces) - figure.lined)
    return figure


def make(recipe, name, coll, **options):
    """The finished character: (mesh, rig, scale). The height is the committed model's whatever the build. A child is only ever made dressed."""
    dressed = {"top", "bottom"} <= {name for worn in recipe["pieces"] for name in worn.fills}
    if recipe["base"] == "kid" and options.get("body", True) and not dressed:
        raise ValueError("the kid is always fully dressed")
    rig = humanoid_rig.build(f"{name}_Rig", coll)
    mesh, scale = add_mesh(recipe, name, coll, rig, **options)
    rig.scale = (scale, scale, scale)
    return mesh, rig, scale


def add_mesh(recipe, name, coll, rig, lies=False, **options):
    """One dressed figure bound to a rig; returns (mesh, the scale that gives it the recipe's height). lies: it has the sleep clips."""
    figure = dress(recipe, **options)
    grow = HEAD_SIZE[recipe["base"]]
    figure.s.grow_head(grow)
    people_tuck.add(rig, figure, recipe["pieces"])
    humanoid_rig.add_eyes(rig, fresh_people.grown_eyes(figure.eyes, grow))
    people_lids.bones(rig, figure.lids, grow)
    humanoid_rig.add_hand_slots(rig)
    if getattr(figure, "skirted", False):
        rig["skirted"] = True
    mesh = figure.s.make(name, coll, figure.hidden)
    quadruped_rig.bind(mesh, rig)
    flatten_seat(mesh, figure.loose)
    if lies and hasattr(figure, "skirt"):
        skirt_rings(mesh, figure)
    tall = figure.s.verts
    top, low = max(v.z for v in tall), min(v.z for v in tall)
    return mesh, recipe["height"] / (top - low)


def skirt_rings(mesh, figure):
    """The shape key a skirt lies in on a sleeper, empty until gp_lie.py has the pose asleep, and what that needs: which ring and column of the skirt each
    vertex is of, and how far off its outside."""
    skirt_tags(mesh, figure)
    mesh.shape_key_add(name=lie_body.LYING, from_mix=False).value = 0.0


def skirt_tags(mesh, figure):
    """Note on the mesh the rings of its figure's skirt, for lie_skirt.py."""
    skirt = figure.skirt
    at = {tuple(round(c, 6) for c in figure.s.verts[number]): tag for number, tag in skirt["tags"].items()}
    tags = [(vertex.index, *at[key]) for vertex in mesh.data.vertices if (key := tuple(round(c, 6) for c in vertex.co)) in at]
    mesh["skirt"] = json.dumps({**skirt, "tags": tags})


FLAT_LINE = .08          # how far behind the leg's bone the cloth of a seat lies (rest pose, metres at scale 1)
FLAT_KEEP = .2           # the part of what stands out beyond it that is left, which keeps a skirt's two walls apart
FLAT_FROM, FLAT_TO = .85, .97   # the flattening fades out up this stretch, to the hips


def flatten_seat(mesh, loose):
    """The shape key "Seated": the backs of skirts and coats pressed against the legs, as sitting on them does. Sit and the sitting one-shots key it."""
    layers = mesh["layers"]
    moved = {}
    for vertex in mesh.data.vertices:
        x, y, z = vertex.co
        if layers[vertex.index] in loose and z < FLAT_TO and y > FLAT_LINE:
            share = min(1.0, (FLAT_TO - z) / (FLAT_TO - FLAT_FROM))
            moved[vertex.index] = (x, y - share * (1.0 - FLAT_KEEP) * (y - FLAT_LINE), z)
    if not moved:
        return
    mesh.shape_key_add(name="Basis", from_mix=False)
    key = mesh.shape_key_add(name=gp_seat.SHAPE, from_mix=False)
    for index, at in moved.items():
        key.data[index].co = at
    key.value = 0.0


def option(mesh, name, order, default):
    """Mark a mesh as one choice of the viewer's "Outfit" group."""
    for prop, value in (("option_group", "Outfit"), ("option", name), ("option_order", order), ("option_default", default)):
        mesh[prop] = value


# a jacket over what is sat on, which the seat does not pull down (grey_seat.worn_over): the part of its points a thigh may lead for it to count as one
WORN_OVER = {"fbi_agent_f": .1}


def build_into(key, coll):
    """One person of the cast in the given collection, without clips; returns its rig (tools/build_site_assets.py keys them and exports)."""
    recipe = RECIPES[key]
    mesh, rig, _scale = make(recipe, recipe["id"], coll, lies=True)
    rig["soft_seat"] = True
    if key in WORN_OVER:
        rig["worn_over"], rig["thigh_share"] = True, WORN_OVER[key]
    first, others = OUTFITS.get(key, (None, {}))
    if others:
        option(mesh, first, 0, True)
        for order, (name, pieces) in enumerate(others.items(), 1):
            extra, _own = add_mesh({**recipe, "pieces": pieces}, f"{recipe['id']}_{order}", coll, rig, lies=True)
            option(extra, name, order, False)
    return rig


def export(recipe, out, file_name=None, clips=None, **options):
    """Build one character in an empty file and write its GLB; returns its triangle count."""
    name = file_name or recipe["id"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    common.configure(reset=True, out=str(ROOT / "out"), glb=str(out), formats="glb", only={name})
    coll = common.fresh_collection(name)
    mesh, rig, scale = make(recipe, name, coll, **options)
    rig["soft_seat"] = True
    for clip in CLIPS if clips is None else clips:
        fresh_people.key_clip(rig, clip, *gp_clips.CLIPS[clip])
    gp_clips.reset(rig)
    gp_clips.CLIPS["Idle"][0](rig, 0.0)                     # measured standing, not in the last clip's first key
    common.export_glb(coll, name)
    mesh.data.calc_loop_triangles()
    tris = len(mesh.data.loop_triangles)
    print(f"BUILT {name} tris={tris} height={recipe['height']} scale={scale:.3f}")
    return tris


def all_recipes():
    """The cast, their other outfits and the proof recipes."""
    return {**RECIPES, **outfit_recipes()}


if __name__ == "__main__":
    for key in (sys.argv[1].split(",") if len(sys.argv) > 1 else RECIPES):
        export(RECIPES[key], ROOT / "out" / "fresh")
