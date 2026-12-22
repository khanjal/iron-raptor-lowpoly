# Alien ships: brief

Status: **design, not built**. Rough blockouts (proportions and main colors only) exist outside the repository; finished models follow the owner's approval.

Two ships for each of the eleven races: a small craft (one or two pilots) and a larger ship with rooms, 22 in all. Original designs only: nothing recognizable from films, games or series. The shape language of each race is the one its alien devices use (`alien-devices.md`); the bodies and sizes are in `aliens.md`.

## A ship starts from what it does (owner, 2026-12-22)

The race shows in **how** a ship is made (joints, surfaces, materials, how it opens, how it is lit), never as a portrait: no faces, eyes, robes, claws, jaws, tails or walking legs taken from a body. Every ship has, each as something you can point at and name:

1. lift or drive, and where its energy comes from;
2. a bridge or cockpit with a view forward and down;
3. a hatch and a ramp;
4. landing gear that carries the weight and folds somewhere real;
5. crew space (large ships: the shared envelope);
6. cargo or specimen space;
7. sensors;
8. the beam's place, with a free view downward;
9. heat or exhaust;
10. hull breaks where plates or sections meet.

The race sections below describe the **first blockouts**, drawn before this rule; several are portraits of a body and will be redrawn under it, the Grey first (three shuttle ideas: ring lifter, pod carrier, lens and spine).

## Large ships are shuttles for four

Each crew has a home ship that stays in space (its own plan later) and lands in the large ship with four on board. It needs: clear height 2.2 m, or the race's height + 0.3 m if more; a door at least 1.2 m wide (the race's width + 0.4 m if more); a ramp under 40 degrees; room for four, a bank for finds and a launch panel. Small craft stay one- or two-seaters.

First blockouts, measured (clear = tallest free height inside the outer shell less 0.15 m walls; ramps and doors read from the blockout):

| Hull | Needs (clear, door) | As drawn | What would change |
|---|---|---|---|
| Grey Strand | 2.2, 1.2 | no: ramp 42 degrees, stem corridor 1.7 m | longer ramp (37), stem 2.6 m across, larger rear egg |
| Nordic Harp | 2.41, 1.26 | no: 2.33 clear | hull 0.3 m deeper |
| Reptilian Bastion | 2.31, 1.2 | yes | |
| Insectoid Brood | 2.76, 1.21 | height and ramp yes; room short for four and a bank | longer thorax |
| Energy Comet | 2.3, 2.4 | no: chamber too short, no deck or ramp | larger chamber, a deck and a short ramp |
| Crawler Den | 2.2, 2.45 | no: 2.16 clear | segments 0.4 m taller |
| Synthetic Ox | 2.24, 2.3 | no: ramp 1.8 m wide | ramp 2.4 m, body a little longer |
| Signal Array | 2.28, 1.9 | no: pod far too small, no ramp | pod about 5.4 x 8 x 4.8 m, a ramp |
| Watcher Vigil | 3.29, 1.7 | no: door 1.2 m | door 1.7 m; the lift disc is the way up |
| Phase Hook | 2.25, 2.0 | no: 1.6 clear | thicker slices, wider opening |
| Shadow Crown | 2.37, 1.26 | no: 2.21 clear | hull 0.2 m taller |

## Shared inner envelope (hulls and interiors can be swapped)

Players may put one race's interior into another race's hull, so the shuttles share one inner box. One size class:

| What | Size (m) | Place |
|---|---|---|
| Clear room | 6.0 long x 3.2 wide x 2.8 high | hidden inside the hull; flat floor |
| Front window | 2.0 wide x 1.2 high | centered on the front wall, sill 1.0 |
| Side windows | two a side, 1.0 x 0.7 | sill 1.2, centers 1.0 and 2.4 from the front |
| Door | 2.4 wide x 2.6 high | centered in the rear wall |
| Ramp | 2.4 wide, at most 35 degrees | hinged at the door sill |

A window place may sit behind the race's own glass shape. **Races that fit:** all up to 2.46 m (Insectoid 2.76 with headroom). **Watchers do not** (they need 3.3): either their interiors stay in their own hulls, or a second, taller class. Four Crawlers (2.0 x 2.85 each) fit only as two tiers of resting ledges. Door and window places are not yet checked against the hulls, and the first blockouts' ramps are mostly elsewhere.

