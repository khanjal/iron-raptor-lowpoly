"""A harbor to look at from an office, far pieces: a container ship and the crane that empties it, stacks of containers, a cruise ship, a fishing boat, a lighthouse, a harbor light, a breakwater, a buoy, a fish hall.

Run:  blender --python art/scripts/harbor_things.py
Sizes and parts are in docs/assets/briefs/harbor-things.md. Front and bow at -Y, the origin in the middle on the ground or at the waterline; one mesh each, nothing moves.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from boat_kit import hull, lamps_of_way
from park_kit import BLUE, GREY, RED, SIDES, WHITE, WOOD, YELLOW, box, pair
from river_things import side_panes, spans

PIECES, piece = lib.registry()
DARK, STEEL, BLACK, CASE, PANE, LIT, GLASS = "metal_dark", "metal_galv", "black", "office_dark", "curtain_dark", "glow_warm", "glass"
NAVY, KEEL, CONCRETE, ROCK, ORANGE = "navy", "barn_red", "concrete", "rock", "food_orange"
PALE, CORE = "cream", "fabric_grey"
LOADS = ("rust", "siding_blue", "tractor_green", "basket_orange", CORE, "trailer_teal", PALE)
LONG, WIDE, TALL = 12.19, 2.44, 2.59                                                       # a container of 40 ft


def any_of(k, j=0):
    """A colour for container `k` of pile `j`: no two next to each other are the same."""
    return LOADS[(k * 3 + j * 5) % len(LOADS)]


# ===== Ships ========================================================================================================

def rake(p, colours, front, back, top):
    """Pulls the bow of a hull that has just been made back at the waterline: everything before `front` by up to `back` m, less towards the deck, `top` m up."""
    groups = [p._bm(colour).verts for colour in colours]
    tip = min(v.co.y for verts in groups for v in verts)
    for verts in groups:
        for v in verts:
            if v.co.y < front:
                v.co.y += back * max(0.0, 1 - v.co.z / top) * (front - v.co.y) / (front - tip)


def bay_of_containers(p, bay, y):
    """One bay on the ship's deck: a hatch, and on it three or five piles, each two rows of containers in one or two colours."""
    wide, foot = (10.5, 10.0) if bay == 0 else (13.0, 9.0)                                   # the deck rises to the bow
    box(p, CASE, (-wide, wide), (y - LONG / 2 + 0.2, y + LONG / 2 - 0.2), (8.5, foot + 0.05))
    for k in range(1, 4) if bay == 0 else range(5):
        x = -10.4 + 5.2 * k
        tiers = 2 + (bay * 2 + k * 3 + bay * k) % 3 + (1 if bay > 2 else 0)
        low = 2 if tiers > 3 else 1
        for a, b, j in ((0.0, low, bay), (low, tiers, bay + 3)):
            box(p, any_of(k, j), (x - 2.55, x + 2.55), (y - LONG / 2, y + LONG / 2), (foot + TALL * a - 0.1 * (a > 0), foot + TALL * b - 0.1))


def house_floor(p, k):
    """Floor `k` of the ship's house: a block with windows to the bow and the sides; the fifth is the bridge with its wings and one band of glass."""
    bridge = k == 4
    wide, front, low = 13.9 if bridge else 11.5, 58.0 + 0.3 * k, 8.5 + 3.2 * k
    box(p, WHITE, (-wide, wide), (front, 70.0 - 0.6 * k), (low, low + 3.22))
    if k:
        for x0, x1 in spans(-wide + 0.8, wide - 0.8, 1 if bridge else 6, 1.2):
            box(p, PANE, (x0, x1), (front - 0.12, front + 0.05), (low + 1.4, low + (2.9 if bridge else 2.5)))
        side_panes(p, wide, ((60.5, 65.5),), (low + 1.4, low + 2.5))


