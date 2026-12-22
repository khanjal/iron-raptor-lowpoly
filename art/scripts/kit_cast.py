"""Who is who: the human people as recipes (base body, build, face, skin, pieces), by the key tools/build_site_assets.py uses. Ids, heights and default colours
are those of the models they replace. A garment has a swatch of its own on a person, so repainting one (art/data/part_names.json) leaves the others alone."""

import kit_pieces

WEAR = kit_pieces.load()
LIPS = "meat_red"


def person(model, size, build, look, *pieces):
    """A recipe. model: (id, height); build: (role of builds.json, base body) or (role, base, mass factor); look: skin, hair and the face's own factors."""
    role, base = build[:2]
    skin, hair, face = look
    out = {"id": model[0], "height": model[1], "role": role, "base": base, "pieces": list(pieces),
           "look": {"skin": skin, "brow": hair, "mouth": LIPS, "face": face, **size}}
    if len(build) > 2:
        out["mf"] = build[2]
    return out


def uniform():
    return [WEAR["work_shirt"]("tan_uniform", "tan_uniform"), WEAR["badge"](), WEAR["trousers"]("navy", "leather_brown", "gold"),
            WEAR["boots"]("black", "rubber")]


def suit(colour, shoes, neck=()):
    return [WEAR["work_shirt"]("paint_white", "paint_white"), *neck, WEAR["suit_jacket"](colour), WEAR["trousers"](colour, "rubber", "metal_galv"),
            WEAR["dress_shoes"](shoes, "rubber")]


