// Run with node --test tests/*.test.cjs. Decision 260: Operations money axes pick one scale
// from the values shown (GFL's C$ millions tick in billions), hovers keep kpis.yaml's unit.
// Decision 261: a card's range is remembered per card (not per company) in localStorage, a
// range the card does not offer falls back to its default, and a range longer than the data
// says how much data there is.
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const vm = require("node:vm");

const app = readFileSync(join(__dirname, "../src/terminal/site/static/app.js"), "utf8");
const store = {};
const localStorage = {
  getItem: (k) => (k in store ? store[k] : null),
  setItem: (k, v) => { store[k] = String(v); },
};
// boot() runs on load and, with no exported data, writes one message into the body.
const fakeElement = (tag) => ({ nodeType: 1, tag, setAttribute() {}, addEventListener() {}, append() {} });
const context = {
  window: {}, console, localStorage, URLSearchParams, location: { hash: "" },
  document: { documentElement: {}, body: { replaceChildren() {} }, createElement: fakeElement },
  getComputedStyle: () => ({ getPropertyValue: (name) => `var(${name})` }),
};
vm.runInNewContext(app, context);
const run = (code, vars = {}) => { Object.assign(context, vars); return vm.runInNewContext(code, context); };
const plain = (x) => JSON.parse(JSON.stringify(x));
const scale = (ax, values) => plain(run("opScaleAxis(ax, values)", { ax, values }));

const endOf = (p) => `${p.slice(0, 4)}-${{ Q1: "03-31", Q2: "06-30", Q3: "09-30", Q4: "12-31" }[p.slice(4)]}`;
const pt = (p, v) => ({ p, end: endOf(p), v, k: "as_first_filed" });

test("a money axis ticks at the scale its largest value needs, whatever kpis.yaml's suffix", () => {
  // GFL: values in C$ millions, axis "C$…M"; C$5,234M reads in billions.
  assert.deepEqual(scale({ prefix: "C$", suffix: "M", decimals: 0 }, [812, -5234]), { prefix: "C$", suffix: "B", div: 1000 });
  assert.deepEqual(scale({ prefix: "C$", suffix: "M", decimals: 0 }, [812, 400]), { prefix: "C$", suffix: "M", div: 1 });
  // CNSWF: dollars over 1e6 shown as $M; $2.5B of revenue reads $2.5B.
  assert.deepEqual(scale({ div: 1e6, prefix: "$", suffix: "M", decimals: 0 }, [2.5e9]), { prefix: "$", suffix: "B", div: 1e9 });
  // ASML manual figures in EUR millions on a €B axis: €900M drops to millions.
  assert.deepEqual(scale({ div: 1000, prefix: "€", suffix: "B", decimals: 1 }, [900]), { prefix: "€", suffix: "M", div: 1 });
  // TSM in NT$: a trillion of revenue reads NT$1.5T.
  assert.equal(scale({ div: 1e9, prefix: "NT$", suffix: "B" }, [1.494e12]).suffix, "T");
  // Not money: per-share amounts, percentages, unit counts and share counts keep their axis.
  for (const ax of [{ prefix: "$", decimals: 2 }, { suffix: "%", decimals: 0 }, { decimals: 0 }, { div: 1e6, suffix: "M", decimals: 1 }])
    assert.deepEqual(scale(ax, [5e9]), ax);
});