@piece("ContainerShip")
def container_ship():
    """A container ship 170 m long, the kind that serves smaller ports: a dark hull with a red keel, nine bays of containers stacked two to five high, the white house with the bridge and the funnel at the stern, two masts."""
    p = lib.Prop("GV_ContainerShipFar_01")
    hull(p, (KEEL, NAVY, CASE), ((-85.0, 0.5, 13.0), (-80.0, 5.5, 12.6), (-70.0, 10.5, 11.0), (-58.0, 13.2, 9.0), (-50.0, 13.8, 8.6), (70.0, 13.8, 8.6), (82.0, 12.5, 9.0), (85.0, 11.5, 9.2)), flare=0.16, boot=1.6, rail=1.0, wall=0.5)
    rake(p, (KEEL, NAVY, CASE), -58.0, 6.0, 14.0)
    for bay in range(9):
        bay_of_containers(p, bay, -57.0 + 13.0 * bay)
    for k in range(5):
        house_floor(p, k)
    lib.skin(p, NAVY, [[(x, y, z) for y, z in ((70.5, 9.0), (77.0, 9.0), (76.0, 27.0), (72.5, 27.0))] for x in (-2.6, 2.6)])           # the funnel
    lib.skin(p, BLACK, [[(x, y, z) for y, z in ((72.4, 26.95), (76.1, 26.95), (75.9, 28.6), (73.2, 28.6))] for x in (-2.3, 2.3)])
    box(p, CASE, (-9.0, 9.0), (69.0, 79.0), (8.55, 12.0))
    for y, low, top in ((-74.0, 12.0, 24.0), (62.0, 24.3, 33.0)):
        lib.rod(p, WHITE, (0.0, y, low - 0.6), (0.0, y, top), 0.45, n=5)
        box(p, WHITE, (-2.2, 2.2), (y - 0.25, y + 0.25), (top - 3.2, top - 2.7))
    for s in SIDES:
        box(p, ORANGE, pair(s, 11.6, 13.4), (60.5, 68.0), (12.4, 14.6))                    # lifeboats
        box(p, CASE, pair(s, 11.4, 13.2), (62.0, 66.5), (11.9, 12.5))
    lamps_of_way(p, 13.9, 59.8, 23.0, 0.6)
    return p


def balcony_deck(p, z, front, back):
    """One deck of cabins: a floor that stands out, glass set back behind it, a parapet round the front and the sides, and walls between the balconies."""
    box(p, PANE, (-13.1, 13.1), (front + 1.2, back - 1.2), (z + 0.1, z + 3.0))
    box(p, WHITE, (-13.4, 13.4), (front + 0.9, back - 0.9), (z + 2.98, z + 3.06))            # its roof, where the next deck is shorter
    box(p, WHITE, (-14.3, 14.3), (front, back), (z - 0.1, z + 0.35))
    box(p, WHITE, (-14.3, 14.3), (front, front + 0.3), (z + 0.3, z + 1.4))
    for s in SIDES:
        box(p, WHITE, pair(s, 14.1, 14.3), (front + 6.0, back), (z + 0.3, z + 1.3))
        for y in range(round(front) + 12, round(back) - 4, 16):
            box(p, WHITE, pair(s, 13.0, 14.2), (y - 0.25, y + 0.25), (z + 0.3, z + 2.95))


