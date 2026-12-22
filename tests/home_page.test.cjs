// Run with node --test tests/*.test.cjs. The home page (no company in the address): routing,
// groups sorted by expected return, the badges, and the "Clear 15%" line, from summary rows
// shaped as data/summary.js writes them.
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const vm = require("node:vm");

const app = readFileSync(join(__dirname, "../src/terminal/site/static/app.js"), "utf8");
// Elements keep their class and text, enough to read the banner back.
const node = (tag) => ({
  nodeType: 1, tag, className: "", attrs: {}, children: [], style: {},
  setAttribute(k, v) { this.attrs[k] = v; }, addEventListener() {}, replaceChildren() {},
  append(...items) { this.children.push(...items); },
  get text() { return this.children.map((c) => (c.nodeType ? c.text : String(c))).join(""); },
});
const context = {
  window: {}, console, URLSearchParams, innerWidth: 1500, innerHeight: 1000,
  document: { documentElement: {}, body: node("body"), createElement: node, querySelector: () => null, addEventListener() {} },
  getComputedStyle: () => ({ getPropertyValue: (name) => `var(${name})` }),
};
vm.runInNewContext(app, context); // boot exits early: no manifest in this test
const run = (code, vars = {}) => { Object.assign(context, vars); return vm.runInNewContext(code, context); };

// A summary row: `today` / `research` are the expected returns at each price.
const row = (ticker, n, today, research = today, extra = {}) => ({
  ticker, name: `${ticker} Inc.`, tier: 2, group: n ? { n, name: `Group ${n}` } : null,
  close: { date: "2026-12-18", close: 100, prev: 99 }, change_1d: 0.0101,
  expected: { today: { v: today, basis: "weighted" }, research: { v: research, basis: "weighted" } },
  probability_note: null, cases: { bear: null, base: null, bull: null }, status: "hold", gate: "pass",
  zone: null, as_of: "2026-12-11", next_print: null, research_age_days: 7, ...extra,
});
const ROWS = [
  row("META", 1, 0.025), row("MSFT", 1, 0.103), row("AMZN", 1, 0.095, 0.105),
  row("AVGO", 6, 0.158, 0.184), row("INTC", 6, null), row("TSM", 6, 0.127),
  row("NFLX", 7, 0.178, 0.176), row("CNSWF", 8, 0.158, 0.152), row("NEW", null, 0.3),
];
const withBasis = (basis, code, vars) => run(`homeBasis = ${JSON.stringify(basis)}; ${code}`, vars);

test("no company in the address is the home page; a deep link is not", () => {
  for (const hash of ["", "#", "#home", "#tab=company", "#t="]) assert.equal(run(`atHome(${JSON.stringify(hash)})`), true, hash);
  for (const hash of ["#t=TSM&tab=company", "#t=BRK-B", "#tab=overview&t=MA"]) assert.equal(run(`atHome(${JSON.stringify(hash)})`), false, hash);
});

test("groups follow their number; tiles sort by return, a missing return last, no group at the end", () => {
  const groups = withBasis("today", "homeGroups(rows).map((g) => [g.n, g.name, g.rows.map((r) => r.ticker).join(' ')])", { rows: ROWS });
  assert.deepEqual(JSON.parse(JSON.stringify(groups)), [
    [1, "Group 1", "MSFT AMZN META"], [6, "Group 6", "AVGO TSM INTC"], [7, "Group 7", "NFLX"],
    [8, "Group 8", "CNSWF"], [null, "Ungrouped", "NEW"], // Infinity does not survive JSON
  ]);
  // The research-date returns re-rank inside a group.
  const g1 = withBasis("research", "homeGroups(rows)[0].rows.map((r) => r.ticker).join(' ')", { rows: ROWS });
  assert.equal(g1, "AMZN MSFT META");
});

test("badges only when they apply: inside the zone, research over 60 days old", () => {
  const badges = (extra) => JSON.parse(JSON.stringify(run("homeBadges(r)", { r: row("X", 1, 0.1, 0.1, extra) })));
  assert.deepEqual(badges({}), []);
  assert.deepEqual(badges({ zone: { top: 70, in_zone: true, expired: null, distance: 0.16 } }), [["zone", "In buy zone"]]);
  assert.deepEqual(badges({ zone: { top: 70, in_zone: false, expired: "2027-01-20", distance: 0.16 } }), []);
  assert.deepEqual(badges({ research_age_days: 60 }), []); // "over 60 days"
  assert.deepEqual(badges({ research_age_days: 61, zone: { in_zone: true } }), [["zone", "In buy zone"], ["stale", "Research 61d old"]]);
  assert.deepEqual(badges({ research_age_days: null }), []);
});

test("the Clear 15% line names every company at or over the hurdle, best first", () => {
  const banner = (basis, rows) => withBasis(basis, "homeBanner(rows).text", { rows });
  assert.equal(banner("today", ROWS), "Clear 15%:NEW 30.0%NFLX 17.8%AVGO 15.8%CNSWF 15.8%");
  assert.equal(banner("research", ROWS), "Clear 15%:NEW 30.0%AVGO 18.4%NFLX 17.6%CNSWF 15.2%");
  assert.equal(banner("today", [row("A", 1, 0.15)]), "Clear 15%:A 15.0%"); // at the hurdle clears
  assert.equal(banner("today", [row("A", 1, 0.149), row("B", 1, null)]), "None clear 15% today");
  assert.equal(banner("research", [row("A", 1, 0.1)]), "None clear 15% at the research-date price");
});

test("the tooltip says Base only with the research's note, and that status is today's", () => {
  const r = row("GOOGL", 1, 0.0846, 0.0963, {
    expected: { today: { v: 0.0846, basis: "base" }, research: { v: 0.0963, basis: "base" } },
    probability_note: "No probabilities in research", status: "sell most",
    cases: { bear: { label: "Bear", probability: null, today: -0.034, research: -0.024 }, base: { label: "Base", probability: null, today: 0.0846, research: 0.0963 }, bull: null },
    zone: { top: 232.83, expired: null, in_zone: false, distance: -0.1758 }, next_print: { date: "2027-02-03", status: "est" },
  });
  const title = withBasis("research", "tileTitle(r)", { r }).split("\n");
  assert.equal(title[2], "Expected return at the research-date price (scenario-weighted): 9.6% · Base only (No probabilities in research)");
  assert.deepEqual(title.slice(3, 6), ["Bear: -2.4%", "Base: 9.6%", "Bull: — (not in research)"]);
  assert.ok(title.includes("Status at today's close: sell most"), title);
  assert.ok(title.includes("Buy zone: -17.6% away (top $232.83)"), title);
  assert.ok(title.includes("Next earnings: 2027-02-03 (est)"), title);
  assert.equal(run("erClass(0.15) + ' ' + erClass(0.149) + ' ' + erClass(-0.001) + ' ' + erClass(null)"), "clear below neg muted");
});
