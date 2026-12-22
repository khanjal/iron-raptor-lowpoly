// Previous and next in the viewer: where the open model stands in the list, which keys and swipes move on, and loading the next file ahead.
// This file imports nothing, so the tests can run it in node (tests/test_site_browse.py).

const SWIPE_PX = 60; // shorter is a tap or a wobble

// The open model's place: in the list as it is filtered now, or in all models when it is not in that list (a link to a model the filters leave out).
export function placeIn(list, all, id) {
  const from = list.some((a) => a.id === id) ? list : all;
  const index = from.findIndex((a) => a.id === id);
  return { index, count: from.length, prev: index > 0 ? from[index - 1] : null, next: index >= 0 ? from[index + 1] || null : null };
}

// -1, 1 or 0 for a key press. Arrows with a modifier are the browser's (Alt+Left goes back), and a field or a slider keeps its own.
// A key held down counts once: every step loads a model.
export function keyStep(e) {
  if (e.repeat || e.altKey || e.ctrlKey || e.metaKey || e.shiftKey || e.target?.closest?.('input, select, textarea, [contenteditable]')) return 0;
  return { ArrowLeft: -1, ArrowRight: 1 }[e.key] || 0;
}

// -1, 1 or 0 for a finger's way: to the left is the next model, and a mostly upward or downward way is scrolling.
export function swipeStep(dx, dy) {
  if (Math.abs(dx) < SWIPE_PX || Math.abs(dx) < 2 * Math.abs(dy)) return 0;
  return dx < 0 ? 1 : -1;
}

// One file at a time goes into the browser's cache ahead of being asked for; not for someone who asks to save data. Only this site's own models:
// the name is taken out of the address and put into a fixed one.
let ahead = null;
export function loadAhead(url, connection = globalThis.navigator?.connection) {
  const name = /^models\/(\w+)\.glb$/.exec(url || '')?.[1];
  if (!name || connection?.saveData || name === ahead?.name) return;
  const file = new URL(`models/${encodeURIComponent(name)}.glb`, globalThis.document?.baseURI ?? 'http://localhost/');
  if (file.origin !== (globalThis.location?.origin ?? 'http://localhost')) return;
  ahead?.stop.abort();
  const stop = new AbortController();
  ahead = { name, stop };
  fetch(file, { signal: stop.signal, priority: 'low' }).then((r) => r.arrayBuffer()).catch(() => { /* quiet: opening the model loads it again */ });
}
