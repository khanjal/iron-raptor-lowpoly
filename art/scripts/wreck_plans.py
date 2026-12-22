"""The damage of each building, one plan per building (read by wrecks.py and the building helpers).

windows: (side, offset, floor height) -> "broken" or "boarded". doors: (side, offset) -> "hanging" or "gone". holes: (side, floor height) ->
extra wall openings. roof: slope side (-1 or 1) -> (u0, u1, t0, t1) along the ridge and up the slope.
"""

import wrecks
from bldg_parts import Plan
from shapes import CONCRETE, RUST, WOOD_GREY


def farmhouse_extras(p):
    house = Plan(24.0, 18.0, 0.0)
    wrecks.heap(p, house, "front", 15.5, 2.2, 1.1, 1.8, "@wall", 3)
    wrecks.heap(p, house, "left", 14.5, 1.8, 1.3, 1.6, "brick", 5)


def barn_extras(p):
    barn = Plan(26.0, 30.0, 0.0)
    wrecks.heap(p, barn, "left", 23.3, 2.0, 0.9, 1.9, "@wall", 8)
    wrecks.heap(p, barn, "front", 4.5, 2.2, 1.2, 2.0, WOOD_GREY, 9)


def workshop_extras(p):
    shop = Plan(12.0, 10.0, 0.0)
    wrecks.rust_on_wall(p, shop, "front", ((0.3, 1.6, 0.15, 1.1), (4.3, 0.9, 1.6, 1.5), (10.4, 1.2, 0.15, 2.0)), 0.25)
    wrecks.rust_on_wall(p, shop, "left", ((1.0, 2.4, 0.15, 0.9), (6.5, 1.3, 1.4, 1.7)), 0.25)
    at_u = 8.4
    wrecks.heap(p, shop, "front", at_u, 1.2, 0.6, 1.1, "@roof", 11)
    wrecks.rod(p, "@wall", (at_u - 5.4, -6.7, 0.05), (at_u - 4.8, -5.14, 2.2), 1.5, 0.06)


def shed_extras(p):
    shed = Plan(3.2, 4.0, 0.0)
    wrecks.heap(p, shed, "left", 3.2, 0.7, 0.55, 0.8, "@wall", 13)
    wrecks.heap(p, shed, "front", 0.35, 0.5, 0.4, 0.7, "@roof", 14)


def trailer_extras(p):
    home = Plan(14.0, 3.6, 0.5)
    wrecks.heap(p, home, "front", 10.3, 1.4, 0.8, 1.3, "@roof", 17)


def garage_extras(p):
    garage = Plan(6.4, 6.0, 0.0)
    wrecks.heap(p, garage, "left", 4.6, 1.2, 0.8, 1.2, "@wall", 19)
    wrecks.rod(p, WOOD_GREY, (2.2, -4.3, 0.05), (2.95, -3.1, 1.2), 0.16, 0.06)


def town_house_extras(p):
    house = Plan(10.0, 8.0, 0.0)
    wrecks.heap(p, house, "front", 8.9, 1.0, 0.7, 1.1, "brick", 23)
    wrecks.heap(p, house, "left", 4.5, 1.1, 0.8, 1.2, "brick", 24)


def diner_extras(p):
    diner = Plan(18.0, 8.0, 0.0)
    wrecks.heap(p, diner, "front", 16.4, 1.5, 0.8, 1.5, CONCRETE, 29)
    wrecks.rust_on_wall(p, diner, "left", ((0.8, 1.2, 0.2, 1.0), (5.5, 0.8, 2.0, 1.2)), 0.25)
    wrecks.rod(p, RUST, (-9.14, -4.14, 3.3), (-9.6, -4.9, 0.05), 0.14, 0.14)


PLANS = {
    "farmhouse": {
        "roof": {-1: (-8.5, -1.5, 0.12, 0.72)}, "porch": 1.3, "chimney_down": 1.6,
        "windows": {("front", 6.0, 0.0): "boarded", ("front", 13.0, 0.0): "broken", ("front", 20.5, 0.0): "boarded",
                    ("front", 8.5, 2.7): "broken", ("front", 17.5, 2.7): "boarded", ("front", 21.0, 2.7): "broken",
                    ("left", 9.0, 0.0): "boarded", ("left", 5.0, 2.7): "broken"},
        "doors": {("front", 2.5): "hanging"}, "extras": farmhouse_extras},
    "barn": {
        "gambrel": {0: (-10.5, -3.5, 0.0, 0.9), 1: (1.5, 9.0, 0.3, 0.8)}, "cupola_lost": -7.5, "barn_door": True, "barn_gaps": ("left",),
        "windows": {("left", 9.0, 0.0): "boarded"}, "extras": barn_extras},
    "workshop": {
        "roof": {-1: (0.8, 4.6, 0.1, 0.75)}, "rust_roof": {-1: ((-5.8, -3.6, 0.04, 0.45), (-2.0, -0.8, 0.55, 0.96), (4.9, 6.2, 0.3, 0.9))},
        "doors": {("front", 2.5): "hanging"}, "hood": 0.9, "windows": {("back", 8.0, 0.0): "broken"},
        "holes": {("front", 0.0): [(7.6, 1.5, 0.12, 2.3)]}, "extras": workshop_extras},
    "shed": {
        "roof": {-1: (-1.9, -0.5, 0.0, 0.7)}, "doors": {("front", 0.9): "hanging"}, "no_corner": ((-1, -1),),
        "holes": {("front", 0.0): [(-0.125, 0.43, 0.9, 1.5), (0.305, 0.3, 1.5, 0.9)], ("left", 0.0): [(2.95, 0.45, 1.3, 1.1), (3.4, 0.47, 0.6, 1.8)]},
        "windows": {("left", 1.0, 0.0): "boarded"}, "extras": shed_extras},
    "trailer": {
        "trailer_roof": (-1.0, 3.2, 0.05, 0.9), "skirt": True, "doors": {("front", 2.0): "hanging"},
        "windows": {("front", 5.0, 0.5): "boarded", ("front", 9.0, 0.5): "broken", ("front", 12.0, 0.5): "boarded", ("left", 1.0, 0.5): "broken"},
        "extras": trailer_extras},
    "garage": {
        "roof": {-1: (-1.8, 1.4, 0.1, 0.75)}, "rollup": True, "doors": {("left", 1.5): "gone"}, "windows": {("back", 2.5, 0.0): "broken"},
        "extras": garage_extras},
    "town_house": {
        "roof": {-1: (0.3, 3.8, 0.1, 0.65)}, "porch": 0.9, "chimney_down": 0.9, "doors": {("front", 3.8): "hanging"},
        "windows": {("front", 1.0, 0.0): "boarded", ("front", 7.0, 0.0): "broken", ("left", 2.0, 0.0): "broken", ("left", 5.5, 0.0): "boarded"},
        "extras": town_house_extras},
    "diner": {
        "diner": True, "doors": {("front", 7.8): "gone"},
        "windows": {("front", 1.0, 0.0): "boarded", ("front", 3.8, 0.0): "broken", ("front", 10.2, 0.0): "broken", ("front", 13.6, 0.0): "boarded",
                    ("left", 3.0, 0.0): "broken"},
        "extras": diner_extras},
}
