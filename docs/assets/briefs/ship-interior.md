# Ship interior pieces: trophy case, helm consoles, stations

The trophies, trophy cases and helm consoles are built; the other pieces are plans whose ids are proposals. The pieces are for a co-op alien game: players collect things, bank them and show them on their ship. All sizes are in meters, front is -Y, origin on the floor at the center unless said otherwise. Colors are palette names; no new swatches and no new glass.

Look: an alien crew's prize, not a shop display. Color sections: shell `alien_dark`, trim `alien_gold`, glow `glow_cyan` / `glow_white`, inside `alien_violet`.

## Trophy case

Built (`art/scripts/ship_case.py`). At most 1.0 across, and nothing below the place of honor reaches past 0.50 from the axis, because crew walk by with boxes in their arms. The place of honor stays at one height whatever the number of rings; a neck piece fills in for missing rings. It does not depend on the room's size.

Four styles, each its own shapes: royal (`alien_dark`, `alien_violet`, `alien_gold`, pointed arches, `glow_cyan`), clean (`alien_grey`, `alien_dark`, thin posts), grown (bone posts `horn_cream`, `alien_violet`, `shadow`, resin gems, arches), salvage (mismatched walls and posts, bolted plates, `glow_amber`).

| Id | Size | What it is |
|---|---|---|
| `SF_TrophyCase<Style>_01`..`_03` | 1.00 x 1.00 x 2.13 | open case with one, two or three rings of six niches |
| `SF_TrophyStand<Style>_01` | 1.00 x 1.00 x 1.63 | one tall place on the same foot: `Slot_Tall` (up to 1.0 high, 0.55 across, its foot at most 0.38: a glowing ring stands 8 mm proud round it), `Lamp_Tall` over it |
| `SF_TrophyCarousel<Style>_01` | 1.00 x 1.00 x 2.15 | three rings behind a cover over 190 degrees of the back, for any number of trophies |

Parts: `Ring1`, `Ring2`, `Ring3` turn on the axis (spin, any way, each by itself) and `Honor` turns the top place. Markers: `Slot_<ring>_<niche>` (ring 1 is the lowest, niche 1 faces front at rest, counting counterclockwise from above; radius 0.315, rides on its ring), `Slot_Top` on `Honor`, `Slot_Plaque` on the blank plaque. Lights: `Light_Ring1`..`3` and `Light_Top`. Lamps as meshes of their own, not moving parts, so the game can light only the filled niches and make the proudest brighter: `Lamp_Niche_<ring>_<niche>` (rides on its ring) and `Lamp_Top`.

Niche room: 0.30 wide and 0.36 tall. The top place takes 0.40 x 0.40.

### Carousel: when to swap

The model's `interactions.json` has `hidden`: for each niche, the first and last turn of its ring (degrees about the axis, counterclockwise from above, from the pose as exported) at which the whole niche is behind the cover. Swap what stands in a niche only then. At least two niches of every ring are hidden at any turn. 150 degrees of cover would guarantee only one, which is why it is 190. A lip at each mouth edge stops a grazing look.

The cover's pattern is color in its surface: royal gold diamonds in a violet frame, clean plain with one fine line of light around its middle, grown bone ribs drooping from a jointed spine, salvage mismatched plates.

## Alternative: upright belt for a wall niche

A paternoster, 0.92 x 0.77 x 2.37. Six shelves (0.78 x 0.24, 0.40 clear above, three things each) rise in front and sink behind a middle panel. Loop radius 0.20, sprocket centers z 0.29 and 1.72, one shelf every 0.686 of travel, window z 0.62 to 1.52. Swap zone: the back run between z 0.57 and 1.43; at least one shelf is in it at any time. Planned markers: `Slot_S1_1`..`Slot_S6_3`, `Lamp_Belt`. Not built.

## Example trophies

Built (`art/scripts/ship_trophies.py`). All share a round foot 0.14 across, stay within 0.20 wide above it and 0.36 tall (a niche is 0.30 by 0.36). The rank metal is the `gold` swatch and nothing else uses it, so ranks are paints: bronze `copper`, silver `metal_galv`, gold `gold`, alien `glow_white` (cool, pale).

| Id | Trophy | Size | Triangles (ceiling) | Says |
|---|---|---|---|---|
| `SF_TrophyCow_01` | the library cow, thinned, legs dangling and nose up, 0.17 long, filling an open `clear_green` cone of light that widens downward and stops 3 cm above the foot; the ring it comes from on top | 0.20 x 0.20 x 0.35 | about 1,350 (1,600) | first abduction |
| `SF_TrophyHat_01`, `_02` | a plain human bust in the rank metal (ears, brow, nose) wearing a low cap of kitchen foil with a rough folded-up rim and broad creases; `_02` (the main one) has two bent aerials with balls, `_01` round staring glasses and one crooked aerial at the side | 0.18 x 0.16 x 0.33 (0.30) | about 1,100 and 960 (1,100) | fun |
| `SF_TrophyCorn_01` | ear of corn with rows of single pyramid kernels, three broad husk leaves round the lower half, all in the rank metal | 0.16 x 0.16 x 0.34 | 900 (900) | the farm |

The cow and its beam float above the foot on purpose.

### Further trophy ideas

Each 0.10 to 0.40, readable at a glance.