Does the clear room, with 0.15 m walls, fit each first blockout? (Measured on the closed parts; "scaled" scales the whole hull, which also raises its floor and lengthens its ramp.)

| Hull | Result |
|---|---|
| Reptilian Bastion, Watcher Vigil | fits as drawn |
| Nordic Harp, Energy Comet, Synthetic Ox | fits scaled x1.3 |
| Grey Strand, Insectoid Brood | fits scaled x1.4 |
| Shadow Crown | fits scaled x1.5 |
| Crawler Den | needs x1.85: new shape |
| Signal Array, Phase Hook | no fit even at x2: new shape |

## Existing ships: who flies them

They keep their ids and looks. The new ships are drawn so none of these is doubled.

| Ship | Suits | Why, and what it leaves open |
|---|---|---|
| SH_AbductionUfo_01, SH_Scout_01, SH_Lander_01, SH_Mothership_01, SH_Cigar_01 | Grey | pale saucers and a spindle: the Grey already have saucers from scout to carrier, so their new ships are **not** discs |
| SH_ProbeDrone_01 | Grey | uncrewed eye |
| GV_ShipEgg_01 | Nordic (their transport for guests) | upright seats for people-shaped riders |
| SH_Dart_01, SH_DropShip_01, GV_ShipFreighter_01 | none (people and people-shaped races) | human layouts: stick, chairs, ladders |
| SH_Triangle_01, SH_MIBCraft_01 | none (agency) | flat black wedges: the Shadow ships therefore use upright panes and splinters |
| SH_EscapePod_01 | any | |

## Rules for all

