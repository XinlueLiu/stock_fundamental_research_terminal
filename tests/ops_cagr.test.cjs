// Run with node --test tests/*.test.cjs. Operations focus chips and the focused band:
// default focus (explicit kpis.yaml focus, stacked Total, most computable amount CAGRs,
// fallback/percent-only), chip order/Total rules (no duplicate visible Total), opacity per
// focus, band content for amounts (always the five CAGR slots, "—" with the reason where the
// history is too short; Latest + the five "—" slots when no span has a number), percentages
// (latest + points change with change decimals, always vs 1Y/3Y/5Y), multiples (latest + x
// change with axis change decimals) and ratios on amount axes, plus break marking, H1/H2
// labels and single-trace no chips.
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
const chipsOf = (c) => plain(run("opChips(c)", { c }));
const defaultOf = (c) => run("opDefaultFocus(c, opChips(c))", { c });
const bandOf = (c, key) => {
  const chip = run("opChips(c).find((ch) => ch.key === key)", { c, key });
  return run("opBand(c, chip)", { c, chip });
};
const notesOf = (c, key) => {
  const chip = run("opChips(c).find((ch) => ch.key === key)", { c, key });
  return [...run("opBandNotes(c, chip)", { c, chip })];
};
const cell = (item) => ({ label: item.children[0].text, value: item.children[1].text,
  cls: item.children[1].className, title: item.attrs.title });

test("amount band: CAGR spans use the full history with Financials values and tooltips", () => {
  const c = chartOf([trace("Cloud revenue", [pt("2024Q3", 100e9), pt("2025Q3", 120e9), pt("2026Q3", 132e9)])]);
  const band = bandOf(c, "Cloud revenue");
  assert.equal(band.className, "cagr");
  assert.equal(band.attrs["aria-label"], "Compound annual growth");
  const cells = band.children.map(cell);
  assert.deepEqual(cells.map((x) => x.label), ["1Y CAGR", "2Y CAGR", "3Y CAGR", "5Y CAGR", "10Y CAGR"]);
  assert.deepEqual(cells.map((x) => x.value), ["+10.0%", "+14.9%", "—", "—", "—"]);
  assert.equal(cells[0].title, "2025Q3 → 2026Q3: +10.00% a year");
  assert.equal(cells[1].title, "2024Q3 → 2026Q3: +14.89% a year");
  assert.equal(cells[2].title, "no 3Y CAGR: history starts 2024Q3");
  assert.equal(cells[4].title, "no 10Y CAGR: history starts 2024Q3");
  assert.equal(cells[0].cls, "up");
});

test("amount band: a negative or zero start keeps the span with '—' when another span has a number", () => {
  const c = chartOf([trace("A", [pt("2024Q3", 0), pt("2025Q3", 10e9), pt("2026Q3", 12e9)])]);
  const cells = bandOf(c, "A").children.map(cell);
  assert.deepEqual(cells.map((x) => x.value), ["+20.0%", "—", "—", "—", "—"]);
  assert.equal(cells[1].title, "no CAGR: needs a positive start and end (2024Q3 → 2026Q3)");
  assert.equal(cells[2].title, "no 3Y CAGR: history starts 2024Q3");
  // A gap inside the history is named as such, not as a short history.
  const gap = chartOf([trace("G", [pt("2023Q3", 8e9), pt("2024Q3", null), pt("2025Q3", 10e9), pt("2026Q3", 12e9)])]);
  assert.equal(bandOf(gap, "G").children.map(cell)[1].title, "no 2Y CAGR: no value for 2024Q3");
});

test("amount band: no span has a number -> Latest cell first in the axis format, then '—' cells", () => {
  const c = chartOf([trace("Free cash flow", [
    pt("2025Q3", -5e9), pt("2026Q3", -9_065_000_000),
  ])], { y: { div: 1e9, prefix: "$", suffix: "B", decimals: 0 } });
  const band = bandOf(c, "Free cash flow");
  assert.equal(band.className, "cagr");
  assert.equal(band.attrs["aria-label"], "Latest value and CAGR");
  const cells = band.children.map(cell);
  assert.deepEqual(cells.map((x) => x.label), ["Latest 2026Q3", "1Y CAGR", "2Y CAGR", "3Y CAGR", "5Y CAGR", "10Y CAGR"]);
  assert.deepEqual(cells.map((x) => x.value), ["-$9B", "—", "—", "—", "—", "—"]);
  assert.equal(cells[0].title, "2026Q3: -$9B");
  assert.equal(cells[0].cls, "");
  assert.equal(cells[1].title, "no CAGR: needs a positive start and end (2025Q3 → 2026Q3)");
  assert.equal(cells[1].cls, "");
});

