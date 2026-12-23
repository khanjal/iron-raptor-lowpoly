"""Electric lamps in buildings (art/scripts/building_lamps.py): every building one can enter has one, every room of the campground buildings
has its own, and each lamp is fixed to the building, lights from outside its lens, hangs over head height and has a switch. Each switch is
drawn (Lamp_Switches): flush on a wall by a doorway of its room or on a post, at hand height, its marker on its toggle, nothing before it.
No edge of a lamp's back or a switch's back stands off what carries it. A room of storey 2 and up ends in _Storey2 (and so on) in the
names of its lamps, its switch and its storey's nodes. A lamp is a light marker that belongs to no option, so a fire's does not count."""
import itertools
import json
import math
import re
import struct
import unittest
from pathlib import Path

from tests.glbrig import hit
from tests.test_flush_marks import triangles
from tests.test_furniture_hinges import near
from tests.test_street_joints import shells

SITE = Path(__file__).resolve().parents[1] / "site"

# buildings made before there were lamps: one leaves this list when it gets its own
LAMPLESS = ("GB_Diner_01", "GB_Diner_Damaged_01", "GB_Garage_01", "GB_Garage_Damaged_01", "GB_Hospital_01", "GB_House_Bungalow_01",
            "GB_House_Cape_01", "GB_House_Colonial_01", "GB_House_Foursquare_01", "GB_House_Ranch_01", "GB_House_RowHouse_01",
            "GB_SchoolWing_01", "GB_Skyscraper_01", "GB_TownHouse_01", "GB_TownHouse_Damaged_01", "GB_Trailer_01",
            "GB_Trailer_Damaged_01", "GB_UniversityHall_01")
# the buildings with lamps and the heights of the floors people walk on, bottom storey first
FLOORS = {"GB_Bathhouse_01": (0.05,), "GB_RangerCabin_01": (0.36,), "GB_LookoutTower_01": (9.0,), "GB_Pavilion_01": (0.05,)}
HEADROOM = 2.1
ON_FACE = 0.01            # m: a lamp's fixing point is this close to the building
MARKER = 0.3              # m: a light is this close to its lens at most
FLUSH = 0.003             # m: a switch's back is this close to its wall's face, standing off or sunk
BEFORE = 0.05             # m: the room kept free in front of a toggle
BY_DOOR = 0.5             # m: a switch is this close to its room's doorway
PROBE = 0.12              # m: how far in front of a back its wall is looked for: deeper than any mounting block
STOREY = re.compile(r"_Storey(\d+)")
SWITCH, SWITCHES = "Switch_", "Lamp_Switches"
# (x, y) in plan of the doorway, or post, each room's switch belongs to, by the switch's name (Hall, Hall_Storey2); a porch's switch is inside, beside a room's own
DOORWAYS = {
    "GB_Bathhouse_01": {"Women": (3.48, -3.65), "Men": (-3.48, -3.65), "Utility": (0.67, 3.635), "Porch": (0.67, 3.635)},
    "GB_RangerCabin_01": {"Office": (0.753, -3.185), "Porch": (0.753, -3.185), "Bunk": (1.06, -1.283), "Bath": (1.06, 2.083)},
    "GB_LookoutTower_01": {"Cab": (0.64, 2.172)},
    "GB_Pavilion_01": {"Pavilion": (-1.73, -3.425)},
}


def buildings():
    assets = json.loads((SITE / "manifest.json").read_text(encoding="utf-8"))["assets"]
    return {a["id"]: a for a in assets if a["id"].startswith("GB_")}


def sidecar(aid):
    path = SITE / "models" / f"{aid}.interactions.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def electric(doc):
    """{label: marker} of the lights that are lamps."""
    return {k: e for k, e in doc.get("emitters", {}).items() if e["kind"] == "light" and "option" not in e}


def coverage_faults(lit, known):
    """`lit`: {building: whether it has a lamp}; `known`: those allowed to have none."""
    out = [f"{aid} has no lamp" for aid, has in lit.items() if not has and aid not in known]
    out += [f"{aid} has a lamp: take it off the list" for aid, has in lit.items() if has and aid in known]
    return out + [f"{aid} is listed but is no building" for aid in known if aid not in lit]


def storey_of(name):
    found = STOREY.search(name)
    return int(found.group(1)) if found else 1


