"""Hand gadgets (art/scripts/gadget_*.py; docs/assets/briefs/gadgets.md): how the models are built, described and painted.

Plain data like catalog_camp.py, for catalog.py to merge (BUILD_GADGET, ASSETS_GADGET and PAINTS_GADGET). A further gadget group adds
its rows with `_group` and its colors to PAINTS_GADGET.
"""

GADGET = "sci-fi/gadget/"
SCANNERS = "sg-scanner"
TRACKERS = "sg-tracker"
COMMUNICATORS = "sg-communicator"
REPAIR_DRONES = "sg-repair-drone"
GRENADES = "sg-grenade"
COMMON_TAGS = "sci-fi gadget device handheld field gear new"

BUILD_GADGET, ASSETS_GADGET, PAINTS_GADGET = {}, {}, {}


def _group(name, script, tags, rows):
    """One build group. Each row is (id, name, type, extra tags, variant group or None); `tags` go on every model of the group."""
    BUILD_GADGET[name] = {"script": script, "ids": [row[0] for row in rows]}
    for aid, label, type_, extra, group in rows:
        words = f"{COMMON_TAGS} {tags} {extra}".split()
        ASSETS_GADGET[aid] = {"name": label, "type": type_, "tags": " ".join(dict.fromkeys(words)), "group": group}


_group("gadget_sense", "gadget_sense.py", "sensor screen", (
    ("SG_Scanner_01", "Pistol-grip scanner", GADGET + "scanner", "scanner dish trigger ranger expedition", SCANNERS),
    ("SG_Scanner_02", "Folding scanner", GADGET + "scanner", "scanner tricorder lid keys ranger expedition", SCANNERS),
    ("SG_Scanner_03", "Hoop wand", GADGET + "scanner", "scanner wand loop medical clinic", SCANNERS),
    ("SG_BioScanner_01", "Medical scanner", GADGET + "medical", "scanner probe heart health clinic", None),
    ("SG_Tracker_01", "Two-handed tracker", GADGET + "tracker", "radar motion sweep ranger expedition", TRACKERS),
    ("SG_Tracker_02", "Pointer tracker", GADGET + "tracker", "compass arrow dome brass salvage", TRACKERS),
    ("SG_TrackerTags_01", "Tag case", GADGET + "tracker", "tags beacons case map ranger", TRACKERS),
    ("SG_Goggles_01", "Scanner goggles", GADGET + "goggles", "goggles lenses eyewear salvage steampunk", None),
))

_group("gadget_talk", "gadget_talk.py", "communication radio", (
    ("SG_Communicator_01", "Swing-arm communicator", GADGET + "communicator", "microphone handset ranger", COMMUNICATORS),
    ("SG_Communicator_02", "Field radio", GADGET + "communicator", "walkie-talkie aerial handset ranger", COMMUNICATORS),
    ("SG_Communicator_03", "Collar clip communicator", GADGET + "communicator", "badge clip speaker clinic", COMMUNICATORS),
    ("SG_EarPiece_01", "Ear hook on charging stand", GADGET + "earpiece", "headset microphone charger clinic", None),
    ("SG_Translator_01", "Two-way translator", GADGET + "translator", "horns speaker desk clinic", "sg-translator"),
    ("SG_Translator_02", "Translator collar", GADGET + "translator", "neck band wearable speaker clinic", "sg-translator"),
))

_group("gadget_drones", "gadget_drones.py", "drone robot repair", (
    ("SG_RepairDrone_01", "Hover repair drone", GADGET + "drone", "flying rotors fans welder ranger", REPAIR_DRONES),
    ("SG_RepairDrone_02", "Walking repair drone", GADGET + "drone", "legs walker welder rack ranger", REPAIR_DRONES),
    ("SG_RepairDrone_03", "Tracked repair drone", GADGET + "drone", "tracks crane drawer pincer lamp ranger", REPAIR_DRONES),
    ("SG_DroneDock_01", "Drone dock", GADGET + "drone", "landing pad charger cable ranger", None),
))


def _paint(ids, base, parts, presets):
    """Give each of `ids` (without SG_) the same PAINTS entry: `parts` is {name: swatch as built}, a preset is its swatches in that
    order; presets with more swatches than a model has parts are cut to fit, underscores in a name read as spaces."""
    for aid in ids.split():
        PAINTS_GADGET[f"SG_{aid}"] = {"base": base, "parts": parts, "presets": {
            name.replace("_", " "): {"set": dict(zip(parts, swatches))} for name, swatches in presets.items()}}


