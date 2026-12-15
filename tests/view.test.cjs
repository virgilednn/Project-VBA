const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const ROOT = path.resolve(__dirname, '..');
const read = (...parts) => fs.readFileSync(path.join(ROOT, ...parts), 'utf8');
const config = JSON.parse(read('config.json'));
const script = read('ui', 'view.js');

function element(dataset = {}, value = '') {
  return {
    dataset,
    value,
    attrs: {},
    children: {},
    hidden: false,
    textContent: '',
    setAttribute(key, value) { this.attrs[key] = value; },
    addEventListener(event, callback) { this[event] = callback; },
    querySelector(selector) { return this.children[selector] ?? null; },
    querySelectorAll(selector) { return this.children[selector] ?? []; },
    focus() { this.focused = true; },
  };
}

function keydown(target, key, extra = {}) {
  let prevented = false;
  target.keydown({
    key,
    ...extra,
    preventDefault() { prevented = true; },
  });
  return prevented;
}

function tripFixture(trip) {
  const panel = element({trip});
  const views = ['iso', 'plan'].map(view => element({view}));
  const viewPanels = ['iso', 'plan'].map(viewPanel => element({viewPanel}));
  const picker = element({}, '0');
  const slots = ['0', '1', '2'].map(palette => element({palette}));
  const details = ['0', '1', '2'].map(paletteDetail => element({paletteDetail}));
  const shapes = ['0', '1', '2'].map(scenePalette => element({scenePalette}));
  panel.children = {
    'button[data-view]': views,
    '[data-view-panel]': viewPanels,
    '[data-palette-select]': picker,
    'button[data-palette]': slots,
    '[data-palette-detail]': details,
    '[data-scene-palette]': shapes,
  };
  return {panel, views, viewPanels, picker, slots, details, shapes};
}

function columnFixture(cardSpecs) {
  const column = element();
  const columnCount = element();
  const columnEmpty = element();
  const cards = cardSpecs.map(spec => element(spec));
  column.children = {
    '[data-flow-card]': cards,
    '[data-column-count]': columnCount,
    '[data-column-empty]': columnEmpty,
  };
  return {column, columnCount, columnEmpty, cards};
}

test('Camion, vue et inspection restent synchronisés', () => {
  const fixture = tripFixture('1');
  const buttons = ['0', '1'].map(trip => element({trip}));
  const panels = [element({trip: '0'}), fixture.panel];
  panels[1].hidden = true;
  const document = element();
  document.children = {'button[data-trip]': buttons, 'article[data-trip]': panels};
  vm.runInNewContext(script, {document});

  buttons[1].click();
  assert.deepEqual(panels.map(panel => panel.hidden), [true, false]);
  assert.deepEqual(buttons.map(button => button.attrs['aria-pressed']), [false, true]);

  fixture.views[1].click();
  assert.deepEqual(fixture.viewPanels.map(panel => panel.hidden), [true, false]);
  assert.deepEqual(fixture.views.map(button => button.attrs['aria-pressed']), [false, true]);
  fixture.views[0].click();
  assert.deepEqual(fixture.viewPanels.map(panel => panel.hidden), [false, true]);

  fixture.slots[2].click();
  assert.equal(fixture.picker.value, '2');
  assert.deepEqual(fixture.details.map(detail => detail.hidden), [true, true, false]);
  assert.deepEqual(fixture.slots.map(slot => slot.attrs['aria-pressed']), [false, false, true]);
  assert.deepEqual(fixture.shapes.map(shape => shape.attrs['aria-pressed']), [false, false, true]);

  fixture.shapes[1].click();
  assert.equal(fixture.picker.value, '1');
  assert.deepEqual(fixture.details.map(detail => detail.hidden), [true, false, true]);
  assert.deepEqual(fixture.slots.map(slot => slot.attrs['aria-pressed']), [false, true, false]);
  assert.deepEqual(fixture.shapes.map(shape => shape.attrs['aria-pressed']), [false, true, false]);

  fixture.picker.value = '0';
  fixture.picker.change();
  assert.deepEqual(fixture.details.map(detail => detail.hidden), [false, true, true]);
  assert.deepEqual(fixture.slots.map(slot => slot.attrs['aria-pressed']), [true, false, false]);
  assert.deepEqual(fixture.shapes.map(shape => shape.attrs['aria-pressed']), [true, false, false]);
});

