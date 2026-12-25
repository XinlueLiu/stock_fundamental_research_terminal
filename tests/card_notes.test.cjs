// Run with node --test tests/*.test.cjs. Card notes in the title's term box (not under the
// chart), the Scenarios case order (bear, base, bull, then the rest), and tripwire readings in
// their own unit.
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const vm = require("node:vm");

const app = readFileSync(join(__dirname, "../src/terminal/site/static/app.js"), "utf8");
function fakeElement(tag) {
  const e = {
    nodeType: 1, tag, className: "", attrs: {}, children: [], text: "", style: {}, events: {},
    setAttribute(k, v) { this.attrs[k] = v; },
    addEventListener(k, fn) { this.events[k] = fn; },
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
const pop = Object.assign(fakeElement("div"), { offsetWidth: 300, offsetHeight: 100, showPopover() {} });
const scenarios = fakeElement("section");
const fill = pop.replaceChildren;
pop.replaceChildren = (...items) => { pop.raw = items; fill(...items); }; // the native one writes a null as "null"
const context = {
  window: { GLOSSARY: { revenue: { term: "Revenue", text: "Total sales.", how: "As filed." } } }, console, innerWidth: 1500, innerHeight: 1000,
  document: { documentElement: {}, body: { replaceChildren() {} }, createElement: fakeElement,
    querySelector: (s) => ({ "#termpop": pop, "#tab-scenarios": scenarios })[s] || null },
  getComputedStyle: () => ({ getPropertyValue: (name) => `var(${name})` }),
};
vm.runInNewContext(app, context);
const run = (code, vars = {}) => { Object.assign(context, vars); return vm.runInNewContext(code, context); };

// A title button inside a card head, whose card holds the chart div.
function titleIn(chart, head = ".cardhead") {
  const card = { querySelector: (s) => (s === ".chart" ? chart : null) };
  return { getBoundingClientRect: () => ({ left: 10, top: 10, bottom: 30 }),
    closest: (s) => (s.split(", ").includes(head) ? { parentElement: card } : null) };
}
const popLines = () => pop.children.filter((c) => c.className === "how").map((c) => c.text);

test("a card title's box adds the card's notes after the definition", () => {
  const chart = {};
  run("setNotes(chart, 'yoy', ['YoY is blank here.', false]); setNotes(chart, 'cagr', ['* Across a break.'])", { chart });
  run("D = { glossary: {} }; showTerm(btn, 'revenue')", { btn: titleIn(chart) });
  assert.deepEqual(popLines(), ["As filed.", "YoY is blank here.", "* Across a break."]);
  assert.ok(pop.raw.every((x) => x && x.nodeType)); // no caption: no null for the browser to print
  // A redraw of one source replaces only its lines; the dialog's head reads its own chart.
  run("setNotes(chart, 'cagr', [])", { chart });
  run("showTerm(btn, 'revenue')", { btn: titleIn(chart, ".expandhead") });
  assert.deepEqual(popLines(), ["As filed.", "YoY is blank here."]);
});

test("each scenario tile prices its exported stakes, including zero and legacy fallback", () => {
  const cases = [["bear", 0], ["base", 9], ["bull", undefined]].map(([id, non_core_per_share]) => ({
    id, label: id, fy_end_owner_eps: 4, applied_multiple: 20, dividends: [], non_core_per_share,
  }));
  const d = { scenarios: { scenarios: cases, horizon: 5, eps0: 2, entry_price: 50,
    non_core_per_share: 12, rules: { target_return: 0.15 } } };
  const original = run("scenarioDetails");
  try {
    run("D = d; scenarioDetails = () => null; renderScenarios()", { d });
    const tiles = scenarios.children[0].children[2].children.slice(0, 3);
    for (const [i, nc] of [0, 9, 12].entries()) {
      // Same cash flows as the Python engine: terminal value only, no dividends.
      const pct = (100 * (((80 + nc) / 50) ** (1 / 5) - 1)).toFixed(1);
      assert.equal(tiles[i].children[1].text, `+${pct}% / yr`);
      assert.match(tiles[i].text, new RegExp(`Stakes \\$${nc}\\.00 a share`));
    }
    assert.match(scenarios.children[1].text, /Price then \$89\.00/);
  } finally {
    run("scenarioDetails = original", { original });
  }
});

test("a yearly dividend path drives the calculator, and the page says who uses which", () => {
  const row = (id, eps, m, dividends, own) => ({ id, label: id, fy_end_owner_eps: eps, applied_multiple: m, dividends, ...(own ? { own_dividends: true } : {}) });
  const path = [1, 2, 3, 4, 5];
  const d = { scenarios: { scenarios: [row("bear", 3, 15, [1, 1, 1, 1, 1], true), row("base", 4, 20, path)], horizon: 5,
    base_year: 2026, end_year: 2031, eps0: 2, entry_price: 50, dividend_payout: null, dividend_path: path,
    dividend_source: "test", rules: { target_return: 0.15 } } };
  const original = run("scenarioDetails");
  const pv = (exit, divs, r) => exit / (1 + r) ** divs.length + divs.reduce((a, x, i) => a + x / (1 + r) ** (i + 1), 0);
  const max = (exit, divs) => new RegExp(`Max price for 15% \\$${pv(exit, divs, 0.15).toFixed(2)}`);
  const shown = (i) => Number(scenarios.children[0].children[2].children[i].children[1].text.match(/[\d.]+/)[0]) / 100;
  try {
    run("D = d; scenarioDetails = () => null; renderScenarios()", { d });
    const note = scenarios.children[0].children[1].text;
    assert.match(note, /\$1\.00 \/ \$2\.00 \/ \$3\.00 \/ \$4\.00 \/ \$5\.00 in cash per share, FY2027 to FY2031 \(test\)\./);
    assert.match(note, /bear pays its own: \$1\.00 \/ .*Every other case, the stress cases and Your scenario use the first list\.$/);
    // Bear's tile discounts its own dividends; base and Your scenario the path.
    assert.ok(Math.abs(pv(45, [1, 1, 1, 1, 1], shown(0)) - 50) < 0.15);
    for (const i of [1, 2]) assert.ok(Math.abs(pv(80, path, shown(i)) - 50) < 0.2);
    assert.match(scenarios.children[1].text, max(80, path));

    // A longer holding period repeats the last dividend, and the note says so; a shorter one stops.
    run("myCase.years = 7; myCase.growth = 0; renderScenarios()");
    assert.match(scenarios.children[0].children[1].text, /first list, and its last dividend repeats after FY2031\.$/);
    assert.match(scenarios.children[1].text, max(40, [...path, 5, 5]));
    run("myCase.years = 2; renderScenarios()");
    assert.match(scenarios.children[1].text, max(40, [1, 2]));
  } finally {
    run("scenarioDetails = original; delete myCase.years; delete myCase.growth", { original });
  }
});

test("a term outside a card head shows the definition only", () => {
  const chart = {};
  run("setNotes(chart, 'yoy', ['YoY is blank here.'])", { chart });
  run("showTerm(btn, 'revenue')", { btn: titleIn(chart, ".somewhere-else") });
  assert.deepEqual(popLines(), ["As filed."]);
});

test("each draw starts from the spec's own note only", () => {
  const chart = {};
  run("setNotes(chart, 'yoy', ['old']); resetNotes(chart, { note: 'Marker size scales with value.' })", { chart });
  assert.deepEqual([...run("notesOf(chart)", { chart })], ["Marker size scales with value."]);
  run("resetNotes(chart, {})", { chart });
  assert.deepEqual([...run("notesOf(chart)", { chart })], []);
});

test("scenario cases: bear, base, bull by id lead in that order; the rest keep their order", () => {
  const ids = (xs) => xs.map((c) => c.id);
  const split = (list) => [...run("splitCases(cs)", { cs: list.map((id) => ({ id })) })].map((part) => ids([...part]));
  assert.deepEqual(split(["base", "bear", "bull"]), [["bear", "base", "bull"], []]);
  // CEG: no bull; its "Phase 3 bear" has id bear, the other cases go under Other cases.
  assert.deepEqual(split(["base", "mgmt_path", "haircut", "political_bear", "bear"]), [["bear", "base"], ["mgmt_path", "haircut", "political_bear"]]);
  assert.deepEqual(split(["base", "ms_path", "aws_leverage"]), [["base"], ["ms_path", "aws_leverage"]]);
});

test("Scenarios shows primary cases, collapses the rest, and fills the calculator from the base id", () => {
  const kinds = { bear: "Bear", base: "Base", bull: "Bull" };
  const row = (id, label, eps, multiple) => ({ id, label, case: kinds[id], fy_end_owner_eps: eps, applied_multiple: multiple });
  const cases = [row("base", "Base", 4, 22), row("alt", "Base-like alternative", 3, 30),
    row("bull", "Upside", 6, 25), row("bear", "Downside", 1, 15)];
  const d = { scenarios: { scenarios: cases, horizon: 5, eps0: 2, entry_price: 50,
    rules: { target_return: 0.15 }, probability_note: "No probabilities in research" } };
  const original = run("scenarioDetails");
  try {
    run("D = d; scenarioDetails = () => null; renderScenarios()", { d });
    const [summary, calculator] = scenarios.children;
    const [, , tiles, weighting, extra] = summary.children;
    // Standard heading by id; the research's own name follows only when it differs.
    assert.deepEqual(tiles.children.map((tile) => tile.children[0].text), ["Bear · Downside", "Base", "Bull · Upside", "Your scenario"]);
    assert.equal(tiles.children.at(-1).children[3].text, "Exit P/E 22x");
    assert.equal(weighting.text, "No probabilities in research");
    assert.equal(extra.tag, "details");
    assert.equal(extra.attrs.open, undefined);
    assert.match(extra.text, /Other cases \(1\).*Base-like alternative/);
    assert.match(calculator.text, /EPS in 5 years \$4\.00/);

    // Base only: Bear and Bull keep their slots as placeholders, with no numbers.
    d.scenarios.scenarios = [cases[0]];
    d.scenarios.missing_cases = [{ id: "bear", label: "Bear", note: "Not in research" }, { id: "bull", label: "Bull", note: "Not in research" }];
    run("renderScenarios()");
    const row0 = scenarios.children[0];
    assert.equal(row0.children.length, 4); // no "Other cases (0)" on a base-only company
    assert.deepEqual([0, 2].map((i) => row0.children[2].children[i].text), ["Bear Not in research", "Bull Not in research"]);
    assert.deepEqual(row0.children[2].children.map((tile) => tile.className), ["tile placeholder", "tile", "tile placeholder", "tile mine"]);

    // Weighted at today's close when the research gives probabilities.
    d.scenarios.scenarios = cases.map((c) => ({ ...c, probability: { bear: 0.25, base: 0.5, bull: 0.25 }[c.id] ?? 0 }));
    d.scenarios.missing_cases = [];
    d.scenarios.probability_note = null;
    d.scenarios.today = { price: 50, date: "2026-12-11", weighted_irr: 0.123, scenarios: [] };
    run("renderScenarios()");
    assert.equal(scenarios.children[0].children[3].text, "Probability-weighted return: +12.3% / yr (Bear 25% · Base 50% · Bull 25%, from the research).");
    delete d.scenarios.today;
    delete d.scenarios.missing_cases;
    d.scenarios.probability_note = "No probabilities in research";

    d.scenarios.scenarios = [row("base", "Unavailable", null, 35), cases[1], cases[2], cases[3]];
    run("renderScenarios()");
    assert.equal(scenarios.children[0].children[2].children.at(-1).children[3].text, "Exit P/E 30x");
    assert.match(scenarios.children[1].text, /EPS in 5 years \$3\.00/);

    d.scenarios.scenarios = [row("base", "Unavailable", null, 35)];
    run("renderScenarios()");
    assert.equal(scenarios.children[0].children[2].children.at(-1).children[3].text, "Exit P/E 20x");
    assert.match(scenarios.children[0].children[2].children.at(-1).text, /EPS growth 10\.0%/);
  } finally {
    run("scenarioDetails = original", { original });
  }
});

test("Scenarios uses the configured basis throughout and preserves calculator results", () => {
  const base = { id: "base", label: "Base", fy_end_owner_eps: 202, applied_multiple: 20.5,
    path: [{ year: 1, owner_eps: 115 }] };
  const d = { scenarios: { scenarios: [base], horizon: 5, base_year: 2026, end_year: 2031,
    eps0: 100.1, entry_price: 2049.95, dividend_payout: 0.04, dividend_source: "test",
    rules: { target_return: 0.15, exit_multiples: [20.5], line_multiples: [20.5] },
    today: { price: 2049.95, date: "2026-12-15", scenarios: [base], gate: { status: "pass" } },
    stress: [{ ...base, irr: { "20.5": 0.15 } }], sensitivity: { entry_price: 2049.95 } } };
  const original = run("chartCard");
  const text = (node) => node.nodeType ? node.children.map(text).join(" ").trim() : node;
  try {
    run("chartCard = (spec) => h('div', {}, spec.title); D = d; renderScenarios()", { d });
    assert.match(text(scenarios), /Owner EPS now \(\$, FY2026\).*Exit P\/E \(x\)/);
    assert.match(text(scenarios), /EPS growth \/ yr P\/E today → exit P\/E effect \/ yr/);
    const outputs = () => scenarios.children[1].children[2].children.map((tile) => tile.children[1].text);
    const defaultValues = outputs();

    d.scenarios.presentation_basis = { per_share: "normalized FCFA2S/share", multiple: "price-to-FCFA2S" };
    run("renderScenarios()");
    assert.match(text(scenarios), /4\.0% of each year's normalized FCFA2S\/share/);
    assert.match(text(scenarios), /normalized FCFA2S\/share now \(\$, FY2026\).*Exit price-to-FCFA2S \(x\)/);
    assert.match(text(scenarios), /price-to-FCFA2S today → exit price-to-FCFA2S effect \/ yr/);
    assert.match(text(scenarios), /Grid: normalized FCFA2S\/share growth × exit price-to-FCFA2S/);
    assert.match(text(scenarios), /FY2031 normalized FCFA2S\/share.*Projected normalized FCFA2S\/share/);
    assert.doesNotMatch(text(scenarios), /EPS|P\/E|PEG/);
    assert.deepEqual(outputs(), defaultValues);
    assert.doesNotMatch(text(scenarios), /[Ii]nvestments/);

    // Investments that grow (decision 306): today's figure, each case's own at the exit, and
    // Your scenario part of the way there when it holds for fewer years.
    d.scenarios.non_core_per_share = base.non_core_per_share = 800;
    d.scenarios.non_core_today_per_share = 200;
    d.scenarios.today.return_basis = "cash_flow_irr";
    d.scenarios.eps0_source = "What the figure holds.";
    run("renderScenarios()");
    assert.match(text(scenarios), /Investments are \$200\.00 a share today and grow .*Base's \$800\.00\. What the figure holds\./);
    assert.match(text(scenarios), /Investments then \$800\.00 a share/);
    assert.match(text(scenarios), /Multiple \+ investments effect \/ yr/);
    assert.doesNotMatch(text(scenarios), /[Ss]takes|held flat/);
    const at = (years) => run("baseNcAt(D.scenarios, 800, years)", { years });
    assert.deepEqual([0, d.scenarios.horizon / 2, d.scenarios.horizon].map((y) => Math.round(at(y))), [200, 400, 800]);
  } finally {
    run("chartCard = original", { original });
  }
});

test("adjustment panel leads with ranked material labels and preserves individual hidden choices", () => {
  const item = (id, label) => ({ id, label, item: label, period: "2026Q3" });
  const d = { adjustments: [item("minor", "Minor"), item("low", "Lower"), item("higher-a", "Higher"),
    item("higher-b", "Higher"), item("zero", "Zero"), item("missing", "Unscorable")],
    adjustment_rank: [{ label: "Higher", material: true }, { label: "Lower", material: true },
      { label: "Minor", material: false }, { label: "Zero", material: false }, { label: "Unscorable", material: false }] };
  run("D = d; state.x = 'minor,higher-a,higher-b'", { d });
  const panel = () => run("adjPanel()");
  const [high, low, more] = panel().children;
  assert.deepEqual([high, low].map((c) => c.children[0].text), ["Higher", "Lower"]);
  assert.equal(high.children[1].attrs.checked, "");
  assert.equal(more.tag, "details");
  assert.equal(more.attrs.open, undefined);
  assert.equal(more.children[0].text, "More adjustments (3) · 1 checked");
  assert.deepEqual(more.children[1].children.map((c) => c.children[0].text), ["Minor", "Zero", "Unscorable"]);
  more.open = true;
  assert.equal(panel().children.at(-1).attrs.open, "");

  const save = run("save"), render = run("render");
  // Let the real change handler update the pre-existing x state, without booting tabs.
  try {
    run("save = () => {}; render = async () => {}");
    more.children[1].children[1].children[1].events.change();
  } finally {
    run("save = originalSave; render = originalRender", { originalSave: save, originalRender: render });
  }
  assert.equal(run("state.x"), "minor,higher-a,higher-b,zero");
  assert.equal(panel().children.at(-1).children[0].text, "More adjustments (3) · 2 checked");
  delete d.adjustment_rank;
  assert.equal(panel().children[0].children[0].text, "More adjustments (5) · 3 checked");
});

test("tripwire readings and thresholds read in their own unit", () => {
  const f = (v, unit) => run("fmtUnit(v, unit)", { v, unit });
  assert.equal(f(-13702, "CNY_millions"), "RMB −13.7B");
  assert.equal(f(0, "CNY_millions"), "RMB 0");
  assert.equal(f(1.5, "CNY_billions"), "RMB 1.5B");
  assert.equal(f(19, "pct"), "19%");
  assert.equal(f(-1.677225, "pct"), "-1.7%");
  assert.equal(f(-45896338280.3, "USD"), "-$45.90B");
  assert.equal(f(1.234, "USD/shares"), "$1.23");
  assert.equal(f(1.5, "x"), "1.5x");
  assert.equal(f(37, "count"), "37.00"); // counts and anything else: as before
  assert.equal(f(37, null), "37.00");
  assert.equal(f(null, "pct"), "—");
});

test("a first sign shows what it still needs; a fired tripwire reads as before", () => {
  const r = { text: "T2: loss above RMB13B", metric: "manual:ai_products_loss", comparison: ">", threshold: 13,
    reading: 15.227, unit: "CNY_billions", period: "2026Q3", next_read: null, needs: "the 2026 results" };
  const row = (status) => run("tripwireRow(r)", { r: { ...r, status } });
  const [pill, text, ...rest] = row("first sign");
  assert.equal(pill.className, "pill first");
  assert.equal(pill.text, "first sign");
  assert.equal(text[0], r.text);
  assert.equal(text[1].text, "Still needs the 2026 results.");
  assert.deepEqual([...rest], ["RMB 15.2B", "ai_\u200bproducts_\u200bloss > RMB 13B", "2026Q3", "—"]);
  for (const status of ["fired", "ok", "no data"]) assert.equal(row(status)[1], r.text);
});