@piece("CruiseShip")
def cruise_ship():
    """A cruise ship 200 m long: a white hull with a raked bow, five decks of balconies above a row of lifeboats, a bridge with wings, a pool on the top deck, and a blue funnel."""
    p = lib.Prop("GV_CruiseShipFar_01")
    hull(p, (NAVY, WHITE, WOOD), ((-100.0, 0.5, 15.0), (-94.0, 5.0, 14.6), (-83.0, 10.5, 14.0), (-68.0, 14.0, 13.4), (90.0, 14.0, 13.4), (98.0, 12.0, 13.4), (100.0, 10.5, 13.4)), flare=0.16, boot=1.2, rail=1.1, wall=0.4)
    rake(p, (NAVY, WHITE, WOOD), -68.0, 9.0, 16.1)
    for s in SIDES:
        for z in (6.2, 9.6):
            x = 14.0 * (0.88 + 0.12 * (z + 0.9 - 1.2) / 13.3) + 0.04                       # the hull leans out: this wide at the top of a window
            for a, b in spans(-62.0, 90.0, 8, 2.5):
                box(p, PANE, pair(s, x - 0.7, x), (a, b), (z, z + 0.9))
        for a, b in spans(-45.0, 62.0, 8, 4.0):
            box(p, ORANGE, pair(s, 12.5, 15.0), (a, b), (14.6, 17.2))
    box(p, WHITE, (-12.6, 12.6), (-62.0, 88.0), (13.3, 18.2))
    for k in range(5):
        balcony_deck(p, 18.1 + 3.0 * k, -64.0 + 3.0 * k, 90.0 - 3.5 * k)
    top = 33.1
    box(p, WHITE, (-14.3, 14.3), (-50.0, 74.0), (top - 0.1, top + 0.4))
    box(p, WHITE, (-15.8, 15.8), (-61.0, -55.0), (20.9, 24.2))                             # the bridge with its wings
    box(p, PANE, (-15.6, 15.6), (-61.15, -60.9), (22.3, 23.6))
    box(p, "water_blue", (-4.6, 4.6), (-12.1, 4.1), (top + 0.3, top + 0.46))
    lib.frame(p, WOOD, [(-9.0, -15.0), (9.0, -15.0), (9.0, 7.0), (-9.0, 7.0)], [(-4.5, -12.0), (4.5, -12.0), (4.5, 4.0), (-4.5, 4.0)], top + 0.3, top + 0.7)
    for y0, y1, wide, high in ((-46.0, -26.0, 9.5, 3.4), (20.0, 40.0, 10.5, 3.6)):
        box(p, GLASS, (-wide, wide), (y0, y1), (top + 0.3, top + high))
        box(p, WHITE, (-wide - 0.6, wide + 0.6), (y0 - 0.6, y1 + 0.6), (top + high - 0.05, top + high + 0.5))
    lib.skin(p, BLUE, [[(x, y, top + z) for y, z in ((44.0, 0.3), (60.0, 0.3), (62.5, 11.0), (52.0, 11.0))] for x in (-4.5, 4.5)])
    lib.skin(p, BLACK, [[(x, y, top + z) for y, z in ((52.6, 10.9), (62.1, 10.9), (62.5, 12.6), (53.6, 12.6))] for x in (-3.9, 3.9)])
    lib.rod(p, WHITE, (0.0, -40.0, top + 3.6), (0.0, -38.0, top + 12.0), 0.5, n=5)
    box(p, WHITE, (-3.5, 3.5), (-39.2, -38.4), (top + 8.6, top + 9.2))
    lamps_of_way(p, 15.9, -58.0, 23.0, 0.6)
    return p


