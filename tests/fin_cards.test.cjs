// Run with node --test tests/*.test.cjs. Financials cards when a company files no value for a
// metric: a card whose periods are all blank reads "Not reported" (BRK-B files no operating
// income), a card of filed zeros reads "None" (Amazon's dividends), and the costs stack leaves
// untagged lines out of the legend, drops the Total marker when there is no total, and says so
// in the title's box (card notes). Break labels point toward the middle of the chart. GOOGL's
// EBITDA card names its missing filing part in its notes and offers a Build table of the parts
// (decision 247).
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
  plot = (el, traces, lay) => { el.plotted = traces; el.layout = lay; };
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
const notes = (el) => [...run("notesOf(el)", { el })];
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

test("costs stack: untagged lines and an empty Total stay out; a card note says there is no total", () => {
  run("DATA = d", { d: { g_and_a: rows([60e6, 65e6, 75e6]), marketing: rows([null, null, null]), total_costs: rows([null, null, null]) } });
  const { el, wrap } = draw(run("costsCard()"));
  assert.deepEqual([...el.plotted.map((t) => t.name)], ["General & admin"]);
  assert.match(notes(el)[0], /^No total: no operating income is filed/);
  assert.equal(wrap.afterItems, undefined); // nothing under the plot
  run("DATA = d", { d: { g_and_a: rows([60e6, 65e6, 75e6]), total_costs: rows([900e6, 950e6, 990e6]) } });
  const full = draw(run("costsCard()"));
  assert.deepEqual([...full.el.plotted.map((t) => t.name)], ["General & admin", "Other costs", "Total"]);
  assert.deepEqual(notes(full.el), []);
  run("DATA = d", { d: {} });
  assert.equal(draw(run("costsCard()")).el.text, "Not reported");
});

test("costs stack: compensation is a part of its own (BAM), the rest is Other costs", () => {
  // Q3 2026: 2,149 - 1,317 = 832, of which pay 513 and G&A 75.
  run("DATA = d", { d: { g_and_a: rows([75e6]), personnel: rows([513e6]), total_costs: rows([832e6]) } });
  const { el } = draw(run("costsCard()"));
  assert.deepEqual([...el.plotted.map((t) => t.name)], ["General & admin", "Compensation", "Other costs", "Total"]);
  assert.equal(el.plotted[2].y[0], 244);
  assert.equal(new Set(el.plotted.map((t) => t.marker.color)).size, 4);
});

test("costs stack: one SG&A part, and a history that switches to the split shows each once", () => {
  // The export blanks sga where marketing or G&A has a value (decision 310).
  run("DATA = d", { d: { cost_of_revenue: rows([50e6, 50e6]), sga: rows([7e6, null]), marketing: rows([null, 5e6]),
    g_and_a: rows([null, 3e6]), total_costs: rows([57e6, 58e6]) } });
  const { el } = draw(run("costsCard()"));
  assert.deepEqual([...el.plotted.map((t) => t.name)], ["Cost of revenue", "SG&A", "Marketing", "General & admin", "Total"]);
  assert.equal(new Set(el.plotted.map((t) => t.marker.color)).size, 5);
  run("DATA = d", { d: { cost_of_revenue: rows([50e6]), sga: rows([7e6]), total_costs: rows([57e6]) } });
  assert.deepEqual([...draw(run("costsCard()")).el.plotted.map((t) => t.name)], ["Cost of revenue", "SG&A", "Total"]);
});

test("costs stack: Other costs fills the gap to the total, and only a real gap", () => {
  const names = (el) => [...el.plotted.map((t) => t.name)];
  // A gap; a rounding difference; lines above the total (a gain); a period with no line at all.
  run("DATA = d", { d: { cost_of_revenue: rows([60e6, 99.8e6, 110e6, null]), total_costs: rows([100e6, 100e6, 100e6, 100e6]) } });
  const { el } = draw(run("costsCard()"));
  assert.deepEqual(names(el), ["Cost of revenue", "Other costs", "Total"]);
  assert.deepEqual([...el.plotted[1].y], [40, null, null, null]);
  run("DATA = d", { d: { cost_of_revenue: rows([60e6]), total_costs: rows([null]) } });
  assert.deepEqual(names(draw(run("costsCard()")).el), ["Cost of revenue"]);
});

