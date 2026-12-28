// Optional offline check of the calculations and HTML strings, without a renderer.
// Run only on trusted copies of this project's scripts.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const vm = require('node:vm');

function load(filename, checks) {
  const page = fs.readFileSync(path.join(__dirname, '..', 'experiments', filename), 'utf8');
  const js = page.match(/<script>([\s\S]+?)<\/script>/)[1];
  const elements = new Map();
  function find(id) {
    if (!elements.has(id)) {
      const row = id.match(/data-n="(\d+)"\]\[data-t="(\d+)"/);
      const dataset = {};
      if (row) {
        const marker = 'data-n="' + row[1] + '" data-t="' + row[2] + '"';
        const start = page.indexOf(marker);
        assert.ok(start >= 0);
        const attrs = page.slice(start, page.indexOf('>', start));
        for (const [,name,val] of attrs.matchAll(/data-(\w+)="(\d+)"/g)) dataset[name] = val;
      }
      elements.set(id, {dataset, setAttribute() {}});
    }
    return elements.get(id);
  }
  const document = {documentElement: {}, getElementById: find, querySelector: find,
                    querySelectorAll: () => []};
  vm.runInNewContext(js + '\n' + checks, {document, location: {hash: '#en'}, assert});
}

load('MathDB_pilot/MathDB_pairs.html', `
  for (const [j, q, num] of [[3,6,9],[2,5,2],[0,5,1]]) {
    choose(j);
    assert.equal(best, q);
    assert.equal(counts[q], num);
    assert.equal(uncovered(pick).length, 0);
    $('#fail').onclick();
    assert.ok(uncovered(pick).length > 0);
  }
`);
console.log('First demo: nine-vertex minima, counts and failed placements passed.');
load('MathDB_prueba/MathDB_comparacion.html', `
  assert.equal(data.length, 257);
  assert.equal(data.filter(r => r[0] === '351395').length, 248);
  for (const langId of ['es', 'en']) {
    setLang(langId);
    for(let i = 0; i < data.length; i++) {
      pick(i);
      assert.equal(($('pair').innerHTML.match(/<svg/g)||[]).length, 2);
      assert.ok(!/NaN|undefined|Infinity/.test($('pair').innerHTML));
    }
    for (const [j, count] of [[0, 10],[1, 20]]) {
      family(j);
      assert.equal($('family').innerHTML.match(/class="chip"/g).length, count);
    }
  }
  pick(lookup('351395',5,9,14));
  assert.match($('extra').textContent, /nine other violations/);
`);
console.log('Second demo: 257 pairs in both languages and both leaf families passed.');
console.log('Logic only. No layout or browser interaction was tested by this script.');
