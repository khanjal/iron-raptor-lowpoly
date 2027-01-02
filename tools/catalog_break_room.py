"""The break room (art/scripts/break_room.py): a foosball table, treats, and a box and a tray to put them on.

Plain data like catalog.py, which merges BUILD_BREAK_ROOM and ASSETS_BREAK_ROOM at its end.
"""

CUPCAKE_TYPE, CUPCAKES = "food/bakery/cupcake", "cupcake"                # its type, and the group of its variants


def _row(name, type_, tags, group=None):
    return {"name": name, "type": type_, "tags": f"new office break-room {tags}", "group": group}


ASSETS_BREAK_ROOM = {
    "GH_Foosball_01": _row("Foosball table", "appliances/service/foosball", "foosball table football game arcade soccer indoor"),
    "FD_Cupcake_01": _row("Cupcake with a cherry", CUPCAKE_TYPE, "cupcake baked dessert pink icing party", CUPCAKES),
    "FD_Cupcake_02": _row("Chocolate cupcake", CUPCAKE_TYPE, "cupcake baked dessert chocolate sprinkles party", CUPCAKES),
    "FD_Cupcake_03": _row("Vanilla cupcake", CUPCAKE_TYPE, "cupcake baked dessert vanilla sprinkles party", CUPCAKES),
    "FD_Cookie_01": _row("Chocolate chip cookie", "food/bakery/cookie", "cookie biscuit baked dessert chocolate"),
    "FD_Muffin_01": _row("Blueberry muffin", "food/bakery/muffin", "muffin baked breakfast blueberry"),
    "FD_Bagel_01": _row("Bagel", "food/bakery/bagel", "bagel baked breakfast seeds bread"),
    "FD_BakeryBox_01": _row("Bakery box, open", "food/bakery/box", "box bakery pink card donuts empty"),
    "GH_ServingTray_01": _row("Serving tray", "decor/kitchenware/tray", "tray serving plate white party"),
}
BUILD_BREAK_ROOM = {"break_room": {"script": "break_room.py", "ids": list(ASSETS_BREAK_ROOM)}}
