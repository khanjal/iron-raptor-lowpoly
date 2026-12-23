"""The campground washhouse: a walker 1 m wide gets into every stall and shower, the doors are wide and swing free, there is room to pass an
open one, and nothing of the stalls shows from outside (brief: docs/assets/briefs/campground-buildings.md)."""
import functools
import itertools
import json
import math
import unittest

from tests import building_checks as checks
from tests import house_checks
from tests import inworkers
from tests import test_big_buildings as big
from tests import test_nature
from tests import test_paints
from tests import walk
from tests.test_camp_cabin import capsule, looked
from tests.test_camp_lookout import bucketed, inside, overlaps
from tests.test_outdoor_doors import MODELS

MODEL = "GB_Bathhouse_01"
FLOOR = 0.05
HALF_W, HALF_D, WALL = 6.7, 3.8, 0.15
FRONT, LEAF, JAMB = 4.79, 1.25, 0.13
STARTS = (-1.05, 0.51, 2.07)             # where the stalls begin along y
SHOWERS = ((0.61, 2.08), (2.18, 3.65))
ENTRANCE = 4.15
HALVES = (("Men", -1), ("Women", 1))
STALL_DOORS = [(f"Door{who}{n}", way, a) for who, way in HALVES for n, a in enumerate(STARTS, 1)]
STEP_MAX = 0.2
FIXTURES = {"Toilet": "GH_Toilet_01", "Basin": "GH_Sink_Bath_01", "Mirror": "GH_Mirror_01", "Bench": "GH_Bench_01"}
# what each fixture's back stands against: (axis, the wall's face, for the women's half)
WALLS = {"Toilet": (0, HALF_W - WALL), "Basin": (0, 0.85), "Mirror": (0, 0.85), "Bench": (1, WALL - HALF_D)}
PORCH_MIDDLE, POSTS = -5.36, (2.55, 5.75)
FIGURE_HALF = {"Men": 0.09, "Women": 0.13}          # the plaques' figures: trousers, a skirt


def places():
    """{name: (x, y, z)} of where the walker should get to."""
    out = {"utility": (0.0, 0.0, FLOOR)}
    for who, way in HALVES:
        out[f"{who} hall"] = (way * 3.4, -2.0, FLOOR)
        for n, a in enumerate(STARTS, 1):
            out[f"Door{who}{n}"] = (way * 5.6, a + 0.76, FLOOR)
        for n, (a, b) in enumerate(SHOWERS, 1):
            out[f"{who} shower {n}"] = (way * 1.6, (a + b) / 2, FLOOR)
    return out


def reached():
    """{the door left shut, "" none: the places the walker gets to from the porch}."""
    house = big.loaded(MODEL)
    out = {}
    with capsule():
        still = walk.Grid(house.body).plus([]).index()
        for shut in ("", *[door for door, _, _ in STALL_DOORS]):
            grid = still.plus(house.triangles(lambda role, shut=shut: role != shut)[len(house.body):])
            found = grid.flood((0.0, -4.6, FLOOR))
            out[shut] = {name for name, at in places().items() if grid.reaches(found, at, level=walk.ON_FLOOR)}
    return out


def openings():
    """{doorway: (axis, line, thick, from, to, floor, head)}: 1.2 wide, at the middle of its frame."""
    out = {f"{who} entrance": ("x", WALL / 2 - HALF_D, WALL, way * ENTRANCE - 0.6, way * ENTRANCE + 0.6, FLOOR, 2.2)
           for who, way in HALVES}
    out["utility"] = ("x", HALF_D - WALL / 2, WALL, -0.6, 0.6, FLOOR, 2.2)
    for door, way, a in STALL_DOORS:
        middle = a + JAMB + 0.04 + 0.6
        out[door] = ("y", way * (FRONT + 0.02), 0.04, middle - 0.6, middle + 0.6, FLOOR, 2.2)
    return out


def doorways():
    """{doorway: whether it is clear somewhere within 8 cm of its middle}, every leaf open."""
    near = checks.bucketed(big.loaded(MODEL).triangles(lambda role: True))
    return {name: any(not checks._block(near, (axis, line, thick, low + k / 100, high + k / 100, floor, head)) for k in range(-8, 9))
            for name, (axis, line, thick, low, high, floor, head) in openings().items()}