test("amount band: too-short history (no span at all) shows Latest, then the five '—' slots", () => {
  const one = chartOf([trace("Backlog", [pt("2026Q3", 132e9)])]);
  const only = bandOf(one, "Backlog");
  assert.equal(only.className, "cagr");
  assert.equal(only.attrs["aria-label"], "Latest value and CAGR");
  const cells = only.children.map(cell);
  assert.deepEqual(cells[0], { label: "Latest 2026Q3", value: "$132.0B", cls: "", title: "2026Q3: $132.0B" });
  assert.deepEqual(cells.slice(1).map((x) => [x.label, x.value]), [["1Y CAGR", "—"], ["2Y CAGR", "—"], ["3Y CAGR", "—"], ["5Y CAGR", "—"], ["10Y CAGR", "—"]]);
  assert.ok(cells.slice(1).every((x) => /^no \d+Y CAGR: history starts 2026Q3$/.test(x.title)));
});

test("H1 and H2 labels: amount spans and percentage changes use the same half-year label", () => {
  for (const half of ["H1", "H2"]) {
    const c = chartOf([trace("Rev", [pt(`2024${half}`, 100e9), pt(`2025${half}`, 110e9), pt(`2026${half}`, 121e9)])]);
    const band = bandOf(c, "Rev");
    assert.deepEqual(band.children.map((x) => cell(x).title).slice(0, 3), [
      `2025${half} → 2026${half}: +10.00% a year`,
      `2024${half} → 2026${half}: +10.00% a year`,
      `no 3Y CAGR: history starts 2024${half}`,
    ]);
  }
  const pct = { y: AXIS_PCT0, traces: [trace("Margin", [pt("2025H1", 25), pt("2026H1", 36.2)], { measure: "pct" })] };
  const cell1 = cell(bandOf(pct, "Margin").children[1]);
  assert.equal(cell1.label, "vs 1Y");
  assert.equal(cell1.title, "2025H1 25% → 2026H1 36%: +11.2 pts");
});

test("lower_is_better on the axis colors a rise as bad and a fall as good", () => {
  const c = { y: { ...AXIS_PCT0, lower_is_better: true }, traces: [trace("Operating ratio", [
    pt("2023Q3", 64.9), pt("2025Q3", 63.6), pt("2026Q3", 64.8),
  ], { measure: "pct" })] };
  const cells = bandOf(c, "Operating ratio").children.map(cell);
  assert.deepEqual(cells.map((x) => [x.value, x.cls]), [["65%", ""], ["+1.2 pts", "down"], ["-0.1 pts", "up"], ["—", ""]]);
});

test("percentage band: latest value, then vs 1Y/3Y/5Y points changes with axis decimals floor 1", () => {
  const c = { y: AXIS_PCT0, traces: [trace("Cloud margin", [
    pt("2021Q3", 15.0), pt("2023Q3", 20.0), pt("2025Q3", 23.7), pt("2026Q3", 36.2),
  ], { measure: "pct" })] };
  const band = bandOf(c, "Cloud margin");
  assert.equal(band.className, "cagr");
  assert.equal(band.attrs["aria-label"], "Latest value and change");
  const cells = band.children.map(cell);
  assert.deepEqual(cells.map((x) => x.label), ["Latest 2026Q3", "vs 1Y", "vs 3Y", "vs 5Y"]);
  assert.deepEqual(cells.map((x) => x.value), ["36%", "+12.5 pts", "+16.2 pts", "+21.2 pts"]);
  assert.deepEqual(cells.map((x) => x.cls), ["", "up", "up", "up"]);
  assert.equal(cells[0].title, "2026Q3: 36%");
  assert.equal(cells[1].title, "2025Q3 24% → 2026Q3 36%: +12.5 pts");
  assert.equal(cells[2].title, "2023Q3 20% → 2026Q3 36%: +16.2 pts");
  assert.equal(cells[3].title, "2021Q3 15% → 2026Q3 36%: +21.2 pts");
  const oneDec = { y: { suffix: "%", decimals: 1 }, traces: [trace("Margin", [
    pt("2025Q3", 23.7), pt("2026Q3", 36.21),
  ], { measure: "pct" })] };
  const d1 = bandOf(oneDec, "Margin").children.map(cell);
  assert.deepEqual(d1.map((x) => x.value), ["36.2%", "+12.5 pts", "—", "—"]); // max(1, 1) decimals
  assert.equal(d1[2].title, "no change vs 3Y: history starts 2025Q3"); // three slots always
  const down = { y: AXIS_PCT0, traces: [trace("Margin", [pt("2025Q3", 23.7), pt("2026Q3", 20.0)], { measure: "pct" })] };
  const d = cell(bandOf(down, "Margin").children[1]);
  assert.equal(d.value, "-3.7 pts");
  assert.equal(d.cls, "down");
});

