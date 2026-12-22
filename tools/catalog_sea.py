"""Sea life (art/scripts/sea_*.py): how the models are built, how the browser describes them and their paints.

Plain data like catalog.py, which merges BUILD_SEA, ASSETS_SEA and PAINTS_SEA at its end. The group "sea" builds one model at a time with its clips
(Swim or Walk, and Idle; the shells and corals stand still), so tools/build_site_assets.py takes ONLY=["perch"] as for the animals.
"""

from catalog_sea_paint import paint as _paint
import catalog_sea_reef
import catalog_sea_shore

# strings used three times or more
K_GN_PERCH_01 = "GN_Perch_01"
K_GN_TROUT_01 = "GN_Trout_01"
K_GN_CLOWNFISH_01 = "GN_Clownfish_01"
K_GN_BLUETANG_01 = "GN_BlueTang_01"
K_GN_GREATWHITESHARK_01 = "GN_GreatWhiteShark_01"
K_GN_MANTARAY_01 = "GN_MantaRay_01"
K_GN_DOLPHIN_01 = "GN_Dolphin_01"
K_GN_SEAL_01 = "GN_Seal_01"
K_GN_SEATURTLE_01 = "GN_SeaTurtle_01"
K_GN_OCTOPUS_01 = "GN_Octopus_01"
K_JELLYFISH = "jellyfish"
K_GN_JELLYFISH_01 = "GN_Jellyfish_01"
K_CRAB = "crab"
K_GN_SHORECRAB_01 = "GN_ShoreCrab_01"
K_STARFISH = "starfish"
K_GN_STARFISH_01 = "GN_Starfish_01"
K_GN_SHELL_SCALLOP_01 = "GN_Shell_Scallop_01"
K_GN_SHELL_WHELK_01 = "GN_Shell_Whelk_01"
K_GN_SHELL_COCKLE_01 = "GN_Shell_Cockle_01"
K_GN_SHELL_CONCH_01 = "GN_Shell_Conch_01"
K_GN_CORAL_BRANCH_01 = "GN_Coral_Branch_01"
K_GN_CORAL_BRAIN_01 = "GN_Coral_Brain_01"
K_GN_CORAL_FAN_01 = "GN_Coral_Fan_01"
K_SEA = "sea"
K_IDS = "ids"
K_NAME = "name"
K_TYPE = "type"
K_TAGS = "tags"
K_GROUP = "group"
K_BASE = "base"
K_YELLOW = "Yellow"
K_PARTS = "parts"
K_SIDES = "Sides"
K_PAINT_YELLOW = "paint_yellow"
K_BACK = "Back"
K_MOULD = "mould"
K_BELLY = "Belly"
K_CREAM = "cream"
K_DARK_BROWN = "dark_brown"
K_FOOD_ORANGE = "food_orange"
K_PRESETS = "presets"
K_SET = "set"
K_HEX_8FA04A = "#8FA04A"
K_GREY = "Grey"
K_PORCELAIN = "porcelain"
K_METAL_DARK = "metal_dark"
K_LABEL_WHITE = "label_white"
K_DARK = "Dark"
K_GREEN = "Green"
K_LEAF_DARK = "leaf_dark"
K_SKIN = "Skin"
K_FABRIC_BROWN = "fabric_brown"
K_UNDERSIDE = "Underside"
K_BROWN = "Brown"
K_GOLDEN = "golden"
K_TAN = "tan"
K_HEX_33383C = "#33383C"
K_ORANGE = "Orange"
K_BLACK = "black"
K_HEX_7A2838 = "#7A2838"
K_BLUE = "Blue"
K_BODY = "Body"
K_EYES = "Eyes"
K_ALIEN_DARK = "alien_dark"
K_COAT = "Coat"
K_SPOTS = "Spots"
K_HEX_F7F5EC = "#F7F5EC"
K_TERRACOTTA = "terracotta"
K_PINK = "pink"
K_BLOTCHES = "Blotches"
K_RUST = "rust"
K_RED = "Red"
K_HEX_B8443B = "#B8443B"
K_HEX_B7C9DA = "#B7C9DA"
K_BELL = "Bell"
K_RINGS = "Rings"
K_FABRIC_PINK = "fabric_pink"
K_ARMS = "Arms"
K_TENTACLES = "Tentacles"
K_ALIEN_VIOLET = "alien_violet"
K_PINK_2 = "Pink"
K_HEX_E8A6B8 = "#E8A6B8"
K_HEX_D9788C = "#D9788C"
K_HEX_8FB0E0 = "#8FB0E0"
K_HEX_2B4C78 = "#2B4C78"
K_SHELL = "Shell"
K_LEGS = "Legs"
K_KNOBS = "Knobs"
K_STRAW = "straw"
K_GROOVES = "Grooves"
K_HORN_CREAM = "horn_cream"
K_VIOLET = "Violet"
K_HEX_7A58A8 = "#7A58A8"
K_BANDS = "Bands"
K_INSIDE = "Inside"
K_SANDY = "Sandy"
K_LIP = "Lip"
K_BRANCHES = "Branches"
K_TIPS = "Tips"
K_RIDGES = "Ridges"
K_NET = "Net"
K_TILE_BLUE = "tile_blue"
K_EGG_WHITE = "egg_white"
K_HEX_C8302A = "#C8302A"
K_OLIVE = "Olive"
K_SIDES_AND_LEGS = "Sides and legs"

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