test("Operations draws on the scaled axis; refs follow it; hover chips keep kpis.yaml's unit", () => {
  const c = { y: { prefix: "C$", suffix: "M", decimals: 0 }, refs: [{ y: 4000 }], traces: [
    { name: "Revenue", kind: "bar", measure: "amount", points: [pt("2025Q1", 1800), pt("2025Q2", 5234)] }] };
  const axes = plain(run("opScaledAxes(c, 'All')", { c }));
  assert.deepEqual(axes.y, { prefix: "C$", suffix: "B", div: 1000 });
  const [rev] = plain(run("opTraces(c, 'All', [])", { c }));
  assert.deepEqual(rev.y, [1.8, 5.234]);
  assert.equal(plain(run("opRefs(c, opScaledAxes(c, 'All'))", { c }))[0].y0, 4);
  const ax = plain(run("opAxis(opScaledAxes(c, 'All').y)", { c }));
  assert.deepEqual([ax.tickprefix, ax.ticksuffix, ax.tickformat], ["C$", "B", undefined]); // Plotly's ticks: C$5B
  // The hover/band value is still read in kpis.yaml's unit, exactly.
  assert.equal(run("opAxisVal(5234, c.y)", { c }), "C$5234M");
  // The range shown decides the scale: the last quarter alone is still billions, 2025Q1 alone not.
  const early = { ...c, traces: [{ ...c.traces[0], points: [pt("2023Q1", 900), pt("2025Q2", 5234)] }] };
  assert.equal(plain(run("opScaledAxes(c, '1Y')", { c: early })).y.suffix, "B");
  const old = { ...c, traces: [{ ...c.traces[0], points: [pt("2025Q2", 900)] }] };
  assert.equal(plain(run("opScaledAxes(c, '1Y')", { c: old })).y.suffix, "M");
});

test("a stack scales on its tallest column, not its largest part", () => {
  const c = { stack: true, y: { div: 1e6, prefix: "$", suffix: "M", decimals: 0 }, traces: [
    { name: "A", kind: "bar", points: [pt("2025Q1", 6e8)] }, { name: "B", kind: "bar", points: [pt("2025Q1", 6e8)] },
    { name: "Share", kind: "line", axis: "y2", points: [pt("2025Q1", 50)] }], y2: { suffix: "%", decimals: 0 } };
  const axes = plain(run("opScaledAxes(c, 'All')", { c }));
  assert.equal(axes.y.suffix, "B");
  assert.deepEqual(axes.y2, { suffix: "%", decimals: 0 });
});

test("a range is remembered per card across companies and reloads; a bad one falls back", () => {
  run("setRange('op:segments', '10Y'); setRange('co:insider', '5Y')");
  assert.deepEqual(JSON.parse(store["terminal.ranges"]), { "op:segments": "10Y", "co:insider": "5Y" });
  // A reload: the in-memory choices are gone until restored from storage.
  run("for (const k of Object.keys(chartRanges)) delete chartRanges[k]");
  assert.equal(run("rangeOf('op:segments')"), "2Y");
  store["terminal.ranges"] = JSON.stringify({ "op:segments": "10Y", "co:insider": "5Y", "fin:revenue": "bogus" });
  run("restoreRanges()");
  assert.equal(run("rangeOf('op:segments')"), "10Y"); // the key has no ticker: every company's segments card
  assert.equal(run("rangeOf('fin:revenue')"), "2Y"); // an unknown value is dropped
  assert.equal(run("rangeOf('co:insider', '1Y', ['1Y', '2Y', '3Y', '5Y', '10Y', 'All'])"), "5Y");
  assert.equal(run("rangeOf('op:segments', '1Y', ['1Y', '2Y'])"), "1Y"); // not offered by this card
  assert.equal(run("rangeOf('op:never')"), "2Y");
  store["terminal.ranges"] = "{not json";
  assert.doesNotThrow(() => run("restoreRanges()"));
});

test("Technicals' range is part of the saved page state", () => {
  run("state.tr = '5Y'; save()");
  assert.equal(JSON.parse(store["terminal.state"]).tr, "5Y");
  run("state.tr = '1Y'; restore()");
  assert.equal(run("state.tr"), "5Y");
});

