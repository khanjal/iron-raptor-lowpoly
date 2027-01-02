"""Far pieces for the flat roofs of a city and for a building site (art/scripts/roof_small.py, roof_things.py,
building_site.py; docs/assets/briefs/roofs.md, building-site.md).

Plain data like catalog.py, which merges BUILD_ROOFS, ASSETS_ROOFS and PAINTS_ROOFS at its end.
"""

RED, BLUE, GREEN, WHITE, GREY, DARK, WOOD = "cloth_red", "truck_blue", "tractor_green", "enamel_white", "office_grey", "office_dark", "crust"
ROOF, MACHINE, PLACE, ON_GREY, ON_GREEN = "building/roof", "building/roof/machine", "building/roof/place", "Gray", "Green"
BROWN_WOOD, DARK_GREY, UPPER = "Brown wood", "Dark gray", "Upper office"
TIMBER = {"Pale wood": "tan", "Dark wood": "dark_brown"}

# id: (name, type, tags, name of its own color, {part: swatch}, {preset: swatch of the first part, or {part: swatch}})
SMALL = {
    "GB_RoofUnitsFar_01": ("Two air conditioners", f"{ROOF}/air-conditioning", "roof air conditioner fan duct", ON_GREY, {"Cases": GREY}, {"White": WHITE, "Beige": "tan"}),
    "GB_RoofHutFar_01": ("Stair hut", f"{ROOF}/hut", "roof stairs door hut", "Plaster", {"Walls": "stucco"}, {"Brick": "brick", ON_GREY: GREY, "White": WHITE}),
    "GB_RoofTankFar_01": ("Wooden water tank", f"{ROOF}/water-tower", "roof water tank wood legs", "Gray wood", {"Tank": "wood_grey"}, {BROWN_WOOD: WOOD, "Dark wood": "dark_brown"}),
    "GB_RoofVentsFar_01": ("Vents and pipes", MACHINE, "roof vent pipe hood hatch", "Steel", {"Hooded vents": "metal_galv"}, {"Rusty": "rust", "White": WHITE}),
    "GB_RoofSkylightsFar_01": ("Three skylights", f"{ROOF}/skylight", "roof skylight glass pyramid", "White", {"Frames": WHITE}, {DARK_GREY: DARK, ON_GREEN: "pine"}),
    "GB_RoofSolarFar_01": ("Solar panels", MACHINE, "roof solar panel power", "Dark blue", {"Panels": "navy"}, {"Black": "black"}),
    "GB_RoofChimneysFar_01": ("Chimney with four pots", f"{ROOF}/chimney", "roof chimney brick clay pots london paris", "Brick", {"Stack": "brick"}, {"Plaster": "stucco", ON_GREY: GREY}),
    "GB_RoofAerialsFar_01": ("Telephone antennas", f"{ROOF}/mast", "roof antenna mast telephone lamp", "White", {"Antennas": WHITE}, {ON_GREY: GREY, "Beige": "tan"}),
}
LARGE = {
    "GB_RoofGardenFar_01": ("Roof garden", PLACE, "roof garden terrace pergola plants table", BROWN_WOOD, {"Floor": WOOD}, TIMBER),
    "GB_RoofPoolFar_01": ("Roof pool", PLACE, "roof pool hotel sunshade bar terrace", BROWN_WOOD, {"Deck": WOOD}, TIMBER),
    "GB_RoofLaundryFar_01": ("Laundry on a roof", PLACE, "roof laundry washing line sheets", ON_GREY, {"Frames": GREY}, {ON_GREEN: GREEN, "Rusty": "rust"}),
    "GB_PigeonLoftFar_01": ("Pigeon loft", PLACE, "roof pigeon loft coop birds", "Blue", {"Walls": BLUE}, {ON_GREEN: GREEN, "Red": RED, "White": WHITE}),
    "GB_RoofBillboardFar_01": ("Billboard on a roof", f"{ROOF}/billboard", "roof billboard sign blank advertising lamps", "Black", {"Board": "black"}, {"White": "label_white", "Blue": BLUE, "Red": RED}),
    "GB_RoofGreenhouseFar_01": ("Roof greenhouse", PLACE, "roof greenhouse glass farm vegetables", "White", {"Frame": WHITE}, {DARK_GREY: DARK, ON_GREEN: "pine"}),
    "GB_RoofHelipadFar_01": ("Helicopter deck", f"{ROOF}/helipad", "roof helicopter landing pad hospital tower", DARK_GREY, {"Deck": DARK}, {ON_GREEN: GREEN, "Blue": BLUE}),
    "GB_CoolingTowersFar_01": ("Two cooling towers", MACHINE, "roof cooling tower fan pipes ladder", ON_GREY, {"Cases": GREY}, {"White": WHITE, "Beige": "tan"}),
    "GB_RoofDishesFar_01": ("Four satellite dishes", MACHINE, "roof satellite dish antenna television", "White", {"Dishes": WHITE}, {ON_GREY: GREY, DARK_GREY: DARK}),
}
SITE, YELLOW, ORANGE = "construction building site works", "paint_yellow", "food_orange"
WORKS = {
    "GB_SiteFrameFar_01": ("Building going up", "building/site/frame", f"{SITE} concrete floors columns hoist", "Concrete", {"Floors and columns": "concrete"}, {"Light concrete": "stucco", ON_GREY: GREY}),
    "GB_ScaffoldFar_01": ("Scaffolding with netting", "building/site/scaffold", f"{SITE} scaffold planks ladders net", "Green net", {"Netting": GREEN}, {"Blue net": BLUE, "White net": WHITE, "Orange net": ORANGE}),
    "GR_SiteFenceFar_01": ("Site fence with a gate", "street/site/fence", f"{SITE} hoarding board fence gate", "Blue", {"Boards": BLUE}, {ON_GREEN: GREEN, "White": "label_white", "Orange": ORANGE}),
    "GR_SiteOfficesFar_01": ("Two site offices", "street/site/office", f"{SITE} cabin container office stairs", "White and blue", {"Lower office": WHITE, UPPER: BLUE},
                             {"White and green": {UPPER: GREEN}, "Gray and orange": {"Lower office": GREY, UPPER: ORANGE}}),
    "GV_ExcavatorFar_01": ("Excavator", "vehicles/road/construction", f"{SITE} digger tracks bucket", "Yellow", {"Body and arm": YELLOW}, {"Orange": ORANGE, "Blue": BLUE}),
    "GV_DumpTruckFar_01": ("Dump truck", "vehicles/road/truck", f"{SITE} tipper lorry earth", "White cab", {"Cab": WHITE, "Bed": ORANGE}, {"Red cab": {"Cab": RED, "Bed": GREY}, "Yellow cab": {"Cab": YELLOW, "Bed": DARK}}),
    "GR_MaterialsFar_01": ("Building materials", "street/site/materials", f"{SITE} bricks cement pipes boards sand", "Brick", {"Bricks": "brick"}, {"Light bricks": "tan", "Gray bricks": "fabric_grey"}),
    "GR_SkipFar_01": ("Skip with rubble", "street/site/skip", f"{SITE} skip dumpster rubble", "Yellow", {"Skip": YELLOW}, {ON_GREEN: GREEN, "Blue": BLUE, "Red": RED}),
    "GR_SiteToiletsFar_01": ("Two toilet cabins", "street/site/toilet", f"{SITE} portable toilet festival", "Blue", {"Walls": BLUE}, {ON_GREEN: GREEN, "Red": RED}),
    "GR_RoadDigFar_01": ("Dug-up street", "street/site/road-works", f"{SITE} road pit pipe barrier compressor", "Blue pipe", {"Pipe": BLUE}, {"Yellow pipe": YELLOW, "Green pipe": GREEN}),
}
ROWS = {**SMALL, **LARGE, **WORKS}
ASSETS_ROOFS = {aid: {"name": f"{name}, distant", "type": kind, "tags": f"new distant lod background city {tags}", "group": None} for aid, (name, kind, tags, *_) in ROWS.items()}
PAINTS_ROOFS = {aid: {"base": own, "parts": parts, "presets": {k: {"set": v if isinstance(v, dict) else {next(iter(parts)): v}} for k, v in others.items()}, "chip": "changed"}
                for aid, (_, _, _, own, parts, others) in ROWS.items()}
BUILD_ROOFS = {
    "roof_small": {"script": "roof_small.py", "ids": list(SMALL)},
    "roof_things": {"script": "roof_things.py", "ids": list(LARGE)},
    "building_site": {"script": "building_site.py", "ids": list(WORKS)},
}
