"""What the first slice of the asset browser contains: how each model is built (BUILD) and how the browser describes it (ASSETS).

Plain data, no Blender: tools/build_site_assets.py (in Blender) reads BUILD, tools/make_manifest.py reads ASSETS.
"""

import re

SHIPS_PY = "ships.py"
INTERACTIVE_PY = "interactive.py"
CONTENTS_PY = "contents.py"
BUILDINGS_PY = "buildings.py"
OFFICE_PY = "office.py"
INSECT_BROWN_TAGS = "wild garden insect bug brown tiny"
CUBICLE_PANEL_TYPE = "furniture/cubicle/panel"
FRIDGE_TYPE = "appliances/kitchen/fridge"
REPTILIAN_TYPE = "people/alien/reptilian"
NORDIC_TYPE = "people/alien/nordic"
HORNS_AND_CLAWS = "Horns and claws"              # a color box of the Reptilians
CAT_PALE = "Patches and socks"        # the tabby's pale part (art/data/part_names.json names it the same)
SOFA_TYPE = "furniture/seating/sofa"
DEER_SUMMER = "Summer red-brown"
DEER_WINTER = "Winter gray-brown"
DEER_PALE = "Underside and muzzle"
DEER_MARKS = "Face and ear markings"
CAT_TYPE = "animals/pet/cat"
BLACK_CAT_MOUTH = {"rubber_b": "pink"}                # a dark mouth line does not show on a black coat
BLACK_AND_WHITE, BLACK_AND_TAN, BROWN_AND_WHITE, RED_AND_WHITE = "Black and white", "Black and tan", "Brown and white", "Red and white"
GRAY_AND_WHITE = "Gray and white"
DOG_TYPE = "animals/pet/dog"
DEER_TYPE = "animals/wild/deer"
BOULDER_TYPE = "nature/rocks/boulder"
CACTUS_TYPE = "nature/plants/cactus"
TOWN_HOUSE = "building/town/house"
MOBILE_SINGLE_1, MOBILE_SINGLE_2, MOBILE_SINGLE_3 = "GB_MobileHome_Single_01", "GB_MobileHome_Single_02", "GB_MobileHome_Single_03"
MOBILE_DOUBLE_1 = "GB_MobileHome_Double_01"
RED_BRICK = "Red brick"

LABEL_AND_CAP = "Label and cap"
SPRINKLES_PART = "Sprinkles and drizzle"
ORANGE_SLICE_PART = "Fruit slice"
LID_WELL = "Lid well"
CLOTH_COVER = "Cloth cover"
PEANUT_BUTTER_NAME = "Peanut butter"
CEREAL_PICTURE = "Cereal picture"
FRONT_PANEL = "Front panel"
TITLE_BAND = "Title band"
WATERMELON_TYPE = "food/produce/watermelon"
FRIES_TYPE = "food/prepared/fries"
CEREAL_TYPE = "food/boxed/cereal"
DONUT_TYPE = "food/bakery/donut"
DONUT_TAGS = "baked dessert fresh diner"
OUTER_WALLS = "Outer walls"
WALL_JOINTS = "Wall joints"
OUTER_TRIM = "Outer trim"
INSIDE_WALLS = "Inside walls"
ROOM_DOORS = "Room doors"
EXIT_DOORS = "Exit doors"
WALL_BANDS = "Wall bands"
FLOOR_BANDS = "Floor bands"
WINDOW_FRAMES = "Window frames"
WINDOW_GLASS = "Window glass"
COLUMNS_AND_TRIM = "Columns and trim"

# ===== Ids ===========================================================================================================
# The generators (art/scripts) name a model after its paint as built: GV_Tractor_Green_01. In the browser a colour is a paint, so a model whose colour is only
# a paint has an id without it. SITE_IDS maps the generator's name to the browser's (BUILD keeps the generator's names; ASSETS, PAINTS and the files in site/
# use the browser's, tools/rename_glb.py moves a build into place); the old ids stay as `aliases` in the manifest, so old links and downloads still resolve.
SITE_IDS = {
    "GV_Sedan_Blue_01": "GV_Sedan_01", "GV_Sedan_Red_Damaged_01": "GV_Sedan_Damaged_01", "GV_Van_Brown_01": "GV_Van_01", "GV_Motorcycle_Red_01": "GV_Motorcycle_01",
    "GV_Tractor_Green_01": "GV_Tractor_01", "GV_Pickup_Blue_01": "GV_Pickup_01", "GN_Butterfly_Blue_01": "GN_Butterfly_01", "FD_Grapes_Green_01": "FD_Grapes_01",
    "FM_Farmhouse_White_01": "FM_Farmhouse_01",
    "FM_Farmhouse_White_Damaged_01": "FM_Farmhouse_Damaged_01",
    "FM_Barn_Red_01": "FM_Barn_01",
    "FM_Barn_Red_Damaged_01": "FM_Barn_Damaged_01",
    "FM_Workshop_Metal_01": "FM_Workshop_01",
    "FM_Workshop_Metal_Damaged_01": "FM_Workshop_Damaged_01",
    "FM_Shed_Weathered_01": "FM_Shed_01",
    "FM_Shed_Weathered_Damaged_01": "FM_Shed_Damaged_01",
    "FM_ChickenCoop_Red_01": "FM_ChickenCoop_01",
    "FM_Outhouse_Weathered_01": "FM_Outhouse_01",
    "FM_Well_Stone_01": "FM_Well_01",
    "FM_Silo_Metal_01": "FM_Silo_01",
    "FM_Windmill_White_01": "FM_Windmill_01",
    "GB_Trailer_Beige_01": "GB_Trailer_01",
    "GB_Trailer_Beige_Damaged_01": "GB_Trailer_Damaged_01",
    "GB_Garage_White_01": "GB_Garage_01",
    "GB_Garage_White_Damaged_01": "GB_Garage_Damaged_01",
    "GB_TownHouse_Brick_01": "GB_TownHouse_01",
    "GB_TownHouse_Brick_Damaged_01": "GB_TownHouse_Damaged_01",
    "GB_Diner_Cream_01": "GB_Diner_01",
    "GB_Diner_Cream_Damaged_01": "GB_Diner_Damaged_01",
}
# files published under a generator's name before it had a browser id of its own: not in the manifest, kept so that a direct link still loads
KEPT_OLD = tuple(old for old in SITE_IDS if old.startswith("GV_") and "Tractor" not in old)
ALIASES = {new: old for old, new in SITE_IDS.items()}        # browser id -> the id it had before
# foods whose rotten look was a colour preset and is now their Condition option: the old ids still find them
ROTTEN_FOODS = (
    "Apple", "Orange", "Banana", "BananaBunch", "Carrot", "Tomato", "Potato", "Onion", "Corn",
    "Lettuce", "Cabbage", "Pumpkin", "Watermelon", "Baguette", "Cake", "Donut", "CheeseWedge", "Butter",
    "Steak", "Sausages", "Drumstick", "TurkeyRoast", "Fish", "HotDog", "Sandwich",
)
ALIASES.update({f"FD_{food}_01": f"FD_{food}_Rotten_01" for food in ROTTEN_FOODS})


def site_id(generator_id):
    """The browser's id of a model the generator calls generator_id."""
    return SITE_IDS.get(generator_id, generator_id)


# clips that play once; every other clip loops (tools/clip_check.py, art/scripts/film_strip.py)
ONE_SHOT_CLIPS = ("RearUp", "SitDown", "StandUp", "LieDown", "GetUp")
HELD_CLIPS = ("SitDown", "StandUp", "LieDown", "GetUp")   # one-shot clips held in their last pose instead of going back to Idle; the manifest lists them under "once"


# ===== How to build ==============================================================================================
# kind "static": run the art script `script` with `globals`, keep the models in `ids`.
# kind "people" / "animals" / "critters": one model at a time, then its clips; the dict maps the art script's key to the model id.
# the space models that have color presets, named once
_CAR = "SP_CarAstronaut_01"
_SPACEMAN = "SP_Astronaut_01"
_DUCK = "SP_Duck_01"
_SATELLITE = "SP_Satellite_01"
_TANK = "SP_Junk_Tank_01"
_STAGE = "SP_RocketStage_01"

_ASTEROID = "space/rock/asteroid"

BUILD = {
    "cars_fresh": {"script": "fresh_site.py",
                   "ids": ["GV_Sedan_Blue_01", "GV_Sedan_Red_Damaged_01", "GV_Taxi_Yellow_01", "GV_Van_Brown_01", "GV_Police_Sheriff_01", "GV_Ambulance_White_01",
                           "GV_Motorcycle_Red_01", "GV_Tractor_Green_01", "GV_Pickup_Blue_01"]},
    "ships": {"script": SHIPS_PY, "globals": {"SHIP_LIST": ["Scout", "Lander", "Dart"]}, "ids": ["SH_Scout_01", "SH_Lander_01", "SH_Dart_01"]},
    "ship_parts": {"script": SHIPS_PY, "globals": {"SHIP_LIST": ["parts"]},
                       "ids": ["SH_PowerCell_01", "SH_HullPanel_01", "SH_NavCrystal_01", "SH_EngineCoil_01", "SH_ThrusterNozzle_01", "SH_FuelCanister_01", "SH_ShieldEmitter_01",
                            "SH_CommsArray_01", "SH_BlackBox_01", "SH_WarpRingSegment_01", "SH_LandingLeg_01", "SH_ConsoleModule_01", "SH_Beacon_01", "SH_SpecimenJar_01",
                            "SH_ContainmentPod_01"]},
    "ship_tools": {"script": SHIPS_PY, "globals": {"SHIP_LIST": ["tools", "debris"]},
                       "ids": ["SH_RepairTool_01", "SH_Scanner_01", "SH_Translator_01", "SH_HullShard_A_01", "SH_HullShard_B_01", "SH_CableTangle_01", "SH_ScorchedGround_01"]},
    "ships_more": {"script": SHIPS_PY, "globals": {"SHIP_LIST": ["Cigar", "Triangle", "EscapePod", "ProbeDrone", "DropShip", "MIBCraft", "Mothership"]},
                       "ids": ["SH_Cigar_01", "SH_Triangle_01", "SH_EscapePod_01", "SH_ProbeDrone_01", "SH_DropShip_01", "SH_MIBCraft_01", "SH_Mothership_01"]},
    "ship_ufo": {"script": "ufo.py", "ids": ["SH_AbductionUfo_01"]},
    "ship_grey_saucer": {"script": "saucer.py", "ids": ["SH_GreySaucer_01"]},
    "planets": {"script": "planets.py", "ids": ["SP_Earth_Day_01", "SP_Earth_Night_01", "SP_Moon_01"]},
    "space_set": {"script": "space_set.py",
                  "ids": ["SP_Telescope_Hubble_01", "SP_Telescope_Webb_01", "SP_Probe_Voyager_01", "SP_Satellite_Sputnik_01", "SP_Station_01", "SP_Rover_01", _SATELLITE, "SP_Rock_01", "SP_Rock_02", "SP_Rock_03", "SP_RockCluster_01", "SP_Junk_Panel_01", "SP_Junk_Bolt_01", _TANK, _STAGE, "SP_Glove_01", _SPACEMAN, _CAR, "SP_CowBubble_01", "SP_Comet_01", _DUCK]},
    "ship_saucer": {"script": "vehicles.py", "globals": {"VEHICLE_LIST": ["ship"]}, "ids": ["GV_CrashedShip_01"]},
    "ship_hulls": {"script": "ship_hulls.py", "ids": ["GV_ShipEgg_01", "GV_ShipFreighter_01"]},
    "ship_props": {"script": "ship_props.py", "ids": ["GV_ShipLockers_01", "GV_ShipPod_01", "GV_ShipJars_01", "GV_ShipConduit_01", "GV_ShipHoloTable_01", "GV_ShipCouch_01",
                                                    "GV_ShipToolRack_01", "GV_ShipSampleRack_01", "GV_ShipHelm_01", "GV_ShipNavScreen_01", "GV_ShipRadarPost_01",
                                                    "GV_ShipCrates_01", "GV_ShipDrums_01", "GV_ShipBunk_01", "GV_ShipMess_01"]},
    "ship_terminals": {"script": "terminals.py", "globals": {"STATE_LAMPS": False}, "ids": ["GV_ShipConsole_01", "GV_ShipTerminalBank_01", "GV_ShipTerminalLaunch_01"]},
    "int_fridge": {"script": INTERACTIVE_PY, "globals": {"INTERACTIVE_LIST": ["Fridge"]},
                       "ids": ["GI_Fridge_01", "GI_Fridge_Modern_01", "GI_Fridge_Retro_01", "GI_Fridge_Damaged_01"]},
    "int_fridge_dispenser": {"script": INTERACTIVE_PY, "globals": {"INTERACTIVE_LIST": ["FridgeDispenser"], "STYLE_LIST": ["Classic"]}, "ids": ["GI_Fridge_Dispenser_01"]},
    "int_wardrobe": {"script": INTERACTIVE_PY, "globals": {"INTERACTIVE_LIST": ["Wardrobe"], "STYLE_LIST": ["Classic", "Damaged"]},
                         "ids": ["GI_Wardrobe_01", "GI_Wardrobe_Damaged_01"]},
    "int_dresser": {"script": INTERACTIVE_PY, "globals": {"INTERACTIVE_LIST": ["Dresser", "Microwave", "Chest", "Mailbox", "Locker"], "STYLE_LIST": ["Classic"]},
                        "ids": ["GI_Dresser_01", "GI_Microwave_01", "GI_Chest_01", "GI_Mailbox_01", "GI_Locker_01"]},
    "home_sofa": {"script": "home_styles.py", "globals": {"STYLE_PIECES": ["Sofa", "Armchair", "Bookcase", "Bed_Double"]},
                      "ids": ["GH_Sofa_Modern_01", "GH_Sofa_Retro_01", "GH_Sofa_Damaged_01", "GH_Armchair_Retro_01", "GH_Bookcase_Modern_01", "GH_Bed_Double_Modern_01"]},
    "home_misc": {"script": "home_styles.py", "globals": {"STYLE_PIECES": ["TV_Flat", "TableLamp", "Clock_Wall"]},
                      "ids": ["GD_TV_Flat_Modern_01", "GD_TableLamp_Retro_01", "GD_Clock_Wall_Retro_01"]},
    "decor": {"script": "decor.py", "globals": {"DECOR_LIST": ["PottedPlant", "NeonSign"]}, "ids": ["GD_PottedPlant_01", "GD_NeonSign_01"]},
    "food": {"script": CONTENTS_PY, "globals": {"CONTENT_LIST": ["Apple", "BreadLoaf", "Pie", "Hamburger"]},
                 "ids": ["FD_Apple_01", "FD_BreadLoaf_01", "FD_Pie_01", "FD_Hamburger_01"]},
    "food_produce2": {"script": CONTENTS_PY, "globals": {"CONTENT_LIST": ['Orange', 'Banana', 'Carrot', 'Tomato', 'Potato', 'Onion', 'Corn', 'Lettuce', 'Cabbage', 'Pumpkin', 'Watermelon'], "EXPORT": True}, "ids": ['FD_Orange_01', 'FD_Banana_01', 'FD_Carrot_01', 'FD_Tomato_01', 'FD_Potato_01', 'FD_Onion_01', 'FD_Corn_01', 'FD_Lettuce_01', 'FD_Cabbage_01', 'FD_Pumpkin_01', 'FD_Watermelon_01']},
    "food_bakery2": {"script": CONTENTS_PY, "globals": {"CONTENT_LIST": ['Baguette', 'Cake', 'Donut', 'CookieJar'], "EXPORT": True}, "ids": ['FD_Baguette_01', 'FD_Cake_01', 'FD_Donut_01', 'FD_CookieJar_01']},
    "food_dairy2": {"script": CONTENTS_PY, "globals": {"CONTENT_LIST": ['MilkCarton', 'MilkBottle', 'EggCarton', 'CheeseWedge', 'Butter', 'JuiceBox'], "EXPORT": True}, "ids": ['FD_MilkCarton_01', 'FD_MilkBottle_01', 'FD_EggCarton_01', 'FD_CheeseWedge_01', 'FD_Butter_01', 'FD_JuiceBox_01']},
    "food_prepared2": {"script": CONTENTS_PY, "globals": {"CONTENT_LIST": ['Steak', 'Sausages', 'Drumstick', 'TurkeyRoast', 'Fish', 'HotDog', 'PizzaBox', 'Sandwich', 'TVDinner'], "EXPORT": True}, "ids": ['FD_Steak_01', 'FD_Sausages_01', 'FD_Drumstick_01', 'FD_TurkeyRoast_01', 'FD_Fish_01', 'FD_HotDog_01', 'FD_PizzaBox_01', 'FD_Sandwich_01', 'FD_TVDinner_01']},
    "food_drinks": {"script": CONTENTS_PY, "globals": {"CONTENT_LIST": ['SodaCan_Red', 'BeerCan', 'BeerBottle', 'WaterBottle', 'WineBottle', 'WhiskeyBottle', 'CoffeeCan']}, "ids": ['FD_SodaCan_Red_01', 'FD_BeerCan_01', 'FD_BeerBottle_01', 'FD_WaterBottle_01', 'FD_WineBottle_01', 'FD_WhiskeyBottle_01', 'FD_CoffeeCan_01']},
    "food_canned": {"script": CONTENTS_PY, "globals": {"CONTENT_LIST": ['Can_Soup', 'Can_Beans', 'Jar_Pickles', 'Jar_Jam', 'Ketchup', 'Mustard', 'PeanutButter']}, "ids": ['FD_Can_Soup_01', 'FD_Can_Beans_01', 'FD_Jar_Pickles_01', 'FD_Jar_Jam_01', 'FD_Ketchup_01', 'FD_Mustard_01', 'FD_PeanutButter_01']},
    "food_boxed": {"script": CONTENTS_PY, "globals": {"CONTENT_LIST": ['CerealBox', 'PastaBox', 'CrackerBox', 'FlourSack', 'SugarBag', 'ChipsBag', 'CandyBar']}, "ids": ['FD_CerealBox_01', 'FD_PastaBox_01', 'FD_CrackerBox_01', 'FD_FlourSack_01', 'FD_SugarBag_01', 'FD_ChipsBag_01', 'FD_CandyBar_01']},
    "food_pet": {"script": CONTENTS_PY, "globals": {"CONTENT_LIST": ['DogBone', 'CatFoodTin', 'HayFlake', 'SeedBag']}, "ids": ['FD_DogBone_01', 'FD_CatFoodTin_01', 'FD_HayFlake_01', 'FD_SeedBag_01']},
    "food_new": {"script": CONTENTS_PY, "globals": {"CONTENT_LIST": ["Donut_Filled", "LongJohn", "Twist", "Cruller", "DonutHoles", "DonutBox", "Croissant", "ChocolateCroissant", "CerealBowl", "CerealPieces", "CerealBag", "Apple_Cut", "Orange_Cut", "Lemon_Cut", "WatermelonSlice", "BellPepper", "ChiliPepper", "Fries", "BreadSlices", "Watermelon_Cut", "Fries_Tray", "Fries_Plate", "Fries_Clamshell"]}, "ids": ["FD_Donut_Filled_01", "FD_LongJohn_01", "FD_Twist_01", "FD_Cruller_01", "FD_DonutHoles_01", "FD_DonutBox_01", "FD_Croissant_01", "FD_ChocolateCroissant_01", "FD_CerealBowl_01", "FD_CerealPieces_01", "FD_CerealBag_01", "FD_Apple_Cut_01", "FD_Orange_Cut_01", "FD_Lemon_Cut_01", "FD_WatermelonSlice_01", "FD_BellPepper_01", "FD_ChiliPepper_01", "FD_Fries_01", "FD_BreadSlices_01", "FD_Watermelon_Cut_01", "FD_Fries_Tray_01", "FD_Fries_Plate_01", "FD_Fries_Clamshell_01"]},
    "food_clothes": {"script": CONTENTS_PY, "globals": {"CONTENT_LIST": ['Shirt_Hanger', 'Jacket_Hanger', 'Dress_Hanger', 'Pants_Folded', 'Towel_Folded', 'Shoes_Pair', 'Scarf']}, "ids": ['FD_Shirt_Hanger_01', 'FD_Jacket_Hanger_01', 'FD_Dress_Hanger_01', 'FD_Pants_Folded_01', 'FD_Towel_Folded_01', 'FD_Shoes_Pair_01', 'FD_Scarf_01']},
    "food_produce": {"script": CONTENTS_PY, "globals": {"CONTENT_LIST": ["Apple_Green", "Apple_Yellow", "BananaBunch", "Lemon", "Pear", "Grapes_Purple", "Grapes_Green", "Strawberry"]},
                         "ids": ["FD_BananaBunch_01", "FD_Lemon_01", "FD_Pear_01",
                              "FD_Grapes_Green_01", "FD_Strawberry_01"]},
    "farm": {"script": "props_farm.py", "globals": {"PROP_LIST": ["barrel", "wheelbarrow", "scarecrow", "hay_round", "doghouse"]},
                 "ids": ["GT_Barrel_01", "GT_Wheelbarrow_01", "FM_Scarecrow_01", "GT_HayBale_Round_01", "FM_DogHouse_01"]},
    "fresh_tools": {"script": "fresh_tools.py", "ids": ['GT_Hammer_01', 'GT_Wrench_01', 'GT_Screwdriver_01', 'GT_Pliers_01', 'GT_HandSaw_01', 'GT_CordlessDrill_01', 'GT_Rake_01', 'GT_Axe_01', 'GI_Toolbox_01']},
    "fresh_garden": {"script": "fresh_garden.py", "ids": ['GT_Hoe_01', 'GT_HoseCoil_01', 'GT_Pitchfork_01', 'GT_PruningShears_01', 'GT_Shovel_01', 'GT_SnowShovel_01', 'GT_Spade_01', 'GT_Sprinkler_01', 'GT_WateringCan_01']},
    "fresh_household": {"script": "fresh_household.py", "ids": ['GT_Mallet_01', 'GT_Sledgehammer_01', 'GT_BathroomScale_01', 'GT_BootScraper_01', 'GT_ClothesIron_01', 'GT_FirePoker_01', 'GT_Plunger_01', 'GT_ToiletBrush_01']},
    "fresh_workshop": {"script": "fresh_workshop.py", "ids": ['GT_BenchVise_01', 'GT_CarBattery_01', 'GT_CordReel_01', 'GT_HandTruck_01', 'GT_PaintCan_01', 'GT_RopeCoil_01', 'GT_Sawhorse_01', 'GT_WorkLight_01']},
    "fresh_sports": {"script": "fresh_sports.py", "ids": ['GS_HockeyPuck_01', 'GS_BaseballBase_01', 'GS_HomePlate_01', 'GS_BaseballBat_Metal_01', 'GS_BaseballGlove_01', 'GS_TrainingCone_01', 'GS_Dumbbell_01', 'GS_Frisbee_01', 'GS_GolfClub_01', 'GS_FootballHelmet_01', 'GS_HockeyStick_01', 'GS_Skateboard_01', 'GS_TennisRacket_01']},
    "fresh_nets": {"script": "fresh_nets.py", "ids": ['GS_SoccerGoal_01', 'GS_HockeyGoal_01', 'GS_TennisNet_01', 'GS_VolleyballNet_01', 'GS_BasketballHoop_01']},
    "fresh_balls": {"script": "fresh_balls.py", "ids": ['GS_Basketball_01', 'GS_Soccerball_01', 'GS_Baseball_01', 'GS_TennisBall_01', 'GS_Football_01', 'GS_Volleyball_01', 'GS_GolfBall_01', 'GS_BowlingBall_01']},
    "farm_props2": {"script": "props_farm.py", "globals": {"PROP_LIST": ['crate', 'milk_can', 'hay_square', 'jerrycan', 'feed_sack', 'stool', 'firewood', 'firewood_triangle', 'firewood_small', 'firewood_loose', 'chopping_block', 'fence', 'gate', 'mailbox', 'bare_bulb', 'pole_lamp', 'phone', 'utility_pole', 'utility_pole_corner', 'utility_pole_transformer', 'service_entry', 'floodlight_stand', 'generator', 'trough']}, "ids": ['GT_Crate_01', 'GT_MilkCan_01', 'GT_HayBale_Square_01', 'GT_Jerrycan_01', 'GT_FeedSack_01', 'GT_Stool_01', 'GT_FirewoodStack_01', 'GT_FirewoodStack_Triangle_01', 'GT_FirewoodStack_Small_01', 'GT_FirewoodPile_Loose_01', 'GT_ChoppingBlock_01', 'GI_FenceSection_01', 'GI_Gate_01', 'GT_MailboxPost_01', 'GL_BareBulb_01', 'GL_PoleLamp_01', 'GE_LandlinePhone_01', 'GL_UtilityPole_01', 'GL_UtilityPoleCorner_01', 'GL_UtilityPoleTransformer_01', 'GL_ServiceEntry_01', 'GL_FloodlightStand_01', 'FM_Generator_01', 'FM_WaterTrough_01']},
    "bld_farmhouse": {"script": BUILDINGS_PY, "globals": {"BUILDING_LIST": ["farmhouse"], "SKIN_LIST": ["White"], "CONDITIONS": ["New", "Damaged"]},
                      "ids": ["FM_Farmhouse_White_01", "FM_Farmhouse_White_Damaged_01"]},
    "bld_barn": {"script": BUILDINGS_PY, "globals": {"BUILDING_LIST": ["barn"], "SKIN_LIST": ["Red"], "CONDITIONS": ["New", "Damaged"]},
                      "ids": ["FM_Barn_Red_01", "FM_Barn_Red_Damaged_01"]},
    "bld_workshop": {"script": BUILDINGS_PY, "globals": {"BUILDING_LIST": ["workshop"], "SKIN_LIST": ["Metal"], "CONDITIONS": ["New", "Damaged"]},
                      "ids": ["FM_Workshop_Metal_01", "FM_Workshop_Metal_Damaged_01"]},
    "bld_shed": {"script": BUILDINGS_PY, "globals": {"BUILDING_LIST": ["shed"], "SKIN_LIST": ["Weathered"], "CONDITIONS": ["New", "Damaged"]},
                      "ids": ["FM_Shed_Weathered_01", "FM_Shed_Weathered_Damaged_01"]},
    "bld_coop": {"script": BUILDINGS_PY, "globals": {"BUILDING_LIST": ["coop"], "SKIN_LIST": ["Red"], "CONDITIONS": ["New"]},
                      "ids": ["FM_ChickenCoop_Red_01"]},
    "bld_outhouse": {"script": BUILDINGS_PY, "globals": {"BUILDING_LIST": ["outhouse"], "SKIN_LIST": ["Weathered"], "CONDITIONS": ["New"]},
                      "ids": ["FM_Outhouse_Weathered_01"]},
    "bld_well": {"script": BUILDINGS_PY, "globals": {"BUILDING_LIST": ["well"], "SKIN_LIST": ["Stone"], "CONDITIONS": ["New"]},
                      "ids": ["FM_Well_Stone_01"]},
    "bld_silo": {"script": BUILDINGS_PY, "globals": {"BUILDING_LIST": ["silo"], "SKIN_LIST": ["Metal"], "CONDITIONS": ["New"]},
                      "ids": ["FM_Silo_Metal_01"]},
    "bld_windmill": {"script": BUILDINGS_PY, "globals": {"BUILDING_LIST": ["windmill"], "SKIN_LIST": ["White"], "CONDITIONS": ["New"]},
                      "ids": ["FM_Windmill_White_01"]},
    "bld_trailer": {"script": BUILDINGS_PY, "globals": {"BUILDING_LIST": ["trailer"], "SKIN_LIST": ["Beige"], "CONDITIONS": ["New", "Damaged"]},
                      "ids": ["GB_Trailer_Beige_01", "GB_Trailer_Beige_Damaged_01"]},
    "bld_garage": {"script": BUILDINGS_PY, "globals": {"BUILDING_LIST": ["garage"], "SKIN_LIST": ["White"], "CONDITIONS": ["New", "Damaged"]},
                      "ids": ["GB_Garage_White_01", "GB_Garage_White_Damaged_01"]},
    "bld_town_house": {"script": BUILDINGS_PY, "globals": {"BUILDING_LIST": ["town_house"], "SKIN_LIST": ["Brick"], "CONDITIONS": ["New", "Damaged"]},
                      "ids": ["GB_TownHouse_Brick_01", "GB_TownHouse_Brick_Damaged_01"]},
    "bld_diner": {"script": BUILDINGS_PY, "globals": {"BUILDING_LIST": ["diner"], "SKIN_LIST": ["Cream"], "CONDITIONS": ["New", "Damaged"]},
                      "ids": ["GB_Diner_Cream_01", "GB_Diner_Cream_Damaged_01"]},
    "kit": {"script": "kit.py", "globals": {"KIT_LIST": ["Wall_Window"], "SKIN_LIST": ["Brick", "Clapboard", "Barn"]},
                "ids": ["GK_Wall_Window_Brick_01", "GK_Wall_Window_Barn_01"]},
    "kit_door": {"script": "kit.py", "globals": {"KIT_LIST": ["Door_Exterior"]}, "ids": ["GK_Door_Exterior_01"]},
    "big_school": {"script": "school_wing.py", "ids": ["GB_SchoolWing_01"]},
    "big_hospital": {"script": "hospital.py", "ids": ["GB_Hospital_01"]},
    "big_university": {"script": "university_hall.py", "ids": ["GB_UniversityHall_01"]},
    "big_tower": {"script": "glass_tower.py", "ids": ["GB_Skyscraper_01"]},
    "houses": {"script": "houses.py", "ids": ["GB_House_Cape_01", "GB_House_Ranch_01", "GB_House_Bungalow_01", "GB_House_Colonial_01",
                                             "GB_House_Foursquare_01", "GB_House_RowHouse_01"]},
    "mobile_homes": {"script": "mobile_homes.py", "ids": [MOBILE_SINGLE_1, MOBILE_SINGLE_2, MOBILE_SINGLE_3,
                                                          MOBILE_DOUBLE_1]},
    "veg": {"script": "vegetation.py", "globals": {"VEG_LIST": ["oak", "pine"]}, "ids": ["FM_TreeOak_01", "FM_TreePine_01"]},
    "insects": {"kind": "critters", "clips": ["Idle"],      # the clips come from art/scripts/insect_anim.py: Fly, Walk or Hop as well, by what the insect does
                    "critters": {"Ladybug": "GN_Ladybug_01", "Beetle": "GN_Beetle_01", "Firefly": "GN_Firefly_01", "Honeybee": "GN_Honeybee_01", "Butterfly_Blue": "GN_Butterfly_Blue_01",
                              "Moth": "GN_Moth_01", "Dragonfly": "GN_Dragonfly_01", "Ant": "GN_Ant_01", "Grasshopper": "GN_Grasshopper_01", "Caterpillar": "GN_Caterpillar_01",
                              "Spider": "GN_Spider_01",
                              "StinkBug": "GN_StinkBug_01", "Housefly": "GN_Housefly_01", "Mosquito": "GN_Mosquito_01", "Wasp": "GN_Wasp_01", "Cockroach": "GN_Cockroach_01", "Cricket": "GN_Cricket_01", "Mantis": "GN_Mantis_01", "Earwig": "GN_Earwig_01",
                              "Aphid": "GN_Aphid_01", "Weevil": "GN_Weevil_01", "StagBeetle": "GN_StagBeetle_01", "Scarab": "GN_Scarab_01", "Scorpion": "GN_Scorpion_01", "WolfSpider": "GN_WolfSpider_01", "OrbWeaver": "GN_OrbWeaver_01", "JumpingSpider": "GN_JumpingSpider_01"},
                    "ids": ['GN_Ladybug_01', 'GN_Beetle_01', 'GN_Firefly_01', 'GN_Honeybee_01', 'GN_Butterfly_Blue_01', 'GN_Moth_01', 'GN_Dragonfly_01', 'GN_Ant_01', 'GN_Grasshopper_01', 'GN_Caterpillar_01', 'GN_Spider_01', 'GN_StinkBug_01', 'GN_Housefly_01', 'GN_Mosquito_01', 'GN_Wasp_01', 'GN_Cockroach_01', 'GN_Cricket_01', 'GN_Mantis_01', 'GN_Earwig_01', 'GN_Aphid_01', 'GN_Weevil_01', 'GN_StagBeetle_01', 'GN_Scarab_01', 'GN_Scorpion_01', 'GN_WolfSpider_01', 'GN_OrbWeaver_01', 'GN_JumpingSpider_01']},
    "office_furniture": {"script": OFFICE_PY, "globals": {"OFFICE_LIST": ["desks", "seating", "FilingCabinet", "Whiteboard_Stand"]}, "ids": ['GO_Desk_Wood_01', 'GO_Desk_Steel_01', 'GO_Desk_L_01', 'GO_ConferenceTable_01', 'GO_Chair_Office_01', 'GO_FilingCabinet_01', 'GO_Whiteboard_Stand_01']},
    "office_cubicle": {"script": OFFICE_PY, "globals": {"OFFICE_LIST": ["cubicle"]}, "ids": ['GO_Cubicle_Panel_Low_01', 'GO_Cubicle_Panel_High_01', 'GO_Cubicle_Panel_Glass_01', 'GO_Cubicle_Worksurface_01', 'GO_Cubicle_OverheadBin_01', 'GO_Cubicle_Pod_01']},
    "office_equipment": {"script": OFFICE_PY, "globals": {"OFFICE_LIST": ["Copier", "Printer_Desktop", "WaterCooler", "Shredder", "Wastebasket", "desktop"]}, "ids": ['GO_Copier_01', 'GO_Printer_Desktop_01', 'GO_WaterCooler_01', 'GO_Shredder_01', 'GO_Wastebasket_01', 'GO_Workstation_01', 'GO_Phone_01']},
    "people": {"kind": "people", "clips": ["Idle", "Walk", "WalkFast", "Jog", "PlayerWalk", "Run", "Sprint", "Sit", "Look", "Crouch", "CrouchWalk", "CrouchCarry", "Carry", "CarryWalk", "CarryOne", "SitDown", "StandUp"],
                   # the people who lie down and sleep (gp_lie.py)
                   "sleep_clips": ["LieDown", "Sleep", "GetUp"],
                   "sleepers": ["farmer", "sheriff", "farmer_kid", "waitress", "farmer_spouse", "grandparent", "worker", "deputy", "fbi_agent", "fbi_agent_f", "mib",
                                "nordic", "nordic_pilot", "nordic_envoy", "nordic_elder", "nordic_guard", "nordic_captain", "nordic_healer"],
                   "people": {"farmer": "GP_Farmer_01", "sheriff": "GP_Sheriff_01", "farmer_kid": "GP_FarmerKid_01", "waitress": "GP_Waitress_01", "grey": "GP_Grey_01",
                           "farmer_spouse": "GP_FarmerSpouse_01", "grandparent": "GP_Grandparent_01", "worker": "GP_Worker_01", "deputy": "GP_Deputy_01",
                           "fbi_agent": "GP_FbiAgent_01", "fbi_agent_f": "GP_FbiAgentF_01", "mib": "GP_Mib_01",
                           "nordic": "GP_Nordic_01", "shadow": "GP_Shadow_01", "reptilian": "GP_Reptilian_01",
                           "reptilian_heavy": "GP_Reptilian_02", "reptilian_slim": "GP_Reptilian_03", "reptilian_frilled": "GP_Reptilian_04",
                           "reptilian_elder": "GP_Reptilian_05", "reptilian_scout": "GP_Reptilian_06", "reptilian_smooth": "GP_Reptilian_07",
                           "nordic_pilot": "GP_Nordic_02", "nordic_envoy": "GP_Nordic_03", "nordic_elder": "GP_Nordic_04", "nordic_scout": "GP_Nordic_05",
                           "nordic_guard": "GP_Nordic_06", "nordic_robed": "GP_Nordic_07", "nordic_captain": "GP_Nordic_08", "nordic_healer": "GP_Nordic_09"}},
    "animals": {"kind": "animals", "clips": ["Idle", "Walk"], "dog_clips": ["Trot", "Run"],
                    "animals": {"cow": "GN_Cow_faceted_01", "horse": "GN_Horse_faceted_01", "dog_collie": "GN_DogCollie_faceted_01",
                             "dog_collie_merle": "GN_DogCollieMerle_faceted_01", "dog_collie_brindle": "GN_DogCollieBrindle_faceted_01",
                             "dog_husky": "GN_DogHusky_faceted_01", "cat_tabby": "GN_CatTabby_faceted_01",
                             "cat_tuxedo": "GN_CatTuxedo_faceted_01", "cat_calico": "GN_CatCalico_faceted_01", "cat_siamese": "GN_CatSiamese_faceted_01",
                             "cat_kitten": "GN_CatKitten_faceted_01",
                             "cat_orange": "GN_CatOrange_faceted_01", "cat_black": "GN_CatBlack_faceted_01", "cat_grey": "GN_CatGrey_faceted_01",
                             "dog_retriever": "GN_DogRetriever_faceted_01", "dog_shepherd": "GN_DogShepherd_faceted_01", "dog_beagle": "GN_DogBeagle_faceted_01",
                             "dog_bulldog": "GN_DogBulldog_faceted_01", "dog_dachshund": "GN_DogDachshund_faceted_01", "dog_stray": "GN_DogStray_faceted_01",
                             "sheep": "GN_Sheep_faceted_01", "pig": "GN_Pig_faceted_01", "goat": "GN_Goat_faceted_01"}},
    "wildlife": {"kind": "animals", "clips": ["Idle", "Walk"],
                     "animals": {"raccoon": "GN_Raccoon_faceted_01", "opossum": "GN_Opossum_faceted_01", "skunk": "GN_Skunk_faceted_01", "fox": "GN_Fox_faceted_01",
                              "deer_doe": "GN_DeerDoe_faceted_01", "deer_buck": "GN_DeerBuck_faceted_01", "deer_fawn": "GN_DeerFawn_faceted_01", "bear": "GN_Bear_faceted_01"}},
    "small_pets": {"kind": "animals", "clips": ["Idle", "Walk"], "animals": {"hamster": "GN_Hamster_01"}},
    "birds": {"kind": "animals", "birds": True, "clips": [], "bird_clips": {"chicken_hen": ["Idle", "Walk", "Peck"], "turkey_tom": ["Display"], "pigeon": ["Idle", "Walk", "Peck"]},
                  "animals": {"chicken_hen": "GN_ChickenHen_faceted_01", "turkey_tom": "GN_TurkeyTom_faceted_01", "turkey_hen": "GN_TurkeyHen_faceted_01",
                              "pigeon": "GN_Pigeon_01"}},
    "nature_rocks": {"script": "nature_rocks.py", "ids": [
        "NT_Boulder_01", "NT_Boulder_02", "NT_Boulder_03", "NT_RockCluster_01", "NT_RockCluster_02", "NT_FlatStone_01",
        "NT_FlatStone_02", "NT_Pebbles_01", "NT_Pebbles_02", "NT_Stalagmite_01", "NT_Stalagmite_02", "NT_Stalactite_01",
        "NT_Stalactite_02", "NT_IceBlock_01", "NT_IceBlock_02", "NT_Icicles_01", "NT_Icicles_02"]},
    "nature_wood": {"script": "nature_wood.py", "ids": [
        "NT_Log_01", "NT_Log_02", "NT_HollowLog_01", "NT_HollowLog_02", "NT_Stump_01", "NT_Stump_02", "NT_Branch_01",
        "NT_Branch_02", "NT_LogPile_01", "NT_LogPile_02", "NT_Driftwood_01", "NT_Driftwood_02"]},
    "nature_fungi": {"script": "nature_fungi.py", "ids": [
        "NT_FlyAgaric_01", "NT_FlyAgaric_02", "NT_Morel_01", "NT_Morel_02", "NT_BracketFungus_01", "NT_BracketFungus_02",
        "NT_Puffball_01", "NT_Puffball_02", "NT_MushroomCluster_01", "NT_MushroomCluster_02"]},
    "nature_plants": {"script": "nature_plants.py", "ids": [
        "NT_Fern_01", "NT_Fern_02", "NT_Reeds_01", "NT_Reeds_02", "NT_Cattail_01", "NT_Cattail_02", "NT_LilyPad_01",
        "NT_LilyPad_02"]},
    "nature_desert": {"script": "nature_desert.py", "ids": [
        "NT_Cactus_Saguaro_01", "NT_Cactus_Saguaro_02", "NT_Cactus_PricklyPear_01", "NT_Cactus_PricklyPear_02",
        "NT_Tumbleweed_01", "NT_Tumbleweed_02"]},
}

