// Run with node --test tests/*.test.cjs. The home page (no company in the address): routing,
// groups sorted by Base return at the latest close, the badges, the
// "Clear 15%" line, and no old research-price preference. Rows are shaped as data/summary.js
// writes them.
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const vm = require("node:vm");

const app = readFileSync(join(__dirname, "../src/terminal/site/static/app.js"), "utf8");
// Elements keep their class and text, enough to read the banner back.
const node = (tag) => ({
  nodeType: 1, tag, className: "", attrs: {}, children: [], style: {}, dataset: {},
  classList: { toggle() {}, add() {}, remove() {} },
  setAttribute(k, v) { this.attrs[k] = v; }, addEventListener() {},
  replaceChildren(...items) { this.children = items; },
  append(...items) { this.children.push(...items); },
  get text() { return this.children.map((c) => (c.nodeType ? c.text : String(c))).join(""); },
});
const context = {
  window: {}, console, URLSearchParams, innerWidth: 1500, innerHeight: 1000,
  document: { documentElement: {}, body: node("body"), createElement: node, createElementNS: (_ns, tag) => node(tag), querySelector: () => null, addEventListener() {} },
  getComputedStyle: () => ({ getPropertyValue: (name) => `var(${name})` }),
};
vm.runInNewContext(app, context); // boot exits early: no manifest in this test
const run = (code, vars = {}) => { Object.assign(context, vars); return vm.runInNewContext(code, context); };

// A summary row: `expected` is the Base return at the latest close, or null.
const row = (ticker, n, expected, extra = {}) => ({
  ticker, name: `${ticker} Inc.`, tier: 2, group: n ? { n, name: `Group ${n}` } : null,
  close: { date: "2026-12-18", close: 100, prev: 99 }, change_1d: 0.0101,
  expected, cases: { bear: null, base: expected === null ? null : { label: "Base", today: expected }, bull: null },
  status: "hold", gate: "pass", zone: null, as_of: "2026-12-11", next_print: null,
  research_age_days: 7, ...extra,
});
const ROWS = [
  row("META", 1, 0.025), row("MSFT", 1, 0.103), row("AMZN", 1, 0.095),
  row("AVGO", 5, 0.158), row("INTC", 5, null), row("TSM", 5, 0.127),
  row("NFLX", 6, 0.178), row("CNSWF", 6, 0.158), row("NEW", null, 0.3),
];

test("no company in the address is the home page; a deep link is not", () => {
  for (const hash of ["", "#", "#home", "#tab=company", "#t="]) assert.equal(run(`atHome(${JSON.stringify(hash)})`), true, hash);
  for (const hash of ["#t=TSM&tab=company", "#t=BRK-B", "#tab=overview&t=MA"]) assert.equal(run(`atHome(${JSON.stringify(hash)})`), false, hash);
});

test("groups follow their number; tiles sort by Base return, negatives before null, no group last", () => {
  const groups = run("homeGroups(rows).map((g) => [g.n, g.name, g.rows.map((r) => r.ticker).join(' ')])", { rows: ROWS });
  assert.deepEqual(JSON.parse(JSON.stringify(groups)), [
    [1, "Group 1", "MSFT AMZN META"], [5, "Group 5", "AVGO TSM INTC"],
    [6, "Group 6", "NFLX CNSWF"], [null, "Ungrouped", "NEW"], // Infinity does not survive JSON
  ]);
  const mixed = [
    row("POS", 1, 0.02), row("NULLZ", 1, null), row("NEG", 1, -0.05),
    row("NULLA", 1, null), row("NEG2", 1, -0.2), row("ZERO", 1, 0),
  ];
  const order = run("homeGroups(rows)[0].rows.map((r) => r.ticker).join(' ')", { rows: mixed });
  assert.equal(order, "POS ZERO NEG NEG2 NULLA NULLZ"); // nulls last, even after negative returns
});

test("badges only when they apply: inside the zone, research over 60 days old", () => {
  const badges = (extra) => JSON.parse(JSON.stringify(run("homeBadges(r)", { r: row("X", 1, 0.1, extra) })));
  assert.deepEqual(badges({}), []);
  assert.deepEqual(badges({ zone: { top: 70, in_zone: true, expired: null, distance: 0.16 } }), [["zone", "In buy zone"]]);
  assert.deepEqual(badges({ zone: { top: 70, in_zone: false, expired: "2027-01-20", distance: 0.16 } }), []);
  assert.deepEqual(badges({ research_age_days: 60 }), []); // "over 60 days"
  assert.deepEqual(badges({ research_age_days: 61, zone: { in_zone: true } }), [["zone", "In buy zone"], ["stale", "Research 61d old"]]);
  assert.deepEqual(badges({ research_age_days: null }), []);
});

