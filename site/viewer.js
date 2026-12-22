// The 3D viewer: loads one GLB, frames it from the manifest's size, lights the flat palette colours, lets the visitor open the moving parts
// (doors, drawers, lids) and play a rig's clips; a walk-through building can be cut down to its lower storeys. No framework; three.js is vendored under
// vendor/three.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const GLASS = 'GlobalPaletteGlass'; // the blended twin of the palette material (art/scripts/common.py): windows, bottles, domes
const GLASS_ROUGHNESS = 0.08; // as the exporter writes it (common.py GLASS_ROUGHNESS)
const GLASS_SHINE = 0.6; // how far the brightest reflection takes a pane towards white, seen square on (more at a slant, never all the way)
const GRID = 16; // the palette is a 16 x 16 grid of flat swatches (art/scripts/common.py)
const loader = new GLTFLoader();
// emitter colour names (art/scripts/emitters.py) -> light colours
const LIGHT_COLOURS = { warm: 0xffc97a, cool: 0xcfe4ff, flame: 0xff9a3c, red: 0xff3b30, green: 0x4cff7a, pink: 0xff6fb5 };

// The nodes of a model's option groups (manifest `options`: separate meshes shown one at a time, the buck's antler sets): group -> (choice -> node).
// Each group starts on its default choice, the others hidden; the stress page shows models this way too.
export function optionNodes(root, asset) {
  const groups = new Map();
  for (const g of asset.options || []) {
    const nodes = new Map(g.choices.map((c) => [c.name, root.getObjectByName(c.node)]));
    for (const [name, node] of nodes) if (node) node.visible = name === g.default;
    groups.set(g.name, nodes);
  }
  return groups;
}

// What the glass mirrors: soft slanting bright windows and dark gaps all the way round and from top to bottom, so some pane catches one from any side and a
// large pane shows a diagonal across it. Grey only (the shader reads its brightness). One per renderer.
// It is handed to the materials as the plain picture: three.js filters it for reflections itself, and does so again after a lost WebGL context comes back.
const skies = new WeakMap();
function glassSky(renderer) {
  let sky = skies.get(renderer);
  if (sky) return sky;
  const w = 256, h = 128;
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const g = c.getContext('2d');
  const img = g.createImageData(w, h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const wave = Math.sin(2 * Math.PI * (6 * x / w + 2.5 * y / h)) + 0.35 * Math.sin(2 * Math.PI * (2 * x / w - 1.5 * y / h));
    const v = Math.round(255 * Math.min(1, Math.max(0, 0.5 + 0.55 * wave)));
    img.data.set([v, v, v, 255], 4 * (y * w + x));
  }
  g.putImageData(img, 0, 0);
  sky = new THREE.CanvasTexture(c);
  sky.mapping = THREE.EquirectangularReflectionMapping;
  sky.colorSpace = THREE.SRGBColorSpace;
  skies.set(renderer, sky);
  return sky;
}

function releaseGlassSky(renderer) {
  skies.get(renderer)?.dispose();
  skies.delete(renderer);
}

// The glass shader: the pane keeps the colour it has under the lamps (the sky lends it no light), and over that goes what it mirrors, drawn here rather
// than by three's own reflection, which is too faint on a thin pane to see and then blows out. A bright patch of sky mixes the pane towards a pale
// white and makes it less see-through; a dark patch shades it a little; the mix is capped, so it never turns solid white.
function glassShader(shader) {
  shader.fragmentShader = shader.fragmentShader
    .replace('#include <lights_fragment_maps>', '#include <lights_fragment_maps>\niblIrradiance = vec3( 0.0 );')
    .replace('#include <opaque_fragment>', 'outgoingLight = totalDiffuse + totalEmissiveRadiance;\n#include <opaque_fragment>')
    .replace('#include <premultiplied_alpha_fragment>', `
float seen = pow( clamp( radiance.g, 0.0, 1.0 ), 0.4545 );
float slant = 1.0 - abs( dot( normal, normalize( vViewPosition ) ) );
float shine = min( smoothstep( 0.4, 0.95, seen ) * ${GLASS_SHINE.toFixed(2)} * ( 1.0 + slant * slant ), 0.75 );
gl_FragColor.rgb *= 1.0 - 0.3 * ( 1.0 - smoothstep( 0.05, 0.45, seen ) );
gl_FragColor.rgb = mix( gl_FragColor.rgb, vec3( 0.93, 0.96, 0.98 ), shine );
gl_FragColor.a += ( 1.0 - gl_FragColor.a ) * shine * 0.5;
#include <premultiplied_alpha_fragment>`);
}