# nature: grass (docs/assets/briefs/nature-ground.md). Each kind has three tufts, three patches and three dense patches; then six strips
GRASS_KINDS = ("Lawn", "Medium", "Meadow", "Dry", "Wind", "Tussock", "Seed", "Wheat", "Marsh")
GRASS_TUFTS = ("narrow tuft", "wide tuft", "young tuft")
GRASS_PATCHES = ("0.5 m", "1 m", "2 m")
GRASS_STRIPS = (("Lawn", "1 m"), ("Lawn", "2 m"), ("Medium", "1 m"), ("Meadow", "2 m"), ("Dry", "2 m"), ("Meadow", "2 m, ridge"))
GRASS_IDS = ([f"NT_Grass{kind}_{n:02d}" for kind in GRASS_KINDS for n in (1, 2, 3)]
             + [f"NT_Grass{kind}_Patch_{n:02d}" for kind in GRASS_KINDS for n in (1, 2, 3)]
             + [f"NT_GrassStrip_{n:02d}" for n in range(1, len(GRASS_STRIPS) + 1)]
             + [f"NT_Grass{kind}_Dense_{n:02d}" for kind in GRASS_KINDS for n in (1, 2, 3)])
BUILD["nature_grass"] = {"script": "nature_grass.py", "ids": GRASS_IDS}

# nature: weeds (nature-ground.md, group 6): how many models of each kind, and their names in order
WEEDS = {
    "Dandelion": ("Dandelion in flower", "Dandelion clocks", "Dandelion with bud, flower and clock", "Dandelion rosette"),
    "Thistle": ("Thistle, branched", "Thistle, single head", "Thistle, first-year rosette"),
    "Dock": ("Curled dock in seed", "Dock leaves"),
    "Plantain": ("Broadleaf plantain", "Narrowleaf plantain"),
    "Nettle": ("Stinging nettle", "Nettle clump"),
    "Burdock": ("Burdock with burs", "Burdock, first year"),
    "Ragweed": ("Ragweed", "Ragweed, young"),
    "Chickweed": ("Chickweed mat, small", "Chickweed mat, wide"),
    "Bindweed": ("Bindweed up a post", "Bindweed, creeping"),
    "Crabgrass": ("Crabgrass", "Crabgrass, spreading"),
    "CrackWeeds": ("Crack weeds, grass", "Crack weeds, mixed", "Crack weeds, inside corner"),
}
BUILD["nature_weeds"] = {"script": "nature_weeds.py",
                         "ids": [f"NT_{kind}_{n:02d}" for kind, names in WEEDS.items() for n in range(1, len(names) + 1)]}

# nature: wildflowers (group 7): each kind has two single plants and a clump; then four mixed patches
FLOWER_KINDS = ("Daisy", "Poppy", "Clover", "Cornflower", "Buttercup", "Lupin", "Goldenrod", "Yarrow")
FLOWER_PATCHES = ("0.5 m, summer mix", "1 m, summer mix", "2 m, summer mix", "1 m, gold")
FLOWER_IDS = ([f"NT_{kind}_{n:02d}" for kind in FLOWER_KINDS for n in (1, 2, 3)]
              + [f"NT_FlowerPatch_{n:02d}" for n in range(1, len(FLOWER_PATCHES) + 1)])
BUILD["nature_flowers"] = {"script": "nature_flowers.py", "ids": FLOWER_IDS}

# nature: ground clutter (group 8): each kind's names in order, then the tags a search may use besides the kind's own
CLUTTER = {
    "LeafLitter": (("Leaf litter, small", "Leaf litter, wide", "Leaf heap"), "leaves fallen autumn brown forest floor"),
    "Twigs": (("Twigs, small", "Twigs, wide"), "sticks dead wood forest floor"),
    "Gravel": (("Gravel, small patch", "Gravel, wide patch"), "stones grey path road yard"),
    "PineNeedles": (("Pine needles with cones, small", "Pine needles with cones, wide"), "needles cone brown forest floor"),
    "SmallFern": (("Small fern, open", "Small fern, sparse", "Small fern, full"), "fronds green shade forest plant"),
    "Moss": (("Moss cushion", "Moss cushion, wide", "Moss strip"), "green shade damp forest rock"),
    "Ivy": (("Ivy mat", "Ivy on a wall", "Ivy up a post", "Ivy in a corner"), "climbing vine leaves green garden fence plant"),
    "Bramble": (("Bramble, small", "Bramble bush", "Bramble, long strip"), "blackberry thorn berry hedge plant"),
    "LowShrub": (("Heather cushion", "Juniper, spreading", "Leafy shrub, rounded", "Bare twig shrub"), "shrub bush garden heath plant"),
    "DirtPatch": (("Bare earth, small", "Bare earth, medium", "Bare earth, large"), "dirt soil brown mud"),
    "WornPath": (("Worn path, straight", "Worn path, bend", "Worn path, end"), "path trail track dirt trodden modular"),
}
BUILD["nature_clutter"] = {"script": "nature_clutter.py",
                           "ids": [f"NT_{kind}_{n:02d}" for kind, (names, _) in CLUTTER.items() for n in range(1, len(names) + 1)]}


# ===== How the browser describes each model =====================================================================
# id -> name, type (ONE primary category path), tags (space separated: the setting, colour, condition, and whatever helps a search),
# group (models in one group are variants of each other: the same model in another skin, style or colour).
ASSETS = {}

def _coat_paints(base, parts, presets):
    """A PAINTS entry of a coat: each preset is (the colours of the parts in their order, None to leave one as built[, the `also` swatches])."""
    out = {}
    for name, (colours, *also) in presets.items():
        out[name] = {"set": {part: colour for part, colour in zip(parts, colours) if colour}}
        if also:
            out[name]["also"] = also[0]
    return {"base": base, "parts": parts, "presets": out}


