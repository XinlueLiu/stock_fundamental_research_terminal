/* Research Terminal: static front end. Renders the verified data that `terminal site`
   exports (data/<TICKER>.js). No build step, no server: works from disk or any static host.
   Every number shown comes from the export; this file only formats, filters by range and
   computes range change / CAGR the same way the Python engine does (metrics/growth.py). */
"use strict";

const RANGES = ["1D", "1W", "1M", "6M", "YTD", "1Y", "2Y", "3Y", "5Y", "10Y", "All"];
const RANGE_YEARS = { "1Y": 1, "2Y": 2, "3Y": 3, "5Y": 5, "10Y": 10 };
const VIEWS = { quarterly: "Quarterly", ttm: "TTM", annual: "Annual" };
const YOY_LAG = { quarterly: 4, ttm: 4, annual: 1 };
const TABS = { overview: "Overview", financials: "Financials", valuation: "Valuation", scenarios: "Scenarios", framework: "Framework", technicals: "Technicals", company: "Company", operations: "Operations", position: "Position" };
const TECH_RANGES = ["1M", "6M", "1Y", "2Y", "3Y", "5Y"];
const FIN = [
  ["revenue", "Revenue", "accent"], ["ebitda", "EBITDA (operating income + D&A)", "accent"],
  ["operating_income", "Operating income", "accent"], ["net_income", "Net income", "accent"],
  // Orange is the YoY line on every bar chart, so no bar is orange.
  ["eps_diluted", "Diluted EPS", "green"], ["@owner"], ["@fcf"], ["sbc", "Stock-based compensation", "violet"],
  ["buybacks", "Buybacks", "violet"], ["dividends", "Dividends", "violet"],
  // The per-share denominator (EPS, FCF per share), dilution included. The cover-page count is
  // used for market cap only (Metrics panel), not charted.
  ["diluted_shares", "Diluted shares (weighted average)", "teal"],
];

const state = { t: null, tab: "overview", v: "ttm", x: "", tr: "1Y" };
const chartRanges = {}; // per-chart range, e.g. "fin:revenue" -> "5Y"; not saved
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
const fundYears = (rng) => (rng === "All" ? null : RANGE_YEARS[rng] || 1);

// ---- adjustments: Exclude switches (adjustments.yaml; all off = as reported) ---------
// Each item ships as its effect (reported minus the view with only that item applied);
// effects add, so the items that are on are subtracted. Multiples are recomputed from the
// adjusted valuation bases with the engine's formulas (metrics/valuation.py multiples).
const adjOn = () => (state.x ? state.x.split(",").filter((id) => (D.adjustments || []).some((a) => a.id === id)) : []);
const adjItems = () => (D.adjustments || []).filter((a) => adjOn().includes(a.id));
function toggleAdj(id) {
  const on = new Set(adjOn());
  if (on.has(id)) on.delete(id); else on.add(id);
  state.x = [...on].join(","); save(); refresh();
}
function adjNote() {
  const items = adjItems();
  return items.length ? `excluding ${items.map((a) => a.label).join(", ")}` : "as reported";
}
function adjPanel() {
  const items = D.adjustments || [], on = adjOn();
  if (!items.length) return null;
  return h("div", { class: "card adj" }, ...items.map((a) => h("label", { class: `chip${on.includes(a.id) ? " on" : ""}`, title: `${a.item} (${a.period})` },
    h("b", {}, a.label), h("input", { type: "checkbox", checked: on.includes(a.id), onchange: () => toggleAdj(a.id) }), "exclude")));
}
function adjRows(metric, view) {
  const rows = (D.series[metric] || {})[`reported.${view}`] || [], items = adjItems();
  if (!items.length) return rows;
  let any = false;
  const out = rows.map((r) => {
    let v = r.v; const used = [];
    for (const a of items) {
      const e = a.effects[metric]?.[view]?.[r.p];
      if (isNum(e) && isNum(v)) { v -= e; used.push(a.label); }
    }
    if (!used.length) return { ...r };
    any = true;
    return { ...r, v, f: `${r.f || "as filed"} − excluded: ${used.join(", ")}` };
  });
  const lag = view === "annual" ? 1 : 4; // YoY as in metrics/growth.py
  if (any) out.forEach((r, i) => { r.yoy = i >= lag ? growth(out[i - lag].v, r.v) : null; });
  return out;
}
const div = (a, b) => (isNum(a) && isNum(b) && b !== 0 ? a / b : null);
function multiples(price, b, tsy) { // mirrors metrics/valuation.py multiples()
  const sh = b.shares_outstanding, mcap = sh ? price * sh : null, debt = b.total_debt, cash = b.cash, pos = (x) => isNum(x) && x > 0;
  const ev = mcap === null || !isNum(debt) || !isNum(cash) ? null : mcap + debt - cash;
  const o = { price, market_cap: mcap, enterprise_value: ev,
    pe_ttm: pos(b.ttm_eps_diluted) ? price / b.ttm_eps_diluted : null, ps_ttm: div(mcap, b.ttm_revenue),
    ev_ebitda_ttm: pos(b.ttm_ebitda) ? div(ev, b.ttm_ebitda) : null, pb: div(mcap, b.stockholders_equity),
    p_fcf_ttm: pos(b.ttm_fcf) ? div(mcap, b.ttm_fcf) : null, fcf_yield: div(b.ttm_fcf, mcap),
    sbc_adj_fcf_yield: div(b.ttm_fcf_ex_sbc, mcap), sbc_pct_fcf: div(b.ttm_sbc, b.ttm_fcf),
    net_margin: div(b.ttm_net_income, b.ttm_revenue), operating_margin: div(b.ttm_operating_income, b.ttm_revenue),
    revenue_yoy_q: b.revenue_yoy_q ?? null, earnings_yoy_q: b.net_income_yoy_q ?? null,
    cash: cash ?? null, total_debt: debt ?? null, net_cash: b.net_cash ?? null, treasury_10y: tsy };
  o.sbc_adj_fcf_yield_minus_10y = isNum(o.sbc_adj_fcf_yield) && isNum(tsy) ? o.sbc_adj_fcf_yield - tsy : null;
  return o;
}
function adjBases(items = adjItems()) { // fiscal period -> adjusted basis values
  const out = {};
  for (const [fp, vals] of Object.entries(D.valuation_bases || {})) {
    const v = { ...vals };
    for (const a of items) for (const [k, e] of Object.entries(a.bases[fp] || {})) if (isNum(v[k])) v[k] -= e;
    out[fp] = v;
  }
  for (const [fp, v] of Object.entries(out)) { // quarterly YoY, as in quarter_bases()
    const prev = out[`${+fp.slice(0, 4) - 1}${fp.slice(4)}`];
    for (const m of ["revenue", "net_income"]) v[`${m}_yoy_q`] = prev && isNum(prev[m]) && prev[m] > 0 && isNum(v[m]) ? v[m] / prev[m] - 1 : null;
  }
  return out;
}
const VFIELDS = ["price", "market_cap", "enterprise_value", "pe_ttm", "p_fcf_ttm", "ps_ttm", "ev_ebitda_ttm", "pb", "fcf_yield", "sbc_adj_fcf_yield", "treasury_10y", "sbc_adj_fcf_yield_minus_10y"];
let vhCache = { key: null, v: null };
function recomputeHistory(R, items) {
  const B = adjBases(items), out = { date: R.date, basis: R.basis };
  VFIELDS.forEach((f) => (out[f] = []));
  R.date.forEach((_, i) => { const m = multiples(R.price[i], B[R.basis[i]] || {}, R.treasury_10y[i]); VFIELDS.forEach((f) => out[f].push(m[f])); });
  return out;
}
function valuationHistory() {
  const R = D.valuation.reported;
  if (!adjItems().length || !R || !R.date.length) return R;
  const key = `${D.ticker}|${state.x}`;
  if (vhCache.key !== key) vhCache = { key, v: recomputeHistory(R, adjItems()) };
  return vhCache.v;
}
function snapshotNow() {
  const s = D.snapshot.reported;
  if (!s || !adjItems().length) return s;
  return { ...s, ...multiples(s.price, adjBases()[s.basis_quarter] || {}, s.treasury_10y) };
}

// ---- data access ------------------------------------------------------------------
function series(metric, view = state.v, rng = "5Y") {
  if (!D.series[metric]) return [];
  let rows = adjRows(metric, view);
  const y = fundYears(rng);
  if (y !== null) rows = rows.slice(-y * (view === "annual" ? 1 : 4));
  return rows;
}
const rangeOf = (id, def = "5Y") => chartRanges[id] || def;
const setRange = (id, rng) => { chartRanges[id] = rng; };
const prices = () => D.prices.map((p) => [parseD(p[0]), p[1], p[2]]);

// ---- plotting ----------------------------------------------------------------------
function layout(extra = {}) {
  return Object.assign({
    // The plot area is the card's colour, not transparent: Plotly outlines the crosshair in
    // the plot background colour, which on a transparent plot showed as a white edge.
    margin: { l: 48, r: 48, t: 8, b: 32 }, paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: css("panel"),
    font: { color: css("ink"), family: "system-ui, sans-serif", size: 12 },
    xaxis: { gridcolor: css("line"), linecolor: css("line") },
    yaxis: { gridcolor: css("line"), zerolinecolor: css("line") },
    legend: { orientation: "h", y: -0.18 },
    // Solid labels in the theme's panel colour: the line never shows through them.
    hoverlabel: { namelength: -1, bgcolor: css("panel"), bordercolor: css("muted"), font: { color: css("ink"), size: 12 } },
    // "x": one label per trace by its point, and the x value in its own label on the axis.
    showlegend: false, hovermode: "x",
  }, extra);
}
// Date x axes get a crosshair: a thin solid line snapped to the hovered point, and the exact
// day in the axis label (the tick format, e.g. "Mar 2024", is too coarse to read a day).
// A chart's own xaxis settings win.
const isDateX = (traces, xaxis) => xaxis.type !== "category"
  && traces.some((t) => Array.isArray(t.x) && (t.x[0] instanceof Date || /^\d{4}-\d{2}-\d{2}/.test(t.x[0])));
const DATE_CROSSHAIR = () => ({ showspikes: true, spikemode: "across", spikesnap: "hovered data", spikethickness: 1,
  spikedash: "solid", spikecolor: css("muted"), hoverformat: "%a, %b %-d, %Y" });
// Zoom is a date window, not a free box: the y axes are locked (fixedrange) so a drag or the
// wheel can only set x, and x is clamped to the data's own extent. The y axes stay at the
// range the chart opened with (a clipped valuation axis stays clipped). A "Reset zoom" button
// sits just above the chart's top-right corner, outside the plot area so it never covers
// data or annotations. It and double-click both return to the view the chart opened with.
// showTips: false drops Plotly's double-click tip.
const CONFIG = { displayModeBar: false, responsive: true, showTips: false, doubleClick: "reset" };
// Category axis for fiscal periods: horizontal labels, thinned so they never overlap.
const CAT = () => ({ type: "category", tickangle: 0, nticks: 8, automargin: true, linecolor: css("line") });
// Per chart div: { wrap, base: { axis name: range fixed in the layout, or null = autorange } }.
// Kept here, not on the div: Plotly already keeps its own state on the div.
const zoomInfo = new WeakMap();
const AXIS = /^[xy]axis\d*$/;
const sameRange = (a, b) => Array.isArray(a) && String(a) === String(b);
function isZoomed(el, base) {
  // el.layout is the layout we passed in; Plotly writes the user's zoom back into it.
  return Object.entries(base).some(([ax, fixed]) => {
    const now = el.layout[ax] || {};
    return fixed ? !sameRange(now.range, fixed) : now.autorange === false;
  });
}
function markZoom(el) {
  const z = zoomInfo.get(el);
  if (z.wrap) z.wrap.classList.toggle("zoomed", isZoomed(el, z.base));
}
function resetZoom(el) {
  const upd = {};
  for (const [ax, fixed] of Object.entries(zoomInfo.get(el).base)) {
    if (fixed) upd[`${ax}.range`] = fixed.slice();
    else upd[`${ax}.autorange`] = true;
  }
  Plotly.relayout(el, upd).catch((e) => console.error("Reset zoom failed", e));
}
function wrapChart(el) {
  // Callers append the chart div to its card before plotting; warn rather than fail if not.
  if (!el.parentNode) { console.warn("plot(): chart not in a card yet, so no Reset zoom button", el); return null; }
  const wrap = h("div", { class: "plotwrap" });
  el.replaceWith(wrap);
  wrap.append(h("button", { class: "zoomback", type: "button",
    onclick: (e) => { e.stopPropagation(); resetZoom(el); } }, "⤢ Reset zoom"), el); // not the card's click
  return wrap;
}
function plot(el, traces, lay = {}) {
  traces = traces.map((t) => (Array.isArray(t.x) && t.x.some((v) => v instanceof Date) ? { ...t, x: t.x.map(plotDate) } : t));
  const full = layout({ ...lay,
    ...(lay.shapes && { shapes: lay.shapes.map((s) => ({ ...s, x0: plotDate(s.x0), x1: plotDate(s.x1) })) }),
    ...(lay.annotations && { annotations: lay.annotations.map((a) => ({ ...a, x: plotDate(a.x) })) }) });
  if (isDateX(traces, full.xaxis || {})) full.xaxis = { ...DATE_CROSSHAIR(), ...full.xaxis };
  // Locked y: a drag box can only move the dates, never the value axis. Autorange is set
  // explicitly so a chart reused in the expanded dialog refits when its range changes.
  for (const k of Object.keys(full)) if (/^yaxis\d*$/.test(k)) {
    const ax = full[k] = { fixedrange: true, ...full[k] };
    if (!Array.isArray(ax.range)) ax.autorange = true;
  }
  if (!zoomInfo.has(el)) zoomInfo.set(el, { wrap: wrapChart(el), base: {}, listening: false });
  const z = zoomInfo.get(el);
  z.base = Object.fromEntries(Object.keys(full).filter((k) => AXIS.test(k))
    .map((ax) => [ax, Array.isArray(full[ax].range) ? full[ax].range.slice() : null]));
  z.extent = xExtent(traces, full);
  // The key is text inside the plot, so size it from where the chart is: 12px in a card,
  // 15px in the expanded dialog, where 12px under a 600px plot is hard to read. The 560px
  // Technicals card is still a card, so height alone would pick the wrong size.
  full.legend = { ...full.legend, font: { ...(full.legend.font || {}), size: el.closest("#expand") ? 15 : 12 } };
  Plotly.react(el, traces, full, CONFIG).then(() => {
    // el.on exists only once Plotly has drawn the chart (Plotly docs: events).
    if (!z.listening) { el.on("plotly_relayout", () => constrainZoom(el)); z.listening = true; }
    markZoom(el);
  }).catch((e) => console.error("Chart failed to draw", e));
}

