"""Mad scientist's laboratory (art/scripts/lab_*.py; docs/assets/briefs/mad-lab.md): how it is built, described and painted.

Plain data like catalog_camp.py; catalog.py merges BUILD_LAB, ASSETS_LAB and PAINTS_LAB.
"""

LAB = "sci-fi/laboratory/"
COMMON_TAGS = "sci-fi laboratory lab mad-science"

BUILD_LAB, ASSETS_LAB, PAINTS_LAB = {}, {}, {}


def _group(name, script, tags, rows):
    """One build group. Each row is (id, name, type, extra tags, variant group or None); `tags` go on every model of the group."""
    BUILD_LAB[name] = {"script": script, "ids": [row[0] for row in rows]}
    for aid, label, type_, extra, group in rows:
        words = f"{COMMON_TAGS} {tags} {extra}".split()
        ASSETS_LAB[aid] = {"name": label, "type": type_, "tags": " ".join(dict.fromkeys(words)), "group": group}


_group("lab_electric", "lab_electric.py", "electric", (
    ("ML_TeslaCoil_01", "Tesla coil", LAB + "coil", "new spark lightning copper light sound", None),
    ("ML_KnifeSwitch_01", "Big knife switch", LAB + "switch", "weathered wall power lever", None),
    ("ML_TeslaCoil_02", "Table Tesla coil", LAB + "coil", "new spark gap leyden jar copper light sound", None),
    ("ML_JacobsLadder_01", "Jacob's ladder", LAB + "arc", "weathered spark transformer climbing light sound", None),
    ("ML_PlasmaGlobe_01", "Plasma globe", LAB + "lamp", "new glass lightning threads light sound", None),
    ("ML_VanDeGraaff_01", "Van de Graaff generator", LAB + "generator", "new static spark belt crank light sound", None),
    ("ML_KnifeSwitch_02", "Triple knife switch board", LAB + "switch", "weathered wall power lever lamps", None),
    ("ML_WallLever_01", "Wall lever", LAB + "switch", "weathered wall power quadrant handle", None),
    ("ML_FuseBoard_01", "Fuse board", LAB + "panel", "weathered wall fuses meter blown", None),
    ("ML_GaugePanel_01", "Gauge panel", LAB + "panel", "weathered wall dials valves pipes pressure sound", None),
    ("ML_Generator_01", "Dynamo with flywheel", LAB + "generator", "weathered dynamo belt crank coils light sound", None),
    ("ML_BatteryBank_01", "Battery bank", LAB + "battery", "weathered jars acid rack power sound", None),
    ("ML_ValveRack_01", "Glowing valve rack", LAB + "rack", "new tubes vacuum filaments meters light sound", None),
    ("ML_LightningRod_01", "Lightning mast with winch", LAB + "mast", "weathered rod insulators winch spark light sound", None),
))

_group("lab_specimens", "lab_specimens.py", "specimen", (
    ("ML_BrainJar_01", "Brain in a jar", LAB + "specimen", "new brain glass jar fluid wires light", None),
    ("ML_EyesJar_01", "Jar of eyes", LAB + "specimen", "new eyes glass jar lid", None),
    ("ML_SpecimenTank_01", "Specimen tank with a creature", LAB + "tank", "new glass creature swimmer harness light sound", "ml-tank"),
    ("ML_SpecimenTank_02", "Specimen tank, empty", LAB + "tank", "new glass open door harness", "ml-tank"),
    ("ML_SpecimenTank_03", "Specimen tank, broken", LAB + "tank", "damaged broken glass shards spill hose sound", "ml-tank"),
    ("ML_OperatingTable_01", "Tilting table", LAB + "table", "weathered operating straps crank wheel", None),
    ("ML_ElectrodeHelmet_01", "Electrode helmet", LAB + "apparatus", "new brain copper coils wires light sound", None),
    ("ML_HandDome_01", "Hand under a dome", LAB + "specimen", "new hand stitched glass dome spark light sound", None),
    ("ML_Cage_01", "Small cage", LAB + "cage", "weathered bars door latch", "ml-cage"),
    ("ML_Cage_02", "Large cage", LAB + "cage", "weathered iron bars rivets door lock", "ml-cage"),
    ("ML_BitingPlant_01", "Biting plant", LAB + "plant", "new teeth jaw pot creature sound", None),
))


def _paint(aid, base, parts, **presets):
    """The PAINTS entry of `aid`: `parts` is {name: swatch as built, or a tuple of them}, a preset is its swatches in that order,
    underscores in its name read as spaces. A tuple in a preset gives the swatches of its section one each; one swatch paints all."""
    PAINTS_LAB[aid] = {"base": base, "parts": parts, "presets": {
        name.replace("_", " "): _preset(parts, swatches) for name, swatches in presets.items()}}


def _preset(parts, swatches):
    chosen, also = {}, {}
    for (part, built), value in zip(parts.items(), swatches):
        chosen[part] = value if isinstance(value, str) else value[0]
        if not isinstance(value, str):
            also.update(zip(built[1:], value[1:]))
    return {"set": chosen, "also": also} if also else {"set": chosen}


_paint("ML_TeslaCoil_01", "Brown", {"Box": "wood_light", "Top and plinth": ("wood_dark", "porcelain"),
       "Winding": ("copper", "leather_brown"), "Toroid": "office_grey", "Lights": "glow_violet"},
       Chocolate=("log", "dark_brown", "gold", "metal_galv", "glow_cyan"),
       Olive=("fabric_green", "leaf_dark", "copper", "office_grey", "glow_green"),
       Graphite=("office_dark", "metal_dark", "gold", "alien_gold", "glow_violet"),
       Black=("barn_red", "black", "gold", "porcelain", "glow_amber"),
       Unlit=("wood_light", ("wood_dark", "porcelain"), ("copper", "leather_brown"), "office_grey", "glass"))
