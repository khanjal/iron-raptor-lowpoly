"""The workspace decor set (art/scripts/cube_*.py; docs/assets/briefs/workspace-decor.md): how the models are built, described and painted.

Plain data like catalog_holiday.py; catalog.py merges BUILD_CUBE, ASSETS_CUBE and PAINTS_CUBE at its end.
"""

BUILD_CUBE, ASSETS_CUBE, PAINTS_CUBE = {}, {}, {}


def _group(name, common, rows):
    """One build group, its script named like it. Each row is (id, name, type, extra tags, variant group or None)."""
    BUILD_CUBE[name] = {"script": f"{name}.py", "ids": [row[0] for row in rows]}
    for aid, label, kind, extra, group in rows:
        words = f"{common} {extra} new".split()
        ASSETS_CUBE[aid] = {"name": label, "type": kind, "tags": " ".join(dict.fromkeys(words)), "group": group}


CHAIR, RUG, POSTER, FRAME = "furniture/office/chair", "decor/soft/", "decor/wall/poster", "decor/wall/frame-portrait"
LIGHTS, HOLIDAY = "decor/lighting/string-lights", "decor/holiday/"
GARLAND = HOLIDAY + "garland"
LIGHT_OAK = "Light oak"                     # a colour set

_group("cube_chairs", "office desk chair seat workspace cubicle", (
    ("GO_Chair_Gaming_01", "Gaming chair", CHAIR, "gaming racing bolsters headrest swivel casters black red", "go-chair-desk"),
    ("GO_Chair_Mesh_01", "Mesh office chair", CHAIR, "mesh ergonomic headrest swivel casters grey", "go-chair-desk"),
    ("GO_Chair_Executive_01", "Executive chair", CHAIR, "leather padded manager swivel casters brown", "go-chair-desk"),
    ("GO_Chair_Banker_01", "Banker's chair", CHAIR, "wooden oak vintage slats swivel casters", "go-chair-desk"),
    ("GO_Chair_Ball_01", "Ball chair", CHAIR, "exercise balance yoga ball casters blue", "go-chair-desk"),
))

_group("cube_floor", "indoor floor workspace cubicle office", (
    ("GH_Rug_05", "Checkered rug", RUG + "rug", "rug checker retro fringe", "gh-rug-fun"),
    ("GH_Rug_06", "Sheepskin rug", RUG + "rug", "rug sheepskin wool fluffy white", "gh-rug-fun"),
    ("GH_Rug_07", "Sunrise rug, half round", RUG + "rug", "rug half-round sunrise arches mat", "gh-rug-fun"),
    ("GH_Rug_08", "Fried egg rug", RUG + "rug", "rug egg funny novelty food", "gh-rug-fun"),
    ("GH_Rug_09", "Honeycomb rug", RUG + "rug", "rug hexagon honeycomb tiles", "gh-rug-fun"),
    ("GO_ChairMat_01", "Chair mat", "furniture/office/chair-mat", "chair mat clear plastic carpet protector", None),
    ("GH_BeanBag_01", "Bean bag", "furniture/seating/bean-bag", "seat bean bag lounge soft", None),
    ("GH_Pouf_01", "Leather pouf", "furniture/seating/pouf", "seat footstool ottoman leather moroccan stitched", None),
))

_group("cube_storage", "indoor workspace cubicle office", (
    ("GI_Fridge_Mini_01", "Mini fridge", "appliances/kitchen/fridge", "fridge compact retro drinks cans snacks", None),
    ("GH_Shelf_Cube_01", "Cube shelf with bins", "furniture/storage/cube-shelf", "shelf cube bins books storage low", None),
    ("GH_Table_Record_01", "Side cabinet with record player", "furniture/tables/table-side", "table cabinet record player turntable vinyl music", None),
    ("GO_Cart_01", "Rolling cart, three tiers", "furniture/storage/cart", "cart trolley tiers casters supplies", None),
    ("GH_Shelf_Ladder_01", "Ladder shelf", "furniture/storage/ladder-shelf", "shelf ladder leaning open display", None),
    ("GH_Shelf_Hex_01", "Honeycomb wall shelves", "furniture/storage/shelf-wall", "shelf wall hexagon honeycomb display", None),
    ("GH_SpaceHeater_01", "Oil-filled heater", "appliances/heating/space-heater", "heater radiator warm winter fins casters", None),
))

