// The asset browser: search, categories, tag chips, a grid of thumbnails and the viewer panel. Reads manifest.json; deep links use the URL hash (#GV_Sedan_01).
import { Viewer } from './viewer.js';
import { reportWords } from './report.js';
import { Panel, el, partNames } from './panel.js';
import { insets } from './framing.js';
import { placeIn, keyStep, swipeStep, loadAhead, oneSpelling, tally } from './browse.js';

const $ = (id) => document.getElementById(id);

// Which tags are shown under which heading; anything else goes under "More tags".
const TAG_GROUPS = [
  ['Setting', ['modern', 'retro', 'classic', 'rural', 'urban', 'suburban', 'sci-fi', 'diner']],
  ['Condition', ['new', 'damaged', 'rotten', 'abandoned', 'fresh', 'weathered']],
  ['Color', ['red', 'blue', 'green', 'yellow', 'white', 'black', 'brown', 'grey', 'gray', 'cream', 'violet']],
];
const FEATURES = [['animated', 'Animated (clips)', (a) => a.clips.length > 0], ['opens', 'Has moving parts', (a) => movingRoles(a).length > 0], ['lit', 'Has lights', (a) => !!a.lights]];

const state = {
  assets: [], byId: new Map(), was: new Map(), wantPaint: null, wantTheme: null, themes: {}, glow: [], common: [], max: false,
  carry: null, q: '', category: '', tags: new Set(), features: new Set(),
  current: null, loaded: null, viewer: null, expanded: new Set(), cards: [], list: [], browsed: false,
};

// The panel is there before the viewer: the other versions of a model are links that work without WebGL.
const panel = new Panel({ onOpen: (id) => open(id), onPartner: (id) => openPartner(id), themes: () => state.themes, common: () => state.common });
state.optionWords = () => panel.optionWords();
state.lookWords = () => panel.lookWords();

// ---- data -------------------------------------------------------------------------------------------------------------------------------
// The manifest, or null (with the reason on the page) when it cannot be loaded.
async function loadManifest() {
  try {
    const r = await fetch('manifest.json');
    if (!r.ok) throw new Error(r.status);
    return await r.json();
  } catch (e) {
    $('count').textContent = 'Could not load manifest.json (' + e.message + '). Run tools/make_manifest.py, or serve the site folder over http.';
    return null;
  }
}

// Take the manifest into the state: the palettes, the themes, each asset's search text and the old ids that still open it.
function indexManifest(doc) {
  state.assets = doc.assets;
  state.glow = doc.palette?.glow || [];
  state.common = doc.palette?.common || [];
  state.themes = doc.themes || {};
  for (const a of state.assets) {
    a.haystack = [a.name, a.id, ...(a.aliases || []), a.type.replace(/[/-]/g, ' '), ...a.tags].join(' ').toLowerCase();
    a.haystack = oneSpelling(a.haystack);
    state.byId.set(a.id, a);
    for (const old of a.aliases || []) state.was.set(old, { asset: a }); // an id the model had before: old links and bookmarks still open it
    for (const p of a.paints || []) if (p.was) state.was.set(p.was, { asset: a, paint: p.name }); // a model that became a colour or a style keeps its old link
    for (const t of a.themes || []) if (t.was) state.was.set(t.was, { asset: a, theme: t.name });
  }
}

async function init() {
  const doc = await loadManifest();
  if (!doc) return;
  indexManifest(doc);
  readUrlState();
  if ((new URLSearchParams(location.search).get('cat') || '') !== state.category) writeUrlState();   // an old ?cat=alien link is rewritten to sci-fi, as an old #id is
  buildTree();
  buildChips();
  render();
  window.addEventListener('hashchange', syncFromHash);
  syncFromHash();
}

// ---- filtering --------------------------------------------------------------------------------------------------------------------------
function filters() {
  const features = FEATURES.map(([id, , has]) => ({ id, has, on: state.features.has(id) }));
  return { q: state.q, category: state.category, tags: state.tags, features };
}

