"""Roadside (art/scripts/road_*.py; docs/assets/briefs/roadside.md): how the diner, gas station, garage, truck and highway sign models
are built, described and painted.

Plain data like catalog_camp.py; catalog.py merges BUILD_ROAD, ASSETS_ROAD and PAINTS_ROAD at its end. Ids here are written without RS_.
A further model adds its row with `_group` and its paint with `_paint`.

Color sections are "Name:swatch[:role]" (several swatches of one section joined with +), separated by "|", the one that changes first.
A family below is a set of presets by role, so that the models of one diner, station, garage or truck can be painted to match.
"""
import paints

COMMON_TAGS = "roadside highway"
# the condition the browser filters by: "new" unless a model is listed here
CONDITIONS = {"FuelPump_06": "damaged", "Billboard_03": "damaged", "TireStack_02": "weathered", "MileMarker_02": "weathered",
              **dict.fromkeys(("Milkshake_01", "Milkshake_02", "ServingTray_01", "Breakfast_01", "Breakfast_02", "Breakfast_03", "BluePlate_01"), "fresh")}
HEX = dict(paints.palette_entries())

# types, tags, variant groups, preset names and color lists written more than twice
PUMP_TYPE = "fuel/pump"
NEON_TYPE = "neon/sign"
DARK_OAK = "Dark oak"
BOOTH_TYPE = "seating/booth"
DINER_TABLE = "diner-table"
FRONT_COUNTER_TYPE = "counters/front"
DINER_COUNTER = "diner-counter"
MODULAR_TAGS = "modular chrome"
COFFEE_MACHINE = "coffee-machine"
COFFEE_TYPE = "counter-machines/coffee"
REGISTER_TYPE = "counter-machines/register"
CONDIMENT_TYPE = "tableware/condiment"
MEAL_TYPE = "tableware/meal"
COOKING_TYPE = "kitchen/cooking"
OIL_TYPE = "garage/oil"
SEMI_TRUCK = "semi-truck"
TRACTOR_TYPE = "trucks/tractor"
PRICE_SIGN = "price-sign"
NEON_DINER_TAGS = "glow night diner"
ROUTE_MARKER_TYPE = "highway/route-marker"
NUMBER_POST_TAGS = "number post"
ROUTE_MARKER = "route-marker"
GUIDE_SIGN_TYPE = "highway/guide-sign"
GUARD_RAIL_TYPE = "highway/guard-rail"
BLUE_SILVER = "Blue and silver"
RED_WHITE = "Red and white"
BLUE_WHITE = "Blue and white"
WHITE_BLUE = "White and blue"
RED_CREAM = "Red and cream"
LABEL_RED_FIRST = "label_red - - -"
ENAMEL_WHITE_FIRST = "enamel_white - - -"
BLACK_FIRST_OF_4 = "#2A2A2E - - -"
YELLOW_FIRST = "paint_yellow -"
BLACK_FIRST_OF_5 = "#2A2A2E - - - -"
ENAMEL_WHITE_MIDDLE = "- enamel_white -"
GREEN_FIRST = "tractor_green - -"
BLUE_FIRST_OF_3 = "truck_blue - -"
BLUE_FIRST_OF_4 = "truck_blue - - -"
BLACK_FIRST_OF_3 = "#2A2A2E - -"
LABEL_RED_FIRST_OF_3 = "label_red - -"
LABEL_WHITE_FIRST = "label_white -"
WEATHERED_PAIR = "#8A7A66 #5A5248"

BUILD_ROAD, ASSETS_ROAD, PAINTS_ROAD = {}, {}, {}


def _group(name, script, tags, rows):
    """One build group. Each row is (id, name, type, extra tags, variant group or None); `tags` go on every model of the group."""
    BUILD_ROAD[name] = {"script": script, "ids": [f"RS_{row[0]}" for row in rows]}
    for aid, label, type_, extra, group in rows:
        words = f"{COMMON_TAGS} {tags} {extra} {CONDITIONS.get(aid, 'new')}".split()
        ASSETS_ROAD[f"RS_{aid}"] = {"name": label, "type": f"roadside/{type_}", "tags": " ".join(dict.fromkeys(words)),
                                    "group": f"rs-{group}" if group else None}


# ----- models ----------------------------------------------------------------------------------------------------------------------

_group("road_fuel", "road_fuel.py", "gas station fuel forecourt", (
    ("FuelPump_01", "Gas pump, two-sided", PUMP_TYPE, "modern dispenser nozzle", "fuel-pump"),
    ("FuelPump_02", "Gas pump, slim", PUMP_TYPE, "modern dispenser nozzle", "fuel-pump"),
    ("FuelPump_03", "Gas pump, 1950s", PUMP_TYPE, "vintage retro globe nozzle", "fuel-pump"),
    ("FuelPump_04", "Gas pump, 1920s visible", PUMP_TYPE, "vintage antique glass globe lever", "fuel-pump"),
    ("FuelPump_05", "Diesel pump, truck", PUMP_TYPE, "modern high flow truck stop", "fuel-pump"),
    ("FuelPump_06", "Gas pump, abandoned", PUMP_TYPE, "vintage rusty broken wreck", "fuel-pump"),
    ("PumpIsland_01", "Pump island with guards", "fuel/island", "curb bollard hoop", None),
    ("FuelCanopy_01", "Gas station canopy, flat", "fuel/canopy", "modern roof lights", "fuel-canopy"),
    ("FuelCanopy_02", "Gas station canopy, butterfly", "fuel/canopy", "vintage retro 1950s roof wing", "fuel-canopy"),
    ("AirPump_01", "Air and water machine", "fuel/air", "modern tire inflator hose", "air-pump"),
    ("AirPump_02", "Air tower, 1950s", "fuel/air", "vintage retro tire inflator", "air-pump"),
    ("CarVacuum_01", "Coin car vacuum", "fuel/vacuum", "car wash cleaner coin", None),
    ("SqueegeeStand_01", "Windshield wash stand", "fuel/squeegee", "bucket towels squeegee", None),
    ("TankLids_01", "Fuel tank filler covers", "fuel/tank", "underground hatch slab", None),
    ("TankVents_01", "Fuel vent pipes", "fuel/tank", "underground rack", None),
    ("AttendantBooth_01", "Attendant booth", "fuel/booth", "cashier kiosk windows", None),
))

_group("road_shop", "road_shop.py", "gas station store outdoor", (
    ("IceChest_01", "Ice merchandiser, two doors", "storefront/ice", "freezer bags cold", "ice-chest"),
    ("IceChest_02", "Ice merchandiser, slant front", "storefront/ice", "freezer bags cold", "ice-chest"),
    ("PropaneCage_01", "Propane exchange cage", "storefront/propane", "tanks bottles gas rack", "propane-cage"),
    ("PropaneCage_02", "Propane cage, small", "storefront/propane", "tanks bottles gas rack", "propane-cage"),
    ("SodaChest_01", "Soda chest cooler, 1950s", "storefront/cooler", "vintage retro bottles ice drinks", None),
))

_group("road_vend", "road_vend.py", "vending machine coin", (
    ("SodaMachine_01", "Soda machine, 1950s", "vending/soda", "vintage retro bottles drinks", None),
    ("SnackMachine_01", "Snack vending machine", "vending/snack", "modern chips candy glass", None),
    ("CoffeeVendor_01", "Coffee vending machine", "vending/coffee", "hot drinks cup", None),
    ("GumballMachine_01", "Gumball machine", "vending/candy", "globe stand candy", "gumball"),
    ("GumballMachine_02", "Candy machines, row of three", "vending/candy", "gumball capsules nuts stand", "gumball"),
))

_group("road_street", "road_street.py", "storefront sidewalk", (
    ("NewsRack_01", "Newspaper boxes", "vending/newspaper", "paper rack stand news", None),
    ("Atm_01", "ATM", "vending/atm", "bank money modern cash machine", None),
    ("CoinRide_01", "Coin rocket ride", "storefront/ride", "kiddie child vintage", None),
    ("CoinViewer_01", "Coin scenic viewer", "storefront/viewer", "binoculars overlook lookout", None),
    ("PostcardRack_01", "Postcard rack", "storefront/rack", "souvenir spinner cards", None),
    ("FirewoodRack_01", "Firewood rack", "storefront/rack", "bundles logs sale", None),
))

_group("road_outside", "road_outside.py", "telephone payphone", (
    ("Payphone_01", "Wall payphone", "phones/payphone", "coin handset vintage", "payphone"),
    ("Payphone_02", "Pedestal payphone", "phones/payphone", "coin handset hood", "payphone"),
    ("PhoneBooth_01", "Phone booth, aluminum", "phones/booth", "glass folding door vintage", "phone-booth"),
    ("PhoneBooth_02", "Phone booth, wooden", "phones/booth", "indoor folding door vintage", "phone-booth"),
))

