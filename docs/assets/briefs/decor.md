# Decor

Every decor model was redrawn from scratch. The aim for each is that it reads on a 256 px thumbnail: a clear silhouette, deliberate bevelled planes, a few strong colour blocks from `common.PALETTE`, and soft things that look soft.

## Rules
- Ids, real sizes, origin (wall pieces at the mount centre, everything else on the floor), facing (-Y), markers (`emitters.py`) and main colours are kept.
- Flames and lamp light are warm (`glow_amber`, `food_orange`), never cyan.
- Glass with something behind it is see-through (`clear_*`): the vase, the lantern chimney, the jukebox front. Screens, mirrors and glass over a picture stay solid. One outward face per pane.
- Paper and wall pieces have thickness; printing is large shapes, each a single face at least 0.6 mm in front of what it covers.
- Four open: the first aid kit and suitcase doors, the lunchbox lid and the two picnic basket flaps. Each is hollow with an `Inside` slot and turns on a hinge line with knuckles on it (`art/scripts/decor_hinge.py`).

## Code
Shared shapes and colour names are in `art/scripts/decor_shapes.py`; the builders in `decor_lamps.py`, `decor_electronics.py`, `decor_wall.py`, `decor_things.py`, `decor_clutter.py`, with a few in `household.py`, `office.py` and `home_styles.py` (themed entries).

## Models
Sizes are width x height x depth in centimetres, from `site/manifest.json`; the parts column is what each is built from.