// Every keystroke comes through here: all counts come from one pass over the models, and the cards stay in the page and are only shown or hidden.
function render() {
  const found = tally(state.assets, filters());
  state.list = found.list;
  showCards(new Set(found.list));
  $('count').textContent = found.list.length === state.assets.length ? `${found.list.length} models` : `${found.list.length} of ${state.assets.length} models`;
  $('empty').hidden = found.list.length > 0;
  const active = state.q || state.category || state.tags.size || state.features.size;
  $('clear').hidden = !active;
  updateTree(found.categories);
  updateChips(found);
  if (state.current) syncSteps();
}

function showCards(shown) {
  if (!state.cards.length) {
    state.cards = state.assets.map(card);
    state.cards.forEach((li, i) => { li.hidden = !shown.has(state.assets[i]); });
    $('grid').replaceChildren(...state.cards);
    return;
  }
  state.cards.forEach((li, i) => { const hide = !shown.has(state.assets[i]); if (li.hidden !== hide) li.hidden = hide; });
}

function card(a) {
  const img = el('img', { src: a.thumb, alt: '', loading: 'lazy', width: 256, height: 256 });
  img.addEventListener('error', () => { img.replaceWith(el('span', { class: 'muted', text: a.name[0] })); });
  const badges = el('div', { class: 'badges' });
  if (a.rigged && a.clips.length) badges.append(el('span', { class: 'badge', text: 'animated' }));
  if (movingRoles(a).length) badges.append(el('span', { class: 'badge', text: 'opens' }));
  if (a.variants.length) badges.append(el('span', { class: 'badge', text: a.variants.length + 1 + ' variants' }));
  const b = el('button', { type: 'button', onclick: () => open(a.id) },
    el('div', { class: 'img' }, img),
    el('div', { class: 'meta' }, el('div', { class: 'name', text: a.name }), el('div', { class: 'sub', text: a.type.split('/').slice(0, -1).join(' / ') || a.type }), badges));
  b.setAttribute('aria-label', a.name);
  return el('li', { class: 'card' + (state.current === a.id ? ' current' : ''), 'data-id': a.id }, b);
}

// ---- category tree ----------------------------------------------------------------------------------------------------------------------
function buildTree() {
  const root = { children: new Map(), path: '', count: 0 };
  for (const a of state.assets) {
    let n = root;
    const parts = a.type.split('/');
    parts.forEach((p, i) => {
      if (!n.children.has(p)) n.children.set(p, { children: new Map(), path: parts.slice(0, i + 1).join('/'), name: p, count: 0 });
      n = n.children.get(p);
    });
  }
  state.tree = root;
  $('tree').replaceChildren(treeList(root, true));
}

const LABELS = { 'sci-fi': 'Sci-fi' };   // names that keep their hyphen
function label(s) { return LABELS[s] || s.replaceAll('-', ' ').replace(/^./, (c) => c.toUpperCase()); }

function treeList(node, top) {
  const ul = el('ul');
  if (top) {
    ul.append(el('li', {}, el('button', { class: 'node', type: 'button', 'data-path': '', onclick: () => setCategory('') }, el('span', { class: 'caret' }), 'All models', el('span', { class: 'n' }))));
  }
  for (const child of [...node.children.values()].sort((a, b) => a.name.localeCompare(b.name))) {
    const li = el('li');
    const has = child.children.size > 0;
    const btn = el('button', { class: 'node', type: 'button', 'data-path': child.path, onclick: () => { setCategory(child.path); if (has) toggleExpand(child.path, true); } },
      el('span', { class: 'caret', text: has ? '▸' : '' }), label(child.name), el('span', { class: 'n' }));
    li.append(btn);
    if (has) { const sub = treeList(child, false); sub.hidden = true; sub.dataset.for = child.path; li.append(sub); }
    ul.append(li);
  }
  return ul;
}

function toggleExpand(path, force) {
  if (force) state.expanded.add(path); else if (state.expanded.has(path)) state.expanded.delete(path); else state.expanded.add(path);
  updateTree();
}

// Keep the chosen category's ancestors open.
function expandAncestors() {
  if (!state.category) return;
  const parts = state.category.split('/');
  for (let i = 1; i < parts.length; i++) state.expanded.add(parts.slice(0, i).join('/'));
}

