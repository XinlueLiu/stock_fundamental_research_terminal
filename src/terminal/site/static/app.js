/* Research Terminal: static front end. Renders the verified data that `terminal site`
   exports (data/<TICKER>.js). No build step, no server: works from disk or any static host.
   Every number shown comes from the export; this file only formats, filters by range and
   computes range change / CAGR the same way the Python engine does (metrics/growth.py). */
"use strict";

const RANGES = ["1D", "1W", "1M", "6M", "YTD", "1Y", "5Y", "10Y", "All"];
const RANGE_YEARS = { "1Y": 1, "5Y": 5, "10Y": 10 };
const VIEWS = { quarterly: "Quarterly", ttm: "TTM", annual: "Annual" };
const YOY_LAG = { quarterly: 4, ttm: 4, annual: 1 };
const TABS = { overview: "Overview", financials: "Financials", valuation: "Valuation", framework: "Framework", checks: "Checks" };
const FIN = [
  ["revenue", "Revenue", "accent"], ["ebitda", "EBITDA (operating income + D&A)", "accent"],
  ["operating_income", "Operating income", "accent"], ["net_income", "Net income", "accent"],
  ["eps_diluted", "Diluted EPS", "green"], ["owner_eps", "Owner EPS (ex after-tax one-offs)", "green"],
  ["fcf", "Free cash flow", "green"], ["fcf_ex_sbc", "FCF ex-SBC", "green"],
  ["fcf_ex_sbc_per_share", "FCF ex-SBC per share", "green"], ["sbc", "Stock-based compensation", "orange"],
  ["buybacks", "Buybacks", "orange"], ["dividends", "Dividends", "orange"],
  ["diluted_shares", "Diluted weighted-average shares", "grey"], ["shares_outstanding", "Shares outstanding (cover page)", "grey"],
  ["total_costs", "Total costs and expenses", "grey"],
];

const state = { t: null, tab: "overview", r: "5Y", v: "ttm", b: "reported", c: "a" };
let D = null; // current company data

// ---- utilities -------------------------------------------------------------------
const $ = (s) => document.querySelector(s);
const h = (tag, attrs = {}, ...kids) => {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === "class") e.className = v;
    else if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else if (v !== null && v !== undefined && v !== false) e.setAttribute(k, v === true ? "" : v);
  }
  for (const k of kids.flat()) if (k !== null && k !== undefined && k !== false) e.append(k.nodeType ? k : String(k));
  return e;
};
const css = (name) => getComputedStyle(document.documentElement).getPropertyValue(`--${name}`).trim();
const isNum = (x) => typeof x === "number" && Number.isFinite(x);
const parseD = (s) => new Date(s + "T00:00:00Z");
const iso = (d) => d.toISOString().slice(0, 10);