# Colour variants that are not models of their own, per base model: `parts` are its paintable parts (a part = a palette swatch the model uses only for
# that part), `presets` the named paints. A preset's `set` gives a swatch name or a #RRGGBB per part; `was` is the id of the GLB that used to be built for
# it (tools/paints.py check compares the two while that GLB is around, and the viewer keeps old links to it working). Only the base is built and shipped:
# the viewer recolours a copy of the palette image, and a person can paint any part any colour. See tools/paints.py.
AS_BUILT, DOOR_PART = "As built", "Front door"
FLOOR_PART, FLOORS_PART = "Floor and foundation", "Floors and foundation"
PAINTS = {
    "FD_Apple_01": {"base": "Red", "parts": {"Skin": "cloth_red", "Blush": "berry_red", "Leaf": "plant_green", "Stalk": "bark"}, "presets": {"Green": {"was": "FD_Apple_Green_01", "set": {"Skin": "#8FBF3A"}}, "Yellow": {"was": "FD_Apple_Yellow_01", "set": {"Skin": "#E8D25A"}}}},
    "FD_Apple_Cut_01": {"base": "Red", "parts": {"Skin": "cloth_red", "Flesh": "cream", "Core": "dough", "Pips and stalk": "bark"}, "presets": {"Green": {"set": {"Skin": "#8FBF3A"}}, "Yellow": {"set": {"Skin": "#E8D25A"}}}},
    "FD_Orange_Cut_01": {"base": "Original", "parts": {"Skin": "food_orange", "Flesh": "basket_orange", "Pith": "paper"}, "presets": {"Blood": {"set": {"Flesh": "#9A2F3A"}}}},
    "FD_WatermelonSlice_01": {"base": "Original", "parts": {"Flesh": "berry_red", "Rind": "grass", "Outer skin": "leaf_dark", "Pith": "lettuce_heart", "Seeds": "black"}, "presets": {"Yellow": {"set": {"Flesh": "#E0B83A"}}}},
    "FD_Strawberry_01": {"base": "Red", "parts": {"Fruit": "berry_red", "Leaves": "plant_green", "Seeds": "golden"}, "presets": {"Unripe": {"set": {"Fruit": "#C9D27A"}}}},
    "FD_Lemon_01": {"base": "Yellow", "parts": {"Skin": "lemon", "Pores": "golden"}, "presets": {"Unripe": {"set": {"Skin": "#B8C94A"}}}},
    "FD_Croissant_01": {"base": "Golden", "parts": {"Crust": "crust", "Pale layers": "dough"}, "presets": {"Dark bake": {"set": {"Crust": "#8A5A2E"}}}},
    "FD_Jar_Pickles_01": {"base": "Dill", "parts": {"Pickles": "corn_green", "Lid": "metal_galv", "Label": "label_white"}, "presets": {"Red peppers": {"set": {"Pickles": "#B8443B"}}}},
    "FD_Ketchup_01": {"base": "Red", "parts": {"Bottle": "cloth_red", LABEL_AND_CAP: "label_white", "Tomato picture": "berry_red"}, "presets": {"Hot": {"set": {"Bottle": "#8A2A1A"}}}},
    "FD_EggCarton_01": {"base": "Mixed", "parts": {"Carton": "stucco", "Dark eggs": "egg_brown", "Light eggs": "egg_white", "Label": "label_red"}, "presets": {"Blue": {"set": {"Carton": "#8AA6B8"}}}},
    "FD_CookieJar_01": {"base": "Terracotta", "parts": {"Cookies": "crust", "Lid": "terracotta", "Chocolate chips": "dark_brown"}, "presets": {"Green": {"set": {"Lid": "#3F7A3A"}}}},
    "FD_Lemon_Cut_01": {"base": "Original", "parts": {"Skin": "lemon", "Flesh": "banana_yellow", "Pith": "paper"}, "presets": {"Lime": {"set": {"Skin": "#7FA63A", "Flesh": "#A9C45A"}}}},
    "FD_Pear_01": {"base": "Original", "parts": {"Skin": "pear_green", "Blush": "golden", "Leaf": "plant_green", "Stalk": "bark", "Speckles": "dead_wood"}, "presets": {"Yellow": {"set": {"Skin": "#E0C44A"}}}},
    "GN_Hamster_01": _coat_paints("Golden", {"Coat": "tan", "Belt": "tan_b", "Belly and muzzle": ("paint_white", "white_b"), "Cheek stripe": "dark_brown", "Ear backs": "teddy"}, {
        "Cream": (("#E8CB96", "#E8CB96", None, "#C79F6A", "#D2AE78"),), "Gray": (("#8F9196", "#8F9196", None, "#4A4C52", "#6E7076"),),
        "Black banded": (("#2C2A2C", "#E6E2D6", None, "#1B1B1E", "#2C2A2C"),), "Cinnamon": (("#C8733A", "#C8733A", None, "#8A4A2A", "#A85C2E"),)}),
    "FD_Grapes_01": {"base": "Green", "parts": {"Fruit": "grape_green", "Stem": "bark", "Leaf": "plant_green"}, "presets": {"Purple": {"was": "FD_Grapes_Purple_01", "set": {"Fruit": "#5A2E6B"}}, "Red": {"set": {"Fruit": "#A8384C"}}, "Black": {"set": {"Fruit": "#33284A"}}}},
    "FD_BellPepper_01": {"base": "Red", "parts": {"Skin": "cloth_red", "Stalk": "plant_green"}, "presets": {"Green": {"set": {"Skin": "#3F7A3A"}}, "Yellow": {"set": {"Skin": "#E0B83A"}}, "Orange": {"set": {"Skin": "#D9741F"}}}},
    "FD_ChiliPepper_01": {"base": "Red", "parts": {"Skin": "cloth_red", "Stalk": "plant_green"}, "presets": {"Green": {"set": {"Skin": "#3F7A3A"}}, "Yellow": {"set": {"Skin": "#E0B83A"}}}},
    "FD_BreadLoaf_01": {"base": "Original", "parts": {"Crust": "crust", "Slashes": "dough", "Browning": "rust_dark", "Flour": "label_white"}, "presets": {"Brown bread": {"set": {"Crust": "#6B3A28", "Slashes": "#B0844F"}}}},
    "FD_Pie_01": {"base": "Original", "parts": {"Crust": "crust", "Filling": "berry_red", "Lattice": "dough", "Tin": "metal_galv"}, "presets": {"Apple": {"set": {"Filling": "#D9A420"}}}},
    "FD_ChocolateCroissant_01": {"base": "Original", "parts": {"Pastry": "crust", "Pale layers": "dough", "Chocolate": "dark_brown"}, "presets": {"White chocolate": {"set": {"Chocolate": "#EBDDB5"}}}},
    "FD_Donut_01": {"base": "Pink", "parts": {"Icing": "fabric_pink", "Dough": "crust", "Center band": "dough", SPRINKLES_PART: "label_white"}, "presets": {"Chocolate": {"set": {"Icing": "#4A3322"}}, "Vanilla": {"set": {"Icing": "#F4E8C6", SPRINKLES_PART: "#B8443B"}}, "Maple": {"set": {"Icing": "#A8641E", SPRINKLES_PART: "#EBDDB5"}}}},
    "FD_Donut_Filled_01": {"base": "Raspberry", "parts": {"Dough": "crust", "Sugar": "label_white", "Filling": "berry_red", "Pale band": "dough"}, "presets": {"Lemon": {"set": {"Filling": "#E8D25A"}}, "Custard": {"set": {"Filling": "#F4E8C6"}}}},
    "FD_LongJohn_01": {"base": "Chocolate", "parts": {"Icing": "dark_brown", "Dough": "crust", "Pale band": "dough"}, "presets": {"Maple": {"set": {"Icing": "#A8641E"}}, "Pink": {"set": {"Icing": "#EFB3AC"}}}},
    "FD_Twist_01": {"base": "Sugar", "parts": {"Light rope": "dough", "Dark rope": "crust", "Sugar": "label_white"}, "presets": {"Cinnamon": {"set": {"Sugar": "#8A4A24"}}}},
    "FD_Cruller_01": {"base": "Glazed", "parts": {"Dough": "dough", "Ridges": "crust"}, "presets": {"Chocolate": {"set": {"Ridges": "#4A3322", "Dough": "#6B4A30"}}}},
    "FD_DonutHoles_01": {"base": "Mixed", "parts": {"Strawberry glaze": "fabric_pink", "Chocolate": "dark_brown", "Sugar": "label_white", "Plain": "crust", "Pale glaze": "dough"}, "presets": {"All chocolate": {"set": {"Strawberry glaze": "#4A3322", "Plain": "#6B4A30"}}}},
    "FD_DonutBox_01": {"base": "Pink", "parts": {"Box": "fabric_pink", "Donuts": "crust", "Strawberry icing": "cloth_red", "Vanilla icing": "label_white", "Lemon icing": "paint_yellow"}, "presets": {"White": {"set": {"Box": "#F0EBDD"}}}},
    "FD_CheeseWedge_01": {"base": "Original", "parts": {"Cheese": "cheese_cut", "Rind": "cheese_rind", "Holes": "cheese_hole"}, "presets": {"Cheddar": {"set": {"Cheese": "#E8912C", "Rind": "#C46A1C", "Holes": "#A85A14"}}, "Blue": {"set": {"Cheese": "#E9E4C8", "Rind": "#CFC7A0", "Holes": "#4F6F8A"}}}},
    "FD_MilkCarton_01": {"base": "Blue", "parts": {"Carton": "label_white", "Label": "label_blue"}, "presets": {"Red": {"set": {"Label": "#B8443B"}}, "Green": {"set": {"Label": "#3F7A3A"}}}},
    "FD_MilkBottle_01": {"base": "Whole", "parts": {"Milk": "label_white", "Cap": "metal_galv", "Mark": "label_blue"}, "presets": {"Chocolate": {"set": {"Milk": "#8A5A3A"}}}},
    "FD_JuiceBox_01": {"base": "Orange", "parts": {"Carton": "food_orange", "Label": "label_white", ORANGE_SLICE_PART: "paint_yellow", "Straw": "paper"}, "presets": {"Apple": {"set": {"Carton": "#7FA63A", ORANGE_SLICE_PART: "#B8443B"}}, "Grape": {"set": {"Carton": "#5A2E6B", ORANGE_SLICE_PART: "#A8384C"}}}},
    "FD_SodaCan_Red_01": {"base": "Red", "parts": {"Label": "label_red", "Can": "metal_galv", "Stripe": "label_white", LID_WELL: "metal_dark"}, "presets": {"Blue": {"was": "FD_SodaCan_Blue_01", "set": {"Label": "#2F6F9F"}}, "Green": {"was": "FD_SodaCan_Green_01", "set": {"Label": "#3F7A3A"}}, "Orange": {"set": {"Label": "#D9741F"}}, "Purple": {"set": {"Label": "#5A2E6B"}}}},
    "FD_BeerCan_01": {"base": "Gold", "parts": {"Label": "paint_yellow", "Can": "metal_galv", "Stripe and badge": "label_white", LID_WELL: "metal_dark", "Barley": "golden"}, "presets": {"Red": {"set": {"Label": "#B8443B"}}}},
    "FD_BeerBottle_01": {"base": "Brown", "parts": {"Beer": "golden", "Labels": "label_white", "Cap": "metal_galv"}, "presets": {"Pale": {"set": {"Beer": "#E8D25A"}}}},
    "FD_WaterBottle_01": {"base": "Blue", "parts": {"Water": "water_blue", LABEL_AND_CAP: "label_blue"}, "presets": {"Green": {"set": {LABEL_AND_CAP: "#3F7A3A"}}}},
    "FD_WineBottle_01": {"base": "Red", "parts": {"Wine": "berry_red", "Label": "paper", "Capsule": "cloth_red"}, "presets": {"White": {"set": {"Wine": "#E0CF7A", "Capsule": "#C9A227"}}, "Rose": {"set": {"Wine": "#D98A8A", "Capsule": "#EFB3AC"}}}},
    "FD_WhiskeyBottle_01": {"base": "Amber", "parts": {"Whiskey": "food_orange", "Label": "label_white", "Stopper": "black"}, "presets": {"Dark": {"set": {"Whiskey": "#8A4A1A"}}}},
    "FD_CoffeeCan_01": {"base": "Red", "parts": {"Can": "cloth_red", "Label": "label_white", "Lid": "black", "Cup picture": "dark_brown"}, "presets": {"Blue": {"set": {"Can": "#2F6F9F"}}}},
    "FD_Can_Soup_01": {"base": "Tomato", "parts": {"Label": "label_red", "Can": "metal_galv", "Label band": "label_white", LID_WELL: "metal_dark", "Seal": "golden"}, "presets": {"Mushroom": {"set": {"Label": "#8A6A48"}}, "Vegetable": {"set": {"Label": "#3F7A3A"}}, "Chicken": {"set": {"Label": "#D9A420"}}}},
    "FD_Can_Beans_01": {"base": "Baked", "parts": {"Label": "tan", "Can": "metal_galv", "Picture panel": "label_white", LID_WELL: "metal_dark", "Beans picture": "fabric_brown"}, "presets": {"Green beans": {"set": {"Label": "#3F7A3A", "Beans picture": "#7FA63A"}}}},
    "FD_Jar_Jam_01": {"base": "Strawberry", "parts": {"Jam": "berry_red", CLOTH_COVER: "cloth_red", "Label": "paper", "String": "tan"}, "presets": {"Apricot": {"set": {"Jam": "#D98B2A", CLOTH_COVER: "#E0B83A"}}, "Blueberry": {"set": {"Jam": "#3B3566", CLOTH_COVER: "#2F6F9F"}}, "Lime": {"set": {"Jam": "#7FA63A", CLOTH_COVER: "#3F7A3A"}}}},
    "FD_Mustard_01": {"base": "Yellow", "parts": {"Bottle": "paint_yellow", "Nozzle and badge": "cloth_red", "Badge center": "label_white"}, "presets": {"Honey": {"set": {"Bottle": "#D9A420"}}}},
    "FD_PeanutButter_01": {"base": "Smooth", "parts": {PEANUT_BUTTER_NAME: "rust", "Label": "label_white", "Lid": "cloth_red", "Peanut picture": "fabric_brown"}, "presets": {"Chocolate": {"set": {PEANUT_BUTTER_NAME: "#5A3A28"}}}},
    "FD_CerealBox_01": {"base": "Honey", "parts": {"Box": "food_orange", FRONT_PANEL: "paint_yellow", "Bowl": "cloth_red", CEREAL_PICTURE: "crust", TITLE_BAND: "label_blue"}, "presets": {"Berry": {"set": {"Box": "#9A2F55", FRONT_PANEL: "#EFB3AC", TITLE_BAND: "#5A2E6B", "Bowl": "#2F6F9F", CEREAL_PICTURE: "#B8443B"}}, "Chocolate": {"set": {"Box": "#4A3322", FRONT_PANEL: "#C49A5E", TITLE_BAND: "#B8443B", "Bowl": "#E0B83A", CEREAL_PICTURE: "#6B3A28"}}, "Bran": {"set": {"Box": "#5E7F5A", FRONT_PANEL: "#E9DCC0", TITLE_BAND: "#3F7A3A", "Bowl": "#C0643A", CEREAL_PICTURE: "#9A5A3A"}}}},
    "FD_CerealBowl_01": {"base": "Honey", "parts": {"Bowl": "cloth_red", "Cereal": "crust", "Milk": "label_white", "Spoon": "metal_galv"}, "presets": {"Berry": {"set": {"Cereal": "#B8443B", "Bowl": "#2F6F9F"}}, "Chocolate": {"set": {"Cereal": "#6B3A28", "Bowl": "#E0B83A"}}, "Bran": {"set": {"Cereal": "#9A5A3A", "Bowl": "#C0643A"}}}},
    "FD_CerealPieces_01": {"base": "Honey", "parts": {"Cereal": "crust"}, "presets": {"Berry": {"set": {"Cereal": "#B8443B"}}, "Chocolate": {"set": {"Cereal": "#6B3A28"}}, "Bran": {"set": {"Cereal": "#9A5A3A"}}}},
    "FD_CerealBag_01": {"base": "Honey", "parts": {"Bag": "paper", "Cereal": "crust", "Label": "cloth_red"}, "presets": {"Berry": {"set": {"Cereal": "#B8443B", "Label": "#2F6F9F"}}, "Chocolate": {"set": {"Cereal": "#6B3A28", "Label": "#E0B83A"}}, "Bran": {"set": {"Cereal": "#9A5A3A", "Label": "#C0643A"}}}},
    "FD_PastaBox_01": {"base": "Blue", "parts": {"Box": "label_blue", "Pasta": "dough", "Window": "glass", "Lettering": "paper", "Stripe": "cloth_red"}, "presets": {"Red": {"set": {"Box": "#B8443B", "Stripe": "#2F6F9F"}}, "Green": {"set": {"Box": "#3F7A3A"}}}},
    "FD_CrackerBox_01": {"base": "Red", "parts": {"Box": "cloth_red", "Crackers": "dough", "Holes and band": "crust", "Lettering": "paper"}, "presets": {"Blue": {"set": {"Box": "#2F6F9F"}}}},
    "FD_FlourSack_01": {"base": "Plain", "parts": {"Sack": "label_white", "Label": "label_blue", "Wheat ear": "golden"}, "presets": {"Whole wheat": {"set": {"Sack": "#C9B089"}}}},
    "FD_SugarBag_01": {"base": "White", "parts": {"Bag": "paint_white", "Label": "label_blue", "Sugar cubes": "paper"}, "presets": {"Brown sugar": {"set": {"Bag": "#B0844F"}}}},
    "FD_ChipsBag_01": {"base": "Yellow", "parts": {"Bag": "paint_yellow", "Label": "cloth_red", "Large chip": "golden", "Small chip": "dough", "Lettering": "paper"}, "presets": {"Red": {"set": {"Bag": "#B8443B", "Label": "#2F6F9F"}}, "Green": {"set": {"Bag": "#3F7A3A"}}}},
    "FD_CandyBar_01": {"base": "Red", "parts": {"Chocolate": "fabric_brown", "Wrapper": "cloth_red", "Label": "paint_yellow", "Foil": "metal_galv"}, "presets": {"Blue": {"set": {"Wrapper": "#2F6F9F"}}, "Green": {"set": {"Wrapper": "#3F7A3A", "Label": "#E9DCC0"}}, "Purple": {"set": {"Wrapper": "#5A2E6B"}}}},
    "FD_Hamburger_01": {"base": "Original", "parts": {"Bun": "crust", "Patty": "fabric_brown", "Cheese": "paint_yellow", "Lettuce": "plant_green", "Tomato": "berry_red"}, "presets": {"Brioche": {"set": {"Bun": "#D9952F"}}}},
    "FD_PizzaBox_01": {"base": "Brown", "parts": {"Box": "fabric_brown", "Pepperoni": "roof_red", "Pizza crust": "crust", "Cheese": "cheese_cut", "Lid print": "barn_red"}, "presets": {"White": {"set": {"Box": "#F0EBDD"}}}},
    "FD_TVDinner_01": {"base": "Original", "parts": {"Tray": "label_blue", "Foil rim": "metal_galv", "Meat": "crust", "Carrot cubes": "food_orange", "Peas": "plant_green"}, "presets": {"Red": {"set": {"Tray": "#B8443B"}}}},
    "FD_Fries_01": {"base": "Red", "parts": {"Fries": "corn_cob", "Carton": "cloth_red", "Band": "paper"}, "presets": {"Yellow": {"set": {"Carton": "#E0B83A"}}}},
    "FD_CatFoodTin_01": {"base": "Fish", "parts": {"Label": "fabric_pink", "Tin": "metal_galv", LID_WELL: "metal_dark", "Fish picture": "label_white"}, "presets": {"Chicken": {"set": {"Label": "#E0B83A"}}}},
    "FD_DogBone_01": {"base": "Bone", "parts": {"Bone": "label_white", "Spots": "tan"}, "presets": {"Chew": {"set": {"Bone": "#B0844F"}}}},
    "FD_HayFlake_01": {"base": "Hay", "parts": {"Hay": "hay", "Twine": "wood_dark", "Loose straws": "straw"}, "presets": {"Alfalfa": {"set": {"Hay": "#7F8A4A"}}}},
    "FD_SeedBag_01": {"base": "Sunflower", "parts": {"Bag": "tan", "Label": "plant_green", "Sunflower": "paint_yellow", "Seed center": "dark_brown"}, "presets": {"Blue": {"set": {"Label": "#2F6F9F"}}}},
    "FD_Fries_Tray_01": {"base": "Kraft", "parts": {"Fries": "corn_cob", "Tray": "tan", "Stripe": "label_red"}, "presets": {"White": {"set": {"Tray": "#F0EBDD"}}}},
    "FD_Fries_Plate_01": {"base": "White", "parts": {"Fries": "corn_cob", "Plate": "porcelain"}, "presets": {"Blue": {"set": {"Plate": "#7FB3C8"}}}},
    "FD_Fries_Clamshell_01": {"base": "Gray rim", "parts": {"Fries": "corn_cob", "Box rim": "office_grey"}, "presets": {"Black rim": {"set": {"Box rim": "#33333A"}}}},
    "FD_Watermelon_Cut_01": {"base": "Original", "parts": {"Rind": "corn_leaf", "Stripes": "plant_green", "Flesh": "berry_red", "Pith": "lettuce_heart", "Seeds": "black"}, "presets": {"Yellow": {"set": {"Flesh": "#E0B83A"}}}},
    "FD_BreadSlices_01": {"base": "Original", "parts": {"Crumb": "dough", "Crust": "crust"}, "presets": {"Brown bread": {"set": {"Crust": "#6B3A28", "Crumb": "#B0844F"}}}},
    # A walk-through building has more parts than a box building: the inside is seen too (tests/test_paints.py allows it where there are storeys).
    "GB_Hospital_01": {"base": "White", "parts": {OUTER_WALLS: "paint_white", WALL_JOINTS: "hair_grey", OUTER_TRIM: "beard_grey",
                                                  EXIT_DOORS: "book_blue", ROOM_DOORS: "wood_light", "Roof": "shingle", INSIDE_WALLS: "linen",
                                                  WALL_BANDS: "tile_blue", "Corridor floors": "siding_grey", "Ward floors": "laminate"},
                       "presets": {"Sandstone": {"set": {OUTER_WALLS: "#D9C8A4", WALL_JOINTS: "#B7A078"}},
                                   "Slate": {"set": {OUTER_WALLS: "#8D99A6", WALL_JOINTS: "#6C7885"}},
                                   "Terracotta": {"set": {OUTER_WALLS: "#C47A58", WALL_JOINTS: "#A45C3E"}},
                                   "Sage": {"set": {OUTER_WALLS: "#AFC0A4", WALL_JOINTS: "#8CA083"}},
                                   "Sky blue": {"set": {OUTER_WALLS: "#BCD3E3", WALL_JOINTS: "#93B0C6"}}}},
    "GB_Skyscraper_01": {"base": "Blue steel", "parts": {WINDOW_GLASS: "clear_tint", FLOOR_BANDS: "curtain_dark", WINDOW_FRAMES: "metal_dark",
                                                         "Solid walls": "stucco", COLUMNS_AND_TRIM: "paint_white", INSIDE_WALLS: "linen",
                                                         "Open office floors": "fabric_grey", ROOM_DOORS: "wood_light", EXIT_DOORS: "book_blue",
                                                         "Stair guards": "hair_grey"},
                         "presets": {"Green glass": {"set": {WINDOW_GLASS: "#86BFA6", FLOOR_BANDS: "#2F5A4E", WINDOW_FRAMES: "#9DA6A8"}},
                                     "Bronze": {"set": {WINDOW_GLASS: "#B89468", FLOOR_BANDS: "#5A4534", WINDOW_FRAMES: "#6B4F3A"}},
                                     "Silver": {"set": {WINDOW_GLASS: "#D3E0E8", FLOOR_BANDS: "#7C8A94", WINDOW_FRAMES: "#D9DEE2"}},
                                     "Black glass": {"set": {WINDOW_GLASS: "#6B7C88", FLOOR_BANDS: "#1F2830", WINDOW_FRAMES: "#22262B"}},
                                     "Gold": {"set": {WINDOW_GLASS: "#D8BC72", FLOOR_BANDS: "#8A6A2C", WINDOW_FRAMES: "#C9B27A"}}}},
    "GB_UniversityHall_01": {"base": "Pale stone", "parts": {OUTER_WALLS: "stucco", WALL_JOINTS: "wood_grey", COLUMNS_AND_TRIM: "paint_white",
                                                             "Base and steps": "fur_grey", "Roof": "shingle", EXIT_DOORS: "book_blue", ROOM_DOORS: "wood_light",
                                                             INSIDE_WALLS: "linen", WALL_BANDS: "tile_green", "Theater tiers": "fabric_brown"},
                             "presets": {RED_BRICK: {"set": {OUTER_WALLS: "#A8553F", WALL_JOINTS: "#D9CDB5"}},
                                         "Gray granite": {"set": {OUTER_WALLS: "#A7ABAE", WALL_JOINTS: "#7D8286"}},
                                         "Warm sandstone": {"set": {OUTER_WALLS: "#D9B77E", WALL_JOINTS: "#B08C55"}},
                                         "White marble": {"set": {OUTER_WALLS: "#E9E8E2", WALL_JOINTS: "#BDBCB4", COLUMNS_AND_TRIM: "#F4F3EE"}},
                                         "Dark brownstone": {"set": {OUTER_WALLS: "#8A5A44", WALL_JOINTS: "#5E3A2C"}}}},
    "GB_SchoolWing_01": {"base": RED_BRICK, "parts": {OUTER_WALLS: "brick", OUTER_TRIM: "stucco", EXIT_DOORS: "book_blue", ROOM_DOORS: "wood_light",
                                                       "Roof": "shingle", INSIDE_WALLS: "linen", WALL_BANDS: "tile_green", "Room floors": "tan",
                                                       "Hall floors": "siding_grey"},
                         "presets": {"Buff brick": {"set": {OUTER_WALLS: "#C9A66B"}}, "Brown brick": {"set": {OUTER_WALLS: "#7A5038"}},
                                     "Painted white": {"set": {OUTER_WALLS: "#E9E6DC", OUTER_TRIM: "#A9A398"}},
                                     "Blue-gray": {"set": {OUTER_WALLS: "#7D8E9E"}}}},
    # The buildings' own paints: the walls come first (the floor is the biggest surface, so the automatic pick would offer it first).
    "FM_Farmhouse_01": {"base": AS_BUILT, "parts": {"Walls": "paint_white", DOOR_PART: "barn_red", "Roof": "metal_dark", FLOORS_PART: "concrete", "Trim": "porcelain"}, "presets": {"Yellow": {"set": {"Walls": "siding_yellow"}}, "Blue": {"set": {"Walls": "siding_blue"}}, "Green": {"set": {"Walls": "siding_green"}}}},
    "FM_Farmhouse_Damaged_01": {"base": AS_BUILT, "parts": {"Walls": "stucco", DOOR_PART: "fabric_red", "Roof": "metal_dark", FLOORS_PART: "concrete", "Trim": "linen"}, "presets": {"Yellow": {"set": {"Walls": "siding_yellow"}}, "Blue": {"set": {"Walls": "siding_blue"}}, "Green": {"set": {"Walls": "siding_green"}}}},
    "GB_TownHouse_01": {"base": AS_BUILT, "parts": {"Walls": "brick", DOOR_PART: "navy", "Roof": "shingle", FLOORS_PART: "concrete", "Trim": "paint_white"}, "presets": {"Stone": {"set": {"Walls": "rock"}}, "Green": {"set": {"Walls": "siding_green"}}}},
    "GB_TownHouse_Damaged_01": {"base": AS_BUILT, "parts": {"Walls": "brick", DOOR_PART: "navy", "Roof": "shingle", FLOORS_PART: "concrete", "Trim": "stucco"}, "presets": {"Stone": {"set": {"Walls": "rock"}}, "Green": {"set": {"Walls": "siding_green"}}}},
    "FM_Workshop_01": {"base": AS_BUILT, "parts": {"Walls": "metal_galv", DOOR_PART: "truck_blue", "Roof": "shingle", FLOOR_PART: "concrete", "Hinges and wire": "metal_dark"}, "presets": {"Red": {"set": {"Walls": "barn_red"}}, "Green": {"set": {"Walls": "siding_green"}}}},
    "FM_Workshop_Damaged_01": {"base": AS_BUILT, "parts": {"Walls": "metal_galv", DOOR_PART: "truck_blue", "Roof": "shingle", FLOOR_PART: "concrete", "Rust patches": "rust"}, "presets": {"Red": {"set": {"Walls": "barn_red"}}, "Green": {"set": {"Walls": "siding_green"}}}},
    "GB_Diner_01": {"base": AS_BUILT, "parts": {"Walls": "stucco", DOOR_PART: "office_grey", "Roof band": "roof_red", FLOOR_PART: "concrete", "Stripe and seats": "cloth_red"}, "presets": {"White": {"set": {"Walls": "paint_white"}}, "Blue": {"set": {"Walls": "siding_blue"}}}},
    "GB_Diner_Damaged_01": {"base": AS_BUILT, "parts": {"Walls": "stucco", DOOR_PART: "office_grey", "Roof band": "roof_red", FLOOR_PART: "concrete", "Stripe and seats": "cloth_red"}, "presets": {"White": {"set": {"Walls": "paint_white"}}, "Blue": {"set": {"Walls": "siding_blue"}}}},
    "GB_Trailer_01": {"base": AS_BUILT, "parts": {"Walls": "wallpaper", DOOR_PART: "porcelain", "Roof": "siding_grey", "Floor": "concrete", "Trim": "paint_white"}, "presets": {"White": {"set": {"Walls": "enamel_white"}}, "Blue": {"set": {"Walls": "siding_blue"}}, "Green": {"set": {"Walls": "siding_green"}}}},
    "GB_Trailer_Damaged_01": {"base": AS_BUILT, "parts": {"Walls": "wallpaper", DOOR_PART: "linen", "Roof": "siding_grey", "Floor and piers": "concrete", "Trim": "stucco"}, "presets": {"White": {"set": {"Walls": "enamel_white"}}, "Blue": {"set": {"Walls": "siding_blue"}}, "Green": {"set": {"Walls": "siding_green"}}}},
    "FM_Barn_01": {"base": AS_BUILT, "parts": {"Walls": "barn_red", "Doors and stalls": "wood_dark", "Roof": "metal_galv", "Floor": "concrete", "Trim": "paint_white"}, "presets": {"White": {"set": {"Walls": "enamel_white"}}, "Green": {"set": {"Walls": "roof_green"}}}},
    "FM_Barn_Damaged_01": {"base": AS_BUILT, "parts": {"Walls": "fabric_red", "Doors and stalls": "fabric_brown", "Roof": "metal_galv", "Floor": "concrete", "Trim": "stucco"}, "presets": {"White": {"set": {"Walls": "enamel_white"}}, "Green": {"set": {"Walls": "roof_green"}}}},
    "FM_Shed_01": {"base": AS_BUILT, "parts": {"Walls": "wood_grey", "Door": "wood_dark", "Roof": "rust", "Floor": "concrete", "Battens": "dead_wood"}, "presets": {"Red": {"set": {"Walls": "barn_red"}}, "Brown": {"set": {"Walls": "log"}}}},
    "FM_Shed_Damaged_01": {"base": AS_BUILT, "parts": {"Walls": "wood_grey", "Door": "fabric_brown", "Roof": "rust", "Floor": "concrete", "Battens": "dead_wood"}, "presets": {"Red": {"set": {"Walls": "barn_red"}}, "Brown": {"set": {"Walls": "log"}}}},
    "GV_Sedan_01": {"base": "Blue", "parts": {"Body": "truck_blue"}, "presets": {
        "Red": {"was": "GV_Sedan_Red_01", "set": {"Body": "cloth_red"}}, "White": {"set": {"Body": "paint_white"}}, "Tan": {"set": {"Body": "tan"}},
        "Gray": {"set": {"Body": "fabric_grey"}}, "Green": {"set": {"Body": "tractor_green"}}, "Black": {"set": {"Body": "black"}}}},
    "GV_Tractor_01": {"base": "Green", "parts": {"Body": "tractor_green"}, "presets": {
        "Red": {"was": "GV_Tractor_Red_01", "set": {"Body": "cloth_red"}}, "Orange": {"set": {"Body": "orange_cat"}},
        "Blue": {"set": {"Body": "truck_blue"}}, "Yellow": {"set": {"Body": "paint_yellow"}}}},
    "GV_Motorcycle_01": {"base": "Red", "parts": {"Body": "cloth_red"}, "presets": {
        "Blue": {"set": {"Body": "truck_blue"}}, "Black": {"set": {"Body": "black"}}, "Green": {"set": {"Body": "tractor_green"}}}},
    "GN_Butterfly_01": {"base": "Blue", "parts": {"Wings": "wing_blue"}, "presets": {"Monarch": {"was": "GN_Butterfly_Monarch_01", "set": {"Wings": "#E8922A"}}}},
    "GK_Wall_Window_Barn_01": {"base": "Barn red", "parts": {"Siding": "barn_red"}, "presets": {"Clapboard": {"was": "GK_Wall_Window_Clapboard_01", "set": {"Siding": "#E6E2D6"}}}},
    # the tabby also offers plain coats (stripes and white blocks in the coat's colour; Stripes first: a paint's chip is its first part, so a tabby and its plain coat show different
    # chips). The solid cats (orange, black, grey) are also models of their own, with their own tails and shapes, as are the tuxedo, calico, siamese and kitten
    "GN_CatTabby_faceted_01": {"base": "Orange tabby", "parts": {"Stripes": "rust", "Coat": "orange_cat", CAT_PALE: "paint_white"}, "presets": {
        "Gray tabby": {"set": {"Coat": "grey_cat", "Stripes": "grey_suit"}}, "Orange": {"set": {"Stripes": "orange_cat", CAT_PALE: "orange_cat"}},
        "Black": {"set": {"Coat": "black", "Stripes": "black", CAT_PALE: "black"}, "also": BLACK_CAT_MOUTH},
        "Gray": {"set": {"Coat": "grey_cat", "Stripes": "grey_cat", CAT_PALE: "grey_cat"}}}},
    "GS_BaseballBat_Metal_01": {"base": "Metal", "parts": {"Barrel": "truck_blue", "Grip": "rubber"}, "presets": {
        "Wood": {"was": "GS_BaseballBat_Wood_01", "set": {"Barrel": "#C9A06A", "Grip": "#1B1B1E"}}}},
    # the wild animals: the coat is one swatch, so a preset or a colour of one's own takes all of it
    "GN_DeerDoe_faceted_01": {"base": "Tan", "parts": {"Coat": "tan", DEER_PALE: "cream", DEER_MARKS: "brown_coat", "Hooves": "dark_brown"}, "presets": {DEER_SUMMER: {"set": {"Coat": "#B0602E"}}, DEER_WINTER: {"set": {"Coat": "#8A7A66"}}}},
    "GN_DeerBuck_faceted_01": {"base": "Tan", "parts": {"Coat": "tan", "Antlers": "horn_cream", DEER_PALE: "cream", DEER_MARKS: "brown_coat", "Hooves": "dark_brown"}, "presets": {DEER_SUMMER: {"set": {"Coat": "#B0602E"}}, DEER_WINTER: {"set": {"Coat": "#8A7A66"}}}},
    "GN_DeerFawn_faceted_01": {"base": "Tan", "parts": {"Coat": "tan", "Spots and tail": "paint_white", DEER_PALE: "cream", DEER_MARKS: "brown_coat", "Hooves": "dark_brown"}, "presets": {DEER_SUMMER: {"set": {"Coat": "#B0602E"}}, DEER_WINTER: {"set": {"Coat": "#8A7A66"}}}},
    "GN_Bear_faceted_01": {"base": "Black", "parts": {"Coat": "black", "Muzzle": "tan", "Ear linings": "dark_brown"}, "presets": {"Cinnamon": {"set": {"Coat": "#8A4B2A"}}, "Blonde": {"set": {"Coat": "#C9A36A"}}}},
    "GN_Raccoon_faceted_01": {"base": "Gray", "parts": {"Coat": "fur_grey", "Markings": "black", "Face": "paint_white"}, "presets": {"Pale": {"set": {"Coat": "#C4BEB0"}}, "Dark": {"set": {"Coat": "#55534F"}}}},
    "GN_Opossum_faceted_01": {"base": "Gray", "parts": {"Coat": "grey_cat", "Face": "paint_white", "Legs": "alien_dark", "Bare skin": "pink"}, "presets": {"Pale": {"set": {"Coat": "#C9C6BE"}}, "Dark": {"set": {"Coat": "#4A4A4E"}}}},
    "GN_Skunk_faceted_01": {"base": "Black", "parts": {"Coat": "black", "Stripes and tail": "paint_white"}, "presets": {"Brown": {"set": {"Coat": "#5A3A28"}}, "Pale": {"set": {"Coat": "#9A8A72"}}}},
    # coats of the pets and the farm animals: real ones, palette swatches only (the game's export bakes them)
    "GN_DogCollie_faceted_01": _coat_paints("Tricolor",
        {"Coat": ("black", "black_b", "black_c"), "Legs": "tan_b", "Ruff and markings": "white_b", "Underside and feet": "paint_white", "Face points": ("tan", "tan_c", "tan_d")},
        {
            BLACK_AND_TAN: (("hair_black", "tan", "hair_black", "tan", "tan"),),
            BROWN_AND_WHITE: (("brown_coat", "paint_white", "paint_white", "paint_white", "paint_white"), {"tan_c": "brown_coat", "tan_d": "brown_coat", "rubber_b": "pink"}),
            "Golden": (("golden", "golden", "golden", "cream", "cream"), {"black_c": "tan", "tan_d": "golden", "rubber_b": "tan"}),
            "Sable": (("leather_brown", "paint_white", "paint_white", "paint_white", "golden"), {"black_c": "dark_brown", "rubber_b": "dark_brown"}),
            "Dark sable": (("dark_brown", "tan", "cream", "cream", "tan"),),
            "White with sable head": (("paint_white", "paint_white", "paint_white", "paint_white", "paint_white"), {"black_b": "leather_brown", "black_c": "leather_brown", "tan_d": "golden"}),
        }),
    "GN_DogCollieMerle_faceted_01": _coat_paints("Blue merle",
        {"Coat": "grey_cat", "Patches and ears": "black", "Trim": "paint_white", "Points": "tan"},
        {
            "Red merle": (("tan", "leather_brown", None, "golden"), {"grey_suit": "rust_dark"}),
            "Slate merle": (("office_dark", "hair_black", None, None),),
            "Light blue merle": (("hair_grey", "grey_suit", None, None), {"grey_suit": "fur_grey"}),
        }),
    "GN_DogCollieBrindle_faceted_01": _coat_paints("Tan brindle",
        {"Coat": ("tan", "tan_b"), "Stripes and head markings": "dark_brown", "Trim": "paint_white", "Belly": "cream"},
        {
            "Dark brindle": (("dark_brown", "hair_black", None, "fabric_brown"), {"brown_coat": "dark_brown"}),
            "Red brindle": (("copper", "rust_dark", None, "tan"), {"brown_coat": "rust_dark"}),
            "Gray brindle": (("fur_grey", "grey_suit", None, "linen"), {"brown_coat": "grey_suit"}),
        }),
    "GN_DogHusky_faceted_01": _coat_paints(GRAY_AND_WHITE,
        {"Back and mask": "grey_suit", "Face and underside": "paint_white"},
        {
            BLACK_AND_WHITE: (("hair_black", None),),
            RED_AND_WHITE: (("copper", None),),
            "Sable and white": (("brown_coat", "cream"),),
            "Agouti": (("wood_grey", "linen"),),
            "White": (("paint_white", "enamel_white"),),
        }),
    "GN_DogRetriever_faceted_01": _coat_paints("Golden",
        {"Coat": "golden", "Belly and chest": "cream", "Ears": "tan"},
        {
            "Light cream": (("cream", "linen", "hair_blond"),),
            "Dark gold": (("crust", "golden", "leather_brown"),),
            "Red": (("copper", "crust", "rust_dark"),),
            "Black": (("hair_black", "hair_black", "black"),),
            "Chocolate": (("dark_brown", "dark_brown", "hair_black"),),
        }),
    "GN_DogShepherd_faceted_01": _coat_paints(BLACK_AND_TAN,
        {"Coat": "tan", "Saddle and muzzle": "black"},
        {
            "Black and red": (("copper", None),),
            "Sable": (("wood_grey", "dark_brown"),),
            "Black": (("hair_black", "hair_black"),),
            "White": (("linen", "cream"),),
        }),
    "GN_DogBeagle_faceted_01": _coat_paints("Tricolor",
        {"Saddle": "black", "Head": "tan", "Ears": "brown_coat", "Chest and legs": "paint_white"},
        {
            "Lemon and white": (("golden", "golden", "hair_blond", None),),
            RED_AND_WHITE: (("copper", "copper", "rust_dark", None),),
            "Chocolate tri": (("dark_brown", None, "fabric_brown", None),),
            "Blue tri": (("grey_suit", None, None, None),),
        }),
    "GN_DogBulldog_faceted_01": _coat_paints("Fawn and white",
        {"Patches": "tan", "Coat": "paint_white"},
        {
            RED_AND_WHITE: (("copper", None),),
            "Brindle and white": (("dark_brown", None),),
            "White": (("enamel_white", "enamel_white"),),
            "Fawn": (("tan", "tan"),),
            BLACK_AND_WHITE: (("hair_black", None),),
        }),
    "GN_DogDachshund_faceted_01": _coat_paints("Chocolate and tan",
        {"Coat": "dark_brown", "Points": "copper"},
        {
            BLACK_AND_TAN: (("hair_black", None),),
            "Red": (("copper", "leather_brown"),),
            "Cream": (("cream", "linen"),),
            "Blue and tan": (("grey_suit", "tan"),),
        }),
    "GN_DogStray_faceted_01": _coat_paints("Tan",
        {"Coat": "tan", "Belly and muzzle": "cream", "Patches": "dark_brown"},
        {
            "Black": (("hair_black", "dark_brown", "black"),),
            "Brown": (("brown_coat", None, None),),
            "Gray": (("fur_grey", "linen", "grey_suit"),),
            "Yellow": (("golden", None, "tan"),),
        }),
    "GN_CatTuxedo_faceted_01": _coat_paints(BLACK_AND_WHITE,
        {"Coat": "black", "Bib and paws": "paint_white"},
        {
            GRAY_AND_WHITE: (("grey_cat", None),),
            "Orange and white": (("orange_cat", None),),
            BROWN_AND_WHITE: (("brown_coat", None),),
            "Lilac and white": (("wood_grey", None),),
        }),
    "GN_CatCalico_faceted_01": _coat_paints("Calico",
        {"Light patches": "orange_cat", "Dark patches": "black", "Coat": "paint_white"},
        {
            "Dilute calico": (("tan", "grey_cat", None),),
            "Chocolate calico": (("golden", "dark_brown", None),),
            BLACK_AND_WHITE: (("black", "black", None),),
        }),
    "GN_CatSiamese_faceted_01": _coat_paints("Seal point",
        {"Points": "dark_brown", "Coat": "cream"},
        {
            "Chocolate point": (("brown_coat", "linen"),),
            "Blue point": (("grey_cat", "linen"),),
            "Lilac point": (("wood_grey", "enamel_white"),),
            "Flame point": (("orange_cat", "linen"),),
        }),
    "GN_CatOrange_faceted_01": _coat_paints("Orange",
        {"Coat": "orange_cat", "Muzzle and chest": "cream"},
        {
            "Red": (("copper", "tan"),),
            "Cinnamon": (("brown_coat", "tan"),),
            "Cream": (("cream", "paint_white"),),
            "Fawn": (("tan", "cream"),),
        }),
    "GN_CatBlack_faceted_01": _coat_paints("Black",
        {"Coat": "black"},
        {
            "Chocolate": (("dark_brown",),),
            "Cream": (("cream",),),
            "White": (("paint_white",),),
        }),
    "GN_CatGrey_faceted_01": _coat_paints("Blue gray",
        {"Coat": "grey_cat"},
        {
            "Charcoal": (("grey_suit",),),
            "Silver": (("hair_grey",),),
            "Taupe": (("wood_grey",),),
        }),
    "GN_CatKitten_faceted_01": _coat_paints("Cream tabby",
        {"Coat": "cream", "Stripes": "tan", "Belly and paws": "paint_white"},
        {
            "Orange tabby": (("orange_cat", "rust_dark", None),),
            "Gray tabby": (("grey_cat", "grey_suit", None),),
            "Brown tabby": (("fabric_brown", "dark_brown", None),),
            "Black": (("hair_black", "black", "grey_suit"), BLACK_CAT_MOUTH),
        }),
    "GN_Horse_faceted_01": _coat_paints("Bay",
        {"Coat": "brown_coat", "Mane and tail": "black", "Lower legs": "black_b"},
        {
            "Chestnut": (("leather_brown", "rust_dark", "leather_brown"), {"wood_dark": "rust_dark"}),
            "Black": (("hair_black", "black", "black"), {"wood_dark": "rubber"}),
            "Gray": (("hair_grey", "fur_grey", "fur_grey"), {"wood_dark": "fur_grey"}),
            "Palomino": (("golden", "cream", "golden"), {"wood_dark": "tan"}),
            "Buckskin": (("tan", None, None), {"wood_dark": "teddy"}),
        }),
    "GN_Cow_faceted_01": _coat_paints(BLACK_AND_WHITE,
        {"Coat": "paint_white", "Markings": "black", "Muzzle and udder": "pink"},
        {
            "Black": (("hair_black", "black", "rubber"),),
            RED_AND_WHITE: ((None, "rust_dark", None),),
            "Red": (("leather_brown", "rust_dark", None),),
            "Brown": (("fabric_brown", "dark_brown", "linen"),),
            "Cream": (("cream", "linen", None),),
        }),
    "GN_Pig_faceted_01": _coat_paints("Pink",
        {"Coat": "pink", "Ears and snout": "fabric_pink"},
        {
            "Black": (("rubber", "grey_suit"),),
            "Red": (("copper", "rust_dark"),),
            "Sandy": (("tan", "fabric_brown"),),
            "White": (("linen", "pink"),),
        }),
    "GN_Goat_faceted_01": _coat_paints(BROWN_AND_WHITE,
        {"Coat": "brown_coat", "Markings": "paint_white"},
        {
            "White": (("enamel_white", "linen"),),
            BLACK_AND_WHITE: (("hair_black", None),),
            "Black": (("hair_black", "rubber"),),
            "Chocolate": (("dark_brown", "tan"),),
            "Golden": (("golden", "cream"),),
        }),
    "GN_Sheep_faceted_01": _coat_paints("White with black face",
        {"Wool": "paint_white", "Face and legs": "black"},
        {
            "White face": (("linen", "cream"),),
            "Black": (("rubber", "black"),),
            "Brown": (("fabric_brown", "dark_brown"),),
            "Gray": (("fur_grey", "black"),),
        }),
    "GN_ChickenHen_faceted_01": _coat_paints("Brown",
        {"Body": "brown_coat", "Tail": "black"},
        {
            "White": (("paint_white", "linen"),),
            "Black": (("hair_black", None),),
            "Buff": (("tan", "leather_brown"),),
            "Red": (("rust_dark", None),),
            "Lavender": (("hair_grey", "fur_grey"),),
        }),
    "GN_Fox_faceted_01": _coat_paints("Red",
        {"Coat": "orange_cat", "Underside and markings": "paint_white", "Stockings and ear tips": "black"},
        {
            "Silver": (("alien_dark", "concrete", None),),
            "Cross": (("brown_coat", "tan", None),),
            "Platinum": (("hair_grey", None, "grey_suit"),),
            "Marble": (("linen", None, None),),
        }),
}

import json  # noqa: E402
from pathlib import Path  # noqa: E402

# The people's presets: a skin tone, a hair colour or a set of clothes, each on top of the person's own paint. Their parts are the ones part_names.json lists.
SKIN_TONES = {"Pale skin": "skin_pale", "Fair skin": "skin", "Tan skin": "skin_tan", "Brown skin": "skin_dark", "Deep skin": "skin_deep"}
HAIR_COLOURS = {"Black hair": "hair_black", "Brown hair": "dark_brown", "Blond hair": "hair_blond", "Red hair": "rust", "Gray hair": "hair_grey"}
CLOTHES = {                                   # name -> (top, bottoms, shoes, the one more)
    "Earth clothes": ("#7A6A42", "#4A3322", "#2E2420", "#C9A25A"),
    "Blue clothes": ("#3F5F8C", "#2B3A55", "#1B1B1E", "#A9B5C4"),
    "Dark clothes": ("#2E2E32", "#1B1B1E", "#1B1B1E", "#5A5F66"),
    "Bright clothes": ("#B8443B", "#E9DCC0", "#4A3322", "#E0B83A"),
}
# the nails of a body that has them in a swatch of their own, by its skin: a lighter, pinker tone of it
NAIL_TONES = dict(zip(SKIN_TONES, ("#F6D2BE", "#E7BFA7", "#DBAD90", "#B88E76", "#9A7A6A")))
# and its stubble: the skin with black hair showing on it
STUBBLE_TONES = dict(zip(SKIN_TONES, ("#A18676", "#92735F", "#866147", "#63422D", "#452E22")))
BOTTOMS, FOOTWEAR = ("Pants", "Bodice"), ("Shoes", "Boots")
AS_DRAWN = "As drawn"                       # the first of a person's presets: their own paint