_group("cube_posters", "wall indoor workspace cubicle office art", (
    ("GD_Poster_02", "Poster, mountain lake", POSTER, "poster landscape mountains lake nature", "gd-poster-office"),
    ("GD_Poster_03", "Poster, ringed planet", POSTER, "poster space planet rocket stars", "gd-poster-office"),
    ("GD_Poster_04", "Poster, hanging cat", POSTER, "poster cat motivational funny branch", "gd-poster-office"),
    ("GD_Poster_05", "Poster, leaf", POSTER, "poster botanical leaf monstera plant", "gd-poster-office"),
    ("GD_Poster_06", "Poster, coffee", POSTER, "poster coffee cup retro word", "gd-poster-office"),
    ("GD_Poster_07", "Poster, retro sunset", POSTER, "poster sunset palms grid eighties synthwave", "gd-poster-office"),
    ("GD_Poster_08", "Poster, shapes", POSTER, "poster abstract shapes geometric midcentury", "gd-poster-office"),
    ("GD_Poster_09", "Poster, focus", POSTER, "poster motivational word rowing boat", "gd-poster-office"),
    ("GD_Frame_Abstract_01", "Framed print, arches", FRAME, "frame print abstract arch", "gd-frame-abstract"),
    ("GD_Frame_Abstract_02", "Framed print, stones", FRAME, "frame print abstract balanced stones", "gd-frame-abstract"),
    ("GD_Frame_Abstract_03", "Framed print, hills", FRAME, "frame print abstract hills sun", "gd-frame-abstract"),
    ("GD_Frame_Certificate_01", "Framed award", "decor/wall/frame-landscape", "frame award certificate diploma seal", None),
))

_group("cube_wall", "wall indoor workspace cubicle office", (
    ("GD_NeonSign_02", "Neon bolt", "decor/lighting/neon-sign", "neon glow light lightning bolt", "gd-neon-shape"),
    ("GD_NeonSign_03", "Neon heart", "decor/lighting/neon-sign", "neon glow light heart", "gd-neon-shape"),
    ("GD_HexLights_01", "Hexagon light panels", "decor/lighting/light-panels", "glow light panels hexagon gaming", None),
    ("GD_Dartboard_01", "Dartboard", "decor/wall/dartboard", "game darts bullseye sport", None),
    ("GD_WallPlanter_01", "Wall planter", "decor/plants/wall-planter", "plant pot trailing leaves green", None),
    ("GD_WallHanging_01", "Woven wall hanging", "decor/wall/wall-hanging", "weaving tapestry fringe boho wool", None),
    ("GD_PhotoString_01", "String of photos", "decor/wall/photo-string", "photos pictures pegs cord hanging", None),
    ("GD_LetterBoard_01", "Letter board", "decor/wall/letter-board", "sign letters felt message", None),
    ("GD_WallFlag_01", "Rainbow flag", "decor/wall/flag", "flag rainbow pride stripes", None),
))

_group("cube_lights", "string lights bulbs cord hanging glow wall indoor workspace cubicle", (
    ("GD_StringLights_04", "String lights, globe bulbs", LIGHTS, "globe cafe bulbs", "gd-string-lights-wall"),
    ("GD_StringLights_05", "String lights, stars", LIGHTS, "stars", "gd-string-lights-wall"),
    ("GD_StringLights_06", "Curtain lights", LIGHTS, "curtain fairy copper strands", "gd-string-lights-wall"),
    ("GD_StringLights_07", "String lights, paper lanterns", LIGHTS, "paper lanterns party colorful", "gd-string-lights-wall"),
))

_group("cube_season", "holiday festive decoration indoor workspace cubicle", (
    ("GD_TinselGarland_01", "Tinsel garland", GARLAND, "christmas winter tinsel gold wall hanging", None),
    ("GD_Stocking_01", "Christmas stocking", HOLIDAY + "stocking", "christmas winter stocking sock wall hanging red", None),
    ("GD_Snowflakes_01", "Paper snowflakes", HOLIDAY + "snowflakes", "christmas winter snow paper wall hanging white", None),
    ("GD_ChristmasTree_03", "Christmas tree, tabletop", HOLIDAY + "tree", "christmas winter tree fir baubles star desk small", None),
    ("GD_Menorah_01", "Menorah", HOLIDAY + "menorah", "hanukkah winter candles candlestick flames desk", None),
    ("GD_PaperLantern_01", "Red lantern with tassel", HOLIDAY + "lantern", "lunar new-year spring-festival lantern tassel hanging red gold", None),
    ("GD_LeafGarland_01", "Autumn leaf garland", GARLAND, "autumn fall thanksgiving leaves wall hanging", "gd-garland"),
    ("GD_ShamrockGarland_01", "Shamrock garland", GARLAND, "st-patricks spring shamrock clover green wall hanging", "gd-garland"),
    ("GD_FlowerGarland_01", "Daisy garland", GARLAND, "spring flowers daisies felt wall hanging", "gd-garland"),
    ("GD_BirthdayBanner_01", "Happy birthday banner", HOLIDAY + "banner", "birthday party banner letters wall hanging", None),
    ("GD_Balloons_01", "Bunch of balloons", HOLIDAY + "balloons", "birthday party balloons ribbons weight floor", None),
))


