"""The desk gear (art/scripts/desk_gear.py): keyboards, mice, mats, sound, lights, gaming gear, cups and stationery for an office desk.

Plain data like catalog.py, which merges BUILD_DESK, ASSETS_DESK and PAINTS_DESK at its end.
"""

KEYBOARD, MOUSE, MAT = "decor/electronics/keyboard", "decor/electronics/mouse", "decor/electronics/desk-mat"
SPEAKER, HEADPHONES, MICROPHONE = "decor/electronics/speaker", "decor/electronics/headphones", "decor/electronics/microphone"
LAMP, CAMERA_LIGHT, MUG, DESK = "decor/lighting/desk-lamp", "decor/lighting/camera-light", "decor/kitchenware/mug", "decor/desk/"
BLACK, DARK, RUBBER, WHITE, GREY, RED, NAVY = "black", "metal_dark", "rubber", "paint_white", "office_grey", "cloth_red", "navy"
BLUE, GREEN, TEAL, PINK, MUSTARD, CREAM, WOOD, WALNUT = ("fabric_blue", "fabric_green", "trailer_teal", "fabric_pink", "fabric_mustard", "horn_cream",
                                                        "wood_light", "wood_dark")
ACCENT_KEYS = "Accent keys"
GALV, VIOLET, ORANGE, BRASS = "metal_galv", "alien_violet", "basket_orange", "gold"


def _row(name, type_, tags, group=None):
    return {"name": name, "type": type_, "tags": f"new desk office {tags}", "group": group}