test("across a break: spans are shown marked * with a card note naming the break (decision 243)", () => {
  const bases = { restatements: [], acquisitions: [{ id: "acq", label: "Acme acquired", closed: "2024-08-01" }] };
  const broken = { y: AXIS_PCT0, traces: [trace("Margin", [
    pt("2021Q3", 10, "as_first_filed|acq:none"), pt("2023Q3", 20, "as_first_filed|acq:none"),
    pt("2024Q3", 21, "as_first_filed|acq:full"), pt("2025Q3", 23.7, "as_first_filed|acq:full"), pt("2026Q3", 36.2, "as_first_filed|acq:full"),
  ], { measure: "pct" })] };
  run("D = { bases }", { bases });
  try {
    const band = bandOf(broken, "Margin");
    assert.ok(band.children.every((x) => x.className === "citem")); // the band holds cells only
    const cells = band.children.map(cell);
    assert.deepEqual(cells.map((x) => x.label), ["Latest 2026Q3", "vs 1Y", "vs 3Y*", "vs 5Y*"]);
    assert.equal(cells[1].value, "+12.5 pts");
    assert.match(cells[2].title, /across Acme acquired, 2024-08-01/);
    assert.deepEqual(notesOf(broken, "Margin"), ["* Across Acme acquired, 2024-08-01: reported, not like-for-like."]);
    const amount = { y: AXIS_B, traces: [trace("Rev", [pt("2023Q3", 50e9, "as_first_filed|acq:none"), pt("2025Q3", 100e9, "as_first_filed|acq:full"), pt("2026Q3", 110e9, "as_first_filed|acq:full")])] };
    const ab = bandOf(amount, "Rev");
    assert.deepEqual(ab.children.map((x) => cell(x).label), ["1Y CAGR", "2Y CAGR", "3Y CAGR*", "5Y CAGR", "10Y CAGR"]);
    assert.equal(cell(ab.children[1]).title, "no 2Y CAGR: no value for 2024Q3"); // no star on a missing slot
    assert.deepEqual(notesOf(amount, "Rev"), ["* Across Acme acquired, 2024-08-01: reported, not like-for-like."]);
  } finally { run("D = null"); }
  const short = { y: AXIS_PCT0, traces: [trace("Margin", [pt("2024Q3", 20), pt("2025Q3", 23.7), pt("2026Q3", 36.2)], { measure: "pct" })] };
  assert.deepEqual(bandOf(short, "Margin").children.map((x) => cell(x).label), ["Latest 2026Q3", "vs 1Y", "vs 3Y", "vs 5Y"]);
  assert.deepEqual(notesOf(short, "Margin"), []);
});

test("a focused series that stops early says when in the card notes", () => {
  const c = { y: AXIS_B, traces: [
    trace("Bookings", [pt("2024Q4", 10e9), pt("2025Q4", 13e9)], { kind: "bar" }),
    trace("Down payments", [pt("2024Q4", 4e9), pt("2025Q4", 5e9), pt("2026Q3", 8e9)]),
  ] };
  assert.ok(bandOf(c, "Bookings").children.every((x) => x.className === "citem"));
  assert.deepEqual(notesOf(c, "Bookings"), ["Last reported 2025Q4; the chart runs to 2026Q3."]);
  assert.deepEqual(notesOf(c, "Down payments"), []);
});