test("the Clear 15% line and tile use Base even if weighted would reverse eligibility", () => {
  const banner = (rows) => run("homeBanner(rows).text", { rows });
  assert.equal(banner(ROWS), "Clear 15%:NEW 30.0%NFLX 17.8%AVGO 15.8%CNSWF 15.8%");
  assert.equal(banner([row("A", 1, 0.15)]), "Clear 15%:A 15.0%"); // at the hurdle clears
  assert.equal(banner([row("A", 1, 0.149), row("B", 1, null), row("C", 1, -0.01)]), "No Base case clears 15% at the latest close");
  const high = row("A", 1, 0.2, { weighted_irr: 0.1 }), low = row("B", 1, 0.1, { weighted_irr: 0.2 });
  assert.equal(banner([low, high]), "Clear 15%:A 20.0%");
  for (const [r, text, color] of [[high, "20.0%", "clear"], [low, "10.0%", "below"],
    [row("X", 1, 0), "0.0%", "below"], [row("Y", 1, null), "—", "muted"]]) {
    const tile = run("homeTile(r)", { r });
    assert.equal(tile.className, color === "clear" ? "ctile clear" : "ctile");
    const er = tile.children.find((c) => c.className === "r3").children[0];
    assert.equal(er.className, `er ${color}`);
    assert.equal(er.text, text);
    const bar = tile.children.find((c) => c.className === "cbar");
    assert.equal(bar.children[0].children.some((c) => c.className === "base"), r.expected !== null);
  }
});

test("the case bar changes colour at 0% and 15%, and prints Bear and Bull", () => {
  const bar = (bear, base, bull) => {
    const c = (today) => (today === null ? null : { label: "", today });
    const el = run("caseBar(r)", { r: { cases: { bear: c(bear), base: c(base), bull: c(bull) } } });
    const marks = el.children[0].children.filter((n) => !n.className.startsWith("zone"));
    return [marks.map((n) => `${n.className} ${n.attrs.style}`), el.children[1].children.map((n) => n.text)];
  };
  const same = (got, want) => assert.deepEqual(JSON.parse(JSON.stringify(got)), want);
  same(bar(-0.03, 0.12, 0.24), [["range loss left:45.00%;width:5.00%", "range mid left:50.00%;width:25.00%",
    "range clear left:75.00%;width:15.00%", "base left:70.00%"], ["Bear -3.0%", "Bull 24.0%"]]);
  // Off the scale: drawn to the edge, printed in full.
  same(bar(-0.45, -0.4, -0.1), [["range loss left:0.00%;width:33.33%", "base left:0.00%"], ["Bear -45.0%", "Bull -10.0%"]]);
  same(bar(0, 0.05, 0.15), [["range mid left:50.00%;width:25.00%", "base left:58.33%"], ["Bear 0.0%", "Bull 15.0%"]]);
  same(bar(0.03, 0.09, null), [["range mid left:55.00%;width:10.00%", "base left:65.00%"], ["Bear 3.0%", "Bull —"]]);
  same(bar(null, null, null), [[], ["Bear —", "Bull —"]]);
});