ASSETS_DESK = {
    "GO_Keyboard_Mechanical_01": _row("Mechanical keyboard, lit", KEYBOARD, "keyboard gaming mechanical glow", "desk-keyboard"),
    "GO_Keyboard_Compact_01": _row("Compact keyboard", KEYBOARD, "keyboard mechanical small", "desk-keyboard"),
    "GO_Keyboard_Split_01": _row("Split keyboard", KEYBOARD, "keyboard ergonomic split", "desk-keyboard"),
    "GO_Keyboard_Typewriter_01": _row("Typewriter-style keyboard", KEYBOARD, "keyboard retro round keys wood", "desk-keyboard"),
    "GO_Mouse_Office_01": _row("Computer mouse", MOUSE, "mouse computer wireless", "desk-mouse"),
    "GO_Mouse_Gaming_01": _row("Gaming mouse", MOUSE, "mouse computer gaming glow", "desk-mouse"),
    "GO_Mouse_Vertical_01": _row("Vertical mouse", MOUSE, "mouse computer ergonomic", "desk-mouse"),
    "GO_Mouse_Trackball_01": _row("Trackball", MOUSE, "mouse computer ergonomic ball", "desk-mouse"),
    "GO_DeskMat_01": _row("Desk mat with a mouse", MAT, "mat mouse mountains", "desk-mat"),
    "GO_MousePad_01": _row("Mouse pad with wrist rest", MAT, "mat pad mouse wrist", "desk-mat"),
    "GO_Speakers_Pair_01": _row("Pair of desk speakers", SPEAKER, "speaker music audio wood pair", "desk-speaker"),
    "GO_Soundbar_01": _row("Desktop sound bar", SPEAKER, "speaker music audio", "desk-speaker"),
    "GO_Speaker_Portable_01": _row("Portable speaker", SPEAKER, "speaker music audio wireless", "desk-speaker"),
    "GO_HeadphoneStand_01": _row("Headphones on a wooden stand", HEADPHONES, "headphones music audio stand wood", "headphone-stand"),
    "GO_HeadphoneStand_02": _row("Gaming headset on a lit stand", HEADPHONES, "headphones headset gaming stand glow", "headphone-stand"),
    "GO_Microphone_Desk_01": _row("Table microphone", MICROPHONE, "microphone streaming podcast audio", "desk-microphone"),
    "GO_Microphone_Boom_01": _row("Microphone on a boom arm", MICROPHONE, "microphone streaming podcast audio arm", "desk-microphone"),
    "GO_Lamp_Architect_01": _row("Architect's lamp", LAMP, "lamp light arm glow", "office-lamp"),
    "GO_Lamp_Banker_01": _row("Banker's lamp", LAMP, "lamp light classic brass glass glow", "office-lamp"),
    "GO_Lamp_Bar_01": _row("Slim LED desk lamp", LAMP, "lamp light modern led glow", "office-lamp"),
    "GO_Lamp_Mushroom_01": _row("Mushroom lamp", LAMP, "lamp light retro glow", "office-lamp"),
    "GO_RingLight_01": _row("Ring light on a stand", CAMERA_LIGHT, "light streaming video ring glow", "camera-light"),
    "GO_LightPanel_01": _row("Light panel on a stand", CAMERA_LIGHT, "light streaming video panel glow", "camera-light"),
    "GO_DeskFan_01": _row("Desk fan", "appliances/home/fan", "fan cooling retro"),
    "GO_Webcam_01": _row("Webcam on a tripod", DESK + "webcam", "camera streaming video computer"),
    "GO_MacroPad_01": _row("Stream control pad", DESK + "control-pad", "keys streaming gaming computer glow"),
    "GO_GameController_01": _row("Game controller", DESK + "game-controller", "gaming console gamepad"),
    "GO_PhoneStand_01": _row("Phone on a charging stand", DESK + "phone-stand", "phone charger wireless"),
    "GO_DeskClock_01": _row("Digital desk clock", DESK + "clock", "clock time digital wood glow"),
    "GO_TravelMug_01": _row("Travel mug", MUG, "mug coffee travel steel", "office-mug"),
    "GO_Mug_Cat_01": _row("Cat mug", MUG, "mug coffee novelty cat", "office-mug"),
    "GO_Mug_Tall_01": _row("Tall latte mug", MUG, "mug coffee latte", "office-mug"),
    "GO_Tumbler_01": _row("Tumbler with a straw", MUG, "mug cup water straw", "office-mug"),
    "GO_MugWarmer_01": _row("Mug on a warmer", MUG, "mug coffee warmer glow", "office-mug"),
    "GO_Nameplate_01": _row("Desk nameplate, blank", DESK + "nameplate", "name plate brass wood blank"),
    "GO_StickyNotes_01": _row("Sticky note pads", DESK + "sticky-notes", "notes paper stationery"),
    "GO_DeskOrganizer_01": _row("Desk organizer", DESK + "organizer", "pens clips stationery storage"),
    "GO_CardHolder_01": _row("Business card holder", DESK + "card-holder", "cards paper stationery"),
    "GO_FileSorter_01": _row("File sorter with folders", DESK + "file-sorter", "folders files paper stationery storage"),
    "GO_PenStand_01": _row("Pen on a desk base", DESK + "pen-stand", "pen stationery classic"),
    "GO_HolePunch_01": _row("Hole punch", DESK + "hole-punch", "punch paper stationery"),
}
BUILD_DESK = {"desk_gear": {"script": "desk_gear.py", "ids": list(ASSETS_DESK)}}


def _paint(base, parts, **presets):
    """A model's color parts and its presets; a preset gives one swatch per part, in order (None: as built). Underscores in names are spaces."""
    return {"base": base, "parts": parts, "presets": {
        name.replace("_", " "): {"set": {part: swatch for part, swatch in zip(parts, swatches) if swatch}} for name, swatches in presets.items()}}


_LAMP = {"Black": (BLACK,), "White": (WHITE,), "Teal": (TEAL,), "Yellow": ("paint_yellow",)}