@piece("FishingBoat")
def fishing_boat():
    """A trawler 20 m long: high bow, wheelhouse forward, a yellow frame over the stern with two doors for the net, the net rolled on a drum, and a mast with a boom."""
    p = lib.Prop("GV_FishingBoatFar_01")
    hull(p, (KEEL, BLUE, WOOD), ((-10.0, 0.3, 2.9), (-8.6, 1.7, 2.6), (-6.0, 2.7, 2.1), (-3.0, 3.1, 1.6), (8.0, 3.0, 1.3), (10.0, 2.6, 1.4)), flare=0.16, boot=0.35, rail=0.8, wall=0.24)
    rake(p, (KEEL, BLUE, WOOD), -6.0, 1.2, 3.7)
    box(p, WHITE, (-2.2, 2.2), (-5.4, -0.6), (1.3, 4.0))
    lib.skin(p, WHITE, [[(x, y, z) for y, z in ((-5.6, 3.95), (-1.2, 3.95), (-1.2, 6.2), (-5.0, 6.2))] for x in (-1.9, 1.9)])
    lib.skin(p, PANE, [[(x, y, z) for y, z in ((-5.45, 4.83), (-5.15, 5.93), (-5.07, 5.91), (-5.37, 4.81))] for x in (-1.7, 1.7)])
    side_panes(p, 1.9, ((-4.9, -3.4), (-3.1, -1.6)), (4.9, 5.9))
    box(p, WHITE, (-2.1, 2.1), (-5.3, -0.9), (6.18, 6.34))
    for y in (-4.3, -2.2):
        for s in SIDES:
            box(p, PANE, pair(s, 2.15, 2.23), (y - 0.35, y + 0.35), (2.7, 3.4))
    for s in SIDES:                                                                        # the frame over the stern
        lib.sweep(p, YELLOW, [(s * 2.5, 8.9, 1.2), (s * 2.3, 9.1, 5.4)], 0.16, n=4)
        lib.rod(p, YELLOW, (s * 2.4, 6.9, 1.2), (s * 2.32, 9.0, 4.9), 0.1, n=4)
        box(p, "rust", pair(s, 1.1, 2.1), (9.35, 9.5), (2.6, 4.3))
        lib.rod(p, DARK, (s * 1.6, 9.42, 4.25), (s * 1.6, 9.12, 5.4), 0.04, n=3)
    lib.rod(p, YELLOW, (-2.5, 9.1, 5.4), (2.5, 9.1, 5.4), 0.16, n=4)
    lib.lathe(p, "trailer_teal", [(-1.5, 0.8), (1.5, 0.8)], centre=(5.2, 2.3), axis="x", n=8)     # the net on its drum
    for s in SIDES:
        lib.lathe(p, DARK, sorted([(s * 1.5, 1.0), (s * 1.62, 1.0)]), centre=(5.2, 2.3), axis="x", n=8)
        lib.rod(p, DARK, (s * 1.75, 5.2, 1.2), (s * 1.75, 5.2, 2.3), 0.1, n=4)
        lib.rod(p, DARK, (s * 1.55, 5.2, 2.3), (s * 1.84, 5.2, 2.3), 0.09, n=4)
    lib.rod(p, YELLOW, (0.0, -0.3, 1.25), (0.0, -0.3, 10.3), 0.14, n=5)
    lib.rod(p, YELLOW, (0.0, -0.3, 4.6), (0.0, 6.2, 6.9), 0.1, n=4)
    lib.rod(p, DARK, (0.0, -0.3, 9.1), (0.0, 6.2, 6.9), 0.025, n=3)
    lib.rod(p, DARK, (0.0, -0.3, 10.2), (0.0, -9.95, 3.66), 0.025, n=3)
    box(p, LIT, (-0.5, 0.5), (-0.25, 0.0), (7.4, 7.65))
    for x, y, colour in ((-1.2, 1.2, YELLOW), (-0.3, 1.3, WHITE), (1.0, 1.6, RED)):        # boxes for the fish
        box(p, colour, (x - 0.4, x + 0.4), (y - 0.3, y + 0.3), (1.35, 1.95))
    lamps_of_way(p, 1.95, -3.3, 6.05)
    return p


# ===== On the quay ==================================================================================================

def trolley(p, beam):
    """What runs along under the beam: the trolley, the cab, and on four ropes the lifting frame with a container."""
    at = -33.0
    box(p, CASE, (-3.9, 3.9), (at - 3.0, at + 3.0), (beam - 0.9, beam + 0.05))
    box(p, WHITE, (3.9, 6.1), (at + 0.6, at + 3.6), (beam - 3.6, beam - 0.4))
    box(p, PANE, (4.1, 5.9), (at + 0.5, at + 0.7), (beam - 3.2, beam - 1.2))
    box(p, CASE, (3.0, 4.6), (at + 1.0, at + 3.0), (beam - 0.8, beam - 0.2))
    for x in (-3.0, 3.0):
        for y in (at - 0.8, at + 0.8):
            lib.rod(p, BLACK, (x, y, 27.8), (x, y, beam - 0.8), 0.06, n=3)
    box(p, YELLOW, (-LONG / 2 - 0.1, LONG / 2 + 0.1), (at - WIDE / 2 - 0.1, at + WIDE / 2 + 0.1), (27.25, 27.9))
    box(p, "rust", (-LONG / 2, LONG / 2), (at - WIDE / 2, at + WIDE / 2), (27.3 - TALL, 27.32))