function updateNode(b, counts) {
  const p = b.dataset.path;
  setText(b.querySelector('.n'), counts.get(p) || 0);
  b.setAttribute('aria-current', p === state.category ? 'true' : 'false');
  b.style.opacity = counts.get(p) ? '' : '.45';
  const caret = b.querySelector('.caret');
  if (caret.textContent) caret.textContent = state.expanded.has(p) ? '▾' : '▸';
}

function updateTree(counts = state.counts) {
  state.counts = counts;
  expandAncestors();
  for (const b of $('tree').querySelectorAll('.node')) updateNode(b, counts);
  for (const ul of $('tree').querySelectorAll('ul[data-for]')) ul.hidden = !state.expanded.has(ul.dataset.for);
}

function setCategory(path) {
  state.category = state.category === path ? '' : path;
  if (path === '') state.category = '';
  writeUrlState();
  render();
}

// ---- chips ------------------------------------------------------------------------------------------------------------------------------
function buildChips() {
  const all = new Map();
  for (const a of state.assets) for (const t of a.tags) all.set(t, (all.get(t) || 0) + 1);
  const used = new Set();
  const box = $('chips');
  box.replaceChildren();
  const group = (title, tags, extra) => {
    const wrap = el('div', { class: 'chip-group' }, el('h2', { text: title }));
    const chips = el('div', { class: 'chips' });
    for (const t of tags) chips.append(extra ? extra(t) : tagChip(t));
    wrap.append(chips);
    return wrap;
  };
  box.append(group('Features', FEATURES.map((f) => f[0]), (id) => featureChip(id)));
  for (const [title, tags] of TAG_GROUPS) {
    const present = tags.filter((t) => all.has(t));
    present.forEach((t) => used.add(t));
    if (present.length) box.append(group(title, present));
  }
  const rest = [...all.keys()].filter((t) => !used.has(t)).sort((a, b) => (a > b) - (a < b));
  const det = el('details', { class: 'more' }, el('summary', { text: `More tags (${rest.length})` }));
  const chips = el('div', { class: 'chips' });
  for (const t of rest) chips.append(tagChip(t));
  det.append(chips);
  box.append(det);
}

function tagChip(t) {
  return el('button', { class: 'chip', type: 'button', 'data-tag': t, 'aria-pressed': 'false', onclick: () => toggleTag(t) }, t, el('span', { class: 'n' }));
}
function featureChip(id) {
  const f = FEATURES.find((x) => x[0] === id);
  return el('button', { class: 'chip', type: 'button', 'data-feature': id, 'aria-pressed': 'false', onclick: () => toggleFeature(id) }, f[1], el('span', { class: 'n' }));
}

// The number on a chip is how many models a click on it would leave (or, if it is on, how many it leaves now).
function updateChips({ tags, features }) {
  for (const c of $('chips').querySelectorAll('.chip')) {
    const tag = c.dataset.tag, feat = c.dataset.feature;
    const on = tag ? state.tags.has(tag) : state.features.has(feat);
    const n = (tag ? tags.get(tag) : features.get(feat)) || 0;
    if (c.getAttribute('aria-pressed') !== String(on)) c.setAttribute('aria-pressed', on);
    setText(c.querySelector('.n'), n);
    c.classList.toggle('zero', n === 0 && !on);
  }
}

// Writes only what changed: there are thousands of chips.
function setText(node, value) {
  const text = String(value);
  if (node.textContent !== text) node.textContent = text;
}

function toggleTag(t) { state.tags.has(t) ? state.tags.delete(t) : state.tags.add(t); writeUrlState(); render(); }
function toggleFeature(f) { state.features.has(f) ? state.features.delete(f) : state.features.add(f); writeUrlState(); render(); }