_group("road_diner", "road_diner.py", "diner restaurant furniture", (
    ("Booth_01", "Booth bench, single", BOOTH_TYPE, "vinyl retro", "booth"),
    ("Booth_02", "Booth bench, double", BOOTH_TYPE, "vinyl retro back-to-back", "booth"),
    ("Booth_03", "Booth, corner", BOOTH_TYPE, "vinyl retro l-shaped", "booth"),
    ("Booth_04", "Booth, half round", BOOTH_TYPE, "vinyl retro curved table", "booth"),
    ("Booth_05", "Booth, wooden high back", BOOTH_TYPE, "wood rustic", "booth"),
    ("BoothSet_01", "Booth set with table", BOOTH_TYPE, "vinyl retro food", "booth"),
    ("DinerTable_01", "Booth table", "tables/booth", "laminate chrome", DINER_TABLE),
    ("DinerTable_02", "Diner table, round", "tables/round", "laminate chrome pedestal", DINER_TABLE),
    ("DinerTable_03", "Diner table, square", "tables/square", "laminate chrome", DINER_TABLE),
    ("DinerChair_01", "Diner chair", "seating/chair", "chrome vinyl retro", None),
    ("DinerStool_01", "Counter stool", "seating/stool", "chrome vinyl swivel retro", "diner-stool"),
    ("DinerStool_02", "Counter stool with back", "seating/stool", "chrome vinyl swivel retro", "diner-stool"),
    ("HighChair_01", "Restaurant high chair", "seating/high-chair", "wood child baby", None),
    ("WaitBench_01", "Entry bench", "seating/bench", "vinyl waiting padded", None),
    ("DinerCounter_01", "Diner counter, straight", FRONT_COUNTER_TYPE, MODULAR_TAGS, DINER_COUNTER),
    ("DinerCounter_02", "Diner counter, corner", FRONT_COUNTER_TYPE, MODULAR_TAGS, DINER_COUNTER),
    ("DinerCounter_03", "Diner counter, rounded end", FRONT_COUNTER_TYPE, MODULAR_TAGS, DINER_COUNTER),
    ("DinerCounter_04", "Diner counter, gate", FRONT_COUNTER_TYPE, "modular chrome flap", DINER_COUNTER),
))

_group("road_display", "road_display.py", "diner restaurant", (
    ("BackCounter_01", "Steel back counter", "counters/back", "stainless cabinet drawers", None),
    ("PassWindow_01", "Kitchen pass window", "counters/pass", "wall heat lamps orders", None),
    ("PieCase_01", "Pie case, counter", "display/pie-case", "glass cake dessert", "pie-case"),
    ("PieCase_02", "Pie case, revolving", "display/pie-case", "glass cake dessert tall", "pie-case"),
    ("MenuBoard_01", "Wall menu board", "display/menu-board", "prices food sign", "menu-board"),
    ("MenuBoard_02", "Sidewalk menu board", "display/menu-board", "chalk a-frame sign", "menu-board"),
    ("HostStand_01", "Host stand", "display/host-stand", "lectern podium menus", None),
    ("DinerClock_01", "Neon wall clock", "display/clock", "retro chrome", None),
))

_group("road_counter", "road_counter.py", "diner counter restaurant", (
    ("CoffeeBrewer_01", "Coffee brewer, two burners", COFFEE_TYPE, "pots drip", COFFEE_MACHINE),
    ("CoffeeUrn_01", "Coffee urn, twin", COFFEE_TYPE, "tanks chrome", COFFEE_MACHINE),
    ("EspressoMachine_01", "Espresso machine", COFFEE_TYPE, "lever chrome", COFFEE_MACHINE),
    ("CoffeePot_01", "Coffee pot", "tableware/pot", "carafe glass", None),
    ("MilkshakeMixer_01", "Milkshake mixer, three spindles", "counter-machines/mixer", "retro malt", "mixer"),
    ("MilkshakeMixer_02", "Milkshake mixer, one spindle", "counter-machines/mixer", "retro malt", "mixer"),
    ("SodaFountain_01", "Soda fountain dispenser", "counter-machines/soda", "drinks levers modern", "soda-fountain"),
    ("SodaFountain_02", "Soda fountain, draft arms", "counter-machines/soda", "drinks marble vintage", "soda-fountain"),
    ("IceCreamFreezer_01", "Ice cream dipping cabinet", "counter-machines/ice-cream", "freezer tubs scoop", None),
    ("CashRegister_01", "Cash register, 1950s", REGISTER_TYPE, "vintage checkout brass", "register"),
    ("CashRegister_02", "Cash register, electronic", REGISTER_TYPE, "1980s checkout", "register"),
    ("CardTerminal_01", "Card payment terminal", REGISTER_TYPE, "modern screen reader", "register"),
    ("TableJukebox_01", "Tabletop jukebox", "counter-machines/jukebox", "music selector retro chrome", None),
    ("ServiceBell_01", "Service bell", "tableware/bell", "call desk", None),
    ("NapkinDispenser_01", "Napkin dispenser, tall", "tableware/napkins", "holder chrome", "napkins"),
    ("NapkinDispenser_02", "Napkin holder, flat", "tableware/napkins", "tray chrome", "napkins"),
))

_group("road_tableware", "road_tableware.py", "diner tableware food", (
    ("Milkshake_01", "Strawberry milkshake", "tableware/drink", "glass straw cherry", "milkshake"),
    ("Milkshake_02", "Chocolate shake and mixing cup", "tableware/drink", "glass straw steel", "milkshake"),
    ("SaltPepper_01", "Salt and pepper shakers", CONDIMENT_TYPE, "glass", None),
    ("SugarPourer_01", "Sugar pourer", CONDIMENT_TYPE, "glass", None),
    ("Creamer_01", "Creamer pitcher", CONDIMENT_TYPE, "milk steel", None),
    ("StrawJar_01", "Straw jar", CONDIMENT_TYPE, "glass striped", None),
    ("SqueezeBottles_01", "Ketchup and mustard bottles", CONDIMENT_TYPE, "squeeze sauce", None),
    ("CondimentCaddy_01", "Condiment caddy", "tableware/caddy", "ketchup mustard salt sugar", "caddy"),
    ("CondimentCaddy_02", "Condiment caddy with menus", "tableware/caddy", "ketchup mustard salt napkins", "caddy"),
    ("DonutStand_01", "Donut stand with dome", "tableware/stand", "cake glass donuts", None),
    ("TipJar_01", "Tip jar", "tableware/jar", "money coins bills glass", None),
    ("CoffeeCup_01", "Coffee cup and saucer", "tableware/cup", "mug spoon", None),
    ("DinerMenu_01", "Open diner menu", "tableware/menu", "laminated card", None),
    ("GuestCheck_01", "Guest check pad and tray", "tableware/check", "bill pen mints", None),
    ("ServingTray_01", "Burger tray", MEAL_TYPE, "fries shake lunch", None),
    ("Breakfast_01", "Bacon and eggs plate", MEAL_TYPE, "breakfast toast", "breakfast"),
    ("Breakfast_02", "Pancake stack", MEAL_TYPE, "breakfast syrup butter", "breakfast"),
    ("Breakfast_03", "Waffle plate", MEAL_TYPE, "breakfast berries", "breakfast"),
    ("BluePlate_01", "Meatloaf dinner plate", MEAL_TYPE, "special mash peas", None),
))

_group("road_kitchen", "road_kitchen.py", "diner kitchen commercial", (
    ("Griddle_01", "Flat top griddle", COOKING_TYPE, "grill stove", None),
    ("DeepFryer_01", "Deep fryer", COOKING_TYPE, "fries baskets", None),
    ("RangeHood_01", "Range hood", COOKING_TYPE, "exhaust vent", None),
    ("Range_01", "Six-burner range", COOKING_TYPE, "stove oven", None),
    ("ToasterConveyor_01", "Conveyor toaster", COOKING_TYPE, "bread toast", None),
    ("WaffleIron_01", "Waffle iron", COOKING_TYPE, "maker", None),
    ("TicketRail_01", "Order ticket rail", "kitchen/orders", "slips wall", None),
))

_group("road_kitchen_cold", "road_kitchen_cold.py", "diner kitchen commercial", (
    ("PrepTable_01", "Steel prep table", "kitchen/prep", "work stainless", None),
    ("SandwichUnit_01", "Sandwich prep fridge", "kitchen/prep", "cold table pans", None),
    ("KitchenFridge_01", "Reach-in fridge", "kitchen/cold", "refrigerator stainless", None),
    ("DishStation_01", "Three-bowl sink", "kitchen/wash", "dishwashing faucet", None),
    ("DishMachine_01", "Dish machine", "kitchen/wash", "dishwasher hood", None),
    ("WireShelf_01", "Wire storage shelf", "kitchen/storage", "rack cans sacks", None),
    ("BusCart_01", "Bussing cart", "kitchen/storage", "dishes cart", None),
))