test("a single series that stops before the company's newest quarter says so too (NFLX memberships)", () => {
  // The company's newest quarter is the latest period end with a value in any Financials series.
  const fin = (rows) => ({ "reported.quarterly": rows.map(([p, end, v]) => ({ p, end, v })) });
  const nflx = { series: { revenue: fin([["2026Q2", "2026-06-30", 1], ["2026Q3", "2026-09-30", 2]]), capex: fin([["2026Q4", "2026-12-31", null]]) } };
  const msft = { series: { revenue: fin([["2027Q1", "2026-09-30", 1]]) } };
  const aapl = { series: { revenue: fin([["2026Q4", "2026-09-26", 1]]) } };
  const note = (c, key) => notesOf(c, key)[0];
  const members = { y: AXIS_B, traces: [trace("Memberships", [pt("2023Q4", 260e6), pt("2024Q4", 301e6)], { kind: "bar" })] };
  try {
    run("D = d", { d: nflx });
    assert.equal(note(members, "Memberships"), "Last reported 2024Q4; the company has reported to 2026Q3.");
    // A series that runs to the newest quarter has no note (a null period does not count).
    const current = { y: AXIS_B, traces: [trace("Revenue", [pt("2025Q3", 1e9), pt("2026Q3", 2e9)])] };
    assert.equal(note(current, "Revenue"), undefined);
    // A chart that runs past the company (MSFT's guide to 2027Q2) keeps the chart note only:
    // the series that reach the newest quarter get none.
    run("D = d", { d: msft });
    const guide = { y: AXIS_PCT0, traces: [
      trace("Azure growth", [{ p: "2026Q1", end: "2025-09-30", v: 40 }, { p: "2027Q1", end: "2026-09-30", v: 39 }], { measure: "pct" }),
      trace("Guide", [{ p: "2027Q2", end: "2026-12-31", v: 37 }], { measure: "pct" }),
    ] };
    assert.equal(note(guide, "Azure growth"), "Last reported 2027Q1; the chart runs to 2027Q2.");
    assert.equal(note(guide, "Guide"), undefined);
    // A few days apart is the same quarter (fiscal weeks): AAPL's 2026-09-26 against 2026-09-30.
    run("D = d", { d: aapl });
    assert.equal(note({ y: AXIS_B, traces: [trace("Units", [pt("2025Q3", 1e9), pt("2026Q3", 2e9)])] }, "Units"), undefined);
  } finally { run("D = null"); }
});

test("multiple band: latest and x changes use the axis decimals (floor 1 for changes)", () => {
  const c = { y: { suffix: "x", decimals: 2 }, traces: [trace("ratio", [
    pt("2021Q3", 1.5847), pt("2023Q3", 0.8983), pt("2025Q3", 1.1566), pt("2026Q3", 1.1962),
  ], { measure: "multiple" })] };
  const cells = bandOf(c, "ratio").children.map(cell);
  assert.deepEqual(cells.map((x) => x.label), ["Latest 2026Q3", "vs 1Y", "vs 3Y", "vs 5Y"]);
  assert.deepEqual(cells.map((x) => x.value), ["1.20x", "+0.04x", "+0.30x", "-0.39x"]);
  assert.equal(cells[0].title, "2026Q3: 1.20x");
  assert.equal(cells[1].title, "2025Q3 1.16x → 2026Q3 1.20x: +0.04x");
  assert.equal(cells[3].cls, "down");
  const one = { y: { suffix: "x", decimals: 1 }, traces: [trace("Net leverage", [
    pt("2021Q3", 1.2), pt("2023Q3", 2.9), pt("2025Q3", 3.4), pt("2026Q3", 3.8),
  ], { measure: "multiple" })] };
  const cs = bandOf(one, "Net leverage").children.map(cell);
  assert.deepEqual(cs.map((x) => x.value), ["3.8x", "+0.4x", "+0.9x", "+2.6x"]);
  assert.equal(cs[1].title, "2025Q3 3.4x → 2026Q3 3.8x: +0.4x");
});

test("ratio on an amount axis: latest and change in the axis unit and format", () => {
  const c = { y: { prefix: "$", decimals: 2 }, traces: [trace("Owner EPS", [
    pt("2025Q3", 6.2), pt("2026Q3", 6.5),
  ], { measure: "ratio" })] };
  const cells = bandOf(c, "Owner EPS").children.map(cell);
  assert.deepEqual(cells.map((x) => x.value), ["$6.50", "+$0.30", "—", "—"]);
  assert.equal(cells[0].title, "2026Q3: $6.50");
  assert.equal(cells[1].title, "2025Q3 $6.20 → 2026Q3 $6.50: +$0.30");
  const asym = { y: { prefix: "€", suffix: "M", decimals: 0 }, traces: [trace("System sales per system", [
    pt("2025Q3", 77), pt("2026Q3", 69),
  ], { measure: "ratio" })] };
  assert.deepEqual(bandOf(asym, "System sales per system").children.map((x) => cell(x).value), ["€69M", "-€8M", "—", "—"]);
});

