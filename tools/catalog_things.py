"""Things for a desk, a wall or a hand in the style of one time or mood (art/scripts/desk_fifties.py; docs/assets/briefs/fifties-things.md).

Plain data like catalog.py, which merges BUILD_THINGS, ASSETS_THINGS and PAINTS_THINGS at its end. CARRIED says which of them a person can carry and how high
above its foot the hand closes round each, in metres (None: both hands hold it, or an arm).
"""

WHITE, CREAM, BLACK, RED, NAVY, TEAL, GREEN, PINK = "enamel_white", "enamel_cream", "black", "cloth_red", "navy", "trailer_teal", "fabric_green", "fabric_pink"
STEEL, BRASS, WALNUT, LEATHER, MUSTARD, BLUE, GREY = "metal_galv", "gold", "wood_dark", "leather_brown", "fabric_mustard", "label_blue", "office_grey"
DARK, PAPER, OAK, KEYS, CASE = "metal_dark", "paper", "wood_light", "Keys", "Case"
WARM, LIME, HOT, PURPLE, ORANGE = "glow_warm", "glow_green", "glow_red", "alien_violet", "food_orange"
YELLOW, APPLE, BERRY, PALE, IVORY = "paint_yellow", "apple_green", "berry_red", "paint_white", "cream"
TAN, SUIT, SOFT, SKY, GRAPE, MAROON, CLAY = "tan", "grey_suit", "fabric_grey", "tile_blue", "grape_purple", "book_red", "terracotta"
CYAN, VIOLET, AMBER, SLATE = "glow_cyan", "glow_violet", "glow_amber", "alien_dark"
GREEN_SET, WALNUT_SET, WHITE_RED_SET, BRASS_SET, HANDLE, LINES, COVER = "Green", "Walnut", "White and red", "Brass", "Handle", "Lines", "Cover"       # names that several color sets or parts share
LINEN, CHARCOAL = "linen", "office_dark"


def _row(name, type_, tags):
    return {"name": name, "type": type_, "tags": f"new {tags}", "group": None}


def _fifties(name, type_, tags):
    return _row(name, type_, f"1950s fifties vintage retro {tags}")


FIFTIES = {
    "GO_Typewriter_01": _fifties("Typewriter", "decor/desk/typewriter", "desk office writing keys paper novel"),
    "GO_CardWheel_01": _fifties("Rotary card file", "decor/desk/card-file", "desk office addresses cards index contacts"),
    "GO_AddingMachine_01": _fifties("Adding machine", "decor/desk/adding-machine", "desk office accounting calculator crank numbers"),
    "GO_InkSet_01": _fifties("Fountain pen and ink", "decor/desk/pen-stand", "desk office writing pen ink bottle"),
    "GO_Blotter_01": _fifties("Desk blotter with a letter", "decor/electronics/desk-mat", "desk office pad leather letter writing"),
    "GD_AlarmClock_01": _fifties("Twin bell alarm clock", "decor/desk/clock", "desk clock alarm bells time"),
    "GD_TapeRecorder_01": _fifties("Reel tape recorder", "decor/electronics/tape-recorder", "desk music audio reels tape"),
    "GH_CoffeePot_01": _fifties("Stovetop coffee pot", "decor/kitchenware/coffee-pot", "coffee percolator kitchen drink"),
    "GD_PressCamera_01": _fifties("Press camera with flash", "decor/electronics/camera", "desk carry camera photo news bellows flash"),
    "GD_Handbag_01": _fifties("Handbag", "decor/clutter/handbag", "carry hand bag purse clasp"),
    "GD_HatBox_01": _fifties("Striped hatbox", "decor/clutter/hat-box", "carry hand box hat round stripes shopping"),
    "GD_Record_01": _fifties("Record in its sleeve", "decor/electronics/record", "desk carry music record album vinyl"),
    "FD_Milkshake_01": _fifties("Strawberry milkshake", "food/drinks/milkshake", "carry drink diner dessert ice cream cherry straw"),
    "GD_SunburstClock_01": _fifties("Sunburst wall clock", "decor/wall/clock", "wall clock time atomic rays brass"),
}


def _future(name, type_, tags):
    return _row(name, type_, f"future futuristic neon cyberpunk glow {tags}")


FUTURE = {
    "GO_HoloGlobe_01": _future("Holographic globe", "decor/electronics/hologram", "desk hologram globe world map earth projector"),
    "GD_HoloKoi_01": _future("Holographic koi", "decor/electronics/hologram", "desk hologram fish koi pond projector calm"),
    "GO_HoloKeys_01": _future("Projected keyboard", "decor/electronics/keyboard", "desk hologram keyboard keys projector typing"),
    "GO_ClearScreen_01": _future("See-through side screen", "decor/electronics/monitor", "desk screen glass display charts data"),
    "GO_TubeClock_01": _future("Glow tube clock", "decor/desk/clock", "desk clock tubes digits time walnut retro"),
    "GD_PlasmaGlobe_01": _future("Plasma globe", "decor/electronics/plasma-globe", "desk lightning ball glass violet toy science"),
    "GO_DataCrystals_01": _future("Data crystals in a rack", "decor/electronics/data-crystals", "desk crystals memory storage data"),
    "GD_HelperBot_01": _future("Desk helper robot", "decor/electronics/robot", "desk robot helper assistant toy pencil face"),
    "GD_HoverBonsai_01": _future("Hovering bonsai", "decor/plants/bonsai", "desk plant tree bonsai floating magnet levitating"),
    "GD_TinyCity_01": _future("Neon city in a box", "decor/desk/diorama", "desk city towers night skyline diorama glass box"),
    "GD_SpacePorthole_01": _future("Porthole to space", "decor/wall/screen", "wall window screen planet ring stars ship"),
    "FD_NoodleBowl_01": _future("Bowl of noodles", "food/meals/noodles", "carry food noodles ramen soup egg chopsticks street"),
    "FD_GlowDrink_01": _future("Glowing drink", "food/drinks/cocktail", "carry drink glass ice lemon straw party"),
    "GD_Umbrella_Clear_01": _future("Clear umbrella, lit, open", "decor/clutter/umbrella", "carry hand umbrella rain clear dome light"),
    "GD_Umbrella_Clear_02": _future("Clear umbrella, lit, furled", "decor/clutter/umbrella", "carry hand umbrella rain clear closed light"),
}


def _playful(name, type_, tags):
    return _row(name, type_, f"playful fun toy joke {tags}")


