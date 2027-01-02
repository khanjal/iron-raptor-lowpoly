"""The worn accessories (art/scripts/worn_hats.py, worn_head.py, worn_body.py, worn_fifties.py, worn_future.py, worn_playful.py, worn_everyday.py, worn_explorer.py, worn_jewelry.py, worn_earrings.py, worn_party.py; docs/assets/briefs/worn.md): how the models are built, described and painted.

Plain data like catalog_holiday.py; catalog.py merges BUILD_WORN, ASSETS_WORN and PAINTS_WORN at its end. The first paint part of every item is its main
colour: a swatch that nothing else on the item uses, which a game can recolour. WEAR says at which point of art/data/wear_points.json each is worn.
"""

BUILD_WORN = {name: {"script": f"{name}.py", "ids": []} for name in ("worn_hats", "worn_head", "worn_body", "worn_fifties", "worn_future", "worn_playful", "worn_everyday", "worn_explorer", "worn_jewelry", "worn_earrings", "worn_party")}
ASSETS_WORN, PAINTS_WORN, WEAR = {}, {}, {}
HEADWEAR, NECKWEAR, BAND = "clothing/headwear/", "clothing/neckwear/", "Band and shells"
# wear point -> (build group, type path, tags)
POINTS = {
    "hat": ("worn_hats", HEADWEAR, "wearable clothing accessory hat headwear head new"),
    "brow": ("worn_hats", HEADWEAR, "wearable clothing accessory headwear head new"),
    "ears": ("worn_head", HEADWEAR, "wearable accessory headwear head ears new"),
    "top": ("worn_head", HEADWEAR, "wearable accessory headwear head ears new"),
    "lobes": ("worn_earrings", "clothing/earrings/", "wearable accessory jewelry ears earrings pair new"),
    "face": ("worn_head", "clothing/eyewear/", "wearable accessory face new"),
    "neck": ("worn_body", NECKWEAR, "wearable clothing accessory neck new"),
    "hang": ("worn_body", NECKWEAR, "wearable accessory neck chest hanging new"),
    "chest": ("worn_body", "clothing/pins/", "wearable accessory chest pin new"),
    "back": ("worn_body", "clothing/back/", "wearable accessory back straps new"),
    "wrist": ("worn_body", "clothing/wrist/", "wearable accessory wrist new"),
}


def _worn(point, aid, label, kind, extra, base, parts, presets, build=None):
    """One item: where it is worn, its words, and its paint areas (the main colour first) with a set of swatches for each preset. build: the group of a set that
    has a script of its own."""
    group, path, tags = POINTS[point]
    group = build or group
    BUILD_WORN[group]["ids"].append(aid)
    ASSETS_WORN[aid] = {"name": label, "type": "clothing/" + kind if "/" in kind else path + kind, "tags": " ".join(dict.fromkeys(f"{tags} {extra}".split())), "group": None}
    PAINTS_WORN[aid] = {"base": base, "parts": parts, "presets": {name: {"set": dict(zip(parts, swatches))} for name, swatches in presets}}
    WEAR[aid] = point


BLUE_WHITE, GREEN_GOLD, VIOLET_PINK = "Blue and white", "Green and gold", "Violet and pink"
BLUE_AND_GOLD, BLACK_AND_GOLD, WHITE_PEARLS, RED_AND_GOLD, LEAVES, LIT_FACETS = "Blue and gold", "Black and gold", "White pearls", "Red and gold", "Leaves", "Lit facets"
SHADED_FACETS, LOWER_WINGS, STRAPS, PETALS, PINK_PEARLS, BLACK_PEARLS, GLOW_GREEN, GREY_CAT = "Shaded facets", "Lower wings", "Straps", "Petals", "Pink pearls", "Black pearls", "glow_green", "grey_cat"
_worn("hat", "GW_BaseballCap_01", "Baseball cap", "cap", "cap trucker peak sport casual blue white", BLUE_WHITE,
      {"Crown": "label_blue", "Front": "paint_white", "Peak and button": "navy"},
      (("Red", ("cloth_red", "paint_white", "book_red")), ("All black", ("black", "rubber", "black_b"))))
_worn("hat", "GW_PompomBeanie_01", "Pompom beanie", "beanie", "beanie knit wool winter pompom red white", "Red and white",
      {"Knit": "berry_red", "Cuff and pompom": "paint_white"},
      (("Blue", ("label_blue", "paint_white")), ("Grey", ("fabric_grey", "cream"))))
_worn("hat", "GW_Fedora_01", "Fedora", "fedora", "fedora felt formal detective brown", "Brown",
      {"Felt": "fabric_brown", "Band": "black"},
      (("Grey", ("fabric_grey", "black")), ("Black", ("black", "fabric_red"))))
_worn("hat", "GW_CowboyHat_01", "Cowboy hat", "cowboy-hat", "cowboy western ranch brim tan", "Tan",
      {"Felt": "tan", "Band": "leather_brown", "Badge": "gold"},
      (("White", ("paint_white", "black", "metal_galv")), ("Pink", ("fabric_pink", "paint_white", "gold"))))
_worn("hat", "GW_BucketHat_01", "Bucket hat", "bucket-hat", "bucket casual festival fishing yellow", "Mustard",
      {"Cloth": "fabric_mustard", "Band and underside": "golden"},
      (("Blue", ("denim", "navy")), ("Black", ("black", "rubber"))))
_worn("hat", "GW_Beret_01", "Beret", "beret", "beret artist french wool red", "Red",
      {"Wool": "fabric_red", "Band": "black"},
      (("Navy", ("navy", "black")), ("Green", ("book_green", "black"))))
_worn("hat", "GW_FlatCap_01", "Flat cap", "flat-cap", "flat cap newsboy tweed grey", "Grey tweed",
      {"Cloth": "wood_grey", "Second stripe": "dead_wood", "Peak": "dark_brown"},
      (("Navy", ("navy", "denim", "black")), ("Green", ("fabric_green", "book_green", "dark_brown"))))
_worn("hat", "GW_TopHat_01", "Top hat", "top-hat", "top hat formal fancy magician black red", "Black and red",
      {"Silk": "black", "Band": "berry_red"},
      (("White", ("paint_white", "black")), ("Purple", ("grape_purple", "gold"))))
_worn("hat", "GW_SunHat_01", "Straw sun hat", "sun-hat", "straw sun summer garden beach ribbon pink", "Straw",
      {"Light straw": "straw", "Dark straw": "hay", "Ribbon": "fabric_pink"},
      (("Blue ribbon", ("straw", "hay", "label_blue")), ("White", ("paint_white", "linen", "black"))))
_worn("brow", "GW_Visor_01", "Sun visor", "visor", "visor sport tennis golf yellow", "Yellow",
      {"Visor": "tennis_yellow", "Underside": "fabric_green", "Padding": "paint_white"},
      (("White", ("enamel_white", "fabric_grey", "linen")), ("Pink", ("fabric_pink", "grape_purple", "paint_white"))))
_worn("hat", "GW_ChefHat_01", "Chef's hat", "chef-hat", "chef cook kitchen toque white", "White",
      {"Top": "enamel_white", "Band": "linen"},
      (("Black", ("black", "rubber")), ("Pink", ("fabric_pink", "paint_white"))))
_worn("hat", "GW_WizardHat_01", "Wizard hat", "wizard-hat", "wizard witch magic fantasy stars costume purple", "Purple",
      {"Cloth": "grape_purple", "Band": "gold", "Stars": "glow_amber", "Lining": "navy"},
      (("Blue", ("book_blue", "metal_galv", "glow_white", "black")), ("Black", ("black", "food_orange", "glow_amber", "grape_purple"))))
_worn("hat", "GW_Crown_01", "Gold crown", "crown", "crown king queen royal jewels costume gold red", "Gold",
      {"Band and points": "gold", "Velvet": "fabric_red", "Front jewels": "berry_red", "Side jewels": "label_blue"},
      (("Silver", ("metal_galv", "book_blue", "alien_violet", "glow_cyan")), ("Copper", ("copper", "book_green", "alien_green", "lemon"))))
_worn("hat", "GW_PropellerCap_01", "Propeller cap", "propeller-cap", "propeller beanie silly fun toy multicolor red yellow blue green", "Many colors",
      {"First panels and peak": "berry_red", "Second panels": "paint_yellow", "Third panels": "truck_blue", "Fourth panels": "tractor_green", "Propeller": "food_orange"},
      (("Pastel", ("fabric_pink", "lemon", "tile_blue", "tile_green", "paint_white")), ("Black and white", ("black", "paint_white", "rubber", "linen", "berry_red"))))
