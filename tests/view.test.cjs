const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

test('Chaque bouton active uniquement le bon camion', () => {
  const html = fs.readFileSync('web_output/dashboard_expeditions.html','utf8');
  const elements = tag => Array.from(html.matchAll(new RegExp('<'+tag+' data-trip="(.*?)"', 'g')),
    ([,trip]) => ({
      dataset: {trip},
      addEventListener(event, callback) { this[event] = callback; },
      setAttribute(key, value) { this[key] = value; }
    }));
  const buttons = elements('button');
  const panels = elements('article');
  assert.equal(buttons.length,4);
  const document = {querySelectorAll: selector => selector.startsWith('button') ? buttons : panels};
  vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],{document});
  for (const button of buttons) {
    button.click();
    assert.deepEqual(panels.filter(p=>!p.hidden).map(p=>p.dataset.trip),[button.dataset.trip]);
    assert.deepEqual(buttons.filter(b=>b['aria-pressed']),[button]);
  }
});
