"""The campground picnic pavilion: timber posts on stone piers, king-post trusses under a shingle roof, a double stone fireplace at the east
end, open on every side. Tables are slots. Sizes and parts: docs/assets/briefs/campground-buildings.md. x = 0 is between the end posts."""
import itertools

import bpy
from mathutils import Vector

import big_building
import big_parts as bp
import building_lamps
import camp_build as cb
import common
import house_caps as hc
import house_parts as hp
import props_lib
from camp_lookout import timber

NAME = "GB_Pavilion_01"
FLOOR = 0.05
SLAB_X, SLAB_Y = (-5.7, 7.0), 3.95
POSTS_X, POST_Y = (-5.2, -1.73, 1.73, 5.2), 3.55
POST = 0.25
PIER, PIER_TOP = 0.45, 0.55
PLATE = (2.62, 2.86)                 # the underside and top of the wall plates
TIE = (2.855, 3.05)
SLOPE, RIDGE = 0.4, 4.69             # the roof deck's fall and its underside at the ridge
EAVE, VERGE = 4.25, (-5.95, 6.75)
DECK = 0.07
BRACE = (2.42, 0.55)                 # where a knee brace leaves its post, how far along the beam it meets it
FIRE_X, FIRE_Y = (5.75, 6.55), 0.85  # the fireplace's two faces and its half width
MOUTH = (0.45, 0.35, 1.05)           # half the width of a firebox, its floor and its head
CHIMNEY_X, CHIMNEY_Y, CHIMNEY_TOP = (5.85, 6.45), 0.5, 5.6
TABLES_X, TABLES_Y = (-3.47, 0.0, 3.47), (-1.37, 1.37)
TABLE = (1.83, 1.52, 0.76)
FIRE, FIRE_OUT, BURNING = "Fire", "Out", "Burning"

C = {"post": "teddy", "brace": "wood_dark", "board": "wood_light", "roof": "roof_green", "trim": "dark_brown", "slab": "stucco",
     "mortar": "grey_suit", "stone": "rock", "stone2": "concrete", "stone3": "dead_wood", "soot": "metal_dark", "iron": "metal_dark"}


def stones():
    return C["mortar"], [C["stone"], C["stone2"], C["stone3"]]


def under(y):
    """The height of the roof deck's underside at y."""
    return RIDGE - SLOPE * abs(y)


def slab(soup):
    """A concrete slab a hand's breadth thick, its edges sloped down into the ground so that nothing catches a foot."""
    (x0, x1), y = SLAB_X, SLAB_Y

    def ring(out, z):
        return [(x0 - out, -y - out, z), (x1 + out, -y - out, z), (x1 + out, y + out, z), (x0 - out, y + out, z)]
    soup.closed_loft([ring(0.15, -0.05), ring(0.15, -0.01), ring(0.0, FLOOR)], C["slab"])


def pier(soup, x, y):
    half = PIER / 2
    faces = dict.fromkeys(("-x", "+x", "-y", "+y"))
    cb.stone_block(soup, (x - half, x + half), (y - half, y + half), (FLOOR, PIER_TOP), stones(), faces)
    soup.box((x - half - 0.03, x + half + 0.03), (y - half - 0.03, y + half + 0.03), (PIER_TOP - 0.004, PIER_TOP + 0.07), C["stone2"])


def posts(soup):
    half = POST / 2
    for x, y in itertools.product(POSTS_X, (-POST_Y, POST_Y)):
        pier(soup, x, y)
        soup.box((x - half, x + half), (y - half, y + half), (PIER_TOP + 0.06, PLATE[0] + 0.02), C["post"])