def switches_of(doc):
    """{the room, with its storey's suffix: its switch's marker}."""
    return {k.removeprefix(SWITCH): e for k, e in doc.get("emitters", {}).items() if k.startswith(SWITCH)}


def room_faults(doc):
    """Every Room_ slot has a switch of its name, on some storey, that turns a lamp."""
    lamps = {name.removeprefix("Light_") for name in electric(doc)}
    lit = {STOREY.sub("", room) for room, e in switches_of(doc).items() if lamps & set(e["controls"])}
    rooms = [name.removeprefix("Room_") for name in doc.get("slots", {}) if name.startswith("Room_")]
    return [f"no lamp in {room}" for room in rooms if room not in lit]


def switch_faults(doc):
    """Every switch turns lamps that are there, and every lamp has exactly one switch."""
    lamps = {name.removeprefix("Light_") for name in electric(doc)}
    turned = [name for e in switches_of(doc).values() for name in e["controls"]]
    out = [f"a switch turns {name}, which is not there" for name in turned if name not in lamps]
    return out + [f"{name} has {turned.count(name)} switches" for name in sorted(lamps) if turned.count(name) != 1]


def switchless(doc, pieces):
    """The lamps that no switch one can see turns: a plate and a toggle among `pieces` at its Switch_ marker."""
    seen = set()
    for e in switches_of(doc).values():
        x, y, z = e["position"]
        if split((x, z, -y), pieces)[1] is not None:
            seen.update(e["controls"])
    return sorted({name.removeprefix("Light_") for name in electric(doc)} - seen)


def unlisted_faults(docs, floors, doorways):
    """What is to be added to the lists above for the buildings in `docs` ({building: its sidecar}) that have lamps."""
    out = []
    for aid, doc in docs.items():
        if not electric(doc):
            continue
        rooms = switches_of(doc)
        storeys = max((storey_of(room) for room in rooms), default=1)
        if len(floors.get(aid, ())) < storeys:
            out.append(f"{aid} has lamps: add its {storeys} floor heights, bottom storey first, to FLOORS")
        missing = sorted(set(rooms) - set(doorways.get(aid, {})))
        if missing:
            out.append(f"{aid} has lamps: add the doorway (x, y in plan) of {', '.join(missing)} to DOORWAYS")
    return out


def lamp_faults(pivot, marker, lens, building, floor):
    """One lamp, in glTF axes: its fixing point, its light's place, its lens's corners, the triangles of everything that is not a lamp."""
    out = []
    if near(pivot, building) >= ON_FACE:
        out.append("is fixed to nothing")
    low, high = ([pick(p[k] for p in lens) for k in range(3)] for pick in (min, max))
    off = sum(max(low[k] - marker[k], marker[k] - high[k], 0.0) ** 2 for k in range(3)) ** 0.5
    if off == 0.0:
        out.append("has its light inside the lens")
    if off > MARKER:
        out.append("has its light away from its lens")
    if low[1] < floor + HEADROOM:
        out.append("hangs where heads are")
    return out


def axis_of(toggle, plate):
    """(the axis a switch looks along, which way along it): from its plate's middle to its toggle's."""
    gaps = [sum(p[k] for t in toggle for p in t) / (3 * len(toggle)) - (min(p[k] for t in plate for p in t)
            + max(p[k] for t in plate for p in t)) / 2 for k in range(3)]
    axis = max(range(3), key=lambda k: abs(gaps[k]))
    return axis, 1 if gaps[axis] > 0 else -1


def split(marker, pieces):
    """(toggle, plate) of the switch at `marker` among the pieces of Lamp_Switches, or (None, None)."""
    toggle = next((s for s in pieces if near(marker, s, 0.05) <= 0.01), None)
    if toggle is None:
        return None, None
    middle = [sum(p[k] for t in toggle for p in t) / (3 * len(toggle)) for k in range(3)]
    around = [s for s in pieces if s is not toggle and all(
        min(p[k] for t in s for p in t) - 0.02 <= middle[k] <= max(p[k] for t in s for p in t) + 0.02 for k in range(3))]
    return toggle, min(around, key=size, default=None)        # a mounting block behind a plate is the larger of the two


def size(piece):
    """The volume of the box round a piece."""
    return math.prod(max(p[k] for t in piece for p in t) - min(p[k] for t in piece for p in t) for k in range(3))