// ---- url --------------------------------------------------------------------------------------------------------------------------------
// The hash is the open model (#GV_Sedan_01). The filters live in the query string, so a link can carry both.
function readUrlState() {
  const p = new URLSearchParams(location.search);
  state.q = p.get('q') || '';
  state.category = (p.get('cat') || '').replace(/^alien(?=\/|$)/, 'sci-fi');      // links made while the category was still called alien
  const known = new Set(state.assets.flatMap((a) => a.tags));
  const asTagged = (t) => (known.has(t) ? t : [...known].find((k) => oneSpelling(k) === oneSpelling(t)) || t);
  state.tags = new Set((p.get('tags') || '').split(',').filter(Boolean).map(asTagged));
  state.features = new Set((p.get('f') || '').split(',').filter(Boolean));
  $('search').value = state.q;
}
function writeUrlState() {
  const p = new URLSearchParams();
  if (state.q) p.set('q', state.q);
  if (state.category) p.set('cat', state.category);
  if (state.tags.size) p.set('tags', [...state.tags].join(','));
  if (state.features.size) p.set('f', [...state.features].join(','));
  const qs = p.toString();
  history.replaceState(null, '', location.pathname + (qs ? '?' + qs : '') + location.hash);
  updateReportLinks();
}

// ---- reporting --------------------------------------------------------------------------------------------------------------------------
// Links to the issue forms in .github/ISSUE_TEMPLATE. GitHub fills a form's text fields from the query by field id (tests/test_site_report_links.py).
// Only the model and the page's address go in: nothing about the person's browser or device.
const NEW_ISSUE = 'https://github.com/khanjal/iron-raptor-lowpoly/issues/new';
function issueUrl(template, fields) {
  const url = new URL(NEW_ISSUE);
  url.search = new URLSearchParams({ template, ...fields }).toString();
  return url.href;
}

// What the person changed or has open, in the panel's words; nothing until the model has loaded. The color and option words come from panel.js.
function chosenWords(a) {
  if (state.loaded !== a.id) return '';
  const v = state.viewer;
  return reportWords({
    options: [...state.optionWords(), ...panel.storeyWords()], look: state.lookWords(), clip: a.clips.length ? v.clip : '', startClip: a.clips.length ? panel.start.clip : '',
    parts: v.partStates().map((p) => ({ ...p, role: panel.partLabel(p.role), atStart: panel.start.open.has(p.role) })),
  });
}

function updateReportLinks() {
  // Without the query: it holds the search text and filters, and nothing a person typed goes along. The model only if it is a real one.
  const page = location.origin + location.pathname + (state.current ? '#' + state.current : '');
  $('site-report').href = issueUrl('site_problem.yml', { url: page });
  const a = state.byId.get(state.current);
  if (!a) return;
  const title = `${a.name}: `, words = chosenWords(a);
  const model = words ? `${a.id} (${words})` : a.id, what = `For ${a.name} (${a.id}): ` + (words ? `with ${words}. ` : '');
  $('v-report').href = issueUrl('model_problem.yml', { title, model });
  $('v-suggest').href = issueUrl('model_request.yml', { title, what });
}

// ---- viewer -----------------------------------------------------------------------------------------------------------------------------
function open(id) {
  if (location.hash.slice(1) !== id) location.hash = id; // hashchange does the rest
  else syncFromHash();
}

// A body's first-person hands, or the hands' body, in the colors chosen on this one.
function openPartner(id) {
  state.carry = state.loaded === state.current ? { id, ...panel.look() } : null;
  if (state.carry) history.replaceState({ ...panel.look(), id: state.current }, '');   // so that the browser's Back brings the colors back
  open(id);
}

// The model named in the address. A hash that does not decode (#%E0%) is left as it is: an unknown id.
function hashId() {
  const raw = location.hash.slice(1);
  try { return decodeURIComponent(raw); } catch (e) { console.warn('Not a model id:', e.message); return raw; }
}

function syncFromHash() {
  const id = hashId();
  let a = state.byId.get(id);
  if (!a && state.was.has(id)) { const w = state.was.get(id); a = w.asset; state.wantPaint = w.paint; state.wantTheme = w.theme; history.replaceState(null, '', location.pathname + location.search + '#' + a.id); }
  if (!a) { closeViewer(false); return; }
  show(a);
}

function show(a, keepView = false) {
  showAsset(a, keepView).catch((e) => { $('status').textContent = 'Could not open ' + a.name + ': ' + e.message; console.error(e); });
}