test('Le clavier sélectionne une palette et ignore les touches étrangères', () => {
  const fixture = tripFixture('0');
  const document = element();
  document.children = {'button[data-trip]': [], 'article[data-trip]': [fixture.panel]};
  vm.runInNewContext(script, {document});

  assert.equal(keydown(fixture.shapes[2], ' '), true);
  assert.equal(fixture.picker.value, '2');
  assert.deepEqual(fixture.details.map(detail => detail.hidden), [true, true, false]);

  assert.equal(keydown(fixture.shapes[0], 'Enter'), true);
  assert.equal(fixture.picker.value, '0');
  assert.equal(fixture.slots[0].attrs['aria-pressed'], true);

  assert.equal(keydown(fixture.shapes[1], 'ArrowRight'), false);
  assert.equal(fixture.picker.value, '0');

  assert.equal(keydown(fixture.shapes[1], ' ', {repeat: true}), true);
  assert.equal(fixture.picker.value, '0');
});

test('Un contrôle prioritaire ouvre le bon camion et déplace le focus', () => {
  const buttons = ['0', '1'].map(trip => element({trip}));
  const panels = ['0', '1'].map(trip => element({trip}));
  panels[1].hidden = true;
  const heading = element();
  panels[1].children.h2 = heading;
  const link = element({tripTarget: '1'});
  const orphan = element({tripTarget: '9'});
  const document = element();
  document.children = {
    'button[data-trip]': buttons,
    'article[data-trip]': panels,
    '[data-trip-target]': [link, orphan],
  };
  vm.runInNewContext(script, {document});

  for (const modifier of ['metaKey', 'ctrlKey', 'shiftKey', 'altKey']) {
    let prevented = false;
    link.click({[modifier]: true, preventDefault() { prevented = true; }});
    assert.equal(prevented, false);
    assert.equal(heading.focused, undefined);
    assert.deepEqual(panels.map(panel => panel.hidden), [false, true]);
  }
  assert.equal(orphan.click, undefined);
  let prevented = false;
  link.click({preventDefault() { prevented = true; }});
  assert.equal(prevented, true);
  assert.deepEqual(panels.map(panel => panel.hidden), [true, false]);
  assert.deepEqual(buttons.map(button => button.attrs['aria-pressed']), [false, true]);
  assert.equal(heading.focused, true);
});