def leaf_boxes(door, way):
    """The leaf and its handle as boxes from the hinge: what has to swing free."""
    if door == "DoorUtility":
        return (((0.011, 1.279), (-0.045, 0.0), (0.006, 2.23)),)
    leaf, handle = (0.004, 0.034), (-0.028, 0.062)
    if way < 0:
        leaf, handle = (-0.034, -0.004), (-0.062, 0.028)
    return ((leaf, (0.0, LEAF), (0.27, 1.93)), (handle, (1.12, 1.17), (0.98, 1.04)))


def turned(tri, pivot, angle):
    """The triangle as the door sees it once it has turned by `angle`."""
    cos, sin = math.cos(angle), math.sin(angle)
    return [((p[0] - pivot[0]) * cos + (p[1] - pivot[1]) * sin, (p[1] - pivot[1]) * cos - (p[0] - pivot[0]) * sin, p[2] - pivot[2])
            for p in tri]


def swings():
    """[(door, degrees)] where the leaf or its handle runs into anything, every 5 degrees; the other doors shut and open."""
    house = big.loaded(MODEL)
    out = []
    for door, way in [*[(d, w) for d, w, _ in STALL_DOORS], ("DoorUtility", 1)]:
        pivot, limit = house.spec[door]["pivot"], house.spec[door]["limit"]
        others = [t for role in house.parts if role != door for t in (*house.shut[role], *house.wide[role])]
        around = [t for t in (*house.body, *others) if all(min(abs(p[k] - pivot[k]) for p in t) < 1.6 for k in (0, 1))]
        for step in range(19):
            angle = math.radians(limit) * step / 18
            local = [turned(t, pivot, angle) for t in around]
            for box in leaf_boxes(door, way):
                if any(overlaps(t, box) for t in local):
                    out.append((door, step * 5))
                    break
    return out


def seen(near, eyes, targets):
    return [(eye, target) for eye, target in itertools.product(eyes, targets) if not hidden(near, eye, target)]


def stall_leaves(is_open):
    """Everything, bucketed, the stall doors open or shut and the utility door shut."""
    doors = {door for door, _, _ in STALL_DOORS} if is_open else set()
    return checks.bucketed(big.loaded(MODEL).triangles(lambda role: role in doors), 1.0)


def peeps():
    """[(stall doors open, eye, target)]: the looks from outside that get to the inside of a stall or a shower (the right half; the left
    mirrors it): from afar, from beside the entrance screen and from behind it."""
    eyes = [*itertools.product((0.3, 1.6, 6.3, 7.6), (-4.2, -5.0), (1.2, 1.65)),
            *itertools.product((0.0, 2.0, 3.4, 4.2, 5.0, 6.4, 8.0, 11.0), (-6.5, -10.0), (1.2, 1.65)),
            *itertools.product((2.2, 2.45, 5.85, 6.1), (-4.0, -4.6, -5.36), (1.2, 1.65)),
            *itertools.product((2.8, 3.6, 4.15, 4.7, 5.5), (-4.0, -4.6, -5.15), (1.2, 1.65))]
    targets = [*[(5.6, a + 0.76, z) for a in STARTS for z in (0.9, 1.6)], *[(1.6, (a + b) / 2, z) for a, b in SHOWERS for z in (0.9, 1.6)]]
    return [(is_open, *look) for is_open in (False, True) for look in seen(stall_leaves(is_open), eyes, targets)]


def peep_control():
    """How many of one look from the hall into the first stall get there: (with its door open, shut)."""
    y = STARTS[0] + 0.76
    return tuple(len(seen(stall_leaves(is_open), [(3.0, y, 1.65)], [(5.6, y, 0.9)])) for is_open in (True, False))


def hidden(near, eye, target):
    way = [b - a for a, b in zip(eye, target)]
    steps = int(math.dist(eye, target) / 0.8) + 1
    seen = set()
    for n in range(steps + 1):
        at = [a + w * n / steps for a, w in zip(eye, way)]
        for tri in near(at, 0.45) - seen:
            if checks.hit(tri, eye, way, 1.0) is not None:
                return True
            seen.add(tri)
    return False


def beside():
    """[(door, what stands there)] in the 1.1 m strip past each stall door's tip, open, along the whole row of stalls."""
    near = bucketed(big.loaded(MODEL).triangles(lambda role: True))
    tip = FRONT - LEAF - 0.02
    out = []
    for door, way, _ in STALL_DOORS:
        strip = tuple(sorted((way * (tip - 1.1), way * tip)))
        found = inside(near, (strip, (-1.07, 3.65), (FLOOR + 0.05, 2.0)))
        if found:
            out.append((door, found[:2]))
    return out


