# Brief: food

Every food was redrawn from scratch (2026-12-21) on `art/scripts/food_kit.py`, with the drawings in `food_meals.py`, `food_produce.py`, `food_packaged.py` and `food_new.py`. Sizes are the earlier models' real-world sizes, kept so that nothing placed in a scene moves; the new models are sized from ordinary shop items. Each model is drawn around the one thing below that says what it is.

- **Budget:** 150 to 800 triangles for the default choice; plain boxes may be under, a few busy ones are over.
- **Condition** (`Fresh`, `Rotten`): on food that rots. The food's own colours show through; bruises and rounded mould patches lie on the surface; soft food sags. Packaging has none.
- **Topping / Box / Top / Bunch:** option groups (separate meshes, one shown at a time).
- **Glass:** bottles and jars use the see-through `clear_*` swatches with the contents modelled inside as a solid body; cans, cartons and squeeze bottles are solid.
- **References:** drawn mostly from knowledge of the objects; no reference picture was traced or saved.

## Produce

| Model | Reads at 256 px by | Triangles | Size (m, w x h x d) |
|---|---|---|---|
| `FD_Apple_01` | a squat dimpled globe, a stalk in the hollow and one leaf | 274 | 0.082 x 0.09 x 0.082 |
| `FD_Orange_01` | a dimpled orange ball with a single leaf. | 245 | 0.077 x 0.078 x 0.078 |
| `FD_Banana_01` | a yellow crescent with five flat sides, a green neck and a black tip. | 124 | 0.202 x 0.052 x 0.034 |
| `FD_BananaBunch_01` | a fanned hand of curved yellow fingers joined at a green crown. | 446 | 0.202 x 0.093 x 0.158 |
| `FD_Carrot_01` | a ringed orange taper standing under a feathery green top. | 288 | 0.039 x 0.206 x 0.04 |
| `FD_Tomato_01` | a squat lobed red fruit with a green star on top. | 306 | 0.077 x 0.062 x 0.076 |
| `FD_Lemon_01` | a bright yellow oval with a nipple at each end. | 220 | 0.075 x 0.058 x 0.057 |
| `FD_Pear_01` | a narrow neck over a fat bottom, green, with a crooked stalk. | 232 | 0.074 x 0.123 x 0.074 |
| `FD_Strawberry_01` | a red cone full of seeds under a ruff of green leaves. | 244 | 0.048 x 0.066 x 0.049 |
| `FD_Potato_01` | a lumpy tan oval with dark eyes. | 147 | 0.093 x 0.05 x 0.064 |
| `FD_Onion_01` | a golden bulb with ribs, a dry twisted neck and whiskery roots. | 316 | 0.08 x 0.097 x 0.08 |
| `FD_Corn_01` | rows of bumpy yellow kernels in peeled-back green husks, with silk. | 810 | 0.143 x 0.207 x 0.131 |
| `FD_Lettuce_01` | an open rosette of frilled leaves, dark at the edge, pale in the heart. | 744 | 0.175 x 0.126 x 0.184 |
| `FD_Cabbage_01` | a pale tight ball wrapped in darker veined leaves that flare at the foot. | 772 | 0.181 x 0.145 x 0.176 |
| `FD_Pumpkin_01` | deep ribs round a squat orange globe and a curled stalk. | 556 | 0.298 x 0.237 x 0.268 |
| `FD_Watermelon_01` | red flesh with black seeds inside a striped skin: the cut melon and one slice. | 528 | 0.36 x 0.25 x 0.26 |
| `FD_Apple_Cut_01` | a red half with its cream face, core and pips, and a wedge beside it. | 275 | 0.141 x 0.066 x 0.075 |
| `FD_Orange_Cut_01` | an orange half showing its segments like a wheel, and a wedge. | 252 | 0.13 x 0.05 x 0.081 |
| `FD_Lemon_Cut_01` | a bright lemon half with pale spokes, and a wedge. | 252 | 0.1 x 0.043 x 0.069 |
| `FD_WatermelonSlice_01` | a red triangle with black seeds standing on its green rind, another lying by it. | 220 | 0.265 x 0.15 x 0.199 |
| `FD_BellPepper_01` | four fat lobes, a glossy box shape and a thick green stalk. | 284 | 0.081 x 0.118 x 0.081 |
| `FD_ChiliPepper_01` | two slim curved red pods with green caps. | 248 | 0.129 x 0.021 x 0.069 |

## Bakery