@piece("ContainerCrane")
def container_crane():
    """A container crane at the edge of a quay: two pairs of legs on rails 30 m apart, its front legs near the water at -Y, a beam 38 m up in the air that reaches 42 m out over a ship and 14 m back, a mast 61 m high with its stays, the machine house, and a cab with the lifting frame under it."""
    p = lib.Prop("GB_ContainerCraneFar_01")
    front, back, beam, tip, tail = -15.0, 15.0, 38.0, -57.0, 29.0
    for s in SIDES:
        x = s * 9.0
        for y in (front, back):
            box(p, BLUE, pair(s, 8.2, 9.8), (y - 0.9, y + 0.9), (1.9, beam + 4.3))
            box(p, CASE, pair(s, 5.6, 10.6), (y - 1.1, y + 1.1), (0.5, 2.0))
            for k in range(3):
                lib.lathe(p, BLACK, [(y - 0.35, 0.5), (y + 0.35, 0.5)], centre=(x + s * (1.0 - 1.9 * k), 0.435), axis="y", n=6)
        box(p, BLUE, pair(s, 8.3, 9.7), (front, back), (14.0, 15.6))
        lib.rod(p, BLUE, (x, front + 0.5, 15.0), (x, back - 0.5, beam - 1.0), 0.6, n=4)
        box(p, BLUE, pair(s, 2.6, 3.8), (tip, tail), (beam, beam + 2.4))                    # the beam: two box girders
        lib.rod(p, BLUE, (s * 8.7, front, beam + 3.9), (s * 2.6, front, 60.0), 0.75, n=4)
        lib.rod(p, BLUE, (s * 2.7, front, 59.6), (s * 3.2, back, beam + 4.2), 0.4, n=4)
        for y in (-34.0, tip + 3.0):
            lib.rod(p, BLUE, (s * 2.7, front, 59.8), (s * 3.2, y, beam + 2.3), 0.28, n=4)
    for y in (front, back):
        box(p, BLUE, (-9.6, 9.6), (y - 0.8, y + 0.8), (beam + 2.35, beam + 4.4))                   # over the girders, so that the trolley can pass
        box(p, BLUE, (-9.0, 9.0), (y - 0.5, y + 0.5), (14.1, 15.5))
    box(p, BLUE, (-3.4, 3.4), (front - 0.8, front + 0.8), (59.0, 61.0))
    box(p, BLUE, (-3.7, 3.7), (tip - 0.3, tip + 0.9), (beam + 0.1, beam + 2.3))
    box(p, BLUE, (-3.7, 3.7), (tail - 0.9, tail + 0.3), (beam + 0.1, beam + 2.3))
    box(p, WHITE, (-4.6, 4.6), (16.5, 27.5), (beam + 2.3, beam + 7.6))                      # the machine house
    box(p, GREY, (-4.9, 4.9), (16.2, 27.8), (beam + 7.5, beam + 8.0))
    trolley(p, beam)
    for k in range(6):                                                                      # the stair tower on the back right leg
        z = 6.0 * k
        foot = max(z, 0.1)
        up, down = (11.0, 13.6) if k % 2 else (13.6, 11.0)
        lib.rod(p, YELLOW, (up, back, foot), (down, back, z + 6.0), 0.16, n=3)
        box(p, YELLOW, (9.7, 13.9), (back - 0.5, back + 0.5), (z + 5.9, z + 6.05))
    for y in (tip + 0.3, front):
        box(p, "glow_red", (-0.4, 0.4), (y - 0.4, y + 0.4), (beam + 2.25, beam + 3.0) if y < front else (60.9, 61.7))
    return p


