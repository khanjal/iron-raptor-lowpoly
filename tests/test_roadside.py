"""The roadside models (art/scripts/road_*.py, docs/assets/briefs/roadside.md) as they are on the site: their brief's size, within their
triangles, held together and free of flicker, their moving parts named, clear and still carried when open, wall pieces flat on the wall, trailers coupling to
tractors, counter sections joining flush, room for a tall person where one sits or stands, and the shared digit and coil shapes.

Ids here are written without RS_. A further model adds its row to SIZES and CEILINGS, and to WALL or SEATS where it needs them. Every model is in MOVES or STILL.
"""
import ast
import json
import math
import unittest
from functools import lru_cache
from pathlib import Path

from tests import glbflicker, glbrig, touching
from tests import test_nature as nature
from tests import test_outdoor_doors as doors
from tests.glbrig import hit
from tests.test_nature import apart, box_of, edges
from tests.test_flush_marks import triangles
from tests.test_paints import ENTRIES
from tests.test_street_joints import STEPS, crosses, crossings, loose, low_x, prepared, riding, surroundings
from tools import catalog_road

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "site" / "models"
SHARE = 0.1          # how far a size may be from the brief's

# width, depth, height in metres from the brief's tables; None where it gives none or the model is free there
SIZES = {
    "FuelPump_01": (1.05, 0.77, 2.2), "FuelPump_02": (0.73, 0.45, 1.75), "FuelPump_03": (0.82, 0.45, 1.95), "FuelPump_04": (0.75, 0.55, 2.9),
    "FuelPump_05": (1.12, 0.55, 1.9), "FuelPump_06": (0.66, 0.82, 2.0), "PumpIsland_01": (4.2, 1.2, 0.9), "FuelCanopy_01": (9.0, 7.0, 5.4),
    "FuelCanopy_02": (6.5, 5.0, 4.6), "AirPump_01": (0.45, 0.4, 1.5), "AirPump_02": (0.4, 0.35, 1.5), "CarVacuum_01": (0.65, 0.6, 1.6),
    "SqueegeeStand_01": (0.35, 0.35, 1.2), "TankLids_01": (1.8, 1.2, None), "TankVents_01": (0.9, 0.2, 3.6), "AttendantBooth_01": (2.2, 2.0, 2.85),
    "IceChest_01": (1.85, 0.8, 1.95), "IceChest_02": (0.95, 0.9, 1.8), "PropaneCage_01": (1.5, 0.86, 1.8), "PropaneCage_02": (0.8, 0.86, 1.75),
    "SodaChest_01": (0.95, 0.6, 1.0), "SodaMachine_01": (0.7, 0.65, 1.65), "SnackMachine_01": (1.0, 0.85, 1.83), "CoffeeVendor_01": (0.75, 0.7, 1.83),
    "GumballMachine_01": (0.35, 0.35, 1.25), "GumballMachine_02": (0.75, 0.3, 1.15), "NewsRack_01": (1.35, 0.45, 1.25), "Atm_01": (0.5, 0.6, 1.45),
    "CoinRide_01": (0.7, 1.5, 1.5), "CoinViewer_01": (0.5, 0.6, 1.65), "PostcardRack_01": (0.46, 0.46, 1.7), "FirewoodRack_01": (1.2, 0.5, 1.4),
    "Payphone_01": (0.65, 0.4, 0.85), "Payphone_02": (0.7, 0.6, 2.1), "PhoneBooth_01": (0.95, 0.95, 2.5), "PhoneBooth_02": (0.95, 0.95, 2.5),
    "Booth_01": (1.22, 0.61, 1.07), "Booth_02": (1.22, 1.22, 1.07), "Booth_03": (1.9, 1.9, 1.07), "Booth_04": (2.3, 1.6, 1.2), "Booth_05": (1.22, 0.61, 1.22),
    "BoothSet_01": (1.93, 1.28, 1.07), "DinerTable_01": (1.17, 0.71, 0.76), "DinerTable_02": (0.76, 0.76, 0.76), "DinerTable_03": (0.8, 0.8, 0.76),
    "DinerChair_01": (0.42, 0.5, 0.86), "DinerStool_01": (0.38, 0.38, 0.66), "DinerStool_02": (0.42, 0.45, 0.92), "HighChair_01": (0.5, 0.5, 0.75),
    "WaitBench_01": (1.3, 0.5, 0.5), "DinerCounter_01": (1.8, 0.75, 0.92), "DinerCounter_02": (0.95, 0.95, 0.92), "DinerCounter_03": (0.75, 0.75, 0.92),
    "DinerCounter_04": (0.8, 0.75, 0.92), "BackCounter_01": (1.8, 0.65, None), "PassWindow_01": (2.4, 0.5, 2.7), "PieCase_01": (0.6, 0.42, 0.6),
    "PieCase_02": (0.65, 0.65, 1.75), "MenuBoard_01": (1.8, 0.06, 0.75), "MenuBoard_02": (0.62, 0.6, 1.05), "HostStand_01": (0.6, 0.5, 1.2),
    "DinerClock_01": (0.5, 0.1, 0.5),
    "CoffeeBrewer_01": (0.42, 0.45, 0.5), "CoffeeUrn_01": (0.75, 0.42, 0.85), "EspressoMachine_01": (0.75, 0.5, 0.57), "CoffeePot_01": (0.2, 0.16, 0.16),
    "MilkshakeMixer_01": (0.32, 0.22, 0.52), "MilkshakeMixer_02": (0.17, 0.2, 0.5), "SodaFountain_01": (0.75, 0.65, 0.8), "SodaFountain_02": (0.5, 0.4, 0.55),
    "IceCreamFreezer_01": (1.25, 0.7, 1.2), "CashRegister_01": (0.42, 0.42, 0.47), "CashRegister_02": (0.42, 0.42, 0.42), "CardTerminal_01": (0.35, 0.23, 0.37),
    "TableJukebox_01": (0.3, 0.18, 0.32), "ServiceBell_01": (0.09, 0.09, 0.07), "NapkinDispenser_01": (0.1, 0.15, 0.19), "NapkinDispenser_02": (0.19, 0.19, 0.08),
    "Milkshake_01": (0.1, 0.09, 0.25), "Milkshake_02": (0.2, 0.12, 0.25), "SaltPepper_01": (0.1, 0.045, 0.09), "SugarPourer_01": (0.08, 0.08, 0.15),
    "Creamer_01": (0.11, 0.07, 0.11), "StrawJar_01": (0.11, 0.11, 0.28), "SqueezeBottles_01": (0.14, 0.065, 0.2), "CondimentCaddy_01": (0.25, 0.18, 0.24),
    "CondimentCaddy_02": (0.25, 0.18, 0.24), "DonutStand_01": (0.32, 0.32, 0.3), "TipJar_01": (0.12, 0.12, 0.18), "CoffeeCup_01": (0.15, 0.15, 0.08),
    "DinerMenu_01": (0.45, 0.3, None), "GuestCheck_01": (0.2, 0.15, None), "ServingTray_01": (0.4, 0.4, None), "Breakfast_01": (0.27, 0.27, None),
    "Breakfast_02": (0.27, 0.27, None), "Breakfast_03": (0.27, 0.27, None), "BluePlate_01": (0.27, 0.27, None),
    "Griddle_01": (0.95, 0.75, 1.0), "DeepFryer_01": (0.4, 0.85, 1.15), "RangeHood_01": (1.8, 1.0, 0.6), "Range_01": (1.5, 0.8, 1.45),
    "ToasterConveyor_01": (0.45, 0.55, 0.4), "WaffleIron_01": (0.3, 0.45, None), "TicketRail_01": (0.6, 0.04, 0.2), "PrepTable_01": (1.5, 0.7, None),
    "SandwichUnit_01": (1.2, 0.8, 1.1), "KitchenFridge_01": (1.35, 0.85, 2.05), "DishStation_01": (2.0, 0.7, 1.4), "DishMachine_01": (0.7, 0.75, 1.5),
    "WireShelf_01": (1.2, 0.45, 1.85), "BusCart_01": (0.9, 0.5, 0.95),
    "CarLift_01": (3.4, None, 3.6), "TireChanger_01": (0.95, 1.1, 1.8), "FloorJack_01": (0.35, 1.25, 0.9), "JackStands_01": (0.55, None, 0.42),
    "EngineHoist_01": (1.1, 1.5, 1.7), "AirCompressor_01": (0.6, 0.6, 1.5), "ToolCart_01": (0.72, 0.45, 0.95), "Creeper_01": (0.45, 1.0, 0.13),
    "OilDrain_01": (0.45, 0.5, 1.5), "OilRack_01": (0.9, 0.4, 1.4), "OilRack_02": (0.4, 0.21, 0.45), "BatteryCharger_01": (0.45, 0.35, 1.0),
    "Tire_01": (0.66, 0.21, 0.66), "Tire_02": (1.05, 0.28, 1.05), "Tire_03": (0.66, 0.21, 0.66), "Tire_04": (1.05, 0.29, 1.05),
    "TireStack_01": (0.7, 0.7, 1.05), "TireStack_02": (2.1, 1.6, 0.85), "TireRack_01": (1.6, 0.65, 1.7), "WheelChocks_01": (0.5, 0.3, 0.18),
    # a tractor's width takes in its mirrors, a reefer's length its cooling unit
    "SemiTruck_01": (None, 8.93, 3.9), "SemiTruck_02": (None, 6.1, 3.2), "SemiTruck_03": (2.4, 6.82, 2.8),
    "TowTruck_01": (None, 6.5, 2.5), "FuelTruck_01": (None, 7.6, 3.0),
    "Trailer_Reefer_01": (2.59, 15.1, 4.1), "Trailer_Dry_01": (2.59, 8.5, 4.1), "Trailer_Cattle_01": (2.59, 14.6, 4.0),
    "Trailer_Tanker_01": (2.5, 13.0, 3.3), "Trailer_Tanker_02": (2.5, 12.4, 3.7), "Trailer_Flatbed_01": (2.59, 14.6, None),
    "Trailer_Stock_01": (2.2, 6.5, 2.4),
    "Billboard_01": (14.6, None, 12.0), "Billboard_02": (7.0, None, 6.2), "Billboard_03": (7.0, None, 6.2), "Billboard_04": (3.7, None, 3.2),
    "PriceSign_01": (2.4, 0.5, 7.5), "PriceSign_02": (2.4, 0.6, 2.0), "PriceSign_03": (1.5, 0.66, 5.5),
    "NeonSign_01": (1.2, 0.11, None), "NeonSign_02": (0.95, 0.11, 1.05), "NeonSign_03": (1.1, 0.11, 0.9), "NeonSign_04": (0.8, 0.11, 1.2),
    "NeonSign_05": (1.15, 0.11, 1.1), "NeonSign_06": (0.95, 0.11, 1.2), "RoadsideSign_01": (3.0, 0.6, 7.0), "RoadsideSign_02": (1.8, 0.5, 5.5),
    "RouteMarker_01": (0.68, None, 2.78), "RouteMarker_02": (0.66, None, 2.7), "RouteMarker_03": (0.62, None, 2.7), "RouteMarker_04": (1.26, None, 3.12),
    "HighwayExitSign_01": (1.8, None, 3.0), "OverheadSign_01": (11.5, None, 7.4), "GuideSign_01": (3.2, None, 3.4), "ServiceSign_01": (1.9, None, 2.7),
    "MileMarker_01": (0.25, 0.046, 1.4), "MileMarker_02": (0.37, 0.27, 0.8), "GuardRailEnd_01": (1.9, 0.45, 0.76), "GuardRailEnd_02": (1.9, 0.46, 0.75),
    "CableRail_01": (3.8, 0.18, 0.85), "HistoryMarker_01": (1.05, None, 2.1), "CallBox_01": (0.4, 0.4, 2.6), "AnimalSign_01": (1.07, None, 3.1),
    "AnimalSign_02": (1.07, None, 3.1), "ArrowBoard_01": (2.4, 2.2, 3.0),
}
# the most triangles: what each measured plus about 5 %, never above its class's limit; trucks and trailers have their class's limit
CEILINGS = {
    "FuelPump_01": 3500, "FuelPump_02": 1820, "FuelPump_03": 3500, "FuelPump_04": 3190, "FuelPump_05": 2210, "FuelPump_06": 2160,
    "PumpIsland_01": 1080, "FuelCanopy_01": 2780, "FuelCanopy_02": 1610, "AirPump_01": 2760, "AirPump_02": 2480, "CarVacuum_01": 2460,
    "SqueegeeStand_01": 1000, "TankLids_01": 890, "TankVents_01": 1210, "AttendantBooth_01": 3080, "IceChest_01": 3390, "IceChest_02": 1840,
    "PropaneCage_01": 3500, "PropaneCage_02": 1870, "SodaChest_01": 3000, "SodaMachine_01": 3310, "SnackMachine_01": 3500, "CoffeeVendor_01": 2190,
    "GumballMachine_01": 2630, "GumballMachine_02": 3500, "NewsRack_01": 2130, "Atm_01": 1530, "CoinRide_01": 2400, "CoinViewer_01": 1810,
    "PostcardRack_01": 2660, "FirewoodRack_01": 3500, "Payphone_01": 1420, "Payphone_02": 1820, "PhoneBooth_01": 3500, "PhoneBooth_02": 3440,
    "Booth_01": 1340, "Booth_02": 2070, "Booth_03": 2580, "Booth_04": 3000, "Booth_05": 1100, "DinerTable_01": 690,
    "DinerTable_02": 610, "DinerTable_03": 620, "DinerChair_01": 910, "DinerStool_01": 1600, "DinerStool_02": 1560, "HighChair_01": 820,
    "WaitBench_01": 820, "DinerCounter_01": 1290, "DinerCounter_02": 960, "DinerCounter_03": 1050, "DinerCounter_04": 790, "BackCounter_01": 2480,
    "PassWindow_01": 3270, "PieCase_01": 2290, "PieCase_02": 3500, "MenuBoard_01": 1500, "MenuBoard_02": 770, "HostStand_01": 1410,
    "DinerClock_01": 1400, "CoffeePot_01": 650, "MilkshakeMixer_01": 2090, "MilkshakeMixer_02": 1040, "IceCreamFreezer_01": 3500, "CashRegister_02": 2130,
    "CardTerminal_01": 940, "TableJukebox_01": 1710, "ServiceBell_01": 660, "NapkinDispenser_01": 730, "NapkinDispenser_02": 690, "Milkshake_01": 850,
    "SaltPepper_01": 900, "SugarPourer_01": 530, "Creamer_01": 660, "SqueezeBottles_01": 410, "CoffeeCup_01": 750, "DinerMenu_01": 770,
    "GuestCheck_01": 900, "DeepFryer_01": 3500, "RangeHood_01": 1840, "ToasterConveyor_01": 1770, "WaffleIron_01": 1720, "PrepTable_01": 2470,
    "DishMachine_01": 2080, "WireShelf_01": 3150, "BusCart_01": 3390, "CarLift_01": 2570, "TireChanger_01": 1920, "FloorJack_01": 1440,
    "JackStands_01": 760, "EngineHoist_01": 3130, "AirCompressor_01": 2710, "ToolCart_01": 3500, "Creeper_01": 1760, "OilDrain_01": 1790,
    "OilRack_01": 3500, "OilRack_02": 2130, "BatteryCharger_01": 1760, "Tire_01": 710, "Tire_02": 710, "Tire_03": 1370,
    "Tire_04": 1550, "TireStack_01": 1330, "TireStack_02": 2650, "TireRack_01": 2750, "WheelChocks_01": 690, "SemiTruck_01": 10000,
    "SemiTruck_02": 10000, "SemiTruck_03": 10000, "TowTruck_01": 10000, "FuelTruck_01": 10000, "Trailer_Reefer_01": 5500, "Trailer_Dry_01": 5500, "Trailer_Cattle_01": 5500, "Trailer_Tanker_01": 5500,
    "Trailer_Tanker_02": 5500, "Trailer_Flatbed_01": 5500, "Trailer_Stock_01": 5500, "Billboard_01": 2730, "Billboard_02": 2000, "Billboard_03": 2670,
    "Billboard_04": 1040, "PriceSign_01": 1490, "PriceSign_02": 1280, "PriceSign_03": 1190, "NeonSign_01": 1080, "NeonSign_02": 1370,
    "NeonSign_03": 1500, "NeonSign_04": 1180, "NeonSign_05": 1330, "NeonSign_06": 1120, "RoadsideSign_01": 1390, "RoadsideSign_02": 820,
    "RouteMarker_01": 290, "RouteMarker_02": 400, "RouteMarker_03": 270, "RouteMarker_04": 760, "HighwayExitSign_01": 550, "OverheadSign_01": 2210,
    "GuideSign_01": 810, "ServiceSign_01": 580, "MileMarker_01": 330, "MileMarker_02": 170, "GuardRailEnd_01": 620, "GuardRailEnd_02": 440,
    "CableRail_01": 700, "HistoryMarker_01": 360, "CallBox_01": 1590, "AnimalSign_01": 310, "AnimalSign_02": 310, "ArrowBoard_01": 2900,
}
# above their class's limit: the detail was reviewed and kept (built count up to the next 100, plus about 5 %)
CEILINGS |= {
    "BoothSet_01": 3255, "CoffeeBrewer_01": 2520, "CoffeeUrn_01": 2940, "EspressoMachine_01": 3570, "SodaFountain_01": 3465,
    "SodaFountain_02": 2415, "CashRegister_01": 2730, "Milkshake_02": 1260, "StrawJar_01": 1470, "CondimentCaddy_01": 2730,
    "CondimentCaddy_02": 2625, "DonutStand_01": 1995, "TipJar_01": 1050, "ServingTray_01": 2625, "Breakfast_01": 1365,
    "Breakfast_02": 1470, "Breakfast_03": 1890, "BluePlate_01": 1680, "Griddle_01": 3780, "Range_01": 5460,
    "TicketRail_01": 1155, "SandwichUnit_01": 3990, "KitchenFridge_01": 4410, "DishStation_01": 3780,
}

