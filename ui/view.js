const buttons = document.querySelectorAll('button[data-trip]');
for (const button of buttons) {
  button.addEventListener('click', () => {
    for (const other of buttons) {
      other.setAttribute('aria-pressed', other === button);
    }
    for (const panel of document.querySelectorAll('article[data-trip]')) {
      panel.hidden = panel.dataset.trip !== button.dataset.trip;
    }
  });
}