_worn("hat", "GW_GraduationCap_01", "Graduation cap", "graduation-cap", "graduation mortarboard school college tassel navy gold", "Navy and gold",
      {"Cap": "navy", "Tassel": "gold"},
      (("Black", ("black", "paint_white")), ("Red", ("book_red", "gold"))))
_worn("hat", "GW_SantaHat_01", "Santa hat", "santa-hat", "santa christmas holiday winter fur costume red white", "Red",
      {"Cloth": "cloth_red", "Fur": "paint_white"},
      (("Green", ("tractor_green", "paint_white")), ("Blue", ("label_blue", "paint_white"))))
_worn("top", "GW_CatEars_01", "Cat ear headband", "cat-ears", "cat ears headband costume cute black pink", "Black",
      {"Band and ears": "black", "Insides": "pink"},
      (("White", ("paint_white", "pink")), ("Orange", ("orange_cat", "cream"))))
_worn("top", "GW_BunnyEars_01", "Bunny ear headband", "bunny-ears", "bunny rabbit ears headband costume easter cute white pink", "White",
      {"Band and ears": "paint_white", "Insides": "pink"},
      (("Brown", ("teddy", "cream")), ("Black", ("black", "fabric_pink"))))
_worn("brow", "GW_FlowerCrown_01", "Flower crown", "flower-crown", "flower crown spring garden festival pink white yellow", "Pink, white and yellow",
      {"First flowers": "fabric_pink", "Second flowers": "paint_white", "Third flowers": "lemon", LEAVES: "plant_green"},
      (("Purple", ("alien_violet", "paint_white", "fabric_pink", "plant_green")), ("Sunny", ("food_orange", "lemon", "berry_red", "plant_green"))))
_worn("ears", "GW_Headphones_01", "Headphones", "headphones", "headphones music audio office teal", "Teal",
      {BAND: "trailer_teal", "Pads": "rubber", "Discs": "paint_white"},
      (("Red", ("cloth_red", "rubber", "paint_white")), ("White", ("enamel_white", "fabric_grey", "metal_galv"))))
_worn("face", "GW_GlassesRound_01", "Round glasses", "glasses", "glasses spectacles round wire gold", "Gold", {"Frame": "gold"},
      (("Black", ("black",)), ("Silver", ("metal_galv",))))
_worn("neck", "GW_BowTie_01", "Bow tie", "bow-tie", "bow tie formal party red", "Red", {"Bow": "berry_red", "Knot": "book_red"},
      (("Black", ("black", "rubber")), ("Blue", ("label_blue", "navy"))))
_worn("hang", "GW_Lanyard_01", "ID lanyard", "lanyard", "lanyard badge id card office work blue", "Blue",
      {"Strap": "truck_blue", "Card stripe": "berry_red", "Card": "label_white"},
      (("Green", ("tractor_green", "food_orange", "label_white")), ("Black", ("black", "label_blue", "label_white"))))
_worn("chest", "GW_NameTag_01", "Name tag", "name-tag", "name tag hello sticker office meeting red white", "Red", {"Tag": "cloth_red", "Field": "label_white"},
      (("Blue", ("label_blue", "label_white")), ("Green", ("tractor_green", "label_white"))))
_worn("back", "GW_Backpack_01", "Backpack, worn", "backpack", "backpack bag rucksack commute orange navy", "Orange",
      {"Pack": "food_orange", "Pocket": "basket_orange", "Straps and trim": "navy"},
      (("Green", ("fabric_green", "book_green", "dark_brown")), ("Grey", ("fabric_grey", "office_dark", "black"))))
_worn("wrist", "GW_Smartwatch_01", "Smartwatch", "watch", "watch smartwatch screen fitness pink", "Pink", {"Band": "fabric_pink", "Case": "metal_dark"},
      (("Black", ("black", "metal_galv")), ("Blue", ("label_blue", "metal_dark"))))
_worn("ears", "GW_Headset_01", "Call headset", "headset", "headset microphone call support office meeting grey", "Grey",
      {BAND: "office_dark", "Pads and foam": "rubber", "Discs": "label_blue"},
      (("White", ("enamel_white", "fabric_grey", "berry_red")), ("Black", ("black", "rubber", GLOW_GREEN))))
_worn("ears", "GW_CatHeadphones_01", "Cat ear headphones", "headphones", "headphones cat ears gaming streamer glow music purple", "Purple",
      {BAND: "alien_violet", "Glow": "glow_violet", "Pads": "rubber"},
      (("Pink", ("fabric_pink", "glow_white", "linen")), ("Black", ("black", "glow_cyan", "rubber"))))
_worn("ears", "GW_Earmuffs_01", "Earmuffs", "earmuffs", "earmuffs winter fleece cold warm blue", "Blue",
      {"Fleece": "tile_blue", "Band": "metal_dark"},
      (("Pink", ("fabric_pink", "paint_white")), ("Brown", ("teddy", "dark_brown"))))
_worn("face", "GW_GlassesSquare_01", "Square glasses", "glasses", "glasses spectacles square thick nerd black", "Black",
      {"Frame": "black"},
      (("Tortoise", ("brown_coat",)), ("Blue", ("label_blue",))))
_worn("face", "GW_GlassesCatEye_01", "Cat-eye glasses", "glasses", "glasses spectacles cat-eye retro purple", "Purple",
      {"Frame": "grape_purple"},
      (("Red", ("berry_red",)), ("Teal", ("trailer_teal",))))
_worn("face", "GW_GlassesHeart_01", "Heart glasses", "glasses", "glasses heart party love fun red pink", "Red",
      {"Frame": "berry_red"},
      (("Pink", ("fabric_pink",)), ("White", ("paint_white",))))
_worn("face", "GW_GlassesStar_01", "Star glasses", "glasses", "glasses star party fun yellow", "Yellow",
      {"Frame": "paint_yellow"},
      (("Pink", ("fabric_pink",)), ("Blue", ("label_blue",))))
_worn("face", "GW_Aviators_01", "Aviator sunglasses", "sunglasses", "sunglasses aviator pilot wire gold", "Gold",
      {"Frame": "gold", "Lenses": "alien_dark"},
      (("Silver", ("metal_galv", "label_blue")), ("Black", ("black", "rubber"))))
_worn("face", "GW_Sunglasses_01", "Sunglasses", "sunglasses", "sunglasses shades cool beach black", "Black",
      {"Frame": "rubber", "Lenses": "black"},
      (("Red", ("cloth_red", "black")), ("White", ("paint_white", "navy"))))
_worn("face", "GW_Monocle_01", "Monocle", "monocle", "monocle fancy chain gentleman gold", "Gold",
      {"Rim and chain": "gold"},
      (("Silver", ("metal_galv",)), ("Black", ("black",))))
_worn("face", "GW_EyePatch_01", "Eye patch", "face/eye-patch", "eye patch pirate costume black", "Black",
      {"Patch": "black", "Strap": "leather_brown"},
      (("Red", ("cloth_red", "black")), ("Pink", ("fabric_pink", "paint_white"))))
_worn("face", "GW_Moustache_01", "Handlebar moustache", "face/moustache", "moustache mustache handlebar disguise costume brown", "Brown",
      {"Hair": "dark_brown"},
      (("Black", ("hair_black",)), ("Ginger", ("orange_cat",)), ("Grey", ("hair_grey",))))
for _id, _label, _words in (("Classic", "Classic moustache", "trimmed office"), ("Chevron", "Chevron moustache", "thick broad seventies"),
                            ("Walrus", "Walrus moustache", "bushy big"), ("Horseshoe", "Horseshoe moustache", "biker cowboy"),
                            ("Pencil", "Pencil moustache", "thin film star"), ("Imperial", "Imperial moustache", "large whiskers fancy"),
                            ("Long", "Long moustache", "thin hanging wizard")):
    _worn("face", f"GW_Moustache{_id}_01", _label, "face/moustache", f"moustache mustache facial hair {_words} brown", "Brown", {"Hair": "dark_brown"},
          (("Black", ("hair_black",)), ("Ginger", ("orange_cat",)), ("Grey", ("hair_grey",))))
_worn("face", "GW_ClownNose_01", "Clown nose", "face/clown-nose", "clown nose red circus funny costume", "Red",
      {"Nose": "berry_red"},
      (("Blue", ("label_blue",)), ("Yellow", ("paint_yellow",))))
_worn("hang", "GW_Medal_01", "Winner's medal", "medal", "medal award winner sport ribbon gold blue", BLUE_AND_GOLD,
      {"Ribbon": "truck_blue", "Medal": "gold", "Star": "golden"},
      (("Silver", ("cloth_red", "metal_galv", "paint_white")), ("Bronze", ("tractor_green", "copper", "egg_brown"))))