_group("road_garage", "road_garage.py", "garage repair shop auto", (
    ("CarLift_01", "Two-post car lift", "garage/lift", "hoist mechanic", None),
    ("TireChanger_01", "Tire changer", "garage/tire-machine", "wheel mechanic", None),
    ("FloorJack_01", "Floor jack", "garage/jack", "rolling lift", "jack"),
    ("JackStands_01", "Jack stands, pair", "garage/jack", "support ratchet", "jack"),
    ("EngineHoist_01", "Engine hoist", "garage/crane", "motor lift chain", None),
    ("AirCompressor_01", "Air compressor", "garage/compressor", "tank motor", None),
    ("ToolCart_01", "Rolling tool cabinet", "garage/tools", "chest drawers", None),
    ("Creeper_01", "Mechanic's creeper", "garage/creeper", "board casters", None),
    ("OilDrain_01", "Rolling oil drain", OIL_TYPE, "funnel tank", None),
    ("OilRack_01", "Oil display rack", OIL_TYPE, "bottles cans shelf", "oil-rack"),
    ("OilRack_02", "Glass oil bottle carrier", OIL_TYPE, "vintage wire", "oil-rack"),
    ("BatteryCharger_01", "Battery charger", "garage/charger", "clamps wheels", None),
))

_group("road_tires", "road_tires.py", "tire wheel garage", (
    ("Tire_01", "Car tire", "tires/car", "rubber", "tire"),
    ("Tire_02", "Truck tire", "tires/truck", "rubber big", "tire"),
    ("Tire_03", "Whitewall wheel", "tires/car", "rim hubcap vintage", "tire"),
    ("Tire_04", "Truck wheel", "tires/truck", "rim hub big", "tire"),
    ("TireStack_01", "Tire stack", "tires/pile", "five", "tire-pile"),
    ("TireStack_02", "Tire heap", "tires/pile", "junk old", "tire-pile"),
    ("TireRack_01", "Tire rack", "tires/rack", "storage two-tier", None),
    ("WheelChocks_01", "Wheel chocks", "tires/chocks", "wedge rope truck", None),
))

_group("road_trucks", "road_trucks.py", "truck semi vehicle", (
    ("SemiTruck_01", "Semi tractor with sleeper", TRACTOR_TYPE, "conventional big rig diesel", SEMI_TRUCK),
))

_group("road_trucks2", "road_trucks2.py", "truck semi vehicle", (
    ("SemiTruck_02", "Semi tractor, flat-nose", TRACTOR_TYPE, "cab-over big rig diesel", SEMI_TRUCK),
    ("SemiTruck_03", "Semi tractor, 1950s day cab", TRACTOR_TYPE, "vintage retro big rig diesel", SEMI_TRUCK),
))

_group("road_trucks3", "road_trucks3.py", "truck vehicle", (
    ("TowTruck_01", "Tow truck with boom", "trucks/wrecker", "wrecker hook breakdown recovery", None),
    ("FuelTruck_01", "Fuel delivery truck", "trucks/tanker", "gasoline diesel hose reel", None),
))

_group("road_trailers", "road_trailers.py", "trailer truck freight", (
    ("Trailer_Reefer_01", "Refrigerated trailer", "trailers/van", "reefer semi cold", "trailer"),
    ("Trailer_Dry_01", "Short box trailer", "trailers/van", "dry van pup semi", "trailer"),
    ("Trailer_Cattle_01", "Livestock trailer", "trailers/livestock", "cattle semi", "trailer"),
    ("Trailer_Tanker_01", "Fuel tanker trailer", "trailers/tanker", "gasoline semi", "trailer"),
    ("Trailer_Tanker_02", "Milk tanker trailer", "trailers/tanker", "dairy semi stainless", "trailer"),
    ("Trailer_Flatbed_01", "Flatbed trailer with pipe", "trailers/flatbed", "load semi", "trailer"),
    ("Trailer_Stock_01", "Gooseneck stock trailer", "trailers/livestock", "pickup farm cattle", "trailer"),
))

_group("road_signs", "road_signs.py", "sign advertising", (
    ("Billboard_01", "Highway billboard, two-sided", "billboards/steel", "big catwalk lamps", "billboard"),
    ("Billboard_02", "Poster board on timber", "billboards/wood", "vintage coffee", "billboard"),
    ("Billboard_03", "Poster board, ruined", "billboards/wood", "abandoned torn broken", "billboard"),
    ("Billboard_04", "Small roadside billboard", "billboards/steel", "camping lamps", "billboard"),
    ("PriceSign_01", "Gas price sign, tall", "price-signs/pole", "station fuel", PRICE_SIGN),
    ("PriceSign_02", "Gas price sign, monument", "price-signs/monument", "station fuel brick", PRICE_SIGN),
    ("PriceSign_03", "Gas price sign, 1950s round", "price-signs/pole", "station fuel vintage", PRICE_SIGN),
    ("NeonSign_01", "Neon arrow", NEON_TYPE, "glow night bulbs", "neon"),
    ("NeonSign_02", "Neon coffee cup", NEON_TYPE, NEON_DINER_TAGS, "neon"),
    ("NeonSign_03", "Neon burger", NEON_TYPE, NEON_DINER_TAGS, "neon"),
    ("NeonSign_04", "Neon milkshake", NEON_TYPE, NEON_DINER_TAGS, "neon"),
    ("NeonSign_05", "Neon star", NEON_TYPE, "glow night", "neon"),
    ("NeonSign_06", "Neon cactus", NEON_TYPE, "glow night desert", "neon"),
    ("RoadsideSign_01", "Boomerang roadside sign", "billboards/pylon", "vintage retro arrow star", "roadside-sign"),
    ("RoadsideSign_02", "Motel roadside sign", "billboards/pylon", "vacancy vintage", "roadside-sign"),
))

_group("road_highway", "road_highway.py", "road traffic", (
    ("RouteMarker_01", "Route marker, county", ROUTE_MARKER_TYPE, "number post county", ROUTE_MARKER),
    ("RouteMarker_02", "Route marker, white shield", ROUTE_MARKER_TYPE, NUMBER_POST_TAGS, ROUTE_MARKER),
    ("RouteMarker_03", "Route marker, square", ROUTE_MARKER_TYPE, NUMBER_POST_TAGS, ROUTE_MARKER),
    ("RouteMarker_04", "Route junction marker", ROUTE_MARKER_TYPE, "number arrows post", ROUTE_MARKER),
    ("HighwayExitSign_01", "Highway exit sign", GUIDE_SIGN_TYPE, "ramp number arrow", None),
    ("OverheadSign_01", "Overhead sign gantry", GUIDE_SIGN_TYPE, "freeway lanes", None),
    ("GuideSign_01", "Distance guide sign", GUIDE_SIGN_TYPE, "miles places", None),
    ("ServiceSign_01", "Services sign", GUIDE_SIGN_TYPE, "gas food lodging", None),
    ("MileMarker_01", "Mile marker, steel", "highway/mile-marker", "post number", "mile-marker"),
    ("MileMarker_02", "Milestone", "highway/mile-marker", "stone old", "mile-marker"),
    ("GuardRailEnd_01", "Guard rail end, flared", GUARD_RAIL_TYPE, "terminal barrier", "guard-rail-end"),
    ("GuardRailEnd_02", "Guard rail end, impact head", GUARD_RAIL_TYPE, "terminal barrier", "guard-rail-end"),
    ("CableRail_01", "Cable guard rail", GUARD_RAIL_TYPE, "wire timber barrier", None),
    ("HistoryMarker_01", "Historical marker", "highway/marker", "plaque bronze", None),
    ("CallBox_01", "Highway call box", "highway/call-box", "emergency phone solar", None),
    ("AnimalSign_01", "Deer crossing sign", "highway/warning-sign", "wildlife diamond", "animal-sign"),
    ("AnimalSign_02", "Cattle crossing sign", "highway/warning-sign", "cow diamond farm", "animal-sign"),
    ("ArrowBoard_01", "Arrow board trailer", "highway/work-zone", "construction lamps", None),
))


# ----- preset families: {preset name: {role: swatch or hex}} ------------------------------------------------------------------------

def _family(roles, table):
    return {name: dict(zip(roles.split(), colors.split())) for name, colors in table}