SEA = {"perch": K_GN_PERCH_01, "trout": K_GN_TROUT_01, "clownfish": K_GN_CLOWNFISH_01, "blue_tang": K_GN_BLUETANG_01,
       "great_white": K_GN_GREATWHITESHARK_01, "hammerhead": "GN_Hammerhead_01", "manta": K_GN_MANTARAY_01, "dolphin": K_GN_DOLPHIN_01,
       "orca": "GN_Orca_01", "humpback": "GN_HumpbackWhale_01", "seal": K_GN_SEAL_01, "turtle": K_GN_SEATURTLE_01,
       "octopus": K_GN_OCTOPUS_01, K_JELLYFISH: K_GN_JELLYFISH_01, K_CRAB: K_GN_SHORECRAB_01, K_STARFISH: K_GN_STARFISH_01,
       "scallop": K_GN_SHELL_SCALLOP_01, "whelk": K_GN_SHELL_WHELK_01, "cockle": K_GN_SHELL_COCKLE_01, "conch": K_GN_SHELL_CONCH_01,
       "branch_coral": K_GN_CORAL_BRANCH_01, "brain_coral": K_GN_CORAL_BRAIN_01, "fan_coral": K_GN_CORAL_FAN_01}

BUILD_SEA = {K_SEA: {"kind": K_SEA, K_SEA: SEA, K_IDS: list(SEA.values())}}

ASSETS_SEA = {
    K_GN_PERCH_01: {K_NAME: "Yellow perch", K_TYPE: "animals/fish/perch", K_TAGS: "animal fish water freshwater river lake wild yellow", K_GROUP: None},
    K_GN_TROUT_01: {K_NAME: "Brown trout", K_TYPE: "animals/fish/trout", K_TAGS: "animal fish water freshwater river lake stream wild brown spotted", K_GROUP: None},
    K_GN_CLOWNFISH_01: {K_NAME: "Clownfish", K_TYPE: "animals/fish/clownfish", K_TAGS: "animal fish sea ocean water reef tropical wild orange striped", K_GROUP: None},
    K_GN_BLUETANG_01: {K_NAME: "Blue tang", K_TYPE: "animals/fish/blue-tang", K_TAGS: "animal fish sea ocean water reef tropical wild blue surgeonfish", K_GROUP: None},
    K_GN_GREATWHITESHARK_01: {K_NAME: "Great white shark", K_TYPE: "animals/fish/great-white", K_TAGS: "animal fish shark sea ocean water wild grey big", K_GROUP: None},
    "GN_Hammerhead_01": {K_NAME: "Hammerhead shark", K_TYPE: "animals/fish/hammerhead", K_TAGS: "animal fish shark sea ocean water wild grey big", K_GROUP: None},
    K_GN_MANTARAY_01: {K_NAME: "Manta ray", K_TYPE: "animals/fish/manta", K_TAGS: "animal fish ray sea ocean water reef wild big", K_GROUP: None},
    K_GN_DOLPHIN_01: {K_NAME: "Bottlenose dolphin", K_TYPE: "animals/sea/dolphin", K_TAGS: "animal dolphin mammal sea ocean water wild grey", K_GROUP: None},
    "GN_Orca_01": {K_NAME: "Orca", K_TYPE: "animals/sea/orca", K_TAGS: "animal whale killer mammal sea ocean water wild black white big", K_GROUP: None},
    "GN_HumpbackWhale_01": {K_NAME: "Humpback whale", K_TYPE: "animals/sea/whale", K_TAGS: "animal whale mammal sea ocean water wild big", K_GROUP: None},
    K_GN_SEAL_01: {K_NAME: "Harbour seal", K_TYPE: "animals/sea/seal", K_TAGS: "animal seal mammal sea ocean water coast shore wild grey spotted", K_GROUP: None},
    K_GN_SEATURTLE_01: {K_NAME: "Green sea turtle", K_TYPE: "animals/sea/turtle", K_TAGS: "animal turtle reptile sea ocean water wild green", K_GROUP: None},
    K_GN_OCTOPUS_01: {K_NAME: "Common octopus", K_TYPE: "animals/sea/octopus", K_TAGS: "animal octopus sea ocean water reef wild brown eight arms", K_GROUP: None},
    K_GN_JELLYFISH_01: {K_NAME: "Moon jellyfish", K_TYPE: "animals/sea/jellyfish", K_TAGS: "animal jellyfish sea ocean water wild clear see-through", K_GROUP: None},
    K_GN_SHORECRAB_01: {K_NAME: "Shore crab", K_TYPE: "animals/sea/crab", K_TAGS: "animal crab sea ocean water shore coast beach wild green claws", K_GROUP: None},
    K_GN_STARFISH_01: {K_NAME: "Starfish", K_TYPE: "animals/sea/starfish", K_TAGS: "animal starfish sea ocean water shore reef wild orange", K_GROUP: None},
    K_GN_SHELL_SCALLOP_01: {K_NAME: "Scallop shell", K_TYPE: TYPE_SHELL, K_TAGS: "sea ocean water beach shore shell nature scallop", K_GROUP: None},
    K_GN_SHELL_WHELK_01: {K_NAME: "Whelk shell", K_TYPE: TYPE_SHELL, K_TAGS: "sea ocean water beach shore shell nature whelk spiral", K_GROUP: None},
    K_GN_SHELL_COCKLE_01: {K_NAME: "Cockle shell", K_TYPE: TYPE_SHELL, K_TAGS: "sea ocean water beach shore shell nature cockle", K_GROUP: None},
    K_GN_SHELL_CONCH_01: {K_NAME: "Conch shell", K_TYPE: TYPE_SHELL, K_TAGS: "sea ocean water beach shore shell nature conch spiral pink", K_GROUP: None},
    K_GN_CORAL_BRANCH_01: {K_NAME: "Staghorn coral", K_TYPE: TYPE_CORAL, K_TAGS: "sea ocean water reef coral nature branching", K_GROUP: None},
    K_GN_CORAL_BRAIN_01: {K_NAME: "Brain coral", K_TYPE: TYPE_CORAL, K_TAGS: "sea ocean water reef coral nature round", K_GROUP: None},
    K_GN_CORAL_FAN_01: {K_NAME: "Sea fan", K_TYPE: TYPE_CORAL, K_TAGS: "sea ocean water reef coral nature fan purple", K_GROUP: None},
}

