"""Electric lamps in buildings (art/scripts/building_lamps.py): every building one can enter has one, every room of the campground buildings
has its own, and each lamp is fixed to the building, lights from outside its lens, hangs over head height and has a switch.
A lamp is a light marker that belongs to no option, so a fire's does not count."""
import itertools
import json
import struct
import unittest
from pathlib import Path

from tests.test_flush_marks import triangles
from tests.test_furniture_hinges import near

SITE = Path(__file__).resolve().parents[1] / "site"

# buildings made before there were lamps: one leaves this list when it gets its own
LAMPLESS = ("GB_Diner_01", "GB_Diner_Damaged_01", "GB_Garage_01", "GB_Garage_Damaged_01", "GB_Hospital_01", "GB_House_Bungalow_01",
            "GB_House_Cape_01", "GB_House_Colonial_01", "GB_House_Foursquare_01", "GB_House_Ranch_01", "GB_House_RowHouse_01",
            "GB_SchoolWing_01", "GB_Skyscraper_01", "GB_TownHouse_01", "GB_TownHouse_Damaged_01", "GB_Trailer_01",
            "GB_Trailer_Damaged_01", "GB_UniversityHall_01")
# the campground buildings and the height of the floor people walk on
FLOORS = {"GB_Bathhouse_01": 0.05, "GB_RangerCabin_01": 0.36, "GB_LookoutTower_01": 9.0, "GB_Pavilion_01": 0.05}
HEADROOM = 2.1
ON_FACE = 0.01            # m: a lamp's fixing point is this close to the building
MARKER = 0.3              # m: a light is this close to its lens at most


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


def room_faults(doc):
    lamps = [name.removeprefix("Light_") for name in electric(doc)]
    rooms = [name.removeprefix("Room_") for name in doc.get("slots", {}) if name.startswith("Room_")]
    return [f"no lamp in {room}" for room in rooms if not any(n == room or n.startswith(f"{room}_") for n in lamps)]


def switch_faults(doc):
    """Every switch turns lamps that are there, and every lamp has exactly one switch."""
    lamps = {name.removeprefix("Light_") for name in electric(doc)}
    turned = [name for k, e in doc.get("emitters", {}).items() if k.startswith("Switch_") for name in e["controls"]]
    out = [f"a switch turns {name}, which is not there" for name in turned if name not in lamps]
    return out + [f"{name} has {turned.count(name)} switches" for name in sorted(lamps) if turned.count(name) != 1]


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


def names(aid):
    raw = (SITE / "models" / f"{aid}.glb").read_bytes()
    doc = json.loads(raw[20:20 + struct.unpack_from("<I", raw, 12)[0]])
    return {n.get("name") for n in doc["nodes"]}


def corners(aid, wanted):
    """The corners of the nodes `wanted`, or of every node but them."""
    return [p for _, t in triangles(SITE / "models" / f"{aid}.glb", names(aid) - wanted) for p in t]


class BuildingLamps(unittest.TestCase):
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
                self.assertEqual(parts, {n for n in names(aid) if n.startswith("Lamp_") and not n.startswith("Lamp_Housings")})

    def test_each_lamp_is_fixed_up_and_lit_from_outside(self):
        for aid, floor in FLOORS.items():
            parts = buildings()[aid]["parts"]
            path = SITE / "models" / f"{aid}.glb"
            building = [t for _, t in triangles(path, {n for n in names(aid) if n.startswith("Lamp_")})]
            for label, light in electric(sidecar(aid)).items():
                with self.subTest(aid, lamp=label):
                    x, y, z = light["position"]
                    lens = corners(aid, {light["part"]})
                    self.assertEqual([], lamp_faults(parts[light["part"]]["pivot"], (x, z, -y), lens, building, floor))

    def test_the_housings_hang_over_head_height(self):
        for aid, floor in FLOORS.items():
            with self.subTest(aid):
                housed = corners(aid, {n for n in names(aid) if n.startswith("Lamp_Housings")})
                self.assertGreaterEqual(min(p[1] for p in housed), floor + HEADROOM)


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
