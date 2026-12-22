"""Sea life (art/scripts/sea_*.py): how the models are built, how the browser describes them and their paints.

Plain data like catalog.py, which merges BUILD_SEA, ASSETS_SEA and PAINTS_SEA at its end. The group "sea" builds one model at a time with its clips
(Swim or Walk, and Idle; the shells and corals stand still), so tools/build_site_assets.py takes ONLY=["perch"] as for the animals.
"""

# Part names and types used three times or more below.
TYPE_SHELL = "animals/sea/shell"
TYPE_CORAL = "animals/sea/coral"
BACK_AND_FINS = "Back and fins"
EYE_PATCHES = "Eye patches"
SHELL_PLATES = "Shell plates"
ALTERNATE_PLATES = "Alternate plates"
SHELL_RIM = "Shell rim"
BODY_AND_FINS = "Body and fins"
EYE_RINGS = "Eye rings"
BELLY_AND_MUZZLE = "Belly and muzzle"
SHELL_RELIEF = "Shell relief"

SEA = {"perch": "GN_Perch_01", "trout": "GN_Trout_01", "clownfish": "GN_Clownfish_01", "blue_tang": "GN_BlueTang_01",
       "great_white": "GN_GreatWhiteShark_01", "hammerhead": "GN_Hammerhead_01", "manta": "GN_MantaRay_01", "dolphin": "GN_Dolphin_01",
       "orca": "GN_Orca_01", "humpback": "GN_HumpbackWhale_01", "seal": "GN_Seal_01", "turtle": "GN_SeaTurtle_01",
       "octopus": "GN_Octopus_01", "jellyfish": "GN_Jellyfish_01", "crab": "GN_ShoreCrab_01", "starfish": "GN_Starfish_01",
       "scallop": "GN_Shell_Scallop_01", "whelk": "GN_Shell_Whelk_01", "cockle": "GN_Shell_Cockle_01", "conch": "GN_Shell_Conch_01",
       "branch_coral": "GN_Coral_Branch_01", "brain_coral": "GN_Coral_Brain_01", "fan_coral": "GN_Coral_Fan_01"}

BUILD_SEA = {"sea": {"kind": "sea", "sea": SEA, "ids": list(SEA.values())}}