def turned_by(model, slot, more=0):
    """The fixture's real model where its slot puts it, turned by the slot's facing (and `more` degrees)."""
    turn = math.radians(slot["facing"] + more)
    cos, sin = math.cos(turn), math.sin(turn)
    x, y, z = slot["position"]
    glass, solid = checks.surfaces(model)
    return [tuple((x + p[0] * cos - p[1] * sin, y + p[0] * sin + p[1] * cos, z + p[2]) for p in tri) for tri in glass + solid]


def bounds(tris):
    return [(min(p[k] for t in tris for p in t), max(p[k] for t in tris for p in t)) for k in range(3)]


def fixtures(more=0):
    """{slot: the box its model fills}."""
    slots = big.loaded(MODEL).slots
    return {name: bounds(turned_by(model, slots[name], more)) for kind, model in FIXTURES.items()
            for name in slots if name.startswith(kind)}


def back_gap(name, box):
    """How far the fixture's box stands off its wall (negative: into it, or far over on its other side)."""
    kind = next(k for k in FIXTURES if name.startswith(k))
    axis, face = WALLS[kind]
    low, high = box[axis]
    if axis == 1:
        return low - face
    way = -1 if name.startswith(kind + "Men") else 1
    reach = sorted((way * low, way * high))             # as seen in the women's half
    return face - reach[1] if kind == "Toilet" else reach[0] - face


def stands_wrong():
    """[(slot, what is wrong)]: not at its wall, not fitting its slot, or running into the building or another fixture."""
    near = bucketed(big.loaded(MODEL).triangles(lambda role: False))
    slots = big.loaded(MODEL).slots
    boxes, out = fixtures(), []
    for name, box in boxes.items():
        if not -0.0005 <= back_gap(name, box) <= 0.012:
            out.append((name, "back", round(back_gap(name, box), 3)))
        if any(high - low > slots[name]["size"][k] + 0.01 for k, (low, high) in enumerate(box)):
            out.append((name, "size"))
        if inside(near, [(low + 0.002, high - 0.002) for low, high in box]):
            out.append((name, "building"))
    out += [(a, b) for (a, one), (b, two) in itertools.combinations(boxes.items(), 2)
            if all(one[k][0] < two[k][1] and two[k][0] < one[k][1] for k in range(3))]
    return out


# the storage and utility room's slots and the library's models for them; the boxes stand two high
BROOM, SINK, HEATER = "Broom", "MopSink", "WaterHeater"
STORED = {"Shelf1": "RS_WireShelf_01", "Shelf2": "RS_WireShelf_01", "Shelf3": "SL_JanitorShelf_01", "Boxes": "GC_Box_Medium_01",
          BROOM: "SL_PushBroom_01", "MopBucket": "SL_MopBucket_01", SINK: "SL_SlopSink_01", HEATER: "GH_WaterHeater_01"}
ROOM_X, WAY, WAY_HIGH, BOX_HIGH = 0.75, 0.8, 2.0, 0.411


def stored(slots):
    """{slot: the triangles of its model where the slot puts it}."""
    out = {name: turned_by(model, slots[name]) for name, model in STORED.items()}
    out["Boxes"] += [tuple((x, y, z + BOX_HIGH) for x, y, z in tri) for tri in out["Boxes"]]
    return out


def narrows(near, boxes, back):
    """The places along the storage room where no way WAY wide is left beside what stands in it."""
    out = []
    for i in range(int(2 * back / 0.05)):
        y = -back + 0.025 + 0.05 * i
        left = max([box[0][1] for box in boxes.values() if box[1][0] < y + 0.025 and y - 0.025 < box[1][1]], default=-ROOM_X)
        if left + WAY > ROOM_X or inside(near, [(left + 0.002, left + WAY - 0.002), (y - 0.02, y + 0.02), (FLOOR + 0.01, FLOOR + WAY_HIGH)]):
            out.append(round(y, 2))
    return out


