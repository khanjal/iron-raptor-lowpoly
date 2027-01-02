# Tokyo at its real corners

Fourteen models for five views of the city: the big crossing by a station, the crossing of the old stores, the square before the brick station, the temple gate with the tall tower across the river, and high over the middle. Scripts: `art/scripts/tokyo_crossings.py`, `tokyo_landmarks.py`, with the walls of `facade_kit.py` and `landmark_kit.py`. They are for someone who lives there and looks out of a window: the place, the kind and the size are the real ones'. Catalog: `tools/catalog_buildings.py` (`TOKYO_CROSSINGS, TOKYO_LANDMARKS`). Checks: `tests/test_city_buildings.py`. The rules of `city-buildings.md` hold: no inside, a pane is one rectangle in `curtain_dark`, no window on a roof.

A building may resemble a real one, but the details it is known by are changed and nothing is an exact copy of a protected landmark (see `new-york-corners.md`, "What the owners protect"). No name, logo, sign text or statue.

## Which building, and which way it looks

Front is +Z in the GLB; "left" is the viewer's left when looking at the front.

| Id | Stands for | The front looks on | Width x depth x height (m) | Triangles |
|---|---|---|---|---|
| GB_RoundFashionTower_01 | Shibuya 109 | the crossing (south-east) | 36.9 x 31.6 x 45.0 | 1,100 |
| GB_ScreenBlock_01 | the glass block with the large screen on the same crossing | the crossing (south) | 32.4 x 26.5 x 42.0 | 702 |
| GB_StationStore_01 | the station and department store on the same crossing | the crossing (north-west) | 81.2 x 44.8 x 45.0 | 1,410 |
| GB_ClockTurretStore_01 | Wako | the crossing (south); the round corner is on the right | 32.0 x 32.0 x 40.0 | 1,908 |
| GB_PierStore_01 | the department store across from it | the crossing; the round corner is on the right | 48.0 x 43.0 x 50.0 | 2,056 |
| GB_LitFloorBlock_01 | the tall glass stores at the same crossing | the street; the stair is at the front right corner | 25.6 x 25.6 x 56.0 | 944 |
| GB_BrickStationMiddle_01 | Tokyo Station, the middle | the square (west); the back is alike | 55.0 x 24.9 x 28.4 | 1,072 |
| GB_BrickStationWing_01 | the same, a wing | the square (west); the back is alike | 50.0 x 19.7 x 21.6 | 846 |
| GB_BrickStationDome_01 | the same, one end | the square (west); the back is alike | 40.7 x 24.7 x 37.0 | 1,270 |
| GB_StationOffices_01 | the office towers by the station | the square; the back is alike | 52.4 x 52.4 x 180.0 | 2,554 |
| GB_LanternGate_01 | Kaminarimon | the street (south); the back is alike | 12.2 x 7.2 x 12.4 | 1,728 |
| GB_FiveStoryPagoda_01 | the pagoda of Sensō-ji | the temple yard (south); steps at the front and back | 10.0 x 12.4 x 48.0 | 3,218 |
| GB_TempleHall_01 | the main hall of Sensō-ji | the temple yard (south) | 34.4 x 33.3 x 28.8 | 1,222 |
| GB_PaleLatticeTower_01 | Tokyo Skytree, in its place only | all sides are alike | 65.7 x 73.9 x 634.0 | 4,288 |

The box is the built model with canopies, steps and eaves; the origin is in the middle of the walls' plan. The brick station is made of pieces side by side with their origins on one line: dome, wing, wing, middle, wing, wing, dome, 335 m in all; the wing repeats at 50 m, and its front, back and roof run on from piece to piece. The blank sign panels are in the swatch `black`, used for nothing else here. The lines of light on `GB_LitFloorBlock_01` and the rings on `GB_PaleLatticeTower_01` are `glow_white`. The way through `GB_LanternGate_01` is 3.6 m wide, and its lantern hangs from 2.1 m up.

## The real ones, and what was changed

Read in words only, on the buildings' pages on en.wikipedia.org in January 2027; no picture, plan or model was saved or traced. What no page gives is judged, such as the sizes of the stores, the station's pieces, the pagoda and the temple hall, which follow the city's list.

| Id | The real one | What is different here |
|---|---|---|
| GB_RoundFashionTower_01 | 1979, a silver cylinder without windows at the fork of two streets, very large signs | a grey tower with a ring of glass at every floor and pale bands at the top, blank panels on the wings |
| GB_ScreenBlock_01 | a store with a curved front of glass and a screen over several floors | flat front, one round corner, plain frames, a blank panel |
| GB_StationStore_01 | a long low station with a store on top, rebuilt several times | a plain block of our own over a low front |
| GB_ClockTurretStore_01 | 1932, a curved granite front with a square clock tower in the middle of the curve | an eight-sided turret with a small ribbed copper dome, windows in pairs with tall arched ones over them |
| GB_PierStore_01 | a store of about ten floors on a corner | slim white piers, a round corner of glass, a blank panel on the roof |
| GB_LitFloorBlock_01 | narrow towers of glass that glow at night | plain panes, a line of light under every floor, a round glass stair |
| GB_BrickStationMiddle_01 | 1914, red brick with white stone bands, slate roofs, rebuilt to its old shape in 2012 | a white gable between two small steep towers |
| GB_BrickStationWing_01 | the same, three storeys | one even piece that repeats, a white pier between all bays |
| GB_BrickStationDome_01 | the same, an eight-sided hall with a dome at each end | a smooth helmet of slate with copper ribs and a white lantern with a copper tip |
| GB_StationOffices_01 | towers of about 180 m over bases 31 m high, the height limit of the old city | a plain tower of slim piers over a base with two cornices, no name |
| GB_LanternGate_01 | 1960, 11.7 m high, 11.4 m wide, two guardian figures, a red lantern 3.9 m high with large characters | a pale paper lantern with two red bands and nothing written on it, lattices with nothing behind them, a hipped and gabled roof with turned-up corners |
| GB_FiveStoryPagoda_01 | rebuilt in 1973, five storeys, a tall spire | plain green shutters and brown doors, nine rings on a short mast |
| GB_TempleHall_01 | rebuilt in 1958, red posts, a very high tiled roof | a plain hall with no name board and no gold, seven fields at the front |
| GB_PaleLatticeTower_01 | 2012, 634 m, a three-sided foot that turns into a circle, a close white lattice, two decks at 350 and 450 m, coloured light | six posts from foot to top, an open lattice round a slim core, one deck of three rings at 364 to 412 m, a stepped mast, plain pale light |

Rights: in Japan buildings may be pictured and modelled freely, though not copied as buildings. The owners of the tall tower protect its name, its outline as a mark and its lighting, and the picture agency's list named in `new-york-corners.md` restricts it, so the tower here is an own design with plain pale light. The signs and names of the stores are marks and are left out. A lawyer's look is still open.

Faked: each pane is a whole window; the floors' light is a line along their edge. Dropped: every sign, name, picture, statue and written character, also on the lantern.

## Not done

The red lattice tower, the narrow office houses and the small shops are there already; the glass buildings of well-known living architects near the stores, whose designs are protected; the street of stalls behind the gate and its second, larger gate.