def braces(soup):
    """Knee braces from each post to the plate both ways it runs, and to the tie beam over it."""
    low, reach = BRACE
    for x, y in itertools.product(POSTS_X, (-POST_Y, POST_Y)):
        for way in (-1, 1):
            if POSTS_X[0] < x + way < POSTS_X[-1]:
                timber(soup, ((x + way * 0.1, y, low), (x + way * reach, y, PLATE[0] + 0.08)), (0.11, 0.12), C["brace"])
        inward = 1 if y < 0 else -1
        timber(soup, ((x, y + inward * 0.1, low), (x, y + inward * (reach + 0.14), TIE[0] + 0.03)), (0.11, 0.12), C["brace"])


def plates(soup):
    for y in (-POST_Y, POST_Y):
        soup.box((POSTS_X[0] - 0.45, POSTS_X[-1] + 0.33), (y - 0.1, y + 0.1), PLATE, C["post"])


def truss(soup, x):
    """The tie beam across, the king post, a rafter up each slope and a strut from the king post's foot to the middle of each."""
    end = POST_Y + 0.22
    soup.box((x - 0.09, x + 0.09), (-end, end), TIE, C["post"])
    soup.box((x - 0.08, x + 0.08), (-0.08, 0.08), (TIE[1] - 0.02, under(0) - 0.2), C["brace"])
    drop = 0.2                                  # from the deck's underside to the rafter's middle, past the purlins
    for way in (-1, 1):
        low = (x, way * (POST_Y + 0.3), under(POST_Y + 0.3) - drop)
        timber(soup, (low, (x, way * 0.01, under(0.01) - drop)), (0.15, 0.17), C["post"])
        timber(soup, ((x, way * 0.04, TIE[1] + 0.06), (x, way * 1.6, under(1.6) - drop)), (0.11, 0.11), C["brace"])


def purlins(soup):
    for way, y in itertools.product((-1, 1), (0.3, 1.5, 2.7, 3.8)):
        z = under(y)                            # up into the deck and down into the rafters, so that neither side shows a gap
        soup.box((VERGE[0] + 0.06, VERGE[1] - 0.06), (way * y - 0.055, way * y + 0.055), (z - 0.115, z + 0.012), C["brace"])


def deck(soup):
    """Boards seen from below, shingle courses on top, on each slope; the ridge cap stops at the chimney."""
    for way in (-1, 1):
        x0, x1 = VERGE
        outline = [(0.0, RIDGE), (way * EAVE, under(EAVE)), (way * EAVE, under(EAVE) + DECK), (0.0, RIDGE + DECK)]

        def paint(normal):
            if normal[2] > 0.5:
                return C["roof"]
            return C["board"] if normal[2] < -0.5 else C["trim"]
        hp.prism_x(soup, outline if way > 0 else outline[::-1], (x0, x1), paint)
        hc.courses_on(soup, ((x0 + 0.03, way * EAVE, under(EAVE) + DECK), (x1 - 0.03, way * EAVE, under(EAVE) + DECK)),
                      ((x0 + 0.03, 0.0, RIDGE + DECK), (x1 - 0.03, 0.0, RIDGE + DECK)), C["roof"], 0.36)
    for x in ((VERGE[0] - 0.02, CHIMNEY_X[0] + 0.02), (CHIMNEY_X[1] - 0.02, VERGE[1] + 0.02)):
        soup.box(x, (-0.1, 0.1), (RIDGE + 0.04, RIDGE + 0.14), C["trim"])


def flashing(soup):
    """The metal collar where the chimney comes through: a sheet lying on each slope round it."""
    x = (CHIMNEY_X[0] - 0.09, CHIMNEY_X[1] + 0.09)
    reach = CHIMNEY_Y + 0.1
    for way in (-1, 1):
        rise = DECK + 0.022
        outline = [(0.0, RIDGE + rise), (way * reach, under(reach) + rise), (way * reach, under(reach) + rise + 0.03),
                   (0.0, RIDGE + rise + 0.03)]
        hp.prism_x(soup, outline if way > 0 else outline[::-1], x, C["iron"])