def _person_presets(parts, stubble=None):
    """{preset name: {"set": {part: colour}}} for a person with these {part name: swatch}. stubble: its swatch, on a body that can have some; only the
    skin presets change it, because a colour picked for the skin by hand would make it vanish."""
    skin, *nails = (parts["Skin"],) if isinstance(parts["Skin"], str) else parts["Skin"]
    out = {name: {"set": {"Skin": swatch}} for name, swatch in SKIN_TONES.items() if swatch != skin}
    for name, preset in out.items():
        also = {**dict.fromkeys(nails, NAIL_TONES[name]), **({stubble: STUBBLE_TONES[name]} if stubble else {})}
        if also:
            preset["also"] = also
    out.update({name: {"set": {"Hair": swatch}} for name, swatch in HAIR_COLOURS.items() if "Hair" in parts and parts["Hair"] != swatch})
    clothes = [part for part in parts if part not in ("Skin", "Hair")]
    for name, (top, bottoms, shoes, more) in CLOTHES.items():
        colours = {part: bottoms if part in BOTTOMS else shoes if part in FOOTWEAR else more for part in clothes}
        out[name] = {"set": {**colours, clothes[0]: top}}
    return out


def _people_paints():
    listed = json.loads((Path(__file__).resolve().parent.parent / "art" / "data" / "part_names.json").read_text(encoding="utf-8"))
    out = {}
    for pid, names in listed.items():
        if not pid.startswith("GP_") or "Skin" not in names.values() or "Hair" not in names.values():
            continue                                                    # the aliens keep the common colours
        parts = {names["$main"] if at == 0 else names[swatch]: swatch for at, swatch in enumerate(names["$parts"])}
        out[pid] = {"base": AS_DRAWN, "parts": parts, "presets": _person_presets(parts), "chip": "changed"}
    return out


# The walk-through houses (art/scripts/houses.py): the section names, the same on every house that has the part.
ROOF, BASE_WALLS = "Roof", "Base walls"
SHUTTERS, PORCH_POSTS, GARAGE_DOOR = "Shutters", "Porch posts", "Garage door"
DOOR_AND_SHUTTERS = "Front door and shutters"
ROOM_FLOORS, WET_FLOORS = "Room floors", "Kitchen and bath floors"
HOUSE_FLOOR = "egg_brown"
TRIM_AND_FRAMES = "Trim and window frames"
HOUSE_SECTIONS = 10                              # the most a walk-through building offers (tools/paints.py)


def _house(base, own, inside, presets):
    """A house's paints: `own` [(section, swatch)] of its outside, then what every house has. presets: {name: (walls, trim, roof, door, {more})}."""
    parts = dict(own)
    door_part = next(section for section in parts if section.startswith(DOOR_PART))
    parts.update({WINDOW_FRAMES: "label_white", INSIDE_WALLS: inside, ROOM_DOORS: "wood_light", ROOM_FLOORS: HOUSE_FLOOR, WET_FLOORS: "office_grey"})
    trim_part = OUTER_TRIM
    if len(parts) > HOUSE_SECTIONS:                  # one box for the trim and the window frames
        trim_part = TRIM_AND_FRAMES
        joined = (parts[OUTER_TRIM], parts.pop(WINDOW_FRAMES))
        parts = {trim_part if name == OUTER_TRIM else name: joined if name == OUTER_TRIM else swatch for name, swatch in parts.items()}
    out = {}
    for name, (walls, trim, roof, door, *more) in presets.items():
        colours = {OUTER_WALLS: walls, trim_part: trim, ROOF: roof, door_part: door}
        colours.update(*more)
        out[name] = {"set": {section: hexes for section, hexes in colours.items() if hexes}}
    return {"base": base, "parts": parts, "presets": out}


def _outside(walls, trim, roof, door, base="brick", door_part=DOOR_PART):
    return [(OUTER_WALLS, walls), (OUTER_TRIM, trim), (ROOF, roof), (door_part, door), (BASE_WALLS, base)]


PAINTS.update({
    "GB_House_Cape_01": _house("Blue", _outside("siding_blue", "paint_white", "shingle", "book_red") + [(SHUTTERS, "roof_green")], "wallpaper", {
        "Yellow": ("#E3CF8A", None, None, "#2F5A3A", {SHUTTERS: "#2B3A55"}),
        "White": ("#E9E7DF", "#BFC3C4", None, "#2F5F8F", {SHUTTERS: "#2E2E32"}),
        "Sage": ("#A8BDA0", None, "#5A4630", "#6B4A2E", {SHUTTERS: "#E6E2D6"}),
        "Barn red": ("#8E2F2A", None, "#3A3F4A", "#2B3A55", {SHUTTERS: "#2E2E32"}),
        "Weathered": ("#8B8578", None, None, "#D9A441", {SHUTTERS: "#2F5F8F", BASE_WALLS: "#7A5038"})}),
    "GB_House_Ranch_01": _house("Sage", _outside("siding_green", "paint_white", "fabric_brown", "book_blue", door_part=DOOR_AND_SHUTTERS) + [(GARAGE_DOOR, "enamel_cream")], "linen", {
        "Sand": ("#D6C29A", "#F1EDE2", "#5B4636", "#8E2F2A", {BASE_WALLS: "#8A5A44"}),
        "Slate": ("#8C9AA5", "#E9E7DF", "#3A3F4A", "#C9A23E", {BASE_WALLS: "#6E6F73", GARAGE_DOOR: "#E9E7DF"}),
        "Adobe": ("#C98E6B", "#EAE0CC", "#7A4A3A", "#2F5A3A", {BASE_WALLS: "#A8765A", GARAGE_DOOR: "#EAE0CC"}),
        "Charcoal": ("#56595E", "#DCD8CE", "#2E2E32", "#D9A441", {BASE_WALLS: "#8E5B4A", GARAGE_DOOR: "#8B8578"})}),
    "GB_House_Bungalow_01": _house("Green", _outside("fabric_green", "horn_cream", "brown_coat", "barn_red") + [(PORCH_POSTS, "cream")], "wallpaper", {
        "Ochre": ("#B9863B", "#EFE3C2", "#4A3A2E", "#3F5A40", {PORCH_POSTS: "#EFE3C2"}),
        "Clay": ("#9C5A44", "#E8D9B8", "#3A3F4A", "#2B3A55", {PORCH_POSTS: "#E8D9B8"}),
        "Bluestone": ("#5F7488", "#E6E2D6", "#2E2E32", "#B0552F", {PORCH_POSTS: "#E6E2D6"}),
        "Walnut": ("#6B4F3A", "#D9C8A0", "#3F4A38", "#8E2F2A", {BASE_WALLS: "#8B8578", PORCH_POSTS: "#D9C8A0"})}),
    "GB_House_Colonial_01": _house("White", _outside("enamel_white", "paint_white", "metal_dark", "navy") + [(SHUTTERS, "pine")], "wallpaper", {
        "Colonial blue": ("#6F87A0", "#F1EFE8", "#3A3F4A", "#8E2F2A", {SHUTTERS: "#2E2E32"}),
        "Butter": ("#EBD58F", "#F4F1E6", "#5B4636", "#2F5A3A", {SHUTTERS: "#2B3A55"}),
        "Brick red": ("#9A4436", "#EAE4D4", "#2E2E32", "#1F2A44", {SHUTTERS: "#1F2A44", BASE_WALLS: "#6E6F73"}),
        "Gray": ("#A7A9A6", "#F6F5F0", "#4A4C52", "#B23A33", {SHUTTERS: "#2F4F3A"})}),
    "GB_House_Foursquare_01": _house("Yellow", _outside("siding_yellow", "paint_white", "roof_red", "fabric_brown", "rock")
                                     + [(PORCH_POSTS, "enamel_white")], "linen", {
        "Olive": ("#8E8F5A", "#EFEAD8", "#4A3A2E", "#7A3428", {PORCH_POSTS: "#EFEAD8"}),
        "Powder blue": ("#A9C1D1", "#F4F3EE", "#4A4C52", "#2B3A55", {PORCH_POSTS: "#F4F3EE"}),
        "Terracotta": ("#C0785A", "#F0E4CF", "#3F4A38", "#2F5A3A", {PORCH_POSTS: "#F0E4CF"}),
        "Dove": ("#B9B5AA", "#FFFFFF", "#2E2E32", "#C9A23E", {PORCH_POSTS: "#FFFFFF", BASE_WALLS: "#7A5038"})}),
    "GB_House_RowHouse_01": _house(RED_BRICK, _outside("brick", "stucco", "rubber", "book_green", "rock"), "wallpaper", {
        "Brownstone": ("#7A4E3C", "#C9A98A", "#2E2E32", "#2E2E32", {BASE_WALLS: "#5E3A2C"}),
        "Buff brick": ("#C9A66B", "#F1EDE2", "#4A4C52", "#8E2F2A"),
        "Painted white": ("#E9E6DC", "#A9A398", "#3A3F4A", "#2B3A55"),
        "Painted blue": ("#6E8698", "#EAE4D4", "#56595E", "#D9A441")}),
})

# The mobile homes (art/scripts/mobile_homes.py): the houses' section names where the part is the same; both floors and, to keep within the
# ten sections, the skirt and the steps share a box where a home has more parts than boxes.
LOWER_WALLS, STRIPE, RUST_STREAKS = "Lower walls", "Stripe", "Rust streaks"
SKIRT, DECK_AND_STEPS, SKIRT_AND_STEPS = "Skirt", "Deck and steps", "Skirt and steps"
FLOORS = "Floors"
SUN_FADED, SUN_BLEACHED = "Sun-faded", "Sun-bleached"


def _mobile(base, outside, inside, presets):
    """A mobile home's paints: `outside` [(section, swatch or swatches)], then the walls inside, the room doors and both floors. presets: {name:
    colours in the order of `outside`, None for one left as built}. Rust streaks a preset leaves out take the upper wall's colour: not seen."""
    parts = dict(outside)
    parts.update({INSIDE_WALLS: inside, ROOM_DOORS: "wood_light", FLOORS: (HOUSE_FLOOR, "office_grey")})
    out = {}
    for name, colours in presets.items():
        given = {section: colour for (section, _), colour in zip(outside, colours) if colour}
        if RUST_STREAKS in parts:
            given.setdefault(RUST_STREAKS, given[OUTER_WALLS])
        out[name] = {"set": given}
    return {"base": base, "parts": parts, "presets": out}


def _sided_home(walls, roof, door, shutters):
    """The outside sections of a home with shutters and wooden steps."""
    return [(OUTER_WALLS, walls), (TRIM_AND_FRAMES, ("paint_white", "label_white")), (ROOF, roof), (DOOR_PART, door), (SHUTTERS, shutters),
            (SKIRT, "fabric_grey"), (DECK_AND_STEPS, "wood_grey")]


PAINTS.update({
    MOBILE_SINGLE_1: _mobile("Cream", _sided_home("cream", "fabric_brown", "book_green", "roof_green"), "linen", {
        "Blue": ("#8FAEC4", "#F1EDE2", "#4A4C52", "#8E2F2A", "#2B3A55", "#6A727C"),
        "Sage": ("#A8BDA0", "#F1EDE2", "#5A4630", "#6B4A2E", "#2F4F3A"),
        "Clay": ("#C98E6B", "#EAE0CC", "#3F4A38", "#2B3A55", "#7A3428", "#8A7B6C"),
        "White": ("#E9E7DF", "#BFC3C4", "#3A3F4A", "#2F5F8F", "#2E2E32", "#7C8083"),
        SUN_FADED: ("#E6DFCB", "#DDDAD0", "#96847A", "#6F8F7C", "#7E8C80", "#A6A8AA", "#A8A298"),
        SUN_BLEACHED: ("#EBE8DF", "#E2E0DA", "#A8A29C", "#93A79A", "#9BA49D", "#B5B6B6", "#BAB6AE")}),
    MOBILE_SINGLE_2: _mobile("White and tan", [
        (OUTER_WALLS, "paint_white"), (LOWER_WALLS, "tan"), (STRIPE, "roof_red"), (TRIM_AND_FRAMES, ("grey_suit", "beard_grey")),
        (ROOF, "siding_grey"), (DOOR_PART, "rust"), (SKIRT_AND_STEPS, ("fabric_grey", "fur_grey"))], "wood_dark", {
        "Aqua": ("#E9E7DF", "#5FA5A0", "#2F5F6B", "#6E7378", "#B8BDC0", "#2F5F6B"),
        "Avocado": ("#E9DFC0", "#8E8F5A", "#5A4630", "#5A5040", "#A8A498", "#6B4A2E"),
        "Gold": ("#EFE8D2", "#C9A23E", "#6B4A2E", "#6A4E36", "#B5A88E", "#8E2F2A"),
        "Blue": ("#E6E8EA", "#5F7FA0", "#2B3A55", "#4A4C52", "#AEB4BA", "#2B3A55"),
        "Brown": ("#D9CDB4", "#7A5A44", "#D9741F", "#4A3A2E", "#8B8578", "#4A3A2E"),
        SUN_FADED: ("#E2E0D8", "#CBB595", "#A87A70", "#8A8E92", "#B6BABC", "#B08A74", "#A4A6A8"),
        SUN_BLEACHED: ("#E9E8E2", "#D6C9B4", "#BDA29C", "#A4A7AA", "#C6C8C9", "#C2A998", "#B8B9BA")}),
    MOBILE_SINGLE_3: _mobile("White and teal", [
        (OUTER_WALLS, "paper"), (LOWER_WALLS, "trailer_teal"), (TRIM_AND_FRAMES, ("fur_grey", "beard_grey")), (ROOF, "siding_grey"),
        (DOOR_PART, "paint_yellow"), (RUST_STREAKS, "egg_white"), (SKIRT_AND_STEPS, ("dead_wood", "wood_grey"))], "wood_dark", {
        "Rose": ("#EFE6DA", "#C27C7E", "#7A5C5E", "#B8A9A6", "#F1EDE2"),
        "Butter": ("#F2E8C4", "#7A9A5A", "#6E5F4C", "#BDB49C", "#8E2F2A"),
        "Sky": ("#E8EEF0", "#6F8FB0", "#7C8A96", "#AEB4BA", "#B23A33"),
        "Mint": ("#E4EFE4", "#7FAE8E", "#5E7466", "#B4C0B2", "#2F5A3A"),
        SUN_FADED: ("#E8E6DD", "#9FBBB8", "#A4A4A0", "#B6BABC", "#D6C088", None, "#94908A"),
        SUN_BLEACHED: ("#ECEBE6", "#BCC9C6", "#B6B6B2", "#C6C8C9", "#DDD0AC", None, "#A8A5A0"),
        "Worn, rusty": ("#D9D2C0", "#5F8480", "#77706A", "#8A8478", "#B8953E", "#8A4B2A", "#5F574E")}),
    MOBILE_DOUBLE_1: _mobile("Blue", _sided_home("siding_blue", "shingle", "barn_red", "navy"), "linen", {
        "Tan": ("#C9B58E", "#F1EDE2", "#5B4636", "#2F5A3A", "#5B4636", "#8B8578"),
        "Sage": ("#A8BDA0", "#F1EDE2", "#4A3A2E", "#6B4A2E", "#2F4F3A"),
        "White": ("#E9E7DF", "#BFC3C4", "#3A3F4A", "#2F5F8F", "#2E2E32", "#7C8083"),
        "Gray": ("#9DA1A3", "#E9E7DF", "#2E2E32", "#C9A23E", "#3A3F4A", "#6E6F73"),
        SUN_FADED: ("#B6C4CD", "#DDDAD0", "#8E9092", "#A87A70", "#7E889A", "#A6A8AA", "#A8A298"),
        SUN_BLEACHED: ("#CDD4D8", "#E2E0DA", "#A8A8A8", "#BDA29C", "#A0A7B2", "#B5B6B6", "#BAB6AE")}),
})
PAINTS.update(_people_paints())
# the Reptilian's hide after real reptiles (docs/assets/briefs/reptilian.md): back and sides take one box, each preset shading the sides apart (`also`);
# the teeth, the mouth line and the eye rims keep their colours
PAINTS["GP_Reptilian_01"] = _coat_paints("Forest", {"Back and sides": ("roof_green", "mould"), "Bands": "dark_brown", "Belly": "wallpaper",
                                                   "Belly lines": "tan_uniform", HORNS_AND_CLAWS: ("dead_wood", "horn_cream"), "Eyes": "paint_yellow"}, {
    "Desert sand": (("#A87F52", "#6E4A30", "#EBDDB9", "#C9AE7E", "#7E654A", "#C2641C"), {"mould": "#C6A270", "horn_cream": "#EFE6CC"}),
    "River gray-green": (("#47564F", "#27312C", "#C4C6A8", "#989C80", "#53564E", "#C8AE34"), {"mould": "#6C7D70", "horn_cream": "#C9C5AE"}),
    "Black with red bands": (("#1F1D20", "#B23A2C", "#8C6456", "#5E403A", "#2C2729", "#E69A24"), {"mould": "#36302F", "horn_cream": "#B9AC98"}),
    "Pale cave": (("#D5C3B8", "#B98F8A", "#F3E8DE", "#D8C0B4", "#C3B0A0", "#94302A"), {"mould": "#E5D5CA", "horn_cream": "#F4EDDF"}),
})

# The Nordic: its suit's colours and its hair's are boxes of their own, and the brows and lips follow the preset (`also`).
NORDIC_SUIT = ("Suit", "Side panels", "Trim", "Soles")
NORDIC_SUITS = {"Silver clothes": ("#AEB6BF", "#6A717A", "#DDE2E8", "#3C4046"), "Deep blue clothes": ("#2F4674", "#1B2847", "#8FAEC4", "#14171F"),
                "Sand and gold clothes": ("#DCC79C", "#B98F3E", "#EFE6CC", "#6A5138")}
NORDIC_HAIR = {"Platinum hair": ("#EFEBD8", "#C9BF9C"), "Golden hair": ("#D6A93F", "#A9822F"), "White hair": ("#F6F6F2", "#C4C4BC"),
               "Copper hair": ("#B4613A", "#8A4628")}                                                      # (hair, brows)
NORDIC_SKIN = {"Fair skin": ("skin", "#B57563"), "Tan skin": ("skin_tan", "#9C5E4A"), "Brown skin": ("skin_dark", "#6B3B2C"),
               "Deep skin": ("skin_deep", "#7A4238")}                                                      # (skin, lips)


def _nordic_paints(parts, clothes=NORDIC_SUITS, brow="hair_blond", lips="skin_tan", without=()):
    """One Nordic's paints: `parts` {part: swatch or swatches}, the clothing ones first, then "Hair" and "Skin". clothes: {preset: one colour for
    each clothing swatch, part by part}; brow and lips: the swatches that follow the hair and the skin (brow None: the brows are the hair's own swatch); without: hair
    presets that are the colour it already has."""
    zones = [part for part in parts if part not in ("Hair", "Skin")]
    presets = {name: _by_parts({zone: parts[zone] for zone in zones}, colours) for name, colours in clothes.items()}
    presets.update({name: {"set": {"Hair": hair}, **({"also": {brow: brows}} if brow else {})}
                    for name, (hair, brows) in NORDIC_HAIR.items() if name not in without})
    presets.update({name: {"set": {"Skin": skin}, "also": {lips: mouth}} for name, (skin, mouth) in NORDIC_SKIN.items() if skin != parts["Skin"]})
    return {"base": AS_DRAWN, "parts": parts, "presets": presets, "chip": "changed"}


def _by_parts(zones, colours):
    """One preset of clothes from a colour for every swatch of `zones`, in order: a part takes its first swatch's colour, and a further swatch of it keeps
    a shade of its own."""
    shades = iter(colours)
    chosen, also = {}, {}
    for part, swatches in zones.items():
        _, *others = (swatches,) if isinstance(swatches, str) else swatches
        chosen[part] = next(shades)
        also.update({swatch: next(shades) for swatch in others})
    if next(shades, None) is not None:
        raise ValueError(f"more colours than swatches in {zones}")
    return {"set": chosen, **({"also": also} if also else {})}


def _nordic_others():
    """GP_Nordic_02 to _09: each its own as drawn, with three more sets of clothes that change every clothing part."""
    def zones(names, *swatches):
        return dict(zip(names.split(", "), swatches, strict=True))

    def clothes(**sets):
        return {f"{name.replace('_', ' ')} clothes": colours for name, colours in sets.items()}

    PAINTS["GP_Nordic_02"] = _nordic_paints(
        {**zones("Suit, Trim and boots, Belt, Soles", "siding_blue", "screen", "alien_gold", "rubber"), "Hair": "cream", "Skin": "skin_tan"},
        clothes(Gray_and_orange=("#9AA1A8", "#C4622D", "#3C4046", "#25272B"), Olive=("#7F8B5E", "#3F4A2E", "#B98F3E", "#2A2A22"),
                White_and_red=("#DADDE0", "#8E2F2F", "#4A4F57", "#33363B")), brow="wood_dark", lips="terracotta")
    PAINTS["GP_Nordic_03"] = _nordic_paints(
        {**zones("Coat, Trim, Underlayer and boots, Lining and soles", "alien_violet", "grape_purple", "alien_dark", ("black", "rubber")), "Hair": "porcelain",
         "Skin": "skin_deep"},
        clothes(Midnight_blue=("#2F4674", "#8FAEC4", "#151C2E", "#1B2847", "#10141F"), Wine_red=("#7A2E3B", "#C9A45C", "#2A171B", "#4A1C25", "#1E1214"),
                Ivory=("#E6DFCC", "#B98F3E", "#6A5A45", "#9C8A66", "#3A3128")), brow="hair_grey", lips="skin_dark", without=("Platinum hair",))
    PAINTS["GP_Nordic_04"] = _nordic_paints(
        {**zones("Robe, Mantle and trim, Underlayer and accessories, Soles", "book_green", "alien_gold", "roof_green", "rubber"), "Hair": "egg_white", "Skin": "skin"},
        clothes(Blue_and_silver=("#33517E", "#C3CAD3", "#1D2F4A", "#22252B"), Rust_and_cream=("#9A4A2A", "#E8DCBB", "#5A2C1C", "#2A211C"),
                Gray_and_violet=("#7C7F88", "#8C6FB0", "#44464E", "#222327")), brow="hair_grey", lips="fabric_pink", without=("White hair",))
    PAINTS["GP_Nordic_05"] = _nordic_paints(
        {**zones("Tunic, Cloak, Suit and accessories, Trim and lining", "siding_grey", "trailer_teal", ("alien_dark", "rubber", "black"), "roof_green"),
         "Hair": "copper", "Skin": "skin_pale"},
        clothes(Forest=("#8C7A52", "#3F5E36", "#2B2A1F", "#3A2E1E", "#221A10", "#22361E"),
                Desert=("#D2B989", "#B5733F", "#5A4431", "#6B4A2E", "#3A2A1C", "#7A4A2A"),
                Night=("#4A4F5E", "#232A3D", "#14161D", "#1A1C24", "#0A0C12", "#0F1320")), brow="rust", lips="pink", without=("Copper hair",))
    PAINTS["GP_Nordic_06"] = _nordic_paints(
        {**zones("Armor, Suit and boots, Armor trim, Soles", "office_grey", "alien_dark", "metal_dark", "rubber"), "Hair": "hair_black", "Skin": "skin_dark"},
        clothes(Gold_armor=("#C7A24C", "#2A2622", "#6E5524", "#1E1B17"), White_armor=("#E4E7EA", "#3A414C", "#7A828C", "#2A2D33"),
                Blue_armor=("#3E5F93", "#141A2A", "#B9C4D0", "#0E1220")), brow=None, lips="skin_tan")
    PAINTS["GP_Nordic_07"] = _nordic_paints(
        {**zones("Robe, Trim and shoes, Lining and underlayer, Soles", ("paper", "cream"), ("gold", "alien_gold"), ("straw", "porcelain"), "rubber"),
         "Hair": "hair_blond", "Skin": "skin_tan"},
        clothes(Blue=("#5F7FB0", "#4C6A99", "#D5DCE5", "#2E4570", "#2E4570", "#C9D2DE", "#1B2236"),
                Rose=("#D9A6A6", "#C48C8E", "#EFE2C8", "#8A4A55", "#8A4A55", "#EFE2C8", "#3A2226"),
                Charcoal=("#4A4C52", "#3B3D42", "#B98F3E", "#2E2F33", "#26272B", "#5A5C62", "#18191C")), brow="wood_dark", lips="skin_dark")
    PAINTS["GP_Nordic_08"] = _nordic_paints(
        {**zones("Uniform, Sash and lining, Cape and accessories, Soles", ("truck_blue", "fabric_blue"), "straw", "screen", "rubber"),
         "Hair": "golden", "Skin": "skin"},
        clothes(Crimson=("#8E2F33", "#B0494B", "#E1C16E", "#3A1416", "#220C0E"), Forest=("#2F5A45", "#4A7C62", "#D9D2B8", "#16301F", "#0E1C12"),
                Graphite=("#4B4F56", "#6C7179", "#C9CED6", "#1E2024", "#101114")), brow="wood_dark", lips="skin_dark", without=("Golden hair",))
    PAINTS["GP_Nordic_09"] = _nordic_paints(
        {**zones("Coat, Trim and lining, Suit, Boots and soles", "enamel_white", "siding_blue", "trailer_teal", ("grey_suit", "rubber")), "Hair": "horn_cream",
         "Skin": "skin_dark"},
        clothes(Sand=("#E5D6B4", "#B98F3E", "#7A5E3C", "#4E3E2C", "#2E2418"), Green=("#D5E4D4", "#5E8F6A", "#2F5A45", "#24362B", "#16221A"),
                Dark=("#3B4252", "#8FAEC4", "#232A36", "#14171F", "#0C0E12")), brow="hair_black", lips="meat_red")


PAINTS["GP_Nordic_01"] = _nordic_paints({"Suit": "porcelain", "Side panels": "truck_blue", "Trim": "siding_blue", "Soles": "metal_dark",
                                         "Hair": "lamp_shade", "Skin": "skin_pale"})
_nordic_others()


def _space_paints(base, parts, part, presets):
    """A PAINTS entry that repaints one part: each preset is the swatch that part takes."""
    return {"base": base, "parts": parts, "presets": {name: {"set": {part: swatch}} for name, swatch in presets.items()}}


_SILVER, _DARK, _WHITE = "metal_galv", "metal_dark", "enamel_white"
PAINTS.update({
    _CAR: _space_paints("Red", {"Body": "cloth_red", "Floor and dash": _DARK, "Tires": "rubber", "Seats": "leather_brown",
                                                "Trim and hubs": _SILVER}, "Body", {"Blue": "truck_blue", "Yellow": "paint_yellow", "White": "paint_white"}),
    _SPACEMAN: _space_paints("White", {"Suit": "porcelain", "Backpack and cuffs": "office_grey", "Rings and fittings": _SILVER, "Boots": _DARK},
                                     "Suit", {"Orange": "basket_orange", "Blue": "truck_blue"}),
    _DUCK: _space_paints("Yellow", {"Body and head": "paint_yellow", "Upper bill": "food_orange"},
                                "Body and head", {"Pink": "pink", "Blue": "truck_blue"}),
    _SATELLITE: _space_paints("Gold", {"Body": "gold", "Solar panels": "navy", "Panel lines and arms": _SILVER, "Dish": _WHITE},
                                     "Body", {"Silver": "office_grey"}),
    _TANK: _space_paints("Orange", {"Tank shell": "copper", "Straps": _DARK, "Valve and pipe": _SILVER},
                                     "Tank shell", {"White": "paint_white", "Green": "tractor_green"}),
    _STAGE: _space_paints("Silver", {"Tank skin": _WHITE, "Bands and spheres": _SILVER, "Nozzle and scorching": "rust_dark",
                                                  "Inner wall and mount": _DARK, "Aft rim and throat": "black"},
                                       "Bands and spheres", {"Red bands": "cloth_red", "Blue bands": "truck_blue"}),
})


# nature: rocks, cave and ice (the colour table of docs/assets/briefs/nature.md)
NT_STONE, NT_TOP, NT_WET, NT_LOW, NT_SHEET = "Sides", "Weathered top", "Wet top", "Lower part", "Pale bands"
NT_UPPER, NT_DRAPE = "Upper part", "Curtain"


def _paints(base, parts, **presets):
    """One entry of PAINTS: `presets` are {name: swatches in the order of `parts`}, underscores in a name read as spaces."""
    return {"base": base, "parts": parts, "presets": {name.replace("_", " "): {"set": dict(zip(parts, swatches))} for name, swatches in presets.items()}}


_NT_ROCK = _paints("Granite", {NT_STONE: "rock", NT_TOP: "hair_grey"}, Sandstone=("tan", "stucco"), Slate=("shingle", "fabric_grey"),
                   Mossy=("rock", "grass"))
_NT_BEDS = _paints("Sandstone", {"Beds": "tan", "Second beds": "tan_uniform", "Thin band": "terracotta"},
                   Red_rock=("terracotta", "rust", "stucco"), Gray_limestone=("concrete", "fabric_grey", "stucco"))
_NT_CAVE = _paints("Cream", {NT_UPPER: "stucco", NT_WET: "cream", NT_LOW: "laminate"}, White_calcite=("paint_white", "label_white", "linen"),
                   Gray=("concrete", "hair_grey", "rock"))
_NT_CURTAIN = _paints("Cream", {NT_DRAPE: "stucco", NT_SHEET: "cream", "Rust bands": "rust"}, White_calcite=("paint_white", "label_white", "linen"),
                      Gray=("concrete", "hair_grey", "rock"))
# (ice has no presets: a see-through swatch is never a paint part, tests/test_paints.py)
PAINTS.update({f"NT_{kind}": spec for spec, kinds in (
    (_NT_ROCK, ("Boulder_01", "Boulder_02", "RockCluster_01", "RockCluster_02", "FlatStone_01", "FlatStone_02")),
    (_NT_BEDS, ("Boulder_03",)), (_NT_CAVE, ("Stalagmite_01", "Stalagmite_02", "Stalactite_01")), (_NT_CURTAIN, ("Stalactite_02",))) for kind in kinds})

# nature: dead wood. Each part is (name, swatch as built, Birch, Pine); a model lists the ones it has
_NT_BARK = ("Bark", "bark", "linen", "brown_coat")
_NT_RIDGE = ("Bark ridges", "log", "grey_suit", "leather_brown")
_NT_CUT = ("Cut wood", "wood_light", "cream", "straw")
_NT_RINGS = ("Rings", "teddy", "tan", "terracotta")
_NT_HEART = ("Inside", "dark_brown", "fabric_brown", "wood_dark")


def _wood(*parts, mossy=False):
    """The dead wood templates for the `parts` a model has; `mossy` adds the moss part and a preset overgrown with it."""
    moss = [("Moss", "grass", "grass", "grass")] if mossy else []
    rows = [*parts, *moss]
    presets = {"Birch": [row[2] for row in rows], "Pine": [row[3] for row in rows]}
    if mossy:
        presets["Mossy"] = ["grass" if row[0] == "Bark ridges" else "leaf_dark" if row[0] == "Moss" else row[1] for row in rows]
    return _paints("Oak", {row[0]: row[1] for row in rows}, **presets)


