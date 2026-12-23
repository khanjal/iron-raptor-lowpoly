"""A small software renderer for concept sheets: flat faces in palette colors, one shadow-casting sun, one fill light, sky light, a ground, and lit swatches with
a glow round them. It needs numpy only (no graphics card), so a sheet takes seconds when the computer is busy.

    faces = [(three corners, (r, g, b) linear, lit)] as arrays: triangles (n, 3, 3), colours (n, 3), lit (n,)
    picture(triangles, colours, lit, view, size, LIGHTS["day"]) -> an (h, w, 3) array of 0-255
"""

import struct
import zlib
from dataclasses import dataclass, field

import numpy as np

LIGHTS = {
    # sky from above and from below, then the sun and the fill: (the way to the light, colour), the ground's colour, what is behind, the strength of the glow
    "day": {"sky": ((.62, .66, .72), (.34, .34, .36)), "sun": ((-.55, -.80, 1.15), (1.55, 1.48, 1.38)), "fill": ((.9, .6, .5), (.42, .48, .58)),
            "ground": (.20, .215, .24), "back": (.36, .39, .43), "glow": .25, "gloss": .030},
    "night": {"sky": ((.075, .098, .150), (.022, .030, .040)), "sun": ((.75, .85, 1.05), (.52, .66, .95)), "fill": ((-.8, -.9, .5), (.13, .17, .26)),
              "ground": (.030, .046, .034), "back": (.0065, .0095, .017), "glow": .9, "gloss": .035},
    # the lamps of a studio that go round with the camera (their ways are its right, up and back), so that a side is lit as well as a front
    "studio": {"sky": ((1.05, 1.10, 1.18), (.62, .62, .66)), "sun": ((-.75, .95, .85), (2.3, 2.2, 2.05)), "fill": ((1.0, .35, -.25), (1.5, 1.7, 2.0)),
               "ground": (.30, .32, .35), "back": (.46, .49, .53), "glow": .25, "gloss": .045, "follows": True},
    "outline": None,
}


def aimed(light, view):
    """The light with the ways to its lamps in the scene's axes."""
    if not light.get("follows"):
        return light
    right, _up, back = view.axes()
    level = np.array((back[0], back[1], 0)) / np.hypot(back[0], back[1])
    axes = np.array((right, (0, 0, 1), level))
    return {**light, **{name: (tuple(np.array(light[name][0]) @ axes), light[name][1]) for name in ("sun", "fill")}}


@dataclass
class View:
    """Where the picture is taken from: the way from the subject to the camera, a middle, and the half width it shows at the middle's distance."""
    way: tuple
    middle: np.ndarray = field(default_factory=lambda: np.zeros(3))
    half: float = 1.0
    distance: float = 10.0

    def axes(self):
        back = np.array(self.way, float)
        back /= np.linalg.norm(back)
        right = np.cross((0, 0, 1), back)
        right /= np.linalg.norm(right)
        return right, np.cross(back, right), back


def look(points, way, size, margin=1.05, distance=5.0):
    """The View from `way` that just holds the points in a picture of size (w, h); distance: how far off, in half widths."""
    view = View(way)
    axes = np.array(view.axes())
    at = points @ axes.T
    low, high = at.min(0), at.max(0)
    view.middle = ((low + high) / 2) @ axes
    spread = (high - low) / 2
    view.half = max(spread[0], spread[1] * size[0] / size[1]) * margin
    view.distance = max(view.half, spread[1]) * 2 * distance
    view.half *= 1 + spread[2] / view.distance * .8
    return view


def raster(corners, width, height):
    """For every pixel the number of the nearest triangle (-1 none) and 1 / depth. corners: (n, 3, 3) of pixel x, pixel y, 1 / depth."""
    near = np.zeros((height, width))
    which = np.full((height, width), -1, int)
    for i, (a, b, c) in enumerate(corners):
        area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(area) < 1e-9:
            continue
        x0, x1 = max(0, int(min(a[0], b[0], c[0]))), min(width, int(max(a[0], b[0], c[0])) + 2)
        y0, y1 = max(0, int(min(a[1], b[1], c[1]))), min(height, int(max(a[1], b[1], c[1])) + 2)
        if x0 >= x1 or y0 >= y1:
            continue
        x, y = np.arange(x0, x1) + .5, (np.arange(y0, y1) + .5)[:, None]
        u = ((x - a[0]) * (c[1] - a[1]) - (y - a[1]) * (c[0] - a[0])) / area
        v = ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / area
        depth = a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2])
        seen = (u >= 0) & (v >= 0) & (u + v <= 1) & (depth > near[y0:y1, x0:x1])
        near[y0:y1, x0:x1][seen] = depth[seen]
        which[y0:y1, x0:x1][seen] = i
    return which, near


class ShadowMap:
    """Which places a light reaches."""

    def __init__(self, triangles, way, pixels=700):
        self.axes = np.array(View(way).axes())
        at = triangles.reshape(-1, 3) @ self.axes.T
        self.low, high = at.min(0), at.max(0)
        self.scale = (pixels - 4) / max(high[0] - self.low[0], high[1] - self.low[1])
        corners = (at - self.low) * self.scale
        corners[:, 2] = corners[:, 2] / self.scale + 1.0                      # nearer the light is larger
        self.pixels = pixels
        self.depth = raster(corners.reshape(-1, 3, 3), pixels, pixels)[1]

    def lit(self, points):
        at = points @ self.axes.T - self.low
        x, y = (np.floor(at[..., k] * self.scale).astype(int) for k in (0, 1))
        inside = (x >= 0) & (y >= 0) & (x < self.pixels) & (y < self.pixels)
        found = self.depth[np.clip(y, 0, self.pixels - 1), np.clip(x, 0, self.pixels - 1)]
        return ~inside | (at[..., 2] + 1.0 > found - .016)


