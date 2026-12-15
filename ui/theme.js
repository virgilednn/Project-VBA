(function () {
  const root = document.documentElement;
  const toggle = document.querySelector('[data-theme-toggle]');
  const meta = document.querySelector('meta[name="theme-color"]');
  const DARK = '#0b1220';
  const LIGHT = '#f4f7fb';

  function apply(theme) {
    const next = theme === 'dark' ? 'dark' : 'light';
    if (root && root.dataset) root.dataset.theme = next;
    if (meta && meta.setAttribute) meta.setAttribute('content', next === 'dark' ? DARK : LIGHT);
    if (!toggle) return;
    const isDark = next === 'dark';
    const labelToDark = toggle.getAttribute('data-label-to-dark') || '';
    const labelToLight = toggle.getAttribute('data-label-to-light') || '';
    const label = isDark ? labelToLight : labelToDark;
    if (toggle.setAttribute) {
      toggle.setAttribute('aria-pressed', isDark ? 'true' : 'false');
      if (label) toggle.setAttribute('aria-label', label);
    }
    const text = toggle.querySelector('[data-theme-text]');
    if (text && label) text.textContent = label;
  }

  const initial = root && root.dataset && root.dataset.theme === 'dark' ? 'dark' : 'light';
  apply(initial);

  if (toggle && toggle.addEventListener) {
    toggle.addEventListener('click', () => {
      const current = root && root.dataset && root.dataset.theme === 'dark' ? 'dark' : 'light';
      apply(current === 'dark' ? 'light' : 'dark');
    });
  }
})();
