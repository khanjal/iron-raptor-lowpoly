// The 3D viewer: loads one GLB, frames it from the manifest's size, lights the flat palette colours, lets the visitor open the moving parts
// (doors, drawers, lids) and play a rig's clips; a walk-through building can be cut down to its lower storeys. No framework; three.js is vendored under
// vendor/three.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { fitDistance } from './framing.js';

const SCREEN = 'GlobalScreen'; // a surface an engine draws a picture on: its own UVs, not palette swatches
const GLASS = 'GlobalPaletteGlass'; // the blended twin of the palette material (art/scripts/common.py): windows, bottles, domes
const LEAF = 'GlobalPaletteLeaf'; // the double-sided one: single-face leaves
const SMOKE = 'GlobalPaletteSmoke'; // smoked windows: the same, far less see-through (common.py SMOKE_ALPHA)
const SMOKE_SHINE = 0.12; // and mirroring far less, so a dark pane stays dark
export const isPane = (name) => name === GLASS || name === SMOKE;
const GLASS_ROUGHNESS = 0.08; // as the exporter writes it (common.py GLASS_ROUGHNESS)
const GLASS_SHINE = 0.6; // how far the brightest reflection takes a pane towards white, seen square on (more at a slant, never all the way)
const GRID = 16; // the palette is a 16 x 16 grid of flat swatches (art/scripts/common.py)
const loader = new GLTFLoader();
const LAMP_SHINE = 5; // how far a lit lamp's own colour is brightened
const FADE = 0.8; // how far the swatches that are not highlighted go towards the neutral
const NEUTRAL = { light: '#c4c8cb', dark: '#454d55' }; // one that suits the stage in each scheme

// The swatch a UV points at: column u, row v from the top, as tools/paints.py counts them.
const swatchAt = (u, v) => Math.floor(u * GRID) + GRID * Math.floor(v * GRID);
// emitter colour names (art/scripts/emitters.py) -> light colours
const LIGHT_COLOURS = { warm: 0xffc97a, cool: 0xcfe4ff, flame: 0xff9a3c, red: 0xff3b30, green: 0x4cff7a, blue: 0x3b7cff, amber: 0xff9416, pink: 0xff6fb5 };

// The nodes of a model's option groups (manifest `options`: separate meshes shown one at a time, the buck's antler sets): group -> (choice -> node).
// Each group starts on its default choice, the others hidden; the stress page shows models this way too.
export function optionNodes(root, asset) {
  const groups = new Map();
  for (const g of asset.options || []) {
    // a choice is one node, or several shown together (`with`: the Earth's storms)
    const nodes = new Map(g.choices.map((c) => [c.name, [c.node, ...(c.with || [])].map((n) => root.getObjectByName(n)).filter(Boolean)]));
    groups.set(g.name, nodes);
  }
  dress(root, asset, Object.fromEntries((asset.options || []).map((g) => [g.name, g.default])));
  return groups;
}

// How the choices of a model's groups act on each other (the wardrobe bodies). A choice can leave other groups empty (`without`: no tie over a sweater), and while
// one that `covers` is shown (a jacket), one with a `tucked` node is shown by that, the little of a shirt that is seen, and not by its own.
// chosen: group -> the name of its choice.
function dress(root, asset, chosen) {
  const rows = (asset.options || []).flatMap((g) => g.choices.map((c) => ({ ...c, group: g.name, worn: c.name === chosen[g.name] })));
  const empty = new Set(rows.filter((c) => c.worn).flatMap((c) => c.without || []));
  for (const c of rows) c.worn &&= !empty.has(c.group);
  const covered = rows.some((c) => c.worn && c.covers);
  const show = (name, shown) => { const node = root.getObjectByName(name); if (node) node.visible = shown; };
  for (const c of rows) {
    for (const name of [c.node, ...(c.with || [])]) show(name, c.worn && !(c.tucked && covered));
    if (c.tucked) show(c.tucked, c.worn && covered);
  }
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
function paneShader(shader, most) {
  shader.fragmentShader = shader.fragmentShader
    .replace('#include <lights_fragment_maps>', '#include <lights_fragment_maps>\niblIrradiance = vec3( 0.0 );')
    .replace('#include <opaque_fragment>', 'outgoingLight = totalDiffuse + totalEmissiveRadiance;\n#include <opaque_fragment>')
    .replace('#include <premultiplied_alpha_fragment>', `
float seen = pow( clamp( radiance.g, 0.0, 1.0 ), 0.4545 );
float slant = 1.0 - abs( dot( normal, normalize( vViewPosition ) ) );
float shine = min( smoothstep( 0.4, 0.95, seen ) * ${most.toFixed(2)} * ( 1.0 + slant * slant ), 0.75 );
gl_FragColor.rgb *= 1.0 - 0.3 * ( 1.0 - smoothstep( 0.05, 0.45, seen ) );
gl_FragColor.rgb = mix( gl_FragColor.rgb, vec3( 0.93, 0.96, 0.98 ), shine );
gl_FragColor.a += ( 1.0 - gl_FragColor.a ) * shine * 0.5;
#include <premultiplied_alpha_fragment>`);
}

// (two functions, not two closures: three.js keeps one program per source text of onBeforeCompile)
function glassShader(shader) { paneShader(shader, GLASS_SHINE); }
function smokeShader(shader) { paneShader(shader, SMOKE_SHINE); }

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
  m.onBeforeCompile = m.name === SMOKE ? smokeShader : glassShader;
}