_paint("ML_KnifeSwitch_01", "Brown", {"Board": "wood_dark", "Panel": "shingle", "Blades and jaws": ("copper", "gold"),
       "Handle and fuses": ("wood_light", "porcelain"), "Warning mark": "paint_yellow"},
       Chocolate=("dark_brown", "porcelain", "gold", "black", "label_red"),
       Chestnut=("log", "metal_dark", "alien_gold", "black", "paint_yellow"),
       Black=("black", "office_grey", "metal_galv", "label_red", "label_red"),
       Olive=("leaf_dark", "fabric_green", "copper", "black", "label_white"))
_paint("ML_TeslaCoil_02", "Brown", {"Board": ("wood_dark", "rubber"), "Winding": "copper", "Sleeve": ("metal_galv", "porcelain"),
       "Balls and rods": "gold", "Lights": "glow_violet"},
       Black=("black", "rust", "alien_gold", "metal_galv", "glow_cyan"),
       Chestnut=("log", "office_grey", "gold", "porcelain", "glow_violet"),
       Chocolate=("dark_brown", "barn_red", "metal_galv", "gold", "glow_amber"),
       Tan=("wood_light", "leaf_dark", "alien_gold", "copper", "glow_green"),
       Unlit=(("wood_dark", "rubber"), "copper", ("metal_galv", "porcelain"), "gold", "glass"))
_paint("ML_JacobsLadder_01", "Green", {"Case": "tractor_green", "Lid and feet": ("metal_dark", "metal_galv"), "Knob and caps": "gold",
       "Insulators": "porcelain", "Lights": "glow_violet"},
       Red=("barn_red", "black", "gold", "enamel_cream", "glow_cyan"),
       Blue=("truck_blue", "black", "metal_galv", "porcelain", "glow_violet"),
       Mustard=("fabric_mustard", "leaf_dark", "copper", "dark_brown", "glow_amber"),
       Gray=("office_grey", "office_dark", "copper", "dark_brown", "glow_green"),
       Unlit=("tractor_green", ("metal_dark", "metal_galv"), "gold", "porcelain", "glass"))
_paint("ML_PlasmaGlobe_01", "Brown", {"Foot": "wood_dark", "Collar and cap": "gold", "Knob": "barn_red",
       "Lights": ("glow_violet", "glow_cyan")},
       Black=("black", "metal_galv", "label_blue", ("glow_cyan", "glow_violet")),
       Chestnut=("log", "copper", "black", ("glow_green", "glow_amber")),
       Chocolate=("dark_brown", "alien_gold", "leaf_dark", ("glow_amber", "glow_red")),
       Tan=("wood_light", "metal_dark", "black", ("glow_red", "glow_amber")),
       Unlit=("wood_dark", "gold", "barn_red", "glass"))
_paint("ML_VanDeGraaff_01", "Teal", {"Case": ("trailer_teal", "metal_dark"), "Globes": ("metal_galv", "porcelain"),
       "Belt": ("cloth_red", "rubber"), "Collars": "gold", "Lights": "glow_cyan"},
       Red=("barn_red", "office_grey", "black", "gold", "glow_violet"),
       Tan=("wood_light", "copper", "leather_brown", "metal_dark", "glow_cyan"),
       Navy=("navy", "metal_galv", "paint_yellow", "copper", "glow_violet"),
       Sage=("fabric_green", "gold", "black", "copper", "glow_green"),
       Unlit=(("trailer_teal", "metal_dark"), ("metal_galv", "porcelain"), ("cloth_red", "rubber"), "gold", "glass"))
_paint("ML_KnifeSwitch_02", "Slate blue", {"Panel": "shingle", "Frame and rings": ("metal_dark", "gold"), "Blades and bar": "copper",
       "Handles": "barn_red", "Lights": "glow_amber"},
       White=("porcelain", ("dark_brown", "gold"), "copper", "black", "glow_amber"),
       Tan=("wood_light", ("wood_dark", "metal_galv"), "copper", "black", "glow_amber"),
       Sage=("fabric_green", ("leaf_dark", "gold"), "alien_gold", "black", "glow_amber"),
       Charcoal=("office_dark", ("black", "office_grey"), "metal_galv", "label_red", "glow_amber"),
       Unlit=("shingle", ("metal_dark", "gold"), "copper", "barn_red", "glass_brown"))
_paint("ML_WallLever_01", "Graphite", {"Plate": "metal_dark", "Quadrant and bolts": "gold", "Lever": "metal_galv", "Knob": "barn_red",
       "Warning sign": "paint_yellow"},
       Black=("black", "metal_galv", "office_grey", "label_red", "label_white"),
       Olive=("leaf_dark", "copper", "metal_galv", "black", "paint_yellow"),
       Brown=("wood_dark", "gold", "black", "paint_yellow", "label_red"),
       Red=("barn_red", "alien_gold", "metal_galv", "black", "label_white"))
_paint("ML_FuseBoard_01", "Tan", {"Board": "wood_light", "Molding": "wood_dark", "Fuse holders": "porcelain", "Clips and meter": "gold",
       "Wires": "cloth_red"},
       Slate_blue=("shingle", "black", "porcelain", "copper", "paint_yellow"),
       Chestnut=("log", "dark_brown", "enamel_cream", "metal_galv", "label_blue"),
       Sage=("fabric_green", "leaf_dark", "porcelain", "alien_gold", "black"),
       White=("enamel_white", "metal_dark", "black", "gold", "cloth_red"))
_paint("ML_GaugePanel_01", "Sage", {"Panel": "fabric_green", "Pipes": "copper", "Dials": ("gold", "label_white"),
       "Valve wheels": "barn_red", "Rails": "metal_dark"},
       Tan=("wood_light", "copper", "alien_gold", "black", "wood_dark"),
       Slate_blue=("shingle", "metal_galv", "copper", "label_red", "black"),
       Red=("barn_red", "gold", "metal_galv", "black", "office_dark"),
       Cream=("enamel_cream", "rust", "metal_dark", "label_blue", "metal_galv"))
