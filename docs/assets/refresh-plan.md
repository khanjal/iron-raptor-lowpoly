# Refresh plan: every model in the library

Status: **proposed 2026-12-21.** The style is settled (the finer cats and dogs) and step 2, the farm and wild animals, is approved and under way: the cow, the fox, the horse, the sheep, the pig and the goat are done. Later the same day the owner approved a fresh take on every model: each group is drawn anew from the real thing, not refined from its old measurements, and that new version is the base for later changes. Trials of a few models come first in each group. It covers all 504 models in `site/manifest.json`. What good low-poly work does, and the weakest models of each category, are in [style-comparison.md](style-comparison.md) (October); this is the order, the size of each step and the rules. The levels below come from the 256 px thumbnails looked at again on 2026-12-21, not from opening each model.

## Rules for every batch

- **Same ids, file names, real sizes, pivots, moving parts, markers, rigs and clips.** A refresh changes shape and colour blocks only, so nothing that uses a model breaks.
- **Shape before triangles.** The cats and dogs improved at about the same triangle count: the gain came from a real skull, muzzle and neck. Triangles go where a silhouette or a face needs them.
- **Pilot, then batch.** One or two models per category first, on a sheet with the committed ones at the same angles and at 256 px. The rest of the category follows only after the owner agrees.
- **Never worse.** A model that does not beat its committed version on the sheet keeps it.
- One category (or part of one) per pull request, with its audit, tests, thumbnails, brief and two reviews.

Three levels of work:

| Level | Means |
| --- | --- |
| Rebuild | new shapes from a new or revised brief |
| Improve | keep the build; push the recognisable features, bevel, add colour blocks |
| Check | look at it from four angles; change it only where something is wrong |

## Order