ASSETS_SEA = {
    "GN_Perch_01": {"name": "Yellow perch", "type": "animals/fish/perch", "tags": "animal fish water freshwater river lake wild yellow", "group": None},
    "GN_Trout_01": {"name": "Brown trout", "type": "animals/fish/trout", "tags": "animal fish water freshwater river lake stream wild brown spotted", "group": None},
    "GN_Clownfish_01": {"name": "Clownfish", "type": "animals/fish/clownfish", "tags": "animal fish sea ocean water reef tropical wild orange striped", "group": None},
    "GN_BlueTang_01": {"name": "Blue tang", "type": "animals/fish/blue-tang", "tags": "animal fish sea ocean water reef tropical wild blue surgeonfish", "group": None},
    "GN_GreatWhiteShark_01": {"name": "Great white shark", "type": "animals/fish/great-white", "tags": "animal fish shark sea ocean water wild grey big", "group": None},
    "GN_Hammerhead_01": {"name": "Hammerhead shark", "type": "animals/fish/hammerhead", "tags": "animal fish shark sea ocean water wild grey big", "group": None},
    "GN_MantaRay_01": {"name": "Manta ray", "type": "animals/fish/manta", "tags": "animal fish ray sea ocean water reef wild big", "group": None},
    "GN_Dolphin_01": {"name": "Bottlenose dolphin", "type": "animals/sea/dolphin", "tags": "animal dolphin mammal sea ocean water wild grey", "group": None},
    "GN_Orca_01": {"name": "Orca", "type": "animals/sea/orca", "tags": "animal whale killer mammal sea ocean water wild black white big", "group": None},
    "GN_HumpbackWhale_01": {"name": "Humpback whale", "type": "animals/sea/whale", "tags": "animal whale mammal sea ocean water wild big", "group": None},
    "GN_Seal_01": {"name": "Harbour seal", "type": "animals/sea/seal", "tags": "animal seal mammal sea ocean water coast shore wild grey spotted", "group": None},
    "GN_SeaTurtle_01": {"name": "Green sea turtle", "type": "animals/sea/turtle", "tags": "animal turtle reptile sea ocean water wild green", "group": None},
    "GN_Octopus_01": {"name": "Common octopus", "type": "animals/sea/octopus", "tags": "animal octopus sea ocean water reef wild brown eight arms", "group": None},
    "GN_Jellyfish_01": {"name": "Moon jellyfish", "type": "animals/sea/jellyfish", "tags": "animal jellyfish sea ocean water wild clear see-through", "group": None},
    "GN_ShoreCrab_01": {"name": "Shore crab", "type": "animals/sea/crab", "tags": "animal crab sea ocean water shore coast beach wild green claws", "group": None},
    "GN_Starfish_01": {"name": "Starfish", "type": "animals/sea/starfish", "tags": "animal starfish sea ocean water shore reef wild orange", "group": None},
    "GN_Shell_Scallop_01": {"name": "Scallop shell", "type": TYPE_SHELL, "tags": "sea ocean water beach shore shell nature scallop", "group": None},
    "GN_Shell_Whelk_01": {"name": "Whelk shell", "type": TYPE_SHELL, "tags": "sea ocean water beach shore shell nature whelk spiral", "group": None},
    "GN_Shell_Cockle_01": {"name": "Cockle shell", "type": TYPE_SHELL, "tags": "sea ocean water beach shore shell nature cockle", "group": None},
    "GN_Shell_Conch_01": {"name": "Conch shell", "type": TYPE_SHELL, "tags": "sea ocean water beach shore shell nature conch spiral pink", "group": None},
    "GN_Coral_Branch_01": {"name": "Staghorn coral", "type": TYPE_CORAL, "tags": "sea ocean water reef coral nature branching", "group": None},
    "GN_Coral_Brain_01": {"name": "Brain coral", "type": TYPE_CORAL, "tags": "sea ocean water reef coral nature round", "group": None},
    "GN_Coral_Fan_01": {"name": "Sea fan", "type": TYPE_CORAL, "tags": "sea ocean water reef coral nature fan purple", "group": None},
}