// The data's own x extent, in axis units: dates as ms, categories as index positions. Clamping
// to it stops a zoom or pan from showing a window with nothing in it.
const DATE_X = /^\d{4}-\d{2}-\d{2}/;
function xExtent(traces, full) {
  const xs = traces.flatMap((t) => (Array.isArray(t.x) ? t.x : []));
  if (!xs.length) return null;
  if (full.xaxis.type === "category" || xs.every((v) => typeof v === "string" && !DATE_X.test(v))) {
    const n = new Set(xs).size;
    return n ? { lo: -0.5, hi: n - 0.5, date: false } : null;
  }
  if (xs.every((v) => v instanceof Date || (typeof v === "string" && DATE_X.test(v)))) {
    const ts = xs.map((v) => (v instanceof Date ? v.getTime() : parseAxisDate(v)));
    return { lo: Math.min(...ts), hi: Math.max(...ts), date: true };
  }
  return xs.every(isNum) ? { lo: Math.min(...xs), hi: Math.max(...xs), date: false } : null;
}
// Plotly dates carry no time zone: it draws a Date object in the browser's local time, so a
// UTC-midnight trading day showed as the evening before (Monday as "Sun" in Pacific time).
// plot() therefore hands Plotly UTC wall-clock text (plotDate), and Plotly writes ranges back
// in the same zone-free form ("YYYY-MM-DD HH:MM:SS"), which is read here as UTC too.
const plotDate = (v) => (v instanceof Date ? v.toISOString().slice(0, 19) : v);
const parseAxisDate = (s) => {
  if (typeof s === "number") return s;
  const t = s.trim().replace(" ", "T");
  return new Date(t.length === 10 ? `${t}T00:00:00Z` : /(Z|[+-]\d\d:?\d\d)$/.test(t) ? t : `${t}Z`).getTime();
};
function clampRange(r, ext) {
  if (!ext) return null;
  const tv = (v) => (ext.date ? parseAxisDate(String(v)) : Number(v));
  let lo = tv(r[0]), hi = tv(r[1]);
  const width = hi - lo, span = ext.hi - ext.lo;
  if (!(width > 0) || !(span > 0)) return null;
  if (width >= span) { lo = ext.lo; hi = ext.hi; } // zoomed out past every date
  else if (lo < ext.lo) { hi += ext.lo - lo; lo = ext.lo; } // pan: keep the window width
  else if (hi > ext.hi) { lo -= hi - ext.hi; hi = ext.hi; }
  if (lo === tv(r[0]) && hi === tv(r[1])) return null;
  return ext.date ? [plotDate(new Date(lo)), plotDate(new Date(hi))] : [lo, hi];
}
function constrainZoom(el) {
  const z = zoomInfo.get(el), r = (el.layout.xaxis || {}).range;
  if (Array.isArray(r)) {
    const clamped = clampRange(r, z.extent);
    if (clamped) Plotly.relayout(el, { "xaxis.range": clamped }).catch((e) => console.error("Zoom clamp failed", e));
  }
  markZoom(el);
}

// YoY from a near-zero base is real but huge (TTM FCF $167M -> $4.26B: +2,559%) and would set
// the axis, flattening every normal year. Same quartile fence as the valuation charts
// (decision 65), two-sided since YoY goes negative: when a value lies beyond it and more than
// 20% of the inside span past the inside extremes, the axis fits the inside values and the
// outliers sit on the edge. Returns null when nothing is off scale.
function yoyScale(vals) {
  const s = vals.filter(isNum).sort((a, b) => a - b);
  if (s.length < 8) return null;
  const q1 = s[Math.floor(s.length * 0.25)], q3 = s[Math.floor(s.length * 0.75)], f = 3 * (q3 - q1);
  const inside = s.filter((v) => v >= q1 - f && v <= q3 + f);
  const lo = Math.min(0, inside[0]), hi = Math.max(0, inside[inside.length - 1]), pad = 0.2 * (hi - lo);
  if (s[0] >= lo - pad && s[s.length - 1] <= hi + pad) return null;
  return [lo - 0.1 * (hi - lo), hi + 0.1 * (hi - lo)];
}
function barWithGrowth(el, rows, metric, color, name) {
  const [k, unit] = scale(metric);
  const held = rows.filter((r) => r.held), x = rows.map((r) => r.p);
  const yoy = rows.map((r) => (isNum(r.yoy) ? r.yoy * 100 : null)), cap = yoyScale(yoy);
  const onAxis = (v) => (!isNum(v) || !cap ? v : Math.min(Math.max(v, cap[0]), cap[1]));
  const traces = [
    { type: "bar", x, y: rows.map((r) => (isNum(r.v) ? r.v / k : null)), name: name || metric,
      marker: { color: css(color) }, hovertemplate: `%{y:,.3f} ${unit}<extra>${name || metric}</extra>` },
    // The line runs to the edge for an off-scale point; the hover always shows the real value.
    { type: "scatter", mode: "lines+markers", x, y: yoy.map(onAxis), customdata: yoy, name: "YoY %", yaxis: "y2",
      line: { color: css("orange"), width: 2 }, marker: { size: 4 },
      text: yoy.map((v) => (isNum(v) && onAxis(v) !== v ? " (off scale)" : "")), hovertemplate: "YoY %{customdata:+,.1f}%%{text}<extra></extra>" },
  ];
  if (cap) {
    const off = yoy.map((v, i) => (isNum(v) && onAxis(v) !== v ? i : -1)).filter((i) => i >= 0);
    traces.push({ type: "scatter", mode: "markers", x: off.map((i) => x[i]), y: off.map((i) => onAxis(yoy[i])), yaxis: "y2",
      name: "YoY off scale", hoverinfo: "skip", showlegend: false, cliponaxis: false, // on the edge: not cut in half
      marker: { symbol: off.map((i) => (yoy[i] > 0 ? "triangle-up" : "triangle-down")), size: 10, color: css("orange") } });
  }
  if (held.length) traces.push({ type: "scatter", mode: "markers", x: held.map((r) => r.p), y: held.map(() => 0), name: "held",
    marker: { symbol: "x", size: 12, color: css("red") }, text: held.map((r) => r.held), hovertemplate: "held: %{text}<extra></extra>" });
  plot(el, traces, { showlegend: true, hovermode: "closest", yaxis: { title: { text: unit }, gridcolor: css("line"), zerolinecolor: css("line") },
    yaxis2: { overlaying: "y", side: "right", showgrid: false, ticksuffix: "%", tickformat: ".0f", zeroline: true, zerolinecolor: css("line"),
      ...(cap && { range: cap }) },
    xaxis: CAT() });
  addCagrRow(el, metricCagrSpans(metric));
  // Gaps in the line are periods with no year-earlier value above zero: growth from a loss
  // (or from nothing) has no meaning, so none is drawn.
  if (rows.some((r) => isNum(r.v) && !isNum(r.yoy))) {
    const wrap = el.closest(".plotwrap"), band = wrap?.nextElementSibling;
    (band?.classList.contains("cagr") ? band : wrap)?.after(h("p", { class: "note yoynote" }, "YoY is blank where there is no year-earlier value above zero."));
  }
}
// Annualized growth from the same quarter (or year) N years back, on the full series so the
// card's current range does not change it. CAGR needs a positive start and end; otherwise "—".
const CAGR_YEARS = [1, 2, 3, 5, 10];
// One band cell per span the data reaches: [{ y, start, end, span }], span naming both ends.
function cagrBand(spans) {
  const items = spans.map(({ y, start, end, span }) => {
    const v = cagr(start, end, y);
    // The tooltip names the two ends and the unrounded rate: two neighbouring years can
    // round to the same one-decimal figure (Revenue 2Y 15.03% vs 3Y 14.95%).
    return h("div", { class: "citem",
      title: isNum(v) ? `${span}: ${fmtPct(v, 2)} a year` : `no CAGR: needs a positive start and end (${span})` },
    h("span", { class: "clab" }, `${y}Y CAGR`), h("b", { class: cls(v) }, fmtPct(v)));
  });
  return items.length ? h("div", { class: "cagr", role: "group", "aria-label": "Compound annual growth" }, items) : null;
}
function metricCagrSpans(metric) {
  const rows = series(metric, state.v, "All"), last = rows[rows.length - 1];
  if (!last || !isNum(last.v)) return []; // no newest value: the latest period is the anchor
  const byP = Object.fromEntries(rows.map((r) => [r.p, r.v])), annual = state.v === "annual";
  const label = (y) => annual ? `${+last.p.slice(0, 4) - y}FY` : `${+last.p.slice(0, 4) - y}Q${last.p.slice(5)}`;
  return CAGR_YEARS.filter((y) => isNum(byP[label(y)]))
    .map((y) => ({ y, start: byP[label(y)], end: last.v, span: `${label(y)} → ${last.p}` }));
}
// Daily closes: the latest close against the last close on or before the same date N years
// back (the range logic's minusMonths), on the full history.
function priceCagrSpans(px) {
  if (px.length < 2) return [];
  const [d1, c1] = px[px.length - 1], fmt = (d, c) => `${iso(d)} $${fmtN(c)}`;
  return CAGR_YEARS.map((y) => {
    const from = minusMonths(d1, 12 * y), before = px.filter((p) => p[0] <= from);
    if (!before.length) return null; // history does not reach back N years
    const [d0, c0] = before[before.length - 1];
    return { y, start: c0, end: c1, span: `${fmt(d0, c0)} → ${fmt(d1, c1)}` };
  }).filter(Boolean);
}
function addCagrRow(el, spans) {
  const row = cagrBand(spans), wrap = el.closest(".plotwrap");
  if (row && wrap) wrap.after(row); // cards are rebuilt on render; expandChart clears the dialog
}

// ---- chart cards: a range in each card, click to expand ---------------------------------
// A chart card owns its range (state is per chart, not global). Clicking anywhere on the
// card except its controls opens the same chart large in the dialog, with range buttons.
function rangeSelect(id, value, ranges) {
  const sel = h("select", { class: "rsel", "aria-label": "Range" },
    ...ranges.map((r) => h("option", { value: r }, r)));
  sel.value = value;
  sel.addEventListener("click", (e) => e.stopPropagation());
  sel.addEventListener("change", (e) => {
    e.stopPropagation();
    setRange(id, sel.value);
    refresh();
  });
  return sel;
}
const refresh = () => render().catch((e) => console.error("Render failed", e));
// A spec draws once per range: the shared state.tr (Technicals), its own per-chart range,
// or no range at all (ranges: [] -> rng null, no select and no dialog buttons).
const noRange = (spec) => Array.isArray(spec.ranges) && !spec.ranges.length;
const specRange = (spec) => spec.range || (noRange(spec)
  ? { get: () => null, set: () => {} }
  : { get: () => rangeOf(spec.id, spec.def), set: (r) => setRange(spec.id, r) });
const specTitle = (spec, rng) => (typeof spec.title === "function" ? spec.title(rng) : spec.title);
function chartCard(spec) {
  const rng = specRange(spec).get();
  const el = h("div", { class: "chart" + (spec.tall ? " tall" : ""), style: spec.height ? `height:${spec.height}` : null });
  const sub = typeof spec.sub === "function" ? spec.sub(rng) : spec.sub;
  const card = h("div", { class: "card chartcard", style: spec.style || null },
    h("div", { class: "cardhead" }, h("h3", {}, specTitle(spec, rng)),
      (spec.range || noRange(spec)) ? "" : rangeSelect(spec.id, rng, spec.ranges || RANGES)),
    sub ? h("p", { class: "sub" }, sub) : "",
    spec.extra || "", el, spec.note ? h("p", { class: "note" }, spec.note) : "", spec.after || "");
  let down = null;
  card.addEventListener("pointerdown", (e) => { down = [e.clientX, e.clientY]; });
  card.addEventListener("click", (e) => {
    if (e.target.closest("select, button, .seg, a, table, .scroll, .legend, .legendtoggle")) return;
    if (down && Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 6) return; // a zoom drag, not a click
    expandChart(spec);
  });
  queueMicrotask(() => spec.draw(el, rng));
  return card;
}
function expandChart(spec) {
  const dlg = $("#expand"), segEl = $("#expand-range"), rg = specRange(spec), rng = rg.get();
  $("#expand-title").textContent = specTitle(spec, rng);
  $("#expand-sub").textContent = (typeof spec.sub === "function" ? spec.sub(rng) : spec.sub) || "";
  segEl.replaceChildren(...(spec.ranges || RANGES).map((r) => h("button", {
    "aria-pressed": r === rng ? "true" : "false",
    onclick: () => { rg.set(r); refresh(); expandChart(spec); },
  }, r)));
  if (!dlg.open) dlg.showModal();
  dlg.querySelectorAll(":scope > .cagr, :scope > .yoynote").forEach((n) => n.remove()); // reused; the new chart may have neither
  spec.draw($("#expand-chart"), rng);
}

