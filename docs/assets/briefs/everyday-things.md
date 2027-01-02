# Everyday things for a desk or a hand

What people really have at work today, and what they bring along. First use: an office game, seen from half a metre to five metres. What people wear is in `worn.md` ("Everyday").

Already in the library and not repeated: mugs, the coffee machine, the flat tablet, the laptop, desk lamps, potted plants, the stapler and the other office tools, the lunch bag, and the press camera of the 1950s.

## Limits

As in `future-things.md`: at most 1,600 triangles, origin on the floor under the middle, front to -Y, palette materials only, no brands and no readable writing. Sizes are estimates by eye from common objects.

## Parts, and what each is fixed to

| Model | Size, w x d x h in mm | Recognized by | Parts |
|---|---|---|---|
| `GO_TabletStand_01` | 248 x 130 x 202 | a tablet leaning on a metal stand | foot, post, plate with a lip, tablet; a recipe and a bar in its screen's surface |
| `GO_LaptopStand_01` | 320 x 282 x 353 | an open laptop raised off the desk | two bent strips with a bar behind, two hooks in front, laptop with 40 keys and a touchpad, hinge, lid with a page on it |
| `GO_VRHeadset_01` | 391 x 358 x 118 | a visor with cameras in front and two ringed controllers | visor, face pad with two lenses in it, strap with arms at the sides, strap over the top, dial; each controller: handle, ring, stick, button |
| `GO_EReader_01` | 128 x 124 x 162 | a printed page in a folded cover | cover in three folds with a lip, reader, title and nine lines in the page |
| `GO_SketchTablet_01` | 449 x 262 x 159 | a half-finished picture and a pen | slab on a front edge and two feet, six colour dots, picture and pencil lines in the surface; pen leaning in its holder |
| `GD_Camera_01` | 137 x 143 x 203 | a camera on three bent legs | legs, hub, ball, plate, body with a grip, top with a hump, lens with a ring, shutter button, dial, screen on the back |
| `GO_Printer3D_01` | 340 x 407 x 525 | a half-printed boat under the print head | base with a screen and a knob, frame, crossbar, two rods, spool on a holder, power lead; `Bed` (slides 40 mm along Y) with the boat; `Print head` (slides 30 mm along X) with the filament down to it |
| `GO_Humidifier_01` | 148 x 216 x 296 | mist over a white egg | wooden foot, ring of light, body with a hole, button, power lead, five puffs |
| `GH_EspressoMaker_01` | 162 x 94 x 194 | eight sides and a waist | base with a valve, seal, top with a spout, handle; `Lid` (hinge about Y, 100 degrees) with its knob |
| `GH_PourOver_01` | 158 x 121 x 206 | a cone over a glass jug | jug with a dark collar and handle, coffee, cone on a plate with a handle, paper, coffee in it, a thin stream |
| `GH_TeaSet_01` | 340 x 200 x 179 | a round pot and two small cups | tray with a rim, pot with a spout and a hoop handle, two cups of green tea; `Lid` (lifts 40 mm) |
| `GH_Carafe_01` | 186 x 105 x 230 | slices of lemon in water | carafe with a stopper, water, three slices, a glass of water |
| `GO_TissueBox_01` | 120 x 120 x 214 | a tissue standing out of a box | box with diamonds in all four sides and an oval opening in its top, one folded tissue |
| `GO_DeskShelf_01` | 426 x 170 x 332 | two storeys of small things | two sides, two boards, back; four books standing, three lying, plant in a pot, four pens in a cup |
| `GO_BookEnds_01` | 390 x 140 x 205 | a row of books between two half rainbows | seven books with pages and labels; each end: three arches one inside the other |
| `GH_PlantMister_01` | 92 x 142 x 200 | a round bottle with a plunger | bottle, collar, plunger, nozzle, handle |
| `GD_KnittingBasket_01` | 228 x 248 x 158 | yarn, needles and a striped scarf | hollow basket with three bands and a rim, four balls of yarn, two crossed needles, scarf over the edge |
| `GD_Jigsaw_01` | 480 x 320 x 8 | a picture with a hole in it | board, joined pieces of a mountain over a lake, eight loose pieces with knobs and notches |
| `FD_BentoBox_01` | 228 x 188 x 53 | lunch in three compartments | open box with dividers, rice with a plum, three strips of salmon, two halves of an egg, broccoli, tomatoes; chopsticks in front |
| `FD_FruitBowl_01` | 264 x 264 x 163 | a heaped bowl | bowl on a foot, three apples, three oranges, three bananas joined at the stem, grapes |
| `GD_YogaMat_01` | 171 x 121 x 610 | a roll with a spiral at its end | roll, two straps with buckles, carrying loop; stands on end |
| `GO_FolderStack_01` | 246 x 42 x 316 | tabs in a row | four folders with paper in them, a label on the front one; stands on its long edge |
| `FD_CoffeeCarrier_01` | 208 x 208 x 142 | four cups with lids in one tray | tray with a raised middle, four cups with sleeves and lids |
| `GD_GuitarCase_01` | 408 x 124 x 992 | the outline of a guitar | case, seam, three clasps and the handle on one side, three hinges on the other, three stickers; stands on its wide end |
| `GD_GroceryBag_01` | 306 x 176 x 443 | bread sticking out of a paper bag | open bag with a leaf on it, two baguettes, carton, leeks, two oranges |
| `GD_CatCarrier_01` | 312 x 466 x 328 | a cat behind a grille | base with air holes, lid, handle, two clips, cat's face in the opening; `Door` (hinge about Z, 110 degrees outwards) |

Screens, labels and prints lie in the surface they are on (`screen` in `desk_everyday.py` paints a panel, then a picture in the panel).

## Where a hand goes

Six are made to be carried: the yoga mat by its middle (310 mm up), the cat carrier by its handle (312 mm), the coffees flat on two hands, and the folders, the groceries and the guitar case in an arm (`CARRIED` has no height for these). The case's own handle is at its side, 310 mm up and 190 mm out, too far from the axis for a hand that hangs straight down.

## Simplified

The cat carrier is not hollow: the cat's face lies in a dark panel behind the door.

## Not checked

Sizes against measured objects, and the moving parts in an engine.
