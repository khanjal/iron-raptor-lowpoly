"""Two vehicles to hide in a city (art/scripts/eggs.py; docs/assets/briefs/eggs.md).

Plain data like catalog.py, which merges BUILD_EGGS, ASSETS_EGGS and PAINTS_EGGS at its end.
"""

ASSETS_EGGS = {
    "GV_TimeCoupe_01": {"name": "Flying coupe with a clock ring", "type": "vehicles/air/flying-car", "group": "",
                        "tags": "future futuristic sci-fi car flying hover time travel clock ring bare metal easter egg secret new"},
    "GV_OddAmbulance_01": {"name": "Old ambulance with odd instruments", "type": "vehicles/road/ambulance", "group": "",
                           "tags": "1950s retro classic car converted ambulance roof rack gear horn telescope ladder city easter egg secret new"},
}
BUILD_EGGS = {"eggs": {"script": "eggs.py", "ids": list(ASSETS_EGGS)}}
PAINTS_EGGS = {
    "GV_TimeCoupe_01": {"base": "Copper", "parts": {"Windings": "copper"}, "chip": "changed", "presets": {
        "Brass": {"set": {"Windings": "gold"}}, "Blue": {"set": {"Windings": "label_blue"}}}},
    "GV_OddAmbulance_01": {"base": "Green", "parts": {"Band": "roof_green"}, "chip": "changed", "presets": {
        "Blue": {"set": {"Band": "label_blue"}}, "Navy": {"set": {"Band": "navy"}}}},
}