- Front -Y, origin on the floor, meters, palette names only, standing on their own legs or keel (the flyers hover above the origin in a game).
- Sizes come from the pilot (GLB height; width and depth where they rule): **door** clear = pilot height + 0.25 and width + 0.4; **ceiling** = pilot height + 0.3 (a Crawler's: 1.2; a Phase Entity or Energy Being floats, so + 0.5); a small craft's cabin holds the pilot in its working posture with 0.1 m clear.
- Triangles: small craft 3,000-5,000, large ship 7,000-12,000.
- Nothing floats: the living races may hover, their ships are joined (spines, pins, struts).
- Glass (`clear_*`) only where something is behind it; every pilot sees out.
- Moving parts are separate, with hinge or slide, named `ShipRamp`, `Canopy`, `ShipLeg_n`, `LockerDoor`, `CargoLid` as the existing ships use them; each is checked shut, open and in its first tenth. Where it stows is given per ship.
- Slots: `Seat_n` marks the **pilot's station** even where there is no seat (perch, cradle, hover point); `Cargo_n` marks storage.
- Engines are named parts you can point at, as in `ship_engines.py`: emitter, feed line, pump or sac, coil or ring, nozzle.
- Every race also gets a **Dead** preset (lights out: `glow_*` to `alien_dark`).

## Sizes (long x wide x high, m)

| Race (pilot) | Small craft | Large ship |
|---|---|---|
| Grey (1.40) | SH_Grey_Seed_01: 2.7 x 2.8 x 3.4 | SH_Grey_Strand_01: 15.8 x 6.7 x 5.7 |
| Nordic (2.11) | SH_Nordic_Swan_01: 8.2 x 5.8 x 4.8 | SH_Nordic_Harp_01: 20.6 x 11.2 x 9.5 |
| Reptilian (2.01, 1.29 deep with tail) | SH_Reptilian_Fang_01: 9.8 x 5.3 x 3.4 | SH_Reptilian_Bastion_01: 20.2 x 14.5 x 9.3 |
| Insectoid (2.46; crouched 1.28) | SH_Insectoid_Skipper_01: 6.5 x 6.7 x 3.9 | SH_Insectoid_Brood_01: 20.6 x 12.1 x 11.1 |
| Energy Being (2.0, 2.0 wide) | SH_EnergyBeing_Wick_01: 3.1 x 3.5 x 6.2 | SH_EnergyBeing_Comet_01: 20.5 x 6.0 x 7.2 |
| Crawler (0.88 high, 2.0 x 2.85) | SH_Crawler_Skitter_01: 6.8 x 5.8 x 2.3 | SH_Crawler_Den_01: 20.7 x 10.9 x 6.3 |
| Synthetic Biologic (1.94, 1.9 wide) | SH_SyntheticBiologic_Gland_01: 7.1 x 5.6 x 5.5 | SH_SyntheticBiologic_Ox_01: 16.8 x 11.6 x 11.1 |
| Signal Intelligence (1.98, 1.5 wide) | SH_SignalIntelligence_Gyro_01: 2.6 x 5.7 x 6.8 | SH_SignalIntelligence_Array_01: 20.7 x 9.7 x 10.0 |
| Watcher (2.99, 1.29 wide) | SH_Watcher_Lantern_01: 3.4 x 3.6 x 6.6 | SH_Watcher_Vigil_01: 22.1 x 6.0 x 14.9 |
| Phase Entity (1.95, 1.6 wide, 0.5 deep) | SH_PhaseEntity_Slip_01: 11.6 x 5.8 x 3.3 | SH_PhaseEntity_Hook_01: 11.7 x 5.0 x 12.1 |
| Shadow (2.07) | SH_Shadow_Thorn_01: 11.0 x 4.0 x 4.8 | SH_Shadow_Crown_01: 12.4 x 6.1 x 12.8 |

## Grey: smooth eggs on three thin legs

Colors `alien_grey`, `siding_grey`, `black`, `glow_green`. Presets: Survey (as listed), Pearl (`porcelain` hull, `glow_cyan`), Dusk (`grey_suit` hull, `alien_violet` lights). A Grey controls by laying a palm on a pad and reads a black almond screen.

**SH_Grey_Seed_01**: an upright egg standing on three stilts.
- Features: black almond window; green waist seam; three thin legs with round feet; belly emitter cup.
- Flies: rises straight up and drifts, always upright. One pilot, reclined in an egg couch facing the window, a palm pad on each side.
- Boards: the lower front of the egg swings down as a short curved step-ramp (hinge at its bottom edge; shut, flush with the shell). Legs fold up into three seams.
- Glass: the window, couch and pads behind it. Engine: belly emitter cup on a coil ring, fed by a capsule reactor under the couch.

**SH_Grey_Strand_01**: two eggs, a big one and a small one, joined by a straight stem.
- Features: front egg with a wide black brow; green equator ring; see-through bead on the stem; rear drive ring; three legs.
- Flies: glides level, big end first. Two pilots at palm consoles, egg couches.
- Boards: a narrow ramp from under the front egg (hinge at its aft edge, stows flush in the belly).
- Rooms: front egg is bridge and examination room (table, sample eggs on a rack); the stem is a corridor 2.0 m across (bead: plant culture in a window); rear egg is sleeping eggs (`GV`-style pods, three) and the reactor behind a rail.
- Engines: rear ring with nozzle cup; reactor, two feed lines.

## Nordic: paired sweeping curves

Colors `enamel_white`, `alien_gold`, `siding_blue`, `glow_white`, `glow_cyan`, `clear_tint`. Presets: Dawn (as listed), Sea (`tile_blue` hull, `metal_galv` trim), Amber (`cream` hull, `copper` trim, `glow_amber`). A Nordic flies by drawing fingers across strings of light.

**SH_Nordic_Swan_01**: a slim leaf of a hull with two sails that curl up from the stern like a lyre.
- Features: paired curled sails with a gold edge; drop of light between them; low leaf canopy; two swept side vanes; three gold legs.
- Flies: banks and soars nose first. One pilot, half reclined on a leaf couch, a string harp across the lap.
- Boards: canopy lifts from its aft edge (clear of the sails); the pilot steps over the low side by a folding step that stows in the hull. Vanes are fixed.
- Engines: the drop of light (emitter) on a prong between the sails, two conduits along the sail roots, two slot nozzles under the stern.

**SH_Nordic_Harp_01**: a long boat under two great arches with a light hung between them.
- Features: two gold arches bow to stern; light strings from arch to deck; hung light globe; see-through foredeck dome; hull portholes; four legs.
- Flies: sails level and unhurried. Two pilots standing at a harp console.
- Boards: a gold gangway from under the bow (stows in a slot in the keel).
- Rooms: bridge under the dome (harp console), healing room (two leaf beds under arches), hall with a table and leaf lamps, engine room aft under the globe's mast.
- Engines: the globe and strings are the collector; two drum coils below deck; paired stern nozzles.

## Reptilian: stepped wedges with fangs and wide feet

Colors `leaf_dark`, `alien_gold`, `rust_dark`, `horn_cream`, `glow_amber`, `glow_red`, `clear_brown`. Presets: Jungle (as listed), Desert (`tan` hull, `rust` fins), Iron (`metal_dark` hull, `barn_red`, `glow_red`). A Reptilian straddles a saddle with a slot behind for the tail and drives two heavy levers.

**SH_Reptilian_Fang_01**: an open jaw with a finned tail.
- Features: long upper snout and jutting lower jaw with fangs; amber eye lamps; throat cockpit; tail with three fins; four crouched, wide-footed legs; side thruster blocks.
- Flies: lunges forward, pitches hard. One pilot in the throat saddle, looking out between the jaws.
- Boards: the lower jaw drops (hinge at the throat) until its tip touches the floor and is the ramp, ridged inside. The fangs on it ride down with it.
- Glass: throat screen with saddle and levers behind. Engines: two side blocks, each a ribbed drum, fuel line and slot nozzle.

**SH_Reptilian_Bastion_01**: a four-step pyramid on heavy feet with two tusks.
- Features: stepped tiers; two tusks beside the door and two on the crown; side scale fins; twin rear drums; wide clawed feet.
- Flies: slow, heavy, level. Two pilots, one behind and above the other.
- Boards: a stepped ramp from the front doorway (folds up into the doorway as its door; the tusks stand outside its sweep).
- Rooms: ground tier war room (wedge map table, weapon racks) and egg warmer, second tier bunks on warm stones, third tier bridge behind a slit window.
- Engines: two drum thrusters with nozzles, pumps, heat fins; a furnace core behind a rail.

## Insectoid: humped plates, knees above the body

Colors `beetle_green`, `leaf_dark`, `horn_cream`, `glow_amber`, `clear_brown`. Presets: Green (as listed), Rust shell (`rust` plates, `rust_dark` legs), Midnight (`navy` plates, `alien_dark` legs). An Insectoid kneels in a cradle with its chest on a rest and presses six-sided cells with its foreclaws; no chairs anywhere.

**SH_Insectoid_Skipper_01**: a round beetle held between four high, sharp knees.
- Features: banded shell; amber compound-eye window; mandibles; four jointed legs; twin amber sacs aft.
- Flies: springs from its legs, then hovers with the knees swinging back. One pilot kneeling.
- Boards: the belly plate drops at its front edge as a ridged tongue, at 20 degrees or less with cross ridges for claw feet; the pilot walks up crouched (1.28 m). The legs stand outside its path.
- Engines: two resin sacs (fuel) with ribbed lines into a comb-shaped exhaust.

**SH_Insectoid_Brood_01**: three shell humps on six legs with a tail curled over the back.
- Features: three plated domes; curled stinger tail; six kneed legs; comb window on the back; amber head.
- Flies: heavy hover, tail trimming. Two pilots kneeling in the head.
- Boards: long ridged ramp from under the thorax, stows as the belly plate.
- Rooms (openings at each waist 1.4 x 2.7 m): head bridge (cell console), thorax hive (rows of six-sided sleeping cells), abdomen nursery (egg cradles, resin jars) and engine sacs.
- Engines: the tail is the emitter; three sacs, ribbed lines, a ringed pump.

## Energy Being: crystals and open ribs round a held light

Colors `paint_white`, `metal_galv`, `glow_cyan`, `glow_white`, `clear_cyan`. Presets: Cyan (as listed), Sun (`glow_amber`, `alien_gold` ribs, `clear_brown`), Rose (`glow_violet`, `clear_violet`). No seat, no door, no floor: a Being hangs in the light and the ship answers where it leans; crystals brighten to show it.

**SH_EnergyBeing_Wick_01**: three flame-shaped ribs rising open round a light.
- Features: three uneven forked ribs; crystal tips; crystal foot; see-through shell round the pilot.
- Flies: rises like a flame, leaning the way it goes. The pilot is the core (the blockout's bright ball stands for them).
- Boards: drifts in between the ribs; nothing to open for the Being. For a game, the shell is a separate part `Field` that can be hidden.
- Engines: the foot crystal (emitter), light lines up each rib, tip crystals as vents.

**SH_EnergyBeing_Comet_01**: a long crystal spear inside flame ribs that stream back into a forked tail.
- Features: double-pointed spindle; swept rib pairs; see-through chamber; three fading tails; keel crystal.
- Flies: streaks point first, tails flickering. Two Beings hover at the front of the chamber.
- Boards: between the ribs, through the chamber shell (`Field`).
- Rooms: one open chamber 5 m across round the spindle: helm point forward, a nest of small resting crystals, a store of light vessels aft. Ledges on the ribs, no floor.
- Engines: spindle (core), rib conduits, three tail vents.

## Crawler: low slabs, cocked elbows, spines

Colors `alien_dark`, `fur_grey`, `horn_cream`, `glow_red`, `clear_brown`. Presets: Night (as listed), Cave (`rock` hull, `dead_wood` limbs), Blood (`rust_dark` hull, `glow_amber` eyes). A Crawler lies belly down on a padded sled, hands flat in two finger grooves; it never sits.

**SH_Crawler_Skitter_01**: a flat blade of a body slung between four high cocked elbows.
- Features: spine row; two red eyes; low blister window; four elbowed legs with three claws each.
- Flies: skims just above the ground, elbows raked back. One pilot prone, chin under the blister.
- Boards: the tail underside drops as a flat ramp of 15 degrees or less with claw ridges; the pilot crawls in (cabin 2.4 wide, 1.1 high).
- Engines: two slot thrusters under the tail either side of the ramp, ribbed gill vents along the flanks.

**SH_Crawler_Den_01**: a long flat centipede of segments behind a wide hammer head and a raised neck shield.
- Features: hammer head with teeth; spined head shield; eight short legs; spine ridge; stinger tail; twin low windows.
- Flies: crawls the air, segments level. Two pilots prone side by side in the head.
- Boards: rear ramp under the tail (stows as the tail's floor).
- Rooms (1.2 m high): head bridge (floor console), sleeping nest (ribbed brood pods), trap and prey store, engine segment.
- Engines: gill vents on each segment, two thrusters aft, a red core under a floor grating.

## Synthetic Biologic: lopsided sacs, muscle strands, bone

Colors `barn_red`, `cloth_red`, `horn_cream`, `pink`, `glow_green`, `clear_green`. Presets: Red (as listed), Pale (`skin_pale` and `pink` tissue), Bruise (`grape_purple` tissue). The pilot leans into a harness of strands that wraps it and steers by pulling. Clean smooth shapes, nothing gory.

**SH_SyntheticBiologic_Gland_01**: a fat sac with a smaller pod grown on one side and a curled siphon.
- Features: unequal twin lobes; bone hoops; arched feeding tube; single side nozzle; curled siphon; three unmatched bone legs.
- Flies: lurches and squirts, always a little tilted. One pilot in the small lobe.
- Boards: the lobe's front splits into two lips that part sideways (hinged at the sides), sill 0.4 m with a bone step.
- Glass: green membrane with the harness behind. Engines: the big sac (bellows), tube, bone-ringed nozzle.

**SH_SyntheticBiologic_Ox_01**: enormous high shoulders resting on one giant fist, the body sloping down to a dragging tail.
- Features: huge hooped bulk; fist-shaped drive on one arm only; small low head; bone braces; pink muscle cables.
- Flies: hauls itself up, the fist leading. Two pilots in the head.
- Boards: a tongue ramp from the belly (stows curled up inside).
- Rooms: head bridge (nerve console), healing sacs, growth vat room, heart pump in the shoulders behind a rail.
- Engines: the fist (main nozzle, green), pump, three fat tubes.

## Signal Intelligence: rings round a dot, masts, blades

Colors `metal_dark`, `metal_galv`, `glow_amber`, `clear_tint`. Presets: Steel (as listed), Brass (`alien_gold` rings, `copper`), White (`enamel_white` rings, `glow_cyan`). No seat or hands: the pilot takes the place at the center and tunes the rings by turning them.

**SH_SignalIntelligence_Gyro_01**: two upright rings round a dot, with antennae, on a three-blade foot.
- Features: outer and inner ring; cross axle; two masts; four loose-looking blades on thin spokes; blade foot.
- Flies: rings turn to face the way it goes; moves any direction without tilting. The pilot is the dot.
- Boards: the inner ring turns flat (pins on the axle) to let it in. Blade foot folds under.
- Engines: the two rings (coils) with amber feed points, the eye as emitter.

**SH_SignalIntelligence_Array_01**: a long boom through three shrinking rings, like a huge aerial.
- Features: boom; three rings on spokes; eye at the nose; see-through pod; cross bars aft; three legs.
- Flies: points at where it listens, then slides there. Two Intelligences: one in the pod, one at the nose.
- Boards: the lower half of the pod shell opens down (hinged); a game gets a thin ladder that slides from the boom.
- Rooms: the pod is the listening room (rings of screens; the boom stops at its walls); a memory core and a relay locker inside the boom's thick root.
- Engines: ring coils, boom conduit, rod vanes aft.

## Watcher: pleated robes, a crescent and one great eye

Colors `navy`, `alien_gold`, `horn_cream`, `paint_yellow`, `black`. Presets: Night (as listed), Wine (`fabric_red` robe), Moss (`roof_green` robe, `copper`). A Watcher stands, never sits, and steers by looking: the great eye turns where its eye turns, from a lectern below.

**SH_Watcher_Lantern_01**: a tall pleated cone with a single great eye and a two-horned collar.
- Features: fluted robe hull; gold hem ring; eye on a neck; tall collar; three small clawed feet.
- Flies: glides upright, hem just clear of the ground. One pilot standing inside the robe (inner width 1.5 m at head height).
- Boards: one pleat panel of the front slides down into the deck; a lift disc 0.6 m up carries the pilot (no steps).
- Glass: a narrow window between two pleats at eye height, the lectern behind. Engine: a gold ring under the hem with a column core behind the pilot's back.

**SH_Watcher_Vigil_01**: a great crescent, horns up, carried by three robed columns, an eye tower in its middle.
- Features: fore-and-aft crescent; three pleated columns; central eye; side eyes; gold hem rings.
- Flies: a stately glide, never banking. Two pilots standing in the crescent below the eye.
- Boards: a door in the central column and a short ramp that stows inside it; a lift disc up the column.
- Rooms (ceiling 3.4 m): crescent bridge (lecterns, watch post), archive of memory drums, a standing-rest hall in the horns, core in the rear column.
- Engines: ring under each hem, a core drum in the columns.

## Phase Entity: slices shifted along a thin spine

Colors `alien_violet`, `grape_purple`, `paint_white`, `glow_violet`, `clear_violet`, `clear_white`. Presets: Violet (as listed), Frost (`clear_cyan`, `tile_blue`), Ember (`barn_red`, `glow_amber`, `clear_brown`). No seat: the pilot hovers in a slice and leans; the other slices follow.

**SH_PhaseEntity_Slip_01**: a row of thin flat plates, each knocked aside, fading to nothing at the back.
- Features: seven slices; bare spine; solid front, see-through rear; one violet eye.
- Flies: flickers forward, slices sliding after one another. One pilot in the middle slice (deepened to 0.9 m).
- Boards: passes through; for a game the middle slice's side slides out (`slide`).
- Engines: the spine (conduit) with a lit node in each slice; the rear slices are the wake.

**SH_PhaseEntity_Hook_01**: a tall hook of slices on a curved spine, open in front.
- Features: thirteen shifted slices; curved spine; solid foot fading to white tip; two eyes; landing blade.
- Flies: swings round its own hollow and reappears ahead. Two pilots at the foot.
- Boards: a thin flat ramp to the foot slice (slides out of it).
- Rooms: foot bridge (slice table), then slice rooms up the back (cargo cage, rest slice), each entered along the spine.
- Engines: spine conduit, a dark crystal caged in the topmost solid slice.

## Shadow: splinters and broken mirror, one white slit

Colors `shadow`, `black`, `alien_dark`, `glow_white`. Presets: Void (as listed), Ash (`grey_suit` panes), Deep (`navy` panes, `glow_violet` slit). A Shadow stands in a niche, leaning back, hands on two shards; it watches through the slit.

**SH_Shadow_Thorn_01**: one long splinter with flat shards swept back.
- Features: needle prow; three swept panes of unequal length; white slit; three straight blade struts.
- Flies: silent, darts point first. One pilot.
- Boards: a top plate tilts up and aside (hinged along one edge) over the niche; a blade step stows flush.
- Glass: the slit (lit, with the pilot behind). Engines: no nozzles: dark core behind the niche, veins of light into the pane roots.

**SH_Shadow_Crown_01**: a low black hull carrying a tall stand of broken mirror.
- Features: four jagged panes of unequal height with bright reflections; slit; four blade struts; narrow ramp.
- Flies: drifts upright, panes turning edge-on to vanish. Two pilots in niches side by side.
- Boards: a narrow ramp from the front of the belly (stows as the belly plate).
- Rooms: slit bridge (broken-mirror console), rest coffins standing along the walls, a lantern store, core chamber under the tallest pane.
- Engines: the panes (vanes) fed by a caged black core.
