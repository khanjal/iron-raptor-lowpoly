"""The gym and the game room of an office (art/scripts/commons_room.py; docs/assets/briefs/commons-room.md), as the browser describes it.

Plain data like catalog_standing.py; catalog.py merges BUILD_COMMONS, ASSETS_COMMONS and PAINTS_COMMONS at its end.
"""

_GYM = "indoor office gym fitness exercise"
_GAME = "indoor office game-room break-room game table"

# (id, name, type, tags)
_ROWS = (
    ("GS_DeskBike_01", "Desk bike", "sports/equipment/exercise-bike", f"{_GYM} bike bicycle cycling stationary desk pedals cardio"),
    ("GS_DeskTreadmill_01", "Desk treadmill", "sports/equipment/treadmill", f"{_GYM} treadmill walking running desk belt cardio"),
    ("GS_DumbbellRack_01", "Rack of dumbbells", "sports/equipment/dumbbell-rack", f"{_GYM} dumbbell weights rack shelf"),
    ("GS_WeightBench_01", "Bench with a barbell", "sports/equipment/weight-bench", f"{_GYM} bench barbell weights plates press"),
    ("GS_Kettlebells_01", "Three kettlebells", "sports/equipment/kettlebell", f"{_GYM} kettlebell weights"),
    ("GH_PingPong_01", "Table tennis table", "appliances/service/table-tennis", f"{_GAME} ping-pong table-tennis net bat paddle ball"),
    ("GH_PoolTable_01", "Pool table", "appliances/service/pool-table", f"{_GAME} pool billiards balls cue cloth pockets"),
    ("GH_CueRack_01", "Rack of cues", "appliances/service/cue-rack", f"{_GAME} pool billiards cue rack wall triangle"),
    ("GH_ChessTable_01", "Chess table", "appliances/service/chess-table", f"{_GAME} chess board men king queen knight"),
    ("GH_PhotoBooth_01", "Photo booth", "appliances/service/photo-booth", "indoor office lobby photo booth pictures camera curtain bench portrait"),
)

BUILD_COMMONS = {"commons_room": {"script": "commons_room.py", "ids": [row[0] for row in _ROWS]}}
ASSETS_COMMONS = {aid: {"name": name, "type": kind, "tags": f"{tags} new", "group": None} for aid, name, kind, tags in _ROWS}
_RED = {"Red": {"set": {"Color": "cloth_red"}}, "Green": {"set": {"Color": "tractor_green"}}}


def _machine(**more):
    return {"base": "Blue", "parts": {"Color": "truck_blue", "Frame": "metal_dark", **more}, "presets": _RED}


_WALLS = "Walls and bench"                       # of the photo booth
PAINTS_COMMONS = {
    "GS_DeskBike_01": _machine(Board="laminate"),
    "GS_DeskTreadmill_01": _machine(Board="laminate"),
    "GS_DumbbellRack_01": _machine(),
    "GS_WeightBench_01": _machine(),
    "GS_Kettlebells_01": {"base": "Black", "parts": {"Bodies": "black", "Handles": "metal_galv"}, "presets": {"Gray": {"set": {"Bodies": "metal_dark"}}}},
    "GH_PoolTable_01": {"base": "Green cloth", "parts": {"Cloth": "tractor_green", "Rails and legs": "wood_dark"},
                        "presets": {"Teal cloth": {"set": {"Cloth": "trailer_teal"}}, "Gray cloth": {"set": {"Cloth": "metal_dark"}}}},
    "GH_CueRack_01": {"base": "Dark wood", "parts": {"Board": "wood_dark"}, "presets": {"Light wood": {"set": {"Board": "wood_light"}}}},
    "GH_ChessTable_01": {"base": "Dark wood", "parts": {"Table and dark squares": "wood_dark", "Light squares": "wood_light", "Men at the front": "horn_cream", "Men at the back": "black"},
                         "presets": {"Red men": {"set": {"Men at the back": "barn_red"}}}},
    "GH_PhotoBooth_01": {"base": "Teal", "parts": {_WALLS: "trailer_teal", "Cloth and sign": "cloth_red"},
                         "presets": {"Yellow": {"set": {_WALLS: "paint_yellow"}}, "Gray": {"set": {_WALLS: "metal_galv"}}}},
    "GH_PingPong_01": {"base": "Blue", "parts": {"Top": "truck_blue", "Frame": "metal_dark"}, "presets": {"Green": {"set": {"Top": "pine"}}}},
}