# Ranger: case, trim, rubber, then small metal and markings
def _ranger(ids, parts, base="Orange"):
    presets = {
        "Orange": ("basket_orange", "office_dark", "rubber", "metal_galv", "hi_vis"),
        "Olive": ("fabric_green", "khaki_dark", "black", "tan", "paint_yellow"),
        "Sand": ("tan", "dark_brown", "khaki_dark", "wood_grey", "basket_orange"),
        "Night": ("navy", "black", "metal_dark", "office_grey", "label_red"),
        "Blue": ("truck_blue", "office_grey", "navy", "paint_white", "label_white"),
        "Yellow": ("paint_yellow", "metal_dark", "black", "paint_white", "label_red"),
    }
    presets.pop(base)                             # the color as built is no preset of its own
    _paint(ids, base, parts, presets)


_ranger("Scanner_01", {"Case": "basket_orange", "Trim": "office_dark", "Grip and bumpers": "rubber", "Side plates": "metal_galv",
                       "Trigger and rim": "hi_vis"})
_ranger("Scanner_02", {"Case": "basket_orange", "Deck and bezel": "office_dark", "Bumpers": "rubber", "Keys": "metal_galv",
                       "Stripes and rings": "hi_vis"})
_ranger("Tracker_01", {"Case": "basket_orange", "Grip caps": "office_dark", "Grips": "rubber", "Antenna": "metal_galv",
                       "Buttons and tips": "hi_vis"})
_ranger("TrackerTags_01", {"Lid and deck": "truck_blue", "Tray": "office_dark", "Bumpers": "rubber", "Hinge": "metal_galv",
                           "Tag legs": "hi_vis"}, base="Blue")
_ranger("Communicator_01", {"Case": "basket_orange", "Face plate": "office_dark", "Bumpers": "rubber", "Microphone arm": "metal_galv",
                            "Key and tip": "hi_vis"})
_ranger("Communicator_02", {"Case": "fabric_green", "Face plate": "office_dark", "Antenna and bumpers": "rubber",
                            "Loop and grille": "metal_galv", "Keys and bar": "hi_vis"}, base="Olive")
_ranger("RepairDrone_01", {"Shell": "basket_orange", "Frame": "office_dark", "Skids": "rubber", "Rotors": "metal_galv",
                           "Cap and hubs": "hi_vis"})
_ranger("RepairDrone_02", {"Shell": "paint_yellow", "Frame and legs": "office_dark", "Feet": "rubber", "Joints": "metal_galv",
                           "Waist band": "hi_vis"}, base="Yellow")
_ranger("RepairDrone_03", {"Deck and cabinet": "truck_blue", "Chassis": "office_dark", "Tracks": "rubber",
                           "Wheels and drawer": "metal_galv", "Pincer and pins": "hi_vis"}, base="Blue")
_ranger("DroneDock_01", {"Pad and post": "fabric_green", "Landing face": "office_dark", "Cable": "rubber",
                         "Post column": "metal_galv", "Landing marks": "hi_vis"}, base="Olive")


# ---- projectors and wrist gear --------------------------------------------------------------------------------------------------

_group("gadget_wear", "gadget_wear.py", "screen wearable", (
    ("SG_HoloProjector_01", "Pocket globe projector", GADGET + "projector", "hologram globe puck ranger", "sg-holo"),
    ("SG_HoloProjector_02", "Tripod map projector", GADGET + "projector", "hologram terrain map tripod ranger", "sg-holo"),
    ("SG_WristUnit_01", "Wrist computer", GADGET + "wrist", "cuff keys screen ranger", "sg-wrist"),
    ("SG_WristUnit_02", "Forearm unit", GADGET + "wrist", "bracer cells dish salvage", "sg-wrist"),
))

_ranger("HoloProjector_01", {"Side band": "paint_yellow", "Top": "office_dark", "Foot": "rubber",
                             "Lens ring and keys": "metal_galv"}, base="Yellow")
_ranger("HoloProjector_02", {"Head and collars": "basket_orange", "Upper legs": "office_dark", "Feet": "rubber",
                             "Lower legs": "metal_galv", "Status light": "hi_vis"})
_ranger("WristUnit_01", {"Cuff and lid": "truck_blue", "Deck": "office_dark", "Cuff ends": "rubber", "Keys and hinge": "metal_galv",
                         "Buttons": "hi_vis"}, base="Blue")