TOY = "decor/desk/toy"
PLAYFUL = {
    "GD_RubberChicken_01": _playful("Rubber chicken", TOY, "desk chicken yellow gag prank"),
    "GD_RubberChicken_02": _playful("Rubber chicken, held up", TOY, "carry hand chicken yellow gag prank"),
    "GD_FoamFinger_01": _playful("Foam finger", TOY, "carry hand fan sport number one cheer"),
    "GO_Boombox_01": _playful("Boombox", "decor/electronics/radio", "desk carry music stereo cassette radio 1980s"),
    "GO_Megaphone_01": _playful("Megaphone", "decor/electronics/megaphone", "desk carry loud speaker coach"),
    "FD_BubbleTea_01": _playful("Bubble tea", "food/drinks/tea", "carry drink milk tea pearls straw cup"),
    "GD_Ukulele_01": _playful("Ukulele on a stand", "decor/music/ukulele", "desk music instrument strings"),
    "GD_Ukulele_02": _playful("Ukulele", "decor/music/ukulele", "carry hand music instrument strings"),
    "GD_GiantPencil_01": _playful("Giant pencil", "decor/clutter/giant-pencil", "carry hand big huge yellow eraser"),
    "GD_StarWand_01": _playful("Star wand", "decor/clutter/wand", "carry hand magic fairy star ribbon"),
    "GD_FeatherDuster_01": _playful("Feather duster", "decor/clutter/duster", "carry hand cleaning feathers pink"),
    "GD_MagicHat_01": _playful("Rabbit in a top hat", TOY, "desk magic magician rabbit hat wand show"),
    "GD_DiscoBall_01": _playful("Disco ball on a stand", "decor/desk/disco-ball", "desk party mirror ball dance lights"),
    "GD_ChessSet_01": _playful("Chess game", "decor/desk/board-game", "desk chess board game pieces"),
    "GD_CrystalBall_01": _playful("Crystal ball", "decor/desk/crystal-ball", "desk fortune teller magic glass future"),
    "GD_AnswerBall_01": _playful("Answer ball", TOY, "desk fortune question answer ball black"),
    "GD_MusicBox_01": _playful("Music box with a dancer", "decor/desk/music-box", "desk music ballerina dancer mirror pink"),
    "GD_DeskHoop_01": _playful("Desk basketball hoop", TOY, "desk basketball hoop net sport ball"),
    "GD_DominoLine_01": _playful("Line of dominoes", TOY, "desk dominoes game row colorful"),
    "GD_FidgetSpinner_01": _playful("Fidget spinner", TOY, "desk spin spinner fidget blue"),
    "GD_MarbleRun_01": _playful("Marble run", TOY, "desk marbles track wooden balls"),
    "GD_DeskCatapult_01": _playful("Desk catapult", TOY, "desk catapult wooden paper ball throw"),
}
YOGA, FOLDERS, COFFEES, GUITAR, GROCERIES, CARRIER = "GD_YogaMat_01", "GO_FolderStack_01", "FD_CoffeeCarrier_01", "GD_GuitarCase_01", "GD_GroceryBag_01", "GD_CatCarrier_01"


def _everyday(name, type_, tags):
    return _row(name, type_, f"everyday today {tags}")


EVERYDAY = {
    "GO_TabletStand_01": _everyday("Tablet on a stand", "decor/electronics/tablet", "desk tablet stand screen recipe aluminium"),
    "GO_LaptopStand_01": _everyday("Laptop on a stand", "decor/electronics/laptop", "desk laptop stand raised screen work"),
    "GO_VRHeadset_01": _everyday("VR headset", "decor/electronics/vr-headset", "desk virtual reality headset controllers game"),
    "GO_EReader_01": _everyday("E-reader", "decor/electronics/e-reader", "desk book novel reading page cover"),
    "GO_SketchTablet_01": _everyday("Drawing screen", "decor/electronics/drawing-tablet", "desk artist drawing pen tablet sketch"),
    "GD_Camera_01": _everyday("Camera on a small tripod", "decor/electronics/camera", "desk photo video tripod lens"),
    "GO_Printer3D_01": _everyday("3D printer", "decor/electronics/3d-printer", "desk maker print plastic spool boat"),
    "GO_Humidifier_01": _everyday("Humidifier", "decor/desk/humidifier", "desk mist air steam"),
    "GH_EspressoMaker_01": _everyday("Stovetop espresso pot", "kitchen/coffee/espresso-pot", "desk coffee espresso moka pot"),
    "GH_PourOver_01": _everyday("Pour-over coffee", "kitchen/coffee/pour-over", "desk coffee filter drip glass jug"),
    "GH_TeaSet_01": _everyday("Tea set", "kitchen/table/tea-set", "desk tea pot cups tray"),
    "GH_Carafe_01": _everyday("Carafe and glass", "kitchen/table/carafe", "desk water lemon glass bottle"),
    "GO_TissueBox_01": _everyday("Box of tissues", "decor/desk/tissues", "desk tissue box cold paper"),
    "GO_DeskShelf_01": _everyday("Small desk shelf", "decor/desk/shelf", "desk shelf organizer books plant pens"),
    "GO_BookEnds_01": _everyday("Books between book ends", "decor/books/book-ends", "desk books row arches"),
    "GH_PlantMister_01": _everyday("Plant mister", "decor/plants/mister", "desk plant water spray brass"),
    "GD_KnittingBasket_01": _everyday("Knitting basket", "decor/desk/knitting", "desk knitting yarn wool needles scarf basket hobby"),
    "GD_Jigsaw_01": _everyday("Half-done jigsaw", "decor/desk/jigsaw", "desk jigsaw puzzle pieces mountain lake"),
    "FD_BentoBox_01": _everyday("Bento box", "food/meals/bento", "desk lunch rice salmon egg broccoli chopsticks"),
    "FD_FruitBowl_01": _everyday("Fruit bowl", "food/fruit/bowl", "desk apples oranges bananas grapes healthy"),
    YOGA: _everyday("Yoga mat", "decor/clutter/yoga-mat", "carry hand yoga mat rolled strap sport"),
    FOLDERS: _everyday("Stack of folders", "decor/desk/folders", "carry arm folders papers files office"),
    COFFEES: _everyday("Four coffees in a tray", "food/drinks/coffee", "carry coffee cups tray team takeaway"),
    GUITAR: _everyday("Guitar case", "decor/music/guitar-case", "carry arm guitar music case stickers"),
    GROCERIES: _everyday("Bag of groceries", "decor/clutter/grocery-bag", "carry arm paper bag bread greens milk oranges shopping"),
    CARRIER: _everyday("Cat carrier with a cat", "decor/clutter/cat-carrier", "carry hand cat pet carrier vet ginger"),
}
NET, STAFF, TRAY = "GD_ButterflyNet_01", "GD_HikingStaff_01", "office_grey"


def _explorer(name, type_, tags):
    return _row(name, type_, f"explorer adventure travel {tags}")


EXPLORER = {
    "GD_Sextant_01": _explorer("Sextant", "decor/collectibles/sextant", "desk sea ship stars navigation brass"),
    "GD_FieldJournal_01": _explorer("Field journal with a fern", "decor/books/journal", "desk notebook drawing fern notes pencil leather"),
    "GD_RockTray_01": _explorer("Tray of minerals", "decor/collectibles/minerals", "desk rocks crystals gold amethyst geology"),
    "GD_Ammonite_01": _explorer("Fossil ammonite", "decor/collectibles/fossil", "desk fossil shell spiral stone stand"),
    "GD_IceCore_01": _explorer("Ice core", "decor/collectibles/ice-core", "desk ice arctic science layers climate"),
    "GO_RadioSet_01": _explorer("Shortwave radio set", "decor/electronics/radio", "desk radio microphone aerial hut green"),
    "GD_MoonRock_01": _explorer("Moon rock under glass", "decor/collectibles/moon-rock", "desk moon space stone dome"),
    "GD_PenguinPlush_01": _explorer("Plush penguin", "decor/toys/plush", "desk penguin soft toy scarf arctic"),
    "GD_SummitFlag_01": _explorer("Flag on a summit", "decor/collectibles/summit-flag", "desk mountain snow flag climbing"),
    "GD_Spyglass_01": _explorer("Spyglass on a stand", "decor/collectibles/spyglass", "desk telescope brass sea ship leather"),
    "GD_MapRolls_01": _explorer("Tub of rolled maps", "decor/clutter/maps", "floor maps charts rolls tub paper"),
    "GD_SandBottle_01": _explorer("Bottle of colored sand", "decor/collectibles/sand-bottle", "desk desert sand layers glass cork"),
    "FD_SpaceFood_01": _explorer("Space meal", "food/meals/space-meal", "desk space food pouches tube astronaut tray"),
    "FD_Smores_01": _explorer("S'mores", "food/bakery/smores", "desk marshmallow chocolate biscuit campfire camping"),
    "FD_CoconutDrink_01": _explorer("Coconut drink", "food/drinks/coconut", "desk island beach tropical umbrella straw"),
    "GD_Barometer_01": _explorer("Wall barometer", "decor/wall/barometer", "wall weather brass dial ship"),
    "GD_ShipWheel_01": _explorer("Ship's wheel", "decor/wall/ship-wheel", "wall sea boat wheel wood brass"),
    "GD_LifeRing_01": _explorer("Life ring", "decor/wall/life-ring", "wall sea boat rescue ring rope red white"),
    "GD_Snowshoes_01": _explorer("Crossed snowshoes", "decor/wall/snowshoes", "wall snow winter cabin wood"),
    "GD_ButterflyCase_01": _explorer("Butterfly collection", "decor/wall/butterflies", "wall butterflies frame insects museum"),
    "GD_TravelTrunk_01": _explorer("Travel trunk", "decor/clutter/trunk", "floor trunk chest luggage stickers navy"),
    "GD_Sled_01": _explorer("Wooden sled", "decor/clutter/sled", "floor sled snow winter wood red"),
    NET: _explorer("Butterfly net", "decor/clutter/butterfly-net", "carry hand net insects jungle"),
    STAFF: _explorer("Hiking staff", "decor/clutter/hiking-staff", "carry hand walking stick mountain badges"),
}

