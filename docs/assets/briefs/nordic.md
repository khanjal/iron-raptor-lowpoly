# Brief: the Nordic (GP_Nordic_01)

A new look drawn from scratch (`art/scripts/nordic_body.py`), picked by the owner as the replacement for the robed one.

## The reports

From 1950s contactee writing onwards (George Adamski's 1952 desert meeting and the "space brothers" after it) and later summaries: a human form of 6 to 7 ft (1.8-2.1 m), fair skin, long straight or waved fair hair to the shoulders or below, blue eyes, a very high forehead, youthful, calm, watchful, smiling, graceful and beautiful. Adamski's visitor wore a one-piece outfit with trousers like ski trousers. A close seamless suit, high cheekbones and very large eyes are the common popular picture; the sources read do not all state them, so they are this project's choice. Sources read: Wikipedia "Nordic aliens" and search summaries of accounts of Adamski. Pictures were not looked at (no browser tab was free). Nothing is taken from any film, game or series.

## What makes it "almost human, but not"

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

2.108 m, facing -Y, origin on the floor, the 65-bone people skeleton plus `Eye_L`, `Eye_R`, `HandSlot_L`, `HandSlot_R`, five-fingered hands, the same 15 clips. No moving parts or markers. About 2,550 triangles (the variants stay within 2,000-2,700). Being trousered now, it takes the ordinary crouch and run, not the robe's short stride.

## Parts

| Part | Size (m, at rig scale) | Where | Joins |
| --- | --- | --- | --- |
| torso, arms, legs (one skin) | shoulders 0.40 wide, waist 0.22, hips 0.33 | z 0.15-1.53 | the skeleton |
| neck | 0.09 across | z 1.47-1.66 | inside collar and skull |
| head | 0.16 w x 0.19 d x 0.25 h | chin z 1.578 | the neck |
| hair cap and mane | 0.28 wide, to z 1.13 | on skull and back | head above the collar, the back below |
| boots | to z 0.21 | feet | over the leg ends |
| hands | five fingers | wrists | inside the cuffs |
