"""The shore props (art/scripts/sea_gear.py, sea_shore.py): their rows and paints.

Plain data; catalog_sea.py adds it to its own tables. KINDS: key -> (id, asset row, paints).
"""

FLOAT_GROUP, WEED_GROUP, TRAP_GROUP = "gn-float", "gn-seaweed", "gn-trap"
_FLOAT, _NET, _TRAP = "equipment/fishing/float", "equipment/fishing/net", "equipment/fishing/trap"
_ROPE, _ROPE_DARK, _GLASS, _PAPER, _CORK, _FLOATS, _WOOD, _BAIT = "Rope", "Knots", "Glass", "Paper", "Cork", "Floats", "Wood", "Bait"
_WEED, _BLADDERS, _STALK = "Fronds", "Bladders", "Stalk"
_TAN, _BROWN, _STRAW, _ORANGE = "tan", "fabric_brown", "straw", "food_orange"
_RED, _BLUE, _GREEN = "Red", "Blue", "Green"
_TOP = "Top"
_UNDER = "Under"
_ENDS = "Ends"
_BODY = "Body"
_NETTING = "Net"
_UNDER_NET = "Under net"
_WIRE = "Wire"
_POUCH = "Pouch"
_EDGES = "Edges"
_BARK = "bark"
_DARK_FRONDS = "Dark fronds"
_BLADES = "Blades"
_PALE_BLADES = "Pale blades"
_BRICK_DARK = "#8E2F2A"


def _paint(base, parts, presets):
    return {"base": base, "parts": parts, "presets": {name: {"set": colours} for name, colours in presets.items()}}


def _row(name, kind, tags, group=None):
    return {"name": name, "type": kind, "tags": f"beach shore sea fishing {tags}", "group": group}


KINDS = {
    "pearl": ("GN_Pearl_01", _row("Pearl", "nature/shore/pearl", "oyster gem jewel new"), _paint(
        "White", {_TOP: "porcelain", _UNDER: "egg_white"},
        {"Pink": {_TOP: "#F2D4CE", _UNDER: "#E2B8B0"}, "Black": {_TOP: "#4A4A58", _UNDER: "#2B2B36"}, "Golden": {_TOP: "#F0DCA0", _UNDER: "#D9C074"}})),
    "glass_float": ("GN_Float_Glass_01", _row("Glass net float", _FLOAT, "float buoy glass net rope green weathered", FLOAT_GROUP), _paint(
        _GREEN, {_GLASS: "clear_green", _ROPE: _STRAW, _ROPE_DARK: _TAN},
        {"Aqua": {_GLASS: "#5DAEDC"}, "Amber": {_GLASS: "#C8862A"}})),
    "cork_float": ("GN_Float_Cork_01", _row("Cork float", _FLOAT, "float cork rope weathered", FLOAT_GROUP), _paint(
        "Cork", {_CORK: _TAN, _ENDS: _BROWN, _ROPE: _STRAW},
        {_RED: {_CORK: "#B8443B", _ENDS: _BRICK_DARK}, "White": {_CORK: "#E6E2D6", _ENDS: "#B9B6B0"}})),
    "plastic_float": ("GN_Float_Plastic_01", _row("Plastic buoy", _FLOAT, "float buoy plastic orange new", FLOAT_GROUP), _paint(
        "Orange", {_BODY: _ORANGE, "Band": "label_white", "Fittings": "metal_dark", _ROPE: _STRAW},
        {_RED: {_BODY: "#C8302A"}, _BLUE: {_BODY: "#2F5F9F"}, "Yellow": {_BODY: "#E8C432"}})),
    "net_heap": ("GN_NetHeap_01", _row("Heap of fishing net", _NET, "net rope floats heap harbour weathered"), _paint(
        "Teal", {_NETTING: "trailer_teal", _UNDER_NET: "roof_green", "Edge rope": _STRAW, _FLOATS: _TAN, "Float ends": _BROWN},
        {_GREEN: {_NETTING: "#5E8C4A", _UNDER_NET: "#3F5F32"}, "Grey": {_NETTING: "#9A9A94", _UNDER_NET: "#62625E"}})),
    "lobster_pot": ("GN_LobsterPot_01", _row("Lobster pot", _TRAP, "lobster pot creel wood trap harbour weathered", TRAP_GROUP), _paint(
        "Weathered", {_WOOD: "wood_grey", "Frame": "wood_dark", "Netting": _STRAW, "Mouth ring": _TAN, _BAIT: _ORANGE},
        {"New wood": {_WOOD: "#C49A5E", "Frame": "#8A6A3A"}, "Green net": {"Netting": "#5E8C4A", "Mouth ring": "#3F5F32"}})),
    "crab_trap": ("GN_CrabTrap_01", _row("Crab trap", _TRAP, "crab trap cage wire harbour new", TRAP_GROUP), _paint(
        "Galvanised", {_WIRE: "metal_galv", _BAIT: _ORANGE},
        {"Rusty": {_WIRE: "#8A5A3A"}, _GREEN: {_WIRE: "#4F6A32"}})),
    "message_bottle": ("GN_MessageBottle_01", _row("Message in a bottle", "nature/shore/bottle", "bottle glass message letter paper weathered"), _paint(
        "Clear", {_GLASS: "clear_glass", _PAPER: "paper", "Paper ends": _TAN, "String": "fabric_red"},
        {_GREEN: {_GLASS: "#3E8F55"}, "Brown": {_GLASS: "#7A4F2A"}})),
    "egg_case": ("GN_EggCase_01", _row("Mermaid's purse", "nature/shore/egg-case", "egg case skate ray purse weathered"), _paint(
        "Black-brown", {_POUCH: "dark_brown", _EDGES: _BARK},
        {"Olive": {_POUCH: "#6F7F4A", _EDGES: "#4F5F32"}, "Amber": {_POUCH: "#9A6A2A", _EDGES: "#6B4A1E"}})),
    "dried_seaweed": ("GN_Seaweed_Dried_01", _row("Dried seaweed", "nature/plants/seaweed", "seaweed wrack dried weathered", WEED_GROUP), _paint(
        "Brown", {_WEED: "mould", _DARK_FRONDS: "dark_brown", "Holdfast": _BARK, _BLADDERS: "golden"},
        {"Black": {_WEED: "#3A3A30", _DARK_FRONDS: "#2B2626", _BLADDERS: "#5A5A40"}, _RED: {_WEED: _BRICK_DARK, _DARK_FRONDS: "#6B2430"}})),
    "kelp": ("GN_Kelp_01", _row("Kelp plant", "nature/plants/kelp", "kelp seaweed underwater plant fresh", WEED_GROUP), _paint(
        "Olive", {_BLADES: "mould", _PALE_BLADES: "fabric_mustard", _STALK: _BARK, _BLADDERS: "golden"},
        {_GREEN: {_BLADES: "#4F7A32", _PALE_BLADES: "#7A9A3A"}, _RED: {_BLADES: _BRICK_DARK, _PALE_BLADES: "#B8443B"}})),
}
