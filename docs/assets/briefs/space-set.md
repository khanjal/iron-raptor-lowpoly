# Space set: things that drift past the ship's windows

For a co-op alien game: seen from 15 to 40 m through a window, against black, so each is known by its outline first and its few colors second. Script: `art/scripts/space_set.py`. No logos, flags, lettering or agency names on any model (names in the catalog are fine). The origin is at the **center** (nothing stands on a floor), Blender +Z up, front -Y.

At most 1,200 triangles each (the station 3,000). Panels, dishes and lids are parts of their own. Lamps are nodes of their own named `Lamp_*`, to be listed under `surfaces` (the entry the ship interiors add; until that is merged here they are ordinary nodes).

## Real sizes and the size in the game

Models are built at real size (metres). The game multiplies by the factor: small things are enlarged so they are at least about 2 m (roughly 45 px at 40 m on a 1080p screen), the large craft are shrunk to fit a window.

| Id | Thing | Real size (source) | Factor | Shown |
|---|---|---|---|---|
| `SP_Telescope_Hubble_01` | Hubble | tube 13.2 m long, 4.2 m across; door about 3 m, opens 105 degrees; two panels about 7.6 x 2.45 m (NASA, ESA fact sheets); 20.7 m tip to tip | 0.8 | 11 m |
| `SP_Telescope_Webb_01` | James Webb | mirror 6.5 m of 18 hexagons 1.32 m across; second mirror 0.74 m; sunshield 21.2 x 14.2 m, five layers (NASA) | 0.6 | 13 m |
| `SP_Probe_Voyager_01` | Voyager | dish 3.66 m; magnetometer boom 13 m (NASA); record about 0.30 m (estimate); 18.2 m from boom tip to the far arm | 0.8 | 13 m |
| `SP_Satellite_Sputnik_01` | Sputnik | ball 0.58 m; four aerials, nearly 3 m (ESA); two shorter, about 2.4 m (estimate); 2.72 m over all as they lie | 2 | 6 m |
| `SP_Station_01` | station like the real one | 109 x 73 m; truss 94 m (NASA); eight array wings about 35 x 12 m, modules about 4.3 m across (estimates) | 0.2 | 22 m |
| `SP_Rover_01` | rover | 3.0 x 2.7 x 2.2 m, six wheels 0.525 m (NASA); the arm folds inside the 3 m | 1.2 | 3.6 m |
| `SP_Satellite_01` | plain satellite | bus 2 x 2 x 2.4 m, two panels 4.8 x 1.8 m, 14.1 m tip to tip (own design) | 0.8 | 10 m |
| `SP_Rock_01`, `_02`, `_03` | rocks | 1.75, 6.2 and 9.8 m (own) | 1 | as built |
| `SP_RockCluster_01` | small cluster | 6.6 m (own) | 1 | as built |
| `SP_Junk_Panel_01` | bent panel | 2.47 m folded, 1.2 m wide (own) | 1 | 2.4 m |
| `SP_Junk_Bolt_01` | bolt | 0.15 m (own) | 15 | 2.2 m |
| `SP_Junk_Tank_01` | tank | 1.96 m with valve and pipe, 0.9 m across (own) | 1.5 | 2.9 m |
| `SP_RocketStage_01` | spent upper stage | 12.7 m long, 3.05 m across (NASA/JPL, Centaur) | 0.8 | 10 m |
| `SP_Glove_01` | lost glove | 0.365 m (estimate) | 6 | 2.2 m |
| `SP_Astronaut_01` | waving astronaut | suit 1.9 m, 2.08 m to the raised hand (estimate) | 1.3 | 2.7 m |
| `SP_CarAstronaut_01` | astronaut in a red open sports car | car 4.12 x 2.07 m over the wheels (own design, no real make) | 1 | 4 m |
| `SP_CowBubble_01` | cow in a bubble | cow 2.5 m long (the library's cow), bubble light 3.24 m tall | 1 | 3.4 m |
| `SP_Comet_01` | comet | head 3 m, 19.1 m in all (own; a real nucleus is kilometres) | 1 | 20 m |
| `SP_Duck_01` | rubber duck | 0.112 m long (estimate) | 25 | 2.8 m |

## Parts

Each row: part (size, where), and what it sits on. **Bold** parts are nodes of their own.

| Model | Parts |
|---|---|
| Hubble | silver tube (4.2 m, front two thirds narrower 3.1 m) on the wider aft bay (4.2 m); **Door** (3.1 m disc, built open 105 degrees on the front rim; its travel shuts it); **Panel_L**, **Panel_R** (7.6 x 2.45 m, on arms at mid tube); **Dish_1**, **Dish_2** (1.3 m, on booms on short stubs; they fold forward along the tube) |
| Webb | **Sunshield** (five thin kite-shaped layers 21 x 14 m, pointed, the sides drawn in, 0.5 m of air apart, the top silver) on a mast; bus box under it; 18 gold hexagons (1.32 m, a flat side up, in columns of 3, 4, 5, 4 and 3 with the middle one missing) on a black back, on a short tower; **SecondMirror** (0.8 m) where three arms meet in front |
| Voyager | **Dish** (3.66 m, white) on a ten-sided bus (1.8 m); **RecordDisc** (gold, 0.3 m, on the upper side of the bus); **Boom** (13 m, thin lattice) one side; instrument boom with boxes opposite; power cylinders on a third arm; two thin whip aerials |
| Sputnik | ball (0.58 m); four **Aerial_1..4** swept back, each starting on the ball's surface |
| Station | truss (94 m) with collars; eight **Array_*** wings (two gold-brown blankets each, fine lines); two **Radiator_*** fans of three white panels; a line of six modules, four side modules, a dome below; **Lamp_Port**, **Lamp_Starboard** at the truss ends |
| Rover | flat deck box; rocker-bogie legs both sides; six cleated wheels (0.525 m, a gap to the body); **Head** (camera box on a mast, turns about Z); **Dish**; arm folded at the front; clean flat underside |
| Plain satellite | gold-foil bus; **Panel_L**, **Panel_R**; **Dish** below; **Lamp_Blink** (top, red) |
| Rocks | one lumpy solid each, 1.5, 6 and 9 m; the two larger have craters; the cluster is seven separate rocks with air between |
| Bent panel | panel frame with blue cells, folded once, one strut hanging from it |
| Bolt | hex head, shank, three thread rings |
| Tank | cylinder with domed ends, two bands, a valve stub |
| Rocket stage | hollow white cylinder open at the tank end, copper dome and bottles inside, a scorched foot, one hollow bell aft |
| Glove | white palm, four fingers and a thumb, grey cuff ring |
| Waving astronaut | torso, backpack, helmet with a gold visor, legs and boots; **Arm_R** raised (the right arm, at -X; turns at the shoulder), other arm down |
| Car | red body with open cockpit, long hood, windscreen frame, four wheels, seats, steering wheel, astronaut sitting; **Lamp_Head_L**, **Lamp_Head_R** |
| Cow bubble | **Cow** posed adrift (legs hanging and spread, head turned), reduced to about 700 triangles; the bubble is only its light: four tapered `clear_white` arcs on a 3.5 m circle, no shell, so the cow is never hidden |
| Comet | pitted icy head; two see-through tails, each of one color, widening backwards and ending in ragged spikes |
| Duck | one yellow body with a short upturned tail and raised wings, head, orange beak, round black eyes with a white glint standing a little proud |

## What makes each one read

Hubble: silver tube with the lid hanging open and two flat wings. Webb: the gold honeycomb over a much wider layered kite. Voyager: big white dish and very long thin boom. Sputnik: ball and four swept spikes. Station: long bar with rows of big wings. Rover: six wheels and a head on a neck. Glove, duck, bolt and cow: the shape alone.

## Not in the models

Cable runs, instrument detail, mesh textures of the station, the real rover's underside and tool turret, the record's cover engraving.

The models face -Y, so their left is +X: `Panel_L`, `Lamp_Port` (red) and `Lamp_Head_L` are at +X, and the car's driver sits on the left.
