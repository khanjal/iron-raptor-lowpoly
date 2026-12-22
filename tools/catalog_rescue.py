"""The US ambulances and fire engines (rescue_vehicles.py, rescue_pumper.py): how they are built and how the browser describes them.

Plain data like catalog.py, which merges BUILD_RESCUE and ASSETS_RESCUE at its end. Every one carries the tag "us": another
country's set would be models of its own.
"""


def _rescue(aid, name, service, tags):
    return {aid: {"name": name, "type": f"vehicles/road/{service}", "group": None, "tags": f"emergency us new modern {tags}"}}


ASSETS_RESCUE = {
    **_rescue("GV_Ambulance_TypeI_01", "Ambulance, Type I", "ambulance", "urban rural orange white medical truck box"),
    **_rescue("GV_Ambulance_TypeII_01", "Ambulance, Type II", "ambulance", "urban red white medical van"),
    **_rescue("GV_Ambulance_TypeIII_01", "Ambulance, Type III", "ambulance", "urban suburban blue white medical box"),
    **_rescue("GV_Fire_Pumper_01", "Fire engine, pumper", "fire", "urban red white fire engine truck firefighter"),
}

BUILD_RESCUE = {
    "rescue_vehicles": {"script": "rescue_vehicles.py", "ids": list(ASSETS_RESCUE)},
}

# Group 2: written, not built yet. catalog.py does not merge these two: once rescue_fire2.py has written their GLBs, fold them into
# ASSETS_RESCUE and BUILD_RESCUE above.
ASSETS_RESCUE_2 = {
    **_rescue("GV_Fire_Ladder_01", "Fire engine, ladder truck", "fire", "urban red white aerial truck firefighter"),
    **_rescue("GV_Fire_Tanker_01", "Fire engine, water tanker", "fire", "rural red tender truck firefighter"),
    **_rescue("GV_Fire_Brush_01", "Fire brush truck", "fire", "rural red wildland pickup firefighter"),
    **_rescue("GV_Fire_Chief_01", "Fire chief's SUV", "fire", "urban red white suv command"),
    "GV_Ambulance_Classic_01": {"name": "Ambulance, 1970s", "type": "vehicles/road/ambulance", "group": None,
                                "tags": "emergency us old seventies white red medical wagon"},
    "GV_Fire_Classic_01": {"name": "Fire engine, 1950s pumper", "type": "vehicles/road/fire", "group": None,
                           "tags": "emergency us old fifties red fire engine truck"},
}

BUILD_RESCUE_2 = {"rescue_fire2": {"script": "rescue_fire2.py", "ids": list(ASSETS_RESCUE_2)}}