def looked_from(plate, axis, way):
    """(the back corners and middle, the front corners and middle) of a plate that looks `way` along `axis`."""
    out = []
    for side in (-way, way):
        corners_of = {p for t in plate for p in t}
        edge = max(side * p[axis] for p in corners_of)
        face = [p for p in corners_of if side * p[axis] > edge - 1e-4]
        middle = tuple(sum(p[k] for p in face) / len(face) for k in range(3))
        out.append([middle, *[tuple(0.9 * p[k] + 0.1 * middle[k] for k in range(3)) for p in face]])
    return out


def stands_off(at, along, pieces, building):
    """The points of the back of what is fixed at `at` and looks `along` (glTF axes) that have air behind them: the corners and edge
    middles of the rearmost faces among `pieces` (lists of triangles) that lie behind `at`."""
    axis = max(range(3), key=lambda k: abs(along[k]))
    way = 1 if along[axis] > 0 else -1
    look = tuple(way if k == axis else 0.0 for k in range(3))

    def behind(piece):
        points = [p for t in piece for p in t]
        return (all(min(p[k] for p in points) - 0.02 <= at[k] <= max(p[k] for p in points) + 0.02 for k in range(3) if k != axis)
                and all(abs(p[axis] - at[axis]) <= 0.2 for p in points))
    mine = [t for piece in pieces if behind(piece) for t in piece]
    if not mine:
        return ["nothing is there"]
    rear = min(way * p[axis] for t in mine for p in t)
    spots = set()
    for t in mine:
        if all(way * p[axis] < rear + 1e-4 for p in t):
            spots.update(t)
            spots.update(tuple((p[k] + q[k]) / 2 for k in range(3)) for p, q in itertools.combinations(t, 2))
    back = tuple(-c for c in look)
    out = []
    for spot in sorted(spots):
        start = tuple(spot[k] + PROBE * look[k] for k in range(3))
        near_hits = [far for t in building if (far := hit(start, back, t)) is not None and far > 0.0]
        if not near_hits or min(near_hits) > PROBE + FLUSH:
            out.append(tuple(round(c, 3) for c in spot))
    return out


def hits(points, along, tris, reach):
    return any((far := hit(p, along, t)) is not None and 0.0 < far <= reach for p in points for t in tris)


def plate_faults(marker, pieces, building, opened, floor, doorway):
    """One switch, in glTF axes: its marker, the pieces of Lamp_Switches, the building's triangles (doors shut), its doors' triangles
    swung fully open, the floor's height and (x, y in plan) of its doorway."""
    toggle, plate = split(marker, pieces)
    if plate is None:
        return ["has no plate and toggle at its marker"]
    axis, way = axis_of(toggle, plate)
    back, front = looked_from(plate, axis, way)
    along = tuple(way if k == axis else 0.0 for k in range(3))
    out = []
    carried_by = building + [t for s in pieces if s is not plate and s is not toggle for t in s]
    if any(near(p, carried_by) > FLUSH for p in back):
        out.append("is not flush on a wall")
    if stands_off(marker, along, pieces, building):
        out.append("has an edge off its wall")
    ahead = [tuple(p[k] + 0.001 * along[k] for k in range(3)) for p in (*front, marker)]
    if hits(ahead, along, building, BEFORE):
        out.append("has something in front of it")
    if hits(ahead, along, opened, 0.6):
        out.append("is behind an open door")
    if not 1.1 <= marker[1] - floor <= 1.3:
        out.append("is not at hand height")
    if math.dist((marker[0], -marker[2]), doorway) > BY_DOOR:
        out.append("is not by its doorway")
    return out


def swung(tris, pivot, degrees):
    """The triangles turned about the upright line through `pivot` (glTF axes)."""
    cos, sin = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))

    def turn(p):
        x, z = p[0] - pivot[0], p[2] - pivot[2]
        return (pivot[0] + x * cos + z * sin, p[1], pivot[2] - x * sin + z * cos)
    return [tuple(turn(p) for p in t) for t in tris]


def names(aid):
    raw = (SITE / "models" / f"{aid}.glb").read_bytes()
    doc = json.loads(raw[20:20 + struct.unpack_from("<I", raw, 12)[0]])
    return {n.get("name") for n in doc["nodes"]}


def corner_triangles(aid, node):
    """The triangles of one node."""
    return [t for _, t in triangles(SITE / "models" / f"{aid}.glb", names(aid) - {node})]


