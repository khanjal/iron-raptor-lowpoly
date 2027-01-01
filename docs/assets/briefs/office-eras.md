# Office eras: the fifties and a neon future

Two looks for an office that is otherwise built from the plain office models: 15 models in `art/scripts/office_eras.py`, described in `tools/catalog_eras.py`. Each one takes the place of a plain model without anything else moving, so a game can change the look of a room while people sit in it. Our own designs: no brand, no film prop, no copied artwork; the signs carry pictures, not words. Front is -Y in Blender (+Z in the GLB), meters.

## What has to stay where it is

| plain model | what a game relies on | kept to |
|---|---|---|
| `GO_Workstation_01` | the picture: 0.520 x 0.296 m, its middle 0.345 m above the desk, its glass at y 0.069 | the same glass, and nothing in front of it |
| `GO_Chair_Office_01` | seat top 0.53 m, arm pads' top 0.697 m at 0.30 m to each side | 3 cm and 2 cm, as the other desk chairs |
| `GO_Desk_Wood_01` | top 1.6 x 0.75 m, 0.741 m high | the same |
| `GO_Cubicle_Panel_*_01` | 1.5 m long; 1.6, 1.2 and 1.6 m high | built by the same functions (`furniture_office.panel_*`) in other colors |

## The fifties

A computer on every desk is not of the time, so it borrows from what was: the television set, the radio and the electric typewriter. Chairs follow the steel swivel chair of the time (pads in vinyl, a bent strap for a back, looped arms, four feet); the lamp follows the spun metal saucer with a glass bowl. Sizes are those of the plain models where they must be, and by eye elsewhere.

| model | size (w x d x h) | parts | triangles |
|---|---|---|---|
| `GO_Workstation_Fifties_01` | 0.66 x 0.54 x 0.56 | cream housing with round corners round the picture and the back of the tube behind it; chrome bezel; teal plinth under it with two dials, a pilot lamp and six speaker slats; wedge keyboard with four rows of round keys on stems and a space bar; lead | 2,494 |
| `GO_Chair_Fifties_01` | 0.66 x 0.57 x 0.96 | four feet on casters, column, mechanism; thick seat with a chrome band; back pad on a strap; looped arms with black pads | 1,168 |
| `GD_CeilingLamp_Saucer_01` | 0.59 across, 0.44 down | ceiling rose, rod, cap, brass rim, glass bowl (`Light`) | 544 |
| `GD_Frame_Atomic_01`, `_02` | 0.60 x 0.45 | walnut frame; starbursts and planets, boomerangs over thin lines: color cut into the sheet's face | 711, 352 |

The keyboard is most of the computer's triangles: 42 round keys on stems are what makes it read as a typewriter.

## The neon future

Dark, angular and lit by thin lines, as a rainy city at night. Light comes in two colors, cyan and violet, always as a narrow line, so that the picture on the screen stays the brightest large thing on the desk.

| model | size (w x d x h) | parts | triangles |
|---|---|---|---|
| `GO_Workstation_Future_01` | 0.63 x 0.49 x 0.54 | thick housing with two corners cut off, a line of light down each side, cooling fins behind; wedge stand; thick keyboard with a few lit keys, on two leads; mouse | 1,180 |
| `GO_Chair_Future_01` | 0.68 x 0.69 x 1.20 | five feet on casters, column; split shell with padding on a spine; head piece; arms | 1,024 |
| `GO_Desk_Future_01` | 1.60 x 0.75 x 0.74 | slab, two legs of plate, back panel, a line of light under the front edge (`Light`) | 208 |
| `GO_Cubicle_Panel_High_Future_01`, `_Low_`, `_Glass_` | 1.5 x 0.34 x 1.6, 1.2, 1.6 | the plain panel in dark colors, a line of light along the top on both sides (`Light`) | 120, 120, 156 |
| `GD_CeilingLamp_Bars_01` | 1.20 x 0.17, 0.21 down | ceiling plate, two rods, one long and one short trough with a bar of light each (`Light`) | 252 |
| `GD_NeonSign_Noodles_01`, `_Skyline_01`, `_Fish_01` | 0.50 x 0.46; 0.66 x 0.44; 0.56 x 0.42 | dark board on four standoffs, bent tubes on clips (`Tubes`) | 948, 1,458, 1,004 |

What is named `Light` or `Tubes` is a part of its own of kind "lamp" with a light marker in it; the small lights on computers and chairs are only color.

`tests/test_office_eras.py` holds the fits above, and that nothing floats, flickers or is inside out.