_paint("WristUnit_02", "Leather", {"Bracer": "leather_brown", "Straps": "metal_dark", "Cell caps and buckles": "gold",
                                   "Bands and winding": "copper", "Plate and hinge": "metal_galv"}, {
    "Iron": ("black", "office_grey", "metal_galv", "rust", "office_dark"),
    "Tan": ("tan", "dark_brown", "copper", "gold", "wood_grey"),
    "Blackened": ("dark_brown", "black", "metal_dark", "office_grey", "rust_dark"),
    "Verdigris": ("khaki_dark", "leaf_dark", "tile_green", "gold", "cream"),
})


# Clinic: white shell, one band color, metal, then the second color
def _clinic(ids, parts):
    _paint(ids, "White and teal", parts, {
        "Blue_band": ("porcelain", "label_blue", "office_grey", "navy"),
        "Red_band": ("enamel_cream", "label_red", "copper", "rust_dark"),
        "Green_band": ("enamel_cream", "tile_green", "gold", "leaf_dark"),
        "Graphite": ("office_grey", "tile_blue", "metal_dark", "black"),
        "Night": ("navy", "egg_blue", "black", "office_grey"),
    })


_clinic("Scanner_03", {"Hoop and handle": "enamel_white", "Sleeve and bands": "trailer_teal", "Neck": "metal_galv",
                       "Button": "hi_vis"})
_clinic("BioScanner_01", {"Shell": "enamel_white", "Strap and panels": "trailer_teal", "Lens ring and vent": "metal_galv",
                          "Finger tab": "hi_vis"})
_clinic("Communicator_03", {"Shell": "enamel_white", "Band and pad": "trailer_teal", "Clip": "metal_galv", "Bar surround": "office_dark"})
_clinic("EarPiece_01", {"Hook and post": "enamel_white", "Pod and foot": "trailer_teal", "Microphone arm": "metal_galv",
                        "Ear bud": "rubber"})
_clinic("Translator_01", {"Body": "enamel_white", "Horns and rim": "trailer_teal", "Speaker cover": "metal_galv",
                          "Horn lips": "label_blue"})
_clinic("Translator_02", {"Band": "enamel_white", "Pads and speaker": "trailer_teal", "Hinge": "metal_galv",
                          "Back sections": "label_blue"})

# Salvage: brass, copper and leather
_paint("Tracker_02", "Brass", {"Case and lid": "gold", "Rings": "metal_dark", "Winding and crown": "copper", "Dial": "navy",
                               "Mirror": "metal_galv"}, {
    "Iron": ("metal_galv", "black", "rust", "office_dark", "paint_white"),
    "Blackened": ("metal_dark", "black", "gold", "dark_brown", "office_grey"),
    "Copper": ("copper", "dark_brown", "gold", "leaf_dark", "cream"),
    "Verdigris": ("tile_green", "leaf_dark", "gold", "black", "cream"),
})
_paint("Goggles_01", "Brass and leather", {"Strap and eyecups": "leather_brown", "Rims": "gold", "Tubes and windings": "copper",
                                           "Fittings": "metal_dark", "Lens seats": "navy"}, {
    "Iron": ("black", "metal_galv", "office_grey", "rust_dark", "office_dark"),
    "Blackened": ("dark_brown", "metal_dark", "black", "gold", "black_b"),
    "Copper": ("tan", "copper", "gold", "dark_brown", "leaf_dark"),
    "Verdigris": ("khaki_dark", "tile_green", "leaf_dark", "black", "dark_brown"),
})


# ---- tools ------------------------------------------------------------------------------------------------------------------------

_group("gadget_tools", "gadget_tools.py", "tool equipment", (
    ("SG_MultiTool_01", "Drum multi-tool", GADGET + "tool", "multitool drum blade torch brass salvage", "sg-multitool"),
    ("SG_MultiTool_02", "Fold-out multi-tool", GADGET + "tool", "multitool knife pincer probe ranger", "sg-multitool"),
    ("SG_PlasmaCutter_01", "Plasma cutter with tank", GADGET + "tool", "torch welder cutter tanks gauge valve salvage", None),
    ("SG_GripClamp_01", "Lifting clamp", GADGET + "tool", "clamp claws grabber handle ranger", None),
    ("SG_FieldKit_01", "Open field kit", GADGET + "kit", "case toolkit vials probe ranger expedition", None),
    ("SG_SampleTubes_01", "Sample tube carrier", GADGET + "kit", "test tubes rack samples science clinic", None),
))

