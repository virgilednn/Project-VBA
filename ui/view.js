function press(buttons, selected) {
  for (const button of buttons) {
    button.setAttribute('aria-pressed', button === selected);
  }
}

const tripButtons = document.querySelectorAll('button[data-trip]');
const tripPanels = document.querySelectorAll('article[data-trip]');

function showTrip(button) {
  press(tripButtons, button);
  for (const panel of tripPanels) {
    panel.hidden = panel.dataset.trip !== button.dataset.trip;
  }
}

for (const button of tripButtons) {
  button.addEventListener('click', () => showTrip(button));
}

for (const link of document.querySelectorAll('[data-trip-target]')) {
  const trip = link.dataset.tripTarget;
  const button = Array.from(tripButtons).find(item => item.dataset.trip === trip);
  const panel = Array.from(tripPanels).find(item => item.dataset.trip === trip);
  if (!button || !panel) continue;
  link.addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    showTrip(button);
    const heading = panel.querySelector('h2');
    if (heading) heading.focus();
  });
}

for (const panel of tripPanels) {
  const viewButtons = panel.querySelectorAll('button[data-view]');
  const views = panel.querySelectorAll('[data-view-panel]');
  const picker = panel.querySelector('[data-palette-select]');
  const slots = panel.querySelectorAll('button[data-palette]');
  const details = panel.querySelectorAll('[data-palette-detail]');
  const shapes = panel.querySelectorAll('[data-scene-palette]');
  const shapes3d = panel.querySelectorAll('[data-3d-palette]');
  const tableRows = panel.querySelectorAll('[data-table-palette]');

  for (const button of viewButtons) {
    button.addEventListener('click', () => {
      press(viewButtons, button);
      for (const view of views) {
        view.hidden = view.dataset.viewPanel !== button.dataset.view;
      }
    });
  }

  if (picker) {
    const revealPalette = () => {
      for (const detail of details) {
        detail.hidden = detail.dataset.paletteDetail !== picker.value;
      }
      for (const slot of slots) {
        slot.setAttribute('aria-pressed', slot.dataset.palette === picker.value);
      }
      for (const shape of shapes) {
        shape.setAttribute('aria-pressed', shape.dataset.scenePalette === picker.value);
      }
      for (const data3d of shapes3d) {
        data3d.setAttribute('aria-pressed', data3d.dataset['3dPalette'] === picker.value);
      }
      for (const row of tableRows) {
        row.setAttribute('aria-pressed', row.dataset.tablePalette === picker.value);
      }
    };
    const selectPalette = index => {
      picker.value = index;
      revealPalette();
    };
    picker.addEventListener('change', revealPalette);
    for (const slot of slots) {
      slot.addEventListener('click', () => selectPalette(slot.dataset.palette));
    }
    for (const shape of shapes) {
      const select = () => selectPalette(shape.dataset.scenePalette);
      shape.addEventListener('click', select);
      shape.addEventListener('keydown', event => {
        if (event.key !== 'Enter' && event.key !== ' ') return;
        event.preventDefault();
        if (!event.repeat) select();
      });
    }
    for (const data3d of shapes3d) {
      const select3d = () => selectPalette(data3d.dataset['3dPalette']);
      data3d.addEventListener('click', select3d);
      data3d.addEventListener('keydown', event => {
        if (event.key !== 'Enter' && event.key !== ' ') return;
        event.preventDefault();
        if (!event.repeat) select3d();
      });
    }
    for (const row of tableRows) {
      row.addEventListener('click', () => selectPalette(row.dataset.tablePalette));
    }
    revealPalette();
  }
}

function normalizeText(text) {
  return text.toLocaleLowerCase('fr').normalize('NFD').replace(/\p{Diacritic}/gu, '');
}

const search = document.querySelector('[data-search-input]');
if (search) {
  const filters = Array.from(document.querySelectorAll('[data-filter]'));
  const columns = document.querySelectorAll('[data-flow-column]');
  const columnsByCard = Array.from(columns, column => ({
    cards: Array.from(column.querySelectorAll('[data-flow-card]'), card => ({
      card,
      text: normalizeText(card.dataset.search),
    })),
    count: column.querySelector('[data-column-count]'),
    empty: column.querySelector('[data-column-empty]'),
  }));
  const total = document.querySelector('[data-result-count]');
  const noResults = document.querySelector('[data-no-results]');

  function updateFlow() {
    const terms = normalizeText(search.value).trim().split(/\s+/);
    let shown = 0;
    for (const {cards, count, empty} of columnsByCard) {
      let visible = 0;
      for (const {card, text} of cards) {
        card.hidden = !terms.every(term => text.includes(term)) ||
          !filters.every(filter =>
            filter.value === '*' || card.dataset[filter.dataset.filter] === filter.value);
        if (!card.hidden) visible += 1;
      }
      count.textContent = visible;
      empty.hidden = visible !== 0;
      shown += visible;
    }
    total.textContent = shown;
    noResults.hidden = shown !== 0;
  }

  search.addEventListener('input', updateFlow);
  for (const filter of filters) filter.addEventListener('change', updateFlow);
  document.querySelector('[data-filter-reset]').addEventListener('click', () => {
    search.value = '';
    for (const filter of filters) filter.value = '*';
    updateFlow();
    search.focus();
  });
  updateFlow();
}