def small(image, step):
    """The picture's blocks of step x step pixels averaged (its edges may be cut)."""
    h, w = image.shape[0] // step, image.shape[1] // step
    return image[:h * step, :w * step].reshape(h, step, w, step, -1).mean((1, 3))


def halo(image, radius):
    """What a lit place spreads round itself: blurred on a coarse copy, then drawn out to full size again."""
    step = max(2, radius // 3)
    coarse = small(image, step)
    weights = np.exp(-(np.arange(-9, 10) / 4.5) ** 2)
    weights /= weights.sum()
    for axis in (0, 1):
        coarse = np.apply_along_axis(np.convolve, axis, coarse, weights, "same")
    rows, cols = (np.clip((np.arange(n) + .5) / step - .5, 0, m - 1.001) for n, m in zip(image.shape[:2], coarse.shape[:2]))
    r, c = rows.astype(int), cols.astype(int)
    fr, fc = (rows - r)[:, None, None], (cols - c)[None, :, None]
    top = coarse[r][:, c] * (1 - fc) + coarse[r][:, c + 1] * fc
    low = coarse[r + 1][:, c] * (1 - fc) + coarse[r + 1][:, c + 1] * fc
    return top * (1 - fr) + low * fr


def shade(normals, colours, open_sky, light):
    up = (normals[:, 2:] + 1) / 2
    sky = np.array(light["sky"][0]) * up + np.array(light["sky"][1]) * (1 - up)
    total = sky
    for name, reach in (("sun", open_sky), ("fill", 1.0)):
        way, power = np.array(light[name][0]), np.array(light[name][1])
        total = total + np.clip(normals @ (way / np.linalg.norm(way)), 0, None)[:, None] * power * (reach[:, None] if name == "sun" else 1.0)
    return colours * total + light["gloss"] * sky


def picture(triangles, colours, lit, view, size, light, fine=2):  # NOSONAR
    """One picture, (h, w, 3) in 0-255; light None draws a black outline on white."""
    width, height = size[0] * fine, size[1] * fine
    right, up, back = view.axes()
    at = (triangles.reshape(-1, 3) - view.middle) @ np.array((right, up, back)).T
    depth = view.distance - at[:, 2]
    scale = width / 2 / view.half * view.distance
    corners = np.stack((width / 2 + at[:, 0] / depth * scale, height / 2 - at[:, 1] / depth * scale, 1 / depth), 1).reshape(-1, 3, 3)
    which, near = raster(corners, width, height)
    hit = which >= 0
    if light is None:
        image = np.where(hit[..., None], .0, 1.0) * np.ones(3)
        return finish(image, fine)
    light = aimed(light, view)
    normals = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
    normals /= np.linalg.norm(normals, axis=1)[:, None] + 1e-12
    eye = view.middle + back * view.distance
    facing = ((eye - triangles.mean(1)) * normals).sum(1)
    normals[facing < 0] *= -1                                              # both sides of a face are drawn
    x, y = np.meshgrid((np.arange(width) + .5 - width / 2) / scale, (height / 2 - np.arange(height) - .5) / scale)
    rays = x[..., None] * right + y[..., None] * up - back
    shadows = ShadowMap(triangles, light["sun"][0])
    image = np.ones((height, width, 3)) * np.array(light["back"])
    down = rays[..., 2] < -1e-4
    ground = down & ~hit
    far = np.zeros((height, width))
    far[ground] = -eye[2] / rays[..., 2][ground]
    spots = eye + rays[ground] * far[ground][:, None]
    flat = np.tile((0., 0., 1.), (len(spots), 1))
    paint = shade(flat, np.tile(np.array(light["ground"]), (len(spots), 1)), shadows.lit(spots + (0, 0, .004)), light)
    fade = np.clip((np.linalg.norm(spots[:, :2] - view.middle[:2], axis=1) - 2.0) / 9.0, 0, 1)[:, None] ** .7
    image[ground] = paint * (1 - fade) + np.array(light["back"]) * fade
    faces = which[hit]
    places = eye + rays[hit] / near[hit][:, None]
    image[hit] = np.where(lit[faces][:, None], colours[faces], shade(normals[faces], colours[faces], shadows.lit(places + normals[faces] * .006), light))
    if light["glow"] and lit.any():
        glow = np.zeros_like(image)
        glow[hit] = np.where(lit[faces][:, None], colours[faces], 0)
        for part, strength in ((160, .55), (50, .8)):
            image = image + halo(glow, max(3, height // part)) * light["glow"] * strength
    return finish(image, fine)


def finish(image, fine):
    """Average the fine pixels and turn linear light into screen values."""
    image = np.clip(image, 0, 1)
    image = small(image, fine) if fine > 1 else image
    return (np.where(image <= .0031308, image * 12.92, 1.055 * image ** (1 / 2.4) - .055) * 255 + .5).astype(np.uint8)


def save_png(path, image):
    h, w = image.shape[:2]
    raw = b"".join(b"\0" + row.tobytes() for row in image)

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 3)) + chunk(b"IEND", b""))
