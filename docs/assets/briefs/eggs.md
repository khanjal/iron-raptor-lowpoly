# Vehicles to hide in a city

Two easter eggs for an office game whose windows look out on a city: one for the neon future, one for today. Each should make somebody who happens to look up think "was that...?", and then be gone.

## Rules

- **Winks, not copies.** They belong to a *kind* of film vehicle (a car that travels in time, an old ambulance turned into a work van). Shape, colors and gear are our own; no names, badges, symbols, number plates or colors of a film's car. What is deliberately different is listed per model.
- At most 3,500 triangles: there is only ever one of each in view, so there is no far version.
- Front -Y, origin on the ground in the middle. Windows are solid: nothing is behind them.

## Models

Width x height x length in meters.

| Id | What | Size | Triangles | Parts that move |
|---|---|---|---|---|
| `GV_TimeCoupe_01` | Flying coupe: bare metal wedge, upright ring of twelve lamps round the tail like a clock face, two copper-wound drums with lit ends | 2.52 x 2.60 x 4.83 | 1,686 | none |
| `GV_OddAmbulance_01` | Long 1950s ambulance, cream with a green band and low fins; on its roof a listening horn, gauge box, copper tank, ladder, hose reel, telescope and aerial | 2.09 x 2.93 x 6.21 | 3,482 | Wheel_FL/FR/RL/RR |

**Sizes.** The ambulance's 6.2 m is by eye: longer than the 5.46 m sedan of `era-street.md`, as the long cars ambulances were built on were. The coupe is invented; it is as long as that set's flying cars.

**Different on purpose.** Coupe: no gull-wing doors, no slats, no wheels that fold, no known make's nose; the ring is ours. Ambulance: not white with red fins, amber lamps and not blue, one pair of head lamps, no symbol on the doors, and the gear is for listening and looking.

## How they work

- The coupe's trails of light are the game's: they start at the ends of the two drums (x +-0.44, y 2.60, z 1.16 in Blender). It stands on skids, so put it in the air by raising the model.
- The ambulance's wheels turn about x. Its green band is the paintable part.
- No seats, slots or light markers: nobody gets in.

## Looked at

Low-poly references were not searched for; the style follows the street vehicles of `era-street.md`, whose shapes (`era_shapes.py`) both use. Not opened in a game engine other than three.js.