_paint("ML_Generator_01", "Graphite", {"Flywheel and pulleys": "barn_red", "Coils": ("copper", "leather_brown"),
       "Frame and skids": ("metal_dark", "wood_dark"), "Fittings": "gold", "Lights": "glow_violet"},
       Charcoal=("fabric_green", "copper", ("office_dark", "log"), "gold", "glow_violet"),
       Gray=("black", "rust", ("office_grey", "wood_light"), "copper", "glow_violet"),
       Black=("truck_blue", "gold", ("black", "dark_brown"), "metal_galv", "glow_violet"),
       Slate_blue=("paint_yellow", "rust_dark", ("shingle", "black"), "alien_gold", "glow_violet"),
       Unlit=("barn_red", ("copper", "leather_brown"), ("metal_dark", "wood_dark"), "gold", "glass"))
_paint("ML_BatteryBank_01", "Tan", {"Rack": ("wood_light", "metal_dark"), "Shelf edges": "wood_dark", "Acid": "water_blue",
       "Lids and cables": "rubber", "Straps and plates": ("metal_galv", "rust")},
       Charcoal=("office_dark", "metal_dark", "food_orange", "black", "copper"),
       Chestnut=("log", "dark_brown", "glow_green", "black", "gold"),
       Sage=("fabric_green", "leaf_dark", "glow_amber", "rubber", "metal_galv"),
       Red=("barn_red", "black", "glow_cyan", "metal_dark", "alien_gold"))
_paint("ML_ValveRack_01", "Charcoal", {"Rack": ("office_dark", "metal_dark"), "Shelves": "wood_dark", "Trim": "gold",
       "Lights": "glow_amber", "Wires": "cloth_red"},
       Olive=("leaf_dark", "log", "copper", "glow_green", "black"),
       Black=("black", "shingle", "metal_galv", "glow_cyan", "label_blue"),
       Red=("barn_red", "black", "alien_gold", "glow_violet", "paint_yellow"),
       Gray=("office_grey", "dark_brown", "copper", "glow_red", "black"),
       Unlit=(("office_dark", "metal_dark"), "wood_dark", "gold", "glass_brown", "cloth_red"))
_paint("ML_LightningRod_01", "Gray", {"Mast": "office_grey", "Insulators": "porcelain", "Tip and winch": ("gold", "straw"),
       "Braces and cable": ("metal_dark", "rubber"), "Lights": "glow_violet"},
       Charcoal=("office_dark", "enamel_cream", ("copper", "tan"), "black", "glow_violet"),
       Red=("barn_red", "porcelain", ("alien_gold", "straw"), "black", "glow_violet"),
       Sage=("fabric_green", "enamel_white", ("gold", "hay"), "leaf_dark", "glow_violet"),
       Rust=("rust", "dark_brown", ("copper", "tan"), "rust_dark", "glow_violet"),
       Unlit=("office_grey", "porcelain", ("gold", "straw"), ("metal_dark", "rubber"), "glass"))
_paint("ML_BrainJar_01", "Brown", {"Base": ("wood_dark", "metal_dark"), "Trim": "gold", "Brain": "barn_red", "Brain ridges": "cloth_red",
       "Lights": "glow_green"},
       Black=("black", "alien_gold", "meat_red", "pink", "glow_violet"),
       Chestnut=("log", "copper", "glow_violet", "alien_violet", "glow_amber"),
       Sage=("fabric_green", "metal_galv", "mould", "grape_green", "glow_cyan"),
       White=("enamel_white", "office_grey", "alien_violet", "pink", "water_blue"),
       Unlit=(("wood_dark", "metal_dark"), "gold", "barn_red", "cloth_red", "glass_green"))
_paint("ML_EyesJar_01", "Brown", {"Foot": "wood_dark", "Lid and collar": "gold", "Lower irises": "truck_blue",
       "Upper irises": "tractor_green", "Top iris": "food_orange"},
       Black=("black", "office_grey", "leather_brown", "water_blue", "glow_red"),
       Chestnut=("log", "copper", "glow_green", "glow_violet", "glow_cyan"),
       Chocolate=("dark_brown", "alien_gold", "glow_violet", "food_orange", "glow_green"),
       Red=("barn_red", "metal_galv", "glow_amber", "glow_red", "glow_violet"))
_paint("ML_SpecimenTank_01", "Graphite", {"Base": "metal_dark", "Trim": ("gold", "copper"), "Creature": "food_orange",
       "Frills": "cloth_red", "Lights": "glow_green"},
       Charcoal=("office_dark", "copper", "alien_violet", "glow_cyan", "glow_violet"),
       Slate_blue=("shingle", "alien_gold", "glow_cyan", "glow_violet", "glow_cyan"),
       Black=("black", "metal_galv", "alien_green", "food_orange", "glow_amber"),
       Mahogany=("rust_dark", "porcelain", "fabric_pink", "alien_violet", "glow_violet"),
       Unlit=("metal_dark", ("gold", "copper"), "food_orange", "cloth_red", "glass_green"))
_paint("ML_SpecimenTank_02", "Graphite", {"Base": "metal_dark", "Trim and door": ("gold", "metal_galv"), "Pipes": "copper",
       "Harness": "leather_brown", "Lights": "glow_green"},
       Charcoal=("office_dark", "metal_galv", "office_grey", "black", "glow_cyan"),
       Black=("black", "alien_gold", "rust", "dark_brown", "glow_violet"),
       Olive=("leaf_dark", "copper", "metal_galv", "rubber", "glow_amber"),
       Mahogany=("rust_dark", "rust", "office_dark", "tan", "water_blue"),
       Unlit=("metal_dark", ("gold", "metal_galv"), "copper", "leather_brown", "glass_green"))
_paint("ML_SpecimenTank_03", "Graphite", {"Base": "metal_dark", "Trim": "gold", "Pipes": "copper", "Lights": "glow_green",
       "Hose": "rubber"},
       Charcoal=("office_dark", "metal_galv", "office_grey", "glow_cyan", "black"),
       Black=("black", "alien_gold", "rust", "glow_violet", "cloth_red"),
       Olive=("leaf_dark", "copper", "metal_galv", "glow_amber", "dark_brown"),
       Mahogany=("rust_dark", "rust", "office_dark", "food_orange", "black"),
       Unlit=("metal_dark", "gold", "copper", "glass_green", "rubber"))