| Model | Reads at 256 px by | Triangles | Size (m, w x h x d) |
|---|---|---|---|
| `FD_BreadLoaf_01` | a mushroom-topped slashed loaf with pale slices falling off the cut end. | 228 | 0.25 x 0.082 x 0.1 |
| `FD_Baguette_01` | a very long golden stick with pale diagonal ears. | 260 | 0.064 x 0.059 x 0.7 |
| `FD_Pie_01` | a fluted crust round a lattice over red filling, in a flared tin. | 642 | 0.24 x 0.065 x 0.228 |
| `FD_Cake_01` | two tiers with dripping icing on a stand, lit candles and a cherry. | 754 | 0.32 x 0.25 x 0.304 |
| `FD_Donut_01` | a fat ring with dripping icing. | 592 | 0.09 x 0.045 x 0.09 |
| `FD_CookieJar_01` | a bellied glass jar of chocolate chip cookies under a terracotta lid. | 798 | 0.18 x 0.23 x 0.18 |
| `FD_Donut_Filled_01` | a puffed sugared round with a pale waist and red jam squeezing from the side. | 261 | 0.094 x 0.049 x 0.1 |
| `FD_LongJohn_01` | a long rounded bar with a slab of chocolate icing. | 340 | 0.15 x 0.045 x 0.061 |
| `FD_Twist_01` | two ropes of dough wound round each other, dusted with sugar. | 432 | 0.147 x 0.042 x 0.043 |
| `FD_Cruller_01` | a ring of deep twisted ridges with golden crests. | 484 | 0.095 x 0.037 x 0.095 |
| `FD_DonutHoles_01` | a little heap of round donut holes in different glazes. | 634 | 0.103 x 0.067 x 0.086 |
| `FD_DonutBox_01` | an open pink box holding a dozen donuts in mixed icing. | 660 | 0.24 x 0.191 x 0.234 |
| `FD_Croissant_01` | a crescent of puffed layers with curled horns. | 760 | 0.137 x 0.058 x 0.085 |
| `FD_ChocolateCroissant_01` | a square-rolled pastry with dark chocolate at the ends and a zigzag on top. | 312 | 0.126 x 0.054 x 0.078 |

## Dairy

| Model | Reads at 256 px by | Triangles | Size (m, w x h x d) |
|---|---|---|---|
| `FD_MilkCarton_01` | the gable top, a blue band and a drop. | 141 | 0.07 x 0.25 x 0.073 |
| `FD_MilkBottle_01` | an old glass bottle full of milk with a wide neck and a foil cap. | 378 | 0.08 x 0.23 x 0.08 |
| `FD_EggCarton_01` | two rows of six white and brown eggs in a pulp tray, lid thrown back. | 1104 | 0.313 x 0.144 x 0.185 |
| `FD_CheeseWedge_01` | a yellow wedge full of holes with an orange rind on the round end. | 332 | 0.095 x 0.052 x 0.09 |
| `FD_Butter_01` | a yellow block with two pats cut off it, on its opened paper. | 100 | 0.1 x 0.058 x 0.05 |
| `FD_JuiceBox_01` | a small carton with a bent straw and an orange slice. | 146 | 0.06 x 0.13 x 0.042 |

## Drinks

| Model | Reads at 256 px by | Triangles | Size (m, w x h x d) |
|---|---|---|---|
| `FD_SodaCan_Red_01` | a necked can with a silver top, pull tab and a swoosh on the label | 280 | 0.068 x 0.124 x 0.068 |
| `FD_BeerCan_01` | a tall can with a yellow label, a white medallion and an ear of barley. | 436 | 0.068 x 0.154 x 0.068 |
| `FD_BeerBottle_01` | a brown long-necked bottle with a crimped cap and a white label. | 462 | 0.067 x 0.257 x 0.067 |
| `FD_WaterBottle_01` | a ribbed clear bottle of water with a blue label and cap. | 474 | 0.071 x 0.232 x 0.071 |
| `FD_WineBottle_01` | a tall dark bottle with sloped shoulders, a red capsule and a cream label. | 472 | 0.083 x 0.347 x 0.083 |
| `FD_WhiskeyBottle_01` | a square-shouldered flask of amber with a black stopper and a big label. | 260 | 0.093 x 0.27 x 0.093 |
| `FD_CoffeeCan_01` | a fat red tin with a black plastic lid and a steaming cup on the label. | 344 | 0.153 x 0.211 x 0.146 |

## Canned

| Model | Reads at 256 px by | Triangles | Size (m, w x h x d) |
|---|---|---|---|
| `FD_Can_Soup_01` | a squat can with a two-colour label and a gold seal. | 372 | 0.082 x 0.104 x 0.082 |
| `FD_Can_Beans_01` | a can with a pile of beans pictured on the label. | 498 | 0.082 x 0.114 x 0.082 |
| `FD_Jar_Pickles_01` | green bumpy pickles standing in a glass jar under a metal lid. | 532 | 0.102 x 0.191 x 0.097 |
| `FD_Jar_Jam_01` | a jar of dark jam with a gingham cloth over the lid, tied with string. | 430 | 0.084 x 0.125 x 0.084 |
| `FD_Ketchup_01` | a waisted red squeeze bottle with a white cap and a tomato on the label. | 279 | 0.07 x 0.205 x 0.07 |
| `FD_Mustard_01` | a yellow squeeze bottle with a pointed red nozzle. | 248 | 0.06 x 0.175 x 0.06 |
| `FD_PeanutButter_01` | a wide jar of tan spread with a red screw lid and a peanut on the label. | 408 | 0.094 x 0.155 x 0.094 |