def storage_wrong(moved=None):
    """[(slot, what is wrong)] with the storage room's models in their slots; `moved` replaces entries of some slots (the controls)."""
    loaded = big.loaded(MODEL)
    near = bucketed(loaded.triangles(lambda role: False))
    slots = {**loaded.slots, **{name: {**loaded.slots[name], **change} for name, change in (moved or {}).items()}}
    boxes = {name: bounds(tris) for name, tris in stored(slots).items()}
    emitters = json.loads((MODELS / (MODEL + ".interactions.json")).read_text(encoding="utf-8"))["emitters"]
    switches = [e["position"] for label, e in emitters.items() if label.startswith("Switch_")]
    out = []
    for name, box in boxes.items():
        if not -0.001 <= box[2][0] - FLOOR <= 0.005:
            out.append((name, "floor"))
        if any(high - low > slots[name]["size"][k] + 0.01 for k, (low, high) in enumerate(box)):
            out.append((name, "size"))
        if inside(near, [(low + 0.002, high - 0.002) for low, high in box]):
            out.append((name, "building"))
        if any(all(box[k][0] - 0.02 < p[k] < box[k][1] + 0.02 for k in range(3)) for p in switches):
            out.append((name, "switch"))
    out += [(a, b) for (a, one), (b, two) in itertools.combinations(boxes.items(), 2)
            if all(one[k][0] < two[k][1] and two[k][0] < one[k][1] for k in range(3))]
    back = loaded.slots["Room_Utility"]["size"][1] / 2
    return out + [("way", y) for y in narrows(near, boxes, back - 0.025)]


def turned_round():
    """The control: how many fixtures are at their walls when each is turned the wrong way."""
    return sum(-0.0005 <= back_gap(name, box) <= 0.012 for name, box in fixtures(180).items() if not name.startswith(("Mirror", "Bench")))


def air(heights, x, y, low, high):
    """The stretches of air between low and high over (x, y): what no solid holds, going up through the faces."""
    out, depth, last = [], 0, -9.0
    for height, level in heights(x, y):
        if depth == 0 and min(height, high) - max(last, low) > 0.001:
            out.append((round(max(last, low), 3), round(min(height, high), 3)))
        depth += 1 if level < 0 else -1
        last = height
    return out


def porch_underside(y):
    return 2.45 + 0.27 * (y + 5.65) / 1.86


def porch_gaps():
    """[(x, y, air)]: between the front beam and the porch roof, and between each rafter, that beam and the roof."""
    heights = checks.columns(checks.body_of(MODEL))
    out = []
    for way in (-1, 1):
        looks_at = [(way * 4.151, PORCH_MIDDLE + d, 2.35) for d in (-0.05, 0.0, 0.05)]
        looks_at += [(way * x + 0.003, PORCH_MIDDLE + d, 2.35) for x in POSTS for d in (-0.04, 0.04)]
        looks_at += [(way * x + 0.003, y, porch_underside(y) - 0.07) for x in POSTS for y in (-4.9, -4.4, -3.9)]
        for x, y, low in looks_at:
            found = air(heights, x, y, low, porch_underside(y) + 0.02)
            if found:
                out.append((round(x, 2), round(y, 2), found))
    return out


def figures():
    """{the side of the house: half the width of the figure on its plaque}."""
    triangles, cells = test_nature.coloured(MODELS / (MODEL + ".glb"))
    out = {}
    for side in (-1, 1):
        xs = [p[0] for tri, (column, row) in zip(triangles, cells) if test_paints.ENTRIES[row * 16 + column][0] == "book_blue"
              for p in tri if p[0] * side > 0]
        out[side] = (max(xs) - min(xs)) / 2
    return out


def wrong_plaques(found, sides):
    """The halves ({who: side}) whose plaque does not show their figure."""
    return [who for who, side in sides.items() if abs(found[side] - FIGURE_HALF[who]) > 0.01]


def not_outward(flip=1):
    """The stall doors that open anywhere but out into the aisle; flip = -1 turns their hinges the other way."""
    house = big.loaded(MODEL)
    out = []
    for door, way, _ in STALL_DOORS:
        spec = {**house.spec[door], "limit": flip * house.spec[door]["limit"]}
        reach = [way * p[0] for tri in big.posed(house.parts[door], spec, 1.0) for p in tri]
        if max(reach) > FRONT + 0.07 or min(reach) > FRONT - 1.2:
            out.append(door)
    return out


def flicker():
    return checks.flickering(MODEL)[:8]


@functools.lru_cache(maxsize=None)
def looks():
    """The slow looks, side by side in worker processes."""
    inworkers.WORKERS = min(8, inworkers.WORKERS)
    works = (flicker, reached, doorways, swings, peeps, peep_control, beside, stands_wrong, storage_wrong)
    return dict(zip(works, inworkers.each(looked, works)))


