"""Holidays around the world (art/scripts/holiday_world.py): candles, lamps, keepsakes and sweets.

Plain data like catalog.py, which merges BUILD_HOLIDAY_WORLD and ASSETS_HOLIDAY_WORLD at its end.
"""


def _row(name, type_, tags):
    return {"name": name, "type": type_, "tags": f"new holiday festive {tags}", "group": None}


ASSETS_HOLIDAY_WORLD = {
    "GD_Kinara_01": _row("Kinara", "decor/holiday/kinara", "kwanzaa winter candles candlestick flames wood"),
    "GD_Diya_01": _row("Diya, a clay oil lamp", "decor/holiday/lamp", "diwali diya india clay oil lamp flame light"),
    "GD_Fanous_01": _row("Ramadan lantern", "decor/holiday/lantern", "ramadan eid fanous lantern crescent brass glass light"),
    "GD_Dreidel_01": _row("Dreidel", "decor/holiday/dreidel", "hanukkah winter toy spinning-top wood letters"),
    "GD_SugarSkull_01": _row("Sugar skull", "decor/holiday/skull", "day-of-the-dead mexico autumn skull sugar painted flowers"),
    "GD_TangerineTree_01": _row("Tangerine tree in a pot", "decor/holiday/tree", "lunar new-year spring-festival tangerine kumquat citrus fruit plant pot red gold"),
    "GD_Sabzeh_01": _row("Sprouted wheat in a bowl", "decor/holiday/plant", "nowruz sabzeh haft-sin spring wheat sprouts grass bowl ribbon"),
    "FD_Mooncake_01": _row("Mooncake", "food/bakery/mooncake", "mid-autumn moon festival cake baked dessert china"),
    "FD_Gingerbread_01": _row("Gingerbread person", "food/bakery/cookie", "christmas winter cookie biscuit baked dessert ginger icing"),
    "FD_CandyCane_01": _row("Candy cane", "food/boxed/candy-cane", "christmas winter candy sweet peppermint stripes red white"),
}
BUILD_HOLIDAY_WORLD = {"holiday_world": {"script": "holiday_world.py", "ids": list(ASSETS_HOLIDAY_WORLD)}}