# diner: a vinyl, a2 backrest, e end panels, l light panels, t tabletops
DINER = _family("a a2 e l t", (
    (RED_CREAM, "cloth_red flannel barn_red enamel_cream laminate"),
    ("Mint and cream", "#8FCBB0 #74B39A #5E9C84 enamel_cream #D5EBDD"),
    ("Turquoise and white", "#35A7A5 #2C8F8E #237775 enamel_white #E4F0EF"),
    ("Pink and black", "#E58FAA #D0748F #2E2E32 black #F2E1E5"),
    ("Mustard and brown", "#C9A02E #B18A22 wood_dark wood_dark #E3CFA0"),
))
# gas station: a body color, a2 its shade, l the second color
FUEL = _family("a a2 l", (
    (RED_WHITE, "label_red cloth_red label_white"),
    (BLUE_WHITE, "truck_blue #244B72 label_white"),
    ("Green and yellow", "tractor_green #326430 paint_yellow"),
    ("Orange and cream", "basket_orange #B85F22 enamel_cream"),
))
# shop equipment: a paint, a2 its shade
GARAGE = _family("a a2", (
    ("Red", "label_red cloth_red"), ("Blue", "truck_blue #244B72"), ("Black", "#2A2A2E #1B1B1E"),
    ("Orange", "basket_orange #B85F22"), ("Green", "tractor_green #326430"), ("Yellow", "paint_yellow #C29C2C"),
))
# trucks and trailers: a body or side walls, s stripe
TRUCK = _family("a s", (
    (RED_WHITE, "cloth_red paint_white"), (WHITE_BLUE, "enamel_white truck_blue"),
    (BLUE_SILVER, "truck_blue metal_galv"), ("Black and gold", "#242428 gold"),
    ("Green and cream", "#2F5F3A enamel_cream"), ("Yellow and black", "paint_yellow black"),
))
PHONE = _family("a a2", (
    ("Blue", "label_blue truck_blue"), ("Red", "label_red cloth_red"), ("Green", "tractor_green #326430"),
    ("Black", "#2A2A2E #1B1B1E"), ("Silver", "#B8BEC4 #8A9198"),
))
WOOD = _family("w w2", (
    ("Honey oak", "#C9974F #9C6F36"), ("Walnut", "#6B4A2E #4A3322"), ("Cherry", "#8A4030 #5F2A20"),
    ("Painted white", "#E6E2D6 #C9C4B6"), ("Weathered", "#8B8578 #6A655B"),
))
# neon tubes: n1 the outline, n2 and n3 the details
NEON = _family("n1 n2 n3", (
    ("Hot pink", "#FF5FA8 glow_white glow_cyan"), ("Ice blue", "#5AB8FF glow_white glow_violet"),
    ("Lime", "#B6F24A glow_amber glow_white"), ("Warm white", "#FFF1D0 glow_amber glow_red"),
    ("Violet", "glow_violet #FF5FA8 glow_amber"),
))


def _blend(color, toward, amount):
    """`color` (swatch or hex) moved `amount` of the way to `toward`."""
    a, b = (paints.colour(c, list(HEX.items())) for c in (color, toward))
    return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - amount) + int(b[i:i + 2], 16) * amount):02X}" for i in (1, 3, 5))


AGED = {"Sun-faded": ("#D8D2C0", 0.35), "Grimy": ("#5F5242", 0.35)}


def _paint(ids, base, sections, family=None, aged=(), **own):
    """One PAINTS entry for each of `ids` (without RS_). Presets: `own` (colors in section order, "-" keeps one; underscores in a name read as
    spaces), then the `family`'s schemes by role, then the `aged` looks. A scheme with the base's name, or one that changes nothing, is left out."""
    rows = [text.strip().split(":") for text in sections.split("|")]
    parts = {row[0]: tuple(row[1].split("+")) if "+" in row[1] else row[1] for row in rows}
    built = {name: HEX[value if isinstance(value, str) else value[0]] for name, value in ((r[0], parts[r[0]]) for r in rows)}
    presets = {}
    for name, colors in own.items():
        presets[name.replace("_", " ")] = {n: c for n, c in zip(parts, colors.split()) if c != "-"}
    for name, scheme in (family or {}).items():
        presets[name] = {r[0]: scheme[r[2]] for r in rows if len(r) > 2 and r[2] in scheme}
    for name in aged:
        presets[name] = {n: _blend(built[n], *AGED[name]) for n in parts}
    entries = list(HEX.items())
    changed = {name: {"set": swap} for name, swap in presets.items()
               if name != base and any(paints.colour(c, entries) != "#" + built[n].lstrip("#").upper() for n, c in swap.items())}
    for aid in ids.split():
        PAINTS_ROAD[f"RS_{aid}"] = {"base": base, "parts": parts, "presets": changed}


# ----- fuel and forecourt ----------------------------------------------------------------------------------------------------------

_paint("FuelPump_01", RED_WHITE, "Stripe:label_red:a|Header box:cloth_red:a2|Cabinet:enamel_white:l|End posts:label_white:l|Hoses:rubber", FUEL,
       aged=("Sun-faded",))
_paint("FuelPump_02", BLUE_WHITE, "Head band:truck_blue:a|Cap:cloth_red:a2|Head:enamel_white:l|Column:label_white:l|Hose:rubber", FUEL, aged=("Sun-faded",))
_paint("FuelPump_03", RED_WHITE, "Case:label_red:a|Lower door:cloth_red:a2|Globe faces:glow_white:l|Globe rim:fabric_red:a|Chrome bands:metal_galv", FUEL,
       aged=("Sun-faded",))
_paint("FuelPump_04", "Barn red", "Column:barn_red:a|Globe rim:fabric_red:a|Globe faces:glow_white:l|Iron base and rings:metal_dark|Fuel:clear_brown+glow_amber", FUEL,
       aged=("Sun-faded",))
_paint("FuelPump_05", "Steel and green", "Fuel band:tractor_green:a|Cabinet:metal_galv:l|Door:beard_grey:l|Nozzle grip:plant_green:a2|Cap and arm:metal_dark", FUEL,
       aged=("Grimy",))
_paint("FuelPump_06", "Rusted red", "Case:label_red:a|Lower door:cloth_red:a2|Faded paint:terracotta|Rust patches:rust|Dial face:khaki_dark",
       Rusted_blue="truck_blue #244B72 #7FA0BE - -", Rusted_green="tractor_green #326430 #8FAE7A - -", Rusted_orange="basket_orange #B85F22 #E0A870 - -")
_paint("PumpIsland_01", "Concrete and yellow", "Curb edge:paint_yellow|Curb:concrete|Hoop guards:metal_galv|Hoop collars:metal_dark",
       Red_edge=LABEL_RED_FIRST, Safety_orange="basket_orange - #E8922A -", Black_and_yellow="- - paint_yellow black", aged=("Grimy",))
_paint("FuelCanopy_01", RED_WHITE, "Color band:label_red:a|Fascia and ceiling:label_white:l|Columns and seams:office_grey|Base guards:paint_yellow|Downpipes:metal_dark",
       FUEL, aged=("Sun-faded",))
_paint("FuelCanopy_02", "Blue and cream", "Roof edge:truck_blue:a|Column collars:label_red:a2|Roof top:enamel_cream:l|Ceiling:label_white|Columns:enamel_white", FUEL,
       aged=("Sun-faded",))
_paint("AirPump_01", BLUE_WHITE, "Header:truck_blue:a|Cabinet:enamel_white:l|Face panel:grey_suit|Water hose:label_blue:a2|Air hose:rubber", FUEL,
       aged=("Sun-faded",))
_paint("AirPump_02", "Barn red", "Pillar and head:cloth_red:a|Chrome trim:metal_galv|Foot and hook:metal_dark|Dial face:paper:l|Hose:rubber", FUEL, aged=("Sun-faded",))
_paint("CarVacuum_01", "Blue and red", "Cap:truck_blue:a|Drum band:label_red:a2|Drum:metal_galv:l|Coin box:paint_yellow|Hose:rubber", FUEL, aged=("Grimy",))
_paint("SqueegeeStand_01", BLUE_WHITE, "Bucket:truck_blue:a|Towel box:label_white:l|Base and post:metal_dark|Squeegee head:paint_yellow", FUEL, aged=("Grimy",))
_paint("TankLids_01", "Color coded", "First ring:label_red:a|Middle ring:label_blue:a2|Third ring:paint_yellow:l|Cover plates:metal_galv|Slab:concrete", FUEL,
       aged=("Grimy",))
_paint("TankVents_01", "Steel", "Vent pipes:metal_galv|Frame:metal_dark|Clamps:paint_yellow|Footing:concrete",
       White_pipes=ENAMEL_WHITE_FIRST, Red_clamps="- - label_red -", aged=("Grimy",))
_paint("AttendantBooth_01", RED_WHITE, "Color band:label_red:a|Walls and roof cap:label_white:l|Frames and tray:metal_galv|Counter top:laminate|Stool seat:cloth_red:a2",
       FUEL, aged=("Sun-faded",))

# ----- storefront, vending and phones ------------------------------------------------------------------------------------------------

_paint("IceChest_01", WHITE_BLUE, "Icicle band:label_blue:a|Case and doors:enamel_white:l|Frost panels:egg_blue|Latches and hinges:metal_galv|Feet:metal_dark", FUEL,
       aged=("Sun-faded",))
_paint("IceChest_02", WHITE_BLUE, "Icicle band:label_blue:a|Case:enamel_white:l|Door:paint_white:l|Frost panel:egg_blue|Handle and hinge:metal_galv", FUEL,
       aged=("Sun-faded",))
_paint("PropaneCage_01 PropaneCage_02", "Steel gray", "Sign:label_red:a|Roof and collars:office_grey:l|Bars and shelves:metal_dark|Bottles:enamel_white|Flame symbol:label_white",
       FUEL, aged=("Grimy",))