test("costs stack: with a one-off excluded, the parts still add up to the total", () => {
  // 1: the filing names the line (NFLX, Brazil). 2: it does not, a charge. 3: a gain. 4: part named (META).
  const moved = (pairs) => pairs.map(([v, was], i) => ({ p: `2025Q${i + 1}`, v, k: "as_first_filed", ...(was !== undefined && { was }) }));
  run("DATA = d", { d: { cost_of_revenue: moved([[40e6, 60e6], [60e6], [60e6], [55e6, 60e6]]),
    g_and_a: moved([[30e6], [30e6], [30e6], [30e6]]), total_costs: moved([[80e6, 100e6], [80e6, 100e6], [120e6, 100e6], [80e6, 100e6]]) } });
  const { el } = draw(run("costsCard()")), y = Object.fromEntries(el.plotted.map((t) => [t.name, [...t.y]]));
  assert.deepEqual(y["Other costs"], [10, 10, 10, 10]); // never absorbs the item
  assert.deepEqual(y["Excluded, line not given"], [null, -20, 20, -15]);
  const bars = el.plotted.filter((t) => t.type === "bar");
  y.Total.forEach((total, i) => assert.equal(bars.reduce((a, t) => a + (t.y[i] || 0), 0), total));
  assert.equal(el.layout.barmode, "relative"); // a negative part goes below zero, not over the bars
});

test("costs stack: excluding a cost line of its own empties Other costs, not a red bar", () => {
  // MSFT 2017Q4: $306M printed apart as restructuring. Quarter 1 has rounding only.
  const q = (v, was) => [{ p: "2025Q1", v: 100e6, was: 100e6, k: "as_first_filed" }, { p: "2025Q2", v, was, k: "as_first_filed" }];
  const item = { id: "r", label: "r", own_line: true, effects: { total_costs: { quarterly: { "2025Q2": 306e6 } } } };
  run("DATA = d; D = { bases: {}, adjustments: [item] }; state.v = 'quarterly'; state.x = 'r'", { item,
    d: { cost_of_revenue: q(100e6, 100e6), total_costs: q(100e6, 406e6) } });
  assert.deepEqual([...draw(run("costsCard()")).el.plotted.map((t) => t.name)], ["Cost of revenue", "Total"]);
  run("state.x = ''; DATA.total_costs[1].v = 406e6; D = { bases: {} }");
  const { el } = draw(run("costsCard()"));
  assert.deepEqual([...el.plotted[1].y], [null, 306]);
});

test("an empty card gives the company's reason, alone or after the pointer to Annual", () => {
  const why = "GE gives stock pay once a year, in its 10-K.";
  run("DATA = d; D = { bases: {}, series: {}, blank_reasons: { sbc: why } }", { why, d: { sbc: rows([null]), revenue: rows([null]) } });
  const { el } = draw(run('finCard("sbc", "Stock-based compensation", "violet")'));
  assert.equal(el.text, `Not reported ${why}`);
  assert.equal(el.children[0].children[1].className, "why");
  assert.equal(draw(run('finCard("revenue", "Revenue", "accent")')).el.text, "Not reported");
});

test("toggle and multi-line cards with no numbers in the view read Not reported", () => {
  run("DATA = d; D = { bases: {}, series: {} }", { d: { revenue: rows([null, null]), net_income: rows([null, null]) } });
  assert.equal(draw(run('multiCard("Margins (%)", { net_income: "Net" }, "line", "revenue", "margins")')).el.text, "Not reported");
  assert.equal(draw(run('toggleCard("@fcf")')).el.text, "Not reported");
});