- One per map: farm, golden ear of corn; campground, carved wooden bear; diner, neon coffee cup; school, bell on a stand; farmhouse, weather vane rooster.
- For deeds: never seen, a cracked flashlight under glass; escaped the men in black, bent black sunglasses on a cushion; first abduction, the cow in its beam; full bank, an overflowing specimen jar; whole crew home, four small handprints in metal; close call, a ship key snapped in two; no gadget used, an empty holster.
- For races: a bust per race played (Grey, Nordic, Reptilian, Insectoid, Shadow, Energy Being); for hybrids, two half masks joined.
- For fun: tinfoil hat, garden gnome in a space helmet, rubber duck with antennae, a blurry photo in a frame, a crop circle in a tray of tiny wheat.
- Big, for the tall center (up to 1.0): mailbox torn off its post, scarecrow head, traffic light, stuffed jackalope.
- Ranks: the same model in bronze, silver, gold or glowing alien metal.

## Helm console, three styles

Built (`art/scripts/ship_helm.py`): `SF_HelmClean_01`, `SF_HelmGrown_01`, `SF_HelmSalvage_01` (about 1,800 to 2,600 triangles).

All within 1.60 x 0.80 x 1.08 with the same use point, `Slot_Use` at (0, -0.62, 0). The deck rises from z 0.86 at the front edge to 0.935; controls sit about 0.19 up the deck, screens behind them lean back to z 1.08. Chosen for crew from 1.4 to 2.1 tall (not yet tried with a posed rig).

Styles: clean (one seamless body on two flowing legs), grown (bone legs that branch into ribs under the deck, resin cells set in the front), salvage (patched panels, odd screens, spare switches, cables).

| Part | Purpose | Motion and limit |
|---|---|---|
| `Control_Heading` (palm orb) | heading | spins, square to the deck |
| `Control_Height` (long throttle) | height | hinge X, 0 to -50 degrees (away from the pilot) |
| `Control_Power` (stick with a red knob) | power | hinge X, 0 to 70 degrees |
| `Control_Scanner` (knob) | scanner | spins, square to the deck |
| `Control_Gear` (second lever, by a three-leg mark) | landing gear | hinge X, 0 to 40 degrees |
| `Control_Beam` (guarded button) | beam | slides 0.01 down |

Meshes of their own that do not move, listed under `surfaces` in `interactions.json` for the game to light and draw on: `Screen_Heading`, `Screen_Ship` (height and gear), `Screen_Scan`, `Lamp_Strip` (status light). The screens carry a picture in palette colors that the game may replace.

## Desk and terminals (numbers from the game, to keep)

- Desk module 1.6 wide, 0.9 deep, top plate at z 0.93; two side by side make the main desk.
- Two separate models stand on the plate: bank terminal (green) and launch terminal (red). Origin on the plate, footing from y -0.22 to +0.30, about 1.31 wide, 1.08 high, 0.70 to 0.80 deep.
- Each has three lamps as separate parts: `Lamp_Locked` (red), `Lamp_Ready` (green), `Lamp_Working` (amber).
- Every style keeps those names, the green and red identity, the lever and the guarded button.
- Today's models: `GV_ShipConsole_01` and the terminals in `art/scripts/terminals.py`. The terminals are not part of stage 1.

## Remaining stations (plan)

| Station | Size (w x d x h) | Use point, markers, parts |
|---|---|---|
| Navigation or mission table | 1.4 across x 0.95 | four use points at radius 1.0; `Slot_Map`, hologram part up to z 1.6, `Lamp_Table` |
| Scanner | 0.8 x 0.8 x 1.4 | use (0, -0.65, 0); `Slot_Scan` on a 0.45 pad at z 0.95; `Arm_Scan` turns, `Screen_Scan` |
| Workbench | 1.6 x 0.8 x 0.93 | use (0, -0.65, 0); `Slot_01`..`04` on top; `Arm_Tool`, `Lamp_Work` |
| Wardrobe or look changer | 1.0 x 0.9 x 2.3 | stand at (0, 0, 0.05) in a 0.8 bay; `Door_L`, `Door_R`, `Screen_Look`, `Slot_Stand` |
| Comms | 0.8 x 0.6 x 1.4 | use (0, -0.55, 0); `Screen_Comms`, `Control_Tune`, `Slot_Handset` |
| Bank terminal | about 1.31 x 0.70 to 0.80 x 1.08 on the plate | see above |
| Launch terminal | about 1.31 x 0.70 to 0.80 x 1.08 on the plate | see above |
| Seat | 0.7 x 0.8 x 1.2 | cushion top z 0.48, hip marker 0.08 above it; `Swivel` turns |

| Display | Size (w x d x h) | Markers |
|---|---|---|
| Shelf | 0.9 x 0.25 x 0.08, wall | `Slot_01`..`03` |
| Pedestal | 0.4 across x 0.9 | `Slot_01`, `Lamp_01` |
| Floating stasis display | 0.5 x 0.5 x 1.6 | `Slot_01` at z 1.2, `Ring_Hold` turns, `Lamp_01` |
| Wall hooks | 0.9 x 0.12 x 0.10 | `Slot_01`..`04` |
| Magnet wall | 0.9 x 0.03 x 1.2 | `Slot_01`..`12` |
