# Desk plants, desk toys and keepsakes

Things people put on or beside their own desk: 12 plants (`art/scripts/office_plants.py`), 12 desk toys (`desk_toys.py`) and 6 keepsakes (`desk_finds.py`), with shared helpers in `desk_lib.py`. Type `decor/plants/…`, `decor/toys/…`, `decor/collectibles/…`, prefix `GD_`.

Already in the library and not repeated: a snake plant (`GD_PottedPlant_01`), cactus with arms, hanging plant, vase of flowers, rubber duck (`SP_Duck_01`), cradle of swinging balls (`SL_Pendulum_01`), globes, toy blocks and truck, trophies.

## Rules for the whole set

- A desk item is at most 0.35 wide, 0.3 deep and 0.5 tall and 1,000 triangles; a floor plant at most 0.8 x 0.8 x 1.6 and 1,500. Many stand in one room, so `tests/test_desk_decor.py` holds them to it.
- Origin in the middle of the foot, front -Y, nothing below the ground.
- Leaves are large, flat, folded shapes, each one a leaf you can count. Veins, stripes and tips are color in the surface.
- No maker's name, look or character: the robot, rocket, bobblehead and dinosaur are our own; the twist puzzle is two by two with a white body and its own colors; the lamp is called a wax motion lamp.
- Only the shop-window parts glow: the robot's eyes, the lamp's wax, the cabin's window.

## What the real ones measure

Read as text on the open web; no pictures or models were opened or saved, and low-poly packs could not be looked at, so the style follows `docs/assets/style-comparison.md` (section 8) and the library's own plants.

| Thing | Real size or build | Source |
|---|---|---|
| Echeveria | rosette 2 in to 1 ft across, blue-green with pink or red edges | NC State Extension |
| Moth orchid | 1.5-2 ft tall, 3-6 leaves of 3-10 in; flower of 2 petals, 3 sepals and a lip, smaller on dwarfs | NC State Extension |
| Bonsai | tray about two thirds of the tree's height long, as deep as the trunk is thick | Bonsai Direct |
| Monstera, fiddle-leaf fig | 24 in tall in a 9.25 in pot; 3-4 ft in a 10 in planter | retail listings |
| Drinking bird | 7.25 in tall; two bulbs, tube, pivot, felt head and beak, hat, tail feather | retail listing, Wikipedia |
| Ship's hourglass, 30 minutes | 156 x 87 mm, round plates, four turned posts | Royal Museums Greenwich |
| Six-piece burr | square sticks at least three times as long as wide, in three crossing pairs | Wikipedia |
| Desk sand garden | tray 12.5 x 7.75 x 1.75 in, rake, sand, stones | retail listing |
| Nesting dolls | the largest of a set of five 4.5 in | retail listing |

The other sizes are estimates from common ones (no source looked up): snow globe, geode, model rocket, ship in a bottle, toy dinosaur, tin robot, bobblehead, spring, dice cup, pinwheel, crane, lamp, terrarium.

## Members

Sizes are width x depth x height in metres. "Moves" names the part, its kind and its limit.