// ---- header and controls ---------------------------------------------------------------
function seg(el, options, key, labelText) {
  el.replaceChildren(...(labelText ? [h("span", { class: "lbl" }, labelText)] : []),
    ...Object.entries(options).map(([val, text]) => h("button", {
      "aria-pressed": state[key] === val ? "true" : "false",
      onclick: () => { state[key] = val; save(); refresh(); },
    }, text)));
}
function renderControls() {
  seg($("#view"), VIEWS, "v");
  $("#tabs").replaceChildren(...Object.entries(TABS).map(([k, t]) => h("button", {
    role: "tab", "aria-selected": state.tab === k ? "true" : "false", onclick: () => { state.tab = k; save(); refresh(); },
  }, t)));
  document.querySelectorAll(".tab").forEach((s) => s.classList.toggle("on", s.id === `tab-${state.tab}`));
}
function renderHeader() {
  const px = prices(), q = $("#quote");
  const parts = [h("span", { class: "name" }, D.name)];
  if (px.length) parts.push(h("span", { class: "px num" }, `$${fmtN(px[px.length - 1][1])}`));
  else parts.push(h("span", { class: "note" }, "no prices loaded"));
  q.replaceChildren(...parts.filter(Boolean));
}

// ---- overview ------------------------------------------------------------------------
function renderOverview() {
  const root = $("#tab-overview"); root.replaceChildren();
  const left = h("div"), right = h("div"), panel = adjPanel();
  if (panel) root.append(panel);
  root.append(h("div", { class: "cols" }, left, right));
  const px = prices();
  if (px.length) {
    left.append(chartCard({
      id: "ov:price", title: "Price", def: "5Y", tall: true,
      draw: (el, rng) => {
        const w = windowPts(px, rng), short = ["1D", "1W"].includes(rng);
        plot(el, [{ type: "scatter", mode: short ? "lines+markers" : "lines", x: w.map((p) => (short ? iso(p[0]) : p[0])), y: w.map((p) => p[1]),
          customdata: w.map((p) => p[2]), line: { color: css("accent"), width: 2 },
          hovertemplate: "Close $%{y:,.2f}<br>Open $%{customdata:,.2f}<extra></extra>" }],
        { xaxis: short ? { type: "category", linecolor: css("line") } : { gridcolor: css("line") }, yaxis: { tickprefix: "$", gridcolor: css("line") } });
        addCagrRow(el, priceCagrSpans(px));
      },
    }));
  } else left.append(h("div", { class: "empty" }, "Prices appear once loaded: uv run terminal prices ", D.ticker));

  const s = snapshotNow();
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
    right.append(h("div", { class: "card" }, h("h3", {}, `Metrics${adjItems().length ? ` (${adjNote()})` : ""}`),
      h("p", { class: "sub" }, `As of ${s.date}; fundamentals from ${s.basis_quarter} (filed ${s.basis_filed}).`),
      h("table", {}, h("tbody", {}, rows.map(([k, v]) => h("tr", {}, h("td", {}, k), h("td", { class: "n" }, v)))))));
  }
}

// ---- financials ------------------------------------------------------------------------
function finCard(metric, title, color) {
  return chartCard({
    id: `fin:${metric}`, title,
    draw: (el, rng) => {
      const rows = series(metric, state.v, rng);
      if (!rows.length) { el.replaceChildren(h("div", { class: "empty" }, "Not reported")); return; }
      barWithGrowth(el, rows, metric, color, title.split(" (")[0]);
    },
  });
}
// Toggle cards (like Qualtrim's FCF chart): one card, several views; "& SBC" puts SBC
// bars right next to the metric. The choice is kept for the session, not in the URL.
const TOGGLES = {
  "@fcf": { title: "Free cash flow", modes: [
    ["fcf", "FCF", ["fcf"]], ["fcf_ps", "FCF per share", ["fcf_per_share"]], ["fcf_sbc", "FCF & SBC", ["fcf", "sbc"]],
    ["adj", "SBC adj. FCF", ["fcf_ex_sbc"]], ["adj_ps", "SBC adj. FCF per share", ["fcf_ex_sbc_per_share"]]] },
  "@owner": { title: "Owner EPS", modes: [
    ["owner", "Owner EPS", ["owner_eps"]], ["owner_sbc", "Owner EPS & SBC", ["owner_eps", "sbc_after_tax_per_share"]],
    ["adj", "SBC adj. owner EPS", ["owner_eps_sbc"]]],
    note: "Owner EPS = diluted EPS minus after-tax one-offs. SBC adj. = minus SBC after tax at the quarter's own effective tax rate as filed (framework Nov 14 definition, SBC part)." },
};
const toggleMode = { "@fcf": "fcf_sbc", "@owner": "owner_sbc" };
function toggleCard(key) {
  const T = TOGGLES[key], mode = T.modes.find((m) => m[0] === toggleMode[key]) || T.modes[0];
  const segEl = h("div", { class: "seg small", style: "flex-wrap:wrap;margin:4px 0 6px" });
  segEl.replaceChildren(...T.modes.map(([id, label]) => h("button", { "aria-pressed": id === mode[0] ? "true" : "false",
    onclick: (e) => { e.stopPropagation(); toggleMode[key] = id; refresh(); } }, label)));
  return chartCard({
    id: `toggle:${key}`, title: T.title, extra: segEl, note: T.note,
    draw: (el, rng) => {
      const metrics = mode[2], rows0 = series(metrics[0], state.v, rng);
      if (!rows0.length) { el.replaceChildren(h("div", { class: "empty" }, "Not reported")); return; }
      if (metrics.length === 1) { barWithGrowth(el, rows0, metrics[0], "green", mode[1]); return; }
      const [k, unit] = scale(metrics[0]), names = { fcf: "FCF", sbc: "SBC", owner_eps: "Owner EPS", sbc_after_tax_per_share: "SBC after tax / share" };
      plot(el, metrics.map((m, i) => { const rs = series(m, state.v, rng); return { type: "bar", name: names[m] || m, x: rs.map((r) => r.p), y: rs.map((r) => (isNum(r.v) ? r.v / k : null)),
        marker: { color: css(i ? "violet" : "green") }, hovertemplate: `${names[m] || m} %{y:,.3f} ${unit}<extra></extra>` }; }),
      { showlegend: true, barmode: "group", xaxis: CAT(), yaxis: { title: { text: unit }, gridcolor: css("line") } });
      addCagrRow(el, metricCagrSpans(metrics[0])); // the primary metric; the second bar is the SBC comparison
    },
  });
}
function multiCard(title, metrics, kind, pctOf) {
  const palette = ["accent", "orange", "green", "violet", "red"];
  return chartCard({
    id: `multi:${title}`, title,
    draw: (el, rng) => {
      const base = pctOf ? Object.fromEntries(series(pctOf, state.v, rng).map((r) => [r.p, r.v])) : null;
      const traces = Object.entries(metrics).map(([m, name], i) => {
        const rows = series(m, state.v, rng), k = pctOf ? 1 : 1e6;
        const y = rows.map((r) => (!isNum(r.v) ? null : pctOf ? (isNum(base[r.p]) && base[r.p] ? (100 * r.v) / base[r.p] : null) : r.v / k));
        return kind === "line"
          ? { type: "scatter", mode: "lines+markers", x: rows.map((r) => r.p), y, name, line: { color: css(palette[i]) }, hovertemplate: `${name} %{y:,.1f}${pctOf ? "%" : ""}<extra></extra>` }
          : { type: "bar", x: rows.map((r) => r.p), y, name, marker: { color: css(palette[i]) }, hovertemplate: `${name} %{y:,.0f}<extra></extra>` };
      });
      plot(el, traces, { showlegend: true, barmode: "group", xaxis: CAT(),
        yaxis: { ticksuffix: pctOf ? "%" : "", gridcolor: css("line"), title: { text: pctOf ? "" : "$M" } } });
    },
  });
}
// The four filed cost lines stacked, with the total (revenue - operating income, derived) as
// a tick over each bar; the CAGR band is the total's. In 11 quarters of 2015-2019 the filed
// parts do not add up to the derived total (DATA_NOTES), so the tick can sit off the stack.
function costsCard() {
  const parts = [["cost_of_revenue", "Cost of revenue"], ["marketing", "Marketing"], ["tech_dev", "Technology & development"], ["g_and_a", "General & administrative"]];
  const palette = ["accent", "teal", "green", "violet"];
  return chartCard({
    id: "fin:costs", title: "Costs and expenses ($M)",
    draw: (el, rng) => {
      const traces = parts.map(([m, name], i) => {
        const rs = series(m, state.v, rng);
        return { type: "bar", name, x: rs.map((r) => r.p), y: rs.map((r) => (isNum(r.v) ? r.v / 1e6 : null)),
          marker: { color: css(palette[i]) }, hovertemplate: `${name} %{y:,.0f}<extra></extra>` };
      });
      const tot = series("total_costs", state.v, rng);
      traces.push({ type: "scatter", mode: "markers", name: "Total", x: tot.map((r) => r.p), y: tot.map((r) => (isNum(r.v) ? r.v / 1e6 : null)),
        text: tot.map((r) => (isNum(r.yoy) ? `YoY ${fmtPct(r.yoy)}` : "YoY —")),
        marker: { symbol: "line-ew-open", size: 16, color: css("ink"), line: { width: 2, color: css("ink") } }, hovertemplate: "Total %{y:,.0f} · %{text}<extra></extra>" });
      plot(el, traces, { showlegend: true, barmode: "stack", xaxis: CAT(), yaxis: { title: { text: "$M" }, gridcolor: css("line") } });
      addCagrRow(el, metricCagrSpans("total_costs"));
    },
  });
}
function renderFinancials() {
  const root = $("#tab-financials"), panel = adjPanel();
  root.replaceChildren(...(panel ? [panel] : []),
    h("div", { class: "grid" }, FIN.map(([m, t, c]) => (m.startsWith("@") ? toggleCard(m) : finCard(m, t, c))),
    costsCard(),
    multiCard("Cash vs debt ($M)", { cash: "Cash", total_debt: "Total debt" }, "bar"),
    multiCard("Margins (%)", { gross_profit: "Gross", operating_income: "Operating", net_income: "Net", fcf: "FCF" }, "line", "revenue")));
}