# At most five parts each (paints.MAX_PARTS): the areas a person would colour apart.
PAINTS_SEA = {
    K_GN_PERCH_01: {K_BASE: K_YELLOW, K_PARTS: {K_SIDES: K_PAINT_YELLOW, K_BACK: K_MOULD, K_BELLY: K_CREAM, "Bars": (K_DARK_BROWN, K_LEAF_DARK), "Lower fins": K_FOOD_ORANGE},
                    K_PRESETS: {"River green": {K_SET: {K_SIDES: K_HEX_8FA04A, K_BACK: "#4F6A32", "Lower fins": "#C8762A"}}}},
    K_GN_GREATWHITESHARK_01: {K_BASE: K_GREY,
                              K_PARTS: {K_BACK: "grey_cat", K_BELLY: K_PORCELAIN, "Gills and fin tips": K_METAL_DARK, "Mouth": "meat_red", "Teeth": K_LABEL_WHITE},
                              K_PRESETS: {"Blue-grey": {K_SET: {K_BACK: "#5E7388", "Gills and fin tips": "#35475A"}}}},
    K_GN_DOLPHIN_01: {K_BASE: K_GREY,
                      K_PARTS: {K_SIDES: "fabric_grey", BACK_AND_FINS: "office_dark", K_BELLY: K_LABEL_WHITE, "Mouth line and blowhole": K_METAL_DARK,
                                EYE_PATCHES: "concrete"},
                      K_PRESETS: {"River pink": {K_SET: {K_SIDES: "#E0A9A6", BACK_AND_FINS: "#C98C8E", K_BELLY: "#F2D4CE",
                                                         "Mouth line and blowhole": "#8A5A60", EYE_PATCHES: "#EBC2BC"}},
                                  K_DARK: {K_SET: {K_SIDES: "#565B62", BACK_AND_FINS: "#34383E", EYE_PATCHES: "#6E7276"}}}},
    K_GN_SEATURTLE_01: {K_BASE: K_GREEN,
                        K_PARTS: {SHELL_PLATES: K_MOULD, ALTERNATE_PLATES: K_LEAF_DARK, SHELL_RIM: ("wood_dark", K_DARK_BROWN), K_SKIN: (K_FABRIC_BROWN, "linen"),
                                  K_UNDERSIDE: K_CREAM},
                        K_PRESETS: {"Loggerhead": {K_SET: {SHELL_PLATES: "#9A5A30", ALTERNATE_PLATES: "#B0703C", SHELL_RIM: "#7A4422", K_SKIN: "#C08A58",
                                                           K_UNDERSIDE: "#E8CF8A"}, "also": {K_DARK_BROWN: "#4A2A18", "linen": "#E0C79A"}},
                                    K_DARK: {K_SET: {SHELL_PLATES: "#2C2F36", ALTERNATE_PLATES: "#353941", SHELL_RIM: "#22252B",
                                                                 K_SKIN: "#30343C", K_UNDERSIDE: "#C9C6BE"}, "also": {K_DARK_BROWN: "#15171C", "linen": "#7A7C80"}}}},
    K_GN_TROUT_01: {K_BASE: K_BROWN,
                    K_PARTS: {K_SIDES: K_GOLDEN, K_BACK: (K_FABRIC_BROWN, K_DARK_BROWN), "Lower flanks and fins": K_TAN, K_BELLY: K_CREAM, "Red spots": "cloth_red"},
                    K_PRESETS: {"Rainbow": {K_SET: {K_SIDES: "#B9C2C4", K_BACK: "#3F6B5A", "Lower flanks and fins": "#D9909A", K_BELLY: "#E6E4DA",
                                                    "Red spots": K_HEX_33383C}, "also": {K_DARK_BROWN: "#2A453A"}}}},
    K_GN_CLOWNFISH_01: {K_BASE: K_ORANGE,
                        K_PARTS: {BODY_AND_FINS: K_FOOD_ORANGE, "White bands": K_LABEL_WHITE, "Edging": K_BLACK, EYE_RINGS: "orange_cat"},
                        K_PRESETS: {"Black": {K_SET: {BODY_AND_FINS: "#2B2626", EYE_RINGS: "#4A3A30"}},
                                    "Maroon": {K_SET: {BODY_AND_FINS: K_HEX_7A2838, EYE_RINGS: "#A05040"}}}},
    K_GN_BLUETANG_01: {K_BASE: K_BLUE,
                       K_PARTS: {K_BODY: "wing_blue", "Dark mark and fin edges": K_BLACK, "Tail and fin ends": "banana_yellow", K_EYES: K_GOLDEN},
                       K_PRESETS: {K_YELLOW: {K_SET: {K_BODY: "#F2D028", "Dark mark and fin edges": "#D9AE14", "Tail and fin ends": "#F7E070",
                                                      K_EYES: "#8A6A20"}}}},
    K_GN_MANTARAY_01: {K_BASE: "Reef",
                       K_PARTS: {K_BACK: K_ALIEN_DARK, K_BELLY: K_PORCELAIN, "Shoulder patches": K_LABEL_WHITE, "Gills and belly spots": K_METAL_DARK,
                                 "Mouth and eyes": K_BLACK},
                       K_PRESETS: {"Black": {K_SET: {K_BACK: "#1E1F23", K_BELLY: "#3B3D44", "Shoulder patches": "#63666D",
                                                     "Gills and belly spots": "#15171A"}}}},
    K_GN_SEAL_01: {K_BASE: K_GREY,
                   K_PARTS: {K_COAT: "fabric_grey", BELLY_AND_MUZZLE: "hair_grey", K_SPOTS: K_METAL_DARK, "Nose and claws": "rubber",
                             K_EYES: K_BLACK},
                   K_PRESETS: {"Silver": {K_SET: {K_COAT: "#B4B9BE", BELLY_AND_MUZZLE: "#DCDDDC", K_SPOTS: "#6A7077"}},
                               K_DARK: {K_SET: {K_COAT: "#4A4E55", BELLY_AND_MUZZLE: "#73767B", K_SPOTS: "#262A30"}},
                               "White pup": {K_SET: {K_COAT: "#EEEBE0", BELLY_AND_MUZZLE: K_HEX_F7F5EC, K_SPOTS: "#EEEBE0"}}}},
    K_GN_OCTOPUS_01: {K_BASE: K_BROWN,
                    K_PARTS: {K_SKIN: K_TERRACOTTA, K_UNDERSIDE: K_PINK, K_BLOTCHES: K_RUST, "Suckers": K_CREAM, K_EYES: K_GOLDEN},
                    K_PRESETS: {
                             K_RED: {K_SET: {K_SKIN: K_HEX_B8443B, K_BLOTCHES: "#D97A5A", K_UNDERSIDE: "#E8B0A0"}},
                             K_BLUE: {K_SET: {K_SKIN: "#4A6A8C", K_BLOTCHES: "#6F93B4", K_UNDERSIDE: K_HEX_B7C9DA}}}},
    K_GN_JELLYFISH_01: {K_BASE: "Clear",
                    K_PARTS: {K_BELL: "clear_water", K_RINGS: K_FABRIC_PINK, K_ARMS: K_PINK, K_TENTACLES: K_CREAM, "Stomach": K_ALIEN_VIOLET},
                    K_PRESETS: {
                             K_PINK_2: {K_SET: {K_BELL: K_HEX_E8A6B8, K_RINGS: "#C0486A", K_ARMS: K_HEX_D9788C, K_TENTACLES: K_HEX_E8A6B8}},
                             K_BLUE: {K_SET: {K_BELL: K_HEX_8FB0E0, K_RINGS: "#4A7FD0", K_ARMS: K_HEX_8FB0E0, K_TENTACLES: K_HEX_B7C9DA, "Stomach": K_HEX_2B4C78}}}},
    K_GN_SHORECRAB_01: {K_BASE: K_GREEN,
                    K_PARTS: {K_SHELL: "fabric_green", K_LEGS: K_MOULD, SHELL_RELIEF: K_LEAF_DARK, K_UNDERSIDE: K_CREAM, "Joints": K_FOOD_ORANGE},
                    K_PRESETS: {
                             K_RED: {K_SET: {K_SHELL: "#A6403A", K_LEGS: "#B45A40", SHELL_RELIEF: "#7A2C2A", K_UNDERSIDE: "#E0B090"}},
                             K_BLUE: {K_SET: {K_SHELL: "#3F6A9A", K_LEGS: "#5B88B8", SHELL_RELIEF: K_HEX_2B4C78, K_UNDERSIDE: K_HEX_B7C9DA}}}},
    K_GN_STARFISH_01: {K_BASE: K_ORANGE,
                    K_PARTS: {K_SKIN: K_FOOD_ORANGE, K_KNOBS: K_STRAW, K_UNDERSIDE: K_CREAM, K_GROOVES: K_TAN, "Madreporite": K_HORN_CREAM},
                    K_PRESETS: {
                             K_VIOLET: {K_SET: {K_SKIN: K_HEX_7A58A8, K_KNOBS: "#B79AD8"}},
                             K_RED: {K_SET: {K_SKIN: K_HEX_B8443B, K_KNOBS: "#E08A70"}}}},
    K_GN_SHELL_SCALLOP_01: {K_BASE: "Rose",
                    K_PARTS: {K_SHELL: K_TERRACOTTA, K_BANDS: K_HORN_CREAM, K_INSIDE: K_CREAM},
                    K_PRESETS: {
                             K_YELLOW: {K_SET: {K_SHELL: "#D9A93A", K_BANDS: "#F0DCA0"}},
                             "Purple": {K_SET: {K_SHELL: "#7A4A7A", K_BANDS: "#C9A6C4"}}}},
    K_GN_SHELL_WHELK_01: {K_BASE: K_SANDY,
                    K_PARTS: {K_SHELL: K_TAN, K_BANDS: K_FABRIC_BROWN, K_LIP: K_HORN_CREAM, K_INSIDE: K_DARK_BROWN},
                    K_PRESETS: {
                             K_GREY: {K_SET: {K_SHELL: "#9A9A94", K_BANDS: "#62625E"}},
                             "Rust": {K_SET: {K_SHELL: "#B4704A", K_BANDS: "#7A3E2A"}}}},
    K_GN_SHELL_COCKLE_01: {K_BASE: K_SANDY,
                    K_PARTS: {K_SHELL: K_TAN, K_BANDS: K_FABRIC_BROWN},
                    K_PRESETS: {
                             "Rust": {K_SET: {K_SHELL: "#B4704A", K_BANDS: "#7A4A34"}},
                             K_GREY: {K_SET: {K_SHELL: "#8C8E92", K_BANDS: "#55565A"}}}},
    K_GN_SHELL_CONCH_01: {K_BASE: "Cream",
                    K_PARTS: {K_SHELL: K_HORN_CREAM, K_BANDS: K_TAN, K_LIP: K_PINK, K_INSIDE: K_FABRIC_PINK},
                    K_PRESETS: {
                             "Peach": {K_SET: {K_SHELL: "#EBC2A0", K_LIP: "#E88A80", K_INSIDE: "#C8605C"}},
                             K_BROWN: {K_SET: {K_SHELL: "#C9A06A", K_BANDS: "#7A4A2E"}}}},
    K_GN_CORAL_BRANCH_01: {K_BASE: "Terracotta",
                    K_PARTS: {K_BRANCHES: K_TERRACOTTA, K_TIPS: K_HORN_CREAM, "Base": K_FABRIC_BROWN},
                    K_PRESETS: {
                             K_VIOLET: {K_SET: {K_BRANCHES: K_HEX_7A58A8, K_TIPS: "#D0C0E8"}},
                             K_GREEN: {K_SET: {K_BRANCHES: "#5E8C4A", K_TIPS: "#D9E8A0"}},
                             K_PINK_2: {K_SET: {K_BRANCHES: K_HEX_D9788C, K_TIPS: "#F2D4CE"}}}},
    K_GN_CORAL_BRAIN_01: {K_BASE: "Tan",
                    K_PARTS: {K_RIDGES: K_TAN, K_GROOVES: "tan_uniform"},
                    K_PRESETS: {
                             K_BROWN: {K_SET: {K_RIDGES: "#8A5A3A", K_GROOVES: "#825536"}},
                             K_VIOLET: {K_SET: {K_RIDGES: K_HEX_7A58A8, K_GROOVES: "#72519E"}}}},
    K_GN_CORAL_FAN_01: {K_BASE: K_VIOLET,
                    K_PARTS: {K_NET: K_ALIEN_VIOLET},
                    K_PRESETS: {
                             K_RED: {K_SET: {K_NET: K_HEX_B8443B}},
                             K_ORANGE: {K_SET: {K_NET: "#E8922A"}},
                             K_YELLOW: {K_SET: {K_NET: "#D9B957"}}}},
}

