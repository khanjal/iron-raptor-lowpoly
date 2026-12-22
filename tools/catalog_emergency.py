"""The agency vehicles and the work lamp (mib_vehicles.py, agency_cars.py, work_lamp.py): how they are built and how the browser describes them.

Plain data like catalog.py, which merges BUILD_EMERGENCY and ASSETS_EMERGENCY at its end.
"""

def _car(aid, name, tags):
    """One agency car of the police type."""
    return {aid: {"name": name, "type": "vehicles/road/police", "group": None, "tags": f"emergency {tags}"}}


ASSETS_EMERGENCY = {
    **_car("GV_Police_MIB_Sedan_01", "Black sedan, unmarked", "modern urban black new government agents mib hidden lights sedan"),
    **_car("GV_Police_MIB_SUV_01", "Black SUV, unmarked", "modern urban black new government agents mib hidden lights suv"),
    **_car("GV_Police_FBI_SUV_01", "Federal SUV, unmarked", "modern urban blue new government agents fbi hidden lights suv"),
    **_car("GV_Police_Deputy_01", "Deputy's SUV", "rural law enforcement black white new sheriff lightbar suv"),
    **_car("GV_Police_StatePolice_01", "State police cruiser", "rural law enforcement blue white new highway lightbar sedan"),
    "GL_WorkLamp_01": {"name": "Work lamp on a stand", "type": "fixtures/outdoor/work-lamp", "group": None,
                       "tags": "work lamp light stand garage farm new outdoor"},
}


def _build(script, *ids):
    return {"script": script, "ids": list(ids)}


BUILD_EMERGENCY = {
    "mib_vehicles": _build("mib_vehicles.py", "GV_Police_MIB_Sedan_01"),
    "agency_cars": _build("agency_cars.py", "GV_Police_MIB_SUV_01", "GV_Police_FBI_SUV_01", "GV_Police_Deputy_01",
                          "GV_Police_StatePolice_01"),
    "work_lamp": _build("work_lamp.py", "GL_WorkLamp_01"),
}