# At most five parts each (paints.MAX_PARTS): the areas a person would colour apart.
PAINTS_SEA = {
    "GN_Perch_01": {"base": "Yellow", "parts": {"Sides": "paint_yellow", "Back": "mould", "Belly": "cream", "Bars": "dark_brown", "Lower fins": "food_orange"},
                    "presets": {"River green": {"set": {"Sides": "#8FA04A", "Back": "#4F6A32", "Lower fins": "#C8762A"}}}},
    "GN_GreatWhiteShark_01": {"base": "Grey",
                              "parts": {"Back": "grey_cat", "Belly": "porcelain", "Gills and fin tips": "metal_dark", "Mouth": "meat_red", "Teeth": "label_white"},
                              "presets": {"Blue-grey": {"set": {"Back": "#5E7388", "Gills and fin tips": "#35475A"}}}},
    "GN_Dolphin_01": {"base": "Grey",
                      "parts": {"Sides": "fabric_grey", BACK_AND_FINS: "office_dark", "Belly": "label_white", "Mouth line and blowhole": "metal_dark",
                                EYE_PATCHES: "concrete"},
                      "presets": {"River pink": {"set": {"Sides": "#E0A9A6", BACK_AND_FINS: "#C98C8E", "Belly": "#F2D4CE",
                                                         "Mouth line and blowhole": "#8A5A60", EYE_PATCHES: "#EBC2BC"}},
                                  "Dark": {"set": {"Sides": "#565B62", BACK_AND_FINS: "#34383E", EYE_PATCHES: "#6E7276"}}}},
    "GN_SeaTurtle_01": {"base": "Green",
                        "parts": {SHELL_PLATES: "mould", ALTERNATE_PLATES: "leaf_dark", SHELL_RIM: "wood_dark", "Skin": "fabric_brown",
                                  "Underside": "cream"},
                        "presets": {"Loggerhead": {"set": {SHELL_PLATES: "#9A5A30", ALTERNATE_PLATES: "#B0703C", SHELL_RIM: "#7A4422", "Skin": "#C08A58",
                                                           "Underside": "#E8CF8A"}},
                                    "Dark": {"set": {SHELL_PLATES: "#2C2F36", ALTERNATE_PLATES: "#353941", SHELL_RIM: "#22252B",
                                                                 "Skin": "#30343C", "Underside": "#C9C6BE"}}}},
    "GN_Trout_01": {"base": "Brown",
                    "parts": {"Sides": "golden", "Back": "fabric_brown", "Lower flanks and fins": "tan", "Belly": "cream", "Red spots": "cloth_red"},
                    "presets": {"Rainbow": {"set": {"Sides": "#B9C2C4", "Back": "#3F6B5A", "Lower flanks and fins": "#D9909A", "Belly": "#E6E4DA",
                                                    "Red spots": "#33383C"}}}},
    "GN_Clownfish_01": {"base": "Orange",
                        "parts": {BODY_AND_FINS: "food_orange", "White bands": "label_white", "Edging": "black", EYE_RINGS: "orange_cat"},
                        "presets": {"Black": {"set": {BODY_AND_FINS: "#2B2626", EYE_RINGS: "#4A3A30"}},
                                    "Maroon": {"set": {BODY_AND_FINS: "#7A2838", EYE_RINGS: "#A05040"}}}},
    "GN_BlueTang_01": {"base": "Blue",
                       "parts": {"Body": "wing_blue", "Dark mark and fin edges": "black", "Tail and fin ends": "banana_yellow", "Eyes": "golden"},
                       "presets": {"Yellow": {"set": {"Body": "#F2D028", "Dark mark and fin edges": "#D9AE14", "Tail and fin ends": "#F7E070",
                                                      "Eyes": "#8A6A20"}}}},
    "GN_MantaRay_01": {"base": "Reef",
                       "parts": {"Back": "alien_dark", "Belly": "porcelain", "Shoulder patches": "label_white", "Gills and belly spots": "metal_dark",
                                 "Mouth and eyes": "black"},
                       "presets": {"Black": {"set": {"Back": "#1E1F23", "Belly": "#3B3D44", "Shoulder patches": "#63666D",
                                                     "Gills and belly spots": "#15171A"}}}},
    "GN_Seal_01": {"base": "Grey",
                   "parts": {"Coat": "fabric_grey", BELLY_AND_MUZZLE: "hair_grey", "Spots": "metal_dark", "Nose and claws": "rubber",
                             "Eyes": "black"},
                   "presets": {"Silver": {"set": {"Coat": "#B4B9BE", BELLY_AND_MUZZLE: "#DCDDDC", "Spots": "#6A7077"}},
                               "Dark": {"set": {"Coat": "#4A4E55", BELLY_AND_MUZZLE: "#73767B", "Spots": "#262A30"}},
                               "White pup": {"set": {"Coat": "#EEEBE0", BELLY_AND_MUZZLE: "#F7F5EC", "Spots": "#EEEBE0"}}}},
    "GN_Octopus_01": {"base": "Brown",
                    "parts": {"Skin": "terracotta", "Underside": "pink", "Blotches": "rust", "Suckers": "cream", "Eyes": "golden"},
                    "presets": {
                             "Red": {"set": {"Skin": "#B8443B", "Blotches": "#D97A5A", "Underside": "#E8B0A0"}},
                             "Blue": {"set": {"Skin": "#4A6A8C", "Blotches": "#6F93B4", "Underside": "#B7C9DA"}}}},
    "GN_Jellyfish_01": {"base": "Clear",
                    "parts": {"Bell": "clear_water", "Rings": "fabric_pink", "Arms": "pink", "Tentacles": "cream", "Stomach": "alien_violet"},
                    "presets": {
                             "Pink": {"set": {"Bell": "#E8A6B8", "Rings": "#C0486A", "Arms": "#D9788C", "Tentacles": "#E8A6B8"}},
                             "Blue": {"set": {"Bell": "#8FB0E0", "Rings": "#4A7FD0", "Arms": "#8FB0E0", "Tentacles": "#B7C9DA", "Stomach": "#2B4C78"}}}},
    "GN_ShoreCrab_01": {"base": "Green",
                    "parts": {"Shell": "fabric_green", "Legs": "mould", SHELL_RELIEF: "leaf_dark", "Underside": "cream", "Joints": "food_orange"},
                    "presets": {
                             "Red": {"set": {"Shell": "#A6403A", "Legs": "#B45A40", SHELL_RELIEF: "#7A2C2A", "Underside": "#E0B090"}},
                             "Blue": {"set": {"Shell": "#3F6A9A", "Legs": "#5B88B8", SHELL_RELIEF: "#2B4C78", "Underside": "#B7C9DA"}}}},
    "GN_Starfish_01": {"base": "Orange",
                    "parts": {"Skin": "food_orange", "Knobs": "straw", "Underside": "cream", "Grooves": "tan", "Madreporite": "horn_cream"},
                    "presets": {
                             "Violet": {"set": {"Skin": "#7A58A8", "Knobs": "#B79AD8"}},
                             "Red": {"set": {"Skin": "#B8443B", "Knobs": "#E08A70"}}}},
    "GN_Shell_Scallop_01": {"base": "Rose",
                    "parts": {"Shell": "terracotta", "Bands": "horn_cream", "Inside": "cream"},
                    "presets": {
                             "Yellow": {"set": {"Shell": "#D9A93A", "Bands": "#F0DCA0"}},
                             "Purple": {"set": {"Shell": "#7A4A7A", "Bands": "#C9A6C4"}}}},
    "GN_Shell_Whelk_01": {"base": "Sandy",
                    "parts": {"Shell": "tan", "Bands": "fabric_brown", "Lip": "horn_cream", "Inside": "dark_brown"},
                    "presets": {
                             "Grey": {"set": {"Shell": "#9A9A94", "Bands": "#62625E"}},
                             "Rust": {"set": {"Shell": "#B4704A", "Bands": "#7A3E2A"}}}},
    "GN_Shell_Cockle_01": {"base": "Sandy",
                    "parts": {"Shell": "tan", "Bands": "fabric_brown"},
                    "presets": {
                             "Rust": {"set": {"Shell": "#B4704A", "Bands": "#7A4A34"}},
                             "Grey": {"set": {"Shell": "#8C8E92", "Bands": "#55565A"}}}},
    "GN_Shell_Conch_01": {"base": "Cream",
                    "parts": {"Shell": "horn_cream", "Bands": "tan", "Lip": "pink", "Inside": "fabric_pink"},
                    "presets": {
                             "Peach": {"set": {"Shell": "#EBC2A0", "Lip": "#E88A80", "Inside": "#C8605C"}},
                             "Brown": {"set": {"Shell": "#C9A06A", "Bands": "#7A4A2E"}}}},
    "GN_Coral_Branch_01": {"base": "Terracotta",
                    "parts": {"Branches": "terracotta", "Tips": "horn_cream", "Base": "fabric_brown"},
                    "presets": {
                             "Violet": {"set": {"Branches": "#7A58A8", "Tips": "#D0C0E8"}},
                             "Green": {"set": {"Branches": "#5E8C4A", "Tips": "#D9E8A0"}},
                             "Pink": {"set": {"Branches": "#D9788C", "Tips": "#F2D4CE"}}}},
    "GN_Coral_Brain_01": {"base": "Tan",
                    "parts": {"Ridges": "tan", "Grooves": "tan_uniform"},
                    "presets": {
                             "Brown": {"set": {"Ridges": "#8A5A3A", "Grooves": "#825536"}},
                             "Violet": {"set": {"Ridges": "#7A58A8", "Grooves": "#72519E"}}}},
    "GN_Coral_Fan_01": {"base": "Violet",
                    "parts": {"Net": "alien_violet"},
                    "presets": {
                             "Red": {"set": {"Net": "#B8443B"}},
                             "Orange": {"set": {"Net": "#E8922A"}},
                             "Yellow": {"set": {"Net": "#D9B957"}}}},
}

