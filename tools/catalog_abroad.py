"""Street pieces and skyline towers of Paris, London and Tokyo (art/scripts/streets_abroad.py, landmark_towers.py; docs/assets/briefs/streets-abroad.md).

Plain data like catalog.py, which merges BUILD_ABROAD, ASSETS_ABROAD and PAINTS_ABROAD at its end.
"""

RED, GREEN, NAVY, WHITE, BLACK, IRON, BROWN = "label_red", "tile_green", "navy", "enamel_white", "black", "pine", "fabric_brown"
YELLOW = "paint_yellow"
BODY, LOWER, CASTING, STEEL = "Body", "Lower body", "Cast iron", "Lattice"
NEW_YORK, AMERICA = "new-york usa", "usa new-york chicago san-francisco"
PARIS, LONDON, TOKYO = "paris france europe", "london uk england britain europe", "tokyo japan asia"


def _far(name, type_, place, words):
    return {"name": f"{name}, distant", "type": type_, "tags": f"new distant lod background city {place} {words}", "group": None}


def _tower(name, kind, place, words):
    return {"name": name, "type": f"building/landmark/{kind}", "tags": f"new city skyline landmark {place} {words}", "group": None}


STREETS = {
    "GV_ParisBusFar_01": _far("City bus, white and green", "vehicles/road/city-bus", PARIS, "bus transit public"),
    "GV_DoubleDeckerFar_01": _far("Double-decker bus", "vehicles/road/double-decker", LONDON, "bus red transit public two floors"),
    "GV_BlackCabFar_01": _far("Black cab", "vehicles/road/taxi", LONDON, "taxi car hackney"),
    "GV_TaxiTokyoFar_01": _far("Tall hatchback taxi", "vehicles/road/taxi", TOKYO, "car cab blue hybrid"),
    "GV_KeiVanFar_01": _far("Kei van", "vehicles/road/van", TOKYO, "small mini delivery white"),
    "GR_NewsKioskFar_01": _far("News kiosk", "street/furniture/kiosk", PARIS, "newspaper magazines stand green shop"),
    "GR_PosterColumnFar_01": _far("Poster column", "street/furniture/poster-column", PARIS, "advertising theater green"),
    "GR_StreetLamp_ParisFar_01": _far("Street lamp, cast iron", "street/lights/lamp-post", PARIS, "lantern light"),
    "GR_PillarBoxFar_01": _far("Pillar box", "street/furniture/mail-box", LONDON, "post letters red mail"),
    "RS_PhoneBoxRedFar_01": _far("Red phone box", "roadside/phones/booth", LONDON, "telephone kiosk"),
    "GR_VendingMachinesFar_01": _far("Two drink machines", "street/furniture/vending-machine", TOKYO, "vending soda lit"),
    "GR_UtilityPoleFar_01": _far("Concrete utility pole", "street/utilities/utility-pole", TOKYO, "electric power transformer lamp"),
}
CORNERS = {
    "GR_MetroStairsFar_01": _far("Metro stairs", "street/furniture/station-stairs", PARIS, "subway entrance railing lamps sign"),
    "GR_SubwayStairsFar_01": _far("Subway stairs", "street/furniture/station-stairs", NEW_YORK, "metro entrance railing globe lamps"),
    "GR_CafeTerraceFar_01": _far("Café terrace", "street/furniture/cafe-terrace", PARIS, "cafe tables chairs parasol plants"),
    "GR_FoodCartFar_01": _far("Food cart with umbrella", "street/furniture/food-cart", NEW_YORK, "hot-dog pretzel vendor street food"),
    "GR_NewsBoxesFar_01": _far("Newspaper boxes", "street/furniture/news-box", AMERICA, "newspaper row coin"),
    "GR_MarketStallFar_01": _far("Market stall", "street/furniture/market-stall", LONDON, "fruit canvas striped market"),
    "GR_CrossingBeaconFar_01": _far("Crossing beacon", "street/lights/crossing-beacon", LONDON, "zebra crossing amber globe pole"),
    "GR_ShopFlagsFar_01": _far("Shop flags", "street/furniture/shop-flag", TOKYO, "banner blank shop row"),
    "GR_StoneLanternFar_01": _far("Stone lantern", "street/lights/stone-lantern", TOKYO, "temple shrine garden light"),
}
TOWERS = {
    "GB_IronTower_01": _tower("Iron lattice tower", "lattice-tower", PARIS, "wrought iron tall arches"),
    "GB_GothicClockTower_01": _tower("Gothic clock tower", "clock-tower", LONDON, "bell belfry stone spire"),
    "GB_RedLatticeTower_01": _tower("Red and white lattice tower", "lattice-tower", TOKYO, "broadcast antenna steel tall observation"),
}
ASSETS_ABROAD = {**STREETS, **CORNERS, **TOWERS}
BUILD_ABROAD = {
    "streets_abroad": {"script": "streets_abroad.py", "ids": list(STREETS)},
    "street_corners": {"script": "street_corners.py", "ids": list(CORNERS)},
    "landmark_towers": {"script": "landmark_towers.py", "ids": list(TOWERS)},
}