_NT_SAWN = _wood(_NT_BARK, _NT_RIDGE, _NT_CUT, _NT_RINGS, _NT_HEART)
_NT_TORN = _wood(_NT_BARK, _NT_RIDGE, _NT_CUT, _NT_RINGS)
_NT_DRIFT = _paints("Silver", {"Log": "wood_grey", "Grain": "dead_wood"}, Bleached=("hair_grey", "wood_grey"), Dark=("fabric_brown", "dark_brown"))
PAINTS.update({f"NT_{kind}": spec for spec, kinds in (
    (_NT_SAWN, ("Log_01", "Stump_01", "LogPile_01")), (_wood(_NT_BARK, _NT_RIDGE, _NT_CUT, _NT_RINGS, mossy=True), ("Log_02",)),
    (_wood(_NT_BARK, _NT_RIDGE, _NT_CUT, _NT_HEART), ("HollowLog_01", "HollowLog_02")), (_NT_TORN, ("Stump_02",)),
    (_wood(_NT_BARK, _NT_RIDGE, _NT_CUT), ("Branch_01", "Branch_02")), (_wood(_NT_BARK, _NT_CUT), ("LogPile_02",)),
    (_NT_DRIFT, ("Driftwood_01", "Driftwood_02"))) for kind in kinds})

# nature: fungi. Each part is (name, swatch as built, then one swatch per preset)


def _fungus(base, presets, *rows):
    """The templates of one fungus: `presets` are the preset names, `rows` (part, swatch as built, swatch in each preset)."""
    return _paints(base, {row[0]: row[1] for row in rows}, **{name: [row[2 + i] for row in rows] for i, name in enumerate(presets)})


_NT_AGARIC = _fungus("Red", ("Yellow", "Orange"), ("Cap", "label_red", "paint_yellow", "food_orange"),
                     ("Warts and stem", "label_white", "cream", "label_white"), ("Skirt and bands", "linen", "lamp_shade", "linen"),
                     ("Gills", "siding_grey", "wallpaper", "siding_grey"))
_NT_MOREL = _fungus("Yellow", ("Black", "Gray"), ("Ridges", "wood_light", "dark_brown", "wallpaper"),
                    ("Pits", "fabric_brown", "black", "wood_grey"), ("Pit shade", "brown_coat", "hair_black", "dead_wood"),
                    ("Stem", "cream", "wallpaper", "linen"))
_NT_CONK = _fungus("Brown", ("Gray", "Red_belted"), ("Shelf center", "dark_brown", "dead_wood", "black"),
                   ("Shelf bands", "brown_coat", "wood_grey", "brick"), ("Light band", "tan", "hair_grey", "food_orange"),
                   ("Rim and underside", "label_white", "linen", "cream"), ("Bark", "bark", "dead_wood", "fabric_brown"))
_NT_TAIL = _fungus("Brown", ("Gray", "Mossy"), ("Dark bands", "dark_brown", "rock", "leaf_dark"),
                   ("Middle bands", "brown_coat", "shingle", "plant_green"), ("Light bands", "tan", "hair_grey", "tan_uniform"),
                   ("Pale bands", "linen", "linen", "corn_leaf"), ("Rim and underside", "cream", "label_white", "cream"))
_NT_GIANT = _fungus("White", ("Cream", "Ripe"), ("Skin", "label_white", "cream", "tan"), ("Foot", "linen", "tan", "fabric_brown"),
                    ("Soil", "dirt", "dirt", "dark_brown"))
_NT_PUFFS = _fungus("Pale", ("Buff", "Old"), ("Big one", "label_white", "cream", "tan"), ("Middle one", "cream", "laminate", "tan_uniform"),
                    ("Small one", "linen", "wallpaper", "laminate"), ("Stalks", "stucco", "tan_uniform", "fabric_brown"),
                    ("Burst one", "brown_coat", "leather_brown", "dark_brown"))
_NT_HONEY = _fungus("Honey", ("Dark_honey", "Sulphur_tuft"), ("Caps", "golden", "teddy", "lemon"),
                    ("Pale caps and stems", "tan", "fabric_brown", "apple_yellow"), ("Cap centers", "brown_coat", "dark_brown", "food_orange"),
                    ("Stems", "straw", "tan_uniform", "lamp_shade"), ("Gills", "linen", "wallpaper", "grape_green"))
_NT_INK = _fungus("Pale", ("Gray", "Tawny"), ("Caps", "linen", "fabric_grey", "tan"), ("Stems", "label_white", "linen", "cream"),
                  ("Crowns and scales", "tan", "shingle", "teddy"), ("Ragged edge", "dark_brown", "black", "dark_brown"),
                  ("Gills", "fabric_brown", "rubber", "brown_coat"))
PAINTS.update({f"NT_{kind}": spec for spec, kinds in (
    (_NT_AGARIC, ("FlyAgaric_01", "FlyAgaric_02")), (_NT_MOREL, ("Morel_01", "Morel_02")), (_NT_CONK, ("BracketFungus_01",)),
    (_NT_TAIL, ("BracketFungus_02",)), (_NT_GIANT, ("Puffball_01",)), (_NT_PUFFS, ("Puffball_02",)),
    (_NT_HONEY, ("MushroomCluster_01",)), (_NT_INK, ("MushroomCluster_02",))) for kind in kinds})

# The eyelids' lash lines (art/scripts/pet_lids.py) are swatches of their own: a preset that turns a lid dark gives its line a light colour, and one that
# turns a dark lid light gives it the dark one
LASHES = {
    "GN_Horse_faceted_01": {"Black": {"tash_black": "teddy"}},
    "GN_Cow_faceted_01": {"Black": {"tash_black": "fur_grey"}},
    "GN_Pig_faceted_01": {"Black": {"tash_black": "teddy"}},
    "GN_Goat_faceted_01": {"Black and white": {"tash_black": "teddy"}, "Black": {"tash_black": "teddy"}, "Chocolate": {"tash_black": "teddy"}},
    "GN_Sheep_faceted_01": {"White face": {"teddy": "tash_black"}},
    "GN_Fox_faceted_01": {"Silver": {"tash_black": "fur_grey"}},
    "GN_CatTabby_faceted_01": {"Black": {"tash_black": "fur_grey"}},
    "GN_CatTuxedo_faceted_01": {GRAY_AND_WHITE: {"fur_grey": "tash_black"}, "Orange and white": {"fur_grey": "tash_black"}, BROWN_AND_WHITE: {"fur_grey": "tash_black"}, "Lilac and white": {"fur_grey": "tash_black"}},
    "GN_CatCalico_faceted_01": {"Dilute calico": {"fur_grey": "tash_black"}, BLACK_AND_WHITE: {"tash_black": "fur_grey"}},
    "GN_CatSiamese_faceted_01": {"Chocolate point": {"teddy": "tash_black"}, "Blue point": {"teddy": "tash_black"}, "Lilac point": {"teddy": "tash_black"}, "Flame point": {"teddy": "tash_black"}},
    "GN_CatKitten_faceted_01": {"Black": {"tash_black": "fur_grey"}},
    "GN_CatBlack_faceted_01": {"Cream": {"fur_grey": "tash_black"}, "White": {"fur_grey": "tash_black"}},
}
for _model, _presets in LASHES.items():
    for _name, _also in _presets.items():
        PAINTS[_model]["presets"][_name].setdefault("also", {}).update(_also)

# nature: wild plants, cacti and tumbleweeds (same form as the fungi)
_NT_FERN = _fungus("Green", ("Autumn", "Dry"), ("Fronds", "plant_green", "golden", "tan"),
                   ("Ribs and undersides", "corn_leaf", "straw", "wood_light"), ("Crown", "brown_coat", "dark_brown", "fabric_brown"))
_NT_REED = _fungus("Green", ("Autumn", "Dry"), ("Leaves", "plant_green", "golden", "tan"), ("Stems", "corn_leaf", "straw", "wood_light"),
                   ("Plumes", "fabric_brown", "terracotta", "dead_wood"), ("Plume shade", "brown_coat", "rust", "wood_grey"),
                   ("Straw", "straw", "tan", "hay"))
_NT_WINTER = _fungus("Straw", ("Gray", "Brown"), ("Straw", "straw", "wood_grey", "teddy"), ("Dead stems", "tan", "dead_wood", "brown_coat"),
                     ("Plume tips", "wood_light", "hair_grey", "fabric_brown"),
                     ("Plumes", "fabric_brown", "wood_grey", "dark_brown"))
OLD_WOOD = "Old wood"
DARK_LEAVES = "Dark leaves"
_NT_CATTAIL = [("Leaves", "plant_green", "golden", "tan"), ("Pale leaves and stems", "corn_leaf", "straw", "wood_light"),
               (DARK_LEAVES, "leaf_dark", "tan", "dead_wood"), ("Spikes", "brown_coat", "dark_brown", "fabric_brown")]
def _cattail_gone():
    """The cattail going to seed: its stripped heads have no box of their own, the templates darken them."""
    spec = _fungus("Green", ("Autumn", "Dry"), *_NT_CATTAIL, ("Seed fluff", "cream", "linen", "wallpaper"))
    spec["presets"]["Autumn"]["also"] = {"dirt": "dark_brown"}
    spec["presets"]["Dry"]["also"] = {"dirt": "tan_uniform"}
    return spec


_NT_LILY = [("Pads", "plant_green", "golden"), ("Veins", "corn_leaf", "straw"), ("Edges", "terracotta", "rust"),
            ("Undersides", "brown_coat", "dark_brown")]
_NT_SAGUARO = _fungus("Green", ("Blue_green", "Dry"), ("Ribs", "fabric_green", "tile_green", "tan_uniform"),
                      ("Grooves", "leaf_dark", "fabric_green", "fabric_brown"), ("Spines", "straw", "cream", "cream"))
_NT_PADS = [("Pads", "fabric_green", "tile_green", "fabric_green"), ("Pad edges", "leaf_dark", "fabric_green", "leaf_dark"),
            ("Spines", "straw", "cream", "straw")]
_NT_WEED = _fungus("Straw", ("Gray", "Brown"), ("Twigs", "straw", "hair_grey", "teddy"), ("Branches", "tan", "wood_grey", "brown_coat"),
                   ("Old stems", "wood_grey", "dead_wood", "dark_brown"))
PAINTS.update({f"NT_{kind}": spec for spec, kinds in (
    (_NT_FERN, ("Fern_01", "Fern_02")), (_NT_REED, ("Reeds_01",)), (_NT_WINTER, ("Reeds_02",)),
    (_fungus("Green", ("Autumn", "Dry"), *_NT_CATTAIL, ("Male spikes", "tan", "wood_light", "wood_grey")), ("Cattail_01",)),
    (_cattail_gone(), ("Cattail_02",)),
    (_fungus("Green", ("Autumn",), *_NT_LILY), ("LilyPad_01",)),
    (_fungus("Green", ("Autumn",), *_NT_LILY, ("Young leaf shade", "leaf_dark", "tan")), ("LilyPad_02",)),
    (_NT_SAGUARO, ("Cactus_Saguaro_01", "Cactus_Saguaro_02")),
    (_fungus("Green", ("Blue_green", "Yellow_fruit"), *_NT_PADS, ("Fruit", "berry_red", "berry_red", "paint_yellow"),
             (OLD_WOOD, "fabric_brown", "fabric_brown", "fabric_brown")), ("Cactus_PricklyPear_01",)),
    (_fungus("Green", ("Blue_green",), *(row[:3] for row in _NT_PADS), (OLD_WOOD, "fabric_brown", "fabric_brown")),
     ("Cactus_PricklyPear_02",)),
    (_NT_WEED, ("Tumbleweed_01", "Tumbleweed_02"))) for kind in kinds})

# nature: grass, by season (same form as the fungi, built in summer). The blade parts are called the same on every kind
_NT_BLADES, _NT_PALE, _NT_DARK = "Blades", "Light blades", "Dark blades"
_NT_SEASONS = ("Spring", "Autumn", "Dry", "Frost")
MAX_PARTS = 5          # as tools/paints.py: a model offers at most this many colour boxes
_NT_GREEN_ROWS = ((_NT_BLADES, "grass", "apple_green", "golden", "tan", "siding_green"),
                  (_NT_PALE, "corn_leaf", "grape_green", "straw", "wood_light", "linen"),
                  (_NT_DARK, "leaf_dark", "corn_green", "brown_coat", "tan_uniform", "alien_grey"))
_NT_GOLD_ROWS = ((_NT_BLADES, "hay", "apple_green", "golden", "cream", "linen"),
                 (_NT_PALE, "straw", "grape_green", "wood_light", "tan_uniform", "label_white"),
                 (_NT_DARK, "tan", "corn_green", "brown_coat", "wood_grey", "siding_grey"))
_NT_HAY_HEADS = ("Seed heads", "hay", "banana_green", "wood_light", "cream", "label_white")
_NT_TAN_HEADS = ("Head shade", "tan", "pear_green", "terracotta", "tan_uniform", "siding_grey")
_NT_BROWN_HEADS = ("Dark seed heads", "fabric_brown", "corn_green", "dark_brown", "wood_grey", "wood_grey")


_NT_GRASS = dict.fromkeys(GRASS_KINDS, _NT_GREEN_ROWS)
_NT_GRASS.update(dict.fromkeys(("Dry", "Wheat"), _NT_GOLD_ROWS))
_NT_GRASS["Meadow"] = (*_NT_GREEN_ROWS, _NT_HAY_HEADS, _NT_TAN_HEADS)
_NT_GRASS["Seed"] = (*_NT_GREEN_ROWS, _NT_HAY_HEADS, _NT_BROWN_HEADS)
_NT_GRASS["Marsh"] = (_NT_GREEN_ROWS[0], _NT_GREEN_ROWS[2], _NT_BROWN_HEADS)
# a tussock stands on a dead foot: it keeps its colour, but turns to straw with the dry blades. The sixth row has no colour box
_NT_GRASS["Tussock"] = (_NT_GREEN_ROWS[0], _NT_GREEN_ROWS[2],
                        ("Foot", "dark_brown", "dark_brown", "dark_brown", "straw", "dark_brown"),
                        ("Dead stubs", "tan_uniform", "tan_uniform", "tan_uniform", "straw", "tan_uniform"),
                        ("Foot shade", "wood_dark", "wood_dark", "wood_dark", "tan", "wood_dark"),
                        _NT_GREEN_ROWS[1])
# the colours of its kind that chance left out of a model (too few blades or heads to take them all)
_NT_GRASS_WITHOUT = {"Medium_03": "corn_leaf", "Wind_03": "corn_leaf", "Wheat_03": "tan", "Meadow_01": "corn_leaf tan",
                     "Meadow_02": "tan", "Meadow_03": "hay", "Meadow_Patch_01": "hay", "Seed_02": "hay",
                     "Seed_03": "fabric_brown", "Seed_Patch_01": "fabric_brown", "Strip_04": "hay tan",
                     "Meadow_Dense_01": "hay", "Meadow_Dense_02": "tan",
                     "Seed_Dense_01": "fabric_brown", "Seed_Dense_03": "fabric_brown"}


def _grass(kind, model):
    """The season templates of the grass model NT_Grass<model>, with the colours of its `kind` that it has."""
    without = _NT_GRASS_WITHOUT.get(model, "").split()
    rows = [row for row in _NT_GRASS[kind] if row[1] not in without]
    spec = _fungus("Summer", _NT_SEASONS, *rows[:MAX_PARTS])
    for i, season in enumerate(_NT_SEASONS):
        also = {row[1]: row[2 + i] for row in rows[MAX_PARTS:]}
        if also:
            spec["presets"][season]["also"] = also
    return spec


PAINTS.update({f"NT_Grass{kind}{form}_{n:02d}": _grass(kind, f"{kind}{form}_{n:02d}")
               for kind in GRASS_KINDS for form in ("", "_Patch", "_Dense") for n in (1, 2, 3)})
PAINTS.update({f"NT_GrassStrip_{n:02d}": _grass(kind, f"Strip_{n:02d}") for n, (kind, _) in enumerate(GRASS_STRIPS, 1)})


# nature: weeds and wildflowers, built in summer. A model's line lists the (up to five) swatches that cover most of it; a part is
# named after the swatch, unless the kind calls it something else
_NT_SEASON_SWAPS = {
    "Spring": {"grass": "apple_green", "corn_leaf": "grape_green", "leaf_dark": "corn_green", "corn_green": "pear_green",
               "fabric_green": "corn_green", "siding_green": "grape_green"},
    "Autumn": {"grass": "golden", "corn_leaf": "straw", "leaf_dark": "brown_coat", "corn_green": "tan",
               "fabric_green": "brown_coat", "siding_green": "straw"},
    "Dry": {"grass": "tan", "corn_leaf": "wood_light", "leaf_dark": "tan_uniform", "corn_green": "wood_grey",
            "fabric_green": "wood_grey", "siding_green": "linen"},
    "Frost": {"grass": "siding_green", "corn_leaf": "linen", "leaf_dark": "alien_grey", "corn_green": "siding_grey",
              "fabric_green": "alien_grey", "siding_green": "label_white"},
}
_NT_PETALS, _NT_SHADE, _NT_CENTRE, _NT_SEEDS = "Petals", "Petal shade", "Flower centers", "Seed heads"
_NT_PART_OF = {"grass": "Leaves", "corn_leaf": "Light leaves", "leaf_dark": DARK_LEAVES, "corn_green": "Stems",
               "fabric_green": "Dusty leaves", "siding_green": "Pale leaves", "label_red": _NT_PETALS, "wing_blue": _NT_PETALS,
               "pink": _NT_PETALS, "alien_violet": _NT_PETALS, "label_white": _NT_PETALS, "paint_yellow": _NT_PETALS,
               "golden": _NT_SHADE, "cream": _NT_SHADE, "rust": _NT_SEEDS, "rust_dark": "Seed shade", "fabric_brown": _NT_SEEDS,
               "tan": _NT_SEEDS, "hay": "Light seed heads", "wood_grey": "Post", "black": _NT_CENTRE}
_NT_BLADE_PARTS = {"grass": _NT_BLADES, "corn_leaf": _NT_PALE, "leaf_dark": _NT_DARK}
_NT_PART_OF_KIND = {"Crabgrass": _NT_BLADE_PARTS, "CrackWeeds": _NT_BLADE_PARTS,
                    "Dandelion": {"label_white": _NT_SEEDS, "cream": "Seed shade", "fabric_brown": "Seed centers"},
                    "Burdock_01": {"fabric_brown": "Burs", "alien_violet": "Bur flowers"},
                    "Thistle": {"pink": "Petal tips", "hay": "Seed down"}}
# extra templates of one kind, beside the seasons: {name: {swatch as built: swatch}}
_NT_PETAL_SWAPS = {}


# the kinds whose templates are not the seasons, and what their own colours are called; the others are built in summer
_NT_TEMPLATES, _NT_BUILT = {}, {}


def _plant(models):
    """PAINTS of the plant and ground models in `models`, one a line: the id without NT_, then its swatches, what a person would want to
    paint first (petals, burs, seed heads, flower centres, then the main leaves). The first five are the parts; a template recolours the
    others without a box."""
    out = {}
    for line in models.split("\n"):
        model, *swatches = line.split()
        kind = model.rsplit("_", 1)[0]
        names = _NT_PART_OF | _NT_PART_OF_KIND.get(kind, {}) | _NT_PART_OF_KIND.get(model, {})
        own = model.replace("_", "")
        look = own if own in _NT_TEMPLATES else kind
        templates = _NT_TEMPLATES.get(look, _NT_SEASON_SWAPS) | _NT_PETAL_SWAPS.get(kind, {})
        boxed, rest = swatches[:MAX_PARTS], swatches[MAX_PARTS:]
        spec = _paints(_NT_BUILT.get(look, "Summer"), {names[sw]: sw for sw in boxed},
                       **{name: [swaps.get(sw, sw) for sw in boxed] for name, swaps in templates.items()})
        for name, swaps in templates.items():
            also = {sw: swaps[sw] for sw in rest if sw in swaps}
            if also:
                spec["presets"][name.replace("_", " ")]["also"] = also
        out[f"NT_{model}"] = spec
    return out


PAINTS.update(_plant("""Dandelion_01 paint_yellow golden grass corn_leaf leaf_dark corn_green
Dandelion_02 label_white cream fabric_brown grass corn_leaf leaf_dark corn_green
Dandelion_03 paint_yellow golden label_white cream grass corn_leaf leaf_dark corn_green
Dandelion_04 grass corn_leaf leaf_dark corn_green
Thistle_01 alien_violet pink hay leaf_dark corn_green corn_leaf grass
Thistle_02 alien_violet pink hay leaf_dark corn_green corn_leaf grass
Thistle_03 grass corn_leaf leaf_dark corn_green
Dock_01 rust rust_dark grass leaf_dark corn_green corn_leaf
Dock_02 grass corn_leaf leaf_dark corn_green
Plantain_01 tan grass corn_leaf leaf_dark corn_green
Plantain_02 fabric_brown grass corn_leaf leaf_dark corn_green
Nettle_01 grass leaf_dark corn_green
Nettle_02 grass leaf_dark corn_green
Burdock_01 fabric_brown alien_violet grass leaf_dark corn_leaf corn_green
Burdock_02 grass corn_leaf leaf_dark
Ragweed_01 grass corn_leaf leaf_dark corn_green
Ragweed_02 grass corn_leaf leaf_dark corn_green
Chickweed_01 label_white grass corn_leaf leaf_dark corn_green
Chickweed_02 label_white grass corn_leaf leaf_dark corn_green
Bindweed_01 label_white cream wood_grey grass leaf_dark corn_green corn_leaf
Bindweed_02 label_white cream grass leaf_dark corn_green corn_leaf
Crabgrass_01 tan hay grass corn_leaf corn_green
Crabgrass_02 tan hay grass corn_leaf corn_green
CrackWeeds_01 grass corn_leaf leaf_dark
CrackWeeds_02 paint_yellow golden grass corn_leaf leaf_dark corn_green
CrackWeeds_03 paint_yellow golden grass corn_leaf leaf_dark corn_green"""))

_NT_PART_OF_KIND.update({"Daisy": {"paint_yellow": _NT_CENTRE}, "Clover": {"label_white": _NT_SHADE},
                         "Buttercup": {"golden": _NT_CENTRE}, "Cornflower": {"alien_violet": _NT_CENTRE},
                         "Lupin": {"grape_purple": _NT_SHADE},
                         "FlowerPatch": {"label_white": "Pale petals", "paint_yellow": "Bright petals"}})
_NT_PART_OF_KIND.update({f"FlowerPatch_{n:02d}": {"wing_blue": "Small petals", "paint_yellow": _NT_CENTRE} for n in (1, 2, 3)})
_NT_PETAL_SWAPS.update({
    "Daisy": {"Pink": {"label_white": "pink"}, "Yellow": {"label_white": "paint_yellow", "paint_yellow": "rust"}},
    "Poppy": {"Orange": {"label_red": "food_orange"}, "Pink": {"label_red": "pink"}, "White": {"label_red": "label_white"}},
    "Clover": {"Red": {"pink": "berry_red"}, "White": {"pink": "label_white", "label_white": "cream"}},
    "Cornflower": {"Violet": {"wing_blue": "alien_violet", "alien_violet": "grape_purple"},
                   "Pink": {"wing_blue": "pink", "alien_violet": "berry_red"},
                   "White": {"wing_blue": "label_white", "alien_violet": "cream"}},
    "Buttercup": {"Cream": {"paint_yellow": "cream"}, "White": {"paint_yellow": "label_white", "golden": "paint_yellow"}},
    "Lupin": {"Blue": {"alien_violet": "wing_blue", "grape_purple": "alien_violet"},
              "Pink": {"alien_violet": "pink", "grape_purple": "berry_red"},
              "White": {"alien_violet": "label_white", "grape_purple": "cream"}},
    "Goldenrod": {"Pale": {"paint_yellow": "cream", "golden": "paint_yellow"}},
    "Yarrow": {"Yellow": {"label_white": "paint_yellow", "cream": "golden"},
               "Pink": {"label_white": "pink", "cream": "berry_red"}},
})
PAINTS.update(_plant("""Daisy_01 label_white paint_yellow grass leaf_dark corn_green
Daisy_02 label_white paint_yellow grass leaf_dark corn_green
Daisy_03 label_white paint_yellow grass leaf_dark corn_green
Poppy_01 label_red black grass leaf_dark corn_green
Poppy_02 label_red black grass leaf_dark corn_green
Poppy_03 label_red black grass leaf_dark corn_green
Clover_01 pink label_white grass corn_leaf leaf_dark
Clover_02 pink label_white grass corn_leaf leaf_dark
Clover_03 pink label_white grass corn_leaf leaf_dark
Cornflower_01 wing_blue alien_violet corn_green fabric_green siding_green
Cornflower_02 wing_blue alien_violet corn_green fabric_green siding_green
Cornflower_03 wing_blue alien_violet corn_green fabric_green siding_green
Buttercup_01 paint_yellow golden grass leaf_dark corn_green
Buttercup_02 paint_yellow golden grass leaf_dark corn_green
Buttercup_03 paint_yellow golden grass leaf_dark corn_green
Lupin_01 alien_violet grape_purple grass leaf_dark corn_green
Lupin_02 alien_violet grape_purple grass leaf_dark corn_green
Lupin_03 alien_violet grape_purple grass leaf_dark corn_green
Goldenrod_01 paint_yellow golden grass leaf_dark corn_green
Goldenrod_02 paint_yellow golden grass leaf_dark corn_green
Goldenrod_03 paint_yellow golden grass leaf_dark corn_green
Yarrow_01 label_white cream leaf_dark corn_green fabric_green
Yarrow_02 label_white cream leaf_dark corn_green fabric_green
Yarrow_03 label_white cream leaf_dark corn_green fabric_green
FlowerPatch_01 label_red label_white wing_blue paint_yellow grass leaf_dark corn_green
FlowerPatch_02 label_red label_white wing_blue paint_yellow grass leaf_dark corn_green
FlowerPatch_03 label_red label_white wing_blue paint_yellow grass leaf_dark corn_green
FlowerPatch_04 label_white paint_yellow golden leaf_dark grass corn_green"""))

# nature: ground clutter. Evergreen swatches join the seasons; loose things, earth and stone have templates of their own
for _season, _pine in (("Spring", "corn_green"), ("Autumn", "brown_coat"), ("Dry", "tan_uniform"), ("Frost", "alien_grey")):
    _NT_SEASON_SWAPS[_season]["pine"] = _pine


def _templates(names, *rows):
    """{template: {swatch as built: swatch}} from rows of (swatch as built, its swatch in each of the templates `names`)."""
    return {name: {row[0]: row[1 + i] for row in rows} for i, name in enumerate(names)}


_NT_EARTH = _templates(("Dry earth", "Wet", "Sandy", "Red earth"),
                       ("dirt", "tan", "dark_brown", "hay", "terracotta"),
                       ("fabric_brown", "tan_uniform", "hair_black", "tan", "rust"),
                       ("wood_dark", "brown_coat", "black", "wood_light", "rust_dark"),
                       ("rock", "hair_grey", "shingle", "tan_uniform", "brick"))
_NT_STONES = _templates(("Dry earth", "Wet", "Sandy", "Red earth"),
                        ("rock", "hair_grey", "shingle", "tan_uniform", "terracotta"),
                        ("concrete", "linen", "rock", "stucco", "brick"),
                        ("tan", "cream", "brown_coat", "hay", "rust"),
                        ("dead_wood", "wood_grey", "black", "wood_light", "rust_dark"))
_NT_STICKS = _templates(("Bleached", "Dark"), ("bark", "linen", "dark_brown"), ("wood_grey", "wallpaper", "dead_wood"),
                        ("dead_wood", "hair_grey", "black"), ("wood_light", "cream", "tan"))
_NT_FALLEN = _templates(("Green", "Dry", "Frost"), ("food_orange", "grass", "tan", "linen"),
                        ("rust", "leaf_dark", "brown_coat", "wood_grey"), ("fabric_brown", "corn_green", "wood_light", "siding_grey"))
_NT_NEEDLES = _templates(("Fresh", "Old"), ("fabric_brown", "leaf_dark", "wood_grey"), ("leather_brown", "grass", "hair_grey"),
                         ("rust", "pine", "dead_wood"), ("dark_brown", "fabric_brown", "black"), ("wood_dark", "rust", "dead_wood"),
                         ("tan", "wood_light", "wallpaper"))
# the path has both: earth under, grass along the edges
_NT_PATH = {**_NT_EARTH, **{name: _NT_SEASON_SWAPS[name] for name in ("Spring", "Autumn", "Frost")}}
_NT_TEMPLATES.update({"LeafLitter": _NT_FALLEN, "Twigs": _NT_STICKS, "Gravel": _NT_STONES, "PineNeedles": _NT_NEEDLES,
                      "DirtPatch": _NT_EARTH, "WornPath": _NT_PATH, "LowShrub04": _NT_STICKS})
_NT_BUILT.update({"LeafLitter": "Autumn", "Twigs": "Weathered", "Gravel": "Gray", "PineNeedles": "Fallen", "DirtPatch": "Earth",
                  "WornPath": "Earth", "LowShrub04": "Weathered"})
_NT_PART_OF.update({"pine": "Deep leaves", "rust_dark": "Canes", "berry_red": "Unripe berries", "bark": "Bark", "dead_wood": OLD_WOOD,
                    "dirt": "Earth", "wood_dark": "Clods", "straw": "Dry blades", "rock": "Stones", "concrete": "Light stones",
                    "leather_brown": "Light needles", "dark_brown": "Cones"})
_NT_PART_OF_KIND.update({
    "LeafLitter": {"food_orange": "Light leaves", "rust": "Medium leaves", "fabric_brown": DARK_LEAVES},
    "Twigs": {"wood_grey": "Weathered sticks", "wood_light": "Broken ends"},
    "Gravel": {"tan": "Sandy stones", "dead_wood": "Dark stones"},
    "PineNeedles": {"fabric_brown": "Needles", "rust": "Rusty needles", "wood_dark": "Cone scales", "tan": "Cone tips"},
    "SmallFern": {"fabric_brown": "Root crown"},
    "Ivy": {"fabric_brown": "Runners", "wood_light": "Post top"},
    "Bramble": {"black": "Ripe berries"},
    "LowShrub": {"pink": "Blossom", "grape_purple": "Deep blossom", "alien_violet": "Dense blossom", "fabric_green": "Dusty needles",
                 "pine": "Needles", "fabric_brown": "Root", "bark": "Bark"},
    "DirtPatch": {"fabric_brown": "Dark earth"},
})
PAINTS.update(_plant("""LeafLitter_01 food_orange rust fabric_brown
LeafLitter_02 food_orange rust fabric_brown
LeafLitter_03 food_orange rust fabric_brown
Twigs_01 bark wood_grey dead_wood wood_light
Twigs_02 bark wood_grey dead_wood wood_light
Gravel_01 rock concrete tan dead_wood
Gravel_02 rock concrete tan dead_wood
PineNeedles_01 fabric_brown leather_brown rust dark_brown wood_dark
PineNeedles_02 fabric_brown leather_brown rust dark_brown wood_dark
SmallFern_01 grass corn_leaf leaf_dark corn_green fabric_brown
SmallFern_02 grass corn_leaf leaf_dark corn_green fabric_brown
SmallFern_03 grass corn_leaf leaf_dark corn_green fabric_brown
Moss_01 grass corn_leaf leaf_dark corn_green
Moss_02 grass corn_leaf leaf_dark corn_green
Moss_03 grass corn_leaf leaf_dark corn_green
Ivy_01 pine grass leaf_dark corn_green fabric_brown
Ivy_02 pine grass leaf_dark corn_green fabric_brown
Ivy_03 grass leaf_dark corn_green fabric_brown wood_grey
Ivy_04 pine grass leaf_dark corn_green fabric_brown
Bramble_01 berry_red black grass leaf_dark rust_dark
Bramble_02 berry_red black grass leaf_dark rust_dark
Bramble_03 berry_red black grass leaf_dark rust_dark
LowShrub_01 pink alien_violet grape_purple leaf_dark corn_green
LowShrub_02 pine fabric_green fabric_brown
LowShrub_03 grass corn_leaf leaf_dark corn_green bark
LowShrub_04 bark dead_wood
DirtPatch_01 dirt fabric_brown wood_dark straw rock
DirtPatch_02 dirt fabric_brown wood_dark straw rock
DirtPatch_03 dirt fabric_brown wood_dark straw rock
WornPath_01 dirt grass leaf_dark rock
WornPath_02 dirt grass leaf_dark rock
WornPath_03 dirt grass leaf_dark rock"""))