# ===== Group 4, the fish (art/scripts/sea_fish2.py, sea_round_fish.py, sea_odd_fish.py, sea_seahorse.py) ======================
_SANDY = "Sandy"
_GREY = "Grey"
_BROWN = "Brown"
_BARS = "Bars"
_SPOTS_TIPS = "Spots and fin tips"
_TIPS = "Fin tips"
_BLOTCH = "Blotches"
_CREAM = "cream"
_GOLDEN = "golden"
_MOTTLES = "Mottles"
_FRINGE = "Fringe and tail"
_DARK_FIN = "Fin and mottles"
_SPECKLES, _FLECKS = "Speckles", "Flecks"
_RINGS = "Rings and crown"
_DARK_HEX = "#4A3322"
_FISH = "animals/fish/"
_PUFFER_TYPE = _FISH + "pufferfish"
_BACK, _SIDES, _BELLY, _SKIN, _SPOTS, _FINS = "Back", "Sides", "Belly", "Skin", "Spots", "Fins"
_PORCELAIN, _BROWN_COAT, _STRAW = "porcelain", "brown_coat", "straw"


def _paint(base, parts, presets):
    return {"base": base, "parts": parts, "presets": {name: {"set": colours} for name, colours in presets.items()}}


def _row(name, kind, tags):
    return {"name": name, "type": kind, "tags": f"animal fish sea ocean water wild {tags}", "group": None}