PAINTS_DESK = {
    "GO_Keyboard_Mechanical_01": _paint("Charcoal", {"Case": DARK, "Keys": RUBBER, ACCENT_KEYS: RED, "Knob": GALV},
                                        White=(WHITE, GREY, TEAL), Navy=(NAVY, BLUE, MUSTARD), Pink=(PINK, WHITE, VIOLET)),
    "GO_Keyboard_Compact_01": _paint("Cream and blue", {"Case": WHITE, "Letter keys": CREAM, "Side keys": BLUE, ACCENT_KEYS: MUSTARD},
                                     Charcoal=(DARK, GREY, RUBBER, ORANGE), Green=(WHITE, CREAM, GREEN, ORANGE), Pink=(PINK, WHITE, CREAM, VIOLET)),
    "GO_Keyboard_Split_01": _paint("Charcoal", {"Case": DARK, "Keys": RUBBER, ACCENT_KEYS: RED, "Lead": BLACK},
                                   White=(WHITE, GREY, BLUE), Walnut=(WALNUT, CREAM, GREEN)),
    "GO_Keyboard_Typewriter_01": _paint("Dark wood", {"Wooden case": WALNUT, "Key bed": DARK, "Keys": CREAM, "Roller": GALV, "Roller knobs": BLACK},
                                        Light_wood=(WOOD, WHITE, BLACK), Green=("book_green", BLACK, CREAM), Pink=(PINK, DARK, WHITE)),
    "GO_Mouse_Office_01": _paint("Gray", {"Body": GREY, "Wheel and seams": BLACK}, White=(WHITE,), Black=(DARK,), Blue=(BLUE,), Pink=(PINK,)),
    "GO_Mouse_Gaming_01": _paint("Charcoal", {"Body": DARK, "Thumb buttons": RED, "Wings and wheel": BLACK}, White=(WHITE, BLACK, GREY), Red=(RED, DARK),
                                 Green=("tractor_green", DARK)),
    "GO_Mouse_Vertical_01": _paint("Gray", {"Body": GREY, "Thumb buttons": DARK, "Seams": BLACK}, Black=(DARK, GREY), White=(WHITE, GREY), Blue=(BLUE, NAVY)),
    "GO_Mouse_Trackball_01": _paint("Red ball", {"Body": DARK, "Ball": RED, "Ring around the ball": GALV, "Seams": BLACK}, Blue_ball=(None, "truck_blue"),
                                    White=(WHITE, VIOLET), Gray=(GREY, NAVY)),
    "GO_DeskMat_01": _paint("Night blue", {"Sky": NAVY, "Far mountains": BLUE, "Near mountains": "siding_blue", "Sun": MUSTARD, "Mouse": WHITE},
                            Sunset=("terracotta", "fabric_red", "book_red", "lemon", DARK), Forest=("siding_green", GREEN, "roof_green", CREAM),
                            Gray=(DARK, "fabric_grey", GREY, WHITE)),
    "GO_MousePad_01": _paint("Gray", {"Mat": "fabric_grey", "Wrist rest": BLUE, "Edge": BLACK}, Black=(RUBBER, DARK, GREY), Pink=(PINK, WHITE), Green=(GREEN, WHITE)),
    "GO_Speakers_Pair_01": _paint("Light wood", {"Cabinets": WOOD, "Fronts": BLACK, "Cones": DARK, "Dust caps": "copper", "Rings and feet": RUBBER},
                                  Walnut=(WALNUT,), White=(WHITE, GREY), Black=(DARK,), Teal=(TEAL, CREAM)),
    "GO_Soundbar_01": _paint("Gray", {"Case": DARK, "Speaker cloth": "fabric_grey", "End caps": BLACK, "Touch keys": GREY, "Feet": RUBBER},
                             White=(WHITE, GREY, WHITE, DARK), Blue=(NAVY, BLUE)),
    "GO_Speaker_Portable_01": _paint("Blue", {"Speaker cloth": BLUE, "Rubber ends": RUBBER, "Carrying loop": RED, "End plates": GREY},
                                     Red=("fabric_red", None, DARK), Green=(GREEN, None, ORANGE), Black=(DARK, None, TEAL), Pink=(PINK, DARK, VIOLET)),
    "GO_HeadphoneStand_01": _paint("Black and brown", {"Wooden stand": WALNUT, "Headphones": BLACK, "Ear cushions": "leather_brown", "Metal parts": GALV},
                                   White=(WOOD, WHITE, GREY), Teal=(WOOD, TEAL, CREAM), Red=(None, RED, RUBBER)),
    "GO_HeadphoneStand_02": _paint("White", {"Stand": DARK, "Headset shells": WHITE, "Cushions and microphone": BLACK, "Sliders": GALV},
                                   Black=(DARK, RUBBER), Pink=(WHITE, PINK, GREY), Blue=(None, "truck_blue")),
    "GO_Microphone_Desk_01": _paint("Charcoal", {"Body": DARK, "Mesh head": GREY, "Foot and fork": BLACK, "Dial and rings": GALV, "Head bands": RUBBER},
                                    White=(WHITE, GREY, WHITE), Blue=("truck_blue",), Teal=(TEAL, CREAM, DARK)),
    "GO_Microphone_Boom_01": _paint("Charcoal", {"Arm and microphone": DARK, "Mesh head": GREY, "Foot and screen ring": BLACK, "Band": BRASS,
                                                 "Pop screen": RUBBER},
                                    White=(WHITE, GREY, WHITE), Red=(RED,), Blue=(NAVY,)),
    "GO_Lamp_Architect_01": _paint("Red", {"Shade and arms": RED, "Joints and springs": GALV, "Inside of the shade": WHITE}, **_LAMP),
    "GO_Lamp_Banker_01": _paint("Green", {"Glass shade": "glass_green", "Brass stand": BRASS, "Inside of the shade": WHITE}, Blue=("book_blue",),
                                Amber=("rust",), White=("porcelain",), Red=("book_red",)),
    "GO_Lamp_Bar_01": _paint("Charcoal", {"Stand and arm": DARK, "Hinge and touch keys": GALV}, White=(WHITE,), Gold=(BRASS, CREAM), Pink=(PINK, WHITE)),
    "GO_Lamp_Mushroom_01": _paint("Orange", {"Shade and stem": "food_orange", "Switch": GALV}, **{**_LAMP, "Red": (RED,)}),
    "GO_RingLight_01": _paint("Black", {"Ring and foot": BLACK, "Lower pole": DARK, "Upper pole and clip": GALV}, White=(WHITE, GREY), Pink=(PINK, WHITE)),
    "GO_LightPanel_01": _paint("Black", {"Case and foot": BLACK, "Lower pole and controls": DARK, "Fork": GALV}, White=(WHITE, GREY)),
    "GO_DeskFan_01": _paint("Teal", {"Body": TEAL, "Blades and keys": WHITE, "Wire cage": GALV, "Hub": DARK}, Cream=(CREAM, TEAL), Red=(RED,), Black=(BLACK, GREY),
                            Pink=(PINK,)),
    "GO_Webcam_01": _paint("Black", {"Camera": BLACK, "Tripod": DARK, "Lens ring and neck": GALV, "Lens": "screen", "Tripod feet": RUBBER},
                           White=(WHITE, GREY), Blue=("truck_blue",)),
    "GO_MacroPad_01": _paint("Black", {"Case": BLACK, "Keys": RUBBER, "Stand": DARK}, White=(WHITE, DARK, GREY)),
    "GO_GameController_01": _paint("White", {"Body": WHITE, "Cross pad and triggers": BLACK, "Sticks": DARK, "Buttons": GREY}, Black=(RUBBER, DARK), Red=(RED,), Blue=("truck_blue",),
                                   Purple=(VIOLET,)),
    "GO_PhoneStand_01": _paint("Gray", {"Stand": GREY, "Phone": BLACK, "Screen": NAVY, "Clock figures": WHITE}, Black=(DARK,), Pink=(PINK, WHITE, VIOLET)),
    "GO_DeskClock_01": _paint("Dark wood", {"Wooden case": WALNUT, "Display": BLACK, "Buttons": GALV}, Light_wood=(WOOD,), White=(WHITE,), Black=(DARK,)),
    "GO_TravelMug_01": _paint("Blue", {"Body": "truck_blue", "Grip and foot": RUBBER, "Lid": DARK, "Slider": RED, "Steel rim": GALV}, Green=("book_green",),
                              White=(WHITE, GREY, WHITE), Steel=(GALV, DARK), Pink=(PINK, WHITE, WHITE)),
    "GO_Mug_Cat_01": _paint("Ginger", {"Mug": "orange_cat", "Forehead stripes": "rust", "Muzzle": WHITE, "Ears and nose": "pink", "Coffee": "dark_brown"},
                            Gray=("grey_cat", DARK), Cream=("cream", "tan"), Brown=("teddy", WALNUT)),
    "GO_Mug_Tall_01": _paint("Green and cream", {"Lower glaze and handle": "tile_green", "Upper glaze": "cream", "Foam heart": "linen", "Coffee": "dark_brown"},
                             Blue=("tile_blue", WHITE), Terracotta=("terracotta",), Black=(DARK, GREY)),
    "GO_Tumbler_01": _paint("Pink", {"Cup": PINK, "Lid": WHITE, "Steel rim": GALV}, Cream=(CREAM,), Blue=("tile_blue",), Green=(GREEN, CREAM), Black=(DARK, BLACK)),
    "GO_MugWarmer_01": _paint("Green mug", {"Mug": "book_green", "Warmer": RUBBER, "Coffee": "dark_brown", "Switch": WHITE}, Blue_mug=("truck_blue",),
                              White_mug=("porcelain", WALNUT), Red_mug=(RED,)),
    "GO_Nameplate_01": _paint("Brass on dark wood", {"Wooden wedge": WALNUT, "Name plate": BRASS, "Screws": GALV}, Steel_on_black=(BLACK, GALV, DARK),
                              White_on_light_wood=(WOOD, WHITE), Black_on_light_wood=(WOOD, BLACK)),
    "GO_StickyNotes_01": _paint("Yellow on top", {"Top pad": "lemon", "Middle pad": PINK, "Bottom pad": "tile_blue", "Handwriting": BLACK},
                                Green_on_top=("apple_green", "lemon", PINK), Orange_on_top=("food_orange", "lemon", "apple_green")),
    "GO_DeskOrganizer_01": _paint("Dark gray", {"Organizer": "office_dark", "Note pad": "lemon", "Clips and pen tips": GALV}, White=(WHITE,), Wood=(WOOD,),
                                  Teal=(TEAL,), Pink=(PINK,)),
    "GO_CardHolder_01": _paint("Steel", {"Holder": GALV, "Cards": "paper", "Printed mark": "truck_blue", "Printed lines": "fur_grey"}, Black=(BLACK,), Gold=(BRASS,),
                               Wood=(WALNUT, None, GREEN)),
    "GO_FileSorter_01": _paint("Charcoal", {"Rack": DARK, "First folder": MUSTARD, "Second folder": "tile_blue", "Third folder": RED, "Fourth folder": GREEN},
                               Manila=(DARK, "tan", "tan_uniform", "straw", "tan"), White_rack=(WHITE,)),
    "GO_PenStand_01": _paint("Red pen", {"Pen": "book_red", "Stone base": BLACK, "Brass parts": BRASS}, Blue_pen=("book_blue",), Green_pen=("book_green",),
                             Marble=(NAVY, WHITE)),
    "GO_HolePunch_01": _paint("Red", {"Lever": RED, "Base": RUBBER, "Steel plate": GALV, "Punches": DARK}, Blue=("truck_blue",), Black=(DARK, None, None, BLACK), Teal=(TEAL,)),
}