@piece("ContainerYard")
def container_yard():
    """Part of a container yard, 26 x 16 m: two blocks end to end, each six containers wide and one to four high."""
    p = lib.Prop("GR_ContainerYardFar_01")
    for j, s in enumerate(SIDES):
        for k in range(6):
            y = -6.5 + 2.6 * k
            tiers = 1 + (k * 2 + j * 3 + k * j) % 4
            for n in range(tiers):
                shift = 0.04 * ((n + k) % 2)
                box(p, any_of(n + k * 2, j + n), pair(s, 0.3 + shift, 0.3 + LONG + shift), (y - WIDE / 2 + shift / 2, y + WIDE / 2 - shift / 2), (TALL * n, TALL * (n + 1) + 0.01 - 0.03 * (n == tiers - 1)))
    return p


@piece("FishHall")
def fish_hall():
    """A low hall by the water where the catch is sold: pale walls, a long red roof, six wide gates on the water side, a canopy over them, and a row of small windows high up."""
    p = lib.Prop("GB_FishHallFar_01")
    half, deep, high = 19.0, 7.5, 5.4
    box(p, PALE, (-half, half), (-deep, deep), (0.0, high))
    eave, top = deep + 0.8, high + 3.6
    lib.skin(p, KEEL, [[(x, y, z) for y, z in ((-eave, high - 0.25), (0.0, top - 0.25), (eave, high - 0.25), (eave, high), (0.0, top), (-eave, high))] for x in (-half - 0.6, half + 0.6)])
    lib.skin(p, PALE, [[(x, y, z) for y, z in ((-deep, high - 0.02), (deep, high - 0.02), (deep, high + 0.1), (0.0, top - 0.24), (-deep, high + 0.1))] for x in (-half, half)])
    for s in SIDES:
        box(p, CASE, pair(s, half - 0.02, half + 0.08), (-1.6, 1.6), (0.0, 3.0))
        box(p, "glow_warm", pair(s, half - 0.02, half + 0.16), (-0.5, 0.5), (high + 0.8, high + 1.5))
    for k in range(6):
        x = -15.5 + 6.2 * k
        box(p, BLUE, (x - 2.0, x + 2.0), (-deep - 0.08, -deep + 0.02), (0.0, 3.4))
        box(p, WHITE, (x - 0.06, x + 0.06), (-deep - 0.11, -deep), (0.05, 3.3))
        box(p, PANE, (x - 1.6, x + 1.6), (-deep - 0.15, -deep + 0.02), (4.25, 4.95))
        box(p, PANE, (x - 1.2, x + 1.2), (deep - 0.02, deep + 0.15), (2.0, 3.4))
        box(p, STEEL, (x - 3.2, x - 3.0), (-deep - 2.6, -deep - 2.4), (0.0, 3.75))
    box(p, STEEL, (half - 0.5, half - 0.3), (-deep - 2.6, -deep - 2.4), (0.0, 3.75))
    box(p, GREY, (-half + 0.1, half - 0.1), (-deep - 2.8, -deep + 0.02), (3.7, 3.9))
    for x, n in ((-12.6, 3), (-6.0, 2), (6.4, 4), (12.6, 2)):                              # boxes on the quay before it
        for i in range(n):
            box(p, (YELLOW, WHITE, RED)[i % 3], (x - 0.5, x + 0.5), (-deep - 1.5, -deep - 0.8), (0.42 * i, 0.42 * (i + 1)))
    return p


# ===== Lights and stones ============================================================================================

def on_wall(p, colour, out, half, heights, side):
    """A door or a window in the front (`side` -1) or the back (1) of a tower that gets narrower: as wide as 2 x `half`, a few cm before the wall, and leaning as it does. `out` tells how far the wall is from the middle at a height."""
    low, high = heights
    lib.skin(p, colour, [[(x, side * y, z) for y, z in ((out(low) + 0.05, low), (out(high) + 0.05, high), (out(high) - 0.1, high), (out(low) - 0.1, low))] for x in (-half, half)])