def _a(id, name, type, tags, group=None):
    ASSETS[id] = {"name": name, "type": type, "tags": tags.split(), "group": group}
    if id[3:-3] in ROTTEN_FOODS and id.startswith("FD_"):
        ASSETS[id]["tags"].append("rotten")


# vehicles

# Style variants that are only a colour theme of art/scripts/home_styles.py THEMES: base id -> {theme: id of the GLB that used to be built for it}. The viewer
# applies the theme to the palette image (the manifest carries the themes once); Damaged is never listed: it also drops parts and tilts (see docs/style-audit.md).
THEMED = {}

_a("GV_Sedan_01", "Sedan", "vehicles/road/sedan", "modern urban suburban car blue red new civilian", "sedan")
_a("GV_Sedan_Damaged_01", "Sedan, wrecked", "vehicles/road/sedan", "modern urban suburban car damaged wreck crashed red abandoned", "sedan")
_a("GV_Taxi_Yellow_01", "Taxi", "vehicles/road/taxi", "modern urban car yellow new cab service", "taxi")
_a("GV_Van_01", "Delivery van", "vehicles/road/van", "modern urban brown new delivery service", "delivery-van")
_a("GV_Police_Sheriff_01", "Sheriff's cruiser", "vehicles/road/police", "rural law enforcement car black white new emergency sheriff")
_a("GV_Ambulance_White_01", "Ambulance", "vehicles/road/ambulance", "modern urban white new emergency medical van")
_a("GV_Motorcycle_01", "Motorcycle", "vehicles/road/motorcycle", "modern red new bike two-wheeler")
_a("GV_Tractor_01", "Tractor", "vehicles/farm/tractor", "rural farm green red new machine")
_a("GV_Pickup_01", "Farm pickup", "vehicles/farm/pickup", "rural farm truck blue new", "pickup")
_a("SH_Scout_01", "Scout ship", "vehicles/ship/scout", "sci-fi alien ship flying saucer ufo violet glow new")
_a("SH_Lander_01", "Lander", "vehicles/ship/lander", "sci-fi alien ship lander four legs walk-in new")
_a("SH_Dart_01", "Dart ship", "vehicles/ship/dart", "sci-fi alien ship flyer fast glow new")
# sci-fi: alien ship parts, devices and wreckage (the landed ship's interior and its terminals are under vehicles)
_a("SH_PowerCell_01", "Power cell", "sci-fi/ship-part/power-cell", "glow cylinder energy carriable sci-fi alien ship new")
_a("SH_HullPanel_01", "Hull panel", "sci-fi/ship-part/hull-panel", "hull plate hexagonal grey carriable sci-fi alien ship new")
_a("SH_NavCrystal_01", "Nav crystal", "sci-fi/ship-part/nav-crystal", "navigation crystal glow cyan carriable sci-fi alien ship new")
_a("SH_EngineCoil_01", "Engine coil", "sci-fi/ship-part/engine-coil", "engine coil ring glow carriable sci-fi alien ship new")
_a("SH_ThrusterNozzle_01", "Thruster nozzle", "sci-fi/ship-part/thruster-nozzle", "thruster engine nozzle glow carriable sci-fi alien ship new")
_a("SH_FuelCanister_01", "Fuel canister", "sci-fi/ship-part/fuel-canister", "fuel canister tank carriable sci-fi alien ship new")
_a("SH_ShieldEmitter_01", "Shield emitter", "sci-fi/ship-part/shield-emitter", "shield emitter dish glow carriable sci-fi alien ship new")
_a("SH_CommsArray_01", "Comms array", "sci-fi/ship-part/comms-array", "communications antenna array carriable sci-fi alien ship new")
_a("SH_BlackBox_01", "Black box", "sci-fi/ship-part/black-box", "flight recorder box dark carriable sci-fi alien ship new")
_a("SH_WarpRingSegment_01", "Warp ring segment", "sci-fi/ship-part/warp-ring", "warp drive ring arc glow sci-fi alien ship new")
_a("SH_LandingLeg_01", "Landing leg", "sci-fi/ship-part/landing-leg", "landing leg strut pad sci-fi alien ship new")
_a("SH_ConsoleModule_01", "Console module", "sci-fi/ship-part/console-module", "console module buttons screen carriable sci-fi alien ship new")
_a("SH_Beacon_01", "Beacon", "sci-fi/device/beacon", "signal beacon light glow sci-fi alien ship new")
_a("SH_SpecimenJar_01", "Specimen jar", "sci-fi/device/specimen-jar", "specimen jar glass lab sci-fi alien ship new")
_a("SH_ContainmentPod_01", "Containment pod", "sci-fi/device/containment-pod", "containment pod capsule lab glow sci-fi alien ship new")
_a("SH_RepairTool_01", "Repair tool", "sci-fi/device/repair-tool", "repair handheld tool glow sci-fi alien ship new")
_a("SH_Scanner_01", "Alien scanner", "sci-fi/device/scanner", "scanner handheld screen glow sci-fi alien ship new")
_a("SH_Translator_01", "Translator", "sci-fi/device/translator", "translator handheld speaker glow sci-fi alien ship new")
_a("SH_HullShard_A_01", "Hull shard, flat", "sci-fi/debris/hull-shard", "wreckage shard hull crash broken sci-fi alien ship damaged")
_a("SH_HullShard_B_01", "Hull shard, upright", "sci-fi/debris/hull-shard-upright", "wreckage shard hull crash broken sci-fi alien ship damaged")
_a("SH_CableTangle_01", "Cable tangle", "sci-fi/debris/cable-tangle", "wreckage cables crash tangled sci-fi alien ship damaged")
_a("SH_ScorchedGround_01", "Scorched ground", "sci-fi/debris/scorched-ground", "crash scorch burn mark ground decal sci-fi alien ship damaged")

_a("SH_Cigar_01", "Cigar ship", "vehicles/ship/cigar", "sci-fi alien ship long cylinder craft glow new")
_a("SH_Triangle_01", "Triangle ship", "vehicles/ship/triangle", "sci-fi alien ship black triangle craft lights new")
_a("SH_EscapePod_01", "Escape pod", "vehicles/ship/escape-pod", "sci-fi alien ship small capsule pod landing legs new")
_a("SH_ProbeDrone_01", "Probe drone", "vehicles/ship/probe-drone", "sci-fi alien ship small floating scout drone new")
_a("SH_DropShip_01", "Drop ship", "vehicles/ship/drop-ship", "sci-fi alien ship transport landing craft new")
_a("SH_MIBCraft_01", "Agency craft", "vehicles/ship/agency-craft", "sci-fi ship government black agency craft new")
_a("SH_Mothership_01", "Mothership", "vehicles/ship/mothership", "sci-fi alien ship huge orbiting carrier new")
_a("SH_AbductionUfo_01", "Abduction UFO", "vehicles/ship/abduction-ufo", "sci-fi alien ship flying saucer ufo beam cyan small new")
_a("SH_GreySaucer_01", "Grey saucer shuttle", "vehicles/ship/grey-saucer", "sci-fi alien ship flying saucer ufo grey silver shuttle walk-in ramp lift legs new")
_a("SP_Earth_Day_01", "Earth by day", "space/planet/earth", "space planet earth globe world day continents clouds sky orbit blue new", "sp-earth")
_a("SP_Earth_Night_01", "Earth at night", "space/planet/earth", "space planet earth globe world night city lights clouds orbit dark new", "sp-earth")
_a("SP_Moon_01", "Moon", "space/moon/moon", "space moon lunar craters seas sky orbit grey new")
_a("SP_Telescope_Hubble_01", "Hubble space telescope", "space/craft/telescope", "space telescope hubble orbit silver panels new")
_a("SP_Telescope_Webb_01", "James Webb space telescope", "space/craft/telescope", "space telescope webb mirror gold sunshield new")
_a("SP_Probe_Voyager_01", "Voyager probe", "space/craft/probe", "space probe voyager dish boom golden record new")
_a("SP_Satellite_Sputnik_01", "Sputnik", "space/craft/satellite", "space satellite sputnik ball aerials retro new")
_a("SP_Station_01", "Space station", "space/craft/station", "space station orbit modules solar arrays new")
_a("SP_Rover_01", "Rover", "space/craft/rover", "space rover mars wheels camera collectible new")
_a(_SATELLITE, "Satellite", "space/craft/satellite", "space satellite panels dish blinking lamp new")
_a("SP_Rock_01", "Small space rock", _ASTEROID, "space rock asteroid small drifting new")
_a("SP_Rock_02", "Long space rock", _ASTEROID, "space rock asteroid craters drifting new")
_a("SP_Rock_03", "Large space rock", _ASTEROID, "space rock asteroid large craters drifting new")
_a("SP_RockCluster_01", "Rock cluster", "space/rock/cluster", "space rocks asteroid cluster drifting new")
_a("SP_Junk_Panel_01", "Broken panel", "space/junk/panel", "space junk debris bent solar panel new")
_a("SP_Junk_Bolt_01", "Lost bolt", "space/junk/bolt", "space junk debris bolt new")
_a(_TANK, "Drifting tank", "space/junk/tank", "space junk debris fuel tank new")
_a(_STAGE, "Spent rocket stage", "space/junk/rocket-stage", "space junk rocket stage booster engine new")
_a("SP_Glove_01", "Lost glove", "space/junk/glove", "space junk astronaut glove lost new")
_a(_SPACEMAN, "Waving astronaut", "space/oddity/astronaut", "space astronaut spacesuit waving floating new")
_a(_CAR, "Astronaut in a sports car", "space/oddity/car", "space astronaut red open sports car headlights new")
_a("SP_CowBubble_01", "Cow in a bubble", "space/oddity/cow", "space cow bubble floating abduction new")
_a("SP_Comet_01", "Comet", "space/rock/comet", "space comet ice tail new")
_a(_DUCK, "Rubber duck", "space/oddity/duck", "space rubber duck yellow toy floating new")
_a("GV_CrashedShip_01", "Crashed saucer", "vehicles/ship/crashed-saucer", "sci-fi alien ship saucer landed crashed walkable interior ramp grey cyan damaged")
_a("GV_ShipEgg_01", "Egg ship", "vehicles/ship/egg", "sci-fi alien ship egg gold violet landed walkable interior ramp legs new")
_a("GV_ShipFreighter_01", "Freighter ship", "vehicles/ship/freighter", "sci-fi alien ship freighter cargo containers landed walkable interior ramp legs new")
_a("GV_ShipLockers_01", "Ship lockers", "vehicles/ship-interior/lockers", "sci-fi alien ship interior locker wall new")
_a("GV_ShipPod_01", "Stasis pod", "vehicles/ship-interior/pod", "sci-fi alien ship interior stasis sleep capsule glow new")
_a("GV_ShipJars_01", "Specimen jars", "vehicles/ship-interior/jars", "sci-fi alien ship interior lab specimen jar glass cow plant new")
_a("GV_ShipConduit_01", "Cable run", "vehicles/ship-interior/conduit", "sci-fi alien ship interior cable conduit wall new")
_a("GV_ShipHoloTable_01", "Holo-map table", "vehicles/ship-interior/holo-table", "sci-fi alien ship interior hologram map table glow new")
_a("GV_ShipCouch_01", "Medical couch", "vehicles/ship-interior/couch", "sci-fi alien ship interior lab medical bed couch new")
_a("GV_ShipToolRack_01", "Ship tool rack", "vehicles/ship-interior/tool-rack", "sci-fi alien ship interior lab tools wall new")
_a("GV_ShipSampleRack_01", "Sample rack", "vehicles/ship-interior/sample-rack", "sci-fi alien ship interior lab samples wall new")
_a("GV_ShipHelm_01", "Pilot's helm", "vehicles/ship-interior/helm", "sci-fi alien ship interior bridge pilot desk chair new")
_a("GV_ShipNavScreen_01", "Nav screen", "vehicles/ship-interior/nav-screen", "sci-fi alien ship interior bridge screen star chart new")
_a("GV_ShipRadarPost_01", "Radar post", "vehicles/ship-interior/radar-post", "sci-fi alien ship interior bridge radar new")
_a("GV_ShipCrates_01", "Cargo crates", "vehicles/ship-interior/crates", "sci-fi alien ship interior cargo crates pallet new")
_a("GV_ShipDrums_01", "Cargo drums", "vehicles/ship-interior/drums", "sci-fi alien ship interior cargo drums barrels pallet new")
_a("GV_ShipBunk_01", "Ship bunk", "vehicles/ship-interior/bunk", "sci-fi alien ship interior quarters bed bunk new")
_a("GV_ShipMess_01", "Mess table", "vehicles/ship-interior/mess-table", "sci-fi alien ship interior quarters table seats new")
_a("GV_ShipConsole_01", "Ship console", "vehicles/ship-interior/console", "sci-fi alien ship interior control desk buttons glow new")
_a("GV_ShipTerminalBank_01", "Bank terminal", "vehicles/ship-interior/terminal-bank", "sci-fi alien ship interior terminal green screen ledger new")
_a("GV_ShipTerminalLaunch_01", "Launch terminal", "vehicles/ship-interior/terminal-launch", "sci-fi alien ship interior terminal red screen lever warning new")
# animals
_a("GN_Cow_faceted_01", "Cow", "animals/farm/cow", "rural farm livestock black white animal quadruped")
_a("GN_Horse_faceted_01", "Horse", "animals/farm/horse", "rural farm livestock brown animal quadruped")
_a("GN_Sheep_faceted_01", "Sheep", "animals/farm/sheep", "rural farm livestock white wool animal quadruped")
_a("GN_Pig_faceted_01", "Pig", "animals/farm/pig", "rural farm livestock pink animal quadruped")
_a("GN_Goat_faceted_01", "Goat", "animals/farm/goat", "rural farm livestock horns animal quadruped")
_a("GN_ChickenHen_faceted_01", "Hen", "animals/farm/hen", "rural farm poultry bird chicken animal")
_a("GN_TurkeyTom_faceted_01", "Turkey, tom", "animals/farm/turkey", "rural farm wild poultry bird turkey tom gobbler fan display brown animal", "turkey")
_a("GN_TurkeyHen_faceted_01", "Turkey, hen", "animals/farm/turkey", "rural farm wild poultry bird turkey hen brown animal", "turkey")
_a("GN_DogCollie_faceted_01", "Dog, collie", DOG_TYPE, "rural farm pet dog animal quadruped collie", "collie")
_a("GN_DogCollieMerle_faceted_01", "Dog, collie, blue merle", DOG_TYPE, "rural farm pet dog animal quadruped collie merle grey blotched", "collie")
_a("GN_DogCollieBrindle_faceted_01", "Dog, collie, brindle", DOG_TYPE, "rural farm pet dog animal quadruped collie brindle striped", "collie")
_a("GN_DogHusky_faceted_01", "Dog, husky", DOG_TYPE, "pet dog animal quadruped husky grey white")
_a("GN_DogRetriever_faceted_01", "Dog, golden retriever", DOG_TYPE, "pet dog animal quadruped retriever golden yellow")
_a("GN_DogShepherd_faceted_01", "Dog, German shepherd", DOG_TYPE, "pet dog animal quadruped shepherd police guard black tan")
_a("GN_DogBeagle_faceted_01", "Dog, beagle", DOG_TYPE, "pet dog animal quadruped beagle hound tricolour tan black white")
_a("GN_DogBulldog_faceted_01", "Dog, bulldog", DOG_TYPE, "pet dog animal quadruped bulldog white fawn")
_a("GN_DogDachshund_faceted_01", "Dog, dachshund", DOG_TYPE, "pet dog animal quadruped dachshund sausage-dog brown small")
_a("GN_DogStray_faceted_01", "Dog, stray", DOG_TYPE, "dog animal quadruped stray mongrel mutt tan brown rural urban")
_a("GN_CatTabby_faceted_01", "Cat, tabby", CAT_TYPE, "pet cat animal quadruped tabby orange grey black", "cat")
_a("GN_CatTuxedo_faceted_01", "Cat, tuxedo", CAT_TYPE, "pet cat animal quadruped tuxedo black white", "cat")
_a("GN_CatCalico_faceted_01", "Cat, calico", CAT_TYPE, "pet cat animal quadruped calico orange black white", "cat")
_a("GN_CatSiamese_faceted_01", "Cat, Siamese", CAT_TYPE, "pet cat animal quadruped siamese cream brown points", "cat")
_a("GN_CatKitten_faceted_01", "Kitten", CAT_TYPE, "pet cat animal quadruped kitten young small cream tabby")
_a("GN_CatOrange_faceted_01", "Cat, orange", CAT_TYPE, "pet cat animal quadruped orange ginger cream", "cat")
_a("GN_CatBlack_faceted_01", "Cat, black", CAT_TYPE, "pet cat animal quadruped black yellow-eyes", "cat")
_a("GN_CatGrey_faceted_01", "Cat, gray", CAT_TYPE, "pet cat animal quadruped gray grey blue russian-blue", "cat")
_a("GN_Hamster_01", "Hamster", "animals/pet/hamster", "pet hamster syrian golden rodent small science classroom cage animal quadruped")
_a("GN_Raccoon_faceted_01", "Raccoon", "animals/wild/raccoon", "wild woodland suburban raccoon mask grey ringed-tail animal quadruped")
_a("GN_Opossum_faceted_01", "Opossum", "animals/wild/opossum", "wild woodland suburban opossum possum grey white pink animal quadruped")
_a("GN_Skunk_faceted_01", "Skunk", "animals/wild/skunk", "wild woodland suburban skunk black white striped animal quadruped")
_a("GN_Fox_faceted_01", "Red fox", "animals/wild/fox", "wild woodland rural fox red orange animal quadruped")
_a("GN_DeerDoe_faceted_01", "White-tailed deer, doe", DEER_TYPE, "wild woodland rural deer doe tan animal quadruped", "deer")
_a("GN_DeerBuck_faceted_01", "White-tailed deer, buck", DEER_TYPE, "wild woodland rural deer buck stag antlers tan animal quadruped", "deer")
_a("GN_DeerFawn_faceted_01", "White-tailed deer, fawn", DEER_TYPE, "wild woodland rural deer fawn young spotted small tan animal quadruped", "deer")
_a("GN_Bear_faceted_01", "Black bear", "animals/wild/bear", "wild woodland mountain bear black big animal quadruped")
# insects (rigged for the browser: wings, legs and antennae move; real size in millimetres)
_a("GN_Ladybug_01", "Ladybug", "animals/insect/ladybug", "wild garden insect bug beetle red tiny")
_a("GN_Beetle_01", "Beetle", "animals/insect/beetle", "wild garden insect bug green tiny")
_a("GN_Firefly_01", "Firefly", "animals/insect/firefly", "wild night insect bug glow lightning-bug tiny")
_a("GN_Honeybee_01", "Honeybee", "animals/insect/bee", "wild garden farm insect bug bee yellow flying tiny")
_a("GN_Butterfly_01", "Butterfly", "animals/insect/butterfly", "wild garden insect blue flying wings")
_a("GN_Moth_01", "Moth", "animals/insect/moth", "wild night insect grey flying wings")
_a("GN_Dragonfly_01", "Dragonfly", "animals/insect/dragonfly", "wild pond insect teal flying wings")
_a("GN_Ant_01", "Ant", "animals/insect/ant", "wild garden insect bug black tiny")
_a("GN_Grasshopper_01", "Grasshopper", "animals/insect/grasshopper", "wild field rural insect bug green hopper")
_a("GN_Caterpillar_01", "Caterpillar", "animals/insect/caterpillar", "wild garden insect bug green larva")
_a("GN_Spider_01", "Spider", "animals/arachnid/spider", "wild cellar barn bug arachnid brown eight-legs spider")
_a("GN_StinkBug_01", "Stink bug", "animals/insect/stink-bug", INSECT_BROWN_TAGS)
_a("GN_Housefly_01", "Housefly", "animals/insect/fly", "wild house insect bug fly grey tiny flying")
_a("GN_Mosquito_01", "Mosquito", "animals/insect/mosquito", "wild insect bug mosquito grey tiny flying")
_a("GN_Wasp_01", "Wasp", "animals/insect/wasp", "wild garden insect bug yellow black tiny flying")
_a("GN_Cockroach_01", "Cockroach", "animals/insect/cockroach", "wild house insect bug brown")
_a("GN_Cricket_01", "Cricket", "animals/insect/cricket", INSECT_BROWN_TAGS)
_a("GN_Mantis_01", "Praying mantis", "animals/insect/mantis", "wild garden insect bug green")
_a("GN_Earwig_01", "Earwig", "animals/insect/earwig", INSECT_BROWN_TAGS)
_a("GN_Aphid_01", "Aphid", "animals/insect/aphid", "wild garden insect bug green tiny")
_a("GN_Weevil_01", "Weevil", "animals/insect/weevil", INSECT_BROWN_TAGS)
_a("GN_StagBeetle_01", "Stag beetle", "animals/insect/stag-beetle", "wild garden insect bug beetle brown black")
_a("GN_Scarab_01", "Scarab beetle", "animals/insect/scarab", "wild garden insect bug beetle black")
_a("GN_Scorpion_01", "Scorpion", "animals/arachnid/scorpion", "wild desert arachnid tan stinging bug eight-legs")
_a("GN_WolfSpider_01", "Wolf spider", "animals/arachnid/wolf-spider", "wild garden arachnid spider brown bug eight-legs")
_a("GN_OrbWeaver_01", "Orb-weaver spider", "animals/arachnid/orb-weaver", "wild garden arachnid spider brown orange bug eight-legs")
_a("GN_JumpingSpider_01", "Jumping spider", "animals/arachnid/jumping-spider", "wild garden arachnid spider black tiny bug eight-legs")
# sports: balls, nets and goals, equipment
_a("GS_Basketball_01", "Basketball", "sports/ball/basketball", "basketball orange new gym court playground")
_a("GS_Soccerball_01", "Soccer ball", "sports/ball/soccer-ball", "soccer football white black new field")
_a("GS_Baseball_01", "Baseball", "sports/ball/baseball", "baseball white red new field diamond")
_a("GS_TennisBall_01", "Tennis ball", "sports/ball/tennis-ball", "tennis yellow new court")
_a("GS_Football_01", "American football", "sports/ball/american-football", "football brown leather new field")
_a("GS_Volleyball_01", "Volleyball", "sports/ball/volleyball", "volleyball yellow blue new court beach")
_a("GS_GolfBall_01", "Golf ball", "sports/ball/golf-ball", "golf white new course tiny")
_a("GS_BowlingBall_01", "Bowling ball", "sports/ball/bowling-ball", "bowling purple new alley holes")
_a("GS_HockeyPuck_01", "Hockey puck", "sports/ball/hockey-puck", "hockey black new ice rink")
_a("GS_BasketballHoop_01", "Basketball hoop", "sports/net/basketball-hoop", "basketball hoop backboard rim new driveway court")
_a("GS_SoccerGoal_01", "Soccer goal", "sports/net/soccer-goal", "soccer football goal net new field")
_a("GS_HockeyGoal_01", "Hockey goal", "sports/net/hockey-goal", "hockey goal net red new rink")
_a("GS_TennisNet_01", "Tennis net", "sports/net/tennis-net", "tennis net posts new court")
_a("GS_VolleyballNet_01", "Volleyball net", "sports/net/volleyball-net", "volleyball net posts new court beach")
_a("GS_BaseballBat_Metal_01", "Baseball bat", "sports/equipment/baseball-bat", "baseball bat metal blue new field")
_a("GS_BaseballGlove_01", "Baseball glove", "sports/equipment/baseball-glove", "baseball glove leather brown new field")
_a("GS_HomePlate_01", "Home plate", "sports/equipment/home-plate", "baseball plate white new field diamond")
_a("GS_BaseballBase_01", "Base", "sports/equipment/base", "baseball base white new field diamond")
_a("GS_TennisRacket_01", "Tennis racket", "sports/equipment/tennis-racket", "tennis racket strings new court")
_a("GS_HockeyStick_01", "Hockey stick", "sports/equipment/hockey-stick", "hockey stick black new rink")
_a("GS_GolfClub_01", "Golf club", "sports/equipment/golf-club", "golf club driver new course")
_a("GS_FootballHelmet_01", "Football helmet", "sports/equipment/helmet", "football helmet blue new field protective")
_a("GS_Skateboard_01", "Skateboard", "sports/equipment/skateboard", "skateboard red wheels new street")
_a("GS_Dumbbell_01", "Dumbbell", "sports/equipment/dumbbell", "gym weights dumbbell black new fitness")
_a("GS_TrainingCone_01", "Training cone", "sports/equipment/cone", "cone orange training new field")
_a("GS_Frisbee_01", "Frisbee", "sports/equipment/frisbee", "frisbee disc blue new park")
# office: desks, a chair, the cubicle kit (1.5 m module), equipment
_a("GO_Desk_Wood_01", "Desk, wood", "furniture/office/desk", "office wood laminate new drawers pedestal", "office-desk")
_a("GO_Desk_Steel_01", "Desk, steel", "furniture/office/desk", "office steel grey black new drawers pedestal retro", "office-desk")
_a("GO_Desk_L_01", "Desk, corner", "furniture/office/corner-desk", "office modern white steel new")
_a("GO_ConferenceTable_01", "Conference table", "furniture/office/conference-table", "office meeting large laminate new")
_a("GO_Chair_Office_01", "Office chair", "furniture/office/chair", "office swivel casters seat new")
_a("GO_FilingCabinet_01", "Filing cabinet", "furniture/office/filing-cabinet", "office steel grey drawers storage new")
_a("GO_Whiteboard_Stand_01", "Whiteboard on stand", "furniture/office/whiteboard", "office meeting board wheels new")
_a("GO_Cubicle_Panel_Low_01", "Cubicle panel, low", CUBICLE_PANEL_TYPE, "office cubicle partition modular fabric new", "cubicle-panel")
_a("GO_Cubicle_Panel_High_01", "Cubicle panel, high", CUBICLE_PANEL_TYPE, "office cubicle partition modular fabric new", "cubicle-panel")
_a("GO_Cubicle_Panel_Glass_01", "Cubicle panel, glass top", CUBICLE_PANEL_TYPE, "office cubicle partition modular glass new", "cubicle-panel")
_a("GO_Cubicle_Worksurface_01", "Cubicle worksurface", "furniture/cubicle/worksurface", "office cubicle desk modular corner new")
_a("GO_Cubicle_OverheadBin_01", "Cubicle overhead bin", "furniture/cubicle/overhead-bin", "office cubicle storage modular flap new")
_a("GO_Cubicle_Pod_01", "Cubicle, assembled", "furniture/cubicle/pod", "office cubicle desk partition drawers new")
_a("GO_Copier_01", "Copier", "appliances/office/copier", "office copier printer scanner trays lid new")
_a("GO_Printer_Desktop_01", "Desktop printer", "appliances/office/printer", "office printer laser tray cover new")
_a("GO_WaterCooler_01", "Water cooler", "appliances/office/water-cooler", "office water jug taps cabinet new")
_a("GO_Shredder_01", "Paper shredder", "appliances/office/shredder", "office paper bin black new")
# the other shapes of the Reptilian wear the same five paints, each part by the area of the hide it is (art/scripts/reptilian_shapes.py has the swatches).
# The areas in order: back, flank, band, belly, belly line, horn, horn tip, claw, eye, then a frill's or crest's skin, its second shade, ribs and back
_HIDE = ("back", "flank", "band", "belly", "line", "horn", "tip", "claw", "eye", "frill", "frill2", "rib", "under")
_HIDES = {
    "Forest": "#3F5F46 #6F7F4A #4A3322 #D9C9A8 #B79A6A #7A7064 #E8DDBE #E8DDBE #E0B83A #D9A441 #B0552F #2F3F2A #B79A6A",
    "Desert sand": "#A87F52 #C6A270 #6E4A30 #EBDDB9 #C9AE7E #7E654A #EFE6CC #EFE6CC #C2641C #D9823A #9A4A30 #6E4A30 #C9AE7E",
    "River gray-green": "#47564F #6C7D70 #27312C #C4C6A8 #989C80 #53564E #C9C5AE #C9C5AE #C8AE34 #B9A23E #4F7A6A #27312C #989C80",
    "Black with red bands": "#1F1D20 #36302F #B23A2C #8C6456 #5E403A #2C2729 #B9AC98 #B9AC98 #E69A24 #C2402F #E07A2C #141214 #7A2A22",
    "Pale cave": "#D5C3B8 #E5D5CA #B98F8A #F3E8DE #D8C0B4 #C3B0A0 #F4EDDF #F4EDDF #94302A #E8B8B0 #C98A8A #A87A76 #F0DAD2",
}


def _reptile(back, band, belly, own, eye):
    """A PAINTS entry of one shape, from its swatches: the back and sides, the bands, then `belly` and `own` ({part: {area: swatch}}: what the shape names
    for itself, as a frill or its horns) and the eyes. Every paint colors all the areas."""
    parts = {"Back and sides": {"back": back[0], "flank": back[1]}, "Bands": {"band": band}, **belly, **own, "Eyes": {"eye": eye}}
    presets = {}
    for name, row in _HIDES.items():
        hide = dict(zip(_HIDE, row.split()))
        also = {swatch: hide[area] for areas in parts.values() for area, swatch in list(areas.items())[1:]}
        presets[name] = ([hide[next(iter(areas))] for areas in parts.values()], also)
    swatches = {part: tuple(areas.values()) if len(areas) > 1 else next(iter(areas.values())) for part, areas in parts.items()}
    return _coat_paints(AS_BUILT, swatches, presets)


def _belly(plates, lines=None):
    """The belly and its lines as two parts, or as one where the shape needs the sixth part for something else."""
    if lines:
        return {"Belly": {"belly": plates[0]}, "Belly lines": {"line": lines}}
    return {"Belly": {"belly": plates[0], "line": plates[1]}}


PAINTS.update({
    "GP_Reptilian_02": _reptile(("rust_dark", "fabric_brown"), "hair_black", _belly(("tan",), "teddy"),
                                {"Plates and claws": {"horn": "wood_grey", "tip": "stucco", "claw": "horn_cream"}}, "food_orange"),
    "GP_Reptilian_03": _reptile(("fabric_mustard", "straw"), "wood_dark", _belly(("enamel_cream", "dough")),
                                {"Crest": {"frill": "barn_red"}, "Claws": {"claw": "hair_black"}}, "cloth_red"),
    "GP_Reptilian_04": _reptile(("bark", "brown_coat"), "hair_black", _belly(("dough", "crust")),
                                {"Frill": {"frill": "food_orange", "frill2": "cloth_red", "rib": "wood_dark", "under": "fabric_mustard"},
                                 HORNS_AND_CLAWS: {"horn": "dead_wood", "tip": "horn_cream"}}, "paint_yellow"),
    "GP_Reptilian_05": _reptile(("wood_grey", "fur_grey"), "grey_suit", _belly(("hair_grey",), "concrete"),
                                {HORNS_AND_CLAWS: {"horn": "horn_cream", "tip": "wood_dark", "claw": "dead_wood"}}, "gold"),
    "GP_Reptilian_06": _reptile(("plant_green", "corn_leaf"), "hair_black", _belly(("lamp_shade",), "corn_green"),
                                {HORNS_AND_CLAWS: {"horn": "horn_cream", "tip": "rubber"}}, "food_orange"),
    "GP_Reptilian_07": _reptile(("navy", "fabric_blue"), "book_blue", _belly(("siding_grey",), "fabric_grey"), {"Claws": {"claw": "rubber"}}, "gold"),
})