BRICK, BREAD, CHINA, SAUCE, LEMON, MINT = "brick", "stucco", "porcelain", "rust_dark", "lemon", "tile_green"
BOARD, PLATE, BERRIES = "Board", "Plate", "Strawberry"


def _world(name, type_, tags):
    return _row(name, type_, f"food lunch world {tags}")


CONE, MATE, COCOA, BURRITO = "FD_IceCreamCone_01", "FD_MateGourd_01", "FD_HotCocoa_01", "FD_Burrito_01"
WORLD = {
    "FD_Sushi_01": _world("Sushi", "food/meals/sushi", "desk japan rice fish rolls salmon chopsticks"),
    "FD_Tacos_01": _world("Three tacos", "food/meals/tacos", "desk mexico tortilla beef salsa lime"),
    "FD_DumplingSteamer_01": _world("Steamed dumplings", "food/meals/dumplings", "desk china bamboo steamer dim-sum sauce"),
    "FD_Thali_01": _world("Thali", "food/meals/thali", "desk india curry lentils rice flatbread steel tray vegetarian"),
    "FD_Mezze_01": _world("Mezze plate", "food/meals/mezze", "desk hummus falafel flatbread olives vegetarian"),
    "FD_Paella_01": _world("Paella", "food/meals/paella", "desk spain rice prawns mussels pan lemon"),
    "FD_Injera_01": _world("Injera with stews", "food/meals/injera", "desk ethiopia eritrea flatbread stew tray"),
    "FD_Bibimbap_01": _world("Bibimbap", "food/meals/bibimbap", "desk korea rice egg vegetables stone bowl"),
    "FD_Onigiri_01": _world("Rice balls", "food/meals/rice-balls", "desk japan onigiri rice seaweed"),
    "FD_Samosas_01": _world("Samosas", "food/meals/samosas", "desk india pastry chutney fried"),
    "FD_Pretzel_01": _world("Soft pretzel", "food/bakery/pretzel", "desk germany salt mustard bread"),
    "FD_JollofRice_01": _world("Jollof rice", "food/meals/jollof", "desk nigeria ghana senegal rice plantain chicken"),
    "FD_Salad_01": _world("Salad bowl", "food/meals/salad", "desk greens tomato egg cucumber healthy vegetarian"),
    "FD_CheeseBoard_01": _world("Cheese board", "food/meals/cheese-board", "desk cheese crackers grapes figs knife party"),
    "FD_Pancakes_01": _world("Pancakes", "food/bakery/pancakes", "desk breakfast syrup butter berries"),
    "FD_Macarons_01": _world("Box of macarons", "food/bakery/macarons", "desk france almond sweet gift box"),
    "FD_Baklava_01": _world("Baklava", "food/bakery/baklava", "desk turkey greece pastry nuts honey sweet"),
    "FD_Sundae_01": _world("Ice cream sundae", "food/bakery/sundae", "desk ice-cream sweet cherry glass"),
    "FD_Matcha_01": _world("Matcha with a whisk", "food/drinks/matcha", "desk japan green tea bowl whisk"),
    CONE: _world("Ice cream cone", "food/bakery/ice-cream-cone", "carry hand ice-cream sweet waffle summer"),
    MATE: _world("Mate in a gourd", "food/drinks/mate", "carry hand desk argentina uruguay tea gourd straw"),
    COCOA: _world("Hot cocoa", "food/drinks/cocoa", "carry hand desk chocolate marshmallow winter mug"),
    BURRITO: _world("Burrito", "food/meals/burrito", "carry hand mexico wrap foil"),
}

LAMP = "decor/lighting/desk-lamp"


def _lamp(name, tags):
    return _row(name, LAMP, f"desk lamp light glow {tags}")


def _hobby(name, type_, tags):
    return _row(name, type_, f"desk hobby {tags}")


LAMPS = {
    "GO_Lamp_Gooseneck_01": _lamp("Gooseneck lamp", "1950s fifties vintage reading bend green"),
    "GO_Lamp_Reading_01": _lamp("Brass reading lamp", "classic library arm reading"),
    "GO_Lamp_Leaded_01": _lamp("Leaded glass lamp", "stained colored glass flowers classic"),
    "GO_Lamp_Tripod_01": _lamp("Wooden tripod lamp", "drum shade cloth modern"),
    "GO_Lamp_Moon_01": _lamp("Moon lamp", "moon space night cradle"),
    "GO_Lamp_Salt_01": _lamp("Salt crystal lamp", "rock crystal orange calm"),
    "GO_Lamp_Jellyfish_01": _lamp("Jellyfish lamp", "sea water neon violet"),
    "GO_Lamp_Bunny_01": _lamp("Bunny night light", "rabbit cute animal night-light"),
    "GO_Lamp_Rocket_01": _lamp("Rocket lamp", "space launch smoke fire fun"),
    "GO_Lamp_Lighthouse_01": _lamp("Lighthouse lamp", "sea rock tower stripes harbor"),
    "GO_Lamp_Fiber_01": _lamp("Fiber optic lamp", "fountain retro neon violet"),
}
KITE, ROD, BODYBOARD, ACCORDION = "GD_Kite_01", "GD_FishingRod_01", "GD_Bodyboard_01", "GD_Accordion_01"
SEWING = "decor/clutter/sewing"
HOBBIES = {
    "GD_SewingMachine_01": _hobby("Sewing machine", SEWING, "sew thread needle cloth vintage black gold"),
    "GD_SewingBox_01": _hobby("Sewing box", SEWING, "sew thread spools buttons pincushion tape"),
    "GD_Embroidery_01": _hobby("Embroidery on a stand", SEWING, "needle thread hoop flower cloth"),
    "GD_RecordPlayer_01": _hobby("Record player", "decor/electronics/record-player", "music vinyl record turntable"),
    "GD_ModelTrain_01": _hobby("Model railway", "decor/clutter/model", "train steam engine track tunnel station"),
    "GD_StampAlbum_01": _hobby("Stamp album", "decor/clutter/stamps", "stamps collection magnifier tweezers"),
    "GD_Synthesizer_01": _hobby("Synthesizer", "decor/electronics/synthesizer", "music keys knobs electronic piano"),
    "GD_ModelPlane_01": _hobby("Half-built model plane", "decor/clutter/model", "airplane kit glue paint parts"),
    "GD_SlideProjector_01": _hobby("Slide projector", "decor/electronics/projector", "1950s fifties vintage photo slides vacation"),
    "GD_Watercolors_01": _hobby("Watercolors", "decor/clutter/art", "paint brush picture lake art"),
    "GO_SolderingBench_01": _hobby("Soldering station", "decor/electronics/soldering", "electronics circuit board iron maker"),
    KITE: _hobby("Kite", "decor/clutter/kite", "carry hand diamond tail wind fly"),
    ROD: _hobby("Fishing rod", "decor/clutter/fishing", "carry hand fish reel float line"),
    BODYBOARD: _hobby("Bodyboard", "decor/clutter/board", "carry arm sea beach surf wave"),
    ACCORDION: _hobby("Accordion", "decor/clutter/instrument", "carry music bellows keys red"),
}