_paint("ML_OperatingTable_01", "Brown", {"Pad": "fabric_green", "Straps": "leather_brown", "Board": "wood_dark",
       "Column": ("metal_dark", "metal_galv"), "Hand wheel": ("barn_red", "gold")},
       Tan=("fabric_brown", "black", "wood_light", "office_dark", "gold"),
       Chestnut=("enamel_cream", "dark_brown", "log", "shingle", "black"),
       Black=("fabric_blue", "tan", "black", "office_grey", "paint_yellow"),
       Sand=("fabric_red", "rubber", "tan", "black", "metal_galv"))
_paint("ML_ElectrodeHelmet_01", "Sand", {"Bowl": ("copper", "gold"), "Wires": ("cloth_red", "rubber"), "Coils": ("rust", "porcelain"),
       "Head and stand": ("tan", "wood_dark"), "Lights": "glow_cyan"},
       Tan=("alien_gold", "black", "copper", "wood_light", "glow_violet"),
       Cream=("metal_galv", "label_blue", "office_dark", "enamel_cream", "glow_green"),
       Chocolate=("office_dark", "paint_yellow", "copper", "dark_brown", "glow_amber"),
       White=("fabric_green", "rubber", "alien_gold", "porcelain", "glow_red"),
       Unlit=(("copper", "gold"), ("cloth_red", "rubber"), ("rust", "porcelain"), ("tan", "wood_dark"), "glass"))
_paint("ML_HandDome_01", "Green", {"Foot": "wood_dark", "Trim": "gold", "Hand": "tractor_green", "Stitches": "black",
       "Lights": "glow_violet"},
       Sage_gray=("black", "metal_galv", "alien_grey", "rubber", "glow_cyan"),
       Purple=("log", "copper", "alien_violet", "shadow", "glow_green"),
       Orange=("dark_brown", "alien_gold", "food_orange", "leather_brown", "glow_amber"),
       Light_blue=("wood_light", "office_grey", "water_blue", "navy", "glow_red"),
       Unlit=("wood_dark", "gold", "tractor_green", "black", "glass"))
_paint("ML_Cage_01", "Red", {"Bars": "metal_dark", "Frame and tray": "barn_red", "Latch and ring": "gold", "Floor plate": "metal_galv"},
       Brown=("alien_gold", "wood_dark", "copper", "tan"),
       Sage=("black", "fabric_green", "metal_galv", "straw"),
       Black=("office_grey", "black", "copper", "office_dark"),
       Blue=("shingle", "truck_blue", "alien_gold", "porcelain"))
_paint("ML_Cage_02", "Graphite", {"Bars": "metal_dark", "Bands": "rust", "Planks": "wood_light", "Dark planks": "wood_dark",
       "Lock plate": "gold"},
       Black=("black", "office_dark", "tan", "leather_brown", "metal_galv"),
       Silver=("metal_galv", "office_dark", "log", "dark_brown", "copper"),
       Red=("barn_red", "black", "wood_grey", "shingle", "alien_gold"),
       Olive=("leaf_dark", "black", "tan", "log", "paint_yellow"))
_paint("ML_BitingPlant_01", "Terracotta", {"Head": "corn_leaf", "Mouth": "berry_red", "Teeth": "horn_cream",
       "Stem and leaves": ("leaf_dark", "plant_green"), "Pot": "terracotta"},
       Driftwood=("alien_violet", "food_orange", "label_white", "alien_green", "wood_grey"),
       Teal=("food_orange", "grape_purple", "enamel_cream", "plant_green", "trailer_teal"),
       White=("cloth_red", "black", "paint_yellow", "corn_green", "porcelain"),
       Mahogany=("alien_dark", "glow_green", "enamel_white", "navy", "rust_dark"))

_group("lab_glass", "lab_glass.py", "glass chemistry", (
    ("ML_DistillingSet_01", "Distilling set", LAB + "apparatus", "new still condenser coil burner flask light sound", None),
    ("ML_Flasks_01", "Three flasks", LAB + "glassware", "new flask fluid potion", "ml-flask"),
    ("ML_Flasks_02", "Three-necked flask on a tripod", LAB + "glassware", "new flask tripod burner flame light sound", "ml-flask"),
    ("ML_TestTubes_01", "Test tube rack", LAB + "glassware", "new tubes rack fluid potion", None),
    ("ML_Retort_01", "Retort on a stand", LAB + "apparatus", "new alchemy spirit lamp flame light sound", None),
    ("ML_Burette_01", "Burette on a stand", LAB + "apparatus", "new tap drop dish titration sound", None),
    ("ML_Vat_01", "Bubbling vat", LAB + "vat", "weathered cauldron copper brew fire light sound", None),
    ("ML_Carboy_01", "Acid carboy in a crate", LAB + "bottle", "weathered acid crate straw warning", None),
    ("ML_Bottles_01", "Labeled bottles", LAB + "bottle", "new jars potion poison labels", "ml-bottles"),
    ("ML_Bottles_02", "Spilled and broken flasks", LAB + "bottle", "damaged broken shards puddle spill", "ml-bottles"),
    ("ML_ChemShelf_01", "Chemical shelf", LAB + "shelf", "new jars bottles books scale cabinet", "ml-chemshelf"),
    ("ML_ChemShelf_02", "Chemical shelf, collapsed", LAB + "shelf", "damaged broken fallen spill cabinet", "ml-chemshelf"),
))

_paint("ML_DistillingSet_01", "Graphite", {"Pipes and coil": "copper", "Stands": ("metal_dark", "metal_galv"), "Fittings": "gold",
       "Boiling liquid": "water_blue", "Lights": ("glow_cyan", "glow_amber", "glow_red")},
       Black=("alien_gold", "black", "copper", "glow_green", ("glow_violet", "glow_amber", "glow_red")),
       Charcoal=("metal_galv", "office_dark", "office_grey", "glow_violet", ("glow_green", "glow_amber", "glow_red")),
       Black_and_rust=("rust", "black", "metal_galv", "food_orange", ("glow_amber", "glow_amber", "glow_red")),
       Slate_blue=("rust_dark", "shingle", "alien_gold", "glow_red", ("food_orange", "glow_amber", "glow_red")),
       Unlit=("copper", ("metal_dark", "metal_galv"), "gold", "water_blue", ("glass", "glass_brown", "glass_brown")))