# ===== Group 4, the fish (art/scripts/sea_fish2.py, sea_round_fish.py, sea_odd_fish.py, sea_seahorse.py) ======================
_SANDY = K_SANDY
_GREY = K_GREY
_BROWN = K_BROWN
_BARS = "Bars"
_SPOTS_TIPS, _FIN_EYES = "Spots and fin tips", "Fins and eye rings"
_TIPS = "Fin tips"
_BLOTCH = K_BLOTCHES
_CREAM = K_CREAM
_GOLDEN = K_GOLDEN
_MOTTLES = "Mottles and fringe edge"
_FRINGE = "Fringe and tail"
_DARK_FIN = "Fin and mottles"
_SPECKLES, _FLECKS = "Speckles", "Flecks"
_RINGS = "Rings and crown"
_BACK_FINS, _SWORD_BACK, _WHALE_BACK = "Back and fins", "Back, sword and fins", "Back, flippers and flukes"
_GOLD_SIDES, _GOLD_TIPS = "Sides and fins", "Fin tips and eyes"
_DARK_HEX = "#4A3322"
_FISH = "animals/fish/"
_PUFFER_TYPE = _FISH + "pufferfish"
_BACK, _SIDES, _BELLY, _SKIN, _SPOTS, _FINS = K_BACK, K_SIDES, K_BELLY, K_SKIN, K_SPOTS, "Fins"
_PORCELAIN, _BROWN_COAT, _STRAW = K_PORCELAIN, "brown_coat", K_STRAW


