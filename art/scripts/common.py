"""Shared helpers for the Blender asset scripts (run inside Blender, bpy only).

Conventions come from docs/assets/asset-list.md section 2: 1 unit = 1 m, origin on the floor at the
centre of the base, one collection per asset, one shared palette texture, FBX for Unity.

Typical use from a build script in this folder:

    import common
    common.setup_scene()
    coll = common.fresh_collection("GT_Bucket_01")
    ...build objects, link them to coll, give them common.palette_material()...
    common.export_fbx(coll, "Assets/Art/Global/Props/GT_Bucket_01.fbx")
"""

import contextlib
import json
import os
import sys
from pathlib import Path

import bpy
import bmesh
import compact_glb
import slots_last

PALETTE_PNG = "GlobalPalette.png"


REPO = Path(__file__).resolve().parents[2]


# ===== Where things are written =================================================================================
# Every script writes through export_fbx / export_anim_fbx / export_glb with a path such as "Assets/Art/Global/Props/GT_Bucket_01.fbx".
# That path is relative to the OUTPUT FOLDER, `out/` in this repo by default, so the scripts build standalone. To build straight into a
# Unity project (the old behaviour) set the output folder to that project's root. The settings can be given three ways, first one wins:
#     common.configure(out=..., glb=..., formats=..., only=...)    (kept in bpy.app.driver_namespace: it survives the scripts' importlib.reload)
#     the environment variables LOWPOLY_OUT, LOWPOLY_GLB, LOWPOLY_FORMATS     (set before Blender starts)
#     the defaults: out/, out/glb/, FBX only
_NS_KEYS = {"out": "lowpoly_out", "glb": "lowpoly_glb", "formats": "lowpoly_formats", "only": "lowpoly_only", "prefix": "lowpoly_prefix"}


def configure(out=None, glb=None, formats=None, only=None, prefix=None, reset=False):
    """Set the output folder (out), the folder for GLB files (glb), the formats to write ("fbx", "glb" or "fbx,glb") and, with only, a
    collection of asset names: everything else is skipped by the exporters (the scripts still build it). prefix is put in front of the name of every
    collection, object and mesh that fresh_collection, new_mesh_object and join make, so a build in a Blender file that other work shares cannot
    replace that work's collections of the same name (fresh_collection deletes the one it finds); the exported GLB nodes do not carry it.
    reset=True clears every setting first."""
    ns = bpy.app.driver_namespace
    if reset:
        for k in _NS_KEYS.values():
            ns.pop(k, None)
    for arg, val in (("out", out), ("glb", glb), ("formats", formats), ("only", only), ("prefix", prefix)):
        if val is not None:
            ns[_NS_KEYS[arg]] = val


def out_dir():
    """The output folder every relative export path is under (default out/ in the repo root)."""
    v = bpy.app.driver_namespace.get("lowpoly_out") or os.environ.get("LOWPOLY_OUT")
    return Path(v).absolute() if v else REPO / "out"      # absolute: Blender reads a relative path from the top of the drive (C:\\out)


def glb_dir():
    v = bpy.app.driver_namespace.get("lowpoly_glb") or os.environ.get("LOWPOLY_GLB")
    return Path(v).absolute() if v else out_dir() / "glb"


def formats():
    v = bpy.app.driver_namespace.get("lowpoly_formats") or os.environ.get("LOWPOLY_FORMATS") or "fbx"
    return {f.strip().lower() for f in str(v).replace(";", ",").split(",") if f.strip()}


def name_prefix():
    return bpy.app.driver_namespace.get("lowpoly_prefix") or ""


def plain(name):
    """A name without the configured prefix (what the exported files and the manifest call it)."""
    p = name_prefix()
    return name[len(p):] if p and name.startswith(p) else name


def wanted(name):
    """False when configure(only=...) is set and this asset is not in it."""
    only = bpy.app.driver_namespace.get("lowpoly_only")
    return only is None or name in only


def palette_path():
    return out_dir() / "Assets" / "Art" / "Global" / "Palette" / PALETTE_PNG

