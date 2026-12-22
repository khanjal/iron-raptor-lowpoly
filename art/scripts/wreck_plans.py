"""The damage of each building, one plan per building (read by wrecks.py and the building helpers).

windows: (side, offset, floor height) -> "broken" or "boarded". doors: (side, offset) -> "hanging" or "gone". holes: (side, floor height) ->
extra wall openings. roof: slope side (-1 or 1) -> (u0, u1, t0, t1) along the ridge and up the slope.
"""

import wrecks
from bldg_parts import Plan
from shapes import CONCRETE, RUST, WOOD_GREY


FRONT, LEFT = "front", "left"
WALL, ROOF = "@wall", "@roof"


def farmhouse_extras(p):
    house = Plan(24.0, 18.0, 0.0)
    wrecks.heap(p, house, FRONT, 15.5, 2.2, 1.1, 1.8, WALL, 3)
    wrecks.heap(p, house, LEFT, 14.5, 1.8, 1.3, 1.6, "brick", 5)


def barn_extras(p):
    barn = Plan(26.0, 30.0, 0.0)
    wrecks.heap(p, barn, LEFT, 23.3, 2.0, 0.9, 1.9, WALL, 8)
    wrecks.heap(p, barn, FRONT, 1.5, 1.2, 1.0, 2.0, WOOD_GREY, 9)


def workshop_extras(p):
    shop = Plan(12.0, 10.0, 0.0)
    wrecks.rust_on_wall(p, shop, FRONT, ((0.3, 1.6, 0.15, 1.1), (4.3, 0.9, 1.6, 1.5), (11.2, 0.6, 0.15, 2.0)), 0.25)
    wrecks.rust_on_wall(p, shop, LEFT, ((1.0, 2.4, 0.15, 0.9), (6.5, 1.3, 1.4, 1.7)), 0.25)
    at_u = 8.4
    wrecks.heap(p, shop, FRONT, at_u + 1.6, 1.0, 0.6, 1.1, ROOF, 11)
    wrecks.rod(p, WALL, (at_u - 3.6, -6.7, 0.1), (at_u - 3.0, -5.14, 2.2), 1.5, 0.06)


def shed_extras(p):
    shed = Plan(3.2, 4.0, 0.0)
    wrecks.heap(p, shed, LEFT, 3.2, 0.7, 0.55, 0.8, WALL, 13)
    wrecks.heap(p, shed, FRONT, 0.35, 0.5, 0.4, 0.7, ROOF, 14)


def trailer_extras(p):
    home = Plan(14.0, 3.6, 0.5)
    wrecks.heap(p, home, FRONT, 10.3, 1.4, 0.8, 1.3, ROOF, 17)


def garage_extras(p):
    garage = Plan(6.4, 6.0, 0.0)
    wrecks.heap(p, garage, LEFT, 4.6, 1.2, 0.8, 1.2, WALL, 19)
    wrecks.rod(p, WOOD_GREY, (3.0, -4.3, 0.08), (3.05, -3.1, 1.2), 0.16, 0.06)


def town_house_extras(p):
    house = Plan(10.0, 8.0, 0.0)
    wrecks.heap(p, house, FRONT, 8.9, 1.0, 0.7, 1.1, "brick", 23)
    wrecks.heap(p, house, LEFT, 4.5, 1.1, 0.8, 1.2, "brick", 24)


def diner_extras(p):
    diner = Plan(18.0, 8.0, 0.0)
    wrecks.heap(p, diner, FRONT, 16.4, 1.5, 0.8, 1.5, CONCRETE, 29)
    wrecks.rust_on_wall(p, diner, LEFT, ((0.8, 1.2, 0.2, 1.0), (5.5, 0.8, 2.0, 1.2)), 0.25)
    wrecks.rod(p, RUST, (-9.14, -4.14, 3.3), (-9.6, -4.9, 0.05), 0.14, 0.14)