WHEELS = "Wheel_FL Wheel_FR Wheel_RL Wheel_RR "                    # one wheel or pair a corner
TANDEMS = WHEELS + "Wheel_ML Wheel_MR "                            # and a middle axle

# every moving part of every model that has one, no more and no fewer
MOVES = {
    "FuelPump_01": "NozzleFront NozzleBack PanelFront", "FuelPump_02": "Nozzle", "FuelPump_03": "Nozzle Door Crank", "FuelPump_04": "Lever Nozzle",
    "FuelPump_05": "Nozzle Door", "FuelPump_06": "Door", "AirPump_01": "Door", "AirPump_02": "Crank", "CarVacuum_01": "Lid",
    "SqueegeeStand_01": "Squeegee", "TankLids_01": "Lid", "AttendantBooth_01": "Door Tray", "IceChest_01": "DoorLeft DoorRight",
    "IceChest_02": "Door", "PropaneCage_01": "DoorLeft DoorRight", "PropaneCage_02": "Door", "SodaChest_01": "LidLeft LidRight",
    "SodaMachine_01": "Door BottleDoor", "SnackMachine_01": "Door Flap", "CoffeeVendor_01": "Door Flap", "GumballMachine_01": "Knob Chute",
    "GumballMachine_02": "Knob_1 Knob_2 Knob_3 Chute_1 Chute_2 Chute_3", "NewsRack_01": "Door_1 Door_2 Door_3", "Atm_01": "Door", "CoinRide_01": "Rocket",
    "CoinViewer_01": "Head", "Payphone_01": "Handset CoinDoor", "Payphone_02": "Handset", "PhoneBooth_01": "HingeDoor FoldDoor",
    "PhoneBooth_02": "HingeDoor FoldDoor", "PostcardRack_01": "Rack", "CarLift_01": "ArmsLeft ArmsRight", "TireChanger_01": "Arm Table",
    "FloorJack_01": "Handle Saddle", "JackStands_01": "Post_1 Post_2", "ToolCart_01": "Drawer_1 Drawer_2 Drawer_3 Drawer_4 Drawer_5 Lid",
    "OilDrain_01": "Funnel", "DinerStool_01": "Seat", "DinerStool_02": "Seat", "DinerCounter_04": "Flap Gate",
    "BackCounter_01": "Door_1 Door_2 Drawer_1 Drawer_2", "PassWindow_01": "Wheel Shutter", "PieCase_01": "Door", "PieCase_02": "Door Shelves",
    "MenuBoard_02": "Leaf", "HostStand_01": "Drawer", "CoffeeBrewer_01": "Basket Pot_1 Pot_2", "CoffeeUrn_01": "Lid_1 Lid_2",
    "MilkshakeMixer_01": "Cup_1 Cup_2 Cup_3", "MilkshakeMixer_02": "Cup", "SodaFountain_01": "Lever_1 Lever_2 Lever_3 Lever_4 Lever_5 Lever_6 Lid",
    "SodaFountain_02": "Lever_1 Lever_2 Lever_3", "EspressoMachine_01": "Lever_1 Lever_2", "KitchenFridge_01": "DoorLeft DoorRight",
    "DinerClock_01": "HourHand MinuteHand", "EngineHoist_01": "Boom Load Ram",
    "IceCreamFreezer_01": "Lid_1 Lid_2", "CashRegister_01": "Drawer Crank", "CashRegister_02": "Drawer", "TableJukebox_01": "Pages",
    "ServiceBell_01": "Plunger", "SugarPourer_01": "Flap", "Creamer_01": "Lid", "StrawJar_01": "Lid", "DonutStand_01": "Dome",
    "Griddle_01": "Drawer", "DeepFryer_01": "Basket_1 Basket_2 Door", "Range_01": "OvenDoor_1 OvenDoor_2", "PrepTable_01": "Drawer",
    "SandwichUnit_01": "Door_1 Door_2 Lid", "DishMachine_01": "Hood", "WaffleIron_01": "Lid", "CallBox_01": "Door", "ArrowBoard_01": "Board",
    "SemiTruck_01": TANDEMS + "Hood Door_FL Door_FR Hatch_L Hatch_R GloveBox CabinetDoor_1 CabinetDoor_2",
    "SemiTruck_02": TANDEMS + "Cab Door_FL Door_FR", "SemiTruck_03": WHEELS + "HoodLeft HoodRight Door_FL Door_FR",
    "TowTruck_01": WHEELS + "Hood Door_FL Door_FR ToolDoor_1 ToolDoor_2 ToolDoor_3 ToolDoor_4 Boom Hook Light_L Light_R Light_C",
    "FuelTruck_01": TANDEMS + "Hood Door_FL Door_FR HoseDoor HoseReel",
    "Trailer_Reefer_01": WHEELS + "DoorLeft DoorRight VentDoor ServiceDoor Load Legs", "Trailer_Dry_01": "Wheel_L Wheel_R Door Legs",
    "Trailer_Cattle_01": WHEELS + "Ramp Door Gate Legs", "Trailer_Tanker_01": WHEELS + "Lid_1 Lid_2 Lid_3 Lid_4 ValveDoor Legs",
    "Trailer_Tanker_02": WHEELS + "Lid_1 DoorLeft DoorRight Legs", "Trailer_Flatbed_01": WHEELS + "Load Legs",
    "Trailer_Stock_01": WHEELS + "Door SlideDoor Gate Legs",
}
# the models with no moving part
STILL = """
AirCompressor_01 AnimalSign_01 AnimalSign_02 BatteryCharger_01 Billboard_01 Billboard_02 Billboard_03 Billboard_04 BluePlate_01
BoothSet_01 Booth_01 Booth_02 Booth_03 Booth_04 Booth_05 Breakfast_01 Breakfast_02 Breakfast_03 BusCart_01 CableRail_01
CardTerminal_01 CoffeeCup_01 CoffeePot_01 CondimentCaddy_01 CondimentCaddy_02 Creeper_01 DinerChair_01 DinerCounter_01
DinerCounter_02 DinerCounter_03 DinerMenu_01 DinerTable_01 DinerTable_02 DinerTable_03 DishStation_01 HighwayExitSign_01
FirewoodRack_01 FuelCanopy_01 FuelCanopy_02 GuardRailEnd_01 GuardRailEnd_02 GuestCheck_01 GuideSign_01 HighChair_01
HistoryMarker_01 MenuBoard_01 MileMarker_01 MileMarker_02 Milkshake_01 Milkshake_02 NapkinDispenser_01 NapkinDispenser_02
NeonSign_01 NeonSign_02 NeonSign_03 NeonSign_04 NeonSign_05 NeonSign_06 OilRack_01 OilRack_02 OverheadSign_01 PriceSign_01
PriceSign_02 PriceSign_03 PumpIsland_01 RangeHood_01 RoadsideSign_01 RoadsideSign_02 RouteMarker_01 RouteMarker_02
RouteMarker_03 RouteMarker_04 SaltPepper_01 ServiceSign_01 ServingTray_01 SqueezeBottles_01 TankVents_01 TicketRail_01
TipJar_01 TireRack_01 TireStack_01 TireStack_02 Tire_01 Tire_02 Tire_03 Tire_04 ToasterConveyor_01 WaitBench_01
WheelChocks_01 WireShelf_01
"""
MOVES |= dict.fromkeys(STILL.split(), "")
# parts whose travel is coming off what carries them, by model: (the parts, why); they are still looked at where they are shipped
COMES_OFF = {
    "SqueegeeStand_01": (("Squeegee",), "the squeegee is lifted out of its bucket (brief)"),
    "CoffeeBrewer_01": (("Basket", "Pot_1", "Pot_2"), "the filter basket and the pots slide off (brief)"),
    "StrawJar_01": (("Lid",), "the lid is lifted off with the straws (brief)"),
    "DonutStand_01": (("Dome",), "the glass dome is lifted off the donuts"),
    "DeepFryer_01": (("Basket_1", "Basket_2"), "the baskets are lifted out of the wells (brief)"),
    "Trailer_Reefer_01": (("Load",), "the pallets are lifted off the floor"),
    "Trailer_Flatbed_01": (("Load",), "the pipe load is lifted off the deck"),
}
# parts that move with another one, as COUPLED in the builders: (carrier, rider)
COUPLED = {
    "SodaMachine_01": (("Door", "BottleDoor"),), "SnackMachine_01": (("Door", "Flap"),), "CoffeeVendor_01": (("Door", "Flap"),),
    "PhoneBooth_01": (("HingeDoor", "FoldDoor"),), "PhoneBooth_02": (("HingeDoor", "FoldDoor"),), "EngineHoist_01": (("Boom", "Load"),),
    "SemiTruck_02": (("Cab", "Door_FL"), ("Cab", "Door_FR")),
    "TowTruck_01": (("Boom", "Hook"),),
    "Trailer_Reefer_01": (("DoorRight", "VentDoor"),), "Trailer_Stock_01": (("Door", "SlideDoor"),),
}
# hung on a wall: the back is at y = 0 and the origin at the mount's middle
WALL = ("MenuBoard_01", "DinerClock_01", "Payphone_01", "RangeHood_01", "TicketRail_01", "NeonSign_01", "NeonSign_02", "NeonSign_03",
        "NeonSign_04", "NeonSign_05", "NeonSign_06")
