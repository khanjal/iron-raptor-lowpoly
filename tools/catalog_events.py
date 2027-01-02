"""Far pieces for a parade, a film crew, a festival, a race and fireworks (art/scripts/street_events.py; docs/assets/briefs/street-events.md).

Plain data like catalog.py, which merges BUILD_EVENTS, ASSETS_EVENTS and PAINTS_EVENTS at its end.
"""

RED, BLUE, GREEN, WHITE, BLACK, YELLOW = "label_red", "truck_blue", "tractor_green", "enamel_white", "black", "paint_yellow"
PARADE, FILM, FESTIVAL = "parade procession holiday", "film movie crew set shoot", "festival street party"

BAGS = {"Sandbags": "fabric_mustard"}
SET = "street/events/film-set"

# id: (name, type, tags, name of its own color, {part: swatch}, {preset: swatch of the first part})
ROWS = {
    "GV_ParadeFloatFar_01": ("Parade float with flowers", "vehicles/road/parade-float", f"{PARADE} sun garland", "Pink", {"Skirt and a step": "pink"}, {"Blue": BLUE, "Green": GREEN, "White": WHITE}),
    "GR_ParadeWhaleFar_01": ("Giant whale balloon", "street/events/parade-balloon", f"{PARADE} helium inflatable animal", "Blue", {"Back and fins": BLUE}, {"Gray": "office_grey", "Pink": "pink", "Green": GREEN}),
    "GV_FilmTruckFar_01": ("Film crew truck, open", "vehicles/road/box-truck", f"{FILM} tail-lift cases equipment", "White", {"Cab and box": "paint_white"}, {"Gray": "office_grey", "Black": BLACK, "Blue": BLUE}),
    "GR_FilmLightFar_01": ("Film lamp on a stand", SET, f"{FILM} light spotlight", "Tan", BAGS, {"Blue": BLUE, "Red": RED}),
    "GR_FilmScreenFar_01": ("Film sun screen", SET, f"{FILM} diffusion cloth frame", "Tan", BAGS, {"Blue": BLUE, "Red": RED}),
    "GR_CameraCraneFar_01": ("Camera crane on a track", SET, f"{FILM} jib dolly rails", "Dark", {"Cart and pivot": "metal_dark"}, {"Yellow": YELLOW, "Blue": BLUE}),
    "GR_CrewTentFar_01": ("Crew tent with screens", SET, f"{FILM} canopy monitors chairs", "Blue", {"Canopy": BLUE}, {"White": WHITE, "Red": RED, "Black": BLACK}),
    "GR_StreetStageFar_01": ("Small festival stage", "street/events/stage", f"{FESTIVAL} concert music band drums speakers", "White", {"Roof": "paint_white"}, {"Blue": BLUE, "Red": RED, "Black": BLACK}),
    "GR_FestivalLightsFar_01": ("Lights and flags over a street", "street/events/street-lights", f"{FESTIVAL} bulbs bunting pennants string", "Four colors", {"First flags": "cloth_red"}, {"White": WHITE, "Orange": "food_orange"}),
    "GR_RaceArchFar_01": ("Inflatable race arch", "street/events/race-arch", "marathon run finish start inflatable", "Blue", {"Tube": BLUE}, {"Red": RED, "Yellow": YELLOW, "Green": GREEN}),
    "GV_FireworksBargeFar_01": ("Fireworks barge", "vehicles/water/barge", "fireworks show celebration river boat mortar", "Blue", {"Hull": BLUE}, {"Black": BLACK, "Green": GREEN, "Red": "barn_red"}),
}
ASSETS_EVENTS = {aid: {"name": f"{name}, distant", "type": kind, "tags": f"new distant lod background city event {tags}", "group": None}
                 for aid, (name, kind, tags, *_) in ROWS.items()}
PAINTS_EVENTS = {aid: {"base": own, "parts": parts, "presets": {k: {"set": {next(iter(parts)): v}} for k, v in others.items()}, "chip": "changed"}
                 for aid, (_, _, _, own, parts, others) in ROWS.items()}
BUILD_EVENTS = {"street_events": {"script": "street_events.py", "ids": list(ROWS)}}
