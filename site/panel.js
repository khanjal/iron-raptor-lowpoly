// The settings under the model: Variation (styles, options, other versions), Colors, Show (a building's storeys), Moving parts, Lights, Animation and "Start over". This file imports
// nothing, so the tests can run its pure functions in node (tests/test_site_panel.py); app.js hands it the viewer.

export const el = (tag, attrs = {}, ...kids) => {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === 'class') e.className = v;
    else if (k === 'text') e.textContent = v;
    else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else if (v !== false && v != null) e.setAttribute(k, v === true ? '' : v);
  }
  for (const kid of kids) if (kid != null) e.append(kid);
  return e;
};

const $ = (id) => document.getElementById(id);
const FLASH_MS = 900;

// ---- pure logic --------------------------------------------------------------------------------------------------------------------------
// The names the site shows are American: the manifest still says "Grey".
export const american = (s) => s.replaceAll('Grey', 'Gray').replaceAll('grey', 'gray');

const capitalize = (s) => s.charAt(0).toUpperCase() + s.slice(1);
const lastWord = (name) => name.split(' ').pop();

// Which of the presets (without the first, the base one) share a swatch, directly or through another preset: each set is a list of presets.
function linkedPresets(rest) {
  const parent = new Map();
  const find = (k) => {
    if (!parent.has(k)) parent.set(k, k);
    while (parent.get(k) !== k) k = parent.get(k);
    return k;
  };
  for (const p of rest) {
    const keys = Object.keys(p.swap);
    for (const k of keys) parent.set(find(k), find(keys[0]));
  }
  const groups = new Map();
  rest.forEach((p, i) => {
    const keys = Object.keys(p.swap);
    const root = keys.length ? find(keys[0]) : 'none' + i;
    if (!groups.has(root)) groups.set(root, []);
    groups.get(root).push(p);
  });
  return [...groups.values()];
}

const sharesLastWord = (group) => group.length > 1 && group.every((p) => p.name.includes(' ') && lastWord(p.name) === lastWord(group[0].name));

const makeRow = (label, presets, short) => ({
  label,
  presets: presets.map((p, i) => ({ name: p.name, label: american(i && short ? p.name.slice(0, p.name.lastIndexOf(' ')) : p.name), swap: p.swap })),
  swatches: new Set(presets.flatMap((p) => Object.keys(p.swap))),
});

// The rows of ready-made presets. Presets that paint separate things and name them alike ("Pale skin", "Black hair") make a row each, which combine;
// otherwise they are one row. Every row starts with the base preset.
export function presetRows(paints) {
  if (!paints?.length) return [];
  const [base, ...rest] = paints;
  const groups = linkedPresets(rest);
  if (groups.length > 1 && groups.every(sharesLastWord)) return groups.map((g) => makeRow(capitalize(lastWord(g[0].name)), [base, ...g], true));
  return [makeRow('Ready-made', paints, false)];
}

const swatchesOf = (part) => [part.swatch, ...(part.with || [])];

// Up to three distinct colors a preset gives the listed parts it changes; the base preset (index 0) shows the own colors of the parts its row changes.
export function presetDots(row, index, parts, visible) {
  const preset = row.presets[index];
  const changes = (s) => (index ? preset.swap[s] !== undefined : row.swatches.has(String(s)));
  const colors = parts.filter((p) => swatchesOf(p).some((s) => visible.has(s)) && swatchesOf(p).some(changes))
    .map((p) => (preset.swap[p.swatch] || p.hex).toUpperCase());
  return [...new Set(colors)].slice(0, 3);
}

export function presetShown(row, index, visible) {
  return index === 0 || Object.keys(row.presets[index].swap).some((s) => visible.has(Number(s)));
}

// The hand-picked colors that stay when a preset of this row is chosen: only the swatches some preset of the row changes are cleared.
export function handAfterPreset(hand, row) {
  return Object.fromEntries(Object.entries(hand).filter(([s]) => !row.swatches.has(s)));
}