// Makes a mesh's glass see-through: it blends over what is behind it and does not hide it, and it is drawn after the solid parts. It is also glossy
// (it alone reflects a sky, so the solid palette colours stay flat), except on an insect, whose wings are thin membranes and stay matte.
export function glaze(mesh, renderer, asset) {
  const m = mesh.material;
  m.transparent = true;
  m.depthWrite = false;
  mesh.renderOrder = 1;
  if (asset.type.startsWith('animals/insect/')) return;
  m.premultipliedAlpha = true;
  m.roughness = GLASS_ROUGHNESS;
  m.envMap = glassSky(renderer);
  m.onBeforeCompile = glassShader;
}

// material.clone() leaves out onBeforeCompile, which the glass needs.
export function copyMaterial(m) {
  const copy = m.clone();
  copy.onBeforeCompile = m.onBeforeCompile;
  return copy;
}

// A copy of the palette texture `base` with every swatch in `swap` ({index: '#rrggbb'}) painted over: a new texture, so whatever uses it is a new material
// to the renderer (stress.js shows what that does to batching).
export function paintedTexture(base, swap) {
  const img = base.image, w = img.width, h = img.height, cell = Math.max(1, Math.round(w / GRID));
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const g = c.getContext('2d');
  g.drawImage(img, 0, 0);
  for (const [k, hex] of Object.entries(swap)) { const i = Number(k); g.fillStyle = hex; g.fillRect((i % GRID) * cell, Math.floor(i / GRID) * cell, cell, cell); }
  const t = new THREE.CanvasTexture(c);
  t.flipY = base.flipY; t.colorSpace = base.colorSpace; t.magFilter = base.magFilter; t.minFilter = base.minFilter; t.generateMipmaps = base.generateMipmaps;
  return t;
}

// The meshes under a part's node without the parts that ride on it: a lift car's own, which must not light its doors.
function partMeshes(node, defs) {
  if (node.isMesh) return [node, ...node.children.filter((c) => !(c.name in defs)).flatMap((c) => partMeshes(c, defs))];
  return node.children.filter((c) => !(c.name in defs)).flatMap((c) => partMeshes(c, defs));
}

// Whether a node and everything above it is visible.
function shown(node) {
  for (let o = node; o; o = o.parent) if (!o.visible) return false;
  return true;
}

// How far open (0..1) a hinged part must be to clear the parts under it: past upright.
const clearOf = (st) => Math.min(1, 100 / Math.abs(st.limit));