// Maximised: the viewer covers the page and the stage fills it (css .viewer.max). The choice is remembered for the next model and visit.
function setMax(on) {
  state.max = on;
  $('viewer').classList.toggle('max', on);
  $('maximize').textContent = on ? 'Shrink' : 'Expand';
  $('close').title = shrinksFirst() ? 'Shrink the preview' : 'Close the viewer';
  try { localStorage.setItem('lowpoly-max', on ? '1' : ''); } catch (e) { /* private window: not remembered */ }
  if (state.viewer) state.viewer.resize();
}

// Back and Esc: one step at a time, an expanded viewer shrinks first and a normal one closes. On a narrow screen a normal viewer fills the page too
// (css, max-width: 62rem), so shrinking would look like nothing happened: there it closes at once.
const shrinksFirst = () => state.max && !matchMedia('(max-width: 62rem)').matches;
function backOut() {
  if (shrinksFirst()) setMax(false); else closeViewer();
}

// ---- previous and next --------------------------------------------------------------------------------------------------------------------
const place = () => placeIn(state.list, state.assets, state.current);

function syncStep(button, to, word) {
  button.disabled = !to;
  button.setAttribute('aria-label', to ? `${word} model: ${to.name}` : `No ${word.toLowerCase()} model`);
  button.title = to ? to.name : '';
}

// The two buttons and "12 of 57". A button that is switched off under the focus hands it to the other one.
function syncSteps() {
  const at = place(), prev = $('v-prev'), next = $('v-next'), had = document.activeElement;
  syncStep(prev, at.prev, 'Previous');
  syncStep(next, at.next, 'Next');
  $('v-place').textContent = `${at.index + 1} of ${at.count}`;
  if (had === prev && prev.disabled) next.focus();
  if (had === next && next.disabled) prev.focus();
}

// One model back or on. The address is replaced, not added to, so the browser's back button still leaves the model in one press.
function browse(step) {
  if (!state.current || !step) return;
  const to = step < 0 ? place().prev : place().next;
  if (!to) return;
  state.browsed = true;
  state.wantPaint = state.wantTheme = null; // colours asked for by a link belong to that link's model
  history.replaceState(null, '', location.pathname + location.search + '#' + to.id);
  show(to, true);
  $('v-announce').textContent = `${to.name}, ${$('v-place').textContent}`;
}

// Closed after browsing: the list comes back at the model that was shown last, not at the one that was opened.
function returnToCard(id) {
  const button = document.querySelector(`.card[data-id="${CSS.escape(id)}"] button`);
  if (!button || button.parentElement.hidden) return;   // the filters leave it out
  button.parentElement.scrollIntoView({ block: 'nearest' });
  button.focus({ preventScroll: true });
}

function closeViewer(updateHash = true) {
  if (updateHash && location.hash) history.pushState(null, '', location.pathname + location.search);
  const last = state.current;
  state.current = null;
  updateReportLinks();
  $('viewer').hidden = true;
  $('layout').classList.remove('has-viewer');
  for (const c of document.querySelectorAll('.card.current')) c.classList.remove('current');
  if (last && state.browsed) returnToCard(last);
  state.browsed = false;
}

// Where the settings are scrolled to: always in the panel, the model above or beside it stays put.
const scrollPlace = () => document.querySelector('.panel').scrollTop;
const scrollTo = (place) => { document.querySelector('.panel').scrollTop = place; };

// What the buttons and the hint cover of a stage this high: the model is framed between them.
function taken(height) {
  const stage = $('canvas').getBoundingClientRect(), hint = $('hint').getBoundingClientRect();
  return insets(height, $('close').getBoundingClientRect().bottom - stage.top, hint.height ? hint.top - stage.top : height);
}

async function showAsset(a, keepView) {
  const before = state.byId.get(state.current);
  const sameFamily = before && (before.id === a.id || before.variants.includes(a.id));
  state.current = a.id;
  $('viewer').hidden = false;
  $('layout').classList.add('has-viewer');
  setMax(state.max);
  const scrolled = sameFamily ? scrollPlace() : 0; // another version of the model keeps the place in the settings
  $('filters').classList.remove('open');
  document.title = a.name + ' · Iron Raptor Lowpoly';
  for (const c of document.querySelectorAll('.card')) c.classList.toggle('current', c.dataset.id === a.id);
  fillDetails(a);
  scrollTo(scrolled);
  syncSteps();

  if (!state.viewer) {
    try { state.viewer = new Viewer($('canvas'), { glow: state.glow, taken }); }
    catch (e) { $('status').textContent = 'WebGL is not available here: ' + e.message; return; }
    window.lowpolyViewer = state.viewer; // handy in the browser console
    panel.attach(state.viewer);
  }
  if (keepView) state.viewer.holdView(); else state.viewer.firstView();
  state.viewer.resize();
  await loadModel(a);
}