test("hover shows today’s cases without probabilities and explains missing Base", () => {
  const weighted = row("NFLX", 6, 0.20, {
    cases: {
      bear: { label: "Bear", probability: 0.25, today: 0.10 },
      base: { label: "Base", probability: 0.50, today: 0.20 },
      bull: { label: "Bull", probability: 0.25, today: 0.25 },
    },
  });
  const title = run("tileTitle(r)", { r: weighted }).split("\n");
  assert.equal(title[2], "Annual returns at the latest close:");
  assert.deepEqual(title.slice(3, 6), ["Bear: 10.0%", "Base: 20.0%", "Bull: 25.0%"]);
  assert.ok(title.includes("Status at today's close: hold"), title);
  assert.ok(title.includes("Research: 2026-12-11 (7 days before the latest close)"), title);
  assert.match(run("tileTitle(r)", { r: row("META", 1, 0, { research_age_days: -3 }) }), /3 days after the latest close/);

  const noProb = row("GOOGL", 1, 0.096, {
    probability_note: "No probabilities in research", status: "sell most",
    cases: { bear: { label: "Bear", probability: null, today: -0.034 },
      base: { label: "Base", probability: null, today: 0.096 }, bull: null },
    zone: { top: 232.83, expired: null, in_zone: false, distance: -0.1758 },
    next_print: { date: "2027-02-03", status: "est" },
  });
  const googl = run("tileTitle(r)", { r: noProb }).split("\n");
  assert.doesNotMatch(googl.join(" "), /probab|weighted|base only/i);
  assert.deepEqual(googl.slice(3, 6), ["Bear: -3.4%", "Base: 9.6%", "Bull: — (not in research)"]);
  assert.ok(googl.includes("Status at today's close: sell most"), googl);
  assert.ok(googl.includes("Buy zone: -17.6% away (top $232.83)"), googl);
  assert.ok(googl.includes("Next earnings: 2027-02-03 (est)"), googl);
  const missing = row("X", 1, null);
  assert.match(run("tileTitle(r)", { r: missing }), /Base: — \(not in research\)/);
  missing.cases.base = { label: "Base", today: null };
  assert.match(run("tileTitle(r)", { r: missing }), /Base: — \(no return at the latest close\)/);
  missing.cases.base.no_exit = true;
  assert.match(run("tileTitle(r)", { r: missing }), /Base: — \(no exit multiple\)/);
  assert.equal(run("erClass(0.15) + ' ' + erClass(0.149) + ' ' + erClass(-0.001) + ' ' + erClass(null)"), "clear below neg muted");
});

test("a stale terminal.homeBasis preference cannot bring back research-date returns", () => {
  // Fresh page: old storage key says the research-date price.
  const storage = { "terminal.homeBasis": "research" };
  const gets = [];
  const localStorage = {
    getItem(k) { gets.push(k); return k in storage ? storage[k] : null; },
    setItem(k, v) { storage[k] = String(v); },
  };
  const el = (tag) => node(tag);
  const nodes = new Map();
  const query = (sel) => { if (!nodes.has(sel)) nodes.set(sel, el(sel)); return nodes.get(sel); };
  const doc = {
    documentElement: { dataset: {} }, body: el("body"), head: el("head"),
    createElement: (tag) => el(tag), createElementNS: (_ns, tag) => el(tag),
    querySelector: query, addEventListener() {},
  };
  const win = {
    addEventListener() {},
    TERMINAL_MANIFEST: { tickers: ["NFLX", "GOOGL"] },
    TERMINAL_SUMMARY: { latest_close: "2026-12-18", companies: [
      row("NFLX", 6, 0.178, { status: "hold", research_age_days: 7 }),
      row("GOOGL", 1, 0.20, {
        probability_note: "No probabilities in research", status: "sell most",
        research_age_days: 7,
        cases: { bear: { label: "Bear", probability: null, today: -0.034 },
          base: { label: "Base", probability: null, today: 0.20 }, bull: null },
      }),
    ] },
  };
  const bootContext = {
    window: win, console, URLSearchParams, localStorage, location: { hash: "" },
    innerWidth: 1500, innerHeight: 1000, document: doc,
    getComputedStyle: () => ({ getPropertyValue: (name) => `var(${name})` }),
  };
  vm.runInNewContext(app, bootContext);
  assert.ok(!gets.includes("terminal.homeBasis"), "the old preference must not be read");
  assert.equal(storage["terminal.homeBasis"], "research", "left in place, not migrated");
  const view = query("#home-view");
  const text = view.text;
  assert.equal(text.split("Base-case annual return at the latest close · hurdle 15%").length, 2);
  assert.ok(text.startsWith("Companies"), text);
  assert.doesNotMatch(text, /probab|weighted/i);
  assert.ok(text.includes("Clear 15%:GOOGL 20.0%NFLX 17.8%"), text);
  assert.ok(!text.includes("research-date"), text);
  assert.ok(!text.includes("Show at"), text);
  assert.ok(!text.includes("Base only"), text);
  const tiles = [];
  const walk = (n) => {
    if (!n || !n.nodeType) return;
    if (String(n.className).split(" ").includes("ctile")) tiles.push(n);
    for (const c of n.children || []) walk(c);
  };
  walk(view);
  assert.equal(tiles.length, 2);
  const googl = tiles.find((t) => t.attrs.title.startsWith("GOOGL"));
  assert.ok(googl, "GOOGL tile stays present");
  assert.doesNotMatch(googl.attrs.title, /probab|weighted|base only/i);
  assert.ok(googl.attrs.title.includes("Base: 20.0%"), googl.attrs.title);
  const nflx = tiles.find((t) => t.attrs.title.startsWith("NFLX"));
  assert.ok(nflx.attrs.title.includes("Base: 17.8%"), nflx.attrs.title);
});