_paint("SodaChest_01", RED_CREAM, "Tub and lids:cloth_red:a|Lining:enamel_cream:l|Legs and fittings:metal_galv|Bottles:glass_green|Emblem and caps:label_white", DINER,
       aged=("Sun-faded",))
_paint("SodaMachine_01", RED_CREAM, "Cabinet and door:cloth_red:a|Star and card:enamel_cream:l|Trim and fittings:metal_galv|Bottles:glass_green|Price figures:flannel", DINER,
       aged=("Sun-faded",))
_paint("SnackMachine_01", "Blue", "Cabinet and door:truck_blue:a|Lining and trays:office_dark|Coils and fittings:metal_galv|Keypad panel:office_grey|Slots:shoe_black",
       Red=LABEL_RED_FIRST, Black=BLACK_FIRST_OF_4, Green="tractor_green - - -", White=ENAMEL_WHITE_FIRST, aged=("Sun-faded",))
_paint("CoffeeVendor_01", "Coffee brown", "Cabinet and door:dark_brown:a|Picture panel:enamel_cream:l|Picture band:food_orange|Trim and fittings:metal_galv", DINER,
       aged=("Sun-faded",))
_paint("GumballMachine_01", "Red", "Base and body:cloth_red:a|Post and fittings:metal_galv", DINER, Blue="truck_blue -", Yellow=YELLOW_FIRST)
_paint("GumballMachine_02", "Mixed", "Left head:cloth_red:a|Middle head:label_blue|Right head:tractor_green|Posts and fittings:metal_galv|Stand base:metal_dark:e", DINER)
_paint("NewsRack_01", "Blue, red and yellow", "Left box:label_blue|Middle box:label_red|Right box:paint_yellow|Stand:metal_dark|Coin boxes and handles:metal_galv",
       All_blue="truck_blue truck_blue truck_blue - -", All_red="label_red - label_red - -", Greens="tractor_green #5E8C4A #7FA98A - -",
       Black_and_white="#2A2A2E #E6E2D6 #5C6066 - -", aged=("Sun-faded",))
_paint("Atm_01", "Blue", "Cabinet and head:truck_blue:a|Hood:office_dark|Safe door:office_grey:l|Topper:glow_white|Topper symbol:label_red", FUEL, Black=BLACK_FIRST_OF_5)
_paint("CoinRide_01", BLUE_WHITE, "Plinth:truck_blue:a|Nose and fins:label_red:a2|Rocket body:enamel_white:l|Coin box:paint_yellow|Saddle:black", FUEL, aged=("Sun-faded",))
_paint("CoinViewer_01", "Blue", "Head:label_blue:a|Post and yoke:metal_galv|Foot and step:metal_dark|Coin box:paint_yellow", GARAGE, Silver="#B8BEC4 - - -")
_paint("PostcardRack_01", "Red", "Spine and finial:cloth_red|Pockets:metal_galv|Foot and post:metal_dark",
       Blue=BLUE_FIRST_OF_3, Green=GREEN_FIRST, White=ENAMEL_WHITE_MIDDLE, Black="#2A2A2E #5C6066 -")
_paint("FirewoodRack_01", "Black rack", "Rack:metal_dark|Straps:paint_yellow|Price card:label_white|Bark:bark",
       Red_rack=LABEL_RED_FIRST, Green_rack="tractor_green label_white - -", Blue_straps="- truck_blue - -", Birch="- - - #D8D4C4")
_paint("Payphone_01", "Blue", "Shell:label_blue:a|Hood:metal_dark|Case:black|Handset:shoe_black|Fittings and cord:metal_galv", PHONE)
_paint("Payphone_02", "Blue", "Hood:label_blue:a|Hood cheeks:office_grey|Case:black|Handset:shoe_black|Post and cord:metal_galv", PHONE)
_paint("PhoneBooth_01", "Blue", "Wall panels:label_blue:a|Door panels:truck_blue:a2|Frame:metal_galv|Roof:office_grey|Door frames:siding_grey", PHONE, aged=("Grimy",))
_paint("PhoneBooth_02", DARK_OAK, "Frame and rails:wood_dark:w2|Raised panels:wood_light:w|Panel grounds:brown_coat:w2|Seat cushion:fabric_red|Brass fittings:gold", WOOD)

# ----- diner room -------------------------------------------------------------------------------------------------------------------

_BOOTH = "|Backrest:flannel:a2|Base panel:enamel_cream:l|End panels:barn_red:e"
_paint("Booth_01 Booth_03", RED_CREAM, "Seat:cloth_red:a" + _BOOTH + "|Back panel:laminate:t", DINER, aged=("Sun-faded",))
_paint("Booth_02", RED_CREAM, "Seats:cloth_red:a|Backrests:flannel:a2|Base panels:enamel_cream:l|End panels:barn_red:e|Back filler:laminate:t", DINER,
       aged=("Sun-faded",))
_paint("Booth_04", RED_CREAM, "Seat:cloth_red:a|Backrest:flannel:a2|Base panel:enamel_cream:l|Table column:beard_grey|Back and tabletop:laminate:t", DINER, aged=("Sun-faded",))
_paint("BoothSet_01", RED_CREAM, "Seats:cloth_red:a|Backrests:flannel:a2|Bases and wall:enamel_cream:l|End panels:barn_red:e|Backs and tabletop:laminate:t", DINER,
       aged=("Sun-faded",))
_paint("Booth_05", DARK_OAK, "End boards:wood_dark:w2|Back boards:wood_light:w|Seat planks:log:w|Rails:bark:w2|Coat hook:copper", WOOD)
_paint("DinerTable_01", RED_CREAM, "Tabletop:laminate:t|Edge and leg:metal_galv|Leg foot:metal_dark|Wall bracket:office_grey", DINER)
_paint("DinerTable_02", RED_CREAM, "Tabletop:laminate:t|Edge and column:metal_galv|Foot:metal_dark", DINER)
_paint("DinerTable_03", RED_CREAM, "Tabletop:laminate:t|Edge and legs:metal_galv|Apron:office_grey|Glides:black", DINER)
_paint("DinerChair_01", RED_CREAM, "Seat pad:cloth_red:a|Back pad:flannel:a2|Back stripe:enamel_cream:l|Frame:metal_galv|Seat board:office_dark", DINER,
       aged=("Sun-faded",))
_paint("DinerStool_01", RED_CREAM, "Seat cushion:cloth_red:a|Cushion piping:enamel_cream:l|Column:office_grey|Base:metal_galv|Foot ring:siding_grey", DINER,
       aged=("Sun-faded",))
_paint("DinerStool_02", RED_CREAM, "Seat cushion:cloth_red:a|Back pad:flannel:a2|Column:office_grey|Base and stays:metal_galv|Foot ring:siding_grey", DINER,
       aged=("Sun-faded",))
_paint("HighChair_01", DARK_OAK, "Seat and back:wood_light:w|Legs and rails:wood_dark:w2|Safety straps:leather_brown", WOOD)
_paint("WaitBench_01", RED_CREAM, "Cushion:cloth_red:a|Cushion piping:enamel_cream:l|Apron:wood_dark:e|Legs:metal_galv", DINER, aged=("Sun-faded",))
_paint("DinerCounter_01 DinerCounter_02 DinerCounter_03", RED_CREAM,
       "Front band:cloth_red:a|Front panel:enamel_cream:l|Countertop:laminate:t|Kick plate:hair_grey|Edge and stripes:metal_galv", DINER)
_paint("DinerCounter_04", RED_CREAM, "Gate band:cloth_red:a|Gate panel:enamel_cream:l|Countertop:laminate:t|Kick blocks:hair_grey|Edge and hinges:metal_galv", DINER)
_paint("BackCounter_01", "Stainless", "Top and fronts:metal_galv|Cabinet and drawers:office_grey|Kick plate:hair_grey|Napkins:enamel_cream",
       Black_enamel="- #2A2A2E - -", White_enamel="- enamel_white - -", Copper_fronts="copper wood_dark - -", aged=("Grimy",))
_paint("PassWindow_01", "Teal and cream", "Lower wall:trailer_teal:a|Wall:enamel_cream:l|Lamp shades:label_red:a2|Shutter box:office_grey|Steelwork:metal_galv", DINER)
_paint("PieCase_01", "Chrome", "Base:metal_galv:a|Case frame:office_grey:l|Shelves:hair_grey|Pie tins:fabric_grey", DINER)
_paint("PieCase_02", "Chrome and red", "Base band:label_red:a|Case and posts:metal_galv|Decks and shelves:office_grey:l|Plinth and knob:black", DINER)
_paint("MenuBoard_01", "Wood and white", "Panel headers:cloth_red:a|Panels:enamel_white:l|Frame:wood_dark:e|Rails:metal_galv|Coffee:dark_brown", DINER)
_paint("MenuBoard_02", "Chalk on oak", "Front frame:wood_light:a|Back frame:wood_dark:e|Chalkboard:black|Chalk writing:label_white|Chalk drawing:paint_yellow", DINER,
       Green_board="- - #2F4A38 - -")