# The global palette: a 16 x 16 grid of flat swatches (256 slots). Index = row * 16 + column, row 0 at the top.
# Append only; indices are baked into the UVs of every exported model. Unused slots are magenta so a wrong
# index is obvious. (It was 8 x 8 until household furniture needed more colours; changing the grid moves every
# swatch in the texture, so re-run build_all.py afterwards.)
PALETTE = [
    ("wood_light",   "C9A06A"),   # 0
    ("wood_dark",    "6B4A2E"),   # 1
    ("metal_galv",   "A9B4BC"),   # 2
    ("metal_dark",   "4A525A"),   # 3
    ("rust",         "9A5A3A"),   # 4
    ("barn_red",     "8E2F2A"),   # 5
    ("paint_white",  "E6E2D6"),   # 6
    ("black",        "1B1B1E"),   # 7
    ("grass",        "5E8C4A"),   # 8
    ("dirt",         "7A5C3E"),   # 9
    ("straw",        "D9B957"),   # 10
    ("skin",         "D9A98B"),   # 11
    ("denim",        "3F5F8C"),   # 12
    ("cloth_red",    "B8443B"),   # 13
    ("glow_cyan",    "6FE8E0"),   # 14
    ("rubber",       "2E2E32"),   # 15
    ("pink",         "EFB3AC"),   # 16  muzzles, udders, pigs
    ("horn_cream",   "E8DDBE"),   # 17
    ("brown_coat",   "7A4A2E"),   # 18  brown cattle, horses
    ("fur_grey",     "8C8C88"),   # 19
    ("navy",         "2B3A55"),   # 20  FBI windbreakers, deputies
    ("tan_uniform",  "B79A6A"),   # 21  sheriff's office shirts
    ("hi_vis",       "D6E04A"),   # 22
    ("skin_dark",    "8D5A3B"),   # 23
    ("skin_tan",     "C58C65"),   # 24
    ("skin_pale",    "F0C9B0"),   # 25
    ("grey_suit",    "5A5F66"),   # 26
    ("gold",         "D4AF37"),   # 27  badges
    ("flannel",      "A8453A"),   # 28  farm shirts
    ("hair_black",   "1F1A17"),   # 29
    ("hair_blond",   "C9A25A"),   # 30
    ("hair_grey",    "B9B6B0"),   # 31
    ("orange_cat",   "E08A3C"),   # 32  ginger cats
    ("cream",        "E9DCC0"),   # 33  siamese bodies, light dogs
    ("golden",       "D9A441"),   # 34  retrievers
    ("tan",          "C49A5E"),   # 35  shepherds, beagles, strays
    ("dark_brown",   "4A3322"),   # 36  dachshunds, points
    ("grey_cat",     "7C8088"),   # 37  grey cats, huskies
    ("wood_grey",    "8B8578"),   # 38  weathered boards
    ("tractor_green","3F7D3A"),   # 39
    ("truck_blue",   "2F5F8F"),   # 40
    ("glass",        "9FC8D8"),   # 41
    ("paint_yellow", "E0B83A"),   # 42
    ("alien_grey",   "A9B5A4"),   # 43  Greys
    ("shadow",       "15131A"),   # 44  Shadow Entities
    ("hay",          "D8BE6A"),   # 45
    ("concrete",     "9A9A94"),   # 46
    ("rust_dark",    "6B3A28"),   # 47
    ("corn_green",   "6E9A3E"),   # 48  corn stems
    ("corn_leaf",    "8DB752"),   # 49
    ("leaf_dark",    "4F7A32"),   # 50  oak canopies, bushes
    ("bark",         "5A4630"),   # 51
    ("pine",         "2F5A3A"),   # 52
    ("rock",         "8A8A85"),   # 53
    ("corn_cob",     "E3C255"),   # 54
    ("dead_wood",    "7A7064"),   # 55
    ("fabric_green", "5E7F5A"),   # 56  upholstery, curtains
    ("fabric_mustard","C9A43A"),  # 57
    ("fabric_brown", "7A5A44"),   # 58
    ("porcelain",    "EDEDE8"),   # 59  toilets, sinks, plates
    ("wallpaper",    "D9C9A8"),   # 60  rugs, wall panels
    ("screen",       "1E2A33"),   # 61  switched-off screens
    ("linen",        "E6DFCF"),   # 62  sheets, towels
    ("fabric_blue",  "56708F"),   # 63
    ("fabric_red",   "9A3A38"),   # 64  rugs, cushions
    ("fabric_grey",  "8A8D91"),   # 65
    ("fabric_pink",  "D9A0A8"),   # 66  a child's room
    ("brick",        "A8553F"),   # 67  chimneys, fireplaces
    ("enamel_white", "F2F2EE"),   # 68  fridges, stoves
    ("enamel_cream", "EBDDB5"),   # 69  old appliances
    ("copper",       "B06A3B"),   # 70
    ("tile_blue",    "7FB3C8"),   # 71  bathrooms
    ("tile_green",   "7FA98A"),   # 72
    ("lamp_shade",   "E8D9A0"),   # 73
    ("book_red",     "8A2E2E"),   # 74
    ("book_blue",    "2E4A7A"),   # 75
    ("book_green",   "2E6A4A"),   # 76
    ("paper",        "F0EBDD"),   # 77
    ("plant_green",  "3F7A3A"),   # 78
    ("terracotta",   "C0643A"),   # 79
    ("teddy",        "A9784A"),   # 80
    ("alien_violet", "6E4FA0"),   # 81  alien trim and crystals
    ("alien_green",  "7FD36B"),   # 82  alien fuel, specimens
    ("alien_gold",   "C9A94A"),   # 83  alien hull plating
    ("alien_dark",   "3A3F4A"),   # 84  scorched alien metal
    ("siding_yellow","E3CF8A"),   # 85  house siding
    ("siding_blue",  "8FAEC4"),   # 86
    ("siding_green", "A8BDA0"),   # 87
    ("siding_grey",  "9EA3A6"),   # 88
    ("trailer_teal", "5FA5A0"),   # 89  retro trailers
    ("roof_red",     "8A3A2E"),   # 90
    ("roof_green",   "3F5F46"),   # 91
    ("shingle",      "5B5F66"),   # 92
    ("stucco",       "D9CDB5"),   # 93
    ("log",          "7B5A3C"),   # 94
    ("crust",        "C98A4B"),   # 95  bread, pastry
    ("dough",        "E8C98A"),   # 96
    ("meat_red",     "B04848"),   # 97
    ("glass_brown",  "5A3A1E"),   # 98  beer bottles
    ("glass_green",  "2F6B3E"),   # 99  wine bottles
    ("food_orange",  "E8922A"),   # 100 oranges, carrots
    ("mould",        "6F7F4A"),   # 101 spoiled food
    ("label_red",    "C0392B"),   # 102 cans
    ("label_blue",   "2F6F9F"),   # 103
    ("label_white",  "F0EFE8"),   # 104
    ("glow_green",   "5DF28A"),   # 105 lit green: the bank terminal's screen, "ready" lamps
    ("glow_red",     "FF4B3E"),   # 106 lit red: the launch terminal's screen, "locked" lamps
    ("glow_amber",   "FFB938"),   # 107 lit amber: "working" lamps, hazard marks
    ("egg_white",    "F2EBDD"),   # 108 eggs
    ("egg_brown",    "B97C4B"),   # 109
    ("egg_blue",     "B5D3CE"),   # 110 pale blue-green shells
    ("banana_yellow","F0CE3C"),   # 111 a ripe banana
    ("lettuce_heart","E2EDA0"),   # 112 the pale heart of a lettuce
    ("cheese_cut",   "F5D26A"),   # 113 the cut face of a cheese
    ("cheese_rind",  "C8841F"),   # 114 its rind: the curved side, top and bottom
    ("cheese_hole",  "E2A12C"),   # 115 the holes (dents) in the cut face
    ("apple_green",  "8FBF3A"),   # 116 green apples
    ("apple_yellow", "E8D25A"),   # 117 golden apples
    ("banana_green", "A3B24A"),   # 118 banana necks, green bananas
    ("lemon",        "F2DC3C"),   # 119
    ("pear_green",   "B5C24A"),   # 120
    ("grape_purple", "5A2E6B"),   # 121
    ("grape_green",  "A8C86A"),   # 122
    ("berry_red",    "C8243A"),   # 123 strawberries
    ("basket_orange","D9702A"),   # 124 basketballs, training cones
    ("tennis_yellow","C8E040"),   # 125 tennis balls
    ("leather_brown","9A5530"),   # 126 footballs, gloves
    ("wing_blue",    "4A90E2"),   # 127 butterfly wings
    ("beetle_green", "2F8F5A"),   # 128 beetle shells
    ("office_grey",  "B8BBBE"),   # 129 copiers, cubicle fabric
    ("office_dark",  "5C6066"),   # 130 cubicle trim, chair fabric
    ("laminate",     "D6C6A5"),   # 131 desk tops
    ("water_blue",   "8CC8E8"),   # 132 cooler jugs
    ("clear_glass",  "BFE0EC"),   # 133 see-through: window panes, jars, bottles, wings (the others named glass* are solid; see GLASS_PREFIXES)
    ("clear_brown",  "7A4F2A"),   # 134 see-through beer bottles
    ("clear_green",  "3E8F55"),   # 135 see-through wine bottles
    ("clear_water",  "5DAEDC"),   # 136 see-through water: the level in a cooler jug
    ("skin_deep",    "5C3A28"),   # 137 the deepest of the skin presets
    # a garment on a person has a swatch of its own, so that repainting it leaves the others alone: the same colour as another swatch
    ("cap_red",      "A8453A"),   # 138 the farmer's cap (flannel's colour)
    ("hat_brown",    "6B4A2E"),   # 139 the sheriff's hat (wood_dark's colour)
    ("shoe_black",   "1B1B1E"),   # 140 black shoes (black's colour)
    ("beard_grey",   "B9B6B0"),   # 141 a grey beard, apart from the hair
    ("tash_black",   "1F1A17"),   # 142 a black moustache, apart from the hair
    ("khaki_dark",   "9F8459"),   # 143 the seams and plackets of a khaki shirt
    # the same colours again, so that two areas of a coat that look alike by default can be painted apart (tools/catalog.PAINTS, the collie)
    ("black_b",      "1B1B1E"),   # 144
    ("black_c",      "1B1B1E"),   # 145
    ("tan_b",        "C49A5E"),   # 146
    ("tan_c",        "C49A5E"),   # 147
    ("tan_d",        "C49A5E"),   # 148
    ("white_b",      "E6E2D6"),   # 149
    ("rubber_b",     "2E2E32"),   # 150
    ("glow_white",   "E6FFFB"),   # 151 the heart of an energy being, phase eyes
    ("glow_violet",  "B98CFF"),   # 152 lit violet
    ("clear_cyan",   "4FD6D0"),   # 153 see-through light: veils, wisps
    ("clear_white",  "E4FAF8"),   # 154 see-through light, fading out
    ("clear_violet", "8660C8"),   # 155 the fading side of a phase entity
    ("clear_tint",   "8FAFC6"),   # 156 see-through blue-grey: a tower's curtain glass
    ("curtain_dark", "41576B"),   # 157 the dark glass band over each floor of a curtain wall
    ("clear_smoke",  "20262B"),   # 158 see-through near-black: the smoked windows of the agency cars
    ("glow_warm",    "FFD58A"),   # 159 lit warm white: holiday bulbs
]
GRID = 16
SWATCH_PX = 4
UNUSED = "FF00FF"
MATERIAL_NAME = "GlobalPalette"
# Transparent swatches: every swatch whose name starts with one of these prefixes is see-through (clear_*; the older glass* swatches stay solid, so the
# car windows and the like do not turn hollow). A face painted with one is put on a second material
# (GLASS_MATERIAL_NAME: the same palette texture, GLASS_ALPHA opaque, blended), so a model with a window or a bottle has two materials and a model
# without has one, as before. (Like the glow_ swatches, which the web viewer lights up: the name is the switch.)
GLASS_PREFIXES = ("clear_",)
GLASS_MATERIAL_NAME = "GlobalPaletteGlass"
LEAF_MATERIAL_NAME = "GlobalPaletteLeaf"      # opaque and double-sided, for single-face leaves (leaf_lib.py)
GLASS_ALPHA = 0.4
GLASS_ROUGHNESS = 0.08                                 # glossy: a pane catches the light, where the solid palette material (0.85) is matte
# Smoked windows are a third material, the same but far less see-through: by day a dark pane with only faint shapes behind it.
SMOKE_SWATCHES = ("clear_smoke",)
SMOKE_MATERIAL_NAME = "GlobalPaletteSmoke"
SMOKE_ALPHA = 0.78


