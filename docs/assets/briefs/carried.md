# Things to carry

What an office worker walks in with: an umbrella, a coffee to go, a bag, flowers for somebody, or the box that holds their whole desk. First use: items in the hands of people in an office game, seen from one to five metres, so the outline and one or two details carry each model.

Already in the library and not repeated: mugs, laptop, books, clipboard, newspaper, lunch bag, suitcase, backpacks, presents, pizza and donut boxes, the umbrella stand.

## Limits

At most 1,400 triangles; origin on the floor under the place a hand takes hold; front to -Y; palette materials only; no maker's marks or writing.

## Sizes

| Thing | Size | From |
|---|---|---|
| Umbrella | 48 in arc over the top of the open canopy, eight ribs; about 1.05 m straight across and 0.9 m long | customink.com sells this type as "48 in arc" and "50 in arc"; length from memory |
| 12 oz paper cup | 90 mm rim | lollicupstore.com and others list 12 oz cups as 90 mm; height and foot from memory |
| Briefcase, tote bag, bunch of flowers, box | typical values | from memory, not looked up one by one |

No other artist's low-poly models were looked at.

## Parts, and what each is fixed to

| Model | Name | Size, w x d x h in mm | Triangles | Parts |
|---|---|---|---|---|
| `GD_Umbrella_01` | Umbrella, open | 1,066 x 1,066 x 917 | 964 | hooked handle and collar on the shaft; canopy round the top of the shaft, cloth drawn in between the ribs; a rib under each corner, a stretcher from each rib to the slider on the shaft; a tip on each rib; ferrule on top |
| `GD_Umbrella_02` | Umbrella, furled | 119 x 75 x 899 | 500 | the same handle and shaft; the cloth rolled round the shaft in folds; strap and button round the cloth; it stands on its tip |
| `FD_TakeawayCup_01` | Takeaway coffee | 92 x 91 x 120 | 508 | cup; cardboard sleeve round it; lid over the rim, drinking hole in the surface at the front |
| `GD_Briefcase_01` | Leather briefcase | 410 x 113 x 347 | 536 | body on four studs; flap over the top and down the front; two straps over the flap, each through a buckle; handle on two rings |
| `GD_ToteBag_01` | Canvas tote bag | 376 x 120 x 630 | 332 | hollow bag; a handle sewn to the front and one to the back, drawn together at the top as in a hand; a leaf printed in the surface |
| `GD_FlowerBunch_01` | Bunch of flowers | 238 x 234 x 403 | 1,368 | paper cone; ribbon and bow round its waist; seven flowers on stems and six leaves from inside the cone |
| `GC_DeskBox_01` | Box of desk things | 400 x 338 x 410 | 602 | open box, hand holes as color in the end walls; on its floor a plant in a pot, three books against the right wall, a picture against the front wall and a rolled poster leaning on the back wall |

## Where a hand goes

Metres above the floor, on the origin's axis: open umbrella 0.11; furled umbrella 0.79; coffee 0.055 (the sleeve); briefcase 0.338 (the handle's bar); tote bag 0.620 (both handles); flowers 0.06 (below the ribbon). The box is held under both ends.

## Choices and limits

- The umbrella is two models, not one that folds: a game swaps them.
- The hand holes of the box are dark color, not holes.
- Checked by `tests/test_carried.py` and by eye. Not opened in a game engine other than three.js.