def lantern_room(p, z, r, roof, lamp, way_in=False):
    """The top of a light: a gallery with a rail (open at the front for a `way_in`), the room of clear glass with its lamp on a foot, and a cap."""
    n, turn = 8, pi / 8                                                                    # a flat side to the front
    lib.lathe(p, CASE, [(z, r * 1.5), (z + 0.35, r * 1.7)], n=n, phase=turn)
    ring = [(r * 1.6 * cos(2 * pi * k / n + turn), r * 1.6 * sin(2 * pi * k / n + turn), z + 0.3) for k in range(6, 14)]
    lib.sweep(p, DARK, [(x, y, h + 1.0) for x, y, h in ring], 0.05, n=3, closed=not way_in)
    for x, y, h in ring:
        lib.rod(p, DARK, (x, y, h - 0.02), (x, y, h + 1.0), 0.05, n=3)
    lib.lathe(p, "clear_glass", [(z + 0.3, r), (z + 0.3 + 1.6 * r, r)], n=n, phase=turn)
    lib.lathe(p, CASE, [(z + 0.33, r * 0.3), (z + 0.7, r * 0.3)], n=6)
    lib.lathe(p, lamp, [(z + 0.68, r * 0.36), (z + 1.3 * r, r * 0.36)], n=6)
    for k in range(n):
        a = 2 * pi * k / n + turn
        lib.rod(p, roof, (r * 1.01 * cos(a), r * 1.01 * sin(a), z + 0.3), (r * 1.01 * cos(a), r * 1.01 * sin(a), z + 0.35 + 1.6 * r), 0.06, n=3)
    lib.lathe(p, roof, [(z + 0.28 + 1.6 * r, r * 1.25), (z + 0.5 + 1.6 * r, r * 1.2), (z + 0.4 + 2.5 * r, r * 0.25), (z + 0.9 + 2.6 * r, 0.05)], n=n, phase=turn)


@piece("Lighthouse")
def lighthouse():
    """A lighthouse 26 m high on a round base of stone: a white tower with two red bands that gets narrower to the top, a door with steps, four small windows, a gallery, and a lit lantern."""
    p = lib.Prop("GB_LighthouseFar_01")
    n = 12
    lib.lathe(p, ROCK, [(0.0, 6.2), (1.5, 5.8)], n=n)

    def wide(z):
        return 3.7 - 1.5 * (z - 1.5) / 19.5

    def out(z):
        return wide(z) * cos(pi / n)
    for colour, a, b in ((WHITE, 1.45, 6.5), (RED, 6.5, 10.5), (WHITE, 10.5, 14.5), (RED, 14.5, 18.0), (WHITE, 18.0, 21.0)):
        lib.lathe(p, colour, [(a, wide(a)), (b, wide(b))], n=n, phase=pi / n)                   # a flat side to the front
    lantern_room(p, 20.95, 1.65, RED, LIT)
    on_wall(p, CASE, out, 0.7, (1.5, 3.9), -1)
    for k in range(4):
        box(p, CONCRETE, (-1.1, 1.1), (-8.0 + 0.4 * k, -5.5), (0.3 * k, 0.3 * (k + 1)))
    for z, side in ((8.2, -1), (12.2, 1), (16.0, -1), (5.2, 1)):
        on_wall(p, PANE, out, 0.35, (z - 0.6, z + 0.6), side)
    return p