RECIPES = {
    "farmer": person(("GP_Farmer_01", 1.931), {"mouth": None}, ("Farmer", "man"), ("skin_tan", "hair_grey", {"brow": 1.3, "nose": 1.1}),
                     WEAR["cap"]("cap_red", "straw"), WEAR["short_hair"]("hair_grey"), WEAR["full_beard"]("beard_grey", "dark_brown"),
                     WEAR["work_shirt"]("flannel", "flannel"), WEAR["trousers"]("denim", "leather_brown"), WEAR["boots"]("wood_dark", "rubber")),
    "farmer_spouse": person(("GP_FarmerSpouse_01", 1.690), {}, ("Spouse", "woman"), ("skin_pale", "hair_blond", {"smile": 1.3}),
                            WEAR["braid_hair"]("hair_blond", "leather_brown"), WEAR["dress_top"]("cream", "wood_dark"),
                            WEAR["long_skirt"]("cream", "leather_brown"), WEAR["boots"]("dark_brown", "dark_brown", size=.80)),
    "farmer_kid": person(("GP_FarmerKid_01", 1.382), {}, ("Kid", "kid"), ("skin_pale", "hair_blond", {"smile": 1.5}),
                         WEAR["mop_hair"]("hair_blond"), WEAR["tee"]("rust", "rust"), WEAR["trousers"]("denim", "denim", None),
                         WEAR["boots"]("rubber", "paint_white", top=.22, size=.90)),
    "sheriff": person(("GP_Sheriff_01", 2.064), {}, ("Sheriff", "man", 1.28),
                      ("skin", "hair_black", {"width": 1.07, "brow": 1.6, "tilt": -.002, "eyes": .9, "nose": 1.2, "smile": -.3}),
                      WEAR["campaign_hat"](), WEAR["short_hair"]("hair_black"), WEAR["moustache"]("tash_black"), *uniform()),
    "deputy": person(("GP_Deputy_01", 1.841), {}, ("Deputy", "man", .92),
                     ("skin_dark", "hair_black", {"width": .96, "eyes": 1.1, "smile": 1.5, "apart": 1.04}),
                     WEAR["buzz_cut"]("hair_black"), *uniform()),
    "fbi_agent": person(("GP_FbiAgent_01", 1.878), {}, ("FbiAgent", "man"), ("skin_pale", "hair_blond", {"width": .97, "brow": .85, "mouth": .85, "smile": 0.0}),
                        WEAR["short_hair"]("hair_blond"), *suit("navy", "black", (WEAR["tie"](),))),
    "fbi_agent_f": person(("GP_FbiAgentF_01", 1.747), {}, ("FbiAgentF", "woman"), ("skin_tan", "hair_black", {"eyes": 1.05, "tilt": .002, "smile": .5}),
                          WEAR["bob"]("hair_black"), *suit("navy", "black")),
    "mib": person(("GP_Mib_01", 1.878), {}, ("Mib", "man", 1.12), ("skin_pale", "hair_black", {"width": 1.04, "brow": 1.4, "tilt": -.004, "smile": -1.0}),
                  WEAR["buzz_cut"]("hair_black"), WEAR["sunglasses"](), *suit("black", "shoe_black", (WEAR["tie"](),))),
    "worker": person(("GP_Worker_01", 1.917), {}, ("Worker", "man", 1.4), ("skin_dark", "hair_black", {"width": 1.05, "nose": 1.25, "mouth": 1.15}),
                     WEAR["hard_hat"](), WEAR["short_hair"]("hair_black"), WEAR["work_shirt"]("denim", "denim"), WEAR["hivis_vest"](),
                     WEAR["trousers"]("grey_suit", "leather_brown"), WEAR["boots"]("rubber", "wood_dark")),
    "waitress": person(("GP_Waitress_01", 1.728), {}, ("Waitress", "woman", 1.1), ("skin_tan", "hair_black", {"eyes": 1.12, "smile": 1.8, "width": 1.02}),
                       WEAR["bun"]("hair_black"), WEAR["dress_top"]("cloth_red", "cloth_red"), WEAR["long_skirt"]("cloth_red", "cloth_red"),
                       WEAR["apron"](), WEAR["dress_shoes"]("black", "black")),
    "grandparent": person(("GP_Grandparent_01", 1.800), {}, ("Grandparent", "elder"), ("skin_pale", "hair_grey", {"brow": .8, "tilt": .003, "nose": 1.2}),
                          WEAR["fedora"]("black", "rubber"), WEAR["short_hair"]("hair_grey"), WEAR["glasses"]("metal_dark"),
                          WEAR["work_shirt"]("linen", "linen"), WEAR["cardigan"](), WEAR["trousers"]("brown_coat", "leather_brown"),
                          WEAR["dress_shoes"]("wood_dark", "wood_dark")),
    "nordic": person(("GP_Nordic_01", 2.108), {"eye": "glow_cyan"}, ("FbiAgent", "man", .84),
                     ("skin_pale", "hair_blond", {"width": .93, "brow": .6, "apart": 1.1, "eyes": 1.15, "nose": .8, "smile": 0.0}),
                     WEAR["long_hair"]("hair_blond"), WEAR["sweater"]("linen", "linen"), WEAR["long_skirt"]("linen", "linen"),
                     WEAR["dress_shoes"]("linen", "linen")),
}

# the outfits a person offers on the site, after their own: name -> pieces. Every outfit wears the swatches the person's paint parts name.
OUTFITS = {
    "farmer": ("Work", {"Cold day": [WEAR["beanie"]("cap_red", "cap_red"), WEAR["short_hair"]("hair_grey"), WEAR["full_beard"]("beard_grey", "dark_brown"),
                                     WEAR["sweater"]("flannel", "flannel"), WEAR["cargo_trousers"]("denim", "dark_brown"),
                                     WEAR["wellingtons"]("wood_dark", "rubber")]}),
    "farmer_kid": ("Play", {"Rainy day": [WEAR["mop_hair"]("hair_blond"), WEAR["hoodie"]("rust", "cream"), WEAR["cargo_trousers"]("denim", "denim"),
                                          WEAR["wellingtons"]("rubber", "rubber")]}),
}


def outfit_recipes():
    """Each extra outfit as a recipe of its own, keyed "person:outfit"."""
    return {f"{key}:{name}": {**RECIPES[key], "pieces": pieces} for key, (_first, others) in OUTFITS.items() for name, pieces in others.items()}
