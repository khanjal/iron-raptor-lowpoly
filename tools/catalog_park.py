"""Far pieces of a city park: places to play, a carousel, a bandstand, water, trees (art/scripts/park_*.py; docs/assets/briefs/park.md).

Plain data like catalog.py, which merges BUILD_PARK, ASSETS_PARK and PAINTS_PARK at its end.
"""

RED, BLUE, GREEN, WHITE, YELLOW, TEAL = "cloth_red", "truck_blue", "tractor_green", "enamel_white", "paint_yellow", "trailer_teal"
ROOF_RED, ORANGE, MAT = "roof_red", "food_orange", "fabric_blue"
GREY, DARK, CLAY, LEMON = "office_grey", "office_dark", "terracotta", "banana_yellow"
ON_BLUE, ON_GREEN, PALE = "Blue ground", "Green ground", "Light stone"
PLAY, COURT, CHILD = "street/park/playground", "street/park/court", "playground children play"
TREE = "nature/trees"

# id: (name, type, tags, name of its own color, {part: swatch}, {preset: swatch of the first part, or {part: swatch}})
PLAYS = {
    "GR_PlayTowerFar_01": ("Climbing tower with slide", PLAY, f"{CHILD} slide bridge climbing", ON_BLUE, {"Mat": MAT}, {ON_GREEN: GREEN, "Red ground": ROOF_RED, "Sand": "tan"}),
    "GR_SwingSetFar_01": ("Four swings", PLAY, f"{CHILD} swing", ON_BLUE, {"Mat": MAT}, {ON_GREEN: GREEN, "Red ground": ROOF_RED, "Sand": "tan"}),
    "GR_PlayCornerFar_01": ("Play corner for small children", PLAY, f"{CHILD} sandbox seesaw spring rider roundabout", "Wood chips", {"Ground": "tan"}, {ON_BLUE: MAT, ON_GREEN: GREEN}),
    "GR_BasketballCourtFar_01": ("Basketball court", COURT, "sports basketball hoop fence", "Blue", {"Court": BLUE}, {"Green": GREEN, "Gray": DARK}),
    "GR_TennisCourtFar_01": ("Tennis court", COURT, "sports tennis net fence", "Green", {"Court": GREEN}, {"Blue": BLUE, "Red clay": CLAY}),
    "GR_DogRunFar_01": ("Dog run", "street/park/dog-run", "dog pet fence agility tunnel", "Wood chips", {"Ground": "tan"}, {ON_GREEN: GREEN, "Gray ground": GREY}),
    "GR_ChessTablesFar_01": ("Chess tables", "street/park/table", "chess board game stone stools", PALE, {"Tables and stools": "stucco"}, {"Gray": GREY, "Dark": DARK}),
}
SIGHTS = {
    "GR_CarouselFar_01": ("Carousel", "street/park/carousel", "carousel merry-go-round horses fair turning ride", "Red", {"Roof and trim": RED}, {"Blue": BLUE, "Green": GREEN, "Teal": TEAL}),
    "GR_CarouselHallFar_01": ("Carousel in a glass hall", "street/park/carousel", "carousel merry-go-round horses pavilion glass river turning ride", "Red", {"Carousel roof and trim": RED}, {"Blue": BLUE, "Green": GREEN, "Teal": TEAL}),
    "GR_BandstandFar_01": ("Bandstand", "street/park/bandstand", "bandstand gazebo pavilion music", "Green roof", {"Roof": "roof_green"}, {"Red roof": ROOF_RED, "Blue roof": BLUE, "Gray roof": "shingle"}),
    "GR_ParkFountainFar_01": ("Park fountain", "street/park/fountain", "fountain water jets stone plaza", PALE, {"Basin and bowls": "stucco"}, {"Gray": GREY, "Dark": DARK}),
    "GR_BoatPondFar_01": ("Pond with model boats", "street/park/pond", "pond water model toy sailboat", PALE, {"Edge": "stucco"}, {"Gray": GREY, "Brick": "brick"}),
    "GV_RowboatFar_01": ("Rowing boat", "vehicles/water/rowboat", "row boat oars lake hire", "Blue", {"Hull": BLUE}, {"Red": RED, "Green": GREEN, "White": WHITE}),
    "GR_BoatLandingFar_01": ("Boat landing", "street/park/boat-landing", "jetty dock pier lake wood", "Brown", {"Woodwork": "crust"}, {"Gray": "wood_grey", "Dark": "dark_brown"}),
    "GR_ParkGateFar_01": ("Park gate", "street/park/gate", "gate iron railing stone entrance", "Green", {"Gate and railing": "pine"}, {"Black": "black", "Dark gray": "metal_dark"}),
}
LIGHT, SHADE, TRUNK, AUTUMN, SUMMER = "Light leaves", "Shaded leaves", "Trunk and branches", "Autumn", "Summer"
GREENS = {LIGHT: "grass", SHADE: "leaf_dark"}
TREES = {
    "NT_WillowFar_01": ("Weeping willow", f"{TREE}/willow", "willow weeping water", "Green", {LIGHT: "corn_leaf", SHADE: "corn_green", TRUNK: "bark"},
                        {"Spring": {LIGHT: "pear_green", SHADE: "apple_green"}, AUTUMN: {LIGHT: YELLOW, SHADE: "golden"}}),
    "NT_CherryBlossomFar_01": ("Cherry in blossom", f"{TREE}/cherry", "cherry blossom sakura spring pink japan", "Pink", {LIGHT: "pink", SHADE: "fabric_pink", TRUNK: "dark_brown"},
                               {"White": {LIGHT: "porcelain", SHADE: "paint_white"}, SUMMER: GREENS, AUTUMN: {LIGHT: ORANGE, SHADE: CLAY}}),
    "NT_MapleAutumnFar_01": ("Maple in autumn", f"{TREE}/maple", "maple autumn fall orange", "Orange", {LIGHT: ORANGE, "Leaves": "basket_orange", SHADE: CLAY, TRUNK: "bark"},
                             {"Yellow": {LIGHT: LEMON, "Leaves": YELLOW, SHADE: "golden"}, "Red": {LIGHT: "label_red", "Leaves": RED, SHADE: "fabric_red"},
                              SUMMER: {**GREENS, "Leaves": "plant_green"}}),
    "NT_GinkgoFar_01": ("Ginkgo in autumn", f"{TREE}/ginkgo", "ginkgo autumn fall yellow japan avenue", "Yellow", {LIGHT: LEMON, SHADE: YELLOW, TRUNK: "wood_grey"}, {SUMMER: GREENS}),
    "NT_PoplarFar_01": ("Poplar", f"{TREE}/poplar", "poplar avenue river tall narrow", "Green", {"Leaves": "plant_green", LIGHT: "grass", SHADE: "leaf_dark", TRUNK: "bark"},
                        {AUTUMN: {"Leaves": YELLOW, LIGHT: LEMON, SHADE: "golden"}}),
    "NT_BareTreeFar_01": ("Bare tree", f"{TREE}/bare", "bare winter leafless branches", "Brown", {TRUNK: "bark"}, {"Gray": {TRUNK: "wood_grey"}, "Snowy": {TRUNK: "porcelain"}}),
}
ROWS = {**PLAYS, **SIGHTS, **TREES}
ASSETS_PARK = {aid: {"name": f"{name}, distant", "type": kind, "tags": f"new distant lod background city park {tags}", "group": None}
               for aid, (name, kind, tags, *_) in ROWS.items()}
PAINTS_PARK = {aid: {"base": own, "parts": parts, "presets": {k: {"set": v if isinstance(v, dict) else {next(iter(parts)): v}} for k, v in others.items()}, "chip": "changed"}
               for aid, (_, _, _, own, parts, others) in ROWS.items()}
BUILD_PARK = {
    "park_play": {"script": "park_play.py", "ids": list(PLAYS)},
    "park_sights": {"script": "park_sights.py", "ids": list(SIGHTS)},
    "park_trees": {"script": "park_trees.py", "ids": list(TREES)},
}
