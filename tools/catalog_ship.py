"""The alien ship's inside pieces (art/scripts/ship_trophies.py, ship_case.py): how they are built, how the browser describes them and their paints.

Plain data like catalog.py, which merges BUILD_SHIP, ASSETS_SHIP and PAINTS_SHIP at its end.
"""

_TROPHY = "sci-fi alien ship interior trophy award rank new"

ASSETS_SHIP = {
    aid: {"name": name, "type": f"sci-fi/trophy/{kind}", "tags": f"{_TROPHY} {tags}", "group": "sf-trophy-hat" if kind == "tinfoil-hat" else None}
    for aid, name, kind, tags in (
        ("SF_TrophyCow_01", "Abducted cow trophy", "cow", "cow tractor beam abduction animal"),
        ("SF_TrophyHat_01", "Tinfoil hat trophy", "tinfoil-hat", "tinfoil foil hat stand"),
        ("SF_TrophyHat_02", "Tinfoil hat trophy with antennae", "tinfoil-hat", "tinfoil foil hat stand antennae aerial"),
        ("SF_TrophyCorn_01", "Golden corn trophy", "golden-corn", "corn maize cob crop circle farm"),
    )
}

BUILD_SHIP = {"ship_trophies": {"script": "ship_trophies.py", "ids": list(ASSETS_SHIP)}}

# the rank is the `gold` swatch and nothing else on a trophy uses it (swatch names, not colours)
_RANKS = {"base": "Gold", "parts": {"Rank metal": "gold"},
          "presets": {name: {"set": {"Rank metal": swatch}} for name, swatch in (("Bronze", "copper"), ("Silver", "metal_galv"), ("Alien", "glow_white"))}}

PAINTS_SHIP = {aid: _RANKS for aid in BUILD_SHIP["ship_trophies"]["ids"]}