_paint("ML_Flasks_01", "Green", {"Lights": ("glow_green", "glow_violet", "glow_amber"), "Stoppers and ring": "tan"},
       Cyan=(("glow_cyan", "water_blue", "glow_violet"), "leather_brown"),
       Orange=(("food_orange", "glow_red", "glow_amber"), "dark_brown"),
       Light_blue=(("water_blue", "glow_green", "glow_cyan"), "straw"),
       Violet=(("glow_violet", "glow_cyan", "glow_green"), "black"),
       Unlit=(("glass_green", "glass", "glass_brown"), "tan"))
_paint("ML_Flasks_02", "Violet", {"Lights": ("glow_violet", "glow_amber", "glow_red"), "Tripod": "metal_dark", "Tube": "rubber",
       "Stoppers": "tan", "Burner": "gold"},
       Green=(("glow_green", "glow_amber", "glow_red"), "black", "copper", "leather_brown", "metal_galv"),
       Light_blue=(("water_blue", "glow_amber", "glow_red"), "office_dark", "black", "dark_brown", "copper"),
       Orange=(("food_orange", "glow_amber", "glow_red"), "rust_dark", "shingle", "straw", "alien_gold"),
       Cyan=(("glow_cyan", "glow_amber", "glow_red"), "shingle", "rust_dark", "black", "office_grey"),
       Unlit=(("glass", "glass_brown", "glass_brown"), "metal_dark", "rubber", "tan", "gold"))
_paint("ML_TestTubes_01", "Tan", {"Rack": "wood_light", "Rack ends": "wood_dark", "Lights": ("glow_green", "glow_violet", "glow_amber")},
       Chestnut=("log", "dark_brown", ("glow_cyan", "glow_red", "water_blue")),
       Slate_blue=("shingle", "black", ("glow_violet", "glow_cyan", "glow_green")),
       Gold=("gold", "metal_dark", ("water_blue", "food_orange", "glow_violet")),
       Sand=("tan", "leather_brown", ("food_orange", "glow_green", "glow_cyan")),
       Unlit=("wood_light", "wood_dark", ("glass_green", "glass", "glass_brown")))
_paint("ML_Retort_01", "Graphite", {"Brew": "food_orange", "Stand": ("metal_dark", "metal_galv"), "Fittings": "gold",
       "Lights": ("glow_cyan", "glow_amber", "glow_red"), "Cork ring": "tan"},
       Black=("glow_green", "black", "copper", ("water_blue", "glow_amber", "glow_red"), "leather_brown"),
       Charcoal=("glow_violet", "office_dark", "alien_gold", ("glow_green", "glow_amber", "glow_red"), "dark_brown"),
       Mahogany=("water_blue", "rust_dark", "metal_galv", ("glow_violet", "glow_amber", "glow_red"), "straw"),
       Slate_blue=("glow_red", "shingle", "copper", ("glow_amber", "glow_amber", "glow_red"), "black"),
       Unlit=("food_orange", ("metal_dark", "metal_galv"), "gold", ("glass", "glass_brown", "glass_brown"), "tan"))
_paint("ML_Burette_01", "Graphite", {"Lights": "glow_cyan", "Stand": "metal_dark", "Fittings": "gold", "Rod": "metal_galv",
       "Graduations": "black"},
       Black=("glow_green", "black", "copper", "office_grey", "label_red"),
       Charcoal=("glow_violet", "office_dark", "alien_gold", "metal_dark", "label_blue"),
       Mahogany=("food_orange", "rust_dark", "metal_galv", "gold", "dark_brown"),
       Slate_blue=("water_blue", "shingle", "rust", "copper", "label_red"),
       Unlit=("glass", "metal_dark", "gold", "metal_galv", "black"))
_paint("ML_Vat_01", "Copper", {"Pot": "copper", "Lights": ("glow_green", "glow_amber", "glow_red"), "Rim and rivets": "gold",
       "Legs and tray": "metal_dark", "Paddle": "wood_light"},
       Charcoal=("office_dark", ("glow_violet", "glow_amber", "glow_red"), "metal_galv", "black", "tan"),
       Brass_yellow=("alien_gold", ("glow_cyan", "glow_amber", "glow_red"), "copper", "shingle", "log"),
       Rust=("rust", ("food_orange", "glow_amber", "glow_red"), "rust_dark", "office_dark", "dark_brown"),
       Black=("black", ("glow_red", "glow_amber", "glow_red"), "office_grey", "rust_dark", "leather_brown"),
       Unlit=("copper", ("glass_green", "glass_brown", "glass_brown"), "gold", "metal_dark", "wood_light"))
_paint("ML_Carboy_01", "Brown", {"Slats": "wood_light", "Frame": "wood_dark", "Acid": "food_orange", "Packing": "straw",
       "Warning label": "paint_yellow"},
       Chocolate=("log", "dark_brown", "glow_green", "hay", "label_white"),
       Olive=("fabric_green", "leaf_dark", "glow_amber", "tan", "paint_yellow"),
       Cinnamon=("tan", "leather_brown", "glow_violet", "hay", "label_red"),
       Black=("barn_red", "black", "glow_cyan", "straw", "enamel_cream"))
