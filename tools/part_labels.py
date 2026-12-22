"""What a moving part is called on the page: {label, short, group} for every role in a model's `parts` (standard library only).

A role is the GLB node's name ("Door_FL", "Drawer2", "ShipLeg_1"). Its side words are kept as the role has them (a car's left is the driver's), and
numbered drawers are named by where their pivots are, the top one first. A walk-through building (one with an elevator car, kind "lift") has its own
rules, in building_labels.py.
"""
import re

from building_labels import building_labels

# side codes at the end of a role -> words in front of the noun
SIDES = {"L": "left", "Left": "left", "R": "right", "Right": "right", "Front": "front", "Rear": "rear", "Back": "back",
         "FL": "front left", "FR": "front right", "ML": "middle left", "MR": "middle right", "RL": "rear left", "RR": "rear right",
         "UL": "upper left", "UR": "upper right", "LL": "lower left", "LR": "lower right"}
# roles the splitting below would not word well
FIXED = {"DoorFreezer": "Freezer door", "DrawerFreezer": "Freezer drawer", "GloveBox": "Glove box", "ShipRamp": "Ramp",
         "ZipPull": "Zipper pull"}
GROUPS = {"door": "Doors", "drawer": "Drawers", "lid": "Lids", "wheel": "Wheels", "wheels": "Wheels"}
GROUP_NAMES = (*dict.fromkeys(GROUPS.values()), "Other")
# the drawers' names by how many there are, top first
STACKS = {2: ("Top", "Bottom"), 3: ("Top", "Middle", "Bottom")}
DRAWER = re.compile(r"Drawer\d+")


def _sentence(words):
    return (words[0].upper() + words[1:]) if words else words


def _role_label(role):
    """The label of one role on its own."""
    if role in FIXED:
        return FIXED[role]
    stem = role.rstrip("0123456789")
    number = role[len(stem):]
    if number:
        stem = stem.removesuffix("_")
    if stem == "ShipLeg":
        return f"Landing leg {number}"
    words = re.sub(r"([a-z])([A-Z])", r"\1 \2", stem.replace("_", " ")).split()
    side = SIDES.get(words[-1]) if len(words) > 1 else None
    if side:
        words = words[:-1]
        if words[0] == "Rear":                  # RearDoor_L: the rear left door
            side, words = f"rear {side}", words[1:]
    label = " ".join(w.lower() for w in words)
    if side:
        label = f"{side} {label}"
    return _sentence(f"{label} {number}" if number else label)


def _group(label):
    for word in reversed(label.lower().split()):
        if word in GROUPS:
            return GROUPS[word]
    return "Other"


def _short(label, group):
    """The text of the button under the group's heading: the label without the noun the heading already says."""
    if group == "Other":
        return label
    words = [w for w in label.split() if GROUPS.get(w.lower()) != group]
    return _sentence(" ".join(words)) if words else label


def _entry(label, short=None):
    group = _group(label)
    return {"label": label, "short": short or _short(label, group), "group": group}


def _drawers(parts):
    """The numbered drawers of a model, named by their pivots (glTF space: y up, x to the viewer's right)."""
    roles = sorted((r for r in parts if DRAWER.fullmatch(r)), key=lambda r: (-round(parts[r]["pivot"][1], 2), parts[r]["pivot"][0]))
    if len(roles) < 2:
        return {r: _entry("Drawer") for r in roles}
    heights = {round(parts[r]["pivot"][1], 2) for r in roles}
    if len(heights) == 1 and len(roles) == 2:
        return {r: _entry(f"{side} drawer") for r, side in zip(roles, ("Left", "Right"))}
    if len(heights) == len(roles) and len(roles) in STACKS:
        return {r: _entry(f"{place} drawer") for r, place in zip(roles, STACKS[len(roles)])}
    ends = {1: " (top)"} if len(heights) == len(roles) else {}
    return {r: _entry(f"Drawer {n}{ends.get(n, '')}", f"{n}{ends.get(n, '')}") for n, r in enumerate(roles, 1)}


def part_labels(parts):
    """{role: {label, short, group}} for the `parts` of one manifest entry."""
    if any(p.get("kind") == "lift" for p in parts.values()):
        return building_labels(parts)
    drawers = _drawers(parts)
    return {role: drawers.get(role) or _entry(_role_label(role)) for role in parts}


def apply_part_labels(assets):
    """Write label, short and group into every parts entry of the manifest's `assets`."""
    for a in assets:
        for role, names in part_labels(a.get("parts") or {}).items():
            a["parts"][role].update(names)