def is_glass(idx):
    """True when palette swatch idx (a number) is a transparent one."""
    return idx < len(PALETTE) and PALETTE[idx][0].startswith(GLASS_PREFIXES)


def is_smoke(idx):
    """True when palette swatch idx is one of the smoked panes."""
    return idx < len(PALETTE) and PALETTE[idx][0] in SMOKE_SWATCHES


def swatch_of_uv(u, v):
    """The palette swatch index a UV lands in (the inverse of set_swatch)."""
    col = min(GRID - 1, max(0, int(u * GRID)))
    row = min(GRID - 1, max(0, int((1.0 - v) * GRID)))
    return row * GRID + col


def swatch_index(name):
    for i, (n, _) in enumerate(PALETTE):
        if n == name:
            return i
    raise KeyError(name)


def _srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _hex_rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def palette_image():
    """The palette as a Blender image, regenerated from PALETTE and saved to palette_path()."""
    size = GRID * SWATCH_PX
    img = bpy.data.images.get(PALETTE_PNG)      # reused in place so existing materials keep it
    if img is None:
        img = bpy.data.images.new(PALETTE_PNG, size, size, alpha=False)
    img.colorspace_settings.name = "sRGB"
    pixels = [0.0] * (size * size * 4)
    for i in range(GRID * GRID):
        hexcol = PALETTE[i][1] if i < len(PALETTE) else UNUSED
        r, g, b = _hex_rgb(hexcol)
        col, row = i % GRID, i // GRID
        y0 = (GRID - 1 - row) * SWATCH_PX        # image rows count from the bottom
        for y in range(y0, y0 + SWATCH_PX):
            for x in range(col * SWATCH_PX, (col + 1) * SWATCH_PX):
                o = (y * size + x) * 4
                pixels[o:o + 4] = (r, g, b, 1.0)
    img.pixels.foreach_set(pixels)
    path = palette_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    img.filepath_raw = str(path)
    img.file_format = "PNG"
    try:
        img.save()
    except RuntimeError:
        if not path.exists():                      # an existing file may be locked by the Unity editor while it imports it
            raise
    return img


def _refill_image(mat, img):
    for node in (mat.node_tree.nodes if mat.node_tree else []):    # a Blender file that other work shares can lose the image: an empty node exports flat white
        if node.type == "TEX_IMAGE" and node.image is None:
            node.image = img


def palette_material():
    img = palette_image()
    mat = bpy.data.materials.get(MATERIAL_NAME)
    if mat is not None:
        _refill_image(mat, img)
        return mat
    mat = bpy.data.materials.new(MATERIAL_NAME)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Closest"
    links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.85
    bsdf.inputs["Metallic"].default_value = 0.0
    return mat


def glass_material(name=GLASS_MATERIAL_NAME, alpha=GLASS_ALPHA):
    """The transparent twin of palette_material(): the same texture, `alpha` opaque, glossy, blended (glTF alphaMode BLEND on export)."""
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = palette_material().copy()
        mat.name = name
    else:
        _refill_image(mat, palette_image())
    _set_glass(mat, alpha)                                 # also on one already there: an older build may have left it with other settings
    return mat


