// Run with node --test tests/*.test.cjs. Shared axis rules: Operations charts keep every
// quarter on the axis (a quarter nobody reported is a gap, not a join), right axes tick at
// round numbers rather than Plotly 4's default "sync" (which aligns them to the left axis's
// gridlines), and a category axis opens on exactly its categories so marker padding cannot
// change how often its labels fall (the costs card labelled every third quarter). Opted-in
// traces (kpis.yaml `bridge: q4`) get a faint dashed Q3 -> Q1 connector over a missing Q4
// that adds no value, and an explicit null is a gap, never a zero.
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const vm = require("node:vm");

const app = readFileSync(join(__dirname, "../src/terminal/site/static/app.js"), "utf8");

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
    },
  };
  return e;
}
const drawn = [];
const context = {
  window: {}, console,
  document: { documentElement: {}, body: { replaceChildren() {} }, createElement: fakeElement },
  getComputedStyle: () => ({ getPropertyValue: (name) => `var(${name})` }),
  // plot() hands its traces and layout to Plotly.react; the stub records them.
  Plotly: { react: (el, traces, layout) => { drawn.push({ traces, layout }); return Promise.resolve(); } },
};
vm.runInNewContext(app, context);
const run = (code, vars = {}) => { Object.assign(context, vars); return vm.runInNewContext(code, context); };
run("wrapChart = () => ({ wrap: null, btn: null })"); // no card around the fake chart
const plain = (x) => JSON.parse(JSON.stringify(x));
const plotted = (traces, lay) => {
  drawn.length = 0;
  run("plot(el, traces, lay)", { el: { clientWidth: 426, on() {}, closest: () => null }, traces, lay });
  return plain(drawn[0].layout);
};

const endOf = (p) => {
  const y = p.slice(0, 4), t = p.slice(4);
  return `${y}-${{ Q1: "03-31", Q2: "06-30", Q3: "09-30", Q4: "12-31", H1: "06-30", H2: "12-31" }[t]}`;
};
const pt = (p, v) => ({ p, end: endOf(p), v, k: "as_first_filed" });
const periods = (labels) => plain(run("opPeriods(labels)", { labels }));

test("opPeriods fills every quarter or half between the first and last label", () => {
  assert.deepEqual(periods(["2017Q3", "2018Q1", "2017Q1", "2017Q2"]), ["2017Q1", "2017Q2", "2017Q3", "2017Q4", "2018Q1"]);
  assert.deepEqual(periods(["2024H1", "2025H2", "2024H1"]), ["2024H1", "2024H2", "2025H1", "2025H2"]);
  // Mixed or unknown labels are not guessed at: sorted, as they are.
  assert.deepEqual(periods(["2025Q2", "2024H1"]), ["2024H1", "2025Q2"]);
  assert.deepEqual(periods(["FY2025", "FY2023"]), ["FY2023", "FY2025"]);
  assert.deepEqual(periods([]), []);
});

test("a quarter no trace reports stays on the axis as a null, so the line breaks (META 2017Q4)", () => {
  const c = { y: { suffix: "%", decimals: 0 }, traces: [
    { name: "Ad impressions", kind: "line", measure: "pct", points: [pt("2017Q2", 32), pt("2017Q3", 20), pt("2018Q1", 10), pt("2018Q2", 8)] },
    { name: "Segment", kind: "bar", measure: "amount", points: [pt("2017Q3", 5)] },
  ] };
  const [line, bar] = plain(run("opTraces(c, 'All', [])", { c }));
  const quarters = ["2017Q2", "2017Q3", "2017Q4", "2018Q1", "2018Q2"];
  assert.deepEqual(line.x, quarters);
  assert.deepEqual(line.y, [32, 20, null, 10, 8]);
  assert.equal(line.connectgaps, undefined); // Plotly's default: no line across a null
  assert.deepEqual(bar.x, quarters);
  assert.deepEqual(bar.y, [null, 5, null, null, null]); // the drawn values are unchanged
});

test("a not-disclosed quarter after a series' last point is on the axis too", () => {
  const c = { y: {}, traces: [{ name: "Seats", kind: "line", measure: "amount", points: [pt("2025Q1", 1), pt("2025Q2", 2)], gaps: [pt("2025Q4")] }] };
  const [seats, gap] = plain(run("opTraces(c, 'All', [])", { c }));
  assert.deepEqual(seats.x, ["2025Q1", "2025Q2", "2025Q3", "2025Q4"]);
  assert.deepEqual(seats.y, [1, 2, null, null]);
  assert.deepEqual(gap.x, ["2025Q4"]);
});

test("right axes tick at round numbers; a chart's own range or tick mode is kept", () => {
  const traces = [{ type: "bar", x: ["2025Q1", "2025Q2"], y: [1, 2] }, { type: "scatter", x: ["2025Q1", "2025Q2"], y: [22.8, 55], yaxis: "y2" }];
  const lay = plotted(traces, { xaxis: { type: "category" }, yaxis: {}, yaxis2: { overlaying: "y", side: "right" } });
  assert.equal(lay.yaxis2.tickmode, "auto");
  assert.equal(lay.yaxis.tickmode, undefined); // the left axis keeps Plotly's own ticks
  const fixed = plotted(traces, { xaxis: { type: "category" }, yaxis2: { overlaying: "y", range: [0, 100] } });
  assert.deepEqual([fixed.yaxis2.tickmode, fixed.yaxis2.range], ["auto", [0, 100]]); // kpis.yaml range honoured
  const own = plotted(traces, { xaxis: { type: "category" }, yaxis2: { overlaying: "y", tickmode: "sync" } });
  assert.equal(own.yaxis2.tickmode, "sync");
});