// material.clone() leaves out onBeforeCompile, which the glass needs.
export function copyMaterial(m) {
  const copy = m.clone();
  copy.onBeforeCompile = m.onBeforeCompile;
  return copy;
}

// A copy of the palette texture `base` with every swatch in `swap` ({index: '#rrggbb'}) painted over: a new texture, so whatever uses it is a new material
// to the renderer (stress.js shows what that does to batching).
export function paintedTexture(base, swap, fade = null) {
  const img = base.image, w = img.width, h = img.height, cell = Math.max(1, Math.round(w / GRID));
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const g = c.getContext('2d');
  g.drawImage(img, 0, 0);
  const fill = (i, hex) => { g.fillStyle = hex; g.fillRect((i % GRID) * cell, Math.floor(i / GRID) * cell, cell, cell); };
  for (const [k, hex] of Object.entries(swap)) fill(Number(k), hex);
  if (fade) {
    g.globalAlpha = FADE;
    for (let i = 0; i < GRID * GRID; i++) if (!fade.keep.has(i)) fill(i, fade.colour);
  }
  const t = new THREE.CanvasTexture(c);
  t.flipY = base.flipY; t.colorSpace = base.colorSpace; t.magFilter = base.magFilter; t.minFilter = base.minFilter; t.generateMipmaps = base.generateMipmaps;
  return t;
}

// The meshes under a part's node without the parts that ride on it: a lift car's own, which must not light its doors.
function partMeshes(node, defs) {
  if (node.isMesh) return [node, ...node.children.filter((c) => !(c.name in defs)).flatMap((c) => partMeshes(c, defs))];
  return node.children.filter((c) => !(c.name in defs)).flatMap((c) => partMeshes(c, defs));
}

// The front faces +Z: a model is first looked at from the front, a little to the right and above.
const FIRST_VIEW = [0.7, 0.42, 1];
const EYES_VIEW = [0.25, 0.85, -0.45]; // first-person hands: from above and a little behind, as their owner sees them, but further off

// How far open (0..1) a hinged part must be to clear the parts under it: past upright.
const clearOf = (st) => Math.min(1, 100 / Math.abs(st.limit));

export class Viewer {
  constructor(canvas, { glow = [], transparent = true, taken = () => ({ top: 0, bottom: 0 }) } = {}) {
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
    this.cut = Infinity; // the height from which a lift car is not shown
    this._painted = []; // the palettes and glow maps of the last repaint
    this.hover = null; // {role, swatch} under the mouse
    this.paint = {}; // swatch -> '#RRGGBB', as last given to setPaint
    this.highlight = null; // swatches that keep their colour while the rest are faded, or null
    this.evenLight = false;
    this.listed = new Set(); // swatches of the model's paintable parts
    this.clock = new THREE.Clock();
    this.ray = new THREE.Raycaster();
    this.pointer = new THREE.Vector2();
    this.onPartsChanged = () => {};
    this.onHover = () => {};
    this.onPick = () => {};
    this.taken = taken; // stage height -> pixels at its top and bottom that lie under the buttons and the hint
    this.free = 1; // the share of the height that is left
    this._home = null; // where the camera starts
    this._dir = null; // and the side it looks from, when not the first view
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
    this.refit();
  }