// ---- valuation -------------------------------------------------------------------------
// A quartile fence (Tukey "far out": q3 + 3 IQR) catches a whole cluster of outliers (e.g.
// a year of near-zero TTM FCF), where a percentile cap sits inside the cluster. Spiky charts
// go log, so no data is hidden. A peak less than 1.2x the largest value inside the fence
// barely stretches a linear axis, so it stays linear (P/E 10Y: peak 1.10x, linear).
const SPIKE_RATIO = 1.2;
function isSpiky(vals) {
  if (vals.length < 8 || vals.some((v) => v <= 0)) return false; // log needs positive values
  const q1 = vals[Math.floor(vals.length * 0.25)], q3 = vals[Math.floor(vals.length * 0.75)];
  const fence = q3 + 3 * (q3 - q1), peak = vals[vals.length - 1];
  return peak > SPIKE_RATIO * vals.filter((v) => v <= fence).pop();
}
function renderValuation() {
  const root = $("#tab-valuation"); root.replaceChildren();
  const panel = adjPanel();
  if (panel) root.append(panel);
  const vh = valuationHistory();
  if (!vh || !vh.date.length) { root.append(h("div", { class: "empty" }, "Historical multiples need prices.")); return; }
  const dates = vh.date.map(parseD), last = dates[dates.length - 1];
  const windowIdx = (rng) => {
    const start = rangeStart(last, rng === "1D" ? "1M" : rng, dates);
    return dates.map((d, i) => i).filter((i) => dates[i] >= start);
  };
  root.append(h("p", { class: "note" }, `Point in time, ${adjNote()}: each day uses the latest quarter already filed that day. A multiple is blank where its denominator is zero or negative.`));
  const grid = h("div", { class: "grid", style: "margin-top:12px" });
  root.append(grid);
  for (const [k, title] of [["pe_ttm", "P/E (TTM)"], ["p_fcf_ttm", "P/FCF (TTM)"], ["ps_ttm", "P/S (TTM)"], ["ev_ebitda_ttm", "EV/EBITDA (TTM)"]]) {
    // One window read for the sub line and the draw, so the label and the axis agree.
    const valWindow = (rng) => {
      const idx = windowIdx(rng), ys = idx.map((i) => vh[k][i]), vals = ys.filter(isNum).sort((a, b) => a - b);
      return { idx, ys, vals, spiky: isSpiky(vals) };
    };
    grid.append(chartCard({
      id: `val:${k}`, title,
      sub: (rng) => {
        const { ys, vals, spiky } = valWindow(rng);
        const cur = ys.filter(isNum).pop(), med = vals.length ? vals[Math.floor(vals.length / 2)] : null;
        return `current ${fmtX(cur)} · median ${fmtX(med)} over ${rng === "1D" ? "1M" : rng}${spiky ? " · log scale" : ""}`;
      },
      draw: (el, rng) => {
        const { idx, ys, vals, spiky } = valWindow(rng);
        const med = vals.length ? vals[Math.floor(vals.length / 2)] : null;
        const lay = { yaxis: { ticksuffix: "x", gridcolor: css("line") }, shapes: [] };
        if (spiky) {
          // 1-2-5 multiples read well on a log axis; explicit ticks have no minor labels.
          const ticks = [];
          for (let e = Math.floor(Math.log10(vals[0])); e <= Math.ceil(Math.log10(vals[vals.length - 1])); e++) {
            for (const m of [1, 2, 5]) ticks.push(m * 10 ** e);
          }
          if (ticks.length < 2) { ticks.length = 0; ticks.push(vals[0], vals[vals.length - 1]); }
          lay.yaxis.type = "log";
          lay.yaxis.tickmode = "array";
          lay.yaxis.ticksuffix = "";
          lay.yaxis.tickvals = ticks;
          lay.yaxis.ticktext = ticks.map((v) => `${v.toLocaleString("en-US")}x`);
        }
        if (isNum(med)) lay.shapes.push({ type: "line", xref: "paper", x0: 0, x1: 1, y0: med, y1: med, line: { dash: "dot", color: css("grey") } });
        plot(el, [{ type: "scatter", mode: "lines", x: idx.map((i) => dates[i]), y: ys, line: { color: css("accent") },
          customdata: idx.map((i) => vh.basis[i]), hovertemplate: "%{y:.1f}x · basis %{customdata}<extra></extra>" }], lay);
      },
    }));
  }
  grid.append(chartCard({
    id: "val:spread", title: "SBC-adjusted FCF yield vs 10-year Treasury (%)", tall: true, style: "grid-column:1/-1",
    draw: (el, rng) => {
      const idx = windowIdx(rng);
      plot(el, [
        { type: "scatter", mode: "lines", name: "SBC-adj FCF yield", x: idx.map((i) => dates[i]), y: idx.map((i) => (isNum(vh.sbc_adj_fcf_yield[i]) ? vh.sbc_adj_fcf_yield[i] * 100 : null)), line: { color: css("green") } },
        { type: "scatter", mode: "lines", name: "10-year Treasury", x: idx.map((i) => dates[i]), y: idx.map((i) => (isNum(vh.treasury_10y[i]) ? vh.treasury_10y[i] * 100 : null)), line: { color: css("grey") } },
      ], { showlegend: true, yaxis: { ticksuffix: "%", gridcolor: css("line") } });
    },
  }));
}

// ---- framework ---------------------------------------------------------------------------
const table = (heads, rows, numeric = []) => h("table", {}, h("thead", {}, h("tr", {}, heads.map((x, i) => h("th", { class: numeric.includes(i) ? "n" : "" }, x)))),
  h("tbody", {}, rows.map((r) => h("tr", {}, r.map((c, i) => h("td", { class: numeric.includes(i) ? "n" : "" }, c))))));
const pill = (s) => h("span", { class: `pill ${String(s).split(" ")[0]}` }, s);

// Does the business pass the rules? A scorecard row, then one card per rule set. Numbers and
// status on screen; how each is computed in hovers and closed sections. Sections of the
// decision layer (tripwires, premises, decision log) show only once they have entries.
const GATE_TEXT = { pass: "pass", fail: "fail", report: "no limit", "n/a": "n/a" };
function renderFramework() {
  const root = $("#tab-framework"), F = D.framework; root.replaceChildren();
  const fmtGate = (g) => (g.id === "liquidity" ? fmtMoney : g.id === "return_on_capital" || g.id.includes("pct") ? (x) => fmtPct(x, 1, false) : (x) => fmtN(x, 2));
  const count = (s) => F.gates.filter((g) => g.status === s).length;
  const fy = F.owner_years.filter((y) => isNum(y.owner_eps)).pop();
  const tr = F.trend, rd = tr.readings;
  const bb4 = F.buybacks.slice(-4), sharesYoy = F.buybacks.at(-1)?.diluted_shares_yoy;
  const spent4 = bb4.length === 4 && bb4.every((b) => isNum(b.dollars)) ? bb4.reduce((a, b) => a + b.dollars, 0) : null;

  // 1. Scorecard.
  const stat = (label, val, sub, cls = "", title = "") => h("div", { class: "tile", title }, h("div", { class: "tlab" }, label),
    h("div", { class: `tval ${cls}` }, val), sub ? h("div", { class: "tsub" }, sub) : null);
  const gateLine = [[count("fail"), "fail"], [count("report"), "no limit"], [count("n/a"), "n/a"]].filter(([k]) => k).map(([k, t]) => `${k} ${t}`).join(" · ");
  root.append(h("div", { class: "tiles" },
    stat("Quality gates", `${count("pass")} / ${F.gates.length} pass`, gateLine, count("fail") ? "down" : "up"),
    stat("Growth trend", tr.decelerating ? "Slowing" : "Steady", rd.length ? `${tr.metric} YoY ${rd[0][1].toFixed(1)}% → ${rd[rd.length - 1][1].toFixed(1)}%` : "",
      tr.status === "met" ? "down" : "", `Tripwire A: ${tr.quarters} straight decelerations totalling ≥ ${tr.threshold} points${isNum(tr.total_points) ? ` (here ${tr.total_points.toFixed(1)})` : ""}: ${tr.status}`),
    fy ? stat(`Owner EPS FY${fy.year}`, `$${fmtN(fy.owner_eps)}`, isNum(fy.owner_eps_sbc) ? `$${fmtN(fy.owner_eps_sbc)} after SBC` : "") : null,
    stat("Buybacks, last 4 quarters", isNum(spent4) ? fmtMoney(spent4) : "—", isNum(sharesYoy) ? `diluted shares ${fmtPct(sharesYoy)} YoY` : "")));

  const grid = h("div", { class: "grid", style: "margin-top:16px" }); root.append(grid);
  // 2. Quality gates: one line each; the basis is the row's hover.
  grid.append(h("div", { class: "card" }, h("h3", {}, "Quality gates"),
    h("table", {}, h("tbody", {}, F.gates.map((g) => {
      const f = fmtGate(g);
      return h("tr", { title: g.basis + (g.detail ? `; ${g.detail}` : "") },
        h("td", {}, h("span", { class: `pill ${g.status}` }, GATE_TEXT[g.status] ?? g.status)), h("td", {}, g.label),
        h("td", { class: "n" }, isNum(g.value) ? f(g.value) : "—"), h("td", { class: "n" }, isNum(g.threshold) ? `${g.comparison} ${f(g.threshold)}` : ""));
    })))));

  // 3. Owner EPS: the bridge for one fiscal year; the recent quarters (tax rate, status,
  // source) in a closed section.
  const qRows = F.owner_years.flatMap((y) => y.quarters.map((q) => [q.fiscal_period, fmtN(q.eps, 3), q.one_offs ? (q.one_offs > 0 ? "−" : "+") + fmtN(Math.abs(q.one_offs), 3) : "",
    h("b", {}, fmtN(q.owner_eps, 3)), isNum(q.tax_rate) ? fmtPct(q.tax_rate, 1, false) : "—", isNum(q.sbc_after_tax_ps) ? `−${fmtN(q.sbc_after_tax_ps, 3)}` : "—",
    h("b", {}, isNum(q.owner_eps_sbc) ? fmtN(q.owner_eps_sbc, 3) : "—"), pill(q.status), q.status === "est" ? q.source : ""]));
  // The bridge is the definition: reported EPS, minus one-offs, = owner EPS, minus stock pay
  // after tax, = owner EPS after SBC. One fiscal year at a time (the card's selector), from the
  // same annual series as the Financials owner-EPS chart, which has the history.
  const yr = (m) => Object.fromEntries(series(m, "annual", "All").filter((r) => isNum(r.v)).map((r) => [r.p, r.v]));
  const [rep, own, ownSbc] = ["eps_diluted", "owner_eps", "owner_eps_sbc"].map(yr);
  const years = Object.keys(own).filter((p) => p in rep && p in ownSbc).sort().map((p) => `FY${p.slice(0, 4)}`);
  if (years.length) grid.append(chartCard({
    id: "fw:owner", title: (rng) => `Owner EPS ${rng}`, ranges: years.slice().reverse(), def: years[years.length - 1],
    sub: "What a shareholder actually earns per share",
    after: h("details", { class: "details" }, h("summary", {}, "Quarters"),
      h("div", { class: "scroll" }, table(["Period", "EPS", "One-offs", "Owner EPS", "Tax rate", "SBC after tax / sh", "After SBC", "Status", "Source"], qRows, [1, 2, 3, 4, 5, 6]))),
    draw: (el, rng) => {
      const p = `${rng.slice(2)}FY`, e = rep[p], o = own[p], s = ownSbc[p];
      plot(el, [{ type: "waterfall", orientation: "v", measure: ["absolute", "relative", "total", "relative", "total"],
        x: ["Reported<br>EPS", "One-offs", "Owner<br>EPS", "Stock pay<br>(after tax)", "Owner EPS<br>after SBC"], y: [e, o - e, 0, s - o, 0],
        text: [e, o - e, o, s - o, s].map((v, i) => (i % 2 ? `${v >= 0 ? "+" : "−"}$${fmtN(Math.abs(v))}` : `$${fmtN(v)}`)), textposition: "outside",
        connector: { line: { color: css("line") } }, increasing: { marker: { color: css("green") } }, decreasing: { marker: { color: css("red") } },
        totals: { marker: { color: css("accent") } }, hovertemplate: "%{text}<extra></extra>" }],
      { xaxis: { type: "category", tickangle: 0, automargin: true }, yaxis: { tickprefix: "$", gridcolor: css("line") } });
    },
  }));

  // 4. Buybacks: the chart; the quarter table closed under it.
  const bb = F.buybacks.slice(-12);
  grid.append(chartCard({
    id: "fw:buybacks", title: "Buybacks: price paid vs share price", def: "5Y", style: "grid-column:1/-1",
    after: h("details", { class: "details" }, h("summary", {}, "Quarters"),
      h("div", { class: "scroll" }, table(["Quarter", "Spent", "Shares (M)", "Avg price", "% of FCF", "% of clean FCF", "Diluted shares YoY"],
        bb.slice().reverse().map((b) => [b.period, fmtMoney(b.dollars), fmtN(isNum(b.shares_repurchased) ? b.shares_repurchased / 1e6 : null, 1),
          isNum(b.avg_price) ? `$${fmtN(b.avg_price)}` : "—", fmtPct(b.pct_fcf, 0, false), fmtPct(b.pct_fcf_clean, 0, false), fmtPct(b.diluted_shares_yoy)]), [1, 2, 3, 4, 5, 6]))),
    // Did they buy cheap? One axis, $ per share: the share price, and each quarter's average
    // price paid as a dot at the quarter's middle, sized by the dollars spent. Amounts by
    // quarter are on Financials; this card is about the price.
    draw: (el, rng) => {
      const px = windowPts(prices().map((p) => [p[0], p[1]]), rng), from = px.length ? px[0][0] : null;
      const end = Object.fromEntries(series("buybacks", "quarterly", "All").map((r) => [r.p, r.end]));
      const pts = F.buybacks.filter((b) => isNum(b.dollars) && b.dollars > 0 && isNum(b.avg_price) && end[b.period])
        .map((b) => ({ ...b, mid: new Date(parseD(end[b.period]).getTime() - 45 * 864e5) })).filter((b) => !from || b.mid >= from);
      const big = Math.max(...pts.map((b) => b.dollars), 1);
      plot(el, [
        { type: "scatter", mode: "lines", name: "Share price", x: px.map((p) => p[0]), y: px.map((p) => p[1]), line: { color: css("grey"), width: 1.5 }, hovertemplate: "Price $%{y:,.2f}<extra></extra>" },
        { type: "scatter", mode: "markers", name: "Average price paid (size = $ spent)", x: pts.map((b) => b.mid), y: pts.map((b) => b.avg_price),
          marker: { size: pts.map((b) => 8 + 26 * Math.sqrt(b.dollars / big)), color: css("violet"), opacity: 0.85, line: { width: 1, color: css("panel") } },
          text: pts.map((b) => `${b.period}: paid $${fmtN(b.avg_price)} · spent ${fmtMoney(b.dollars)} · ${fmtN(isNum(b.shares_repurchased) ? b.shares_repurchased / 1e6 : null, 1)}M shares`),
          hovertemplate: "%{text}<extra></extra>" },
      ], { showlegend: true, yaxis: { tickprefix: "$", gridcolor: css("line") } });
    },
  }));

  // 5. Decision-layer sections, only with entries.
  if (F.tripwires.length) grid.append(h("div", { class: "card" }, h("h3", {}, "Tripwires"),
    table(["", "Tripwire", "Reading", "Rule", "Period", "Next read"], F.tripwires.map((r) => [pill(r.status), r.text, fmtN(r.reading), `${r.metric} ${r.comparison} ${r.threshold}`, r.period || "—", r.next_read || "—"]), [2])));
  if (F.premises.length) grid.append(h("div", { class: "card" }, h("h3", {}, "Premises"),
    h("ul", {}, F.premises.map((p) => h("li", {}, h("b", {}, p.id), ` [${p.status}]: ${p.text}`,
      p.contradiction.length ? h("span", { class: "warn" }, ` ⚠ contradicted by ${p.contradiction.join(", ")}`) : "")))));
  if (F.decisions.length) grid.append(h("div", { class: "card" }, h("h3", {}, "Decision log"),
    table(["Date", "Decision", "Price", "Since", "Reason"], F.decisions.map((d) => [d.date, d.decision, isNum(d.price) ? `$${fmtN(d.price)}` : "—",
      h("span", { class: cls(d.since), title: "latest close vs the decision price" }, fmtPct(d.since)),
      [d.reason, d.buy_zone ? h("div", { class: "note" }, `Buy zone then: ${d.buy_zone}`) : "", d.wrong_if ? h("div", { class: "note" }, `Caution wrong if: ${d.wrong_if}`) : ""]]), [2, 3])));

  // 6. Data notes, closed.
  if (F.not_verified.length || F.manual_kpis.length) root.append(h("details", { class: "details", style: "margin-top:16px" },
    h("summary", {}, `Data notes: ${F.not_verified.length} not verified, ${F.manual_kpis.length} manual KPIs`),
    h("div", { class: "grid", style: "margin-top:12px" },
      F.not_verified.length ? h("div", { class: "card" }, h("h3", {}, "Not verified"),
        h("div", { class: "scroll" }, table(["Kind", "Item", "Value", "How to settle"], F.not_verified.map((x) => [pill(x.kind), x.item, x.value, x.settle])))) : null,
      F.manual_kpis.length ? h("div", { class: "card" }, h("h3", {}, "Manual KPIs"),
        h("div", { class: "scroll" }, table(["Metric", "Period", "Value", "Unit", "Status", "Source", "Date"], F.manual_kpis.map((k) => [k.metric, k.period, fmtN(k.value, 2), k.unit, pill(k.status), `[${k.source_class}] ${k.source}`, k.source_date]), [2]))) : null)));
}