| Id | What | Size | Parts and what they attach to | Moves |
|---|---|---|---|---|
| GD_Succulent_01 | echeveria | 0.125 x 0.128 x 0.122 | pot with a lip, soil, three rings of thick pointed leaves from one point, pink tips | |
| GD_SucculentTray_01 | planted trough | 0.30 x 0.09 x 0.106 | clay trough, gravel, a red and a pale rosette, a striped spiky one, a small cactus | |
| GD_BarrelCactus_01 | round cactus | 0.133 x 0.133 x 0.167 | pot, soil, ribbed ball with spines on the ribs, woolly crown | |
| GD_Aloe_01 | aloe | 0.26 x 0.225 x 0.355 | clay pot, soil, short stem, twelve thick swords with pale teeth on both edges | |
| GD_Bonsai_01 | juniper, informal upright | 0.246 x 0.13 x 0.262 | glazed tray, moss, S-shaped trunk, branches into four pads of needles, stone | |
| GD_LuckyBamboo_01 | five canes | 0.188 x 0.141 x 0.364 | glass, water, pebbles round the canes' feet, ringed canes, tufts near the tops | |
| GD_Orchid_01 | moth orchid | 0.272 x 0.219 x 0.46 | pot, bark, broad leaves, arching spike tied to a stake, three flowers on short stalks, two buds at the end | |
| GD_SpiderPlant_01 | spider plant | 0.332 x 0.293 x 0.189 | pot, soil, arching striped leaves, runners with young plants over the rim | |
| GD_Pothos_01 | trailing pothos | 0.237 x 0.204 x 0.249 | pot on a wooden stand with crossed rails, heart leaves on top, vines down the sides | |
| GD_Terrarium_01 | six-sided glass house | 0.152 x 0.175 x 0.247 | brass edges, panes, gravel, charcoal and soil in layers, moss, fern, rosette, stones | |
| GD_Monstera_01 | floor plant | 0.736 x 0.707 x 1.013 | planter, soil, nine stalks from one foot, each with a split leaf | |
| GD_FiddleLeafFig_01 | floor plant | 0.608 x 0.593 x 1.478 | planter in a wooden stand, soil, trunk, 21 leaves with a pale midrib | |
| GD_TinRobot_01 | wind-up robot | 0.15 x 0.101 x 0.193 | feet, legs, chest with a dial, arms with claws, neck, head, aerial, key in the back | |
| GD_PuzzleCube_01 | 2 x 2 x 2 twist puzzle, mid-turn | 0.074 x 0.074 x 0.057 | eight rounded pieces with four tiles of each of six colors in the surface, a few legal turns in, top layer part way | |
| GD_Bobblehead_01 | office worker | 0.076 x 0.074 x 0.153 | stand, shoes, trousers, shirt and tie, mug with a handle in the hand, spring, big head | Head, hinge 14° |
| GD_WaxLamp_01 | wax motion lamp | 0.116 x 0.116 x 0.374 | metal foot, tapered glass, glowing blobs in the liquid, metal cap | |
| GD_DrinkingBird_01 | drinking bird | 0.066 x 0.127 x 0.204 | stand, axle on the tube, two bulbs, head, beak, hat, feather; glass of water in reach | Bird, hinge 82° |
| GD_Hourglass_01 | hourglass | 0.09 x 0.09 x 0.16 | two plates on four turned posts, two bulbs, sand in both | |
| GD_SpringToy_01 | walking spring | 0.172 x 0.069 x 0.094 | one coil arching from foot to foot in six colors | |
| GD_ZenGarden_01 | sand garden | 0.29 x 0.197 x 0.048 | tray, raked sand with rings round two stone groups, rake on the rim | |
| GD_BurrPuzzle_01 | six-piece burr | 0.076 cube | three crossing pairs of sticks in three woods | |
| GD_Pinwheel_01 | pinwheel | 0.126 x 0.08 x 0.253 | foot, stick, pin, four curled sails | Wheel, spins |
| GD_PaperCrane_01 | folded crane | 0.166 x 0.157 x 0.078 | body, two wings, neck with a beak, tail, all one sheet | |
| GD_Dice_01 | cup and three dice (white, red, blue) | 0.129 x 0.1 x 0.09 | leather cup with a lining and a band; dice beside it, all six faces marked, opposite ones add up to seven | |
| GD_SnowGlobe_01 | snow globe | 0.09 x 0.09 x 0.113 | turned foot with a brass band, glass ball, snow mound, cabin and pines on it, flakes in the water | |
| GD_NestingDolls_01 | three dolls | 0.167 x 0.066 x 0.11 | each one turned body with the face, scarf and apron painted in | |
| GD_ModelRocket_01 | storybook rocket | 0.11 x 0.11 x 0.242 | stand, three fins on it, body, nose, porthole, nozzle | |
| GD_ShipInBottle_01 | ship in a bottle | 0.275 x 0.092 x 0.097 | wooden cradle, bottle with a cork, painted sea, hull, two masts with sails | |
| GD_Geode_01 | half an amethyst geode | 0.113 x 0.076 x 0.132 | rough rind, pale band, hollow lined with points | |
| GD_DinoFigure_01 | long-necked toy | 0.057 x 0.217 x 0.134 | body, four legs, neck, tail, head; belly and spots in the surface | |

Meant to hang free: the globe's flakes and the lamp's wax are in liquid, and the dice, the dolls and the bird's glass are separate things standing side by side.
