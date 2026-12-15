const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

const script = fs.readFileSync('ui/view.js', 'utf8');

function element(dataset = {}, value = '') {
  return {
    dataset,
    value,
    attrs: {},
    children: {},
    hidden: false,
    setAttribute(key, value) { this.attrs[key] = value; },
    addEventListener(event, callback) { this[event] = callback; },
    querySelector(selector) { return this.children[selector] ?? null; },
    querySelectorAll(selector) { return this.children[selector] ?? []; },
    focus() { this.focused = true; },
  };
}

test('Camion, vue et inspection restent synchronisés', () => {
  const buttons = ['0', '1'].map(trip => element({trip}));
  const panels = ['0', '1'].map(trip => element({trip}));
  const views = ['iso', 'plan'].map(view => element({view}));
  const viewPanels = ['iso', 'plan'].map(viewPanel => element({viewPanel}));
  const picker = element({}, '0');
  const slots = ['0', '1'].map(palette => element({palette}));
  const details = ['0', '1'].map(paletteDetail => element({paletteDetail}));
  const shapes = ['0', '1'].map(scenePalette => element({scenePalette}));
  panels[1].children = {
    'button[data-view]': views,
    '[data-view-panel]': viewPanels,
    '[data-palette-select]': picker,
    'button[data-palette]': slots,
    '[data-palette-detail]': details,
    '[data-scene-palette]': shapes,
  };
  const document = element();
  document.children = {'button[data-trip]': buttons, 'article[data-trip]': panels};
  vm.runInNewContext(script, {document});

  buttons[1].click();
  assert.equal(panels[0].hidden, true);
  assert.equal(panels[1].hidden, false);
  assert.equal(buttons[1].attrs['aria-pressed'], true);
  views[1].click();
  assert.equal(viewPanels[0].hidden, true);
  assert.equal(viewPanels[1].hidden, false);
  slots[1].click();
  assert.equal(picker.value, '1');
  assert.equal(details[0].hidden, true);
  assert.equal(details[1].hidden, false);
  assert.equal(slots[1].attrs['aria-pressed'], true);
  assert.equal(shapes[1].attrs['aria-pressed'], true);

  views[0].click();
  shapes[0].click();
  assert.equal(picker.value, '0');
  assert.equal(slots[1].attrs['aria-pressed'], false);

  let prevented = false;
  shapes[1].keydown({key: ' ', preventDefault() { prevented = true; }});
  assert.equal(prevented, true);
  assert.equal(picker.value, '1');
  assert.equal(details[1].hidden, false);
  shapes[0].keydown({key: 'ArrowRight'});
  assert.equal(picker.value, '1');
});

test('Un contrôle prioritaire ouvre le bon camion et déplace le focus', () => {
  const buttons = ['0', '1'].map(trip => element({trip}));
  const panels = ['0', '1'].map(trip => element({trip}));
  const heading = element();
  panels[1].children.h2 = heading;
  const link = element({tripTarget: '1'});
  const document = element();
  document.children = {
    'button[data-trip]': buttons,
    'article[data-trip]': panels,
    '[data-trip-target]': [link],
  };
  vm.runInNewContext(script, {document});

  link.click({ctrlKey: true});
  assert.equal(heading.focused, undefined);
  let prevented = false;
  link.click({preventDefault() { prevented = true; }});
  assert.equal(prevented, true);
  assert.equal(panels[0].hidden, true);
  assert.equal(panels[1].hidden, false);
  assert.equal(buttons[1].attrs['aria-pressed'], true);
  assert.equal(heading.focused, true);
});

test('Recherche accentuée, filtres cumulés, zéro résultat et réinitialisation', () => {
  const search = element();
  const truck = element({filter: 'truck'}, '*');
  const stage = element({filter: 'stage'}, '*');
  const count = element();
  const noResults = element();
  const reset = element();
  const column = element();
  const columnCount = element();
  const columnEmpty = element();
  const cards = [
    element({search: 'PL-001 TR-104 Saint-Étienne', truck: 'TR-104', stage: 'assigned'}),
    element({search: 'PL-002 TR-105 Lyon', truck: 'TR-105', stage: 'assigned'}),
    element({search: 'PL-003 En attente', truck: '', stage: 'waiting'}),
  ];
  column.children = {
    '[data-flow-card]': cards,
    '[data-column-count]': columnCount,
    '[data-column-empty]': columnEmpty,
  };
  const document = element();
  document.children = {
    '[data-search-input]': search,
    '[data-filter]': [truck, stage],
    '[data-flow-column]': [column],
    '[data-result-count]': count,
    '[data-no-results]': noResults,
    '[data-filter-reset]': reset,
  };
  vm.runInNewContext(script, {document});
  assert.equal(count.textContent, 3);

  search.value = 'pl-001 etienne';
  search.input();
  assert.deepEqual(cards.map(card => card.hidden), [false, true, true]);
  assert.equal(columnCount.textContent, 1);
  truck.value = 'TR-105';
  truck.change();
  assert.equal(noResults.hidden, false);
  assert.equal(columnEmpty.hidden, false);
  assert.equal(count.textContent, 0);

  reset.click();
  assert.equal(count.textContent, 3);
  assert.equal(search.focused, true);
  stage.value = 'waiting';
  stage.change();
  assert.equal(columnCount.textContent, 1);
  truck.value = '';
  truck.change();
  assert.deepEqual(cards.map(card => card.hidden), [true, true, false]);
});