// ---- scenarios: what return can I expect if I buy today? -------------------------------------
// One question: buy at today's close, sell in N years at an exit P/E on that year's owner EPS.
// Return per year = (exit P/E x year-N EPS / price)^(1/N) - 1, the engine's IRR formula, used by
// the case tiles and the calculator alike. Bear / base / bull come from scenarios.yaml; "Your
// scenario" is the visitor's own inputs (kept for the session only), shown as a fourth tile.
const myCase = {};
function renderScenarios() {
  const root = $("#tab-scenarios"), V = D.scenarios; root.replaceChildren();
  if (!V) { root.append(h("div", { class: "empty" }, `No companies/${D.ticker}/scenarios.yaml yet.`)); return; }
  const n = V.horizon, TD = V.today, tr = V.rules.target_return;
  const price = TD ? TD.price : V.entry_price, asOf = TD ? TD.date : V.as_of;
  const annual = (p, m, eps, yrs = n) => (isNum(p) && isNum(m) && isNum(eps) && p > 0 && eps > 0 ? Math.pow((m * eps) / p, 1 / yrs) - 1 : null);
  const tone = (r) => (!isNum(r) ? "" : r >= tr ? "up" : r < 0 ? "down" : "");
  const cases = V.scenarios.filter((s) => isNum(s.fy_end_owner_eps) && isNum(s.applied_multiple)).map((s) => {
    const g = isNum(V.eps0) && V.eps0 > 0 && s.fy_end_owner_eps > 0 ? Math.pow(s.fy_end_owner_eps / V.eps0, 1 / n) - 1 : null;
    return { label: s.label, eps: s.fy_end_owner_eps, m: s.applied_multiple, g, r: annual(price, s.applied_multiple, s.fy_end_owner_eps) };
  });
  const base = cases.find((c) => /base/i.test(c.label)) || cases[Math.floor(cases.length / 2)];

  // Your scenario: starts from the base case until edited.
  const mine = {
    price: myCase.price ?? price, years: myCase.years ?? n, eps0: myCase.eps0 ?? V.eps0,
    growth: myCase.growth ?? (base ? base.g : null) ?? 0.1, pe: myCase.pe ?? (base ? base.m : 20), target: myCase.target ?? tr,
  };
  const myEps = isNum(mine.eps0) ? mine.eps0 * Math.pow(1 + mine.growth, mine.years) : null;
  const myP5 = isNum(myEps) ? myEps * mine.pe : null, myR = annual(mine.price, mine.pe, myEps, mine.years);
  const maxPrice = isNum(myP5) ? myP5 / Math.pow(1 + mine.target, mine.years) : null;

  const tile = (label, r, g, m, extra, cls = "tile") => h("div", { class: cls },
    h("div", { class: "tlab" }, label),
    h("div", { class: `tval ${tone(r)}` }, isNum(r) ? `${fmtPct(r)} / yr` : "—"),
    h("div", { class: "tsub" }, `EPS growth ${isNum(g) ? fmtPct(g, 1, false) : "—"} / yr`),
    h("div", { class: "tsub" }, `Exit P/E ${m}x`), extra);
  // The heading's price and horizon hold for the case tiles; say so on yours when it differs.
  const myOwn = mine.price !== price || mine.years !== n ? h("div", { class: "tsub" }, `Bought at $${fmtN(mine.price)}, ${mine.years} years`) : null;
  root.append(h("div", { class: "card" }, h("h3", {}, `If you buy at $${fmtN(price)} (${asOf}) and hold ${n} years`),
    h("div", { class: "tiles" }, ...cases.map((c) => tile(c.label, c.r, c.g, c.m)),
      tile("Your scenario", myR, mine.growth, mine.pe, myOwn, "tile mine"))));

  const field = (label, key, val, step, pct) => h("label", { class: "field" }, h("span", {}, label),
    h("input", { type: "number", step, value: isNum(val) ? +(pct ? val * 100 : val).toFixed(2) : "",
      onchange: (e) => { const v = e.target.value === "" ? null : Number(e.target.value); if (v === null) delete myCase[key]; else myCase[key] = pct ? v / 100 : v; refresh(); } }));
  const out = (label, val, cls = "") => h("div", { class: "tile" }, h("div", { class: "tlab" }, label), h("div", { class: `tval ${cls}` }, val));
  root.append(h("div", { class: "card", style: "margin-top:16px" }, h("h3", {}, "Your scenario"),
    h("div", { class: "fields" },
      field("Buy price ($)", "price", mine.price, "0.01"), field("Years", "years", mine.years, "1"),
      field(`Owner EPS now ($, FY${V.base_year})`, "eps0", mine.eps0, "0.01"), field("EPS growth (% / yr)", "growth", mine.growth, "0.5", true),
      field("Exit P/E (x)", "pe", mine.pe, "0.5"), field("Target return (% / yr)", "target", mine.target, "0.5", true),
      Object.keys(myCase).length ? h("button", { class: "search", style: "width:auto;cursor:pointer;align-self:end", onclick: () => { Object.keys(myCase).forEach((k) => delete myCase[k]); refresh(); } }, "Reset") : null),
    h("div", { class: "tiles", style: "margin-top:12px" },
      out(`EPS in ${mine.years} years`, isNum(myEps) ? `$${fmtN(myEps)}` : "—"),
      out("Price then", isNum(myP5) ? `$${fmtN(myP5)}` : "—"),
      out(`Max price for ${fmtPct(mine.target, 0, false)}`, isNum(maxPrice) ? `$${fmtN(maxPrice)}` : "—", isNum(maxPrice) && maxPrice >= mine.price ? "up" : "down"))));

  root.append(scenarioDetails(V, price, annual));
}
// 4. Everything else, collapsed: the framework's breakdowns and screens, at today's price.
function scenarioDetails(V, price, annual) {
  const n = V.horizon, TD = V.today, tr = V.rules.target_return, tsy = V.treasury, mults = V.rules.exit_multiples;
  const pv = (x, r) => x / Math.pow(1 + r, n);
  const grid = h("div", { class: "grid", style: "margin-top:12px" });
  const box = h("details", { class: "details", style: "margin-top:16px" },
    h("summary", {}, "Details: return breakdown, valuation gate, price lines, exit-multiple grids, stress cases"), grid);
  // Charts drawn while closed have no width; resize them when the section opens.
  box.addEventListener("toggle", () => { if (box.open) box.querySelectorAll(".js-plotly-plot").forEach((p) => Plotly.Plots.resize(p)); });
  if (TD) {
    grid.append(h("div", { class: "card" }, h("h3", {}, "Return breakdown"),
      table(["Case", "EPS growth / yr", "P/E today → exit", "P/E effect / yr", "Dividend", "Total / yr"], TD.scenarios.map((r) => [h("b", {}, r.label), fmtPct(r.eps_growth),
        isNum(r.current_multiple) ? `${fmtX(r.current_multiple)} → ${r.exit_multiple}x` : "—", fmtPct(r.multiple_effect), fmtPct(r.dividend_yield, 1, false), h("b", {}, fmtPct(r.total))]), [1, 3, 4, 5])));
    const G = TD.gate;
    grid.append(h("div", { class: "card" }, h("h3", {}, "Valuation gate"), h("p", { class: "sub" }, pill(G.status), ` ${G.detail}`),
      G.rows ? table(["", "Test", "Value", "Rule"], G.rows.map((r) => [pill(r.ok ? "pass" : "fail"), r.label, isNum(r.value) ? (r.id === "peg" ? fmtN(r.value, 2) : fmtX(r.value)) : "—", r.detail]), [2]) : ""));
  }
  const base = V.scenarios.find((s) => s.id === "base");
  if (base && isNum(base.fy_end_owner_eps)) {
    const e5 = base.fy_end_owner_eps;
    grid.append(h("div", { class: "card" }, h("h3", {}, "Price lines (base case)"),
      table(["Exit P/E", `${(tr * 100).toFixed(0)}% entry`, "Trim (Treasury + 3)", "Sell most (Treasury)"],
        V.rules.line_multiples.map((m) => [`${m}x`, `$${fmtN(pv(m * e5, tr))}`,
          isNum(tsy) ? `$${fmtN(pv(m * e5, tsy + V.rules.trim_spread))}` : "—", isNum(tsy) ? `$${fmtN(pv(m * e5, tsy))}` : "—"]), [1, 2, 3])));
  }
  grid.append(chartCard({
    id: "sc:irr", title: `Return / yr by exit P/E, from $${fmtN(price)}`, ranges: [], style: "grid-column:1/-1",
    draw: (el) => {
      const z = V.scenarios.map((s) => mults.map((m) => { const r = annual(price, m, s.fy_end_owner_eps); return isNum(r) ? r * 100 : null; }));
      plot(el, [{ type: "heatmap", x: mults.map((m) => `${m}x`), y: V.scenarios.map((s) => `${s.label} ($${fmtN(s.fy_end_owner_eps)})`), z,
        colorscale: [[0, css("red")], [0.5, css("panel")], [1, css("green")]], zmid: tr * 100,
        text: z.map((r) => r.map((v) => (isNum(v) ? `${v.toFixed(1)}%` : "—"))), texttemplate: "%{text}",
        hovertemplate: "%{y} at %{x}: %{text}<extra></extra>", showscale: false }],
      { margin: { l: 120, r: 16, t: 28, b: 8 }, hovermode: "closest", xaxis: { side: "top" } });
    },
  }));
  const SG = V.sensitivity;
  if (SG) grid.append(chartCard({
    id: "sc:sens", title: `Grid: EPS growth × exit P/E (return / yr from $${fmtN(SG.entry_price)})`, ranges: [], style: "grid-column:1/-1",
    draw: (el) => {
      const z = SG.irr.map((r) => r.map((v) => (isNum(v) ? v * 100 : null)));
      plot(el, [{ type: "heatmap", x: SG.multiples.map((m) => `${m}x`), y: SG.growth.map((g) => `${(g * 100).toFixed(0)}% / yr`), z,
        colorscale: [[0, css("red")], [0.5, css("panel")], [1, css("green")]], zmid: SG.target * 100, showscale: false,
        text: z.map((r) => r.map((v) => (isNum(v) ? `${v.toFixed(1)}%` : "—"))), texttemplate: "%{text}", hovertemplate: "growth %{y}, exit %{x}: %{text}<extra></extra>" }],
      { margin: { l: 80, r: 16, t: 28, b: 8 }, hovermode: "closest", xaxis: { side: "top" } });
    },
  }));
  const sm = V.stress.length ? Object.keys(V.stress[0].irr) : [];
  if (sm.length) grid.append(h("div", { class: "card" }, h("h3", {}, "Stress cases"),
    table(["Case", `FY${V.end_year} EPS`, ...sm.map((m) => `${m}x`)], V.stress.map((s) =>
      [s.label, fmtN(s.fy_end_owner_eps), ...sm.map((m) => fmtPct(annual(price, Number(m), s.fy_end_owner_eps)))]), [1, 2, 3])));
  const withPath = V.scenarios.filter((s) => s.path);
  if (withPath.length) grid.append(chartCard({
    id: "sc:path", title: "Projected owner EPS (driver scenarios)", ranges: [], style: "grid-column:1/-1",
    draw: (el) => plot(el, withPath.map((s, i) => ({ type: "scatter", mode: "lines+markers", name: s.label,
      x: s.path.map((p) => `FY${V.base_year + p.year}`), y: s.path.map((p) => p.owner_eps),
      line: { color: css(["red", "accent", "green"][i % 3]) } })),
    { showlegend: true, yaxis: { tickprefix: "$", gridcolor: css("line") }, xaxis: CAT() }),
  }));
  return box;
}

