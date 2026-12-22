"""The agency vehicles (art/scripts/mib_vehicles.py): how they are built and how the browser describes them.

Plain data like catalog.py, which merges BUILD_EMERGENCY and ASSETS_EMERGENCY at its end.
"""

ASSETS_EMERGENCY = {
    "GV_Police_MIB_Sedan_01": {"name": "Black sedan, unmarked", "type": "vehicles/road/police", "group": None,
                               "tags": "modern urban black new government agents mib emergency hidden lights sedan"},
}

BUILD_EMERGENCY = {"mib_vehicles": {"script": "mib_vehicles.py", "ids": list(ASSETS_EMERGENCY)}}
