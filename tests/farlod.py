"""How a distant model compares with its near one, as pixels: both are drawn in pure Python from the same spots, DISTANCE away at
EYE height through a VIEW-degree (vertical) camera HIGH pixels tall, lit by one sun fixed in the world.

`compare` gives the three numbers a far version is held to: how far its mean colour and its covered area are from the near model's
(as shares of them) and the share of the joined outlines that both cover, each over the four sides.
"""
import sys
from math import cos, pi, radians, sin, tan

from tests.glbrig import cross, sub
from tests.test_furniture_hinges import ROOT
from tests.test_nature import coloured, has_leaves

sys.path.insert(0, str(ROOT / "tools"))
import paints

DISTANCE, EYE, VIEW, HIGH = 30.0, 1.7, 60.0, 1080
SIDES = tuple(k * pi / 2 for k in range(4))
SUN = (0.42, 0.80, 0.43)            # glTF axes, y up
AMBIENT, DIRECT = 0.45, 0.55


def swatches(tris, cells, seen=None):
    """Each triangle with its colour as lit: (triangle, (r, g, b)). With `seen`, the direction towards the camera, a face turned away
    is lit from its other side, as a double-sided material is drawn."""
    table = paints.palette_entries()
    out = []
    for tri, cell in zip(tris, cells):
        normal = cross(sub(tri[1], tri[0]), sub(tri[2], tri[0]))
        length = sum(v * v for v in normal) ** 0.5 or 1.0
        if seen and sum(n * s for n, s in zip(normal, seen)) < 0:
            normal = tuple(-n for n in normal)
        light = AMBIENT + DIRECT * max(0.0, sum(n * s for n, s in zip(normal, SUN)) / length)
        hexed = table[cell[1] * 16 + cell[0]][1].lstrip("#")
        out.append((tri, tuple(int(hexed[i:i + 2], 16) * light for i in (0, 2, 4))))
    return out


def project(point, side):
    """(column, row up from eye height, nearness) of a point seen from `side`."""
    x, y, z = point
    across, toward = x * cos(side) - z * sin(side), x * sin(side) + z * cos(side)
    depth = DISTANCE - toward
    focal = HIGH / 2 / tan(radians(VIEW) / 2)
    return focal * across / depth, focal * (y - EYE) / depth, 1.0 / depth


def weights(corners, area, px, py):
    """The shares the three corners have in the point (px, py); all of them positive inside the triangle."""
    (x0, y0, _), (x1, y1, _), (x2, y2, _) = corners
    a = ((x1 - px) * (y2 - py) - (y1 - py) * (x2 - px)) / area
    b = ((x2 - px) * (y0 - py) - (y2 - py) * (x0 - px)) / area
    return a, b, 1 - a - b


def fill(image, corners, colour):
    """Draw one projected triangle into {(column, row): (nearness, colour)}, keeping what is nearest."""
    (x0, y0, w0), (x1, y1, w1), (x2, y2, w2) = corners
    area = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
    if abs(area) < 1e-9:
        return
    for j in range(int(min(y0, y1, y2) // 1), int(max(y0, y1, y2) // 1) + 1):
        for i in range(int(min(x0, x1, x2) // 1), int(max(x0, x1, x2) // 1) + 1):
            a, b, c = weights(corners, area, i + 0.5, j + 0.5)
            near = a * w0 + b * w1 + c * w2
            if min(a, b, c) >= 0 and ((i, j) not in image or near > image[i, j][0]):
                image[i, j] = (near, colour)


def draw(lit, side):
    """The pixels a model covers from one side, above the ground: {(column, row): colour}."""
    image = {}
    for tri, colour in lit:
        fill(image, [project(p, side) for p in tri], colour)
    ground = project((0.0, 0.0, 0.0), side)[1]
    return {at: colour for at, (_, colour) in image.items() if at[1] >= ground}


def views(aid):
    path = ROOT / "site" / "models" / f"{aid}.glb"
    leafy = has_leaves(path)
    return [draw(swatches(*coloured(path), seen=(sin(side), 0.0, cos(side)) if leafy else None), side) for side in SIDES]


def compare(near, far):
    """{"colour": ..., "area": ..., "overlap": ...} of the model `far` against `near` (ids)."""
    seen = views(near), views(far)
    areas = [sum(len(image) for image in images) for images in seen]
    means = [[sum(c[k] for image in images for c in image.values()) / area for k in range(3)]
             for images, area in zip(seen, areas)]
    overlaps = [len(a.keys() & b.keys()) / len(a.keys() | b.keys()) for a, b in zip(*seen)]
    return {"colour": max(abs(b - a) / a for a, b in zip(*means)),
            "area": abs(areas[1] - areas[0]) / areas[0],
            "overlap": sum(overlaps) / len(overlaps)}