## Boxed

| Model | Reads at 256 px by | Triangles | Size (m, w x h x d) |
|---|---|---|---|
| `FD_CerealBox_01` | a tall box with a title band and a heaped bowl of rings on the front. | 640 | 0.2 x 0.3 x 0.075 |
| `FD_PastaBox_01` | a slim blue box with a window full of yellow sticks. | 132 | 0.1 x 0.24 x 0.044 |
| `FD_CrackerBox_01` | a red box with two square crackers pricked with holes. | 348 | 0.16 x 0.2 x 0.053 |
| `FD_FlourSack_01` | a fat white paper sack sagging at the foot, its top folded over, with a wheat ear label. | 272 | 0.24 x 0.324 x 0.121 |
| `FD_SugarBag_01` | a tall square white bag, folded and sealed at the top, with sugar cubes on a blue label. | 148 | 0.12 x 0.264 x 0.061 |
| `FD_ChipsBag_01` | a puffed pillow bag with crimped ends and a big chip on a red label. | 372 | 0.2 x 0.267 x 0.072 |
| `FD_CandyBar_01` | a chocolate bar in squares, half out of a red wrapper with torn foil. | 116 | 0.14 x 0.024 x 0.04 |
| `FD_CerealBowl_01` | a bowl of milk full of little rings, a spoon standing in it. | 820 | 0.205 x 0.097 x 0.167 |
| `FD_CerealPieces_01` | a scatter of little golden rings, some stacked. | 360 | 0.112 x 0.02 x 0.115 |
| `FD_CerealBag_01` | an open liner bag standing with rings heaped at the mouth and spilled beside it. | 614 | 0.167 x 0.175 x 0.11 |

## Prepared

| Model | Reads at 256 px by | Triangles | Size (m, w x h x d) |
|---|---|---|---|
| `FD_Steak_01` | a thick red-brown cut with a rim of fat and black grill stripes, butter melting on top, on a white plate. | 364 | 0.18 x 0.055 x 0.12 |
| `FD_Sausages_01` | three curved browned links with sear marks side by side on a plate. | 590 | 0.2 x 0.035 x 0.1 |
| `FD_Drumstick_01` | a fat golden club of meat with a knuckled bone handle. | 186 | 0.196 x 0.072 x 0.072 |
| `FD_TurkeyRoast_01` | a golden domed breast and two drumsticks in the air with paper frills, on an oval platter. | 792 | 0.44 x 0.198 x 0.418 |
| `FD_Fish_01` | a silver-grey body lying flat, a forked tail and a round eye. | 156 | 0.36 x 0.056 x 0.096 |
| `FD_Hamburger_01` | a seeded dome over a ragged stack of green, yellow, red and brown. | 656 | 0.108 x 0.08 x 0.108 |
| `FD_HotDog_01` | a sausage longer than the V-split bun it sits down in, with a topping along the top. | 472 | 0.17 x 0.048 x 0.04 |
| `FD_PizzaBox_01` | a flat square box with a pizza printed on the lid, or the lid up and the pizza showing. | 356 | 0.36 x 0.04 x 0.363 |
| `FD_Sandwich_01` | two triangles side by side, their stripy overfilled cut sides to the front. | 340 | 0.12 x 0.063 x 0.1 |
| `FD_TVDinner_01` | a tray split into compartments of meat, orange cubes and peas, with a foil rim. | 446 | 0.2 x 0.037 x 0.16 |
| `FD_Fries_01` | yellow sticks fanning out of a scooped red carton. | 326 | 0.088 x 0.132 x 0.053 |

## Pet

| Model | Reads at 256 px by | Triangles | Size (m, w x h x d) |
|---|---|---|---|
| `FD_DogBone_01` | the classic two-knuckled bone. | 140 | 0.173 x 0.032 x 0.062 |
| `FD_CatFoodTin_01` | a low wide tin with a pink label showing a fish, and a ring pull. | 361 | 0.082 x 0.039 x 0.082 |
| `FD_HayFlake_01` | a square slab pulled off a bale, with loose stalks and two bands of twine. | 348 | 0.4 x 0.124 x 0.21 |
| `FD_SeedBag_01` | a brown paper feed bag with a sunflower on a green label and seed at its foot. | 138 | 0.16 x 0.2 x 0.073 |