PLANS = {
    "farmhouse": {
        "roof": {-1: (-8.5, -1.5, 0.12, 0.72)}, "porch": (1.3, -6.0), "chimney_down": 1.6,
        "windows": {(FRONT, 6.0, 0.0): "boarded", (FRONT, 13.0, 0.0): "broken", (FRONT, 20.5, 0.0): "boarded",
                    (FRONT, 8.5, 2.7): "broken", (FRONT, 17.5, 2.7): "boarded", (FRONT, 21.0, 2.7): "broken",
                    (LEFT, 9.0, 0.0): "boarded", (LEFT, 5.0, 2.7): "broken"},
        "doors": {(FRONT, 2.5): "hanging"}, "extras": farmhouse_extras},
    "barn": {
        "gambrel": {0: (-10.5, -3.5, 0.0, 0.9), 1: (1.5, 9.0, 0.3, 0.8)}, "cupola_lost": -7.5, "barn_door": True, "barn_gaps": (LEFT,),
        "windows": {(LEFT, 9.0, 0.0): "boarded"}, "extras": barn_extras},
    "workshop": {
        "roof": {-1: (0.8, 4.6, 0.1, 0.75)}, "rust_roof": {-1: ((-5.8, -3.6, 0.04, 0.45), (-2.0, -0.8, 0.55, 0.96), (4.9, 6.2, 0.3, 0.9))},
        "doors": {(FRONT, 2.5): "hanging"}, "hood": 0.9, "windows": {("back", 8.0, 0.0): "broken", (FRONT, 6.6, 0.0): "boarded"},
        "holes": {(FRONT, 0.0): [(9.7, 1.3, 0.12, 2.3)]}, "extras": workshop_extras},
    "shed": {
        "roof": {-1: (-1.9, -0.5, 0.0, 0.7)}, "doors": {(FRONT, 0.9): "hanging"}, "no_corner": ((-1, -1),),
        "holes": {(FRONT, 0.0): [(-0.125, 0.43, 0.9, 1.5), (0.305, 0.3, 1.5, 0.9)], (LEFT, 0.0): [(2.95, 0.45, 1.3, 1.1), (3.4, 0.47, 0.6, 1.8)]},
        "windows": {(LEFT, 1.0, 0.0): "boarded"}, "extras": shed_extras},
    "trailer": {
        "trailer_roof": (-1.0, 3.2, 0.05, 0.9), "skirt": True, "doors": {(FRONT, 2.0): "hanging"},
        "windows": {(FRONT, 5.0, 0.5): "boarded", (FRONT, 9.0, 0.5): "broken", (FRONT, 12.0, 0.5): "boarded", (LEFT, 1.0, 0.5): "broken"},
        "extras": trailer_extras},
    "garage": {
        "roof": {-1: (-1.8, 1.4, 0.1, 0.75)}, "rollup": True, "doors": {(LEFT, 1.5): "gone"}, "windows": {("back", 2.5, 0.0): "broken"},
        "extras": garage_extras},
    "town_house": {
        "roof": {-1: (0.3, 3.8, 0.1, 0.65)}, "porch": (0.7, 0.05), "chimney_down": 0.9, "doors": {(FRONT, 3.8): "hanging"},
        "windows": {(FRONT, 1.0, 0.0): "boarded", (FRONT, 7.0, 0.0): "broken", (LEFT, 2.0, 0.0): "broken", (LEFT, 5.5, 0.0): "boarded"},
        "extras": town_house_extras},
    "diner": {
        "diner": True, "doors": {(FRONT, 7.8): "hanging"},
        "windows": {(FRONT, 1.0, 0.0): "boarded", (FRONT, 3.8, 0.0): "broken", (FRONT, 10.2, 0.0): "broken", (FRONT, 13.6, 0.0): "boarded",
                    (LEFT, 3.0, 0.0): "broken"},
        "extras": diner_extras},
}