test("a card blank in this view points to Annual when the annual view has figures", () => {
  run("DATA = d; state.v = 'ttm'; D = { bases: {}, series: {} }", { d: { buybacks: rows([null, null]) } });
  run("series = (...a) => (a[1] === 'annual' ? [{ p: '2025FY', v: 10e6 }] : DATA[a[0]] || [])");
  assert.equal(draw(run('finCard("buybacks", "Buybacks", "violet")')).el.text, "Not reported in this view; see Annual");
  run("state.v = 'annual'; series = (m) => DATA[m] || []");
  assert.equal(draw(run('finCard("buybacks", "Buybacks", "violet")')).el.text, "Not reported");
});

test("a bar chart with no YoY values leaves out the YoY trace and its right axis", () => {
  run("DATA = d; state.v = 'quarterly'; D = { bases: {}, series: {}, units: { revenue: 'USD' } }", { d: { revenue: rows([100e6, 110e6]) } });
  const el = fakeElement("div");
  el.closest = () => null;
  run("barWithGrowth(el, rows, 'revenue', 'accent', 'Revenue')", { el, rows: run("DATA.revenue") });
  assert.deepEqual([...el.plotted.map((t) => t.name)], ["Revenue"]);
  assert.equal(el.layout.yaxis2, undefined);
  const withYoy = run("DATA.revenue").map((r, i) => ({ ...r, yoy: 0.1 + i * 0.05 }));
  run("barWithGrowth(el, rows, 'revenue', 'accent', 'Revenue')", { el, rows: withYoy });
  assert.deepEqual([...el.plotted.map((t) => t.name)], ["Revenue", "YoY %"]);
  assert.ok(el.layout.yaxis2);
});

test("money ticks use Operations options and keep signed financial values, gaps, hover and YoY", () => {
  const revenue = rows([-20e9, 0, null, 19311e6]);
  revenue[3].yoy = 0.25;
  run("DATA = d; state.v = 'quarterly'; D = { bases: {}, series: {}, units: {} }", { d: {
    revenue, sbc: rows([0, 250e6, -500e6]), diluted_shares: rows([4e9]),
  } });
  const { el } = draw(run('finCard("revenue", "Revenue", "accent")'));
  const [bar, yoy] = el.plotted;
  assert.equal(el.layout.yaxis.title, undefined);
  for (const [key, value] of Object.entries(run('opAxis({ prefix: "$", suffix: "B" })'))) {
    assert.equal(el.layout.yaxis[key], value);
  }
  assert.deepEqual([...bar.x], revenue.map((r) => r.p));
  assert.deepEqual([...bar.y], [-20, 0, null, 19.311]);
  assert.deepEqual([...bar.customdata], [-20000, 0, null, 19311]);
  assert.equal(bar.hovertemplate, "%{customdata:,.3f} $M<extra>Revenue</extra>");
  assert.deepEqual([...yoy.customdata], [null, null, null, 25]);
  assert.equal(el.layout.yaxis2.ticksuffix, "%");

  const millions = draw(run('finCard("sbc", "Stock-based compensation", "violet")')).el;
  assert.equal(millions.layout.yaxis.ticksuffix, "M");
  assert.deepEqual([...millions.plotted[0].y], [0, 250, -500]);
});