def fireplace(soup):
    """A hearth slab, two cheeks and a middle wall make a firebox to each side; a lintel course, a cap, the chimney."""
    (x0, x1), y = FIRE_X, FIRE_Y
    wide, foot, head = MOUTH
    both = dict.fromkeys(("-x", "+x", "-y", "+y"))
    cb.stone_block(soup, (x0, x1), (-y, y), (FLOOR, foot), stones(), both)
    for way in (-1, 1):
        inner = {"-y": None, "+y": None, "-x": None, "+x": None, ("+y" if way < 0 else "-y"): C["soot"]}
        cb.stone_block(soup, (x0, x1), tuple(sorted((way * wide, way * y))), (foot, head), stones(), inner)
    middle = (x0 + x1) / 2
    soup.box((middle - 0.05, middle + 0.05), (-wide - 0.01, wide + 0.01), (foot - 0.002, head + 0.002), C["soot"])
    cb.stone_block(soup, (x0, x1), (-y, y), (head, head + 0.4), stones(), {**both, "bottom": C["soot"]})
    soup.box((x0 - 0.08, x1 + 0.08), (-y - 0.08, y + 0.08), (head + 0.396, head + 0.49), C["stone2"])
    cb.stone_block(soup, CHIMNEY_X, (-CHIMNEY_Y, CHIMNEY_Y), (head + 0.48, CHIMNEY_TOP), stones(), both)
    soup.box((CHIMNEY_X[0] - 0.06, CHIMNEY_X[1] + 0.06), (-CHIMNEY_Y - 0.06, CHIMNEY_Y + 0.06), (CHIMNEY_TOP - 0.004, CHIMNEY_TOP + 0.1),
             C["stone2"])
    for face, way in ((x0, -1), (x1, 1)):
        for y_bar in (-0.3, -0.15, 0.0, 0.15, 0.3):       # the grill's bars over the fire
            soup.box(tuple(sorted((middle + way * 0.04, face + way * 0.05))), (y_bar - 0.012, y_bar + 0.012),
                     (foot + 0.3, foot + 0.324), C["iron"])
        soup.box(tuple(sorted((face + way * 0.035, face + way * 0.06))), (-wide - 0.01, wide + 0.01), (foot + 0.297, foot + 0.327), C["iron"])


def fire_places():
    """(the middle of the firebox along x, which side it opens to) of the two."""
    middle = (FIRE_X[0] + FIRE_X[1]) / 2
    return [(middle + way * 0.2, way) for way in (-1, 1)]


def flames(soup):
    for x, _way in fire_places():
        for y, high, radius, colour in ((-0.18, 0.28, 0.08, "food_orange"), (0.0, 0.4, 0.1, "glow_amber"), (0.18, 0.25, 0.07, "food_orange")):
            rings = [[(x + radius * u, y + radius * v, MOUTH[1] + 0.07) for u, v in ((0.7, 0), (0, 1), (-0.7, 0), (0, -1))],
                     [(x + 0.004 * u, y + 0.004 * v, MOUTH[1] + high) for u, v in ((1, 0), (0, 1), (-1, 0), (0, -1))]]
            hp.solid(soup, rings, colour)


def ash(soup):
    for x, _way in fire_places():
        soup.box((x - 0.13, x + 0.13), (-0.34, 0.34), (MOUTH[1] - 0.003, MOUTH[1] + 0.02), "grey_suit")


def logs(soup):
    for x, _way in fire_places():
        for u, lean in ((-0.07, 0.04), (0.07, -0.04)):
            cb.seated_pole(soup, ((x + u - lean, -0.3, MOUTH[1]), (x + u + lean, 0.3, MOUTH[1])), 0.05, "log", "hair_blond", MOUTH[1])


def lamps():
    """The electric lamps: two pendants from the ridge, each between two trusses over an end table, switched at a metal box on a front post."""
    out = building_lamps.Lamps()
    switch = (POSTS_X[1], -POST_Y + POST / 2, FLOOR + 1.2)
    for x in (TABLES_X[0], TABLES_X[-1]):
        out.add("Pavilion", "pendant", (x, 0.0, RIDGE), switch=switch, switch_face="+y", switch_box=True, length=1.72)
    return out