_worn("hang", "GW_BeadNecklace_01", "Bead necklace", "necklace", "necklace beads jewelry teal orange", "Teal and orange",
      {"First beads": "trailer_teal", "Second beads": "food_orange", "Thread": "paint_white"},
      (("Pearls", ("porcelain", "linen", "paint_white")), (BLACK_AND_GOLD, ("black", "gold", "rubber"))))
_worn("hang", "GW_GoldChain_01", "Gold chain", "necklace", "necklace chain pendant jewelry gold", "Gold",
      {"Chain": "gold", "Pendant": "golden"},
      (("Silver", ("metal_galv", "fabric_grey")), ("Copper", ("copper", "egg_brown"))))
_worn("hang", "GW_FlowerLei_01", "Flower lei", "lei", "lei flower garland party beach summer pink yellow red", "Pink, yellow and red",
      {"First flowers": "fabric_pink", "Second flowers": "lemon", "Third flowers": "berry_red", "Vine": "leaf_dark"},
      (("White", ("paint_white", "cream", "lemon", "leaf_dark")), ("Purple", ("alien_violet", "fabric_pink", "tile_blue", "leaf_dark"))))
_worn("hang", "GW_Scarf_01", "Striped scarf", "scarf", "scarf knit wool winter stripes red cream", "Red and cream",
      {"Wool": "flannel", "Stripes": "cream"},
      (("Blue and grey", ("label_blue", "fabric_grey")), (GREEN_GOLD, ("book_green", "gold"))))
_worn("hang", "GW_Bandana_01", "Bandana", "bandana", "bandana neckerchief dots cowboy red white", "Red",
      {"Cloth": "cloth_red", "Inside": "fabric_red", "Dots": "paint_white"},
      (("Blue", ("denim", "navy", "paint_white")), ("Black", ("black", "rubber", "paint_white"))))
_worn("chest", "GW_SmileyBadge_01", "Smiley badge", "badge", "badge button smiley happy face yellow", "Yellow",
      {"Tin": "paint_yellow", "Face": "black"},
      (("Pink", ("fabric_pink", "black")), ("Green", ("alien_green", "black"))))
_worn("chest", "GW_Rosette_01", "Award rosette", "rosette", "rosette award ribbon prize employee blue gold", "Blue",
      {"Outer ribbon": "label_blue", "Tails and star": "book_blue", "Inner ribbon": "paint_white", "Middle": "gold"},
      (("Red", ("berry_red", "book_red", "paint_white", "gold")), ("Green", ("tractor_green", "pine", "cream", "gold"))))
_worn("chest", "GW_StarPin_01", "Gold star pin", "pin", "pin star award metal gold", "Gold",
      {LIT_FACETS: "gold", SHADED_FACETS: "golden"},
      (("Silver", ("metal_galv", "fabric_grey")), ("Red", ("cloth_red", "book_red"))))
_worn("back", "GW_Cape_01", "Hero cape", "cape", "cape cloak hero costume red", "Red",
      {"Cloth": "berry_red", "Lining": "book_red", "Clasps and chain": "gold"},
      (("Blue", ("truck_blue", "navy", "metal_galv")), ("Black", ("black", "fabric_red", "gold"))))
_worn("back", "GW_ButterflyWings_01", "Butterfly wings", "wings", "wings butterfly fairy costume blue black", "Blue",
      {"Upper wings": "wing_blue", LOWER_WINGS: "glow_cyan", "Edges and straps": "black"},
      (("Orange", ("food_orange", "glow_amber", "black")), ("Pink", ("fabric_pink", "glow_violet", "grape_purple"))))
_worn("back", "GW_AngelWings_01", "Angel wings", "wings", "wings angel feathers costume white gold", "White",
      {"Feathers": "enamel_white", "Middle feathers": "linen", STRAPS: "gold"},
      (("Black", ("black", "metal_dark", "metal_galv")), ("Pink", ("fabric_pink", "pink", "gold"))))
_worn("back", "GW_Jetpack_01", "Toy jetpack", "jetpack", "jetpack rocket toy space retro red silver", "Red and silver",
      {"Nose cones and fins": "cloth_red", "Tanks": "metal_galv", "Straps and frame": "metal_dark", "Dial": "paint_yellow"},
      ((BLUE_WHITE, ("label_blue", "enamel_white", "navy", "food_orange")), (GREEN_GOLD, ("tractor_green", "gold", "dark_brown", "paint_white"))))
_worn("wrist", "GW_DressWatch_01", "Leather strap watch", "watch", "watch dial leather classic formal brown gold", "Brown and gold",
      {"Strap": "leather_brown", "Case": "gold", "Dial": "paper"},
      (("Black and silver", ("rubber", "metal_galv", "paint_white")), ("Blue", ("navy", "metal_galv", "tile_blue"))))
_worn("wrist", "GW_BeadBracelet_01", "Bead bracelet", "bracelet", "bracelet beads jewelry friendship purple blue", "Purple and blue",
      {"First beads": "alien_violet", "Second beads": "tile_blue", "Charm": "gold"},
      (("Wood", ("teddy", "dark_brown", "gold")), ("Rainbow pop", ("berry_red", "lemon", "label_blue"))))

# ---- the 1950s (art/scripts/worn_fifties.py) -------------------------------------------------------------------------------------------


def _fifties(point, aid, label, kind, extra, base, parts, presets):
    _worn(point, aid, label, kind, f"1950s fifties vintage {extra}", base, parts, presets, build="worn_fifties")


_fifties("hat", "GW_PillboxHat_01", "Pillbox hat", "pillbox-hat", "pillbox formal bow teal", "Teal and white", {"Hat": "trailer_teal", "Bow": "paint_white"},
         (("Pink and black", ("fabric_pink", "black")), ("Navy", ("navy", "fabric_grey"))))
_fifties("hat", "GW_Boater_01", "Straw boater", "boater", "boater straw summer ribbon striped", "Navy and red ribbon",
         {"Straw": "straw", "Underside": "hay", "Ribbon": "navy", "Ribbon stripe": "cloth_red"},
         (("Green ribbon", ("straw", "hay", "pine", "paint_white")), ("Black ribbon", ("linen", "hay", "black", "rubber"))))
_fifties("hat", "GW_BowlerHat_01", "Bowler hat", "bowler-hat", "bowler derby felt formal gentleman black", "Black", {"Felt": "black", "Band": "grey_suit"},
         (("Brown", ("fabric_brown", "dark_brown")), ("Grey", ("fabric_grey", "black"))))
_fifties("top", "GW_HairScarf_01", "Dotted hair scarf", "hair-scarf", "hair scarf headband dots knot workshop red white", "Red", {"Scarf": "cloth_red", "Dots": "paint_white"},
         (("Blue", ("denim", "paint_white")), ("Yellow", ("paint_yellow", "black"))))
_fifties("face", "GW_GlassesBrowline_01", "Browline glasses", "glasses", "glasses spectacles browline half-rim professor black silver", "Black",
         {"Brow bar": "black", "Wire": "metal_galv"}, (("Tortoise", ("brown_coat", "gold")), ("Red", ("book_red", "metal_galv"))))
_fifties("face", "GW_GlassesReading_01", "Half-moon reading glasses", "glasses", "glasses spectacles reading half-moon librarian gold", "Gold", {"Frame": "gold"},
         (("Black", ("black",)), ("Red", ("berry_red",))))
_fifties("hang", "GW_SilkScarf_01", "Silk neck scarf", "scarf", "scarf silk neckerchief knot flight blue white", "Blue, white tips", {"Silk": "label_blue", "Tips": "paint_white"},
         (("Red", ("berry_red", "paint_white")), ("Gold", ("fabric_mustard", "navy"))))
_fifties("hang", "GW_BoloTie_01", "Bolo tie", "bolo-tie", "bolo tie cord western silver turquoise", "Black and turquoise",
         {"Cord": "black", "Clasp stone": "trailer_teal", "Clasp and tips": "metal_galv"},
         (("Brown and red", ("leather_brown", "berry_red", "gold")), ("White", ("linen", "navy", "metal_galv"))))
_fifties("chest", "GW_Carnation_01", "Buttonhole carnation", "buttonhole-flower", "flower carnation buttonhole boutonniere wedding party red", "Red",
         {PETALS: "cloth_red", "Inner petals": "berry_red"}, (("White", ("paint_white", "cream")), ("Pink", ("fabric_pink", "pink"))))
_fifties("chest", "GW_PocketPens_01", "Pocket full of pens", "pocket-pens", "pens pencil pocket protector clerk engineer office white", "White",
         {"Pocket guard": "enamel_white", "First pen": "cloth_red", "Second pen": "navy", "Pencil": "paint_yellow"},
         (("Black", ("black", "label_blue", "tractor_green", "paint_yellow")), ("Blue", ("label_blue", "black", "cloth_red", "food_orange"))))
