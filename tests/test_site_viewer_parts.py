"""site/viewer.js run in Node on a made-up model: what lights up with a part, the lift car above a cut, and repainting a model of many materials."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SITE = Path(__file__).resolve().parents[1] / "site"
NODE = shutil.which("node")

# `three` is an import map in the page; here it is resolved by hand. document.createElement gives a canvas that only remembers it was made.
SCRIPT = r"""
import assert from 'node:assert/strict';
import { register } from 'node:module';
const site = process.argv[2];
register('data:text/javascript,' + encodeURIComponent(`export async function resolve(s, c, next) {
  if (s === 'three') return { url: ${JSON.stringify(site + 'vendor/three/build/three.module.js')}, shortCircuit: true };
  if (s.startsWith('three/addons/')) return { url: ${JSON.stringify(site + 'vendor/three/examples/jsm/')} + s.slice(13), shortCircuit: true };
  return next(s, c);
}`));
const context = { drawImage() {}, fillRect() {}, putImageData() {},
  getImageData: (x, y, w, h) => ({ data: new Uint8ClampedArray(w * h * 4) }), createImageData: (w, h) => ({ data: new Uint8ClampedArray(w * h * 4) }) };
globalThis.document = { createElement: () => ({ getContext: () => context }) };
globalThis.window = { matchMedia: () => ({ matches: false }) };
const THREE = await import('three');
const { Viewer } = await import(site + 'viewer.js');

const viewer = () => Object.assign(Object.create(Viewer.prototype), { parts: {}, storeys: [], glow: [{ index: 0 }], cut: Infinity, paint: {}, highlight: null, canvas: { style: {} }, onHover() {} });
const mesh = (name, material = new THREE.MeshStandardMaterial()) => Object.assign(new THREE.Mesh(new THREE.BufferGeometry(), material), { name });
const group = (name, y, ...children) => { const g = new THREE.Group(); g.name = name; g.position.y = y; if (children.length) g.add(...children); return g; };

// hovering: what rides on a hinged or sliding part lights with it, the doors that ride on a lift car do not
{
  const prong = mesh('Prong'), claw = group('Claw', 0, mesh('Arm'), prong), carDoor = mesh('CarDoor'), car = group('Car', 0, mesh('Shell'), carDoor);
  const v = viewer();
  v._parts(group('root', 0, claw, car), { parts: { Claw: { kind: 'slide', axis: [0, 1, 0], limit: 1 }, Prong: { kind: 'hinge', axis: [0, 0, 1], limit: 30 },
    Car: { kind: 'lift', axis: [0, 1, 0], limit: 4 }, CarDoor: { kind: 'slide', axis: [1, 0, 0], limit: 1 } } });
  assert.deepEqual(v.parts.Claw.meshes.map((m) => m.name), ['Arm', 'Prong'], 'the claw and its prongs');
  assert.deepEqual(v.parts.Car.meshes.map((m) => m.name), ['Shell'], 'a car without its doors');
}

// a shirt under a jacket: a choice that covers has the shirt shown by its tucked node, whichever of the two is chosen last
{
  const v = viewer();
  v._applyLights = () => {};
  const root = group('root', 0, ...['Shirt', 'ShirtTucked', 'Tee', 'TeeTucked', 'Hoodie', 'Coat', 'Vest'].map((name) => mesh(name)));
  const seen = () => root.children.filter((o) => o.visible).map((o) => o.name);
  v.options = {};
  v._options(root, { options: [
    { name: 'Top', default: 'Shirt', choices: [{ name: 'Shirt', node: 'Shirt', tucked: 'ShirtTucked' }, { name: 'Tee', node: 'Tee', tucked: 'TeeTucked' },
      { name: 'Hoodie', node: 'Hoodie', without: ['Jacket'] }] },
    { name: 'Jacket', default: null, none: 'None', choices: [{ name: 'Coat', node: 'Coat', covers: true }, { name: 'Vest', node: 'Vest' }] }] });
  assert.deepEqual(seen(), ['Shirt']);
  v.setOption('Jacket', 'Coat');
  assert.deepEqual(seen(), ['ShirtTucked', 'Coat']);
  v.setOption('Top', 'Tee');
  assert.deepEqual(seen(), ['TeeTucked', 'Coat']);
  v.setOption('Top', 'Hoodie');
  assert.deepEqual(seen(), ['Hoodie'], 'no jacket over a hood');
  v.setOption('Top', 'Tee');
  assert.deepEqual(seen(), ['TeeTucked', 'Coat'], 'and the jacket comes back');
  v.setOption('Jacket', 'Vest');
  assert.deepEqual(seen(), ['Tee', 'Vest'], 'a vest covers no sleeves');
  v.setOption('Jacket', null);
  assert.deepEqual(seen(), ['Tee']);
}

// a part under another: opening it opens the other first, closing the other closes it first (a hinge past upright, a slide all the way)
{
  for (const [kind, limit, clear] of [['slide', -2.75, 1], ['hinge', 160, 100 / 160]]) {
    const v = viewer();
    Object.assign(v, { onPartsChanged() {}, _applyLights() {} });
    v._parts(group('root', 0, group('Cover', 0, mesh('Shell')), group('Ramp', 0, mesh('Leaf'))),
      { parts: { Cover: { kind, axis: [0, 1, 0], limit }, Ramp: { kind: 'hinge', axis: [1, 0, 0], limit: 90, under: ['Cover'] } } });
    const { Cover, Ramp } = v.parts;
    const run = (check) => { for (let i = 0; i < 200; i++) { for (const p of [Cover, Ramp]) { v._stepPart(p, 0.02); check(); } } };
    v.togglePart('Ramp');
    assert.equal(Cover.target, 1, 'its cover opens too');
    run(() => assert.ok(Ramp.s === 0 || Cover.s >= clear - 1e-9, `${kind}: waits for the cover`));
    assert.deepEqual([Cover.s, Ramp.s], [1, 1]);
    v.togglePart('Cover');
    assert.equal(Ramp.target, 0, 'and closes with it');
    run(() => assert.ok(Ramp.s === 0 || Cover.s >= clear - 1e-9, `${kind}: the cover waits for it`));
    assert.deepEqual([Cover.s, Ramp.s], [0, 0]);
  }
}