test("chips replace the legend: Total first on a stack of two or more amount bars, then trace order", () => {
  const bars = [
    trace("Services", [pt("2024Q3", 8e9), pt("2025Q3", 10e9), pt("2026Q3", 12e9)], { kind: "bar", color: "accent" }),
    trace("Cloud", [pt("2024Q3", 3e9), pt("2025Q3", 4e9), pt("2026Q3", 5e9)], { kind: "bar", color: "orange" }),
  ];
  const margin = trace("Cloud margin", [pt("2025Q3", 20), pt("2026Q3", 36.2)], { measure: "pct", color: "red" });
  const c = chartOf([bars[0], bars[1], margin], { stack: true });
  const chips = chipsOf(c);
  assert.deepEqual(chips.map((x) => x.label), ["Total", "Services", "Cloud", "Cloud margin"]);
  assert.deepEqual(chips.map((x) => x.key), ["@total", "Services", "Cloud", "Cloud margin"]);
  assert.deepEqual(chips.map((x) => x.measure), ["amount", "amount", "amount", "pct"]);
  assert.equal(chips[0].color, "ink");
  assert.equal(defaultOf(c), "@total");
  // Total sums complete periods only.
  assert.deepEqual(plain(chips[0].points.map((p) => [p.p, p.v])), [["2024Q3", 11e9], ["2025Q3", 14e9], ["2026Q3", 17e9]]);
});

test("chip rule: no Total with fewer than two stacked amount bars; empty traces are skipped", () => {
  const oneBar = chartOf([
    trace("Services", [pt("2025Q3", 10e9), pt("2026Q3", 12e9)], { kind: "bar" }),
    trace("Cloud", [], { kind: "bar" }),
    trace("Margin", [pt("2025Q3", 20), pt("2026Q3", 25)], { measure: "pct" }),
  ], { stack: true });
  const chips = chipsOf(oneBar);
  assert.deepEqual(chips.map((x) => x.label), ["Services", "Margin"]);
  assert.equal(defaultOf(oneBar), "Services");
  const nonStack = chartOf([
    trace("Services", [pt("2025Q3", 10e9), pt("2026Q3", 12e9)], { kind: "bar" }),
    trace("Cloud", [pt("2025Q3", 4e9), pt("2026Q3", 5e9)], { kind: "bar" }),
  ]);
  assert.deepEqual(chipsOf(nonStack).map((x) => x.label), ["Services", "Cloud"]);
});

test("no pseudo Total when the chart already has a visible trace named Total (any case)", () => {
  const c = chartOf([
    trace("Current liabilities", [pt("2024Q3", 10e9), pt("2025Q3", 11e9), pt("2026Q3", 12e9)], { kind: "bar", color: "orange" }),
    trace("Non-current", [pt("2024Q3", 5e9), pt("2025Q3", 6e9), pt("2026Q3", 7e9)], { kind: "bar", color: "green" }),
    trace("Total", [pt("2024Q3", 15e9), pt("2025Q3", 17e9), pt("2026Q3", 19e9)], { kind: "line", color: "red" }),
  ], { stack: true });
  const chips = chipsOf(c);
  assert.deepEqual(chips.map((x) => x.label), ["Current liabilities", "Non-current", "Total"]);
  assert.ok(!chips.some((x) => x.key === "@total"));
  assert.deepEqual(chips.map((x) => !!x.total), [false, false, true]);
  assert.equal(defaultOf(c), "Total"); // the visible total gets the stacked-total priority
  assert.deepEqual(plain(run('opOpacity(c, opChips(c), "Total")', { c })), [1, 1, 1]);
  assert.deepEqual(plain(run('opOpacity(c, opChips(c), "Non-current")', { c })), [0.3, 1, 0.3]);
  const lower = chartOf([
    trace("A", [pt("2025Q3", 1), pt("2026Q3", 2)], { kind: "bar" }),
    trace("B", [pt("2025Q3", 1), pt("2026Q3", 2)], { kind: "bar" }),
    trace("total", [pt("2025Q3", 2), pt("2026Q3", 4)]),
  ], { stack: true });
  assert.equal(chipsOf(lower).some((x) => x.key === "@total"), false);
  assert.equal(defaultOf(lower), "total");
});