class Pavilion:
    """The slab (the root), the storey (posts, braces, fireplace), the roof (plates, trusses, deck) and the two looks of the fire."""

    def __init__(self):
        self.ground, self.storey, self.roof = bp.Solids(), bp.Solids(), bp.Solids()
        slab(self.ground)
        for part in (posts, braces, fireplace, logs):
            part(self.storey)
        plates(self.roof)
        for x in POSTS_X:
            truss(self.roof, x)
        for part in (purlins, deck, flashing):
            part(self.roof)

    def finish(self):
        coll = common.fresh_collection(NAME)
        common.setup_scene()
        pre = common.name_prefix()

        def thing(name, soup, origin=(0.0, 0.0, 0.0), parent=None, base=(0.0, 0.0, 0.0)):
            points = [Vector(v) - Vector(origin) for v in soup.verts]
            obj = bpy.data.objects.new(pre + name, big_building.Building._mesh(pre + name, points, soup))
            coll.objects.link(obj)
            obj.parent, obj.location = parent, Vector(origin) - Vector(base)
            return obj

        def empty(name, at, parent):
            obj = bpy.data.objects.new(pre + name, None)
            obj.empty_display_size = 0.05
            coll.objects.link(obj)
            obj.parent, obj.location = parent, at
            return obj
        root = thing(NAME, self.ground)
        floor = thing("Storey1", self.storey, (0.0, 0.0, FLOOR), root)
        top = thing("Roof", self.roof, (0.0, 0.0, PLATE[0]), root)
        for k, (obj, label) in enumerate(((floor, "Floor 1"), (top, "Roof"))):
            obj["storey"], obj["storey_name"] = k, label
        for order, (choice, draw) in enumerate(((FIRE_OUT, ash), (BURNING, flames))):
            soup = bp.Solids()
            draw(soup)
            obj = thing(f"{FIRE}_{choice}", soup, (0.0, 0.0, FLOOR), floor, (0.0, 0.0, FLOOR))
            obj["option_group"], obj["option"], obj["option_default"], obj["option_order"] = FIRE, choice, choice == FIRE_OUT, order
        emitters = {}
        for n, (x, way) in enumerate(fire_places(), 1):
            at = (round(x + way * 0.15, 4), 0.0, MOUTH[1] + 0.25)
            common_fields = {"position": list(at), "when": "on", "option": [FIRE, BURNING]}
            emitters[f"Light_Fire{n}"] = {"kind": "light", "colour": "flame", "range": 4, "intensity": 0.1, "flicker": True,
                                          "shape": "point", **common_fields}
            emitters[f"Sound_Crackle{n}"] = {"kind": "sound", "event": "fire_crackle", "loop": True, "loudness": 0.15, **common_fields}
            for key in (f"Light_Fire{n}", f"Sound_Crackle{n}"):
                empty(key, at, root)
        places = {}
        for n, (x, y) in enumerate(itertools.product(TABLES_X, TABLES_Y), 1):
            empty(f"Slot_PicnicTable{n}", (x, y, FLOOR), root)
            places[f"PicnicTable{n}"] = {"position": [x, y, FLOOR], "size": list(TABLE), "facing": 0}
        props_lib.INTERACTIONS[NAME] = {"parts": {}, "slots": places, "emitters": emitters}
        lamps().place(coll, root, props_lib.INTERACTIONS[NAME], ceiling=top)
        return root, coll


def build():
    return Pavilion()


if __name__ == "__main__":
    if common.wanted(NAME):
        _, built = build().finish()
        common.export_fbx(built, f"Assets/Art/Global/Buildings/Camp/{NAME}.fbx")
    props_lib.write_interactions()
    print("camp pavilion done")
