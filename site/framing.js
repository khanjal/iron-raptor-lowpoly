// Where a model stands in the viewer: in the part of the stage the buttons above and the hint below leave free. Plain numbers, no three.js, so tests/test_site_framing.py can run it.

const LEAST_FREE = 0.45; // of the stage's height: on a very low stage the model may reach under the buttons rather than become tiny

// Pixels taken at the top and the bottom of a stage `height` high by a button row that ends at `barEnd` and a hint that starts at `hintStart`.
export function insets(height, barEnd, hintStart) {
  const top = Math.max(0, barEnd), bottom = Math.max(0, height - hintStart);
  const most = height * (1 - LEAST_FREE);
  const scale = Math.min(1, most / Math.max(top + bottom, 1));
  return { top: top * scale, bottom: bottom * scale };
}

// How far from its middle the camera must be for a model [width, height, depth] to fit, seen along `dir` (unit vector from the model to the camera), also when it
// is turned round: the upright cylinder around it has to fit. tanV and tanH are the tangents of half the free angle up and down, and to the sides.
export function fitDistance([w, h, d], dir, tanV, tanH) {
  const r = Math.hypot(w, d) / 2;
  const flat = Math.hypot(dir[0], dir[2]); // the camera is `flat` out and dir[1] up
  let dist = 0;
  for (let i = 0; i < 32; i++) {
    const out = r * Math.cos((i * Math.PI) / 16), side = r * Math.sin((i * Math.PI) / 16);
    for (const y of [-h / 2, h / 2]) {
      const near = out * flat + y * dir[1], up = y * flat - out * dir[1];
      dist = Math.max(dist, near + Math.abs(up) / tanV, near + Math.abs(side) / tanH);
    }
  }
  return dist;
}