def _paint(aid, base, parts, *presets):
    """The named paint areas of a model and its colour sets: each set is (name, one swatch per area, in the areas' order)."""
    PAINTS_CUBE[aid] = {"base": base, "parts": parts, "presets": {name: {"set": dict(zip(parts, swatches))} for name, swatches in presets}}


# ---- furniture ----
_paint("GO_Chair_Gaming_01", "Black and red", {"Padding": "black", "Side panels": "cloth_red", "Base and arm posts": "black_b", "Armrests and wheels": "office_dark"},
       ("Black and blue", ("black", "truck_blue", "black_b", "office_dark")), ("Black and green", ("black", "tractor_green", "black_b", "office_dark")),
       ("White and pink", ("paint_white", "fabric_pink", "office_grey", "hair_grey")), ("Gray and purple", ("office_dark", "grape_purple", "black", "black")))
_paint("GO_Chair_Mesh_01", "Gray", {"Seat and mesh": "office_dark", "Frame": "office_grey", "Armrest pads": "black"},
       ("All black", ("black", "metal_dark", "office_dark")), ("Blue", ("fabric_blue", "office_grey", "black")),
       ("White and teal", ("trailer_teal", "paint_white", "office_grey")))
_paint("GO_Chair_Executive_01", "Brown", {"Upholstery": "leather_brown", "Arms and base": "wood_dark"},
       ("Black", ("black", "metal_galv")), ("Cream", ("cream", "wood_light")), ("Oxblood", ("roof_red", "wood_dark")))
_paint("GO_Chair_Banker_01", LIGHT_OAK, {"Seat and base": "wood_light", "Mechanism": "metal_dark", "Wheels": "black"},
       ("Walnut", ("wood_dark", "metal_dark", "black")), ("Black", ("black", "metal_galv", "office_dark")),
       ("Painted green", ("fabric_green", "metal_dark", "black")))
_paint("GO_Chair_Ball_01", "Blue", {"Ball": "fabric_blue", "Base and backrest": "office_dark", "Wheels": "black"},
       ("Pink", ("fabric_pink", "paint_white", "hair_grey")), ("Green", ("tile_green", "office_dark", "black")),
       ("Purple", ("grape_purple", "office_grey", "black")))
_paint("GH_Rug_05", "Cream and green", {"Light squares": "cream", "Dark squares": "fabric_green", "Fringe": "linen"},
       ("Black and white", ("paint_white", "black", "paint_white")), ("Pink and red", ("fabric_pink", "cloth_red", "cream")), ("Blue", ("siding_blue", "navy", "paint_white")),
       ("Mustard", ("cream", "fabric_mustard", "linen")))
_paint("GH_Rug_06", "White", {"Wool": "paint_white"}, ("Gray", ("hair_grey",)), ("Brown", ("fabric_brown",)), ("Pink", ("fabric_pink",)),
       ("Black", ("black",)))
_paint("GH_Rug_07", "Sunset", {"Outer arch": "terracotta", "Second arch": "fabric_mustard", "Stripes between arches": "cream", "Third arch": "fabric_pink",
                               "Sun": "paint_yellow"},
       ("Ocean", ("navy", "fabric_blue", "cream", "trailer_teal", "paint_white")),
       ("Forest", ("fabric_green", "tile_green", "cream", "fabric_mustard", "terracotta")))
_paint("GH_Rug_08", "Fried egg", {"Around the yolk": "porcelain", "Yolk": "paint_yellow", "Shine on yolk": "lemon"}, ("Green egg", ("pear_green", "tractor_green", "lettuce_heart")),
       ("Midnight", ("navy", "lamp_shade", "paint_white")))
