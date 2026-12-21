// Run with node --test tests/*.test.cjs. Overview quarterly YoY follows the Financials rule
// (decision 243): across a basis break it is shown and marked *, naming the break; "—" only
// when there is no year-earlier value above zero, with the reason in the tooltip.
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const vm = require("node:vm");

const app = readFileSync(join(__dirname, "../src/terminal/site/static/app.js"), "utf8");
// app.js boots on load and builds a few elements: enough of a node for that
const node = () => ({ nodeType: 1, style: {}, setAttribute() {}, addEventListener() {}, append() {}, replaceChildren() {} });
const context = {
  window: {}, console, innerWidth: 1500, innerHeight: 1000,
  document: { documentElement: {}, body: node(), createElement: node, querySelector: () => null, addEventListener() {} },
  getComputedStyle: () => ({ getPropertyValue: (name) => `var(${name})` }),
};
vm.runInNewContext(app, context);
const run = (code, D) => { context.D = D; return vm.runInNewContext(`D = globalThis.D; ${code}`, context); };

const D = {
  bases: { restatements: [], acquisitions: [{ id: "calpine", label: "Calpine acquired", closed: "2026-01-07" }] },
  valuation_keys: { "2025Q2": "as_first_filed|calpine:none", "2026Q2": "as_first_filed|calpine:full" },
  valuation_bases: { "2025Q2": { revenue: 6101, net_income: -5 }, "2026Q2": { revenue: 7504, net_income: 513 } },
  adjustments: [],
};

test("a YoY across an acquisition is shown, marked and named", () => {
  const s = { basis_quarter: "2026Q2", revenue_yoy_q: 7504 / 6101 - 1, revenue_yoy_q_x: true };
  const c = run(`yoyCell(${JSON.stringify(s)}, "revenue_yoy_q", "revenue")`, D);
  assert.equal(c.text, "+23.0%*");
  assert.match(c.title, /^2026Q2 vs 2025Q2, across Calpine acquired, 2026-01-07: reported, not like-for-like$/);
  assert.equal(run(`crossLine([${JSON.stringify({ crossed: [...c.crossed] })}])`, D), "* Across Calpine acquired, 2026-01-07: reported, not like-for-like.");
});

test("a like-for-like YoY has no mark", () => {
  const c = run(`yoyCell({ basis_quarter: "2026Q2", revenue_yoy_q: 0.1, revenue_yoy_q_x: false }, "revenue_yoy_q", "revenue")`, D);
  assert.equal(c.text, "+10.0%");
  assert.equal(c.title, "2026Q2 vs 2025Q2");
});

test("blank only without a year-earlier value above zero, and the tooltip says why", () => {
  const c = run(`yoyCell({ basis_quarter: "2026Q2", earnings_yoy_q: null }, "earnings_yoy_q", "net_income")`, D);
  assert.equal(c.text, "—");
  assert.match(c.title, /^2025Q2 net income is not above zero/);
  const none = run(`yoyCell({ basis_quarter: "2027Q2", earnings_yoy_q: null }, "earnings_yoy_q", "net_income")`, D);
  assert.equal(none.title, "no 2027Q2 net income");
});

test("the adjusted bases compute YoY across a break too", () => {
  const B = run("adjBases([])", D);
  assert.ok(Math.abs(B["2026Q2"].revenue_yoy_q - (7504 / 6101 - 1)) < 1e-12);
  assert.equal(B["2026Q2"].net_income_yoy_q, null); // year-earlier loss
});