// The hand-picked colors that go along to a model's partner (a body and its first-person hands), in two: those of swatches it has a part for, and the
// rest, which are put aside to go back with.
export function splitHand(hand, parts) {
  const has = new Set(parts.flatMap(swatchesOf).map(String));
  const all = Object.entries(hand || {});
  return [true, false].map((mine) => Object.fromEntries(all.filter(([s]) => has.has(s) === mine)));
}

// What is painted: the style, under the presets, under the hand colors. A null hand color means "the model's own", whatever a preset says.
export function shownSwap(style, presets, hand) {
  return Object.fromEntries(Object.entries({ ...style, ...presets, ...hand }).filter(([, hex]) => hex));
}

// A role as words, for a manifest that has no label: "Door_FL" -> "Door FL", "DoorFreezer" -> "Door freezer".
export function roleWords(role) {
  const words = role.replaceAll('_', ' ').replaceAll(/([a-z0-9])([A-Z])/g, '$1 $2').split(' ').filter(Boolean);
  return words.map((w, i) => (i && !/^[A-Z0-9]+$/.test(w) ? w.toLowerCase() : w)).join(' ');
}

export function partNames(role, def = {}) {
  const label = def.label || roleWords(role);
  return { label, group: def.group || label.split(' ')[0], short: def.short || label };
}

// The order people look for: doors before wheels, the front, top and left ones first, the rest by name or number.
const PLACES = ['Front', 'Upper', 'Top', 'Middle', 'Left', 'Lower', 'Bottom', 'Right', 'Rear'];
const GROUPS = ['Doors', 'Drawers', 'Lids', 'Other', 'Wheels'];
const rank = (list, word) => (list.includes(word) ? list.indexOf(word) : list.length);
export function partOrder(named) {
  const place = (n) => rank(PLACES, n.short.split(' ')[0]);
  const side = (n) => (n.short.endsWith('right') ? 1 : 0);
  return [...named].sort((x, y) => rank(GROUPS, x.group) - rank(GROUPS, y.group) || place(x) - place(y) || side(x) - side(y)
    || x.short.localeCompare(y.short, 'en', { numeric: true }));
}

// ---- the panel ---------------------------------------------------------------------------------------------------------------------------
export class Panel {
  viewer = null;
  asset = null;

  constructor({ onOpen, onPartner = onOpen, themes = () => ({}), common = () => [] }) {
    this.onOpen = onOpen;
    this.onPartner = onPartner;
    this.themes = themes;
    this.common = common;
    this._reset();
    $('start-over').addEventListener('click', () => this.startOver());
    $('reset-colors').addEventListener('click', () => this.resetColors());
    $('open-all').addEventListener('click', () => this.openAll());
    $('lights-toggle').addEventListener('click', () => this.toggleLights());
    $('clip').addEventListener('change', (e) => { this.viewer.setClip(e.target.value); this.syncStartOver(); });
    $('speed').addEventListener('input', (e) => { this.setSpeed(Number.parseFloat(e.target.value)); this.syncStartOver(); });
    $('play').addEventListener('click', () => { this.setPlaying(!this.viewer.playing); this.syncStartOver(); });
  }

  _reset() {
    this.start = null;
    this.parts = [];
    this.rows = [];
    this.chosen = [];
    this.hand = {};
    this.aside = {};
    this.theme = '';
    this.options = [];
    this.picked = new Map();
    this.storey = null;
    this.storeyButtons = [];
    this.colorRows = [];
    this.openRow = null;
    this.pointed = null;
    this.evenOff = false;
    this.visible = new Set();
    clearTimeout(this.flash);
  }

  attach(viewer) {
    this.viewer = viewer;
    viewer.onPartsChanged = () => this.syncParts();
    viewer.onHover = (hit) => this.hover(hit);
    viewer.onPick = (swatch) => this.pick(swatch);
  }

