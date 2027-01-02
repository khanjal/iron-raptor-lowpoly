"""What is in the closet (kit_closet.py): the bodies, each slot's garments with their colours, and the ready-made outfits. Plain data."""

from dataclasses import dataclass, field

import kit_pieces

WEAR = kit_pieces.load()
BODY = "Body"
SKIN = "skin"
HAIR = "hair_black"          # every haircut and the brows, so that one swatch paints them all
# garments that several outfits wear, and a part that several garments have
DRESS_SHIRT, SUIT_JACKET, PENCIL_SKIRT = "Dress shirt", "Suit jacket", "Pencil skirt"
DRESS_SHOES, BALLET_FLATS, CHELSEA_BOOTS = "Dress shoes", "Ballet flats", "Chelsea boots"
SLEEVE_ENDS = "Collar and cuffs"


@dataclass(frozen=True)
class Shape:
    """One body: its model id, height in metres, base and mass factor of the people kit, the outfit it starts in, and how far
    (metres) a belly gives way to the forearms of someone sitting, whose hands it would otherwise push off the thighs."""
    id: str
    label: str
    height: float
    base: str
    build: float
    starts: str
    brow: str = HAIR
    face: dict = field(default_factory=dict)
    soft_belly: float = 0.0


@dataclass(frozen=True)
class Garment:
    """One choice of a slot: its label, its piece of the wardrobe, the swatch of each of its named parts (the first is its main colour), and the other
    slots that should be empty with it, because it does not fit under or over them."""
    label: str
    piece: str
    parts: dict
    options: dict = field(default_factory=dict)
    without: tuple = ()
    socks: str | None = None                                    # the swatch of the socks that show under long trousers; None: bare ankles
    repaint: dict = field(default_factory=dict)          # swatches the piece has of its own: swatch -> (the part's name, the swatch it gets here)
    hooded: bool = False                                 # a hood lies on its back

    def colours(self):
        """(name, swatch) of every part, the main one first."""
        return [*self.parts.values(), *self.repaint.values(), *([("Socks", self.socks)] if self.socks else [])]

    def make(self):
        return WEAR[self.piece](**{**{argument: swatch for argument, (_name, swatch) in self.parts.items()}, **self.options})


@dataclass(frozen=True)
class Slot:
    """What the slot is called, and the name of wearing nothing in it (None: something is always worn)."""
    label: str
    none: str | None = None


BODIES = {
    "man": Shape("GP_Wardrobe_Man_01", "Man", 1.80, "man", 1.0, "Office classic"),
    "woman": Shape("GP_Wardrobe_Woman_01", "Woman", 1.70, "woman", 1.0, "Smart casual", face={"smile": 1.3}),
    "man_broad": Shape("GP_Wardrobe_ManBroad_01", "Broad man", 1.84, "man", 1.28, "Friday", face={"brow": 1.3, "nose": 1.15}, soft_belly=.035),
    "woman_broad": Shape("GP_Wardrobe_WomanBroad_01", "Broad woman", 1.68, "woman", 1.35, "Day dress", face={"smile": 1.6}),
}
SLOTS = {"Hair": Slot("Hair", "Bald"), "Top": Slot("Top"), "Outer": Slot("Jacket", "None"), "Bottom": Slot("Bottoms"), "Shoes": Slot("Shoes"),
         "Tie": Slot("Tie", "None"), "Beard": Slot("Beard", "None")}
# what a garment is cut with: trousers for a tucked-in top, so that they have their belt (a loose top hides it), and a jacket for a loose one (LOOSE)
LOOSE = WEAR["tee"]
CONTEXT = {"Top": WEAR["work_shirt"], "Bottom": WEAR["trousers"], "Shoes": WEAR["dress_shoes"]}


def hair(label, name, **more):
    return Garment(label, name, {"colour": ("Hair", HAIR), **more})


def beard(label, name):
    """A beard that closes round the mouth has one of its own, drawn on it."""
    return hair(label, name, lips=("Mouth", "meat_red"))


def wear(label, name, options=None, without=(), repaint=None, socks=None, hooded=False, **parts):
    """A garment; parts: argument of its piece = (the part's name, its swatch), the main one first."""
    return Garment(label, name, parts, options or {}, without, socks, repaint or {}, hooded)


