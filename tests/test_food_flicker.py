"""No face of a food model flickers against another of a different colour (see tests/glbflicker.py), in every combination of its options:
two choices of one group never show together, so they are never compared."""
import unittest
from unittest import mock

from tests import glbflicker
from tests import test_food_glb as food

# paper round a tin or a jar stands 0.3 mm off it, which is enough
WRAPPED = ("Can_", "BeerCan", "CoffeeCan", "SodaCan", "CatFoodTin", "PeanutButter")
CLOTHING = ("FD_Pants_Folded_01", "FD_Towel_Folded_01")        # clothes that share the prefix


def coloured(entry):
    """[((group, choice) or None, (swatch, three points), False)] for every triangle of a model."""
    doc, blob = food.read_glb(food.MODELS / f"{entry['id']}.glb")
    nodes, out = food.option_nodes(entry), []

    def walk(i, move, inherited):
        node = doc["nodes"][i]
        turn, shift = node.get("rotation", (0, 0, 0, 1)), node.get("translation", (0, 0, 0))

        def here(p):
            return move(tuple(a + b for a, b in zip(food.rotate(turn, p), shift)))

        option = nodes.get(node.get("name"), inherited)
        for prim in doc["meshes"][node["mesh"]]["primitives"] if "mesh" in node else []:
            points = [here(p) for p in food.accessor(doc, blob, prim["attributes"]["POSITION"])]
            uv = food.accessor(doc, blob, prim["attributes"]["TEXCOORD_0"])
            order = [x[0] for x in food.accessor(doc, blob, prim["indices"])]
            for k in range(0, len(order), 3):
                u, v = uv[order[k]]
                out.append((option, (int(u * 16) + 16 * int(v * 16), tuple(points[j] for j in order[k:k + 3])), False))
        for child in node.get("children", []):
            walk(child, here, option)

    for i in doc["scenes"][0]["nodes"]:
        walk(i, lambda p: p, None)
    return out


class FoodDoesNotFlicker(unittest.TestCase):
    def test_no_combination_flickers(self):
        for entry in food.food_entries():
            if entry["id"] in CLOTHING:
                continue
            apart = 0.00025 if any(name in entry["id"] for name in WRAPPED) else glbflicker.APART
            with mock.patch.object(glbflicker, "APART", apart):
                for label, shown in food.choices(coloured(entry), entry.get("options", [])):
                    with self.subTest(model=entry["id"], choice=label):
                        self.assertEqual(glbflicker.flicker([t for _, t, _ in shown]), [])


if __name__ == "__main__":
    unittest.main()
