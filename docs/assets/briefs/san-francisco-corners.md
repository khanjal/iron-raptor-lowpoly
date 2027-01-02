# San Francisco at its real corners

Ten buildings for five corners of the city: down Columbus Avenue, the park on Alamo Square, the end of Market Street at the water, the crooked street on the hill, and high over downtown. Script: `art/scripts/sf_corners.py`, with the walls of `facade_kit.py` and `landmark_kit.py` (`tapered` makes walls that lean, `ribs` the posts on their corners). They are for someone who lives there and looks out of a window: the place, the kind and the size are the real ones'. Catalog: `tools/catalog_buildings.py` (`SF_CORNERS`). Checks: `tests/test_city_buildings.py`. The rules of `city-buildings.md` hold: no inside, a pane is one rectangle in `curtain_dark`, no window on a roof.

A building may resemble a real one, but the details it is known by are changed and nothing is an exact copy of a protected landmark (see `new-york-corners.md`, "What the owners protect"). No name, logo, sign text or statue.

## Which building, and which way it looks

Front is +Z in the GLB; "left" is the viewer's left when looking at the front.

| Id | Stands for | The front looks on | Width x depth x height (m) | Triangles |
|---|---|---|---|---|
| GB_FerryHall_01 | Ferry Building | the Embarcadero and Market Street (south-west); the back, with arches too, to the water | 201.8 x 28.9 x 75.0 | 1,790 |
| GB_CopperWedge_01 | Sentinel Building | the crossing of Columbus Avenue and Kearny Street (the point, north-west) | 20.3 x 31.6 x 33.8 | 798 |
| GB_TaperTower_01 | a tower of our own in the place of the Transamerica Pyramid | Montgomery Street (any side will do) | 53.5 x 53.8 x 260.0 | 1,102 |
| GB_GraniteBays_01 | 555 California Street | California Street (south) | 73.7 x 43.7 x 240.0 | 3,076 |
| GB_HillTower_01 | Coit Tower | any side; the door is on the front | 24.5 x 22.7 x 64.0 | 552 |
| GB_TwinSpireChurch_01 | Saints Peter and Paul Church | Filbert Street and the square (south) | 29.3 x 55.3 x 58.0 | 825 |
| GB_DomeHall_01 | City Hall | Polk Street and the plaza (east); the back is alike | 122.0 x 94.7 x 94.0 | 2,052 |
| GB_SlabCluster_01 | Embarcadero Center, one of the four towers | Sacramento Street; front and back are alike | 45.5 x 25.7 x 150.9 | 1,340 |
| GB_RoundTaper_01 | a plain round tower in the place of the Salesforce Tower | Mission Street (any side will do) | 50.8 x 49.6 x 326.0 | 2,096 |
| GB_IslandPrison_01 | Alcatraz | the city and the landing (south) | 300.0 x 121.0 x 50.5 | 698 |

The box is the built model with ledges, columns and steps; the origin is in the middle of the walls' plan. `GB_CopperWedge_01` has its point and turret to the front. `GB_IslandPrison_01` is an island with its shore at height 0, to stand in water. The panes of `GB_TaperTower_01` and `GB_RoundTaper_01` lie in leaning walls (up to 9 degrees), not on a roof.

## The real ones, and what was changed

Read in words only, on the buildings' pages on en.wikipedia.org in January 2027; no picture, plan or model was saved or traced. What no page gives is judged: the plans of most, the church's height (the city's list asks for 58 m), the heights of the things on the island.

| Id | The real one | What is different here |
|---|---|---|
| GB_FerryHall_01 | 1898, a hall 200 m long, a tower of 75 m with four clocks of 6.7 m, arches along both floors, buff brick and gray stone | ten arches a wing, a middle with three great arches between columns in pairs, an eight-sided temple under a pointed copper cap instead of the stacked lantern, lit clocks |
| GB_CopperWedge_01 | 1907, eight floors, green copper bays, a round corner turret with a cupola | seven floors, white tile between square copper bays, a turret with ribs and a bell-shaped cap, a door in the point |
| GB_TaperTower_01 | 1972, 260 m, 48 floors, a four-sided pyramid with two wings and a spire | four stages that lean in and step back with a dark joint under each, no wings, a low steel point; not a pyramid in outline |
| GB_GraniteBays_01 | 1969, 237 m, 52 floors, dark red granite, bays all the way up, an irregular top | three even steps at the top instead of cut-outs, fewer and wider bays |
| GB_HillTower_01 | 1933, 55 m on a low base, a fluted round shaft that narrows upward, arches round the top | a square-cornered base, twelve wide flutes, tall straight openings with a shallow cap over them instead of arches and an open crown |
| GB_TwinSpireChurch_01 | 1924, white, two tall open-work spires, a verse over the door | smooth eight-sided spires with four pinnacles each, a green round window, a row of small windows over it, no text |
| GB_DomeHall_01 | 1915, 119 m by 83 m (two blocks), 94 m, granite, a dome 34 m across after two in Paris, a gold lantern | a green copper dome without gilding, sixteen columns on the drum, a temple front of six columns on both sides |
| GB_SlabCluster_01 | 1971 to 1982, 126 m to 174 m, thin slabs set side by side | five slabs, each its own height and place, windows in pairs |
| GB_RoundTaper_01 | 2018, 326 m, a rounded square plan with fins, a top that is a screen of lights | fourteen flat sides, straight for half its height, a plain pale crown without a picture |
| GB_IslandPrison_01 | 510 m long, 41 m at its highest, a long cell house of 1912, a lighthouse, a water tower, barracks over the dock | half as long, one cell house, one block of barracks at the landing with its back in the slope, a plain water tower |

Rights: the outline of the Transamerica Pyramid is its owner's mark and is on the picture agency's list named in `new-york-corners.md`; `GB_TaperTower_01` is another tower for its place. The tallest round tower was designed after 1990, so its design is protected; `GB_RoundTaper_01` is only a plain round taper. Nothing was looked up for the others beyond that list, where they are not named. A lawyer's look is still open.

Faked: on the towers a pane stands for two to five floors. The island is half as long as the real one (510 m). Dropped: carving, names, the verse over the church door, everything behind the glass.

## Not done

The Palace Hotel and the flat-iron corner on Market Street, which the chosen corners do not see; the old fort's ruins and the dock on the island; the bridge, the piers and the crooked street, which the game makes itself.
