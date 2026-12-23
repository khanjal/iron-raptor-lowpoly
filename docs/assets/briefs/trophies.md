# Trophies for the ship's case

What the alien crew proudly brings home from Earth, or gets for a deed. Status: 12 built (the table at the end); the other ideas are not built. The case, its places and the ranks are in `ship-interior.md`.

## Rules

- **Named within a second by its outline**, by someone who was not told. One object per trophy; the joke is the second look. The tinfoil hat failed here: a tall cone with a bent tip is a wizard's hat.
- A trophy is a thing seen through alien eyes: something ordinary, taken for a treasure.
- Normal place: at most 0.28 wide and 0.36 high, foot 0.14 across, 300 to 1,200 triangles. Tall stand (`SF_TrophyStand<Style>_01`): up to 1.0 high and 0.55 across.
- The rank metal is the `gold` swatch and nothing else on the model uses it: bronze `copper`, silver `metal_galv`, gold `gold`, alien `glow_white`. Every foot has a ring of it, and so has one large part of the trophy where the real colors are not needed to recognize it.
- Front is -Y, origin on the floor at the center. No brands, no characters owned by others.

## Ideas

**Bold** = built. (G) = on the game session's list. Built before: cow in a beam (first cow), foil hat (nobody believed the witness), ear of corn (first farm mission).

Order wished by the game session for the ideas not built yet (the owner has not picked these): first sleeping owl, dog bone, police hat, pitchfork with straw hat, popped fuse, bent fork and the other race busts; then the two-race mask and the TV remote; later more for the school, the diner and the boardwalk. A place not yet earned shows its trophy as a dark shape (one dark material in the game, no extra models), so the outline has to be enough.

### One or more per map

| Trophy | Looks like | For | Known by |
|---|---|---|---|
| Rooster | weather vane rooster on its arrow | first farmhouse mission | tail, comb, arrow |
| **Flamingo** | pink plastic lawn flamingo on two wire legs | the farmhouse or trailer park, nobody woken | S-shaped neck, pink |
| Pitchfork and hat | straw hat hung on a pitchfork stuck in hay | the farmer chased you and lost | the tines |
| **Marshmallow** | campfire of crossed logs, a marshmallow on a stick over it | first campground mission | flames and logs |
| Lantern (G) | camping lantern with a lit glass | camp left in the dark | handle and glass |
| Bear | carved wooden bear holding a fish | every camper collected | round ears, belly |
| **Burger** | a huge burger with an alien flag on its pick | first diner mission | bun, lettuce edge, patty |
| Milkshake | tall glass, cream, cherry, bent straw | the whole diner menu collected | glass and cherry |
| **Globe** | school globe on its stand, a small alien flag stuck in it | first school mission; "claimed" | ball in a tilted arm |
| School bell | hand bell with a wooden grip | out before the bell rang | bell outline |
| Apple | apple with one bite and a worm in a space helmet | best grade at the school | bite and leaf |
| Teddy | teddy bear with a button eye missing | the bedrooms, no child woken | ears and round belly |
| Fish bowl | goldfish in a bowl, looking out | the aquarium, later | bowl and orange fish |
| Carousel horse | horse on a twisted pole | the boardwalk, later | pole through a horse |

### Deeds

| Trophy | Looks like | For | Known by |
|---|---|---|---|
| **Alarm clock** | clock with two bells and a hammer, stopped just before six | home before sunrise | two bells on a round face |
| **Man in black** | hat, dark glasses, collar and tie on a smooth metal head | got away from the men in black | hat brim and glasses |
| Police hat (G) | peaked cap with a plain badge | got away from the police | peak and badge |
| **Whole crew home** | flying saucer with four small heads crowded under its dome | everybody back on board | saucer |
| Dog bone (G) | one big bone with a ribbon tied round it | the dog never barked | bone outline |
| Sleeping owl | owl with both eyes shut on a branch | never seen at all | ear tufts, round body |
| Popped fuse (G) | glass fuse with a black, burst middle | finished in a blackout | tube with metal ends; weak outline |
| Pillow (G) | dented pillow with a night cap on it | everybody still asleep | night cap with bobble |
| Piggy bank | pig with a slot, stuffed with green gems | the bank is full | snout, ears, slot |
| Bent fork (G) | fork twisted into a knot | failed in the first two minutes | tines |
| Plaster cast | a leg in plaster with alien scribbles on it | came home hurt | bent foot, white |

### Races and hybrids: tourists on Earth

A bust of every race wearing one silly thing from Earth, so that the set is a row of holiday pictures.

| Trophy | Looks like | Known by |
|---|---|---|
| **Grey** | big smooth head in a cowboy hat | huge black eyes, wide brim |
| Nordic | long hair, sunglasses, sunburnt nose | hair and glasses |
| Reptilian | lizard head with a chef's hat | snout under the white hat |
| Insectoid | mantis head in ear muffs, feelers sticking out | triangle head, feelers |
| Shadow | a black hood with two eyes and a night light in its hand | hood and two lit eyes |
| Energy being | a flame shape inside a light bulb | light bulb |
| Hybrid | a theater mask, left half one race and right half the other, joined with staples | mask in two colors |

### Pure fun

| Trophy | Looks like | For | Known by |
|---|---|---|---|
| **Duck** | yellow rubber duck with two feelers | any 10 useless things collected | duck |
| **Throne** | a toilet, all in the rank metal | sat on a human throne | bowl, tank, lid up |
| Gnome | garden gnome with a glass bowl on its head | 5 gnomes collected | beard and red cap |
| Traffic cone | striped cone worn by a small alien, only its eyes show | caused a road block | cone |
| Plunger | plunger held up like a scepter | fixed nothing at all | rubber cup on a stick |
| Real cup | big cup, its two handles are ears | highest score of the crew | trophy cup |