_paint("MultiTool_01", "Brass", {"Drum and collars": "gold", "Dark bands": "metal_dark", "Grip": "leather_brown",
                                 "Pipe and torch": "copper", "Bits": "metal_galv"}, {
    "Iron": ("metal_galv", "black", "dark_brown", "rust", "office_grey"),
    "Blackened": ("metal_dark", "black", "tan", "gold", "office_grey"),
    "Copper": ("copper", "dark_brown", "khaki_dark", "gold", "wood_grey"),
    "Verdigris": ("tile_green", "leaf_dark", "dark_brown", "gold", "cream"),
})
_ranger("MultiTool_02", {"Case": "basket_orange", "Side panels": "office_dark", "Bumpers": "rubber", "Arms": "metal_galv",
                         "Pin caps": "hi_vis"})
_paint("PlasmaCutter_01", "Copper", {"Tanks and nozzle": "copper", "Fittings": "gold", "Base and straps": "metal_dark",
                                     "Torch grip": "leather_brown", "Hose": "rubber"}, {
    "Iron": ("metal_galv", "office_grey", "black", "dark_brown", "rust_dark"),
    "Verdigris": ("tile_green", "gold", "leaf_dark", "khaki_dark", "black"),
    "Oxygen": ("truck_blue", "paint_white", "office_dark", "black", "navy"),
    "Danger": ("label_red", "metal_galv", "black", "dark_brown", "office_dark"),
})
_ranger("GripClamp_01", {"Body": "truck_blue", "Deck and joints": "office_dark", "Grip and heels": "rubber",
                         "Posts and shins": "metal_galv", "Button and pins": "hi_vis"}, base="Blue")
_ranger("FieldKit_01", {"Case": "fabric_green", "Deck": "office_dark", "Bumpers": "rubber", "Latches and hinges": "metal_galv",
                        "Stripes and tools": "hi_vis"}, base="Olive")
_clinic("SampleTubes_01", {"Tray": "enamel_white", "Caps and panels": "trailer_teal", "Rail and bail": "metal_galv",
                           "Grip": "rubber"})


# ---- power and implants -----------------------------------------------------------------------------------------------------------

_group("gadget_power", "gadget_power.py", "power implant", (
    ("SG_HandCell_01", "Two hand cells", GADGET + "power", "battery cells charge ranger", "sg-cell"),
    ("SG_BlockCell_01", "Block cell with handle", GADGET + "power", "battery power pack terminals ranger", "sg-cell"),
    ("SG_CellCharger_01", "Cell charger", GADGET + "power", "battery charger dock plug ranger", None),
    ("SG_Injector_01", "Implant injector", GADGET + "medical", "syringe vial needle clinic", None),
    ("SG_Implant_01", "Nerve implant in case", GADGET + "medical", "chip cybernetic case nerve", "sg-implant"),
    ("SG_Implant_02", "Eye implant on stand", GADGET + "medical", "cybernetic eye lens stand", "sg-implant"),
))

_ranger("HandCell_01", {"Charged cell": "truck_blue", "Spent cell": "metal_dark", "Caps and clip": "rubber",
                        "Contact rings": "copper", "Back labels": "hi_vis"}, base="Blue")
_ranger("BlockCell_01", {"Case": "paint_yellow", "Deck and windows": "office_dark", "Feet and grip": "rubber",
                         "Handle and latches": "metal_galv", "Latch tips": "basket_orange"}, base="Yellow")
_ranger("CellCharger_01", {"Cells": "truck_blue", "Dock": "office_dark", "Cell caps and cable": "rubber",
                           "Sockets": "metal_galv", "Side tag": "hi_vis"}, base="Blue")
_clinic("Injector_01", {"Shell": "enamel_white", "Grip and panels": "trailer_teal", "Needle guard": "metal_galv",
                        "Plunger and trigger": "hi_vis"})
_paint("Implant_01", "Gray and gold", {"Case": "metal_dark", "Latches and badge": "gold", "Cushion": "fabric_red",
                                       "Chip legs": "metal_galv", "Chip": "black"}, {
    "Ivory": ("enamel_cream", "copper", "fabric_blue", "gold", "dark_brown"),
    "Clinic": ("enamel_white", "trailer_teal", "egg_blue", "office_grey", "navy"),
    "Field": ("fabric_green", "tan", "khaki_dark", "wood_grey", "black_b"),
    "Night": ("navy", "metal_galv", "black", "gold", "office_dark"),
})
_paint("Implant_02", "Steel and gold", {"Eyeball": "metal_galv", "Cup and lens ring": "gold", "Base": "metal_dark",
                                        "Rear plug": "copper"}, {
    "Ivory": ("enamel_cream", "copper", "dark_brown", "gold"),
    "Porcelain": ("porcelain", "label_blue", "navy", "office_grey"),
    "Blackened": ("black", "metal_galv", "office_dark", "rust"),
    "Brass": ("gold", "copper", "leather_brown", "metal_galv"),
})