_paint("HostStand_01", "Oak", "Sides and front:wood_light:w|Plinth and top:wood_dark:w2|Lamp shade:fabric_green|Menu pocket:fabric_brown|Lamp and knob:copper", WOOD)
_paint("DinerClock_01", "Red neon", "Neon tube:glow_red:n1|Face:porcelain|Case:metal_galv|Figures and hands:black", NEON)

# ----- counter machines ------------------------------------------------------------------------------------------------------------

_paint("CoffeeBrewer_01", "Chrome", "Body:metal_galv:a|Warmers and basket:black+rubber|Regular handle:shoe_black|Decaf handle:food_orange", DINER)
_paint("CoffeeUrn_01", "Chrome", "Base stripe:label_red:a|Base:office_dark:e|Tanks and lids:metal_galv|Bands and fittings:metal_dark|Faucets and knobs:black", DINER,
       Copper="- - copper - -")
_paint("EspressoMachine_01", "Red and chrome", "Side cheeks:label_red:a|Cup stripes:cloth_red:a2|Cups:porcelain:l|Case:metal_galv|Handles and knobs:black", DINER)
_paint("CoffeePot_01", "Black handle", "Handle:black", Orange_handle="food_orange", Green_handle="tractor_green", Brown_handle="wood_dark")
_paint("MilkshakeMixer_01 MilkshakeMixer_02", "Teal", "Stand and heads:trailer_teal:a|Cups:metal_galv|Trim:office_grey:l|Spindles:hair_grey|Switches:black", DINER)
_paint("SodaFountain_01", "Stainless", "Cabinet:metal_galv:a|Head panel:office_dark:e|Levers and nozzles:black|Ice lid:office_grey", DINER)
_paint("SodaFountain_02", "Marble", "Counter block:porcelain:t|Veins:hair_grey|Plinth:office_grey:a|Arms and grate:metal_galv+fur_grey", DINER)
_paint("IceCreamFreezer_01", "White and pink", "Front stripe:fabric_pink:a|Cabinet:enamel_white:l|Thin stripe:trailer_teal:a2|Kickplate:office_dark|Deck and lids:metal_galv",
       DINER)
_paint("CashRegister_01", "Brass", "Body and drawer:copper|Marble shelf:porcelain|Trim and crank:metal_galv|Right keys:label_red|Plain keys:paint_white",
       Nickel="#B8BEC4 - - - -", Gilt="gold - - - -", Black_enamel=BLACK_FIRST_OF_5, Green_enamel="#3F6A52 - - - -")
_paint("CashRegister_02", "Cream", "Body:enamel_cream|Drawer front:office_grey|Keyboard and pole:office_dark|Side keys:fabric_blue",
       Gray="#B8BBBE #8A8D91 - -", Black="#2A2A2E #5C6066 #1B1B1E -", White="enamel_white enamel_white - -")
_paint("CardTerminal_01", "Dark gray", "Stand and frame:office_dark|Reader:black|Screen:screen|Lead:fabric_grey",
       White="enamel_white #B8BBBE - -", Silver="#B8BEC4 #5C6066 - -", Blue=BLUE_FIRST_OF_4)
_paint("TableJukebox_01", "Chrome and red", "Fins and sides:cloth_red:a|Case:metal_galv|Inside and panel:office_dark|Back pages:enamel_cream:l", DINER)
_paint("ServiceBell_01", "Chrome", "Dome:metal_galv|Foot:black|Plunger:metal_dark", Brass="gold - -", Red_foot="- label_red -", Copper="copper - -")
_paint("NapkinDispenser_01", "Chrome", "Case and faces:metal_galv:a|Foot:metal_dark|Napkins:paper+paint_white", DINER)
_paint("NapkinDispenser_02", "Chrome", "Tray and bar:metal_galv:a|Bar weight:black|Napkins:paper+paint_white", DINER)

# ----- tableware -------------------------------------------------------------------------------------------------------------------

_paint("Milkshake_01", "Strawberry", "Shake:pink|Straw stripes:label_red|Topping:paint_white",
       Chocolate="#7A4A2E - -", Vanilla="#EBDDB5 - -", Mint="#9FD3B8 tractor_green -", Banana="#F0CE3C paint_yellow -")
_paint("Milkshake_02", "Chocolate", "Shake:brown_coat+clear_brown|Straw stripes:label_red|Mixing cup:metal_galv",
       Strawberry="pink - -", Vanilla="#EBDDB5 - -", Mint="#9FD3B8 tractor_green -")
_paint("SaltPepper_01", "Steel caps", "Caps:metal_galv|Salt:paint_white|Pepper:dark_brown", Brass_caps="gold - -", Black_caps=BLACK_FIRST_OF_3, Red_caps=LABEL_RED_FIRST_OF_3)
_paint("SugarPourer_01", "Steel top", "Top and spout:metal_galv|Flap:metal_dark|Sugar:paint_white", Brass="gold copper -", Black="#2A2A2E #5C6066 -", Brown_sugar="- - #B07A45")
_paint("Creamer_01", "Steel", "Pitcher:metal_galv|Lid:metal_dark", White="enamel_white #B8BBBE", Copper="copper rust_dark", Blue="truck_blue navy")
_paint("StrawJar_01", "Red stripes", "Straw stripes:label_red|Straws:paint_white|Lid:metal_galv", Blue_stripes=BLUE_FIRST_OF_3, Green_stripes=GREEN_FIRST,
       Yellow_stripes="paint_yellow - -", Pink_stripes="#E58FAA - -")
_paint("SqueezeBottles_01", "Classic", "Ketchup bottle:label_red|Ketchup cap:cap_red|Mustard bottle:paint_yellow",
       Barbecue="rust_dark dark_brown -", Green_relish="- - tractor_green", White_mayo="- - #EBDDB5")
_paint("CondimentCaddy_01", "Chrome wire", "Wire:metal_galv:a|Mustard:paint_yellow|Sweetener packets:pink|Middle packet:fabric_blue", DINER, Black_wire=BLACK_FIRST_OF_4)
_paint("CondimentCaddy_02", "Chrome wire", "Wire:metal_galv:a|Front menu:navy:e|Mustard:paint_yellow|Napkins:paper", DINER, Black_wire=BLACK_FIRST_OF_4)
_paint("DonutStand_01", "White china", "Rim band:cloth_red:a|Stand:porcelain:l|Knob:metal_galv|Strawberry icing:pink|Chocolate icing:fabric_brown", DINER)
_paint("TipJar_01", "Bills and coins", "Bills:fabric_green|Coins:gold", Blue_bills="#5A7A98 -", Silver_coins="- #B8BEC4")
_paint("CoffeeCup_01", "Red stripes", "Stripes:cloth_red:a|Cup and saucer:porcelain:l|Coffee:hair_black|Spoon:metal_galv", DINER)
_paint("DinerMenu_01", "Navy", "Covers:navy:a|Headings:label_red:a2|Pages:paper|Text lines:hair_grey", DINER, Black=BLACK_FIRST_OF_4)
_paint("GuestCheck_01", "Black tray", "Tray:black|Pad back:fabric_brown|Check heads:label_red|Mint stripes:plant_green",
       Red_tray=LABEL_RED_FIRST, Blue_tray="truck_blue - label_blue -", Brown_tray="wood_dark - - -")
_paint("ServingTray_01", "Blue tray", "Tray:tile_blue:a|Rim band:label_blue:a2|Plate:porcelain", DINER, Black_tray=BLACK_FIRST_OF_3)
_paint("Breakfast_01 Breakfast_02 Breakfast_03 BluePlate_01", "Red band", "Rim band:cloth_red:a|Plate:porcelain:l", DINER, Blue_band="truck_blue -")

# ----- kitchen ---------------------------------------------------------------------------------------------------------------------

_paint("Griddle_01", "Stainless", "Case and guard:metal_galv|Legs:office_grey|Stand shelf:siding_grey|Knobs and handles:black",
       Black_enamel="#2A2A2E #5C6066 - -", Red_knobs="- - - label_red", aged=("Grimy",))
_paint("DeepFryer_01", "Stainless", "Cabinet and tank:metal_galv|Knobs and grips:black|Oil:golden", Black_enamel=BLACK_FIRST_OF_3, Red_grips="- label_red -", aged=("Grimy",))
_paint("RangeHood_01", "Stainless", "Canopy:metal_galv|Filters:office_grey|Duct collar:fur_grey|Fire pipe:label_red", Copper="copper #8A5030", Black="#2A2A2E #5C6066", aged=("Grimy",))
_paint("Range_01", "Stainless", "Body:metal_galv|Legs and hinges:office_grey|Door handles:hair_grey|Stock pot:grey_cat|Knobs and handles:black",
       Black_enamel=BLACK_FIRST_OF_5, Red_enamel="label_red - - - -", Blue_enamel="truck_blue - - - -", aged=("Grimy",))
_paint("ToasterConveyor_01", "Stainless", "Cheeks and cover:metal_galv|Belt and tray:office_grey+siding_grey|Knobs:black", Black=BLACK_FIRST_OF_3, Red=LABEL_RED_FIRST_OF_3,
       aged=("Grimy",))