_fifties("wrist", "GW_CharmBracelet_01", "Charm bracelet", "bracelet", "bracelet charms chain jewelry heart star gold", "Gold",
         {"Chain": "gold", "Heart": "berry_red", "Star and bell": "golden", "Coin": "metal_galv"},
         (("Silver", ("metal_galv", "fabric_pink", "fabric_grey", "gold")), ("Copper", ("copper", "book_green", "egg_brown", "metal_galv"))))

# ---- the neon future (art/scripts/worn_future.py) --------------------------------------------------------------------------------------

CYAN_LIGHT = "Cyan light"


def _future(point, aid, label, kind, extra, base, parts, presets):
    _worn(point, aid, label, kind, f"future futuristic neon cyberpunk glow {extra}", base, parts, presets, build="worn_future")


BLACK, HOT, LIT, WARM, DARK = "black", "glow_red", "glow_white", "glow_warm", "metal_dark"
BOTH = "Cyan and violet"
SLATE, CYAN, VIOLET, AMBER, WHITE = "alien_dark", "glow_cyan", "glow_violet", "glow_amber", "enamel_white"
_future("face", "GW_GlowVisor_01", "Light visor", "visor", "visor glasses wraparound robot cyan", CYAN_LIGHT, {"Light": CYAN, "Visor": SLATE},
        (("Red light", (HOT, BLACK)), ("Violet light", (VIOLET, WHITE))))
_future("face", "GW_GlassesLightRim_01", "Light-rim glasses", "glasses", "glasses spectacles rims light violet", "Violet light", {"Rims": VIOLET, "Arms": SLATE},
        ((CYAN_LIGHT, (CYAN, WHITE)), ("Amber light", (AMBER, BLACK))))
_future("ears", "GW_AntennaFins_01", "Antenna ear fins", "ear-fins", "antenna fins android robot headband white cyan", "White and cyan", {"Shell": WHITE, "Light": CYAN, "Headband": SLATE},
        (("Black and violet", ("rubber", VIOLET, BLACK)), ("Red and amber", ("cloth_red", AMBER, DARK))))
_future("neck", "GW_NeonCollar_01", "Neon collar", "collar", "collar high stiff cyan violet", BOTH, {"Collar": SLATE, "Lower light": CYAN, "Upper light": VIOLET},
        (("White collar", (WHITE, CYAN, CYAN)), ("Amber", (BLACK, AMBER, HOT))))
_future("hang", "GW_LightTie_01", "Tie with a strip of light", "tie", "tie necktie formal strip cyan violet", BOTH, {"Tie": SLATE, "Light": CYAN, "Middle light": VIOLET},
        (("Red", ("book_red", AMBER, WARM)), ("White", (WHITE, VIOLET, CYAN))))
_future("chest", "GW_HoloBadge_01", "Holographic badge", "badge", "hologram badge id card projector cyan", "Cyan", {"Picture": CYAN, "Clip": SLATE, "Bar": VIOLET, "Writing": LIT},
        (("Amber", (AMBER, WHITE, HOT, WARM)),))
_future("wrist", "GW_WristScreen_01", "Wrist screen", "smartwatch", "wrist computer screen cuff map gadget", "Dark", {"Cuff": SLATE, "Light": CYAN, "Screen": "screen"},
        (("White", (WHITE, VIOLET, BLACK)), ("Yellow", ("paint_yellow", AMBER, "screen"))))
_future("wrist", "GW_GlowBangles_01", "Glow bangles", "bracelet", "bangles bracelet rings light party", "Cyan, violet and amber", {"First ring": CYAN, "Second ring": VIOLET, "Third ring": AMBER},
        (("Violet and white", (VIOLET, LIT, LIT)), ("Green and white", (GLOW_GREEN, LIT, WARM))))
_future("back", "GW_LightWings_01", "Wings of light", "wings", "wings light fairy robot panes cyan violet", BOTH, {"First light": CYAN, "Second light": VIOLET, "Pack": SLATE},
        (("Amber and red", (AMBER, HOT, BLACK)), ("White", (LIT, WARM, WHITE))))
_future("back", "GW_ShoulderDrone_01", "Shoulder drone", "drone", "drone robot companion hover flying white", "White", {"Shell": WHITE, "Eye": CYAN, "Lamp": AMBER, "Rotors": DARK},
        (("Black", (BLACK, HOT, HOT, "metal_galv")), ("Yellow", ("paint_yellow", CYAN, VIOLET, "rubber"))))

# ---- costumes and jokes (art/scripts/worn_playful.py) ----------------------------------------------------------------------------------


def _playful(point, aid, label, kind, extra, base, parts, presets):
    _worn(point, aid, label, kind, f"costume fun party playful {extra}", base, parts, presets, build="worn_playful")


RED, GOLD, PALE, PINK, GREEN, YELLOW, BERRY, CREAM, STEEL, MAROON, NAVY, PURPLE = (
    "cloth_red", "gold", "paint_white", "pink", "apple_green", "paint_yellow", "berry_red", "cream", "metal_galv", "book_red", "navy", "alien_violet")
_playful("hat", "GW_PirateHat_01", "Pirate hat", "pirate-hat", "pirate captain skull bones black gold", BLACK_AND_GOLD, {"Hat": BLACK, "Edge": GOLD, "Skull": PALE},
         ((RED_AND_GOLD, (MAROON, GOLD, CREAM)), ("Navy and white", (NAVY, PALE, CREAM))))
_playful("hat", "GW_HornedHelmet_01", "Horned helmet", "helmet", "viking helmet horns opera steel", "Steel and gold", {"Cap": STEEL, "Bands": GOLD, "Horns": "horn_cream"},
         (("Iron and bronze", (DARK, "copper", "linen")), ("Gold", ("golden", STEEL, "dark_brown"))))
_playful("hat", "GW_FrogHat_01", "Frog hat", "animal-hat", "frog animal green cute eyes", "Green", {"Skin": GREEN, "Rim": "grape_green", "Mouth": "plant_green", "Cheeks": PINK},
         (("Pink", ("fabric_pink", CREAM, BERRY, RED)), ("Blue", ("tile_blue", "glass", NAVY, PINK))))
_playful("hat", "GW_Toadstool_01", "Toadstool hat", "mushroom-hat", "mushroom toadstool spots red white forest", "Red and white", {"Cap": RED, "Spots": PALE, "Underside": CREAM},
         (("Brown", ("teddy", CREAM, "linen")), ("Violet", (PURPLE, "fabric_pink", CREAM))))
_playful("hat", "GW_CakeHat_01", "Birthday cake hat", "cake-hat", "birthday cake candles icing pink", "Pink icing", {"Icing": PINK, "Cake": "dough", "Filling": PALE},
         (("Chocolate", ("dark_brown", "teddy", CREAM)), ("Lemon icing", ("lemon", "dough", BERRY))))
_playful("hat", "GW_JesterCap_01", "Jester's cap", "jester-cap", "jester fool joker bells violet green", "Violet and green", {"Left half": PURPLE, "Right half": GREEN, "Back horn": BERRY, "Bells and rim": GOLD},
         (("Red and black", (RED, BLACK, MAROON, GOLD)), ("Blue and yellow", ("label_blue", YELLOW, PALE, STEEL))))
_playful("top", "GW_UnicornHorn_01", "Unicorn headband", "headband", "unicorn horn ears flowers headband cream gold", "Cream and gold", {"Horn": CREAM, "Spiral": GOLD, "Headband": "fabric_pink", "Outer flowers": PURPLE, "Inner flowers": "lemon"},
         (("Silver", (PALE, STEEL, "tile_blue", "label_blue", PINK)), ("Night", (BLACK, CYAN, PURPLE, VIOLET, PINK))))
_playful("top", "GW_DevilHorns_01", "Devil horns", "headband", "devil horns headband red", "Red", {"Horns": BERRY, "Headband": BLACK}, (("Black", (BLACK, MAROON)), ("Glowing", (HOT, BLACK))))
_playful("top", "GW_Halo_01", "Halo", "headband", "halo angel ring light headband", "Warm light", {"Ring": WARM, "Headband": PALE, "Wire": STEEL}, (("White light", (LIT, PALE, STEEL)), (CYAN_LIGHT, (CYAN, SLATE, DARK))))
_playful("top", "GW_StarBoppers_01", "Star boppers", "headband", "stars springs antenna headband yellow", "Yellow", {"Stars": YELLOW, "Star edges": "golden", "Headband": PURPLE, "Springs": STEEL},
         (("Pink", ("fabric_pink", PINK, BLACK, STEEL)), ("Green", (GREEN, "plant_green", BLACK, STEEL))))