test("share-count ticks are scaled inline like money, without a dollar sign or an axis title", () => {
  // AAPL's diluted shares read "M shares" on a rotated title with ticks 0 2000 4000 before.
  run("DATA = d; state.v = 'quarterly'; D = { bases: {}, series: {}, units: { diluted_shares: 'shares' } }", { d: {
    diluted_shares: rows([4.2e9, 4.1e9, null, 4e9]),
  } });
  const big = draw(run('finCard("diluted_shares", "Diluted shares", "teal")')).el;
  assert.equal(big.layout.yaxis.title, undefined);
  for (const [key, value] of Object.entries(run('opAxis({ prefix: "", suffix: "B" })'))) {
    assert.equal(big.layout.yaxis[key], value, key);
  }
  assert.equal(big.layout.yaxis.tickprefix, "");
  assert.equal(big.layout.yaxis.ticksuffix, "B");
  assert.deepEqual([...big.plotted[0].y], [4.2, 4.1, null, 4]);
  // The hover keeps the exact count in millions.
  assert.deepEqual([...big.plotted[0].customdata], [4200, 4100, null, 4000]);
  assert.equal(big.plotted[0].hovertemplate, "%{customdata:,.3f} M shares<extra>Diluted shares</extra>");

  // Under a billion: millions on the ticks, values unchanged.
  run("DATA = d", { d: { diluted_shares: rows([520e6, 500e6]) } });
  const small = draw(run('finCard("diluted_shares", "Diluted shares", "teal")')).el;
  assert.equal(small.layout.yaxis.ticksuffix, "M");
  assert.equal(small.layout.yaxis.tickprefix, "");
  assert.equal(small.layout.yaxis.title, undefined);
  assert.deepEqual([...small.plotted[0].y], [520, 500]);
  assert.match(small.plotted[0].hovertemplate, /^%\{y:,\.3f\} M shares/);
  // The YoY axis keeps its percent ticks.
  run("DATA = d", { d: { diluted_shares: rows([520e6, 500e6]).map((r) => ({ ...r, yoy: -0.04 })) } });
  assert.equal(draw(run('finCard("diluted_shares", "Diluted shares", "teal")')).el.layout.yaxis2.ticksuffix, "%");
});

test("every Owner EPS and FCF mode uses the primary metric's unit on its shared axis", () => {
  const data = {
    owner_eps: rows([2]), owner_eps_full: rows([2.1]), sbc_after_tax_per_share: rows([0.1]),
    fcf: rows([20e9]), fcf_per_share: rows([4]), sbc: rows([500e6]),
    fcf_ex_sbc: rows([19.5e9]), fcf_ex_sbc_per_share: rows([3.9]),
  };
  const perShare = ["owner_eps", "owner_eps_full", "sbc_after_tax_per_share", "fcf_per_share", "fcf_ex_sbc_per_share"];
  const units = Object.fromEntries(perShare.map((m) => [m, "USD/shares"]));
  const exported = Object.fromEntries(Object.entries(data).map(([m, rows]) => [m, { "reported.quarterly": rows }]));
  run("DATA = d; state.v = 'quarterly'; D = { bases: {}, series: exported, units }", { d: data, exported, units });
  for (const [key, mode, suffix, values] of [
    ["@owner", "owner", "", [2]], ["@owner", "owner_sbc", "", [2, 0.1]], ["@owner", "full", "", [2.1]],
    ["@fcf", "fcf", "B", [20]], ["@fcf", "fcf_ps", "", [4]], ["@fcf", "fcf_sbc", "B", [20, 0.5]],
    ["@fcf", "adj", "B", [19.5]], ["@fcf", "adj_ps", "", [3.9]],
  ]) {
    const { el } = draw(run("toggleMode[key] = mode; toggleCard(key)", { key, mode }));
    assert.equal(el.layout.yaxis.tickprefix, "$", mode);
    assert.equal(el.layout.yaxis.ticksuffix, suffix, mode);
    assert.equal(el.layout.yaxis.title, undefined, mode);
    assert.deepEqual([...el.plotted.map((t) => t.y[0])], values, mode);
  }
});

test("cost stack and cash vs debt keep all traces on the same monetary scale", () => {
  run("DATA = d; state.v = 'quarterly'; D = { bases: {}, series: {}, units: {} }", { d: {
    cost_of_revenue: rows([2.4e9]), g_and_a: rows([500e6]), total_costs: rows([3e9]),
    cash: rows([500e6]), total_debt: rows([5e9]),
  } });
  const costs = draw(run("costsCard()")).el;
  assert.equal(costs.layout.barmode, "relative");
  assert.equal(costs.layout.yaxis.ticksuffix, "B");
  assert.deepEqual([...costs.plotted.map((t) => t.y[0])], [2.4, 0.5, 0.1, 3]);
  assert.deepEqual([...costs.plotted.map((t) => t.customdata[0])], [2400, 500, 100, 3000]);
  assert.match(costs.plotted.at(-1).hovertemplate, /%\{customdata:,.0f\} \$M · %\{text\}/);

  const cashDebt = draw(run('multiCard("Cash vs debt", { cash: "Cash", total_debt: "Total debt" }, "bar", null, "cash_debt")')).el;
  assert.equal(cashDebt.layout.barmode, "group");
  assert.equal(cashDebt.layout.yaxis.ticksuffix, "B");
  assert.deepEqual([...cashDebt.plotted.map((t) => t.y[0])], [0.5, 5]);
});

