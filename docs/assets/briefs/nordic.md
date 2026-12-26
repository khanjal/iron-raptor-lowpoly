# Brief: the Nordics (GP_Nordic_01 to _09)

`GP_Nordic_01` was drawn from scratch (`art/scripts/nordic_body.py`) and picked by the owner as the replacement for the robed one. `_02` to `_09` are more people of the same race on the same builder, picked by the owner from the concept sheet.

Several of them may stand together, so each must be told apart from the others at a glance, and none may pass for an ordinary person. No real religious or national signs.

## The reports

From 1950s contactee writing onwards (George Adamski's 1952 desert meeting and the "space brothers" after it) and later summaries: a human form of 6 to 7 ft (1.8-2.1 m), fair skin, long straight or waved fair hair to the shoulders or below, blue eyes, a very high forehead, youthful, calm, watchful, smiling, graceful and beautiful. Adamski's visitor wore a one-piece outfit with trousers like ski trousers. A close seamless suit, high cheekbones and very large eyes are the common popular picture; the sources read do not all state them, so they are this project's choice. Sources read: Wikipedia [Nordic aliens](https://en.wikipedia.org/wiki/Nordic_aliens), [George Adamski](https://en.wikipedia.org/wiki/George_Adamski) and [Truman Bethurum](https://en.wikipedia.org/wiki/Truman_Bethurum) (women among them), and search summaries of accounts of Adamski. The one-piece suit, high collar and wide belt are common knowledge of Adamski's account; the pages read did not confirm the wording. The name is from the stories and is no rule about looks: skin runs from pale to deep, hair from white to black. Pictures were not looked at (no browser tab was free). Nothing is taken from any film, game or series.

## What makes it "almost human, but not" (all nine)

1. **Proportions**: about 7.5 heads tall where the library's people are about 5.5: a small long head on a long neck, broad shoulders over a narrow waist.
2. **The eyes**: large and clear, outer corners a little raised, a bright blue iris in a dark rim so that the colour reads at 5 m; calm brows set high.
3. **Very long pale hair** (platinum, `lamp_shade`), centre parted from a high forehead, straight to the middle of the back.
4. **A narrow pointed chin under high wide cheekbones**, a straight fine nose, full calm lips.
5. **A close seamless suit** from the throat to the soles, one surface with the body, with no pockets, buttons or robe: only long side panels, a throat line, a thin belt and cuffs.

## Colour blocks (`common.PALETTE`)

| Zone | Swatch |
| --- | --- |
| skin, lips | `skin_pale`, `skin_tan` |
| hair, brows | `lamp_shade`, `hair_blond` |
| eyes | `label_white`, `navy`, `wing_blue`, `water_blue`, `paint_white`, `dark_brown` (lid line) |
| suit and boots | `porcelain` |
| side panels, cuffs | `truck_blue` |
| collar, throat line, waist band | `siding_blue` |
| soles | `metal_dark` |

Two head and suit designs were tried: long straight hair with a pale suit (taken), and hair swept back to a wave on the shoulders, ears showing, with a deep blue suit and gold sash (dropped: the swept hair read as a swim cap). The pale suit was then tried silver-grey and white; white with blue sides reads best against the pale hair and skin.

## Paints

The suit (`porcelain`), side panels (`truck_blue`), trim (`siding_blue`), soles (`metal_dark`), hair (`lamp_shade`, with the brows) and skin are boxes of their own; no eye color is one of their swatches, so no paint changes the eyes. Presets: suit white and blue (as drawn), silver and gray, deep blue, sand and gold; hair platinum, golden, white, copper; the library's skin tones, the lips following. They are in `tools/catalog.py` (`_nordic_paints`).

## Size, pivot, rig

2.108 m, facing -Y, origin on the floor, the 65-bone people skeleton plus `Eye_L`, `Eye_R`, `HandSlot_L`, `HandSlot_R`, `eyelid_l` and `eyelid_r` (each Nordic has lids in its own skin with a `shadow` lash line, see `people_lids.py`), five-fingered hands, the same clips as the people, SitDown and StandUp among them. No moving parts or markers. About 2,900 triangles with its lids (the variants are 2,600 to 3,250). Being trousered now, it takes the ordinary crouch and run, not the robe's short stride.

## Parts

| Part | Size (m, at rig scale) | Where | Joins |
| --- | --- | --- | --- |
| torso, arms, legs (one skin) | shoulders 0.40 wide, waist 0.22, hips 0.33 | z 0.15-1.53 | the skeleton |
| neck | 0.09 across | z 1.47-1.66 | inside collar and skull |
| head | 0.16 w x 0.19 d x 0.25 h | chin z 1.578 | the neck |
| hair cap and mane | 0.28 wide, to z 1.13 | on skull and back | head above the collar, the back below |
| boots | to z 0.21 | feet | over the leg ends |
| hands | five fingers | wrists | inside the cuffs |

## The variants

| Id | Who | Over all | Outline | Hair | Skin, eyes |
| --- | --- | --- | --- | --- | --- |
| `GP_Nordic_02` | the Pilot, a woman | 1.94 m | gathered wrists and ankles, wide belt, hair to the waist | long, straight, parted off the middle, a lock over the left shoulder | tan, teal |
| `GP_Nordic_03` | the Envoy, a man | 2.20 m | tallest and narrowest: collar open round the head, coat tails behind | swept back in one high wave, pale | deep, amber |
| `GP_Nordic_04` | the Elder, a woman | 1.94 m | wide sleeves, pointed mantle, robe split from the belt, a tall coil | white, drawn up, held by a gold ring | fair, violet |
| `GP_Nordic_05` | the Scout, a young woman | 1.87 m | cowl, cloak in two tails to the knee | copper braid laid round the head, its end over the right shoulder | pale, green |
| `GP_Nordic_06` | the Guard, a man | 2.09 m | broadest: shoulder shells, breastplate, shin guards | black, clipped, cut off level on top | dark, teal |
| `GP_Nordic_07` | the Robed One, a man | 2.04 m | a column of deep folds to the ankles, flared cuffs, one cloth down the back | long, waved, a gold band round the brow | tan, grey-blue |
| `GP_Nordic_08` | the Captain, a man | 2.13 m | a short cape on the left shoulder alone, a shell on the right, a sash across with its end hanging, tall boots | swept back to the shoulders, golden | fair, blue |
| `GP_Nordic_09` | the Healer, a woman | 1.90 m | long open coat to the shins, a flat instrument on the left wrist | short, cut to the jaw, ashen | dark, amber |

"Over all" is the model as it stands, hair and soles included (the manifest's height); each is scaled by the crown of its head, so the Elder, whose coil stands on top, is head for head the shortest.

**The Robed One is not a bathrobe:** no lapels, no tie, no belt ends. The gown is gathered under the chest and falls in folds that deepen downwards (ridges and valleys in two shades of white), with a broad gold collar, a gold hem, and a drape down the back.

## How the variants are built

- `art/scripts/nordic_body.py` takes a `Look` (the face: widths, jaw, chin, cheeks, nose, lids, brows, lips, swatches), a `Build` (torso, arm and leg rows, neck, hands, feet), a hair function and a clothes function. The defaults are `GP_Nordic_01`, whose mesh changed only in its eyes: the lids, and eye rims drawn level.
- `art/scripts/nordic_hair.py`: one function per style. `art/scripts/nordic_wear.py`: one function per outfit, drawn from the figure's measurements, so any Nordic can wear any of them. `art/scripts/nordic_people.py`: the cast.
- One mesh each, the shared skeleton and clips, one uniform scale to the height (to the crown of the skull, without the hair).
- What is worn is one surface where it can be: shells, cuffs and gathers are places where it stands further out, and nothing under it is drawn.
- **Nothing long is closed.** Gown, robe, coat and tails are split, and each half is weighted like the leg it hangs over.
- **Sitting** (0.45 m seat): the shape key `Seated` presses what is under the hips onto the seat. Cloak, cape and drape (`seat_trails`) go down between the back and a chair's backrest and end on the seat behind the hips; the gown's skirt (`seat_hems`) lies on the seat or hangs in front of it. Nothing goes through seat or backrest.
- **Long hair** lies on the back and goes with it on the Nordic, the Pilot and the Robed One; on the others it ends at the shoulders or above. What comes down in front (the Pilot's lock, the Scout's braid, the Robed One's locks) lies on the clothes to its tip.
- **Capes** are narrow enough that no forearm or hand passes through them in any clip.

Each has its own face, body, height and stride, the Nordic's clips keyed on that body, and 2,600 to 3,250 triangles, lids included. Six of the nine are over 2,800 (the most: the Robed One, 3,250): the lids are 120 of them, and long cloth and hair have the rows and columns they need to bend with the knees and to lie on the body.

### Parts (metres on the skeleton before scaling)

| Part | Size | Sits on |
| --- | --- | --- |
| head, neck, eyes, ears | as `GP_Nordic_01`, the head .15 to .18 wide | the neck, from inside the collar |
| hair | from the hairline; longest to z 1.19 | skull, then back and chest, passing from head to chest gradually |
| torso, arms, legs or coat | the Build's rows + 6 to 34 mm | the skeleton |
| hands | five fingers | wrists, inside the cuffs |
| boots | to z .10 to .47 | over the leg ends |
| gown skirt | z 1.19 to .09, up to .52 wide | from the girdle, each half with its leg |
| drape | z 1.49 to .56, up to .60 wide | the shoulders, behind the back |
| coat panels, robe, tails | z 1.05 to .22 | from the belt, each half with its leg |
| shoulder shells | .13 to .18 long | the upper arm, turning with it |
| the Captain's cape | z 1.49 to .68 | the left shoulder, behind the back |
| wrist instrument | .075 across, .025 high | the left forearm |