_playful("top", "GW_BigBow_01", "Big hair bow", "hair-bow", "bow ribbon hair satin red", "Red", {"Bow": BERRY, "Knot and tails": MAROON}, (("Pink", ("fabric_pink", "pink")), ("Black", (BLACK, "grey_suit")), ("Blue", ("tile_blue", "label_blue"))))
_playful("face", "GW_Glasses3D_01", "Paper 3D glasses", "glasses", "glasses 3d cinema movie paper red blue", "White", {"Card": PALE, "Left lens": RED, "Right lens": "tile_blue"}, (("Black", (BLACK, RED, "tile_blue")), ("Yellow", (YELLOW, RED, "tile_blue"))))
_playful("face", "GW_Disguise_01", "Nose and glasses disguise", "disguise", "disguise nose moustache glasses joke", "Dark hair", {"Brows and moustache": "dark_brown", "Nose": PINK, "Frame": BLACK},
         (("Grey hair", ("fur_grey", PINK, BLACK)), ("Ginger hair", ("orange_cat", PINK, MAROON))))
_playful("face", "GW_BlockShades_01", "Block shades", "sunglasses", "sunglasses pixel blocks retro computer black", "Black", {"Shades": BLACK, "Glint": PALE}, (("Pink", (BERRY, PINK)), ("Blue", (NAVY, CYAN))))
_playful("face", "GW_DiveMask_01", "Diving mask and snorkel", "goggles", "diving mask snorkel swim sea yellow", "Yellow", {"Frame and tube": YELLOW, "Skirt and strap": "rubber", "Tube end": BERRY}, (("Blue", ("label_blue", BLACK, YELLOW)), ("Pink", ("fabric_pink", "linen", PURPLE))))
_playful("back", "GW_BeeWings_01", "Bee wings", "wings", "bee wings insect stripes yellow black", "Black and yellow", {"Dark stripes": BLACK, "Pale stripes": YELLOW}, (("Brown and cream", ("dark_brown", CREAM)), ("Green fly", ("pine", GREEN))))
_playful("back", "GW_TurtleShell_01", "Turtle shell", "shell", "turtle tortoise shell animal green", "Green", {"Dark plates": "pine", "Pale plates": "plant_green", "Rim": CREAM, STRAPS: "leaf_dark"},
         (("Brown", ("dark_brown", "teddy", "tan", "leather_brown")), ("Blue", (NAVY, "label_blue", PALE, SLATE))))
_playful("back", "GW_DragonWings_01", "Dragon wings", "wings", "dragon wings bat fantasy red", "Red", {"Skin": BERRY, "Bones and straps": MAROON, "Claws": "horn_cream"},
         (("Black", ("grey_suit", BLACK, STEEL)), ("Green", (GREEN, "pine", CREAM)), ("Violet", (PURPLE, "grape_purple", GOLD))))
_playful("back", "GW_Parrot_01", "Parrot on the shoulder", "parrot", "parrot bird pirate pet shoulder red blue", "Red", {"Feathers": RED, "Wings and tail": "label_blue", "Wing tips": YELLOW}, (("Green", (GREEN, "pine", RED)), (BLUE_AND_GOLD, ("label_blue", YELLOW, NAVY))))

# ---- an ordinary day (art/scripts/worn_everyday.py) ------------------------------------------------------------------------------------


def _everyday(point, aid, label, kind, extra, base, parts, presets):
    _worn(point, aid, label, kind, f"everyday {extra}", base, parts, presets, build="worn_everyday")


SKY, TEAL, LINEN = "tile_blue", "trailer_teal", "linen"
_everyday("hat", "GW_HeadScarf_01", "Head scarf", "head-scarf", "head scarf hijab headscarf cloth faith cover", "Teal", {"Scarf": TEAL, "Pin": GOLD},
          (("Navy", (NAVY, STEEL)), ("Cream", (LINEN, GOLD)), ("Rose", ("fabric_pink", GOLD)), ("Black", (BLACK, STEEL)), ("Plum", ("grape_purple", GOLD))))
_everyday("hat", "GW_Turban_01", "Turban", "turban", "turban dastar pagri cloth faith folds", "Orange", {"Turban": "food_orange", "Under cloth": NAVY},
          (("Navy", (NAVY, "food_orange")), ("White", (LINEN, NAVY)), ("Red", (RED, PALE)), ("Black", (BLACK, MAROON)), ("Green", ("pine", "golden"))))
_everyday("hat", "GW_HeadWrap_01", "Head wrap", "head-wrap", "head wrap gele headwrap knot pattern cloth", "Red, gold and navy", {"Cloth": BERRY, "Second pattern": "golden", "Third pattern": NAVY},
          (("Blue, white and sky", ("label_blue", PALE, SKY)), ("Green, gold and maroon", ("pine", "golden", MAROON)), (VIOLET_PINK, (PURPLE, PINK, "golden"))))
_everyday("top", "GW_Kippah_01", "Kippah", "kippah", "kippah yarmulke skullcap faith cap", "Navy", {"Cap": NAVY, "Edge": PALE},
          (("Black", (BLACK, "grey_suit")), ("White", (LINEN, GOLD)), ("Red", (MAROON, GOLD))))
_everyday("hat", "GW_BikeHelmet_01", "Bike helmet", "bike-helmet", "bike bicycle helmet cycling safety commute blue", "Blue", {"Ribs": SKY, "Lower rim": PALE, "Outside": DARK},
          (("Red", (RED, PALE, BLACK)), ("Yellow", (YELLOW, BLACK, DARK)), ("White", (PALE, STEEL, BLACK))))
_everyday("hat", "GW_HardHat_01", "Hard hat", "hard-hat", "hard hat safety helmet construction site yellow", "Yellow", {"Helmet": YELLOW, "Front label": PALE},
          (("White", (PALE, "label_blue")), ("Orange", ("food_orange", PALE)), ("Blue", ("label_blue", PALE))))
_everyday("brow", "GW_Sweatband_01", "Sweatband", "sweatband", "sweatband sport gym tennis running", "White", {"Band": PALE, "Lower stripe": BERRY, "Upper stripe": "label_blue"},
          (("Black", (BLACK, YELLOW, YELLOW)), ("Red", (RED, PALE, PALE)), ("Pink", ("fabric_pink", PURPLE, SKY))))
_everyday("ears", "GW_HearingAids_01", "Hearing aids", "hearing-aid", "hearing aid deaf hard of hearing ears medical", "Cream", {"Cases": CREAM, "Tubes": PALE},
          (("Black", (BLACK, STEEL)), ("Brown", ("teddy", CREAM)), ("Red", (RED, PALE)), ("Blue", ("label_blue", SKY))))
_everyday("ears", "GW_Earbuds_01", "Earbuds", "earbuds", "earbuds earphones music wireless calls white", "White", {"Buds": PALE, "Stem ends": STEEL}, (("Black", (BLACK, DARK)), ("Green", ("pine", GOLD)), ("Pink", ("fabric_pink", PALE))))
_everyday("ears", "GW_EarPencil_01", "Pencil behind the ear", "pencil", "pencil ear writer carpenter yellow", "Yellow", {"Barrel": YELLOW}, (("Red", (RED,)), ("Green", ("pine",)), ("Blue", ("label_blue",))))
_everyday("face", "GW_FaceMask_01", "Face mask", "face-mask", "face mask medical health cold blue", "Light blue", {"Front": SKY, "Edges and loops": PALE}, (("White", (PALE, LINEN)), ("Black", (BLACK, DARK)), ("Pink", ("fabric_pink", PALE))))
_everyday("neck", "GW_TravelPillow_01", "Travel pillow", "pillow", "travel pillow neck nap flight sleep blue", "Blue", {"Pillow": "label_blue", "Bands": PALE, "Cord": DARK},
          (("Grey", ("fur_grey", DARK, BLACK)), ("Pink", ("fabric_pink", PALE, MAROON)), ("Green", ("pine", YELLOW, BLACK))))
_everyday("neck", "GW_NeckHeadphones_01", "Headphones round the neck", "neck-headphones", "headphones neck music dj red", "Red", {"Cups": BERRY, "Headband": DARK},
          (("White", (PALE, STEEL)), ("Black", (BLACK, "grey_suit")), ("Blue", (SKY, NAVY))))
_everyday("hang", "GW_Stethoscope_01", "Stethoscope", "stethoscope", "stethoscope doctor nurse medical vet teal", "Teal", {"Tube": TEAL, "Ends": STEEL}, (("Black", (BLACK, STEEL)), ("Red", (MAROON, GOLD)), ("Plum", ("grape_purple", STEEL))))
_everyday("hang", "GW_NeckCamera_01", "Camera on a strap", "camera", "camera strap photo tourist reporter red black", "Red strap", {"Strap": BERRY, "Upper case": STEEL, "Body": BLACK},
          (("Brown", ("leather_brown", STEEL, "dark_brown")), ("Black", (DARK, "grey_suit", BLACK)), ("Yellow", (YELLOW, STEEL, BLACK))))