// Load the model into the viewer. A load that another model has overtaken is dropped, its error too.
async function loadModel(a) {
  const stage = $('canvas').parentElement;
  stage.classList.add('loading');
  $('status').textContent = 'Loading…';
  try {
    const info = await state.viewer.load(a);
    if (!info || state.current !== a.id) return;
    $('status').textContent = '';
    stage.classList.remove('loading');
    const now = scrollPlace(); // the person may have scrolled while it loaded
    const carried = [state.carry, history.state].find((c) => c?.id === a.id);
    panel.render(a, info, carried || { paint: state.wantPaint, theme: state.wantTheme });
    if (history.state) history.replaceState(null, ''); // used once: a reload after "Start over" must not bring the old colors back
    state.viewer.refit(); // the hint may take two lines now
    scrollTo(now);
    state.wantPaint = state.wantTheme = state.carry = null;
    state.loaded = a.id;
    updateReportLinks();
    loadAhead(place().next?.glb);
  } catch (e) {
    if (state.current !== a.id) return;
    $('status').textContent = 'Could not load ' + a.glb + ': ' + e.message;
    console.error(e);
  }
}

// A breadcrumb click: close the viewer and show that category, opened in the tree like a click there. The filters the model passes (search, tags, features) are kept;
// if it does not pass them (a deep link with a query, a variant that lacks the tag) they are cleared, so the grid is never empty or hiding the model.
function jumpToCategory(a, path) {
  if (!tally([a], { ...filters(), category: '' }).list.length) { state.q = ''; $('search').value = ''; state.tags.clear(); state.features.clear(); }
  state.category = path;
  if ($('tree').querySelector(`ul[data-for="${CSS.escape(path)}"]`)) state.expanded.add(path);
  writeUrlState();
  render();
  closeViewer();
  window.scrollTo(0, 0);                          // narrow: the page scrolls
  document.querySelector('main').scrollTo(0, 0);  // wide: the list does
  const count = $('count');
  count.tabIndex = -1;
  count.focus({ preventScroll: true });   // the focused button went away with the viewer: put focus where the new list starts
}

function fillDetails(a) {
  $('v-name').textContent = a.name;
  const segs = a.type.split('/');          // the breadcrumbs: each level jumps to that category
  $('v-type').replaceChildren(...segs.flatMap((s, i) => [
    ...(i ? [el('span', { 'aria-hidden': 'true', text: ' › ' })] : []),
    el('button', { class: 'crumb', type: 'button', title: 'Show all in ' + label(s), 'aria-label': 'Show all in ' + label(s), onclick: () => jumpToCategory(a, segs.slice(0, i + 1).join('/')) }, label(s)),
  ]));
  $('v-tris').textContent = a.triangles.toLocaleString();
  $('v-size').textContent = `${fmt(a.size[0])} × ${fmt(a.size[2])} × ${fmt(a.size[1])} m (width × depth × height)`;
  $('v-id').textContent = a.id;
  $('v-traits').textContent = [a.rigged ? 'rigged' : 'static', movingRoles(a).length ? movingText(movingRoles(a).map((r) => partNames(r, a.parts[r]).label)) : null, lightsText(a.lights), a.clips.length ? 'clips: ' + a.clips.join(', ') : null].filter(Boolean).join('; ');
  $('v-download').href = a.glb;
  $('v-download').setAttribute('download', a.id + '.glb');
  state.loaded = null;      // the panel still shows the last model until this one has loaded
  updateReportLinks();
  const tags = $('v-tags');
  tags.replaceChildren(...a.tags.map((t) => el('button', { class: 'chip small-chip', type: 'button', onclick: () => { state.tags.add(t); writeUrlState(); render(); $('filters').classList.add('open'); closeViewer(); } }, t)));
  panel.showVariants(a, a.variants.map((id) => state.byId.get(id)).filter(Boolean));
  $('v-about').open = false;
  $('hint').hidden = false;
  $('hint').textContent = 'Drag to turn, scroll to zoom.';
}