# ---- beams, launchers and the shield ----------------------------------------------------------------------------------------------

_group("gadget_beams", "gadget_beams.py", "weapon toy prop", (
    ("SG_StunBaton_01", "Stun baton", GADGET + "stun", "baton spark prongs charger salvage", "sg-stun"),
    ("SG_StunPistol_01", "Stun pistol", GADGET + "stun", "pistol fork spark stand clinic", "sg-stun"),
    ("SG_BeamPistol_01", "Beam pistol", GADGET + "beam", "pistol crystal ray gun brass salvage", "sg-beam"),
    ("SG_BeamRifle_01", "Beam rifle", GADGET + "beam", "rifle tube bipod ranger expedition", "sg-beam"),
    ("SG_NetLauncher_01", "Net launcher", GADGET + "launcher", "net capture weights ranger", "sg-launcher"),
    ("SG_GrappleLauncher_01", "Grapple launcher", GADGET + "launcher", "grapple hook cable drum salvage", "sg-launcher"),
    ("SG_ShieldEmitter_01", "Forearm shield", GADGET + "shield", "shield energy hexagon arm brace", None),
))

_paint("StunBaton_01", "Yellow", {"Guard and pommel": "paint_yellow", "Dock and shaft": "metal_dark", "Winding and dock band": "copper",
                                  "Grip": "rubber", "Head insulators": "enamel_white"}, {
    "Orange": ("basket_orange", "office_dark", "gold", "black", "porcelain"),
    "Night": ("navy", "black", "metal_galv", "office_grey", "label_red"),
    "Olive": ("fabric_green", "khaki_dark", "gold", "dark_brown", "cream"),
    "Red": ("label_red", "black", "gold", "office_dark", "paint_white"),
})
_clinic("StunPistol_01", {"Shell": "enamel_white", "Grip and waist": "trailer_teal", "Forks and cell": "metal_galv",
                          "Trigger": "hi_vis"})
_paint("BeamPistol_01", "Copper", {"Cage and fins": "copper", "Nozzle and rings": "gold", "Receiver": "metal_dark",
                                   "Grip": "leather_brown", "Stand": "wood_dark"}, {
    "Iron": ("metal_galv", "office_grey", "black", "dark_brown", "log"),
    "Verdigris": ("tile_green", "gold", "leaf_dark", "black", "dark_brown"),
    "Blackened": ("black", "metal_galv", "office_dark", "rust_dark", "wood_grey"),
    "Gilded": ("gold", "copper", "dark_brown", "black", "tan"),
})
_ranger("BeamRifle_01", {"Case and muzzle": "paint_yellow", "Frame and sight": "office_dark", "Grips and pads": "rubber",
                         "Barrel and legs": "metal_galv", "Trigger": "hi_vis"}, base="Yellow")
_ranger("NetLauncher_01", {"Mouth and breech": "basket_orange", "Receiver and straps": "office_dark", "Grips and hose": "rubber",
                           "Gas bottle": "metal_galv", "Rim and trigger": "hi_vis"})
_paint("GrappleLauncher_01", "Copper", {"Barrel and drum": "copper", "Bands and dial": "gold", "Receiver": "metal_dark",
                                        "Hook": "metal_galv", "Grips and straps": "leather_brown"}, {
    "Iron": ("office_grey", "metal_galv", "black", "office_dark", "dark_brown"),
    "Verdigris": ("tile_green", "gold", "leaf_dark", "cream", "khaki_dark"),
    "Blackened": ("black", "rust", "office_dark", "metal_galv", "dark_brown"),
    "Red": ("label_red", "gold", "black", "metal_galv", "tan"),
})
_paint("ShieldEmitter_01", "Blue", {"Boss and nodes": "truck_blue", "Brace": "office_dark", "Ribs": "metal_galv",
                                    "Straps": "leather_brown", "Handle and pads": "rubber"}, {
    "Orange": ("basket_orange", "metal_dark", "office_grey", "black", "black_b"),
    "Olive": ("fabric_green", "khaki_dark", "tan", "dark_brown", "black"),
    "White": ("enamel_white", "office_grey", "trailer_teal", "label_blue", "office_dark"),
    "Brass": ("gold", "dark_brown", "copper", "tan", "black"),
})