_paint("GH_Rug_09", "Sage and mustard", {"Main tiles": "tile_green", "Second tiles": "cream", "Third tiles": "fabric_mustard"},
       ("Blue", ("fabric_blue", "siding_blue", "navy")), ("Honey", ("fabric_mustard", "lamp_shade", "terracotta")),
       ("Gray", ("hair_grey", "paint_white", "office_dark")))
_paint("GH_BeanBag_01", "Blue", {"Cover": "fabric_blue"}, ("Red", ("cloth_red",)), ("Green", ("fabric_green",)), ("Mustard", ("fabric_mustard",)),
       ("Gray", ("fabric_grey",)), ("Purple", ("grape_purple",)))
_paint("GH_Pouf_01", "Brown", {"Leather panels": "leather_brown", "Star": "terracotta", "Stitching": "cream"}, ("Black", ("black", "office_dark", "cream")), ("Cream", ("cream", "tan", "leather_brown")),
       ("Green", ("fabric_green", "tile_green", "cream")))
_paint("GI_Fridge_Mini_01", "Teal", {"Cabinet and door": "trailer_teal", "Lining": "enamel_white", "Handle and shelves": "metal_galv"},
       ("Red", ("label_red", "enamel_white", "metal_galv")), ("Cream", ("enamel_cream", "enamel_white", "metal_galv")),
       ("Black", ("black", "hair_grey", "metal_galv")), ("Pink", ("fabric_pink", "enamel_white", "metal_galv")))
_paint("GH_Shelf_Cube_01", "White and gray", {"Shelf": "enamel_white", "Bins": "fabric_grey"}, ("Oak and green", ("wood_light", "fabric_green")),
       ("Walnut and mustard", ("wood_dark", "fabric_mustard")), ("Black and red", ("black", "cloth_red")))
_paint("GH_Table_Record_01", "Walnut", {"Cabinet": "wood_dark", "Record": "black", "Record label": "label_red"}, (LIGHT_OAK, ("wood_light", "black", "label_red")),
       ("White", ("paint_white", "black", "truck_blue")), ("Gray, red record", ("office_dark", "label_red", "paint_yellow")))
_paint("GO_Cart_01", "Sage", {"Trays and frame": "tile_green", "Wheels": "rubber"}, ("White", ("paint_white", "rubber")), ("Black", ("office_dark", "black")),
       ("Pink", ("fabric_pink", "rubber")), ("Blue", ("siding_blue", "rubber")))
_paint("GH_Shelf_Ladder_01", LIGHT_OAK, {"Shelf boards": "wood_light", "Rails": "metal_dark"}, ("Walnut", ("wood_dark", "black")),
       ("White", ("paint_white", "paint_white")))
_paint("GH_Shelf_Hex_01", LIGHT_OAK, {"Frames": "wood_light", "Backs": "wood_dark"}, ("Walnut", ("wood_dark", "bark")), ("White", ("paint_white", "hair_grey")),
       ("Black", ("black", "office_dark")))
_paint("GH_SpaceHeater_01", "Cream", {"Fins": "enamel_cream", "Control box and fittings": "metal_dark"}, ("White", ("enamel_white", "office_grey")),
       ("Black", ("office_dark", "black")), ("Blue", ("siding_blue", "metal_dark")))

# ---- on the wall ----
for _id in ("GD_Frame_Abstract_01", "GD_Frame_Abstract_02", "GD_Frame_Abstract_03"):
    _paint(_id, LIGHT_OAK, {"Frame": "wood_light"}, ("Black", ("black",)), ("Walnut", ("wood_dark",)), ("White", ("paint_white",)), ("Gold", ("gold",)))
_paint("GD_Frame_Certificate_01", "Black", {"Frame": "black"}, ("Walnut", ("wood_dark",)), ("Gold", ("gold",)), ("White", ("paint_white",)))
_paint("GD_WallPlanter_01", "White pot", {"Pot": "paint_white", "Board": "wood_light"}, ("Terracotta pot", ("terracotta", "wood_light")),
       ("Black pot", ("black", "wood_dark")), ("Teal pot", ("trailer_teal", "wood_light")))
_paint("GD_WallHanging_01", "Desert", {"Cloth": "cream", "Bands": "terracotta", "Diamonds and border": "fabric_blue", "Diamond centers": "fabric_mustard", "Thin stripe": "fabric_pink"},
       ("Forest", ("cream", "fabric_green", "fabric_mustard", "terracotta", "tile_green")), ("Night", ("navy", "fabric_mustard", "fabric_pink", "cream", "siding_blue")))