test('Recherche accentuée, filtres cumulés, zéro résultat et réinitialisation', () => {
  const search = element();
  const truck = element({filter: 'truck'}, '*');
  const stage = element({filter: 'stage'}, '*');
  const count = element();
  const noResults = element();
  const reset = element();
  const first = columnFixture([
    {search: 'PL-001 TR-104 Saint-Étienne', truck: 'TR-104', stage: 'assigned'},
    {search: 'PL-002 TR-105 Lyon', truck: 'TR-105', stage: 'loading'},
  ]);
  const second = columnFixture([
    {search: 'PL-003 Non affectée', truck: '', stage: 'waiting'},
  ]);
  const document = element();
  document.children = {
    '[data-search-input]': search,
    '[data-filter]': [truck, stage],
    '[data-flow-column]': [first.column, second.column],
    '[data-result-count]': count,
    '[data-no-results]': noResults,
    '[data-filter-reset]': reset,
  };
  vm.runInNewContext(script, {document});

  assert.equal(count.textContent, 3);
  assert.deepEqual([first.columnCount.textContent, second.columnCount.textContent], [2, 1]);
  assert.equal(noResults.hidden, true);
  assert.equal(first.columnEmpty.hidden, true);
  assert.equal(second.columnEmpty.hidden, true);

  search.value = 'SAINT-ÉTIENNE';
  search.input();
  assert.deepEqual(first.cards.map(card => card.hidden), [false, true]);
  assert.deepEqual(second.cards.map(card => card.hidden), [true]);
  assert.deepEqual([first.columnCount.textContent, second.columnCount.textContent], [1, 0]);
  assert.equal(first.columnEmpty.hidden, true);
  assert.equal(second.columnEmpty.hidden, false);
  assert.equal(count.textContent, 1);
  assert.equal(noResults.hidden, true);

  search.value = '  pl-001   etienne ';
  search.input();
  assert.deepEqual(first.cards.map(card => card.hidden), [false, true]);
  assert.deepEqual(second.cards.map(card => card.hidden), [true]);

  search.value = 'introuvable';
  search.input();
  assert.equal(count.textContent, 0);
  assert.equal(noResults.hidden, false);
  assert.equal(first.columnEmpty.hidden, false);
  assert.equal(second.columnEmpty.hidden, false);

  reset.click();
  assert.equal(search.value, '');
  assert.equal(truck.value, '*');
  assert.equal(stage.value, '*');
  assert.equal(search.focused, true);
  assert.equal(count.textContent, 3);
  assert.equal(noResults.hidden, true);
  assert.equal(first.columnEmpty.hidden, true);
  assert.equal(second.columnEmpty.hidden, true);
  assert.deepEqual(first.cards.map(card => card.hidden), [false, false]);

  truck.value = 'TR-104';
  stage.value = 'assigned';
  truck.change();
  assert.deepEqual(first.cards.map(card => card.hidden), [false, true]);
  assert.deepEqual(second.cards.map(card => card.hidden), [true]);
  assert.equal(count.textContent, 1);

  stage.value = 'waiting';
  stage.change();
  assert.equal(count.textContent, 0);
  assert.equal(noResults.hidden, false);

  truck.value = '';
  truck.change();
  assert.deepEqual(first.cards.map(card => card.hidden), [true, true]);
  assert.deepEqual(second.cards.map(card => card.hidden), [false]);
  assert.equal(count.textContent, 1);
  assert.equal(noResults.hidden, true);
});