_everyday("hang", "GW_TapeMeasure_01", "Tape measure", "tape-measure", "tape measure tailor sewing yellow", "Yellow", {"Tape": YELLOW, "Ends": STEEL}, (("White", (PALE, GOLD)), ("Pink", ("fabric_pink", STEEL))))
for _aid, _label, _extra in (("GW_RainbowPin_01", "Rainbow pin", "rainbow"), ("GW_RainbowPin_02", "Trans pride pin", "transgender trans"), ("GW_RainbowPin_03", "Bi pride pin", "bisexual bi")):
    _everyday("chest", _aid, _label, "pin", f"{_extra} pride flag pin badge stripes", "Gold rim", {"Rim": GOLD}, (("Silver rim", (STEEL,)), ("Black rim", (BLACK,))))
_everyday("chest", "GW_RibbonPin_01", "Ribbon pin", "pin", "awareness ribbon pin cause support red", "Red", {"Ribbon": BERRY, "Pin": GOLD},
          (("Pink", ("fabric_pink", GOLD)), ("Yellow", (YELLOW, STEEL)), ("Blue", ("label_blue", STEEL)), ("Lilac", (PURPLE, STEEL)), ("White", (PALE, GOLD))))


# ---- far from an office (art/scripts/worn_explorer.py) ---------------------------------------------------------------------------------


def _explorer(point, aid, label, kind, extra, base, parts, presets):
    _worn(point, aid, label, kind, f"explorer adventure {extra}", base, parts, presets, build="worn_explorer")


TEDDY, PINE, BARK, FROST, NIGHT = "teddy", "pine", "dark_brown", "office_grey", "metal_dark"
_explorer("hat", "GW_TrapperHat_01", "Trapper hat", "trapper-hat", "trapper hat winter fur flaps arctic snow warm brown", "Brown", {"Hat": TEDDY, "Fur": CREAM},
          (("Green", (PINE, "tan")), ("Navy", (NAVY, GREY_CAT)), ("Red", (BERRY, BARK))))
_explorer("hat", "GW_BushHat_01", "Bush hat", "bush-hat", "bush hat wide brim desert jungle safari brown", "Brown", {"Hat": TEDDY, "Band": BARK, "Pin and bead": GOLD},
          (("Green", ("fabric_green", BARK, GOLD)), ("Sand", ("linen", TEDDY, GOLD)), ("Black", (BLACK, MAROON, STEEL))))
_explorer("hat", "GW_CaptainCap_01", "Captain's cap", "captain-cap", "captain cap ship sea boat anchor white", "White", {"Top": PALE, "Band": NAVY, "Peak": BLACK, "Cord and anchor": GOLD},
          (("Navy", (NAVY, BLACK, "rubber", GOLD)), ("Black", (BLACK, MAROON, "rubber", STEEL))))
_explorer("hat", "GW_SailorCap_01", "Sailor's cap", "sailor-cap", "sailor cap sea boat navy white", "White", {"Brim": PALE, "Crown": "linen", "Edge": NAVY}, (("Blue", ("label_blue", SKY, PALE)), ("Red", (BERRY, MAROON, PALE))))
_explorer("hat", "GW_RainHat_01", "Rain hat", "rain-hat", "rain hat fisherman storm sea yellow", "Yellow", {"Hat": YELLOW, "Inside": NAVY}, (("Red", (BERRY, BLACK)), ("Green", (PINE, BLACK)), ("Navy", (NAVY, YELLOW))))
_explorer("hat", "GW_NetHat_01", "Hat with a net", "net-hat", "net hat insects mosquito beekeeper jungle tan", "Tan", {"Hat": "tan", "Band and cord": PINE}, (("White", (PALE, NAVY)), ("Green", ("fabric_green", BARK)), ("Hay", ("straw", MAROON))))
_explorer("hat", "GW_BubbleHelmet_01", "Glass space helmet", "space-helmet", "space helmet astronaut moon mars bubble glass", "White", {"Ring": PALE, "Sockets": "food_orange", "Catch": BERRY},
          (("Orange", ("food_orange", PALE, BLACK)), ("Blue", ("label_blue", YELLOW, BERRY)), ("Black", (BLACK, GOLD, BERRY))))
_explorer("face", "GW_SkiGoggles_01", "Ski goggles", "ski-goggles", "ski goggles snow arctic mountain orange lens", "White with a blue strap", {"Frame": PALE, "Strap": "label_blue", "Lens": "food_orange"},
          (("Black", (BLACK, BERRY, SKY)), ("Pink", ("fabric_pink", PURPLE, "glow_cyan"))))
_explorer("face", "GW_GlacierGlasses_01", "Glacier glasses", "glacier-glasses", "glacier glasses sunglasses round leather snow mountain", "Brown leather", {"Shields": "leather_brown", "Frame": STEEL, "Lens": BLACK},
          (("Black leather", (NIGHT, GOLD, BLACK)), ("White leather", (PALE, STEEL, BLACK))))
_explorer("back", "GW_TrekPack_01", "Trekking pack", "backpack", "trekking pack backpack hiking camping mat bottle cup green", "Green", {"Bag": PINE, "Lid and pockets": "fabric_green", "Mat": YELLOW, "Cup": BERRY, "Bottle": "food_orange"},
          (("Blue", (NAVY, "label_blue", "food_orange", YELLOW, STEEL)), ("Red", (MAROON, BERRY, NIGHT, PALE, SKY))))
_explorer("back", "GW_LifePack_01", "Life-support pack", "life-pack", "life support pack astronaut space oxygen tanks hoses white", "White", {"Box": PALE, "Tanks and straps": FROST, "Tank rings": "food_orange"},
          (("Orange", ("food_orange", PALE, BLACK)), ("Black", (BLACK, "grey_suit", GOLD))))
_explorer("back", "GW_BackSnowshoes_01", "Snowshoes on the back", "snowshoes", "snowshoes snow winter arctic wood", "Wood", {"Frames": "tan", "Web": CREAM, "Ties": BARK}, (("Red", (BERRY, PALE, BLACK)), ("Blue", ("label_blue", PALE, NAVY))))
_explorer("neck", "GW_KnitCollar_01", "Knitted collar", "knit-collar", "knitted collar snood scarf winter warm wool", "Brown and cream", {"Outer rolls": TEDDY, "Middle roll": CREAM},
          (("White and red", (BERRY, PALE)), ("Navy and grey", (NAVY, GREY_CAT)), ("Green and sand", (PINE, "tan"))))
_explorer("hang", "GW_NeckBinoculars_01", "Binoculars on a strap", "binoculars", "binoculars strap birds watching sea green", "Green", {"Barrels": PINE, "Strap": TEDDY, "Ends": BLACK},
          (("Black", (NIGHT, BERRY, BLACK)), ("Sand", ("tan", BARK, BLACK)), ("Blue", ("label_blue", YELLOW, BLACK))))
_explorer("hang", "GW_NeckCompass_01", "Compass on a cord", "compass", "compass cord brass north direction", "Brass", {"Case": GOLD, "Cord": "leather_brown"}, (("Silver", (STEEL, BLACK)), ("Copper", ("copper", NAVY))))
for _aid, _label, _extra, _edge in (("GW_Patch_01", "Mountain patch", "mountain sun climbing", BERRY), ("GW_Patch_02", "Moon patch", "moon rocket space", PALE), ("GW_Patch_03", "Sailing patch", "sail boat sea waves", YELLOW)):
    _explorer("chest", _aid, _label, "patch", f"{_extra} patch badge stitched round", "As stitched", {"Rim": _edge}, (("Black rim", (BLACK,)), ("Green rim", ("plant_green",))))
_explorer("chest", "GW_ChestRadio_01", "Radio on the chest", "radio", "radio walkie talkie chest clip yellow", "Yellow", {"Case": YELLOW, "Front and antenna": BLACK}, (("Orange", ("food_orange", BLACK)), ("Black", (NIGHT, BLACK)), ("Blue", ("label_blue", BLACK))))
_explorer("wrist", "GW_RopeBracelet_01", "Rope bracelet", "bracelet", "rope bracelet plaited cord orange green", "Orange and green", {"First cord": "food_orange", "Second cord": PINE, "Clasp": BLACK},
          (("White and blue", ("label_blue", PALE, BLACK)), ("Red and black", (BERRY, BLACK, STEEL)), ("Pink and violet", ("fabric_pink", PURPLE, PALE))))


# ---- jewelry and watches (art/scripts/worn_jewelry.py) ---------------------------------------------------------------------------------


def _jewelry(point, aid, label, kind, extra, base, parts, presets):
    _worn(point, aid, label, kind, f"jewelry elegant {extra}", base, parts, presets, build="worn_jewelry")