_paint("WaffleIron_01", "Chrome", "Base and lid:metal_galv|Handles:black|Trim ring:office_grey", Black=BLACK_FIRST_OF_3, Red=LABEL_RED_FIRST_OF_3, Mint="#8FCBB0 - -")
_paint("TicketRail_01", "Steel", "Rail:metal_galv|End caps:metal_dark|Marbles:label_blue", Red_marbles="- - label_red", Black="#2A2A2E #1B1B1E -", Brass="gold copper -")
_paint("PrepTable_01", "Wood board", "Cutting board:wood_light|Top and drawer front:metal_galv+beard_grey|Knife handle:black",
       Green_board=GREEN_FIRST, Blue_board=BLUE_FIRST_OF_3, White_board="enamel_white - -", Red_board=LABEL_RED_FIRST_OF_3)
_paint("SandwichUnit_01", "Stainless", "Case and doors:metal_galv|Cutting board:wood_light|Lid:siding_grey", White_board=ENAMEL_WHITE_MIDDLE,
       Black_case="#4A4C52 - #2A2A2E", White_case="enamel_white - #D8D8D4")
_paint("KitchenFridge_01", "Stainless", "Case and doors:metal_galv|Shelves and hinges:office_grey", White="enamel_white -", Black="#3A3C42 -",
       Retro_mint="#8FCBB0 -", aged=("Grimy",))
_paint("DishStation_01", "Stainless", "Deck and bowls:metal_galv|Legs:office_grey|Plates:porcelain", Satin="#98A0A6 #8A8D91 -", aged=("Grimy",))
_paint("DishMachine_01", "Stainless", "Hood and tank:metal_galv|Legs:office_grey|Hood handle:black", Red_handle="- - label_red",
       Black="#3A3C42 - -", aged=("Grimy",))
_paint("WireShelf_01", "Chrome", "Posts and shelves:office_grey|Tins:metal_galv|Sacks:tan_uniform+linen", Black_wire=BLACK_FIRST_OF_3, Green_coated="#3F7D5A - -",
       aged=("Grimy",))
_paint("BusCart_01", "Gray tubs", "Tubs:fabric_grey|Frame:office_grey|Dishes:porcelain", Black_tubs=BLACK_FIRST_OF_3, Blue_tubs=BLUE_FIRST_OF_3,
       Brown_tubs="wood_dark - -", Red_tubs=LABEL_RED_FIRST_OF_3)

# ----- garage and tires ------------------------------------------------------------------------------------------------------------

_paint("CarLift_01", "Blue and yellow", "Posts:truck_blue:a|Carriages:label_blue:a2|Swing arms and tank:paint_yellow|Beam and plates:metal_dark|Pads:rubber", GARAGE)
_paint("TireChanger_01", "Red", "Cabinet and column:label_red:a|Table and bars:metal_galv|Jaws and base:metal_dark|Hose:shoe_black|Knob:black", GARAGE, aged=("Grimy",))
_paint("FloorJack_01", "Red", "Frame:label_red:a|Lifting arm:paint_yellow|Handle and shafts:metal_galv|Saddle and forks:metal_dark|Grip:black", GARAGE)
_paint("JackStands_01", "Red", "Legs and collars:label_red:a|Posts:metal_galv|Saddles and plates:metal_dark", GARAGE)
_paint("EngineHoist_01", "Red", "Crane:label_red:a|Valve cover:cloth_red|Chain:office_dark|Pins and ram rod:metal_galv|Ram barrel:black", GARAGE)
_paint("AirCompressor_01", "Red", "Tank:label_red:a|Motor:label_blue|Belt guard:paint_yellow|Foot and bands:metal_dark|Hose:black", GARAGE)
_paint("ToolCart_01", "Red", "Cabinet and drawers:label_red:a|Lid:cloth_red:a2|Handles and tools:metal_galv|Drawer trays:office_grey|Screwdriver grips:paint_yellow", GARAGE)
_paint("Creeper_01", "Red", "Frame:label_red:a|Headrest:cloth_red:a2|Board pad:black|Caster wheels:rubber", GARAGE)
_paint("OilDrain_01", "Red", "Tank:label_red:a|Base and sleeve:metal_dark|Funnel and grip:black|Pipe and fittings:metal_galv", GARAGE, aged=("Grimy",))
_paint("OilRack_01", "Mixed goods", "Sign:cloth_red:a|Shelves:office_grey|First goods:paint_yellow|Third goods:truck_blue|Posts:metal_dark",
       GARAGE, aged=("Sun-faded",))
_paint("OilRack_02", "Amber oil", "Oil:cheese_rind|Wire carrier:metal_dark|Spouts:metal_galv|Handle grip:wood_dark",
       Dark_oil="#5A3A1E - - -", Red_fluid="#A8352E - - -", Chrome_carrier="- #A9B4BC - -", Red_carrier="- label_red - -")
_paint("BatteryCharger_01", "Red", "Case:label_red:a|Frame and hooks:metal_dark|Meter faces:label_white|Positive grips:cloth_red:a2", GARAGE)
_paint("Tire_01", "Plain", "Sidewall band:office_dark|Tread and walls:rubber", Whitewall=LABEL_WHITE_FIRST, Red_line="label_red -", Yellow_letters=YELLOW_FIRST,
       Dusty=WEATHERED_PAIR)
_paint("Tire_02", "Plain", "Sidewall band:black_c|Tread and walls:rubber", Whitewall=LABEL_WHITE_FIRST, Yellow_line=YELLOW_FIRST, Dusty=WEATHERED_PAIR)
_paint("Tire_03", "Red wheel", "Wheel:label_red|Whitewalls:label_white|Hubcap:metal_galv|Tread and walls:rubber",
       Cream_wheel="enamel_cream - - -", Black_wheel=BLACK_FIRST_OF_4, Turquoise_wheel="#35A7A5 - - -", Blue_wheel=BLUE_FIRST_OF_4, Blackwall="- #2E2E32 - -")
_paint("Tire_04", "Steel wheel", "Wheel:office_grey|Hub:metal_dark|Studs and cap:metal_galv|Sidewall band:black_c",
       White_wheel=ENAMEL_WHITE_FIRST, Black_wheel=BLACK_FIRST_OF_4, Red_wheel=LABEL_RED_FIRST, Polished="#D4D8DC #8A9198 #E8EAEC -")
_paint("TireStack_01 TireStack_02", "Plain", "Sidewall bands:black_c|Tread and walls:rubber", Whitewalls=LABEL_WHITE_FIRST, Dusty=WEATHERED_PAIR,
       Red_line="label_red -")
_paint("TireRack_01", "Blue rack", "Frame:truck_blue:a|Rails:metal_galv|Sidewall bands:black_c|Foot plates:metal_dark", GARAGE)
_paint("WheelChocks_01", "Yellow", "Wedges:paint_yellow:a|Rope:straw|Rope eyes:metal_dark", GARAGE)

# ----- trucks and trailers ---------------------------------------------------------------------------------------------------------

_paint("SemiTruck_01", RED_WHITE, "Body:cloth_red:a|Stripe:paint_white:s|Fuel tanks:office_grey|Rims and hubs:beard_grey|Bumper and grille:metal_galv", TRUCK)
_paint("SemiTruck_02", BLUE_WHITE, "Cab:truck_blue:a|Stripe:paint_white:s|Fuel tanks:office_grey|Rims and hubs:beard_grey|Bumper and grille:metal_galv", TRUCK)
_paint("SemiTruck_03", "Green and cream", "Cab and fenders:tractor_green:a|Stripe and visor:cream:s|Fuel tank:office_grey|Rims and hubs:beard_grey|Bumper and grille:metal_galv", TRUCK)
_paint("TowTruck_01", "White and red", "Cab and body:paint_white:a|Stripe:fabric_red:s|Boom:barn_red|Fuel tanks:office_grey|Rims and hubs:beard_grey",
       {name: scheme for name, scheme in TRUCK.items() if name != BLUE_SILVER})
_paint("FuelTruck_01", "Orange and white", "Cab and tank band:food_orange:a|Cab stripe:paint_white:s|Tank:enamel_white|Fuel tank:office_grey|Rims and hubs:beard_grey",
       {name: scheme for name, scheme in TRUCK.items() if name != BLUE_SILVER})
_paint("Trailer_Reefer_01", WHITE_BLUE, "Side walls:enamel_white:a|Stripe:truck_blue:s|Roof:porcelain|Rear doors:egg_white:a|Rims and hubs:beard_grey", TRUCK)
_paint("Trailer_Dry_01", "White and red", "Side walls:paint_white:a|Stripe:cloth_red:s|Roof:porcelain|Rear door:egg_white:a|Rims and hubs:beard_grey", TRUCK)
_paint("Trailer_Cattle_01", "Aluminum", "Side sheets and bars:metal_galv:a|Stripe:truck_blue:s|Roof:porcelain|Rear door:egg_white|Rims and hubs:beard_grey", TRUCK)
_paint("Trailer_Tanker_01", "Polished steel", "Tank shell:metal_galv:a|Stripe:cloth_red:s|Lids and valve cover:office_grey|Catwalk:concrete|Rims and hubs:beard_grey", TRUCK)
_paint("Trailer_Tanker_02", "Stainless", "Tank and cabinet:metal_galv:a|Bands:siding_grey:s|Lid and cabinet doors:office_grey|Catwalk:concrete|Rims and hubs:beard_grey",
       TRUCK)