HOODED = ("Outer", "Tie")    # a hood on the back leaves no room for a jacket
TIELESS = ("Tie",)           # a tie goes on a collared shirt, tucked in
# A game counts on the order: new garments go at the end of their slot, new outfits at the end of the list.
CLOSET = {
    "Hair": [
        hair("Short", "short_hair"), hair("Side part", "side_part"), hair("Swept back", "swept_back"), hair("Buzz cut", "buzz_cut"), hair("Curls", "curls"),
        hair("Shag", "shag"), hair("Thinning", "horseshoe"), hair("Bob", "bob"), hair("Long", "long_hair"),
        hair("Ponytail", "ponytail", tie=("Hair tie", "egg_blue")), hair("Braid", "braid_hair", tie=("Hair tie", "egg_blue")),
    ],
    "Top": [
        wear(DRESS_SHIRT, "dress_shirt", colour=("Shirt", "enamel_white"), trim=(SLEEVE_ENDS, "linen")),
        wear("Rolled sleeves", "rolled_shirt", colour=("Shirt", "siding_blue"), trim=("Rolled cuffs", "porcelain")),
        wear("Flannel shirt", "work_shirt", repaint={"straw": ("Buttons", "straw")}, colour=("Shirt", "fabric_red"), trim=(SLEEVE_ENDS, "barn_red")),
        wear("Polo", "polo", without=TIELESS, colour=("Shirt", "leaf_dark"), trim=("Collar", "enamel_white")),
        wear("T-shirt", "tee", without=TIELESS, colour=("Shirt", "rust"), trim=("Neck and sleeve ends", "cream")),
        wear("Striped jersey", "breton_top", without=TIELESS, colour=("Shirt", "linen"), stripe=("Stripes", "label_blue")),
        wear("Flower shirt", "holiday_shirt", without=TIELESS, colour=("Shirt", "trailer_teal"), flowers=("Flowers", "porcelain"),
             middles=("Flower middles", "food_orange")),
        wear("Turtleneck", "turtleneck", without=TIELESS, colour=("Sweater", "roof_red")),
        wear("V-neck sweater", "v_neck_sweater", without=TIELESS, colour=("Sweater", "alien_violet"), trim=("Hem and cuffs", "grape_purple"),
             shirt=("Shirt", "paper")),
        wear("Argyle vest", "argyle_vest", without=TIELESS, colour=("Vest", "fabric_mustard"), trim=("Diamonds", "brick"), shirt=("Shirt", "paper")),
        wear("Festive sweater", "festive_sweater", without=TIELESS, colour=("Sweater", "label_red"), trim=("Trees and trim", "pine"),
             snow=("Snow", "porcelain")),
        wear("Quarter zip", "quarter_zip", without=TIELESS, colour=("Fleece", "book_green"), trim=(SLEEVE_ENDS, "beetle_green"),
             zip_colour=("Zip", "metal_galv")),
        wear("Hoodie", "hoodie", without=HOODED, hooded=True, colour=("Hoodie", "water_blue"), trim=("Pouch and cuffs", "tile_blue")),
        wear("Bow blouse", "bow_blouse", without=TIELESS, colour=("Blouse", "fabric_pink"), bow=("Bow", "cloth_red")),
        wear("Day dress top", "dress_bodice", without=TIELESS, colour=("Dress", "cap_red"), trim=("Neck and sleeve ends", "book_red")),
        wear("Wrap top", "wrap_bodice", without=TIELESS, colour=("Wrap", "black"), edge=("Edges", "grey_suit")),
        wear("Pajama top", "pajama_top", without=TIELESS, colour=("Pajamas", "tile_green"), piping=("Piping", "enamel_cream")),
        wear("Coverall top", "coverall_top", without=TIELESS, colour=("Coverall", "tan_b"), trim=("Patches and cuffs", "dead_wood"),
             zip_colour=("Zip", "metal_galv")),
        wear("Creature suit top", "creature_top", without=HOODED, hooded=True, colour=("Fleece", "paint_white"), belly=("Belly and ears", "teddy")),
    ],
    "Outer": [
        wear(SUIT_JACKET, "blazer", colour=("Jacket", "rubber"), lapel=("Lapels", "black_c"), button=("Buttons", "black_c")),
        wear("Blazer", "blazer", colour=("Jacket", "navy"), lapel=("Lapels", "screen"), button=("Buttons", "alien_gold")),
        wear("Cardigan", "long_cardigan", colour=("Cardigan", "dough"), trim=("Edges", "crust")),
        wear("Fleece vest", "fleece_vest", colour=("Vest", "metal_dark"), trim=("Pocket and hem", "shingle"), zip_colour=("Zip", "office_grey")),
        wear("Puffer vest", "puffer_vest", colour=("Vest", "basket_orange"), seam=("Seams", "copper"), edge=("Edges", "copper")),
        wear("Zip hoodie", "zip_hoodie", hooded=True, colour=("Hoodie", "fur_grey"), trim=("Cords and pockets", "stucco")),
        wear("Denim jacket", "denim_jacket", colour=("Jacket", "truck_blue"), stitch=("Stitching", "siding_yellow")),
        wear("Windbreaker", "windbreaker", colour=("Jacket", "plant_green"), trim=("Edges and cuffs", "paint_yellow")),
    ],
    "Bottom": [
        wear("Chinos", "chinos", colour=("Pants", "tan_uniform"), belt=("Belt", "leather_brown"), buckle=("Buckle", "gold"), seam=("Seams", "khaki_dark")),
        wear("Jeans", "trousers", {"turnup": "denim"}, colour=("Jeans", "denim"), belt=("Belt", "leather_brown"), buckle=("Buckle", "gold")),
        wear("Suit pants", "suit_trousers", socks="alien_dark", colour=("Pants", "rubber_b"), belt=("Belt", "black_b"), buckle=("Buckle", "gold"),
             crease=("Creases", "black_b")),
        wear("Cargo pants", "cargo_trousers", {"low": .125}, repaint={"navy": ("Pocket seams", "mould"), "metal_dark": ("Buckle", "gold")},
             colour=("Pants", "fabric_green"), belt=("Belt", "dark_brown")),
        wear("Wide-leg pants", "wide_trousers", colour=("Pants", "fabric_brown"), waistband=("Waistband", "dark_brown")),
        wear("Joggers", "joggers", colour=("Joggers", "fabric_grey"), trim=("Stripes", "orange_cat")),
        wear("Shorts", "walking_shorts", colour=("Shorts", "fabric_blue"), belt=("Belt", "leather_brown"), buckle=("Buckle", "gold"), seam=("Seams", "log")),
        wear("Leggings", "leggings", colour=("Leggings", "curtain_dark")),
        wear(PENCIL_SKIRT, "pencil_skirt", colour=("Skirt", "black_b"), waistband=("Waistband", "office_dark")),
        wear("Plaid skirt", "plaid_skirt", colour=("Skirt", "roof_green"), check=("Check", "corn_cob"), waistband=("Waistband", "dark_brown")),
        wear("Day dress skirt", "day_skirt", colour=("Dress", "flannel"), waistband=("Waistband", "rust_dark")),
        wear("Pajama bottoms", "pajama_bottoms", colour=("Pajamas", "siding_green"), check=("Check", "corn_green")),
        wear("Coverall legs", "coverall_legs", colour=("Coverall", "tan_c"), trim=("Patches", "wood_grey")),
        wear("Creature suit legs", "creature_legs", colour=("Fleece", "white_b"), cuff=("Cuffs", "tan_d")),
    ],
    "Shoes": [
        wear(DRESS_SHOES, "dress_shoes", colour=("Shoes", "shoe_black"), sole=("Soles", "glass_brown")),
        wear("Loafers", "loafers", colour=("Shoes", "hat_brown"), sole=("Soles", "glass_brown"), strap=("Strap", "brown_coat")),
        wear("Sneakers", "sneakers", colour=("Shoes", "egg_white"), sole=("Soles", "horn_cream"), laces=("Laces", "apple_green")),
        wear("High tops", "high_tops", colour=("Shoes", "book_blue"), sole=("Soles", "horn_cream"), laces=("Laces", "apple_green")),
        wear(CHELSEA_BOOTS, "chelsea_boots", colour=("Boots", "bark"), sole=("Soles", "glass_brown"), elastic=("Side panels", "dirt")),
        wear(BALLET_FLATS, "ballet_flats", colour=("Shoes", "berry_red"), sole=("Soles", "glass_brown"), bow=("Bow", "terracotta")),
        wear("Rain boots", "rain_boots", colour=("Boots", "tractor_green"), sole=("Soles", "glass_brown"), band=("Bands", "wood_dark")),
        wear("Socks", "socks", colour=("Socks", "wing_blue"), toe=("Toes", "lemon")),
        wear("Socks and sandals", "socks_and_sandals", colour=("Straps", "brown_coat"), sole=("Soles", "glass_brown"), sock=("Socks", "lemon")),
        wear("Bunny slippers", "bunny_slippers", colour=("Slippers", "pink"), sole=("Ears and soles", "wallpaper"), dark=("Eyes and nose", "bark")),
    ],
    "Tie": [
        wear("Tie", "tie", colour=("Tie", "hay")),
    ],
    "Beard": [
        beard("Short beard", "short_beard"), beard("Full beard", "bushy_beard"), beard("Long beard", "long_beard"), beard("Goatee", "goatee"),
        hair("Chin curtain", "chin_curtain"), hair("Sideburns", "sideburns"), hair("Moustache", "lip_moustache"),
        wear("Stubble", "stubble", colour=("Stubble", "skin_dark")), hair("Soul patch", "soul_patch"),
        hair("Chin point", "chin_point"), beard("Ducktail", "ducktail"),
        hair("Braided beard", "braided_beard", lips=("Mouth", "meat_red"), tie=("Beard ring", "golden")),
        hair("Mutton chops", "mutton_chops"), hair("Short sideburns", "short_sideburns"),
    ],
}