ASSETS_THINGS = {**FIFTIES, **FUTURE, **PLAYFUL, **EVERYDAY, **EXPLORER, **WORLD, **LAMPS, **HOBBIES}
BUILD_THINGS = {"desk_fifties": {"script": "desk_fifties.py", "ids": list(FIFTIES)}, "desk_future": {"script": "desk_future.py", "ids": list(FUTURE)},
                "desk_playful": {"script": "desk_playful.py", "ids": list(PLAYFUL)},
                "desk_everyday": {"script": "desk_everyday.py", "ids": list(EVERYDAY)},
                "desk_explorer": {"script": "desk_explorer.py", "ids": list(EXPLORER)},
                "desk_world": {"script": "desk_world.py", "ids": list(WORLD)},
                "desk_lamps": {"script": "desk_lamps.py", "ids": list(LAMPS)},
                "desk_hobbies": {"script": "desk_hobbies.py", "ids": list(HOBBIES)}}
CARRIED = {"GD_PressCamera_01": .08, "GD_Handbag_01": .268, "GD_HatBox_01": .315, "GD_Record_01": None, "FD_Milkshake_01": .09,
           "FD_NoodleBowl_01": None, "FD_GlowDrink_01": .06, "GD_Umbrella_Clear_01": .06, "GD_Umbrella_Clear_02": .85,
           "GD_RubberChicken_02": .35, "GD_FoamFinger_01": .03, "GO_Boombox_01": .265, "GO_Megaphone_01": .232, "FD_BubbleTea_01": .075, "GD_Ukulele_02": .36,
           "GD_GiantPencil_01": .20, "GD_StarWand_01": .06, "GD_FeatherDuster_01": .08,
           YOGA: .31, FOLDERS: None, COFFEES: None, GUITAR: None, GROCERIES: None, CARRIER: .312,
           NET: .08, STAFF: .83, CONE: .06, MATE: .045, COCOA: .045, BURRITO: .035,
           KITE: None, ROD: .20, BODYBOARD: None, ACCORDION: None}


def _paint(base, parts, **presets):
    """A model's color parts and its presets; a preset gives one swatch per part, in order (None: as built). Underscores in names are spaces."""
    return {"base": base, "parts": parts, "presets": {
        name.replace("_", " "): {"set": {part: swatch for part, swatch in zip(parts, swatches) if swatch}} for name, swatches in presets.items()}}