class Bathhouse(unittest.TestCase):
    def test_the_walker_gets_into_every_stall_and_shower(self):
        self.assertEqual(set(places()), looks()[reached][""])

    def test_a_shut_stall_door_shuts_its_stall(self):
        for door, _, _ in STALL_DOORS:
            with self.subTest(door):
                self.assertEqual(set(places()) - {door}, looks()[reached][door])

    def test_every_doorway_is_clear_with_its_leaf_open(self):
        """1.20 wide and 2.20 high: the entrances, the utility door and the stall doors."""
        for name, fits in looks()[doorways].items():
            with self.subTest(name):
                self.assertTrue(fits)

    def test_every_door_swings_free(self):
        self.assertEqual([], looks()[swings][:8])

    def test_there_is_room_to_pass_an_open_stall_door(self):
        self.assertEqual([], looks()[beside])

    def test_nothing_of_the_stalls_shows_from_outside(self):
        self.assertEqual([], looks()[peeps][:8])

    def test_the_look_would_see_into_an_open_stall(self):
        """The control of the one above."""
        self.assertEqual((1, 0), looks()[peep_control])

    def test_the_stall_doors_swing_out_into_the_aisle(self):
        self.assertEqual([], not_outward())
        self.assertEqual(len(STALL_DOORS), len(not_outward(-1)))

    def test_each_plaque_is_on_its_own_side(self):
        spec = big.loaded(MODEL).spec
        sides = {who: int(math.copysign(1, spec[f"Door{who}1"]["pivot"][0])) for who in FIGURE_HALF}
        self.assertEqual([], wrong_plaques(figures(), sides))
        self.assertEqual(["Men", "Women"], wrong_plaques(figures(), {who: -side for who, side in sides.items()}))

    def test_each_fixture_stands_in_its_slot_with_its_back_to_the_wall(self):
        self.assertEqual([], looks()[stands_wrong])

    def test_a_fixture_turned_the_wrong_way_would_be_found(self):
        self.assertEqual(0, turned_round())

    def test_the_storage_room_takes_its_things_and_leaves_a_way(self):
        self.assertEqual([], looks()[storage_wrong])

    def test_a_thing_lifted_turned_or_pulled_out_would_be_found(self):
        slots = big.loaded(MODEL).slots
        (x, y, z), (bx, by, bz) = slots[SINK]["position"], slots[BROOM]["position"]
        found = storage_wrong({SINK: {"position": [x + 0.3, y, z]}, BROOM: {"position": [bx, by, bz + 0.1]},
                               HEATER: {"facing": 270}})
        for fault in ((BROOM, "floor"), (HEATER, "building")):
            self.assertIn(fault, found)
        self.assertTrue(any(what == "way" for what, _ in found), found)

    def test_the_porch_roofs_rest_on_their_beams_and_rafters(self):
        self.assertEqual([], porch_gaps())

    def test_the_check_for_air_sees_a_gap(self):
        def slab(low, high):
            square = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0)]
            return [tuple((x, y, high) for x, y in square), tuple((x, y, low) for x, y in square[::-1])]
        heights = checks.columns([*slab(2.3, 2.475), *slab(2.49, 2.57)])
        self.assertEqual([(2.475, 2.49)], air(heights, 0.7, 0.3, 2.35, 2.52))

    def test_every_room_has_a_floor_and_a_ceiling(self):
        self.assertEqual([], checks.uncovered_rooms(MODEL, house_checks.rooms_of(MODEL))[:8])

    def test_the_roof_has_no_holes(self):
        porches = [(tuple(sorted((way * 2.4, way * 5.9))), (-5.6, -HALF_D)) for _, way in HALVES]
        for rect, lowest in [(((-HALF_W, HALF_W), (-HALF_D, HALF_D)), 2.8), *[(porch, 2.4) for porch in porches]]:
            self.assertEqual([], checks.roof_holes(MODEL, rect, lowest)[:8])

    def test_the_windows_are_see_through(self):
        self.assertEqual([], checks.blind_panes(MODEL))

    def test_no_two_colours_lie_in_one_plane(self):
        self.assertEqual([], looks()[flicker])

    def test_no_step_is_higher_than_a_stride(self):
        heights = checks.columns(checks.body_of(MODEL))
        for x in (-ENTRANCE, ENTRANCE):
            last = 0.0
            for n in range(226):
                here = max((h for h, level in heights(x + 0.003, -7.0 + 0.02 * n) if level > 0.99 and h < 1.0), default=0.0)
                self.assertLessEqual(abs(here - last), STEP_MAX)
                last = here
            self.assertAlmostEqual(FLOOR, last, delta=0.01)

    def test_it_is_within_its_budget(self):
        self.assertLessEqual(len(big.loaded(MODEL).triangles(lambda role: False)), 16000)
