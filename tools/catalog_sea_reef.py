"""The reef things and shells (art/scripts/sea_urchins.py, sea_anemone.py, sea_corals.py, sea_bivalves.py, sea_snails.py): their rows and paints.

Plain data; catalog_sea.py adds it to its own tables. KINDS: key -> (id, asset row, paints). GROUPS: the earlier models that join a kind's variants.
"""
from catalog_sea_paint import paint as _paint

SHELL_GROUP, CORAL_GROUP, URCHIN_GROUP, ANEMONE_GROUP = "gn-seashell", "gn-coral", "gn-urchin", "gn-anemone"
_SEA = "animals/sea/"
_SHELL, _INSIDE, _LIP, _TIPS, _BASE, _BRANCHES, _BODY = "Shell", "Inside", "Lip", "Tips", "Base", "Branches", "Body"
_BANDS, _UNDER, _SPINES, _SPOTS = "Bands", "Underside", "Spines", "Spots"
_TAN, _PURPLE, _PINK, _GREEN, _WHITE, _GREY, _BROWN, _RED = "Tan", "Purple", "Pink", "Yellow-green", "Bleached white", "Grey", "Brown", "Red"
_HORN, _BROWN_WOOD, _TAN_SWATCH, _PORCELAIN, _CREAM, _DARK = "horn_cream", "fabric_brown", "tan", "porcelain", "cream", "dark_brown"
_FABRIC_RED, _BROWN_COAT, _UNIFORM, _CONCRETE = "fabric_red", "brown_coat", "tan_uniform", "concrete"

_ARMS = "Tentacles"
_COLUMN = "Column"
_STRIPES = "Stripes"
_MANTLE = "Mantle"
_MANTLE_SPOTS = "Mantle spots"
_FLAMES = "Flames"
_FLOWER = "Flower outline"
_GROOVES = "Grooves"
_RIBS = "Ribs"
_RIMS = "Rims"
_LEAF = "Green"
_PETALS = "Petals"
_URCHIN = "urchin"
_ANEMONE = "anemone"
_BACK = "Back"
_DISC = "Disc"
_EDGE = "Rim"
_LID = "Lid"
_BRICK = "#B8443B"
_BRICK_DARK = "#8E2F2A"
_PLUM = "#6E4FA0"
# the colours a coral comes in: (the living branches or face, its paler tips, its shaded face)
_CORAL_COLOURS = {_TAN: ("#C49A5E", "#F0D29A", "#B79A6A"), _PURPLE: ("#7A58A8", "#D0C0E8", "#5E4488"),
                  _PINK: ("#D9788C", "#F2D4CE", "#B85C74"), _GREEN: ("#9AAE45", "#E2EDA0", "#748A36"),
                  _WHITE: ("#EDEBE2", "#F7F5EC", "#CFCCC0")}


def _coral(base, parts, main, tip, shade=None):
    """A coral's paints in every colour but the one it is drawn in: `main`, `tip` and `shade` name the parts that take them."""
    presets = {}
    for name, (face, pale, dark) in _CORAL_COLOURS.items():
        if name == base:
            continue
        colours = {main: face}
        if tip:
            colours[tip] = pale
        if shade:
            colours[shade] = dark
        presets[name] = colours
    return _paint(base, parts, presets)


def _row(name, kind, tags, group):
    return {"name": name, "type": _SEA + kind, "tags": f"sea ocean water nature {tags}", "group": group}


def _shell(name, tags):
    return _row(name, "shell", f"beach shore shell {tags}", SHELL_GROUP)


def _reef(name, tags):
    return _row(name, "coral", f"reef coral {tags}", CORAL_GROUP)


_COWRIE = _paint(
        "Tiger", {_BACK: "golden", "Sides": _TAN_SWATCH, _SPOTS: _BROWN_COAT, "Teeth": _PORCELAIN, _BASE: _CREAM},
        {"Pale": {_BACK: "#E8DDBE", "Sides": "#EBDDB5", _SPOTS: "#C49A5E"}, "Dark": {_BACK: "#7A4A2E", _SPOTS: "#2B2626"}})