test("default focus: Total first while computable, else most computable amount CAGRs, then old fallback", () => {
  // Total stays first when it has any computable cell, even if a part has more cells.
  const stacked = chartOf([
    trace("A", [pt("2021Q3", 8e9), pt("2022Q3", 9e9), pt("2023Q3", 10e9), pt("2024Q3", 11e9), pt("2025Q3", 12e9), pt("2026Q3", 13e9)], { kind: "bar" }),
    trace("B", [pt("2021Q3", 3e9), pt("2022Q3", 3.5e9), pt("2023Q3", 4e9), pt("2024Q3", 4.5e9), pt("2025Q3", 5e9), pt("2026Q3", 5.5e9)], { kind: "bar" }),
  ], { stack: true });
  assert.equal(defaultOf(stacked), "@total");
  // Total with no computable cell (sum is zero) -> part with the most cells; ties keep order.
  const zeroTotal = chartOf([
    trace("A", [pt("2024Q3", 1e9), pt("2025Q3", 2e9), pt("2026Q3", 3e9)], { kind: "bar" }),
    trace("B", [pt("2024Q3", -1e9), pt("2025Q3", -2e9), pt("2026Q3", -3e9)], { kind: "bar" }),
  ], { stack: true });
  assert.equal(plain(run("opChips(c)[0].points.map((p) => p.v)", { c: zeroTotal })).every((v) => v === 0), true);
  assert.equal(defaultOf(zeroTotal), "A");
  // Most computable amount CAGRs wins among amount traces; ties go to kpis.yaml order.
  const two = chartOf([
    trace("Few", [pt("2025Q3", 10e9), pt("2026Q3", 12e9)]), // 1Y only
    trace("More", [pt("2024Q3", 8e9), pt("2025Q3", 10e9), pt("2026Q3", 12e9)]), // 1Y + 2Y
    trace("Also two", [pt("2024Q3", 8e9), pt("2025Q3", 10e9), pt("2026Q3", 12e9)]),
  ]);
  assert.equal(defaultOf(two), "More");
  const tie = chartOf([
    trace("First", [pt("2024Q3", 8e9), pt("2025Q3", 10e9), pt("2026Q3", 12e9)]),
    trace("Second", [pt("2024Q3", 8e9), pt("2025Q3", 10e9), pt("2026Q3", 12e9)]),
  ]);
  assert.equal(defaultOf(tie), "First");
  // No amount trace has a computable cell -> old order (Total, first amount, first trace).
  const allDashes = chartOf([
    trace("A", [pt("2025Q3", -1e9), pt("2026Q3", -2e9)]),
    trace("B", [pt("2025Q3", -1e9), pt("2026Q3", -2e9)]),
  ]);
  assert.equal(defaultOf(allDashes), "A");
  // Percent-only (and multiple-only) charts keep the first trace.
  const pctOnly = { y: AXIS_PCT0, traces: [
    trace("A", [pt("2025Q3", 20), pt("2026Q3", 25)], { measure: "pct" }),
    trace("B", [pt("2025Q3", 10), pt("2026Q3", 12)], { measure: "pct" }),
  ] };
  assert.equal(defaultOf(pctOnly), "A");
  const multOnly = { y: { suffix: "x", decimals: 1 }, traces: [
    trace("M", [pt("2025Q3", 2), pt("2026Q3", 3)], { measure: "multiple" }),
    trace("R", [pt("2025Q3", 1), pt("2026Q3", 2)], { measure: "ratio" }),
  ] };
  assert.equal(defaultOf(multOnly), "M");
});

test("explicit kpis.yaml focus overrides the default rule when the chip exists", () => {
  const c = chartOf([
    trace("A", [pt("2024Q3", 8e9), pt("2025Q3", 10e9), pt("2026Q3", 12e9)]),
    trace("B", [pt("2025Q3", 10e9), pt("2026Q3", 12e9)]),
  ], { focus: "B" });
  assert.equal(defaultOf(c), "B");
  const missing = chartOf([
    trace("A", [pt("2025Q3", 10e9), pt("2026Q3", 12e9)]),
    trace("B", [pt("2025Q3", 10e9), pt("2026Q3", 12e9)]),
  ], { focus: "Gone" }); // a trace with no points at build time is not a chip
  assert.equal(defaultOf(missing), "A");
});