test("a margin line breaks at a restatement without dropping the first new-basis value", () => {
  const base = (k, vals) => vals.map((v, i) => ({ p: `P${i}`, v, k: i < 2 ? k : "continuing_ops" }));
  run("DATA = d; state.v = 'quarterly'; D = { bases: {}, series: {}, units: {} }", { d: {
    revenue: base("as_first_filed", [100e6, 100e6, 100e6, 100e6]),
    net_income: base("as_first_filed", [10e6, 20e6, 30e6, 40e6]),
  } });
  const { el } = draw(run('multiCard("Margins (%)", { net_income: "Net" }, "line", "revenue", "margins")'));
  const net = [...el.plotted].filter((t) => t.name === "Net");
  assert.equal(net.length, 2);
  assert.deepEqual(net.map((t) => [...t.y]), [[10, 20], [30, 40]]);
  assert.deepEqual(net.map((t) => t.showlegend), [true, false]);
  assert.deepEqual(net.map((t) => t.legendgroup), ["Net", "Net"]);
  assert.equal(el.layout.yaxis.ticksuffix, "%");
  assert.equal(el.layout.yaxis.tickprefix, undefined);
});

test("period charts label restatements, pointing to the middle, and leave deals to the notes", () => {
  run("D = { bases: b, series: {} }", { b: { restatements: [{ id: "continuing_ops", label: "x" }],
    acquisitions: [{ id: "a", label: "Houston sale" }, { id: "b", label: "Calif. sale" }] } });
  const pts = (k) => Array.from({ length: 8 }, (_, i) => ({ p: `P${i}`, v: 1, k: k(i) }));
  const deals = run("basisMarkers(r)", { r: pts((i) => `as_first_filed|a:${i >= 4 ? "full" : "none"},b:${i >= 6 ? "full" : "none"}`) });
  assert.equal(deals.annotations.length + deals.shapes.length, 0);
  const restated = (from) => run("basisMarkers(r)", { r: pts((i) => `${i >= from ? "continuing_ops" : "as_first_filed"}|a:none`) }).annotations[0].xanchor;
  assert.equal(restated(1), "left"); // second quarter: runs right, not off the left edge
  assert.equal(restated(7), "right"); // last quarter: runs left
});

test("a chart that sets one margin keeps the site's other three", () => {
  assert.deepEqual({ ...run("layout({ margin: { t: 32 } }).margin") }, { l: 48, r: 48, t: 32, b: 32 });
  assert.deepEqual({ ...run("layout().margin") }, { l: 48, r: 48, t: 8, b: 32 });
});

// Decision 247: GOOGL's EBITDA card names the missing filing part and offers a Build view.
const GAP = { period: "2025Q4", missing: "intangible amortization" };
const qrow = (p, v) => ({ p, v, k: "as_first_filed" });
const googlSpec = 'finCard("ebitda", "EBITDA (operating income + D&A)", "accent")';
const googl = {
  ebitda: [qrow("2025Q3", 36968e6), qrow("2025Q4", null), qrow("2026Q1", 46356e6), qrow("2026Q2", 48241e6)],
  operating_income: [qrow("2025Q3", 31228e6), qrow("2025Q4", 35934e6), qrow("2026Q1", 39696e6), qrow("2026Q2", 40770e6)],
  depreciation: [qrow("2025Q3", 5611e6), qrow("2025Q4", 6040e6), qrow("2026Q1", 6482e6), qrow("2026Q2", 7104e6)],
  intangible_amortization: [qrow("2025Q3", 129e6), qrow("2025Q4", null), qrow("2026Q1", 178e6), qrow("2026Q2", 367e6)],
};