_NEW = {                             # key -> (id, asset row, paints)
    "tuna": ("GN_Tuna_01", _row("Bluefin tuna", _FISH + "tuna", "blue silver big"), _paint(
        "Bluefin", {_BACK: "navy", _SIDES: "metal_galv", _BELLY: _PORCELAIN, "Finlets": "banana_yellow", _FINS: "alien_dark"},
        {"Yellowfin": {_BACK: "#23516B", "Finlets": "#F2D028", _FINS: "#C9A43A"}})),
    "swordfish": ("GN_Swordfish_01", _row("Swordfish", _FISH + "swordfish", "blue big bill"), _paint(
        "Dark", {_BACK: "alien_dark", _SIDES: "metal_galv", _BELLY: _PORCELAIN, "Eye rings": "tile_blue"},
        {"Blue": {_BACK: "#2B4C78"}, "Bronze": {_BACK: "#5A4630", _SIDES: "#B0A084"}})),
    "whale_shark": ("GN_WhaleShark_01", _row("Whale shark", _FISH + "whale-shark", "shark blue spotted big"), _paint(
        "Blue", {_BACK: "fabric_blue", "Belly and spots": _PORCELAIN, _BARS: "siding_blue", "Gills": "metal_dark"},
        {_GREY: {_BACK: "#5A5F66", _BARS: "#9A9EA4"}, _BROWN: {_BACK: "#6E5A48", _BARS: "#B09A80"}})),
    "goldfish": ("GN_Goldfish_01", _row("Fancy goldfish", _FISH + "goldfish", "freshwater pond pet orange"), _paint(
        "Orange", {_SIDES: "food_orange", _BACK: "orange_cat", _BELLY: _CREAM, _TIPS: "egg_white", _BLOTCH: "basket_orange"},
        {"White-red": {_SIDES: "#EDEBE2", _BACK: "#C8302A", _BLOTCH: "#C8302A", _BELLY: "#F7F5EC"},
         "Black moor": {_SIDES: "#2A2628", _BACK: "#1B1B1E", _BLOTCH: "#3A3438", _BELLY: "#3E383A", _TIPS: "#4A4448"},
         "Calico": {_SIDES: "#E89245", _BACK: "#5A6A85", _BLOTCH: "#26242A", _BELLY: "#EDEBE2"}})),
    "pufferfish": ("GN_Pufferfish_01", _row("Pufferfish", _PUFFER_TYPE, "reef tropical spotted puffer"), _paint(
        _SANDY, {_SKIN: _STRAW, _BELLY: _PORCELAIN, _SPOTS: _BROWN_COAT, _TIPS: "fabric_brown", _FINS: _GOLDEN},
        {"Olive": {_SKIN: "#8FA04A", _SPOTS: "#3F4A24", _TIPS: "#4E5A2C", _FINS: "#A9B562"},
         _GREY: {_SKIN: "#9EA3A6", _SPOTS: "#33383C", _TIPS: "#4A5056", _FINS: "#BCC1C4"}})),
    "puffed": ("GN_Pufferfish_Puffed_01", _row("Pufferfish, puffed up", _PUFFER_TYPE, "reef tropical spotted puffer spines ball"), _paint(
        _SANDY, {_SKIN: _STRAW, _BELLY: _PORCELAIN, _SPOTS_TIPS: _BROWN_COAT, "Spines": _CREAM, _FINS: _GOLDEN},
        {"Olive": {_SKIN: "#8FA04A", _SPOTS_TIPS: "#3F4A24", _FINS: "#A9B562"}, _GREY: {_SKIN: "#9EA3A6", _SPOTS_TIPS: "#33383C", _FINS: "#BCC1C4"}})),
    "flounder": ("GN_Flounder_01", _row("Flounder", _FISH + "flounder", "flatfish bottom brown spotted"), _paint(
        _SANDY, {_SKIN: "tan", _MOTTLES: "dirt", _FRINGE: "fabric_brown", "Underside": _PORCELAIN, _SPOTS: "dark_brown"},
        {"Dark": {_SKIN: "#6E5A40", _MOTTLES: "#4A3A28", _FRINGE: "#3A2E20"},
         _GREY: {_SKIN: "#9A9A8C", _MOTTLES: "#6E6E64", _FRINGE: "#55564E"}})),
    "moray": ("GN_MorayEel_01", _row("Moray eel", _FISH + "moray-eel", "eel reef green teeth"), _paint(
        "Green", {_SKIN: "mould", _BELLY: "banana_green", _DARK_FIN: "leaf_dark", _SPECKLES: _STRAW, _FLECKS: "paint_yellow"},
        {_BROWN: {_SKIN: "#7A5A44", _BELLY: "#A08060", _DARK_FIN: _DARK_HEX},
         "Yellow": {_SKIN: "#D9B240", _BELLY: "#E8D48A", _DARK_FIN: "#8A6A20", _SPECKLES: _DARK_HEX, _FLECKS: _DARK_HEX}})),
    "seahorse": ("GN_Seahorse_01", _row("Seahorse", _FISH + "seahorse", "reef tropical yellow small"), _paint(
        "Yellow", {_SKIN: "paint_yellow", _RINGS: _GOLDEN, _BELLY: _CREAM, _FINS: "horn_cream"},
        {"Orange": {_SKIN: "#E8782A", _RINGS: "#C25A1A", _BELLY: "#F2C088"},
         _BROWN: {_SKIN: "#7A5A44", _RINGS: _DARK_HEX, _BELLY: "#A89070"},
         "Violet": {_SKIN: "#7A58A8", _RINGS: "#54367E", _BELLY: "#C0A8E0"}})),
}