def corners(aid, wanted):
    """The corners of the nodes `wanted`, or of every node but them."""
    return [p for _, t in triangles(SITE / "models" / f"{aid}.glb", names(aid) - wanted) for p in t]


def static(aid):
    """The lamps' nodes that are no parts: housings and switches."""
    return {n for n in names(aid) if n.startswith((SWITCHES, "Lamp_Housings"))}


def switch_pieces(aid):
    return shells([t for node in names(aid) if node.startswith(SWITCHES) for t in corner_triangles(aid, node)])


class BuildingLamps(unittest.TestCase):
    def test_a_building_with_lamps_is_in_the_lists(self):
        self.assertEqual([], unlisted_faults({aid: sidecar(aid) for aid in buildings()}, FLOORS, DOORWAYS))

    def test_every_building_has_a_lamp_or_is_listed(self):
        lit = {aid: bool(electric(sidecar(aid))) for aid in buildings()}
        self.assertEqual([], coverage_faults(lit, LAMPLESS))

    def test_every_room_of_the_campground_buildings_has_one(self):
        for aid in FLOORS:
            with self.subTest(aid):
                self.assertEqual([], room_faults(sidecar(aid)))
                self.assertEqual([], switch_faults(sidecar(aid)))

    def test_each_lamp_node_is_a_part_that_a_light_names(self):
        for aid in FLOORS:
            parts = {role for role, p in buildings()[aid]["parts"].items() if p["kind"] == "lamp"}
            with self.subTest(aid):
                self.assertEqual(sorted(parts), sorted(e["part"] for e in electric(sidecar(aid)).values()))
                self.assertEqual(parts, {n for n in names(aid) if n.startswith("Lamp_")} - static(aid))

    def test_each_lamp_is_fixed_up_and_lit_from_outside(self):
        for aid, floors in FLOORS.items():
            parts = buildings()[aid]["parts"]
            path = SITE / "models" / f"{aid}.glb"
            building = [t for _, t in triangles(path, {n for n in names(aid) if n.startswith("Lamp_")})]
            for label, light in electric(sidecar(aid)).items():
                with self.subTest(aid, lamp=label):
                    x, y, z = light["position"]
                    lens = corners(aid, {light["part"]})
                    floor = floors[storey_of(label) - 1]
                    self.assertEqual([], lamp_faults(parts[light["part"]]["pivot"], (x, z, -y), lens, building, floor))

    def test_no_edge_of_a_lamps_back_stands_off(self):
        for aid in FLOORS:
            parts = buildings()[aid]["parts"]
            every = names(aid)
            building = [t for _, t in triangles(SITE / "models" / f"{aid}.glb", {n for n in every if n.startswith("Lamp_")})]
            housed = shells([t for n in every if n.startswith("Lamp_Housings") for t in corner_triangles(aid, n)])
            for label, light in electric(sidecar(aid)).items():
                with self.subTest(aid, lamp=label):
                    x, y, z = light["position"]
                    at = parts[light["part"]]["pivot"]
                    along = tuple(b - a for a, b in zip(at, (x, z, -y)))
                    self.assertEqual([], stands_off(at, along, housed, building))

    def test_each_switch_is_on_its_wall_by_its_door(self):
        for aid, floors in FLOORS.items():
            path = SITE / "models" / f"{aid}.glb"
            every, parts = names(aid), buildings()[aid]["parts"]
            pieces = switch_pieces(aid)
            building = [t for _, t in triangles(path, {n for n in every if n.startswith(("Lamp_", "Fire_Burning"))})]
            opened = [t for role, p in parts.items() if p["kind"] == "hinge"
                      for t in swung([t for _, t in triangles(path, every - {role})], p["pivot"], p["limit"])]
            switches = switches_of(sidecar(aid))
            self.assertEqual(sorted(DOORWAYS[aid]), sorted(switches), aid)
            stray = [s[0][0] for s in pieces if all(near((e["position"][0], e["position"][2], -e["position"][1]), s) > 0.2
                                                    for e in switches.values())]
            self.assertEqual([], stray, f"{aid}: switch pieces with no marker")
            for room, doorway in DOORWAYS[aid].items():
                with self.subTest(aid, room=room):
                    x, y, z = switches[room]["position"]
                    floor = floors[storey_of(room) - 1]
                    self.assertEqual([], plate_faults((x, z, -y), pieces, building, opened, floor, doorway))

    def test_no_room_with_a_lamp_lacks_a_switch_one_can_see(self):
        for aid in FLOORS:
            with self.subTest(aid):
                self.assertEqual([], switchless(sidecar(aid), switch_pieces(aid)))

    def test_the_housings_hang_over_head_height(self):
        for aid, floors in FLOORS.items():
            for node in sorted(n for n in names(aid) if n.startswith("Lamp_Housings")):
                with self.subTest(aid, node=node):
                    lowest = min(p[1] for t in corner_triangles(aid, node) for p in t)
                    self.assertGreaterEqual(lowest, floors[storey_of(node) - 1] + HEADROOM)