def _row(name, kind, tags):
    return {K_NAME: name, K_TYPE: kind, K_TAGS: f"animal fish sea ocean water wild {tags}", K_GROUP: None}


_NEW = {                             # key -> (id, asset row, paints)
    "tuna": ("GN_Tuna_01", _row("Bluefin tuna", _FISH + "tuna", "blue silver big"), _paint(
        "Bluefin", {_BACK: "navy", _SIDES: "metal_galv", _BELLY: _PORCELAIN, "Finlets": "banana_yellow", _FINS: K_ALIEN_DARK},
        {"Yellowfin": {_BACK: "#23516B", "Finlets": "#F2D028", _FINS: "#C9A43A"}})),
    "swordfish": ("GN_Swordfish_01", _row("Swordfish", _FISH + "swordfish", "blue big bill"), _paint(
        K_DARK, {_SWORD_BACK: K_ALIEN_DARK, _SIDES: "metal_galv", _BELLY: _PORCELAIN, "Eye rings": K_TILE_BLUE},
        {K_BLUE: {_SWORD_BACK: K_HEX_2B4C78}, "Bronze": {_SWORD_BACK: "#5A4630", _SIDES: "#B0A084"}})),
    "whale_shark": ("GN_WhaleShark_01", _row("Whale shark", _FISH + "whale-shark", "shark blue spotted big"), _paint(
        K_BLUE, {_BACK_FINS: "fabric_blue", "Belly and spots": _PORCELAIN, _BARS: "siding_blue", "Gills": K_METAL_DARK},
        {_GREY: {_BACK_FINS: "#5A5F66", _BARS: "#9A9EA4"}, _BROWN: {_BACK_FINS: "#6E5A48", _BARS: "#B09A80"}})),
    "goldfish": ("GN_Goldfish_01", _row("Fancy goldfish", _FISH + "goldfish", "freshwater pond pet orange"), _paint(
        K_ORANGE, {_GOLD_SIDES: K_FOOD_ORANGE, _BACK: "orange_cat", _BELLY: _CREAM, _GOLD_TIPS: K_EGG_WHITE, _BLOTCH: "basket_orange"},
        {"White-red": {_GOLD_SIDES: "#EDEBE2", _BACK: K_HEX_C8302A, _BLOTCH: K_HEX_C8302A, _BELLY: K_HEX_F7F5EC},
         "Black moor": {_GOLD_SIDES: "#2A2628", _BACK: "#1B1B1E", _BLOTCH: "#3A3438", _BELLY: "#3E383A", _GOLD_TIPS: "#4A4448"},
         "Calico": {_GOLD_SIDES: "#E89245", _BACK: "#5A6A85", _BLOTCH: "#26242A", _BELLY: "#EDEBE2"}})),
    "pufferfish": ("GN_Pufferfish_01", _row("Pufferfish", _PUFFER_TYPE, "reef tropical spotted puffer"), _paint(
        _SANDY, {_SKIN: _STRAW, _BELLY: _PORCELAIN, _SPOTS: _BROWN_COAT, _TIPS: K_FABRIC_BROWN, _FIN_EYES: _GOLDEN},
        {K_OLIVE: {_SKIN: K_HEX_8FA04A, _SPOTS: "#3F4A24", _TIPS: "#4E5A2C", _FIN_EYES: "#A9B562"},
         _GREY: {_SKIN: "#9EA3A6", _SPOTS: K_HEX_33383C, _TIPS: "#4A5056", _FIN_EYES: "#BCC1C4"}})),
    "puffed": ("GN_Pufferfish_Puffed_01", _row("Pufferfish, puffed up", _PUFFER_TYPE, "reef tropical spotted puffer spines ball"), _paint(
        _SANDY, {_SKIN: _STRAW, _BELLY: _PORCELAIN, _SPOTS_TIPS: _BROWN_COAT, "Spines": _CREAM, _FIN_EYES: _GOLDEN},
        {K_OLIVE: {_SKIN: K_HEX_8FA04A, _SPOTS_TIPS: "#3F4A24", _FIN_EYES: "#A9B562"}, _GREY: {_SKIN: "#9EA3A6", _SPOTS_TIPS: K_HEX_33383C, _FIN_EYES: "#BCC1C4"}})),
    "flounder": ("GN_Flounder_01", _row("Flounder", _FISH + "flounder", "flatfish bottom brown spotted"), _paint(
        _SANDY, {_SKIN: K_TAN, _MOTTLES: "dirt", _FRINGE: K_FABRIC_BROWN, K_UNDERSIDE: _PORCELAIN, _SPOTS: K_DARK_BROWN},
        {K_DARK: {_SKIN: "#6E5A40", _MOTTLES: "#4A3A28", _FRINGE: "#3A2E20"},
         _GREY: {_SKIN: "#9A9A8C", _MOTTLES: "#6E6E64", _FRINGE: "#55564E"}})),
    "moray": ("GN_MorayEel_01", _row("Moray eel", _FISH + "moray-eel", "eel reef green teeth"), _paint(
        K_GREEN, {_SKIN: K_MOULD, _BELLY: "banana_green", _DARK_FIN: K_LEAF_DARK, _SPECKLES: _STRAW, _FLECKS: K_PAINT_YELLOW},
        {_BROWN: {_SKIN: "#7A5A44", _BELLY: "#A08060", _DARK_FIN: _DARK_HEX},
         K_YELLOW: {_SKIN: "#D9B240", _BELLY: "#E8D48A", _DARK_FIN: "#8A6A20", _SPECKLES: _DARK_HEX, _FLECKS: _DARK_HEX}})),
    "seahorse": ("GN_Seahorse_01", _row("Seahorse", _FISH + "seahorse", "reef tropical yellow small"), _paint(
        K_YELLOW, {_SKIN: K_PAINT_YELLOW, _RINGS: _GOLDEN, _BELLY: _CREAM, _FINS: K_HORN_CREAM},
        {K_ORANGE: {_SKIN: "#E8782A", _RINGS: "#C25A1A", _BELLY: "#F2C088"},
         _BROWN: {_SKIN: "#7A5A44", _RINGS: _DARK_HEX, _BELLY: "#A89070"},
         K_VIOLET: {_SKIN: K_HEX_7A58A8, _RINGS: "#54367E", _BELLY: "#C0A8E0"}})),
}