test("opacity per focus: Total keeps every stacked bar at 1, others fade to 0.3", () => {
  const c = chartOf([
    trace("A", [pt("2025Q3", 1), pt("2026Q3", 2)], { kind: "bar" }),
    trace("B", [pt("2025Q3", 1), pt("2026Q3", 2)], { kind: "bar" }),
    trace("Margin", [pt("2025Q3", 20), pt("2026Q3", 25)], { measure: "pct" }),
  ], { stack: true });
  const opacity = (focus) => plain(run("opOpacity(c, opChips(c), focus)", { c, focus }));
  assert.deepEqual(opacity("@total"), [1, 1, 0.3]);
  assert.deepEqual(opacity("A"), [1, 0.3, 0.3]);
  assert.deepEqual(opacity("Margin"), [0.3, 0.3, 1]);
});

test("single-trace charts (and traces with no points) render no chip row", () => {
  const single = chartOf([trace("Only", [pt("2025Q3", 10e9), pt("2026Q3", 12e9)])]);
  const chips = run("opChips(c)", { c: single });
  assert.equal(chips.length, 1);
  assert.equal(run("opChipRow(chips, opDefaultFocus(c, chips), () => {})", { c: single, chips }), null);
  const withEmpty = chartOf([
    trace("Only", [pt("2025Q3", 10e9), pt("2026Q3", 12e9)]),
    trace("Never disclosed", []),
  ]);
  const chips2 = run("opChips(c)", { c: withEmpty });
  assert.equal(chips2.length, 1);
  assert.equal(run("opChipRow(chips, opDefaultFocus(c, chips), () => {})", { c: withEmpty, chips: chips2 }), null);
});

test("chip row markup: buttons carry aria-pressed and swatch; keyboard-focusable button elements", () => {
  const c = chartOf([
    trace("A", [pt("2025Q3", 1), pt("2026Q3", 2)], { kind: "bar", color: "accent" }),
    trace("B", [pt("2025Q3", 1), pt("2026Q3", 2)], { kind: "bar", color: "orange" }),
  ], { stack: true });
  const chips = run("opChips(c)", { c });
  const row = run("opChipRow(chips, '@total', () => {})", { chips });
  assert.equal(row.className, "fchips");
  assert.equal(row.attrs.role, "group");
  assert.equal(row.attrs["aria-label"], "Focus series");
  assert.equal(row.children.length, 3);
  assert.deepEqual(row.children.map((b) => [b.tag, b.attrs.type, b.attrs["aria-pressed"]]), [
    ["button", "button", "true"], ["button", "button", "false"], ["button", "button", "false"],
  ]);
  assert.deepEqual(row.children.map((b) => b.children[1]), ["Total", "A", "B"]);
  assert.equal(row.children[1].children[0].className, "fsw");
  assert.equal(row.children[1].children[0].attrs.style, "background:#3054c0");
});

test("Operations styles: chips wrap; old compact table CSS is gone; Financials band untouched", () => {
  assert.match(css, /\.fchips \{ display: flex; flex-wrap: wrap; align-items: center; gap: 3px; margin: 7px 0 0; min-width: 0; \}/);
  assert.match(css, /\.fchip \{ display: inline-flex; align-items: center; gap: 3px; padding: 2px 4px; border: 1px solid var\(--line\);/);
  assert.match(css, /\.fchip\[aria-pressed="true"\] \{ color: var\(--ink\); border-color: var\(--ink\); background: var\(--chip\); font-weight: 600; \}/);
  assert.match(css, /\.fchip \.fsw \{ width: 6px; height: 6px; border-radius: 2px; flex: 0 0 auto; \}/);
  assert.doesNotMatch(css, /\.cagr\.ops/);
  assert.doesNotMatch(app, /opCagrRow|opCagrLines/);
  assert.match(css, /\.cagr \{ display: grid; grid-template-columns: repeat\(auto-fit, minmax\(72px, 1fr\)\)/);
});

test("stacked Operations bars use relative mode, so a loss stacks below zero", () => {
  // "stack" adds bars in trace order whatever their sign: INTC Foundry's -$5.8B was drawn
  // from Products' +$3.3B down across zero, hiding Products.
  assert.match(app, /barmode: c\.stack \? "relative" : "group"/);
});