  // The other versions are links, so they are there as soon as the model is chosen, loaded or not.
  showVariants(a, variants) {
    const list = $('v-variant-list');
    const had = list.contains(document.activeElement);
    const all = variants.length ? [a, ...variants].sort((x, y) => x.id.localeCompare(y.id)) : [];
    list.replaceChildren(...all.map((v) =>
      el('button', { class: 'pill', type: 'button', 'aria-current': v.id === a.id ? 'true' : 'false', onclick: () => this.onOpen(v.id) }, v.name)));
    $('v-variants').hidden = all.length === 0;
    if (had) list.querySelector('[aria-current="true"]')?.focus();
    this.showPartner(a);
    this.syncVariation();
  }

  // From a body to its first-person hands and back.
  showPartner(a) {
    const box = $('v-partner');
    const had = box.contains(document.activeElement);
    const to = a.hands || a.body;
    const button = to && el('button', { class: 'pill', type: 'button', onclick: () => this.onPartner(to) }, a.hands ? 'First-person hands' : 'Whole body');
    box.replaceChildren(...(button ? [button] : []));
    box.hidden = !button;
    if (had) button?.focus();
  }

  // The colors chosen now, as render's `want`: the preset by name and the hand-picked colors.
  look() {
    const paint = this.rows.map((r, i) => (this.chosen[i] ? r.presets[this.chosen[i]].name : null)).find(Boolean);
    return { paint, hand: { ...this.aside, ...this.hand } };
  }

  // The model is loaded: build the controls. want = { paint, theme } from an old link, or { paint, hand } carried from the partner.
  render(a, info, want = {}) {
    const v = this.viewer;
    this._reset();
    this.asset = a;
    this.parts = a.paintable || [];
    this.options = a.options || [];
    this.rows = presetRows(a.paints);
    this.chosen = this.rows.map((r) => Math.max(0, r.presets.findIndex((p) => p.name === want.paint)));
    this.theme = (a.themes || []).some((t) => t.name === want.theme) ? want.theme : '';
    [this.hand, this.aside] = splitHand(want.hand, this.parts);
    this.visible = v.visibleSwatches();
    this.buildStyles(a.themes || []);
    this.buildOptions();
    this.buildPresets();
    this.buildColors();
    this.roles = info.parts;
    this.buildStoreys();
    this.buildParts();
    this.buildClips(info);
    this.apply();
    this.syncVisible();
    this.syncVariation();
    this.syncLights();
    this.syncEven(); // no color is open yet: the last model's note goes
    this.start = {
      chosen: want.hand ? this.chosen.map(() => 0) : [...this.chosen], theme: want.hand ? '' : this.theme, // carried colors: over means as drawn
      open: new Set(v.partStates().filter((p) => p.open).map((p) => p.role)),
      clip: v.clip, speed: v.speed, playing: v.playing, lights: v.lightsOn,
    };
    this.syncStartOver();
    this.setHint();
  }

  // ---- variation -------------------------------------------------------------------------------------------------------------------------
  buildStyles(themes) {
    $('v-themes').hidden = themes.length === 0;
    this.styleButtons = [{ name: '' }, ...themes].map((t) => el('button', { class: 'pill', type: 'button', 'data-style': t.name, onclick: () => this.setStyle(t.name) }, t.name || 'Classic'));
    $('v-theme-list').replaceChildren(...(themes.length ? this.styleButtons : []));
  }

  setStyle(name) {
    this.theme = name;
    this.apply();
    this.syncStartOver();
  }

  choiceOf(g) {
    return this.picked.has(g.name) ? this.picked.get(g.name) : g.default;
  }

  // The choice that leaves this group empty for as long as it is worn (a hoodie: no jacket over it), which the viewer then does not show.
  emptiedBy(g) {
    return this.options.map((o) => o.choices.find((c) => c.name === this.choiceOf(o))).find((c) => c?.without?.includes(g.name));
  }

  shownChoice(g) {
    return this.emptiedBy(g) ? null : this.choiceOf(g);
  }

  choiceName(g) {
    return this.shownChoice(g) ?? g.none;
  }