SEA.update({key: row[0] for key, row in _NEW.items()})
BUILD_SEA[K_SEA][K_IDS] = list(SEA.values())
ASSETS_SEA.update({row[0]: row[1] for row in _NEW.values()})
PAINTS_SEA.update({row[0]: row[2] for row in _NEW.values()})

# ===== Group 5, the large mammals (art/scripts/sea_whales.py, sea_pinnipeds.py, sea_manatee.py) =================================
_SEA_TYPE = "animals/sea/"
_BLUE, _COAT, _HIDE, _FLIPPERS = K_BLUE, K_COAT, "Hide", "Flippers"
_LION_PALE, _PAD, _ROUGH, _CREASES = "Face and throat", "Muzzle pad", "Rough patches", "Creases"
_WHITE_BITS = "Tusks and whiskers"
_UNDER_MUZZLE = "Underside and muzzle"
_DARKER, _BLOTCHED, _PLEATS, _LIPS = "Creases and flippers", "Belly and blotches", "Throat pleats", "Mouth line"


def _mammal(name, kind, tags):
    return {K_NAME: name, K_TYPE: _SEA_TYPE + kind, K_TAGS: f"animal mammal sea ocean water wild big {tags}", K_GROUP: None}


_MAMMALS = {                         # key -> (id, asset row, paints)
    "blue_whale": ("GN_BlueWhale_01", _mammal("Blue whale", "blue-whale", "whale blue mottled"), _paint(
        _BLUE, {_WHALE_BACK: "fabric_blue", _BLOTCHED: "siding_blue", _PLEATS: "siding_grey", _LIPS: K_METAL_DARK},
        {"Slate": {_WHALE_BACK: "#4A515C", _BLOTCHED: "#8A929C", _PLEATS: "#B4B7B8"}})),
    "sea_lion": ("GN_SeaLion_01", _mammal("California sea lion", "sea-lion", "seal lion coast shore beach brown"), _paint(
        _BROWN, {_COAT: _BROWN_COAT, _LION_PALE: K_FABRIC_BROWN, _FLIPPERS: K_DARK_BROWN, "Whiskers": K_HORN_CREAM, "Nose and mouth": "rubber"},
        {"Tan female": {_COAT: "#B08A5E", _LION_PALE: "#C9A87C", _FLIPPERS: "#6E5238"},
         "Wet": {_COAT: "#3A2E2A", _LION_PALE: "#4A3A32", _FLIPPERS: "#221C1A"}})),
    "walrus": ("GN_Walrus_01", _mammal("Walrus", "walrus", "arctic ice tusks seal brown"), _paint(
        "Cinnamon", {_HIDE: K_RUST, _DARKER: "rust_dark", _PAD: "skin_tan", _ROUGH: "skin_dark", _WHITE_BITS: K_HORN_CREAM},
        {"Pale": {_HIDE: "#C08A76", _DARKER: "#96665A", _PAD: "#D9B0A0", _ROUGH: "#A87464"},
         K_DARK: {_HIDE: "#5E4436", _DARKER: "#402E26", _PAD: "#8A6A56", _ROUGH: "#4A362C"}})),
    "manatee": ("GN_Manatee_01", _mammal("Manatee", "manatee", "cow river spring gray grey"), _paint(
        _GREY, {_SKIN: "rock", _UNDER_MUZZLE: "fur_grey", _CREASES: "grey_cat", "Nails": K_HORN_CREAM, "Nostrils and mouth": K_METAL_DARK},
        {"Algae": {_SKIN: "#6E7A5A", _UNDER_MUZZLE: "#8A8E78", _CREASES: "#5A6248"},
         K_BROWN: {_SKIN: "#7A6A5C", _UNDER_MUZZLE: "#948474", _CREASES: "#5E5046"}})),
}