// a lift car sent up is not left hanging over a cut building, and is back with the whole building
{
  const car = group('Car', 0, mesh('Shell')), door = group('Door2', 4, mesh('Leaf'));
  const floors = [group('Storey1', 0, car), group('Storey2', 0, door), group('Roof', 0)];
  const v = viewer();
  v.storeys = floors;
  v._parts(group('root', 0, ...floors), { parts: { Car: { kind: 'lift', axis: [0, 1, 0], limit: 4 }, Door2: { kind: 'hinge', axis: [0, 1, 0], limit: 90 } } });
  const send = (s) => { v.parts.Car.s = s; v._applyPart(v.parts.Car); };
  send(1);
  v.setStorey(0);
  assert.equal(car.visible, false, 'raised car over the cut');
  send(0);
  assert.equal(car.visible, true, 'the same car at the first floor');
  send(1);
  assert.equal(car.visible, false, 'sent up while cut');
  v.setStorey(1);
  assert.equal(car.visible, true, 'its storey is shown');
  v.setStorey(0);
  v.setStorey(null);
  assert.equal(car.visible, true, 'the whole building again');
}

// repainting: one painted palette and glow map for each base map, the last call's disposed once
{
  const bases = [0, 1].map(() => new THREE.Texture({ width: 16, height: 16 }));
  const glows = bases.map(() => new THREE.Texture({ width: 16, height: 16 }));
  const meshes = [0, 1, 2, 3, 4, 5].map((i) => mesh('m' + i, new THREE.MeshStandardMaterial({ map: bases[i % 2], emissiveMap: glows[i % 2] })));
  const v = viewer();
  v.root = group('root', 0, ...meshes);
  const disposed = new Map();
  const count = () => { for (const t of new Set(meshes.flatMap((m) => [m.material.map, m.material.emissiveMap]))) {
    if (!disposed.has(t)) { disposed.set(t, 0); t.addEventListener('dispose', () => disposed.set(t, disposed.get(t) + 1)); } } };
  v.setPaint({ 1: '#ff0000' });
  count();
  const first = [...disposed.keys()];
  assert.equal(first.length, 4, 'two palettes and two glow maps for six materials');
  assert.ok(!first.some((t) => bases.includes(t) || glows.includes(t)));
  v.setPaint({ 1: '#00ff00' });
  count();
  assert.deepEqual(first.map((t) => disposed.get(t)), [1, 1, 1, 1]);
  assert.equal(disposed.size, 8);
  v.setPaint({});
  assert.deepEqual([...disposed.values()], [1, 1, 1, 1, 1, 1, 1, 1]);
  meshes.forEach((m, i) => { assert.equal(m.material.map, bases[i % 2]); assert.equal(m.material.emissiveMap, glows[i % 2]); });
  // a highlight shares them the same way
  v.setHighlight([2]);
  assert.equal(new Set(meshes.flatMap((m) => [m.material.map, m.material.emissiveMap])).size, 4);
  v.setHighlight(null);
  meshes.forEach((m, i) => assert.equal(m.material.map, bases[i % 2]));
}

// a fire's lamp shines only while its flames are shown, and an option of several nodes (the Earth's storms) switches them all
{
  const flames = group('Flames', 0), north = group('North', 0), south = group('South', 0);
  const v = Object.assign(viewer(), { options: {}, lights: [], ambient: [[{ intensity: 1 }, 1]], lightsOn: true, evenLight: false });
  v._options(group('root', 0, flames, north, south), { options: [
    { name: 'Fire', default: 'Out', none: 'Out', choices: [{ name: 'Burning', node: 'Flames' }] },
    { name: 'Storms', default: 'On', none: 'Off', choices: [{ name: 'On', node: 'North', with: ['South'] }] }] });
  v.lights = [{ light: { visible: true }, base: 1, when: 'on', option: ['Fire', 'Burning'] }];
  const lit = () => { v._applyLights(); return v.lights[0].light.visible; };
  assert.equal(lit(), false, 'the fire is out at first');
  assert.equal(v.ambient[0][0].intensity, 1, 'and the room is not dimmed for it');
  v.setOption('Fire', 'Burning');
  assert.equal(v.lights[0].light.visible, true, 'the lamp comes with the flames');
  v.setOption('Fire', 'Out');
  assert.equal(v.lights[0].light.visible, false, 'and goes with them');
  v.setOption('Storms', 'Off');
  assert.deepEqual([north.visible, south.visible], [false, false], 'both storms are gone');
}
"""


@unittest.skipUnless(NODE, "Node is not installed")
class ViewerParts(unittest.TestCase):
    def test_hover_cut_paint_and_options(self):
        with tempfile.TemporaryDirectory() as folder:
            script = Path(folder) / "viewer_parts.mjs"
            script.write_text(SCRIPT, encoding="utf-8")
            done = subprocess.run([NODE, str(script), SITE.as_uri() + "/"], capture_output=True, text=True, timeout=60, check=False)
        self.assertEqual(0, done.returncode, done.stderr)


if __name__ == "__main__":
    unittest.main()