  buildOptions() {
    const fold = this.options.length > 4;
    this.optionSync = [];
    $('v-options').className = fold ? 'list' : '';
    $('v-options').replaceChildren(...this.options.map((g) => this.optionGroup(g, fold)));
  }

  optionGroup(g, fold) {
    const current = el('b', { class: 'current' });
    const pills = [...g.choices.map((c) => c.name), ...(g.none ? [null] : [])].map((name) => {
      const b = el('button', { class: 'pill', type: 'button' }, name ?? g.none);
      b.onclick = () => this.setOption(g.name, name);
      this.optionSync.push(() => {
        const other = this.emptiedBy(g);
        b.setAttribute('aria-pressed', this.shownChoice(g) === name);
        b.disabled = Boolean(other) && name !== null;
        b.title = b.disabled ? `Not with: ${other.name}` : '';
      });
      return b;
    });
    this.optionSync.push(() => { current.textContent = this.choiceName(g); });
    const list = el('div', { class: 'pills' }, ...pills);
    if (!fold) return el('div', { class: 'group' }, el('span', { class: 'label', text: g.name }), list);
    return el('details', { name: 'variation', class: 'fold' }, el('summary', {}, el('span', { class: 'label', text: g.name }), current), list);
  }

  setOption(group, name) {
    this.viewer.setOption(group, name);
    this.picked.set(group, name);
    this.visible = this.viewer.visibleSwatches();
    this.syncVisible();
    this.apply();
    this.syncStartOver();
  }

  syncVariation() {
    const shown = ['v-themes', 'v-partner', 'v-variants'].some((id) => !$(id).hidden) || this.options.length > 0;
    $('v-variation').hidden = !shown;
    $('v-variation-note').textContent = this.options.length > 4 ? this.options.length + ' choices' : 'changes the shape';
  }

  // ---- colors ----------------------------------------------------------------------------------------------------------------------------
  presetSwaps() {
    return Object.assign({}, ...this.rows.map((r, i) => r.presets[this.chosen[i]].swap));
  }

  currentSwap() {
    return shownSwap(this.themes()[this.theme] || {}, this.presetSwaps(), this.hand);
  }

  colorOf(part) {
    return (this.currentSwap()[part.swatch] || part.hex).toUpperCase();
  }

  isChanged(part) {
    return this.colorOf(part) !== part.hex.toUpperCase();
  }

  // Give a part (and the swatches that go with it) a color of its own; null puts back the model's own color.
  setColor(part, hex) {
    const under = { ...this.themes()[this.theme], ...this.presetSwaps() };
    for (const s of swatchesOf(part)) {
      if (hex) this.hand[s] = hex;
      else if (under[s]) this.hand[s] = null;
      else delete this.hand[s];
    }
    this.endFlash();
    this.apply();
    this.syncStartOver();
  }

  buildPresets() {
    this.presetButtons = this.rows.map((row, r) => row.presets.map((p, i) =>
      el('button', { class: 'pill paint', type: 'button', onclick: () => this.choosePreset(r, i) }, el('span', { class: 'dots', 'aria-hidden': 'true' }), p.label)));
    $('v-presets').replaceChildren(...this.rows.map((row, r) => el('div', { class: 'group', role: 'group', 'aria-label': row.label },
      el('span', { class: 'label', text: row.label }), el('div', { class: 'pills' }, ...this.presetButtons[r]))));
  }

  choosePreset(r, i) {
    this.chosen[r] = i;
    this.hand = handAfterPreset(this.hand, this.rows[r]);
    this.aside = {};
    this.endFlash();
    this.apply();
    this.syncStartOver();
  }

  buildColors() {
    this.colorRows = this.parts.map((part) => this.colorRow(part));
    $('v-color-list').replaceChildren(...this.colorRows.map((c) => c.node));
    $('v-colors').hidden = this.parts.length === 0;
  }