_paint("GD_LetterBoard_01", "Black and oak", {"Felt": "black", "Frame": "wood_light"}, ("Pink and white", ("fabric_pink", "paint_white")),
       ("Green and walnut", ("fabric_green", "wood_dark")), ("Gray and black", ("office_dark", "black")))
_paint("GD_Dartboard_01", "Classic", {"Surround": "black", "Dark fields": "black_b", "Light fields": "cream", "Darts and rings": "cloth_red"},
       ("Blue", ("black", "navy", "paint_white", "truck_blue")), ("Gray", ("office_dark", "metal_dark", "hair_grey", "cloth_red")))
_paint("GD_StringLights_04", "Black cord", {"Cord and sockets": "black"}, ("White cord", ("paint_white",)), ("Green cord", ("pine",)))
_paint("GD_StringLights_05", "White cord", {"Cord": "paint_white"}, ("Black cord", ("black",)), ("Gold cord", ("gold",)))
_paint("GD_StringLights_06", "Copper", {"Wire": "copper"}, ("Silver", ("metal_galv",)), ("Green", ("pine",)))
_LANTERNS = ("First lantern", "Second lantern", "Third lantern", "Fourth lantern", "Fifth lantern")
_paint("GD_StringLights_07", "Party", dict(zip(_LANTERNS, ("cloth_red", "paint_yellow", "trailer_teal", "food_orange", "fabric_pink"))),
       ("All white", ("porcelain",) * 5), ("Red and gold", ("cloth_red", "gold", "cloth_red", "gold", "cloth_red")),
       ("Halloween", ("food_orange", "grape_purple", "food_orange", "grape_purple", "food_orange")))

# ---- days of the year ----
_paint("GD_TinselGarland_01", "Gold", {"Tinsel": "gold"}, ("Silver", ("metal_galv",)), ("Red", ("cloth_red",)), ("Green", ("tractor_green",)),
       ("Blue", ("truck_blue",)))
_paint("GD_Stocking_01", "Red", {"Sock": "cloth_red", "Cuff and toe": "cream", "Stripes": "pine"},
       ("Green", ("pine", "cream", "cloth_red")), ("Blue", ("navy", "paint_white", "siding_blue")), ("White", ("paint_white", "cloth_red", "cloth_red")))
_paint("GD_Snowflakes_01", "White", {"Snowflakes and thread": "paint_white"}, ("Silver", ("metal_galv",)), ("Blue", ("siding_blue",)), ("Gold", ("gold",)))
_paint("GD_ChristmasTree_03", "Green", {"Light branches": "plant_green", "Dark branches": "pine", "Star and baubles": "gold",
                                        "Band and other baubles": "cloth_red", "Pot": "fabric_mustard"},
       ("Snow white", ("paint_white", "hair_grey", "gold", "cloth_red", "fabric_mustard")),
       ("Blue and silver", ("pine", "leaf_dark", "metal_galv", "truck_blue", "paint_white")))
_paint("GD_Menorah_01", "Gold", {"Candlestick": "gold", "First candles": "paint_white", "Second candles": "label_blue"},
       ("Silver", ("metal_galv", "paint_white", "label_blue")), ("Black, white candles", ("black", "paint_white", "cream")))
_paint("GD_PaperLantern_01", "Red and gold", {"Body": "label_red", "Caps and knot": "gold", "Tassel": "cloth_red"},
       ("Gold and red", ("gold", "cloth_red", "cloth_red")), ("Pink", ("fabric_pink", "gold", "berry_red")))
_paint("GD_BirthdayBanner_01", "Rainbow", {"Letters": "paint_white", "First cards": ("label_red", "berry_red"), "Second cards": ("food_orange", "tractor_green"),
                                           "Third cards": ("paint_yellow", "grape_purple"), "Fourth cards": ("trailer_teal", "truck_blue")},
       ("Black letters", ("black",)))
_BALLOONS = ("First balloon", "Second balloon", "Third balloon", "Fourth balloon", "Fifth balloon")
_paint("GD_Balloons_01", "Party", dict(zip(_BALLOONS, ("label_red", "truck_blue", "paint_yellow", "trailer_teal", "fabric_pink"))),
       ("Pink and white", ("fabric_pink", "paint_white", "fabric_pink", "paint_white", "berry_red")),
       ("Black and gold", ("black", "gold", "black", "gold", "paint_white")),
       ("Blue", ("navy", "truck_blue", "siding_blue", "trailer_teal", "paint_white")))