test("a range longer than the data names how much data there is", () => {
  const years = (traces, ext) => run("dataYears(traces, ext)", { traces, ext });
  const q = (n) => Array.from({ length: n }, (_, i) => `${2016 + Math.floor(i / 4)}Q${(i % 4) + 1}`);
  assert.equal(years([{ x: q(8) }], { lo: -0.5, hi: 7.5, date: false }), 2);
  assert.equal(years([{ x: ["2024H1", "2024H2", "2025H1"] }], { lo: -0.5, hi: 2.5, date: false }), 1.5);
  assert.equal(years([{ x: ["2023FY", "2024FY", "2025FY"] }], { lo: -0.5, hi: 2.5, date: false }), 3);
  assert.equal(years([{ x: ["Bear", "Base"] }], { lo: -0.5, hi: 1.5, date: false }), null);
  // Quarter-end points on a date axis count their last quarter too: 8 of them are 2 years.
  const ends = ["2024-03-31", "2024-06-30", "2024-09-30", "2024-12-31", "2025-03-31", "2025-06-30", "2025-09-30", "2025-12-31"];
  const ts = ends.map((d) => Date.parse(`${d}T00:00:00Z`));
  const y8 = years([{ x: ends }], { lo: ts[0], hi: ts.at(-1), date: true });
  assert.ok(Math.abs(y8 - 2) < 0.01, y8);
  // Dates beside a numeric axis (Technicals' volume profile): no single extent, dates still count.
  assert.ok(Math.abs(years([{ x: ends }, { x: [1e6, 2e6] }], null) - 2) < 0.01);
  const note = (rng, y) => plain(run("rangeNote(rng, y)", { rng, y }));
  assert.equal(note("2Y", 2), null);
  assert.equal(note("2Y", y8), null);
  assert.equal(note("All", 3), null);
  assert.equal(note("10Y", null), null);
  assert.deepEqual(note("10Y", 4.25), { text: "4.3Y of data", title: "Range 10Y: 4.3Y of data shown." });
  assert.equal(note("5Y", 4.85).text, "4.9Y of data"); // CEG's prices start Feb 2022
});

test("capital return restores only an unambiguous legacy choice; a canonical choice wins", () => {
  const restore = (saved) => {
    store["terminal.ranges"] = JSON.stringify(saved);
    return run("for (const k of Object.keys(chartRanges)) delete chartRanges[k]; restoreRanges(); rangeOf('op:capital_return')");
  };
  assert.equal(restore({ "op:shares": "3Y" }), "2Y");
  assert.equal(restore({ "op:buybacks": "5Y", "op:shareholder_returns": "10Y" }), "2Y");
  assert.equal(restore({ "op:capital_return": "1Y", "op:buybacks": "5Y" }), "1Y");
  assert.equal(restore({ "op:cash_returns": "invalid", "op:buybacks": "5Y", "op:capital": "5Y", "op:shares": "3Y" }), "5Y");
  assert.equal(JSON.parse(store["terminal.ranges"])["op:capital_return"], "5Y");
  assert.equal(run("rangeOf('op:shares')"), "3Y");
});

test("Operations trims across traces after range selection and keeps disclosure gaps and the short-range badge", () => {
  const c = { y: {}, y2: {}, traces: [
    { name: "Amount", points: [pt("2024Q4", null), pt("2025Q3", 2), pt("2025Q4", null)] },
    { name: "Rate", axis: "y2", points: [pt("2024Q4", null), pt("2025Q1", 0)], gaps: [pt("2025Q2", null)] },
  ] };
  const traces = plain(run("opTraces(c, '2Y')", { c }));
  assert.deepEqual(traces[0].x, ["2025Q1", "2025Q2", "2025Q3", "2025Q4"]);
  assert.deepEqual(traces[0].y, [null, null, 2, null]);
  assert.deepEqual(traces[1].y, [0, null, null, null]);
  assert.deepEqual(traces[2].x, ["2025Q2"]);
  assert.equal(run("rangeNote('2Y', dataYears(ts, { date: false })).text", { ts: traces }), "1Y of data");
  assert.equal(c.traces[0].points[0].p, "2024Q4");
});