@piece("HarborLight")
def harbor_light():
    """The small light at the end of a breakwater, 9 m high: a red tower on a round foot, a door, a ladder, a gallery, and a white lamp behind clear glass. In green it marks the other side of the way in."""
    p = lib.Prop("GB_HarborLightFar_01")
    lib.lathe(p, CONCRETE, [(0.0, 2.4), (0.9, 2.2)], n=10)
    lib.lathe(p, RED, [(0.85, 1.05), (5.6, 0.8)], n=10)
    lantern_room(p, 5.55, 0.8, RED, "glow_white", way_in=True)
    on_wall(p, CASE, lambda z: (1.05 - 0.25 * (z - 0.85) / 4.75) * cos(pi / 10), 0.28, (0.89, 2.7), 1)
    for x in (-0.22, 0.22):                                                                # the ladder goes up to the gallery's edge, where the rail is open
        lib.rod(p, DARK, (x, -1.27, 0.88), (x, -1.27, 6.85), 0.03, n=3)
        lib.rod(p, DARK, (x, -1.27, 3.2), (x, -0.85, 3.2), 0.025, n=3)
    for k in range(11):
        lib.rod(p, DARK, (-0.22, -1.27, 1.3 + 0.5 * k), (0.22, -1.27, 1.3 + 0.5 * k), 0.025, n=3)
    return p


@piece("Breakwater")
def breakwater():
    """Thirty meters of a breakwater, to set end to end: a concrete path on top, and large stones heaped against both sides down into the water. The sea is at -Y, where the path has a low wall."""
    p = lib.Prop("GR_BreakwaterFar_01")
    half = 15.0
    lib.skin(p, CORE, [[(x, y, z) for y, z in ((-5.6, 0.0), (5.0, 0.0), (2.2, 2.3), (-2.2, 2.3))] for x in (-half + 0.05, half - 0.05)])
    box(p, CONCRETE, (-half, half), (-2.2, 2.2), (2.2, 2.7))
    box(p, CONCRETE, (-half, half), (-2.2, -1.6), (2.65, 3.6))
    tints = (ROCK, "siding_grey", "wood_grey")                                                # used for nothing else, so that a paint changes all
    for row, (y, z, size) in enumerate(((-5.8, 0.0, 2.0), (-4.3, 0.8, 1.9), (-3.0, 1.6, 1.6), (5.3, 0.0, 1.9), (4.0, 0.8, 1.8), (2.9, 1.5, 1.5))):
        n = 7
        for k in range(n):
            x = -half + 2 * half * (k + 0.5 + 0.22 * (row % 2) - 0.11) / n
            turn, r = (k * 2.4 + row * 1.7) % pi, size * (0.9 + 0.25 * ((k * 7 + row * 3) % 5) / 4)
            low = max(0.0, z - r * 0.55)
            rings = [[(x + r * f * cos(turn + 2 * pi * j / 5 + e), y + r * f * 0.9 * sin(turn + 2 * pi * j / 5 + e), h) for j in range(5)] for f, h, e in ((0.95, low, 0.0), (1.0, z + r * 0.35, 0.25), (0.6, z + r * 0.8, 0.4))]
            lib.skin(p, tints[(k + row) % 3], rings)
    return p


@piece("Buoy")
def buoy():
    """A buoy that marks the way into a harbor: a round float 2.6 m across, a red tower of four legs with a board shaped like a can, and a lamp 4 m above the water."""
    p = lib.Prop("GR_BuoyFar_01")
    lib.lathe(p, RED, [(0.0, 1.22), (0.25, 1.3), (0.75, 1.3), (0.95, 1.05)], n=10)
    for x in SIDES:
        for y in SIDES:
            lib.rod(p, RED, (0.62 * x, 0.62 * y, 0.9), (0.3 * x, 0.3 * y, 3.5), 0.05, n=4)
    for z in (1.9, 2.5):
        w = 0.62 - 0.32 * (z - 0.9) / 2.6
        lib.sweep(p, RED, [(-w, -w, z), (w, -w, z), (w, w, z), (-w, w, z)], 0.035, n=3, closed=True)
    lib.lathe(p, RED, [(2.55, 0.46), (3.45, 0.46)], n=8)
    box(p, CASE, (-0.4, 0.4), (-0.4, 0.4), (3.43, 3.53))
    lib.lathe(p, "glow_red", [(3.5, 0.13), (3.95, 0.13), (4.1, 0.05)], n=6)
    lib.sweep(p, STEEL, [(0.9, 0.0, 0.9), (1.0, 0.0, 1.15), (1.12, 0.0, 0.85)], 0.05, n=4)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
