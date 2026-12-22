# Furniture (58 models)

Drawn from scratch by the scripts `art/scripts/furniture_shapes.py` (helpers), `furniture_home.py`, `furniture_storage.py` and `furniture_office.py`. Flat shaded, up to about 1,000 triangles, simple things far fewer. Ids, main colour, origin, moving parts and slot names are the ones the models already had.

## What makes each one recognisable at 256 px

| model | recognisable by |
|---|---|
| `GH_Bed_Double_Modern_01` | low floating platform, grey padded channel headboard |
| `GH_Bed_Bunk_01` | dark posts, arched end boards, ladder and guard rail |
| `GH_Bed_Child_01` | heart-notched boards, pink quilt, side rail |
| `GH_Bed_Single_01` | spindle head and foot rails, red blanket |
| `GH_Cot_01` | slatted crib with knobbed posts |
| `GH_Gurney_01` | X-folding frame, raised backrest, straps, side rails |
| `GO_Cubicle_OverheadBin_01` | long bin with a lift-up flap |
| `GO_Cubicle_Panel_Glass_01` | fabric panel with two clear panes on top |
| `GO_Cubicle_Panel_High_01` | framed fabric panel on two feet, head high |
| `GO_Cubicle_Panel_Low_01` | framed fabric panel on two feet, waist high |
| `GO_Cubicle_Pod_01` | three panels, corner top, bin, drawers and a screen |
| `GO_Cubicle_Worksurface_01` | L-shaped laminate corner top with a dark edge |
| `GO_Chair_Office_01` | five-star castor base, curved padded back, arms |
| `GO_ConferenceTable_01` | boat-shaped top on two drum pedestals |
| `GO_Desk_L_01` | white corner top on a black tube frame |
| `GO_Desk_Steel_01` | rounded grey tanker desk with a black writing top |
| `GO_Desk_Wood_01` | laminate top, panel end, drawer pedestal |
| `GO_FilingCabinet_01` | four drawers, each with a label holder |
| `GO_Wastebasket_01` | wire mesh bin heaped with paper balls |
| `GO_Whiteboard_Stand_01` | reversible board between two castored posts |
| `GH_Whiteboard_01` | A-frame easel with scribbles and a pen tray |
| `GH_Armchair_Retro_01` | green wingback with rolled arms and a cushion |
| `GH_BarStool_01` | red round cushion on a chrome column with a foot ring |
| `GH_Bench_01` | plank seat on splayed trestles with a stretcher |
| `GH_Chair_Dining_01` | arched back with a crossed splat |
| `GH_Chair_Kitchen_01` | hoop back with spindles |
| `GH_RockingChair_01` | long curved rockers under a spindle back |
| `GH_Sofa_Damaged_01` | one end down on a broken leg, stuffing and bare springs |
| `GH_Sofa_Modern_01` | low slab arms, three pale seat cushions, two throw pillows, splayed metal legs |
| `GH_Sofa_Retro_01` | channel-tufted back, rolled arms |
| `GH_Bookcase_02` | mixed books, some leaning |
| `GH_Bookcase_03` | books, a vase, a box and a stack |
| `GH_Bookcase_04` | rows of labelled binders |
| `GH_Bookcase_05` | bright books and boxes |
| `GH_Bookcase_Modern_01` | open black cubes with vases and boxes, splayed legs |
| `GI_Cabinet_01` | glazed doors over wood doors, painted back |
| `GI_Chest_01` | barrel lid with iron straps |
| `GH_CoatRack_01` | three-footed pole with a hat and a coat |
| `GI_Dresser_01` | long raised panels on three drawers, thick top |
| `GH_JarShelf_01` | two railed shelves of lidded jars |
| `GI_Locker_01` | louvred green door, name plate, legs |
| `GI_MedicineCabinet_01` | mirrored door with a red cross above |
| `GI_Nightstand_01` | small drawer over a panelled door |
| `GI_Safe_01` | octagonal door, spoked handle, dial |
| `GH_Shelf_Wall_01` | plank on wrap-over iron straps with curled braces |
| `GH_Shelf_Wall_02` | dark board on black pipe brackets with a guard rail |
| `GH_Shelf_Wall_03` | white floating box with three cubbies |
| `GH_Shelf_Wall_04` | grey picture ledge with a front lip and a rod |
| `GH_Shelf_Wall_05` | thick slab on scalloped brackets with a scalloped apron |
| `GI_Suitcase_01` | straps, mustard corner caps, front handle |
| `GH_ToyBox_01` | blue box with a yellow star, toys poking out |
| `GI_Wardrobe_01` | crest, two panelled doors, bun feet |
| `GI_Wardrobe_Damaged_01` | one panel gone, slipped boards, broken crest |
| `GH_Counter_Bar_01` | five raised panels and a foot rail |
| `GH_Table_Coffee_01` | eight-sided top, splayed legs, lower shelf |
| `GH_Table_Dining_01` | trestle table, breadboard ends, wedged stretcher |
| `GH_Table_Side_01` | round top on a turned pedestal with three feet |
| `GH_Workbench_01` | tool silhouettes on the back board, a vice |

