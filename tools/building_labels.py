"""What a walk-through building's doors and elevators are called on the page, worked out from the role (standard library only; used by part_labels.py).

A role says what it is, which one, which floor and which leaf: "DoorBath301" is "Room 301 bathroom door", "DoorStairW_2_L" is "West stair door,
floor 2, left", "LiftA3_R" is "Elevator A door, floor 3, right", "LiftCarA" is "Elevator A". A number after a name is the floor, except for the rooms
of INDEXED, which a building numbers one after the other.
"""
import re

# outside doors and other roles the pattern below would not word well
FIXED = {"MainDoor": "Main door", "MainDoorW": "West main door", "MainDoorE": "East main door", "WaitingDoor": "Waiting room entrance",
         "ExitWest": "Exit door, west", "ExitWestB": "Exit door, west B", "ExitEast": "Exit door, east",
         "ExitTheatreWest": "Theater exit door, west", "ExitTheatreEast": "Theater exit door, east", "Ambulance": "Ambulance entrance",
         "DockDoor": "Loading dock door", "RevolvingDoor": "Revolving door"}
# what follows "Door" -> the room's name, where it is not the role's own words
ROOMS = {"AmbulanceVestibule": "Ambulance vestibule", "Boys": "Boys restroom", "Girls": "Girls restroom", "Men": "Men's restroom",
         "Women": "Women's restroom", "Toilet": "Restroom", "Cleaner": "Janitor closet", "Custodian": "Custodian closet",
         "CT": "CT scan", "CopyRoom": "Copy room", "DayRoom": "Day room", "Electrical": "Electrical room", "Exam": "Exam room",
         "ExamW": "West exam room", "ICU": "ICU room", "Kitchenette": "Kitchenette", "Laboratory": "Lab", "Lounge": "Lounge",
         "MachineW": "West machine room", "MachineE": "East machine room", "WalkInWaiting": "Walk-in waiting", "Waste": "Waste room", "Medicine": "Medicine room", "Meeting": "Meeting room", "Network": "Network room", "PostRoom": "Mail room",
         "PreOp": "Pre-op", "Scrub": "Scrub room", "Security": "Security room", "Seminar": "Seminar room", "Store": "Storeroom",
         "Terrace": "Terrace", "Theatre": "Operating room", "Treatment": "Treatment room", "XRay": "X-ray", "XRayControl": "X-ray control",
         "Corner": "Corner room", "Staff": "Staff room", "Consulting": "Consulting room", "Conference": "Conference room", "Bicycles": "Bicycle room"}
INDEXED = ("ICU", "ExamBay", "Exam", "ExamW", "Consulting", "Staff", "Theatre", "Scrub", "Office")
LEAVES = {"L": "left", "R": "right"}
STAIRS = {"W": "West stair", "E": "East stair"}


def _words(stem):
    """"SoiledUtility" -> "Soiled utility"."""
    parts = re.sub(r"([a-z])([A-Z])", r"\1 \2", stem).split()
    return " ".join([parts[0], *(w.lower() if len(w) > 1 else w for w in parts[1:])]) if parts else ""


def _room(stem):
    """The name of a room, with a letter of its own kept at the end ("SeminarA" -> "Seminar room A")."""
    if stem in ROOMS:
        return ROOMS[stem]
    letter = re.fullmatch(r"(.*[a-z])([A-Z])", stem) or re.fullmatch(r"(ICU|CT)([A-Z])", stem)
    if letter:
        return f"{_room(letter[1])} {letter[2]}"
    return ROOMS.get(stem) or _words(stem)


def _door(stem, number):
    """The label of an inside door from its stem (without "Door") and its number (a string, maybe empty)."""
    if stem in ("", "N"):                                  # a school's classroom doors: "Door101", "Door101B"
        return f"Room {number} door"
    if stem == "Bath" and len(number) == 3:
        return f"Room {number} bathroom door"
    if stem.startswith("Stair"):
        name = STAIRS.get(stem[5:], f"Stair {number}" if stem == "Stair" else stem)
        return f"{name} door"
    return f"{_room(stem)} door"


def _named(name):
    """(label, floor) of an elevator, a stair door or an office door, or None for another role."""
    car = re.fullmatch(r"LiftCar(Door)?([A-Z])?", name)
    if car:
        return " ".join(x for x in ("Elevator", car[2], "car door" if car[1] else "") if x), ""
    lift = re.fullmatch(r"Lift([A-Z])?(\d+)", name)
    if lift:
        return " ".join(x for x in ("Elevator", lift[1], "door") if x), lift[2]
    stair = re.fullmatch(r"DoorStair(?:([WE])_|(\d+)_)(\d+)", name)
    if stair:
        return f"{STAIRS[stair[1]] if stair[1] else 'Stair ' + stair[2]} door", stair[3]
    office = re.fullmatch(r"Door(Office|Corner)(\d+)_(\d+)", name)
    if office:
        return f"{_room(office[1])} {office[3]} door", office[2]
    return None


def _split_door(name):
    """(stem, number, letter after the number) of "Door<stem><number><letter>", or None. Without a number, a last capital is the letter."""
    door = re.fullmatch(r"Door([A-Za-z]*)(\d*)([A-Z]?)", name)
    if not door:
        return None
    stem, number, again = door.groups()
    if not number and stem[-1:].isupper():
        stem, again = stem[:-1], stem[-1]
    return stem, number, again


def _numbered(stem, number, again):
    """(label, floor) of an inside door from the pieces of its role."""
    if number and stem == "" or stem == "Bath":
        return _door(stem, number) + (f" {again}" if again else ""), ""
    if not number:
        return _door(stem + again, ""), ""
    if stem in INDEXED:
        return f"{_room(stem)} {number} door", ""
    return _door(stem + again, ""), number                  # the number is the floor


def _label_and_floor(name):
    """(label, floor) of a role without its leaf."""
    if name in FIXED:
        return FIXED[name], ""
    named = _named(name)
    if named:
        return named
    door = _split_door(name)
    return _numbered(*door) if door else (_words(name.replace("_", " ")), "")


def building_label(role):
    """The label of one role of a walk-through building."""
    name, leaf = (role[:-2], LEAVES[role[-1]]) if role[-2:] in ("_L", "_R") else (role, "")
    label, floor = _label_and_floor(name)
    return ", ".join(x for x in (label, f"floor {floor}" if floor else "", leaf) if x)


def building_labels(parts):
    """{role: {label, short, group}} for the `parts` of a walk-through building: the elevator cars apart from the doors."""
    out = {}
    for role, p in parts.items():
        label = building_label(role)
        car = p.get("kind") == "lift"
        # the buttons are listed one floor at a time, under the "Doors" heading
        short = label if car else re.sub(r", floor \d+", "", label.replace(" door", "", 1))
        out[role] = {"label": label, "short": label if role == "RevolvingDoor" else short, "group": "Other" if car else "Doors"}
    return out