_paint("Trailer_Flatbed_01", "Blue rails", "Side rails:truck_blue:a|Straps:paint_yellow:s|Pipes and winch drums:siding_grey|Deck planks:wood_light|Headboard and pockets:office_grey",
       TRUCK)
_paint("Trailer_Stock_01", WHITE_BLUE, "Side walls and bars:enamel_white:a|Stripe and slide gate:truck_blue:s|Roof:porcelain|Posts and gate frame:office_grey|Rims and hubs:beard_grey",
       TRUCK)

# ----- billboards, price signs, neon and roadside signs -----------------------------------------------------------------------------

_paint("Billboard_01", "Desert evening", "Sky:tile_blue|Sunset band:food_orange|Mountains:grape_purple|Sun:lamp_shade|Column and beam:metal_dark",
       Night="navy #6E4FA0 #2B3A55 #E6E2D6 -", Sunrise="#F4C7A0 #E8705A #8E5A6E #FFE08A -", Green_hills="#8CC8E8 #A8C86A #3F7D3A #FFE08A -", aged=("Sun-faded",))
_paint("Billboard_02 Billboard_03", "Teal coffee", "Poster background:trailer_teal|Sun rays:enamel_cream|Cup and star:label_red|Coffee:brown_coat|Posts and braces:wood_dark",
       Red_poster="cloth_red - enamel_cream - -", Blue_poster="truck_blue - paint_yellow - -", Green_poster="tractor_green - basket_orange - -",
       Mustard_poster="fabric_mustard - barn_red - -", aged=("Sun-faded",))
_paint("Billboard_04", "Night camp", "Night sky:navy|Ground:leaf_dark|Pine trees:pine|Tent:food_orange|Moon and text:lamp_shade",
       Daytime="#8CC8E8 grass - - label_white", Sunset="#C0643A #5F4A30 #33402A label_red -", Snowfield="#56708F #E6E2D6 - truck_blue -", aged=("Sun-faded",))
_paint("PriceSign_01", RED_WHITE, "Brand panel:label_red:a|Price panel:enamel_white|Emblem and figures:label_white:l|Sign case:metal_galv|Posts:office_grey", FUEL,
       aged=("Sun-faded",))
_paint("PriceSign_02", BLUE_WHITE, "Brand band:label_blue:a|Price panel:enamel_white|Emblem and figures:label_white:l|Brick base:brick|Cap stones:concrete", FUEL,
       aged=("Sun-faded",))
_paint("PriceSign_03", "Teal and cream", "Outer ring:trailer_teal:a|Disc middle:cream:l|Price board:enamel_cream:l|Rim and trim:metal_galv|Pole:office_grey", FUEL,
       aged=("Sun-faded",))
_NEON_BACK = "|Backing plate:shadow|Transformer box:metal_dark"
_paint("NeonSign_01", "Classic", "Arrow outline:glow_red:n1|Inner lines:glow_cyan:n2|Bulbs:glow_amber:n3" + _NEON_BACK, NEON)
_paint("NeonSign_02", "Classic", "Cup and handle:glow_white:n1|Saucer:glow_cyan:n2|Steam:glow_amber:n3|Coffee line:glow_red|Backing plate:shadow", NEON)
_paint("NeonSign_03", "Classic", "Buns:glow_amber:n1|Lettuce:glow_green|Patty:glow_red|Sesame seeds:glow_white|Backing plate:shadow", NEON)
_paint("NeonSign_04", "Classic", "Glass outline:glow_cyan:n1|Swirl topping:glow_white:n2|Cherry:glow_red|Straw:glow_amber:n3|Backing plate:shadow", NEON)
_paint("NeonSign_05", "Classic", "Outer star:glow_amber:n1|Inner star:glow_white:n2|Rays:glow_violet:n3" + _NEON_BACK, NEON)
_paint("NeonSign_06", "Classic", "Cactus:glow_green:n1|Sun:glow_red:n2|Ground:glow_amber:n3" + _NEON_BACK, NEON)
_paint("RoadsideSign_01", "Teal and red", "Boomerang panel:trailer_teal:a|Arrow:label_red:a2|Panel inset:enamel_cream:l|Star burst:paint_yellow|Masts:office_grey", FUEL,
       Turquoise_and_pink="#35A7A5 #E58FAA - - -", aged=("Sun-faded",))
_paint("RoadsideSign_02", "Blue and red", "Top panel:label_blue:a|Middle panel:cloth_red:a2|Lower panel:enamel_cream:l|Top star:paint_yellow|Posts:office_grey", FUEL,
       aged=("Sun-faded",))

# ----- highway ---------------------------------------------------------------------------------------------------------------------

_AGED = ("Sun-faded", "Grimy")
_paint("RouteMarker_01", "Standard", "Marker face:label_blue|Rim and number:paint_yellow|Post:office_grey", aged=_AGED)
_paint("RouteMarker_02", "Standard", "Square and number:black|Shield:label_white|Post:office_grey", aged=_AGED)
_paint("RouteMarker_03", "Standard", "Face:label_white|Border and number:black|Post:office_grey", aged=_AGED)
_paint("RouteMarker_04", "Standard", "County marker face:label_blue|Rim and county number:paint_yellow|Circle and arrow plates:label_white|Square and arrows:black|Post:office_grey", aged=_AGED)
_paint("HighwayExitSign_01", "Standard", "Sign face:tractor_green|Border and lettering:label_white|Posts:office_grey", aged=_AGED)
_paint("OverheadSign_01", "Standard", "Sign faces:tractor_green|Borders and arrows:label_white|Columns and truss:office_grey|Walk and rail:grey_suit", aged=_AGED)
_paint("GuideSign_01", "Standard", "Sign face:tractor_green|Place lines:paper|Border and distances:label_white|Posts:office_grey", aged=_AGED)
_paint("ServiceSign_01", "Standard", "Sign face:label_blue|Picture squares:label_white|Pictograms:black|Posts:office_grey", aged=_AGED)
_paint("MileMarker_01", "Standard", "Sign face:tractor_green|Border and figures:label_white|Post:office_grey", aged=_AGED)
_paint("MileMarker_02", "Gray stone", "Milestone:rock|Base stone:concrete|Cut figures:shadow", Sandstone="#B59A74 #A58E6C -", Mossy="#6F7F5A #6A7060 -",
       Whitewashed="#E6E2D6 - -")
_paint("GuardRailEnd_01", "Galvanized", "Beam and posts:metal_galv|Nose:paint_yellow|Spacer blocks:wood_dark", Rusted="#9A6A4A - -", aged=_AGED)
_paint("GuardRailEnd_02", "Galvanized", "Impact head:paint_yellow|Beam and posts:metal_galv|Spacer blocks:wood_dark", Rusted="- #9A6A4A -", aged=_AGED)
_paint("CableRail_01", "Timber", "Posts:wood_dark|Post tops:wood_light|Cables:metal_galv", Gray_timber="#7A7064 #9A9488 -", White_tops=ENAMEL_WHITE_MIDDLE, aged=_AGED)
_paint("HistoryMarker_01", "Bronze", "Plaque:rust_dark|Rim and lettering:gold|Post:metal_dark", Blue_and_gold="#24406A - -", Green_patina="#2F5A4A #C9D8B8 -",
       Silver_on_black="#232328 #D4D8DC -")
_paint("CallBox_01", "Yellow", "Box and door:paint_yellow|Phone sign:label_blue|Post:office_grey|Solar panel:navy",
       Orange="basket_orange - - -", Blue=BLUE_FIRST_OF_4, aged=_AGED)
_paint("AnimalSign_01 AnimalSign_02", "Warning yellow", "Sign face:paint_yellow|Border and {}:black|Post:office_grey", aged=_AGED)
_paint("ArrowBoard_01", "Highway yellow", "Trailer frame:paint_yellow|Board:black_b|Battery box:office_grey|Solar cells:navy",
       Orange="basket_orange - - -", White=ENAMEL_WHITE_FIRST, aged=_AGED)
for _aid, _animal in (("RS_AnimalSign_01", "deer"), ("RS_AnimalSign_02", "cow")):
    _spec = PAINTS_ROAD[_aid]
    _rename = {"Border and {}": f"Border and {_animal}"}
    _spec["parts"] = {_rename.get(k, k): v for k, v in _spec["parts"].items()}
    _spec["presets"] = {n: {"set": {_rename.get(k, k): v for k, v in p["set"].items()}} for n, p in _spec["presets"].items()}