// ---- technicals (framework 7.3): timing inside the fundamental zone -------------------------
// Every number comes from the engine (metrics/technicals.py); this only windows and draws.
// Window by the draw's own rng: the dialog reuses this spec across a range change without
// rebuilding the tab, so no chart values may be captured for one range.
function techWindow(T, rng) {
  const R = T.ranges[rng], S = T.series, i0 = S.date.findIndex((d) => d > R.start);
  const idx = [...S.date.keys()].slice(i0 < 0 ? 0 : i0);
  return { R, idx, x: idx.map((i) => S.date[i]), col: (k) => idx.map((i) => S[k][i]) };
}
function techPriceTraces(T, R, x, col, rng) {
  const traces = [];
  traces.push(rng === "5Y" || rng === "3Y"
    ? { type: "scatter", mode: "lines", name: "Close", x, y: col("close"), line: { color: css("ink"), width: 1.4 }, hovertemplate: "$%{y:.2f}<extra>close</extra>" }
    : { type: "candlestick", name: "OHLC", x, open: col("open"), high: col("high"), low: col("low"), close: col("close"),
      increasing: { line: { color: css("green") } }, decreasing: { line: { color: css("red") } } });
  const maC = { 20: "accent", 50: "orange", 100: "grey", 200: "red" };
  for (const n of T.config.moving_averages) traces.push({ type: "scatter", mode: "lines", name: `${n}-day`, x, y: col(`ma${n}`), line: { color: css(maC[n] || "grey"), width: 1.2, dash: n >= 100 ? "dot" : "solid" }, hovertemplate: `${n}d $%{y:.2f}<extra></extra>` });
  traces.push({ type: "bar", name: "Volume", x, y: col("volume").map((v) => (isNum(v) ? v / 1e6 : null)), yaxis: "y2", marker: { color: css("grey"), opacity: 0.45 }, hovertemplate: "%{y:.1f}M sh<extra></extra>" });
  if (R.profile) traces.push({ type: "bar", orientation: "h", name: "Volume by price", xaxis: "x2", yaxis: "y",
    y: R.profile.bins.map((b) => (b.low + b.high) / 2), x: R.profile.bins.map((b) => b.volume / 1e6), width: R.profile.bins.map((b) => (b.high - b.low) * 0.9),
    marker: { color: R.profile.bins.map((b) => (b.low === R.profile.poc.low ? css("orange") : css("accent"))), opacity: 0.35 }, hovertemplate: "$%{y:.2f}: %{x:.0f}M sh<extra></extra>" });
  return traces;
}
function techPriceShapes(T, R, col) {
  const Z = T.zone, top = Z.top, zlo = Math.min(...Z.entries.map((e) => e.price).concat(Z.tranches.map((t) => t.price)));
  const shapes = [], ann = [];
  if (isNum(top)) {
    shapes.push({ type: "rect", xref: "paper", x0: 0, x1: 0.86, y0: Math.min(zlo, R.low), y1: top, yref: "y", fillcolor: css("green"), opacity: 0.08, line: { width: 0 } });
    for (const e of Z.entries) { shapes.push({ type: "line", xref: "paper", x0: 0, x1: 0.86, y0: e.price, y1: e.price, line: { color: css("green"), dash: "dash", width: 1 } });
      ann.push({ text: `15% @ ${e.multiple}x $${fmtN(e.price)}`, xref: "paper", x: 0.86, y: e.price, xanchor: "right", yanchor: "bottom", showarrow: false, font: { size: 10, color: css("green") } }); }
  }
  for (const l of R.levels) shapes.push({ type: "line", xref: "paper", x0: 0, x1: 0.86, y0: l.price, y1: l.price, line: { color: css(l.kind === "support" ? "green" : "red"), width: Math.min(4, 0.5 + l.touches * 0.6) }, opacity: 0.6 });
  const ys = col("low").concat(col("high")).filter(isNum);
  return { shapes, ann, yr: [Math.min(...ys, isNum(top) ? Math.min(top, zlo) : Infinity) * 0.97, Math.max(...ys) * 1.02] };
}
function drawTechPrice(el, rng) {
  const T = D.technicals, { R, x, col } = techWindow(T, rng), { shapes, ann, yr } = techPriceShapes(T, R, col);
  plot(el, techPriceTraces(T, R, x, col, rng), { showlegend: true, hovermode: "x", shapes, annotations: ann,
    xaxis: { domain: [0, 0.86], rangeslider: { visible: false }, gridcolor: css("line") },
    xaxis2: { domain: [0.87, 1], showgrid: false, showticklabels: false, zeroline: false },
    yaxis: { domain: [0.24, 1], tickprefix: "$", gridcolor: css("line"), range: yr },
    yaxis2: { domain: [0, 0.18], ticksuffix: "M", gridcolor: css("line") }, legend: { orientation: "h", y: -0.08 } });
}
const band = (y, c) => ({ type: "line", xref: "paper", x0: 0, x1: 1, y0: y, y1: y, line: { color: css(c), dash: "dot", width: 1 } });
function renderTechnicals() {
  const root = $("#tab-technicals"), T = D.technicals; root.replaceChildren();
  if (!T) { root.append(h("div", { class: "empty" }, D.prices.length ? "Re-export with this version to see the technical map." : "The technical map is built from daily prices, which a publishable export (--no-prices) leaves out.")); return; }
  const rng = state.tr, R = T.ranges[rng], Z = T.zone;
  const segEl = h("div", { class: "seg small" }); seg(segEl, Object.fromEntries(TECH_RANGES.map((r) => [r, r])), "tr", "Range");
  root.append(h("p", { class: "note warn" }, T.statement), h("div", { class: "row", style: "margin:8px 0" }, segEl,
    h("span", { class: "note" }, `Daily bars to ${T.as_of}, split-adjusted (prices ÷, volume × the company.yaml ratios). All values [derived]. Settings in config/framework.yaml → technicals.`)));
  // The tab's Range seg and the expanded dialog share state.tr, so changing either changes both.
  const techRange = { get: () => state.tr, set: (r) => { state.tr = r; save(); } };
  const top = Z.top;
  const lastClose = T.close, fmt$ = (v) => (isNum(v) ? `$${fmtN(v)}` : "—");

  // state card
  const grid = h("div", { class: "grid" }); root.append(grid);
  const tr = T.trend.map((t) => [t.horizon, `${t.ma}-day`, isNum(t.value) ? fmt$(t.value) : "—", fmtPct(t.close_vs_ma), isNum(t.slope) ? `${fmtPct(t.slope)} over ${t.slope_sessions} sessions` : "—",
    t.state ? h("span", { class: `pill ${t.state === "up" ? "pass" : t.state === "down" ? "fail" : "flag"}` }, t.state) : "not enough data"]);
  const zoneTxt = isNum(top) ? `Zone top ${fmt$(top)}: the last close ${fmt$(lastClose)} is ${lastClose <= top ? "inside the zone" : `${fmtPct(top / lastClose - 1)} away`}.` : "No buy zone: needs a base case in scenarios.yaml or a buy tranche price gate in thesis.yaml.";
  grid.append(h("div", { class: "card" }, h("h3", {}, "Trend and momentum"),
    table(["Horizon", "Average", "Value", "Close vs avg", "Slope", "State"], tr, [2, 3, 4]),
    h("p", { class: "sub" }, `50/200-day: ${T.cross_50_200 ? `${T.cross_50_200.kind} cross on ${T.cross_50_200.date}` : "no cross in the data"}. `,
      `RSI(${T.config.rsi}) ${fmtN(T.rsi, 1)}${T.rsi >= 70 ? " (overbought ≥ 70)" : T.rsi <= 30 ? " (oversold ≤ 30)" : ""}. `,
      `MACD ${fmtN(T.macd.line, 2)} vs signal ${fmtN(T.macd.signal, 2)} (${T.macd.hist >= 0 ? "above" : "below"}). `,
      `ATR(${T.config.atr}) ${fmt$(T.atr)} = ${fmtPct(T.atr_pct, 1, false)} of price.`)));
  const zr = T.zone_reach;
  grid.append(h("div", { class: "card" }, h("h3", {}, "Buy zone (set by fundamentals)"),
    h("p", { class: "sub" }, zoneTxt, " ", Z.expired ? h("span", { class: "warn" }, `⚠ Expired: an earnings release was filed ${Z.expired}, after the scenarios' as-of ${Z.as_of}. Re-derive the zone.`) : Z.as_of ? `From scenarios.yaml as of ${Z.as_of}; expires at the next earnings release.` : ""),
    table(["Line", "Price", "vs last close"], [...Z.entries.map((e) => [e.label, fmt$(e.price), fmtPct(e.price / lastClose - 1)]), ...Z.tranches.map((t) => [`Tranche ${t.id} price gate`, fmt$(t.price), fmtPct(t.price / lastClose - 1)])], [1, 2]),
    zr ? h("p", { class: "note" }, `Last ${T.config.zone_lookback_days} days: the low reached the zone top on ${zr.hits} of ${zr.sessions} sessions${zr.hits ? ` (first ${zr.first}, last ${zr.last})` : ""}; lowest low ${fmt$(zr.low)}.`) : ""));

  // price chart: candles (line for 3Y and 5Y, too many sessions for candles), averages, zone band, levels, volume, volume profile
  grid.append(chartCard({
    id: "tech:price", ranges: TECH_RANGES, range: techRange, style: "grid-column:1/-1", height: "560px",
    title: (r) => { const { R } = techWindow(T, r); return `Price, ${r}: ${fmtPct(R.change)} · range ${fmt$(R.low)} to ${fmt$(R.high)}`; },
    sub: "Green band: buy zone (15% entry prices). Solid lines: support (green) and resistance (red) from clustered swing points; thicker = more touches. Right: volume by price. Click a legend item to hide it.",
    draw: drawTechPrice,
  }));

  // momentum panels
  grid.append(chartCard({
    id: "tech:rsi", title: `RSI (${T.config.rsi}, Wilder)`, ranges: TECH_RANGES, range: techRange,
    sub: "Above 70 overbought, below 30 oversold. Momentum only: it can delay an add, never trigger a sale.",
    draw: (el, r) => { const { x, col } = techWindow(T, r);
      plot(el, [{ type: "scatter", mode: "lines", x, y: col("rsi"), line: { color: css("accent") }, hovertemplate: "RSI %{y:.1f}<extra></extra>" }],
        { yaxis: { range: [0, 100], gridcolor: css("line") }, shapes: [band(70, "red"), band(30, "green")] }); },
  }));
  grid.append(chartCard({
    id: "tech:macd", title: `MACD (${T.config.macd.join(", ")})`, ranges: TECH_RANGES, range: techRange,
    sub: "MACD line, signal line and histogram (MACD − signal).",
    draw: (el, r) => { const { x, col } = techWindow(T, r);
      plot(el, [
        { type: "bar", name: "Histogram", x, y: col("hist"), marker: { color: col("hist").map((v) => css(v >= 0 ? "green" : "red")) }, hovertemplate: "%{y:.2f}<extra>hist</extra>" },
        { type: "scatter", mode: "lines", name: "MACD", x, y: col("macd"), line: { color: css("accent") }, hovertemplate: "%{y:.2f}<extra>MACD</extra>" },
        { type: "scatter", mode: "lines", name: "Signal", x, y: col("signal"), line: { color: css("orange") }, hovertemplate: "%{y:.2f}<extra>signal</extra>" }],
      { showlegend: true, yaxis: { gridcolor: css("line") } }); },
  }));
  grid.append(chartCard({
    id: "tech:atr", title: `ATR (${T.config.atr}, Wilder)`, ranges: TECH_RANGES, range: techRange,
    sub: "Average daily range in dollars: the noise to expect around a level.",
    draw: (el, r) => { const { x, col } = techWindow(T, r);
      plot(el, [{ type: "scatter", mode: "lines", x, y: col("atr"), line: { color: css("grey") }, hovertemplate: "$%{y:.2f}<extra></extra>" }], { yaxis: { tickprefix: "$", gridcolor: css("line") } }); },
  }));

  // tables
  grid.append(h("div", { class: "card", style: "grid-column:1/-1" }, h("h3", {}, `Levels, ${rng}`),
    h("p", { class: "sub" }, `Swing point = the high or low of ${R.pivot_bars} sessions each side; points within ${T.config.level_tolerance_atr} × ATR form one level. Volume node: the level sits in the range's point of control or 70% value area.`),
    R.levels.length ? table(["Level", "Kind", "Touches", "vs last close", "In buy zone", "Evidence"], R.levels.map((l) => [h("b", {}, fmt$(l.price)), l.kind, l.touches, fmtPct(l.price / lastClose - 1), l.in_zone ? pill("pass") : "no", l.evidence]), [0, 2, 3])
      : h("div", { class: "empty" }, "No confirmed swing points in this range.")));
  const er = T.earnings, ab = er.length ? er.reduce((a, e) => a + Math.abs(e.move), 0) / er.length : null;
  grid.append(h("div", { class: "card" }, h("h3", {}, "Earnings reactions"),
    h("p", { class: "sub" }, `Close before the 8-K Item 2.02 filing date → first close after it (catches before-open and after-close releases). Average absolute move ${fmtPct(ab, 1, false)} over ${er.length} releases.`),
    h("div", { class: "scroll" }, table(["Release", "Move", `Next ${T.config.earnings_follow_sessions} sessions`, "Drop recovered"], er.slice().reverse().map((e) => [e.release, h("span", { class: cls(e.move) }, fmtPct(e.move)), fmtPct(e.follow),
      e.move < 0 ? (e.recovered ? `yes, ${e.recovered}` : `not within ${T.config.earnings_recovery_sessions} sessions`) : ""]), [1, 2]))));
  grid.append(h("div", { class: "card" }, h("h3", {}, "Largest drawdowns (closes)"),
    h("p", { class: "sub" }, T.drawdown_1y ? `Last year: ${fmtPct(T.drawdown_1y.depth)} from ${T.drawdown_1y.peak} to ${T.drawdown_1y.trough}${T.drawdown_1y.recovered ? "" : ", not recovered"}.` : ""),
    table(["Peak", "Trough", "Depth", "Recovered"], T.drawdowns.map((d) => [`${d.peak} ($${fmtN(d.peak_close)})`, `${d.trough} ($${fmtN(d.trough_close)})`, h("span", { class: "down" }, fmtPct(d.depth)), d.recovered || "not yet"]), [2])));
  const gs = T.gaps.filter((g) => g.date > R.start || g.filled === null);
  grid.append(h("div", { class: "card", style: "grid-column:1/-1" }, h("h3", {}, `Gaps of ${fmtPct(T.config.gap_min, 0, false)} or more (${rng}, plus any still open)`),
    h("p", { class: "sub" }, "A gap: the session's range does not overlap the prior session's. Filled once price trades back to the prior high (gap up) or prior low (gap down)."),
    gs.length ? h("div", { class: "scroll" }, table(["Date", "Direction", "Size", "Gap edge", "Filled"], gs.slice().reverse().map((g) => [g.date, g.kind, fmtPct(g.size, 1, false), fmt$(g.edge), g.filled || h("b", {}, "open")]), [2, 3])) : h("div", { class: "empty" }, "None.")));
  root.append(h("p", { class: "note" }, "Timing rules inside the zone (what counts as confirmation, how to treat an earnings gap into the zone) are yours to write; none are applied here."));
}

