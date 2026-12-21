# Refresh plan: every model in the library

Status: **proposed 2026-12-21.** The style is settled (the finer cats and dogs) and step 2, the farm and wild animals, is approved and under way: the cow and the fox are done. Nothing after step 2 is started or approved. It covers all 504 models in `site/manifest.json`. What good low-poly work does, and the weakest models of each category, are in [style-comparison.md](style-comparison.md) (October); this is the order, the size of each step and the rules. The levels below come from the 256 px thumbnails looked at again on 2026-12-21, not from opening each model.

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

## Decisions for the owner

1. The order above, and whether any category should move up.
2. Whether small props may grow this much. A scene has hundreds of them, so they matter more to speed than the animals do (#145).
3. Whether the existing look may change for people who already use the models. The alternative is to publish the refresh as `_02` files beside the old ones, which doubles the library.