# ---- thrown and set devices -------------------------------------------------------------------------------------------------------

_group("gadget_traps", "gadget_traps.py", "trap device toy prop", (
    ("SG_Grenade_01", "Stun ball", GADGET + "grenade", "ball lever pin thrown", GRENADES),
    ("SG_Grenade_02", "Foam canister", GADGET + "grenade", "canister foam glass nozzles thrown", GRENADES),
    ("SG_Grenade_03", "Throwing disc", GADGET + "grenade", "disc blades ring thrown", GRENADES),
    ("SG_SnareRing_01", "Snare trap", GADGET + "trap", "snare petals jaws pedal capture ranger", None),
    ("SG_TripBeam_01", "Trip beam posts", GADGET + "trap", "laser alarm stakes battery ranger", None),
    ("SG_Lure_01", "Noise lure", GADGET + "trap", "lure horn clockwork windup salvage", None),
))

_paint("Grenade_01", "Blue", {"Ball": "truck_blue", "Foot and band rims": "office_dark", "Lever": "hi_vis", "Cap and plates": "metal_galv",
                              "Ring pin": "gold"}, {
    "Orange": ("basket_orange", "rubber", "paint_white", "office_grey", "copper"),
    "Olive": ("fabric_green", "khaki_dark", "paint_yellow", "tan", "metal_dark"),
    "Night": ("navy", "black", "label_red", "metal_dark", "office_grey"),
    "White": ("enamel_white", "trailer_teal", "label_blue", "office_grey", "navy"),
})
_paint("Grenade_02", "Yellow", {"Caps": "paint_yellow", "Twist top and bars": "office_dark", "Nozzles": "metal_galv",
                                "Top handle": "hi_vis"}, {
    "Orange": ("basket_orange", "rubber", "office_grey", "paint_white"),
    "Olive": ("fabric_green", "khaki_dark", "tan", "paint_yellow"),
    "Blue": ("truck_blue", "navy", "paint_white", "label_white"),
    "White": ("enamel_white", "trailer_teal", "gold", "label_red"),
})
_paint("Grenade_03", "Steel", {"Blades": "metal_galv", "Charge cells": "truck_blue", "Finger ring": "rubber"}, {
    "Orange": ("office_dark", "basket_orange", "black"),
    "Olive": ("khaki_dark", "fabric_green", "dark_brown"),
    "Brass": ("gold", "copper", "leather_brown"),
    "Night": ("metal_dark", "label_red", "black"),
})
_paint("SnareRing_01", "Olive", {"Jaws and ring": "fabric_green", "Jaw backs": "khaki_dark", "Teeth and lugs": "metal_galv",
                                 "Pedal and floor": "office_dark", "Treadle": "hi_vis"}, {
    "Orange": ("basket_orange", "office_dark", "office_grey", "metal_dark", "paint_white"),
    "Sand": ("tan", "dark_brown", "wood_grey", "khaki_dark", "basket_orange"),
    "Night": ("navy", "black", "office_grey", "metal_dark", "label_red"),
    "Iron": ("metal_dark", "black", "rust", "office_dark", "paint_yellow"),
})
_paint("TripBeam_01", "Orange", {"Heads": "basket_orange", "Caps and feet": "office_dark", "Stakes and panels": "metal_galv",
                                 "Battery": "fabric_green", "Collars": "hi_vis"}, {
    "Yellow": ("paint_yellow", "metal_dark", "office_grey", "khaki_dark", "label_red"),
    "Blue": ("truck_blue", "navy", "paint_white", "office_grey", "label_white"),
    "Night": ("navy", "black", "metal_dark", "office_dark", "office_grey"),
    "White": ("enamel_white", "trailer_teal", "copper", "label_blue", "black"),
})
_paint("Lure_01", "Brass", {"Horn and dials": "gold", "Drum": "truck_blue", "Trim and grille": "office_dark", "Legs": "metal_galv",
                            "Key and horn lip": "copper"}, {
    "Orange": ("basket_orange", "office_grey", "black", "metal_dark", "hi_vis"),
    "Olive": ("paint_yellow", "fabric_green", "khaki_dark", "tan", "dark_brown"),
    "Red": ("enamel_cream", "label_red", "dark_brown", "gold", "rust_dark"),
    "Iron": ("metal_galv", "metal_dark", "black", "office_grey", "rust"),
})
