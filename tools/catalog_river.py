"""Far pieces for rivers and harbors (art/scripts/river_things.py, harbor_things.py; docs/assets/briefs/river-things.md, harbor-things.md).

Plain data like catalog.py, which merges BUILD_RIVER, ASSETS_RIVER and PAINTS_RIVER at its end.
"""

RED, BLUE, GREEN, WHITE, GREY, NAVY, TEAL = "cloth_red", "truck_blue", "tractor_green", "enamel_white", "office_grey", "navy", "trailer_teal"
BOAT, TOUR, ON_BLUE, ON_RED, ON_GREEN, NIGHT = "vehicles/water", "vehicles/water/tour-boat", "Blue", "Red", "Green", "Dark blue"

# id: (name, type, tags, name of its own color, {part: swatch}, {preset: swatch of the first part, or {part: swatch}})
RIVER = {
    "GV_GlassBoatFar_01": ("Long glass tour boat", TOUR, "river paris sightseeing glass roof", NIGHT, {"Seats and keel": NAVY}, {ON_RED: RED, ON_GREEN: "pine"}),
    "GV_SightseeingBoatFar_01": ("Sightseeing boat with an open deck", TOUR, "river london sightseeing open deck benches", NIGHT, {"Hull": NAVY}, {ON_RED: "barn_red", ON_GREEN: "pine"}),
    "GV_FastFerryFar_01": ("Fast river ferry", f"{BOAT}/ferry", "river london catamaran commuter", ON_BLUE, {"Stripe and seats": BLUE}, {ON_RED: RED, "Teal": TEAL}),
    "GV_GlassRiverBusFar_01": ("Flat glass river bus", TOUR, "river tokyo water bus glass roof", ON_BLUE, {"Stripe": BLUE}, {ON_RED: RED, "Teal": TEAL}),
    "GV_LanternBoatFar_01": ("Dinner boat with lanterns", f"{BOAT}/dinner-boat", "river tokyo lanterns wooden", "Red lanterns", {"Lanterns": "label_red"}, {"White lanterns": "paper"}),
    "GV_LanternBoatsFar_01": ("Four dinner boats at a float", f"{BOAT}/dinner-boat", "river tokyo lanterns wooden moored row", "Red lanterns", {"Lanterns": "label_red"}, {"White lanterns": "paper"}),
    "GR_FerryPierFar_01": ("Pier for fast ferries, quay 7 m", "street/river/pier", "river london bank pontoon waiting rooms bridge", "Blue sign", {"Sign": BLUE}, {"Red sign": RED, "Green sign": GREEN}),
    "GR_RiverStairsFar_01": ("Stairs down a river wall", "street/river/stairs", "river london bank stone tide", "Gray stone", {"Upper steps": "rock"}, {"Pale stone": "stucco", "Brown stone": "fabric_brown"}),
    "GR_MarinaFar_01": ("Marina float with six boats", "street/river/marina", "river harbor moored motorboats pontoon", "Brown float", {"Float": "crust"}, {"Gray float": "wood_grey"}),
}
PLAIN, LIGHT, WARM, FLOAT = "Plain stones", "Light stones", "Warm stones", "Float and tower"
HARBOR = {
    "GV_ContainerShipFar_01": ("Container ship", f"{BOAT}/container-ship", "harbor port freight cargo containers", NIGHT, {"Hull and funnel": NAVY}, {ON_GREEN: "pine", "Black": "black"}),
    "GV_CruiseShipFar_01": ("Cruise ship", f"{BOAT}/cruise-ship", "harbor port holiday passengers balconies", "Blue funnel", {"Funnel": BLUE}, {"Red funnel": RED, "Yellow funnel": "paint_yellow"}),
    "GV_FishingBoatFar_01": ("Fishing boat with a net drum", f"{BOAT}/fishing-boat", "harbor trawler fish net", ON_BLUE, {"Hull": BLUE}, {ON_RED: RED, ON_GREEN: GREEN}),
    "GB_ContainerCraneFar_01": ("Container crane", "building/harbor/crane", "port freight gantry quay ship", ON_BLUE, {"Legs and beams": BLUE}, {ON_RED: RED, "White": WHITE}),
    "GR_ContainerYardFar_01": ("Stacked containers", "street/harbor/containers", "port freight yard stack quay", "Mixed", {"Rusty ones": "rust"}, {"Red ones": RED, "Blue ones": BLUE}),
    "GB_FishHallFar_01": ("Fish hall", "building/harbor/hall", "port quay fish market gates", "Blue gates", {"Gates": BLUE}, {"Green gates": GREEN, "Red gates": RED}),
    "GB_LighthouseFar_01": ("Lighthouse", "building/harbor/lighthouse", "coast sea tower lamp", "Red bands", {"Bands and roof": RED}, {"Dark blue bands": NAVY, "Black bands": "black"}),
    "GB_HarborLightFar_01": ("Light of a harbor", "building/harbor/light", "port breakwater tower lamp", ON_RED, {"Tower": RED}, {ON_GREEN: GREEN, "White": WHITE}),
    "GR_BreakwaterFar_01": ("Breakwater, 30 m", "street/harbor/breakwater", "port sea wall stones mole", "Gray stones", {PLAIN: "rock", LIGHT: "siding_grey", WARM: "wood_grey"},
                              {"Brown stones": {PLAIN: "fabric_brown", LIGHT: "tan_uniform", WARM: "bark"}, "Pale stones": {PLAIN: "stucco", LIGHT: "linen", WARM: "cream"}}),
    "GR_BuoyFar_01": ("Buoy", "street/harbor/buoy", "port sea mark lamp", ON_RED, {FLOAT: RED, "Lamp": "glow_red"},
                       {ON_GREEN: {FLOAT: GREEN, "Lamp": "glow_green"}, "Yellow": {FLOAT: "paint_yellow", "Lamp": "glow_warm"}}),
}
ROWS = {**RIVER, **HARBOR}
ASSETS_RIVER = {aid: {"name": f"{name}, distant", "type": kind, "tags": f"new distant lod background {tags}", "group": None} for aid, (name, kind, tags, *_) in ROWS.items()}
PAINTS_RIVER = {aid: {"base": own, "parts": parts, "presets": {k: {"set": v if isinstance(v, dict) else {next(iter(parts)): v}} for k, v in others.items()}, "chip": "changed"}
                for aid, (_, _, _, own, parts, others) in ROWS.items()}
BUILD_RIVER = {
    "river_things": {"script": "river_things.py", "ids": list(RIVER)},
    "harbor_things": {"script": "harbor_things.py", "ids": list(HARBOR)},
}
