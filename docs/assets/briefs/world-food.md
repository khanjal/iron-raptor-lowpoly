# Lunches and sweets from around the world

What people eat at a desk: a lunch they know from home, or something they would like to try. First use: an office game, seen from half a metre to five metres.

Already in the library and not repeated: the hamburger, fries, hot dog, pizza box, sandwich, TV dinner, bento box and noodle bowl, the donuts, cakes, croissants, cupcakes and pie, and the coffees, milkshake, bubble tea and coconut drink (`FD_`).

## Limits

As in `future-things.md`: at most 1,600 triangles, origin on the floor under the middle, the eater at -Y, palette materials only, no brands and no writing. Everything lies on something (`tests/test_food_glb.py`). Sizes are estimates by eye from common dishes. Dishes are named as they are called where they come from, and laid out the way they are served there; no flags, no people.

## Parts, and what each is fixed to

| Model | Size, w x d x h in mm | Recognized by | Parts |
|---|---|---|---|
| `FD_Sushi_01` | 250 x 169 x 44 | four nigiri behind four rolls | board on two feet; rice blocks under salmon, tuna, egg with a seaweed strip, prawn; rolls with rice and a core painted in their tops; ginger, wasabi, soy dish, chopsticks on the table |
| `FD_Tacos_01` | 227 x 128 x 62 | three folded tortillas in a rack | rack with four walls; each tortilla with beef, red salsa, diced onion and cilantro up to its edge; two lime wedges |
| `FD_DumplingSteamer_01` | 247 x 184 x 52 | pleated dumplings in a bamboo ring | ring with two bands, leaf, seven dumplings; dish of sauce |
| `FD_Thali_01` | 300 x 300 x 36 | small bowls along the rim of a steel tray | tray, four bowls (curry, lentils, yogurt, spinach), rice, folded flatbread with browned spots, lime |
| `FD_Mezze_01` | 290 x 287 x 37 | a swirl of hummus with oil in it | plate, hummus, five falafel, four triangles of bread, cucumber, tomatoes, olives |
| `FD_Paella_01` | 373 x 295 x 43 | a wide flat pan with two handles | pan, handles, rice, five prawns, five mussels in their shells, peas, peppers, three lemon wedges |
| `FD_Injera_01` | 330 x 330 x 49 | stews in heaps on a large flat bread | woven tray with a pattern in its rim, bread with holes, six stews, an egg, two rolls of bread |
| `FD_Bibimbap_01` | 214 x 177 x 69 | vegetables in sectors round a fried egg | stone bowl, rice, six fillings, egg with sesame and red chili paste; spoon on the table |
| `FD_Onigiri_01` | 248 x 104 x 58 | rice triangles with a dark strip | long plate, three rice balls, seaweed, a plum, three slices of pickle |
| `FD_Samosas_01` | 220 x 217 x 54 | pointed pastries with three corners | plate, paper, three samosas, bowl of green chutney |
| `FD_Pretzel_01` | 243 x 175 x 29 | the twist, fat behind and thin in front, both ends pressed onto the loop | napkin with stripes in its surface, pretzel, salt, dish of mustard |
| `FD_JollofRice_01` | 282 x 256 x 43 | orange-red rice with fried plantain | plate, rice with peas and peppers, five slices of plantain, drumstick, fork |
| `FD_Salad_01` | 231 x 203 x 81 | a wooden bowl of leaves | bowl, leaves, four tomatoes, cucumber, radish, two halves of egg, fork |
| `FD_CheeseBoard_01` | 300 x 190 x 57 | a yellow wedge and a round white cheese | board, wedge with holes in its front, round cheese with a piece cut out, six crackers, grapes, two halves of fig, knife |
| `FD_Pancakes_01` | 236 x 210 x 74 | syrup running down a stack | plate, five pancakes, syrup, butter, six berries, fork |
| `FD_Macarons_01` | 200 x 60 x 46 | a row of round shells with cream between | box, paper, seven macarons |
| `FD_Baklava_01` | 220 x 217 x 53 | layered diamonds with green nuts | plate, seven pieces in five layers, nuts |
| `FD_Sundae_01` | 122 x 90 x 159 | scoops in a glass on a foot | glass, four scoops, sauce, cherry, wafer, spoon |
| `FD_Matcha_01` | 199 x 135 x 93 | bright green tea and a bamboo whisk | bowl, tea, whisk standing on its handle, tines up, sweet on a small plate |
| `FD_IceCreamCone_01` | 66 x 66 x 193 | a waffle cone | cone with crossing ribs, two scoops with a skirt, sprinkles |
| `FD_MateGourd_01` | 86 x 84 x 172 | a gourd with a metal straw | ring, gourd with a band, steel rim, leaves, straw |
| `FD_HotCocoa_01` | 117 x 83 x 121 | marshmallows in a wide mug | mug with a snowflake in its surface, cocoa, five marshmallows, striped candy stick |
| `FD_Burrito_01` | 58 x 58 x 115 | a wrap standing in torn foil | foil, wrap with browned spots, filling |

To carry: the cone, the mate, the cocoa and the burrito are held round their middle (`CARRIED` in `tools/catalog_things.py`).