| Step | What | Models | Level | Issue |
| --- | --- | --- | --- | --- |
| 0 | Settle the style: the cats and dogs, finer (about 2,000-2,400 triangles) | 13 | done | - |
| 1 | Thumbnail framing: fit the model's projected box, not its sphere | all | site change, no models | #198 |
| 2 | Farm and wild animals, on the kit the pets settle | 16 | Rebuild | #200 |
| 3 | People and aliens: head, hands, shoes, faces, hair | 15 | Rebuild | #199 |
| 4 | Food: about a dozen prepared foods rebuilt, packaging improved, the 17 fruit and vegetables checked | 63 | Mixed | #201 |
| 5 | Clothing | 7 | Rebuild | #89 |
| 6 | Decor: toys, soft furnishings and crude boxes rebuilt, the rest improved | 85 | Mixed | #92 |
| 7 | Insects and arachnids | 27 | Improve | #202 |
| 8 | Trees | 2 | Improve | #91 |
| 9 | Tools | 33 | Improve | #204 |
| 10 | Sci-fi props and ship parts | 22 | Improve | #203 |
| 11 | Farm props and structures | 24 | Improve | #92 |
| 12 | Furniture | 58 | Improve | none yet |
| 13 | Appliances, fixtures, equipment | 49 | Improve | none yet |
| 14 | Buildings | 24 | Check, improve | none yet |
| 15 | Sports | 26 | Check (the glove is rebuilt, #89) | none yet |
| 16 | Vehicles, ships, ship interiors | 40 | Check, improve | none yet |

Steps 2 and 3 come first because living things are where a wrong shape is noticed at once, and because both have one shared builder: fixing it lifts every model on it. Vehicles are last because they already look best. Step 1 is early because every later sheet and thumbnail depends on it, and re-rendering 504 thumbnails once is better than twice.

## What makes each group read

- **Farm and wild animals:** a skull, muzzle and neck as separate shapes; markings in blocks (the deer's white throat, belly and tail; the fox's chest and brush); real hooves and paws; a turkey that shows its fan.
- **People:** a head of about 1/6 of the height, bigger hands and shoes, brows, nose and mouth, hair with volume. The agents and the cream-dressed figures need contrast.
- **Food:** a domed burger bun with layers that stick out, a ring donut, a split hot dog bun, a pizza that shows; a second label block on every box.
- **Decor:** the doll and the teddy are stacks of boxes, the pillow and the cushion are slabs, the boots and bags have no shape.
- **Clothing:** folds, collars and soles; the folded piles are striped boxes today.
- **Tools and sci-fi:** bigger heads and thicker handles; one accent colour per device and shapes that tell the parts apart.
- **Furniture, appliances, fixtures:** one bevel on the main edges, cushions that bulge, handles and feet large enough to see.
- **Buildings, sports, vehicles:** trim, windows and wheels checked; fix what is wrong, leave what works. The 3 m kit pieces keep their square edges, because they have to butt together.

## Triangle budgets (proposed; the animals' is settled)

| Group | Today, middle model | Proposed ceiling |
| --- | --- | --- |
| Pets, farm and wild animals | about 800-1,060 before the rebuild | 2,500 |
| People | about 970 | 2,500 |
| Insects | about 380 | 800 |
| Small props, food, decor, tools | about 50-210 | 400, 800 for a hero piece |
| Furniture, appliances, fixtures | about 70-480 | 800 |
| Buildings | about 100-970 | as today, up to about 3,000 |
| Vehicles and ships | about 400-2,060 | 3,000 |

### A budget per model, from size and use (owner's idea, 2026-12-21; the numbers are proposed)

Instead of one ceiling for a whole group, each model gets its budget from three questions:

1. **How big is it on screen?** What counts is its size in the picture at the distance it is normally seen from, not its size in metres: a car across the street and a cat at your feet can fill the same space.
2. **How many are on screen at once?** Insects, fruit, bottles, fence panels and other things that come in dozens stay low, so that a scene can hold many.
3. **How complex is its shape?** A face, a mouth, paws and joints that bend need triangles; a crate does not, however large it is.

| Tier | For | Triangles | Examples |
| --- | --- | --- | --- |
| Swarm | many at once, small on screen | 150-400 | flies, ants, bees; fruit, bottles |
| Prop | several at once, simple shapes | 50-400 | crates, cushions, hand tools, plates |
| Feature | a few at once, looked at closely, or a more complex shape | 400-1,000 | large spiders and butterflies, sofas, sinks, prepared food |
| Character | one to ten at once, a face, bends | 2,000-2,500 | cats, dogs, farm animals, people |
| Set piece | one to three at once, large | 1,000-3,000 | cars, ships, buildings |

A budget is a ceiling, not a target: a simple shape stays under it. The insects are at 268 to 922 today, so the swarming ones would come down a little and only the large ones would keep more.

## Decisions for the owner

1. The order above, and whether any category should move up.
2. Whether small props may grow this much. A scene has hundreds of them, so they matter more to speed than the animals do (#145).
3. Whether the existing look may change for people who already use the models. The alternative is to publish the refresh as `_02` files beside the old ones, which doubles the library.

## Fresh takes chosen, and people from pieces (2026-12-21)

- The owner compared original, refresh and fresh take side by side for food, insects and people, and chose the **fresh takes as the base for every group**, to be refined from there. A fresh take is drawn by a builder that has not worked from the refresh. The refresh branches stay as a source of working parts, options, clip fixes and tests, not of shapes.
- **People** are built from a few plain, mannequin-style base bodies on one skeleton, with hair, clothes, footwear and accessories as attached pieces and skin tone as a colour choice. Each existing person becomes a recipe (body, pieces, colours) under its existing id. Pieces hide the skin they cover, so that nothing shows through in motion. Two characters prove it before the rest are drawn.
- The cow's head is drawn again from scratch.
- **Glass** is see-through and glossy wherever something is behind it; screens and panes with nothing behind them stay solid.
- **Things that open hold things.** Trunks, truck beds, glove boxes, appliances and storage furniture are hollow and empty, with a marker for the free space, so that a game can put items in. Vehicles and ships have seats a person fits in (marked `Seat_1`, the driver, and on), ships have furnished interiors, and engines show their recognisable parts.

### Wardrobe (after the 15 people are drawn from the kit)

The owner approved the kit as a start and asked for a wide variety of clothes and accessories next. Every piece fits every base body and build, hides the skin it covers, and is checked for clipping in Walk, Run, Sit and Idle.

| Group | Pieces |
| --- | --- |
| Tops | T-shirt, tank top, polo, button shirt, flannel, blouse, sweater, hoodie, turtleneck, vest |
| Outerwear | denim jacket, leather jacket, puffer, raincoat, long coat, suit jacket, lab coat, hi-vis vest, poncho |
| Bottoms | jeans, slacks, cargo trousers, shorts, leggings, overalls, short and long skirt |
| Whole outfits | summer dress, evening dress, coveralls, spacesuit, hazmat suit, scrubs, pyjamas |
| Footwear | trainers, work boots, cowboy boots, dress shoes, flats, sandals, wellingtons, slippers |
| Headwear | baseball cap, beanie, cowboy hat, straw hat, fedora, hard hat, police hat, bucket hat, helmet, headscarf |
| Hair | short, buzz cut, bob, long, ponytail, braid, bun, curly, afro, locs, mohawk, bald; beards and moustaches |
| Accessories | glasses, sunglasses, scarf, tie, bow tie, belt, gloves, watch, necklace, earrings, backpack, handbag, satchel, tool belt, apron, headphones, face mask |

Order: one or two pieces of each group first, then the rest in batches. New people made from them get new ids.


## Varieties for everything (owner, 2026-12-21)

Scenes use many copies of a model, and identical ones side by side look wrong. So every object, animal and thing gets varieties, of the kind that suits it. For simple things (mugs, books, crates, cushions, cans) a few ready-made colour templates can be enough. Things whose outline people notice (trees, houses, cars, animals, people, chairs) also need other shapes, parts, wear or contents, as options on the model or as further ids. A state is never only a colour: rotten or damaged must look it. On 2026-12-21, 428 of the library's 455 kinds had one model and no variants.

After a group's redraw is in, it gets a variety pass, in this order: things used in numbers first (trees and plants, fences and crates, houses and their parts, cars, chairs and shelves, books and boxes, farm and wild animals, people), then what stands alone in a room, then one-offs (a large ship, an arcade machine). Aim for three to five per kind in the first tier and two or three in the second; the brief says for each kind whether colour templates are enough or it needs shapes.

## Food varieties (2026-12-21)

Varieties are colour presets on one model where only the colour differs (grapes, icing, cereal flavours, apples, onions), and shown one at a time as options where a part differs (trial: donut topping, grape bunch, open or closed cereal box). New models, approved by the owner, once the existing foods are redrawn: filled donut, long john, twist, cruller, donut holes and a box of twelve; a bowl of cereal, loose cereal pieces and a cereal bag. Then, also approved: cut apple, orange, lemon and a watermelon slice, a bell pepper and a chili pepper, a croissant and a chocolate croissant. Toppings, one model with the topping switched: hot dog (plain, ketchup, mustard, cheese sauce, chili) and new fries (plain, ketchup, cheese sauce, chili cheese). Not approved yet: pineapple, bagel, muffin, cheese wheel, pizza slice, whole pizza, six-pack.