// The parts that move: a lamp is a part the game lights, not one that opens.
function movingRoles(a) {
  return Object.keys(a.parts).filter((r) => a.parts[r].kind !== 'lamp');
}

// The moving parts by name in the details; a building's run to hundreds, so those are only counted (its storeys list them as pills).
function movingText(labels) {
  return labels.length > 60 ? `${labels.length} moving parts` : 'moving parts: ' + labels.join(', ');
}

function fmt(n) {
  if (n >= 10) return n.toFixed(1);
  return n >= 1 ? n.toFixed(2) : n.toFixed(3);
}
function lightsText(n) {
  if (!n) return null;
  return n === 1 ? '1 light' : n + ' lights';
}

// ---- wiring -----------------------------------------------------------------------------------------------------------------------------
let urlLater = 0;   // the address follows when the typing pauses: browsers limit how often it may change
$('search').addEventListener('input', (e) => {
  state.q = e.target.value.trim();
  render();
  clearTimeout(urlLater);
  urlLater = setTimeout(writeUrlState, 300);
});
$('search').addEventListener('change', () => { clearTimeout(urlLater); writeUrlState(); });   // leaving the box: before a card opened from it makes a new history entry
$('clear').addEventListener('click', () => { state.q = ''; state.category = ''; state.tags.clear(); state.features.clear(); $('search').value = ''; writeUrlState(); render(); });
$('home').addEventListener('click', (e) => { e.preventDefault(); $('clear').click(); closeViewer(); });
$('filters-toggle').addEventListener('click', () => {
  const on = $('filters').classList.toggle('open');
  $('filters-toggle').setAttribute('aria-expanded', on);
});
$('close').addEventListener('click', backOut);
$('maximize').addEventListener('click', () => setMax(!state.max));
$('reset-view').addEventListener('click', () => state.viewer?.resetView());
$('v-prev').addEventListener('click', () => browse(-1));
$('v-next').addEventListener('click', () => browse(1));
document.addEventListener('keydown', (e) => {
  const step = state.current ? keyStep(e) : 0;
  if (!step) return;
  e.preventDefault();
  browse(step);
});
// A swipe over the name strip; not over the picture, where dragging turns the model.
let swipeFrom = null;
const strip = document.querySelector('.panel-head');
strip.addEventListener('pointerdown', (e) => { swipeFrom = e.pointerType === 'touch' && e.isPrimary ? { x: e.clientX, y: e.clientY } : null; });
strip.addEventListener('pointercancel', () => { swipeFrom = null; });
strip.addEventListener('pointerup', (e) => {
  if (swipeFrom) browse(swipeStep(e.clientX - swipeFrom.x, e.clientY - swipeFrom.y));
  swipeFrom = null;
});
// Read the address again as a link is about to be used, however it was changed.
for (const id of ['v-report', 'v-suggest', 'site-report']) for (const type of ['pointerdown', 'focus', 'click']) $(id).addEventListener(type, updateReportLinks);
document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && state.current) backOut(); });
// On a wide window the list scrolls, not the page: with nothing focused, the scroll keys go to the list. After a click in a column the browser
// scrolls that column by itself, and behind an expanded model the list is not in view.
let clickedColumn = false;
document.addEventListener('pointerdown', (e) => { clickedColumn = Boolean(e.target.closest('#filters, main, .panel')); });
document.addEventListener('keydown', (e) => {
  if (clickedColumn || (state.current && state.max) || matchMedia('(max-width: 62rem)').matches) return;
  if (e.target === document.body && ['PageDown', 'PageUp', 'ArrowDown', 'ArrowUp', 'Home', 'End', ' '].includes(e.key)) document.querySelector('main').focus({ preventScroll: true });
});

try { state.max = localStorage.getItem('lowpoly-max') === '1'; } catch (e) { /* no storage: not maximised */ }
try { await init(); } catch (e) { $('count').textContent = 'Could not start the browser: ' + e.message; console.error(e); }