def _paint(base, parts, **presets):
    """`presets` gives the first part another swatch under each name."""
    first = next(iter(parts))
    return {"base": base, "parts": parts, "presets": {name: {"set": {first: swatch}} for name, swatch in presets.items()}, "chip": "changed"}


PAINTS_ABROAD = {
    "GV_ParisBusFar_01": _paint("Pale green", {LOWER: GREEN, "Upper body": WHITE}, Blue="truck_blue", Teal="trailer_teal"),
    "GV_DoubleDeckerFar_01": _paint("Red", {BODY: RED}, Green="tractor_green", Blue="truck_blue", Cream="enamel_cream"),
    "GV_BlackCabFar_01": _paint("Black", {BODY: BLACK}, Navy=NAVY, Maroon="barn_red", White=WHITE),
    "GV_TaxiTokyoFar_01": _paint("Navy", {BODY: NAVY}, Black=BLACK, Yellow=YELLOW, Green="tractor_green"),
    "GV_KeiVanFar_01": _paint("White", {BODY: WHITE}, Silver="office_grey", Blue="tile_blue", Black=BLACK),
    "GR_NewsKioskFar_01": _paint("Green", {"Walls and dome": IRON}, Brown="dark_brown", Gray="metal_dark"),
    "GR_PosterColumnFar_01": _paint("Green", {"Foot and dome": IRON}, Brown="dark_brown", Gray="metal_dark"),
    "GR_StreetLamp_ParisFar_01": _paint("Black", {CASTING: BLACK}, Green=IRON),
    "GR_PillarBoxFar_01": _paint("Red", {"Box and cap": RED}, Green="tractor_green", Blue="truck_blue", Gold="gold"),
    "RS_PhoneBoxRedFar_01": _paint("Red", {"Frame and dome": RED}, Green="tractor_green", Black="metal_dark"),
    "GR_VendingMachinesFar_01": _paint("Red and white", {"First cabinet": RED, "Second cabinet": WHITE}, Blue="truck_blue", Green="tractor_green"),
    "GR_UtilityPoleFar_01": _paint("Concrete", {"Pole": "concrete"}, Wood="bark"),
    "GR_MetroStairsFar_01": _paint("Green", {"Railing and stems": IRON}, Black=BLACK, Gray="metal_dark"),
    "GR_SubwayStairsFar_01": _paint("Green", {"Railing": IRON}, Black="metal_dark", Blue="truck_blue"),
    "GR_CafeTerraceFar_01": _paint("Red", {"Parasols": RED}, Cream="enamel_cream", Green="tractor_green", Blue="truck_blue"),
    "GR_FoodCartFar_01": _paint("Green and white", {"Umbrella A": "tractor_green", "Umbrella B": WHITE}, Red=RED, Blue="truck_blue"),
    "GR_NewsBoxesFar_01": _paint("Four colors", {"First box": "truck_blue", "Second box": RED}, White=WHITE, Orange="food_orange"),
    "GR_MarketStallFar_01": _paint("Green and white", {"Stripes": "roof_green"}, Red=RED, Blue="truck_blue"),
    "GR_CrossingBeaconFar_01": _paint("Black and white", {"Dark rings": BLACK}, Gray="metal_dark"),
    "GR_ShopFlagsFar_01": _paint("Red, white and blue", {"First flag": RED, "Third flag": "label_blue"}, Yellow=YELLOW, Green="tractor_green"),
    "GR_StoneLanternFar_01": _paint("Gray stone", {"Whole lantern": "rock"}, Mossy="fabric_green", Pale="concrete"),
    "GB_IronTower_01": _paint("Brown", {STEEL: BROWN}, Gray="metal_dark", Gold="gold"),
    "GB_GothicClockTower_01": _paint("Cream stone", {"Shaft": "stucco"}, Gray="office_grey", Brick="brick"),
    "GB_RedLatticeTower_01": _paint("Red and white", {"Lattice A": RED, "Lattice B and buildings": WHITE}, Orange="basket_orange", Blue="truck_blue"),
}
