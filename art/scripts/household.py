"""Furniture and fixtures for houses, motels, diners, offices and labs (asset list GH-01..GH-11): flat faceted models.

Run in Blender:  import runpy; runpy.run_path(r"<repo>/art/scripts/household.py", run_name="__main__")
Optional global HOUSEHOLD_LIST (names or group names such as "seating"). Exports Assets/Art/Global/Household/<name>.fbx.

Real sizes (a dining chair seat is 0.45 m high, a fridge 1.8 m). Everything faces -Y with its origin on the floor at the centre of
the base; wall-mounted pieces (shelf, mirror, towel rail, fuse box, air conditioner) have their origin at the centre of the mount. Add a piece by writing a function with the @piece(group) decorator; it returns a Prop. Small decor, lamps and
electronics are in decor.py.
"""

import importlib
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import furniture_home
import furniture_shapes
import furniture_storage
import props_lib
import appliance_kit
import appliance_kitchen
import appliance_home
import appliance_service
import appliance_games
import appliance_pinball
import appliance_arcade
import appliance_tables
for _m in (common, props_lib, appliance_kit, appliance_kitchen, appliance_home, appliance_service, appliance_games, appliance_pinball, appliance_arcade, appliance_tables, furniture_shapes, furniture_home, furniture_storage):
    importlib.reload(_m)
Prop = props_lib.Prop
from mathutils import Vector  # noqa: E402
from props_lib import lathe  # noqa: E402
from decor_shapes import (CREAM, TILE, blob, block, flat, oval, paint, post, shell, side_prism, tube, turned, recolour)  # noqa: E402

PIECES = {}


def piece(group, name):
    def deco(fn):
        PIECES[name] = (fn, group)
        return fn
    return deco


piece("kitchen", "Sink_Kitchen")(appliance_kitchen.sink_kitchen)


for _group, _name, _fn in (("bath", "Toilet", appliance_home.toilet), ("bath", "Sink_Bath", appliance_home.sink_bath), ("bath", "Tub", appliance_home.tub),
                           ("bath", "Shower", appliance_home.shower), ("bath", "Mirror", appliance_home.mirror), ("bath", "TowelRail", appliance_home.towel_rail),
                           ("utilities", "Fireplace", appliance_home.fireplace), ("utilities", "WoodStove", appliance_home.wood_stove),
                           ("utilities", "Boiler", appliance_home.boiler), ("utilities", "WaterHeater", appliance_home.water_heater),
                           ("utilities", "Radiator", appliance_home.radiator), ("utilities", "AirConditioner", appliance_home.air_conditioner)):
    piece(_group, _name)(_fn)


for _group, _name, _fn in (("office", "LabBench", appliance_service.lab_bench), ("office", "ServerRack", appliance_service.server_rack),
                           ("office", "Microscope", appliance_service.microscope), ("service", "Jukebox", appliance_games.jukebox),
                           ("service", "ArcadeUpright", appliance_games.arcade_upright), ("service", "ArcadeCocktail", appliance_games.arcade_cocktail),
                           ("service", "Pinball", appliance_pinball.pinball), ("service", "CoffeeMachine", appliance_service.coffee_machine)):
    piece(_group, _name)(_fn)


for _name, _fn in (("ArcadeUpright_02", appliance_arcade.arcade_fighter), ("ArcadeUpright_03", appliance_arcade.arcade_shooter),
                   ("ArcadeUpright_04", appliance_arcade.arcade_trackball), ("ArcadeUpright_05", appliance_arcade.arcade_cabaret),
                   ("ArcadeRacer", appliance_arcade.arcade_racer), ("Pinball_02", appliance_pinball.pinball_space), ("Pinball_03", appliance_pinball.pinball_haunted),
                   ("AirHockey", appliance_tables.air_hockey), ("ClawMachine", appliance_tables.claw_machine), ("SkeeBall", appliance_tables.skee_ball)):
    piece("arcade", _name)(_fn)