function fmtMoney(v) {
  if (!isNum(v)) return "—";
  const a = Math.abs(v), s = v < 0 ? "-" : "";
  if (a >= 1e12) return `${s}$${(a / 1e12).toFixed(2)}T`;
  if (a >= 1e9) return `${s}$${(a / 1e9).toFixed(2)}B`;
  if (a >= 1e6) return `${s}$${(a / 1e6).toLocaleString(undefined, { maximumFractionDigits: 0 })}M`;
  return `${s}$${a.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
}
const fmtPct = (v, d = 1, sign = true) => (isNum(v) ? `${sign && v > 0 ? "+" : ""}${(v * 100).toFixed(d)}%` : "—");
const fmtX = (v) => (isNum(v) ? `${v.toFixed(1)}x` : "—");
const fmtN = (v, d = 2) => (isNum(v) ? v.toLocaleString(undefined, { minimumFractionDigits: d, maximumFractionDigits: d }) : "—");
const cls = (v) => (isNum(v) ? (v >= 0 ? "up" : "down") : "");

function scale(metric) {
  const u = D.units[metric] || "USD";
  if (u === "USD/shares") return [1, "$"];
  if (u === "shares") return [1e6, "M shares"];
  return [1e6, "$M"];
}

// ---- range logic (mirrors metrics/growth.py) -----------------------------------------
function minusMonths(d, m) {
  const y = d.getUTCFullYear(), mo = d.getUTCMonth() - m;
  const t = new Date(Date.UTC(y, mo, 1));
  const last = new Date(Date.UTC(t.getUTCFullYear(), t.getUTCMonth() + 1, 0)).getUTCDate();
  return new Date(Date.UTC(t.getUTCFullYear(), t.getUTCMonth(), Math.min(d.getUTCDate(), last)));
}
function rangeStart(last, rng, dates) {
  if (rng === "1D") { const p = dates.filter((d) => d < last); return p.length ? p[p.length - 1] : new Date(last - 864e5); }
  if (rng === "1W") return new Date(last - 7 * 864e5);
  if (rng === "1M") return minusMonths(last, 1);
  if (rng === "6M") return minusMonths(last, 6);
  if (rng === "YTD") return new Date(Date.UTC(last.getUTCFullYear() - 1, 11, 31));
  if (RANGE_YEARS[rng]) return minusMonths(last, 12 * RANGE_YEARS[rng]);
  return new Date(-8.64e15);
}
function windowPts(pts, rng) { // pts: [Date, value][]
  if (!pts.length) return [];
  const last = pts[pts.length - 1][0];
  const start = rangeStart(last, rng, pts.map((p) => p[0]));
  const before = pts.filter((p) => p[0] <= start), inside = pts.filter((p) => p[0] > start);
  return (before.length ? [before[before.length - 1]] : []).concat(inside);
}
const growth = (a, b) => (isNum(a) && isNum(b) && a > 0 ? b / a - 1 : null);
const cagr = (a, b, y) => (isNum(a) && isNum(b) && a > 0 && b > 0 && y > 0 ? Math.pow(b / a, 1 / y) - 1 : null);
function rangeChange(pts, rng) {
  const w = windowPts(pts, rng);
  if (w.length < 2) return {};
  const [d0, v0] = w[0], [d1, v1] = w[w.length - 1], yrs = (d1 - d0) / (365.25 * 864e5);
  return { change: growth(v0, v1), cagr: yrs >= 1 ? cagr(v0, v1, yrs) : null, start: d0, end: d1, w };
}
const fundYears = (rng) => (rng === "All" ? null : RANGE_YEARS[rng] || 1);

// ---- data access ------------------------------------------------------------------
function series(metric, view = state.v, basis = state.b) {
  const s = D.series[metric];
  if (!s) return [];
  const key = view === "ttm" && state.c === "b" && D.per_share.includes(metric) ? `${basis}.ttm_b` : `${basis}.${view}`;
  let rows = s[key] || [];
  const y = fundYears(state.r);
  if (y !== null) rows = rows.slice(-y * (view === "annual" ? 1 : 4));
  return rows;
}
function rangeGrowth(rows, view) {
  const vals = rows.filter((r) => isNum(r.v));
  if (vals.length < 2) return { text: "Not enough periods in range for growth." };
  const f = vals[0], l = vals[vals.length - 1];
  const yrs = (parseD(l.end) - parseD(f.end)) / (365.25 * 864e5);
  const parts = [];
  if (f.v <= 0) parts.push(`Growth not meaningful: ${f.p} starts from a negative or zero base.`);
  else {
    parts.push(`${f.p} → ${l.p}: ${fmtPct(growth(f.v, l.v))}`);
    const c = yrs >= 1 ? cagr(f.v, l.v, yrs) : null;
    if (isNum(c)) parts.push(`CAGR ${fmtPct(c)}`);
  }
  const ly = rows[rows.length - 1]?.yoy;
  if (isNum(ly)) parts.push(`latest YoY ${fmtPct(ly)} (${view === "annual" ? "vs prior year" : "vs same period a year earlier"})`);
  return { text: parts.join(" · ") };
}
const prices = () => D.prices.map((p) => [parseD(p[0]), p[1], p[2]]);

// ---- plotting ----------------------------------------------------------------------
function layout(extra = {}) {
  return Object.assign({
    margin: { l: 48, r: 48, t: 8, b: 32 }, paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: "rgba(0,0,0,0)",
    font: { color: css("ink"), family: "system-ui, sans-serif", size: 12 },
    xaxis: { gridcolor: css("line"), linecolor: css("line") },
    yaxis: { gridcolor: css("line"), zerolinecolor: css("line") },
    legend: { orientation: "h", y: -0.18 }, hoverlabel: { namelength: -1 },
    showlegend: false, hovermode: "x unified",
  }, extra);
}
const CONFIG = { displayModeBar: false, responsive: true };
// Category axis for fiscal periods: horizontal labels, thinned so they never overlap.
const CAT = () => ({ type: "category", tickangle: 0, nticks: 8, automargin: true, linecolor: css("line") });
function plot(el, traces, lay) { Plotly.react(el, traces, layout(lay), CONFIG); }

function barWithGrowth(el, rows, metric, color) {
  const [k, unit] = scale(metric);
  const held = rows.filter((r) => r.held);
  const traces = [
    { type: "bar", x: rows.map((r) => r.p), y: rows.map((r) => (isNum(r.v) ? r.v / k : null)), name: unit,
      marker: { color: css(color) }, hovertemplate: `%{y:,.3f} ${unit}<extra></extra>` },
    { type: "scatter", mode: "lines+markers", x: rows.map((r) => r.p), y: rows.map((r) => (isNum(r.yoy) ? r.yoy * 100 : null)),
      name: "YoY %", yaxis: "y2", line: { color: css("orange"), width: 2 }, marker: { size: 4 }, hovertemplate: "YoY %{y:+.1f}%<extra></extra>" },
  ];
  if (held.length) traces.push({ type: "scatter", mode: "markers", x: held.map((r) => r.p), y: held.map(() => 0), name: "held",
    marker: { symbol: "x", size: 12, color: css("red") }, text: held.map((r) => r.held), hovertemplate: "held: %{text}<extra></extra>" });
  plot(el, traces, { yaxis: { title: { text: unit }, gridcolor: css("line"), zerolinecolor: css("line") },
    yaxis2: { overlaying: "y", side: "right", showgrid: false, ticksuffix: "%", tickformat: ".0f", zeroline: true, zerolinecolor: css("line") },
    xaxis: CAT() });
}

// ---- header and controls ---------------------------------------------------------------
function seg(el, options, key, labelText) {
  el.replaceChildren(...(labelText ? [h("span", { class: "lbl" }, labelText)] : []),
    ...Object.entries(options).map(([val, text]) => h("button", {
      "aria-pressed": state[key] === val ? "true" : "false",
      onclick: () => { state[key] = val; save(); render(); },
    }, text)));
}
function renderControls() {
  seg($("#range"), Object.fromEntries(RANGES.map((r) => [r, r])), "r");
  seg($("#view"), VIEWS, "v");
  seg($("#basis"), { reported: "As reported", clean: "Clean" }, "b");
  seg($("#conv"), { a: "a", b: "b" }, "c", "Per share");
  $("#tabs").replaceChildren(...Object.entries(TABS).map(([k, t]) => h("button", {
    role: "tab", "aria-selected": state.tab === k ? "true" : "false", onclick: () => { state.tab = k; save(); render(); },
  }, t)));
  document.querySelectorAll(".tab").forEach((s) => s.classList.toggle("on", s.id === `tab-${state.tab}`));
}
function renderHeader() {
  const px = prices(), q = $("#quote");
  const parts = [h("span", { class: "name" }, `${D.name} (${D.ticker})`)];
  if (px.length) {
    const rc = rangeChange(px.map((p) => [p[0], p[1]]), state.r), last = px[px.length - 1];
    parts.push(h("span", { class: "px num" }, `$${fmtN(last[1])}`),
      h("span", { class: `num ${cls(rc.change)}` }, `${fmtPct(rc.change, 2)} ${state.r}`),
      isNum(rc.cagr) ? h("span", { class: "num" }, `CAGR ${fmtPct(rc.cagr)}`) : null,
      h("span", { class: "note" }, `close ${iso(last[0])}`));
  } else parts.push(h("span", { class: "note" }, "no prices loaded"));
  q.replaceChildren(...parts.filter(Boolean));
  const c = D.checks, b = $("#badge");
  b.className = `badge ${c.status === "PASS" ? "pass" : c.status === "FAIL" ? "fail" : "none"}`;
  b.textContent = c.status === "PASS" ? `✓ Checks pass · ${c.flags} flags` : c.status === "FAIL"
    ? `⛔ ${c.fails} fail · ${c.held.length} held` : "Checks not run";
  b.title = `Last check run ${c.run_id || "—"}`;
  b.onclick = () => { state.tab = "checks"; save(); render(); };
}

// ---- overview ------------------------------------------------------------------------
function renderOverview() {
  const root = $("#tab-overview"); root.replaceChildren();
  const left = h("div"), right = h("div");
  root.append(h("div", { class: "cols" }, left, right));
  const px = prices();
  if (px.length) {
    const rc = rangeChange(px.map((p) => [p[0], p[1]]), state.r);
    const w = windowPts(px, state.r), el = h("div", { class: "chart tall" });
    left.append(h("div", { class: "card" }, h("h3", {}, `Price, ${state.r}`),
      h("p", { class: "sub" }, `${fmtPct(rc.change, 2)} from ${rc.start ? iso(rc.start) : "—"}`
        + (isNum(rc.cagr) ? ` · CAGR ${fmtPct(rc.cagr)}` : "") + " · daily closes, split-adjusted"), el));
    const short = ["1D", "1W"].includes(state.r);
    plot(el, [{ type: "scatter", mode: short ? "lines+markers" : "lines", x: w.map((p) => (short ? iso(p[0]) : p[0])), y: w.map((p) => p[1]),
      customdata: w.map((p) => p[2]), line: { color: css("accent"), width: 2 },
      hovertemplate: "Close $%{y:,.2f}<br>Open $%{customdata:,.2f}<extra></extra>" }],
    { xaxis: short ? { type: "category", linecolor: css("line") } : { gridcolor: css("line") }, yaxis: { tickprefix: "$", gridcolor: css("line") } });
  } else left.append(h("div", { class: "empty" }, "Prices appear once loaded: uv run terminal prices ", D.ticker));
  const tre = D.treasury.map((p) => [parseD(p[0]), p[1]]);
  if (tre.length) {
    const w = windowPts(tre, state.r), el = h("div", { class: "chart" });
    const last = w[w.length - 1], bp = (last[1] - w[0][1]) * 100;
    left.append(h("div", { class: "card", style: "margin-top:16px" }, h("h3", {}, "10-year Treasury (FRED DGS10)"),
      h("p", { class: "sub" }, `${last[1].toFixed(2)}% on ${iso(last[0])}, ${bp >= 0 ? "+" : ""}${bp.toFixed(0)} bp over ${state.r}`), el));
    plot(el, [{ type: "scatter", mode: "lines", x: w.map((p) => p[0]), y: w.map((p) => p[1]), line: { color: css("grey"), width: 2 },
      hovertemplate: "%{y:.2f}%<extra></extra>" }], { yaxis: { ticksuffix: "%", gridcolor: css("line") } });
  } else left.append(h("div", { class: "empty", style: "margin-top:16px" }, "No 10-year Treasury data yet: uv run terminal treasury"));

  const s = D.snapshot[state.b];
  if (!s) right.append(h("div", { class: "empty" }, "Valuation metrics need prices."));
  else {
    const rows = [
      ["Market cap", fmtMoney(s.market_cap)], ["Enterprise value", fmtMoney(s.enterprise_value)],
      ["P/E (TTM)", fmtX(s.pe_ttm)], ["P/S (TTM)", fmtX(s.ps_ttm)], ["EV/EBITDA (TTM)", fmtX(s.ev_ebitda_ttm)], ["P/B", fmtX(s.pb)],
      ["FCF yield", fmtPct(s.fcf_yield, 2, false)], ["SBC-adjusted FCF yield", fmtPct(s.sbc_adj_fcf_yield, 2, false)],
      ["SBC as % of FCF", fmtPct(s.sbc_pct_fcf, 1, false)], ["Operating margin (TTM)", fmtPct(s.operating_margin, 1, false)],
      ["Net margin (TTM)", fmtPct(s.net_margin, 1, false)], ["Revenue growth (Q, YoY)", fmtPct(s.revenue_yoy_q)],
      ["Earnings growth (Q, YoY)", fmtPct(s.earnings_yoy_q)], ["Cash", fmtMoney(s.cash)], ["Total debt", fmtMoney(s.total_debt)],
      ["Net cash (debt)", fmtMoney(s.net_cash)], ["10-year Treasury", fmtPct(s.treasury_10y, 2, false)],
      ["SBC-adj. FCF yield − 10Y", fmtPct(s.sbc_adj_fcf_yield_minus_10y, 2)],
    ];
    right.append(h("div", { class: "card" }, h("h3", {}, `Metrics${state.b === "clean" ? " (clean)" : ""}`),
      h("p", { class: "sub" }, `As of ${s.date}; fundamentals from ${s.basis_quarter} (filed ${s.basis_filed}).`),
      h("table", {}, h("tbody", {}, rows.map(([k, v]) => h("tr", {}, h("td", {}, k), h("td", { class: "n" }, v)))))));
  }
  const rec = D.reconciliation;
  right.append(h("div", { class: "card", style: "margin-top:16px" }, h("h3", {}, "Qualtrim reconciliation"),
    h("p", { class: "sub" }, "TTM FCF ex-SBC per share at the latest quarter, both conventions."),
    h("table", {}, h("thead", {}, h("tr", {}, h("th", {}, "View"), h("th", {}, "Convention"), h("th", {}, "Quarter"), h("th", { class: "n" }, "$/share"))),
      h("tbody", {}, rec.map((r) => h("tr", {}, h("td", {}, r.view === "clean" ? "Clean" : "As reported"),
        h("td", {}, r.conv === "a" ? "a: sum of quarterly (diluted)" : "b: TTM / cover-page shares"), h("td", {}, r.period), h("td", { class: "n" }, fmtN(r.value, 4))))))));
}

// ---- financials ------------------------------------------------------------------------
function provenance(metric, title) {
  const [k, unit] = scale(metric);
  const rows = (D.series[metric] || {})[`${state.b}.${state.v}`] || [];
  $("#detail-body").replaceChildren(h("h3", {}, `${title}: ${VIEWS[state.v]}, ${state.b === "clean" ? "clean" : "as reported"}`),
    h("p", { class: "note" }, "Every value with its provenance. Held values failed a check and are excluded everywhere."),
    h("div", { class: "scroll" }, h("table", {}, h("thead", {}, h("tr", {}, ["Period", "End", unit, "YoY", "Status", "Formula / source", "Held or null reason"].map((x, i) => h("th", { class: i === 2 || i === 3 ? "n" : "" }, x)))),
      h("tbody", {}, rows.slice().reverse().map((r) => h("tr", { class: r.held ? "held" : "" }, h("td", { class: "n" }, r.p), h("td", { class: "n" }, r.end),
        h("td", { class: "n" }, isNum(r.v) ? fmtN(r.v / k, unit === "$" ? 4 : 2) : "—"), h("td", { class: "n" }, fmtPct(r.yoy)),
        h("td", {}, r.st ? h("span", { class: `pill ${r.st}` }, r.st) : "—"), h("td", {}, r.f || ""), h("td", {}, r.held || r.null || "")))))));
  $("#detail").showModal();
}
function finCard(metric, title, color) {
  const rows = series(metric), el = h("div", { class: "chart" });
  const card = h("div", { class: "card click", title: "Click for values and provenance", onclick: () => provenance(metric, title) },
    h("h3", {}, title), h("p", { class: "sub" }, rangeGrowth(rows, state.v).text), el);
  queueMicrotask(() => (rows.length ? barWithGrowth(el, rows, metric, color) : (el.replaceWith(h("div", { class: "empty" }, "Not reported")))));
  return card;
}
function multiCard(title, metrics, kind, pctOf) {
  const el = h("div", { class: "chart" }), palette = ["accent", "orange", "green", "grey", "red"];
  const card = h("div", { class: "card" }, h("h3", {}, title), el);
  queueMicrotask(() => {
    const base = pctOf ? Object.fromEntries(series(pctOf).map((r) => [r.p, r.v])) : null;
    const traces = Object.entries(metrics).map(([m, name], i) => {
      const rows = series(m), k = pctOf ? 1 : 1e6;
      const y = rows.map((r) => (!isNum(r.v) ? null : pctOf ? (isNum(base[r.p]) && base[r.p] ? (100 * r.v) / base[r.p] : null) : r.v / k));
      return kind === "line"
        ? { type: "scatter", mode: "lines+markers", x: rows.map((r) => r.p), y, name, line: { color: css(palette[i]) }, hovertemplate: `${name} %{y:,.1f}${pctOf ? "%" : ""}<extra></extra>` }
        : { type: "bar", x: rows.map((r) => r.p), y, name, marker: { color: css(palette[i]) }, hovertemplate: `${name} %{y:,.0f}<extra></extra>` };
    });
    plot(el, traces, { showlegend: true, barmode: kind === "stack" ? "stack" : "group", xaxis: CAT(),
      yaxis: { ticksuffix: pctOf ? "%" : "", gridcolor: css("line"), title: { text: pctOf ? "" : "$M" } } });
  });
  return card;
}
function renderFinancials() {
  const root = $("#tab-financials");
  root.replaceChildren(h("p", { class: "note" }, `${VIEWS[state.v]}, ${state.b === "clean" ? "clean" : "as reported"}, per-share convention ${state.c}. `
    + "Ranges under a year show the last year of filings. Bars: value; line: YoY growth; red ×: held back by a failing check. Click a chart for its values and provenance."),
  h("div", { class: "grid", style: "margin-top:12px" }, FIN.map(([m, t, c]) => finCard(m, t, c)),
    multiCard("Cash vs debt ($M)", { cash: "Cash", total_debt: "Total debt" }, "bar"),
    multiCard("Costs by type ($M)", { cost_of_revenue: "Cost of revenue", marketing: "Marketing", tech_dev: "Technology & development", g_and_a: "General & administrative" }, "stack"),
    multiCard("Margins (%)", { gross_profit: "Gross", operating_income: "Operating", net_income: "Net", fcf: "FCF" }, "line", "revenue")));
}

// ---- valuation -------------------------------------------------------------------------
function renderValuation() {
  const root = $("#tab-valuation"); root.replaceChildren();
  const vh = D.valuation[state.b];
  if (!vh || !vh.date.length) { root.append(h("div", { class: "empty" }, "Historical multiples need prices.")); return; }
  const dates = vh.date.map(parseD), last = dates[dates.length - 1];
  const rng = state.r === "1D" ? "1M" : state.r;
  const start = rangeStart(last, rng, dates);
  const idx = dates.map((d, i) => i).filter((i) => dates[i] >= start);
  root.append(h("p", { class: "note" }, "Point in time: each day uses the latest quarter already filed that day. A multiple is blank where its denominator is zero or negative."));
  const grid = h("div", { class: "grid", style: "margin-top:12px" });
  root.append(grid);
  for (const [k, title] of [["pe_ttm", "P/E (TTM)"], ["p_fcf_ttm", "P/FCF (TTM)"], ["ps_ttm", "P/S (TTM)"], ["ev_ebitda_ttm", "EV/EBITDA (TTM)"]]) {
    const ys = idx.map((i) => vh[k][i]), vals = ys.filter(isNum).sort((a, b) => a - b);
    const med = vals.length ? vals[Math.floor(vals.length / 2)] : null, cur = ys.filter(isNum).pop();
    const el = h("div", { class: "chart" }), lay = { yaxis: { ticksuffix: "x", gridcolor: css("line") }, shapes: [], annotations: [] };
    if (vals.length > 20) {
      const p98 = vals[Math.floor(vals.length * 0.98)], p2 = vals[Math.floor(vals.length * 0.02)];
      if (vals[vals.length - 1] > 1.5 * p98) {
        lay.yaxis.range = [Math.min(0, p2), p98 * 1.15];
        lay.annotations.push({ text: `axis clipped; peak ${vals[vals.length - 1].toFixed(0)}x`, xref: "paper", yref: "paper", x: 1, y: 1, showarrow: false, font: { size: 10, color: css("muted") }, xanchor: "right" });
      }
    }
    if (isNum(med)) lay.shapes.push({ type: "line", xref: "paper", x0: 0, x1: 1, y0: med, y1: med, line: { dash: "dot", color: css("grey") } });
    grid.append(h("div", { class: "card" }, h("h3", {}, `${title}: ${fmtX(cur)}`), h("p", { class: "sub" }, `median ${fmtX(med)} over the range`), el));
    queueMicrotask(() => plot(el, [{ type: "scatter", mode: "lines", x: idx.map((i) => dates[i]), y: ys, line: { color: css("accent") },
      customdata: idx.map((i) => vh.basis[i]), hovertemplate: "%{y:.1f}x · basis %{customdata}<extra></extra>" }], lay));
  }
  const el = h("div", { class: "chart tall" });
  grid.append(h("div", { class: "card", style: "grid-column:1/-1" }, h("h3", {}, "SBC-adjusted FCF yield vs 10-year Treasury (%)"), el));
  queueMicrotask(() => plot(el, [
    { type: "scatter", mode: "lines", name: "SBC-adj FCF yield", x: idx.map((i) => dates[i]), y: idx.map((i) => (isNum(vh.sbc_adj_fcf_yield[i]) ? vh.sbc_adj_fcf_yield[i] * 100 : null)), line: { color: css("green") } },
    { type: "scatter", mode: "lines", name: "10-year Treasury", x: idx.map((i) => dates[i]), y: idx.map((i) => (isNum(vh.treasury_10y[i]) ? vh.treasury_10y[i] * 100 : null)), line: { color: css("grey") } },
  ], { showlegend: true, yaxis: { ticksuffix: "%", gridcolor: css("line") } }));
}

// ---- framework ---------------------------------------------------------------------------
const table = (heads, rows, numeric = []) => h("table", {}, h("thead", {}, h("tr", {}, heads.map((x, i) => h("th", { class: numeric.includes(i) ? "n" : "" }, x)))),
  h("tbody", {}, rows.map((r) => h("tr", {}, r.map((c, i) => h("td", { class: numeric.includes(i) ? "n" : "" }, c))))));
const pill = (s) => h("span", { class: `pill ${String(s).split(" ")[0]}` }, s);

function renderFramework() {
  const root = $("#tab-framework"), F = D.framework; root.replaceChildren();
  root.append(h("p", { class: "note" }, `Your framework, computed: rules from config/framework.yaml; judgment from companies/${D.ticker}/ (adjustments, thesis, manual KPIs, decisions).`));
  const top = h("div", { class: "grid", style: "margin-top:12px" }); root.append(top);
  const oeRows = [];
  for (const y of F.owner_years) {
    for (const q of y.quarters) oeRows.push([q.fiscal_period, fmtN(q.eps, 3), q.one_offs ? (q.one_offs > 0 ? "−" : "+") + fmtN(Math.abs(q.one_offs), 3) : "", h("b", {}, fmtN(q.owner_eps, 3)), pill(q.status), q.status === "est" ? q.source : ""]);
    oeRows.push([h("b", {}, `FY${y.year}`), fmtN(y.reported_eps, 3), "", h("b", {}, fmtN(y.owner_eps, 3)),
      y.missing.length ? pill(`open: needs consensus EPS for ${y.missing.join(", ")}`) : y.quarters.some((q) => q.status === "est") ? pill("est") : "", ""]);
  }
  top.append(h("div", { class: "card" }, h("h3", {}, "Owner EPS"), h("p", { class: "sub" }, "Diluted EPS minus after-tax one-offs; fiscal year = sum of quarters."),
    table(["Period", "EPS", "One-offs", "Owner EPS", "Status", "Source"], oeRows, [1, 2, 3])));
  top.append(h("div", { class: "card" }, h("h3", {}, "Quality gates"),
    table(["", "Gate", "Value", "Limit", "Basis"], F.gates.map((g) => [pill(g.status), g.label, isNum(g.value) ? fmtN(g.value, 2) : "—",
      isNum(g.threshold) ? `${g.comparison} ${g.threshold}` : "", g.basis + (g.detail ? `; ${g.detail}` : "")]), [2])));
  const sp = F.spread, spCard = h("div", { class: "card", style: "grid-column:1/-1" }, h("h3", {}, "Spread rule: real FCF yield − 10-year Treasury"));
  top.append(spCard);
  if (!isNum(sp.current)) spCard.append(h("div", { class: "empty" }, "Needs prices and Treasury data."));
  else {
    const el = h("div", { class: "chart" });
    spCard.append(h("p", { class: "sub" }, `${sp.current >= 0 ? "+" : ""}${sp.current.toFixed(2)} pts on ${sp.date}: ${sp.status} (tier ${sp.tier}); average ${sp.average.toFixed(2)} since ${sp.since}`), el);
    const shapes = [], ann = [];
    for (const [k, c] of [["entry", "green"], ["add", "orange"], ["average", "grey"]]) if (isNum(sp[k])) {
      shapes.push({ type: "line", xref: "paper", x0: 0, x1: 1, y0: sp[k], y1: sp[k], line: { color: css(c), dash: k === "average" ? "dot" : "solid" } });
      ann.push({ text: `${k} ${sp[k] >= 0 ? "+" : ""}${sp[k].toFixed(1)}`, xref: "paper", x: { entry: 1, add: 0.86, average: 0.72 }[k], y: sp[k], xanchor: "right", yanchor: "bottom", showarrow: false, font: { size: 10, color: css(c) } });
    }
    queueMicrotask(() => plot(el, [{ type: "scatter", mode: "lines", x: sp.series.map((p) => p[0]), y: sp.series.map((p) => p[1]), line: { color: css("accent") }, hovertemplate: "%{y:+.2f} pts<extra></extra>" }],
      { shapes, annotations: ann, yaxis: { title: { text: "points" }, gridcolor: css("line") } }));
  }
  const bb = F.buybacks.slice(-12), bel = h("div", { class: "chart" });
  top.append(h("div", { class: "card", style: "grid-column:1/-1" }, h("h3", {}, "Buybacks"),
    h("p", { class: "sub" }, "Average price = cash paid / shares repurchased in the quarter (cash timing can differ from trade dates)."), bel,
    h("div", { class: "scroll" }, table(["Quarter", "Spent", "Shares (M)", "Avg price", "% of FCF", "% of clean FCF", "Diluted shares YoY"],
      bb.slice().reverse().map((b) => [b.period, fmtMoney(b.dollars), fmtN(isNum(b.shares_repurchased) ? b.shares_repurchased / 1e6 : null, 1),
        isNum(b.avg_price) ? `$${fmtN(b.avg_price)}` : "—", fmtPct(b.pct_fcf, 0, false), fmtPct(b.pct_fcf_clean, 0, false), fmtPct(b.diluted_shares_yoy)]), [1, 2, 3, 4, 5, 6]))));
  queueMicrotask(() => plot(bel, [
    { type: "bar", x: bb.map((b) => b.period), y: bb.map((b) => (isNum(b.dollars) ? b.dollars / 1e9 : null)), name: "Spent ($B)", marker: { color: css("orange") }, hovertemplate: "$%{y:.2f}B<extra></extra>" },
    { type: "scatter", mode: "lines+markers", x: bb.map((b) => b.period), y: bb.map((b) => b.avg_price), name: "Avg price", yaxis: "y2", line: { color: css("accent") }, hovertemplate: "$%{y:.2f}<extra></extra>" },
  ], { showlegend: true, xaxis: CAT(), yaxis: { title: { text: "$B" }, gridcolor: css("line") }, yaxis2: { overlaying: "y", side: "right", tickprefix: "$", showgrid: false } }));

  const tr = F.trend, th = F.tripwires;
  top.append(h("div", { class: "card" }, h("h3", {}, "Tripwires and premises"),
    h("p", { class: "sub" }, h("b", {}, `Trend tripwire A (${tr.metric} YoY): `), pill(tr.status), " ",
      tr.readings.map((r) => `${r[0]} ${r[1].toFixed(1)}%`).join(" → "),
      tr.total_points !== undefined ? `. Rule: ${tr.quarters} straight decelerations totalling ≥ ${tr.threshold} points (here ${tr.total_points.toFixed(1)}).` : ""),
    th.length ? table(["Status", "Tripwire", "Reading", "Rule", "Period", "Next read"], th.map((r) => [pill(r.status), r.text, fmtN(r.reading), `${r.metric} ${r.comparison} ${r.threshold}`, r.period || "—", r.next_read || "—"]), [2])
      : h("p", { class: "note" }, `No company tripwires yet: add them to companies/${D.ticker}/thesis.yaml.`),
    F.premises.length ? h("ul", {}, F.premises.map((p) => h("li", {}, h("b", {}, p.id), ` [${p.status}]: ${p.text}`,
      p.contradiction.length ? h("span", { class: "warn" }, ` ⚠ contradicted by ${p.contradiction.join(", ")}`) : "")))
      : h("p", { class: "note" }, `No premises yet: add them to companies/${D.ticker}/thesis.yaml.`)));
  top.append(h("div", { class: "card" }, h("h3", {}, `Not verified (${F.not_verified.length})`),
    h("div", { class: "scroll" }, table(["Kind", "Item", "Value", "How to settle"], F.not_verified.map((n) => [pill(n.kind), n.item, n.value, n.settle])))));
  top.append(h("div", { class: "card" }, h("h3", {}, "Decision log"),
    F.decisions.length ? table(["Date", "Decision", "Price", "Reason"], F.decisions.map((d) => [d.date, d.decision, isNum(d.price) ? `$${fmtN(d.price)}` : "—", d.reason]), [2])
      : h("p", { class: "note" }, `None yet: uv run terminal decide ${D.ticker} --decision hold --price 63.95 --reason "..."`)));
  top.append(h("div", { class: "card" }, h("h3", {}, "Manual KPIs"),
    h("div", { class: "scroll" }, table(["Metric", "Period", "Value", "Unit", "Status", "Source", "Date"], F.manual_kpis.map((k) => [k.metric, k.period, fmtN(k.value, 2), k.unit, pill(k.status), `[${k.source_class}] ${k.source}`, k.source_date]), [2]))));
}

// ---- checks ---------------------------------------------------------------------------
function renderChecks() {
  const root = $("#tab-checks"), C = D.checks; root.replaceChildren();
  const by = {};
  for (const r of C.results) (by[r.check] ||= { pass: 0, fail: 0, flag: 0 })[r.status]++;
  root.append(h("p", { class: "note" }, `Run ${C.run_id || "—"}. Verdict: `, h("b", {}, C.status === "FAIL" ? `FAIL (${C.fails} failing)` : C.status), "."));
  const search = h("input", { class: "search", placeholder: "Filter rows (check, metric, period, text)…", type: "search" });
  const body = h("div");
  const draw = () => {
    const q = search.value.toLowerCase(), m = (r) => !q || JSON.stringify(r).toLowerCase().includes(q);
    const fails = C.results.filter((r) => r.status === "fail" && m(r)), flags = C.results.filter((r) => r.status === "flag" && m(r));
    body.replaceChildren(
      h("h2", {}, `Failures (held back from output): ${fails.length}`),
      fails.length ? h("div", { class: "card scroll" }, table(["Check", "Metric", "Period", "Expected", "Actual", "Detail"], fails.map((r) => [r.check, r.metric || "", r.period || "", fmtN(r.expected, 4), fmtN(r.actual, 4), r.detail]), [3, 4])) : h("p", { class: "note" }, "None."),
      h("h2", {}, `Flags (review, not held): ${flags.length}`),
      flags.length ? h("div", { class: "card scroll" }, table(["Check", "Metric", "Period", "Detail"], flags.map((r) => [r.check, r.metric || "", r.period || "", r.detail]))) : h("p", { class: "note" }, "None."));
  };
  search.addEventListener("input", draw);
  root.append(h("div", { class: "grid", style: "margin-top:12px" }, h("div", { class: "card" }, h("h3", {}, "By check"),
    table(["Check", "Pass", "Fail", "Flag"], Object.entries(by).map(([k, n]) => [k, n.pass, n.fail ? h("b", { class: "down" }, n.fail) : 0, n.flag]), [1, 2, 3]))),
  h("h2", {}, "Rows"), search, body);
  draw();
}

// ---- boot ---------------------------------------------------------------------------
function save() {
  location.hash = new URLSearchParams(state).toString();
  try { localStorage.setItem("terminal.state", JSON.stringify(state)); } catch (e) { /* private mode */ }
}
function restore() {
  try { Object.assign(state, JSON.parse(localStorage.getItem("terminal.state") || "{}")); } catch (e) { /* ignore */ }
  for (const [k, v] of new URLSearchParams(location.hash.slice(1))) if (k in state) state[k] = v;
}
function loadCompany(t) {
  return new Promise((ok, fail) => {
    if (window.TERMINAL_DATA && window.TERMINAL_DATA[t]) return ok(window.TERMINAL_DATA[t]);
    const s = h("script", { src: `data/${t}.js` });
    s.onload = () => ok(window.TERMINAL_DATA[t]);
    s.onerror = () => fail(new Error(`data/${t}.js missing`));
    document.head.append(s);
  });
}
async function render() {
  if (!D || D.ticker !== state.t) D = await loadCompany(state.t);
  renderControls(); renderHeader();
  ({ overview: renderOverview, financials: renderFinancials, valuation: renderValuation, framework: renderFramework, checks: renderChecks })[state.tab]();
  const M = window.TERMINAL_MANIFEST;
  $("#footer").textContent = `Data exported ${M.generated} by terminal site. Filings: SEC XBRL. Treasury: FRED DGS10.`
    + (D.price_source ? ` Prices: ${D.price_source}.` : " No prices in this export.");
}
function boot() {
  const M = window.TERMINAL_MANIFEST;
  if (!M || !M.tickers.length) { document.body.replaceChildren(h("div", { class: "empty", style: "margin:40px" }, "No exported data. Run: uv run terminal site")); return; }
  restore();
  if (!M.tickers.includes(state.t)) state.t = M.tickers[0];
  if (!TABS[state.tab]) state.tab = "overview";
  if (!RANGES.includes(state.r)) state.r = "5Y";
  const sel = $("#ticker");
  sel.replaceChildren(...M.tickers.map((t) => h("option", { value: t, selected: t === state.t }, t)));
  sel.onchange = () => { state.t = sel.value; save(); render(); };
  try { const th = localStorage.getItem("terminal.theme"); if (th) document.documentElement.dataset.theme = th; } catch (e) { /* ignore */ }
  $("#theme").onclick = () => {
    const dark = matchMedia("(prefers-color-scheme: dark)").matches;
    const cur = document.documentElement.dataset.theme || (dark ? "dark" : "light");
    document.documentElement.dataset.theme = cur === "dark" ? "light" : "dark";
    try { localStorage.setItem("terminal.theme", document.documentElement.dataset.theme); } catch (e) { /* ignore */ }
    render();
  };
  window.addEventListener("hashchange", () => { const before = JSON.stringify(state); restore(); if (JSON.stringify(state) !== before) render(); });
  render().catch((e) => document.body.append(h("div", { class: "empty" }, String(e))));
}
boot();
