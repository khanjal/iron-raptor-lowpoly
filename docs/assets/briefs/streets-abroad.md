# Streets and towers of Paris, London and Tokyo

What tells these three cities apart in the view out of a high window: twelve things on the street and one tower each for the skyline, and nine more things that stand on a pavement there or in an American city. Scripts: `art/scripts/streets_abroad.py`, `art/scripts/street_corners.py` (the nine), `art/scripts/landmark_towers.py`. Catalog: `tools/catalog_abroad.py`. Checks: `tests/test_streets_abroad.py`. The buildings of the three cities are in `city-buildings.md`, the other far traffic in `city-view.md`.

## What the real ones are like

Read in words only; no picture, plan or model was saved or traced.

- **London bus** (en.wikipedia.org, New Routemaster): 11.23 m long, 2.52 m wide, 4.39 m high, three doors, two staircases.
- **London cab** (vehiclesizes.com, LEVC TX): 4.855 m long, 1.945 m wide (2.036 m over the mirrors), 1.88 m high.
- **Phone box** (Science Museum Group, kiosk K6): 2.54 m high, 0.91 m square, cast iron. britishtelephones.com: a dome, a lit sign over the glass, wider panes than the older kiosk, post office red.
- **Pillar box**: a red cylinder on a black foot, about 1.6 m high; general knowledge.
- **Poster column** (frenchmoments.eu): about 6.25 m high, dark green, a pointed dome on a wide eave; 451 were put up in Paris from 1868 to 1870.
- **Paris bus, kiosk and lamp**: a 12 m low-floor bus with doors on the right; a long domed kiosk with an open counter; a cast-iron lamp of about 5 m with a four-sided lantern. General knowledge.
- **Tokyo taxi** (en.wikipedia.org, JPN Taxi): 4.40 m long, 1.695 m wide, 1.75 m high, wheelbase 2.75 m; black, white or a deep indigo.
- **Kei van**: the legal limit is 3.40 m long, 1.48 m wide and 2.0 m high; general knowledge.
- **Drink machine, utility pole**: about 1.0 x 1.83 m; a concrete pole of about 12 m with transformer, arms, bolts to climb by and a striped guard. General knowledge.
- **Station stairs, café terrace, food cart, newspaper boxes, market stall, crossing beacon, shop flags, stone lantern**: general knowledge. The metro stairs have the kerb, railing, two stems and sign of the old Paris ones, in plain shapes of our own; the subway's green globes mean an entrance that is open at all hours. British rules make the beacon a black and white pole with a yellow globe.
- **Iron tower** (en.wikipedia.org, Eiffel Tower): 125 m square at the base, 330 m high with the antenna, top floor at 276 m, arches that carry nothing, painted brown. The lower floors at 57 and 115 m are general knowledge.
- **Gothic clock tower** (parliament.uk): 96 m high, dials of 7 m, minute hands of 4.2 m and hour hands of 2.7 m, stone outside. 12 m square is general knowledge.
- **Red lattice tower** (en.wikipedia.org, Tokyo Tower): 333 m high, a two-storey deck at 150 m, a small one at 250 m, white and international orange, a five-storey building between its feet. The spread of its feet, about 88 m, and the seven even bands are general knowledge.

## Ours

Front +Z (glTF), origin on the ground in the middle, one mesh, nothing moves. The street pieces are for 30 m and more, the towers for 300 m and more.