_a("GO_Wastebasket_01", "Wastebasket", "furniture/office/wastebasket", "office bin trash paper new")
_a("GO_Workstation_01", "Monitor and keyboard", "decor/electronics/computer", "office computer monitor keyboard mouse screen new")
_a("GO_Phone_01", "Desk phone", "decor/electronics/phone", "office telephone handset keypad new")
# people
_a("GP_Farmer_01", "Farmer", "people/civilian/farmer", "rural farm adult man cap beard flannel human")
_a("GP_FarmerKid_01", "Farmer's kid", "people/civilian/kid", "rural farm child kid human")
_a("GP_Waitress_01", "Waitress", "people/civilian/waitress", "diner retro adult woman red human")
_a("GP_Sheriff_01", "Sheriff", "people/law/sheriff", "rural law enforcement adult uniform tan hat human")
_a("GP_Grey_01", "Grey alien", "people/alien/grey", "sci-fi alien grey humanoid", "grey-alien")
_a("GP_FarmerSpouse_01", "Farmer's spouse", "people/civilian/spouse", "rural farm adult woman dress long-hair human")
_a("GP_Grandparent_01", "Grandparent", "people/civilian/grandparent", "rural farm elder fedora cardigan grey human")
_a("GP_Worker_01", "Worker", "people/civilian/worker", "town industrial adult man hard-hat hi-vis vest human")
_a("GP_Deputy_01", "Deputy", "people/law/deputy", "rural law enforcement adult man uniform tan badge human")
_a("GP_FbiAgent_01", "FBI agent, man", "people/law/fbi-agent", "urban government adult man suit tie navy human", "fbi-agent")
_a("GP_FbiAgentF_01", "FBI agent, woman", "people/law/fbi-agent", "urban government adult woman suit tie navy human", "fbi-agent")
_a("GP_Mib_01", "Man in Black", "people/law/mib", "urban government adult man suit tie black sunglasses conspiracy human")
_a("GP_Nordic_01", "Nordic alien", NORDIC_TYPE, "sci-fi alien tall pale blond long-hair suit humanoid", "nordic")
_a("GP_Nordic_02", "Nordic alien, pilot", NORDIC_TYPE, "sci-fi alien tall humanoid woman pilot suit long-hair cream", "nordic")
_a("GP_Nordic_03", "Nordic alien, envoy", NORDIC_TYPE, "sci-fi alien tall humanoid man envoy coat uniform platinum dark-skin", "nordic")
_a("GP_Nordic_04", "Nordic alien, elder", NORDIC_TYPE, "sci-fi alien tall humanoid woman elder robe mantle white-hair old", "nordic")
_a("GP_Nordic_05", "Nordic alien, scout", NORDIC_TYPE, "sci-fi alien tall humanoid woman scout cloak braid copper traveler", "nordic")
_a("GP_Nordic_06", "Nordic alien, guard", NORDIC_TYPE, "sci-fi alien tall humanoid man guard armor cropped black-hair", "nordic")
_a("GP_Nordic_07", "Nordic alien, robed one", NORDIC_TYPE, "sci-fi alien tall humanoid man robe gown gold blond", "nordic")
_a("GP_Nordic_08", "Nordic alien, captain", NORDIC_TYPE, "sci-fi alien tall humanoid man captain uniform cape golden", "nordic")
_a("GP_Nordic_09", "Nordic alien, healer", NORDIC_TYPE, "sci-fi alien tall humanoid woman healer coat medic bob", "nordic")
_a("GP_Shadow_01", "Shadow entity", "people/alien/shadow", "sci-fi alien tall dark glow horror humanoid", "shadow-entity")
_a("GP_Reptilian_01", "Reptilian alien", REPTILIAN_TYPE, "sci-fi alien green scaled tail horns lizard humanoid", "reptilian")
_a("GP_Reptilian_02", "Reptilian alien, heavy", REPTILIAN_TYPE, "sci-fi alien scaled tail lizard humanoid heavy broad armor plates spikes", "reptilian")
_a("GP_Reptilian_03", "Reptilian alien, slim", REPTILIAN_TYPE, "sci-fi alien scaled tail lizard humanoid slim long snout crest", "reptilian")
_a("GP_Reptilian_04", "Reptilian alien, frilled", REPTILIAN_TYPE, "sci-fi alien scaled tail lizard humanoid frill horns", "reptilian")
_a("GP_Reptilian_05", "Reptilian alien, elder", REPTILIAN_TYPE, "sci-fi alien scaled tail lizard humanoid elder old curled horns scars", "reptilian")
_a("GP_Reptilian_06", "Reptilian alien, young scout", REPTILIAN_TYPE, "sci-fi alien scaled tail lizard humanoid young small child scout", "reptilian")
_a("GP_Reptilian_07", "Reptilian alien, smooth", REPTILIAN_TYPE, "sci-fi alien scaled lizard humanoid smooth disguise hornless tailless", "reptilian")
# appliances and storage that open
_a("GI_Fridge_01", "Fridge, two-door", FRIDGE_TYPE, "classic kitchen white new cold two-door freezer-top", "fridge")
_a("GI_Fridge_Modern_01", "Fridge, French door", FRIDGE_TYPE, "modern kitchen steel new cold french-door bottom-freezer drawer", "fridge")
_a("GI_Fridge_Dispenser_01", "Fridge, ice and water dispenser", FRIDGE_TYPE, "modern kitchen steel new cold french-door bottom-freezer drawer ice water dispenser", "fridge")
_a("GI_Fridge_Retro_01", "Fridge, retro", FRIDGE_TYPE, "retro kitchen cream rounded new cold single-door", "fridge")
_a("GI_Fridge_Damaged_01", "Fridge, rusty", FRIDGE_TYPE, "kitchen rusty damaged abandoned cold", "fridge")
_a("GI_Microwave_01", "Microwave", "appliances/kitchen/microwave", "classic kitchen new")
_a("GI_Wardrobe_01", "Wardrobe", "furniture/storage/wardrobe", "classic bedroom wood new", "wardrobe")
_a("GI_Wardrobe_Damaged_01", "Wardrobe, ruined", "furniture/storage/wardrobe", "bedroom wood damaged abandoned", "wardrobe")
_a("GI_Dresser_01", "Dresser", "furniture/storage/dresser", "classic bedroom wood new drawers")
_a("GI_Chest_01", "Chest", "furniture/storage/chest", "classic wood new lid trunk")
_a("GI_Locker_01", "Locker", "furniture/storage/locker", "classic metal new school gym")
_a("GI_Toolbox_01", "Toolbox", "farm/tools/toolbox", "rural workshop red metal new lid")
_a("GI_Mailbox_01", "Mailbox", "farm/structures/mailbox", "rural outdoor post new flap")
# furniture and decor in their styles
_a("GH_Sofa_Modern_01", "Sofa, modern", SOFA_TYPE, "modern living-room grey new", "sofa")
_a("GH_Sofa_Retro_01", "Sofa, retro", SOFA_TYPE, "retro living-room tufted new", "sofa")
_a("GH_Sofa_Damaged_01", "Sofa, slashed", SOFA_TYPE, "living-room damaged abandoned", "sofa")
_a("GH_Armchair_Retro_01", "Armchair, retro", "furniture/seating/armchair", "retro living-room new")
_a("GH_Bed_Double_Modern_01", "Double bed, modern", "furniture/bedroom/bed", "modern bedroom new")
_a("GH_Bookcase_Modern_01", "Bookcase, modern", "furniture/storage/bookcase", "modern living-room shelves books new")
_a("GD_TV_Flat_Modern_01", "Flat-screen TV", "decor/electronics/tv", "modern living-room screen electronics new")
_a("GD_TableLamp_Retro_01", "Table lamp, retro", "decor/lighting/lamp", "retro lamp light new")
_a("GD_NeonSign_01", "Neon sign", "decor/lighting/neon-sign", "retro diner glow light red cyan new")
_a("GD_Clock_Wall_Retro_01", "Wall clock, retro", "decor/wall/clock", "retro wall time new")
_a("GD_PottedPlant_01", "Potted plant", "decor/plants/potted-plant", "plant green terracotta new")
# food
_a("FD_Apple_01", "Apple", "food/produce/apple", "fruit red fresh")
_a("FD_BananaBunch_01", "Bananas, bunch", "food/produce/banana", "fruit yellow bunch hand fresh")
_a("FD_Lemon_01", "Lemon", "food/produce/lemon", "fruit yellow citrus fresh")
_a("FD_Pear_01", "Pear", "food/produce/pear", "fruit green fresh")
_a("FD_Grapes_01", "Grapes", "food/produce/grapes", "fruit green bunch fresh")
_a("FD_Strawberry_01", "Strawberry", "food/produce/strawberry", "fruit red berry fresh")
_a("FD_BreadLoaf_01", "Loaf of bread", "food/bakery/bread", "baked fresh brown")
_a("FD_Pie_01", "Pie", "food/bakery/pie", "baked dessert fresh")
_a("FD_Hamburger_01", "Hamburger", "food/prepared/hamburger", "fast-food diner fresh")
_a("FD_SodaCan_Red_01", "Soda can", "food/drinks/soda-can", "drink soda can red metal new")
_a("FD_BeerCan_01", "Beer can", "food/drinks/beer-can", "drink beer can metal new")
_a("FD_BeerBottle_01", "Beer bottle", "food/drinks/beer-bottle", "drink beer bottle glass brown new")
_a("FD_WaterBottle_01", "Water bottle", "food/drinks/water-bottle", "drink water bottle plastic new")
_a("FD_WineBottle_01", "Wine bottle", "food/drinks/wine-bottle", "drink wine bottle glass green new")
_a("FD_WhiskeyBottle_01", "Whiskey bottle", "food/drinks/whiskey-bottle", "drink whiskey bottle glass brown new")
_a("FD_CoffeeCan_01", "Coffee can", "food/drinks/coffee-can", "coffee can metal red new")
_a("FD_Can_Soup_01", "Can of soup", "food/canned/soup", "canned soup can metal red new")
_a("FD_Can_Beans_01", "Can of beans", "food/canned/beans", "canned beans can metal new")
_a("FD_Jar_Pickles_01", "Jar of pickles", "food/canned/pickles", "canned pickles jar glass green new")
_a("FD_Jar_Jam_01", "Jar of jam", "food/canned/jam", "canned jam jar glass red new")
_a("FD_Ketchup_01", "Ketchup", "food/canned/ketchup", "condiment ketchup bottle red diner new")
_a("FD_Mustard_01", "Mustard", "food/canned/mustard", "condiment mustard bottle yellow diner new")
_a("FD_PeanutButter_01", PEANUT_BUTTER_NAME, "food/canned/peanut-butter", "canned peanut butter jar brown new")
_a("FD_CerealBox_01", "Cereal box", CEREAL_TYPE, "boxed cereal breakfast new")
_a("FD_PastaBox_01", "Pasta box", "food/boxed/pasta", "boxed pasta new")
_a("FD_CrackerBox_01", "Cracker box", "food/boxed/crackers", "boxed crackers snack new")
_a("FD_FlourSack_01", "Flour sack", "food/boxed/flour", "sack flour baking new")
_a("FD_SugarBag_01", "Sugar bag", "food/boxed/sugar", "bag sugar baking new")
_a("FD_ChipsBag_01", "Bag of chips", "food/boxed/chips", "bag chips snack new")
_a("FD_CandyBar_01", "Candy bar", "food/boxed/candy-bar", "candy bar sweet snack new")
_a("FD_DogBone_01", "Dog bone", "food/pet/dog-bone", "pet dog treat bone new")
_a("FD_CatFoodTin_01", "Cat food tin", "food/pet/cat-food", "pet cat tin new")
_a("FD_HayFlake_01", "Hay flake", "farm/feed/hay", "hay feed rural new")
_a("FD_SeedBag_01", "Seed bag", "food/pet/seed", "pet bird seed bag new")
_a("FD_Shirt_Hanger_01", "Shirt on a hanger", "clothing/garments/shirt", "clothes shirt hanger new")
_a("FD_Jacket_Hanger_01", "Jacket on a hanger", "clothing/garments/jacket", "clothes jacket hanger new")
_a("FD_Dress_Hanger_01", "Dress on a hanger", "clothing/garments/dress", "clothes dress hanger new")
_a("FD_Pants_Folded_01", "Stack of folded pants", "clothing/garments/pants", "clothes pants folded stack new")
_a("FD_Towel_Folded_01", "Stack of folded towels", "clothing/linen/towel", "towel folded stack bathroom new")
_a("FD_Shoes_Pair_01", "Pair of shoes", "clothing/footwear/shoes", "clothes shoes pair new")
_a("FD_Scarf_01", "Scarf", "clothing/accessories/scarf", "clothes scarf red new")
_a("FD_Orange_01", "Orange", "food/produce/orange", "fruit orange citrus fresh")
_a("FD_Banana_01", "Banana", "food/produce/banana", "fruit yellow single fresh")
_a("FD_Carrot_01", "Carrot", "food/produce/carrot", "vegetable orange root fresh")
_a("FD_Tomato_01", "Tomato", "food/produce/tomato", "vegetable fruit red fresh")
_a("FD_Potato_01", "Potato", "food/produce/potato", "vegetable brown root fresh")
_a("FD_Onion_01", "Onion", "food/produce/onion", "vegetable root fresh")
_a("FD_Corn_01", "Corn on the cob", "food/produce/corn", "vegetable yellow cob rural fresh")
_a("FD_Lettuce_01", "Lettuce", "food/produce/lettuce", "vegetable green salad fresh")
_a("FD_Cabbage_01", "Cabbage", "food/produce/cabbage", "vegetable green fresh")
_a("FD_Pumpkin_01", "Pumpkin", "food/produce/pumpkin", "vegetable orange rural fresh")
_a("FD_Watermelon_01", "Watermelon", WATERMELON_TYPE, "fruit green large fresh")
_a("FD_Baguette_01", "Baguette", "food/bakery/baguette", "baked bread fresh brown")
_a("FD_Cake_01", "Cake", "food/bakery/cake", "baked dessert fresh")
_a("FD_Donut_01", "Donut", DONUT_TYPE, DONUT_TAGS)
_a("FD_CookieJar_01", "Cookie jar", "food/bakery/cookie-jar", "baked cookies jar fresh")
_a("FD_MilkCarton_01", "Milk carton", "food/dairy/milk-carton", "dairy milk white fresh")
_a("FD_MilkBottle_01", "Milk bottle", "food/dairy/milk-bottle", "dairy milk glass white fresh")
_a("FD_EggCarton_01", "Egg carton", "food/dairy/egg-carton", "dairy eggs carton fresh")
_a("FD_CheeseWedge_01", "Cheese wedge", "food/dairy/cheese", "dairy cheese yellow fresh")
_a("FD_Butter_01", "Butter", "food/dairy/butter", "dairy yellow fresh")
_a("FD_JuiceBox_01", "Juice box", "food/drinks/juice-box", "drink juice carton fresh")
_a("FD_Steak_01", "Steak", "food/prepared/steak", "meat red fresh")
_a("FD_Sausages_01", "Sausages", "food/prepared/sausages", "meat brown fresh")
_a("FD_Drumstick_01", "Drumstick", "food/prepared/drumstick", "meat chicken brown fresh")
_a("FD_TurkeyRoast_01", "Roast turkey", "food/prepared/turkey-roast", "meat turkey roast brown fresh")
_a("FD_Fish_01", "Fish", "food/prepared/fish", "fish grey fresh")
_a("FD_HotDog_01", "Hot dog", "food/prepared/hot-dog", "fast-food diner fresh")
_a("FD_PizzaBox_01", "Pizza box", "food/prepared/pizza-box", "fast-food box takeout fresh")
_a("FD_Sandwich_01", "Sandwich", "food/prepared/sandwich", "bread lunch fresh")
_a("FD_TVDinner_01", "TV dinner", "food/prepared/tv-dinner", "frozen meal tray fresh")
_a("FD_Donut_Filled_01", "Filled donut", DONUT_TYPE, DONUT_TAGS)
_a("FD_LongJohn_01", "Long John", DONUT_TYPE, DONUT_TAGS)
_a("FD_Twist_01", "Twist donut", DONUT_TYPE, DONUT_TAGS)
_a("FD_Cruller_01", "Cruller", DONUT_TYPE, DONUT_TAGS)
_a("FD_DonutHoles_01", "Donut holes", DONUT_TYPE, DONUT_TAGS)
_a("FD_DonutBox_01", "Box of a dozen donuts", DONUT_TYPE, "baked dessert box fresh diner")
_a("FD_Croissant_01", "Croissant", "food/bakery/croissant", "baked breakfast fresh")
_a("FD_ChocolateCroissant_01", "Chocolate croissant", "food/bakery/croissant", "baked breakfast chocolate fresh")
_a("FD_CerealBowl_01", "Bowl of cereal", CEREAL_TYPE, "cereal breakfast bowl milk fresh")
_a("FD_CerealPieces_01", "Loose cereal", CEREAL_TYPE, "cereal breakfast pieces fresh")
_a("FD_CerealBag_01", "Bag of cereal", CEREAL_TYPE, "cereal breakfast bag new")
_a("FD_Apple_Cut_01", "Cut apple", "food/produce/apple", "fruit cut fresh")
_a("FD_Orange_Cut_01", "Cut orange", "food/produce/orange", "fruit citrus cut fresh")
_a("FD_Lemon_Cut_01", "Cut lemon", "food/produce/lemon", "fruit citrus cut fresh")
_a("FD_WatermelonSlice_01", "Watermelon slices", WATERMELON_TYPE, "fruit cut slice fresh")
_a("FD_BellPepper_01", "Bell pepper", "food/produce/pepper", "vegetable pepper fresh")
_a("FD_ChiliPepper_01", "Chili peppers", "food/produce/pepper", "vegetable spicy fresh")
_a("FD_Fries_01", "Fries", FRIES_TYPE, "fast-food diner fries fresh")
_a("FD_BreadSlices_01", "Sliced bread", "food/bakery/bread", "baked bread sliced fresh")
_a("FD_Watermelon_Cut_01", "Half a watermelon", WATERMELON_TYPE, "fruit cut half fresh")
_a("FD_Fries_Tray_01", "Tray of loaded fries", FRIES_TYPE, "fast-food takeout tray fresh")
_a("FD_Fries_Plate_01", "Plate of fries", FRIES_TYPE, "diner plate fresh")
_a("FD_Fries_Clamshell_01", "Box of takeaway fries", FRIES_TYPE, "fast-food takeout box fresh")
# farm
_a("GT_Barrel_01", "Barrel", "farm/props/barrel", "rural wood container new")
_a("GT_Wheelbarrow_01", "Wheelbarrow", "farm/tools/wheelbarrow", "rural tool new")
_a("GT_HayBale_Round_01", "Round hay bale", "farm/props/hay-bale", "rural hay yellow new")
_a("GT_Rake_01", "Rake", "tools/garden/rake", "rake garden steel wood new farm rural")
_a("GT_Shovel_01", "Shovel", "tools/garden/shovel", "shovel garden steel wood new farm rural")
_a("GT_Pitchfork_01", "Pitchfork", "tools/garden/pitchfork", "pitchfork hay steel wood new farm rural")
_a("GT_Crate_01", "Wooden crate", "farm/props/crate", "crate wood storage new farm rural")
_a("GT_MilkCan_01", "Milk can", "farm/props/milk-can", "milk can metal dairy new farm rural")
_a("GT_HayBale_Square_01", "Square hay bale", "farm/props/hay-bale-square", "hay bale square yellow new farm rural")
_a("GT_Jerrycan_01", "Jerrycan", "farm/props/jerrycan", "jerrycan fuel red metal new farm garage")
_a("GT_FeedSack_01", "Feed sack", "farm/props/feed-sack", "feed sack grain cream new farm rural")
_a("GT_Stool_01", "Stool", "farm/props/stool", "stool wood four-legged new farm rural")
_a("GT_FirewoodStack_01", "Firewood stack", "farm/props/firewood-stack", "firewood stack wood new farm cabin")
_a("GT_FirewoodStack_Triangle_01", "Firewood stack, triangular", "farm/props/firewood-stack-triangle", "firewood stack wood new farm cabin")
_a("GT_FirewoodStack_Small_01", "Firewood stack, small", "farm/props/firewood-stack-small", "firewood stack wood small new farm cabin")
_a("GT_FirewoodPile_Loose_01", "Firewood, loose pile", "farm/props/firewood-pile", "firewood pile wood loose new farm cabin")
_a("GT_ChoppingBlock_01", "Chopping block", "farm/props/chopping-block", "chopping block stump wood new farm cabin")
_a("GI_FenceSection_01", "Fence section", "farm/structures/fence-section", "fence section wood grey new farm rural")
_a("GI_Gate_01", "Gate", "farm/structures/gate", "gate fence wood tan new farm rural")
_a("GT_MailboxPost_01", "Mailbox on a post", "farm/structures/mailbox-post", "mailbox post metal new farm rural suburban")
_a("GL_BareBulb_01", "Bare bulb", "fixtures/outdoor/bare-bulb", "bulb light lamp barn shed new farm")
_a("GL_PoleLamp_01", "Pole lamp", "fixtures/outdoor/pole-lamp", "lamp pole light street yard new rural")
_a("GE_LandlinePhone_01", "Landline phone", "decor/electronics/landline-phone", "phone landline telephone desk kitchen new")
_a("GL_UtilityPole_01", "Utility pole", "fixtures/utilities/utility-pole", "utility pole power wood new rural")
_a("GL_UtilityPoleCorner_01", "Utility pole, corner", "fixtures/utilities/utility-pole-corner", "utility pole corner power wood new rural")
_a("GL_UtilityPoleTransformer_01", "Utility pole with transformer", "fixtures/utilities/utility-pole-transformer", "utility pole transformer power wood new rural")
_a("GL_ServiceEntry_01", "Electric service entry", "fixtures/utilities/service-entry", "service entry meter power electric new farm house")
_a("GL_FloodlightStand_01", "Floodlight stand", "fixtures/outdoor/floodlight-stand", "floodlight tripod light fbi new outdoor")
_a("FM_Generator_01", "Generator", "farm/props/generator", "generator power engine metal new farm rural")
_a("FM_WaterTrough_01", "Water trough", "farm/props/water-trough", "trough water animal wood new farm rural")
_a("GT_Hammer_01", "Claw hammer", "tools/hand/hammer", "hammer claw steel wood new workshop garage")
_a("GT_Sledgehammer_01", "Sledgehammer", "tools/hand/sledgehammer", "sledgehammer maul steel wood new workshop farm")
_a("GT_Axe_01", "Axe", "tools/hand/axe", "axe felling steel wood new woodshed cabin")
_a("GT_HandSaw_01", "Hand saw", "tools/hand/hand-saw", "saw handsaw steel wood new workshop")
_a("GT_Wrench_01", "Wrench", "tools/hand/wrench", "wrench spanner steel new workshop garage")
_a("GT_Screwdriver_01", "Screwdriver", "tools/hand/screwdriver", "screwdriver yellow steel new workshop")
_a("GT_Pliers_01", "Pliers", "tools/hand/pliers", "pliers steel rubber new workshop garage")
_a("GT_Hoe_01", "Hoe", "tools/garden/hoe", "hoe garden steel wood new farm")
_a("GT_Spade_01", "Spade", "tools/garden/spade", "spade shovel garden steel wood new farm")
_a("GT_WateringCan_01", "Watering can", "tools/garden/watering-can", "watering can galvanized garden new farm")
_a("GT_Plunger_01", "Plunger", "tools/household/plunger", "plunger rubber wood new bathroom kitchen")
_a("GT_RopeCoil_01", "Rope coil", "tools/workshop/rope-coil", "rope coil tan new barn farm")
_a("GT_Sawhorse_01", "Sawhorse", "tools/workshop/sawhorse", "sawhorse wood new workshop garage")
_a("GT_PaintCan_01", "Paint can", "tools/workshop/paint-can", "paint can yellow metal new garage shed")
_a("GT_PruningShears_01", "Pruning shears", "tools/garden/pruning-shears", "pruning shears secateurs red steel new garden")
_a("GT_FirePoker_01", "Fire poker", "tools/household/fire-poker", "poker fireplace iron new cabin")
_a("GT_HoseCoil_01", "Garden hose, coiled", "tools/garden/hose", "hose garden coiled green brass new farm")
_a("GT_Sprinkler_01", "Lawn sprinkler", "tools/garden/sprinkler", "sprinkler lawn garden yellow steel new suburban")
_a("GT_CordReel_01", "Extension cord reel", "tools/workshop/cord-reel", "extension cord reel orange yellow new garage")
_a("GT_HandTruck_01", "Hand truck", "tools/workshop/hand-truck", "hand truck dolly blue steel new warehouse")
_a("GT_Mallet_01", "Rubber mallet", "tools/hand/mallet", "mallet rubber wood new workshop garage")
_a("GT_ClothesIron_01", "Clothes iron", "tools/household/clothes-iron", "iron clothes steam white black new laundry")
_a("GT_BathroomScale_01", "Bathroom scale", "tools/household/bathroom-scale", "scale bathroom white weight new")
_a("GT_CordlessDrill_01", "Cordless drill", "tools/workshop/cordless-drill", "drill cordless power yellow black new workshop garage")
_a("GT_BenchVise_01", "Bench vise", "tools/workshop/bench-vise", "vise bench red cast-iron new workshop garage")
_a("GT_SnowShovel_01", "Snow shovel", "tools/garden/snow-shovel", "snow shovel blue wood new winter")
_a("GT_CarBattery_01", "Car battery", "tools/workshop/car-battery", "battery car black new garage")
_a("GT_BootScraper_01", "Boot scraper", "tools/household/boot-scraper", "boot scraper iron black new porch farm")
_a("GT_ToiletBrush_01", "Toilet brush", "tools/household/toilet-brush", "toilet brush white black new bathroom")
_a("GT_WorkLight_01", "Clip-on work light", "tools/workshop/work-light", "work light clamp steel yellow new garage")
_a("FM_Scarecrow_01", "Scarecrow", "farm/props/scarecrow", "rural field straw weathered", "fm-scarecrow")
_a("FM_DogHouse_01", "Doghouse", "farm/structures/doghouse", "rural wood new")
# buildings (art/scripts/buildings.py): one skin each (the other skins are not built and have no paints yet, see docs/assets/briefs/buildings.md); the New / Damaged pairs are variants of each other
_a("FM_Farmhouse_01", "Farmhouse", "building/farm/farmhouse", "rural farm house two-storey porch white siding exterior new", "farmhouse")
_a("FM_Farmhouse_Damaged_01", "Farmhouse, wrecked", "building/farm/farmhouse", "rural farm house two-storey porch exterior damaged abandoned ruined", "farmhouse")
_a("FM_Barn_01", "Barn", "building/farm/barn", "rural farm red hayloft livestock storage exterior new", "barn")
_a("FM_Barn_Damaged_01", "Barn, wrecked", "building/farm/barn", "rural farm hayloft livestock storage exterior damaged abandoned ruined", "barn")
_a("FM_Workshop_01", "Workshop", "building/farm/workshop", "rural farm garage metal tools exterior new", "workshop")
_a("FM_Workshop_Damaged_01", "Workshop, wrecked", "building/farm/workshop", "rural farm garage metal tools exterior damaged abandoned ruined", "workshop")
_a("FM_Shed_01", "Shed", "building/farm/shed", "rural farm garden storage exterior new", "shed")
_a("FM_Shed_Damaged_01", "Shed, wrecked", "building/farm/shed", "rural farm garden storage exterior damaged abandoned ruined", "shed")
_a("FM_ChickenCoop_01", "Chicken coop", "building/farm/coop", "rural farm livestock chickens red exterior new")
_a("FM_Outhouse_01", "Outhouse", "building/farm/outhouse", "rural farm toilet wood exterior new")
_a("FM_Well_01", "Well", "building/farm/well", "rural farm water stone exterior new")
_a("FM_Silo_01", "Silo", "building/farm/silo", "rural farm grain tower metal exterior new")
_a("FM_Windmill_01", "Windmill", "building/farm/windmill", "rural farm water pump tower white exterior new")
_a("GB_Trailer_01", "Mobile home", "building/town/trailer", "trailer-park home single-wide beige exterior new", "trailer")
_a("GB_Trailer_Damaged_01", "Mobile home, wrecked", "building/town/trailer", "trailer-park home single-wide exterior damaged abandoned ruined", "trailer")
_a("GB_Garage_01", "Garage", "building/town/garage", "suburban town car white exterior new", "garage")
_a("GB_Garage_Damaged_01", "Garage, wrecked", "building/town/garage", "suburban town car exterior damaged abandoned ruined", "garage")
_a("GB_TownHouse_01", "Town house", TOWN_HOUSE, "urban town brick two-storey exterior new", "town-house")
_a("GB_TownHouse_Damaged_01", "Town house, wrecked", TOWN_HOUSE, "urban town two-storey exterior damaged abandoned ruined", "town-house")
_a("GB_Diner_01", "Diner", "building/town/diner", "retro town restaurant cream exterior new", "diner")
_a("GB_Diner_Damaged_01", "Diner, wrecked", "building/town/diner", "retro town restaurant exterior damaged abandoned ruined", "diner")
# building kit and nature
_a("GB_House_Cape_01", "Cape Cod house", TOWN_HOUSE, "urban town suburban rural house home siding shutters dormers one-and-a-half-story interior enterable walk-through stairs new")
_a("GB_House_Ranch_01", "Ranch house", TOWN_HOUSE, "suburban rural house home garage picture-window hipped one-story interior enterable walk-through new")
_a("GB_House_Bungalow_01", "Bungalow", TOWN_HOUSE, "suburban urban craftsman house home porch gable one-story interior enterable walk-through new")
_a("GB_House_Colonial_01", "Colonial house", TOWN_HOUSE, "suburban town house home siding shutters chimneys two-story interior enterable walk-through stairs new")
_a("GB_House_Foursquare_01", "Foursquare house", TOWN_HOUSE, "suburban urban house home porch dormer pyramid-roof two-story interior enterable walk-through stairs new")
_a("GB_House_RowHouse_01", "Row house", TOWN_HOUSE, "urban town house home brick stoop cornice terrace three-story interior enterable walk-through stairs new")
MOBILE_HOME = "building/town/mobile-home"
_a(MOBILE_SINGLE_1, "Mobile home, 1990s", MOBILE_HOME, "trailer-park rural house home single-wide siding shutters deck one-story interior enterable walk-through new")
_a(MOBILE_SINGLE_2, "Mobile home, 1970s", MOBILE_HOME, "trailer-park rural house home single-wide metal stripe awning one-story interior enterable walk-through weathered")
_a(MOBILE_SINGLE_3, "Mobile home, old", MOBILE_HOME, "trailer-park rural house home single-wide retro hitch awning one-story interior enterable walk-through weathered")
_a(MOBILE_DOUBLE_1, "Double-wide mobile home", MOBILE_HOME, "trailer-park rural suburban house home double-wide porch shutters one-story interior enterable walk-through new")
_a("GB_SchoolWing_01", "School wing", "building/civic/school", "school town brick two-story interior enterable walk-through stairs elevator new")
_a("GB_UniversityHall_01", "University hall", "building/civic/university", "town university college lecture theater stone columns three-story interior enterable walk-through stairs elevator new")
_a("GB_Skyscraper_01", "Glass tower", "building/civic/skyscraper", "urban office skyscraper tower glass twenty-four-story interior enterable walk-through stairs elevators terrace new")
_a("GB_Hospital_01", "Community hospital", "building/civic/hospital", "town hospital emergency four-story interior enterable walk-through stairs elevators helipad new")
_a("GK_Wall_Window_Brick_01", "Window wall, brick", "building/kit/wall-window", "urban brick red new modular", "wall-window")
_a("GK_Wall_Window_Barn_01", "Window wall, siding", "building/kit/wall-window", "rural barn red new modular", "wall-window")
_a("GK_Door_Exterior_01", "Exterior door", "building/kit/door", "classic wood new modular")
_a("FM_TreeOak_01", "Oak tree", "nature/trees/oak", "rural tree green plant big")
_a("FM_TreePine_01", "Pine tree", "nature/trees/pine", "rural tree green plant conifer")
# nature: rocks, wood, fungi and small plants (docs/assets/briefs/nature.md)
_a("NT_Boulder_01", "Boulder, round", BOULDER_TYPE, "rock stone boulder grey rounded erratic glacial outdoor terrain", "nt-boulder")
_a("NT_Boulder_02", "Boulder, split", BOULDER_TYPE, "rock stone boulder grey split cracked frost outdoor terrain", "nt-boulder")
_a("NT_Boulder_03", "Boulder, layered sandstone", BOULDER_TYPE, "rock stone boulder sandstone layered tan desert outdoor terrain", "nt-boulder")
_a("NT_RockCluster_01", "Field stones", "nature/rocks/cluster", "rock stones cluster grey field pile outdoor terrain", "nt-cluster")
_a("NT_RockCluster_02", "Rock outcrop", "nature/rocks/cluster", "rock outcrop slabs strata grey mountain outdoor terrain", "nt-cluster")
_a("NT_FlatStone_01", "Stepping stone", "nature/rocks/flat-stone", "rock stone flat stepping path garden grey outdoor", "nt-flat-stone")
_a("NT_FlatStone_02", "Flagstones, stacked", "nature/rocks/flat-stone", "rock stone flat flagstone stack paving grey outdoor", "nt-flat-stone")
_a("NT_Pebbles_01", "River pebbles", "nature/rocks/pebbles", "rock stones pebbles river smooth small quartz outdoor", "nt-pebbles")
_a("NT_Pebbles_02", "Stone cairn", "nature/rocks/pebbles", "rock stones cairn balanced stack trail marker outdoor", "nt-pebbles")
_a("NT_Stalagmite_01", "Stalagmite", "nature/cave/stalagmite", "cave stalagmite calcite cream underground terrain", "nt-stalagmite")
_a("NT_Stalagmite_02", "Stalagmites, group", "nature/cave/stalagmite", "cave stalagmite group flowstone calcite cream underground", "nt-stalagmite")
_a("NT_Stalactite_01", "Stalactites, group", "nature/cave/stalactite", "cave stalactite ceiling hanging calcite cream underground", "nt-stalactite")
_a("NT_Stalactite_02", "Stalactite curtain", "nature/cave/stalactite", "cave stalactite curtain bacon banded hanging rust underground", "nt-stalactite")
_a("NT_IceBlock_01", "Ice block, sawn", "nature/ice/block", "ice block sawn clear glass cold winter icehouse", "nt-ice-block")
_a("NT_IceBlock_02", "Ice chunk with snow", "nature/ice/block", "ice chunk snow clear glass cold winter frozen", "nt-ice-block")
_a("NT_Icicles_01", "Icicles, eave row", "nature/ice/icicles", "ice icicles eave row hanging clear glass cold winter", "nt-icicles")
_a("NT_Icicles_02", "Icicles, bunch", "nature/ice/icicles", "ice icicles bunch frozen drip hanging clear glass cold winter", "nt-icicles")
_a("NT_Log_01", "Fallen log", "nature/wood/log", "log wood trunk fallen sawn bark forest outdoor", "nt-log")
_a("NT_Log_02", "Rotting log", "nature/wood/log", "log wood trunk rotting moss splintered bark forest outdoor", "nt-log")
_a("NT_HollowLog_01", "Hollow log", "nature/wood/hollow-log", "log wood hollow trunk tube den forest outdoor", "nt-hollow-log")
_a("NT_HollowLog_02", "Hollow log, broken", "nature/wood/hollow-log", "log wood hollow broken trough trunk forest outdoor", "nt-hollow-log")
_a("NT_Stump_01", "Tree stump, felled", "nature/wood/stump", "stump wood tree felled roots rings forest outdoor", "nt-stump")
_a("NT_Stump_02", "Tree stump, snapped", "nature/wood/stump", "stump wood tree snapped storm splinters roots forest outdoor", "nt-stump")
_a("NT_Branch_01", "Fallen limb", "nature/wood/branch", "branch wood limb dead stick fallen forest outdoor", "nt-branch")
_a("NT_Branch_02", "Forked branch", "nature/wood/branch", "branch wood forked twigs dead stick forest outdoor", "nt-branch")
_a("NT_LogPile_01", "Firewood rounds, stacked", "nature/wood/log-pile", "firewood wood logs pile stack rounds camp outdoor", "nt-log-pile")
_a("NT_LogPile_02", "Split firewood heap", "nature/wood/log-pile", "firewood wood split logs heap pile camp fireplace outdoor", "nt-log-pile")
_a("NT_Driftwood_01", "Driftwood branch", "nature/wood/driftwood", "driftwood wood beach bleached branch grey shore outdoor", "nt-driftwood")
_a("NT_Driftwood_02", "Driftwood root", "nature/wood/driftwood", "driftwood wood beach bleached root grey shore outdoor", "nt-driftwood")
_a("NT_FlyAgaric_01", "Fly agaric, grown", "nature/fungi/fly-agaric", "mushroom fungus fly agaric toadstool red cap forest outdoor", "nt-fly-agaric")
_a("NT_FlyAgaric_02", "Fly agaric, young pair", "nature/fungi/fly-agaric", "mushroom fungus fly agaric toadstool button red forest outdoor", "nt-fly-agaric")
_a("NT_Morel_01", "Morel", "nature/fungi/morel", "mushroom fungus morel edible honeycomb forest outdoor", "nt-morel")
_a("NT_Morel_02", "Morels, group of three", "nature/fungi/morel", "mushroom fungus morel edible honeycomb group forest outdoor", "nt-morel")
_a("NT_BracketFungus_01", "Bracket fungus on a log", "nature/fungi/bracket", "mushroom fungus bracket conk shelf log wood forest outdoor", "nt-bracket")
_a("NT_BracketFungus_02", "Bracket fungus on a dead trunk", "nature/fungi/bracket", "mushroom fungus bracket turkey tail shelf trunk wood forest outdoor", "nt-bracket")
_a("NT_Puffball_01", "Giant puffball", "nature/fungi/puffball", "mushroom fungus puffball giant white globe meadow forest outdoor", "nt-puffball")
_a("NT_Puffball_02", "Puffballs, common", "nature/fungi/puffball", "mushroom fungus puffball group burst forest outdoor", "nt-puffball")
_a("NT_MushroomCluster_01", "Honey fungus tuft", "nature/fungi/cluster", "mushroom fungus honey cluster tuft forest outdoor", "nt-mushroom-cluster")
_a("NT_MushroomCluster_02", "Ink caps", "nature/fungi/cluster", "mushroom fungus ink cap cluster bell forest outdoor", "nt-mushroom-cluster")
_a("NT_Fern_01", "Ostrich fern", "nature/plants/fern", "fern ostrich plant fronds green forest shade outdoor", "nt-fern")
_a("NT_Fern_02", "Young fern with fiddleheads", "nature/plants/fern", "fern young fiddlehead plant green forest spring outdoor", "nt-fern")
_a("NT_Reeds_01", "Common reed", "nature/plants/reeds", "reeds grass plume wetland pond marsh water outdoor", "nt-reeds")
_a("NT_Reeds_02", "Winter reeds", "nature/plants/reeds", "reeds grass dry straw winter wetland marsh outdoor", "nt-reeds")
_a("NT_Cattail_01", "Cattails", "nature/plants/cattail", "cattail bulrush plant wetland pond marsh water outdoor", "nt-cattail")
_a("NT_Cattail_02", "Cattails going to seed", "nature/plants/cattail", "cattail bulrush seed fluff wetland pond autumn outdoor", "nt-cattail")
_a("NT_LilyPad_01", "Lily pads", "nature/plants/lily-pad", "lily pad water pond leaf floating outdoor", "nt-lily-pad")
_a("NT_LilyPad_02", "Lily pad, curled", "nature/plants/lily-pad", "lily pad water pond leaf floating curled outdoor", "nt-lily-pad")
_a("NT_Cactus_Saguaro_01", "Saguaro, grown", CACTUS_TYPE, "cactus saguaro desert arms plant west outdoor", "nt-saguaro")
_a("NT_Cactus_Saguaro_02", "Saguaro, young", CACTUS_TYPE, "cactus saguaro young desert plant west outdoor", "nt-saguaro")
_a("NT_Cactus_PricklyPear_01", "Prickly pear", CACTUS_TYPE, "cactus prickly pear fruit pads desert plant outdoor", "nt-prickly-pear")
_a("NT_Cactus_PricklyPear_02", "Prickly pear, creeping", CACTUS_TYPE, "cactus prickly pear low pads desert plant outdoor", "nt-prickly-pear")
_a("NT_Tumbleweed_01", "Tumbleweed", "nature/plants/tumbleweed", "tumbleweed dry desert west twigs ball outdoor", "nt-tumbleweed")
_a("NT_Tumbleweed_02", "Tumbleweed, flattened", "nature/plants/tumbleweed", "tumbleweed dry desert west twigs flattened outdoor", "nt-tumbleweed")


