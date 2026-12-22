# Ship interior pieces: trophy case, helm consoles, stations

The trophies are built; the other pieces are a stage 1 concept whose ids are proposals. The pieces are for a co-op alien game: players collect things, bank them and show them on their ship. All sizes are in meters, front is -Y, origin on the floor at the center unless said otherwise. Colors are palette names; no new swatches and no new glass.

Look: an alien crew's prize, not a shop display. Color sections: shell `alien_dark`, trim `alien_gold`, glow `glow_cyan` / `glow_white`, inside `alien_violet`.

## Trophy case

At most 1.0 across. The place of honor on top stays at one height whatever the number of rings; a neck piece fills in for missing rings. Generator: `art/scripts/ship_interior.py` (headless, draws into `out/ship_interior`).

Four styles of the same pieces and markers: royal (gold and violet: `alien_dark`, `alien_gold`, `alien_violet`, `glow_cyan`), clean (`alien_grey`, `alien_dark`, thin gold lips), grown (bone posts `horn_cream`, `alien_violet`, `shadow`, resin gems), salvage (mismatched panels and posts, `metal_dark`, `rust`, `office_grey`, `glow_amber`).

| Piece (proposed id) | Size (w x d x h) | What it is | Markers and parts |
|---|---|---|---|
| Base (`GV_ShipTrophyBase_01`) | 1.00 x 1.00 x 0.38 | claw-footed drum | `Turntable` (turns on Z, full turn), `Counter` (blank field) |
| Ring (`GV_ShipTrophyRing_01`) | 1.00 x 1.00 x 0.45 | 6 niches on round plates, stacks up to 3, rides on the turntable | `Slot_01`..`Slot_06` (radius 0.315, z 0.037), `Lamp_01`..`Lamp_06` |
| Neck (`GV_ShipTrophyNeck_01`, `_02`) | 0.73 across x 0.45 or 0.90 | stands in for 1 or 2 missing rings | turns with the rings |
| Honor top (`GV_ShipTrophyTop_01`) | 1.00 x 1.00 x 0.39 | three horns over a lit disk; static | `Honor` (turns slowly by itself), `Slot_Top` on it, `Lamp_Top`, three horn lamps |
| Tall center (`GV_ShipTrophyCenter_01`) | 0.95 x 0.94 x 1.25 | replaces the rings for one thing up to 1.0 tall, about 0.55 across | `Slot_01` (z 0.10), `Lamp_01` |
| Wall version (`GV_ShipTrophyWall_01`) | 1.00 x 0.32 x 1.05 | 6 niches, center column raised; origin at the mount's center, hung at z 1.30 | `Slot_01`..`06`, `Lamp_01`..`06` |

With three rings `Slot_Top` is at z 1.80, so a 0.40 trophy ends at 2.20 with its middle at 2.00.

Niche room: 0.30 wide and 0.36 tall. The top place takes 0.40 x 0.40.

## Carousel (any number of trophies, no growth)

The ring of niches turns through a closed housing. The game swaps what stands in a niche while it is behind the housing. The stacking rings stay as the look for the first dozens.

| Piece | Size | Notes |
|---|---|---|
| Ring (`GV_ShipCarouselRing_01`) | 0.94 across, pitch 0.456 | 6 niches; `Slot_01`..`06` (radius 0.315), `Lamp_nn` and a blank `Sign_nn` per niche; all turn with the ring; neighbors may counter-turn |
| Housing (`GV_ShipCarouselHousing_01`..`03`) | 190 degrees of the back, 1.0 across | 1 to 3 rings; 2 cm to the ring; a lip at each mouth edge |
| Base and honor top | as above, static | `Counter` on the base |

At least two niches are completely hidden at any turn. A niche counts as hidden when its whole 60 degree sector is inside the housing's arc; swap only then. With six niches, two hidden ones need more than half the circle: 150 degrees would guarantee only one.

## Alternative: upright belt for a wall niche

A paternoster, 0.92 x 0.77 x 2.37. Six shelves (0.78 x 0.24, 0.40 clear above, three things each) rise in front and sink behind a middle panel. Loop radius 0.20, sprocket centers z 0.29 and 1.72, one shelf every 0.686 of travel, window z 0.62 to 1.52. Swap zone: the back run between z 0.57 and 1.43; at least one shelf is in it at any time. Planned markers: `Slot_S1_1`..`Slot_S6_3`, `Lamp_Belt`.

## Example trophies

Built (`art/scripts/ship_trophies.py`). All share a round foot 0.14 across, stay within 0.20 wide above it and 0.36 tall (a niche is 0.30 by 0.36). The rank metal is the `gold` swatch and nothing else uses it, so ranks are paints: bronze `copper`, silver `metal_galv`, gold `gold`, alien `glow_white` (cool, pale).

| Id | Trophy | Size | Triangles (ceiling) | Says |
|---|---|---|---|---|
| `SF_TrophyCow_01` | the library cow, thinned, legs dangling and nose up, 0.17 long, filling an open `clear_green` cone of light that widens downward and stops 3 cm above the foot; the ring it comes from on top | 0.20 x 0.20 x 0.35 | about 1,350 (1,600) | first abduction |
| `SF_TrophyHat_01`, `_02` | a tinfoil hat: kitchen foil pressed over a head, a low dome in crumpled flat facets with a short torn edge and a pinched twist on top, on a plain dark head-and-neck form; `_02` has two bent foil antennae | 0.17 x 0.18 x 0.30 (0.35) | about 670 and 760 (900) | fun |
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

All within 1.60 x 0.80 x 1.08 with the same use point, `Slot_Use` at (0, -0.62, 0). The deck rises from z 0.86 at the front edge to 0.935; controls sit about 0.19 up the deck, screens behind them lean back to z 1.08. Chosen for crew from 1.4 to 2.1 tall (not yet tried with a posed rig).

Styles: clean (`GV_ShipHelm_01`, one seamless body on two flowing legs), grown (`_02`, bone legs that branch into ribs under the deck, resin cells set in the front), salvage (`_03`, patched panels, odd screens, spare switches, cables).

| Part | Purpose | Motion |
|---|---|---|
| `Control_Heading` (palm orb) | heading | spin |
| `Control_Height` (long throttle) | height | hinge X |
| `Control_Power` (red lever) | power | hinge X |
| `Control_Scanner` (dial) | scanner | spin |
| `Control_Gear` (rocker by a three-leg mark) | landing gear | hinge X |
| `Control_Beam` (guarded button) | beam | slide |
| `Screen_Heading`, `Screen_Ship`, `Screen_Scan` | heading; height and gear; scanner | none |
| `Lamp_Strip` | status light | none |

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