test("a flagged EBITDA card blank in TTM says which quarter and part were not filed", () => {
  run("series = (m) => DATA[m] || []; state.v = 'ttm'; ebitdaMode = 'ebitda'; DATA = d", { d: { ebitda: [qrow("2025Q4", null), qrow("2026Q1", null)] } });
  const D = { bases: {}, series: {}, units: {}, financials: { ebitda_build: true, ebitda_gap: GAP } };
  run("D = d", { d: D });
  const card = run('finCard("ebitda", "EBITDA (operating income + D&A)", "accent")');
  assert.equal(card.id, "fin:ebitda");
  assert.equal(card.extra.children.map((b) => b.text).join("|"), "EBITDA|Build");
  assert.equal(card.extra.children[0].attrs["aria-pressed"], "true");
  assert.equal(draw(card).el.text, "Not reported: 2025Q4 intangible amortization not filed");
  // A quarterly view that does not show the gap quarter cannot name it.
  run("state.v = 'quarterly'; DATA = d", { d: { ebitda: [qrow("2026Q1", null)] } });
  assert.equal(draw(card).el.text, "Not reported: intangible amortization not filed");
});

test("an unflagged EBITDA card still reads Not reported and has no Build switch", () => {
  run("series = (m) => DATA[m] || []; state.v = 'ttm'; ebitdaMode = 'ebitda'; DATA = d", { d: { ebitda: [qrow("2025Q4", null), qrow("2026Q1", null)] } });
  run("D = d", { d: { bases: {}, series: {}, units: {} } });
  const card = run('finCard("ebitda", "EBITDA (operating income + D&A)", "accent")');
  assert.equal(card.extra, undefined);
  assert.equal(draw(card).el.text, "Not reported");
});

test("a quarterly EBITDA chart with the gap quarter blank draws and names the gap in its notes", () => {
  run("series = (m) => DATA[m] || []; state.v = 'quarterly'; ebitdaMode = 'ebitda'; DATA = d", { d: googl });
  run("D = d", { d: { bases: {}, series: {}, units: {}, financials: { ebitda_build: true, ebitda_gap: GAP } } });
  const { el, wrap } = draw(run('finCard("ebitda", "EBITDA (operating income + D&A)", "accent")'));
  assert.deepEqual([...el.plotted.map((t) => t.name)], ["EBITDA"]);
  assert.equal(wrap.afterItems, undefined); // nothing under the plot
  assert.deepEqual(notes(el), ["YoY is blank where there is no year-earlier value above zero.",
    "EBITDA is blank where a part is not filed (latest: 2025Q4 intangible amortization)."]);
});

test("Build mode shows each part, a dash where unfiled, and the blank total", () => {
  run("series = (m) => DATA[m] || []; state.v = 'quarterly'; ebitdaMode = 'build'; DATA = d", { d: googl });
  run("D = d", { d: { bases: {}, series: {}, units: {}, financials: { ebitda_build: true, ebitda_gap: GAP } } });
  const el = fakeElement("div"), spec = run(googlSpec);
  el.closest = () => null; // Build mode: no plotwrap in a card
  el.after = (...x) => { el.afterItems = x; };
  spec.draw(el, null);
  const wrap = el.children[0], tbl = wrap.children[0];
  assert.equal(wrap.className, "scroll ebitda-build");
  const heads = tbl.children[0].children[0].children.map((th) => th.text);
  assert.deepEqual(heads, ["Period", "Operating income ($M)", "Depreciation ($M)", "Intangible amortization ($M)", "EBITDA ($M)"]);
  const body = tbl.children[1].children.map((tr) => tr.children.map((td) => td.text));
  assert.deepEqual(body, [
    ["2026Q2", "40,770", "7,104", "367", "48,241"],
    ["2026Q1", "39,696", "6,482", "178", "46,356"],
    ["2025Q4", "35,934", "6,040", "—", "—"],
    ["2025Q3", "31,228", "5,611", "129", "36,968"],
  ]);
  assert.equal(el.afterItems, undefined); // nothing under the table
  assert.deepEqual(notes(el), ["EBITDA is blank where a part is not filed (latest: 2025Q4 intangible amortization)."]);
  // Nothing filed in this view: the empty card, no table.
  run("state.v = 'ttm'; DATA = { ebitda: [], operating_income: [], depreciation: [], intangible_amortization: [] }");
  const empty = fakeElement("div");
  empty.closest = () => null;
  run(googlSpec).draw(empty, null);
  assert.equal(empty.text, "Not reported");
  run("ebitdaMode = 'ebitda'");
});