def legs(p, colour, w, d, h, t=0.05, inset=0.03, cx=0.0, cy=0.0):
    """Four square legs under a w x d top, h tall."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.box(colour, (cx + sx * (w / 2 - inset - t / 2), cy + sy * (d / 2 - inset - t / 2), h / 2), (t, t, h))


# ===== Seating (GH-01) =========================================================================================
@piece("seating", "Chair_Office")
def chair_office():
    p = Prop("GH_Chair_Office_01")
    p.cyl("black", (0, 0, 0.3), 0.04, 0.4, n=6)
    for a in range(5):
        p.box("black", (0.1 * math.cos(math.radians(a * 72)), 0.1 * math.sin(math.radians(a * 72)), 0.08), (0.2, 0.04, 0.04), rot=(0, 0, a * 72))
    p.box("fabric_blue", (0, 0, 0.5), (0.5, 0.5, 0.08))
    p.box("fabric_blue", (0, 0.22, 0.79), (0.46, 0.08, 0.5))
    for s in (-1, 1):
        p.box("black", (s * 0.27, 0, 0.66), (0.04, 0.3, 0.04))
        p.box("black", (s * 0.27, 0, 0.6), (0.04, 0.04, 0.12))                                      # armrest posts, up from the seat
    return p


@piece("seating", "Armchair")
def armchair():
    p = Prop("GH_Armchair_01")
    p.box("fabric_green", (0, 0, 0.2), (0.9, 0.85, 0.3))
    p.box("fabric_green", (0, 0.05, 0.43), (0.62, 0.7, 0.16))                 # seat cushion
    p.box("fabric_green", (0, 0.36, 0.65), (0.9, 0.18, 0.62))                 # back
    for s in (-1, 1):
        p.box("fabric_green", (s * 0.4, 0, 0.5), (0.14, 0.8, 0.4))            # arms
        p.box("wood_dark", (s * 0.38, -0.34, 0.04), (0.06, 0.06, 0.08))
        p.box("wood_dark", (s * 0.38, 0.34, 0.04), (0.06, 0.06, 0.08))
    return p


@piece("seating", "Sofa")
def sofa():
    p = Prop("GH_Sofa_01")
    p.box("fabric_blue", (0, 0, 0.22), (2.0, 0.9, 0.34))
    for x in (-0.46, 0.46):
        p.box("fabric_blue", (x, -0.04, 0.5), (0.9, 0.7, 0.2))
    p.box("fabric_blue", (0, 0.36, 0.7), (2.0, 0.2, 0.56))
    for s in (-1, 1):
        p.box("fabric_blue", (s * 0.95, 0, 0.5), (0.2, 0.9, 0.5))
        p.box("wood_dark", (s * 0.9, -0.38, 0.04), (0.07, 0.07, 0.08))
        p.box("wood_dark", (s * 0.9, 0.38, 0.04), (0.07, 0.07, 0.08))
    return p


# ===== Tables (GH-02) ==========================================================================================
@piece("tables", "Desk_Wood")
def desk_wood():
    p = Prop("GH_Desk_Wood_01")
    p.box("wood_dark", (0, 0, 0.74), (1.4, 0.7, 0.04))
    for s in (-1, 1):
        p.box("wood_dark", (s * 0.6, 0, 0.36), (0.18, 0.62, 0.72))                       # pedestals
    p.box("wood_dark", (0, 0.3, 0.36), (1.0, 0.04, 0.7))                                # modesty panel
    for z in (0.2, 0.42, 0.62):
        p.box("wood_light", (0.6, -0.31, z), (0.14, 0.02, 0.17))                        # drawer fronts
        p.box("metal_dark", (0.6, -0.33, z), (0.05, 0.02, 0.02))
    return p


@piece("tables", "Desk_Office")
def desk_office():
    p = Prop("GH_Desk_Office_01")
    p.box("wood_light", (0, 0, 0.74), (1.6, 0.8, 0.04))
    for s in (-1, 1):
        p.box("metal_dark", (s * 0.76, 0, 0.36), (0.04, 0.72, 0.72))
    p.box("metal_dark", (0, 0.35, 0.5), (1.5, 0.03, 0.4))
    return p


@piece("tables", "Counter_Kitchen")
def counter_kitchen():
    p = Prop("GH_Counter_Kitchen_01")
    p.box("wood_dark", (0, 0, 0.42), (2.0, 0.6, 0.8))
    p.box("concrete", (0, -0.02, 0.88), (2.04, 0.64, 0.05))
    for x in (-0.66, 0.0, 0.66):
        p.box("wood_light", (x, -0.305, 0.45), (0.6, 0.02, 0.64))
        p.box("metal_galv", (x + 0.22, -0.325, 0.62), (0.02, 0.02, 0.12))
    return p


# ===== Beds (GH-03) ============================================================================================
@piece("beds", "Bed_Double")
def bed_double():
    p = Prop("GH_Bed_Double_01")
    p.box("wood_dark", (0, 0, 0.2), (1.6, 2.0, 0.24))                                  # frame
    p.box("linen", (0, 0.0, 0.42), (1.5, 1.9, 0.22))                                    # mattress
    p.box("fabric_blue", (0, -0.25, 0.54), (1.52, 1.35, 0.06))                          # blanket
    p.box("linen", (-0.38, 0.8, 0.58), (0.55, 0.3, 0.1))
    p.box("linen", (0.38, 0.8, 0.58), (0.55, 0.3, 0.1))
    p.box("wood_dark", (0, 1.04, 0.62), (1.66, 0.08, 0.9))                              # headboard
    p.box("wood_dark", (0, -1.02, 0.34), (1.66, 0.06, 0.4))                             # footboard
    return p


# ===== Storage (GH-04) =========================================================================================
@piece("storage", "Wardrobe")
def wardrobe():
    p = Prop("GH_Wardrobe_01")
    p.box("wood_dark", (0, 0, 0.95), (1.0, 0.55, 1.9))
    for x in (-0.25, 0.25):
        p.box("wood_light", (x, -0.285, 0.95), (0.46, 0.02, 1.8))
        p.box("metal_galv", (x * 0.35, -0.305, 0.95), (0.03, 0.02, 0.18))
    p.box("wood_light", (0, 0, 1.92), (1.04, 0.58, 0.04))
    return p


@piece("storage", "Dresser")
def dresser():
    p = Prop("GH_Dresser_01")
    p.box("wood_dark", (0, 0, 0.45), (1.2, 0.5, 0.9))
    for k, z in enumerate((0.2, 0.45, 0.7)):
        p.box("wood_light", (0, -0.255, z), (1.1, 0.02, 0.2))
        for x in (-0.3, 0.3):
            p.box("metal_galv", (x, -0.275, z), (0.1, 0.02, 0.025))
    p.box("wood_light", (0, 0, 0.91), (1.24, 0.54, 0.04))
    return p


@piece("storage", "Nightstand")
def nightstand():
    p = Prop("GH_Nightstand_01")
    p.box("wood_light", (0, 0, 0.28), (0.45, 0.4, 0.56))
    p.box("wood_dark", (0, -0.205, 0.38), (0.4, 0.02, 0.18))
    p.box("wood_dark", (0, -0.205, 0.16), (0.4, 0.02, 0.18))
    p.box("metal_galv", (0, -0.225, 0.38), (0.08, 0.02, 0.02))
    return p


BOOK_COLOURS = ["book_red", "book_blue", "book_green", "fabric_brown", "fabric_mustard", "navy", "paper", "terracotta", "fabric_grey", "cloth_red"]


def _books(p, rng, x0, x1, z0, clearance, colours, gap=0.15, lean=0.15, thin=(0.03, 0.07), tall=(0.2, 0.37), depth=(0.14, 0.24)):
    """A run of books standing on a shelf board (top face at z0) between x0 and x1: random widths, heights and colours, now and then a gap, and a
    book that leans on its neighbour (it stands on one corner: lifted by half its width times the lean's sine)."""
    x = x0
    prev_h = 0.0
    while x < x1 - 0.04:
        if rng.random() < gap:
            x += rng.uniform(0.04, 0.16)
            prev_h = 0.0                                       # nothing to lean on after a gap
            continue
        w = rng.uniform(*thin)
        h = min(clearance - 0.03, rng.uniform(*tall))
        d = rng.uniform(*depth)
        col = rng.choice(colours)
        if x + w > x1:
            break
        a = rng.uniform(10, 22)
        if rng.random() < lean and x > x0 + 0.05 and prev_h >= h and x + w * math.cos(math.radians(a)) + h * math.sin(math.radians(a)) < x1:
            # leaning on the book before it (taller than this one, so the top touches it): the bottom-left corner stands on the board, the top end
            # tilts towards -X (a rotation about Y by -a); this corner is the lowest point, the top-left corner the leftmost, which is where x is
            c = math.cos(math.radians(a))
            sn = math.sin(math.radians(a))
            cx = x + (w / 2) * c + (h / 2) * sn
            zc = z0 + (w / 2) * sn + (h / 2) * c
            p.box(col, (cx, 0.0, zc), (w, d, h), rot=(0, -a, 0))
            x = x + w * c + h * sn + 0.01
            prev_h = 0.0                                       # only a standing book can be leant on
            continue
        else:
            p.box(col, (x + w / 2, 0.0, z0 + h / 2), (w, d, h))
            x += w + 0.004
        prev_h = h
    return x


def _bookcase_frame(p, wood="wood_dark"):
    for s_ in (-1, 1):
        p.box(wood, (s_ * 0.4, 0, 0.9), (0.04, 0.3, 1.8))
    p.box(wood, (0, 0.14, 0.9), (0.8, 0.02, 1.8))
    for z in (0.02, 0.45, 0.9, 1.35, 1.78):
        p.box(wood, (0, 0, z), (0.8, 0.3, 0.04))


# row tops: the boards' top faces (0.04 thick boards at 0.02, 0.45, 0.9, 1.35) and the clear height above each
_ROWS = ((0.04, 0.39), (0.47, 0.41), (0.92, 0.41), (1.37, 0.39))


def _shelf_novels(p, rng, z0, clear, colours):
    """Full rows of paperbacks, a few leaning."""
    _books(p, rng, -0.38, 0.38, z0, clear, colours, gap=0.05, lean=0.2)


def _shelf_sparse(p, rng, row, z0, clear, colours):
    """Half the shelf: books, then a vase, a frame, a plant, an empty stretch."""
    _books(p, rng, -0.38, rng.uniform(-0.05, 0.12), z0, clear, colours, gap=0.1, lean=0.3)
    if row == 1:
        p.cyl("terracotta", (0.22, 0.0, z0 + 0.11), 0.07, 0.22, n=6, top_radius=0.05)
    elif row == 2:
        p.box("gold", (0.2, 0.06, z0 + 0.13), (0.2, 0.02, 0.26), rot=(-8, 0, 0))     # a photo frame, leaning back
        p.box("paper", (0.2, 0.05, z0 + 0.13), (0.15, 0.01, 0.2), rot=(-8, 0, 0))
    elif row == 3:
        p.cyl("plant_green", (0.22, 0.0, z0 + 0.14), 0.09, 0.28, n=6, top_radius=0.14)


def _shelf_binders(p, rng, z0, clear):
    """A study's: tall dark binders and box files, a stack of papers lying flat."""
    _books(p, rng, -0.38, 0.1, z0, clear, ["navy", "fabric_grey", "black", "fabric_brown"], gap=0.03, lean=0.0, thin=(0.05, 0.09), tall=(0.28, 0.37), depth=(0.2, 0.26))
    # seeded modelling variation, not security
    for k in range(rng.randint(2, 4)):  # NOSONAR
        p.box(rng.choice(["paper", "linen", "cream"]), (0.25, 0.0, z0 + 0.02 + k * 0.04), (0.28 - 0.03 * (k % 2), 0.22, 0.04))  # NOSONAR


def _shelf_bright(p, rng, row, z0, clear, colours):
    """A child's: fat colourful picture books, a pile on the floor of the shelf, a toy."""
    _books(p, rng, -0.38, 0.0 if row == 0 else 0.38, z0, clear, colours, gap=0.15, lean=0.25, thin=(0.05, 0.1), tall=(0.2, 0.32), depth=(0.18, 0.26))
    if row == 0:
        p.box("fabric_red", (0.2, 0.0, z0 + 0.05), (0.14, 0.14, 0.1))                 # a toy block, in the free stretch


def _shelf_mixed(p, rng, z0, clear, colours):
    """An ordinary shelf with a stack of books lying down on each of two shelves."""
    _books(p, rng, -0.38, 0.15, z0, clear, colours, gap=0.1, lean=0.2)
    # seeded modelling variation, not security
    for k in range(rng.randint(2, 4)):  # NOSONAR
        p.box(rng.choice(colours), (0.26, 0.0, z0 + 0.025 + k * 0.05), (0.2 + 0.04 * (k % 2), 0.15, 0.05))  # NOSONAR


def _bookcase(name, seed, colours, kind):
    """Five bookcases, all 0.8 x 0.3 x 1.8 m so they swap one for another: a variant is a seed and a mood (the books, the gaps, a few things that are not books)."""
    rng = random.Random(seed)
    p = Prop(name)
    _bookcase_frame(p)
    for row, (z0, clear) in enumerate(_ROWS):
        if kind == "novels":
            _shelf_novels(p, rng, z0, clear, colours)
        elif kind == "sparse":
            _shelf_sparse(p, rng, row, z0, clear, colours)
        elif kind == "binders":
            _shelf_binders(p, rng, z0, clear)
        elif kind == "bright":
            _shelf_bright(p, rng, row, z0, clear, colours)
        else:
            _shelf_mixed(p, rng, z0, clear, colours)
    return p


@piece("storage", "Bookcase")
def bookcase():
    return _bookcase("GH_Bookcase_01", 11, BOOK_COLOURS, "mixed")


@piece("storage", "Cabinet")
def cabinet():
    p = Prop("GH_Cabinet_01")
    p.box("wood_light", (0, 0, 0.6), (0.8, 0.38, 1.2))
    for x in (-0.2, 0.2):
        p.box("glass", (x, -0.2, 0.75), (0.34, 0.02, 0.6))
        p.box("wood_dark", (x, -0.2, 0.2), (0.36, 0.02, 0.3))
    return p


@piece("storage", "Locker")
def locker():
    p = Prop("GH_Locker_01")
    p.box("tractor_green", (0, 0, 0.9), (0.4, 0.5, 1.8))
    p.box("metal_dark", (0, -0.255, 1.4), (0.3, 0.02, 0.18))                             # vents
    p.box("metal_dark", (0, -0.255, 0.4), (0.3, 0.02, 0.18))
    p.box("metal_galv", (0.12, -0.265, 0.95), (0.03, 0.02, 0.1))
    return p


@piece("storage", "FilingCabinet")
def filing_cabinet():
    p = Prop("GH_FilingCabinet_01")
    p.box("metal_dark", (0, 0, 0.65), (0.45, 0.6, 1.3))
    for z in (0.3, 0.65, 1.0):
        p.box("metal_galv", (0, -0.305, z), (0.4, 0.02, 0.3))
        p.box("black", (0, -0.325, z + 0.08), (0.14, 0.02, 0.03))
    return p


@piece("storage", "Safe")
def safe():
    p = Prop("GH_Safe_01")
    p.box("metal_dark", (0, 0, 0.3), (0.5, 0.5, 0.6))
    p.box("metal_galv", (0, -0.255, 0.3), (0.38, 0.02, 0.48))
    p.cyl("black", (0.0, -0.275, 0.3), 0.08, 0.03, n=8, axis="y")
    p.box("metal_galv", (-0.14, -0.28, 0.3), (0.03, 0.03, 0.2))
    return p


@piece("storage", "Chest")
def chest():
    p = Prop("GH_Chest_01")
    p.box("wood_dark", (0, 0, 0.22), (0.9, 0.5, 0.44))
    p.box("wood_light", (0, 0, 0.5), (0.9, 0.5, 0.12), taper=0.85)
    for x in (-0.3, 0.3):
        p.box("metal_dark", (x, 0, 0.3), (0.06, 0.52, 0.5))
    p.box("metal_galv", (0, -0.27, 0.42), (0.08, 0.02, 0.1))
    return p


# ===== Kitchen (GH-05) =========================================================================================
@piece("kitchen", "Stove")
def stove():
    p = Prop("GH_Stove_01")
    p.box("enamel_white", (0, 0, 0.45), (0.6, 0.65, 0.9))
    p.box("black", (0, -0.331, 0.4), (0.46, 0.02, 0.4))                                  # oven door window
    p.box("glass", (0, -0.34, 0.42), (0.36, 0.01, 0.22))
    p.box("metal_galv", (0, -0.36, 0.64), (0.4, 0.03, 0.03))
    for x in (-0.2, -0.07, 0.07, 0.2):
        p.cyl("black", (x, -0.34, 0.8), 0.02, 0.03, n=6, axis="y")
    for x, y in ((-0.14, -0.12), (0.14, -0.12), (-0.14, 0.14), (0.14, 0.14)):
        p.cyl("black", (x, y, 0.91), 0.1, 0.02, n=8)
    p.box("enamel_white", (0, 0.3, 1.0), (0.6, 0.05, 0.2))
    return p


@piece("kitchen", "Fridge")
def fridge():
    p = Prop("GH_Fridge_01")
    p.box("enamel_cream", (0, 0, 0.9), (0.7, 0.7, 1.8))
    p.box("metal_dark", (0, -0.351, 1.2), (0.7, 0.01, 0.02))                              # the door split
    p.box("metal_galv", (0.28, -0.37, 1.45), (0.03, 0.04, 0.3))
    p.box("metal_galv", (0.28, -0.37, 0.7), (0.03, 0.04, 0.3))
    p.box("metal_dark", (0, 0, 0.05), (0.66, 0.66, 0.06))
    return p


@piece("kitchen", "Microwave")
def microwave():
    p = Prop("GH_Microwave_01")
    p.box("enamel_white", (0, 0, 0.15), (0.5, 0.38, 0.3))
    p.box("black", (-0.07, -0.195, 0.15), (0.3, 0.01, 0.22))
    p.box("fabric_grey", (0.19, -0.195, 0.15), (0.08, 0.01, 0.22))
    return p


@piece("kitchen", "Toaster")
def toaster():
    p = Prop("GH_Toaster_01")
    p.box("metal_galv", (0, 0, 0.1), (0.3, 0.17, 0.2))
    p.box("black", (0, 0, 0.205), (0.22, 0.03, 0.01))
    p.box("black", (0.17, 0, 0.12), (0.04, 0.04, 0.03))
    return p


@piece("kitchen", "Kettle")
def kettle():
    """A whistling stovetop kettle: a squat steel dome, a curved spout with a whistle, an arched black handle."""
    p = Prop("GH_Kettle_01")
    lathe(p, "metal_dark", [(0.0, 0.082), (0.012, 0.090)], n=12)
    lathe(p, "metal_galv", [(0.010, 0.096), (0.060, 0.100), (0.110, 0.084), (0.140, 0.058), (0.150, 0.040)], n=12)
    lathe(p, "metal_dark", [(0.146, 0.046), (0.160, 0.040)], n=12)
    blob(p, "black", (0, 0, 0.170), (0.017, 0.017, 0.014), n=8, rings=2)
    tube(p, "metal_galv", [(-0.075, 0, 0.070), (-0.118, 0, 0.095), (-0.135, 0, 0.140), (-0.150, 0, 0.156)], [0.026, 0.017, 0.012, 0.010], n=7)
    tube(p, "black", [(-0.146, 0, 0.153), (-0.156, 0, 0.162)], 0.013, n=7)
    for x in (-0.068, 0.068):
        post(p, "metal_dark", (x, 0, 0.120), (x, 0, 0.170), 0.008, 0.008)
    tube(p, "black", [(-0.068, 0, 0.165), (-0.050, 0, 0.212), (-0.020, 0, 0.224), (0.020, 0, 0.224), (0.050, 0, 0.212), (0.068, 0, 0.165)], 0.009, n=6)
    return p


@piece("kitchen", "Pot")
def pot():
    """A saucepan with a lid and a long black handle."""
    p = Prop("GH_Pot_01")
    lathe(p, "metal_dark", [(0.0, 0.108), (0.012, 0.118), (0.140, 0.120)], n=14)
    shell(p, "metal_galv", [(0.136, 0.1195), (0.136, 0.125), (0.152, 0.125), (0.152, 0.114)], n=14)
    lathe(p, "metal_galv", [(0.150, 0.116), (0.170, 0.095), (0.182, 0.045), (0.184, 0.008)], n=14, cap=False)
    post(p, "metal_galv", (0, 0, 0.180), (0, 0, 0.194), 0.010, 0.010)
    lathe(p, "black", [(0.192, 0.018), (0.204, 0.030), (0.211, 0.022)], n=10)
    tube(p, "metal_galv", [(0.112, 0, 0.120), (0.140, 0, 0.130)], 0.014, n=6)
    tube(p, "black", [(0.134, 0, 0.128), (0.170, 0, 0.140), (0.209, 0, 0.142)], [0.012, 0.015, 0.013], n=8)
    return p


@piece("kitchen", "Plates")
def plates():
    """A stack of five plates, each with its own foot, flared well and blue-lined rim."""
    p = Prop("GH_Plates_01")
    for k in range(5):
        z = k * 0.0165
        lathe(p, "porcelain", [(z, 0.050), (z + 0.005, 0.056), (z + 0.012, 0.104), (z + 0.0165, 0.110)], n=14)
        lathe(p, TILE, [(z + 0.0132, 0.1072), (z + 0.0168, 0.1108)], n=14, cap=False)
    shell(p, "porcelain", [(0.0822, 0.110), (0.0875, 0.110), (0.0875, 0.096), (0.0822, 0.090)], n=14)
    shell(p, TILE, [(0.087, 0.107), (0.0880, 0.107), (0.0880, 0.099), (0.087, 0.099)], n=14)
    shell(p, TILE, [(0.0822, 0.054), (0.0830, 0.054), (0.0830, 0.046), (0.0822, 0.046)], n=14)
    return p


@piece("kitchen", "Mug")
def mug():
    """A red mug of coffee with a round handle and a cream band."""
    p = Prop("GH_Mug_01")
    lathe(p, "cloth_red", [(0.0, 0.033), (0.006, 0.040)], n=12)
    shell(p, "cloth_red", [(0.005, 0.040), (0.030, 0.040), (0.044, 0.040), (0.100, 0.040), (0.100, 0.034), (0.005, 0.034)], n=12)
    lathe(p, "dark_brown", [(0.004, 0.035), (0.086, 0.035)], n=12)
    recolour(p, "cloth_red", CREAM, lambda c, n: 0.030 < c.z < 0.044 and n.x * c.x + n.y * c.y > 0)     # the band is glaze
    tube(p, "cloth_red", [(0.037, 0, 0.082), (0.060, 0, 0.076), (0.064, 0, 0.052), (0.056, 0, 0.032), (0.037, 0, 0.024)], 0.0065, n=6)
    return p


@piece("kitchen", "BreadBox")
def bread_box():
    p = Prop("GH_BreadBox_01")
    p.box("enamel_cream", (0, 0, 0.1), (0.4, 0.25, 0.2))
    p.box("enamel_cream", (0, -0.05, 0.22), (0.4, 0.15, 0.06), rot=(-20, 0, 0))
    return p


# ===== Bathroom (GH-06) ========================================================================================
# ===== Soft furnishings (GH-07) ================================================================================
def _woven(p, marks, top, level=1):
    """A rug's pattern: colour in its top face, each shape over the ones before it."""
    for k, (colour, shape) in enumerate(marks):
        paint(p, None, [(colour, shape)], view=(0, 0, 1), where=lambda c: abs(c.z - top) < 0.0002, level=level + k)


def _layers(p, colours, shapes, top=0.022):
    """A rug `top` thick in the first colour and shape, the rest woven into it, each inside the last."""
    flat(p, colours[0], shapes[0], 0.0, top)
    _woven(p, list(zip(colours, shapes))[1:], top)


def _box2(w, d):
    return turned(0, 0, w, d)


def _fringe(p, width, y, count):
    for s in (-1, 1):
        for k in range(count):
            x = -width / 2 + width * (k + 0.5) / count
            p.box(CREAM, (x, s * y, 0.004), (width / count * 0.55, 0.070, 0.008))


@piece("soft", "Rug")
def rug():
    """A red patterned rug: a cream border line, a diamond medallion, corner pieces and a fringe."""
    p = Prop("GH_Rug_01")
    red, pale = "fabric_red", "wallpaper"
    _layers(p, (red, pale, red, pale, red, pale), (_box2(1.88, 1.40), _box2(1.66, 1.18), _box2(1.54, 1.06), oval(0, 0, 0.56, 0.40, 4),
                                                   oval(0, 0, 0.38, 0.27, 4), oval(0, 0, 0.15, 0.11, 8)))
    corners = [[(sx * 0.73, sy * 0.49), (sx * 0.49, sy * 0.49), (sx * 0.73, sy * 0.29)] for sx in (-1, 1) for sy in (-1, 1)]
    _woven(p, [(pale, corner) for corner in corners], 0.022, level=10)
    for s in (-1, 1):
        for k in range(16):
            p.box(CREAM, (s * 0.970, -0.66 + 0.088 * k, 0.003), (0.062, 0.044, 0.006))
    return p


@piece("soft", "Rug_Runner")
def rug_runner():
    """A long blue hall runner: a cream border, three diamonds, fringed ends."""
    p = Prop("GH_Rug_02")
    _layers(p, ("fabric_blue", "cream", "fabric_blue"), (_box2(0.80, 2.26), _box2(0.64, 2.10), _box2(0.52, 1.98)))
    diamonds = [(colour, oval(0, y, rx, ry, 4)) for y in (-0.64, 0.0, 0.64) for colour, rx, ry in (("cream", 0.20, 0.27), ("fabric_mustard", 0.09, 0.13))]
    _woven(p, diamonds, 0.022, level=10)
    _fringe(p, 0.80, 1.165, 12)
    return p


@piece("soft", "Rug_Round")
def rug_round():
    """A round braided rug: rings of green, cream and terracotta."""
    p = Prop("GH_Rug_03")
    colours = ("fabric_green", "cream", "fabric_green", "terracotta", "cream", "fabric_green", "terracotta")
    _layers(p, colours, [oval(0, 0, r, r, 18) for r in (0.80, 0.68, 0.60, 0.48, 0.34, 0.26, 0.12)])
    return p


@piece("soft", "Rug_Oval")
def rug_oval():
    """A big oval braided carpet in brown and mustard rings."""
    p = Prop("GH_Rug_04")
    colours = ("fabric_brown", "fabric_mustard", "fabric_brown", "fabric_mustard", "fabric_brown", "fabric_mustard")
    _layers(p, colours, [oval(0, 0, rx, rz, 20) for rx, rz in ((1.40, 0.95), (1.22, 0.79), (1.10, 0.68), (0.86, 0.49), (0.70, 0.36), (0.40, 0.17))], 0.024)
    return p


def _drape(p, folds, shape, colour="fabric_green", hem=None):
    """A pleated cloth hanging in folds: `shape` is (height, centre x, half width, depth) from the floor up;
    `hem` lifts the bottom edge by these heights in turn, a torn one."""
    steps = folds * 4
    loops = []
    for z, cx, half, depth in shape:
        front = [(cx - half + 2 * half * k / steps, depth * math.sin(math.pi / 2 * k), z) for k in range(steps + 1)]
        if hem and not loops:
            front = [(x, y, hem[k % len(hem)]) for k, (x, y, _) in enumerate(front)]
        loops.append(front + [(x, y + 0.012, z) for x, y, z in reversed(front)])
    p.loft_rings(colour, [[Vector(v) for v in loop] for loop in loops])


def _rod(p):
    tube(p, "wood_dark", [(-0.835, 0.012, 2.0), (0.835, 0.012, 2.0)], 0.013, n=6)
    for x in (-0.835, 0.835):
        blob(p, "wood_dark", (x, 0.012, 2.0), (0.015, 0.015, 0.015), n=6, rings=2)
    for x in (-0.820, 0.820):                                  # a bracket at each end, screwed to the wall behind
        tube(p, "wood_dark", [(x, 0.012, 2.0), (x, 0.052, 2.0)], 0.008, n=6)
        p.box("wood_dark", (x, 0.055, 1.985), (0.030, 0.008, 0.070))


@piece("soft", "Curtains_Open")
def curtains_open():
    """Two curtains drawn back to the sides, each gathered by a mustard tie."""
    p = Prop("GH_Curtains_Open_01")
    for s in (-1, 1):
        shape = [(z, s * cx, half, depth) for z, cx, half, depth in
                 ((0.0, 0.640, 0.190, 0.034), (0.50, 0.690, 0.140, 0.030), (0.92, 0.730, 0.070, 0.022), (1.45, 0.660, 0.170, 0.030), (1.995, 0.620, 0.210, 0.026))]
        _drape(p, 4, shape)
        block(p, "fabric_mustard", (s * 0.730, 0.006), (0.175, 0.078), 0.030, 0.885, 0.955)
    _rod(p)
    return p


@piece("soft", "Curtains_Closed")
def curtains_closed():
    """Two curtains drawn shut in deep even pleats."""
    p = Prop("GH_Curtains_Closed_01")
    for s in (-1, 1):
        shape = [(z, s * 0.418, half, depth) for z, half, depth in ((0.0, 0.416, 0.038), (0.9, 0.405, 0.034), (1.995, 0.414, 0.022))]
        _drape(p, 5, shape)
    _rod(p)
    return p


@piece("soft", "Pillow")
def pillow():
    """A plump bed pillow with a dent where a head lay and a flat hem all round."""
    p = Prop("GH_Pillow_01")
    edge = _puffed(p, "linen", (0.247, 0.147), 0.078, 0.058, 0.062, pinch=0.070, dent=0.022, power=0.34)
    tube(p, "linen", edge, 0.0045, n=4, cap=False)
    return p


@piece("soft", "Blanket")
def blanket():
    """A blanket folded in three, the round folds at the front, two red stripes over the top."""
    p = Prop("GH_Blanket_01")
    for k in range(3):
        z = 0.029 * k
        fold = [(y, z + dz) for y, dz in ((-0.225, 0.0), (0.240, 0.0), (0.250, 0.012), (0.240, 0.029), (-0.225, 0.029), (-0.250, 0.0145))]
        side_prism(p, "fabric_mustard", fold, 0.350 - 0.006 * k, 0.010)
    stripes = [("fabric_red", turned(x, 0.0, 0.060, 0.600)) for x in (-0.200, 0.200)]
    paint(p, "fabric_mustard", stripes, view=(0, 0, 1), where=lambda c: c.z > 0.068)          # woven into the top fold
    return p


def _puffed(p, colour, half, top, bottom, mid, pinch=0.0, n=8, dent=0.0, power=0.42):
    """A stuffed case: two bulging sheets sewn round their edge at height mid, its sides pulled in by `pinch`. Returns the point function."""
    def point(i, j, side):
        u, v = math.sin(math.pi / 2 * (2 * i / n - 1)), math.sin(math.pi / 2 * (2 * j / n - 1))    # closer rows at the edges: a round shoulder
        x = half[0] * u * (1 - pinch * (1 - v * v))
        y = half[1] * v * (1 - pinch * (1 - u * u))
        puff = max((1 - u * u) * (1 - v * v), 0.0) ** power
        if side < 0:
            return (x, y, mid - bottom * puff)
        hollow = dent if (i, j) == (n // 2, n // 2) else 0.0
        return (x, y, mid + top * puff - hollow)

    for side in (1, -1):
        p.quads(colour, [[point(i, j, side) for i in range(n + 1)] for j in range(n + 1)], facing=(0, 0, side))
    edge = [point(i, 0, 1) for i in range(n)] + [point(n, j, 1) for j in range(n)]
    return edge + [point(n - i, n, 1) for i in range(n)] + [point(0, n - j, 1) for j in range(n + 1)]


@piece("soft", "Cushion")
def cushion():
    """A scatter cushion: pinched corners, pulled-in sides, a puffed buttoned middle, cream piping."""
    p = Prop("GH_Cushion_01")
    edge = _puffed(p, "fabric_mustard", (0.194, 0.194), 0.086, 0.056, 0.076, pinch=0.110, dent=0.016)
    tube(p, CREAM, edge, 0.0058, n=4, cap=False)
    blob(p, CREAM, (0, 0, 0.146), (0.022, 0.022, 0.010), n=8, rings=1)
    return p


# ===== Heating and utilities (GH-09) ===========================================================================
@piece("utilities", "FuseBox")
def fuse_box():
    p = Prop("GH_FuseBox_01")
    p.box("metal_dark", (0, 0, 0.0), (0.4, 0.1, 0.5))
    p.box("fabric_grey", (0, -0.055, 0.0), (0.34, 0.01, 0.44))
    for k in range(6):
        p.box("black", (-0.1 + (k % 2) * 0.2, -0.065, 0.14 - (k // 2) * 0.1), (0.07, 0.01, 0.05))
    p.box("cloth_red", (0.1, -0.066, -0.18), (0.08, 0.012, 0.05))
    return p


# ===== Office and lab (GH-10) ==================================================================================
    return p


# ===== Food service (GH-11) ====================================================================================
def _front_outline(r, z_arc, z_low, y, n=8):
    """The outline of an arched front: a half circle of radius r about (0, z_arc) from the right round to the left, then down to z_low. Points at depth y."""
    pts = [(r * math.cos(math.pi * k / n), y, z_arc + r * math.sin(math.pi * k / n)) for k in range(n + 1)]
    if z_low < z_arc:
        pts += [(-r, y, z_low), (r, y, z_low)]
    return pts


def _slab(p, colour, r, z_arc, z_low, y_front, y_back):
    """A flat arched slab (the outline of _front_outline) between depths y_front and y_back."""
    p.loft_rings(colour, [_front_outline(r, z_arc, z_low, y_front), _front_outline(r, z_arc, z_low, y_back)])


def _disc(p, colour, r, cx, cz, y_front, y_back, n=16):
    """A round disc facing -Y (a true circle: Prop.cyl's y axis rings are rounded squares), between depths y_front and y_back."""
    ring = [(cx + r * math.cos(2 * math.pi * k / n), 0.0, cz + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    p.loft_rings(colour, [[(x, y_front, z) for x, _, z in ring], [(x, y_back, z) for x, _, z in ring]])


# ===== Arcade machines (brief: docs/assets/briefs/service-appliances.md) ======================================
SINK = 0.002          # m: a part fixed on a face sinks this far into it


@piece("service", "VendingMachine")
def vending_machine():
    p = Prop("GH_VendingMachine_01")
    p.box("cloth_red", (0, 0, 0.95), (0.85, 0.8, 1.9))
    p.box("glass", (-0.1, -0.405, 1.1), (0.55, 0.01, 1.2))
    p.box("glow_cyan", (-0.1, -0.41, 1.1), (0.5, 0.005, 1.1))
    p.box("black", (0.3, -0.405, 0.8), (0.18, 0.01, 0.5))
    p.box("black", (-0.1, -0.405, 0.2), (0.5, 0.01, 0.2))
    return p


@piece("service", "Cooler")
def cooler():
    p = Prop("GH_Cooler_01")
    p.box("truck_blue", (0, 0, 0.2), (0.7, 0.4, 0.4))
    p.box("paint_white", (0, 0, 0.42), (0.72, 0.42, 0.06))
    for sx in (-1, 1):
        p.box("metal_dark", (sx * 0.38, 0, 0.3), (0.04, 0.12, 0.04))
    return p


# the furniture pieces the asset browser lists are drawn in furniture_home.py and furniture_storage.py
for _group, _name, _id, _fn in furniture_home.HOUSEHOLD + furniture_storage.HOUSEHOLD:
    PIECES[_name] = (furniture_shapes.maker(_id, _fn), _group)


def run():
    names = globals().get("HOUSEHOLD_LIST")
    chosen = [k for k, (fn, g) in PIECES.items() if not names or k in names or g in names]
    x, row, y = 0.0, None, 0.0
    for key in chosen:
        fn, group = PIECES[key]
        if group != row:
            row, x, y = group, 0.0, y + 4.0 if row is not None else 0.0
        prop = fn()
        obj, coll = prop.finish()
        common.export_fbx(coll, f"Assets/Art/Global/Household/{prop.name}.fbx")
        obj.location = (x, y, 0)
        x += max(0.7, obj.dimensions.x + 0.4)
    props_lib.write_interactions()
    print("household done", len(chosen))


if __name__ == "__main__":
    run()
