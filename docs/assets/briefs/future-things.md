# Things of a neon future for a desk, a wall or a hand

For an office floor in the style of a neon future: dark cases, thin lines of light, see-through panes. First use: an office game, seen from half a metre to five metres. What people wear with them is in `worn.md` ("The neon future").

Already in the library and not repeated: `GO_Workstation_Future_01`, the neon signs, `GD_Tablet_Holo_01`, hexagon light panels, the neon robot, the noodle stand, the street and its traffic.

## Limits

At most 1,600 triangles; origin on the floor under the middle (the porthole: the middle of its back); front to -Y, where the user is; palette materials only; no maker's marks and no readable writing. Light is a `glow_` swatch, so a viewer that lights those up does so here too. Sizes are estimates by eye: most of these things do not exist.

## Parts, and what each is fixed to

| Model | Size, w x d x h in mm | Recognized by | Parts |
|---|---|---|---|
| `GO_HoloGlobe_01` | 183 x 183 x 259 | the continents in squares of light | round projector foot, a cone of light; `Globe` (spins about Z): see-through ball, three circles of longitude, three of latitude, land in squares of 10 degrees |
| `GD_HoloKoi_01` | 236 x 236 x 115 | two bent fish in white, amber and red | dish with a see-through surface and three ripples; `Koi` (spins about Z): two fish nose to tail at two heights |
| `GO_HoloKeys_01` | 335 x 186 x 30 | keys of light flat on the desk | small projector at the back; 35 keys 1.4 mm high |
| `GO_ClearScreen_01` | 446 x 100 x 303 | charts on a pane you see through | lit foot, pane in a thin frame; ring, bars, line and rows on its front |
| `GO_TubeClock_01` | 300 x 84 x 144 | wire digits in glass tubes | walnut block, four tubes in brass rings, a digit in each (10:42), two lit balls between the pairs |
| `GD_PlasmaGlobe_01` | 173 x 173 x 226 | lightning from a core to the glass | foot, glass ball, stem and core, seven forked bolts |
| `GO_DataCrystals_01` | 180 x 72 x 148 | three pointed crystals with a lit core | rack with three lamps, three crystals, the middle one raised |
| `GD_HelperBot_01` | 159 x 117 x 242 | a screen for a face, one ball to roll on | ball, round body with a stripe and a lamp; `Head` (hinge about Z, 35 degrees): case, screen with a face in its surface, ears, antenna; two arms, a pencil in the left hand |
| `GD_HoverBonsai_01` | 174 x 160 x 240 | the gap under the bowl | wooden foot with a lit ring; `Bowl` (spins about Z): bowl, moss, stone, trunk, three pads of leaves |
| `GD_TinyCity_01` | 160 x 160 x 162 | towers with lit floors in a glass box | base, two streets, eight towers, two signs, a beacon, glass between four posts |
| `GD_SpacePorthole_01` | 450 x 49 x 450 | a ringed planet in a bolted rim | rim, ten bolts, screen with planet, moon and stars in its surface; the planet's ring lies on it |
| `FD_NoodleBowl_01` | 281 x 179 x 108 | noodles, egg, swirl, seaweed, chopsticks | hollow bowl, broth, seven loops of noodle, half an egg, fish cake with a swirl in its surface, two sheets of seaweed, greens, two chopsticks on the rim |
| `FD_GlowDrink_01` | 94 x 74 x 177 | three bands of light, a lemon slice | eight-sided glass, drink, ice, lemon on the rim, straw |
| `GD_Umbrella_Clear_01` | 890 x 890 x 920 | a clear dome, a shaft of light | grip with a lit ring, shaft, eight ribs and stretchers, dome with a lit edge |
| `GD_Umbrella_Clear_02` | 85 x 84 x 910 | the same one closed | stands on its tip, grip up |

Parts that hang in the air on purpose: the globe, the koi and the bonsai's bowl (`LIGHT` and `FLOATS` in `tests/test_things.py`).

## Where a hand goes

Metres above the floor: drink 0.06, open umbrella 0.06, furled umbrella 0.85. The bowl sits on both hands. In data: `CARRIED` in `tools/catalog_things.py`.

## Choices and limits

- The clock does not run; the screen's charts and the porthole's picture stand still.
- The land is a rough map drawn by hand on a 10 degree grid, not from a data set.
- **Not checked:** FBX, another engine, the moving parts in an engine.