// Every CAGR band has the same five slots (1Y 2Y 3Y 5Y 10Y): a slot the history does not reach
// reads "—" with the reason as its tooltip, so CEG (listed 2022) lines up with AAPL.
const bandCells = (band) => band.children.map((c) => [c.children[0].text, c.children[1].text, c.attrs.title]);
test("the Price card always shows five CAGR slots; ones before the listing say when prices start", () => {
  const day = (s) => run("parseD(s)", { s });
  const px = [["2022-02-02", 50], ["2023-12-18", 100], ["2025-12-18", 200], ["2026-12-18", 300]].map(([d, c]) => [day(d), c]);
  const spans = run("priceCagrSpans(px)", { px });
  assert.deepEqual([...spans.map((s) => s.y)], [1, 2, 3, 5, 10]);
  const cells = bandCells(run("cagrBand(spans)", { spans }));
  assert.deepEqual(cells.map((c) => c[0]), ["1Y CAGR", "2Y CAGR", "3Y CAGR", "5Y CAGR", "10Y CAGR"]);
  assert.deepEqual(cells.map((c) => c[1]), ["+50.0%", "+73.2%", "+44.2%", "—", "—"]);
  assert.equal(cells[0][2], "2025-12-18 $200.00 → 2026-12-18 $300.00: +50.00% a year");
  assert.equal(cells[3][2], "no 5Y CAGR: price history starts 2022-02-02");
  assert.equal(cells[4][2], "no 10Y CAGR: price history starts 2022-02-02");
  assert.deepEqual([...run("priceCagrSpans(px)", { px: px.slice(0, 1) })], []); // one close: no band
});

test("Financials CAGR bands keep five slots and name where the history starts", () => {
  const q = (p, v) => ({ p, v, k: "as_first_filed" });
  run("DATA = d; state.v = 'quarterly'; D = { bases: {}, series: {}, units: {} }", { d: {
    diluted_shares: [q("2021Q3", 5e9), q("2023Q3", 4.6e9), q("2024Q3", null), q("2025Q3", 4.3e9), q("2026Q3", 4.2e9)],
  } });
  const cells = bandCells(run("cagrBand(metricCagrSpans('diluted_shares'))"));
  assert.deepEqual(cells.map((c) => c[0]), ["1Y CAGR", "2Y CAGR", "3Y CAGR", "5Y CAGR", "10Y CAGR"]);
  assert.deepEqual(cells.map((c) => c[1]), ["-2.3%", "—", "-3.0%", "-3.4%", "—"]);
  assert.equal(cells[1][2], "no 2Y CAGR: no value for 2024Q3");
  assert.equal(cells[4][2], "no 10Y CAGR: history starts 2021Q3");
  run("state.v = 'annual'; DATA = d", { d: { diluted_shares: [q("2024FY", 4.4e9), q("2025FY", 4.3e9), q("2026FY", 4.2e9)] } });
  assert.equal(bandCells(run("cagrBand(metricCagrSpans('diluted_shares'))"))[2][2], "no 3Y CAGR: history starts 2024FY");
  run("state.v = 'quarterly'");
});

