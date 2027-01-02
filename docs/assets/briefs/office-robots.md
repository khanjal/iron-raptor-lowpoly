# Office robots (`GP_Robot_`)

Three robots for a person to be: characters for a player, on the skeleton of the people, so that every clip, every thing held and every worn accessory (`worn.md`) fits them. Own designs, one for each office era (`office-eras.md`); none is modelled on a robot from a film, a game or a maker. Script: `art/scripts/office_robots.py`; list and colors: `tools/catalog_robots.py`.

What they are drawn from is general: pressed-tin toy robots and enamelled kitchen stoves of the 1950s (box head, lamp eyes, dial panel, ribbed rubber joints); the pale shells over dark joints, and the screen for a face, of today's service robots; and, for the far future, dark plates with lit seams.

## Members

| Robot | Height | With what stands on its head | Recognised by |
| --- | --- | --- | --- |
| `GP_Robot_Tin_01` | 1.80 m | 1.91 m | box head with a lid, two lamp eyes in rims, a loudspeaker grille, a panel with two dials and three buttons, a wind-up hub on the back, bellows at the neck, waist, arms and thighs, three thick fingers, spring aerial |
| `GP_Robot_Modern_01` | 1.74 m | 1.78 m | rounded head whose front is one dark screen with two round eyes and a smile, a light on the chest, a flat pack on the back, a carrying handle on the head |
| `GP_Robot_Neon_01` | 1.82 m | 1.87 m | wedge helmet with one lit band, six-sided plates, lit seams on chest, neck, spine, shins and soles, bare waist with two struts, two swept blades |

## Parts

Left and right are mirrored. Each part follows one bone and keeps its shape. No part is loose at rest or in a clip (`tests/test_robots.py`).

| Part | Bone | Touches |
| --- | --- | --- |
| Pelvis | `pelvis` | the waist and both hip balls, which sit inside it |
| Waist (bellows or a dark core) | `pelvis`, `spine_01`, `spine_03`, blended along its height | goes 1 to 3 cm into the pelvis and the chest |
| Chest, with what is on it | `spine_03` | waist, neck, shoulder balls |
| Neck | `spine_03`, `neck_01`, `Head`, blended | chest and head |
| Head, mouth, ear pieces | `Head` | neck |
| Eyes | `Eye_L`, `Eye_R` | the face; at a person's distance apart, so that glasses fit |
| Ball, sleeve or plate of each limb | the bone it lies along | the ball of the next joint, which both sides overlap |
| Fingers, three links each, and a thumb | the people's finger bones; the tin robot's three use index, middle and little finger | the palm and the link before |
| Foot on a sole | `foot`, `ball`; the ring at the toe's joint is shared | the ankle's ball |
| Crest (aerial, handle, blades) | `Head`, a mesh of its own | the crown |

Origin between the feet on the floor, facing -Y in Blender and +Z in the GLB. At most 5,500 triangles each (a dressed person of the wardrobe may have 4,700).

## For a game

- Clips: `Idle`, `Walk`, `Sit`, the ones of the wardrobe bodies. Others can be added in `tools/catalog_robots.py`, as the skeleton is the same.
- The node `<id>_Crest` is an option of its own. Hide it under a hat.
- `art/data/wear_points.json` has every wear point of all three. Their hat line is lower than a person's, as there is no hair, and glasses rest as far forward as their lamps.
- Six paint parts each, none of which shares a swatch with another. The lights use `glow_` swatches that nothing else on the robot uses, so an engine can make only those shine: `Eyes` on the tin robot, `Lights` on the modern one (eyes, smile and the light on its chest), `Seams` and `Visor` on the neon one. The neon robot's two eyes behind the visor are `glow_white` and no paint part, so a white visor hides them.
- An eye patch does not suit them: the ends of its cord are made to be hidden by hair.