# the height of each seat slot (a hip: the cushion's top and 7 to 9 cm)
SEATS = {
    "Booth_01": (0.52, 0.57), "Booth_02": (0.52, 0.57), "Booth_03": (0.52, 0.57), "Booth_04": (0.52, 0.57), "Booth_05": (0.52, 0.57),
    "BoothSet_01": (0.52, 0.57), "DinerChair_01": (0.52, 0.58), "WaitBench_01": (0.52, 0.58), "DinerStool_01": (0.69, 0.75),
}
TRUCKS = ("SemiTruck_01", "SemiTruck_02", "SemiTruck_03")          # the tractors
RIGIDS = ("TowTruck_01", "FuelTruck_01")
TRAILERS = ("Trailer_Reefer_01", "Trailer_Dry_01", "Trailer_Cattle_01", "Trailer_Tanker_01", "Trailer_Tanker_02", "Trailer_Flatbed_01")
TURNS = (-90, -45, 0, 45, 90)   # degrees a coupled semi trailer is turned on the fifth wheel
COUPLER = 1.19          # m: the fifth wheel's and the kingpin's height
NOSE = 0.91             # m: the kingpin behind the trailer's nose (the reefer's cooling unit stands further out)
HEADROOM = 0.9          # m: clear above a cab seat's slot
# the diner counter sections' faces that meet a neighbor, (model, glTF axis, -1 or 1 end)
JOINS = (("DinerCounter_01", 0, -1), ("DinerCounter_01", 0, 1), ("DinerCounter_02", 0, -1), ("DinerCounter_02", 2, -1),
         ("DinerCounter_03", 0, -1), ("DinerCounter_03", 2, -1), ("DinerCounter_04", 0, -1), ("DinerCounter_04", 0, 1))
