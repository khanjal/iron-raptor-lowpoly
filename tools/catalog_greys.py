"""The Greys beside GP_Grey_01 (art/scripts/grey_cast.py): worker, leader, elder, scout and medic, each a body of its own.

Plain data like catalog.py, which merges BUILD_GREYS, ASSETS_GREYS and PAINTS_GREYS.
"""

TYPE, GROUP = "people/alien/grey", "grey-alien"
SKIN, RIMS, BUCKLE = "Skin", "Eye rims", "Belt buckle"


def _row(name, tags):
    return {"name": name, "type": TYPE, "tags": f"new sci-fi alien grey humanoid {tags}", "group": GROUP}


ASSETS_GREYS = {
    "GP_Grey_02": _row("Grey alien, worker", "worker short small big-head harness tank tools"),
    "GP_Grey_03": _row("Grey alien, leader", "leader commander tall thin long-head collar suit"),
    "GP_Grey_04": _row("Grey alien, elder", "elder old stooped wrinkled robe shawl"),
    "GP_Grey_05": _row("Grey alien, scout", "scout stealth broad-shoulders hood cape boots gloves"),
    "GP_Grey_06": _row("Grey alien, medic", "medic doctor scientist long-nose coat mirror"),
}
KEYS_GREYS = {"grey_worker": "GP_Grey_02", "grey_leader": "GP_Grey_03", "grey_elder": "GP_Grey_04", "grey_scout": "GP_Grey_05", "grey_medic": "GP_Grey_06"}


def build_greys(clips):
    """The build group: the clips are every other person's."""
    return {"greys": {"kind": "people", "clips": clips, "people": KEYS_GREYS}}


def _paint(parts, presets, also=()):
    """A model's paints: parts {name: swatch}; presets {name: its colors in the order of the parts, then those of the swatches in `also`, which are no part
    of their own}."""
    count = len(parts)
    return {"base": "As drawn", "parts": parts,
            "presets": {name: {"set": dict(zip(parts, colors)), **({"also": dict(zip(also, colors[count:]))} if also else {})} for name, colors in presets.items()}}