PAINTS_THINGS = {
    "GO_Typewriter_01": _paint("Teal", {CASE: TEAL, KEYS: CREAM}, Black=(BLACK, WHITE), Red=(RED, CREAM), Green=(GREEN, CREAM)),
    "GO_CardWheel_01": _paint("Steel", {"Frame": STEEL, "Knobs": BLACK}, Brass=(BRASS, LEATHER), Black=(DARK, RED)),
    "GO_AddingMachine_01": _paint(GREEN_SET, {CASE: GREEN, KEYS: CREAM, "Middle keys": MUSTARD, "Side keys": RED}, Grey=(GREY, WHITE, DARK, RED), Brown=("fabric_brown", CREAM, "tan", "tractor_green")),
    "GO_InkSet_01": _paint("Blue ink", {"Pen and ink": NAVY, "Tray": WALNUT, "Nib and bands": BRASS}, Red_ink=(MAROON, OAK), Green_ink=("pine", WALNUT, STEEL)),
    "GO_Blotter_01": _paint(GREEN_SET, {"Pad": GREEN, "Side strips": LEATHER, "Ink": NAVY}, Red=(MAROON, BLACK), Blue=("fabric_blue", "dark_brown")),
    "GD_AlarmClock_01": _paint("Red", {CASE: RED, "Bells": BRASS}, Teal=(TEAL, BRASS), Black=(BLACK, "copper"), Cream=(CREAM, BRASS)),
    "GD_TapeRecorder_01": _paint("Teal", {CASE: TEAL, "Top": CREAM, "Tape and handle": LEATHER}, Red=(RED, WHITE, "dark_brown"), Grey=("grey_suit", GREY, "dark_brown")),
    "GH_CoffeePot_01": _paint("Steel", {"Pot": STEEL, "Stripe": RED, HANDLE: BLACK}, Blue_enamel=("fabric_blue", WHITE), Copper=("copper", "dark_brown")),
    "GD_PressCamera_01": _paint("Black", {"Body": BLACK, "Bellows": "fabric_red"}, Brown=(LEATHER, BLACK), Green=("pine", "dark_brown")),
    "GD_Handbag_01": _paint("Red", {"Bag": RED, "Frame and clasp": BRASS}, Black=(BLACK, BRASS), Navy=(NAVY, STEEL), Cream=(CREAM, BRASS)),
    "GD_HatBox_01": _paint("Pink and white", {"Stripes": PINK, "Box": WHITE, "Cord and lid": BLACK}, Blue=(SKY, WHITE, NAVY), Yellow=(LEMON, WHITE, "dark_brown")),
    "GD_Record_01": _paint("Teal sleeve", {"Sleeve": TEAL, "Sun": MUSTARD, "Sun ring": RED}, Red_sleeve=(MAROON, "paint_yellow", ORANGE), Blue_sleeve=(BLUE, PINK, PURPLE)),
    "FD_Milkshake_01": _paint(BERRIES, {"Shake": PINK, "Straw": RED}, Chocolate=("teddy", RED), Vanilla=("cream", BLUE), Mint=(MINT, RED)),
    "GD_SunburstClock_01": _paint("Walnut and brass", {"Rays": WALNUT, "Rim and balls": BRASS, "Face": CREAM}, Teal=(TEAL, BRASS, WHITE), Black=(BLACK, BRASS, WHITE)),
    "GO_HoloGlobe_01": _paint("Cyan and green", {LINES: CYAN, "Land": LIME, "Foot": SLATE}, Amber=(AMBER, WARM), Violet=(VIOLET, CYAN)),
    "GD_HoloKoi_01": _paint("Amber koi", {"Koi": AMBER, "Ripples": CYAN, "Dish": SLATE}, Violet_koi=(VIOLET,), White_dish=(None, None, WHITE)),
    "GO_HoloKeys_01": _paint("Cyan", {"Keys": CYAN, "Side keys": VIOLET, "Projector": SLATE}, Amber=(AMBER, HOT), Green=(LIME, WARM)),
    "GO_ClearScreen_01": _paint("Cyan", {"Charts": CYAN, "Accents": VIOLET, "Line": LIME, "Frame": SLATE}, Amber=(AMBER, HOT, WARM), White_frame=(None, None, None, WHITE)),
    "GO_TubeClock_01": _paint(WALNUT_SET, {"Base": WALNUT, "Digits": AMBER, "Rings": BRASS}, Black_and_cyan=(BLACK, CYAN, STEEL), Oak=(OAK, AMBER, "copper")),
    "GD_PlasmaGlobe_01": _paint("Violet", {"Lightning": VIOLET, "Base": SLATE}, Cyan=(CYAN,), Red=(HOT, BLACK)),
    "GO_DataCrystals_01": _paint("Dark rack", {"Rack": SLATE, "Left core": CYAN, "Middle core": VIOLET, "Right core": AMBER}, White_rack=(WHITE,), Green_cores=(None, LIME, LIME, LIME)),
    "GD_HelperBot_01": _paint("White and blue", {"Shell": WHITE, "Trim": BLUE, "Face": CYAN}, Yellow=("paint_yellow", DARK), Pink=(PINK, PURPLE, "glow_white"), Black=(BLACK, MAROON, AMBER)),
    "GD_HoverBonsai_01": _paint("Dark bowl", {"Bowl": SLATE, "Leaves": "leaf_dark", "Foot": WALNUT}, Cherry_blossom=(None, "pink"), White_bowl=(WHITE, None, OAK), Autumn=(None, ORANGE)),
    "GD_TinyCity_01": _paint("Dark base", {"Base": SLATE, "First lights": CYAN, "Second lights": VIOLET}, Walnut_base=(WALNUT,), Warm_lights=(None, AMBER, WARM)),
    "GD_SpacePorthole_01": _paint("Orange planet", {"Rim": STEEL, "Planet": CLAY, "Clouds": ORANGE, "Ring": WARM}, Blue_planet=(DARK, "fabric_blue", SKY, CYAN),
                                  Violet_planet=(BRASS, PURPLE, GRAPE, VIOLET)),
    "FD_NoodleBowl_01": _paint("Red bowl", {"Bowl": "berry_red", "Broth": "golden", "Chopsticks": WALNUT}, Blue_bowl=("book_blue",), Spicy=(BLACK, "rust", OAK)),
    "FD_GlowDrink_01": _paint("Violet and cyan", {"Bottom": VIOLET, "Middle": PURPLE, "Top": CYAN}, Sunset=(HOT, ORANGE, WARM), Green=(LIME, "plant_green", "glow_white")),
    "GD_Umbrella_Clear_01": _paint("Cyan light", {"Light": CYAN, "Grip": SLATE}, Violet_light=(VIOLET,), Amber_light=(AMBER, WALNUT)),
    "GD_Umbrella_Clear_02": _paint("Cyan light", {"Light": CYAN, "Grip": SLATE}, Violet_light=(VIOLET,), Amber_light=(AMBER, WALNUT)),
    "GD_RubberChicken_01": _paint("Yellow", {"Skin": YELLOW, "Legs and beak": ORANGE, "Comb": BERRY}, White=(WHITE, ORANGE, BERRY), Brown=("teddy", YELLOW, BERRY)),
    "GD_RubberChicken_02": _paint("Yellow", {"Skin": YELLOW, "Legs and beak": ORANGE, "Comb": BERRY}, White=(WHITE, ORANGE, BERRY), Brown=("teddy", YELLOW, BERRY)),
    "GD_FoamFinger_01": _paint("Blue", {"Hand": BLUE, "Number": PALE}, Red=(BERRY, YELLOW), Green=("pine", BRASS), Black=(BLACK, ORANGE)),
    "GO_Boombox_01": _paint("Dark", {CASE: DARK, "Dial": IVORY, "Speakers": BLACK}, Red=(MAROON, PALE, BLACK), Pink=("fabric_pink", IVORY, PURPLE), Blue=(BLUE, PALE, NAVY)),
    "GO_Megaphone_01": _paint(WHITE_RED_SET, {"Horn": PALE, "Ends": BERRY, "Grip": BLACK}, Yellow_and_black=(YELLOW, BLACK, DARK), Blue_and_white=(BLUE, PALE, NAVY)),
    "FD_BubbleTea_01": _paint("Milk tea", {"Tea": "tan", "Straw and band": "pink"}, Strawberry=("fabric_pink", PALE), Green_tea=("grape_green", "plant_green"), Taro=(GRAPE, YELLOW)),
    "GD_Ukulele_01": _paint("Light top", {"Top": OAK, "Back and sides": "teddy", "Neck": WALNUT}, Blue=(SKY, BLUE), Red=(BERRY, MAROON), Green=(APPLE, "plant_green")),
    "GD_Ukulele_02": _paint("Light top", {"Top": OAK, "Back and sides": "teddy", "Neck": WALNUT}, Blue=(SKY, BLUE), Red=(BERRY, MAROON), Green=(APPLE, "plant_green")),
    "GD_GiantPencil_01": _paint("Yellow", {"Barrel": YELLOW, "Lead": DARK}, Red=(BERRY, BERRY), Blue=(BLUE, BLUE), Green=("plant_green", "plant_green")),
    "GD_StarWand_01": _paint("Gold star", {"Star": BRASS, "Star edges": "golden", "First ribbon": "pink", "Second ribbon": PURPLE}, Pink_star=("pink", "fabric_pink", PALE, BLUE), Glowing_star=(CYAN, "glow_white", CYAN, VIOLET)),
    "GD_FeatherDuster_01": _paint("Pink and violet", {"Outer feathers": "pink", "Middle feathers": PURPLE, HANDLE: WALNUT}, Rainbow=(SKY, YELLOW, BERRY), Grey=("fur_grey", PALE, BLACK)),
    "GD_MagicHat_01": _paint("Black hat", {"Hat": BLACK, "Lining and band": BERRY, "Rabbit": PALE}, Violet_hat=(PURPLE, BRASS, PALE), Brown_rabbit=(None, "navy", "teddy")),
    "GD_DiscoBall_01": _paint("Cyan and violet", {"First lights": CYAN, "Second lights": VIOLET, "Foot": BLACK}, Gold=(AMBER, BRASS, WALNUT), Red_and_green=(HOT, LIME, DARK)),
    "GD_ChessSet_01": _paint("Brown and cream", {"Board edge": WALNUT, "Dark squares": LEATHER, "Dark men": BLACK}, Green=("pine", "fabric_green", "dark_brown"), Red_men=(WALNUT, "teddy", MAROON)),
    "GD_CrystalBall_01": _paint("Violet mist", {"Mist": VIOLET, "Globe": "clear_violet", "Star": "glow_white", "Foot": BRASS}, Cyan_mist=(CYAN, "clear_cyan", None, STEEL), Amber_mist=(AMBER, "clear_glass", None, WALNUT), Green_mist=(LIME, "clear_green", None, BLACK)),
    "GD_AnswerBall_01": _paint("Black", {"Ball": BLACK, "Triangle": CYAN, "Foot": BRASS}, Red=(MAROON, AMBER, STEEL), Violet=(PURPLE, "glow_white", STEEL)),
    "GD_MusicBox_01": _paint("Pink", {"Box": "fabric_pink", "Edges": BRASS, "Dress": "pink"}, Blue=("fabric_blue", STEEL, PALE), Cream=(CREAM, BRASS, BERRY), Walnut=(WALNUT, BRASS, PURPLE)),
    "GD_DeskHoop_01": _paint(WHITE_RED_SET, {BOARD: PALE, LINES: BERRY, "Foot": BLACK}, Blue=(BLUE, PALE, DARK), Black_and_gold=(BLACK, BRASS, WALNUT)),
    "GD_DominoLine_01": _paint("Five colors", {"First": BERRY, "Second": PALE, "Third": BLUE, "Fourth": YELLOW, "Fifth": APPLE}, Black_and_white=(BLACK, PALE, BLACK, PALE, BLACK), Dark=(MAROON, PALE, NAVY, "golden", "pine")),
    "GD_FidgetSpinner_01": _paint("Blue", {"Arms": BLUE, "Bearings": STEEL}, Red=(BERRY, BLACK), Black=(BLACK, BRASS), Glowing=(CYAN, DARK)),
    "GD_MarbleRun_01": _paint("Bright", {"Top track": BERRY, "Middle track": YELLOW, "Bottom track": BLUE, "Posts": OAK}, Plain=("dough", "dough", "dough", WALNUT), Dark=(PURPLE, BLUE, SKY, BLACK)),
    "GD_DeskCatapult_01": _paint("Oak", {"Frame": OAK, "Arm and wheels": WALNUT}, Walnut=(WALNUT, OAK), Red=(BERRY, BLACK)),
    "GO_TabletStand_01": _paint("Silver", {"Stand": STEEL, CASE: DARK}, Gold=(BRASS, SUIT), Black=(BLACK, SUIT), Pink=(PINK, NAVY)),
    "GO_LaptopStand_01": _paint("Silver stand", {"Stand": STEEL, CASE: SUIT}, Gold_stand=(BRASS, STEEL), White_stand=(PALE, SOFT), Black_stand=(CHARCOAL, SOFT)),
    "GO_VRHeadset_01": _paint("White shell", {CASE: PALE, "Strap": SUIT}, Blue=(BLUE, NAVY), Pink=(PINK, GRAPE), Black=(DARK, SOFT)),
    "GO_EReader_01": _paint("Teal cover", {COVER: TEAL}, Red_cover=(MAROON,), Brown_cover=(LEATHER,), Navy_cover=(NAVY,)),
    "GD_Camera_01": _paint("Grey", {"Body": SUIT, "Top and rings": STEEL}, Brown=(LEATHER, STEEL), Black=(DARK, SOFT), Red=(MAROON, IVORY)),
    "GO_Printer3D_01": _paint("Orange print", {"Print and spool": ORANGE, "Print head": BERRY, "Frame": DARK}, Green_print=(APPLE, BLUE), Pink_print=(PINK, TEAL), White_frame=(BLUE, ORANGE, PALE)),
    "GO_Humidifier_01": _paint("White and oak", {"Body": PALE, "Foot": OAK}, Green=(GREEN, WALNUT), Pink=(PINK, OAK), Navy=(NAVY, WALNUT)),
    "GH_EspressoMaker_01": _paint("Silver", {"Pot": STEEL, "Handle and knob": BLACK}, Red=(BERRY, BLACK), Copper=("copper", WALNUT), Green=(GREEN, WALNUT)),
    "GH_PourOver_01": _paint("White", {"Filter holder": PALE}, Red=(BERRY,), Teal=(TEAL,), All_black=(BLACK,)),
    "GH_TeaSet_01": _paint("Teal", {"Pot and cups": TEAL, "Tray and handle": OAK}, White=(PALE, WALNUT), Navy=(NAVY, OAK), Terracotta=(CLAY, WALNUT)),
    "GO_TissueBox_01": _paint("Light blue", {"Box": SKY, "Dark diamonds": NAVY}, Pink=(PINK, BERRY), Green=(GREEN, "pine"), Yellow=(MUSTARD, "dark_brown")),
    "GO_DeskShelf_01": _paint("Light boards", {"Boards": OAK, "Back": IVORY}, Dark=(WALNUT, TAN), White=(PALE, SOFT), Green=(GREEN, IVORY)),
    "GO_BookEnds_01": _paint("Teal and pink", {"Arches": TEAL, "Middle arch": "pink"}, Orange_and_cream=(CLAY, TAN), Black_and_white=(BLACK, SOFT), Violet_and_sky=(GRAPE, SKY)),
    "GH_PlantMister_01": _paint(BRASS_SET, {"Bottle": BRASS, "Pump": DARK}, Copper=("copper", BLACK), Green=(GREEN, BRASS), White=(PALE, BRASS)),
    "GD_KnittingBasket_01": _paint("Green scarf", {"Scarf": APPLE, "Basket": TAN}, Red_scarf=(MAROON, TAN), Navy_scarf=(NAVY, IVORY), Violet_scarf=(GRAPE, OAK)),
    "FD_BentoBox_01": _paint("Red", {"Box": MAROON}, Navy=(NAVY,), Wood_tone=(OAK,), Green=(GREEN,)),
    "FD_FruitBowl_01": _paint("Dark", {"Bowl": WALNUT}, Light=(OAK,), White=(PALE,), Blue=(SKY,)),
    YOGA: _paint("Teal", {"Mat": TEAL, "Edge lines": NAVY, "Strap": WALNUT}, Violet=(GRAPE, PINK, BLACK), Pink=(PINK, BERRY, PALE), Black=(DARK, SOFT, TAN)),
    FOLDERS: _paint("Plain", {"Front folder": TAN, "Second folder": BLUE, "Last folder": BERRY}, Green=(GREEN, "golden", "pine"), Navy=(NAVY, SKY, PINK)),
    COFFEES: _paint("Red and green", {"First sleeves": BERRY, "Other sleeves": APPLE}, Brown=(LEATHER, TAN), Blue_and_yellow=(BLUE, "golden"), Teal_and_pink=(TEAL, PINK)),
    GUITAR: _paint("Black case", {CASE: BLACK, "Seam": STEEL, "Side handle": WALNUT}, Brown=(LEATHER, IVORY, BLACK), Blue=(NAVY, BRASS, WALNUT), Green=(GREEN, BRASS, WALNUT)),
    GROCERIES: _paint("Green sign", {"Sign": APPLE}, Red_sign=(BERRY,), Navy_sign=(NAVY,)),
    "GO_SketchTablet_01": _paint("Dark", {"Frame": DARK}, White=("fabric_grey",), Blue=(NAVY,)),
    "GH_Carafe_01": _paint("Light stopper", {"Stopper": OAK}, Dark_stopper=(WALNUT,), Black_stopper=(BLACK,)),
    "GD_Jigsaw_01": _paint("Cream board", {BOARD: IVORY}, Dark_board=(WALNUT,), Black_board=(BLACK,)),
    CARRIER: _paint("Teal, ginger cat", {"Lid": TEAL, "Base": IVORY, "Cat": ORANGE}, Pink_and_grey_cat=(PINK, SOFT, "fur_grey"), Red_and_brown_cat=(BERRY, TAN, "teddy"), Navy_and_sand_cat=(NAVY, SOFT, "golden")),
    "GD_Sextant_01": _paint(BRASS_SET, {"Frame": BRASS, "Block": WALNUT, "Arm": STEEL, "Scale marks": "dark_brown"}, Silver=(STEEL, BLACK, BRASS, BLACK), Dark=(DARK, OAK, BRASS, IVORY)),
    "GD_FieldJournal_01": _paint("Brown cover", {COVER: LEATHER, "Fern": "pine"}, Navy_cover=(NAVY, "plant_green"), Black_cover=(BLACK, "teddy")),
    "GD_RockTray_01": _paint("Light wood", {"Tray": OAK}, Dark_wood=(WALNUT,), White=(PALE,)),
    "GD_Ammonite_01": _paint("Sand stone", {"Shell": TAN, "Foot": WALNUT, "Claws": BRASS}, Grey_stone=("rock", BLACK, STEEL), Red_stone=(CLAY, OAK, BRASS)),
    "GD_IceCore_01": _paint("Steel cradle", {"Cradle": STEEL, "Label": YELLOW}, Black=(BLACK, ORANGE), White=(PALE, SKY)),
    "GO_RadioSet_01": _paint("Green case", {CASE: "pine", "Front": TRAY, "Scale": IVORY}, Blue=(NAVY, STEEL, SKY), Sand=("khaki_dark", LINEN, YELLOW), Red=(MAROON, LINEN, PALE)),
    "GD_MoonRock_01": _paint("Black foot", {"Foot": BLACK, PLATE: BRASS}, Walnut_foot=(WALNUT, BRASS), White_foot=(PALE, STEEL)),
    "GD_PenguinPlush_01": _paint("Navy, yellow scarf", {"Body": NAVY, "Scarf": YELLOW}, Grey_and_red_scarf=(DARK, BERRY), Sky_and_orange_scarf=(SKY, "basket_orange"), Pink_and_teal_scarf=(PINK, TEAL)),
    "GD_SummitFlag_01": _paint("Orange", {"Flag": ORANGE}, Red=(BERRY,), Blue=(BLUE,), Green=(APPLE,), Yellow=(YELLOW,)),
    "GD_Spyglass_01": _paint("Brown leather", {"Grip": LEATHER, "Tubes": BRASS, "Foot": WALNUT}, Black_leather=(SUIT, STEEL, BLACK), Green_leather=("pine", BRASS, OAK)),
    "GD_MapRolls_01": _paint("Tan", {"Tub": TAN, "Hoops": LEATHER}, White=(PALE, NAVY), Dark=(WALNUT, BRASS)),
    "GD_SandBottle_01": _paint("Desert", {"Third layer": ORANGE, "Thin layer": PURPLE, "Bottom layer": BERRY, "Top layer": CLAY}, Sea=(SKY, NAVY, TEAL, BLUE), Forest=(APPLE, "pine", "plant_green", GREEN)),
    "FD_SpaceFood_01": _paint("Grey tray", {"Tray": TRAY, "Tube": SKY}, Blue_tray=(BLUE, ORANGE), White_tray=(CHINA, BERRY)),
    "FD_Smores_01": _paint("Oak slab", {"Slab": OAK}, Dark_slab=(WALNUT,), Pale_slab=("dough",)),
    "FD_CoconutDrink_01": _paint("Pink", {"Drink": "pink", "Umbrella": BERRY, "Umbrella and straw": YELLOW}, Green=(APPLE, TEAL, PALE), Blue=(SKY, NAVY, PALE), Yellow=(LEMON, GRAPE, PINK)),
    "GD_Barometer_01": _paint("Dark wood and brass", {"Face board": WALNUT, "Rim": BRASS}, Oak_and_steel=(OAK, STEEL), Black_and_brass=(BLACK, BRASS), White_and_copper=(PALE, "copper")),
    "GD_ShipWheel_01": _paint("Walnut with brass", {"Wheel": WALNUT, "Hub and band": BRASS}, Oak=(OAK, STEEL), White_and_navy=(PALE, NAVY), Teal=(TEAL, BRASS)),
    "GD_LifeRing_01": _paint("Red and white", {"Bands": BERRY, "Ring": PALE, "Rope": TAN}, Orange=("white_b", ORANGE, DARK), Blue_and_white=(BLUE, PALE, TAN), Black_and_white=(DARK, PALE, BRASS)),
    "GD_Snowshoes_01": _paint("Light wood", {"Frames": OAK, "Web": IVORY, "Straps": LEATHER}, Dark_wood=(WALNUT, TAN, BLACK), Red=(BERRY, PALE, BLACK)),
    "GD_ButterflyCase_01": _paint(WALNUT_SET, {"Frame": WALNUT, "Back": IVORY}, Black=(BLACK, SOFT), White=("label_white", TAN), Oak=(OAK, IVORY)),
    "GD_TravelTrunk_01": _paint("Navy", {"Trunk": NAVY, "Ribs": OAK, "Corners": BRASS, "Side handles": LEATHER}, Brown=("teddy", WALNUT, BRASS, BLACK), Green=("pine", TAN, STEEL, BLACK), Maroon=(MAROON, OAK, BRASS, BLACK)),
    "GD_Sled_01": _paint("Red and cream", {"Wide stripes": BERRY, "Slats between": IVORY, "Frame": OAK}, Green_and_cream=(GREEN, IVORY, WALNUT), All_wood=("dough", "dough", OAK), Blue_and_white=(BLUE, PALE, OAK)),
    NET: _paint("Red grip", {"Grip": BERRY, "Pole": OAK}, Green_grip=("pine", WALNUT), Yellow_grip=(YELLOW, DARK)),
    STAFF: _paint("Brown", {"Stick": "log", "Grip": LEATHER}, Dark=(WALNUT, BLACK), Pale=("dough", "pine")),
    "FD_Sushi_01": _paint("Light board", {BOARD: OAK, "Chopsticks": WALNUT}, Dark_board=(WALNUT, BLACK), Slate_board=(DARK, "teddy")),
    "FD_Tacos_01": _paint("Steel rack", {"Rack": STEEL, "Meat": "dark_brown"}, Red_rack=(BERRY, "teddy"), Black_rack=(BLACK, "rust")),
    "FD_DumplingSteamer_01": _paint("Bamboo", {"Steamer": OAK, "Bands": "tan", "Sauce dish": NAVY}, Dark_bamboo=(WALNUT, LEATHER, MAROON), Green_dish=(OAK, "tan", MINT)),
    "FD_Thali_01": _paint("Steel", {"Tray and bowls": STEEL, "First stew": "rust"}, Brass=(BRASS, "rust"), Copper=("copper", BRICK)),
    "FD_Mezze_01": _paint("Teal plate", {PLATE: TEAL, "Hummus": IVORY}, White_plate=(WHITE, CREAM), Beet_hummus=(NAVY, "fabric_pink")),
    "FD_Paella_01": _paint("Black pan", {"Pan": DARK, "Handles": "fabric_red", "Rice": YELLOW}, Steel_pan=(STEEL, STEEL, YELLOW), Squid_ink=(STEEL, BERRY, BLACK)),
    "FD_Injera_01": _paint("Straw tray", {"Tray": "tan", "Pattern": BRICK, "Bread": BREAD}, Green_pattern=("straw", "pine", BREAD), Dark_bread=("tan", NAVY, "fabric_brown")),
    "FD_Bibimbap_01": _paint("Stone bowl", {"Bowl": DARK, "Rice": WHITE}, Brass_bowl=(BRASS, WHITE), White_bowl=(WHITE, BREAD)),
    "FD_Onigiri_01": _paint("White plate", {PLATE: CHINA, "Rice": WHITE}, Blue_plate=(NAVY, WHITE), Brown_rice=(MINT, BREAD)),
    "FD_Samosas_01": _paint("Clay plate", {PLATE: BRICK, "Chutney": "pine"}, Blue_plate=("fabric_blue", "rust"), White_plate=(CHINA, "pine")),
    "FD_Pretzel_01": _paint("Blue napkin", {"Stripes": SKY, "Pretzel": "rust", "Mustard": YELLOW}, Red_napkin=(BERRY, "rust", YELLOW), Light_pretzel=("pine", CLAY, "golden")),
    "FD_JollofRice_01": _paint("White plate", {PLATE: CHINA, "Rice": CLAY}, Green_plate=(MINT, CLAY), Yellow_plate=("paint_yellow", "cloth_red")),
    "FD_Salad_01": _paint("Wooden bowl", {"Bowl": OAK, "Dark leaves": "pine"}, White_bowl=(CHINA, "pine"), Red_leaves=(WALNUT, MAROON)),
    "FD_CheeseBoard_01": _paint("Dark board", {BOARD: WALNUT, "Grapes and figs": PURPLE}, Light_board=(OAK, PURPLE), Slate=(DARK, MAROON)),
    "FD_Pancakes_01": _paint("Blue plate", {PLATE: SKY, "Syrup": SAUCE}, Chocolate=(WHITE, "dark_brown"), Berry_sauce=(CREAM, MAROON)),
    "FD_Macarons_01": _paint("Blue box", {"Box": SKY, "Ends": "pink"}, Black_box=(BLACK, CREAM), Mint_box=(MINT, "fabric_pink")),
    "FD_Baklava_01": _paint("Navy plate", {PLATE: NAVY, "Pastry": "crust"}, White_plate=(CHINA, "crust"), Red_plate=(MAROON, "golden")),
    "FD_Sundae_01": _paint(BERRIES, {"First scoop": "pink", "Sauce": SAUCE, "Third scoop": "dark_brown"}, Mint=(MINT, SAUCE, CREAM), Mango=(ORANGE, BERRY, LEMON)),
    "FD_Matcha_01": _paint("Clay bowl", {"Bowl": CLAY, "Sweet": "pink", PLATE: NAVY}, Black_bowl=(BLACK, WHITE, MAROON), White_bowl=(CHINA, MINT, "fabric_blue")),
    CONE: _paint(BERRIES, {"Bottom scoop": "pink", "Top scoop": WHITE}, Mint=(MINT, "dark_brown"), Mango=(ORANGE, LEMON), Blueberry=(PURPLE, "pink")),
    MATE: _paint("Brown gourd", {"Gourd": SAUCE, "Band": IVORY}, Black_leather=(BLACK, STEEL), Painted=(TEAL, YELLOW)),
    COCOA: _paint("Teal mug", {"Mug": TEAL, "Candy": BERRY}, Red_mug=(BERRY, "pine"), Navy_mug=(NAVY, BERRY)),
    BURRITO: _paint("Foil", {"Wrap": STEEL, "Filling": "dark_brown"}, Paper=("teddy", "dark_brown"), Beans=(STEEL, SAUCE)),
    "GO_Lamp_Gooseneck_01": _paint(GREEN_SET, {"Shade and foot": "pine", "Neck": BRASS}, Red=(BERRY, STEEL), Cream=(IVORY, BRASS), Black=(BLACK, STEEL)),
    "GO_Lamp_Reading_01": _paint(BRASS_SET, {"Frame": BRASS, "Knob": BLACK}, Silver=(STEEL, BLACK), Black=(DARK, BRASS), Copper=("copper", "dark_brown")),
    "GO_Lamp_Leaded_01": _paint("Red flowers", {"Flowers": BERRY, "Flower middles": "golden", "Leaves": "pine", "Background": "lamp_shade"}, Blue_flowers=(BLUE, YELLOW, GREEN, SKY), Violet_flowers=(GRAPE, "golden", APPLE, PINK),
                                Autumn=(ORANGE, MAROON, "teddy", IVORY)),
    "GO_Lamp_Tripod_01": _paint("Light legs", {"Legs": OAK, "Shade": "lamp_shade", "Shade bands": TEAL}, Dark_legs=(WALNUT, CREAM, BERRY), Navy_shade=(OAK, NAVY, "golden"), Black_legs=(BLACK, SOFT, STEEL)),
    "GO_Lamp_Moon_01": _paint("White moon", {"Moon": "glow_white", "Seas": SOFT, "Cradle": WALNUT}, Yellow_moon=(WARM, MUSTARD, OAK), Blue_moon=(CYAN, "fabric_blue", BLACK)),
    "GO_Lamp_Salt_01": _paint("Dark foot", {"Foot": WALNUT}, Light_foot=(OAK,), Black_foot=(DARK,)),
    "GO_Lamp_Jellyfish_01": _paint("Dark", {"Foot and lid": SLATE, "Upper jellyfish": VIOLET, "Middle jellyfish": CYAN, "Lower jellyfish": AMBER}, White=(PALE, HOT, AMBER, WARM), Navy=(NAVY, CYAN, LIME, VIOLET)),
    "GO_Lamp_Bunny_01": _paint("Warm", {"Body": WARM, "Cheeks and ears": "pink"}, White=("glow_white", "fabric_pink"), Violet=(VIOLET, PALE), Green=(LIME, YELLOW)),
    "GO_Lamp_Rocket_01": _paint(WHITE_RED_SET, {"Rocket": PALE, "Nose and fins": BERRY, "Fire": AMBER}, Blue=(SKY, NAVY, AMBER), Gold=(YELLOW, BLACK, HOT), Green_fire=(SUIT, ORANGE, LIME)),
    "GO_Lamp_Lighthouse_01": _paint("Red and white", {"Stripes and cap": BERRY, "Stripes between and surf": PALE, "Sea": "fabric_blue"}, Blue_and_white=(NAVY, PALE, TEAL), Black_and_white=(BLACK, PALE, "fabric_blue"), Green_and_cream=("pine", IVORY, SKY)),
    "GO_Lamp_Fiber_01": _paint("Violet and cyan", {"Foot": SLATE, "First tips": CYAN, "Second tips and ring": VIOLET}, Warm=(WALNUT, AMBER, WARM), Red_and_green=(PALE, LIME, HOT)),
    "GD_SewingMachine_01": _paint("Black and gold", {"Machine": BLACK, LINES: BRASS, "Foot": WALNUT, "Cloth": SKY, "Thread": BERRY}, Green=("pine", BRASS, OAK, PINK, YELLOW), Cream=(IVORY, MAROON, WALNUT, TEAL, ORANGE), Pink=(PINK, PALE, OAK, TEAL, BLUE)),
    "GD_SewingBox_01": _paint("Light box", {"Box and reels": OAK, "Lining": LINEN}, Dark_box=(WALNUT, PINK), White_box=(CREAM, SOFT)),
    "GD_Embroidery_01": _paint("Red and pink flower", {"Petals and thread": BERRY, "Petals between": "pink", "Cloth": LINEN, "Hoop and stand": OAK}, Blue_flower=(BLUE, SKY, LINEN, WALNUT), Yellow_flower=(ORANGE, PALE, SKY, OAK)),
    "GD_RecordPlayer_01": _paint(WALNUT_SET, {"Box": WALNUT, "Deck": SUIT, "Record label": BERRY, "Knobs": BRASS}, White=(PALE, SOFT, ORANGE, STEEL), Red=(MAROON, IVORY, YELLOW, BRASS), Teal=(TEAL, IVORY, PINK, STEEL)),
    "GD_ModelTrain_01": _paint("Red engine", {"Engine and roof": BERRY, "First car": YELLOW, "Second car": TEAL, "Board and wood": WALNUT}, Green_engine=(GREEN, ORANGE, MAROON, OAK), Blue_engine=(BLUE, MAROON, ORANGE, WALNUT), Black_engine=(BLACK, "rust", "dark_brown", OAK)),
    "GD_StampAlbum_01": _paint("Red cover", {COVER: MAROON, "Magnifier grip": WALNUT}, Green_cover=("pine", BLACK), Navy_cover=(NAVY, OAK)),
    "GD_Synthesizer_01": _paint("Dark with cyan", {CASE: SLATE, "Display": CYAN, "Front knobs": BERRY, "Back knobs": YELLOW, "Cheeks": WALNUT}, White=(SOFT, AMBER, ORANGE, BLUE, OAK), Blue=(NAVY, LIME, PINK, TEAL, OAK), Red=(MAROON, WARM, IVORY, STEEL, BLACK)),
    "GD_ModelPlane_01": _paint("Grey plane", {"Plane": "siding_grey", "Mat": "pine"}, Green_plane=(GREEN, NAVY), Yellow_plane=("golden", "pine"), Sky_plane=(SKY, MAROON)),
    "GD_SlideProjector_01": _paint("Teal and cream", {"Lower body": TEAL, "Upper body": IVORY, HANDLE: BRASS}, Grey=(CHARCOAL, SOFT, STEEL), Red=(MAROON, IVORY, BRASS), Brown=(LEATHER, TAN, BRASS)),
    "GD_Watercolors_01": _paint("Light brush", {"Brush": OAK, "Standing brush": WALNUT}, Red_brush=(MAROON, WALNUT), White_brush=(PALE, TEAL)),
    "GO_SolderingBench_01": _paint("Navy", {"Station and grip": NAVY, "Board": "plant_green"}, Yellow=(YELLOW, "book_blue"), Green=(GREEN, MAROON), Grey=(CHARCOAL, GRAPE)),
    KITE: _paint("Four colors", {"Upper left": BERRY, "Upper right": YELLOW, "Lower right": TEAL, "Lower left": BLUE}, Pink_and_violet=(PINK, GRAPE, PINK, GRAPE), Sunset=(ORANGE, YELLOW, MAROON, BERRY), Sea=(SKY, PALE, NAVY, TEAL)),
    ROD: _paint("Navy", {"Rod": NAVY, "Grips": TAN, "Spool": BRASS}, Green=("pine", TAN, STEEL), Black=(BLACK, SUIT, BERRY)),
    BODYBOARD: _paint("Teal", {"Deck": TEAL, "Wide stripe": NAVY, "Sun and stripe": YELLOW, "Thin stripe": ORANGE}, Pink=(PINK, GRAPE, YELLOW, SKY), Orange=(ORANGE, MAROON, YELLOW, TEAL), Black=(DARK, BERRY, "golden", SOFT)),
    ACCORDION: _paint("Red", {"Ends": BERRY, "Bellows and keys": BLACK, "Brass and folds": BRASS}, Black=(CHARCOAL, MAROON, STEEL), Blue=(BLUE, NAVY, BRASS), Green=("pine", "dark_brown", BRASS)),
}