# where a person of the tallest kind walks in: (model, the glTF axis the doorway faces, where its wall is, its middle across)
DOORWAYS = (("PhoneBooth_01", 2, 0.44, 0.0), ("PhoneBooth_02", 2, 0.44, 0.0), ("AttendantBooth_01", 0, 1.06, 0.18))
DOOR = (0.6, 2.36)      # m: wide and high
INSIDE = 2.34


GLASS = {(i % 16, i // 16) for i, (name, *_) in enumerate(ENTRIES) if name.startswith("clear_")}      # palette cells


def model_path(model):
    return MODELS / f"RS_{model}.glb"


def sidecar(model):
    """The model's sidecar; the site has none for a model with nothing to do with it."""
    path = MODELS / f"RS_{model}.interactions.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {"parts": {}}


@lru_cache(maxsize=None)
def loaded(model):
    """({moving part: its triangles}, the body's triangles, the parts' entries), Blender axes; read once for every check."""
    if not sidecar(model)["parts"]:
        return {}, [tuple((x, -z, y) for x, y, z in tri) for _, tri in triangles(model_path(model))], {}
    before, doors.MODELS = doors.MODELS, MODELS
    try:
        return doors.load(f"RS_{model}")
    finally:
        doors.MODELS = before


def mesh_names(model):
    """The names of a GLB's meshed nodes other than the root: its moving parts."""
    doc, _ = glbrig.read(model_path(model))
    return {node.get("name", "").split(".")[0] for node in doc["nodes"] if "mesh" in node} - {f"RS_{model}"}


def moving_faults(named, parts, nodes):
    """What differs between the parts the table names, the sidecar's and the GLB's."""
    named = set(named.split())
    out = [f"{name} moves and is not named" for name in sorted((parts | nodes) - named)]
    out += [f"{name} is named and has no entry in the sidecar" for name in sorted(named - parts)]
    return out + [f"{name} has no mesh in the GLB" for name in sorted(named - nodes)]


def opened(parts, body, spec, coupled=()):
    """A model with its door leaves fully open, a riding leaf carried along, in glTF axes."""
    carried = {rider: carrier for carrier, rider in coupled}
    out = list(body)
    for role, tris in parts.items():
        if "Door" in role:
            tris = doors.posed(tris, spec[role], 1.0)
            if role in carried:
                tris = doors.posed(tris, spec[carried[role]], 1.0)
        out += tris
    return [tuple((x, z, -y) for x, y, z in t) for t in out]


def contact_faults(model, parts, body, spec):
    """The moving parts that nothing carries at full travel, and the COMES_OFF names that excuse nothing."""
    mount = touching.WALL if model in WALL else touching.FLOOR
    free, why = COMES_OFF.get(model, ((), ""))
    found = touching.let_go({"": body, **parts}, spec, COUPLED.get(model, ()), mount, doors.posed)
    out = [f"{name} {state} lets go of {sorted(groups)} at {corners}" for name, state, groups, corners in found if name not in free]
    idle = sorted(set(free) - {name for name, *_ in found})
    return out + [f"{name} stays held, so it needs no excuse ({why})" for name in idle]


def size_faults(tris, size):
    points = [p for tri in tris for p in tri]
    spans = [max(p[k] for p in points) - min(p[k] for p in points) for k in (0, 2, 1)]       # glTF has y up
    return [f"{axis} is {got:.3f}, not {want}" for axis, got, want in zip("wdh", spans, size) if want and abs(got - want) > SHARE * want]


def panes(tris, colours):
    """The numbers of the shells that are glass only: a pane is one face, so it is not a closed solid (appliance_kit.pane)."""
    welded = nature.welded(tris)
    out = set()
    for k, shell in enumerate(nature.solids(welded)):
        corners = {p for t in shell for p in t}
        if {c for t, c in zip(welded, colours) if set(t) <= corners} <= GLASS:
            out.add(f"solid {k} ")
    return out


def sound_faults(tris, colours, wall=False):
    """Shells that float, sink or are held by nothing, and faces that flicker."""
    glass = panes(tris, colours)
    out = [f for f in nature.faults(tris, (None, None, None), False, False, colours)
           if "coplanar" not in f and not any(f.startswith(name) and "is open" in f for name in glass)]
    if wall:
        out = [f for f in out if "the foot is at" not in f and "nothing under it" not in f]
    else:
        upright = [tuple((x, -z, y) for x, y, z in tri) for tri in tris]
        out += [f"nothing holds the shell at {box[0]}" for box in loose(upright, True)]
    flickering = glbflicker.flicker(list(zip(colours, tris)))
    return out + ([f"flicker {len(flickering)}: {flickering[:3]}"] if flickering else [])


def _carried_steps(parts, meshes, spec, role, riders):
    """The steps of its travel at which `role`, moved with the parts riding on it, goes through something."""
    still = sorted((t for t in map(prepared, surroundings(meshes, spec, role, riders)) if t), key=low_x)
    lows = [low_x(t) for t in still]
    steps = []
    for s in STEPS:
        moved = parts[role] + [t for r in riders for t in doors.posed(parts[r], spec[r], s)]
        if crosses(doors.posed(moved, spec[role], s), still, lows, spec[role]):
            steps.append(s)
    return steps


def hinge_faults(parts, body, spec, coupled=()):
    """The moving parts that go through something; a rider is moved with its carrier."""
    meshes = {"": body, **parts}
    carried = {rider: carrier for carrier, rider in coupled}
    out = []
    for role in parts:
        if role in carried or spec[role]["kind"] == "lamp":      # a lamp has no travel
            continue
        riders = [rider for rider, carrier in carried.items() if carrier == role]
        if riders:
            steps = _carried_steps(parts, meshes, spec, role, riders)
        else:
            steps = crossings(riding(meshes, spec, role, ()), surroundings(meshes, spec, role), spec[role])
        if steps:
            out.append(f"{role} crosses at {[round(s, 2) for s in steps[:4]]} of its travel")
    return out


def wall_faults(tris):
    """A wall piece's back lies on the wall (glTF z 0) and its middle height at the origin."""
    points = [p for t in tris for p in t]
    back = min(p[2] for p in points)
    low, high = min(p[1] for p in points), max(p[1] for p in points)
    out = [] if abs(back) <= 0.003 else [f"the back is at {back:.3f}, not on the wall"]
    return out + ([] if abs(low + high) / 2 <= 0.15 * (high - low) else [f"the origin is {-(low + high) / 2:.3f} from the middle"])


def seat_faults(slots, low, high):
    seats = {name: entry["position"][2] for name, entry in slots.items() if name.startswith("Seat")}
    return [f"{name} is at {z}, not {low} to {high}" for name, z in seats.items() if not low <= z <= high] if seats else ["no seat slot"]


def above(tris, point):
    """How far up from a point (glTF axes) the first surface is, or infinity."""
    found = (hit(point, (0.001, 1.0, 0.0013), t) for t in tris)
    return min((t for t in found if t is not None and t > 0.0), default=math.inf)


def headroom_faults(tris, slots):
    """The clear height over each seat of a cab (Blender slot positions)."""
    out = []
    for name, entry in slots.items():
        if name.startswith("Seat"):
            x, y, z = entry["position"]
            clear = above(tris, (x, z + 0.02, -y))
            if clear < HEADROOM:
                out.append(f"{clear:.2f} m over {name}")
    return out


def covers(tri, x, y):
    turns = [(tri[k][0] - tri[k - 1][0]) * (y - tri[k - 1][1]) - (tri[k][1] - tri[k - 1][1]) * (x - tri[k - 1][0]) for k in range(3)]
    return all(t >= 0 for t in turns) or all(t <= 0 for t in turns)


def door_faults(tris, axis, wall, middle=0.0):
    """The points of a doorway with something within 15 cm of its wall across them; `axis` is the glTF axis the doorway faces."""
    across = 2 - axis
    seen = [tuple((p[across] - middle, p[1], p[axis]) for p in t) for t in tris]
    close = [t for t in seen if min(p[2] for p in t) <= wall + 0.15 and max(p[2] for p in t) >= wall - 0.15]
    wide, high = DOOR
    spots = [(wide * 0.98 * (i / 12 - 0.5), 0.15 + (high - 0.18) * j / 25) for i in range(13) for j in range(26)]
    blocked = sorted({s for t in close for s in spots if covers(t, *s)})
    return [f"the doorway is blocked at {len(blocked)} points, first {blocked[0]}"] if blocked else []


def coupling_faults(truck, trailer):
    """The fifth wheel and the kingpin at one height (slot positions, Blender axes)."""
    heights = {"FifthWheel": truck.get("FifthWheel"), "Kingpin": trailer.get("Kingpin")}
    return [f"{name} is missing" if entry is None else f"{name} is at {entry['position'][2]}, not {COUPLER}"
            for name, entry in heights.items() if entry is None or abs(entry["position"][2] - COUPLER) > 0.005]


def nose_faults(tris, kingpin):
    """The kingpin NOSE behind the trailer's front (glTF z is -Blender y)."""
    nose = max(p[2] for t in tris for p in t)
    got = nose + kingpin["position"][1]
    return [] if abs(got - NOSE) <= 0.03 else [f"the kingpin is {got:.2f} behind the nose"]


def turned(trailer_tris, king, fifth, angle):
    """A trailer's triangles with its kingpin (glTF z) on the fifth wheel, turned `angle` degrees about the pin."""
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return [tuple((x * c + (z - king) * s, y, (z - king) * c - x * s + fifth) for x, y, z in t) for t in trailer_tris]


def _crossing_above(a, b, boxed, floor):
    """Where the edge from a to b crosses one of the boxed triangles above `floor`, or None."""
    around = box_of((a, b))
    way = tuple(q - p for p, q in zip(a, b))
    for other, face in boxed:
        if not apart(around, face):
            k = hit(a, way, other)
            if k is not None and 0 <= k <= 1 and a[1] + k * way[1] > floor:
                return tuple(round(p + k * w, 2) for p, w in zip(a, way))
    return None


def pierced_above(edged, faced, floor):
    """A point above `floor` where an edge of one set of triangles crosses a triangle of the other, or None."""
    boxed = [(t, box_of(t)) for t in faced]
    for tri in edged:
        for a, b in edges(tri):
            found = _crossing_above(a, b, boxed, floor)
            if found:
                return found
    return None


def near(tris, others, floor):
    """The triangles that reach above `floor` and into the box round `others`."""
    around = box_of([p for t in others for p in t])
    return [t for t in tris if max(p[1] for p in t) > floor and not apart(box_of(t), around)]


def turn_faults(truck_tris, truck_slots, trailer_tris, trailer_slots):
    """The angles at which a coupled trailer runs into the truck above the fifth wheel (the coupler plate and the pin lie below)."""
    fifth, king = -truck_slots["FifthWheel"]["position"][1], -trailer_slots["Kingpin"]["position"][1]     # glTF z
    floor = COUPLER + 0.01
    out = []
    for angle in TURNS:
        trailer = turned(trailer_tris, king, fifth, angle)
        truck = near(truck_tris, trailer, floor)
        trailer = near(trailer, truck, floor) if truck else []
        found = truck and trailer and (pierced_above(truck, trailer, floor) or pierced_above(trailer, truck, floor))
        if found:
            out.append(f"turned {angle} degrees they meet at {found}")
    return out


def face_of(tris, axis, end):
    """(height span, width, set of heights) of the flat face at one end of a model, glTF axes."""
    points = {tuple(round(c, 3) for c in p) for t in tris for p in t}
    edge = (min if end < 0 else max)(p[axis] for p in points)
    face = [p for p in points if abs(p[axis] - edge) < 0.002]
    across = [p[2 - axis] for p in face]
    return (min(p[1] for p in face), max(p[1] for p in face)), max(across) - min(across), {round(p[1], 2) for p in face}


def join_faults(face, standard, same_section=True):
    (low, high), wide, heights = face
    out = []
    if abs(low) > 0.002 or abs(high - 0.92) > 0.003:
        out.append(f"the face runs from {low} to {high}")
    if abs(wide - 0.75) > 0.01:
        out.append(f"the face is {wide:.3f} wide")
    if same_section and heights != standard[2]:
        out.append(f"the section differs at {sorted(heights ^ standard[2])[:5]}")
    return out


def lib_functions(*names):
    """Functions and tables of art/scripts/road_lib.py, run without Blender."""
    tree = ast.parse((ROOT / "art" / "scripts" / "road_lib.py").read_text(encoding="utf-8"))
    keep = [n for n in tree.body if (isinstance(n, ast.FunctionDef) and n.name in names)
            or (isinstance(n, ast.Assign) and any(getattr(t, "id", "") in names for t in n.targets))]
    space = {"cos": math.cos, "sin": math.sin, "pi": math.pi, "tau": math.tau}
    exec(compile(ast.Module(body=keep, type_ignores=[]), "road_lib", "exec"), space)
    return space


class _Vec:
    """What coil() needs of mathutils.Vector."""

    def __init__(self, v):
        self.v = tuple(v)

    def __add__(self, o):
        return _Vec(a + b for a, b in zip(self.v, o.v))

    def __sub__(self, o):
        return _Vec(a - b for a, b in zip(self.v, o.v))

    def __mul__(self, k):
        return _Vec(a * k for a in self.v)

    def normalized(self):
        long = math.hypot(*self.v)
        return _Vec(a / long for a in self.v)

    def cross(self, o):
        (a, b, c), (d, e, f) = self.v, o.v
        return _Vec((b * f - c * e, c * d - a * f, a * e - b * d))

    def orthogonal(self):
        return self.cross(_Vec((1.0, 0.0, 0.0) if abs(self.v[0]) < 0.9 else (0.0, 1.0, 0.0)))

    def lerp(self, o, t):
        return self + (o - self) * t


def coil_points(radius, turns=8, per_turn=6):
    """The path coil() sweeps from (0,0,0) to (0,0,1)."""
    space = lib_functions("coil")
    swept = []
    space["Vector"] = _Vec
    space["lib"] = type("Lib", (), {"sweep": staticmethod(lambda p, colour, points, wire, n: swept.extend(points))})
    space["coil"](None, "c", (0, 0, 0), (0, 0, 1), radius, 0.001, turns=turns, per_turn=per_turn)
    return [q.v for q in swept]


def coil_faults(points, radius):
    """The middle of a coil loops at its radius (it once drew straight) and its ends sit on the axis."""
    middle = points[len(points) // 4: -len(points) // 4]
    reach = [math.hypot(x, y) for x, y, _ in middle]
    out = [] if reach and min(reach) >= radius * 0.99 else [f"the middle loops at {min(reach, default=0):.4f}, not {radius}"]
    return out + [f"an end is off the axis" for x, y, _ in (points[0], points[-1]) if math.hypot(x, y) > 1e-9]


def digit_faults(space, height=1.0):
    """Every figure has its own strokes inside a box 0.62 x 1 of the height, and bold_width matches what bold_marks draws."""
    out, shapes = [], {}
    for figure in "0123456789":
        loops = space["_digit_shapes"](figure, height)
        points = [p for loop in loops for p in loop]
        if not all(-1e-9 <= u <= 0.62 * height + 1e-9 and -1e-9 <= v <= height + 1e-9 for u, v in points):
            out.append(f"{figure} leaves its box")
        shapes[figure] = sorted(tuple(sorted(tuple(round(c, 4) for c in p) for p in loop)) for loop in loops)
    if len({str(s) for s in shapes.values()}) != 10:
        out.append("two figures are drawn alike")
    drawn = max(u for _, loop in space["bold_marks"]("x", "1.25", 0.0, 0.0, height) for u, _ in loop)
    if abs(drawn - space["bold_width"]("1.25", height)) > 0.05 * height:
        out.append(f"bold_width says {space['bold_width']('1.25', height):.2f}, the figures reach {drawn:.2f}")
    return out


def touching_cube(low, high):
    """A box's triangles for the synthetic models, its corners shared so that it is one piece."""
    return [tuple(tuple(p) for p in t) for t in nature.box(low, high)]


class RoadsideModels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ids = [i.removeprefix("RS_") for i in catalog_road.ASSETS_ROAD]
        cls.read = {m: nature.coloured(model_path(m)) for m in cls.ids}
        cls.slots = {m: sidecar(m).get("slots", {}) for m in cls.ids}

    def test_every_model_has_its_size_and_ceiling(self):
        self.assertEqual(sorted(self.ids), sorted(SIZES))
        self.assertEqual(sorted(self.ids), sorted(CEILINGS))

    def test_sizes_and_triangles(self):
        for m in self.ids:
            with self.subTest(m):
                tris = self.read[m][0]
                over = [f"{len(tris)} triangles, over {CEILINGS[m]}"] if len(tris) > CEILINGS[m] else []
                self.assertEqual(size_faults(tris, SIZES[m]) + over, [])

    def test_models_are_sound(self):
        for m in self.ids:
            with self.subTest(m):
                self.assertEqual(sound_faults(*self.read[m], wall=m in WALL), [])

    def test_every_moving_part_is_named(self):
        self.assertEqual(sorted(self.ids), sorted(MOVES))
        for m in self.ids:
            with self.subTest(m):
                self.assertEqual(moving_faults(MOVES[m], set(sidecar(m)["parts"]), mesh_names(m)), [])

    def test_moving_parts_swing_clear(self):
        for m in self.ids:
            if sidecar(m)["parts"]:
                with self.subTest(m):
                    self.assertEqual(hinge_faults(*loaded(m), coupled=COUPLED.get(m, ())), [])

    def test_moving_parts_are_carried_when_open(self):
        self.assertEqual(sorted(set(COMES_OFF) - set(self.ids)), [])
        for m in self.ids:
            if sidecar(m)["parts"]:
                with self.subTest(m):
                    self.assertEqual(contact_faults(m, *loaded(m)), [])

    def test_wall_pieces_lie_on_the_wall(self):
        for m in WALL:
            with self.subTest(m):
                self.assertEqual(wall_faults(self.read[m][0]), [])

    def test_seats_are_at_sitting_height(self):
        for m, (low, high) in SEATS.items():
            with self.subTest(m):
                self.assertEqual(seat_faults(self.slots[m], low, high), [])

    def test_tractors_and_trailers_couple(self):
        for truck in TRUCKS:
            for trailer in TRAILERS:
                with self.subTest(f"{truck} {trailer}"):
                    self.assertEqual(coupling_faults(self.slots[truck], self.slots[trailer]), [])

    def test_kingpins_sit_behind_the_nose(self):
        for trailer in TRAILERS:
            if trailer != "Trailer_Reefer_01":
                with self.subTest(trailer):
                    self.assertEqual(nose_faults(self.read[trailer][0], self.slots[trailer]["Kingpin"]), [])

    def test_coupled_trailers_turn_clear_of_the_truck(self):
        for truck in TRUCKS:
            for trailer in TRAILERS:
                with self.subTest(f"{truck} {trailer}"):
                    self.assertEqual(turn_faults(self.read[truck][0], self.slots[truck], self.read[trailer][0], self.slots[trailer]), [])

    def test_a_tall_person_has_room_in_the_cab(self):
        for truck in TRUCKS + RIGIDS:
            with self.subTest(truck):
                self.assertEqual(headroom_faults(self.read[truck][0], self.slots[truck]), [])

    def test_a_tall_person_walks_into_the_booths(self):
        for m, axis, wall, middle in DOORWAYS:
            with self.subTest(m):
                self.assertEqual(door_faults(opened(*loaded(m), coupled=COUPLED.get(m, ())), axis, wall, middle), [])
                self.assertGreaterEqual(above(self.read[m][0], (0.0, 0.2, 0.0)) + 0.2, INSIDE)

    def test_counter_sections_join_flush(self):
        standard = face_of(self.read["DinerCounter_01"][0], 0, 1)
        for m, axis, end in JOINS:
            with self.subTest(f"{m} {axis} {end}"):
                face = face_of(self.read[m][0], axis, end)
                self.assertEqual(join_faults(face, standard, same_section=m != "DinerCounter_04"), [])

    def test_the_coil_loops_and_the_figures_are_told_apart(self):
        self.assertEqual(coil_faults(coil_points(0.02), 0.02), [])
        self.assertEqual(digit_faults(lib_functions("SEGMENTS", "rect", "_digit_shapes", "bold_width", "bold_marks")), [])


class TheRoadsideChecksFail(unittest.TestCase):
    """Each rule on an input made to break it."""

    def test_a_wrong_size_and_a_float(self):
        self.assertEqual(len(size_faults(nature.box((0, 0, 0), (1, 1, 1)), (2.0, 1.0, 1.0))), 1)
        tris = nature.box((0, 0, 0), (0.2, 1, 0.2)) + nature.box((0.5, 0.5, 0), (0.7, 0.7, 0.2))
        self.assertTrue(sound_faults(tris, [0] * len(tris)))

    def test_a_part_that_swings_into_a_post(self):
        lid = nature.box((0.05, -0.02, 0.1), (0.3, 0.02, 0.12))
        post = nature.box((-0.02, 0.15, 0.0), (0.02, 0.2, 0.3))
        spec = {"Lid": {"kind": "hinge", "axis": "z", "pivot": [0, 0, 0.11], "limit": 120, "rest": 0.0}}
        self.assertTrue(hinge_faults({"Lid": lid}, post, spec))

    def test_a_board_off_the_wall(self):
        self.assertTrue(wall_faults(nature.box((-1, -0.4, 0.1), (1, 0.4, 0.2))))
        self.assertTrue(wall_faults(nature.box((-1, 0.0, 0.0), (1, 0.8, 0.1))))
        self.assertEqual(wall_faults(nature.box((-1, -0.4, 0.0), (1, 0.4, 0.1))), [])

    def test_a_low_seat_and_a_low_roof(self):
        self.assertTrue(seat_faults({"Seat_1": {"position": [0, 0, 0.4]}}, 0.52, 0.57))
        roof = nature.box((-1, 2.0, -1), (1, 2.1, 1))
        self.assertTrue(headroom_faults(roof, {"Seat_1": {"position": [0, 0, 1.5]}}))

    def test_a_beam_across_a_doorway(self):
        self.assertTrue(door_faults(nature.box((-0.5, 2.0, 0.45), (0.5, 2.1, 0.55)), 2, 0.5))
        self.assertEqual(door_faults(nature.box((-0.5, 2.4, 0.45), (0.5, 2.5, 0.55)), 2, 0.5), [])

    def test_a_part_the_table_leaves_out_or_makes_up(self):
        self.assertTrue(moving_faults("Lid", {"Lid", "Door"}, {"Lid", "Door"}))
        self.assertTrue(moving_faults("Lid Door", {"Lid"}, {"Lid"}))
        self.assertTrue(moving_faults("", set(), {"Lid"}))
        self.assertEqual(moving_faults("Lid", {"Lid"}, {"Lid"}), [])

    def test_a_leaf_left_across_a_doorway(self):
        leaf = touching_cube((-0.3, -0.52, 0.0), (0.3, -0.48, 2.2))           # Blender axes: in the doorway at glTF z 0.5
        spec = {"Door": {"kind": "slide", "axis": "x", "limit": 0.05}}
        self.assertTrue(door_faults(opened({"Door": leaf}, [], spec), 2, 0.5))
        spec["Door"]["limit"] = 1.0
        self.assertEqual(door_faults(opened({"Door": leaf}, [], spec), 2, 0.5), [])

    def test_a_drawer_that_runs_off_its_guide(self):
        guide = touching_cube((0.0, 0.0, 0.0), (0.4, 0.4, 0.5))
        drawer = touching_cube((0.1, 0.1, 0.4), (0.2, 0.2, 0.7))
        for travel, want in ((0.09, 0), (0.2, 1)):
            spec = {"Drawer": {"kind": "slide", "axis": "z", "limit": travel}}
            self.assertEqual(len(contact_faults("none", {"Drawer": drawer}, guide, spec)), want)

    def test_a_high_kingpin_and_a_cab_in_the_way(self):
        slots = {"FifthWheel": {"position": [0, 1.0, 1.3]}, "Kingpin": {"position": [0, 0.0, 1.19]}}
        self.assertTrue(coupling_faults(slots, slots))
        trailer = nature.box((-1.3, 1.3, -5.0), (1.3, 3.0, 0.9))
        cab = nature.box((-1.2, 1.4, 0.2), (1.2, 3.0, 2.0))
        self.assertTrue(turn_faults(cab, {"FifthWheel": {"position": [0, 0.0, 1.19]}}, trailer, slots))

    def test_a_lower_counter(self):
        face = face_of(nature.box((-0.5, 0.0, -0.375), (0.5, 0.8, 0.375)), 0, 1)
        self.assertTrue(join_faults(face, face))

    def test_a_coil_that_draws_straight(self):
        self.assertTrue(coil_faults([(0.0, 0.0, i / 40) for i in range(41)], 0.02))


if __name__ == "__main__":
    unittest.main()
