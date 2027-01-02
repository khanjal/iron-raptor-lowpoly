// Renders every model in site/manifest.json with the same viewer the site uses (256 x 256, transparent) and POSTs the PNG to tools/thumb_server.py.
// Rigged models are frozen at the first frame of their Idle clip; moving parts are shut (or as exported).
import * as THREE from 'three';
import { Viewer } from '../site/viewer.js';
const doc = await (await fetch('../site/manifest.json')).json();
const only = new URLSearchParams(location.search).get('only');
const v = new Viewer(document.getElementById('c'), { glow: doc.palette.glow });
v.renderer.setPixelRatio(1);
v.resize();
// ceiling pieces whose face is underneath: looked at from below
const FROM_BELOW = new Set(['SL_Vent_03', 'GD_CeilingLamp_Bars_01', 'GD_CeilingLamp_Saucer_01']);
// worn on the back: pictured from behind, where the straps do not hide them
const FROM_BEHIND = 'clothing/back/';
// First-person hands rest with the arms straight out, a game placing each on its controller. For their picture each arm (from the elbow)
// is turned forward, as two controllers held before the body would put it, and both are seen from above and a little to one side.
// {origin: {apart: m from the middle to a hand, toeIn: radians each hand turns inward, way: from the hands to the camera}}
const HELD_UP = { eyes: { apart: 0.11, toeIn: 0.15, way: [0.2, 0.9, -0.38] } };
function pictureHeldUp({ apart, toeIn, way }) {
  v.root.updateMatrixWorld(true);
  for (const [side, sign] of [['l', 1], ['r', -1]]) {
    const at = v.root.getObjectByName('hand_' + side).getWorldPosition(new THREE.Vector3());
    const turn = new THREE.Group();
    turn.position.copy(at);
    v.root.add(turn);
    turn.attach(v.root.getObjectByName('lowerarm_' + side));
    turn.rotation.y = -sign * (Math.PI / 2 + toeIn); // the fingers from out to the side to ahead (+z)
    turn.position.x = sign * apart;
  }
  v.root.updateMatrixWorld(true);
  const ball = new THREE.Box3().setFromObject(v.root, true).getBoundingSphere(new THREE.Sphere());
  const away = ball.radius / Math.sin(THREE.MathUtils.degToRad(v.camera.fov) / 2);
  v.controls.minDistance = 0;
  v.controls.target.copy(ball.center);
  v.camera.position.copy(ball.center).addScaledVector(new THREE.Vector3(...way).normalize(), away);
}
const log = document.getElementById('log');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms)); // (not requestAnimationFrame: it does not fire while the browser pane is hidden)
let done = 0;
for (const a of doc.assets) {
  if (only && !only.split(',').includes(a.id)) continue;
  const asset = { ...a, glb: '../site/' + a.glb };
  // one canvas, so the models are rendered, saved and replaced one at a time
  await v.load(asset); // NOSONAR: one canvas, so the models are rendered one at a time
  v.setPlaying(false);
  v.setLights(!Object.values(a.parts).some((p) => p.kind === 'lamp')); // hidden lamps are pictured unlit, in full daylight
  if (v.mixer) v.mixer.update(0); // the Idle pose at time 0
  if (HELD_UP[a.origin]) pictureHeldUp(HELD_UP[a.origin]);
  if (FROM_BELOW.has(a.id)) {
    v.camera.position.y = 2 * v.controls.target.y - v.camera.position.y; // snapshot() turns it to the model
    if (v.shadow) v.shadow.visible = false; // the floor's shadow would lie over the face
  }
  if (a.type.startsWith(FROM_BEHIND)) v.camera.position.z = 2 * v.controls.target.z - v.camera.position.z;
  await sleep(50); // NOSONAR: lets the drawn frame settle before the snapshot
  const png = v.snapshot();
  const r = await fetch('/save/' + a.id, { method: 'POST', body: png }); // NOSONAR: saved one at a time, stopping at the first failure
  if (!r.ok) throw new Error('save failed for ' + a.id);
  log.textContent = `${++done} done: ${a.id}`;
}
log.textContent = `finished: ${done} thumbnails`;
document.title = 'DONE ' + done;