test("the standard SBC card drops only leading blanks and keeps its full-history CAGR", () => {
  const sbc = [
    qrow("2020Q1", null), qrow("2021Q1", 100e6), qrow("2022Q1", null),
    qrow("2023Q1", 0), qrow("2026Q1", 200e6),
  ];
  run(`DATA = d; state.v = 'quarterly'; D = { bases: {}, series: {}, units: {} };
    series = (m, view, rng) => rng === 'All' ? (DATA[m] || []) : (DATA[m] || []).filter((r) => r.p >= '2022Q1');
    addCagrRow = (el, spans) => { el.spans = spans; };`, { d: { sbc } });
  const card = run("finCard(...FIN.find(([metric]) => metric === 'sbc'))");
  assert.equal(card.id, "fin:sbc");
  assert.equal(card.term, "sbc");
  const { el } = draw(card);
  assert.deepEqual([...el.plotted[0].x], ["2023Q1", "2026Q1"]);
  assert.deepEqual([...el.plotted[0].y], [0, 200]);
  assert.equal(el.spans.find((s) => s.y === 5).start, 100e6);
});

test("Financials multi-series starts at the first plotted value, skips unusable ratios and keeps basis markers", () => {
  const data = {
    revenue: rows([null, 100e6, 100e6, 100e6]),
    gross_profit: rows([30e6, null, null, 40e6]),
    net_income: rows([20e6, 0, null, 10e6]),
  };
  for (const r of Object.values(data).flat()) if (r.p >= "2025Q2") r.k = "restated";
  run("DATA = d; series = (m) => DATA[m] || []; D.bases = { restatements: [{ id: 'restated' }] };", { d: data });
  const margins = draw(run(`multiCard('Margins (%)', { gross_profit: 'Gross', net_income: 'Net' }, 'line', 'revenue', 'margins')`)).el;
  assert.deepEqual([...margins.plotted[0].x], ["2025Q2", "2025Q3", "2025Q4"]);
  assert.deepEqual([...margins.plotted[0].y], [null, null, 40]);
  assert.deepEqual([...margins.plotted[1].y], [0, null, 10]);
  assert.equal(margins.layout.shapes[0].x0, "2025Q2");
});

test("Valuation trims each multiple separately and retains gaps and the earliest spread trace", () => {
  run(`root = document.createElement('section'); document.querySelector = () => root; adjPanel = () => null;
    cards = []; chartCard = (spec) => { cards.push(spec); return document.createElement('div'); };
    valuationHistory = () => vh; D.bases = { restatements: [{ id: 'old', first_filing: '2025-01-01' }] };`, { vh: {
    date: ["2025-01-01", "2025-01-02", "2025-01-03", "2025-01-04", "2025-01-05"],
    pe_ttm: [null, null, 12, null, 15], p_fcf_ttm: [null, 8, null, 10, null],
    ps_ttm: [null, 1, 2, 3, 4], ev_ebitda_ttm: [null, null, null, null, null],
    sbc_adj_fcf_yield: [null, null, null, 0.06, null], treasury_10y: [null, 0, null, 0.05, 0.04],
    k: ["old", "as_first_filed", "as_first_filed", "as_first_filed", "as_first_filed"],
    basis: [null, "a", "a", "a", "b"],
  } });
  run("renderValuation()");
  const [pe, pfcf, , ev, spread] = run("cards");
  const data = (spec) => draw(spec).el.plotted;
  const dates = (trace) => [...trace.x.map((d) => d.toISOString().slice(0, 10))];
  assert.equal(pe.sub("10Y"), "current 15.0x · median 15.0x");
  assert.deepEqual(dates(data(pe)[0]), ["2025-01-03", "2025-01-04", "2025-01-05"]);
  assert.deepEqual([...data(pe)[0].y], [12, null, 15]);
  assert.deepEqual([...data(pe)[0].customdata], ["a", "a", "b"]);
  assert.deepEqual([...data(pfcf)[0].y], [8, null, 10, null]);
  assert.deepEqual([...data(ev)[0].x], []);
  assert.deepEqual(dates(data(spread)[0]), ["2025-01-02", "2025-01-03", "2025-01-04", "2025-01-05"]);
  assert.deepEqual([...data(spread)[1].y], [0, null, 5, 4]);
});
