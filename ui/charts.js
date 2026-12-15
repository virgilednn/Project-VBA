(function () {
  'use strict';

  const scope = typeof window !== 'undefined' ? window : globalThis;

  function aggregate(rows, dimension, measure) {
    const list = Array.isArray(rows) ? rows : [];
    const spec = measure || {};
    const field = spec.field;
    const mode = spec.mode;
    const groups = new Map();
    for (const row of list) {
      if (!row) continue;
      const raw = row[dimension];
      const label = raw == null ? '' : String(raw);
      const current = groups.has(label) ? groups.get(label) : 0;
      const addition = mode === 'count' ? 1 : (Number(row[field]) || 0);
      groups.set(label, current + addition);
    }
    return Array.from(groups, ([label, value]) => ({label, value}));
  }

  function sortData(data, dimKey) {
    const list = Array.isArray(data) ? data.slice() : [];
    if (dimKey === 'depart') {
      return list.sort((a, b) =>
        String(a.label).localeCompare(String(b.label), 'fr'));
    }
    return list.sort((a, b) => {
      const delta = (Number(b.value) || 0) - (Number(a.value) || 0);
      if (delta !== 0) return delta;
      return String(a.label).localeCompare(String(b.label), 'fr');
    });
  }

  scope.LoadflowCharts = {aggregate, sortData};

  if (typeof document === 'undefined') return;
  const builder = document.querySelector('[data-chart-builder]');
  if (!builder) return;

  // Empêche la soumission implicite du formulaire (Entrée dans le titre).
  builder.addEventListener('submit', event => event.preventDefault());

  function query(root, selector) {
    return root && root.querySelector ? root.querySelector(selector) : null;
  }

  const dataEl = document.getElementById ? document.getElementById('chart-data') : null;
  if (!dataEl) return;
  let payload;
  try {
    payload = JSON.parse(dataEl.textContent);
  } catch (error) {
    return;
  }
  if (!payload || typeof payload !== 'object') return;

  const labels = payload.labels || {};
  const objects = Array.isArray(labels.objects) ? labels.objects : [];
  const dimensions = labels.dimensions || {};
  const measures = labels.measures || {};
  const chartTypes = Array.isArray(labels.chartTypes) ? labels.chartTypes : [];
  const filters = payload.filters || {};

  function labelText(value) {
    return typeof value === 'string' ? value.trim() : '';
  }

  const addedLabel = labelText(labels.added);
  const removedLabel = labelText(labels.removed);

  const objectSelect = query(builder, '[data-builder-object]');
  const dimensionSelect = query(builder, '[data-builder-dimension]');
  const measureSelect = query(builder, '[data-builder-measure]');
  const typeSelect = query(builder, '[data-builder-type]');
  const filterSelect = query(builder, '[data-builder-filter]');
  const titleInput = query(builder, '[data-builder-title]');
  const addButton = query(builder, '[data-builder-add]');
  const resetButton = query(builder, '[data-builder-reset]');
  const preview = query(document, '[data-builder-preview]');
  const grid = query(document, '[data-gallery-grid]');
  const emptyNote = query(document, '[data-gallery-empty]');
  const statusNote = query(document, '[data-gallery-status]');

  if (statusNote && statusNote.setAttribute) {
    if (!statusNote.getAttribute || !statusNote.getAttribute('aria-live')) {
      statusNote.setAttribute('aria-live', 'polite');
    }
    if (!statusNote.getAttribute || !statusNote.getAttribute('aria-atomic')) {
      statusNote.setAttribute('aria-atomic', 'true');
    }
  }

  function setStatus(message) {
    if (!statusNote || !message) return;
    statusNote.textContent = message;
  }

  function escapeHtml(value) {
    return String(value == null ? '' : value)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function formatNumber(value) {
    return Number(value).toLocaleString('fr-FR', {maximumFractionDigits: 1});
  }

  function coord(value) {
    const number = Number(value);
    if (!isFinite(number)) return '0';
    return String(parseFloat(number.toPrecision(4)));
  }

  function toneClass(index) {
    return 'c' + ((index % 6) + 1);
  }

  function maxValue(data) {
    let max = 0;
    for (const item of data) {
      const value = Number(item.value) || 0;
      if (value > max) max = value;
    }
    return max > 0 ? max : 1;
  }

  function totalValue(data) {
    let total = 0;
    for (const item of data) total += Number(item.value) || 0;
    return total;
  }

  const VIEW_WIDTH = 560;
  const BASE_FONT = 11.5;

  function charWidthFactor(ch) {
    if (ch === ' ') return 0.3;
    if ("ilI.,:;!|'`’".indexOf(ch) !== -1) return 0.3;
    if ('mwMW@'.indexOf(ch) !== -1) return 0.88;
    if (ch >= '0' && ch <= '9') return 0.58;
    if (/[A-ZÀ-ÖØ-Þ]/.test(ch)) return 0.68;
    return 0.54;
  }

  function textWidth(text, fontSize) {
    let units = 0;
    for (const ch of String(text == null ? '' : text)) {
      units += charWidthFactor(ch);
    }
    return units * fontSize;
  }

  function truncateLabel(value, maxWidth, fontSize) {
    const text = String(value == null ? '' : value);
    if (maxWidth <= 0) return '';
    if (textWidth(text, fontSize) <= maxWidth) return text;
    const ellipsis = '…';
    const ellipsisWidth = textWidth(ellipsis, fontSize);
    if (ellipsisWidth > maxWidth) return '';
    let kept = '';
    for (const ch of text) {
      if (textWidth(kept + ch, fontSize) + ellipsisWidth > maxWidth) break;
      kept += ch;
    }
    kept = kept.replace(/[\s\u00a0]+$/u, '');
    return kept + ellipsis;
  }

  function fontStyle(size) {
    return ' style="font-size:' + coord(size) + 'px"';
  }

  function ariaSummary(title, data) {
    const parts = [];
    if (title) parts.push(title);
    if (data.length) {
      parts.push(data.length + ' · ' + formatNumber(totalValue(data)));
    }
    return parts.join(' — ');
  }

  function svgOpen(width, height, title, extra, summary) {
    const safeTitle = escapeHtml(title || '');
    const safeSummary = escapeHtml(summary || title || '');
    return '<svg class="chart-canvas' + (extra ? ' ' + extra : '') +
      '" viewBox="0 0 ' + coord(width) + ' ' + coord(height) +
      '" role="img" aria-label="' + safeSummary + '"><title>' + safeTitle +
      '</title>';
  }

  function barMarkup(data, title, fontScale) {
    const width = VIEW_WIDTH;
    const axisFs = BASE_FONT * fontScale;
    const valueFs = BASE_FONT * fontScale;
    const count = data.length;
    const many = count > 5;
    const angleDeg = 32;
    const angle = (angleDeg * Math.PI) / 180;
    const left = many ? 56 : 32;
    const right = 24;
    const top = Math.max(30, valueFs + 12);
    const plotW = width - left - right;
    const slot = plotW / count;
    let maxLabelW;
    let gap;
    let bottom;
    if (many) {
      const cxMin = left + slot / 2;
      maxLabelW = Math.max(
        20,
        Math.min(
          slot / Math.cos(angle),
          (cxMin - 8 - axisFs * 0.5) / Math.cos(angle)
        )
      );
      gap = Math.max(14, axisFs * 0.9 + 6);
      bottom = Math.ceil(gap + maxLabelW * Math.sin(angle) + axisFs * 0.5 + 8);
    } else {
      maxLabelW = Math.max(28, slot - 8);
      gap = Math.max(18, axisFs * 0.9 + 8);
      bottom = Math.ceil(gap + axisFs * 0.35 + 8);
    }
    const height = Math.max(280, Math.ceil(top + 150 + bottom));
    const plotH = height - top - bottom;
    const max = maxValue(data);
    const barW = Math.min(64, slot * 0.6);
    const parts = [svgOpen(width, height, title, 'chart-bars-svg', ariaSummary(title, data))];
    parts.push('<line class="chart-axis" x1="' + left + '" y1="' + coord(top + plotH) +
      '" x2="' + coord(width - right) + '" y2="' + coord(top + plotH) + '"/>');
    data.forEach((item, index) => {
      const value = Number(item.value) || 0;
      const barH = (value / max) * plotH;
      const x = left + slot * index + (slot - barW) / 2;
      const y = top + plotH - barH;
      const cx = left + slot * index + slot / 2;
      const safeLabel = escapeHtml(item.label);
      const shortLabel = escapeHtml(truncateLabel(item.label, maxLabelW, axisFs));
      parts.push('<rect class="chart-bar ' + toneClass(index) + '" x="' + coord(x) +
        '" y="' + coord(y) + '" width="' + coord(barW) + '" height="' + coord(barH) +
        '" rx="6"><title>' + safeLabel + ' : ' + escapeHtml(formatNumber(value)) +
        '</title></rect>');
      parts.push('<text class="chart-bar-value" x="' + coord(x + barW / 2) +
        '" y="' + coord(y - Math.max(6, valueFs * 0.45)) + '" text-anchor="middle"' +
        fontStyle(valueFs) + '>' + escapeHtml(formatNumber(value)) + '</text>');
      if (many) {
        const ly = top + plotH + gap;
        parts.push('<text class="chart-axis-text" x="' + coord(cx) + '" y="' + coord(ly) +
          '" text-anchor="end" transform="rotate(-' + angleDeg + ' ' + coord(cx) + ' ' +
          coord(ly) + ')"' + fontStyle(axisFs) + '>' + shortLabel + '</text>');
      } else {
        const ly = top + plotH + gap;
        parts.push('<text class="chart-axis-text" x="' + coord(cx) + '" y="' + coord(ly) +
          '" text-anchor="middle"' + fontStyle(axisFs) + '>' + shortLabel + '</text>');
      }
    });
    parts.push('</svg>');
    return parts.join('');
  }

  function hbarMarkup(data, title, fontScale) {
    const width = VIEW_WIDTH;
    const textFs = BASE_FONT * fontScale;
    const count = data.length;
    const rowH = Math.max(34, Math.round(textFs * 1.7));
    const barH = Math.max(16, Math.round(rowH * 0.54));
    const top = Math.max(24, Math.round(rowH * 0.35));
    const rawLabels = data.map(item => String(item.label == null ? '' : item.label));
    const rawValues = data.map(item => formatNumber(item.value));
    const labelWidths = rawLabels.map(label => textWidth(label, textFs));
    const valueWidths = rawValues.map(label => textWidth(label, textFs) * 1.04);
    const maxValueW = Math.max(0, ...valueWidths);
    const maxLabelRaw = Math.max(0, ...labelWidths);
    const right = Math.max(56, Math.ceil(maxValueW + 16));
    const idealLeft = Math.ceil(16 + Math.min(maxLabelRaw, 220));
    const left = Math.max(80, Math.min(idealLeft, Math.max(96, width - right - 170)));
    const maxLabelW = Math.max(24, left - 18);
    const plotW = Math.max(80, width - left - right);
    const height = Math.max(200, Math.ceil(top + rowH * count + 24));
    const max = maxValue(data);
    const parts = [svgOpen(width, height, title, 'chart-hbars-svg', ariaSummary(title, data))];
    parts.push('<line class="chart-axis" x1="' + left + '" y1="' + top +
      '" x2="' + left + '" y2="' + coord(top + rowH * count) + '"/>');
    data.forEach((item, index) => {
      const value = Number(item.value) || 0;
      const barW = (value / max) * plotW;
      const y = top + rowH * index + (rowH - barH) / 2;
      const centerY = y + barH / 2;
      const safeLabel = escapeHtml(item.label);
      const shortLabel = escapeHtml(truncateLabel(rawLabels[index], maxLabelW, textFs));
      const valueLabel = rawValues[index];
      parts.push('<text class="chart-axis-text" x="' + coord(left - 10) + '" y="' +
        coord(centerY) + '" text-anchor="end" dominant-baseline="middle"' +
        fontStyle(textFs) + '>' + shortLabel + '</text>');
      parts.push('<rect class="chart-bar ' + toneClass(index) + '" x="' + left +
        '" y="' + coord(y) + '" width="' + coord(barW) + '" height="' + coord(barH) +
        '" rx="6"><title>' + safeLabel + ' : ' + escapeHtml(valueLabel) +
        '</title></rect>');
      parts.push('<text class="chart-bar-value" x="' + coord(left + barW + 8) +
        '" y="' + coord(centerY) + '" text-anchor="start" dominant-baseline="middle"' +
        fontStyle(textFs) + '>' + escapeHtml(valueLabel) + '</text>');
    });
    parts.push('</svg>');
    return parts.join('');
  }

  function donutMarkup(data, title) {
    const size = 280;
    const center = size / 2;
    const radius = 84;
    const stroke = 34;
    const circumference = 2 * Math.PI * radius;
    let total = 0;
    for (const item of data) total += Number(item.value) || 0;
    const parts = [svgOpen(size, size, title, 'chart-donut', ariaSummary(title, data))];
    parts.push('<circle class="chart-track" cx="' + center + '" cy="' + center +
      '" r="' + radius + '" fill="none" stroke-width="' + stroke + '"/>');
    let offset = 0;
    data.forEach((item, index) => {
      const value = Number(item.value) || 0;
      const share = total > 0 ? value / total : 0;
      const length = share * circumference;
      const gap = Math.max(0, circumference - length);
      const safeLabel = escapeHtml(item.label);
      parts.push('<circle class="chart-segment ' + toneClass(index) + '" cx="' +
        center + '" cy="' + center + '" r="' + radius +
        '" fill="none" stroke-width="' + stroke + '" stroke-dasharray="' +
        coord(length) + ' ' + coord(gap) + '" stroke-dashoffset="' +
        coord(-offset) + '" transform="rotate(-90 ' + center + ' ' + center +
        ')"><title>' + safeLabel + ' : ' + escapeHtml(formatNumber(value)) +
        '</title></circle>');
      offset += length;
    });
    parts.push('</svg>');
    parts.push('<div class="chart-legend">');
    data.forEach((item, index) => {
      const value = Number(item.value) || 0;
      const share = total > 0 ? (value / total) * 100 : 0;
      parts.push('<span class="chart-legend-item"><span class="chart-swatch ' +
        toneClass(index) + '"></span><span class="chart-legend-label">' +
        escapeHtml(item.label) + '</span><b class="chart-legend-value">' +
        escapeHtml(formatNumber(value)) + ' · ' +
        escapeHtml(formatNumber(share)) + ' %</b></span>');
    });
    parts.push('</div>');
    return parts.join('');
  }

  function lineMarkup(data, title, fontScale) {
    const width = VIEW_WIDTH;
    const axisFs = BASE_FONT * fontScale;
    const valueFs = BASE_FONT * fontScale;
    const count = data.length;
    const many = count > 5;
    const angleDeg = 32;
    const angle = (angleDeg * Math.PI) / 180;
    const rawLabels = data.map(item => String(item.label == null ? '' : item.label));
    const rawValues = data.map(item => formatNumber(item.value));
    const valueWidths = rawValues.map(label => textWidth(label, valueFs) * 1.04);
    let left;
    let right;
    let maxLabelW;
    let gap;
    let bottom;
    if (many) {
      const rawMax = Math.max(0, ...rawLabels.map(label => textWidth(label, axisFs)));
      maxLabelW = Math.min(rawMax, 120);
      left = Math.max(
        44,
        Math.ceil(maxLabelW * Math.cos(angle) + axisFs * 0.5 + 8)
      );
      right = Math.max(
        26,
        Math.ceil(Math.max(valueWidths[0] || 0, valueWidths[count - 1] || 0) / 2 + 8),
        Math.ceil(axisFs * 0.25 + 4)
      );
      gap = Math.max(14, axisFs * 0.9 + 6);
      bottom = Math.ceil(gap + maxLabelW * Math.sin(angle) + axisFs * 0.5 + 8);
    } else {
      left = 48;
      right = 30;
      for (let pass = 0; pass < 6; pass++) {
        const candidateW = width - left - right;
        const spacing = count > 1 ? candidateW / (count - 1) : candidateW;
        const budget = Math.max(28, spacing - 8);
        const labelWidths = rawLabels.map(label =>
          Math.min(textWidth(label, axisFs), budget));
        left = Math.max(
          32,
          Math.ceil(labelWidths[0] / 2 + 8),
          Math.ceil((valueWidths[0] || 0) / 2 + 8)
        );
        right = Math.max(
          28,
          Math.ceil(labelWidths[count - 1] / 2 + 8),
          Math.ceil((valueWidths[count - 1] || 0) / 2 + 8)
        );
      }
      const finalW = width - left - right;
      const spacing = count > 1 ? finalW / (count - 1) : finalW;
      maxLabelW = Math.max(28, spacing - 8);
      gap = Math.max(18, axisFs * 0.9 + 8);
      bottom = Math.ceil(gap + axisFs * 0.35 + 8);
    }
    const top = Math.max(34, Math.ceil(valueFs + 14));
    const height = Math.max(280, Math.ceil(top + 150 + bottom));
    const plotW = width - left - right;
    const plotH = height - top - bottom;
    const max = maxValue(data);
    const parts = [svgOpen(width, height, title, 'chart-line-svg', ariaSummary(title, data))];
    parts.push('<line class="chart-axis" x1="' + left + '" y1="' + coord(top + plotH) +
      '" x2="' + coord(width - right) + '" y2="' + coord(top + plotH) + '"/>');
    const points = [];
    const coords = data.map((item, index) => {
      const value = Number(item.value) || 0;
      const x = count === 1
        ? left + plotW / 2
        : left + (plotW * index) / (count - 1);
      const y = top + plotH - (value / max) * plotH;
      points.push(coord(x) + ',' + coord(y));
      return {x, y, value};
    });
    parts.push('<polyline class="chart-line c1" points="' + points.join(' ') +
      '" fill="none"/>');
    data.forEach((item, index) => {
      const point = coords[index];
      const safeLabel = escapeHtml(item.label);
      const shortLabel = escapeHtml(truncateLabel(item.label, maxLabelW, axisFs));
      parts.push('<circle class="chart-dot c1" cx="' + coord(point.x) + '" cy="' +
        coord(point.y) + '" r="5"><title>' + safeLabel + ' : ' +
        escapeHtml(formatNumber(point.value)) + '</title></circle>');
      parts.push('<text class="chart-value-text" x="' + coord(point.x) + '" y="' +
        coord(point.y - Math.max(7, valueFs * 0.55)) + '" text-anchor="middle"' +
        fontStyle(valueFs) + '>' + escapeHtml(formatNumber(point.value)) + '</text>');
      if (many) {
        const ly = top + plotH + gap;
        parts.push('<text class="chart-axis-text" x="' + coord(point.x) + '" y="' +
          coord(ly) + '" text-anchor="end" transform="rotate(-' + angleDeg + ' ' +
          coord(point.x) + ' ' + coord(ly) + ')"' + fontStyle(axisFs) + '>' +
          shortLabel + '</text>');
      } else {
        const ly = top + plotH + gap;
        parts.push('<text class="chart-axis-text" x="' + coord(point.x) + '" y="' +
          coord(ly) + '" text-anchor="middle"' + fontStyle(axisFs) + '>' +
          shortLabel + '</text>');
      }
    });
    parts.push('</svg>');
    return parts.join('');
  }

  const activeCharts = new Map();
  let resizeFrame = 0;

  function availableWidth(container) {
    const raw = container && container.clientWidth ? container.clientWidth : 0;
    if (!raw) return 0;
    let padding = 0;
    if (typeof getComputedStyle === 'function') {
      const style = getComputedStyle(container);
      padding = (parseFloat(style.paddingLeft) || 0) +
        (parseFloat(style.paddingRight) || 0);
    }
    return Math.max(0, raw - padding);
  }

  function chartScale(container) {
    const width = availableWidth(container);
    return Math.max(1, VIEW_WIDTH / Math.min(VIEW_WIDTH, width || VIEW_WIDTH));
  }

  function renderChart(container, spec) {
    if (!container) return;
    const width = availableWidth(container);
    const fontScale = Math.max(1, VIEW_WIDTH / Math.min(VIEW_WIDTH, width || VIEW_WIDTH));
    activeCharts.set(container, spec);
    container.__chartScale = fontScale;

    const data = Array.isArray(spec && spec.data) ? spec.data : [];
    const title = (spec && spec.title) || '';
    const type = (spec && spec.type) || 'bar';
    if (container.querySelectorAll) {
      for (const node of Array.from(container.querySelectorAll('.custom-chart, .chart-empty'))) {
        if (node && node.parentNode === container) node.parentNode.removeChild(node);
      }
    }
    const removeButton = query(container, '[data-gallery-remove]');
    const insertNode = node => {
      if (removeButton && removeButton.parentNode === container) {
        container.insertBefore(node, removeButton);
      } else {
        container.appendChild(node);
      }
    };
    if (!data.length) {
      const empty = document.createElement('p');
      empty.className = 'chart-empty';
      empty.textContent = (spec && spec.labels && spec.labels.empty) || '';
      insertNode(empty);
      return;
    }
    const figure = document.createElement('figure');
    figure.className = 'custom-chart';
    if (title) {
      const caption = document.createElement('figcaption');
      caption.className = 'chart-caption';
      caption.textContent = title;
      figure.appendChild(caption);
    }
    let markup;
    if (type === 'hbar') markup = hbarMarkup(data, title, fontScale);
    else if (type === 'donut') markup = donutMarkup(data, title);
    else if (type === 'line') markup = lineMarkup(data, title, fontScale);
    else markup = barMarkup(data, title, fontScale);
    const body = document.createElement('div');
    body.className = 'chart-figure-body';
    body.innerHTML = markup;
    while (body.firstChild) figure.appendChild(body.firstChild);
    insertNode(figure);
    if (!width && typeof requestAnimationFrame === 'function') {
      requestAnimationFrame(() => {
        if (availableWidth(container) && container.__chartScale !== chartScale(container)) {
          renderChart(container, spec);
        }
      });
    }
  }

  function scheduleChartsRefresh() {
    if (resizeFrame || typeof requestAnimationFrame !== 'function') return;
    resizeFrame = requestAnimationFrame(() => {
      resizeFrame = 0;
      for (const [node, spec] of Array.from(activeCharts.entries())) {
        if (!node || node.isConnected === false) {
          activeCharts.delete(node);
          continue;
        }
        if (node.__chartScale !== chartScale(node)) renderChart(node, spec);
      }
    });
  }

  if (scope.addEventListener) scope.addEventListener('resize', scheduleChartsRefresh);

  function resetSelect(select, pairs) {
    if (!select) return;
    select.innerHTML = '';
    for (const pair of pairs) {
      const option = document.createElement('option');
      option.value = pair[0];
      option.textContent = pair[1];
      select.appendChild(option);
    }
  }

  function pairsOf(list) {
    return (Array.isArray(list) ? list : []).map(item => [item.key, item.label]);
  }

  function labelOf(pairs, value) {
    const found = pairs.find(pair => pair[0] === value);
    return found ? found[1] : value;
  }

  function rebuildSelections() {
    const objectKey = objectSelect ? objectSelect.value : '';
    const dimPairs = pairsOf(dimensions[objectKey]);
    const measurePairs = pairsOf(measures[objectKey]);
    resetSelect(dimensionSelect, dimPairs);
    resetSelect(measureSelect, measurePairs);
    const filterField = (filters[objectKey] || {}).field;
    const filterPairs = [['*', labels.all || '']];
    if (filterField) {
      const seen = new Set();
      for (const row of payload[objectKey] || []) {
        if (!row) continue;
        const raw = row[filterField];
        const value = raw == null ? '' : String(raw);
        if (seen.has(value)) continue;
        seen.add(value);
        filterPairs.push([value, value]);
      }
    }
    resetSelect(filterSelect, filterPairs);
    if (filterSelect) filterSelect.value = '*';
  }

  function currentMeasure(objectKey) {
    const list = measures[objectKey] || [];
    const key = measureSelect ? measureSelect.value : '';
    return list.find(item => item.key === key) || list[0] ||
      {key: '', label: '', field: '', mode: 'count'};
  }

  function buildSpec() {
    const objectKey = objectSelect ? objectSelect.value
      : (objects[0] ? objects[0][0] : '');
    const allRows = payload[objectKey] || [];
    const filterField = (filters[objectKey] || {}).field;
    const filterValue = filterSelect ? filterSelect.value : '*';
    const rows = (!filterField || filterValue === '*')
      ? allRows
      : allRows.filter(row => row && String(row[filterField]) === filterValue);
    const dimensionKey = dimensionSelect ? dimensionSelect.value : '';
    const measure = currentMeasure(objectKey);
    const dimLabel = labelOf(pairsOf(dimensions[objectKey]), dimensionKey);
    const measureLabel = measure.label || measure.key || '';
    const type = typeSelect ? typeSelect.value
      : (chartTypes[0] ? chartTypes[0][0] : 'bar');
    const rawTitle = titleInput && titleInput.value ? titleInput.value.trim() : '';
    const template = typeof labels.autoTitle === 'string' ? labels.autoTitle : '';
    const autoTitle = template
      .replace('{measure}', measureLabel)
      .replace('{dimension}', dimLabel);
    const data = sortData(aggregate(rows, dimensionKey, measure), dimensionKey);
    return {
      title: rawTitle || autoTitle,
      type,
      data,
      labels,
    };
  }

  function updatePreview() {
    if (!preview) return;
    renderChart(preview, buildSpec());
  }

  function addChart() {
    if (!grid) return;
    const spec = buildSpec();
    const card = document.createElement('article');
    card.className = 'custom-chart-card';
    card.setAttribute('data-gallery-card', '');
    grid.appendChild(card);
    renderChart(card, spec);
    const remove = document.createElement('button');
    remove.type = 'button';
    remove.className = 'chart-remove';
    remove.setAttribute('data-gallery-remove', '');
    remove.textContent = labels.remove || '';
    card.appendChild(remove);
    if (emptyNote) emptyNote.hidden = true;
    setStatus(addedLabel);
  }

  function resetBuilder() {
    if (objectSelect && objects.length) objectSelect.value = objects[0][0];
    rebuildSelections();
    if (typeSelect && chartTypes.length) typeSelect.value = chartTypes[0][0];
    if (filterSelect) filterSelect.value = '*';
    if (titleInput) titleInput.value = '';
    updatePreview();
    if (objectSelect && objectSelect.focus) objectSelect.focus();
  }

  resetSelect(objectSelect, objects);
  resetSelect(typeSelect, chartTypes);
  if (objectSelect && objects.length) objectSelect.value = objects[0][0];
  if (typeSelect && chartTypes.length) typeSelect.value = chartTypes[0][0];
  rebuildSelections();
  updatePreview();

  if (objectSelect) {
    objectSelect.addEventListener('change', () => {
      rebuildSelections();
      updatePreview();
    });
  }
  for (const select of [dimensionSelect, measureSelect, typeSelect, filterSelect]) {
    if (select) select.addEventListener('change', updatePreview);
  }
  if (titleInput) titleInput.addEventListener('input', updatePreview);
  if (addButton) addButton.addEventListener('click', addChart);
  if (resetButton) resetButton.addEventListener('click', resetBuilder);

  if (grid) {
    grid.addEventListener('click', event => {
      const target = event.target;
      const button = target && target.closest
        ? target.closest('[data-gallery-remove]')
        : null;
      if (!button) return;
      const card = button.closest('[data-gallery-card]') ||
        (button.closest ? button.closest('article') : null);
      const cards = Array.from(grid.querySelectorAll('[data-gallery-card]'));
      const index = cards.indexOf(card);
      const nextCard = index >= 0 ? cards[index + 1] : null;
      const nextButton = nextCard && nextCard.querySelector
        ? nextCard.querySelector('[data-gallery-remove]')
        : null;
      if (card && card.parentNode) {
        activeCharts.delete(card);
        card.parentNode.removeChild(card);
      }
      setStatus(removedLabel);
      if (emptyNote) {
        emptyNote.hidden = grid.querySelectorAll('[data-gallery-card]').length > 0;
      }
      let focusTarget = null;
      if (nextButton && nextButton.isConnected !== false) {
        focusTarget = nextButton;
      }
      if (!focusTarget) focusTarget = addButton || resetButton || null;
      if (focusTarget && typeof focusTarget.focus === 'function') {
        focusTarget.focus();
      }
    });
  }
})();
