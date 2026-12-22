// The words a report carries about what is on screen, in the panel's terms. Pure, so the tests can run it (tests/test_site_report_links.py).
// parts are the viewer's partStates() with atStart added: whether that part was open (or turning) when the model loaded. Only changes are told.
export function reportWords({ options = [], look = [], clip = '', startClip = '', parts = [] }, limit = 600) {
  const changed = parts.filter((p) => p.open !== p.atStart);
  const group = (word, spin, open) => {
    const roles = changed.filter((p) => (p.kind === 'spin') === spin && p.open === open).map((p) => p.role);
    return roles.length ? `${word}: ${roles.join(', ')}` : '';
  };
  const items = [...options, ...look, clip === startClip ? '' : 'Clip: ' + clip,
    group('Open', false, true), group('Closed', false, false), group('Turning', true, true), group('Stopped', true, false)].filter(Boolean);
  const all = items.join('; ');
  if (all.length <= limit) return all;
  const kept = [];
  for (const item of items) {
    if ([...kept, item, '…'].join('; ').length > limit) break;
    kept.push(item);
  }
  return [...kept, '…'].join('; ');
}