def made_box(low, high):
    """The triangles of a box."""
    at = list(itertools.product(*zip(low, high)))
    faces = ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))
    return [tuple(at[i] for i in tri) for a, b, c, d in faces for tri in ((a, b, c), (a, c, d))]


class TheSwitchChecksFail(unittest.TestCase):
    """A plate on a wall at x = 0 that looks along +x, then each rule broken."""

    wall = made_box((-0.2, 0.0, -1.0), (0.0, 3.0, 1.0))
    good = (made_box((-0.001, 1.14, -0.035), (0.006, 1.26, 0.035)), made_box((0.004, 1.186, -0.006), (0.02, 1.214, 0.006)))

    def found(self, marker=(0.02, 1.2, 0.0), pieces=None, more=(), opened=(), doorway=(0.2, 0.0)):
        return plate_faults(marker, list(pieces or self.good), self.wall + list(more), list(opened), 0.0, doorway)

    def test_a_good_switch_passes(self):
        self.assertEqual([], self.found())

    def test_a_marker_with_no_toggle(self):
        self.assertEqual(["has no plate and toggle at its marker"], self.found(marker=(0.5, 1.2, 0.0)))

    def test_a_lamp_with_a_switch_marker_and_no_plate_to_see(self):
        doc = {"emitters": {"Light_Hall_1": {"kind": "light"}, "Light_Hall_2": {"kind": "light"}, "Light_Loft": {"kind": "light"},
                            "Switch_Hall": {"kind": "switch", "controls": ["Hall_1", "Hall_2"], "position": [0.02, 0.0, 1.2]}}}
        self.assertEqual(["Loft"], switchless(doc, list(self.good)))
        self.assertEqual(["Hall_1", "Hall_2", "Loft"], switchless(doc, []))

    def test_standing_off_the_wall_or_sunk_in_it(self):
        for by in (0.01, -0.005):
            moved = [[tuple((p[0] + by, p[1], p[2]) for p in t) for t in piece] for piece in self.good]
            self.assertIn("is not flush on a wall", self.found(marker=(0.02 + by, 1.2, 0.0), pieces=moved), by)

    def test_something_before_it_and_an_open_door_over_it(self):
        board = made_box((0.04, 1.0, -0.3), (0.05, 1.4, 0.3))
        self.assertEqual(["has something in front of it"], self.found(more=board))
        self.assertEqual(["is behind an open door"], self.found(opened=board))

    def test_too_low_and_far_from_the_door(self):
        low = [[tuple((p[0], p[1] - 0.5, p[2]) for p in t) for t in piece] for piece in self.good]
        self.assertEqual(["is not at hand height", "is not by its doorway"],
                         self.found(marker=(0.02, 0.7, 0.0), pieces=low, doorway=(2.0, 0.0)))

    def test_a_door_swings_about_its_hinge(self):
        (turned,) = swung([((1.0, 0.0, 0.0),) * 3], (0.0, 0.0, 0.0), 90.0)
        self.assertEqual((0.0, 0.0, -1.0), tuple(round(c, 6) for c in turned[0]))


def made_building():
    """The sidecar of a made-up building of two storeys: a Hall on each, and upstairs a room called Bedroom_2 and a Bedroom."""
    rooms = ("Hall", "Hall_Storey2", "Bedroom_2_Storey2", "Bedroom_Storey2")
    emitters = {f"Light_{room}": {"kind": "light"} for room in rooms}
    emitters.update({f"Switch_{room}": {"kind": "switch", "controls": [room]} for room in rooms})
    return {"slots": {f"Room_{room}": {} for room in ("Hall", "Bedroom_2", "Bedroom")}, "emitters": emitters}