PAINTS_GREYS = {
    "GP_Grey_02": _paint(
        {SKIN: "alien_grey", "Belly": "siding_green", "Belt and straps": "leather_brown", "Pouches": "tan", "Tank": "metal_dark", "Tank windows": "glow_cyan"}, {
            "Pale blue": ("#8FAEC4", "#B9D6D2", "#2B2F38", "#C9A23E", "#A7ADB2", "#F2A93B", "#5F7488"),
            "Moss green": ("#9DB380", "#C6D2A2", "#4A3A2E", "#8B8578", "#5A5F66", "#F2D25A", "#66774F"),
            "Dusk violet": ("#A79BB5", "#CDBFD2", "#39313F", "#8C7A96", "#3A3F4A", "#7BE0A0", "#6E6280"),
            "Clay": ("#B79C86", "#D9C3A8", "#3F4A38", "#6F7F4A", "#4A4C52", "#6FD6E8", "#7C6554")}, also=("fur_grey",)),
    "GP_Grey_03": _paint(
        {SKIN: "hair_grey", RIMS: "fur_grey", "Suit and boots": "alien_dark", "Mantle and front panel": "navy", "Collar lining and trim": "alien_gold"}, {
            "Imperial violet": ("#A9B5A4", "#6F7A72", "#5E4394", "#5A2E6B", "#BFC3C4"),
            "Crimson": ("#C9C4BA", "#7D766C", "#2A2426", "#8A2530", "#D9B45A"),
            "Ivory": ("#8E98A0", "#5B646C", "#D9D3C2", "#EFEAD8", "#8C6A3A"),
            "Deep sea": ("#A8BDB8", "#5F7A78", "#17363D", "#1F6A70", "#C98A4A")}),
    "GP_Grey_04": _paint(
        {SKIN: "wood_grey", "Wrinkles and eye rims": "dead_wood", "Robe": "fabric_red", "Robe folds": "book_red", "Shawl": "enamel_cream", "Sash and hems": "alien_gold"}, {
            "Pilgrim blue": ("#A3A9AC", "#6C7276", "#5F7A9A", "#33476E", "#C6CACC", "#B4683A", "#A0A5A8"),
            "Forest": ("#A9B5A4", "#6F7A6C", "#4F6B4A", "#2F4531", "#D9CDA8", "#B98F3E", "#B5A987"),
            "Ash": ("#8C857C", "#5D574F", "#55565C", "#36373D", "#A7A39A", "#BFC3C4", "#85817A"),
            "Saffron": ("#B3A28E", "#7A6A58", "#C98A2E", "#8A5A1E", "#8E3B2A", "#EFE0B0", "#6A2B1E")}, also=("laminate",)),
    "GP_Grey_05": _paint(
        {SKIN: "alien_grey", RIMS: "fur_grey", "Suit": "office_dark", "Hood and cape": "roof_green", "Boots and gloves": "rubber", BUCKLE: "glow_green"}, {
            "Desert": ("#D9CDB4", "#9A8A70", "#7D5F49", "#A5603A", "#4A3524", "#F2A93B", "#7E472A"),
            "Night": ("#8E98A6", "#596270", "#2B2F3A", "#1F2A44", "#17181C", "#6FD6E8", "#161E33"),
            "Snow": ("#A9B9C4", "#6C7D8A", "#C4CACE", "#E9ECEC", "#6E747A", "#E2503A", "#BFC6C9"),
            "Autumn": ("#A9A88A", "#6E6D52", "#5B4A36", "#8E3B2A", "#33281F", "#F2D25A", "#6A2B1E")}, also=("pine",)),
    "GP_Grey_06": _paint(
        {SKIN: "metal_galv", RIMS: "fabric_grey", "Coat": "enamel_white", "Trim and cuffs": "trailer_teal", "Mirror frame": "metal_dark", "Mirror": "glow_white"}, {
            "Surgeon": ("#A8BDA0", "#6B8068", "#5FA39F", "#EFE6CC", "#B4683A", "#F2C25A"),
            "Laboratory": ("#B9B2C4", "#7A7288", "#E4E6E8", "#6A4E9A", "#3A3F4A", "#BFE8F2"),
            "Field medic": ("#A9A58E", "#6E6B55", "#7A7F5A", "#C96A2E", "#4A4C52", "#FFF2C8"),
            "Midnight": ("#A3B4BE", "#637580", "#2E3A52", "#A9B9C4", "#C9A23E", "#D8F0F4")}),
}


# ----- the first-person hands (art/scripts/fp_hands.py), one pair for each body --------------------------------------------------------------
HANDS = {f"GP_Grey_0{n}": f"FP_Grey_0{n}" for n in range(1, 7)}                     # body: its hands
HANDS_GROUP = "grey-fp-hands"
BUILD_HANDS = {"grey": "FP_Grey_01", **{key: HANDS[body] for key, body in KEYS_GREYS.items()}}
ASSETS_HANDS = {pid: {"name": f"Grey {kind}'s first-person hands", "type": "hands/alien/grey", "group": HANDS_GROUP,
                      "tags": f"new sci-fi alien grey first-person hands vr {kind}"}
                for key, pid in BUILD_HANDS.items() if (kind := key.removeprefix("grey_")) != "grey"}
# the parts of its body's paints that a pair of hands has (the scout's are gloved and sleeved: no skin shows)
_HAND_PARTS = {"GP_Grey_02": (SKIN,), "GP_Grey_03": (SKIN, "Suit and boots", "Collar lining and trim"), "GP_Grey_04": (SKIN, "Robe", "Sash and hems"),
               "GP_Grey_05": ("Suit", "Boots and gloves"), "GP_Grey_06": (SKIN, "Coat", "Trim and cuffs")}


def _hand_paint(body, keep):
    """A body's paints cut down to the parts its hands have, with the same preset names and colors."""
    spec = PAINTS_GREYS[body]
    return {"base": spec["base"], "parts": {name: spec["parts"][name] for name in keep},
            "presets": {preset: {"set": {name: colors["set"][name] for name in keep}} for preset, colors in spec["presets"].items()}}


PAINTS_GREYS.update({HANDS[body]: _hand_paint(body, keep) for body, keep in _HAND_PARTS.items()})