| Id | Width x height x length (m) | Triangles | Parts |
|---|---|---|---|
| GV_ParisBusFar_01 | 2.61 x 3.18 x 12.09 | 428 | white over pale green; two double doors, seven windows on the other side, lit board, roof unit, mirrors |
| GV_DoubleDeckerFar_01 | 2.58 x 4.39 x 11.29 | 496 | red, cream line between the decks; two double doors, blank panel at the stairs, lit board, mirrors |
| GV_BlackCabFar_01 | 2.20 x 1.98 x 4.90 | 476 | body, tall cabin, bright grille, round lamps, lit roof sign, mirrors, bumpers |
| GV_TaxiTokyoFar_01 | 1.72 x 1.82 x 4.37 | 436 | deep blue; tall cabin, mirrors on the front wings, lit roof sign |
| GV_KeiVanFar_01 | 1.71 x 1.89 x 3.40 | 428 | white; cab over the front wheels, one long box |
| GR_NewsKioskFar_01 | 3.90 x 4.07 x 2.60 | 384 | eight-sided body, open counter with magazines, lit poster on each end, eave, long dome, finial |
| GR_PosterColumnFar_01 | 1.90 x 6.20 x 1.90 | 442 | foot, drum with two rows of six posters, strips between them, eave, dome, spike |
| GR_StreetLamp_ParisFar_01 | 0.72 x 5.00 x 0.57 | 310 | stepped foot, post with collars, ladder bar, four-sided lantern, crown |
| GR_PillarBoxFar_01 | 0.54 x 1.60 x 0.54 | 286 | foot, drum, mouth under a hood, plate with times, door lines, cap |
| RS_PhoneBoxRedFar_01 | 0.93 x 2.50 x 0.93 | 484 | plinth, three glazed sides of eight rows, plain back, lit sign on each side, dome |
| GR_VendingMachinesFar_01 | 2.04 x 1.83 x 0.73 | 240 | a red and a white machine; three rows of five bottles, button strip, slot |
| GR_UtilityPoleFar_01 | 1.90 x 12.00 x 1.70 | 472 | tapering pole, striped guard, bolts, lamp on an arm, box, transformer on brackets, two arms with insulators |
| GR_MetroStairsFar_01 | 3.20 x 3.82 x 6.43 | 476 | stone kerb on three sides, flat treads that darken, green railing with plates, two curved stems with amber lamps, blank yellow sign |
| GR_SubwayStairsFar_01 | 2.76 x 2.60 x 5.65 | 468 | concrete kerb, flat treads that darken, green railing, two posts with lit green globes, blank black board at the back |
| GR_CafeTerraceFar_01 | 6.60 x 2.50 x 1.73 | 468 | three tables, six chairs, two parasols through the outer tables, two boxes of plants |
| GR_FoodCartFar_01 | 2.63 x 2.60 x 2.14 | 452 | steel cart on two wheels and two legs, blue panel on each side, three pans, four bottles on a shelf, push bar, green and white umbrella of eight parts |
| GR_NewsBoxesFar_01 | 2.16 x 1.27 x 0.42 | 336 | four boxes on posts: blue, red, yellow, green; window with a paper, coin slot |
| GR_MarketStallFar_01 | 3.10 x 2.47 x 2.23 | 424 | four poles, table with a cloth all round, eight boxes of fruit, canvas in eight strips with a hanging edge |
| GR_CrossingBeaconFar_01 | 0.36 x 2.97 x 0.34 | 330 | foot, pole in seven rings, collar, lit globe |
| GR_ShopFlagsFar_01 | 2.82 x 2.52 x 0.40 | 396 | three blank flags: red, white, blue; foot, pole, arm, three loops each |
| GR_StoneLanternFar_01 | 1.00 x 2.52 x 1.16 | 290 | foot, post, fire box with six lit openings, roof, bud |
| GB_IronTower_01 | 126.00 x 330.00 x 126.00 | 2,206 | four stone feet, curved legs, arches, three floors, upper shaft, top cabin, antenna |
| GB_GothicClockTower_01 | 14.70 x 96.00 x 14.70 | 2,060 | door, panelled shaft with slit windows, corner piers, four dials, belfry, pinnacles, roof with dormers, lantern, spire |
| GB_RedLatticeTower_01 | 98.00 x 332.00 x 98.00 | 2,494 | four feet, legs, girders, upper shaft, two decks, mast with a lamp, building between the feet |

- **Doors**: on the Paris bus on its right (-X in glTF), front and middle; on the London bus on its left (+X). The other side of each has none.
- **Windows** of the buses, decks, the building at the red tower's feet and the clock tower's shaft are flat rectangles in `curtain_dark`, as on the city's buildings, so an engine can light them. The cars and the phone box have `glass` and `screen`, which it leaves alone.
- **Lights**: head lamps, roof signs, the lantern, the kiosk's posters and the clock tower's top lantern are `glow_warm` or `glow_amber`; rear lamps and the mast's tip `glow_red`; the subway's globes `glow_green`; the dials, the phone box's sign, the drink machines' windows and the pole's lamp `glow_white`.
- **Flat walls**: a bus, a phone box or a machine is panelled in one plane, each color ending where the next begins, which costs 2 triangles a pane.
- **Stairs**: the two station stairs lie on the ground, because the pavement they stand on has no hole: their treads are flat plates that get darker to the back. They are for a view from above and from 30 m or more, not for walking down. Their open end is the front.
- **Lattice**: three-sided bars without ends, which are inside the bars they meet. On the two inner faces of each leg there is one slanting bar a storey in place of a cross.
- **Dropped**: the London bus's third door at the back, routes, number plates, names, crests and ciphers, brands on the bottles and posters, wires, the inside of everything, lifts and stairs of the towers, the hole in the middle of the iron tower's floors.

Low-poly references: none was looked at.

## Not done

Near versions with an inside; bicycles for hire, the stripes of a zebra crossing, road markings; a low-floor bus and crossing lights for Tokyo.