  // Put the model in the free part of the stage again: after a change of size, or when the hint got longer. A camera the visitor moved stays where it is.
  refit() {
    const w = Math.max(1, this.canvas.clientWidth), h = Math.max(1, this.canvas.clientHeight);
    const { top, bottom } = this.taken(h);
    this.free = (h - top - bottom) / h;
    this.camera.setViewOffset(w, h, 0, (bottom - top) / 2, w, h); // the middle of the view is the middle of the free part
    if (!this._home) return;
    const moved = this.camera.position.distanceTo(this._home.pos) + this.controls.target.distanceTo(this._home.target) > this._home.dist * 1e-3;
    this._placeHome();
    if (!moved) this._goHome();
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
    this._swatches(root);
    root.traverse((o) => { if (o.isSkinnedMesh) o.frustumCulled = false; }); // three.js measures a skinned mesh once, a clip can move it out of that
    this.listed = new Set((asset.paintable || []).flatMap((p) => [p.swatch, ...(p.with || [])]));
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
    this.paint = {};
    this.highlight = null;
    this.evenLight = false;
    this.canvas.style.cursor = '';
    if (this.shadow) { this.scene.remove(this.shadow); this.shadow.material.map.dispose(); this.shadow.material.dispose(); this.shadow.geometry.dispose(); this.shadow = null; }
    if (this.root) {
      this.scene.remove(this.root);
      const seen = new Set();
      const textures = new Set(this._painted); // and the originals: a painted or faded material has copies in their place
      this._painted = [];
      this.root.traverse((o) => {
        if (o.geometry) o.geometry.dispose();
        if (o.isSkinnedMesh) o.skeleton.dispose(); // its bone texture
        const mats = Array.isArray(o.material) ? o.material : [o.material].filter(Boolean);
        for (const m of mats) {
          if (seen.has(m)) continue;
          seen.add(m);
          for (const t of [m.map, m.emissiveMap, m.userData.basePalette, m.userData.baseGlow]) if (t) textures.add(t);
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
      if (m.name === SCREEN) return;
      m.flatShading = true;
      m.roughness = 1;
      m.metalness = 0;
      m.side = m.name === LEAF ? THREE.DoubleSide : THREE.FrontSide;
      if (isPane(m.name)) {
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
    this.paint = swap || {};
    this._repaint();
  }

  // Fade everything but these swatches (null: show all as painted).
  setHighlight(swatches) {
    const next = swatches ? new Set(swatches) : null;
    if ([...(next || [])].join() === [...(this.highlight || [])].join()) return;
    this.highlight = next;
    this._repaint();
  }

  _repaint() {
    if (!this.root) return;
    const dark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    const fade = this.highlight && { keep: this.highlight, colour: dark ? NEUTRAL.dark : NEUTRAL.light };
    const painted = Object.keys(this.paint).length > 0 || !!fade;
    const made = new Map(); // base palette -> {map, glow}
    this.root.traverse((o) => {
      if (!o.isMesh || !o.material?.map || o.material.name === SCREEN) return;
      const m = o.material;
      m.userData.basePalette ||= m.map;
      if (m.userData.baseGlow === undefined) m.userData.baseGlow = m.emissiveMap; // (a lamp's was stored as it was loaded)
      const base = m.userData.basePalette;
      let p = made.get(base);
      if (!p) { p = { map: painted ? paintedTexture(base, this.paint, fade) : base, glow: null }; made.set(base, p); }
      m.map = p.map; // one picture for another: the shader stays
      if (!m.userData.baseGlow) return;
      if (painted) p.glow ||= this._glowMap(p.map, this.highlight); // a faded swatch does not glow
      m.emissiveMap = p.glow || m.userData.baseGlow;
      if (m.userData.lamp) m.userData.dark = m.emissiveMap; // the picture it goes back to when the lights are off
    });
    for (const t of this._painted || []) t.dispose(); // the last call's, now on no material
    this._painted = painted ? [...made.values()].flatMap((p) => [p.map, p.glow]).filter(Boolean) : [];
    if (this.lamps?.length) this._applyLights(); // a lit lamp shines in the new picture
  }

  // Which swatches each mesh uses, worked out once from its UVs.
  _swatches(root) {
    root.traverse((o) => {
      const uv = o.isMesh && o.geometry.attributes.uv;
      if (!uv || o.material.name === SCREEN) return;
      const used = new Set();
      for (let i = 0; i < uv.count; i++) used.add(swatchAt(uv.getX(i), uv.getY(i)));
      o.userData.swatches = used;
    });
  }

  // The swatches used by the meshes that can be seen now (a hidden option's mesh does not count).
  visibleSwatches() {
    const seen = new Set();
    this.root?.traverse((o) => {
      if (o.userData.swatches && this._shown(o)) for (const s of o.userData.swatches) seen.add(s);
    });
    return seen;
  }

  _shown(object) {
    for (let o = object; o; o = o.parent) if (!o.visible) return false;
    return true;
  }

  _glowMap(map, keep = null) {
    const img = map.image;
    const w = img.width, h = img.height, cell = Math.max(1, Math.round(w / GRID));
    const c = document.createElement('canvas');
    c.width = w; c.height = h;
    const g = c.getContext('2d', { willReadFrequently: true });
    g.drawImage(img, 0, 0);
    const src = g.getImageData(0, 0, w, h), out = g.createImageData(w, h);
    for (const s of this.glow.filter((g2) => !keep || keep.has(g2.index))) {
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
      // a part whose marker says how brightly it shines keeps its own colours: many colours in one lamp, which a tint or a hard shine would turn alike
      if (e.part && e.shine) this.shines[e.part] = e.shine;
      else if (e.part) this.tints[e.part] = colour;
      const spot = e.shape === 'spot';
      const base = 3.2 * size * size * (e.intensity || 1);
      const light = spot ? new THREE.SpotLight(colour, base * 2, e.range, e.angle || 0.9, 0.55, 2) : new THREE.PointLight(colour, base, e.range, 2);
      const [x, y, z] = e.position;
      light.position.set(x, z, -y);
      if (spot) {
        const [ax, ay, az] = e.aim || [0, 0, -1]; // straight down unless the marker says where (model space, as its position)
        light.target.position.set(x + ax, z + az, -(y + ay));
        root.add(light.target);
      }
      root.add(light);
      this.lights.push({ light, base: light.intensity, flicker: !!e.flicker, when: e.when || 'on', option: e.option, phase: Math.random() * 10 }); // NOSONAR: visual flicker phase, not security
    }
  }

  setLights(on) { this.lightsOn = on; this._applyLights(); }

  // Even light: the room is not dimmed while colours are being picked. The model's lamps stay on, weaker, so that they do not bleach the colours beside them.
  setEvenLight(on) { this.evenLight = on; this._applyLights(); }

  _lampShare() { return this.evenLight ? 0.2 : 1; }

  // Lights on: the room gets dim enough for them to show. Lights off: back to the even light the palette colours are judged in.
  _applyLights() {
    const there = (l) => !l.option || !!this.options[l.option[0]]?.nodes.get(l.option[1])?.some((n) => n.visible); // a fire's lamp goes with its flames
    const dim = this.lightsOn && !this.evenLight && this.lights.some(there) ? 0.28 : 1;
    for (const [l, v] of this.ambient) l.intensity = v * dim;
    const open = Object.values(this.parts).some((p) => p.kind !== 'spin' && p.target > 0.5);
    for (const l of this.lights) {
      l.light.visible = this.lightsOn && there(l) && (l.when !== 'door_open' || open);
      l.light.intensity = l.base * this._lampShare();
    }
    // a lit lamp shines in its own palette colours, kept to the colour of its light (brightened, a pale lens would turn white); unlit it has the glow map every other part has
    for (const m of this.lamps || []) {
      m.userData.unlit ||= { strength: m.emissiveIntensity, colour: m.emissive.clone() };
      const { strength, colour } = m.userData.unlit;
      m.emissiveMap = this.lightsOn ? m.map : m.userData.dark;
      m.emissiveIntensity = this.lightsOn ? this.shines[m.userData.lamp] ?? LAMP_SHINE : strength;
      m.emissive = this.lightsOn ? new THREE.Color(this.tints[m.userData.lamp] ?? 0xffffff) : colour.clone();
      m.needsUpdate = true;
    }
  }

  // ---- options ---------------------------------------------------------------------------------------------------------------------------
  // Groups of separate meshes of which one is shown at a time (the buck's antler sets: manifest `options`); the default choice first.
  _options(root, asset) {
    for (const [name, nodes] of optionNodes(root, asset)) this.options[name] = { nodes };
    const chosen = Object.fromEntries((asset.options || []).map((g) => [g.name, g.default]));
    this.choose = (group, choice) => { chosen[group] = choice; dress(root, asset, chosen); };
  }

  // Show one choice of a group and hide the others; a name that is not a choice (null: the group's `none`, such as shed antlers) hides them all.
  setOption(group, choice) {
    if (!this.options[group]) return;
    this.choose(group, choice);
    this._applyLights();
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
    this.lamps = []; // the materials of the lamp nodes: nothing to open, lit by the Lights switch
    this.tints = {}; // lamp node -> the colour of its light, filled from the interactions file
    this.shines = {}; // lamp node -> its own shine, where the marker has one
    for (const [role, d] of Object.entries(defs)) {
      const node = root.getObjectByName(role);
      if (!node) continue;
      if (d.kind === 'lamp') {
        node.traverse((o) => {
          if (!o.isMesh) return;
          o.material = copyMaterial(o.material);
          o.material.userData.lamp = role;
          // (after the copy: a material's userData is copied as JSON)
          o.material.userData.baseGlow = o.material.userData.dark = o.material.emissiveMap;
          this.lamps.push(o.material);
        });
        continue;
      }
      const axis = new THREE.Vector3(...d.axis).normalize();
      const rest = d.rest || 0;
      const st = { role, node, kind: d.kind, axis, limit: d.limit, rest, under: d.under || [], follow: d.follow, pivot: d.pivot, meshes: [], s: 0, target: 0, storey: this._storeyOf(node) };
      this._shutPose(st);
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

  // The pose a part's `s` is measured from, and where it is on the way from it now.
  _shutPose(st) {
    const { node, axis, rest, limit } = st;
    if (st.kind === 'spin') {
      // a wheel: turns about its axis for as long as it is switched on (limit is one turn, 360, and does not matter here)
      st.baseQuat = node.quaternion.clone();
      st.angle = 0;
      return;
    }
    if (st.kind === 'hinge') {
      // the exported pose may already be a little open (the Damaged styles); take that out to get the shut pose, then s runs 0 (shut) .. 1 (open by `limit`)
      st.baseQuat = node.quaternion.clone().multiply(new THREE.Quaternion().setFromAxisAngle(axis, THREE.MathUtils.degToRad(-rest)));
    } else {
      st.basePos = node.position.clone().addScaledVector(axis, -rest);
    }
    st.s = st.target = limit ? rest / limit : 0;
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

  // A ram's halves (`follow`) are not moved on their own: the cylinder turns to stay aimed at the pin on the part that drives it, and the rod
  // slides out of it as far as that pin goes from the cylinder's pivot. Exact at every angle, so both ends stay on their pins.
  _follow(st) {
    const lead = this.parts[st.follow.part];
    if (!lead) return;
    const hinge = st.kind === 'hinge' ? st : this.parts[st.node.parent?.userData.part];
    if (!hinge) return;
    const foot = new THREE.Vector3(...hinge.pivot), pin = new THREE.Vector3(...st.follow.pin), turn = new THREE.Vector3(...lead.pivot);
    const moved = pin.clone().sub(turn).applyAxisAngle(lead.axis, THREE.MathUtils.degToRad(lead.limit * lead.s)).add(turn);
    const from = pin.sub(foot), to = moved.sub(foot);
    const swung = THREE.MathUtils.radToDeg(Math.atan2(from.clone().cross(to).dot(st.axis), from.dot(to)));
    const out = st.kind === 'hinge' ? swung : (to.length() - from.length()) * Math.sign(st.limit);
    const s = out / st.limit;
    if (Math.abs(s - st.s) < 1e-6) return;
    st.s = st.target = s;
    this._applyPart(st);
  }

  togglePart(role) {
    const st = this.parts[this.parts[role]?.follow?.part || role];
    if (!st) return;
    this._setTarget(st, st.target > 0.5 ? 0 : 1);
    this.onPartsChanged(this.partStates());
    this._applyLights();
  }

  // Opening a part opens what lies over it (its `under`) too; closing one closes every part it lies over.
  _setTarget(st, target) {
    st.target = target;
    if (target) {
      for (const role of st.under) if (this.parts[role]) this.parts[role].target = 1;
    } else {
      for (const p of Object.values(this.parts)) if (p.under.includes(st.role)) p.target = 0;
    }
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

  // What is under the pointer: {role, swatch} (role: the moving part, or null), or null. A hidden option's mesh is not there to the pointer, and glass
  // that is not a part of its own is looked through (a door's window still opens the door).
  _hitAt(ev) {
    if (!this.root) return null;
    const r = this.canvas.getBoundingClientRect();
    this.pointer.set(((ev.clientX - r.left) / r.width) * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1);
    this.ray.setFromCamera(this.pointer, this.camera);
    // three.js keeps the bounds a skinned mesh had when it was first measured and skips a ray outside them: measure it as it is posed now.
    this.root.traverse((o) => { if (o.isSkinnedMesh) o.boundingBox = o.boundingSphere = null; });
    let through = null;
    for (const h of this.ray.intersectObject(this.root, true)) {
      if (!this._shown(h.object)) continue; // three.js hits hidden meshes too: a storey that is taken off is not there
      const role = this._roleOf(h.object);
      const swatch = h.uv && h.object.material.name !== SCREEN ? swatchAt(h.uv.x, h.uv.y) : null; // a screen's UVs are its picture's
      if (h.object.userData.glass && !this.listed.has(swatch)) { through = through || role; continue; }
      return { role: through || role, swatch };
    }
    return through ? { role: through, swatch: null } : null;
  }

  _roleOf(object) {
    for (let o = object; o; o = o.parent) if (o.userData.part) return o.userData.part;
    return null;
  }

  _bindPointer() {
    let down = null;
    this.canvas.addEventListener('pointerdown', (e) => { down = e.button === 0 ? { x: e.clientX, y: e.clientY, t: performance.now() } : null; });
    this.canvas.addEventListener('pointerup', (e) => {
      if (!down) return;
      const moved = Math.hypot(e.clientX - down.x, e.clientY - down.y), dt = performance.now() - down.t;
      down = null;
      if (moved > 5 || dt > 500) return; // a drag, not a click
      this._tap(this._hitAt(e));
    });
    this.canvas.addEventListener('pointermove', (e) => {
      if (e.buttons || e.pointerType === 'touch') return;
      this._hoverPending = e;
    });
    this.canvas.addEventListener('pointerleave', () => { this._hoverPending = null; this._setHover(null); });
  }

  // A tap does one thing: a moving part opens or closes, anything else picks its colour (a door's colour is picked in the list).
  _tap(hit) {
    if (hit?.role) this.togglePart(hit.role);
    else if (hit && hit.swatch !== null) this.onPick(hit.swatch);
  }

  _setHover(hit) {
    if (hit?.role === this.hover?.role && hit?.swatch === this.hover?.swatch) return;
    const light = (r, v) => { const st = this.parts[r]; if (st) for (const m of st.meshes) m.material.color.setScalar(v); };
    if (this.hover?.role) light(this.hover.role, 1);
    this.hover = hit;
    if (hit?.role) light(hit.role, 1.3);
    this.canvas.style.cursor = hit ? 'pointer' : '';
    this.onHover(hit);
  }

  // ---- clips -----------------------------------------------------------------------------------------------------------------------------
  _clips(gltf, asset) {
    if (!gltf.animations.length) return;
    this.mixer = new THREE.AnimationMixer(this.root);
    for (const clip of gltf.animations) this.actions[clip.name] = this.mixer.clipAction(clip);
    for (const name of asset.once || []) this._once(this.actions[name]);
    const first = this.actions.Idle ? 'Idle' : gltf.animations[0].name;
    this.setClip(first, 0);
    this.mixer.timeScale = this.playing ? this.speed : 0; // still paused after another model
  }

  // a clip that goes from one pose to another: played once, its last pose held
  _once(action) {
    if (!action) return;
    action.setLoop(THREE.LoopOnce, 1);
    action.clampWhenFinished = true;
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
    // A model with an "origin" of its own (hands hung at the eyes) is framed on its posed points, wherever they are.
    if (asset.origin) this.root.updateMatrixWorld(true);
    const box = asset.rigged && !asset.origin ? new THREE.Box3() : new THREE.Box3().setFromObject(this.root, !!asset.origin);
    const centre = box.isEmpty() ? new THREE.Vector3(0, h / 2 + this._hoverGap(), 0) : box.getCenter(new THREE.Vector3());
    this.controls.minDistance = asset.storeys ? 0.5 : radius * 0.35; // into a building's rooms
    this.controls.maxDistance = radius * 10;
    const view = asset.origin ? EYES_VIEW : FIRST_VIEW;
    this._home = { size: this._reach(asset.size, centre), radius, target: centre.clone(), pos: new THREE.Vector3(), dist: 0, view };
    this._placeHome();
    this.camera.near = Math.max(0.0005, this._home.dist / 200);
    this.camera.far = this._home.dist * 40;
    this.camera.updateProjectionMatrix();
    this._goHome();
  }

  // Where the camera starts: far enough for the model to fit the stage, and to stay clear of the buttons and the hint.
  _placeHome() {
    const home = this._home;
    const half = THREE.MathUtils.degToRad(this.camera.fov) / 2, tan = Math.tan(half);
    const round = home.radius / Math.sin(Math.atan(tan * Math.min(1, this.camera.aspect)));
    const dir = this._dir || new THREE.Vector3(...home.view).normalize();
    home.dist = Math.max(round, fitDistance(home.size, dir.toArray(), tan * this.free, tan * this.camera.aspect)) * 1.05;
    home.pos.copy(home.target).addScaledVector(dir, home.dist);
  }

  // The model's size with room for what its clips do: a swimming walrus trails its flippers behind the middle of its rig. A few moments of every clip are
  // measured, on every fourth vertex; the first clip plays from its start again afterwards.
  _reach([w, h, d], centre) {
    if (!this.mixer) return [w, h, d];
    const p = new THREE.Vector3();
    let out = Math.hypot(w, d) / 2, up = h / 2;
    const measure = (o) => {
      const count = o.isMesh ? o.geometry.attributes.position.count : 0;
      for (let i = 0; i < count; i += 4) {
        o.getVertexPosition(i, p).applyMatrix4(o.matrixWorld).sub(centre);
        out = Math.max(out, Math.hypot(p.x, p.z));
        up = Math.max(up, Math.abs(p.y));
      }
    };
    for (const action of Object.values(this.actions)) {
      this.mixer.stopAllAction();
      action.reset().play();
      for (let i = 0; i < 6; i++) {
        action.time = (action.getClip().duration * i) / 6;
        this.mixer.update(0);
        this.root.updateMatrixWorld(true);
        this.root.traverse(measure);
      }
    }
    this.mixer.stopAllAction();
    this.setClip(this.clip, 0);
    this.mixer.update(0);
    this.root.updateMatrixWorld(true);
    return [2 * out, 2 * up, 0];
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

  // The next model to load is looked at from the side this one is looked at now (previous and next), or from the first view again.
  holdView() {
    if (this._home) this._dir = new THREE.Vector3().subVectors(this.camera.position, this.controls.target).normalize();
  }

  firstView() { this._dir = null; }

  resetView() {
    if (!this._home) return;
    this.firstView();
    this._placeHome();
    this._goHome();
  }

  _goHome() {
    this.camera.position.copy(this._home.pos);
    this.controls.target.copy(this._home.target);
    this.controls.update();
  }

  _groundShadow(asset) {
    if (asset.origin) return; // no floor under a model that hangs from somewhere else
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
    const box = asset.rigged ? new THREE.Box3() : new THREE.Box3().setFromObject(this.root);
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

  // A part with `under` (a box's short flaps, a saucer's ramp) has others over it when shut: those move out of the way first and wait until it has arrived.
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
    for (const l of this.lights) if (l.flicker) l.light.intensity = l.base * this._lampShare() * (0.8 + 0.2 * Math.sin(t * 23 + l.phase) * Math.sin(t * 7.3 + l.phase * 2));
  }

  _frame() {
    this._raf = requestAnimationFrame(this._frame);
    const dt = Math.min(this.clock.getDelta(), 0.1);
    if (this.mixer) this.mixer.update(dt);
    for (const st of Object.values(this.parts)) if (!st.follow) this._stepPart(st, dt);
    for (const st of Object.values(this.parts)) if (st.follow) this._follow(st);
    this._flickerLights();
    if (this._hoverPending) { this._setHover(this._hitAt(this._hoverPending)); this._hoverPending = null; }
    this.controls.update();
    if (this.storeys.length && this._home) this._followNear(); // (a first load has storeys before it is framed)
    this.renderer.render(this.scene, this.camera);
  }

  // A building can be zoomed into: the near plane comes in with the camera, or it would cut away the room being looked at. From far off it is as framed.
  _followNear() {
    const near = Math.max(0.02, Math.min(this._home.dist, this.camera.position.distanceTo(this.controls.target)) / 200);
    if (near === this.camera.near) return;
    this.camera.near = near;
    this.camera.updateProjectionMatrix();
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
