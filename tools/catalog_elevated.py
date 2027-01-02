"""The elevated railway over a city street and its train (art/scripts/elevated.py; docs/assets/briefs/elevated.md), and the
street cable car (art/scripts/cable_car.py; docs/assets/briefs/cable-car.md).

Plain data like catalog.py, which merges BUILD_ELEVATED, ASSETS_ELEVATED and PAINTS_ELEVATED at its end.
"""

STEELWORK = {"Green": "roof_green", "Gray": "office_grey", "Cream": "enamel_cream", "Dark": "metal_dark"}
WORDS = "new city chicago elevated railway el transit usa"
RAILWAY = "street/rail/elevated"


def _row(name, type_, tags, group=None):
    return {"name": name, "type": type_, "tags": f"{WORDS} {tags}", "group": group}


ASSETS_ELEVATED = {
    "GR_ElevatedTrack_01": _row("Elevated railway, straight", RAILWAY, "track viaduct steel modular"),
    "GR_ElevatedTrackFar_01": _row("Elevated railway, straight, distant", RAILWAY, "track viaduct steel modular lod background"),
    "GR_ElevatedCrossing_01": _row("Elevated railway over a crossing", RAILWAY, "track viaduct steel modular bridge girder span"),
    "GR_ElevatedCorner_01": _row("Elevated railway, corner", RAILWAY, "track viaduct steel modular curve turn"),
    "GR_ElevatedStation_01": _row("Elevated railway station", "street/rail/station", "platform canopy stairs stop"),
    "GV_ElevatedCar_01": _row("Elevated train car with cab", "vehicles/rail/train-car", "train subway metro stainless"),
    "GV_ElevatedCar_02": _row("Elevated train car, middle", "vehicles/rail/train-car", "train subway metro stainless"),
}
BUILD_ELEVATED = {"elevated": {"script": "elevated.py", "ids": list(ASSETS_ELEVATED)}}
PAINTS_ELEVATED = {aid: {"base": "Brown steel", "parts": {"Steel frame": "rust_dark"}, "presets": {name: {"set": {"Steel frame": swatch}} for name, swatch in STEELWORK.items()}}
                   for aid in ASSETS_ELEVATED if aid.startswith("GR_")}
PAINTS_ELEVATED.update({aid: {"base": "Stainless steel", "parts": {"Body": "metal_galv"}, "presets": {
    "Green": {"set": {"Body": "fabric_green"}}, "Cream": {"set": {"Body": "enamel_cream"}}, "Blue": {"set": {"Body": "label_blue"}}}}
                        for aid in ASSETS_ELEVATED if aid.startswith("GV_")})
CABLE_CAR = "GV_CableCar_01"
ASSETS_CABLE = {CABLE_CAR: {"name": "Cable car", "type": "vehicles/rail/cable-car", "tags": "new city san francisco hill street tram transit maroon usa", "group": None}}
BUILD_ELEVATED["cable_car"] = {"script": "cable_car.py", "ids": [CABLE_CAR]}
PAINTS_ELEVATED[CABLE_CAR] = {"base": "Red", "parts": {"Body": "barn_red", "Trim": "cream"}, "presets": {
    "Green": {"set": {"Body": "tractor_green"}}, "Blue": {"set": {"Body": "truck_blue"}}}}