  colorRow(part) {
    const id = 'quick-' + part.swatch;
    const row = { part };
    row.swatch = el('span', { class: 'sw', 'aria-hidden': 'true' });
    row.button = el('button', { class: 'part-row', type: 'button', 'aria-expanded': 'false', 'aria-controls': id }, row.swatch, el('span', { class: 'part-name', text: part.part }));
    row.undo = el('button', { class: 'undo', type: 'button', 'aria-label': `Undo ${part.part} color`, title: `Undo ${part.part} color` }, 'changed ↺');
    const head = el('div', { class: 'part-head' }, row.button, row.undo);
    row.quick = this.quickColors(part, row);
    row.quick.id = id;
    row.quick.hidden = true;
    row.node = el('div', { class: 'part' }, head, row.quick);
    row.button.addEventListener('click', () => this.toggleRow(row));
    row.button.addEventListener('focus', () => { if (row.button.matches(':focus-visible')) this.flashPart(part); });
    row.undo.addEventListener('click', () => { row.button.focus(); this.setColor(part, null); });
    head.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') this.point(row); });
    head.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse') this.point(null); });
    return row;
  }

  quickColors(part, row) {
    const list = [{ name: 'Original', hex: part.hex }, ...this.common().map((c) => ({ name: american(c.name), hex: c.hex }))];
    row.radios = list.map((c, i) => {
      const input = el('input', { type: 'radio', name: 'quick-' + part.swatch, 'aria-label': c.name });
      input.addEventListener('change', () => this.setColor(part, i ? c.hex.toUpperCase() : null));
      return { input, hex: c.hex.toUpperCase(), label: el('label', { class: 'dot', title: c.name }, input, el('i', { style: 'background:' + c.hex })) };
    });
    row.custom = el('input', { type: 'color', 'aria-label': `Custom color for ${part.part}` });
    row.custom.addEventListener('input', (e) => this.setColor(part, e.target.value.toUpperCase()));
    row.customLabel = el('label', { class: 'pill custom' }, 'Custom…', row.custom);
    return el('div', { class: 'quick', role: 'group', 'aria-label': part.part + ' color' }, ...row.radios.map((r) => r.label), row.customLabel);
  }

  toggleRow(row) {
    this.showRow(this.openRow === row ? null : row);
  }

  showRow(row) {
    this.openRow = row;
    this.evenOff = false;
    for (const c of this.colorRows) {
      const open = c === row;
      c.quick.hidden = !open;
      c.button.setAttribute('aria-expanded', open);
      c.node.classList.toggle('open', open);
    }
    if (row) this.flashPart(row.part);
    else this.endFlash();
    this.syncEven();
  }

  // Pointing with the mouse keeps the rest of the model faded; opening a row or keyboard focus only shows which part it is for a moment.
  point(row) {
    this.pointed = row;
    if (row) this.evenOff = false;
    clearTimeout(this.flash);
    this.viewer.setHighlight(row ? swatchesOf(row.part) : null);
    this.syncEven();
    this.setHint(row ? 'Pointing at: ' + row.part.part : '');
  }

  flashPart(part) {
    clearTimeout(this.flash);
    this.viewer.setHighlight(swatchesOf(part));
    this.flash = setTimeout(() => { if (!this.pointed) this.viewer.setHighlight(null); }, FLASH_MS);
  }

  endFlash() {
    clearTimeout(this.flash);
    this.viewer.setHighlight(null);
  }

  // While a part is being looked at, the room is not dimmed for the model's own lamps (they stay on).
  syncEven() {
    const on = !this.evenOff && !!(this.openRow || this.pointed);
    this.viewer.setEvenLight(on);
    $('v-even').hidden = !(on && this.hasLights && this.viewer.lightsOn);
  }

  resetColors() {
    const hadFocus = document.activeElement === $('reset-colors');
    this.hand = {};
    this.aside = {};
    this.chosen = this.rows.map(() => 0);
    this.endFlash();
    this.apply();
    this.syncStartOver();
    if (hadFocus) this.colorRows.find((c) => !c.node.hidden)?.button.focus();
  }