export class Viewer {
  constructor(canvas, { glow = [], transparent = true } = {}) {
    this.canvas = canvas;
    this.glow = glow; // [{name, index, hex}] swatches that light up
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: transparent, preserveDrawingBuffer: false });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    this.renderer.setClearColor(0x000000, 0);
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.toneMapping = THREE.NoToneMapping; // palette colours stay the colours in the palette

    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(35, 1, 0.01, 2000);
    // soft light: a sky/ground hemisphere does most of the work, so flat faces read as their palette colour; a key and a fill give the facets an edge
    const sky = new THREE.HemisphereLight(0xffffff, 0x8a8478, 1.55);
    this.scene.add(sky);
    const key = new THREE.DirectionalLight(0xfff4e6, 1.35);
    key.position.set(3, 5, 4);
    const fill = new THREE.DirectionalLight(0xdce8ff, 0.55);
    fill.position.set(-4, 2, -3);
    this.scene.add(key, fill);
    this.ambient = [[sky, 1.55], [key, 1.35], [fill, 0.55]]; // [light, normal intensity]: dimmed while the model's own lights are on

    this.lights = []; // {light, base, flicker, when, phase}: the model's own lights (its interactions file)
    this.lightsOn = true;

    this.controls = new OrbitControls(this.camera, canvas);
    this.controls.enableDamping = true;
    this.controls.dampingFactor = 0.12;
    this.controls.screenSpacePanning = true;

    this.root = null; // the loaded model
    this.shadow = null;
    this.mixer = null;
    this.actions = {};
    this.clip = null;
    this.speed = 1;
    this.playing = true;
    this.parts = {}; // role -> state
    this.options = {}; // option group -> { nodes: choice name -> node, choice }
    this.storeys = []; // a walk-through building's storey nodes, bottom first (manifest `storeys`)
    this.hover = null;
    this.clock = new THREE.Clock();
    this.ray = new THREE.Raycaster();
    this.pointer = new THREE.Vector2();
    this.onPartsChanged = () => {};
    this.onHover = () => {};
    this._bindPointer();
    this._frame = this._frame.bind(this);
    this._raf = requestAnimationFrame(this._frame);
    this._ro = new ResizeObserver(() => this.resize());
    this._ro.observe(canvas.parentElement || canvas);
    this.resize();
  }

  resize() {
    const p = this.canvas.parentElement || this.canvas;
    const w = Math.max(1, p.clientWidth), h = Math.max(1, p.clientHeight);
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
  }

  // ---- loading ---------------------------------------------------------------------------------------------------------------------------
  async load(asset) {
    const token = (this._token = Symbol());
    const gltf = await loader.loadAsync(asset.glb);
    if (token !== this._token) return null; // a newer load started
    this._clear();
    const root = gltf.scene;
    this.root = root;
    this.scene.add(root);
    this._materials(root, asset);
    this.storeys = (asset.storeys || []).map((s) => root.getObjectByName(s.node));
    this._parts(root, asset);
    this._options(root, asset);
    await this._lights(root, asset, token);
    if (token !== this._token) return null;
    this._applyLights(); // (also puts the room light back after a model that dimmed it)
    this._clips(gltf, asset);
    this._frameModel(asset);
    this._groundShadow(asset);
    return { clips: Object.keys(this.actions), parts: Object.keys(this.parts), lights: this.lights.length };
  }

  _clear() {
    this.mixer = null;
    this.actions = {};
    this.clip = null;
    this.parts = {};
    this.options = {};
    this.storeys = [];
    this.cut = Infinity;
    this.lights = [];
    this.hover = null;
    if (this.shadow) { this.scene.remove(this.shadow); this.shadow.material.map.dispose(); this.shadow.material.dispose(); this.shadow.geometry.dispose(); this.shadow = null; }
    if (this.root) {
      this.scene.remove(this.root);
      const seen = new Set(), textures = new Set(this._painted);
      this._painted = [];
      this.root.traverse((o) => {
        if (o.geometry) o.geometry.dispose();
        const mats = Array.isArray(o.material) ? o.material : [o.material].filter(Boolean);
        for (const m of mats) {
          if (seen.has(m)) continue;
          seen.add(m);
          for (const t of [m.map, m.emissiveMap, m.userData.basePalette, m.userData.baseGlow]) if (t?.isTexture) textures.add(t);
          m.dispose();
        }
      });
      for (const t of textures) t.dispose();
      this.root = null;
    }
  }

  // Flat, unlit-looking palette colours; the glow swatches get an emissive map so they shine. The palette is 16 x 16 swatches in a small image;
  // swatch i is column i % 16, row i / 16 from the top, and every UV points at the middle of one swatch, so a mask of the glow swatches lines up with it.
  _materials(root, asset) {
    const emissive = new Map(); // base-colour image -> emissive texture
    root.traverse((o) => {
      if (!o.isMesh) return;
      const m = o.material;
      m.flatShading = true;
      m.roughness = 1;
      m.metalness = 0;
      m.side = THREE.FrontSide;
      if (m.name === GLASS) {
        glaze(o, this.renderer, asset);
        o.userData.glass = true;
      }
      if (m.map && this.glow.length) {
        let tex = emissive.get(m.map.image);
        if (!tex) { tex = this._glowMap(m.map); emissive.set(m.map.image, tex); }
        m.emissiveMap = tex;
        m.emissive = new THREE.Color(0xffffff);
        m.emissiveIntensity = 1.25;
      }
      m.needsUpdate = true;
    });
  }

  // A colour variant of the model: every swatch in `swap` ({index: '#rrggbb'}) is painted over on a copy of the palette image, so the same mesh shows
  // another paint. An empty swap puts the original palette back. A painted palette gets its own glow map, so a repainted light shines in its new colour.
  // Materials are per part (a tower has hundreds) but the pictures are not: one painted palette and glow map per base map, for all that use it.
  setPaint(swap) {
    if (!this.root) return;
    const paint = Object.keys(swap || {}).length > 0;
    const made = new Map(); // base palette -> {map, glow}
    this.root.traverse((o) => {
      if (!o.isMesh || !o.material?.map) return;
      const m = o.material;
      m.userData.basePalette ||= m.map;
      m.userData.baseGlow ||= m.emissiveMap;
      const base = m.userData.basePalette;
      let p = made.get(base);
      if (!p) { p = { map: paint ? paintedTexture(base, swap) : base, glow: null }; made.set(base, p); }
      m.map = p.map; // one picture for another: the shader stays
      if (!m.userData.baseGlow) return;
      if (paint) p.glow ||= this._glowMap(p.map);
      m.emissiveMap = p.glow || m.userData.baseGlow;
    });
    for (const t of this._painted || []) t.dispose(); // the last call's, now on no material
    this._painted = paint ? [...made.values()].flatMap((p) => [p.map, p.glow]).filter(Boolean) : [];
  }

  _glowMap(map) {
    const img = map.image;
    const w = img.width, h = img.height, cell = Math.max(1, Math.round(w / GRID));
    const c = document.createElement('canvas');
    c.width = w; c.height = h;
    const g = c.getContext('2d', { willReadFrequently: true });
    g.drawImage(img, 0, 0);
    const src = g.getImageData(0, 0, w, h), out = g.createImageData(w, h);
    for (const s of this.glow) {
      const x0 = (s.index % GRID) * cell, y0 = Math.floor(s.index / GRID) * cell;
      for (let y = y0; y < y0 + cell; y++) for (let x = x0; x < x0 + cell; x++) {
        const i = (y * w + x) * 4;
        out.data[i] = src.data[i]; out.data[i + 1] = src.data[i + 1]; out.data[i + 2] = src.data[i + 2]; out.data[i + 3] = 255;
      }
    }
    // black (no emission) everywhere else
    for (let i = 0; i < out.data.length; i += 4) if (out.data[i + 3] === 0) out.data[i + 3] = 255;
    g.putImageData(out, 0, 0);
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.magFilter = THREE.NearestFilter;
    tex.minFilter = THREE.NearestFilter;
    tex.flipY = map.flipY;
    tex.generateMipmaps = false;
    return tex;
  }

  // ---- lights ----------------------------------------------------------------------------------------------------------------------------
  // The model's own lights come from its interactions file (models/<id>.interactions.json, positions in Blender space: glTF is (x, z, -y)). A light that is
  // `when: "on"` or "always" shines, a "door_open" one (the fridge) when a part is open, a one-off ("trigger") and a broken one (working: false) never.
  async _lights(root, asset, token) {
    if (!asset.interactions) return;
    let doc;
    try { doc = await (await fetch(asset.interactions)).json(); } catch (e) { console.warn('no interactions file', e); return; }
    if (token !== this._token) return;
    const size = Math.max(0.15, ...asset.size);
    for (const e of Object.values(doc.emitters || {})) {
      if (e.kind !== 'light' || e.working === false || e.when === 'trigger') continue;
      const colour = LIGHT_COLOURS[e.colour] || LIGHT_COLOURS.warm;
      const spot = e.shape === 'spot';
      const base = 3.2 * size * size * (e.intensity || 1);
      const light = spot ? new THREE.SpotLight(colour, base * 2, e.range, 0.9, 0.55, 2) : new THREE.PointLight(colour, base, e.range, 2);
      const [x, y, z] = e.position;
      light.position.set(x, z, -y);
      if (spot) { light.target.position.set(x, z - 1, -y); root.add(light.target); }
      root.add(light);
      this.lights.push({ light, base: light.intensity, flicker: !!e.flicker, when: e.when || 'on', phase: Math.random() * 10 }); // NOSONAR: visual flicker phase, not security
    }
  }

  setLights(on) { this.lightsOn = on; this._applyLights(); }

  // Lights on: the room gets dim enough for them to show. Lights off: back to the even light the palette colours are judged in.
  _applyLights() {
    const dim = this.lightsOn && this.lights.length ? 0.28 : 1;
    for (const [l, v] of this.ambient) l.intensity = v * dim;
    const open = Object.values(this.parts).some((p) => p.kind !== 'spin' && p.target > 0.5);
    for (const l of this.lights) l.light.visible = this.lightsOn && (l.when !== 'door_open' || open);
  }

  // ---- options ---------------------------------------------------------------------------------------------------------------------------
  // Groups of separate meshes of which one is shown at a time (the buck's antler sets: manifest `options`); the default choice first.
  _options(root, asset) {
    for (const g of asset.options || []) this.options[g.name] = { nodes: optionNodes(root, { options: [g] }).get(g.name) };
  }

  // Show one choice of a group and hide the others; a name that is not a choice (null: the group's `none`, such as shed antlers) hides them all.
  setOption(group, choice) {
    const st = this.options[group];
    if (!st) return;
    for (const [name, node] of st.nodes) if (node) node.visible = name === choice;
  }

  // ---- storeys ---------------------------------------------------------------------------------------------------------------------------
  // Show the storeys up to `top` (an index into the manifest's `storeys`) and hide everything above it; null shows the whole building.
  setStorey(top) {
    this.storeys.forEach((node, i) => { if (node) node.visible = top === null || i <= top; });
    // the floor of the lowest hidden storey, from the doors that stand on it: a lift car from there up is not shown (it is a child of the first storey)
    const above = Object.values(this.parts).filter((p) => top !== null && p.storey !== null && p.storey > top);
    this.cut = Math.min(Infinity, ...above.map((p) => p.node.getWorldPosition(new THREE.Vector3()).y));
    for (const st of Object.values(this.parts)) if (st.kind === 'lift') this._hideAboveCut(st);
    this._setHover(null);
  }

  _hideAboveCut(st) {
    st.node.visible = st.node.getWorldPosition(new THREE.Vector3()).y < this.cut - 1;
  }

  // The index of the storey a node is in, or null.
  _storeyOf(node) {
    for (let o = node; o; o = o.parent) if (this.storeys.includes(o)) return this.storeys.indexOf(o);
    return null;
  }

  // ---- moving parts ----------------------------------------------------------------------------------------------------------------------
  _parts(root, asset) {
    const defs = asset.parts || {};
    for (const [role, d] of Object.entries(defs)) {
      const node = root.getObjectByName(role);
      if (!node) continue;
      const axis = new THREE.Vector3(...d.axis).normalize();
      const rest = d.rest || 0;
      const st = { role, node, kind: d.kind, axis, limit: d.limit, rest, under: d.under || [], meshes: [], s: 0, target: 0, storey: this._storeyOf(node) };
      if (d.kind === 'spin') {
        // a wheel: turns about its axis for as long as it is switched on (limit is one turn, 360, and does not matter here)
        st.baseQuat = node.quaternion.clone();
        st.angle = 0;
        st.s = st.target = 0;
      } else if (d.kind === 'hinge') {
        // the exported pose may already be a little open (the Damaged styles); take that out to get the shut pose, then s runs 0 (shut) .. 1 (open by `limit`)
        st.baseQuat = node.quaternion.clone().multiply(new THREE.Quaternion().setFromAxisAngle(axis, THREE.MathUtils.degToRad(-rest)));
      } else {
        st.basePos = node.position.clone().addScaledVector(axis, -rest);
      }
      if (d.kind !== 'spin') st.s = st.target = d.limit ? rest / d.limit : 0;
      // what rides on a hinged or sliding part (a claw's prongs, a zip pull, a latch) lights with it; a car's doors are on their own
      const meshes = d.kind === 'lift' ? partMeshes(node, defs) : [];
      if (d.kind !== 'lift') node.traverse((o) => { if (o.isMesh) meshes.push(o); });
      for (const o of meshes) {
        o.material = copyMaterial(o.material); // own material, so hovering one part does not light the whole model
        st.meshes.push(o);
      }
      node.userData.part = role;
      this.parts[role] = st;
    }
  }

  _applyPart(st) {
    const amount = st.limit * st.s;
    if (st.kind === 'spin') {
      st.node.quaternion.copy(st.baseQuat).multiply(new THREE.Quaternion().setFromAxisAngle(st.axis, st.angle));
    } else if (st.kind === 'hinge') {
      st.node.quaternion.copy(st.baseQuat).multiply(new THREE.Quaternion().setFromAxisAngle(st.axis, THREE.MathUtils.degToRad(amount)));
    } else {
      st.node.position.copy(st.basePos).addScaledVector(st.axis, amount);
    }
    if (st.kind === 'lift') this._hideAboveCut(st);
  }

  togglePart(role) {
    const st = this.parts[role];
    if (!st) return;
    st.target = st.target > 0.5 ? 0 : 1;
    this.onPartsChanged(this.partStates());
    this._applyLights();
  }

  setAllParts(open) {
    // wheels are switched on one by one, and a lift car goes where it is sent
    for (const st of Object.values(this.parts)) if (st.kind !== 'spin' && st.kind !== 'lift') st.target = open ? 1 : 0;
    this.onPartsChanged(this.partStates());
    this._applyLights();
  }

  partStates() {
    return Object.values(this.parts).map((p) => ({ role: p.role, kind: p.kind, open: p.target > 0.5, storey: p.storey }));
  }

  _partAt(ev) {
    if (!this.root || !Object.keys(this.parts).length) return null;
    const r = this.canvas.getBoundingClientRect();
    this.pointer.set(((ev.clientX - r.left) / r.width) * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1);
    this.ray.setFromCamera(this.pointer, this.camera);
    const hits = this.ray.intersectObject(this.root, true);
    for (const h of hits) {
      if (!shown(h.object)) continue; // three.js hits hidden meshes too: a storey that is taken off is not there
      for (let o = h.object; o; o = o.parent) if (o.userData.part) return o.userData.part;
      if (h.object.userData.glass) continue; // a window on the body: look through it to the door or drawer behind
      return null; // the first thing hit was the body: a part behind it is not clickable
    }
    return null;
  }

  _bindPointer() {
    let down = null;
    this.canvas.addEventListener('pointerdown', (e) => { down = { x: e.clientX, y: e.clientY, t: performance.now() }; });
    this.canvas.addEventListener('pointerup', (e) => {
      if (!down) return;
      const moved = Math.hypot(e.clientX - down.x, e.clientY - down.y), dt = performance.now() - down.t;
      down = null;
      if (moved > 5 || dt > 500) return; // a drag, not a click
      const role = this._partAt(e);
      if (role) this.togglePart(role);
    });
    this.canvas.addEventListener('pointermove', (e) => {
      if (e.buttons || e.pointerType === 'touch') return;
      this._hoverPending = e;
    });
    this.canvas.addEventListener('pointerleave', () => { this._hoverPending = null; this._setHover(null); });
  }

  _setHover(role) {
    if (role === this.hover) return;
    const light = (r, v) => { const st = this.parts[r]; if (st) for (const m of st.meshes) m.material.color.setScalar(v); };
    if (this.hover) light(this.hover, 1);
    this.hover = role;
    if (role) light(role, 1.3);
    this.canvas.style.cursor = role ? 'pointer' : '';
    this.onHover(role);
  }

  // ---- clips -----------------------------------------------------------------------------------------------------------------------------
  _clips(gltf, asset) {
    if (!gltf.animations.length) return;
    this.mixer = new THREE.AnimationMixer(this.root);
    for (const clip of gltf.animations) this.actions[clip.name] = this.mixer.clipAction(clip);
    const first = this.actions.Idle ? 'Idle' : gltf.animations[0].name;
    this.setClip(first, 0);
    this.mixer.timeScale = this.speed;
  }

  setClip(name, fade = 0.25) {
    const next = this.actions[name];
    if (!next) return;
    const prev = this.clip ? this.actions[this.clip] : null;
    next.reset().play();
    if (prev && prev !== next) prev.crossFadeTo(next, fade, false);
    this.clip = name;
  }

  setSpeed(v) { this.speed = v; if (this.mixer) this.mixer.timeScale = this.playing ? v : 0; }
  setPlaying(on) { this.playing = on; if (this.mixer) this.mixer.timeScale = on ? this.speed : 0; }

  // ---- camera and floor ------------------------------------------------------------------------------------------------------------------
  _frameModel(asset) {
    const [w, h, d] = asset.size; // metres: width, height, depth
    const radius = Math.max(0.004, 0.5 * Math.hypot(w, h, d));
    // A static model is framed on its real bounds. A skinned one is posed by its rig, so three.js's box for it is not the model's: use the manifest's size,
    // with the rig's origin (the middle of the feet) on the floor, raised by the gap under a hovering one.
    const box = new THREE.Box3().setFromObject(this.root);
    const centre = asset.rigged || box.isEmpty() ? new THREE.Vector3(0, h / 2 + this._hoverGap(), 0) : box.getCenter(new THREE.Vector3());
    const fov = THREE.MathUtils.degToRad(this.camera.fov);
    const fitH = radius / Math.sin(fov / 2);
    const fitW = radius / Math.sin(Math.atan(Math.tan(fov / 2) * Math.min(1, this.camera.aspect)));
    const dist = Math.max(fitH, fitW) * 1.05;
    const dir = new THREE.Vector3(0.7, 0.42, 1).normalize(); // the front faces +Z: look at it from the front, a little to the right and above
    this.camera.near = Math.max(0.0005, dist / 200);
    this.camera.far = dist * 40;
    this.camera.updateProjectionMatrix();
    this.camera.position.copy(centre).addScaledVector(dir, dist);
    this.controls.target.copy(centre);
    this.controls.minDistance = asset.storeys ? 0.5 : radius * 0.35; // into a building's rooms
    this.controls.maxDistance = radius * 10;
    this.controls.update();
    this._home = { pos: this.camera.position.clone(), target: centre.clone() };
  }

  // How far a hovering rigged model's lowest point is above the floor at rest (0 for one that stands: a few centimetres do not count).
  _hoverGap() {
    let low = Infinity;
    this.root.traverse((o) => {
      if (!o.isSkinnedMesh) return;
      o.geometry.computeBoundingBox();
      low = Math.min(low, o.geometry.boundingBox.min.y);
    });
    return Number.isFinite(low) && low > 0.1 ? low : 0;
  }

  resetView() {
    if (!this._home) return;
    this.camera.position.copy(this._home.pos);
    this.controls.target.copy(this._home.target);
    this.controls.update();
  }

  _groundShadow(asset) {
    const [w0, h0, d] = asset.size;
    const w = asset.rigged ? Math.min(w0, Math.max(d, h0 * 0.5)) : w0; // (a person's width is the T-pose's arms)
    const c = document.createElement('canvas');
    c.width = c.height = 128;
    const g = c.getContext('2d');
    const grad = g.createRadialGradient(64, 64, 4, 64, 64, 62);
    grad.addColorStop(0, 'rgba(0,0,0,0.38)');
    grad.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = grad;
    g.fillRect(0, 0, 128, 128);
    const tex = new THREE.CanvasTexture(c);
    const box = new THREE.Box3().setFromObject(this.root);
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false }));
    mesh.rotation.x = -Math.PI / 2;
    const span = Math.max(w, d, 0.01) * 1.5;
    mesh.scale.set(span, span, 1);
    const c3 = asset.rigged || box.isEmpty() ? new THREE.Vector3() : box.getCenter(new THREE.Vector3());
    mesh.position.set(c3.x, (asset.rigged || box.isEmpty() ? 0 : Math.min(0, box.min.y)) + 0.002, c3.z);
    mesh.renderOrder = -1;
    this.shadow = mesh;
    this.scene.add(mesh);
  }

  // ---- loop ------------------------------------------------------------------------------------------------------------------------------
  // One step of a moving part: a spinning one turns while it is on, a door or drawer moves towards its target.
  _stepPart(st, dt) {
    if (st.kind === 'spin') {
      if (st.target > 0.5) {
        st.angle = (st.angle + dt * 6) % (Math.PI * 2); // about one turn a second, the way a wheel turns at walking pace
        this._applyPart(st);
      }
      return;
    }
    const goal = this._goal(st);
    if (st.s === goal || this._isCovered(st)) return;
    const step = dt / 0.45; // a door takes about half a second
    st.s = st.s < goal ? Math.min(goal, st.s + step) : Math.max(goal, st.s - step);
    this._applyPart(st);
  }

  // A part with `under` (a box's short flaps) lies below others when shut: those swing out of the way first and wait until it has arrived.
  _goal(st) {
    const waited = Object.values(this.parts).some((p) => p.under.includes(st.role) && p.s !== p.target);
    return waited ? Math.max(st.target, clearOf(st)) : st.target;
  }

  _isCovered(st) {
    return st.s !== st.target && st.under.some((role) => this.parts[role] && this.parts[role].s < clearOf(this.parts[role]));
  }

  _flickerLights() {
    if (!this.lights.length) return;
    const t = performance.now() / 1000;
    for (const l of this.lights) if (l.flicker) l.light.intensity = l.base * (0.8 + 0.2 * Math.sin(t * 23 + l.phase) * Math.sin(t * 7.3 + l.phase * 2));
  }

  _frame() {
    this._raf = requestAnimationFrame(this._frame);
    const dt = Math.min(this.clock.getDelta(), 0.1);
    if (this.mixer) this.mixer.update(dt);
    for (const st of Object.values(this.parts)) this._stepPart(st, dt);
    this._flickerLights();
    if (this._hoverPending) { this._setHover(this._partAt(this._hoverPending)); this._hoverPending = null; }
    this.controls.update();
    this.renderer.render(this.scene, this.camera);
  }

  // A PNG of what the camera sees now (for the thumbnails: tools/thumbs.html).
  snapshot() {
    this.controls.update();
    this.renderer.render(this.scene, this.camera);
    return this.canvas.toDataURL('image/png');
  }

  dispose() {
    cancelAnimationFrame(this._raf);
    this._ro.disconnect();
    this._clear();
    releaseGlassSky(this.renderer);
    this.renderer.dispose();
  }
}
