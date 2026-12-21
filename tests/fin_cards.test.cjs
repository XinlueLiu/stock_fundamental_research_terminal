// Run with node --test tests/*.test.cjs. Financials cards when a company files no value for a
// metric: a card whose periods are all blank reads "Not reported" (BAM files no operating
// income), a card of filed zeros reads "None" (Amazon's dividends), and the costs stack leaves
// untagged lines out of the legend, drops the Total marker when there is no total, and says so
// under the plot.
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const vm = require("node:vm");

const app = readFileSync(join(__dirname, "../src/terminal/site/static/app.js"), "utf8");

function fakeElement(tag) {
  const e = {
    nodeType: 1, tag, className: "", attrs: {}, children: [], text: "", after: [],
    setAttribute(k, v) { this.attrs[k] = v; },
    addEventListener() {},
    append(...items) {
      for (const item of items.flat()) {
        if (item === null || item === undefined || item === false) continue;
        this.children.push(item.nodeType ? item : String(item));
      }
      this.text = this.children.map((c) => (c.nodeType ? c.text : c)).join(" ");
    },
  };
  e.replaceChildren = (...items) => { e.children = []; e.append(...items); };
  return e;
}
const context = {
  window: {}, console,
  document: { documentElement: {}, body: { replaceChildren() {} }, createElement: fakeElement },
  getComputedStyle: () => ({ getPropertyValue: (name) => `var(${name})` }),
};
vm.runInNewContext(app, context);
const run = (code, vars = {}) => { Object.assign(context, vars); return vm.runInNewContext(code, context); };

// Cards draw into a fake plot element; plot() and the CAGR row are stubbed, series() reads DATA.
run(`chartCard = (spec) => spec;
  plot = (el, traces) => { el.plotted = traces; };
  addCagrRow = () => {};
  series = (m) => DATA[m] || [];
  D = { bases: {} };`);
function draw(card) {
  const wrap = fakeElement("div"), el = fakeElement("div");
  el.closest = () => wrap;
  wrap.after = (...x) => wrap.afterItems = x;
  card.draw(el, null);
  return { el, wrap };
}
const rows = (vals) => vals.map((v, i) => ({ p: `2025Q${i + 1}`, v, k: "as_first_filed" }));

test("a Financials card with only blank periods reads Not reported", () => {
  run("DATA = d", { d: { operating_income: rows([null, null, null]) } });
  const { el } = draw(run('finCard("operating_income", "Operating income", "accent")'));
  assert.equal(el.children[0].className, "empty");
  assert.equal(el.text, "Not reported");
});

test("a card whose values are all filed zeros reads None, not Not reported", () => {
  run("DATA = d", { d: { dividends: rows([0, 0, null]) } });
  assert.equal(draw(run('finCard("dividends", "Dividends", "violet")')).el.text, "None: zero in every period shown");
});

test("costs stack: untagged lines and an empty Total stay out; a note says there is no total", () => {
  run("DATA = d", { d: { g_and_a: rows([60e6, 65e6, 75e6]), marketing: rows([null, null, null]), total_costs: rows([null, null, null]) } });
  const { el, wrap } = draw(run("costsCard()"));
  assert.deepEqual([...el.plotted.map((t) => t.name)], ["General & admin"]);
  assert.match(wrap.afterItems[0].text, /^No total: no operating income is filed/);
  run("DATA = d", { d: { g_and_a: rows([60e6, 65e6, 75e6]), total_costs: rows([900e6, 950e6, 990e6]) } });
  const full = draw(run("costsCard()"));
  assert.deepEqual([...full.el.plotted.map((t) => t.name)], ["General & admin", "Total"]);
  assert.equal(full.wrap.afterItems, undefined);
  run("DATA = d", { d: {} });
  assert.equal(draw(run("costsCard()")).el.text, "Not reported");
});

test("toggle and multi-line cards with no numbers in the view read Not reported", () => {
  run("DATA = d; D = { bases: {}, series: {} }", { d: { revenue: rows([null, null]), net_income: rows([null, null]) } });
  assert.equal(draw(run('multiCard("Margins (%)", { net_income: "Net" }, "line", "revenue", "margins")')).el.text, "Not reported");
  assert.equal(draw(run('toggleCard("@fcf")')).el.text, "Not reported");
});