_paint("ML_Bottles_01", "Green", {"Lights": ("glow_green", "glow_violet", "glow_amber"),
       "Labels": ("paint_yellow", "label_red", "enamel_cream"), "Jar": "porcelain", "Stoppers": ("gold", "black")},
       Cyan=(("glow_cyan", "water_blue", "glow_violet"), "label_white", "office_grey", ("gold", "black")),
       Orange=(("food_orange", "glow_red", "glow_green"), "enamel_cream", "tan", ("gold", "black")),
       Violet=(("glow_violet", "glow_green", "glow_cyan"), "label_red", "black", ("gold", "black")),
       Light_blue=(("water_blue", "food_orange", "glow_cyan"), "tan", "enamel_cream", ("gold", "black")),
       Unlit=(("glass_green", "glass", "glass_brown"), ("paint_yellow", "label_red", "enamel_cream"), "porcelain", ("gold", "black")))
_paint("ML_Bottles_02", "Green", {"Lights": ("glow_green", "glow_violet"), "Stopper": "tan"},
       Amber=(("glow_amber", "food_orange"), "black"),
       Light_blue=(("water_blue", "glow_cyan"), "leather_brown"),
       Red=(("glow_red", "food_orange"), "dark_brown"),
       Cyan=(("glow_cyan", "glow_green"), "rubber"),
       Unlit=(("glass_green", "glass"), "tan"))
_paint("ML_ChemShelf_01", "Brown", {"Cabinet": "wood_light", "Back and head": "wood_dark", "Rails and scale": "gold",
       "Crocks and labels": ("porcelain", "paint_yellow"), "Lights": ("glow_violet", "glow_green", "glow_amber")},
       Chocolate=("log", "dark_brown", "copper", ("enamel_cream", "label_white"), ("glow_violet", "glow_green", "glow_amber")),
       Olive=("fabric_green", "leaf_dark", "gold", ("label_white", "paint_yellow"), ("glow_violet", "glow_green", "glow_amber")),
       Black=("shingle", "black", "alien_gold", ("enamel_cream", "label_red"), ("glow_violet", "glow_green", "glow_amber")),
       Cinnamon=("tan", "leather_brown", "metal_galv", ("office_grey", "food_orange"), ("glow_violet", "glow_green", "glow_amber")),
       Unlit=("wood_light", "wood_dark", "gold", ("porcelain", "paint_yellow"), ("glass", "glass_green", "glass_brown")))
_paint("ML_ChemShelf_02", "Tan", {"Cabinet": "wood_light", "Back and head": "wood_dark", "Rails": "gold", "Crocks": "porcelain",
       "Lights": ("glow_green", "glow_violet", "glow_amber")},
       Chestnut=("log", "dark_brown", "copper", "enamel_cream", ("glow_violet", "glow_violet", "glow_amber")),
       Sage=("fabric_green", "leaf_dark", "gold", "label_white", ("glow_amber", "glow_violet", "glow_amber")),
       Slate_blue=("shingle", "black", "alien_gold", "enamel_cream", ("glow_cyan", "glow_violet", "glow_amber")),
       Sand=("tan", "leather_brown", "metal_galv", "office_grey", ("food_orange", "glow_violet", "glow_amber")),
       Unlit=("wood_light", "wood_dark", "gold", "porcelain", ("glass_green", "glass", "glass_brown")))

_group("lab_machines", "lab_machines.py", "machine apparatus", (
    ("ML_RayGun_01", "Ray gun on a tripod", LAB + "weapon", "new beam ruby barrel tripod light sound", None),
    ("ML_ShrinkRay_01", "Shrink ray", LAB + "machine", "new dish beam coil cart levers light sound", None),
    ("ML_TimeChair_01", "Time machine chair", LAB + "machine", "new seat hoops dial lever travel light sound", None),
    ("ML_Transporter_01", "Transporter, sending", LAB + "transporter", "new teleport stage ring arms light sound", "ml-transporter"),
    ("ML_Transporter_02", "Transporter, receiving", LAB + "transporter", "new teleport stage ring figure screen light sound",
     "ml-transporter"),
    ("ML_Robot_01", "Robot being built", LAB + "robot", "weathered automaton boiler cogs gantry chain light sound", None),
    ("ML_WeatherMachine_01", "Weather machine", LAB + "machine", "weathered boiler cloud rain lightning vane light sound", None),
    ("ML_SwapHelmets_01", "Mind-swap chairs", LAB + "machine", "weathered helmets brain switch cables light sound", None),
))

_paint("ML_RayGun_01", "Graphite", {"Tripod and pack": "trailer_teal", "Barrel": "gold", "Discs": "copper",
       "Mounts": ("metal_dark", "office_dark", "rubber"), "Lights": "glow_red"},
       Black=("leaf_dark", "alien_gold", "rust", "black", "glow_green"),
       Gray=("navy", "metal_galv", "gold", "office_grey", "glow_cyan"),
       Mahogany=("black", "copper", "alien_gold", "rust_dark", "glow_amber"),
       Black_and_mustard=("fabric_mustard", "metal_galv", "office_dark", "black", "glow_violet"),
       Unlit=("trailer_teal", "gold", "copper", ("metal_dark", "office_dark", "rubber"), "glass_brown"))
_paint("ML_ShrinkRay_01", "Tan", {"Mast and box": "fabric_mustard", "Dish and coils": ("copper", "gold"),
       "Frame": ("metal_dark", "metal_galv"), "Deck": "wood_light", "Lights": "glow_green"},
       Brown=("fabric_green", "gold", "black", "wood_dark", "glow_cyan"),
       Sand=("barn_red", "alien_gold", "office_dark", "tan", "glow_amber"),
       Chestnut=("truck_blue", "metal_galv", "black", "log", "glow_violet"),
       Chocolate=("office_grey", "gold", "rust_dark", "dark_brown", "glow_red"),
       Unlit=("fabric_mustard", ("copper", "gold"), ("metal_dark", "metal_galv"), "wood_light", "glass_green"))
_paint("ML_TimeChair_01", "Brown", {"Upholstery": "fabric_green", "Hoops": "gold", "Windings": "copper",
       "Frame": ("wood_dark", "wood_light"), "Lights": "glow_amber"},
       Black=("fabric_red", "alien_gold", "rust", "black", "glow_cyan"),
       Chocolate=("fabric_blue", "metal_galv", "gold", "dark_brown", "glow_violet"),
       Chestnut=("leather_brown", "copper", "alien_gold", "log", "glow_green"),
       Slate_blue=("black", "office_grey", "rust_dark", "shingle", "glow_red"),
       Unlit=("fabric_green", "gold", "copper", ("wood_dark", "wood_light"), "glass_brown"))
