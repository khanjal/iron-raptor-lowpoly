"""What the plans of the mobile homes are written with (mobile_building.py says what each key is); plain Python, for the tests as well."""

from house_plan import BATH_LEAF, FRONT_LEAF, K_GROUND, PANEL, plan, style

FLOOR = 0.95
CEILING = 2.5
K_HALVES, K_STEPS, K_CEILING, WOOD_STEPS = "halves", "steps", "ceiling", "wood"
TRIM, WALL = "trim", "wall"


def mobile(size, floor, roof, **more):
    """A mobile home's plan: one storey with its lower ceiling and its wider doors."""
    every = {
        K_CEILING: CEILING,
        "inside_doors": {PANEL: (1.06, 2.2), BATH_LEAF: (1.06, 2.2), FRONT_LEAF: (1.28, 2.22)},
        K_HALVES: [size[1] / 2],
        K_STEPS: WOOD_STEPS,
    }
    every.update(more)
    return plan(size, FLOOR, {K_GROUND: floor}, [K_GROUND], roof, **every)


def mobile_style(colours, inside="linen"):
    """A mobile home's style: a house's, with the colours of what only a mobile home has. A role (what a paint may change) has a swatch of
    its own; the woodwork round the doors goes with the room doors."""
    every = {
        "plinth": colours[WALL], "rim": colours.get("plinth", colours[WALL]), "stone": colours["step"], "deck": colours["step"],
        "post": colours[TRIM], "skirt": "fabric_grey", "frame": "wood_light",
        # what no paint changes
        "pier": "concrete", "chassis": "metal_dark", "pipe": "metal_dark", "vent": "metal_dark", "ac": "enamel_white", "meter": "office_dark",
        "sill": "metal_galv",
        "tyre": "rubber", "hub": "metal_galv", "iron": "black",
    }
    return style(FLOOR, dict(every, **colours), inside=inside)