### Secret ones

| Trophy | Looks like | For | Known by |
|---|---|---|---|
| **The other sock** | one striped sock pegged to a washing-line post, the other peg empty | found the missing sock; so it was the aliens | sock |
| Toast | toast popping out of a toaster, a face burnt into it | used the toaster three times | toaster |
| Big foot | a very large hairy foot | met something else in the woods | foot, five toes |
| TV remote | remote with every button worn off but one | turned the TV on to scare someone | weak outline; needs work |

### Big ones for the tall middle place

| Trophy | Looks like | For | Known by |
|---|---|---|---|
| **Stop sign** | stop sign pulled out of the ground, clod of earth still on its post | they said stop; nobody did | red octagon |
| Traffic light | three lights, torn cable, all lit at once | every map finished | three round lights |
| Scarecrow | scarecrow with a sack face and arms out | the farm finished without help | crossed arms, hat |
| Mailbox | mailbox torn off with its post, flag up | 100 collected things | arched box, flag |
| Vending machine | small snack machine with one snack stuck | 1,000 collected things | glass front, coil |

## The 12 built: parts

Generator `art/scripts/trophies.py`. All sizes in meters, z from the case floor. All but the sign stand on the shared foot (0.14 across, top at z 0.032). R = rank metal. Four paints each: gold, bronze, silver, alien.

| Sample | Main parts and heights | R parts |
|---|---|---|
| Flamingo | egg body 0.13 long at z 0.20, tail up at the back, S neck 0.02 thick up to z 0.34, head 0.035, down-bent beak with a black tip, wing lines cut in; two wire legs to the foot | legs |
| Marshmallow | 4 crossed logs in a tepee 0.16 across to z 0.13, four flames (amber in the middle to z 0.21, two red, one pale), forked stick from the foot leaning over, marshmallow 0.075 across x 0.08 long at z 0.29, browned on the underside | stones round the fire |
| Burger | bottom bun, wavy lettuce, patty, cheese with hanging corners, tomato, domed bun with seeds; 0.20 across, z 0.04 to 0.20; pick with a small flag to z 0.32 | plate |
| Globe | ball 0.17 across at z 0.20 tilted 23 degrees, land cut into the ball, half-ring arm, pole knobs, flag on a pin | arm, stem |
| Alarm clock | round body 0.17 across, 0.07 deep, standing on two short legs, white face, 12 marks, two hands, two bells and a hammer on top, handle; to z 0.33 | bells, rim |
| Man in black | smooth head without a face, wide glasses, hat with a dented crown and a brim 0.18 across, white collar, black tie and lapels; z 0.03 to 0.34 | head |
| Whole crew | flat saucer 0.27 across, low clear dome 0.13 across, four grey heads with black eyes (two low in front, two higher behind), lamps round the rim, three short landing legs, slim stem | hull |
| Grey | head 0.14 wide at the brow, narrow chin, slanted black eyes, thin neck, small shoulders, cowboy hat with rolled brim 0.21 across; to z 0.35 | star on the hat, shoulders |
| Duck | body 0.19 long, tail tip up, head 0.10, orange bill, black eyes, two feelers with balls; to z 0.33 | feelers |
| Throne | bowl with a foot, open seat ring, tank, lid up against the tank, flush lever; 0.15 wide, 0.21 deep, to z 0.30 | everything but the water and the lever |
| Other sock | T-shaped washing-line post to z 0.35 with a 0.21 bar; a flat striped sock 0.19 high, foot 0.12, pointing outward with the toe drooping, round heel, orange heel, toe and cuff, hung by a wooden peg; an empty peg where its partner should be | post and bar |
| Stop sign | octagon 0.50 across, 0.012 thick, white edge and letters cut in, post with holes, bent a little, clod of earth with grass 0.26 across at the bottom; 1.0 high | bolts, ring round the clod |

| Id | Name | Wide x deep x high | Triangles |
|---|---|---|---|
| `SF_TrophyFlamingo_01` | Flamingo trophy | 0.23 x 0.14 x 0.35 | 1188 |
| `SF_TrophyMarshmallow_01` | Marshmallow trophy | 0.18 x 0.15 x 0.33 | 1012 |
| `SF_TrophyBurger_01` | Burger trophy | 0.24 x 0.24 x 0.32 | 1145 |
| `SF_TrophyGlobe_01` | Globe trophy | 0.21 x 0.17 x 0.34 | 1146 |
| `SF_TrophyClock_01` | Alarm clock trophy | 0.19 x 0.14 x 0.32 | 1168 |
| `SF_TrophyAgent_01` | Man in black trophy | 0.19 x 0.20 x 0.33 | 1180 |
| `SF_TrophyCrew_01` | Whole crew trophy | 0.28 x 0.28 x 0.27 | 1152 |
| `SF_TrophyGrey_01` | Grey cowboy trophy | 0.22 x 0.25 x 0.35 | 1174 |
| `SF_TrophyDuck_01` | Rubber duck trophy | 0.24 x 0.16 x 0.33 | 1198 |
| `SF_TrophyThrone_01` | Throne trophy | 0.23 x 0.24 x 0.32 | 1200 |
| `SF_TrophySock_01` | Lone sock trophy | 0.25 x 0.14 x 0.35 | 870 |
| `SF_TrophyStop_01` | Stop sign trophy | 0.50 x 0.27 x 1.00 | 1200 |