function assertOffline(content, label) {
  assert.doesNotMatch(content, /https?:\/\//i, label + ' : URL distante');
  assert.doesNotMatch(content, /@import/i, label + ' : import distant');
  assert.doesNotMatch(content, /\b(?:src|href)\s*=\s*["']\/\//i, label + ' : URL sans schéma');
  assert.doesNotMatch(content, /url\(\s*["']?\/\//i, label + ' : ressource distante');
}

test('Ressources locales, pages autonomes et lot cohérent', () => {
  for (const asset of ['layout.html', 'style.css', 'view.js', 'logo.svg', 'truck.svg']) {
    assertOffline(read('ui', asset), 'ui/' + asset);
  }
  const paths = config.paths;
  const pages = {
    dashboard: read(paths.output, paths.dashboard),
    flow: read(paths.output, paths.flow),
  };
  for (const [key, html] of Object.entries(pages)) {
    assertOffline(html, key);
    assert.match(html, /<style>[\s\S]+<\/style>/, key + ' sans CSS incorporé');
    assert.match(html, /<script>[\s\S]+<\/script>/, key + ' sans script incorporé');
    assert.doesNotMatch(html, /<link\b/i, key + ' avec feuille externe');
    assert.doesNotMatch(html, /<script[^>]*\bsrc=/i, key + ' avec script externe');
  }
  const source = html => (html.match(/Source <code>([^<]+)<\/code>/) || [])[1];
  const stamp = html => (html.match(/Généré le ([^<]+)/) || [])[1];
  assert.equal(source(pages.dashboard), paths.input);
  assert.equal(source(pages.flow), paths.input);
  assert.ok(stamp(pages.dashboard));
  assert.equal(stamp(pages.dashboard), stamp(pages.flow));
  assert.ok(pages.dashboard.includes('href="' + paths.flow + '"'));
  assert.ok(pages.dashboard.includes('href="' + paths.dashboard + '"'));
  assert.ok(pages.flow.includes('href="' + paths.dashboard + '"'));
  assert.ok(pages.flow.includes('href="' + paths.flow + '"'));
});

test('Aucune règle métier côté JS, rendu Python complet', () => {
  for (const api of ['fetch', 'XMLHttpRequest', 'WebSocket', 'EventSource', 'sendBeacon', 'localStorage', 'sessionStorage']) {
    assert.doesNotMatch(script, new RegExp('\\b' + api + '\\b'), 'view.js appelle ' + api);
  }
  assert.doesNotMatch(
    script,
    /\b(?:heavy|large|near|absent|waiting|assigned|loading|alert|priority|summary|percent|weight|volume|stage|order)\b/i,
    'view.js contient du vocabulaire métier'
  );
  assert.doesNotMatch(script, /Surcharge|Conforme|Critique|Vigilance|Charge moyenne|Palettes prêtes/i);
  assert.doesNotMatch(script, /toFixed|Math\.(?:round|floor|ceil)/);

  const paths = config.paths;
  const dashboard = read(paths.output, paths.dashboard);
  const flow = read(paths.output, paths.flow);
  assert.match(dashboard, /class="metric panel average"[\s\S]*69 %/);
  assert.match(dashboard, /class="badge /);
  assert.match(dashboard, /class="priority level-1">Critique</);
  assert.match(dashboard, /style="width:100\.00%"/);
  assert.match(dashboard, /103 %/);
  assert.match(flow, /class="badge /);
  assert.match(flow, /data-result-count>17</);
  assert.equal((flow.match(/data-flow-card /g) || []).length, 17);
  for (const [key, expected] of [['waiting', 1], ['assigned', 4], ['loading', 6], ['alert', 6]]) {
    const pattern = new RegExp('data-stage="' + key + '"', 'g');
    assert.equal((flow.match(pattern) || []).length, expected, 'étape ' + key);
  }
});

test('Plan, détail, contrôles et schéma partagent les mêmes index', () => {
  const dashboard = read(config.paths.output, config.paths.dashboard);
  const ids = [...dashboard.matchAll(/\bid="([^"]+)"/g)].map(match => match[1]);
  assert.equal(new Set(ids).size, ids.length, 'identifiants HTML en double');
  const idSet = new Set(ids);
  for (const match of dashboard.matchAll(/aria-(?:controls|labelledby)="([^"]+)"/g)) {
    for (const ref of match[1].split(/\s+/)) {
      assert.ok(idSet.has(ref), 'référence ARIA absente : ' + ref);
    }
  }
  const panels = [...dashboard.matchAll(/<article data-trip="(\d+)"([^>]*)>([\s\S]*?)<\/article>/g)];
  assert.equal(panels.length, 4);
  const panelIndexes = [];
  for (const match of panels) {
    const index = match[1];
    const body = match[3];
    panelIndexes.push(index);
    const slots = [...body.matchAll(/data-palette="(\d+)"/g)].map(item => item[1]);
    const details = [...body.matchAll(/data-palette-detail="(\d+)"/g)].map(item => item[1]);
    const options = [...body.matchAll(/<option value="(\d+)">/g)].map(item => item[1]);
    const shapes = [...body.matchAll(/data-scene-palette="(\d+)"/g)].map(item => item[1]);
    assert.ok(options.length > 0);
    assert.deepEqual(slots, options, 'emplacements du camion ' + index);
    assert.deepEqual(details, options, 'détails du camion ' + index);
    assert.deepEqual(shapes, options, 'formes du camion ' + index);
    assert.equal(match[2].includes(' hidden'), index !== '0', 'panneau initial ' + index);
    if (index === '0') {
      assert.equal((body.match(/<g class="loaded"/g) || []).length, 6);
      assert.equal((body.match(/<g class="planned"/g) || []).length, 2);
      assert.equal((body.match(/<g class="free"/g) || []).length, 4);
    }
  }
  const targets = [...dashboard.matchAll(/data-trip-target="(\d+)"/g)].map(item => item[1]);
  assert.equal(targets.length, 4);
  assert.deepEqual([...targets].sort(), [...panelIndexes].sort());
});
