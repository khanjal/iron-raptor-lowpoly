"""What people hold and read in a chair (art/scripts/reading_things.py; docs/assets/briefs/reading-things.md), as the browser describes it.

Plain data like catalog_eras.py; catalog.py merges BUILD_READING, ASSETS_READING and PAINTS_READING at its end.
"""

PAPER, SCREEN = "decor/paper/", "decor/electronics/tablet"

# (id, name, type, tags)
_ROWS = (
    ("GD_Newspaper_Open_01", "Newspaper, open", PAPER + "newspaper", "indoor home office newspaper paper news reading open pages headline retro 1950s handheld"),
    ("GD_Magazine_Open_01", "Magazine, open", PAPER + "magazine", "indoor home office magazine paper reading open pages cover retro 1950s midcentury handheld"),
    ("GD_Tablet_01", "Tablet", SCREEN, "indoor home office tablet computer screen touchscreen apps handheld modern"),
    ("GD_Tablet_Holo_01", "See-through tablet", SCREEN, "indoor office future tablet computer screen hologram transparent cyberpunk neon glow sci-fi handheld"),
)

BUILD_READING = {"reading_things": {"script": "reading_things.py", "ids": [row[0] for row in _ROWS]}}
ASSETS_READING = {aid: {"name": name, "type": kind, "tags": f"{tags} new", "group": None} for aid, name, kind, tags in _ROWS}
PAINTS_READING = {
    "GD_Newspaper_Open_01": {"base": "White", "parts": {"Paper": "paper"},
                             "presets": {"Yellowed": {"set": {"Paper": "wallpaper"}}, "Pink": {"set": {"Paper": "skin_pale"}}}},
    "GD_Magazine_Open_01": {"base": "White", "parts": {"Pages": "paper"}, "presets": {"Yellowed": {"set": {"Pages": "wallpaper"}}}},
    "GD_Tablet_01": {"base": "Graphite", "parts": {"Body": "metal_dark"},
                     "presets": {"Silver": {"set": {"Body": "paint_white"}}, "Blue": {"set": {"Body": "siding_blue"}}, "Pink": {"set": {"Body": "fabric_pink"}}}},
}