SCREEN_MATERIAL_NAME = "GlobalScreen"   # a surface an engine draws on: its own UVs over the whole of it, not the palette's
SCREEN_DARK = "0E1F1C"                  # what it shows while nothing is put on it


def screen_material():
    """The material of a screen an engine draws a picture on: a plain dark image of its own, so the picture can take its place."""
    mat = bpy.data.materials.get(SCREEN_MATERIAL_NAME)
    if mat is not None:
        return mat
    img = bpy.data.images.new(SCREEN_MATERIAL_NAME, 4, 4, alpha=False)
    img.pixels.foreach_set([*_hex_rgb(SCREEN_DARK), 1.0] * 16)
    img.pack()
    mat = bpy.data.materials.new(SCREEN_MATERIAL_NAME)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = img
    links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.85
    bsdf.inputs["Metallic"].default_value = 0.0
    mat.use_backface_culling = True
    return mat


def leaf_material():
    """palette_material() under a name of its own, for a model whose object says "two_sided": the viewer and an engine draw it from both sides."""
    mat = bpy.data.materials.get(LEAF_MATERIAL_NAME)
    if mat is None:
        mat = palette_material().copy()
        mat.name = LEAF_MATERIAL_NAME
    else:
        _refill_image(mat, palette_image())
    mat.use_backface_culling = False
    return mat


def _set_glass(mat, alpha):
    """What tells the glass material from the palette one."""
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Alpha"].default_value = alpha
    bsdf.inputs["Roughness"].default_value = GLASS_ROUGHNESS
    if hasattr(mat, "surface_render_method"):              # Blender 4.2 and later
        mat.surface_render_method = "BLENDED"
    if hasattr(mat, "blend_method"):                       # earlier ones, and what the glTF exporter still reads there
        try:
            mat.blend_method = "BLEND"
        except (TypeError, AttributeError):
            pass
    mat.use_backface_culling = True


def _pane_of(idx):
    """Which material swatch idx takes: 0 the palette one, 1 glass, 2 smoked glass."""
    if is_smoke(idx):
        return 2
    return 1 if is_glass(idx) else 0


def _sync_mesh_materials(me, solid):
    """sync_materials for one mesh's data."""
    uv = me.uv_layers.active.data
    kinds = [_pane_of(swatch_of_uv(*uv[p.loop_start].uv)) for p in me.polygons]
    used = [0] + [k for k in (1, 2) if k in kinds]
    makers = (solid, glass_material, lambda: glass_material(SMOKE_MATERIAL_NAME, SMOKE_ALPHA))
    want = [makers[k]() for k in used]
    if list(me.materials) != want:
        me.materials.clear()
        for m in want:
            me.materials.append(m)
    for p, k in zip(me.polygons, kinds):
        p.material_index = used.index(k)


def sync_materials(objs):
    """Give each mesh the palette material, plus the glass one when a face is painted with a transparent swatch, and point every face at the
    right one (read from its UV, so it does not matter how the face was painted). Called when a model is exported; safe to call again."""
    for o in objs:
        if o.type == "MESH" and o.data.uv_layers and not o.get("screen"):      # a screen keeps its own material and UVs
            _sync_mesh_materials(o.data, leaf_material if o.get("two_sided") else palette_material)


def set_swatch(obj, name_or_index):
    """Point every UV of obj at the centre of one palette swatch (flat colour, no unwrapping)."""
    idx = name_or_index if isinstance(name_or_index, int) else swatch_index(name_or_index)
    col, row = idx % GRID, idx // GRID
    u = (col + 0.5) / GRID
    v = 1.0 - (row + 0.5) / GRID
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uv = me.uv_layers.active.data
    for loop in me.loops:
        uv[loop.index].uv = (u, v)


def add_box(bm, center, size, rot_deg=(0, 0, 0), taper=1.0):
    """A box in bm. taper scales the top face (z+) in x and y, for legs and horns."""
    from math import radians
    from mathutils import Euler, Matrix, Vector
    res = bmesh.ops.create_cube(bm, size=1.0)
    verts = res["verts"]
    for v in verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
        if v.co.z > 0:
            v.co.x *= taper
            v.co.y *= taper
    rot = Euler([radians(a) for a in rot_deg], "XYZ").to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(center)) @ rot, verts=verts)
    return verts


def _superellipse(n, p):
    """n unit-circle-ish points; p = 2 is an ellipse, larger is boxier."""
    from math import cos, sin, tau
    pts = []
    for i in range(n):
        a = tau * i / n
        c, s = cos(a), sin(a)
        pts.append((abs(c) ** (2 / p) * (1 if c >= 0 else -1), abs(s) ** (2 / p) * (1 if s >= 0 else -1)))
    return pts


def ring_y(y, cx, cz, hw, hh, n=10, p=2.4):
    """A ring of points in the XZ plane at height-axis y (a cross-section of something long in Y)."""
    from mathutils import Vector
    return [Vector((cx + hw * u, y, cz + hh * v)) for u, v in _superellipse(n, p)]


def ring_z(z, cx, cy, hx, hy, n=6, p=2.0):
    """A ring of points in the XY plane at height z (a cross-section of a leg, tail or horn)."""
    from mathutils import Vector
    return [Vector((cx + hx * u, cy + hy * v, z)) for u, v in _superellipse(n, p)]


def ring_x(x, cy, cz, hy, hz, n=8, p=2.0):
    """A ring of points in the YZ plane at x (a cross-section of an arm held out sideways)."""
    from mathutils import Vector
    return [Vector((x, cy + hy * u, cz + hz * v)) for u, v in _superellipse(n, p)]


def loft(bm, rings, cap=True):
    """Skin consecutive rings (equal point counts) with quads, optionally closing both ends."""
    vr = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(vr[0])
    faces = [bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])) for a, b in zip(vr, vr[1:]) for k in range(n)]
    if cap:
        faces += [bm.faces.new(vr[0]), bm.faces.new(vr[-1][::-1])]
    bmesh.ops.recalc_face_normals(bm, faces=faces)       # these only: a one-sided face drawn earlier in the same colour would be turned over


def subsurf(obj, levels=1):
    """Apply a Catmull-Clark subdivision to obj (rounds a lofted part and doubles its resolution)."""
    mod = obj.modifiers.new("Subsurf", "SUBSURF")
    mod.levels = levels
    mod.render_levels = levels
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)


def paint_faces(obj, fn):
    """Colour each face from the palette: fn(centre, normal) returns a swatch name or index."""
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uv = me.uv_layers.active.data
    for poly in me.polygons:
        pick = fn(poly.center, poly.normal)
        idx = pick if isinstance(pick, int) else swatch_index(pick)
        col, row = idx % GRID, idx // GRID
        u, v = (col + 0.5) / GRID, 1.0 - (row + 0.5) / GRID
        for li in poly.loop_indices:
            uv[li].uv = (u, v)