SEA.update({key: row[0] for key, row in _NEW.items()})
BUILD_SEA["sea"]["ids"] = list(SEA.values())
ASSETS_SEA.update({row[0]: row[1] for row in _NEW.values()})
PAINTS_SEA.update({row[0]: row[2] for row in _NEW.values()})

# ===== Group 5, the large mammals (art/scripts/sea_whales.py, sea_pinnipeds.py, sea_manatee.py) =================================
_SEA_TYPE = "animals/sea/"
_BLUE, _COAT, _HIDE, _FLIPPERS = "Blue", "Coat", "Hide", "Flippers"
_LION_PALE, _PAD, _ROUGH, _CREASES = "Face and throat", "Muzzle pad", "Rough patches", "Creases"
_WHITE_BITS = "Tusks and whiskers"
_DARKER, _BLOTCHED, _PLEATS, _LIPS = "Creases and flippers", "Belly and blotches", "Throat pleats", "Mouth line"


def _mammal(name, kind, tags):
    return {"name": name, "type": _SEA_TYPE + kind, "tags": f"animal mammal sea ocean water wild big {tags}", "group": None}


_MAMMALS = {                         # key -> (id, asset row, paints)
    "blue_whale": ("GN_BlueWhale_01", _mammal("Blue whale", "blue-whale", "whale blue mottled"), _paint(
        _BLUE, {_BACK: "fabric_blue", _BLOTCHED: "siding_blue", _PLEATS: "siding_grey", _LIPS: "metal_dark"},
        {"Slate": {_BACK: "#4A515C", _BLOTCHED: "#8A929C", _PLEATS: "#B4B7B8"}})),
    "sea_lion": ("GN_SeaLion_01", _mammal("California sea lion", "sea-lion", "seal lion coast shore beach brown"), _paint(
        _BROWN, {_COAT: "brown_coat", _LION_PALE: "fabric_brown", _FLIPPERS: "dark_brown", "Whiskers": "horn_cream", "Nose and mouth": "rubber"},
        {"Tan cow": {_COAT: "#B08A5E", _LION_PALE: "#C9A87C", _FLIPPERS: "#6E5238"},
         "Wet": {_COAT: "#3A2E2A", _LION_PALE: "#4A3A32", _FLIPPERS: "#221C1A"}})),
    "walrus": ("GN_Walrus_01", _mammal("Walrus", "walrus", "arctic ice tusks seal brown"), _paint(
        "Cinnamon", {_HIDE: "rust", _DARKER: "rust_dark", _PAD: "skin_tan", _ROUGH: "skin_dark", _WHITE_BITS: "horn_cream"},
        {"Pale": {_HIDE: "#C08A76", _DARKER: "#96665A", _PAD: "#D9B0A0", _ROUGH: "#A87464"},
         "Dark": {_HIDE: "#5E4436", _DARKER: "#402E26", _PAD: "#8A6A56", _ROUGH: "#4A362C"}})),
    "manatee": ("GN_Manatee_01", _mammal("Manatee", "manatee", "cow river spring gray grey"), _paint(
        _GREY, {_SKIN: "rock", BELLY_AND_MUZZLE: "fur_grey", _CREASES: "grey_cat", "Nails": "horn_cream", _LIPS: "metal_dark"},
        {"Algae": {_SKIN: "#6E7A5A", BELLY_AND_MUZZLE: "#8A8E78", _CREASES: "#5A6248"},
         "Brown": {_SKIN: "#7A6A5C", BELLY_AND_MUZZLE: "#948474", _CREASES: "#5E5046"}})),
}

SEA.update({key: row[0] for key, row in _MAMMALS.items()})
BUILD_SEA["sea"]["ids"] = list(SEA.values())
ASSETS_SEA.update({row[0]: row[1] for row in _MAMMALS.values()})
PAINTS_SEA.update({row[0]: row[2] for row in _MAMMALS.values()})
