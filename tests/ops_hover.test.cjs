// Run with node --test tests/*.test.cjs. The Operations hover card (decision 242): row order
// (Total, stacked bars top to bottom, amounts, rates after the divider), focus tint, missing
// values dropped, a visible Total trace, value formats, swatches, source tags, half years,
// not-disclosed gaps, and that Plotly's own labels are off.
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const vm = require("node:vm");

const app = readFileSync(join(__dirname, "../src/terminal/site/static/app.js"), "utf8");
const css = readFileSync(join(__dirname, "../src/terminal/site/static/styles.css"), "utf8");
const COLORS = { ink: "#0f172a", accent: "#3054c0", orange: "#d97706", teal: "#0f766e", grey: "#a3adba" };

function fakeElement(tag) {
  const e = {
    nodeType: 1, tag, className: "", attrs: {}, children: [], text: "",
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
  return e;
}
function load() {
  const document = {
    documentElement: {},
    body: { replaceChildren() {} },
    createElement: fakeElement,
  };
  const context = {
    window: {}, document, console,
    getComputedStyle: () => ({ getPropertyValue: (name) => COLORS[name.replace(/^--/, "")] || `var(${name})` }),
  };
  vm.runInNewContext(app, context);
  return (code, vars = {}) => {
    Object.assign(context, vars);
    return vm.runInNewContext(code, context);
  };
}
const run = load();
const plain = (x) => JSON.parse(JSON.stringify(x));

const endOf = (p) => {
  const y = p.slice(0, 4), t = p.slice(4);
  const mon = { Q1: "03-31", Q2: "06-30", Q3: "09-30", Q4: "12-31", H1: "06-30", H2: "12-31" }[t];
  return `${y}-${mon}`;
};
const pt = (p, v, k = "as_first_filed") => ({ p, end: endOf(p), v, k });
const trace = (name, points, extra = {}) => ({ name, measure: "amount", kind: "line", points, ...extra });
const AXIS_B = { div: 1e9, prefix: "$", suffix: "B", decimals: 1 };
const AXIS_PCT0 = { suffix: "%", decimals: 0 };
const chartOf = (traces, extra = {}) => ({ y: AXIS_B, traces, ...extra });
const modelOf = (c, p, focus = null) => plain(run("opHoverModel(c, opChips(c), p, focus)", { c, p, focus }));
const names = (rows) => rows.map((r) => r.name);

test("stacked chart: Total first, stacked bars top to bottom, then amounts, rates after the divider", () => {
  const c = chartOf([
    trace("Services", [pt("2026Q1", 89.6e9)], { kind: "bar" }),
    trace("Cloud", [pt("2026Q1", 20e9)], { kind: "bar" }),
    trace("Other Bets", [pt("2026Q1", 0.4e9)], { kind: "bar" }),
    trace("Cloud margin", [pt("2026Q1", 32.94)], { measure: "pct", axis: "y2" }),
  ], { stack: true, y2: AXIS_PCT0 });
  const m = modelOf(c, "2026Q1", "@total");
  assert.equal(m.p, "2026Q1");
  assert.equal(m.end, "2026-03-31");
  assert.deepEqual(names(m.top), ["Total", "Other Bets", "Cloud", "Services"]);
  assert.deepEqual(m.top.map((r) => r.value), ["$110.0B", "$0.4B", "$20.0B", "$89.6B"]);
  assert.deepEqual(m.top.map((r) => r.swatch), ["box", "box", "box", "box"]);
  assert.equal(m.top[0].total, true);
  assert.equal(m.top[0].on, true);
  assert.deepEqual(names(m.rates), ["Cloud margin"]);
  assert.equal(m.rates[0].value, "32.9%"); // percentages get one decimal on a whole-number axis
  assert.equal(m.rates[0].swatch, "line");
});

test("focus tints its row; a trace without a value in the period is left out", () => {
  const c = chartOf([
    trace("Capex", [pt("2026Q3", 51.4e9)], { kind: "bar" }),
    trace("Depreciation", [pt("2026Q2", 8e9)], { kind: "bar" }),
  ], { y: { div: 1e9, prefix: "$", suffix: "B", decimals: 0 } });
  const m = modelOf(c, "2026Q3", "Capex");
  assert.deepEqual(names(m.top), ["Capex"]);
  assert.equal(m.top[0].on, true);
  assert.equal(m.top[0].value, "$51.4B"); // amounts get at least one decimal
  assert.equal(m.rates.length, 0);
});

test("a visible trace named Total is the total row; no pseudo Total is added", () => {
  const c = chartOf([
    trace("Short term", [pt("2026Q3", 5e9)], { kind: "bar" }),
    trace("Long term", [pt("2026Q3", 8e9)], { kind: "bar" }),
    trace("Total", [pt("2026Q3", 13e9)]),
  ], { stack: true });
  const m = modelOf(c, "2026Q3");
  assert.deepEqual(names(m.top), ["Total", "Long term", "Short term"]);
  assert.equal(m.top.filter((r) => r.total).length, 1);
});

test("multiples keep the axis decimals; dots get a round swatch; source tag kept", () => {
  const c = chartOf([
    trace("Backlog", [pt("2026Q3", 567.7e9)], { kind: "bar" }),
    trace("Cloud", [{ ...pt("2026Q3", 560.8e9), src: "mgmt" }], { kind: "dots" }),
    trace("Leverage", [pt("2026Q3", 3.8123)], { measure: "multiple", axis: "y2" }),
  ], { y2: { suffix: "x", decimals: 2 } });
  const m = modelOf(c, "2026Q3");
  assert.deepEqual(m.top.map((r) => [r.name, r.value, r.swatch]), [["Backlog", "$567.7B", "box"], ["Cloud", "$560.8B [mgmt]", "dot"]]);
  assert.deepEqual(m.rates.map((r) => r.value), ["3.81x"]);
});

test("half-year periods and not-disclosed gaps", () => {
  const c = chartOf([
    trace("Seats", [pt("2026H1", 2e9)], { kind: "bar" }),
    trace("Copilot", [pt("2025H2", 1e9)], { kind: "dots", gaps: [{ p: "2026H1", end: "2026-06-30" }] }),
  ]);
  const m = modelOf(c, "2026H1");
  assert.equal(m.end, "2026-06-30");
  assert.deepEqual(names(m.top), ["Seats"]);
  assert.deepEqual(m.gaps, ["Copilot: not disclosed"]);
});

test("Operations traces suppress Plotly's own hover labels but keep hover events", () => {
  const c = chartOf([trace("A", [pt("2026Q3", 1e9)], { kind: "bar" }), trace("B", [pt("2026Q3", 2e9)])]);
  const traces = plain(run("opTraces(c, 'All', [])", { c }));
  assert.deepEqual(traces.map((t) => t.hoverinfo), ["none", "none"]);
  assert.ok(traces.every((t) => t.hovertemplate === undefined));
});