def smooth(obj, on=True):
    for p in obj.data.polygons:
        p.use_smooth = on


def setup_scene():
    """Metric units, 1 unit = 1 m."""
    us = bpy.context.scene.unit_settings
    us.system = "METRIC"
    us.scale_length = 1.0

def fresh_collection(name):
    """An empty collection called name under the scene collection, replacing any earlier build."""
    name = name_prefix() + name
    old = bpy.data.collections.get(name)
    if old is not None:
        # the loop removes from the live collection, so it iterates a copy
        for o in list(old.objects):  # NOSONAR
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    return coll


def new_mesh_object(name, bm, coll, swatch, flat=True):
    """Turn a bmesh into an object in coll, flat-shaded and coloured from the palette."""
    name = name_prefix() + name
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    coll.objects.link(obj)
    obj.data.materials.append(palette_material())
    if flat:
        for p in me.polygons:
            p.use_smooth = False
    set_swatch(obj, swatch)
    return obj


def join(objects, name):
    """Join objects into the first one and rename it."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    name = name_prefix() + name
    obj.name = name
    old = bpy.data.meshes.get(name)
    if old is not None and old is not obj.data and old.users == 0:
        bpy.data.meshes.remove(old)                                  # an orphan of the last build: keep the new mesh's name plain
    obj.data.name = name
    return obj


def stats(obj):
    me = obj.data
    me.calc_loop_triangles()
    d = obj.dimensions
    return (f"{obj.name}: {len(me.polygons)} faces, {len(me.loop_triangles)} tris, "
            f"size {d.x:.3f} x {d.y:.3f} x {d.z:.3f} m")


def export_anim_fbx(rig_obj, rel_path, only_active=False):
    """Export just a rig and the actions in the file as an animation-only FBX (a clip library for Unity).

    Every action in the file is exported as a take named after the action, so keep bpy.data.actions to
    the clips you mean to ship. With only_active=True only the rig's current action is written, whatever else
    the (shared) Blender file holds.
    """
    if "fbx" not in formats():
        return None
    out = out_dir() / rel_path
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    rig_obj.select_set(True)
    bpy.context.view_layer.objects.active = rig_obj
    bpy.ops.export_scene.fbx(
        filepath=str(out),
        use_selection=True,
        object_types={"ARMATURE"},
        axis_forward="-Z",
        axis_up="Y",
        global_scale=1.0,
        apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_ALL",
        bake_space_transform=False,
        add_leaf_bones=False,
        use_armature_deform_only=False,
        primary_bone_axis="Y",
        secondary_bone_axis="X",
        bake_anim=True,
        bake_anim_use_all_actions=not only_active,
        bake_anim_use_nla_strips=False,
        bake_anim_force_startend_keying=True,
        bake_anim_step=1.0,
        bake_anim_simplify_factor=0.0,
        path_mode="AUTO",
    )
    slim_fbx(out)
    return out


def add_sockets(coll):
    """Add two empties to the collection marking which way the model faces: Socket_Front on the front face and Socket_Back on the back.

    Models face -Y in Blender, which arrives as +Z (forward) in Unity, with their back at +Y. The sockets sit at the middle of those faces
    (on the floor for things that stand on it, at the middle height for wall-mounted things) with identity rotation, so in Unity a child
    called Socket_Front points the way the object looks and Socket_Back is the side to put against a wall. Returns the empties so the
    caller can delete them after exporting."""
    import mathutils
    bpy.context.view_layer.update()                                  # transforms and vertices may have changed since the last operator
    meshes = [o for o in coll.all_objects if o.type == "MESH"]
    bodies = [o for o in meshes if o.parent is None] or meshes       # doors and drawers that hang open must not move the sockets
    pts = []
    for o in bodies:
        pts += [o.matrix_world @ mathutils.Vector(c) for c in o.bound_box]
    if not pts:
        return []
    xs, ys, zs = [p.x for p in pts], [p.y for p in pts], [p.z for p in pts]
    cx = (min(xs) + max(xs)) / 2
    z = 0.0 if -0.01 <= min(zs) < 0.05 else (min(zs) + max(zs)) / 2
    made = []
    for name, y in (("Socket_Front", min(ys)), ("Socket_Back", max(ys))):
        for stale in [o for o in bpy.data.objects if o.name == name or o.name.startswith(name + ".")]:
            bpy.data.objects.remove(stale, do_unlink=True)          # a leftover would make the new empty Socket_Front.001
        e = bpy.data.objects.new(name, None)
        e.empty_display_type = "ARROWS"
        e.empty_display_size = 0.15
        e.location = (cx, y, z)
        coll.objects.link(e)
        made.append(e)
    return made


@contextlib.contextmanager
def _shown_only(coll):
    """Take the choices of an option group that are not shown first (a food's Rotten mesh) out of coll for the length of an export, then put them back: an
    FBX has no switch for them, so they would all show at once, one inside the other."""
    homes = [(o, list(o.users_collection)) for o in coll.all_objects if "option_group" in o and not o["option_default"]]
    try:
        for o, colls in homes:
            for c in colls:
                c.objects.unlink(o)
        yield
    finally:
        for o, colls in homes:
            for c in colls:
                if o.name not in c.objects:
                    c.objects.link(o)


def _is_baked_child(wrapper, scene_data):
    """Whether the FBX exporter writes this object in the space of a parent object, with both transforms baked."""
    parent = wrapper.parent
    return bool(parent and wrapper.is_object and parent.is_object and wrapper.has_valid_parent(scene_data.objects) and not wrapper.parented_to_armature
                and wrapper.use_bake_space_transform(scene_data) and parent.use_bake_space_transform(scene_data))


@contextlib.contextmanager
def _nested_parts_in_place():
    """With bake_space_transform, Blender's FBX exporter converts a child's transform right only when its parent has no parent itself: a part hung on another
    part (a zip pull on a tent's door) is written displaced. While the file is written, every baked child gets G @ local @ G^-1, the conversion at any depth."""
    from io_scene_fbx import fbx_utils
    plain_matrix = fbx_utils.ObjectWrapper.fbx_object_matrix

    def matrix(wrapper, scene_data, rest=False, local_space=False, global_space=False):
        if global_space or not _is_baked_child(wrapper, scene_data):
            return plain_matrix(wrapper, scene_data, rest=rest, local_space=local_space, global_space=global_space)
        inverse = scene_data.settings.global_matrix_inv
        return inverse.inverted() @ (wrapper.matrix_rest_local if rest else wrapper.matrix_local) @ inverse

    fbx_utils.ObjectWrapper.fbx_object_matrix = matrix
    try:
        yield
    finally:
        fbx_utils.ObjectWrapper.fbx_object_matrix = plain_matrix


def export_fbx(coll, rel_path, rigged=False, sockets=True, every_choice=False, empties=False):
    """Export one collection as FBX for Unity: -Z forward, Y up, scale 1. rel_path is under the output folder (out_dir()).

    Static meshes get their transforms baked in. Rigged ones keep bake_space_transform off, because baking rotates armature bones; Unity applies the axis conversion on import (check Bake Axis Conversion there).
    Socket_Front and Socket_Back empties (add_sockets) travel with the model unless sockets=False.
    Of an option group only the choice shown first is written, unless every_choice; a part hung on another part keeps its place.
    empties=True also writes the collection's own empty nodes (a rigged model's markers).

    Also the single place every build script calls when a model is finished, so the other formats hang off it: with "glb" in formats() a static model is also
    written as GLB (export_glb), and configure(only=...) skips the models that are not wanted. A rigged model's GLB is written by the caller, after its clips exist.
    """
    name = Path(rel_path).stem
    if not wanted(name):
        return None
    sync_materials(coll.all_objects)
    if "glb" in formats() and not rigged:
        export_glb(coll, name)
    if "fbx" not in formats():
        return None
    out = out_dir() / rel_path
    out.parent.mkdir(parents=True, exist_ok=True)
    with contextlib.nullcontext() if every_choice else _shown_only(coll), _nested_parts_in_place():
        _write_fbx(coll, out, rigged, sockets, empties)
    return out


def apply_rig_scale(coll):
    """Bake each rig's object scale into its bones, its skinned meshes (shape keys too) and its clips' bone locations, leaving scale 1 on the armature, so an
    engine gets a unit root and everything stands and moves as before. It changes the build, so it is for after anything else has been written from it."""
    from mathutils import Matrix
    for rig in [o for o in coll.all_objects if o.type == "ARMATURE"]:
        sx, sy, sz = rig.scale
        if max(abs(sx - 1), abs(sy - 1), abs(sz - 1)) < 1e-6:
            continue
        if max(abs(sx - sy), abs(sx - sz)) > 1e-6:
            raise ValueError(f"{rig.name}: cannot apply an uneven scale {tuple(rig.scale)}")
        scale = Matrix.Scale(sx, 4)
        for o in [o for o in coll.all_objects if o.type == "MESH" and o.parent == rig]:
            o.data.transform(scale @ o.matrix_parent_inverse @ o.matrix_basis, shape_keys=True)
            o.matrix_parent_inverse = Matrix.Identity(4)
            o.matrix_basis = Matrix.Identity(4)
        rig.data.transform(scale)
        rig.scale = (1.0, 1.0, 1.0)
        tracks = rig.animation_data.nla_tracks if rig.animation_data else []
        for action in {strip.action for track in tracks for strip in track.strips}:
            _scale_bone_locations(action, sx)


def _scale_bone_locations(action, factor):
    curves = [fc for layer in action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]
    for fc in curves:
        if fc.data_path.startswith("pose.bones") and fc.data_path.endswith(".location"):
            for key in fc.keyframe_points:
                for point in (key.co, key.handle_left, key.handle_right):
                    point.y *= factor
            fc.update()


def slim_fbx(path):
    """Every FBX export ends with this: texture paths made relative, constant curves at rest dropped and baked keys thinned (tools/fbx_slim.py)."""
    if not Path(path).is_file():
        return
    tools = str(Path(__file__).resolve().parents[2] / "tools")
    if tools not in sys.path:
        sys.path.append(tools)
    import fbx_slim
    fbx_slim.slim(path)


def _write_fbx(coll, out, rigged, sockets, empties):
    """export_fbx's file: the FBX of coll as it stands, with its sockets."""
    made = add_sockets(coll) if sockets else []
    bpy.ops.object.select_all(action="DESELECT")
    types = {"MESH", "ARMATURE"} if rigged else {"MESH"}
    if made or empties:
        types = types | {"EMPTY"}
    try:
        bpy.ops.export_scene.fbx(
            filepath=str(out),
            collection=coll.name,
            object_types=types,
            use_mesh_modifiers=True,
            mesh_smooth_type="FACE",
            axis_forward="-Z",
            axis_up="Y",
            global_scale=1.0,
            apply_unit_scale=True,
            apply_scale_options="FBX_SCALE_ALL",
            bake_space_transform=not rigged,
            add_leaf_bones=False,
            use_armature_deform_only=False,
            primary_bone_axis="Y",
            secondary_bone_axis="X",
            bake_anim=False,
            path_mode="AUTO",
            embed_textures=False,
        )
    finally:
        for e in made:
            bpy.data.objects.remove(e, do_unlink=True)
    slim_fbx(out)


# ===== glTF (GLB) for the web viewer ============================================================================
GLB_COPYRIGHT = "CC BY 4.0, khanjal, https://github.com/khanjal/iron-raptor-lowpoly"   # written to every GLB's asset.copyright; equals tools/stamp_glb.py COPYRIGHT (tested)
GLB_FPS = 60                                                       # the frame rate the GLB's animations are sampled at (export_glb sets the scene to it)


def stash_clip(rig_obj, action, clip_name, fps=24):
    """Park an action on the rig as an NLA track called clip_name, so export_glb writes it as an animation of that name, and clear the rig's active action.
    fps is the rate the action was keyed for (the clips differ: 24 or 60); the strip is scaled so every clip plays at its own speed in the GLB.
    Any number of clips can be stashed on one rig. The track is left muted: a live track overrides the pose the next clip's first keys are set from
    (the first keys of Walk, Run and Sit came out of the previous clip's pose, so the loop did not close). The glTF exporter (Blender 5.2.3, Khronos glTF I/O 5.2.41) writes muted tracks too, which check_site.py would catch if a later one stopped; to play a clip in
    Blender, unmute its track."""
    ad = rig_obj.animation_data_create()
    action.name = f"{rig_obj.name}:{clip_name}"                      # the clip scripts replace any action of their own name, so keep this one's out of their way
    track = ad.nla_tracks.new()
    track.name = clip_name
    track.mute = True
    strip = track.strips.new(clip_name, int(action.frame_range[0]), action)
    strip.scale = GLB_FPS / float(fps)
    ad.action = None
    return track


def clear_clips(rig_obj):
    """Remove the NLA tracks stash_clip made and the actions they used (only those: other actions in a shared file are left alone)."""
    ad = rig_obj.animation_data
    if ad is None:
        return
    used = [st.action for tr in ad.nla_tracks for st in tr.strips if st.action is not None]
    # the loop removes from the live collection, so it iterates a copy
    for tr in list(ad.nla_tracks):  # NOSONAR
        ad.nla_tracks.remove(tr)
    for a in used:
        if a.users == 0:
            bpy.data.actions.remove(a)


def _mute_clips(rigs):
    """Mute every clip track on the rigs (to measure the rest pose, not whichever clip happens to be on top at this frame); returns the tracks it muted."""
    muted = []
    for r in rigs:
        for t in (r.animation_data.nla_tracks if r.animation_data else []):
            if not t.mute:
                t.mute = True
                muted.append(t)
    return muted


def _mute_shape_clips(meshes):
    """The same for clips on shape keys (the pressed seat of one who sits), with their shapes put back to 0; returns the tracks it muted."""
    muted = []
    for o in meshes:
        keys = o.data.shape_keys
        tracks = keys.animation_data.nla_tracks if keys and keys.animation_data else []
        for t in tracks:
            if not t.mute:
                t.mute = True
                muted.append(t)
        for block in (keys.key_blocks[1:] if tracks else []):
            block.value = 0.0
    return muted


def _measure(meshes):
    """(triangles, lowest corner, highest corner) of the meshes in their current pose; the corners are zeros when there are no meshes. Measured from the
    vertices as modifiers and bones leave them: the corners of a turned mesh's own box reach past the mesh (an open lid, a sagging door)."""
    graph = bpy.context.evaluated_depsgraph_get()
    pts, tris = [], 0
    for o in meshes:
        o.data.calc_loop_triangles()
        tris += len(o.data.loop_triangles)
        pts += [o.matrix_world @ v.co for v in o.evaluated_get(graph).data.vertices]
    lo = [min(p[i] for p in pts) for i in range(3)] if pts else [0, 0, 0]
    hi = [max(p[i] for p in pts) for i in range(3)] if pts else [0, 0, 0]
    return tris, lo, hi


def _option_choice(o):
    """The choice that a mesh is, with how it acts on the other groups."""
    choice = {"name": o["option"], "node": plain(o.name)}
    if o.get("covers"):
        choice["covers"] = True
    if o.get("without"):
        choice["without"] = list(o["without"])
    return choice


def _name_tucked(groups, meshes):
    """Give each choice that has a second mesh for under a jacket the name of that."""
    small = {plain(o["tucked"]): plain(o.name) for o in meshes if "tucked" in o}
    for choice in (c for g in groups.values() for c in g["choices"] if c["node"] in small):
        choice["tucked"] = small[choice["node"]]


def option_groups(meshes):
    """The option groups among the meshes (the parts quadruped_builder's Context.make kept apart, such as the buck's antler sets), in the order they were
    made: [{"name", "default", "none" (the label of showing no choice, or None), "choices": [{"name", "node"}]}].
    A choice that `covers` (a jacket: the mesh's property "covers") has every choice with a `tucked` node shown by that one in place of its own (a mesh
    whose property "tucked" names the whole one: what a jacket leaves to be seen of a shirt). `without` (a list of group names) is what a choice leaves empty."""
    groups = {}
    for o in sorted((o for o in meshes if "option_group" in o), key=lambda o: o["option_order"]):
        g = groups.setdefault(o["option_group"], {"name": o["option_group"], "default": None, "none": None, "choices": []})
        same = next((c for c in g["choices"] if c["name"] == o["option"]), None)
        if same:
            same.setdefault("with", []).append(plain(o.name))          # several meshes shown together (the Earth's storms)
        else:
            g["choices"].append(_option_choice(o))
        if o["option_default"]:
            g["default"] = o["option"]
        if "option_none" in o:
            g["none"] = o["option_none"]
    _name_tucked(groups, meshes)
    for g in groups.values():
        if g["default"] is None and g["none"] is None:
            raise ValueError(f"option group {g['name']} has no default choice")
    return list(groups.values())


def _eyelids(rigs):
    """{turn, shift} of the eyelids of a rig that has them, for a game that blinks them itself: degrees about each bone's +X, and metres along its +Y, as the
    model stands (its root may carry a scale). Where they do not run as the dogs' do (the shift in the second half of the turn), "slide" names the way they
    run together. Each builder writes its own on its rig (pet_lids, people_lids)."""
    for r in rigs:
        if "eyelid_turn" in r:
            out = {"turn": r["eyelid_turn"], "shift": round(r["eyelid_shift"] * r.matrix_world.to_scale().y, 4)}
            if "eyelid_law" in r:
                out["slide"] = r["eyelid_law"]
            return out
    return None


def shown_first(meshes):
    """The meshes of a model as it is shown first: of each option group the default choice, and under a default that covers what is tucked."""
    first = [o for o in meshes if o.get("option_default", "option_group" not in o) and "tucked" not in o]
    if any(o.get("covers") for o in first):
        small = {o["tucked"]: o for o in meshes if "tucked" in o}
        first = [small.get(o.name, o) for o in first]
    return first


def describe(coll):
    """Facts about a built collection, in Blender's axes (x right, y back, z up, front is -y), metres: triangles, the bounding box of the meshes in their exported pose,
    the moving-part objects (child meshes of the body: their name and origin, which is the pivot), the clips on a rig, the option groups (option_groups)
    and a building's storeys (meshes tagged "storey", bottom first; their moving parts are their children).
    The triangles and the box are of the model as shown first: an option's other choices are left out."""
    rigs = [o for o in coll.all_objects if o.type == "ARMATURE"]
    meshes = [o for o in coll.all_objects if o.type == "MESH"]
    muted = _mute_clips(rigs) + _mute_shape_clips(meshes)
    bpy.context.view_layer.update()
    options = option_groups(meshes)
    tris, lo, hi = _measure(shown_first(meshes))
    for t in muted:
        t.mute = False
    clips = []
    for r in rigs:
        if r.animation_data:
            clips += [t.name for t in r.animation_data.nla_tracks]
    parts = {}
    for o in meshes:
        if o.parent is not None and o.parent.type == "MESH" and "storey" not in o and "fit" not in o and ("option_group" not in o or "moving" in o):      # an option's mesh is a choice, not a part, unless it moves
            parts[plain(o.name)] = [round(v, 4) for v in o.location]
    info = {"triangles": tris, "bbox_min": [round(v, 4) for v in lo], "bbox_max": [round(v, 4) for v in hi], "rigged": bool(rigs), "clips": clips, "part_nodes": parts}
    if options:
        info["options"] = options
    lids = _eyelids(rigs)
    if lids:
        info["eyelids"] = lids
    storeys = sorted((o for o in meshes if "storey" in o), key=lambda o: o["storey"])
    if storeys:
        info["storeys"] = [{"name": o["storey_name"], "node": plain(o.name)} for o in storeys]
    return info


def _rewrite_json(path, root, change):
    """change(doc) the JSON chunk of a GLB inside root (the binary chunk is untouched)."""
    import struct
    path = Path(path).resolve()
    if path.suffix.lower() != ".glb" or not path.is_relative_to(Path(root).resolve()):
        raise ValueError(f"not a .glb file inside {root}: {path}")
    raw = path.read_bytes()
    jlen, jtype = struct.unpack_from("<II", raw, 12)
    doc = json.loads(raw[20:20 + jlen].decode("utf-8"))
    change(doc)
    body = json.dumps(doc, separators=(",", ":")).encode("utf-8")
    body += b" " * (-len(body) % 4)
    rest = raw[20 + jlen:]
    out = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(body) + len(rest)) + struct.pack("<II", len(body), jtype) + body + rest
    # path is a .glb inside the export folder (checked above)
    path.write_bytes(out)  # NOSONAR


def _strip_prefix(path, root):
    """Take the build prefix off the node, mesh and material names in a GLB."""
    def change(doc):
        for key in ("nodes", "meshes", "materials", "skins", "animations", "scenes"):
            for item in doc.get(key, []):
                if "name" in item:
                    item["name"] = plain(item["name"])

    _rewrite_json(path, root, change)


def _no_weights(path, root):
    """Every morph target off at rest: the exporter writes whatever the frame it stood on had, and a model must load unmorphed."""
    if b'"weights":[' not in Path(path).read_bytes():
        return

    def change(doc):
        for item in [*doc.get("meshes", []), *doc.get("nodes", [])]:
            if "weights" in item:
                item["weights"] = [0.0] * len(item["weights"])

    _rewrite_json(path, root, change)


def _check_palette_materials(coll, name):
    """Every mesh must carry a palette image material: an empty image node exports a flat white model that no colour picker can repaint."""
    for o in coll.all_objects:
        if o.type != "MESH":
            continue
        mats = [m for m in o.data.materials if m is not None]
        if not mats:
            raise RuntimeError(f"{name}: mesh {o.name} has no material")
        for m in mats:
            nodes = m.node_tree.nodes if m.use_nodes and m.node_tree else []
            if not any(n.type == "TEX_IMAGE" and n.image is not None for n in nodes):
                raise RuntimeError(f"{name}: material {m.name} has no palette image")


MANY_SHAPES = 6                 # a mesh with more shape keys than this keeps only the points that each moves: most of them move few


def _gltf_options(out, rigged, info, shaped=False, sparse=False):
    """The glTF export operator's arguments for one model (only those this Blender version knows)."""
    props = bpy.ops.export_scene.gltf.get_rna_type().properties
    want = {"filepath": str(out), "export_format": "GLB", "use_selection": True, "export_apply": not rigged, "export_yup": True,
            "export_cameras": False, "export_lights": False, "export_extras": False, "export_animations": bool(info["clips"]),
            "export_animation_mode": "NLA_TRACKS", "export_force_sampling": True, "export_optimize_animation_size": True,
            "export_morph": shaped, "export_morph_animation": shaped, "export_morph_normal": False, "export_try_sparse_sk": sparse, "export_skins": rigged, "export_texcoords": True, "export_normals": True, "export_copyright": GLB_COPYRIGHT}
    return {k: v for k, v in want.items() if k in props}


def _sparse(objs, shapes):
    """Whether the shapes are stored sparsely: a model with many of them, or one that asks for it."""
    return shapes > MANY_SHAPES or any(o.get("sparse_shapes") for o in objs)


def _compact(path, objs):
    """Store the weights and coordinates of a model that asks for it in fewer bytes."""
    if any(o.get("compact") for o in objs):
        compact_glb.compact(path)


def export_glb(coll, name, rigged=None, meta=True, empties=False):
    """Export one collection as a binary glTF (GLB) for the web viewer: out_dir()/glb/<name>.glb (or glb_dir() when it was set).

    Y up (Blender's x, y, z become glTF's x, z, -y), metres. Meshes are exported with the palette material (a 64 px texture with nearest
    filtering), and a model with transparent (glass) faces also with the blended glass material. A moving part (a child mesh of the body, origin on its pivot) stays a separate node named for its role, with its origin as the node's
    origin, so the viewer can turn it. A rig is exported with the clips that stash_clip put on it, each as an animation named for its clip.
    Writes out_dir()/meta/<name>.json (meta=True) with describe(coll), for tools/make_manifest.py. empties=True also writes the collection's own empty
    nodes (a rig's markers). Returns the path."""
    if not wanted(name):
        return None
    d = glb_dir()
    d.mkdir(parents=True, exist_ok=True)
    out = d / f"{name}.glb"
    info = describe(coll)
    rigged = info["rigged"] if rigged is None else rigged
    sync_materials(coll.all_objects)                                 # (a rigged model reaches here without export_fbx having run first)
    _check_palette_materials(coll, name)
    objs = [o for o in coll.all_objects if o.type in ("MESH", "ARMATURE") or (o.type == "EMPTY" and (empties or o.get("marker")))]
    top = [o for o in objs if o.parent is None]
    saved_loc = [(o, o.location.copy()) for o in top]
    saved_sel = [o for o in bpy.context.view_layer.objects if o.select_get()]
    for o in top:
        o.location = (0.0, 0.0, 0.0) if rigged else o.location        # a rig is laid out beside the others for looking at; the file wants it at the origin
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.hide_set(False)
        o.select_set(True)
    sc = bpy.context.scene
    saved_fps = sc.render.fps
    sc.render.fps, sc.render.fps_base = GLB_FPS, 1.0
    try:
        shapes = max((len(o.data.shape_keys.key_blocks) for o in objs if o.type == "MESH" and o.data.shape_keys), default=0)
        bpy.ops.export_scene.gltf(**_gltf_options(out, rigged, info, shapes > 0, _sparse(objs, shapes)))
    finally:
        sc.render.fps = saved_fps
        for o, loc in saved_loc:
            o.location = loc
        bpy.ops.object.select_all(action="DESELECT")
        for o in saved_sel:
            o.select_set(True)
    if name_prefix():
        _strip_prefix(out, d)
    _no_weights(out, d)
    if rigged:
        slots_last.reorder(out)
    _compact(out, objs)
    if meta:
        md = out_dir() / "meta"
        md.mkdir(parents=True, exist_ok=True)
        (md / f"{name}.json").write_text(json.dumps(dict(id=name, **info), indent=1), encoding="utf-8")
    return out