DENSE_STEP = ", lay 1.5 m apart"
SPARSE = (", sparse, for thin ground", " sparse thin ground")


def _grass_model(aid, name, kind, form, extra=""):
    season = "" if kind == "Dry" else " summer"      # the dry kind already says its season
    _a(aid, name, f"nature/grass/{kind.lower()}", f"grass plant outdoor terrain {form} {kind.lower()}{season}{extra}",
       f"nt-grass-{kind.lower()}")


for _kind in GRASS_KINDS:
    _label = "Wind-blown grass" if _kind == "Wind" else f"{_kind} grass"
    for _n, _tuft in enumerate(GRASS_TUFTS, 1):
        _grass_model(f"NT_Grass{_kind}_{_n:02d}", f"{_label}, {_tuft}", _kind, "tuft")
    for _n, _across in enumerate(GRASS_PATCHES, 1):
        _note, _tags = SPARSE if _n == 3 else ("", "")        # the 2 m patches are clumps with bare ground between
        _grass_model(f"NT_Grass{_kind}_Patch_{_n:02d}", f"{_label}, patch {_across}{_note}", _kind, "patch", _tags)
        _grass_model(f"NT_Grass{_kind}_Dense_{_n:02d}", f"{_label}, dense patch {_across}{DENSE_STEP if _n == 3 else ''}", _kind, "dense")
for _n, (_kind, _length) in enumerate(GRASS_STRIPS, 1):
    _grass_model(f"NT_GrassStrip_{_n:02d}", f"{_kind} grass, strip {_length}", _kind, "strip")


# the tags a search may use besides the kind's own name
_WEED_TAGS = {"Dandelion": "yellow meadow lawn roadside flower", "Thistle": "purple spiny meadow roadside",
              "Dock": "seed leaves roadside meadow", "Plantain": "rosette lawn path roadside", "Nettle": "stinging hedge garden",
              "Burdock": "burr big leaf roadside", "Ragweed": "field roadside", "Chickweed": "mat ground cover white garden",
              "Bindweed": "climbing vine trumpet white garden fence", "Crabgrass": "grass mat lawn path",
              "CrackWeeds": "crack pavement road tufts"}


def _plural_kind(kind):
    return "-".join(re.findall("[A-Z][a-z]+", kind)).lower()


for _kind, _names in WEEDS.items():
    for _n, _name in enumerate(_names, 1):
        _a(f"NT_{_kind}_{_n:02d}", _name, f"nature/weeds/{_plural_kind(_kind)}",
           f"weed plant outdoor terrain patch clump {_kind.lower()} {_WEED_TAGS[_kind]}", f"nt-weed-{_plural_kind(_kind)}")

_FLOWER_TAGS = {"Daisy": "white", "Poppy": "red", "Clover": "pink", "Cornflower": "blue", "Buttercup": "yellow",
                "Lupin": "purple spire", "Goldenrod": "yellow plume", "Yarrow": "white flat head"}
_FLOWER_FORMS = ("single", "second single", "clump")
for _kind in FLOWER_KINDS:
    for _n, _form in enumerate(_FLOWER_FORMS, 1):
        _a(f"NT_{_kind}_{_n:02d}", f"{_kind}, {_form}", f"nature/flowers/{_kind.lower()}",
           f"flower wildflower meadow roadside garden outdoor terrain {_kind.lower()} {_FLOWER_TAGS[_kind]} {_form.split()[-1]}",
           f"nt-flower-{_kind.lower()}")
for _n, _across in enumerate(FLOWER_PATCHES, 1):
    _a(f"NT_FlowerPatch_{_n:02d}", f"Wildflower patch, {_across}", "nature/flowers/patch",
       "flower wildflower meadow roadside garden outdoor terrain patch grass mixed", "nt-flower-patch")

for _kind, (_names, _words) in CLUTTER.items():
    for _n, _name in enumerate(_names, 1):
        _a(f"NT_{_kind}_{_n:02d}", _name, f"nature/clutter/{_plural_kind(_kind)}",
           " ".join(dict.fromkeys(f"clutter ground outdoor terrain {_words} {_plural_kind(_kind).replace('-', ' ')}".split())),
           f"nt-clutter-{_plural_kind(_kind)}")


# ===== Room and interior assets (tools/catalog_rooms.py) =============================================================
import catalog_rooms  # noqa: E402

BUILD.update(catalog_rooms.BUILD_ROOMS)
for _id, _r in catalog_rooms.ASSETS_ROOMS.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Alien races (tools/catalog_aliens.py) =========================================================================
import catalog_aliens  # noqa: E402

BUILD.update(catalog_aliens.BUILD_ALIENS)
PAINTS.update(catalog_aliens.PAINTS_ALIENS)
for _id, _r in catalog_aliens.ASSETS_ALIENS.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== The Greys beside GP_Grey_01 (tools/catalog_greys.py) ==========================================================
import catalog_greys  # noqa: E402

BUILD.update(catalog_greys.build_greys(BUILD["people"]["clips"]))
PAINTS.update(catalog_greys.PAINTS_GREYS)
for _id, _r in catalog_greys.ASSETS_GREYS.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Containers and street furniture (tools/catalog_street.py) =====================================================
import catalog_street  # noqa: E402

BUILD.update(catalog_street.BUILD_STREET)
PAINTS.update(catalog_street.PAINTS_STREET)
for _id, _r in catalog_street.ASSETS_STREET.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])


# ===== Sea life (tools/catalog_sea.py) ================================================================================
import catalog_sea  # noqa: E402

BUILD.update(catalog_sea.BUILD_SEA)
PAINTS.update(catalog_sea.PAINTS_SEA)
for _id, _r in catalog_sea.ASSETS_SEA.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])


# ===== Camping (tools/catalog_camp.py) ===============================================================================
import catalog_camp  # noqa: E402

BUILD.update(catalog_camp.BUILD_CAMP)
PAINTS.update(catalog_camp.PAINTS_CAMP)
for _id, _r in catalog_camp.ASSETS_CAMP.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])


# ===== Roadside (tools/catalog_road.py) ===============================================================================
import catalog_road  # noqa: E402

BUILD.update(catalog_road.BUILD_ROAD)
PAINTS.update(catalog_road.PAINTS_ROAD)
for _id, _r in catalog_road.ASSETS_ROAD.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])


# ===== Terrain and water (tools/catalog_terrain.py) ====================================================================
import catalog_terrain  # noqa: E402

BUILD.update(catalog_terrain.BUILD_TERRAIN)
PAINTS.update(catalog_terrain.PAINTS_TERRAIN)
for _id, _r in catalog_terrain.ASSETS_TERRAIN.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])


# ===== Hand gadgets (tools/catalog_gadgets.py) =======================================================================
import catalog_gadgets  # noqa: E402

BUILD.update(catalog_gadgets.BUILD_GADGET)
PAINTS.update(catalog_gadgets.PAINTS_GADGET)
for _id, _r in catalog_gadgets.ASSETS_GADGET.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])


# ===== School (tools/catalog_school.py) ===============================================================================
import catalog_school  # noqa: E402

BUILD.update(catalog_school.BUILD_SCHOOL)
PAINTS.update(catalog_school.PAINTS_SCHOOL)
for _id, _r in catalog_school.ASSETS_SCHOOL.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])


# ===== Farm extras (tools/catalog_farm.py) =============================================================================
import catalog_farm  # noqa: E402

BUILD.update(catalog_farm.BUILD_FARM)
PAINTS.update(catalog_farm.PAINTS_FARM)
for _id, _r in catalog_farm.ASSETS_FARM.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Agency vehicles (tools/catalog_emergency.py) =======================================================================
import catalog_emergency  # noqa: E402

BUILD.update(catalog_emergency.BUILD_EMERGENCY)
for _id, _r in catalog_emergency.ASSETS_EMERGENCY.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Campground buildings (tools/catalog_camp_buildings.py) =========================================================
import catalog_camp_buildings  # noqa: E402

BUILD.update(catalog_camp_buildings.BUILD_CAMP_BUILDINGS)
PAINTS.update(catalog_camp_buildings.PAINTS_CAMP_BUILDINGS)
for _id, _r in catalog_camp_buildings.ASSETS_CAMP_BUILDINGS.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Alien ship inside pieces (tools/catalog_ship.py) ===============================================================
import catalog_ship  # noqa: E402

BUILD.update(catalog_ship.BUILD_SHIP)
PAINTS.update(catalog_ship.PAINTS_SHIP)
for _id, _r in catalog_ship.ASSETS_SHIP.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Alien devices (tools/catalog_alien_tech.py) ===================================================================
import catalog_alien_tech  # noqa: E402

BUILD.update(catalog_alien_tech.BUILD_ALIEN_TECH)
PAINTS.update(catalog_alien_tech.PAINTS_ALIEN_TECH)
for _id, _r in catalog_alien_tech.ASSETS_ALIEN_TECH.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== First-person hands (art/scripts/fp_hands.py) =================================================================
BUILD["fp_hands"] = {"kind": "hands", "hands": catalog_greys.BUILD_HANDS, "ids": list(catalog_greys.BUILD_HANDS.values())}
# not people/: a pair of arms has no walk, no head and no feet for those rules to hold
_a("FP_Grey_01", "Grey's first-person hands", "hands/alien/grey", "sci-fi alien grey first-person hands vr", catalog_greys.HANDS_GROUP)
for _id, _r in catalog_greys.ASSETS_HANDS.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])
# a body and its own first-person hands: the manifest names each on the other ("hands" on the body, "body" on the hands)
HANDS = catalog_greys.HANDS
# Models whose origin is not on the floor: {id: what it is at}. The viewer frames them on their own bounds and draws no floor shadow.
ORIGINS = dict.fromkeys(catalog_greys.HANDS.values(), "eyes")            # the player's eyes, so that an engine hangs the pair from the camera: the arms lie below

# ===== Small finds (tools/catalog_finds.py) ============================================================================
import catalog_finds  # noqa: E402

BUILD.update(catalog_finds.BUILD_FINDS)
PAINTS.update(catalog_finds.PAINTS_FINDS)
for _id, _r in catalog_finds.ASSETS_FINDS.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== The Shadow entity's variations (tools/catalog_shadow.py) =========================================================
import catalog_shadow  # noqa: E402

BUILD["people"]["people"].update(catalog_shadow.PEOPLE_SHADOW)
PAINTS.update(catalog_shadow.PAINTS_SHADOW)
for _id, _r in catalog_shadow.ASSETS_SHADOW.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Holiday decorations (tools/catalog_holiday.py) ===================================================================
import catalog_holiday  # noqa: E402

BUILD.update(catalog_holiday.BUILD_HOLIDAY)
PAINTS.update(catalog_holiday.PAINTS_HOLIDAY)
for _id, _r in catalog_holiday.ASSETS_HOLIDAY.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Ambulances and fire engines (tools/catalog_rescue.py) ===========================================================
import catalog_rescue  # noqa: E402

BUILD.update(catalog_rescue.BUILD_RESCUE)
PAINTS.update(catalog_rescue.PAINTS_RESCUE)
for _id, _r in catalog_rescue.ASSETS_RESCUE.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Desk gear (tools/catalog_desk.py) ================================================================================
import catalog_desk  # noqa: E402

BUILD.update(catalog_desk.BUILD_DESK)
PAINTS.update(catalog_desk.PAINTS_DESK)
for _id, _r in catalog_desk.ASSETS_DESK.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Worn accessories (tools/catalog_worn.py) =========================================================================
import catalog_worn  # noqa: E402

BUILD.update(catalog_worn.BUILD_WORN)
PAINTS.update(catalog_worn.PAINTS_WORN)
for _id, _r in catalog_worn.ASSETS_WORN.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])
WEAR = catalog_worn.WEAR                  # {id: the wear point it is made for} (art/data/wear_points.json)

# ===== Workspace decor (tools/catalog_cube.py) =========================================================================
import catalog_cube  # noqa: E402

BUILD.update(catalog_cube.BUILD_CUBE)
PAINTS.update(catalog_cube.PAINTS_CUBE)
for _id, _r in catalog_cube.ASSETS_CUBE.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Desk plants, toys and keepsakes (tools/catalog_desk_decor.py) ===================================================
import catalog_desk_decor  # noqa: E402

BUILD.update(catalog_desk_decor.BUILD_DECOR)
PAINTS.update(catalog_desk_decor.PAINTS_DECOR)
for _id, _r in catalog_desk_decor.ASSETS_DECOR.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== The wardrobe bodies (tools/catalog_wardrobe.py) =================================================================
import catalog_wardrobe  # noqa: E402
import paints as _paints  # noqa: E402

BUILD.update(catalog_wardrobe.BUILD_WARDROBE)
for _id in catalog_wardrobe.ASSETS_WARDROBE:
    _worn = catalog_wardrobe.parts([_name for _name, _hex in _paints.palette_entries()], _id)
    PAINTS[_id] = {"base": AS_DRAWN, "parts": _worn, "presets": _person_presets(_worn, "skin_dark"), "chip": "changed"}
for _id, _r in catalog_wardrobe.ASSETS_WARDROBE.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== The office robots (tools/catalog_robots.py) =====================================================================
import catalog_robots  # noqa: E402

BUILD.update(catalog_robots.BUILD_ROBOTS)
PAINTS.update(catalog_robots.PAINTS_ROBOTS)
for _id, _r in catalog_robots.ASSETS_ROBOTS.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Things to carry (tools/catalog_carried.py) =======================================================================
import catalog_carried  # noqa: E402

BUILD.update(catalog_carried.BUILD_CARRIED)
PAINTS.update(catalog_carried.PAINTS_CARRIED)
for _id, _r in catalog_carried.ASSETS_CARRIED.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== The view from a high window (tools/catalog_city.py) ==============================================================
import catalog_city  # noqa: E402

BUILD.update(catalog_city.BUILD_CITY)
PAINTS.update(catalog_city.PAINTS_CITY)
for _id, _r in catalog_city.ASSETS_CITY.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== What people on a street ride or push (tools/catalog_rides.py) ====================================================
import catalog_rides  # noqa: E402

BUILD.update(catalog_rides.BUILD_RIDES)
PAINTS.update(catalog_rides.PAINTS_RIDES)
for _id, _r in catalog_rides.ASSETS_RIDES.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Office eras (tools/catalog_eras.py) ==============================================================================
import catalog_eras  # noqa: E402

BUILD.update(catalog_eras.BUILD_ERAS)
PAINTS.update(catalog_eras.PAINTS_ERAS)
for _id, _r in catalog_eras.ASSETS_ERAS.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Buildings of a city street (tools/catalog_buildings.py) ========================================================
import catalog_buildings  # noqa: E402

BUILD.update(catalog_buildings.BUILD_BUILDINGS)
PAINTS.update(catalog_buildings.PAINTS_BUILDINGS)
for _id, _r in catalog_buildings.ASSETS_BUILDINGS.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Things to hold and read (tools/catalog_reading.py) =============================================================
import catalog_reading  # noqa: E402

BUILD.update(catalog_reading.BUILD_READING)
PAINTS.update(catalog_reading.PAINTS_READING)
for _id, _r in catalog_reading.ASSETS_READING.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== The street of other times (tools/catalog_era_street.py) ==========================================================
import catalog_era_street  # noqa: E402

BUILD.update(catalog_era_street.BUILD_ERA_STREET)
PAINTS.update(catalog_era_street.PAINTS_ERA_STREET)
for _id, _r in catalog_era_street.ASSETS_ERA_STREET.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== The elevated railway (tools/catalog_elevated.py) ===============================================================
import catalog_elevated  # noqa: E402

BUILD.update(catalog_elevated.BUILD_ELEVATED)
PAINTS.update(catalog_elevated.PAINTS_ELEVATED)
for _id, _r in {**catalog_elevated.ASSETS_ELEVATED, **catalog_elevated.ASSETS_CABLE}.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Streets and towers of Paris, London and Tokyo (tools/catalog_abroad.py) =========================================
import catalog_abroad  # noqa: E402

BUILD.update(catalog_abroad.BUILD_ABROAD)
PAINTS.update(catalog_abroad.PAINTS_ABROAD)
for _id, _r in catalog_abroad.ASSETS_ABROAD.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Parade, film crew, festival, race, fireworks (tools/catalog_events.py) ==========================================
import catalog_events  # noqa: E402

BUILD.update(catalog_events.BUILD_EVENTS)
PAINTS.update(catalog_events.PAINTS_EVENTS)
for _id, _r in catalog_events.ASSETS_EVENTS.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== The break room (tools/catalog_break_room.py) ===================================================================
import catalog_break_room  # noqa: E402

BUILD.update(catalog_break_room.BUILD_BREAK_ROOM)
for _id, _r in catalog_break_room.ASSETS_BREAK_ROOM.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Two vehicles to hide in a city (tools/catalog_eggs.py) ===========================================================
import catalog_eggs  # noqa: E402

BUILD.update(catalog_eggs.BUILD_EGGS)
PAINTS.update(catalog_eggs.PAINTS_EGGS)
for _id, _r in catalog_eggs.ASSETS_EGGS.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Holidays around the world (tools/catalog_holiday_world.py) =====================================================
import catalog_holiday_world  # noqa: E402

BUILD.update(catalog_holiday_world.BUILD_HOLIDAY_WORLD)
for _id, _r in catalog_holiday_world.ASSETS_HOLIDAY_WORLD.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Standing desks (tools/catalog_standing.py) =====================================================================
import catalog_standing  # noqa: E402

BUILD.update(catalog_standing.BUILD_STANDING)
PAINTS.update(catalog_standing.PAINTS_STANDING)
for _id, _r in catalog_standing.ASSETS_STANDING.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== More street traffic (tools/catalog_traffic.py) ==================================================================
import catalog_traffic  # noqa: E402

BUILD.update(catalog_traffic.BUILD_TRAFFIC)
PAINTS.update(catalog_traffic.PAINTS_TRAFFIC)
for _id, _r in catalog_traffic.ASSETS_TRAFFIC.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Things in the style of one time or mood (tools/catalog_things.py) ================================================
import catalog_things  # noqa: E402

BUILD.update(catalog_things.BUILD_THINGS)
PAINTS.update(catalog_things.PAINTS_THINGS)
for _id, _r in catalog_things.ASSETS_THINGS.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== The gym and the game room of an office (tools/catalog_commons.py) ==============================================
import catalog_commons  # noqa: E402

BUILD.update(catalog_commons.BUILD_COMMONS)
PAINTS.update(catalog_commons.PAINTS_COMMONS)
for _id, _r in catalog_commons.ASSETS_COMMONS.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Small animals in a tank on a desk (tools/catalog_tanks.py) ======================================================
import catalog_tanks  # noqa: E402

BUILD.update(catalog_tanks.BUILD_TANKS)
PAINTS.update(catalog_tanks.PAINTS_TANKS)
for _id, _r in catalog_tanks.ASSETS_TANKS.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Boats by era, and more that flies (tools/catalog_boats.py) ======================================================
import catalog_boats  # noqa: E402

BUILD.update(catalog_boats.BUILD_BOATS)
PAINTS.update(catalog_boats.PAINTS_BOATS)
for _id, _r in catalog_boats.ASSETS_BOATS.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])


# ===== A city park and its trees (tools/catalog_park.py) =================================================================
import catalog_park  # noqa: E402

BUILD.update(catalog_park.BUILD_PARK)
PAINTS.update(catalog_park.PAINTS_PARK)
for _id, _r in catalog_park.ASSETS_PARK.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Street music, squares and river banks (tools/catalog_squares.py) ================================================
import catalog_squares  # noqa: E402

BUILD.update(catalog_squares.BUILD_SQUARES)
PAINTS.update(catalog_squares.PAINTS_SQUARES)
for _id, _r in catalog_squares.ASSETS_SQUARES.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== On the roofs of a city (tools/catalog_roofs.py) ==================================================================
import catalog_roofs  # noqa: E402

BUILD.update(catalog_roofs.BUILD_ROOFS)
PAINTS.update(catalog_roofs.PAINTS_ROOFS)
for _id, _r in catalog_roofs.ASSETS_ROOFS.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Rivers and harbors (tools/catalog_river.py) =====================================================================
import catalog_river  # noqa: E402

BUILD.update(catalog_river.BUILD_RIVER)
PAINTS.update(catalog_river.PAINTS_RIVER)
for _id, _r in catalog_river.ASSETS_RIVER.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Aircraft by era (tools/catalog_aircraft.py) =====================================================================
import catalog_aircraft  # noqa: E402

BUILD.update(catalog_aircraft.BUILD_AIRCRAFT)
PAINTS.update(catalog_aircraft.PAINTS_AIRCRAFT)
for _id, _r in catalog_aircraft.ASSETS_AIRCRAFT.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Things for a cat or a dog (tools/catalog_pet_things.py) ========================================================
import catalog_pet_things  # noqa: E402

BUILD.update(catalog_pet_things.BUILD_PET)
PAINTS.update(catalog_pet_things.PAINTS_PET)
for _id, _r in catalog_pet_things.ASSETS_PET.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== The rabbit and the macaw (tools/catalog_companions.py) =========================================================
import catalog_companions  # noqa: E402

BUILD.update(catalog_companions.BUILD_COMPANIONS)
PAINTS.update(catalog_companions.PAINTS_COMPANIONS)
for _id, _r in catalog_companions.ASSETS_COMPANIONS.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Parked and working vehicles by era (tools/catalog_curb.py) ======================================================
import catalog_curb  # noqa: E402

BUILD.update(catalog_curb.BUILD_CURB)
PAINTS.update(catalog_curb.PAINTS_CURB)
for _id, _r in catalog_curb.ASSETS_CURB.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Trains and trams by era (tools/catalog_rails.py) ================================================================
import catalog_rails  # noqa: E402

BUILD.update(catalog_rails.BUILD_RAILS)
PAINTS.update(catalog_rails.PAINTS_RAILS)
for _id, _r in catalog_rails.ASSETS_RAILS.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== More desk chairs (tools/catalog_chairs.py) =====================================================================
import catalog_chairs  # noqa: E402

BUILD.update(catalog_chairs.BUILD_CHAIRS)
PAINTS.update(catalog_chairs.PAINTS_CHAIRS)
for _id, _r in catalog_chairs.ASSETS_CHAIRS.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])

# ===== Farm, dock and boat-ramp vehicles by era (tools/catalog_work.py) ================================================
import catalog_work  # noqa: E402

BUILD.update(catalog_work.BUILD_WORK)
PAINTS.update(catalog_work.PAINTS_WORK)
for _id, _r in catalog_work.ASSETS_WORK.items():
    _a(_id, _r["name"], _r["type"], _r["tags"], _r["group"])