OUTFITS = {
    "Office classic": {"Hair": "Side part", "Top": DRESS_SHIRT, "Tie": "Tie", "Bottom": "Chinos", "Shoes": "Loafers"},
    "Smart casual": {"Hair": "Bob", "Top": "Striped jersey", "Outer": "Blazer", "Bottom": "Jeans", "Shoes": BALLET_FLATS},
    "Full suit": {"Hair": "Swept back", "Top": DRESS_SHIRT, "Tie": "Tie", "Outer": SUIT_JACKET, "Bottom": "Suit pants", "Shoes": DRESS_SHOES},
    "Skirt suit": {"Hair": "Long", "Top": "Bow blouse", "Outer": SUIT_JACKET, "Bottom": PENCIL_SKIRT, "Shoes": BALLET_FLATS},
    "Friday": {"Hair": "Curls", "Top": "Flower shirt", "Bottom": "Shorts", "Shoes": "Socks and sandals"},
    "Day dress": {"Hair": "Braid", "Top": "Day dress top", "Bottom": "Day dress skirt", "Shoes": BALLET_FLATS},
    "Wrap dress": {"Hair": "Long", "Top": "Wrap top", "Bottom": PENCIL_SKIRT, "Shoes": DRESS_SHOES},
    "Programmer": {"Hair": "Shag", "Top": "T-shirt", "Outer": "Zip hoodie", "Bottom": "Jeans", "Shoes": "Sneakers"},
    "Finance floor": {"Hair": "Short", "Top": "Rolled sleeves", "Outer": "Fleece vest", "Bottom": "Chinos", "Shoes": "Loafers"},
    "Professor": {"Hair": "Thinning", "Top": "Argyle vest", "Outer": "Cardigan", "Bottom": "Cargo pants", "Shoes": CHELSEA_BOOTS},
    "Gallery": {"Hair": "Buzz cut", "Top": "Turtleneck", "Bottom": "Wide-leg pants", "Shoes": CHELSEA_BOOTS},
    "Winter party": {"Hair": "Ponytail", "Top": "Festive sweater", "Bottom": "Plaid skirt", "Shoes": "Loafers"},
    "Weekend": {"Hair": "Ponytail", "Top": "Quarter zip", "Bottom": "Leggings", "Shoes": "Sneakers"},
    "Working from home": {"Hair": "Shag", "Top": "Pajama top", "Bottom": "Pajama bottoms", "Shoes": "Bunny slippers"},
    "Coveralls": {"Hair": "Short", "Top": "Coverall top", "Bottom": "Coverall legs", "Shoes": "Rain boots"},
    "Creature suit": {"Hair": "Curls", "Top": "Creature suit top", "Bottom": "Creature suit legs", "Shoes": "Socks"},
}


def mesh_name(slot, garment):
    """The name of a garment's mesh in the GLB: Top_WorkShirt."""
    if garment is None:
        return BODY
    return f"{slot}_{''.join(word[:1].upper() + word[1:] for word in garment.label.replace('-', ' ').split())}"