SEA.update({key: row[0] for key, row in _MAMMALS.items()})
BUILD_SEA[K_SEA][K_IDS] = list(SEA.values())
ASSETS_SEA.update({row[0]: row[1] for row in _MAMMALS.values()})
PAINTS_SEA.update({row[0]: row[2] for row in _MAMMALS.values()})

# ===== Group 8a, moving invertebrates (art/scripts/sea_squid.py, sea_lobster.py, sea_crab2.py, sea_jellies.py, sea_stars.py) ====
_SHELL, _LEGS, _UNDER, _CLAW_TIPS, _ARMS, _BELL = K_SHELL, K_LEGS, K_UNDERSIDE, "Claw tips", K_ARMS, K_BELL
_JELLY, _STAR, _CRAB = "gn-jellyfish", "gn-starfish", "gn-crab"
_PALE_FEELERS = "#F2F2EE"
_JOINTS_PART = "Leg tips and joints"
_SQUID_FINS = "Fins, eyes and tips"
_FEELERS = "Feelers"
_STRIPE = "Back stripe"
_LIMBS = "Legs and tail"
_FRECKLES = "Freckles"
_RAYS = "Rays"
_LOBES = "Rim lobes"
_EDGE = "Edge"
_SHELL_EDGE = "Shell and claw edges"
_KNOBS = K_KNOBS
_CENTRE = "Center and edge"
_DARKB = "Arms"
_PALEB = "Arm bands"
_DISC = "Disc"
_BODY_PART = K_BODY
_RIM_PART = "Rim"
_HORN = K_HORN_CREAM
_RED_CLAW = "#A6403A"


def _kind(name, kind, tags, group=None):
    return {K_NAME: name, K_TYPE: _SEA_TYPE + kind, K_TAGS: f"animal sea ocean water wild {tags}", K_GROUP: group}


