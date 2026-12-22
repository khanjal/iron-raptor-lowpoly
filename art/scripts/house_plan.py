"""What the plans of the houses are written with: the openings, and the parts of a style every house shares."""

ROOM, STAIR, HALL, BATH, KITCHEN, DINING, LIVING, EAVES, GARAGE = "room", "stair", "hall", "bath", "kitchen", "dining", "living", "eaves", "garage"
KINDS = (ROOM, STAIR, HALL, BATH, KITCHEN, DINING, LIVING, EAVES, GARAGE)
DOOR, PANEL, BATH_LEAF, FRONT_LEAF, OPEN = "door", "panel", "bath", "front", "open"
FRONT, BACK, WEST, EAST = "front", "back", "west", "east"
K_GROUND, K_UPPER, K_ROOF, K_OUTER = "ground", "upper", "roof", "outer"
INNER = 0.12
WOOD, TILE = "egg_brown", "office_grey"          # the floors of rooms, and of kitchens and baths


def door(u, way, hinge, leaf=PANEL):
    return (DOOR, leaf, u, way, hinge, 0)


def window(u, width, sill, height, flag=None):
    return ("window", u, width, sill, height) + (() if flag is None else (flag,))


def opening(u, width, height=2.25):
    return (OPEN, u, width, height)


def plan(size, ground, floors, storeys, roof, **more):
    """A house's plan with what all of them share."""
    out = {
        "size": size,
        K_GROUND: ground,
        "ceiling": 2.6,
        "outer_wall": 0.2,
        "inner_wall": INNER,
        "risers": 8,
        "step": (0.18, 0.26),
        "inside_doors": {PANEL: (0.81, 2.03), BATH_LEAF: (0.76, 2.03)},
        "storeys": storeys,
        "floors": floors,
        "stairs": [],
        K_ROOF: dict(roof, scuppers=[]),
        "porch_steps": [],
    }
    out.update(more)
    return out


def stair(name, hall, climb, first):
    return {"name": name, "hall": hall, "climb": climb, "first": first, K_ROOF: False, "width": 0.95}


def style(ground, colours, inside="wallpaper", floor=WOOD):
    """A house's style: its colours by role, over those every house has."""
    every = {
        "sash": "label_white", "door": "wood_light", "frame": "wood_light", "ceiling": "porcelain", "glass": "clear_glass", "hardware": "metal_galv",
        "lamp": "lamp_shade", "stair": floor, "stair_riser": "white_b", "rail": "dark_brown", "stone": "concrete", "soot": "black", "chimney": "brick",
        "shutter": "roof_green", "inside": inside,
    }
    floors = dict.fromkeys(KINDS, floor)
    floors[BATH] = floors[KITCHEN] = TILE
    floors[GARAGE] = "concrete"
    return {
        "colours": dict(every, **colours),
        "floor": floors,
        "inside": dict.fromkeys(KINDS, inside),
        "dado": {},
        "dado_height": 1.2,
        "wall_top": inside,
        "plinth": {"height": ground, "proud": 0.04},
        "lights": {},
        "window": {"type": "grid", "frame": 0.05, "depth": 0.12},
    }
