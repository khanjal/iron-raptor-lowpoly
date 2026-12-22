"""The alien ship's inside pieces (art/scripts/ship_trophies.py, ship_case.py, ship_helm.py): how they are built, how the browser describes them and their paints.

Plain data like catalog.py, which merges BUILD_SHIP, ASSETS_SHIP and PAINTS_SHIP at its end.
"""

_TROPHY = "sci-fi alien ship interior trophy award rank new"

ASSETS_SHIP = {
    aid: {"name": name, "type": f"sci-fi/trophy/{kind}", "tags": f"{_TROPHY} {tags}", "group": "sf-trophy-hat" if kind == "tinfoil-hat" else None}
    for aid, name, kind, tags in (
        ("SF_TrophyCow_01", "Abducted cow trophy", "cow", "cow tractor beam abduction animal"),
        ("SF_TrophyHat_01", "Tinfoil hat trophy with glasses", "tinfoil-hat", "tinfoil foil hat bust glasses aerial"),
        ("SF_TrophyHat_02", "Tinfoil hat trophy with aerials", "tinfoil-hat", "tinfoil foil hat bust antennae aerial"),
        ("SF_TrophyCorn_01", "Golden corn trophy", "golden-corn", "corn maize cob crop circle farm"),
    )
}

BUILD_SHIP = {"ship_trophies": {"script": "ship_trophies.py", "ids": list(ASSETS_SHIP)}}

_STYLES = ("Royal", "Clean", "Grown", "Salvage")
_CASE = "sci-fi alien ship interior trophy case display stand turning lit new"
_CASES = {f"SF_TrophyCase{style}_{rings:02d}": {"name": f"{style} trophy case, {word}", "type": "sci-fi/trophy-case/open",
                                                "tags": f"{_CASE} {style.lower()} open", "group": "sf-trophy-case"}
          for style in _STYLES for rings, word in ((1, "one ring"), (2, "two rings"), (3, "three rings"))}
_CAROUSELS = {f"SF_TrophyCarousel{style}_01": {"name": f"{style} trophy carousel", "type": "sci-fi/trophy-case/carousel",
                                               "tags": f"{_CASE} {style.lower()} carousel endless cover", "group": "sf-trophy-carousel"}
              for style in _STYLES}
ASSETS_SHIP.update(_CASES)
ASSETS_SHIP.update(_CAROUSELS)
BUILD_SHIP["ship_case"] = {"script": "ship_case.py", "ids": [*_CASES, *_CAROUSELS]}

_HELMS = {f"SF_Helm{style}_01": {"name": f"{style} helm console", "type": "sci-fi/console/helm",
                                "tags": f"sci-fi alien ship interior helm console cockpit controls levers screens new {style.lower()}",
                                "group": "sf-helm"}
          for style in ("Clean", "Grown", "Salvage")}
ASSETS_SHIP.update(_HELMS)
BUILD_SHIP["ship_helm"] = {"script": "ship_helm.py", "ids": list(_HELMS)}

# the rank is the `gold` swatch and nothing else on a trophy uses it (swatch names, not colours)
_RANKS = {"base": "Gold", "parts": {"Rank metal": "gold"},
          "presets": {name: {"set": {"Rank metal": swatch}} for name, swatch in (("Bronze", "copper"), ("Silver", "metal_galv"), ("Alien", "glow_white"))}}

PAINTS_SHIP = {aid: dict(_RANKS) for aid in BUILD_SHIP["ship_trophies"]["ids"]}