PEARL, FAIR, RUBBER, LILAC = "porcelain", "golden", "rubber", "fabric_pink"
WATCH, NECKLACE, PENDANT, BROOCH, PEARLS, APPLE_GREEN, WING_GLASS = "watch", "necklace", "pendant", "brooch", "Pearls", GREEN, "glass"
IN_SILVER = ("Silver", (STEEL, "fabric_grey"))
_jewelry("hang", "GW_PearlNecklace_01", "Pearl necklace", NECKLACE, "pearls necklace classic formal white", WHITE_PEARLS, {PEARLS: PEARL, "Clasp": GOLD}, ((PINK_PEARLS, ("pink", GOLD)), (BLACK_PEARLS, ("grey_suit", STEEL))))
_jewelry("hang", "GW_Locket_01", "Heart locket", "locket", "locket heart chain love gold", "Gold", {"Chain and heart": GOLD, "Flower": PALE}, (("Silver", (STEEL, SKY)), ("Copper", ("copper", "pink"))))
_jewelry("hang", "GW_GemPendant_01", "Gem on a chain", PENDANT, "gem stone drop chain necklace blue silver", "Blue and silver", {"Chain and setting": STEEL, LIT_FACETS: SKY, SHADED_FACETS: "label_blue"},
         ((GREEN_GOLD, (GOLD, APPLE_GREEN, "pine")), (RED_AND_GOLD, (GOLD, "fabric_red", MAROON)), ("Violet and silver", (STEEL, "alien_violet", "navy"))))
_jewelry("hang", "GW_MoonPendant_01", "Moon and star", PENDANT, "moon star crescent chain necklace night silver gold", "Silver and gold", {"Moon and chain": STEEL, "Star": GOLD}, (("Gold", (GOLD, PALE)), ("Black", (BLACK, STEEL))))
_jewelry("hang", "GW_KeyNecklace_01", "Old key on a cord", PENDANT, "key cord necklace antique brass secret", "Brass", {"Key": GOLD, "Cord": BLACK}, (("Iron", (NIGHT, "leather_brown")), ("Copper", ("copper", NAVY))))
_jewelry("chest", "GW_Cameo_01", "Cameo brooch", BROOCH, "cameo brooch portrait profile antique teal", "Teal", {"Ground": "trailer_teal", "Portrait": CREAM, "Frame": GOLD},
         (("Brown", ("leather_brown", CREAM, GOLD)), ("Black", (BLACK, PALE, STEEL)), ("Rose", (LILAC, PALE, GOLD))))
_jewelry("chest", "GW_ButterflyBrooch_01", "Butterfly brooch", BROOCH, "butterfly brooch enamel violet pink", VIOLET_PINK, {"Upper wings": PURPLE, LOWER_WINGS: "pink", "Rims": GOLD},
         (("Blue", ("label_blue", SKY, STEEL)), ("Orange", ("food_orange", YELLOW, BLACK)), ("Green", ("pine", APPLE_GREEN, GOLD))))
_jewelry("chest", "GW_BeeBrooch_01", "Bee brooch", BROOCH, "bee brooch insect stripes yellow black", "Yellow and black", {"Light stripes": YELLOW, "Dark stripes": BLACK, "Wings": WING_GLASS, "Rims": GOLD},
         (("Silver", (PALE, NIGHT, WING_GLASS, STEEL)), ("Pink", ("pink", MAROON, PALE, GOLD))))
_jewelry("chest", "GW_LeafBrooch_01", "Leaf brooch", BROOCH, "leaf brooch sprig pearls gold", "Gold", {"Lit halves": GOLD, "Shaded halves": FAIR, PEARLS: PEARL}, (("Silver", (STEEL, "fabric_grey", SKY)), ("Autumn", ("food_orange", "rust", GOLD))))
_jewelry("top", "GW_Tiara_01", "Tiara", "tiara", "tiara crown princess stones pearls party silver", "Silver", {"Band and points": STEEL, "Large stones": SKY, "Small stones": "pink"},
         (("Gold", (GOLD, "fabric_red", APPLE_GREEN)), ("Black", (BLACK, PURPLE, BERRY))))
_jewelry("top", "GW_VelvetBand_01", "Velvet hair band", "hair-band", "hair band velvet pearls padded navy", "Navy", {"Band": NAVY, PEARLS: PEARL}, (("Red", (MAROON, PALE)), ("Green", ("pine", GOLD)), ("Pink", (LILAC, PALE))))
_jewelry("wrist", "GW_DiverWatch_01", "Diver's watch", WATCH, "watch diver sea sport rubber blue black", "Black and blue", {"Strap": RUBBER, "Ring": "label_blue", "Case": STEEL, "Dial": NAVY},
         (("Orange", (RUBBER, "food_orange", STEEL, BLACK)), ("Green", ("pine", "plant_green", GOLD, BLACK))))
_jewelry("wrist", "GW_ChronoWatch_01", "Chronograph", WATCH, "watch chronograph steel links racing pilot", "Steel", {"Links and case": STEEL, "Middle links": "fabric_grey", "Dial": PALE, "Small dials": NAVY},
         (("Gold", (GOLD, FAIR, CREAM, BARK)), ("Black", (NIGHT, BLACK, "grey_suit", BLACK))))
_jewelry("wrist", "GW_DigitalWatch_01", "Digital watch", WATCH, "watch digital plastic retro figures dark yellow", "Dark and yellow", {"Case and strap": NIGHT, "Face": YELLOW}, (("Blue", (NAVY, SKY)), ("Pink", (LILAC, PALE)), ("White", (PALE, BERRY))))
_jewelry("wrist", "GW_CalculatorWatch_01", "Calculator watch", WATCH, "watch calculator keys retro nerd black", "Black", {"Case and strap": BLACK, "Keys": NIGHT, "Side keys": "food_orange", "Plate": STEEL},
         (("Gold", ("leather_brown", BARK, BERRY, GOLD)), ("White", (PALE, "grey_suit", "label_blue", FROST))))
_jewelry("chest", "GW_NurseWatch_01", "Nurse's watch", WATCH, "watch nurse hanging fob pin blue", "Blue", {"Case and pin": SKY, "Second hand": BERRY}, (("Pink", (LILAC, MAROON)), ("Green", ("tile_green", BERRY)), ("Gold", (GOLD, BERRY))))
_jewelry("chest", "GW_PocketWatch_01", "Pocket watch", WATCH, "watch pocket chain antique gold", "Gold", {"Case and chain": GOLD, "Dial": CREAM}, (("Silver", (STEEL, PALE)), ("Copper", ("copper", CREAM))))
_jewelry("wrist", "GW_GoldCuff_01", "Gold cuff", "bracelet", "cuff bracelet broad gold", "Gold", {"Cuff": GOLD, "Wave": FAIR}, (IN_SILVER, ("Copper and teal", ("copper", "trailer_teal"))))
_jewelry("wrist", "GW_Bangles_01", "Bangles", "bracelet", "bangles bracelet party red green gold", "Red, green and gold", {"First bangles": BERRY, "Second bangles": "pine", "Metal bangles": GOLD},
         ((BLUE_WHITE, ("label_blue", PALE, STEEL)), (VIOLET_PINK, (PURPLE, "pink", GOLD))))
_jewelry("wrist", "GW_PearlBracelet_01", "Pearl bracelet", "bracelet", "pearls bracelet heart white gold", WHITE_PEARLS, {PEARLS: PEARL, "Beads and heart": GOLD}, ((PINK_PEARLS, ("pink", GOLD)), (BLACK_PEARLS, ("grey_suit", STEEL))))
_jewelry("wrist", "GW_FriendshipBracelet_01", "Friendship bracelet", "bracelet", "friendship woven bracelet colorful camp", "Teal, yellow, red and white",
         {"First thread": "trailer_teal", "Second thread": YELLOW, "Third thread": BERRY, "Fourth thread": PALE}, (("Sunset", ("food_orange", "pink", PURPLE, YELLOW)), ("Sea", (NAVY, SKY, "label_blue", PALE)), ("Forest", ("pine", APPLE_GREEN, BARK, CREAM))))


# ---- earrings (art/scripts/worn_earrings.py) -------------------------------------------------------------------------------------------


def _earrings(aid, label, kind, extra, base, parts, presets):
    _worn("lobes", aid, label, kind, extra, base, parts, presets)