## Storage

Everything that opens is hollow and empty. Each place a game can put items is a slot (`Slot_<name>`; a drawer's slot rides on the drawer). Free inner size in cm, width x depth x height, with the part shut; `art/data/interactions.json` holds the same in metres.

| model | slot | on part | w x d x h (cm) |
|---|---|---|---|
| `GO_Cubicle_OverheadBin_01` | Inside |  | 140 x 32 x 32 |
| `GO_Desk_Steel_01` | Drawer1 | Drawer1 | 33 x 53 x 17 |
| `GO_Desk_Steel_01` | Drawer2 | Drawer2 | 33 x 53 x 17 |
| `GO_Desk_Steel_01` | Drawer3 | Drawer3 | 33 x 53 x 17 |
| `GO_Desk_Wood_01` | Drawer1 | Drawer1 | 33 x 53 x 17 |
| `GO_Desk_Wood_01` | Drawer2 | Drawer2 | 33 x 53 x 17 |
| `GO_Desk_Wood_01` | Drawer3 | Drawer3 | 33 x 53 x 17 |
| `GO_FilingCabinet_01` | Drawer1 | Drawer1 | 35 x 57 x 26 |
| `GO_FilingCabinet_01` | Drawer2 | Drawer2 | 35 x 57 x 26 |
| `GO_FilingCabinet_01` | Drawer3 | Drawer3 | 35 x 57 x 26 |
| `GO_FilingCabinet_01` | Drawer4 | Drawer4 | 35 x 57 x 26 |
| `GI_Cabinet_01` | ShelfUpper |  | 70 x 30 x 27 |
| `GI_Cabinet_01` | ShelfLower |  | 70 x 30 x 51 |
| `GI_Cabinet_01` | Top |  | 70 x 30 x 30 |
| `GI_Chest_01` | Inside |  | 80 x 40 x 38 |
| `GI_Dresser_01` | Drawer1 | Drawer1 | 102 x 45 x 19 |
| `GI_Dresser_01` | Drawer2 | Drawer2 | 102 x 45 x 19 |
| `GI_Dresser_01` | Drawer3 | Drawer3 | 102 x 45 x 20 |
| `GI_Dresser_01` | Top |  | 110 x 40 x 40 |
| `GI_Locker_01` | Shelf |  | 32 x 40 x 30 |
| `GI_Locker_01` | Floor |  | 32 x 40 x 123 |
| `GI_MedicineCabinet_01` | ShelfLow |  | 34 x 10 x 15 |
| `GI_MedicineCabinet_01` | ShelfHigh |  | 34 x 10 x 12 |
| `GI_Nightstand_01` | Drawer1 | Drawer1 | 30 x 35 x 16 |
| `GI_Nightstand_01` | Shelf |  | 36 x 30 x 25 |
| `GI_Nightstand_01` | Top |  | 40 x 35 x 30 |
| `GI_Safe_01` | Inside |  | 34 x 34 x 35 |
| `GI_Suitcase_01` | Inside |  | 47 x 29 x 12 |
| `GI_Wardrobe_01` | Rail |  | 90 x 40 x 72 |
| `GI_Wardrobe_01` | Shelf |  | 90 x 45 x 38 |
| `GI_Wardrobe_01` | Floor |  | 90 x 45 x 42 |
| `GI_Wardrobe_Damaged_01` | Rail |  | 90 x 40 x 72 |
| `GI_Wardrobe_Damaged_01` | Shelf |  | 90 x 45 x 33 |
| `GI_Wardrobe_Damaged_01` | Floor |  | 90 x 45 x 40 |

Every hinged door and lid turns on its true hinge line (the body's corner) with barrel knuckles and leaves, half on each side; `tests/test_furniture_hinges.py` holds the gap there to 3 mm and keeps a quarter of each drawer in its case. Drawers slide on runners.

`Top` slots are open surfaces, so their height is a guide, not a limit. Desk drawers, filing drawers and the overhead bin have slots from this version on.