class TwoStoreys(unittest.TestCase):
    floors = {"GB_Made": (0.3, 3.4)}
    doorways = {"GB_Made": dict.fromkeys(("Hall", "Hall_Storey2", "Bedroom_2_Storey2", "Bedroom_Storey2"), (0.0, 0.0))}

    def test_the_same_room_name_on_two_storeys_and_a_numbered_room_pass(self):
        doc = made_building()
        self.assertEqual([], room_faults(doc) + switch_faults(doc))
        self.assertEqual([], unlisted_faults({"GB_Made": doc}, self.floors, self.doorways))
        self.assertEqual([1, 2, 2, 2], [storey_of(room) for room in switches_of(doc)])

    def test_bedroom_2_does_not_light_the_bedroom(self):
        doc = made_building()
        del doc["emitters"]["Switch_Bedroom_Storey2"], doc["emitters"]["Light_Bedroom_Storey2"]
        self.assertEqual(["no lamp in Bedroom"], room_faults(doc))

    def test_an_upstairs_lamp_with_no_switch(self):
        doc = made_building()
        del doc["emitters"]["Switch_Hall_Storey2"]
        self.assertEqual(["Hall_Storey2 has 0 switches"], switch_faults(doc))

    def test_a_building_not_in_the_lists(self):
        found = unlisted_faults({"GB_Made": made_building()}, {"GB_Made": (0.3,)}, {})
        self.assertEqual(2, len(found), found)
        self.assertIn("2 floor heights", found[0])
        self.assertIn("Bedroom_2_Storey2", found[1])


class ALogWall(unittest.TestCase):
    """Two square logs with a gap between them on a core wall, and a back plate that reaches across the gap."""

    logs = made_box((-0.2, 0.0, -1.0), (0.0, 1.0, 1.0)) + made_box((0.0, 0.0, -1.0), (0.07, 0.21, 1.0)) \
        + made_box((0.0, 0.24, -1.0), (0.07, 0.45, 1.0))
    plate = made_box((0.069, 0.16, -0.05), (0.09, 0.29, 0.05))
    at = (0.07, 0.225, 0.0)

    def test_a_flat_back_on_round_logs_stands_off(self):
        self.assertTrue(stands_off(self.at, (1.0, 0.0, 0.0), [self.plate], self.logs))

    def test_a_block_sunk_into_the_logs_does_not(self):
        block = made_box((-0.02, 0.145, -0.065), (0.07, 0.305, 0.065))
        self.assertEqual([], stands_off(self.at, (1.0, 0.0, 0.0), [self.plate, block], self.logs))

    def test_a_lamp_with_no_back_at_all(self):
        self.assertEqual(["nothing is there"], stands_off(self.at, (1.0, 0.0, 0.0), [], self.logs))


class TheLampChecksFail(unittest.TestCase):
    """Each rule on an input made to break it."""

    def test_a_building_without_a_lamp_and_a_listed_one_with_one(self):
        found = coverage_faults({"GB_New": False, "GB_Old": True}, ("GB_Old", "GB_Gone"))
        self.assertEqual(3, len(found), found)

    def test_a_fires_light_is_no_lamp_and_a_room_is_left_dark(self):
        doc = {"slots": {"Room_Bunk": {}}, "emitters": {"Light_Bunk": {"kind": "light", "option": ["Fire", "Burning"]}}}
        self.assertEqual({}, electric(doc))
        self.assertEqual(["no lamp in Bunk"], room_faults(doc))

    def test_a_switch_for_the_wrong_lamp(self):
        doc = {"emitters": {"Light_Hall": {"kind": "light"}, "Switch_Hall": {"kind": "switch", "controls": ["Cellar"]}}}
        self.assertEqual(2, len(switch_faults(doc)), switch_faults(doc))

    def test_a_lamp_loose_low_and_lit_from_inside(self):
        lens = list(itertools.product((-0.1, 0.1), (1.0, 1.2), (-0.1, 0.1)))
        floor = [((-1.0, 0.0, -1.0), (1.0, 0.0, -1.0), (0.0, 0.0, 1.0))]
        found = lamp_faults([0.0, 1.2, 0.0], (0.0, 1.1, 0.0), lens, floor, 0.0)
        self.assertEqual(3, len(found), found)
        self.assertEqual(["has its light away from its lens", "hangs where heads are"],
                         lamp_faults([0.0, 0.0, 0.0], (0.0, 2.0, 0.0), lens, floor, 0.0))


if __name__ == "__main__":
    unittest.main()