_paint("ML_Transporter_01", "Charcoal", {"Arms": "trailer_teal", "Stage": ("office_dark", "metal_dark"), "Ring": "gold",
       "Windings": ("copper", "porcelain"), "Lights": "glow_cyan"},
       Black=("barn_red", "black", "metal_galv", "alien_gold", "glow_amber"),
       Mahogany=("enamel_cream", "rust_dark", "copper", "gold", "glow_violet"),
       Slate_blue=("fabric_green", "shingle", "alien_gold", "rust", "glow_green"),
       Graphite=("black", "metal_dark", "copper", "metal_galv", "glow_red"),
       Unlit=("trailer_teal", ("office_dark", "metal_dark"), "gold", ("copper", "porcelain"), "glass"))
_paint("ML_Transporter_02", "Charcoal", {"Uprights": "truck_blue", "Stage": ("office_dark", "metal_dark"), "Ring and collars": "gold",
       "Screen case": "fabric_mustard", "Lights": "glow_green"},
       Black=("fabric_green", "black", "copper", "office_grey", "glow_cyan"),
       Slate_blue=("barn_red", "shingle", "metal_galv", "enamel_cream", "glow_amber"),
       Black_and_brass_yellow=("alien_violet", "black", "alien_gold", "trailer_teal", "glow_violet"),
       Mahogany=("office_grey", "rust_dark", "copper", "leaf_dark", "glow_red"),
       Unlit=("truck_blue", ("office_dark", "metal_dark"), "gold", "fabric_mustard", "glass_green"))
_paint("ML_Robot_01", "Graphite", {"Boiler chest": "copper", "Head and hips": "office_dark",
       "Gantry and planks": ("metal_dark", "wood_light"), "Trim": "gold", "Lights": "glow_amber"},
       Black=("fabric_green", "leaf_dark", "black", "copper", "glow_green"),
       Black_and_blue=("truck_blue", "shingle", "black", "metal_galv", "glow_cyan"),
       Mahogany=("barn_red", "black", "rust_dark", "alien_gold", "glow_red"),
       Slate_blue=("alien_gold", "rust_dark", "shingle", "metal_galv", "glow_violet"),
       Unlit=("copper", "office_dark", ("metal_dark", "wood_light"), "gold", "glass_brown"))
_paint("ML_WeatherMachine_01", "Blue", {"Boiler": ("truck_blue", "metal_dark"), "Horn and bands": "gold", "Cups and tank": "copper",
       "Cloud": "enamel_white", "Lights": "glow_amber"},
       Sage=("fabric_green", "copper", "rust", "porcelain", "glow_green"),
       Red=("barn_red", "alien_gold", "metal_galv", "enamel_cream", "glow_cyan"),
       Black=("black", "metal_galv", "gold", "office_grey", "glow_violet"),
       Cream=("enamel_cream", "rust", "rust_dark", "office_grey", "glow_red"),
       Unlit=(("truck_blue", "metal_dark"), "gold", "copper", "enamel_white", "glass_brown"))
_paint("ML_SwapHelmets_01", "Brown", {"Machine case": ("office_dark", "metal_dark"), "Seats": "leather_brown", "Frame": "wood_dark",
       "Helmets": ("copper", "gold"), "Lights": "glow_cyan"},
       Black=("leaf_dark", "fabric_green", "black", "gold", "glow_green"),
       Chestnut=("barn_red", "fabric_red", "log", "alien_gold", "glow_amber"),
       Chocolate=("truck_blue", "fabric_blue", "dark_brown", "metal_galv", "glow_violet"),
       Sand=("black", "fabric_grey", "tan", "rust", "glow_red"),
       Unlit=(("office_dark", "metal_dark"), "leather_brown", "wood_dark", ("copper", "gold"), "glass"))

_group("lab_control", "lab_control.py", "control furniture", (
    ("ML_ControlDesk_01", "Control desk with dials", LAB + "control", "new dials levers buttons lamps light sound", "ml-controldesk"),
    ("ML_ControlDesk_02", "Corner control stand", LAB + "control", "new great wheel gauges speaking tube light", "ml-controldesk"),
    ("ML_ReelComputer_01", "Reel computer cabinet", LAB + "machine", "new tape reels lamps switches light sound", None),
    ("ML_Oscilloscope_01", "Oscilloscope", LAB + "instrument", "new scope screen wave probe light", None),
    ("ML_RadarScope_01", "Radar set", LAB + "instrument", "new radar screen sweep hood wheel light sound", None),
    ("ML_Periscope_01", "Periscope", LAB + "instrument", "new tube eyepieces handles pole light", None),
    ("ML_Chalkboard_01", "Chalkboard", LAB + "furniture", "weathered blackboard formulas sketch chalk wheels", None),
    ("ML_Workbench_01", "Lab workbench", LAB + "furniture", "weathered bench vise drawers gas tap", None),
    ("ML_SkullCandle_01", "Skull with a candle", LAB + "decor", "weathered skull book wax flame light", None),
    ("ML_SecretDoor_01", "Bookcase door", LAB + "door", "weathered secret bookcase stone candle books light sound", None),
))

_paint("ML_ControlDesk_01", "Tan", {"Desk": "wood_light", "Fittings": "metal_dark", "Dial rims and rail": "gold", "Lever grips": "barn_red",
       "Lights": "glow_amber"},
       Chestnut=("log", "black", "alien_gold", "black_b", "glow_green"),
       Sage=("fabric_green", "leaf_dark", "copper", "porcelain", "glow_amber"),
       Gray=("office_grey", "office_dark", "metal_galv", "label_red", "glow_cyan"),
       Red=("barn_red", "shingle", "gold", "enamel_cream", "glow_red"),
       Unlit=("wood_light", "metal_dark", "gold", "barn_red", "glass_brown"))