_INVERTEBRATES = {                   # key -> (id, asset row, paints)
    "squid": ("GN_Squid_01", _kind("Common squid", "squid", "squid mollusc tentacles pink"), _paint(
        "Pale pink", {_SKIN: "skin_pale", _UNDER: K_EGG_WHITE, _FRECKLES: K_RUST, _ARMS: "skin_tan", _SQUID_FINS: (K_PINK, K_HORN_CREAM)},
        {K_RED: {_SKIN: "#C8605C", _UNDER: "#E8B0A0", _FRECKLES: K_HEX_7A2838, _ARMS: K_HEX_B8443B, _SQUID_FINS: K_HEX_D9788C},
         "Pale": {_SKIN: "#EBE6DA", _UNDER: K_HEX_F7F5EC, _FRECKLES: "#B08A80", _ARMS: "#DCCFC0", _SQUID_FINS: "#E6DCD6"}},
        {K_RED: {K_HORN_CREAM: "#F0C8B8"}, "Pale": {K_HORN_CREAM: "#F2EEE0"}})),
    "lobster": ("GN_Lobster_01", _kind("American lobster", "lobster", "lobster crustacean claws dark green coast"), _paint(
        "Dark brown", {_SHELL: K_DARK_BROWN, K_SIDES_AND_LEGS: "bark", _UNDER: K_TAN, _JOINTS_PART: K_FOOD_ORANGE, _FEELERS: K_RUST},
        {"Cooked red": {_SHELL: K_HEX_C8302A, _UNDER: "#E8A070", _JOINTS_PART: "#F2802A", _FEELERS: K_HEX_B8443B, K_SIDES_AND_LEGS: "#8E2F2A"},
         _BLUE: {_SHELL: "#2F5F9F", _UNDER: K_HEX_B7C9DA, _JOINTS_PART: "#7FB3C8", _FEELERS: "#3F6A9A", K_SIDES_AND_LEGS: "#23467A"}})),
    "prawn": ("GN_Prawn_01", _kind("Prawn", "prawn", "prawn shrimp crustacean pink reef"), _paint(
        K_PINK_2, {_BODY_PART: "skin_pale", _BACK: K_PINK, _STRIPE: K_EGG_WHITE, _LIMBS: K_FABRIC_PINK, _FEELERS: K_CREAM},
        {"Cleaner shrimp": {_BODY_PART: "#D9A441", _BACK: "#C4302B", _STRIPE: _PALE_FEELERS, _LIMBS: "#E0B060",
                            _FEELERS: _PALE_FEELERS},
         _GREY: {_BODY_PART: "#B9BDB8", _BACK: "#7C807C", _STRIPE: "#D9DCD6", _LIMBS: "#9A9E98", _FEELERS: "#8A8D91"}})),
    "edible_crab": ("GN_EdibleCrab_01", _kind("Edible crab", K_CRAB, "crab crustacean claws shore brown", _CRAB), _paint(
        _BROWN, {_SHELL: K_RUST, _LEGS: _BROWN_COAT, _SHELL_EDGE: "rust_dark", _UNDER: _HORN, _CLAW_TIPS: "shadow"},
        {"Cooked": {_SHELL: "#C0533A", _LEGS: "#A6452E", _SHELL_EDGE: "#8E2F2A"},
         K_DARK: {_SHELL: "#5A3A30", _LEGS: "#4A322A", _SHELL_EDGE: "#33221E"}})),
    "fiddler_crab": ("GN_FiddlerCrab_01", _kind("Fiddler crab", K_CRAB, "crab crustacean claw shore mud small", _CRAB), _paint(
        _BROWN, {_SHELL: K_FABRIC_BROWN, _LEGS: "dirt", "Great claw": _HORN, "Underside and claw fingers": K_CREAM, "Shell marks": K_TILE_BLUE},
        {_BLUE: {_SHELL: "#2F5F8F", "Shell marks": "#8FD0E8"},
         "Red-jointed": {_SHELL: "#4A3A34", _LEGS: _RED_CLAW, "Great claw": "#E88A60"}})),
    "compass_jellyfish": ("GN_CompassJellyfish_01", _kind("Compass jellyfish", K_JELLYFISH, "jellyfish clear see-through brown", _JELLY), _paint(
        _BROWN, {_BELL: "clear_glass", _RAYS: _BROWN_COAT, _LOBES: K_DARK_BROWN, K_TENTACLES: _HORN, _ARMS: K_CREAM},
        {K_RED: {_RAYS: _RED_CLAW, _LOBES: "#7A2C2A"}, K_VIOLET: {_RAYS: K_HEX_7A58A8, _LOBES: "#54367E"}})),
    "barrel_jellyfish": ("GN_BarrelJellyfish_01", _kind("Barrel jellyfish", K_JELLYFISH, "jellyfish clear see-through violet big", _JELLY),
                         _paint("White", {_BELL: "clear_glass", _RIM_PART: K_ALIEN_VIOLET, _ARMS: K_PORCELAIN, "Frills and center": "linen",
                                          "Arm tips and lobes": K_TILE_BLUE},
                                {_BLUE: {_BELL: K_HEX_8FB0E0, _RIM_PART: K_HEX_2B4C78},
                                 K_PINK_2: {_BELL: K_HEX_E8A6B8, _RIM_PART: "#9A3A68", "Arm tips and lobes": K_HEX_D9788C}})),
    "cushion_star": ("GN_CushionStar_01", _kind("Cushion star", K_STARFISH, "starfish reef shore orange", _STAR), _paint(
        K_ORANGE, {_SKIN: K_TERRACOTTA, _EDGE: K_TAN, _KNOBS: K_STRAW, _UNDER: _HORN},
        {K_RED: {_SKIN: "#A6302A", _KNOBS: "#F0DCA0"}, K_OLIVE: {_SKIN: "#6E7A3A", _EDGE: "#9AA05A", _KNOBS: "#D9C86A"}})),
    "brittle_star": ("GN_BrittleStar_01", _kind("Brittle star", K_STARFISH, "starfish brittle reef shore brown", _STAR), _paint(
        _BROWN, {_DARKB: K_DARK_BROWN, _PALEB: K_TAN, _DISC: K_FABRIC_BROWN, _UNDER: _HORN},
        {K_RED: {_DARKB: K_HEX_7A2838, _PALEB: "#E08A70", _DISC: _RED_CLAW},
         _GREY: {_DARKB: "#45484E", _PALEB: "#B4B7B8", _DISC: "#6E7276"}})),
    "sun_star": ("GN_SunStar_01", _kind("Sun star", K_STARFISH, "starfish sun reef red arms", _STAR), _paint(
        K_RED, {_SKIN: "cloth_red", K_BANDS: K_CREAM, _CENTRE: K_FOOD_ORANGE, _UNDER: _HORN},
        {K_VIOLET: {_SKIN: K_HEX_7A58A8, _CENTRE: "#B79AD8"}, K_ORANGE: {_SKIN: "#E8782A", _CENTRE: "#D9B240"}})),
}

SEA.update({key: row[0] for key, row in _INVERTEBRATES.items()})
BUILD_SEA[K_SEA][K_IDS] = list(SEA.values())
ASSETS_SEA.update({row[0]: row[1] for row in _INVERTEBRATES.values()})
PAINTS_SEA.update({row[0]: row[2] for row in _INVERTEBRATES.values()})
for _id, _group in ((K_GN_SHORECRAB_01, _CRAB), (K_GN_JELLYFISH_01, _JELLY), (K_GN_STARFISH_01, _STAR)):
    ASSETS_SEA[_id][K_GROUP] = _group

# ===== Groups 8b and 8c, the reef, the shells and the shore (catalog_sea_reef.py, catalog_sea_shore.py) ==================================================================
_LATER = {**catalog_sea_reef.KINDS, **catalog_sea_shore.KINDS}
SEA.update({key: row[0] for key, row in _LATER.items()})
BUILD_SEA[K_SEA][K_IDS] = list(SEA.values())
ASSETS_SEA.update({row[0]: row[1] for row in _LATER.values()})
PAINTS_SEA.update({row[0]: row[2] for row in _LATER.values()})
for _id, _group in catalog_sea_reef.GROUPS.items():
    ASSETS_SEA[_id][K_GROUP] = _group
