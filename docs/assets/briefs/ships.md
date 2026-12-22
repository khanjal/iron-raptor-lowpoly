# Ships: brief for the import from the game

Status: this is an **import**, not a new design. These ships and their interior set were designed for the game `khanjal/alien-investigation`; the generator scripts were already in this repo (`ships.py`, `ship_hulls.py`, `ship_props.py`, `terminals.py`, `ufo.py`, `vehicles.py`) but only Scout and Dart were in the asset browser. Nothing here depends on a real-world object, so there are no real sizes to check; sizes are the game's (1 unit = 1 m, front -Y, origin on the ground; the flying craft hover above their origin, as Scout and Dart do). Design notes: `docs/from-game/art/ship-varieties.md`, `terminal-notes.md`.

## Not built here
Boats (canoe, rowboat, boat on trailer, kayak): the game's catalogue lists them as `missing`; no generator exists for them. They need a real brief (canoe about 4.9 m, 0.8 m beam; 14 ft aluminium rowboat about 4.3 m; kayak 2.7-3.7 m) and are left for a later change. The alien tech parts (power cell, hull panel, engine coil...) are `ships.py` groups `parts`, `tools`, `debris` and belong to the alien-tech import.

## Added
| Group | Models | Recognisable features |
|---|---|---|
| Small craft (`ships.py`) | Cigar, Triangle, Escape pod, Probe drone, Drop ship, Agency craft, Mothership | each one silhouette: long cylinder, flat black triangle with corner lights, capsule, floating sphere, boxy lander, dark wedge, huge carrier |
| Abduction UFO (`ufo.py`) | small saucer | dark belly with emitter, pale hull, glass dome, cyan band, six belly lamps |
| Hulls | Crashed saucer (`vehicles.py`), Egg, Freighter (`ship_hulls.py`) | walkable shell, doorway, ramp part (`ShipRamp`), legs as parts on egg and freighter |
| Interior set (`ship_props.py`) | lockers, stasis pod, jars, cable run, holo table, couch, tool rack, sample rack, helm, nav screen, radar post, crates, drums, bunk, mess table | the four interior types: lab, bridge, cargo, quarters |
| Terminals (`terminals.py`) | console, bank terminal (green), launch terminal (red) | |

Colours are palette names inside the scripts. Hull themes (egg gold, freighter amber) are different models in the game, not paints, so no paint entries are added.

**Hinges.** Every ramp, canopy, lid and locker door has barrels on its pivot, the body's beside the door's, 0.8 mm apart; posed at 21 steps with no face crossing.

**Paint parts** are named for what they colour (`art/data/part_names.json`); chairs and benches share one swatch (`leather_brown`, "Seats").

## Redraw (2026-12-21): from scratch, same ids, sizes, origins and facing

Every ship, ship part, tool, piece of debris, interior piece and terminal was drawn again. Shared code: `ship_kit.py` (solids, doors, legs, rooms, cockpits), `ship_fittings.py` (seats, stations, bunks, crates, tubes, lockers), `ship_engines.py` (named engine parts). All designs are generic.

**Recognisable at a glance.** Scout: pod on four splayed legs over an antigravity ring. Dart: needle, forward-swept wings. Cigar: spindle with three lit collars. Triangle: black wedge with three corner drives. Escape pod: banded capsule with a rocket on its back. Probe: one great lens and two paddles. Drop ship: bubble cab and four ducted fans. Agency craft: black stingray. Mothership: disc with six pods and a tower. UFO: claw with a clear dome. Crashed saucer: tipped disc in its furrow. Egg: halo ring. Freighter: outrigger hulls, containers, two drums. Parts: caged power cell, curved plate with porthole, clawed crystal, wound coil, open bell, capsule tank, dish on tripod, mast and dish, banded yellow recorder, ring arc, jointed leg, wedge console, caged lamp, clear jar, clear pod, pistol welder, pronged reader, violet box, torn plates, cable loops, ragged burn.

**Seats.** Nothing else in the project marked sitting places, so ships start the convention: slots `Seat_1` (pilot), `Seat_2` ... front to back, then left (+X) to right; position = the hip point on the cushion. A slot carries no direction; each seat faces its console or walkway (the yaw is in the generator). `GP_Farmer_01` in the Sit clip was seated on every one with 2 cm clear. Seats per model: GV_CrashedShip_01 2, GV_ShipEgg_01 8, GV_ShipFreighter_01 6, GV_ShipHelm_01 1, GV_ShipMess_01 2, SH_AbductionUfo_01 2, SH_Cigar_01 6, SH_Dart_01 1, SH_DropShip_01 8, SH_EscapePod_01 1, SH_MIBCraft_01 1, SH_Mothership_01 10, SH_Scout_01 2, SH_Triangle_01 1.

**Storage.** Empty spaces marked `Cargo_1` ... at the middle of their floor, size = free width x depth x height, metres (in `interactions.json`). Lockers and bays have a door part (`LockerDoor`, `LockerDoor_2`, the Triangle's `CargoLid`). The Dart, agency craft, escape pod and probe drone have no storage: no room behind the seat.

**Engines.** Drop ship: ducted fans. Freighter and agency craft: drum thrusters with nozzle, fuel lines, pump. UFO, scout, mothership, triangle: antigravity rings with coils. Egg, cigar, scout, mothership, UFO: reactor core behind a rail. Crashed saucer: broken drive. Escape pod: rocket. Dart, probe: bell nozzles.

**Hinges.** Every ramp, canopy, lid and locker door has barrels on its pivot and the body's barrels beside them, 0.8 mm apart; posed at 21 steps with no face crossing anything.

**Glass** with something behind it is `clear_glass`. The egg's band of hull windows lies above its ceiling, so it is lamps.

**Paint parts** are named for what they colour (`art/data/part_names.json`); chairs and benches share one swatch (`leather_brown`, "Seats").

**Sizes outside the 10 % rule.** Dart (1.35 to 1.76 m tall) and Triangle (1.35 to 1.88 m): a person cannot sit under a 1.35 m craft, so the canopy rises above the old height.

**No walk-in room:** Dart, Triangle, agency craft (sit-in cockpit with a lifting `Canopy`), probe drone (uncrewed, 2 m across).

### Changes a game must follow

| Model | What | Old | New | Why |
|---|---|---|---|---|
| Crashed saucer, egg, freighter | `ShipRamp` limit and rest | 85 | 97.02 (same pivot 0, -5.95, 0.44) | shut, the door is vertical in its frame; open, its end rests on the ground (a 6 cm lip over the deck) |
| Egg | `ShipLeg_n`, `ShipFoot_n` position | +-4.5, +-4.5 | +-5.2, +-5.2 | at 4.5 the leg wells would open into the room |
| Scout, cigar, escape pod, drop ship, mothership, UFO | part `ShipRamp` | none | pivot and limit in `interactions.json`, exported shut | walk-in room |
| Dart, triangle, agency craft | part `Canopy` | none | hinge along the back edge | way into the cockpit |
| Craft with bays | parts `LockerDoor`, `LockerDoor_2`, `CargoLid` | none | 90 degrees (lid 80) | storage |
| Craft with seats or storage | slots `Seat_n`, `Cargo_n` | none | see above | sitting and storage |