_paint("ML_ControlDesk_02", "Graphite", {"Stand": "metal_dark", "Slant plate": "copper", "Fittings": "gold", "Wheel rim": "barn_red",
       "Lights": "glow_green"},
       Sage=("fabric_green", "gold", "copper", "black", "glow_amber"),
       Black=("black", "alien_gold", "metal_galv", "label_red", "glow_cyan"),
       Blue=("truck_blue", "metal_galv", "copper", "paint_yellow", "glow_amber"),
       Oxblood=("roof_red", "office_grey", "alien_gold", "rubber", "glow_green"),
       Unlit=("metal_dark", "copper", "gold", "barn_red", "glass_green"))
_paint("ML_ReelComputer_01", "Cream", {"Cabinet": "enamel_cream", "Front panels": ("office_dark", "metal_dark"), "Reels": "metal_galv",
       "Tape": "leather_brown", "Lights": "glow_amber"},
       Gray=("office_grey", "shingle", "porcelain", "rust_dark", "glow_green"),
       Teal=("trailer_teal", "metal_dark", "enamel_cream", "black", "glow_red"),
       Olive=("leaf_dark", "wood_dark", "gold", "rust_dark", "glow_amber"),
       Navy=("navy", "black", "office_grey", "tan", "glow_cyan"),
       Unlit=("enamel_cream", ("office_dark", "metal_dark"), "metal_galv", "leather_brown", "glass_brown"))
_paint("ML_Oscilloscope_01", "Blue", {"Case": "truck_blue", "Front panel": "enamel_cream", "Bezel and handle posts": "gold",
       "Knobs": "black", "Lights": "glow_green"},
       Gray=("office_grey", "office_dark", "metal_galv", "rubber", "glow_cyan"),
       Sage=("fabric_green", "porcelain", "copper", "dark_brown", "glow_amber"),
       Black=("black", "metal_galv", "alien_gold", "barn_red", "glow_green"),
       Orange=("food_orange", "label_white", "metal_dark", "shingle", "glow_red"),
       Unlit=("truck_blue", "enamel_cream", "gold", "black", "glass_green"))
_paint("ML_RadarScope_01", "Graphite", {"Case": "leaf_dark", "Pedestal": "metal_dark", "Bezel and wheel": "gold", "Lights": "glow_green"},
       Charcoal=("office_grey", "office_dark", "metal_galv", "glow_cyan"),
       Black=("navy", "black", "copper", "glow_cyan"),
       Brown=("tan", "wood_dark", "alien_gold", "glow_amber"),
       Slate_blue=("barn_red", "shingle", "metal_galv", "glow_amber"),
       Unlit=("leaf_dark", "metal_dark", "gold", "glass_green"))
_paint("ML_Periscope_01", "Graphite", {"Tube": "gold", "Eyepiece box": "office_dark", "Pole and foot": "metal_dark",
       "Grips": ("wood_dark", "rubber"), "Lights": "glow_amber"},
       Charcoal=("copper", "black", "office_dark", "wood_light", "glow_green"),
       Black=("metal_galv", "shingle", "black", "rubber", "glow_red"),
       Black_and_sage=("fabric_green", "leaf_dark", "black", "leather_brown", "glow_amber"),
       Mahogany=("office_grey", "navy", "rust_dark", "dark_brown", "glow_cyan"),
       Unlit=("gold", "office_dark", "metal_dark", ("wood_dark", "rubber"), "glass_brown"))
_paint("ML_Chalkboard_01", "Slate blue", {"Writing surface": "shingle", "Board frame and ledge": "wood_light", "Stand": "wood_dark",
       "Formulas": "label_white", "Fittings": "gold"},
       Black=("black", "log", "dark_brown", "porcelain", "copper"),
       Olive=("leaf_dark", "tan", "leather_brown", "enamel_cream", "metal_galv"),
       Navy=("navy", "wood_grey", "metal_dark", "tile_blue", "alien_gold"),
       Mahogany=("rust_dark", "office_dark", "black", "paint_yellow", "office_grey"))
_paint("ML_Workbench_01", "Tan", {"Top and shelf": "wood_light", "Legs and drawers": "wood_dark", "Vise and anvil": "metal_dark",
       "Pulls and valve": "gold", "Wire and pipe": "copper"},
       Chestnut=("log", "dark_brown", "black", "alien_gold", "rust"),
       Driftwood=("wood_grey", "shingle", "rust_dark", "metal_galv", "rust"),
       Sand=("tan", "fabric_green", "office_dark", "metal_galv", "gold"),
       Gray=("office_grey", "office_dark", "black", "copper", "gold"))
_paint("ML_SkullCandle_01", "Forest green", {"Skull": "horn_cream", "Book cover": "book_green", "Candle": "cloth_red", "Pages": "paper",
       "Lights": "glow_amber"},
       Red=("enamel_cream", "book_red", "label_white", "enamel_cream", "glow_amber"),
       Blue=("porcelain", "book_blue", "enamel_cream", "tan", "glow_cyan"),
       Black=("cream", "black", "grape_purple", "wallpaper", "glow_green"),
       Cinnamon=("tan", "leather_brown", "black", "cream", "glow_red"),
       Unlit=("horn_cream", "book_green", "cloth_red", "paper", "glass_brown"))
_paint("ML_SecretDoor_01", "Brown", {"Surround": "rock", "Bookcase": "wood_dark", "First books": ("book_red", "fabric_brown"),
       "Second books": ("book_blue", "book_green"), "Lights": "glow_amber"},
       Tan=("concrete", "wood_light", "grape_purple", "book_green", "glow_amber"),
       Black=("shingle", "black", "cloth_red", "label_blue", "glow_green"),
       Chestnut=("brick", "log", "leather_brown", "navy", "glow_red"),
       Sage=("stucco", "fabric_green", "rust_dark", "denim", "glow_cyan"),
       Unlit=("rock", "wood_dark", ("book_red", "fabric_brown"), ("book_blue", "book_green"), "glass_brown"))