test("a category axis opens on exactly its categories, whatever its markers' size", () => {
  const q = ["2025Q2", "2025Q3", "2025Q4", "2026Q1", "2026Q2", "2026Q3", "2026Q4", "2027Q1"];
  const costs = [{ type: "bar", x: q, y: q.map(() => 1) }, { type: "scatter", mode: "markers", x: q, y: q.map(() => 2), marker: { size: 16 } }];
  assert.deepEqual(plotted(costs, { xaxis: { type: "category" } }).xaxis.range, [-0.5, 7.5]);
  assert.deepEqual(plotted(costs, { xaxis: { type: "category", range: [2, 5] } }).xaxis.range, [2, 5]);
  // Date axes keep autorange.
  const dates = [{ type: "scatter", x: ["2025-01-02", "2025-06-30"], y: [1, 2] }];
  assert.equal(plotted(dates, {}).xaxis.range, undefined);
});

// GOOGL's monetization rates: Q1-Q3 stated, Q4 never (kpis.yaml `bridge: q4`).
const googl = (bridge = "q4", extra = []) => ({ y: { suffix: "%", decimals: 0 }, traces: [
  { name: "Paid clicks", kind: "line", measure: "pct", color: "accent", bridge, points: [
    pt("2024Q2", 5), pt("2024Q3", 6), pt("2025Q1", 4), pt("2025Q2", 3), pt("2025Q3", 7), ...extra, pt("2026Q1", 8)] },
  { name: "Network revenue", kind: "line", measure: "pct", color: "grey", dash: "dot", points: [
    pt("2024Q3", -1), pt("2024Q4", -2), pt("2025Q1", -3), pt("2025Q4", -4), pt("2026Q1", -5)] },
] });
const bridgeOf = (t, pts) => plain(run("opBridge(t, pts)", { t, pts }));

test("opBridge joins each reported Q3 to the next Q1 only across one absent or null Q4", () => {
  const c = googl();
  assert.deepEqual(bridgeOf(c.traces[0], c.traces[0].points), { x: ["2024Q3", "2025Q1", "2025Q1", "2025Q3", "2026Q1", "2026Q1"], y: [6, 4, null, 7, 8, null] });
  // An explicit null Q4 is absent too; a stated Q4 is not bridged.
  const withNull = googl("q4", [{ ...pt("2025Q4"), v: null }]).traces[0];
  assert.deepEqual(bridgeOf(withNull, withNull.points).x, ["2024Q3", "2025Q1", "2025Q1", "2025Q3", "2026Q1", "2026Q1"]);
  const stated = googl("q4", [pt("2025Q4", 9)]).traces[0];
  assert.deepEqual(bridgeOf(stated, stated.points).x, ["2024Q3", "2025Q1", "2025Q1"]);
  // No opt-in, other gaps (Q1 missing, two quarters missing) and half years: nothing.
  assert.equal(bridgeOf(googl(null).traces[0], googl().traces[0].points), null);
  assert.equal(bridgeOf({ bridge: "q4" }, [pt("2024Q3", 1), pt("2025Q2", 2)]), null);
  assert.equal(bridgeOf({ bridge: "q4" }, [pt("2024Q2", 1), pt("2024Q4", 2)]), null);
  assert.equal(bridgeOf({ bridge: "q4" }, [pt("2024H1", 1), pt("2025H1", 2)]), null);
});

test("bridges add no point, marker, hover or legend; Q4 stays null; Network revenue is not bridged", () => {
  const traces = plain(run("opTraces(c, 'All', [1, 0.3])", { c: googl() }));
  const [clicks, network, bridge] = traces;
  assert.equal(traces.length, 3);
  assert.equal(clicks.y[clicks.x.indexOf("2024Q4")], null);
  assert.equal(clicks.y[clicks.x.indexOf("2025Q4")], null);
  assert.deepEqual(clicks.y.filter((v) => v !== null), [5, 6, 4, 3, 7, 8]); // the reported values only
  assert.equal(network.y[network.x.indexOf("2025Q2")], null); // its own gaps stay gaps
  assert.deepEqual([bridge.mode, bridge.hoverinfo, bridge.showlegend, bridge.line.dash, bridge.meta.bridgeOf], ["lines", "skip", false, "dash", 0]);
  assert.notEqual(bridge.line.dash, network.line.dash); // distinct from the dotted Network revenue
  assert.equal(bridge.line.color, clicks.line.color);
  assert.equal(bridge.marker, undefined);
  assert.ok(bridge.x.every((p) => clicks.x.includes(p))); // on the chart's own categories: axis, zoom extent and hover columns agree
  assert.deepEqual(traces.map((t) => t.opacity), [1, 0.3, 0.5]);
});

test("a bridge follows focus at half the series' opacity, and only when both ends are in range", () => {
  const traces = plain(run("opTraces(c, 'All', [1, 1])", { c: googl() }));
  assert.deepEqual(plain(run("opDataOpacity(data, [0.3, 1])", { data: traces })), [0.3, 1, 0.15]);
  // 1Y back from 2026Q1 starts after 2025Q1: only the 2025Q3 -> 2026Q1 pair is drawn.
  const [, , oneYear] = plain(run("opTraces(c, '1Y', [1, 1])", { c: googl() }));
  assert.deepEqual(oneYear.x, ["2025Q3", "2026Q1", "2026Q1"]);
});

test("an explicit null value is drawn as a gap, not divided into zero", () => {
  const c = { y: { div: 1e9, suffix: "B" }, traces: [{ name: "Rev", kind: "bar", measure: "amount", points: [pt("2025Q1", 2e9), { ...pt("2025Q2"), v: null }, pt("2025Q3", 3e9)] }] };
  const [rev] = plain(run("opTraces(c, 'All', [])", { c }));
  assert.deepEqual(rev.y, [2, null, 3]);
});