KINDS = {
    _URCHIN: ("GN_SeaUrchin_01", _row("Long-spined sea urchin", _URCHIN, "animal reef urchin spines black", URCHIN_GROUP), _paint(
        "Black", {_SPINES: "black", _BODY: "shadow", "Short spines": "grape_purple"},
        {_PURPLE: {_SPINES: "#54367E", _BODY: "#3A2A58", "Short spines": "#8A6AB8"}})),
    "pencil_urchin": ("GN_SeaUrchin_Pencil_01", _row("Slate pencil urchin", _URCHIN, "animal reef urchin spines brown", URCHIN_GROUP), _paint(
        _BROWN, {_SPINES: "rust", _BODY: _BROWN_COAT, "Spine collars": _HORN, _TIPS: "rust_dark"},
        {_RED: {_SPINES: _BRICK, _BODY: "#6B3A28", _TIPS: _BRICK_DARK}})),
    "urchin_test": ("GN_SeaUrchin_Test_01", _row("Sea urchin shell", _URCHIN, "urchin beach shore shell pink", URCHIN_GROUP), _paint(
        _PINK, {_SHELL: "fabric_pink", _BANDS: "terracotta", "Lines": _HORN, "Knobs": _CREAM, "Crown": _BROWN_COAT},
        {_LEAF: {_SHELL: "#8FA878", _BANDS: "#5E7F5A"}, _PURPLE: {_SHELL: "#A88AC0", _BANDS: _PLUM}})),
    _ANEMONE: ("GN_Anemone_01", _row("Sea anemone", _ANEMONE, "animal reef anemone tentacles purple", ANEMONE_GROUP), _paint(
        "Purple tips", {_ARMS: _HORN, _TIPS: "alien_violet", _COLUMN: (_BROWN_WOOD, _DARK), _DISC: _TAN_SWATCH, "Mouth": "straw"},
        {_LEAF: {_ARMS: "#9CCB6A", _TIPS: "#E2EDA0", _COLUMN: "#4F6A32", _DISC: "#6E8C4A"},
         _RED: {_ARMS: "#E08A70", _TIPS: "#F2D4CE", _COLUMN: _BRICK_DARK, _DISC: _BRICK}},
        {_LEAF: {_DARK: "#2F4020"}, _RED: {_DARK: "#5A1E1C"}})),
    "closed_anemone": ("GN_Anemone_Closed_01", _row("Sea anemone, closed", _ANEMONE, "animal reef shore anemone beadlet red", ANEMONE_GROUP),
                       _paint(_RED, {_BODY: "cloth_red", _STRIPES: _FABRIC_RED, _EDGE: "barn_red", "Foot line": "tile_blue"},
                              {_LEAF: {_BODY: "#4F7A32", _STRIPES: "#5E8C4A", _EDGE: "#3F5F32"},
                               _BROWN: {_BODY: "#7A4A2E", _STRIPES: "#8A5A3A", _EDGE: "#5A3424"}})),
    "table_coral": ("GN_Coral_Table_01", _reef("Table coral", "flat plate tan"),
                    _coral(_TAN, {_BRANCHES: _TAN_SWATCH, _TIPS: _HORN, _UNDER: _UNIFORM, _BASE: _BROWN_WOOD}, _BRANCHES, _TIPS, _UNDER)),
    "tube_coral": ("GN_Coral_Tube_01", _reef("Tube coral", "pipes yellow"),
                   _coral("Yellow", {"Tubes": "straw", _RIMS: _HORN, _INSIDE: _DARK, _BASE: _BROWN_WOOD}, "Tubes", _RIMS)),
    "mushroom_coral": ("GN_Coral_Mushroom_01", _reef("Mushroom coral", "disc ribs tan"),
                       _coral(_TAN, {_RIBS: _TAN_SWATCH, _GROOVES: _UNIFORM, _UNDER: _BROWN_WOOD, "Mouth": _DARK}, _RIBS, None, _GROOVES)),
    "cabbage_coral": ("GN_Coral_Cabbage_01", _reef("Cabbage coral", "leaf plates green"),
                      _coral("Olive", {"Leaves outside": "mould", "Leaves inside": "fabric_green", _RIMS: _HORN, _BASE: _BROWN_WOOD},
                             "Leaves inside", _RIMS, "Leaves outside")),
    "elkhorn_coral": ("GN_Coral_Elkhorn_01", _reef("Elkhorn coral", "branching antler tan"),
                      _coral(_TAN, {_BRANCHES: _TAN_SWATCH, _TIPS: _HORN, _UNDER: _UNIFORM, "Trunk": _BROWN_WOOD}, _BRANCHES, _TIPS, _UNDER)),
    "antler_coral": ("GN_Coral_Branch_02", _reef("Staghorn coral thicket", "branching staghorn tan big"),
                     _coral(_TAN, {_BRANCHES: _TAN_SWATCH, _TIPS: _HORN, _BASE: _BROWN_WOOD}, _BRANCHES, _TIPS)),
    "feather_fan": ("GN_Coral_Fan_02", _reef("Feather sea fan", "fan tall red"), _coral(_RED, {"Fan": _FABRIC_RED}, "Fan", None)),
    "razor_clam": ("GN_Shell_Razor_01", _shell("Razor clam shell", "clam long brown"), _paint(
        _BROWN, {_SHELL: _BROWN_COAT, _BANDS: _TAN_SWATCH, "Center band": _HORN, _INSIDE: _PORCELAIN, "Inner rim": _CREAM},
        {"Olive": {_SHELL: "#6F7F4A", _BANDS: "#A3B24A"}})),
    "mussel": ("GN_Shell_Mussel_01", _shell("Blue mussel shell", "mussel pair blue black"), _paint(
        "Blue-black", {_SHELL: "navy", _BANDS: "shadow", _INSIDE: _PORCELAIN, "Inner rim": "siding_blue"},
        {_BROWN: {_SHELL: "#6B4A2E", _BANDS: "#4A3322"}, "Green-lipped": {_SHELL: "#3F7D3A", _BANDS: "#2F5A3A"}})),
    "oyster": ("GN_Shell_Oyster_01", _shell("Oyster with a pearl", "oyster pearl pair grey rough"), _paint(
        _GREY, {_SHELL: _CONCRETE, "Patches": "fur_grey", "Ridges": "wood_grey", "Layers and edge": "dead_wood", _INSIDE: _PORCELAIN},
        {_BROWN: {_SHELL: "#9A8466", "Patches": "#7A6048", "Ridges": "#8A7460", "Layers and edge": "#5E4A38"}})),
    "giant_clam": ("GN_Shell_GiantClam_01", _shell("Giant clam", "clam giant reef animal mantle blue"), _paint(
        _GREY, {_SHELL: _CONCRETE, "Folds": "linen", "Lip and inside": (_HORN, _PORCELAIN), _MANTLE: "trailer_teal", _MANTLE_SPOTS: "tile_blue"},
        {_PURPLE: {_MANTLE: _PLUM, _MANTLE_SPOTS: "#A88AC0"}, _BROWN: {_MANTLE: "#8A6A3A", _MANTLE_SPOTS: "#C9A86A"}})),
    "limpet": ("GN_Shell_Limpet_01", _shell("Limpet shell", "limpet cone grey ribbed"), _paint(
        _GREY, {_RIBS: _CONCRETE, _GROOVES: "fur_grey", "Crown": "wood_grey", _INSIDE: _HORN, _EDGE: "dead_wood"},
        {_BROWN: {_RIBS: "#9A8466", _GROOVES: "#7A6048", "Crown": "#6B4A2E", _EDGE: "#5E4A38"}})),
    "top_shell": ("GN_Shell_Top_01", _shell("Top shell", "snail spiral cone red"), _paint(
        _RED, {_SHELL: _HORN, _FLAMES: _FABRIC_RED, _LIP: _PORCELAIN, _INSIDE: "egg_blue"},
        {_PURPLE: {_FLAMES: _PLUM}, _LEAF: {_SHELL: "#D9CDB5", _FLAMES: "#5E7F5A"}})),
    "moon_snail": ("GN_Shell_Moon_01", _shell("Moon snail shell", "snail spiral round tan"), _paint(
        _TAN, {_SHELL: _TAN_SWATCH, "Band": _BROWN_WOOD, _LIP: _PORCELAIN, _INSIDE: _BROWN_COAT},
        {_GREY: {_SHELL: "#9A9A94", "Band": "#62625E"}})),
    "auger": ("GN_Shell_Auger_01", _shell("Auger shell", "snail spiral long pointed"), _paint(
        "Spotted", {_SHELL: _HORN, _FLAMES: _BROWN_COAT, _LIP: _CREAM, _INSIDE: _DARK},
        {_RED: {_FLAMES: _BRICK}, _GREY: {_SHELL: "#D9DCD6", _FLAMES: "#62625E"}})),
    "cowrie": ("GN_Shell_Cowrie_01", _shell("Cowrie shell", "cowrie snail spotted glossy"), _COWRIE),
    "cowrie_back": ("GN_Shell_Cowrie_02", _shell("Cowrie shell, upturned", "cowrie snail spotted teeth"), _COWRIE),
    "nautilus": ("GN_Shell_Nautilus_01", _shell("Nautilus shell", "nautilus spiral striped"), _paint(
        "Striped", {_SHELL: _HORN, _STRIPES: _BROWN_COAT, "Mouth rim": "rust", _INSIDE: _PORCELAIN},
        {_RED: {_STRIPES: _BRICK, "Mouth rim": _BRICK_DARK}})),
    "sand_dollar": ("GN_Shell_SandDollar_01", _shell("Sand dollar", "urchin flat flower"), _paint(
        _TAN, {_SHELL: _TAN_SWATCH, _FLOWER: _BROWN_WOOD, _PETALS: _HORN, _UNDER: _UNIFORM},
        {_WHITE: {_SHELL: "#E6E2D6", _FLOWER: "#B9B6B0", _PETALS: "#F7F5EC", _UNDER: "#D9D5C8"},
         "Purple (alive)": {_SHELL: "#6E4F7A", _FLOWER: "#453050", _PETALS: "#8A6A98", _UNDER: "#5A4064"}})),
    "scallop_pair": ("GN_Shell_ScallopPair_01", _shell("Scallop, closed", "scallop pair ribbed"), _paint(
        "Rose", {_LID: "terracotta", _RIBS: _HORN, "Lower shell and bands": _CREAM},
        {"Yellow": {_LID: "#D9A93A", _RIBS: "#F0DCA0"}, _PURPLE: {_LID: "#7A4A7A", _RIBS: "#C9A6C4"}})),
}

GROUPS = {"GN_Shell_Scallop_01": SHELL_GROUP, "GN_Shell_Whelk_01": SHELL_GROUP, "GN_Shell_Cockle_01": SHELL_GROUP,
          "GN_Shell_Conch_01": SHELL_GROUP, "GN_Coral_Branch_01": CORAL_GROUP, "GN_Coral_Brain_01": CORAL_GROUP, "GN_Coral_Fan_01": CORAL_GROUP}