  // Paint the model and bring the controls in step, without rebuilding any of them (focus stays put).
  apply() {
    this.viewer.setPaint(this.currentSwap());
    for (const c of this.colorRows) this.syncColorRow(c);
    this.presetButtons.forEach((list, r) => list.forEach((b, i) => b.setAttribute('aria-pressed', this.chosen[r] === i)));
    for (const b of this.styleButtons) b.setAttribute('aria-pressed', b.dataset.style === this.theme);
    for (const sync of this.optionSync) sync();
    $('reset-colors').hidden = !(this.chosen.some(Boolean) || this.parts.some((p) => this.isChanged(p)));
  }

  syncColorRow(c) {
    const color = this.colorOf(c.part);
    c.swatch.style.background = color;
    c.undo.hidden = !this.isChanged(c.part);
    const match = this.isChanged(c.part) ? c.radios.find((r, i) => i && r.hex === color) : c.radios[0];
    for (const r of c.radios) r.input.checked = r === match;
    c.custom.value = color.toLowerCase();
    c.customLabel.classList.toggle('on', !match);
  }

  // Only the parts that can be seen in the current choice are listed, with the presets that still change something.
  syncVisible() {
    for (const c of this.colorRows) c.node.hidden = !swatchesOf(c.part).some((s) => this.visible.has(s));
    if (this.openRow?.node.hidden) this.showRow(null);
    this.presetButtons.forEach((list, r) => list.forEach((b, i) => {
      b.hidden = !presetShown(this.rows[r], i, this.visible);
      b.querySelector('.dots').replaceChildren(...presetDots(this.rows[r], i, this.parts, this.visible).map((hex) => el('i', { style: 'background:' + hex })));
    }));
  }

  partFor(swatch) {
    return this.colorRows.find((c) => !c.node.hidden && swatchesOf(c.part).includes(swatch));
  }

  pick(swatch) {
    const row = this.partFor(swatch);
    if (!row) {
      this.setHint('This part keeps its color');
      return;
    }
    this.showRow(row);
    scrollWithin(row.node);
  }

  // ---- hint ------------------------------------------------------------------------------------------------------------------------------
  setHint(text = '') {
    $('hint').textContent = text || this.defaultHint();
  }

  defaultHint() {
    const a = this.asset;
    const color = a?.paintable?.length ? 'Tap a part to pick its color. ' : '';
    const open = a?.interactive ? ' Tap a door or lid to open it.' : '';
    return `${color}Drag to turn, scroll to zoom.${open}`;
  }

  hover(hit) {
    if (hit?.role) {
      const verb = { spin: 'start or stop', lift: 'send up or down' }[this.viewer.parts[hit.role]?.kind] || 'open or close';
      this.setHint(`Click to ${verb}: ${this.partLabel(hit.role)}`);
      return;
    }
    const row = hit && this.partFor(hit.swatch);
    this.setHint(row ? 'Click to color: ' + row.part.part : '');
  }

  // ---- storeys ---------------------------------------------------------------------------------------------------------------------------
  // A walk-through building: "Whole building" or up to a storey, with everything above it hidden (never the roof alone: that is the whole building).
  buildStoreys() {
    const storeys = this.asset.storeys || [];
    $('v-storeys').hidden = storeys.length === 0;
    const tops = storeys.length ? [null, ...storeys.slice(0, -1).map((s, i) => i)] : [];
    this.storeyButtons = tops.map((top) => el('button', { class: 'pill', type: 'button', 'aria-pressed': top === null, onclick: () => this.setStorey(top) }, top === null ? 'Whole building' : storeys[top].name));
    $('v-storey-list').classList.toggle('scrolls', storeys.length > 8);
    $('v-storey-list').replaceChildren(...this.storeyButtons);
  }

  setStorey(top) {
    this.storey = top;
    this.viewer.setStorey(top);
    this.storeyButtons.forEach((b, i) => b.setAttribute('aria-pressed', (i ? i - 1 : null) === top));
    this.buildParts();
    this.syncParts();
  }