// ---- company (Phase 5): profile, estimates, insiders, news --------------------------------
function renderCompany() {
  const root = $("#tab-company"), C = D.company; root.replaceChildren();
  if (!C) { root.append(h("div", { class: "empty" }, "Re-export with this version to see the company tab.")); return; }
  const P = C.profile, grid = h("div", { class: "grid" }); root.append(grid);
  const man = P.manual || {}, hc = P.headcount, b = P.beta, pio = P.piotroski;
  const kv = (k, v, src) => h("tr", {}, h("th", {}, k), h("td", {}, v ?? "—", src ? h("span", { class: "note" }, `  ${src}`) : ""));
  grid.append(h("div", { class: "card" }, h("h3", {}, "Profile"),
    h("table", {}, h("tbody", {},
      kv("CEO", P.ceo.length ? P.ceo.map((c) => `${c.insider} (${c.role})`).join("; ") : null, "Form 4 titles"),
      kv("Industry", P.industry ? `${P.industry} (SIC ${P.sic})` : null, "EDGAR"),
      kv("Exchange", (P.exchanges || []).join(", ") || null),
      kv("Headcount", hc ? `${fmtN(hc.value, 0)} (${hc.text.match(/^As of ([^,]+, \d{4})/)?.[1] || hc.filed})` : null, hc ? hc.source : "run terminal filings"),
      kv("Beta", isNum(b.value) ? `${b.value.toFixed(2)} vs ${b.benchmark}, ${b.months} months` : `— (${b.reason})`),
      kv("Piotroski", isNum(pio.score) ? `${pio.score} / 9 (FY${pio.year})` : `— (${pio.reason || "no data"})`),
      kv("Website", man.website ? h("a", { href: man.website, target: "_blank", rel: "noopener" }, man.website) : null, man.website ? "[L]" : "company.yaml profile"),
      kv("HQ", P.address || null), kv("Incorporated", P.state_of_incorporation || null), kv("Filer", P.filer_category || null))),
    ...(man.description ? [h("p", { class: "sub" }, man.description)] : [])));
  grid.append(h("div", { class: "card" }, h("h3", {}, `Piotroski F-score, FY${pio.year ?? "—"}`),
    h("p", { class: "sub" }, "Nine tests on the last two fiscal years (Piotroski 2000); reported basis."),
    table(["", "Test", "Detail"], (pio.tests || []).map((t) => [pill(t.pass === null ? "n/a" : t.pass ? "pass" : "fail"), t.test, t.detail]))));

  // estimates
  const E = C.estimates, ecard = h("div", { class: "card", style: "grid-column:1/-1" }, h("h3", {}, "Consensus estimates"));
  grid.append(ecard);
  if (!E.rows.length) ecard.append(h("div", { class: "empty" }, `No snapshots yet. Add dated snapshots to companies/${D.ticker}/estimates.yaml (source and date; consensus is licensed, so the terminal never fetches it).`));
  else {
    ecard.append(h("p", { class: "sub" }, `Latest snapshot ${E.latest_snapshot} (${E.age_days} days old${E.stale ? ", stale" : ""}). `,
      E.forward_pe.map((f) => `Forward P/E ${f.period}: ${fmtX(f.pe)}`).join(" · "),
      E.cut_chains.length ? h("span", { class: "warn" }, ` ⚠ cut chain: ${E.cut_chains.join(", ")} (dead-anchor warning)`) : ""));
    const fmtE = (r, v) => (r.metric === "eps_diluted" ? (isNum(v) ? `$${fmtN(v)}` : "—") : fmtMoney(v));
    ecard.append(h("div", { class: "scroll" }, table(["Metric", "Period", "Mean", "Low", "High", "Analysts", "YoY", "Revision", "Trail"],
      E.rows.map((r) => [r.metric === "eps_diluted" ? "EPS" : r.metric.replace(/_/g, " "), r.period, h("b", {}, fmtE(r, r.mean)), fmtE(r, r.low), fmtE(r, r.high), r.analysts ?? "—",
        fmtPct(r.yoy), r.trail.length > 1 ? h("span", { class: r.cut_chain ? "warn" : "" }, fmtPct(r.revision)) : "—",
        r.trail.map((t) => `${t.date.slice(5)} ${fmtE(r, t.mean)}`).join(" → ")]), [2, 3, 4, 5, 6, 7])));
  }

  // insiders over price
  const I = C.insiders, S = I.summary;
  const om = I.trades.filter((t) => t.code === "P" || t.code === "S");
  const pts = prices(), sz = (v) => Math.max(6, Math.min(28, Math.sqrt(Math.abs(v || 0) / 1e5)));
  grid.append(chartCard({
    id: "co:insider", title: "Insider trades (Form 4)", def: "1Y", ranges: ["1Y", "2Y", "3Y", "5Y", "10Y", "All"],
    style: "grid-column:1/-1",
    sub: `Last ${S.window_days} days, open market: ${S.buys.transactions} buys (${fmtMoney(S.buys.value_usd)}), ${S.sells.transactions} sales by ${S.sells.insiders} insiders (${fmtMoney(S.sells.value_usd)}`
      + (isNum(S.sells.plan_10b5_1_share) ? `, ${fmtPct(S.sells.plan_10b5_1_share, 0, false)} under 10b5-1 plans` : "") + `). Plus ${S.other_lines} award, exercise, tax and gift lines.`,
    note: (pts.length ? "" : "No prices in this export, so trades are shown without the price line. ")
      + "Prices and shares are on today's share basis (split-adjusted). Marker size scales with dollar value. Range is at least 1Y.",
    draw: (el, rng) => {
      const win = windowPts(pts.map((p) => [p[0], p[1]]), ["1D", "1W", "1M"].includes(rng) ? "1Y" : rng);
      const from = win.length ? win[0][0] : null;
      const shown = om.filter((t) => !from || parseD(t.date) >= from);
      const mk = (code, name, color) => {
        const xs = shown.filter((t) => t.code === code);
        return { type: "scatter", mode: "markers", name, x: xs.map((t) => t.date), y: xs.map((t) => t.price_adj),
          marker: { color: css(color), size: xs.map((t) => sz(t.value)), opacity: 0.75, line: { width: 0 } },
          text: xs.map((t) => `${t.insider} (${t.role})<br>${fmtN(t.shares_adj, 0)} sh @ $${fmtN(t.price_adj)} = ${fmtMoney(t.value)}${t.plan_10b5_1 ? "<br>10b5-1 plan" : ""}`),
          hovertemplate: "%{x}<br>%{text}<extra></extra>" };
      };
      const traces = [];
      if (win.length) traces.push({ type: "scatter", mode: "lines", name: "Close", x: win.map((p) => iso(p[0])), y: win.map((p) => p[1]), line: { color: css("grey"), width: 1.5 }, hoverinfo: "skip" });
      traces.push(mk("S", "Sales", "red"), mk("P", "Buys", "green"));
      plot(el, traces, { showlegend: true, hovermode: "closest", yaxis: { tickprefix: "$", gridcolor: css("line") } });
    },
    after: h("div", { class: "scroll" }, table(["Insider", "Role", "Sold", "Bought", "Last"],
      S.by_insider.map((b) => [b.insider, b.role, fmtMoney(b.sold_usd), fmtMoney(b.bought_usd), b.last]), [2, 3])),
  }));

  // news
  grid.append(h("div", { class: "card", style: "grid-column:1/-1" }, h("h3", {}, "News"),
    h("p", { class: "sub" }, `The company's own 8-Ks (by item) and anything you add to companies/${D.ticker}/news.yaml. Headlines and links only.`),
    h("div", { class: "scroll" }, table(["Date", "Publisher", "Headline"], C.news.map((n) => [n.date, n.publisher,
      n.url ? h("a", { href: n.url, target: "_blank", rel: "noopener" }, n.title) : n.title])))));
}

// ---- operations (Phase 6): KPIs read from the archived 10-Q / 10-K XBRL ------------------
const REGIONS = [["revenue_ucan", "UCAN", "accent"], ["revenue_emea", "EMEA", "orange"], ["revenue_latam", "LATAM", "green"], ["revenue_apac", "APAC", "grey"]];
function kpiRows(m, rng = "5Y") {
  const rows = (D.kpis || {})[m] || [];
  const yrs = RANGE_YEARS[rng];
  if (!yrs || !rows.length) return rows;
  const last = parseD(rows[rows.length - 1].end);
  const from = new Date(Date.UTC(last.getUTCFullYear() - yrs, last.getUTCMonth(), last.getUTCDate()));
  return rows.filter((r) => parseD(r.end) > from);
}
function renderOperations() {
  const root = $("#tab-operations"); root.replaceChildren();
  const K = D.kpis || {};
  if (!Object.keys(K).length) { root.append(h("div", { class: "empty" }, `No operating KPIs yet: run terminal archive ${D.ticker} to download the filings they come from.`)); return; }
  root.append(h("p", { class: "note" }, "Read from each 10-Q and 10-K's own XBRL (archived locally), not from companyfacts or any aggregator. Hover a bar for the filing it came from. Each chart has its own range."));
  const grid = h("div", { class: "grid", style: "margin-top:12px" }); root.append(grid);
  const B = (v) => (isNum(v) ? v / 1e9 : null);
  const hover = (r) => `${r.fiscal_period}: $%{y:.3f}B<br>${r.basis === "ytd_diff" ? "year-to-date difference" : r.basis}, ${r.accession}${isNum(r.first_value) ? `<br>first reported ${fmtMoney(r.first_value)}` : ""}<extra></extra>`;
  const bars = (m, name, color, rng) => {
    const rs = kpiRows(m, rng);
    return { type: "bar", name, x: rs.map((r) => r.fiscal_period), y: rs.map((r) => B(r.value)), marker: { color: css(color) }, hovertemplate: rs.map(hover) };
  };
  const card = (id, title, sub, build, lay = {}) => {
    grid.append(chartCard({
      id: `op:${id}`, title, sub,
      draw: (el, rng) => plot(el, build(rng), { showlegend: true, xaxis: CAT(), yaxis: { tickprefix: "$", ticksuffix: "B", gridcolor: css("line") }, ...lay }),
    }));
  };
  if (K.revenue_ucan) card("region", "Revenue by region", "Streaming revenue by region, quarterly (stacked).", (rng) => REGIONS.map(([m, n, c]) => bars(m, n, c, rng)), { barmode: "stack" });
  if (K.revenue_ucan) {
    const yoy = (rng) => REGIONS.map(([m, n, c]) => {
      const all = (K[m] || []), idx = Object.fromEntries(all.map((r) => [r.fiscal_period, r.value]));
      const rs = kpiRows(m, rng).filter((r) => isNum(idx[`${+r.fiscal_period.slice(0, 4) - 1}${r.fiscal_period.slice(4)}`]));
      return { type: "scatter", mode: "lines+markers", name: n, x: rs.map((r) => r.fiscal_period), y: rs.map((r) => (r.value / idx[`${+r.fiscal_period.slice(0, 4) - 1}${r.fiscal_period.slice(4)}`] - 1) * 100), line: { color: css(c) }, hovertemplate: `${n} %{x}: %{y:.1f}%<extra></extra>` };
    });
    card("region_growth", "Region growth, year over year", "Each quarter against the same quarter a year earlier.", yoy, { yaxis: { ticksuffix: "%", gridcolor: css("line") } });
  }
  if (K.content_additions) card("content", "Content: spend vs amortization", "Additions to content assets (Netflix's content budget), cash paid for content (additions minus the change in content liabilities, [derived]) and content amortization (the expense).",
    (rng) => [bars("content_additions", "Additions", "orange", rng), bars("content_payments", "Cash paid", "accent", rng),
      (() => { const rs = kpiRows("content_amortization", rng); return { type: "scatter", mode: "lines+markers", name: "Amortization", x: rs.map((r) => r.fiscal_period), y: rs.map((r) => B(r.value)), line: { color: css("red") }, hovertemplate: rs.map(hover) }; })()], { barmode: "group" });
  if (K.content_additions && K.content_amortization) {
    card("content_ratio", "Cash content spend / amortization", "Above 1.0: paying cash for content faster than it is expensed (earnings run ahead of cash).",
      (rng) => {
        const am = Object.fromEntries(K.content_amortization.map((r) => [r.fiscal_period, r.value]));
        const rs = kpiRows("content_payments", rng).filter((r) => am[r.fiscal_period]);
        return [{ type: "scatter", mode: "lines+markers", name: "ratio", x: rs.map((r) => r.fiscal_period), y: rs.map((r) => r.value / am[r.fiscal_period]), line: { color: css("accent") }, hovertemplate: "%{x}: %{y:.2f}x<extra></extra>" }];
      },
      { showlegend: false, yaxis: { ticksuffix: "x", gridcolor: css("line") } });
  }
  if (K.content_obligations) card("obligations", "Content obligations", "Total content obligations at quarter end: content liabilities on the balance sheet (current, non-current) plus obligations not yet on it.",
    (rng) => [bars("content_liabilities_current", "Current liabilities", "orange", rng), bars("content_liabilities_noncurrent", "Non-current liabilities", "green", rng), bars("content_obligations_off_bs", "Not on balance sheet", "grey", rng),
      (() => { const rs = kpiRows("content_obligations", rng); return { type: "scatter", mode: "lines+markers", name: "Total", x: rs.map((r) => r.fiscal_period), y: rs.map((r) => B(r.value)), line: { color: css("red") }, hovertemplate: rs.map(hover) }; })()], { barmode: "stack" });
  if (K.paid_memberships) {
    card("memberships", "Paid memberships", "At quarter end, as tagged in the filings. Netflix stopped reporting this each quarter after 2024.",
      (rng) => {
        const rs = kpiRows("paid_memberships", rng);
        return [{ type: "bar", name: "Memberships", x: rs.map((r) => r.fiscal_period), y: rs.map((r) => r.value / 1e6), marker: { color: css("green") }, hovertemplate: rs.map((r) => `${r.fiscal_period}: %{y:.2f}M<br>${r.accession}<extra></extra>`) }];
      },
      { showlegend: false, yaxis: { ticksuffix: "M", gridcolor: css("line") } });
  }
}