STUDS = "Studs"
_earrings("GW_HoopEarrings_01", "Hoop earrings", "hoops", "hoops round classic gold", "Gold", {"Hoops": GOLD, STUDS: FAIR}, (("Silver", (STEEL, "fabric_grey")), ("Black", (BLACK, STEEL)), ("Copper", ("copper", GOLD))))
_earrings("GW_PearlEarrings_01", "Pearl earrings", "studs", "pearls studs classic formal white gold", WHITE_PEARLS, {PEARLS: PEARL, "Cups": GOLD}, ((PINK_PEARLS, ("pink", GOLD)), (BLACK_PEARLS, ("grey_suit", STEEL))))
_earrings("GW_DropEarrings_01", "Gem drop earrings", "drops", "gems drops stones formal blue silver", "Blue and silver", {LIT_FACETS: SKY, SHADED_FACETS: "label_blue", "Settings": STEEL, "Top stones": PALE},
          ((GREEN_GOLD, (APPLE_GREEN, "pine", GOLD, PALE)), (RED_AND_GOLD, ("fabric_red", MAROON, GOLD, PALE)), ("Violet and silver", ("alien_violet", "navy", STEEL, PALE))))
_earrings("GW_StarEarrings_01", "Star earrings", "stars", "stars chain night yellow silver", "Yellow and silver", {"Large stars": YELLOW, "Chains and small stars": STEEL}, (("Silver", (PALE, STEEL)), ("Pink and gold", (LILAC, GOLD)), (BLUE_AND_GOLD, ("label_blue", GOLD))))
_earrings("GW_FeatherEarrings_01", "Feather earrings", "feathers", "feathers bead boho festival teal", "Teal", {"Long feathers": "trailer_teal", "Short feathers": PALE, "Long tips": NAVY, "Beads": BERRY, "Studs and quills": STEEL},
          (("Brown", ("leather_brown", CREAM, BARK, "trailer_teal", GOLD)), ("Sunset", ("food_orange", YELLOW, MAROON, PURPLE, GOLD))))
_earrings("GW_ClipEarrings_01", "Round clip-on earrings", "clip-ons", "clip-ons round enamel 1950s retro red gold", RED_AND_GOLD, {"Enamel": BERRY, "Rims": GOLD},
          (("White", (PALE, GOLD)), ("Turquoise", ("trailer_teal", GOLD)), ("Black", (BLACK, STEEL))))
_earrings("GW_TasselEarrings_01", "Tassel earrings", "tassels", "tassels silk party pink gold", "Pink", {"Tassels": LILAC, "Caps": GOLD}, (("Green", ("pine", GOLD)), ("Blue", ("label_blue", STEEL)), ("Yellow", (YELLOW, GOLD))))
_earrings("GW_LightEarrings_01", "Light bar earrings", "light-bars", "glow neon light future cyberpunk cyan", "Cyan", {"Bars": CYAN, "Frames": DARK, "Stud lights": "glow_violet"},
          (("Green", (GLOW_GREEN, BLACK, "glow_white")), ("Red", ("glow_red", DARK, "glow_amber")), ("Purple", ("glow_violet", PALE, CYAN))))
_earrings("GW_CherryEarrings_01", "Cherry earrings", "cherries", "cherries fruit cute fun summer red", "Red", {"Cherries": BERRY, "Stalks and leaves": "plant_green"}, (("Yellow", (YELLOW, "pine")), ("Dark", (MAROON, APPLE_GREEN))))
_earrings("GW_SunMoonEarrings_01", "Sun and moon earrings", "sun-moon", "sun moon star celestial odd gold silver", "Gold and silver", {"Sun and star": YELLOW, "Chains and studs": GOLD, "Moon": STEEL}, (("Copper", ("food_orange", "copper", PALE)), ("Blue", (SKY, STEEL, "label_blue"))))
_earrings("GW_DiceEarrings_01", "Dice earrings", "dice", "dice game lucky fun red", "Red", {"Dice": BERRY, "Dots": PALE, "Chains": STEEL}, (("White", (PALE, BLACK, STEEL)), ("Blue", ("label_blue", PALE, STEEL)), ("Black", (BLACK, PALE, GOLD))))
_earrings("GW_DaisyEarrings_01", "Daisy earrings", "daisies", "daisies flowers enamel summer white yellow", "White", {PETALS: PALE, "Middles": YELLOW, STUDS: GOLD}, (("Pink", (LILAC, YELLOW, GOLD)), ("Blue", ("label_blue", PALE, STEEL)), ("Orange", ("food_orange", BARK, GOLD))))


# ---- for a party (art/scripts/worn_party.py) -------------------------------------------------------------------------------------------


def _party(point, aid, label, kind, extra, base, parts, presets):
    _worn(point, aid, label, kind, f"party {extra}", base, parts, presets, build="worn_party")


NOSES = "noses/"
_party("top", "GW_Fascinator_01", "Cocktail hat with a net", "fascinator", "fascinator cocktail hat net feather wedding 1950s formal wine", "Wine red", {"Hat and feather": "fabric_red", "Net and ribbon": BLACK},
       (("Black", ("rubber", BERRY)), ("Ivory", (CREAM, GOLD)), ("Teal", ("trailer_teal", NAVY))))
_party("top", "GW_HairFlower_01", "Flower in the hair", "hair-flower", "hibiscus flower hair clip summer beach pink", "Pink", {PETALS: LILAC, "Throat": "fabric_red", "Pollen": YELLOW, LEAVES: "plant_green"},
       (("Yellow", (YELLOW, BERRY, CREAM, "plant_green")), ("White", (PALE, LILAC, YELLOW, "pine")), ("Orange", ("food_orange", MAROON, YELLOW, "pine"))))
_party("top", "GW_ButterflyClips_01", "Butterfly hair clips", "hair-clips", "butterfly hair clips nineties cute violet blue", "Violet and blue", {"First wings": "alien_violet", "Second wings": SKY, LOWER_WINGS: "pink", "Clips": STEEL},
       (("Yellow and green", (YELLOW, APPLE_GREEN, PALE, STEEL)), (BLACK_AND_GOLD, (BLACK, GOLD, PALE, STEEL))))
_party("face", "GW_DuckBill_01", "Duck bill", NOSES + "duck-bill", "duck bill beak nose costume funny orange", "Orange", {"Upper bill": "food_orange", "Lower bill": FAIR, "Nostrils": BARK}, (("Yellow", (YELLOW, "food_orange", BARK)), ("Black", (NIGHT, BLACK, "rubber"))))
_party("face", "GW_CarrotNose_01", "Carrot nose", NOSES + "carrot", "carrot nose snowman winter costume funny orange", "Orange", {"Carrot": "food_orange", "Lines": "rust"}, (("Purple carrot", (PURPLE, NAVY)), ("White carrot", (CREAM, TEDDY))))
_party("face", "GW_PigSnout_01", "Pig snout", NOSES + "pig-snout", "pig snout nose costume funny pink", "Pink", {"Snout": "pink", "Nostrils": "fabric_red"}, (("Brown", ("leather_brown", BARK)), ("Black", (NIGHT, BLACK))))
_party("neck", "GW_Ruff_01", "Ruff collar", "ruff", "ruff collar starched folds theater history costume white", "White", {"Folds": PALE, "Undersides": CREAM, "Collar": GOLD}, (("Black", (BLACK, NIGHT, STEEL)), ("Blue", (SKY, PALE, NAVY)), ("Clown", (YELLOW, BERRY, "label_blue"))))
_party("wrist", "GW_Corsage_01", "Wrist corsage", "corsage", "corsage rose flower ribbon wedding prom formal white blue", "White and blue", {"Outer petals": PALE, "Inner petals": CREAM, "Ribbon": SKY, LEAVES: "plant_green"},
       (("Red", (BERRY, MAROON, PALE, "pine")), ("Pink", (LILAC, "pink", GOLD, "pine")), ("Yellow", (YELLOW, "food_orange", "label_blue", "plant_green"))))
_party("back", "GW_WindUpKey_01", "Wind-up key", "wind-up-key", "wind-up key clockwork toy robot funny gold", "Gold", {"Key": GOLD, "Plate": STEEL}, (("Silver", (STEEL, NIGHT)), ("Red", (BERRY, PALE)), ("Copper", ("copper", BARK))))
_party("back", "GW_FoamSwords_01", "Foam swords", "foam-swords", "foam swords toy knight pirate play blue orange", "Blue and orange", {"First blade": SKY, "Second blade": "food_orange", "Guards and ends": YELLOW, STRAPS: BARK, "Grips": BLACK},
       (("Green and violet", (APPLE_GREEN, PURPLE, PALE, BLACK, NIGHT)), ("Silver", (STEEL, "fabric_grey", GOLD, "leather_brown", BARK))))
_party("back", "GW_SlothPack_01", "Sloth backpack", "sloth-pack", "sloth plush backpack animal cute hug brown", "Brown", {"Fur": TEDDY, "Face and claws": CREAM, "Eye patches and pocket": BARK, "Eyes and nose": BLACK},
       (("Grey", (GREY_CAT, PALE, NIGHT, BLACK)), ("Pink", (LILAC, PALE, PURPLE, BLACK))))