  storeyWords() {
    return this.storey === null ? [] : ['Show: ' + this.asset.storeys[this.storey].name];
  }

  // ---- moving parts ----------------------------------------------------------------------------------------------------------------------
  partLabel(role) {
    return partNames(role, this.asset?.parts?.[role]).label;
  }

  // A building has too many parts for one list: only those of the top storey shown, and none with the whole building ("Open all" stays).
  buildParts() {
    const building = !!this.asset.storeys;
    const roles = building ? this.roles.filter((r) => this.viewer.parts[r].storey === this.storey) : this.roles;
    this.partButtons = [];
    this.spinAll = [];
    const list = $('v-part-list');
    const named = partOrder(roles.map((role) => ({ role, ...partNames(role, this.asset.parts[role]) })));
    $('v-parts').hidden = this.roles.length === 0;
    list.classList.toggle('scrolls', building);
    if (named.length <= 4) {
      list.replaceChildren(el('div', { class: 'pills' }, ...named.map((n) => this.partButton(n, n.label))));
      return;
    }
    const groups = new Map();
    for (const n of named) groups.set(n.group, [...(groups.get(n.group) || []), n]);
    list.replaceChildren(...[...groups].map(([name, members]) => this.partGroup(name, members)));
  }

  partButton(n, text) {
    const b = el('button', { class: 'pill', type: 'button', 'data-role': n.role, 'aria-label': n.label, onclick: () => this.viewer.togglePart(n.role) }, text);
    this.partButtons.push(b);
    return b;
  }

  partGroup(name, members) {
    const pills = members.map((n) => this.partButton(n, n.short));
    const spinning = members.filter((n) => this.viewer.parts[n.role].kind === 'spin').map((n) => n.role);
    if (spinning.length > 1) {
      const all = el('button', { class: 'pill', type: 'button', onclick: () => this.spin(spinning) }, 'Spin all');
      this.spinAll.push({ button: all, roles: spinning });
      pills.push(all);
    }
    return el('div', { class: 'group', role: 'group', 'aria-label': name }, el('span', { class: 'label', text: name }), el('div', { class: 'pills' }, ...pills));
  }

  isOpen(role) {
    return this.viewer.parts[role].target > 0.5;
  }

  spin(roles) {
    const on = roles.some((r) => !this.isOpen(r));
    for (const role of roles) if (this.isOpen(role) !== on) this.viewer.togglePart(role);
  }

  // Wheels are switched on one by one, and an elevator car goes where it is sent: "Open all" is for the doors, drawers and lids.
  swinging() {
    return this.viewer.partStates().filter((s) => s.kind !== 'spin' && s.kind !== 'lift');
  }

  openAll() {
    this.viewer.setAllParts(this.swinging().some((s) => !s.open));
  }

  syncParts() {
    for (const b of this.partButtons || []) b.setAttribute('aria-pressed', this.isOpen(b.dataset.role));
    for (const s of this.spinAll || []) s.button.setAttribute('aria-pressed', s.roles.every((r) => this.isOpen(r)));
    const swinging = this.swinging();
    $('open-all').hidden = swinging.length === 0; // a model with only wheels has nothing to open
    $('open-all').textContent = swinging.some((s) => !s.open) ? 'Open all' : 'Close all';
    this.syncStartOver();
  }

  // ---- lights and animation --------------------------------------------------------------------------------------------------------------
  buildClips(info) {
    const v = this.viewer;
    this.hasLights = !!info.lights;
    $('v-lights').hidden = !this.hasLights;
    $('v-clips').hidden = info.clips.length === 0;
    $('clip').replaceChildren(...info.clips.map((c) => el('option', { value: c, text: c })));
    if (info.clips.length) $('clip').value = v.clip;
    this.showSpeed(v.speed);
    $('play').textContent = v.playing ? 'Pause' : 'Play';
    this.syncParts();
  }