// ---- position (Phase 5): card, tranches, debates, calendar, tax, portfolio ---------------
function renderPosition() {
  const root = $("#tab-position"), V = D.position; root.replaceChildren();
  if (!V) { root.append(h("div", { class: "empty" }, "Position data is private and stays on your PC: it is left out of any export that leaves it (--no-prices, --no-private).")); return; }
  const grid = h("div", { class: "grid" }); root.append(grid);
  const c = V.card;
  const card = h("div", { class: "card" }, h("h3", {}, "Position card"));
  grid.append(card);
  if (!c) card.append(h("div", { class: "empty" }, `No position yet: add position and tranches to companies/${D.ticker}/thesis.yaml.`));
  else {
    const pct = (v, d = 1) => fmtPct(v, d, false);
    card.append(h("p", { class: "sub" }, pill(c.mode === "doubt" ? "flag" : "ok"), ` ${c.mode} mode`, c.deadline ? ` · deadline ${c.deadline}${c.deadline_date ? ` (${c.deadline_date}, ${c.days_left} days)` : ""}` : ""),
      table(["", "Value"], [["Weight", h("b", { class: c.over_cap ? "warn" : "" }, pct(c.weight, 2))], ["Cap in force", pct(c.cap)],
        ["Tier " + (c.tier ?? "—") + " cap", isNum(c.tier_cap) ? pct(c.tier_cap) : "not set (config/framework.yaml)"], ["Mode cap", pct(c.mode_cap)],
        ["Headroom", pct(c.headroom, 2)], ["Target", pct(c.target_weight)]], [1]),
      ...(c.notes ? [h("p", { class: "note" }, c.notes)] : []));
    if (c.tranches.length) card.append(h("h4", {}, "Tranches"), table(["", "Tranche", "Size", "Price gate", "Evidence gate", "Not before"],
      c.tranches.map((t) => [pill(t.status === "planned" ? (t.ready ? "pass" : "flag") : t.status), `${t.id} (${t.action})`, pct(t.size),
        isNum(t.price_gate) ? `${t.action === "buy" ? "≤" : "≥"} $${fmtN(t.price_gate)} ${t.price_ok === null ? "" : t.price_ok ? "✓" : "✗"}` : "—",
        `${t.evidence_gate || "—"} ${t.evidence_met === null ? "(not judged)" : t.evidence_met ? "✓" : "✗"}`, t.not_before || "—"]), [2]));
    const waiting = c.rule_48h.filter((d) => d.waiting);
    if (waiting.length) card.append(h("p", { class: "warn" }, `${c.wait_hours}-hour rule: ` + waiting.map((d) => `${d.decision} (${d.date}) executes from ${d.earliest_execution}`).join("; ")));
  }
  grid.append(h("div", { class: "card" }, h("h3", {}, "Checkpoint calendar"),
    V.calendar.length ? table(["Date", "Event", "Source"], V.calendar.map((e) => [h("b", { style: "white-space:nowrap" }, e.date), [e.event, e.status ? " " : "", e.status ? pill(e.status) : ""], h("span", { class: "note" }, e.source)]))
      : h("div", { class: "empty" }, "Nothing scheduled.")));
  grid.append(h("div", { class: "card", style: "grid-column:1/-1" }, h("h3", {}, "Key debates"),
    V.debates.length ? table(["", "Debate", "Resolvable", "Settling evidence", "By"], V.debates.map((d) => [pill(d.past_due ? "fail" : d.status === "resolved" ? "pass" : "flag"),
      [h("b", {}, d.id), `: ${d.question}`, d.resolution ? h("div", { class: "note" }, d.resolution) : ""], d.resolvable ? "yes" : "no", d.settling_evidence || "—", d.by || d.by_date || "—"]))
      : h("div", { class: "empty" }, `No debates yet: add them to companies/${D.ticker}/thesis.yaml.`)));
  const T = V.tax, W = V.wash_sale, tcard = h("div", { class: "card", style: "grid-column:1/-1" }, h("h3", {}, "Tax lots and wash-sale window"));
  grid.append(tcard);
  if (!T) tcard.append(h("div", { class: "empty" }, V.has_private_files ? `No ${D.ticker} lots in portfolio/lots.yaml.` : "No portfolio/lots.yaml yet (private, git-ignored). See docs/examples/portfolio/."));
  else {
    tcard.append(h("p", { class: "sub" }, `${fmtN(T.shares, 2)} shares, cost ${fmtMoney(T.cost)}, value ${fmtMoney(T.value)}: `, h("b", { class: cls(T.pl) }, `${fmtMoney(T.pl)} (${fmtPct(T.pl_pct)})`),
      isNum(T.harvestable_loss) && T.harvestable_loss < 0 ? ` · harvestable loss in taxable accounts ${fmtMoney(T.harvestable_loss)}` : ""));
    tcard.append(h("div", { class: "scroll" }, table(["Lot", "Account", "Bought", "Shares", "Cost / sh", "Value", "P/L", "Term"],
      T.lots.map((r) => [r.id, `${r.account} (${r.account_type})`, r.date, fmtN(r.shares, 2), `$${fmtN(r.cost_per_share)}`, fmtMoney(r.value), h("span", { class: cls(r.pl) }, fmtPct(r.pl_pct)), r.term === "short" ? `short (long on ${r.long_term_on})` : "long"]), [3, 4, 5, 6])));
    tcard.append(h("p", { class: W.window ? "" : "warn" }, h("b", {}, "Clean loss sale: "),
      W.window ? `${W.window[0]} to ${W.window[1]}` : "no clean window left this year",
      ` (last buy ${W.last_buy || "—"}; next planned buy ${W.next_planned_buy || "none"}; harvest by ${W.harvest_by}). `, h("span", { class: "note" }, W.note)));
    for (const x of W.wash_sales) tcard.append(h("p", { class: "warn" }, `Wash sale: ${x.sale} on ${x.date} (loss ${fmtMoney(x.loss)}) replaced by ${x.replacements.map((r) => `${r.lot} in ${r.account}${r.permanent ? " (loss lost for good)" : ""}`).join(", ")}.`));
  }
  const PF = V.portfolio;
  if (!PF) { grid.append(h("div", { class: "card", style: "grid-column:1/-1" }, h("h3", {}, "Portfolio"), h("div", { class: "empty" }, "No portfolio/ files yet."))); return; }
  const pnote = (text) => h("p", { class: "note" }, text);
  grid.append(chartCard({
    id: "pos:lookthrough", title: "Portfolio", ranges: [], style: "grid-column:1/-1",
    sub: `${fmtMoney(PF.total)} on ${PF.as_of}. By tier: ${Object.entries(PF.by_tier).map(([k, w]) => `${k} ${fmtPct(w, 1, false)}`).join(", ")}. By correlation group: ${Object.entries(PF.by_group).map(([k, w]) => `${k} ${fmtPct(w, 1, false)}`).join(", ")}.`,
    draw: (el) => {
      const lt = PF.lookthrough.slice(0, 12), ys = lt.map((x) => x.ticker).reverse();
      plot(el, [{ type: "bar", orientation: "h", y: ys, x: lt.map((x) => x.direct * 100).reverse(), name: "Direct", marker: { color: css("accent") } },
        ...[...new Set(PF.lookthrough.flatMap((x) => Object.keys(x.via)))].map((f, i) => ({ type: "bar", orientation: "h", name: `via ${f}`, y: ys, x: lt.map((x) => (x.via[f] || 0) * 100).reverse(), marker: { color: css(["orange", "green", "grey"][i % 3]) } }))],
      { barmode: "stack", showlegend: true, hovermode: "y unified", xaxis: { ticksuffix: "%", gridcolor: css("line") }, yaxis: { automargin: true } });
    },
    after: h("div", {}, h("div", { class: "scroll" }, table(["Holding", "Kind", "Value", "Weight", "Tier", "Group", "P/L"], PF.holdings.map((x) => [h("b", {}, x.ticker), x.kind, fmtMoney(x.value), fmtPct(x.weight, 2, false), x.tier ?? "—", x.correlation_group || "—", fmtPct(x.pl_pct)]), [2, 3, 6])),
      PF.lookthrough_sources.length ? pnote("Look-through: " + PF.lookthrough_sources.map((s) => `${s.fund} from ${s.source} (${s.as_of})`).join("; ")) : "",
      PF.overlaps.length ? pnote("Overlaps: " + PF.overlaps.map((o) => `${o.ticker} ~ ${o.with} (${o.degree})${o.note ? ": " + o.note : ""}`).join("; ")) : ""),
  }));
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
  if (!TABS[state.tab]) state.tab = "overview"; // e.g. an old link to a removed tab
  renderControls(); renderHeader();
  ({ overview: renderOverview, financials: renderFinancials, valuation: renderValuation, scenarios: renderScenarios, framework: renderFramework, technicals: renderTechnicals, company: renderCompany, operations: renderOperations, position: renderPosition })[state.tab]();
  const M = window.TERMINAL_MANIFEST;
  $("#footer").textContent = `Data exported ${M.generated}.  Filings: SEC XBRL. Treasury: FRED DGS10.`
    + (D.price_source ? ` Prices: ${D.price_source.split(" (")[0]}` : " Prices: none");
}
function boot() {
  const M = window.TERMINAL_MANIFEST;
  if (!M || !M.tickers.length) { document.body.replaceChildren(h("div", { class: "empty", style: "margin:40px" }, "No exported data. Run: uv run terminal site")); return; }
  restore();
  if (!M.tickers.includes(state.t)) state.t = M.tickers[0];
  if (!TABS[state.tab]) state.tab = "overview";
  if (!TECH_RANGES.includes(state.tr)) state.tr = "1Y";
  const sel = $("#ticker");
  sel.replaceChildren(...M.tickers.map((t) => h("option", { value: t, selected: t === state.t }, t)));
  sel.onchange = () => { state.t = sel.value; save(); refresh(); };
  try { const th = localStorage.getItem("terminal.theme"); if (th) document.documentElement.dataset.theme = th; } catch (e) { /* ignore */ }
  $("#theme").onclick = () => {
    const dark = matchMedia("(prefers-color-scheme: dark)").matches;
    const cur = document.documentElement.dataset.theme || (dark ? "dark" : "light");
    document.documentElement.dataset.theme = cur === "dark" ? "light" : "dark";
    try { localStorage.setItem("terminal.theme", document.documentElement.dataset.theme); } catch (e) { /* ignore */ }
    refresh();
  };
  window.addEventListener("hashchange", () => { const before = JSON.stringify(state); restore(); if (JSON.stringify(state) !== before) refresh(); });
  render().catch((e) => document.body.append(h("div", { class: "empty" }, String(e))));
}
boot();