| id | size (cm) | parts, and what makes it recognisable | built in |
|---|---|---|---|
| GD_Backpack_01 | 30 x 42.1 x 23.6 | rounded pack, front pocket with zip, top flap with buckle, carry loop, two straps | `decor_clutter.py` |
| GD_BootsPair_01 | 31.6 x 29.6 x 26.3 | hollow lace-up boots: one upper from toe to heel on a sole, padded cuff, tan lining; one boot turned | `decor_clutter.py` |
| GD_Broom_01 | 31 x 135.9 x 8 | long handle, collar, flared straw head with red bindings and straw ends | `decor_clutter.py` |
| GD_CoatHooks_01 | 109.1 x 100.6 x 13.5 | Against a wall (at y = 0.015), origin at the centre of the rail: two coats hung by their loops, a scarf over one hook and a hat on the last. | `decor_clutter.py` |
| GD_Doormat_01 | 70 x 2 x 45 | bordered coir mat with a zigzag | `decor_clutter.py` |
| GD_FireExtinguisher_01 | 21.4 x 48.9 x 14.5 | domed red bottle, valve, lever, gauge, hose and nozzle, label | `decor_clutter.py` |
| GD_FirstAidKit_01 | 26.8 x 20.8 x 9.7 | white case whose door with a raised red cross opens on a hinge, handle and two catches | `decor_hinge.py` |
| GD_Flashlight_01 | 7 x 7 x 24.8 | Lying on the floor, the lens towards the front. | `decor_clutter.py` |
| GD_HandLetteredSign_01 | 59.9 x 30.5 x 4.3 | Three rough planks on two battens, KEEP painted in black over OUT in red. | `decor_wall.py` |
| GD_IroningBoard_01 | 120.5 x 86.7 x 33 | pointed top with cover stripes, crossed legs with feet and a pivot bar | `decor_clutter.py` |
| GD_LaundryBasket_01 | 54.2 x 54.9 x 44 | A slatted hamper, hollow, with the washing piled inside and one jeans leg hanging over the rim. | `decor_clutter.py` |
| GD_Lunchbox_01 | 25 x 24.4 x 11.8 | tin with a domed red lid hinged at the back, handle, catches, label | `decor_hinge.py` |
| GD_MopBucket_01 | 41.6 x 134.2 x 41.6 | hollow bucket with water, the bail let down on one side, mop handle and string head | `decor_clutter.py` |
| GD_PicnicBasket_01 | 48.4 x 37.7 x 38.6 | hollow banded wicker, two flaps hinged on a middle bar, arched handle, checked cloth | `decor_hinge.py` |
| GD_Suitcase_01 | 60.4 x 56.6 x 23.7 | strapped case whose front half opens on a side hinge, label, handle | `decor_hinge.py` |
| GD_Thermos_01 | 13.1 x 30.8 x 9.5 | banded bottle, cup cap, side handle | `decor_clutter.py` |
| GD_TinfoilPane_01 | 90 x 110 x 1.5 | A window papered over with crumpled foil, held by strips of grey tape. | `decor_wall.py` |
| GD_TrashCan_01 | 40.4 x 42 x 40.4 | ribbed tapered can, two bands, domed lid and knob | `decor_clutter.py` |
| GD_UmbrellaStand_01 | 30.6 x 91.5 x 24 | hollow tube with copper bands, two furled umbrellas with hooked handles | `decor_clutter.py` |
| GO_Workstation_01 | 62.7 x 51 x 45.5 | A flat monitor showing a window with a title bar, a keyboard with rows of keys and a mouse. | `office.py` |
| GD_ComputerTower_01 | 20 x 44 x 46.7 | A beige-grey tower case: a front bezel with a disc drive, slots, a round power button with a green light, vents on the side. | `decor_electronics.py` |
| GD_Intercom_01 | 12 x 20 x 4.3 | A wall intercom: a dark backing plate, a grey speaker face with slats and a big red call button. | `decor_electronics.py` |
| GD_Keyboard_01 | 44 x 2.9 x 16.2 | A desktop keyboard: a sloped grey base with rows of dark keys, a long space bar and a number block. | `decor_electronics.py` |
| GE_LandlinePhone_01 | 26.1 x 13.4 x 23.6 | A push-button desk telephone: a black wedge with a keypad of metal keys and the handset lying along its left side. | `decor_electronics.py` |
| GD_Laptop_01 | 34 x 24.4 x 27.1 | open clamshell, rows of keys, trackpad, tilted screen | `decor_electronics.py` |
| GD_LightSwitch_01 | 8 x 12 x 3 | A wall light switch: a bevelled white plate, two screws and a rocker lever thrown up. | `decor_electronics.py` |
| GD_MobilePhone_01 | 7.2 x 1 x 14 | A smartphone lying face up: rounded corners, a dark screen with three lit app rows, a camera dot. | `decor_electronics.py` |
| GD_Monitor_01 | 46 x 45.5 x 20 | thin screen on a stem and foot | `decor_electronics.py` |
| GO_Phone_01 | 25.3 x 14.8 x 22 | An office telephone: handset down the left, a tilted screen, a keypad and a column of lit line keys. | `office.py` |
| GD_Radio_CB_01 | 20 x 7.1 x 14.7 | A vehicle CB set: a squat black box with a channel window and knobs, and a hand microphone on a coiled lead. | `decor_electronics.py` |
| GD_Radio_Handheld_01 | 6.4 x 34 x 4 | A walkie-talkie: a tall black body, a long rubber aerial, a knob on top, a small screen, speaker slats and a side key. | `decor_electronics.py` |
| GD_Radio_Retro_01 | 40 x 51.9 x 18.3 | wooden set with a speaker grille, tuning dial and knobs | `decor_electronics.py` |
| GD_RotaryPhone_01 | 26.4 x 20.6 x 21.8 | A black rotary telephone: sloped body, a white dial with finger holes, the handset across two cradle horns, a coiled cord. | `decor_electronics.py` |
| GD_SecurityCamera_01 | 8 x 10.5 x 27.1 | A wall-mounted bullet camera: a plate and arm, a white-grey body with a sun hood, a glass lens and a red light. | `decor_electronics.py` |
| GD_TV_Flat_Modern_01 | 160 x 99.5 x 41.2 | A wide thin screen on a splayed foot over a long low unit: two doors, an open shelf with a console. | `home_styles.py` |
| GD_TV_CRT_01 | 60 x 84 x 63.3 | grey set on a low wooden cabinet; stepped tube housing with vents behind | `decor_electronics.py` |
| GH_Kettle_01 | 26.5 x 23.3 x 20 | A whistling stovetop kettle: a squat steel dome, a curved spout with a whistle, an arched black handle. | `household.py` |
| GH_Mug_01 | 11 x 10 x 8 | A red mug of coffee with a round handle and a cream band. | `household.py` |
| GH_Plates_01 | 22.2 x 8.9 x 21.6 | A stack of five plates, each with its own foot, flared well and blue-lined rim. | `household.py` |
| GH_Pot_01 | 33.5 x 21.1 x 24.4 | A saucepan with a lid and a long black handle. | `household.py` |
| GD_Candle_01 | 10.3 x 22 x 8.2 | wax candle with drips, wick and warm flame in a holder | `decor_lamps.py` |
| GD_CeilingShade_01 | 40 x 59 x 39 | A pendant: a ceiling rose, a flex, a wide domed shade open underneath with the bulb showing. | `decor_lamps.py` |
| GD_Chandelier_01 | 63.4 x 60 x 54.9 | thick chain, hub and curved arms with candle bulbs | `decor_lamps.py` |
| GD_DeskLamp_01 | 18 x 40.4 x 31.5 | A jointed desk lamp: round foot, two thin arms with round joints, a yellow cone head looking down. | `decor_lamps.py` |
| GD_FloorLamp_01 | 44.2 x 174 x 43.1 | A standard lamp: a domed foot, a slim pole with brass collars, a hollow drum shade on three spokes. | `decor_lamps.py` |
| GD_Fluorescent_01 | 125 x 9.2 x 14.2 | A ceiling strip light: a long metal tray with end caps and two white tubes under it. | `decor_lamps.py` |
| GD_KeroseneLamp_01 | 11.9 x 32.1 x 10.8 | A hurricane-style oil lamp: copper font, a flame inside a clear glass chimney, a wire bail over the top. | `decor_lamps.py` |
| GD_TableLamp_Retro_01 | 34 x 45 x 34 | turned base and a flared shade | `home_styles.py` |
| GD_NeonSign_01 | 100 x 35 x 5.8 | An OPEN sign: red neon letters on a black board inside a cyan neon border and a red frame. | `decor_lamps.py` |
| GD_BookStack_01 | 27.2 x 14.2 x 21.3 | A stack of four books of different sizes and colours, set down askew, pages showing. | `decor_wall.py` |
| GD_MailPile_01 | 29.5 x 1.8 x 19.7 | A fan of post: a manila envelope under two white letters, with flaps, addresses and red stamps. | `decor_wall.py` |
| GD_Newspaper_01 | 39.4 x 2 x 29.4 | A folded newspaper: thick folded sheets, a heavy masthead, one big headline photo and two columns. | `decor_wall.py` |
| GD_OpenBook_01 | 42 x 2.5 x 28 | A book lying open: a red cover, two thick curved pages, a picture and a few bold lines of text, a ribbon. | `decor_wall.py` |
| GD_Cactus_01 | 21.7 x 44.1 x 16.4 | ribbed saguaro, two upturned arms, pink flower, rimmed pot | `decor_clutter.py` |
| GD_HangingPlant_01 | 33.9 x 85.7 x 33.6 | hook, three cords, pot, leaves and trailing vines | `decor_clutter.py` |
| GD_PottedPlant_01 | 35.2 x 65.2 x 33.5 | A snake plant: stiff upright blades of different heights, yellow at the edges, in a terracotta pot. | `decor_clutter.py` |
| GD_VaseFlowers_01 | 13.8 x 46 x 15.9 | see-through glass vase, stems, daisies and tulips | `decor_things.py` |
| GD_FishBowl_01 | 26 x 20.2 x 25.3 | A round goldfish bowl: a wide belly, a narrow open neck with a rolled lip, teal gravel, stones, a water plant and the water line; the middle is left free for `GN_Goldfish_01` at 0.62 of its size. A 7 to 8 litre bowl, the common 10 inch size. | `decor_things.py` |
| GH_Blanket_01 | 70 x 9 x 50 | A blanket folded in three, the round folds at the front, two red stripes over the top. | `household.py` |
| GH_Curtains_Closed_01 | 169.7 x 202 x 9.7 | Two curtains drawn shut in deep even pleats. | `household.py` |
| GH_Curtains_Open_01 | 169.7 x 202 x 9.3 | Two curtains drawn back to the sides, each gathered by a mustard tie. | `household.py` |
| GH_Cushion_01 | 39.6 x 13.7 x 39.6 | A scatter cushion: pinched corners, pulled-in sides, a puffed buttoned middle, cream piping. | `household.py` |
| GH_Pillow_01 | 49.9 x 13.2 x 30.2 | A plump bed pillow with a dent where a head lay and a flat hem all round. | `household.py` |
| GH_Rug_01 | 200.2 x 2.2 x 140 | A red patterned rug: a cream border line, a diamond medallion, corner pieces and a fringe. | `household.py` |
| GH_Rug_04 | 280 x 2.4 x 190 | A big oval braided carpet in brown and mustard rings. | `household.py` |
| GH_Rug_03 | 160 x 2.2 x 157.6 | A round braided rug: rings of green, cream and terracotta. | `household.py` |
| GH_Rug_02 | 80 x 2.5 x 240 | A long blue hall runner: a cream border, three diamonds, fringed ends. | `household.py` |
| GD_Doll_01 | 19.4 x 32.8 x 14.1 | big head, yellow plaits with ribbons, flared dress, shoes | `decor_clutter.py` |
| GD_TeddyBear_01 | 24.7 x 37 x 14.1 | sitting bear with cream belly and muzzle | `decor_things.py` |
| GD_ToyBlocks_01 | 19.2 x 12 x 7.8 | four cubes with a shape on each, one set askew on top | `decor_clutter.py` |
| GD_ToyTruck_01 | 13.6 x 14.5 x 24.1 | cab with windows and grille, load bed, four wheels | `decor_things.py` |
| GD_BulletinBoard_01 | 90 x 60 x 3.6 | A cork board in a wooden frame, crowded with pinned notes, a photo and a red string. | `decor_wall.py` |
| GD_Calendar_01 | 30 x 42.1 x 1.8 | A wall calendar: a picture leaf above, a red month bar, big day squares with one ringed, hung by two loops. | `decor_wall.py` |
| GD_Clock_Wall_Retro_01 | 56 x 56 x 4.9 | rim, white face with twelve rays, hands | `home_styles.py` |
| GD_DeerTrophy_01 | 38 x 49.4 x 21.6 | A stag's head on a shield-shaped plaque: a long muzzle, wide ears and branching antlers. | `decor_wall.py` |
| GD_Frame_Landscape_01 | 60 x 45 x 3.6 | A framed view of green hills, dark pines and a yellow sun. | `decor_wall.py` |
| GD_Frame_Landscape_02 | 60 x 45 x 3.6 | moulded frame, snow peaks behind pines | `decor_wall.py` |
| GD_Frame_Landscape_03 | 50 x 40 x 3.6 | moulded frame, a sail at sunset | `decor_wall.py` |
| GD_Frame_Portrait_01 | 36 x 50 x 3.6 | moulded frame, a bust with hair, face and coat | `decor_wall.py` |
| GD_Frame_Portrait_02 | 36 x 50 x 3.6 | moulded frame, a bust with black hair, red dress and pearls | `decor_wall.py` |
| GD_KidDrawing_01 | 32 x 40.8 x 0.4 | A child's crayon drawing of a saucer and its big-eyed pilot, taped up at two corners. | `decor_wall.py` |
| GD_KidDrawing_02 | 32 x 40.8 x 0.4 | A child's drawing of the farm: a red house, a tree, a stick person on green grass. | `decor_wall.py` |
| GD_Mirror_Wall_01 | 60 x 90 x 3.6 | A tall wall mirror in a broad light-wood frame, two bright glints across the glass. | `decor_wall.py` |
| GD_NewspaperClippings_01 | 75.3 x 57.1 x 1.4 | A cluster of cuttings pinned up crooked, headlines and photos, joined by red string. | `decor_wall.py` |
| GD_PhotoFrame_01 | 20 x 17.5 x 11.1 | A standing photo frame with a snapshot of two people, propped on a back strut. | `decor_wall.py` |
| GD_Poster_01 | 50 x 70 x 1.3 | A flying-saucer poster: a blue night sky, the saucer and its beam, stars and a heavy headline. | `decor_wall.py` |