  showSpeed(speed) {
    $('speed').value = speed;
    $('speed-out').textContent = speed.toFixed(1) + '×';
  }

  setSpeed(speed) {
    this.viewer.setSpeed(speed);
    this.showSpeed(speed);
  }

  setPlaying(on) {
    this.viewer.setPlaying(on);
    $('play').textContent = on ? 'Pause' : 'Play';
  }

  syncLights() {
    const on = this.viewer.lightsOn;
    $('lights-toggle').setAttribute('aria-pressed', on);
    $('lights-toggle').textContent = on ? 'Lights on' : 'Lights off';
  }

  setLights(on) {
    this.viewer.setLights(on);
    this.syncLights();
  }

  toggleLights() {
    this.evenOff = true;
    this.setLights(!this.viewer.lightsOn);
    this.syncEven();
    this.syncStartOver();
  }

  // ---- start over ------------------------------------------------------------------------------------------------------------------------
  differs() {
    const s = this.start, v = this.viewer;
    const colors = Object.keys(this.hand).length > 0 || this.chosen.some((c, i) => c !== s.chosen[i]) || this.theme !== s.theme;
    const options = this.options.some((g) => this.picked.has(g.name) && this.picked.get(g.name) !== g.default);
    const parts = v.partStates().some((p) => p.open !== s.open.has(p.role));
    const clip = v.clip !== s.clip || v.speed !== s.speed || v.playing !== s.playing;
    return colors || options || parts || clip || this.storey !== null || (this.hasLights && v.lightsOn !== s.lights);
  }

  syncStartOver() {
    if (this.start) $('start-over').disabled = !this.differs();
  }

  // Everything as it was when the model opened; the camera stays where it is.
  startOver() {
    const s = this.start, v = this.viewer;
    this.showRow(null);
    for (const g of this.options) v.setOption(g.name, g.default);
    this.picked.clear();
    this.visible = v.visibleSwatches();
    this.hand = {};
    this.aside = {};
    this.chosen = [...s.chosen];
    this.theme = s.theme;
    this.syncVisible();
    this.apply();
    if (this.storey !== null) this.setStorey(null);
    for (const p of v.partStates()) if (p.open !== s.open.has(p.role)) v.togglePart(p.role);
    if (s.clip && v.clip !== s.clip) v.setClip(s.clip);
    if (s.clip) $('clip').value = s.clip;
    this.setSpeed(s.speed);
    this.setPlaying(s.playing);
    this.setLights(s.lights);
    this.syncStartOver();
    $('v-name').focus({ preventScroll: true }); // the button is disabled now: keep the focus at the top of the panel
  }

  // ---- words for the report links ------------------------------------------------------------------------------------------------------
  optionWords() {
    return this.options.filter((g) => this.picked.has(g.name) && this.picked.get(g.name) !== g.default).map((g) => `${g.name}: ${this.choiceName(g)}`);
  }

  lookWords() {
    const words = this.theme ? ['Style: ' + this.theme] : [];
    this.rows.forEach((r, i) => { if (this.chosen[i]) words.push('Color: ' + american(r.presets[this.chosen[i]].name)); });
    for (const c of this.colorRows) {
      if (c.node.hidden || this.hand[c.part.swatch] === undefined) continue;
      words.push(`${c.part.part}: ${this.hand[c.part.swatch] || 'original'}`);
    }
    return words;
  }
}

// Scroll the settings (never the model above them) just far enough to show the node.
function scrollWithin(node) {
  let box = node.parentElement;
  while (box && !(box.scrollHeight > box.clientHeight && /auto|scroll/.test(getComputedStyle(box).overflowY))) box = box.parentElement;
  if (!box) return;
  const r = node.getBoundingClientRect(), b = box.getBoundingClientRect();
  if (r.bottom > b.bottom) box.scrollTop += Math.min(r.bottom - b.bottom, r.top - b.top);
  else if (r.top < b.top) box.scrollTop -= b.top - r.top;
}
