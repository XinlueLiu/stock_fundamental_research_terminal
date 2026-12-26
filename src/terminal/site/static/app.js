/* Zentrinsic: static front end. Renders the verified data that `terminal site`
   exports (data/<TICKER>.js). No build step, no server: works from disk or any static host.
   Every number shown comes from the export; this file only formats, filters by range and
   computes range change / CAGR the same way the Python engine does (metrics/growth.py). */
"use strict";

const RANGES = ["1D", "1W", "1M", "6M", "YTD", "1Y", "2Y", "3Y", "5Y", "10Y", "All"];
const RANGE_YEARS = { "1Y": 1, "2Y": 2, "3Y": 3, "5Y": 5, "10Y": 10 };
const VIEWS = { quarterly: "Quarterly", ttm: "TTM", annual: "Annual" };
const YOY_LAG = { quarterly: 4, ttm: 4, annual: 1 };
// Operations (business quality) is read right after Financials.
const TABS = { overview: "Overview", financials: "Financials", operations: "Operations", valuation: "Valuation", scenarios: "Scenarios", framework: "Framework", technicals: "Technicals", company: "Company", position: "Position" };
const TECH_RANGES = ["1M", "6M", "1Y", "2Y", "3Y", "5Y"];
// Every chart card opens on this range unless it sets its own (insiders 1Y; Technicals has state.tr).
const DEFAULT_RANGE = "2Y";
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
const chartRanges = {}; // per-card range, e.g. "fin:revenue" -> "10Y", the same for every company; saved (decision 261)
let opFocus = {}; // Operations focus chip per chart id, cleared on company switch
let D = null; // current company data
// Layout density: Compact is 3 chart columns on wide screens (the default), Comfortable
// is 2. Kept in localStorage, not in the URL; narrow screens fall back in styles.css.
const DENSITIES = { comfortable: "Comfortable (2)", compact: "Compact (3)" };
let density = "compact";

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
// ---- term explanations (glossary.js): click a dotted term, a small box explains it ---------
// One shared popover (#termpop). "auto" gives the closing for free: a click outside, Esc, or
// another term. A second click (or Enter) on the open term closes it. With a mouse or a tap
// the browser has already closed the box on the press, so `wasOpen` (read at pointerdown)
// stops the click from opening it again; Enter has no press, so the box is still open then.
const GLOSSARY = window.GLOSSARY || {};
// The company's own wording wins (its Operations charts, or e.g. Netflix's margins).
const glossaryEntry = (key) => (D && D.glossary && D.glossary[key]) || GLOSSARY[key];
let termOpen = null; // key of the term whose box is open
const termShown = (key) => termOpen === key && $("#termpop").matches(":popover-open");
// `caption` is a chart's subtitle, shown in the box instead of under the title (decision 240).
function term(label, key, caption = "") {
  if (!glossaryEntry(key)) return label;
  let wasOpen = false;
  return h("button", { class: "term", type: "button", "aria-haspopup": "dialog",
    onpointerdown: () => { wasOpen = termShown(key); },
    onclick: (e) => {
      if (termShown(key)) $("#termpop").hidePopover();
      else if (!wasOpen) showTerm(e.currentTarget, key, caption);
      wasOpen = false;
    } }, label);
}
function showTerm(btn, key, caption = "") {
  const g = glossaryEntry(key), pop = $("#termpop");
  // `how` is one line, or a list of lines (one per part, e.g. each margin); a card title's box
  // adds that card's notes after it.
  // The native replaceChildren writes a null as the text "null" (it showed as "EBITDAnull").
  pop.replaceChildren(h("b", {}, g.term), ...(caption ? [h("p", { class: "cap" }, caption)] : []), h("p", {}, g.text),
    ...[].concat(g.how || [], titleNotes(btn)).map((line) => h("p", { class: "how" }, line)));
  pop.showPopover();
  termOpen = key;
  // Under the term, kept inside the window; above it when there is no room below.
  const r = btn.getBoundingClientRect(), w = pop.offsetWidth, ht = pop.offsetHeight;
  pop.style.left = `${Math.max(8, Math.min(r.left, innerWidth - w - 8))}px`;
  pop.style.top = `${r.bottom + 6 + ht > innerHeight ? Math.max(8, r.top - ht - 6) : r.bottom + 6}px`;
}
// Card notes: what one drawing needs said (a blank YoY, a break a CAGR crosses, a series that
// stopped early) sits in the box of the card's title, not under the chart. Kept per chart div,
// one list per source, so a focus change replaces only its band's lines.
const cardNotes = new WeakMap();
function setNotes(el, source, lines) {
  if (!cardNotes.has(el)) cardNotes.set(el, new Map());
  cardNotes.get(el).set(source, lines.filter(Boolean));
}
const notesOf = (el) => [...(cardNotes.get(el)?.values() || [])].flat();
// Only a title (a card's head, or the dialog's) shows notes: other terms in a card are not about its chart.
const titleNotes = (btn) => {
  const chart = btn.closest?.(".cardhead, .expandhead")?.parentElement.querySelector(".chart");
  return chart ? notesOf(chart) : [];
};
// A theme colour (#rrggbb) with transparency, as Plotly reads it (it does not read color-mix()).
const alpha = (hex, a) => `rgba(${[1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16)).join(",")},${a})`;
const css = (name) => getComputedStyle(document.documentElement).getPropertyValue(`--${name}`).trim();
const isNum = (x) => typeof x === "number" && Number.isFinite(x);
const parseD = (s) => new Date(s + "T00:00:00Z");
const iso = (d) => d.toISOString().slice(0, 10);

// `short` (insider amounts, where $14M and $3,761.00 sat in one column): thousands as K and
// whole dollars below, one decimal under 10 of a unit: "$14M", "$3.5M", "$822K", "$3.8K",
// "$640". Off for lots
// and tax, where the cents matter.
function fmtMoney(v, short = false) {
  if (!isNum(v)) return "—";
  const a = Math.abs(v), s = v < 0 ? "-" : "";
  if (a >= 1e12) return `${s}$${(a / 1e12).toFixed(2)}T`;
  if (a >= 1e9) return `${s}$${(a / 1e9).toFixed(2)}B`;
  if (a >= 1e6 || (short && a >= 999.5e3)) return `${s}$${(a / 1e6).toLocaleString(undefined, { maximumFractionDigits: short && a < 9.95e6 ? 1 : 0 })}M`;
  if (short && a >= 999.5) return `${s}$${(a / 1e3).toLocaleString(undefined, { maximumFractionDigits: a < 9950 ? 1 : 0 })}K`;
  if (short) return `${s}$${a.toFixed(0)}`;
  return `${s}$${a.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
}
// toFixed keeps the sign of what it rounds away ("-0.0"): a value that rounds to zero has none.
const fixed = (v, d) => (+v.toFixed(d) || 0).toFixed(d);
const plus = (v, d) => (+v.toFixed(d) > 0 ? "+" : "");
const fmtPts = (v, d = 1, sign = true) => (isNum(v) ? `${sign ? plus(v, d) : ""}${fixed(v, d)}%` : "—"); // v in points
const fmtPct = (v, d = 1, sign = true) => fmtPts(isNum(v) ? v * 100 : null, d, sign);
const fmtX = (v) => (isNum(v) ? `${v.toFixed(1)}x` : "—");
const fmtN = (v, d = 2) => (isNum(v) ? v.toLocaleString(undefined, { minimumFractionDigits: d, maximumFractionDigits: d }) : "—");
const cls = (v) => (isNum(v) ? (v >= 0 ? "up" : "down") : "");
// A value in the unit the export names (tripwire readings): USD in the money format, a typed
// company figure in its own currency and scale (CNY_millions -13702: "RMB −13.7B"), `pct` in
// percent points (19: "19%"), anything else (counts, ratios) as a plain number.
const CURRENCY = { CNY: "RMB ", CAD: "C$", EUR: "€", USD: "$" };
const SCALE = { millions: 1e6, billions: 1e9 };
function fmtUnit(v, unit) {
  if (!isNum(v)) return "—";
  if (unit === "USD") return fmtMoney(v);
  if (unit === "USD/shares") return `$${fmtN(v)}`;
  if (unit === "shares") return `${fmtN(v / 1e6, 1)}M shares`;
  if (unit === "pct") return `${+v.toFixed(1)}%`;
  if (unit === "x") return fmtX(v);
  const [cur, sc] = String(unit).split("_");
  return CURRENCY[cur] && SCALE[sc] ? fmtCurrency(v * SCALE[sc], CURRENCY[cur]) : fmtN(v);
}
function fmtCurrency(v, sym) {
  const a = Math.abs(v), [d, s] = a >= 1e12 ? [1e12, "T"] : a >= 1e9 ? [1e9, "B"] : a >= 1e6 ? [1e6, "M"] : [1, ""];
  return `${sym}${v < 0 ? "−" : ""}${(a / d).toLocaleString("en-US", { maximumFractionDigits: 1 })}${s}`;
}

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
// Comparability keys (docs/DECISIONS.md 99): a growth rate needs the same basis and
// acquisition footprint at both ends. Exported per point as `k` ("basis|acq:partial").
const keyBasis = (k) => (k || "as_first_filed").split("|")[0];
const sameKey = (a, b) => (a ?? null) === (b ?? null);

// ---- adjustments: Exclude switches (adjustments.yaml; all off = as reported) ---------
// Each item ships as its effect (reported minus the view with only that item applied);
// effects add, so the items that are on are subtracted. Multiples are recomputed from the
// adjusted valuation bases with the engine's formulas (metrics/valuation.py multiples).
const adjOn = () => (state.x ? state.x.split(",").filter((id) => (D.adjustments || []).some((a) => a.id === id)) : []);
const adjItems = () => (D.adjustments || []).filter((a) => adjOn().includes(a.id));
// One switch per label: an item that recurs (Microsoft's OpenAI marks, one entry a quarter)
// is excluded or kept as a whole. The URL keeps the item ids.
const adjGroups = () => {
  const g = new Map();
  for (const a of D.adjustments || []) g.set(a.label, [...(g.get(a.label) || []), a]);
  return [...g.entries()].map(([label, items]) => ({ label, items, ids: items.map((a) => a.id) }));
};
function toggleAdj(ids) {
  const on = new Set(adjOn()), all = ids.every((id) => on.has(id));
  for (const id of ids) if (all) on.delete(id); else on.add(id);
  state.x = [...on].join(","); save(); refresh();
}
function adjNote() {
  const items = adjItems();
  return items.length ? `excluding ${[...new Set(items.map((a) => a.label))].join(", ")}` : "as reported";
}
// Keep the native disclosure's live state when replacing the panel, without persisting it.
const adjDisclosures = new WeakMap();
function adjMore(groups, chip, checked) {
  if (!groups.length) return null;
  const count = groups.filter(checked).length;
  const more = h("details", { class: "details adj-more", open: adjDisclosures.get(D)?.open },
    h("summary", {}, `More adjustments (${groups.length})${count ? ` · ${count} checked` : ""}`),
    h("div", { class: "adj-chips" }, groups.map(chip)));
  adjDisclosures.set(D, more);
  return more;
}
function adjPanel() {
  const groups = new Map(adjGroups().map((g) => [g.label, g])), on = new Set(adjOn());
  if (!groups.size) return null;
  const featured = [];
  for (const { label, material } of D.adjustment_rank || []) {
    if (material && groups.has(label)) {
      featured.push(groups.get(label));
      groups.delete(label);
    }
  }
  const checked = (g) => g.ids.every((id) => on.has(id));
  const chip = (g) => h("label", { class: `chip${checked(g) ? " on" : ""}`, title: g.items.map((a) => `${a.item} (${a.period})`).join("\n") },
    h("b", {}, g.label), h("input", { type: "checkbox", checked: checked(g), onchange: () => toggleAdj(g.ids) }), "exclude");
  return h("div", { class: "card adj" }, featured.map(chip), adjMore([...groups.values()], chip, checked));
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
    return { ...r, v, was: r.v, f: `${r.f || "as filed"} − excluded: ${used.join(", ")}` };
  });
  const lag = view === "annual" ? 1 : 4; // YoY as in metrics/growth.py
  if (any) out.forEach((r, i) => {
    r.yoy = i >= lag ? growth(out[i - lag].v, r.v) : null;
    r.yx = isNum(r.yoy) && !sameKey(r.k, out[i - lag].k); // across a break: shown, marked (decision 243)
  });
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
const yearAgo = (fp) => `${+fp.slice(0, 4) - 1}${fp.slice(4)}`; // 2026Q3 -> 2025Q3, 2026H1 -> 2025H1
function adjBases(items = adjItems()) { // fiscal period -> adjusted basis values
  const out = {};
  for (const [fp, vals] of Object.entries(D.valuation_bases || {})) {
    const v = { ...vals };
    for (const a of items) for (const [k, e] of Object.entries(a.bases[fp] || {})) if (isNum(v[k])) v[k] -= e;
    out[fp] = v;
  }
  for (const [fp, v] of Object.entries(out)) { // quarterly YoY, as in quarter_bases(): across a break too, marked by yoyCell
    const prev = out[yearAgo(fp)];
    for (const m of ["revenue", "net_income"]) v[`${m}_yoy_q`] = prev && isNum(prev[m]) && prev[m] > 0 && isNum(v[m]) ? v[m] / prev[m] - 1 : null;
  }
  return out;
}
const VFIELDS = ["price", "market_cap", "enterprise_value", "pe_ttm", "p_fcf_ttm", "ps_ttm", "ev_ebitda_ttm", "pb", "fcf_yield", "sbc_adj_fcf_yield", "treasury_10y", "sbc_adj_fcf_yield_minus_10y"];
let vhCache = { key: null, v: null };
function recomputeHistory(R, items) {
  const B = adjBases(items), out = { date: R.date, basis: R.basis, k: R.k };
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
function series(metric, view = state.v, rng = DEFAULT_RANGE) {
  if (!D.series[metric]) return [];
  let rows = adjRows(metric, view);
  const y = fundYears(rng);
  if (y !== null) rows = rows.slice(-y * (view === "annual" ? 1 : 4));
  return rows;
}
// A remembered range the card does not offer (an edited store) falls back to the card's default.
const rangeOf = (id, def = DEFAULT_RANGE, ranges = RANGES) => (ranges.includes(chartRanges[id]) ? chartRanges[id] : def);
// Kept in localStorage like the exclude switches (decision 251), not in the URL.
const RANGES_KEY = "terminal.ranges";
const CAPITAL_RETURN_RANGE = "op:capital_return";
const LEGACY_CAPITAL_RETURN_RANGES = ["op:buybacks", "op:cash_returns", "op:shareholder_returns", "op:capital", "op:sbc_shares"];
const setRange = (id, rng) => {
  chartRanges[id] = rng;
  try { localStorage.setItem(RANGES_KEY, JSON.stringify(chartRanges)); } catch (e) { /* private mode */ }
};
function restoreRanges() {
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem(RANGES_KEY) || "{}") || {}; } catch (e) { /* private mode, or not JSON */ }
  for (const [id, r] of Object.entries(saved)) if (RANGES.includes(r)) chartRanges[id] = r;
  if (chartRanges[CAPITAL_RETURN_RANGE]) return;
  // Old keys were shared across companies. Don't use op:shares (also used for plain
  // share-count cards), or guess which range to keep when the old choices disagree.
  const old = new Set(LEGACY_CAPITAL_RETURN_RANGES.map((id) => chartRanges[id]).filter(Boolean));
  if (old.size === 1) setRange(CAPITAL_RETURN_RANGE, old.values().next().value);
}
const prices = () => D.prices.map((p) => [parseD(p[0]), p[1], p[2]]);
// Slice only the prefix: later blanks are disclosure gaps, not periods to collapse.
const trimLeadingEmpty = (items, hasData) => {
  const first = items.findIndex(hasData);
  return first < 0 ? [] : items.slice(first);
};

// ---- plotting ----------------------------------------------------------------------
function layout(extra = {}) {
  // Merged side by side: a chart that asks only for a taller top would otherwise get Plotly's
  // 80px default on the other three sides and lose a third of its plot.
  const margin = { l: 48, r: 48, t: 8, b: 32, ...extra.margin };
  return Object.assign({
    // The plot area is the card's colour, not transparent: Plotly outlines the crosshair in
    // the plot background colour, which on a transparent plot showed as a white edge.
    paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: css("panel"),
    font: { color: css("ink"), family: "system-ui, sans-serif", size: 12 },
    xaxis: { gridcolor: css("line"), linecolor: css("line") },
    yaxis: { gridcolor: css("line"), zerolinecolor: css("line") },
    legend: { orientation: "h", y: -0.18 },
    // Solid labels in the theme's panel colour: the line never shows through them.
    hoverlabel: { namelength: -1, bgcolor: css("panel"), bordercolor: css("muted"), font: { color: css("ink"), size: 12 } },
    // "x": one label per trace by its point, and the x value in its own label on the axis.
    showlegend: false, hovermode: "x",
  }, extra, { margin });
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
// range the chart opened with (a clipped valuation axis stays clipped). A "Reset" button sits
// in the title row of the chart's card (or the expanded dialog), just left of the range
// control, so it never covers data or annotations. It and double-click both return to the
// view the chart opened with.
// showTips: false drops Plotly's double-click tip.
const CONFIG = { displayModeBar: false, responsive: true, showTips: false, doubleClick: "reset" };
// Category axis for fiscal periods: horizontal labels, thinned so they never overlap.
// At most 6 labels: eight "2024Q4"-style labels ran together in a half-width card (2Y).
const CAT = () => ({ type: "category", tickangle: 0, nticks: 6, automargin: true, linecolor: css("line") });
// Per chart div: { wrap, btn, base: { axis name: range fixed in the layout, or null = autorange },
// legendClicks: the last two legend entries clicked }.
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
  if (z.btn) z.btn.classList.toggle("zoomed", isZoomed(el, z.base));
}
function resetZoom(el) {
  const upd = {};
  for (const [ax, fixed] of Object.entries(zoomInfo.get(el).base)) {
    if (fixed) upd[`${ax}.range`] = fixed.slice();
    else upd[`${ax}.autorange`] = true;
  }
  Plotly.relayout(el, upd).catch((e) => console.error("Reset zoom failed", e));
}
// The wrap marks where the chart ends (the CAGR band goes after it); the button goes
// first in the title row's .cardtools (chartCard and the dialog each have one).
function wrapChart(el) {
  // Callers append the chart div to its card before plotting; warn rather than fail if not.
  const tools = el.closest(".chartcard, dialog")?.querySelector(".cardtools");
  if (!tools) { console.warn("plot(): chart not in a card yet, so no Reset zoom button", el); return { wrap: null, btn: null }; }
  const wrap = h("div", { class: "plotwrap" });
  el.replaceWith(wrap);
  wrap.append(el);
  const btn = h("button", { class: "zoomback", type: "button", title: "Reset zoom",
    onclick: (e) => { e.stopPropagation(); resetZoom(el); } }, "⤢ Reset"); // not the card's click
  const tag = h("span", { class: "rshort", hidden: true }); // see rangeTag
  tools.prepend(btn, tag);
  return { wrap, btn, tag };
}
// The range a card asked for, per chart div (set by chartCard and expandChart before drawing).
const askedRange = new WeakMap();
// Years of data a chart covers, each point standing for its own period: fiscal-period
// categories by count (2025Q3 a quarter, 2025H1 a half, 2025FY a year; 8 quarters = 2 years);
// dates by their span plus their usual step (a day, or a quarter for quarter-end points), even
// beside a numeric axis (the Technicals volume profile, which leaves no single x extent).
// Other axes are not measured (null).
const YEAR_MS = 365.25 * 864e5;
function dataYears(traces, ext) {
  const xs = [...new Set(traces.flatMap((t) => (Array.isArray(t.x) ? t.x : [])).map(String))];
  const ts = xs.filter((x) => DATE_X.test(x)).map(parseAxisDate).sort((a, b) => a - b);
  if (ts.length > 1 && ext?.date !== false) {
    const steps = ts.slice(1).map((t, i) => t - ts[i]).sort((a, b) => a - b);
    return (ts.at(-1) - ts[0] + steps[Math.floor(steps.length / 2)]) / YEAR_MS;
  }
  if (!ext || ext.date) return null;
  const per = [[/^\d{4}Q[1-4]$/, 4], [/^\d{4}H[12]$/, 2], [/^(FY)?\d{4}(FY)?$/, 1]].find(([re]) => xs.length && xs.every((x) => re.test(x)))?.[1];
  return per ? xs.length / per : null;
}
// A remembered range longer than the company's data (5Y of prices on CEG, listed Feb 2022)
// shows all of it; the tag says how much that is, so the label is not read as the full range
// (decision 261). A week of slack absorbs weekends and holidays at a daily window's start.
function rangeNote(rng, years) {
  const want = RANGE_YEARS[rng];
  if (!want || !isNum(years) || years >= want - 7 / 365.25) return null;
  const y = `${Math.max(0.1, Math.round(years * 10) / 10)}Y`;
  return { text: `${y} of data`, title: `Range ${rng}: ${y} of data shown.` };
}
function rangeTag(el, z, traces) {
  if (!z.tag) return; // no card around the chart
  const note = rangeNote(askedRange.get(el), dataYears(traces, z.extent));
  z.tag.hidden = !note;
  z.tag.textContent = note?.text ?? "";
  z.tag.title = note?.title ?? "";
}
function plot(el, traces, lay = {}, onDraw = null) {
  traces = traces.map((t) => (Array.isArray(t.x) && t.x.some((v) => v instanceof Date) ? { ...t, x: t.x.map(plotDate) } : t));
  const full = layout({ ...lay,
    ...(lay.shapes && { shapes: lay.shapes.map((s) => ({ ...s, x0: plotDate(s.x0), x1: plotDate(s.x1) })) }),
    ...(lay.annotations && { annotations: lay.annotations.map((a) => ({ ...a, x: plotDate(a.x) })) }) });
  if (isDateX(traces, full.xaxis || {})) full.xaxis = { ...DATE_CROSSHAIR(), ...full.xaxis };
  // Plotly does not thin category labels by width: allow one quarter label ("2024Q4", ~46px)
  // per 70px of plot, so they never run together in a narrow card.
  if (full.xaxis?.type === "category") {
    const m = full.margin || {};
    const fit = Math.max(2, Math.floor((el.clientWidth - (m.l ?? 48) - (m.r ?? 48)) / 70));
    full.xaxis = { ...full.xaxis, nticks: Math.min(full.xaxis.nticks || fit, fit) };
  }
  // Locked y: a drag box can only move the dates, never the value axis. Autorange is set
  // explicitly so a chart reused in the expanded dialog refits when its range changes.
  for (const k of Object.keys(full)) if (/^yaxis\d*$/.test(k)) {
    // Plotly 4 ticks an overlaying axis in "sync" mode by default: its ticks sit on the left
    // axis's gridlines, so a right axis read 22.8% / 30.8% / 38.9%, or 0 / 28 / 56 / 84% on a
    // fixed 0-100 range. The right axes draw no grid of their own, so round ticks ("auto")
    // read better than aligned ones; a chart can still ask for a tick mode.
    const ax = full[k] = { fixedrange: true, ...(full[k].overlaying && { tickmode: "auto" }), ...full[k] };
    if (!Array.isArray(ax.range)) ax.autorange = true;
  }
  if (!zoomInfo.has(el)) zoomInfo.set(el, { ...wrapChart(el), base: {}, listening: false });
  const z = zoomInfo.get(el);
  z.extent = xExtent(traces, full);
  rangeTag(el, z, traces);
  // A category axis opens on exactly its categories. Plotly's autorange pads for marker size
  // (the costs card's Total tick), and the wider range made it label every third quarter
  // where the other cards label every second.
  if (full.xaxis?.type === "category" && !Array.isArray(full.xaxis.range) && z.extent && !z.extent.date)
    full.xaxis = { ...full.xaxis, range: [z.extent.lo, z.extent.hi] };
  z.base = Object.fromEntries(Object.keys(full).filter((k) => AXIS.test(k))
    .map((ax) => [ax, Array.isArray(full[ax].range) ? full[ax].range.slice() : null]));
  // The key is text inside the plot, so size it from where the chart is: 12px in a card,
  // 15px in the expanded dialog, where 12px under a 600px plot is hard to read. The 560px
  // Technicals card is still a card, so height alone would pick the wrong size.
  full.legend = { ...full.legend, font: { ...(full.legend.font || {}), size: el.closest("#expand") ? 15 : 12 } };
  Plotly.react(el, traces, full, CONFIG).then(() => {
    // el.on exists only once Plotly has drawn the chart (Plotly docs: events).
    if (!z.listening) {
      el.on("plotly_relayout", () => constrainZoom(el));
      el.on("plotly_legendclick", (ev) => legendToggle(el, ev.curveNumber, false));
      el.on("plotly_legenddoubleclick", (ev) => legendToggle(el, ev.curveNumber, true));
      z.listening = true;
    }
    markZoom(el);
    if (onDraw) onDraw(el); // e.g. event wiring that needs el.on
  }).catch((e) => console.error("Chart failed to draw", e));
}

// Plotly acts on a legend click only after config.doubleClickDelay (500 ms in 4.1.1), in case a
// second click follows; hiding three regions one by one took 0.5-1.5 s a click. The site
// toggles the trace at once instead: a plotly_legendclick handler that returns false cancels
// Plotly's own handling (Plotly docs: legend events). A double-click still shows only that
// trace, or all again when it already is the only one, as Plotly's default "toggleothers".
// (Its two clicks toggle first and cancel out; the double-click event then isolates.) Plotly
// times a double-click across the whole legend, so two quick clicks on different entries also
// raise it; those stay two toggles, which is why the last two clicked entries are kept.
function legendToggle(el, i, isolate) {
  const z = zoomInfo.get(el);
  if (!isolate) z.legendClicks = [z.legendClicks?.[1], i];
  else if (z.legendClicks?.[0] !== i) return false; // two entries, not a double-click on one
  const inLegend = el.data.map((t, k) => k).filter((k) => el.data[k].showlegend !== false);
  const shown = (k) => el.data[k].visible !== "legendonly";
  let idx = [i], vis = [shown(i) ? "legendonly" : true];
  if (isolate) {
    const alone = inLegend.every((k) => k === i || !shown(k));
    idx = inLegend; vis = inLegend.map((k) => (alone || k === i ? true : "legendonly"));
  }
  Plotly.restyle(el, { visible: vis }, idx).catch((e) => console.error("Legend toggle failed", e));
  return false;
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
  const z = zoomInfo.get(el), ax = el.layout.xaxis || {}, r = ax.range;
  // Only a range the user set (zoom, pan, or one fixed in the layout) is clamped. With autorange
  // on, the range is Plotly's own fit, which pads bar charts past the end bars; clamping that
  // on a window resize turned autorange off and showed every bar chart as zoomed.
  if (Array.isArray(r) && ax.autorange === false) {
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
const yoySpan = (v) => { const f = v.filter(isNum); return f.length ? Math.max(...f) - Math.min(...f) : 0; };
function barWithGrowth(el, periodRows, metric, color, name) {
  const rows = trimLeadingEmpty(periodRows, (r) => isNum(r.v) || isNum(r.yoy) || r.held);
  const [k, unit] = scale(metric);
  const held = rows.filter((r) => r.held), x = rows.map((r) => r.p);
  const yoy = rows.map((r) => (isNum(r.yoy) ? r.yoy * 100 : null)), cap = yoyScale(yoy);
  const hasYoy = yoy.some(isNum);
  const mk = basisMarkers(periodRows, rows[0]?.p);
  const onAxis = (v) => (!isNum(v) || !cap ? v : Math.min(Math.max(v, cap[0]), cap[1]));
  const traces = [
    { type: "bar", x, y: rows.map((r) => (isNum(r.v) ? r.v / k : null)), name: name || metric,
      marker: { color: css(color) }, hovertemplate: `%{y:,.3f} ${unit}<extra>${name || metric}</extra>` },
  ];
  // No year-earlier value anywhere: no YoY line and no empty right axis (a two-point card).
  if (hasYoy) {
    // The line runs to the edge for an off-scale point; the hover always shows the real value.
    // An open marker is a YoY across a restatement or acquisition: reported, not like-for-like (decision 243).
    traces.push({ type: "scatter", mode: "lines+markers", x, y: yoy.map(onAxis), customdata: yoy, name: "YoY %", yaxis: "y2",
      line: { color: css("orange"), width: 2 },
      marker: { size: rows.map((r) => (r.yx ? 7 : 4)), symbol: rows.map((r) => (r.yx ? "circle-open" : "circle")), line: { width: 1.5, color: css("orange") } },
      text: yoy.map((v, i) => (isNum(v) && onAxis(v) !== v ? " (off scale)" : "") + (rows[i].yx ? " · across a break, not like-for-like" : "")),
      hovertemplate: "YoY %{customdata:+,.1f}%%{text}<extra></extra>" });
  }
  if (cap) {
    const off = yoy.map((v, i) => (isNum(v) && onAxis(v) !== v ? i : -1)).filter((i) => i >= 0);
    traces.push({ type: "scatter", mode: "markers", x: off.map((i) => x[i]), y: off.map((i) => onAxis(yoy[i])), yaxis: "y2",
      name: "YoY off scale", hoverinfo: "skip", showlegend: false, cliponaxis: false, // on the edge: not cut in half
      marker: { symbol: off.map((i) => (yoy[i] > 0 ? "triangle-up" : "triangle-down")), size: 10, color: css("orange") } });
  }
  if (held.length) traces.push({ type: "scatter", mode: "markers", x: held.map((r) => r.p), y: held.map(() => 0), name: "held",
    marker: { symbol: "x", size: 12, color: css("red") }, text: held.map((r) => r.held), hovertemplate: "held: %{text}<extra></extra>" });
  finPlot(el, traces, unit, { showlegend: true, hovermode: "closest", yaxis: { zerolinecolor: css("line") },
    // Whole percents, or one decimal when the YoY values span under 5 points (else the ticks
    // of e.g. 23.7-24.4% all read "24%").
    ...(hasYoy && { yaxis2: { overlaying: "y", side: "right", showgrid: false, ticksuffix: "%", tickformat: yoySpan(yoy) < 5 ? ".1f" : ".0f", zeroline: true, zerolinecolor: css("line"),
      ...(cap && { range: cap }) } }),
    xaxis: CAT(), shapes: mk.shapes, annotations: mk.annotations, ...(mk.shapes.length && { margin: { t: 32 } }) });
  addCagrRow(el, metricCagrSpans(metric));
  // Gaps in the line are periods with no year-earlier value above zero: growth from a loss
  // (or from nothing) has no meaning, so none is drawn. Across a restatement or acquisition
  // the rate is drawn as reported with an open marker (decision 243).
  const breaks = crossedBreaks(periodRows.map((r) => r.k), periodRows.at(-1)?.k).join("; ");
  setNotes(el, "yoy", [rows.some((r) => isNum(r.v) && !isNum(r.yoy)) && "YoY is blank where there is no year-earlier value above zero.",
    rows.some((r) => r.yx) && `Open markers: YoY across a restatement or deal${breaks && ` (${breaks})`}, as reported, not like-for-like.`]);
}
// Annualized growth from the same quarter (or year) N years back, on the full series so the
// card's current range does not change it. CAGR needs a positive start and end; otherwise "—".
const CAGR_YEARS = [1, 2, 3, 5, 10];
// One band cell per year in CAGR_YEARS, so every company's band has the same five slots:
// [{ y, start, end, span }], span naming both ends, or { y, missing } when the data does not
// reach that far back (the reason is the cell's tooltip).
const cagrTitle = (v, span) => (isNum(v) ? `${span}: ${fmtPct(v, 2)} a year` : `no CAGR: needs a positive start and end (${span})`);
// A figure across a restatement or acquisition is shown as reported and marked * (decision
// 243): the breaks it crosses, named from D.bases by comparing the comparability keys.
function crossedBreaks(keys, last) {
  const parse = (k) => {
    const [b, f = ""] = String(k ?? "").split("|");
    return { b, f: Object.fromEntries(f.split(",").filter(Boolean).map((x) => x.split(":"))) };
  };
  if (keys.every((k) => sameKey(k, last))) return [];
  const L = parse(last), B = D?.bases || {}, out = new Set();
  for (const k of keys) {
    if (sameKey(k, last)) continue;
    const K = parse(k);
    if (K.b !== L.b) for (const r of B.restatements || []) out.add(`restated to ${r.label} from ${r.quarterly_from}`);
    for (const a of B.acquisitions || []) if ((K.f[a.id] ?? "none") !== (L.f[a.id] ?? "none")) out.add(`${a.label}, ${a.closed}`);
  }
  return [...out];
}
// The card note for figures marked *: the breaks they cross, or null.
const crossLine = (spans) => {
  const all = [...new Set(spans.flatMap((s) => s.crossed || []))];
  return all.length ? `* Across ${all.join("; ")}: reported, not like-for-like.` : null;
};
const cagrCell = ({ y, start, end, span, crossed = [], missing }) => {
  const v = cagr(start, end, y), star = crossed.length ? "*" : "";
  // The tooltip names the two ends and the unrounded rate: two neighbouring years can
  // round to the same one-decimal figure (Revenue 2Y 15.03% vs 3Y 14.95%).
  const title = missing ? `no ${y}Y CAGR: ${missing}` : cagrTitle(v, span) + (star ? ` (across ${crossed.join("; ")})` : "");
  return h("div", { class: "citem", title },
    h("span", { class: "clab" }, `${y}Y CAGR${star}`), h("b", { class: cls(v) }, fmtPct(v)));
};
function cagrBand(spans) {
  const items = spans.map(cagrCell);
  return items.length ? h("div", { class: "cagr", role: "group", "aria-label": "Compound annual growth" }, items) : null;
}
// Spans for the newest point: same period N years back, full history. `suffix` overrides the
// period suffix (the annual view uses FY). A span across a break carries the breaks it crosses.
function cagrSpans(rows, last, suffix = null) {
  const byP = Object.fromEntries(rows.map((r) => [r.p, r.v]));
  const label = (y) => `${+last.p.slice(0, 4) - y}${suffix ?? last.p.slice(4)}`; // Q3 or H1
  const crossed = (p) => crossedBreaks(rows.slice(rows.findIndex((r) => r.p === p)).map((r) => r.k), last.k);
  return CAGR_YEARS.map((y) => {
    const p = label(y);
    if (!isNum(byP[p])) return { y, missing: missingStart(rows, p) };
    return { y, start: byP[p], end: last.v, span: `${p} → ${last.p}`, crossed: crossed(p) };
  });
}
// Why period `p` has no value: before the series starts, or a gap inside it. Period labels of
// one series share a format (2021Q3, 2021H1, 2021FY), so they sort as strings.
function missingStart(rows, p) {
  const first = rows.find((r) => isNum(r.v))?.p;
  return first && p < first ? `history starts ${first}` : `no value for ${p}`;
}
function metricCagrSpans(metric) {
  const rows = series(metric, state.v, "All"), last = rows[rows.length - 1];
  if (!last || !isNum(last.v)) return []; // no newest value: the latest period is the anchor
  return cagrSpans(rows, last, state.v === "annual" ? "FY" : null);
}
// Daily closes: the latest close against the last close on or before the same date N years
// back (the range logic's minusMonths), on the full history.
function priceCagrSpans(px) {
  if (px.length < 2) return [];
  const [d1, c1] = px[px.length - 1], fmt = (d, c) => `${iso(d)} $${fmtN(c)}`;
  return CAGR_YEARS.map((y) => {
    const from = minusMonths(d1, 12 * y), before = px.filter((p) => p[0] <= from);
    if (!before.length) return { y, missing: `price history starts ${iso(px[0][0])}` }; // listed later (CEG, 2022)
    const [d0, c0] = before[before.length - 1];
    return { y, start: c0, end: c1, span: `${fmt(d0, c0)} → ${fmt(d1, c1)}` };
  });
}
function addCagrRow(el, spans) {
  const row = cagrBand(spans), wrap = el.closest(".plotwrap");
  if (row && wrap) wrap.after(row); // cards are rebuilt on render; expandChart clears the dialog
  setNotes(el, "cagr", [crossLine(spans)]);
}
// Operations focus chips (decision 241): chips replace the legend; one series is focused,
// the plot keeps every trace with non-focused ones faded. The band under the plot reads the
// focused series only: CAGR for amount levels, latest + change for rates and multiples.
const OP_TOTAL = "@total"; // pseudo-key so a real trace named Total keeps its own chip
const opRows = (points) => (points || []).slice().sort((a, b) => String(a.end || a.p).localeCompare(String(b.end || b.p)));
const opChipTraces = (c) => (c.traces || []).filter((t) => (t.points || []).length); // empty traces are not drawn
function opStackTotal(parts) {
  const maps = parts.map((t) => new Map((t.points || []).map((p) => [p.p, p])));
  const periods = new Map();
  for (const m of maps) for (const [p, pt] of m) periods.set(p, pt.end || p);
  return [...periods].map(([p, end]) => {
    const ps = maps.map((m) => m.get(p));
    if (ps.some((x) => !x || !isNum(x.v))) return null; // a total needs every part
    const ks = new Set(ps.map((x) => x.k ?? null));
    return { p, end, v: ps.reduce((a, x) => a + x.v, 0), k: ks.size === 1 ? [...ks][0] : null };
  }).filter(Boolean).sort((a, b) => String(a.end || a.p).localeCompare(String(b.end || b.p)));
}
const opStackParts = (c) => (c.stack ? opChipTraces(c).filter((t) => t.measure === "amount" && t.kind === "bar" && (t.axis || "y") !== "y2") : []);
function opChips(c) {
  const chips = [], parts = opStackParts(c), visible = opChipTraces(c);
  const stackedTotal = parts.length >= 2;
  // A visible trace named Total is the total already: no pseudo chip, and it gets the
  // stacked-total priority (NFLX Content obligations).
  const own = stackedTotal ? visible.find((t) => String(t.name).trim().toLowerCase() === "total") : null;
  if (stackedTotal && !own) chips.push({ key: OP_TOTAL, label: "Total", color: "ink", total: true, measure: "amount",
    points: opStackTotal(parts), axis: c.y || {} });
  for (const t of visible) chips.push({ key: t.name, label: t.name, color: t.color || "accent", total: t === own,
    measure: t.measure, points: t.points, axis: t.axis === "y2" ? (c.y2 || {}) : (c.y || {}) });
  return chips;
}
const opCagrCount = (chip) => {
  const rows = opRows(chip.points), last = rows[rows.length - 1];
  if (!last || !isNum(last.v)) return 0;
  return cagrSpans(rows, last).filter(({ y, start, end }) => isNum(cagr(start, end, y))).length;
};
function opDefaultFocus(c, chips) {
  const explicit = c && c.focus ? chips.find((ch) => ch.key === c.focus) : null;
  if (explicit) return explicit.key; // kpis.yaml focus override
  const amount = chips.filter((ch) => ch.measure === "amount");
  const total = amount.find((ch) => ch.total);
  if (total && opCagrCount(total) > 0) return total.key; // stacked total stays first while it has a number
  let best = null, bestN = 0;
  for (const ch of amount) {
    const n = opCagrCount(ch);
    if (n > bestN) { best = ch; bestN = n; } // ties keep kpis.yaml order
  }
  if (best) return best.key; // most computable cells; ties keep kpis.yaml order
  return (total || amount[0] || chips[0])?.key ?? null; // no amount number anywhere: old order
}
function opOpacity(c, chips, focus) {
  const total = chips.find((ch) => ch.total);
  if (total && focus === total.key) {
    const parts = new Set(opStackParts(c).map((t) => t.name));
    return (c.traces || []).map((t) => (t.name === total.key || (t.kind === "bar" && parts.has(t.name)) ? 1 : 0.3));
  }
  return (c.traces || []).map((t) => (t.name === focus ? 1 : 0.3));
}
const opAxisVal = (v, ax = {}, signed = false) => {
  const f = opFmt(ax), x = +(v / f.div).toFixed(f.d), sign = signed && x > 0 ? "+" : x < 0 ? "-" : "";
  return `${sign}${f.pre}${Math.abs(x).toFixed(f.d)}${f.suf}`;
};
function opChangeFmts(chip) {
  const f = opFmt(chip.axis), d = Math.max(1, f.d); // changes keep one decimal even on a whole-number axis
  const latest = (v) => opAxisVal(v, chip.axis);
  if (chip.measure === "pct") return [latest, (v) => `${plus(v, d)}${fixed(v, d)} pts`];
  if (chip.measure === "multiple") return [latest, (v) => `${plus(v, d)}${fixed(v, d)}x`];
  return [latest, (v) => opAxisVal(v, chip.axis, true)];
}
// Change from the same period 1, 3 and 5 years back; always three slots, as the CAGR band
// keeps its five: { y, p, missing } where that period has no value.
function opChangeSpans(rows, last) {
  const byP = Object.fromEntries(rows.map((r) => [r.p, r.v]));
  return [1, 3, 5].map((y) => ({ y, p: `${+last.p.slice(0, 4) - y}${last.p.slice(4)}` }))
    .map(({ y, p }) => (!isNum(byP[p]) ? { y, p, missing: missingStart(rows, p) }
      : { y, p, start: byP[p], d: last.v - byP[p], crossed: crossedBreaks(rows.slice(rows.findIndex((r) => r.p === p)).map((r) => r.k), last.k) }));
}
function opChangeBand(chip, rows, last) {
  const [fmt, fmtChg] = opChangeFmts(chip);
  const tone = (d) => cls(chip.axis?.lower_is_better ? -d : d); // a cost ratio that rises is bad news
  const items = [h("div", { class: "citem", title: `${last.p}: ${fmt(last.v)}` },
    h("span", { class: "clab" }, `Latest ${last.p}`), h("b", {}, fmt(last.v)))];
  for (const { y, p, start, d, crossed, missing } of opChangeSpans(rows, last))
    items.push(missing ? h("div", { class: "citem", title: `no change vs ${y}Y: ${missing}` }, h("span", { class: "clab" }, `vs ${y}Y`), h("b", {}, "—"))
      : h("div", { class: "citem", title: `${p} ${fmt(start)} → ${last.p} ${fmt(last.v)}: ${fmtChg(d)}${crossed.length ? ` (across ${crossed.join("; ")})` : ""}` },
        h("span", { class: "clab" }, `vs ${y}Y${crossed.length ? "*" : ""}`), h("b", { class: tone(d) }, fmtChg(d))));
  return h("div", { class: "cagr", role: "group", "aria-label": "Latest value and change" }, items);
}
// The company's newest quarter: the latest period end with a value in any Financials series.
// Not only revenue: BN's revenue stops at 2025Q2 while its other lines run to 2025Q4.
const companyLasts = new WeakMap();
function companyLastQuarter() {
  if (!D?.series) return null;
  if (!companyLasts.has(D)) {
    let last = null;
    for (const views of Object.values(D.series))
      for (const r of views["reported.quarterly"] || []) if (isNum(r.v) && (!last || String(r.end) > String(last.end))) last = r;
    companyLasts.set(D, last && { p: last.p, end: last.end });
  }
  return companyLasts.get(D);
}
// Fiscal weeks move a quarter's end by a few days between sources (AAPL's 2026-09-26), so
// only a whole quarter or more behind the company counts as stopped.
const QUARTER_MS = 45 * 864e5;
// A focused series that stops before the rest of the chart (ASML's bookings end 2025Q4), or
// before the company's newest quarter when nothing else on the chart runs on (NFLX's paid
// memberships end 2024Q4), says so in the card's notes, so its figures do not read as current.
function opStopLine(c, last) {
  const ends = (c.traces || []).flatMap((t) => (t.points || []).filter((x) => isNum(x.v))).sort((a, b) => String(a.end).localeCompare(String(b.end)));
  const chartLast = ends.at(-1), co = companyLastQuarter();
  if (chartLast && String(last.end) < String(chartLast.end)) return `Last reported ${last.p}; the chart runs to ${chartLast.p}.`;
  if (co && parseD(co.end) - parseD(last.end) > QUARTER_MS) return `Last reported ${last.p}; the company has reported to ${co.p}.`;
  return null;
}
// The focused band's notes: the breaks its * figures cross, and an early stop.
function opBandNotes(c, chip) {
  const rows = opRows(chip?.points), last = rows.at(-1);
  if (!last || !isNum(last.v)) return [];
  const spans = chip.measure === "amount" ? cagrSpans(rows, last) : opChangeSpans(rows, last);
  return [crossLine(spans), opStopLine(c, last)].filter(Boolean);
}
function opBand(c, chip) {
  if (!chip) return null;
  const rows = opRows(chip.points), last = rows[rows.length - 1];
  if (!last || !isNum(last.v)) return null;
  if (chip.measure !== "amount") return opChangeBand(chip, rows, last);
  const spans = cagrSpans(rows, last);
  const val = opAxisVal(last.v, chip.axis);
  const latest = h("div", { class: "citem", title: `${last.p}: ${val}` },
    h("span", { class: "clab" }, `Latest ${last.p}`), h("b", {}, val));
  if (spans.some(({ y, start, end }) => isNum(cagr(start, end, y)))) return cagrBand(spans);
  // No span has a number (a negative latest, or too short a history): the latest level
  // first, then the five "—" spans with their reasons.
  return h("div", { class: "cagr", role: "group", "aria-label": "Latest value and CAGR" }, [latest, ...spans.map(cagrCell)]);
}
// Operations hover (decision 242): one card per hovered period instead of Plotly's label per
// trace, which scatter and overlap on stacked charts. Rows come from the export, so a period
// outside the visible window still reads the same. Order: Total, stacked bars top to bottom,
// other amounts, then rates under a divider; the focused chip's row is tinted.
function opHoverModel(c, chips, p, focus) {
  const kind = Object.fromEntries((c.traces || []).map((t) => [t.name, t.kind]));
  const at = (ch) => (ch.points || []).find((x) => x.p === p);
  const value = (ch, pt) => {
    const ax = ch.measure === "pct" ? { ...ch.axis, decimals: 1 } : { ...ch.axis, decimals: Math.max(1, ch.axis.decimals ?? 1) };
    return opAxisVal(pt.v, ax) + (SRC_TAG[pt.src] ?? "");
  };
  const row = (ch) => {
    const pt = at(ch);
    return pt && isNum(pt.v) ? { name: ch.label, color: ch.color, swatch: ch.total || kind[ch.label] === "bar" ? "box" : kind[ch.label] === "dots" ? "dot" : "line",
      value: value(ch, pt), total: !!ch.total, on: ch.key === focus } : null;
  };
  const parts = new Set(opStackParts(c).map((t) => t.name));
  const totals = chips.filter((ch) => ch.total), stacked = chips.filter((ch) => !ch.total && parts.has(ch.key)).reverse();
  const rest = chips.filter((ch) => !ch.total && !parts.has(ch.key));
  const top = [...totals, ...stacked, ...rest.filter((ch) => ch.measure === "amount")].map(row).filter(Boolean);
  const rates = rest.filter((ch) => ch.measure !== "amount").map(row).filter(Boolean);
  const gaps = (c.traces || []).filter((t) => (t.gaps || []).some((g) => g.p === p)).map((t) => `${t.name}: not disclosed`);
  const end = (c.traces || []).flatMap((t) => t.points || []).find((x) => x.p === p)?.end || "";
  return { p, end, top, rates, gaps };
}
function opHoverCard(m) {
  const line = (r) => h("div", { class: `r${r.total ? " tot" : ""}${r.on ? " on" : ""}` },
    h("i", { class: r.swatch, style: `background:${r.total ? css("ink") : css(r.color)}` }), h("span", {}, r.name), h("b", {}, r.value));
  const across = [...m.top, ...m.rates].some((r) => r.value.endsWith("*"));
  return [h("div", { class: "hd" }, h("b", {}, m.p), h("span", {}, m.end)), ...m.top.map(line),
    m.rates.length ? h("hr") : "", ...m.rates.map(line), ...m.gaps.map((g) => h("div", { class: "gap" }, g)),
    across ? h("div", { class: "gap" }, "* across a restatement or acquisition: reported, not like-for-like") : ""];
}
// One card element per top layer: the page, or the modal dialog (a fixed element in the
// page would sit under the dialog's top layer).
const opTips = new Map();
function opTip(el) {
  const host = el.closest("dialog") || document.body;
  if (!opTips.has(host)) { const t = h("div", { class: "optip", role: "tooltip" }); host.append(t); opTips.set(host, t); }
  return opTips.get(host);
}
function opHideHover() {
  for (const t of opTips.values()) t.hidden = true;
  document.querySelectorAll(".opband").forEach((b) => { b.hidden = true; });
}
// The dialog reuses one chart div across draws, so the listeners go on once and read the
// latest draw's chart, chips, focus and column count.
const opHoverOf = new WeakMap();
function opWireHover(el, c, chips, getFocus, nCats) {
  const first = !opHoverOf.has(el);
  opHoverOf.set(el, { c, chips, getFocus, nCats });
  if (first) {
    el.on("plotly_hover", (ev) => opShowHover(el, ev));
    el.on("plotly_click", (ev) => opShowHover(el, ev)); // a tap sends a click, not a hover
    el.on("plotly_unhover", opHideHover);
  }
}
function opShowHover(el, ev) {
  const { c, chips, getFocus, nCats } = opHoverOf.get(el), wrap = el.closest(".plotwrap");
  const p = ev.points[0]?.x, m = wrap && p && opHoverModel(c, chips, p, getFocus());
  if (!m || (!m.top.length && !m.rates.length && !m.gaps.length)) return;
  // Public geometry only: the drag layer spans the plot area, and a point's bbox (Plotly's
  // hover event data) is in pixels from the chart's top-left corner.
  const area = el.querySelector(".nsewdrag")?.getBoundingClientRect(), box = ev.points.find((q) => q.bbox)?.bbox;
  if (!area || !box) return;
  const chart = el.getBoundingClientRect(), wr = wrap.getBoundingClientRect();
  const colW = area.width / Math.max(1, nCats), cx = chart.left + (box.x0 + box.x1) / 2;
  const band = wrap.querySelector(":scope > .opband") || wrap.appendChild(h("div", { class: "opband" }));
  Object.assign(band.style, { left: `${cx - wr.left - colW * 0.45}px`, width: `${colW * 0.9}px`, top: `${area.top - wr.top}px`, height: `${area.height}px` });
  band.hidden = false;
  const tip = opTip(el);
  tip.replaceChildren(...opHoverCard(m));
  tip.hidden = false;
  const tw = tip.offsetWidth, th = tip.offsetHeight, gap = 8;
  let x = cx + colW * 0.45 + gap;
  if (x + tw > Math.min(chart.right, innerWidth - 4)) x = cx - colW * 0.45 - gap - tw; // flip left near the edge
  x = Math.max(4, Math.min(x, innerWidth - tw - 4)); // a narrow screen insets it rather than clip
  const y = Math.max(4, Math.min(area.top, innerHeight - th - 4));
  Object.assign(tip.style, { left: `${x}px`, top: `${y}px` });
}
function opChipRow(chips, focus, onPick) {
  if (chips.length < 2) return null; // a single visible series has no chips and no legend
  return h("div", { class: "fchips", role: "group", "aria-label": "Focus series" },
    ...chips.map((ch) => h("button", { class: "fchip", type: "button", "aria-pressed": String(ch.key === focus),
      onclick: () => onPick(ch.key) }, h("span", { class: "fsw", style: `background:${css(ch.color)}` }), ch.label)));
}

// A thin dashed marker at a basis or acquisition break, labelled at the top. The marker
// is only added when its period/date is inside the visible rows or window. `side` puts the
// label left or right of the line: a restatement and an acquisition can be close on a 10Y
// axis, and two centred labels drew over each other (seen on SNPS).
// `row` 1 lifts the label over its neighbour: a second deal soon after the first (MLM's two of
// 2026) drew over it. Two rows fit the 28-32px top margin charts give markers.
function marker(x, label, side, row = 0) {
  const xanchor = side === "left" ? "right" : side === "right" ? "left" : "center";
  return {
    shape: { type: "line", xref: "x", x0: x, x1: x, yref: "paper", y0: 0, y1: 1,
      line: { color: css("muted"), width: 1, dash: "dash" } },
    annotation: { xref: "x", x, yref: "paper", y: 1, yanchor: "bottom", yshift: 12 * row, text: label, xanchor,
      showarrow: false, font: { size: 10, color: css("muted") }, bgcolor: css("panel") },
  };
}
// Period charts mark restatements only: there the figures themselves change. Deals are named in the
// card's notes and by the open YoY markers; their labels crowded small cards (Lue, Dec 24).
function basisMarkers(rows, firstPeriod = rows[0]?.p) {
  const B = D.bases, out = { shapes: [], annotations: [] };
  if (!B || !rows.length) return out;
  const add = (x, label, side) => {
    if (x == null || x < firstPeriod) return;
    const m = marker(x, label, side);
    out.shapes.push(m.shape);
    out.annotations.push(m.annotation);
  };
  // The label runs toward the middle: Plotly widens a category axis to fit text past its edge.
  const start = rows.findIndex((r) => r.p >= firstPeriod);
  const half = (start + rows.length - 1) / 2;
  for (const r of B.restatements || []) {
    const i = rows.findIndex((x, k) => k > 0 && keyBasis(x.k) === r.id && keyBasis(rows[k - 1].k) !== r.id);
    if (i > 0) add(rows[i].p, `restated: ${r.id.replace(/_/g, " ")}`, i < half ? "right" : "left");
  }
  return out;
}
function dateBasisMarkers(dates, idx) {
  const B = D.bases, out = { shapes: [], annotations: [] };
  if (!B || !idx.length) return out;
  const lo = dates[idx[0]], hi = dates[idx[idx.length - 1]];
  // Plotly widens a date axis to fit annotation text; pin it to the data instead.
  out.xaxis = { range: [plotDate(lo), plotDate(hi)] };
  const add = (d, label, side, row) => {
    if (d < lo || d > hi) return;
    const m = marker(d, label, side, row);
    out.shapes.push(m.shape);
    out.annotations.push(m.annotation);
  };
  for (const r of B.restatements || []) add(parseD(r.first_filing), `restated: ${r.id.replace(/_/g, " ")}`, "left");
  for (const [n, a] of (B.acquisitions || []).entries()) add(parseD(a.closed), a.label, "right", n % 2);
  return out;
}
// Break a level line (margins, multiples) only at a restatement: an acquisition changes
// what a growth rate means, not a level, so the line runs on across it (decision 99).
const sameBasis = (a, b) => keyBasis(a) === keyBasis(b);
// Contiguous runs sharing one basis: each run is its own line so the line breaks between
// bases without dropping the first value on the new basis.
function basisRuns(rows) {
  const runs = [];
  let start = 0;
  for (let i = 1; i < rows.length; i++) {
    if (!sameBasis(rows[i].k, rows[i - 1].k)) { runs.push([start, i]); start = i; }
  }
  runs.push([start, rows.length]);
  return runs;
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
  : { get: () => rangeOf(spec.id, spec.def, spec.ranges || RANGES), set: (r) => setRange(spec.id, r) });
const specTitle = (spec, rng) => (typeof spec.title === "function" ? spec.title(rng) : spec.title);
// The title, as a term when the card has one: its box carries the card's notes (titleNotes).
const cardTitle = (spec, rng) => (spec.term ? term(specTitle(spec, rng), spec.term) : specTitle(spec, rng));
// Before each draw: the chart div starts with only the spec's own note (the dialog reuses its div).
const resetNotes = (el, spec) => { cardNotes.delete(el); setNotes(el, "spec", [spec.note]); };
function chartCard(spec) {
  const rng = specRange(spec).get();
  const el = h("div", { class: "chart" + (spec.tall ? " tall" : ""), style: spec.height ? `height:${spec.height}` : null });
  const sub = typeof spec.sub === "function" ? spec.sub(rng) : spec.sub;
  const card = h("div", { class: "card chartcard", style: spec.style || null },
    h("div", { class: "cardhead" }, h("h3", {}, cardTitle(spec, rng)),
      h("div", { class: "cardtools" }, (spec.range || noRange(spec)) ? "" : rangeSelect(spec.id, rng, spec.ranges || RANGES))),
    sub ? h("p", { class: "sub" }, sub) : "",
    spec.extra || "", el, spec.after || "");
  resetNotes(el, spec);
  askedRange.set(el, rng);
  let down = null;
  card.addEventListener("pointerdown", (e) => { down = [e.clientX, e.clientY]; });
  card.addEventListener("click", (e) => {
    // Controls inside the card act on their own (a details toggle opens its table, not the dialog).
    if (e.target.closest("select, button, input, .seg, a, details, table, .scroll, .legend, .legendtoggle")) return;
    if (down && Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 6) return; // a zoom drag, not a click
    expandChart(spec);
  });
  queueMicrotask(() => spec.draw(el, rng));
  return card;
}
function expandChart(spec) {
  const dlg = $("#expand"), segEl = $("#expand-range"), rg = specRange(spec), rng = rg.get();
  const pop = $("#termpop");
  if (pop.matches(":popover-open")) pop.hidePopover();
  $("#expand-title").replaceChildren(cardTitle(spec, rng));
  $("#expand-sub").textContent = (typeof spec.sub === "function" ? spec.sub(rng) : spec.sub) || "";
  segEl.replaceChildren(...(spec.ranges || RANGES).map((r) => h("button", {
    "aria-pressed": r === rng ? "true" : "false",
    onclick: () => { rg.set(r); refresh(); expandChart(spec); },
  }, r)));
  if (!dlg.open) {
    // Content outside a modal dialog is inert, even the popover opened from its title.
    dlg.append(pop);
    dlg.showModal();
  }
  dlg.querySelectorAll(":scope > .cagr, :scope > .fchips").forEach((n) => n.remove()); // reused; the new chart may have none
  resetNotes($("#expand-chart"), spec);
  askedRange.set($("#expand-chart"), rng);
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
const normalizeDensity = (d) => (d === "comfortable" ? "comfortable" : "compact");
const densityColumns = (d) => (normalizeDensity(d) === "comfortable" ? 2 : 3);
// Apply one density choice and (unless restoring) remember it for the next visit.
function applyDensity(d, persist = true) {
  density = normalizeDensity(d);
  document.documentElement.dataset.density = density;
  if (persist) try { localStorage.setItem("terminal.density", density); } catch (e) { /* private mode */ }
}
function restoreDensity() {
  let saved = null;
  try { saved = localStorage.getItem("terminal.density"); } catch (e) { /* private mode */ }
  applyDensity(saved, false);
}
function renderDensity() {
  const el = $("#density");
  if (!el) return;
  el.replaceChildren(...Object.entries(DENSITIES).map(([val, text]) => h("button", {
    type: "button", "aria-pressed": density === val ? "true" : "false",
    title: `${text}: ${densityColumns(val)} chart columns on wide screens`,
    onclick: () => { applyDensity(val); refresh(); },
  }, text)));
}
function renderControls() {
  $("#ticker").value = state.t; // every path that changes state.t (dropdown, hash, storage) ends here
  seg($("#view"), D.cadence === "H" ? { ...VIEWS, quarterly: "Half-yearly" } : VIEWS, "v");
  renderDensity();
  $("#tabs").replaceChildren(...Object.entries(TABS).map(([k, t]) => h("button", {
    role: "tab", "aria-selected": state.tab === k ? "true" : "false", onclick: () => { state.tab = k; save(); refresh(); },
  }, t)));
  document.querySelectorAll(".tab").forEach((s) => s.classList.toggle("on", s.id === `tab-${state.tab}`));
}
// When the price is from: the trading day of the last close (a UTC-midnight date, so shown in
// UTC; local time would show the evening before), and when this copy was built, in Pacific
// time. The build time is the real one, not the schedule: GitHub can start the job late.
const CLOSE_DAY = new Intl.DateTimeFormat("en-US", { weekday: "short", month: "short", day: "numeric", timeZone: "UTC" });
const BUILT_AT = new Intl.DateTimeFormat("en-US", { month: "short", day: "numeric", hour: "numeric", minute: "2-digit",
  timeZone: "America/Los_Angeles", timeZoneName: "short" });
function builtLine(M) {
  if (!M.generated) return null;
  // The hosted copy (built with --no-private) is rebuilt by the cron in .github/workflows/nightly.yml.
  const hosted = M.private === false;
  return h("span", { class: "built", title: hosted ? "Rebuilt every night at 04:59 UTC (8:59 PM PST, 9:59 PM PDT); GitHub may start it a few minutes late." : null },
    `Updated ${BUILT_AT.format(new Date(M.generated))}${hosted ? " · rebuilt nightly" : ""}`);
}
function renderHeader() {
  const px = prices(), q = $("#quote");
  const parts = [h("span", { class: "name" }, D.name)];
  if (px.length) {
    const [day, close] = px[px.length - 1];
    parts.push(h("span", {}, h("span", { class: "px num" }, `$${fmtN(close)}`), " ", h("span", { class: "asof" }, `close ${CLOSE_DAY.format(day)}`)));
  } else parts.push(h("span", { class: "note" }, "no prices loaded"));
  parts.push(builtLine(window.TERMINAL_MANIFEST));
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
      id: "ov:price", title: "Price", tall: true,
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
    // [label, value, glossary key, value tooltip]
    const half = D.cadence === "H", ry = yoyCell(s, "revenue_yoy_q", "revenue"), ey = yoyCell(s, "earnings_yoy_q", "net_income");
    const rows = [
      ["Market cap", fmtMoney(s.market_cap), "market_cap"], ["Enterprise value", fmtMoney(s.enterprise_value), "enterprise_value"],
      ["P/E (TTM)", fmtX(s.pe_ttm), "pe_ttm"], ["P/S (TTM)", fmtX(s.ps_ttm), "ps_ttm"], ["EV/EBITDA (TTM)", fmtX(s.ev_ebitda_ttm), "ev_ebitda_ttm"], ["P/B", fmtX(s.pb), "pb"],
      ["FCF yield", fmtPct(s.fcf_yield, 2, false), "fcf_yield"], ["SBC-adjusted FCF yield", fmtPct(s.sbc_adj_fcf_yield, 2, false), "sbc_adj_fcf_yield"],
      ["SBC as % of FCF", fmtPct(s.sbc_pct_fcf, 1, false), "sbc_pct_fcf"], ["Operating margin (TTM)", fmtPct(s.operating_margin, 1, false), "operating_margin"],
      ["Net margin (TTM)", fmtPct(s.net_margin, 1, false), "net_margin"], [`Revenue growth (${half ? "half" : "Q"}, YoY)`, ry.text, "revenue_yoy_q", ry.title],
      [`Earnings growth (${half ? "half" : "Q"}, YoY)`, ey.text, "earnings_yoy_q", ey.title], ["Cash", fmtMoney(s.cash), "cash"], ["Total debt", fmtMoney(s.total_debt), "total_debt"],
      ["Net cash (debt)", fmtMoney(s.net_cash), "net_cash"], ["10-year Treasury", fmtPct(s.treasury_10y, 2, false), "treasury_10y"],
      ["SBC-adj. FCF yield − 10Y", fmtPct(s.sbc_adj_fcf_yield_minus_10y, 2), "sbc_adj_fcf_yield_minus_10y"],
    ];
    right.append(h("div", { class: "card" }, h("h3", {}, `Metrics${adjItems().length ? ` (${adjNote()})` : ""}`),
      h("p", { class: "sub" }, `As of ${s.date}; fundamentals from ${s.basis_quarter} (filed ${s.basis_filed}).${mixedTtmNote(s)}`),
      h("table", {}, h("tbody", {}, rows.map(([k, v, g, t]) => h("tr", {}, h("td", {}, term(k, g)), h("td", t ? { class: "n", title: t } : { class: "n" }, v))))),
      ...[crossLine([ry, ey])].filter(Boolean).map((n) => h("p", { class: "sub" }, n))));
  }
}

// Quarterly YoY on Overview, one rule with the Financials YoY line (decision 243): across a
// restatement or acquisition it is shown as reported and marked *, naming the break; "—" only
// when there is nothing to compare with, and the tooltip says why.
function yoyCell(s, key, metric) {
  const fp = s.basis_quarter, prev = yearAgo(fp), v = s[key], K = D.valuation_keys || {};
  if (isNum(v)) {
    const named = s[`${key}_x`] ? crossedBreaks([K[prev]], K[fp]) : [];
    const crossed = s[`${key}_x`] && !named.length ? ["a basis break"] : named;
    return { text: fmtPct(v) + (crossed.length ? "*" : ""), crossed,
      title: `${fp} vs ${prev}` + (crossed.length ? `, across ${crossed.join("; ")}: reported, not like-for-like` : "") };
  }
  const B = adjBases(), a = B[fp]?.[metric], b = B[prev]?.[metric], what = metric === "revenue" ? "revenue" : "net income";
  const why = !isNum(a) ? `no ${fp} ${what}` : !isNum(b) ? `no ${prev} ${what} to compare with`
    : `${prev} ${what} is not above zero (${fmtMoney(b)}): growth from it is not meaningful`;
  return { text: fmtPct(null), crossed: [], title: why };
}

// A TTM that spans a restatement the company file lets it cross (decision 215): name both
// bases, so the margins and multiples above read as a mix, not a like-for-like year.
function mixedTtmNote(s) {
  if (!s.ttm_mixed) return "";
  const r = (D.bases?.restatements || []).filter((x) => x.quarterly_from <= s.basis_quarter)
    .sort((a, b) => (a.quarterly_from < b.quarterly_from ? 1 : -1))[0];
  return r ? ` TTM figures mix bases: quarters before ${r.quarterly_from} as first filed, from ${r.quarterly_from} ${r.label}.` : " TTM figures mix two bases.";
}

// ---- financials ------------------------------------------------------------------------
// `unit` is what scale() divides into: "$M" and "M shares" are millions, "$" a per-share amount.
function finPlot(el, traces, unit, lay) {
  const base = { gridcolor: css("line"), ...lay.yaxis };
  if (unit === "%") {
    plot(el, traces, { ...lay, yaxis: { ...base, ticksuffix: "%" } });
    return;
  }
  const millions = unit === "$M" || unit === "M shares";
  const amounts = traces.filter((t) => !t.yaxis || t.yaxis === "y");
  const peak = millions ? Math.max(0, ...amounts.flatMap((t) => t.y.filter(isNum).map(Math.abs))) : 0;
  const [div, suffix] = !millions ? [1, ""] : peak >= 1e6 ? [1e6, "T"] : peak >= 1e3 ? [1e3, "B"] : [1, "M"];
  // Use one unit per axis, as on Operations. Keep the original values for the hovers.
  const scaled = div === 1 ? traces : traces.map((t) => {
    if (!amounts.includes(t)) return t;
    return { ...t, y: t.y.map((v) => (isNum(v) ? v / div : null)), customdata: t.y,
      hovertemplate: t.hovertemplate.replace("%{y:", "%{customdata:") };
  });
  // Share counts tick like money without the dollar sign (4B, 500M), so no axis title either.
  plot(el, scaled, { ...lay, yaxis: { ...base, ...opAxis({ prefix: unit === "M shares" ? "" : "$", suffix }) } });
}
// The first reported value on either axis sets the shared edge of a multi-series chart.
function finWindow(groups) {
  const first = groups.flatMap((rows) => {
    const row = rows.find((r) => isNum(r.v));
    return row ? [row.p] : [];
  }).sort()[0];
  return { first, shown: groups.map((rows) => rows.filter((r) => r.p >= first)) };
}
// An empty Financials card, with the reason company.yaml gives for the blank (decision 310).
const finEmpty = (metric, text = "Not reported") => {
  const why = D.blank_reasons?.[metric];
  return h("div", { class: "empty" }, text, why && h("div", { class: "why" }, why));
};
// The sentence company.yaml puts under a card's title (card_notes), by the card's term.
const finSub = (term) => D.card_notes?.[term];
const ebitdaGapLine = (gap) => `EBITDA is blank where a part is not filed (latest: ${gap.period} ${gap.missing}).`;
function drawFin(el, rng, metric, title, color) {
  const rows = series(metric, state.v, rng);
  const gap = metric === "ebitda" ? D.financials?.ebitda_gap : null;
  // Periods with no value at all (BAM files no operating income) read as not reported;
  // filed zeros only (Amazon pays no dividend) as none.
  if (!rows.some((r) => isNum(r.v))) {
    const annual = series(metric, "annual", "All").some((r) => isNum(r.v));
    // A quarterly card that does not show the gap quarter cannot name it (decision 247).
    const namesPeriod = gap && (state.v !== "quarterly" || rows.some((r) => r.p === gap.period));
    el.replaceChildren(finEmpty(metric,
      state.v !== "annual" && annual ? "Not reported in this view; see Annual"
        : gap ? `Not reported: ${namesPeriod ? `${gap.period} ` : ""}${gap.missing} not filed`
        : "Not reported"));
    return;
  }
  if (rows.every((r) => !isNum(r.v) || r.v === 0)) { el.replaceChildren(h("div", { class: "empty" }, "None: zero in every period shown")); return; }
  barWithGrowth(el, rows, metric, color, title.split(" (")[0]);
  // In quarterly, only when the blank quarter shown is the gap itself, not a later window that has no value yet.
  if (gap && rows.some((r) => !isNum(r.v)) && (state.v !== "quarterly" || rows.some((r) => r.p === gap.period && !isNum(r.v))))
    setNotes(el, "ebitda", [ebitdaGapLine(gap)]);
}
function finCard(metric, title, color) {
  if (metric === "ebitda" && D.financials?.ebitda_build) return ebitdaCard(title);
  return chartCard({
    id: `fin:${metric}`, title, term: metric, sub: finSub(metric),
    draw: (el, rng) => drawFin(el, rng, metric, title, color),
  });
}
// EBITDA / Build switch (decision 247): Build sets the definition's parts side by side so a
// part the company never filed shows as — while the total stays blank.
let ebitdaMode = "ebitda";
function ebitdaCard(title) {
  const segEl = h("div", { class: "seg small", style: "flex-wrap:wrap;margin:4px 0 6px" });
  segEl.replaceChildren(...[["ebitda", "EBITDA"], ["build", "Build"]].map(([id, label]) => h("button", {
    "aria-pressed": id === ebitdaMode ? "true" : "false",
    onclick: (e) => { e.stopPropagation(); ebitdaMode = id; refresh(); } }, label)));
  return chartCard({
    id: "fin:ebitda", title, term: "ebitda", sub: finSub("ebitda"), extra: segEl,
    draw: (el, rng) => (ebitdaMode === "build" ? drawEbitdaBuild(el, rng) : drawFin(el, rng, "ebitda", title, "accent")),
  });
}
function drawEbitdaBuild(el, rng) {
  const parts = [["operating_income", "Operating income"], ["depreciation", "Depreciation"], ["intangible_amortization", "Intangible amortization"]];
  const eb = series("ebitda", state.v, rng), maps = parts.map(([m]) => new Map(series(m, state.v, rng).map((r) => [r.p, r.v])));
  if (!eb.some((r) => isNum(r.v)) && !maps.some((m) => [...m.values()].some(isNum))) { el.replaceChildren(h("div", { class: "empty" }, "Not reported")); return; }
  const cell = (v) => fmtN(isNum(v) ? v / 1e6 : null, 0);
  const rows = [...eb].reverse().map((r) => [r.p, ...maps.map((m) => cell(m.get(r.p))), cell(r.v)]);
  el.replaceChildren(h("div", { class: "scroll ebitda-build", style: "height:100%;max-height:none" },
    table(["Period", ...[...parts.map(([, name]) => name), "EBITDA"].map((name) => `${name} ($M)`)], rows, [1, 2, 3, 4])));
  const gap = D.financials?.ebitda_gap;
  setNotes(el, "ebitda", [gap && ebitdaGapLine(gap)]);
}
// Toggle cards (like Qualtrim's FCF chart): one card, several views; "& SBC" puts SBC
// bars right next to the metric. The choice is kept for the session, not in the URL.
const TOGGLES = {
  "@fcf": { title: "Free cash flow", term: "fcf", modes: [
    ["fcf", "FCF", ["fcf"]], ["fcf_ps", "FCF per share", ["fcf_per_share"]], ["fcf_sbc", "FCF & SBC", ["fcf", "sbc"]],
    ["adj", "SBC adj. FCF", ["fcf_ex_sbc"]], ["adj_ps", "SBC adj. FCF per share", ["fcf_ex_sbc_per_share"]]] },
  "@owner": { title: "Owner EPS", term: "owner_eps", modes: [
    ["owner", "Owner EPS", ["owner_eps"]], ["owner_sbc", "Owner EPS & SBC", ["owner_eps", "sbc_after_tax_per_share"]],
    ["full", "+ amortization", ["owner_eps_full"]]],
    // No "minus SBC" mode: diluted EPS already has stock pay expensed, so taking it off again
    // is the double count framework 4.2.2 forbids (decision 100). The definitions are in the
    // owner_eps glossary entry.
  },
};
const toggleMode = { "@fcf": "fcf_sbc", "@owner": "owner_sbc" };
// A mode is offered only when the company has the numbers (Netflix tags no amortization).
const hasValues = (m) => ((D.series[m] || {})[`reported.${state.v}`] || []).some((r) => isNum(r.v));
function toggleCard(key) {
  const T = TOGGLES[key], modes = T.modes.filter((m) => m[2].every(hasValues));
  const mode = modes.find((m) => m[0] === toggleMode[key]) || modes[0];
  // No mode has numbers in this view (BN's TTM: a half-year filer read as quarters).
  if (!mode) return chartCard({ id: `toggle:${key}`, title: T.title, term: T.term,
    draw: (el) => el.replaceChildren(finEmpty(T.modes[0][2][0])) });
  const segEl = h("div", { class: "seg small", style: "flex-wrap:wrap;margin:4px 0 6px" });
  segEl.replaceChildren(...modes.map(([id, label]) => h("button", { "aria-pressed": id === mode[0] ? "true" : "false",
    onclick: (e) => { e.stopPropagation(); toggleMode[key] = id; refresh(); } }, label)));
  return chartCard({
    id: `toggle:${key}`, title: T.title, term: T.term, sub: finSub(T.term), extra: segEl,
    draw: (el, rng) => {
      const metrics = mode[2], groups = metrics.map((m) => series(m, state.v, rng)), [rows0] = groups;
      const { first, shown } = finWindow(groups);
      if (!first) { el.replaceChildren(h("div", { class: "empty" }, "Not reported")); return; }
      if (metrics.length === 1) { barWithGrowth(el, rows0, metrics[0], "green", mode[1]); return; }
      const [k, unit] = scale(metrics[0]), names = { fcf: "FCF", sbc: "SBC", owner_eps: "Owner EPS", sbc_after_tax_per_share: "SBC after tax / share" };
      const mk = basisMarkers(rows0, first);
      finPlot(el, metrics.map((m, i) => { const rs = shown[i]; return { type: "bar", name: names[m] || m, x: rs.map((r) => r.p), y: rs.map((r) => (isNum(r.v) ? r.v / k : null)),
        marker: { color: css(i ? "violet" : "green") }, hovertemplate: `${names[m] || m} %{y:,.3f} ${unit}<extra></extra>` }; }), unit,
      { showlegend: true, barmode: "group", xaxis: finCategoryAxis(), shapes: mk.shapes, annotations: mk.annotations,
        ...(mk.shapes.length && { margin: { t: 32 } }) });
      addCagrRow(el, metricCagrSpans(metrics[0])); // the primary metric; the second bar is the SBC comparison
    },
  });
}
function multiCard(title, metrics, kind, pctOf, termKey) {
  const palette = ["accent", "orange", "green", "violet", "red"];
  return chartCard({
    id: `multi:${title}`, title, term: termKey, sub: finSub(termKey),
    draw: (el, rng) => {
      const base = pctOf ? Object.fromEntries(series(pctOf, state.v, rng).map((r) => [r.p, r.v])) : null;
      const names = Object.values(metrics);
      const groups = Object.keys(metrics).map((m) => {
        const rows = series(m, state.v, rng), k = pctOf ? 1 : 1e6;
        return rows.map((r) => ({ ...r, v: !isNum(r.v) ? null
          : pctOf ? (isNum(base[r.p]) && base[r.p] ? (100 * r.v) / base[r.p] : null) : r.v / k }));
      });
      const { first, shown } = finWindow(groups);
      if (!first) { el.replaceChildren(h("div", { class: "empty" }, "Not reported")); return; }
      const traces = shown.flatMap((rows, i) => {
        const name = names[i], y = rows.map((r) => r.v);
        if (kind !== "line") return [{ type: "bar", x: rows.map((r) => r.p), y, name, marker: { color: css(palette[i]) }, hovertemplate: `${name} %{y:,.0f} ${pctOf ? "%" : "$M"}<extra></extra>` }];
        const runs = basisRuns(rows);
        return runs.map(([a, b], j) => ({ type: "scatter", mode: "lines+markers", x: rows.slice(a, b).map((r) => r.p), y: y.slice(a, b),
          name, legendgroup: name, showlegend: j === 0, line: { color: css(palette[i]) }, hovertemplate: `${name} %{y:,.1f}${pctOf ? "%" : ""}<extra></extra>` }));
      });
      const mk = basisMarkers(groups[0], first);
      finPlot(el, traces, pctOf ? "%" : "$M", { showlegend: true, barmode: "group", xaxis: finCategoryAxis(), shapes: mk.shapes, annotations: mk.annotations,
        ...(mk.shapes.length && { margin: { t: 32 } }) });
    },
  });
}
// A shorter first trace must not put early periods from another trace at the end.
const finCategoryAxis = () => ({ ...CAT(), categoryorder: "category ascending" });
// The filed cost lines stacked, with the total (revenue - operating income, derived) as
// a tick over each bar; the CAGR band is the total's. In 11 quarters of 2015-2019 the filed
// parts do not add up to the derived total (DATA_NOTES), so the tick can sit off the stack.
// What the total holds beyond the drawn lines, per period (decision 310). Blank for a rounding
// gap, where no line is drawn at all (CP: the total alone says it), and where the lines pass the
// total because a gain was booked against costs.
const OTHER_COSTS_MIN = 0.005;
const otherCosts = (tot, partRows) => tot.map((r) => {
  const drawn = partRows.map((rs) => rs.find((x) => x.p === r.p)?.v).filter(isNum);
  const rest = isNum(r.v) && drawn.length ? r.v - drawn.reduce((a, b) => a + b, 0) : null;
  return { p: r.p, v: rest > OTHER_COSTS_MIN * Math.abs(r.v) ? rest : null };
});
// What the Exclude switches took off the total but off no line, because no filing says which line
// holds the item (adjustments.yaml cost_lines). Drawn as a part of its own, below zero for a
// charge, so that the parts add up to the total without guessing a line.
const asReported = (rows) => rows.map((r) => ({ ...r, v: isNum(r.was) ? r.was : r.v }));
// An item the statement prints as a cost line of its own (own_line) is drawn in Other costs, so
// excluding it takes it out of there: what each period's Other costs loses.
const ownLineExcluded = (p) => adjItems().filter((a) => a.own_line).reduce((sum, a) => sum + (a.effects.total_costs?.[state.v]?.[p] || 0), 0);
const lessOwnLines = (other) => other.map((r) => {
  const left = isNum(r.v) ? r.v - ownLineExcluded(r.p) : null;
  return { p: r.p, v: Math.abs(left) >= 1 ? left : null }; // under $1 is float noise
});
const unplacedCosts = (tot, partRows) => {
  const moved = (r) => (isNum(r?.was) ? r.v - r.was : 0);
  return tot.map((r) => {
    const lines = partRows.map((rs) => rs.find((x) => x.p === r.p)).filter((x) => isNum(x?.v));
    const rest = moved(r) - lines.reduce((a, x) => a + moved(x), 0) + ownLineExcluded(r.p);
    return { p: r.p, v: lines.length && Math.abs(rest) >= 1 ? rest : null }; // under $1 is float noise
  });
};
function costsCard() {
  // SG&A is the one combined line some companies file instead of marketing and G&A; the export
  // blanks it where either of those has a value, so no cost is stacked twice (decision 310).
  const parts = [["cost_of_revenue", "Cost of revenue"], ["sga", "SG&A"], ["marketing", "Marketing"], ["tech_dev", "Tech & development"], ["g_and_a", "General & admin"], ["personnel", "Compensation"],
    ["fulfillment", "Fulfillment"]];
  // Compensation takes cost of revenue's color: a statement lists it apart only where it has no
  // cost of revenue (concept_overrides `personnel`, BAM). Fulfillment takes SG&A's: Amazon prints
  // marketing and G&A apart, so it has no SG&A line.
  const palette = ["accent", "orange", "teal", "green", "violet", "accent", "orange"];
  return chartCard({
    id: "fin:costs", title: "Costs and expenses", term: "total_costs", sub: finSub("total_costs"),
    draw: (el, rng) => {
      const total = series("total_costs", state.v, rng);
      const { first, shown } = finWindow([total, ...parts.map(([m]) => series(m, state.v, rng))]);
      if (!first) { el.replaceChildren(h("div", { class: "empty" }, "Not reported")); return; }
      const [tot, ...partRows] = shown;
      const bars = [...parts.map(([, name], i) => [name, partRows[i], palette[i]]), ["Other costs", lessOwnLines(otherCosts(asReported(tot), partRows.map(asReported))), "grey"],
        ["Excluded, line not given", unplacedCosts(tot, partRows), "red"]];
      const traces = bars.map(([name, rs, color]) => {
        return { type: "bar", name, x: rs.map((r) => r.p), y: rs.map((r) => (isNum(r.v) ? r.v / 1e6 : null)),
          marker: { color: css(color) }, hovertemplate: `${name} %{y:,.0f} $M<extra></extra>` };
      });
      const hasTot = tot.some((r) => isNum(r.v));
      // Lines the company does not tag stay out of the legend.
      for (let i = traces.length - 1; i >= 0; i--) if (!traces[i].y.some(isNum)) traces.splice(i, 1);
      if (hasTot) traces.push({ type: "scatter", mode: "markers", name: "Total", x: tot.map((r) => r.p), y: tot.map((r) => (isNum(r.v) ? r.v / 1e6 : null)),
        text: tot.map((r) => (isNum(r.yoy) ? `YoY ${fmtPct(r.yoy)}` : "YoY —")),
        marker: { symbol: "line-ew-open", size: 16, color: css("ink"), line: { width: 2, color: css("ink") } }, hovertemplate: "Total %{y:,.0f} $M · %{text}<extra></extra>" });
      const mk = basisMarkers(total, first);
      // Five long names do not fit one row, and Plotly then lays them out one per row (a
      // scrolling column in a compact card); fixed half-width entries wrap two to a row.
      finPlot(el, traces, "$M", { showlegend: true, legend: { orientation: "h", y: -0.18, traceorder: "normal", entrywidth: 0.5, entrywidthmode: "fraction" }, barmode: "relative", xaxis: finCategoryAxis(), shapes: mk.shapes, annotations: mk.annotations,
        ...(mk.shapes.length && { margin: { t: 32 } }) });
      addCagrRow(el, metricCagrSpans("total_costs"));
      // Total costs is revenue less operating income; without it the stack is only the lines
      // the company tags (BN: direct costs).
      setNotes(el, "costs", [!hasTot && "No total: no operating income is filed, so these bars may not be all costs."]);
    },
  });
}
function renderFinancials() {
  const root = $("#tab-financials"), panel = adjPanel();
  root.replaceChildren(...(panel ? [panel] : []),
    h("div", { class: "grid" }, FIN.map(([m, t, c]) => (m.startsWith("@") ? toggleCard(m) : finCard(m, t, c))),
    costsCard(),
    multiCard("Cash vs debt", { cash: "Cash", total_debt: "Total debt" }, "bar", null, "cash_debt"),
    multiCard("Margins (%)", { gross_profit: "Gross", operating_income: "Operating", net_income: "Net", fcf: "FCF" }, "line", "revenue", "margins")));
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
  const availableIdx = (rng, fields) => trimLeadingEmpty(windowIdx(rng), (i) => fields.some((k) => isNum(vh[k][i])));
  root.append(h("p", { class: "note" }, `Point in time, ${adjNote()}: each day uses the latest quarter already filed that day. A multiple is blank where its denominator is zero or negative.`));
  const grid = h("div", { class: "grid", style: "margin-top:12px" });
  root.append(grid);
  for (const [k, title] of [["pe_ttm", "P/E (TTM)"], ["p_fcf_ttm", "P/FCF (TTM)"], ["ps_ttm", "P/S (TTM)"], ["ev_ebitda_ttm", "EV/EBITDA (TTM)"]]) {
    // One window read for the sub line and the draw, so the label and the axis agree.
    const valWindow = (rng) => {
      const idx = availableIdx(rng, [k]), ys = idx.map((i) => vh[k][i]), vals = ys.filter(isNum).sort((a, b) => a - b);
      const mixed = new Set(idx.map((i) => keyBasis(vh.k?.[i]))).size > 1;
      return { idx, ys, vals, spiky: isSpiky(vals), mixed };
    };
    grid.append(chartCard({
      id: `val:${k}`, title, term: k,
      sub: (rng) => {
        const { ys, vals, spiky, mixed } = valWindow(rng);
        const cur = ys.filter(isNum).pop(), med = vals.length ? vals[Math.floor(vals.length / 2)] : null;
        return `current ${fmtX(cur)} · median ${fmtX(med)}${mixed ? " (mixed basis)" : ""}${spiky ? " · log scale" : ""}`;
      },
      draw: (el, rng) => {
        const { idx, ys, vals, spiky, mixed } = valWindow(rng);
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
        const mk = dateBasisMarkers(dates, idx);
        lay.shapes.push(...mk.shapes);
        lay.annotations = mk.annotations;
        if (mk.shapes.length) Object.assign(lay, { margin: { t: 28 }, xaxis: mk.xaxis });
        // Do not connect the line across a restatement (the multiple is recomputed on the
        // new basis from the first filing that reports it).
        const y = ys.map((v, j) => (j > 0 && !sameBasis(vh.k?.[idx[j]], vh.k?.[idx[j - 1]]) ? null : v));
        plot(el, [{ type: "scatter", mode: "lines", x: idx.map((i) => dates[i]), y, line: { color: css("accent") },
          customdata: idx.map((i) => vh.basis[i]), hovertemplate: `%{y:.1f}x · basis %{customdata}${mixed ? " · mixed basis" : ""}<extra></extra>` }], lay);
      },
    }));
  }
  grid.append(chartCard({
    id: "val:spread", title: "SBC-adjusted FCF yield vs 10-year Treasury (%)", term: "yield_vs_10y", tall: true, style: "grid-column:1/-1",
    draw: (el, rng) => {
      const idx = availableIdx(rng, ["sbc_adj_fcf_yield", "treasury_10y"]), mk = dateBasisMarkers(dates, idx);
      const brk = (arr) => arr.map((v, j) => (j > 0 && !sameBasis(vh.k?.[idx[j]], vh.k?.[idx[j - 1]]) ? null : v));
      plot(el, [
        { type: "scatter", mode: "lines", name: "SBC-adj FCF yield", x: idx.map((i) => dates[i]), y: brk(idx.map((i) => (isNum(vh.sbc_adj_fcf_yield[i]) ? vh.sbc_adj_fcf_yield[i] * 100 : null))), line: { color: css("green") } },
        { type: "scatter", mode: "lines", name: "10-year Treasury", x: idx.map((i) => dates[i]), y: idx.map((i) => (isNum(vh.treasury_10y[i]) ? vh.treasury_10y[i] * 100 : null)), line: { color: css("grey") } },
      ], { showlegend: true, shapes: mk.shapes, annotations: mk.annotations, ...(mk.shapes.length && { margin: { t: 32 }, xaxis: mk.xaxis }),
        yaxis: { ticksuffix: "%", gridcolor: css("line") } });
    },
  }));
}

// ---- framework ---------------------------------------------------------------------------
const table = (heads, rows, numeric = []) => h("table", {}, h("thead", {}, h("tr", {}, heads.map((x, i) => h("th", { class: numeric.includes(i) ? "n" : "" }, x)))),
  h("tbody", {}, rows.map((r) => h("tr", {}, r.map((c, i) => h("td", { class: numeric.includes(i) ? "n" : "" }, c))))));
const wideTableCard = (title, contents, key) => h("div", { class: "card wide-table" }, h("h3", {}, term(title, key)),
  h("div", { class: "table-overflow", tabindex: "0", role: "region", "aria-label": title }, contents));
const pill = (s) => h("span", { class: `pill ${String(s).split(" ")[0]}` }, s);

// A dated review is independent of the interactive chart view and what-if inputs.
// Core cash and EPS series are already USD. D.currency describes the original filing.
const RESEARCH_EPS_NOTE = "GAAP already expenses SBC. Full owner EPS adds back after-tax amortization without deducting SBC again.";
function researchCashTable(r) {
  const rows = [["Operating cash flow", "operating_cash_flow"], ["Cash PP&E additions", "capex"],
    ...(isNum(r.quarterly.software_spending) ? [["Spending on software", "software_spending"]] : []), ["Free cash flow", "fcf"], ["Stock-based compensation", "sbc"], ["FCF less SBC", "fcf_ex_sbc"]];
  return table(["Quarter", "USD millions"], rows.map(([label, key]) => {
    const v = r.quarterly[key];
    return [label, isNum(v) ? fmtN(v / 1e6, 0) : "—"];
  }), [1]);
}
function researchCash(r) {
  return [researchCashTable(r), h("p", { class: "note" }, r.definitions)];
}
function researchEpsTable(r) {
  const rows = [["GAAP diluted", "eps_diluted"], [r.clean_label, "owner_eps"],
    ["+ After-tax acquired-intangible amortization", "amortization_after_tax_per_share"], ["Full owner EPS", "owner_eps_full"]];
  return h("div", { class: "scroll" }, table(["EPS (USD)", "Quarter", "TTM"],
    rows.map(([label, k]) => [label, fmtN(r.quarterly[k], 6), fmtN(r.ttm[k], 6)]), [1, 2]));
}
function researchEps(r) {
  return [researchEpsTable(r), h("p", { class: "note" }, RESEARCH_EPS_NOTE)];
}
function businessReview(b) {
  return h("div", {},
    h("div", {}, h("strong", {}, "Filing facts: "), b.drivers),
    h("div", {}, h("strong", {}, "Peer comparison: "), b.peer_scope),
    h("div", {}, h("strong", {}, "Moat hypotheses: "), b.moat),
    h("strong", {}, "What would challenge the case?"),
    h("ul", { style: "margin:4px 0;padding-left:20px" }, b.questions.map(q => h("li", {}, q))));
}
function researchBasis(r) {
  // A scenario's fiscal label alone does not establish the end date of its earnings.
  const end = r.end ? ` ended ${r.end}` : "";
  const base = D.scenarios?.base_year;
  return `Full owner EPS (TTM${end}): ${fmtN(r.ttm.owner_eps_full, 6)} · Frozen ${base ? `FY${base} ` : ""}base EPS: ${fmtN(D.scenarios?.eps0)}`;
}
const researchPeriod = (r) => `FY${r.quarter.slice(2, 4)} Q${r.quarter.at(-1)}${r.end ? ` ended ${r.end}` : ""} · Reviewed ${r.reviewed}`;
const researchSub = (r) => [researchPeriod(r),
  r.stale && h("strong", { class: "warn" }, " · Stale snapshot: a newer quarter is available.")];
const firstSentence = (s) => {
  const t = String(s || "").trim(), i = t.indexOf(". ");
  return i > 0 ? t.slice(0, i + 1) : t;
};
const researchFact = (label, value, title) => h("div", { class: "rfact", title },
  h("span", { class: "rk" }, label), h("span", { class: "rv" }, value));
// The summary keeps the card's point (a handful of read-from-data facts, the warning or the
// stale notice) visible; every table, note and SEC link stays in the details disclosure.
function researchFacts(r, tab, warning, business) {
  if (warning) return [researchFact("Scenario basis", researchBasis(r))];
  if (tab === "overview") return r.status ? [researchFact("Status", r.status)] : [];
  if (tab === "operations") {
    const m = (k) => (isNum(r.quarterly?.[k]) ? `USD ${fmtN(r.quarterly[k] / 1e6, 0)}M` : "—");
    return [researchFact("Free cash flow", m("fcf")), researchFact("FCF less SBC", m("fcf_ex_sbc"))];
  }
  if (tab === "financials") {
    const eps = (k) => `Quarter ${fmtN(r.quarterly?.[k], 6)} · TTM ${fmtN(r.ttm?.[k], 6)}`;
    return [researchFact("GAAP diluted", eps("eps_diluted")),
      researchFact("Clean EPS", eps("owner_eps"), r.clean_label),
      researchFact("Full owner EPS", eps("owner_eps_full"), "Includes after-tax acquired-intangible amortization where tagged")];
  }
  if (business) {
    return [researchFact("Filing facts", firstSentence(business.drivers)),
      ...(Array.isArray(business.questions) ? [researchFact("Open questions", String(business.questions.length))] : [])];
  }
  return [];
}
function researchBody(r, tab, warning, business) {
  const body = h("div", { class: "rbody" });
  if (warning) body.append(h("strong", {}, researchBasis(r)), h("div", {}, warning));
  else if (tab === "overview") body.append(h("strong", {}, r.status), " ", r.question);
  else if (tab === "operations") body.append(...researchCash(r));
  else if (tab === "financials") body.append(...researchEps(r));
  if (business && warning) body.append(h("h3", {}, "Business review"));
  if (business) body.append(businessReview(business));
  const sources = researchSources(r);
  if (sources) body.append(sources);
  return body;
}
function researchCard(r, tab) {
  const warning = ["scenarios", "framework"].includes(tab) && r.scenario_warning;
  const business = ["company", "framework"].includes(tab) && r.business;
  const title = { overview: "Research status", operations: "Quarterly cash investment", financials: "Owner EPS bridge (USD)" }[tab];
  if (!title && !warning && !business) return null;
  const heading = warning ? "Scenario basis pending restatement" : title || "Business review";
  const facts = researchFacts(r, tab, warning, business);
  const hasSources = Object.keys(r.sources || {}).length > 0;
  const summary = h("summary", {},
    h("div", { class: "rtitle" },
      h("h3", { class: warning ? "warn" : null }, heading),
      h("span", { class: "rsub" }, ...researchSub(r))),
    facts.length ? h("div", { class: "rfacts" }, ...facts) : null,
    h("span", { class: "rtoggle" }, hasSources ? "Details & SEC sources" : "Details"));
  return h("section", { class: "card research", "aria-label": "Dated research" },
    h("details", { class: "rdetails" }, summary, researchBody(r, tab, warning, business)));
}
function researchSources(r) {
  const entries = Object.entries(r.sources || {});
  if (!entries.length) return null;
  return h("div", { class: "note rsrc" }, "SEC sources: ", entries.map(([label, href]) =>
    h("a", { href, target: "_blank", rel: "noopener noreferrer" }, label)));
}

// Update just the disclosure so opening it preserves chart zoom and keyboard focus.
const COMPACT_TABS = ["overview", "financials", "operations", "scenarios", "framework", "company"];
function toggleResearch(button, what, r) {
  const host = $("#research-panel"), active = $('#research-tools [aria-expanded="true"]');
  active?.setAttribute("aria-expanded", "false");
  host.replaceChildren();
  if (active === button) {
    button.focus();
  } else {
    button.setAttribute("aria-expanded", "true");
    const panel = researchPanelNode(what, r, () => button.click());
    host.append(panel);
    panel.focus({ preventScroll: true });
  }
}
const RESEARCH_TITLE = { eps: "EPS bridge (USD)", cash: "Quarterly cash investment", sources: "SEC sources",
  basis: "Forecast basis", stale: "Stale snapshot" };
function researchTools(tab, r) {
  if (!COMPACT_TABS.includes(tab)) return [];
  const out = [];
  const add = (what, label, warn = false) => out.push(h("button", {
    class: `rbtn${warn ? " warn" : ""}`, type: "button", "aria-expanded": "false",
    "aria-controls": "research-panel", onclick: (e) => toggleResearch(e.currentTarget, what, r),
  }, label));
  if (tab === "financials") add("eps", "EPS bridge");
  if (tab === "operations") add("cash", "Cash flow");
  if (["scenarios", "framework"].includes(tab) && r.scenario_warning)
    add("basis", `⚠ Forecast basis${r.stale ? " · stale" : ""}`, true);
  else if (r.stale) add("stale", "⚠ Stale snapshot", true);
  if (Object.keys(r.sources || {}).length) add("sources", "Sources");
  return out;
}
const infoNote = (text) => h("details", { class: "details" },
  h("summary", {}, "Info"), h("p", { class: "note" }, text));
function researchPanelBody(what, r) {
  if (what === "eps") return [researchEpsTable(r), infoNote(RESEARCH_EPS_NOTE)];
  if (what === "cash") return [researchCashTable(r), infoNote(r.definitions)];
  if (what === "sources") return [
    h("ul", { class: "rsrc-list" }, Object.entries(r.sources || {}).map(([label, href]) =>
      h("li", {}, h("a", { href, target: "_blank", rel: "noopener noreferrer" }, label)))),
    h("p", { class: "note" }, researchPeriod(r))];
  if (what === "stale") return [h("p", {}, ...researchSub(r))];
  if (what === "basis") return [h("p", {}, h("strong", {}, researchBasis(r))),
    r.scenario_warning ? h("p", {}, r.scenario_warning) : null,
    r.stale ? h("p", { class: "warn" }, "Stale snapshot: a newer quarter is available.") : null];
  return [];
}
function researchPanelNode(what, r, close) {
  return h("section", { class: "research-panel", tabindex: "-1", "aria-label": RESEARCH_TITLE[what],
    onkeydown: (e) => { if (e.key === "Escape") close(); } },
    h("div", { class: "rp-head" }, h("h3", {}, RESEARCH_TITLE[what]),
      h("button", { class: "rp-close", type: "button", "aria-label": "Close",
        onclick: close }, "✕")),
    ["cash", "eps"].includes(what) ? h("span", { class: "note" }, researchPeriod(r)) : null,
    ...researchPanelBody(what, r));
}
// Replace both hosts on render so a disclosure cannot follow a tab or company switch.
function renderResearch(tab, r) {
  const compact = r && r.presentation !== "cards";
  $("#research-panel").replaceChildren();
  $("#research-tools").replaceChildren(...(compact ? researchTools(tab, r) : []));
  if (r && !compact) {
    const review = researchCard(r, tab);
    if (review) $(`#tab-${tab}`).prepend(review);
  }
}

// Does the business pass the rules? A scorecard row, then one card per rule set. Numbers and
// status on screen; how each is computed in hovers and closed sections. Sections of the
// decision layer (tripwires, premises, decision log) show only once they have entries.
const GATE_TEXT = { pass: "pass", fail: "fail", report: "no limit", "n/a": "n/a" };
// A first sign (decision 318) says what it still needs before it is fired.
// The zero-width space lets a long metric name wrap at "_", so the other columns keep their room.
const tripwireRow = (r) => [pill(r.status),
  r.status === "first sign" ? [r.text, h("div", { class: "note" }, `Still needs ${r.needs}.`)] : r.text,
  fmtUnit(r.reading, r.unit), `${r.metric.replace(/^manual:/, "").replaceAll("_", "_\u200b")} ${r.comparison} ${fmtUnit(r.threshold, r.unit)}`,
  r.period || "—", r.next_read || "—"];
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
    stat(term("Quality gates", "quality_gates"), `${count("pass")} / ${F.gates.length} pass`, gateLine, count("fail") ? "down" : "up"),
    stat(term("Growth trend", "growth_trend"), tr.decelerating ? "Slowing" : "Steady", rd.length ? `${tr.metric} YoY ${fmtPts(rd[0][1], 1, false)} → ${fmtPts(rd[rd.length - 1][1], 1, false)}` : "",
      tr.status === "met" ? "down" : "", `Tripwire A: ${tr.quarters} straight decelerations totalling ≥ ${tr.threshold} points${isNum(tr.total_points) ? ` (here ${tr.total_points.toFixed(1)})` : ""}: ${tr.status}`),
    fy ? stat(term(`Owner EPS FY${fy.year}`, "owner_eps"), `$${fmtN(fy.owner_eps)}`, isNum(fy.owner_eps_full) ? `$${fmtN(fy.owner_eps_full)} + amortization` : "") : null,
    stat(term("Buybacks, last 4 quarters", "buybacks"), isNum(spent4) ? fmtMoney(spent4) : "—", isNum(sharesYoy) ? `diluted shares ${fmtPct(sharesYoy)} YoY` : "")));

  const grid = h("div", { class: "grid", style: "margin-top:16px" }); root.append(grid);
  // 2. Quality gates: one line each; the basis is the row's hover.
  grid.append(h("div", { class: "card" }, h("h3", {}, "Quality gates"),
    h("table", {}, h("tbody", {}, F.gates.map((g) => {
      const f = fmtGate(g);
      return h("tr", { title: g.basis + (g.detail ? `; ${g.detail}` : "") },
        h("td", {}, h("span", { class: `pill ${g.status}` }, GATE_TEXT[g.status] ?? g.status)), h("td", {}, term(g.label, g.id)),
        h("td", { class: "n" }, isNum(g.value) ? f(g.value) : "—"), h("td", { class: "n" }, isNum(g.threshold) ? `${g.comparison} ${f(g.threshold)}` : ""));
    })))));

  // 3. Owner EPS: the bridge for one fiscal year; the recent quarters (tax rate, status,
  // source) in a closed section.
  const qRows = F.owner_years.flatMap((y) => y.quarters.map((q) => [q.fiscal_period, fmtN(q.eps, 3), q.one_offs ? (q.one_offs > 0 ? "−" : "+") + fmtN(Math.abs(q.one_offs), 3) : "",
    h("b", {}, fmtN(q.owner_eps, 3)), isNum(q.tax_rate) ? fmtPct(q.tax_rate, 1, false) : "—", pill(q.status), q.status === "est" ? q.source : ""]));
  // The bridge is the definition: reported EPS, minus one-offs, = owner EPS (stock pay is
  // already expensed), plus amortization after tax where tagged. One fiscal year at a time (the card's selector), from the
  // same annual series as the Financials owner-EPS chart, which has the history.
  // Fiscal years and the last eight quarters, newest first; a quarter is read from the
  // quarterly series, a year from the annual one.
  const vals = (m, view) => Object.fromEntries(series(m, view, "All").filter((r) => isNum(r.v)).map((r) => [r.p, r.v]));
  const B = Object.fromEntries(["annual", "quarterly"].map((view) => [view,
    Object.fromEntries(["eps_diluted", "owner_eps", "owner_eps_full"].map((m) => [m, vals(m, view)]))]));
  const has = (view, p) => ["eps_diluted", "owner_eps"].every((m) => p in B[view][m]);
  const years = Object.keys(B.annual.owner_eps).filter((p) => has("annual", p)).sort().map((p) => `FY${p.slice(0, 4)}`);
  const quarters = Object.keys(B.quarterly.owner_eps).filter((p) => has("quarterly", p)).sort().slice(-8);
  const pick = (rng) => (rng.startsWith("FY") ? ["annual", `${rng.slice(2)}FY`] : ["quarterly", rng]);
  if (years.length) grid.append(chartCard({
    id: "fw:owner", title: (rng) => `Owner EPS ${rng}`, term: "owner_eps", ranges: [...years.slice().reverse(), ...quarters.slice().reverse()], def: years[years.length - 1],
    sub: "What a shareholder actually earns per share",
    after: h("details", { class: "details" }, h("summary", {}, "Quarters"),
      h("div", { class: "scroll" }, table(["Period", "EPS", "One-offs", "Owner EPS", "Tax rate", "Status", "Source"], qRows, [1, 2, 3, 4]))),
    draw: (el, rng) => {
      const [view, p] = pick(rng), V = B[view];
      const e = V.eps_diluted[p], o = V.owner_eps[p], f = V.owner_eps_full[p];
      // The last two steps only when the company tags amortization of acquired intangibles.
      const steps = [["Reported<br>EPS", "absolute", e], ["One-offs", "relative", o - e], ["Owner<br>EPS", "total", o],
        ...(isNum(f) ? [["Amortization<br>(after tax)", "relative", f - o], ["Owner EPS<br>(Nov 14)", "total", f]] : [])];
      plot(el, [{ type: "waterfall", orientation: "v", measure: steps.map((x) => x[1]),
        x: steps.map((x) => x[0]), y: steps.map((x) => (x[1] === "total" ? 0 : x[2])),
        text: steps.map(([, k, v]) => (k === "relative" ? `${v >= 0 ? "+" : "−"}$${fmtN(Math.abs(v))}` : `$${fmtN(v)}`)), textposition: "outside",
        connector: { line: { color: css("line") } }, increasing: { marker: { color: css("green") } }, decreasing: { marker: { color: css("red") } },
        totals: { marker: { color: css("accent") } }, hovertemplate: "%{text}<extra></extra>" }],
      { xaxis: { type: "category", tickangle: 0, automargin: true }, yaxis: { tickprefix: "$", gridcolor: css("line") } });
    },
  }));

  // 4. Buybacks: the chart; the quarter table closed under it.
  const bb = F.buybacks.slice(-12);
  grid.append(chartCard({
    id: "fw:buybacks", title: "Buybacks: price paid vs share price", term: "buyback_price", style: "grid-column:1/-1",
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
  // Full row: six columns do not fit a third of the page.
  if (F.tripwires.length) grid.append(wideTableCard("Tripwires",
    table(["", "Tripwire", "Reading", "Rule", "Period", "Next read"], F.tripwires.map(tripwireRow), [2]), "tripwires"));
  if (F.premises.length) grid.append(h("div", { class: "card" }, h("h3", {}, "Premises"),
    h("ul", {}, F.premises.map((p) => h("li", {}, h("b", {}, p.id), ` [${p.status}]: ${p.text}`,
      p.contradiction.length ? h("span", { class: "warn" }, ` ⚠ contradicted by ${p.contradiction.join(", ")}`) : "")))));
  if (F.decisions.length) grid.append(h("div", { class: "card" }, h("h3", {}, "Decision log"),
    table(["Date", "Decision", "Price", "Since", "Reason"], F.decisions.map((d) => [d.date, d.decision, isNum(d.price) ? `$${fmtN(d.price)}` : "—",
      h("span", { class: cls(d.since), title: "latest close vs the decision price" }, fmtPct(d.since)),
      [d.reason, d.buy_zone ? h("div", { class: "note" }, `Buy zone then: ${d.buy_zone}`) : "", d.wrong_if ? h("div", { class: "note" }, `Caution wrong if: ${d.wrong_if}`) : ""]]), [2, 3])));
}

// ---- scenarios: what return can I expect if I buy today? -------------------------------------
// One question: buy at today's close, sell in N years at an exit P/E on that year's owner EPS.
// Return per year = the rate at which each year's dividend and the exit price (exit P/E x
// year-N EPS) are worth the price, the engine's IRR (decision 111), used by the case tiles and
// the calculator alike. Dividends are a payout, fixed annual cash or a stated yearly path. Bear / base / bull come from scenarios.yaml; "Your
// scenario" is the visitor's own inputs (kept for the session only), shown as a fourth tile.
const myCase = {};
// Bear, base and bull (by id, whichever exist) lead in that order; every other case follows
// in scenarios.yaml order. Returns [those three, the rest].
const TOP_CASES = ["bear", "base", "bull"];
function splitCases(cases) {
  return [TOP_CASES.map((id) => cases.find((c) => c.id === id)).filter(Boolean), cases.filter((c) => !TOP_CASES.includes(c.id))];
}
// Standard cases are named Bear / Base / Bull, with the research's own name when it differs.
const caseName = (c) => (c.case && c.label !== c.case ? `${c.case} · ${c.label}` : c.label);
// One row under the tiles, always shown: the engine's weighted return at today's close (as the
// tiles), or why there is none. Weights come only from the research (scenarios.py weights()).
function weightedNote(V) {
  const W = V.today ? V.today.weighted_irr : V.weighted_irr;
  if (!isNum(W)) return V.probability_note ?? "Probability-weighted return: — (a weighted case has no return)";
  const parts = splitCases(V.scenarios).flat().filter((s) => s.probability > 0).map((s) => `${s.case ?? s.label} ${fmtPct(s.probability, 0, false)}`);
  return `Probability-weighted return: ${fmtPct(W)} / yr (${parts.join(" · ")}, from the research).`;
}
// A case's value a share outside owner EPS at the exit (decision 125). The engine exports the
// resolved per-case value once on each scenario row; this only reads it (decision 294).
function scenarioNC(V, s) {
  if (isNum(s?.non_core_per_share)) return s.non_core_per_share;
  return isNum(V.non_core_per_share) ? V.non_core_per_share : 0;
}
// Berkshire's investments grow from today's figure to each case's own at the exit (decision 306);
// the engine exports today's figure only then. Everyone else's stakes are held flat.
const ncGrows = (V) => isNum(V.non_core_today_per_share);
const ncWord = (V) => (ncGrows(V) ? "investments" : "stakes");
// The base case's value after `years`: flat, or on the constant growth that reaches it at the horizon.
function baseNcAt(V, baseNc, years) {
  const now = V.non_core_today_per_share;
  return ncGrows(V) && now > 0 && baseNc > 0 ? now * Math.pow(baseNc / now, years / V.horizon) : baseNc;
}
function ncNote(V, baseNc) {
  if (!ncGrows(V)) return null;
  const m = V.presentation_basis?.multiple ?? "P/E", e = V.presentation_basis?.per_share ?? "EPS";
  return h("p", { class: "sub" }, `Price then = ${m} × ${e} + investments a share. Investments are $${fmtN(V.non_core_today_per_share)} a share today `
    + `and grow to each case's own figure by FY${V.end_year}. Your scenario, the price lines, the growth grid and the stress cases use Base's $${fmtN(baseNc)}. ${V.eps0_source}`);
}
function renderScenarios() {
  const root = $("#tab-scenarios"), V = D.scenarios; root.replaceChildren();
  if (!V) { root.append(h("div", { class: "empty" }, `No companies/${D.ticker}/scenarios.yaml yet.`)); return; }
  const basis = V.presentation_basis;
  const growth = basis ? `${basis.per_share} growth` : "EPS growth";
  const exit = basis ? `Exit ${basis.multiple}` : "Exit P/E";
  const n = V.horizon, TD = V.today, tr = V.rules.target_return;
  const price = TD ? TD.price : V.entry_price, asOf = TD ? TD.date : V.as_of;
  const pay = isNum(V.dividend_payout) ? V.dividend_payout : 0;
  const flat = V.dividend_per_share, cashPath = V.dividend_path;
  // The base case's value a share outside owner EPS drives the calculator and price lines;
  // each case tile uses its own exported value.
  const base = V.scenarios.find((s) => s.id === "base");
  const baseNc = scenarioNC(V, base);
  const hasStakes = V.scenarios.some((s) => scenarioNC(V, s));
  // Dividends a share for years 1..yrs: payout x owner EPS on a constant-growth path from e0 to eN
  // (a straight line when either is not positive), as the engine's eps_path and dividends. A
  // stated path has no figure beyond the horizon, so a longer holding period repeats its last one.
  const divPath = (e0, eN, yrs) => {
    if (isNum(flat)) return Array.from({ length: yrs }, () => flat);
    if (cashPath) return Array.from({ length: yrs }, (_, i) => cashPath[Math.min(i, cashPath.length - 1)]);
    if (!pay || !isNum(eN)) return [];
    const geo = isNum(e0) && e0 > 0 && eN > 0, s0 = isNum(e0) ? e0 : 0;
    return Array.from({ length: yrs }, (_, i) => {
      const e = geo ? e0 * Math.pow(eN / e0, (i + 1) / yrs) : s0 + ((eN - s0) * (i + 1)) / yrs;
      return e > 0 ? pay * e : 0;
    });
  };
  const pvAt = (x, r, divs, yrs) => x / Math.pow(1 + r, yrs) + divs.reduce((a, d, i) => a + d / Math.pow(1 + r, i + 1), 0);
  const irrAt = (p, x, divs, yrs) => {
    if (!(p > 0 && x > 0)) return null;
    if (!divs.some((d) => d)) return Math.pow(x / p, 1 / yrs) - 1;
    let lo = -0.99, hi = 10;
    if (pvAt(x, lo, divs, yrs) < p || pvAt(x, hi, divs, yrs) > p) return null;
    for (let k = 0; k < 200; k++) { const mid = (lo + hi) / 2; if (pvAt(x, mid, divs, yrs) > p) lo = mid; else hi = mid; }
    return (lo + hi) / 2;
  };
  const annual = (p, m, eps, yrs = n, e0 = V.eps0, divs = null, nc = baseNc) => (isNum(p) && isNum(m) && isNum(eps) && p > 0 && eps > 0
    ? irrAt(p, m * eps + nc, divs || divPath(e0, eps, yrs), yrs) : null);
  const tone = (r) => (!isNum(r) ? "" : r >= tr ? "up" : r < 0 ? "down" : "");
  const cases = V.scenarios.filter((s) => isNum(s.fy_end_owner_eps) && (isNum(s.applied_multiple) || isNum(s.exit_price))).map((s) => {
    const g = isNum(V.eps0) && V.eps0 > 0 && s.fy_end_owner_eps > 0 ? Math.pow(s.fy_end_owner_eps / V.eps0, 1 / n) - 1 : null;
    const nc = scenarioNC(V, s);
    return { id: s.id, label: s.label, case: s.case, eps: s.fy_end_owner_eps, m: s.applied_multiple, g, exitPrice: s.exit_price,
      nc, excluded: s.excluded_from_weighting, r: isNum(s.exit_price) ? irrAt(price, s.exit_price, s.dividends, n)
        : annual(price, s.applied_multiple, s.fy_end_owner_eps, n, V.eps0, s.dividends, nc) };
  });
  // By id, as the valuation gate and price lines.
  const startingCase = cases.find((c) => c.id === "base") || cases[0];
  // A standard case the research lacks keeps its slot as a placeholder (decision 259).
  const [top, others] = splitCases([...cases, ...(V.missing_cases || []).map((m) => ({ ...m, missing: true }))]);

  // Your scenario: starts from the base case until edited.
  const mine = {
    price: myCase.price ?? price, years: myCase.years ?? n, eps0: myCase.eps0 ?? V.eps0,
    growth: myCase.growth ?? startingCase?.g ?? 0.1, pe: myCase.pe ?? startingCase?.m ?? 20, target: myCase.target ?? tr,
  };
  const myEps = isNum(mine.eps0) ? mine.eps0 * Math.pow(1 + mine.growth, mine.years) : null;
  const myDivs = divPath(mine.eps0, myEps, mine.years);
  const myNc = baseNcAt(V, baseNc, mine.years);
  const myP5 = isNum(myEps) ? myEps * mine.pe + myNc : null, myR = annual(mine.price, mine.pe, myEps, mine.years, mine.eps0, myDivs, myNc);
  const maxPrice = isNum(myP5) ? pvAt(myP5, mine.target, myDivs, mine.years) : null;

  const tile = (label, r, g, m, extra, cls = "tile", exitPrice = null) => h("div", { class: cls },
    h("div", { class: "tlab" }, label),
    h("div", { class: `tval ${tone(r)}` }, isNum(r) ? `${fmtPct(r)} / yr` : "—"),
    h("div", { class: "tsub" }, `${growth} ${isNum(g) ? fmtPct(g, 1, false) : "—"} / yr`),
    // A loss has no multiple, so the research states the value a share instead.
    h("div", { class: "tsub" }, isNum(exitPrice) ? `Value then $${fmtN(exitPrice)}, no ${basis?.multiple ?? "P/E"}` : `${exit} ${m}x`), extra);
  const caseTile = (c) => c.missing
    ? h("div", { class: "tile placeholder" }, h("div", { class: "tlab" }, c.label), h("div", { class: "tval" }, c.note))
    : tile(caseName(c), c.r, c.g, c.m, [
      hasStakes && !isNum(c.exitPrice) ? h("div", { class: "tsub" }, ncGrows(V) ? `Investments then $${fmtN(c.nc)} a share` : `Stakes $${fmtN(c.nc)} a share`) : null,
      c.excluded ? h("div", { class: "tsub" }, "Excluded from weighting in research") : null,
    ], "tile", c.exitPrice);
  // The heading's price and horizon hold for the case tiles; say so on yours when it differs.
  const myOwn = mine.price !== price || mine.years !== n ? h("div", { class: "tsub" }, `Bought at $${fmtN(mine.price)}, ${mine.years} years`) : null;
  const cashList = (ds) => ds.map((d) => `$${fmtN(d)}`).join(" / ");
  const dividendText = isNum(flat) ? `$${fmtN(flat)} in cash per share each year`
    : cashPath ? `${cashList(cashPath)} in cash per share, FY${V.base_year + 1} to FY${V.end_year}`
    : pay ? `${fmtPct(pay, 1, false)} of each year's ${basis?.per_share ?? "owner EPS"}` : "";
  // Which dividends each number uses, when the research states them year by year.
  const pathNote = !cashPath ? "" : [
    ...V.scenarios.filter((s) => s.own_dividends).map((s) => ` ${caseName(s)} pays its own: ${cashList(s.dividends)}.`),
    " Every other case, the stress cases and Your scenario use the first list",
    mine.years > cashPath.length ? `, and its last dividend repeats after FY${V.end_year}.` : ".",
  ].join("");
  root.append(h("div", { class: "card" }, h("h3", {}, `If you buy at $${fmtN(price)} (${asOf}) and hold ${n} years`),
    h("p", { class: "sub" }, dividendText ? `Returns include dividends: ${dividendText} (${V.dividend_source}).${pathNote}` : "No dividends: the return is the price change alone."),
    ncNote(V, baseNc),
    h("div", { class: "tiles" }, ...top.map(caseTile), tile("Your scenario", myR, mine.growth, mine.pe, myOwn, "tile mine")),
    h("p", { class: "sub", style: "margin-top:10px" }, weightedNote(V)),
    others.length ? h("details", { class: "details others" }, h("summary", {}, `Other cases (${others.length})`),
      h("div", { class: "tiles" }, ...others.map(caseTile))) : null));

  // A <label> would name its first labelable child, which is the term's button when the label
  // has one, so a field with a term is a plain wrapper and the input carries its own name.
  const field = (label, key, val, step, pct, g) => h(g ? "div" : "label", { class: "field" }, h("span", {}, g ? term(label, g) : label),
    h("input", { type: "number", step, "aria-label": g ? label : null, value: isNum(val) ? +(pct ? val * 100 : val).toFixed(2) : "",
      onchange: (e) => { const v = e.target.value === "" ? null : Number(e.target.value); if (v === null) delete myCase[key]; else myCase[key] = pct ? v / 100 : v; refresh(); } }));
  const out = (label, val, cls = "") => h("div", { class: "tile" }, h("div", { class: "tlab" }, label), h("div", { class: `tval ${cls}` }, val));
  root.append(h("div", { class: "card", style: "margin-top:16px" }, h("h3", {}, "Your scenario"),
    h("div", { class: "fields" },
      field("Buy price ($)", "price", mine.price, "0.01"), field("Years", "years", mine.years, "1"),
      field(`${basis?.per_share ?? "Owner EPS"} now ($, FY${V.base_year})`, "eps0", mine.eps0, "0.01", false, basis ? "scenario_basis" : "owner_eps"),
      field(`${growth} (% / yr)`, "growth", mine.growth, "0.5", true, basis ? "scenario_growth" : "eps_growth"),
      field(`${exit} (x)`, "pe", mine.pe, "0.5", false, basis ? "scenario_multiple" : "exit_pe"), field("Target return (% / yr)", "target", mine.target, "0.5", true, "target_return"),
      Object.keys(myCase).length ? h("button", { class: "search", style: "width:auto;cursor:pointer;align-self:end", onclick: () => { Object.keys(myCase).forEach((k) => delete myCase[k]); refresh(); } }, "Reset") : null),
    h("div", { class: "tiles", style: "margin-top:12px" },
      out(`${basis?.per_share ?? "EPS"} in ${mine.years} years`, isNum(myEps) ? `$${fmtN(myEps)}` : "—"),
      out("Price then", isNum(myP5) ? `$${fmtN(myP5)}` : "—"),
      out(`Max price for ${fmtPct(mine.target, 0, false)}`, isNum(maxPrice) ? `$${fmtN(maxPrice)}` : "—", isNum(maxPrice) && maxPrice >= mine.price ? "up" : "down"))));

  root.append(scenarioDetails(V, price, annual, pvAt, base, baseNc, hasStakes, growth, exit));
}
// 4. Everything else, open by default (Lue, Dec 8): the framework's breakdowns and screens,
// at today's price.
function scenarioDetails(V, price, annual, pvAt, base, baseNc, hasStakes, growth, exit) {
  const n = V.horizon, TD = V.today, tr = V.rules.target_return, tsy = V.treasury, mults = V.rules.exit_multiples;
  const basis = V.presentation_basis, multiple = basis?.multiple ?? "P/E";
  const exitInline = `exit ${multiple}`;
  const grid = h("div", { class: "grid", style: "margin-top:12px" });
  const box = h("details", { class: "details", style: "margin-top:16px", open: true },
    h("summary", {}, "Details: return breakdown, valuation gate, price lines, exit-multiple grids, stress cases"), grid);
  // Charts drawn while closed have no width; resize them when the section opens. A
  // toggle can fire while the tab is hidden, so only resize displayed charts.
  box.addEventListener("toggle", () => {
    if (!box.open) return;
    box.querySelectorAll(".js-plotly-plot").forEach((p) => {
      if (p.offsetParent !== null) Plotly.Plots.resize(p).catch((e) => console.error("Chart resize failed", e));
    });
  });
  if (TD) {
    // Full row: its six numeric columns do not wrap, and in a third of the page they ran into the next card.
    const cashIrr = TD.return_basis === "cash_flow_irr";
    const priceEffect = cashIrr && hasStakes ? `Multiple + ${ncWord(V)} effect / yr` : `${multiple} effect / yr`;
    grid.append(wideTableCard(cashIrr ? "Cash-flow IRR breakdown" : "Return breakdown",
      table(["Case", `${growth} / yr`, `${multiple} today → exit`, priceEffect, cashIrr ? "Dividend effect" : "Dividend", "Total / yr"], splitCases(TD.scenarios).flat().map((r) => r.no_exit ? [h("b", {}, caseName(r)), "", h("span", { class: "note" }, "No exit (stress reference)"), "", "", ""]
        : isNum(r.exit_price) ? [h("b", {}, caseName(r)), "—", h("span", { class: "note" }, `Value then $${fmtN(r.exit_price)}`), "—", "—", h("b", {}, fmtPct(r.total))] : [h("b", {}, caseName(r)), fmtPct(r.eps_growth),
        isNum(r.current_multiple) ? `${fmtX(r.current_multiple)} → ${r.exit_multiple}x` : "—", fmtPct(r.multiple_effect), fmtPct(r.dividend_effect ?? r.dividend_yield, 1, false), h("b", {}, fmtPct(r.total))]), [1, 3, 4, 5])));
    const G = TD.gate;
    grid.append(h("div", { class: "card" }, h("h3", {}, "Valuation gate"), h("p", { class: "sub" }, pill(G.status), ` ${G.detail}`),
      G.rows ? table(["", "Test", "Value", "Rule"], G.rows.map((r) => [pill(r.ok ? "pass" : "fail"), r.label, isNum(r.value) ? (r.id === "peg" ? fmtN(r.value, 2) : fmtX(r.value)) : "—", r.detail]), [2]) : ""));
  }
  if (base && isNum(base.fy_end_owner_eps)) {
    const e5 = base.fy_end_owner_eps, pv = (x, r) => pvAt(x, r, base.dividends || [], n);
    grid.append(h("div", { class: "card" }, h("h3", {}, "Price lines (base case)"),
      table([exit, `${(tr * 100).toFixed(0)}% entry`, "Trim (Treasury + 3)", "Sell most (Treasury)"],
        V.rules.line_multiples.map((m) => [`${m}x`, `$${fmtN(pv(m * e5 + baseNc, tr))}`,
          isNum(tsy) ? `$${fmtN(pv(m * e5 + baseNc, tsy + V.rules.trim_spread))}` : "—", isNum(tsy) ? `$${fmtN(pv(m * e5 + baseNc, tsy))}` : "—"]), [1, 2, 3])));
  }
  grid.append(chartCard({
    id: "sc:irr", title: `Return / yr by ${exitInline}, from $${fmtN(price)}`, ranges: [], style: "grid-column:1/-1",
    draw: (el) => {
      // A category axis draws its first row at the bottom (and plot() sets autorange), so the
      // rows go in reversed to read bear, base, bull from the top.
      const rows = [...V.scenarios].reverse();
      const z = rows.map((s) => mults.map((m) => { const r = annual(price, m, s.fy_end_owner_eps, n, V.eps0, s.dividends, scenarioNC(V, s)); return isNum(r) ? r * 100 : null; }));
      plot(el, [{ type: "heatmap", x: mults.map((m) => `${m}x`), y: rows.map((s) => `${caseName(s)} (${fmtMoney(s.fy_end_owner_eps)})`), z,
        colorscale: [[0, css("red")], [0.5, css("panel")], [1, css("green")]], zmid: tr * 100,
        text: z.map((r) => r.map((v) => fmtPts(v, 1, false))), texttemplate: "%{text}",
        hovertemplate: "%{y} at %{x}: %{text}<extra></extra>", showscale: false }],
      // automargin: case names longer than the 120px margin ("AI-lab stress ($11.03)") were cut at the card edge.
      { margin: { l: 120, r: 16, t: 28, b: 8 }, hovermode: "closest", xaxis: { side: "top" }, yaxis: { automargin: true, gridcolor: css("line") } });
    },
  }));
  const SG = V.sensitivity;
  if (SG) grid.append(chartCard({
    id: "sc:sens", title: `Grid: ${growth} × ${exitInline} (return / yr from $${fmtN(SG.entry_price)})`, ranges: [], style: "grid-column:1/-1",
    draw: (el) => {
      const z = SG.irr.map((r) => r.map((v) => (isNum(v) ? v * 100 : null)));
      plot(el, [{ type: "heatmap", x: SG.multiples.map((m) => `${m}x`), y: SG.growth.map((g) => `${(g * 100).toFixed(0)}% / yr`), z,
        colorscale: [[0, css("red")], [0.5, css("panel")], [1, css("green")]], zmid: SG.target * 100, showscale: false,
        text: z.map((r) => r.map((v) => fmtPts(v, 1, false))), texttemplate: "%{text}", hovertemplate: "growth %{y}, exit %{x}: %{text}<extra></extra>" }],
      { margin: { l: 80, r: 16, t: 28, b: 8 }, hovermode: "closest", xaxis: { side: "top" } });
    },
  }));
  const sm = V.stress.length ? Object.keys(V.stress[0].irr) : [];
  if (sm.length) grid.append(h("div", { class: "card" }, h("h3", {}, "Stress cases"),
    table(["Case", `FY${V.end_year} ${basis?.per_share ?? "EPS"}`, ...sm.map((m) => `${m}x`)], V.stress.map((s) =>
      [s.label, fmtN(s.fy_end_owner_eps), ...sm.map((m) => fmtPct(annual(price, Number(m), s.fy_end_owner_eps)))]), [1, 2, 3])));
  const withPath = V.scenarios.filter((s) => s.path);
  if (withPath.length) grid.append(chartCard({
    id: "sc:path", title: `Projected ${basis?.per_share ?? "owner EPS"} (driver scenarios)`, ranges: [], style: "grid-column:1/-1",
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
// Four tiles (trend, momentum, buy zone, daily move), the price chart, the three indicators in
// one row, and the reference tables closed. Numbers on screen; how each is read on hover.
function renderTechnicals() {
  const root = $("#tab-technicals"), T = D.technicals; root.replaceChildren();
  if (!T) { root.append(h("div", { class: "empty" }, D.prices.length ? "Re-export with this version to see the technical map." : "The technical map is built from daily prices, which a publishable export (--no-prices) leaves out.")); return; }
  const rng = state.tr, R = T.ranges[rng], Z = T.zone;
  const basis = D.scenarios?.presentation_basis;
  const segEl = h("div", { class: "seg small" }); seg(segEl, Object.fromEntries(TECH_RANGES.map((r) => [r, r])), "tr", "Range");
  root.append(h("div", { class: "row", style: "margin:0 0 8px" }, segEl));
  // The tab's Range seg and the expanded dialog share state.tr, so changing either changes both.
  const techRange = { get: () => state.tr, set: (r) => { state.tr = r; save(); } };
  const top = Z.top, lastClose = T.close, fmt$ = (v) => (isNum(v) ? `$${fmtN(v)}` : "—");

  // 1. Tiles.
  const stat = (label, val, sub, cls = "", title = "") => h("div", { class: "tile", title }, h("div", { class: "tlab" }, label),
    h("div", { class: `tval ${cls}` }, val), sub ? h("div", { class: "tsub" }, sub) : null);
  const st = T.trend.filter((t) => t.state), same = st.length && st.every((t) => t.state === st[0].state) ? st[0].state : null;
  const trendVal = same ? `${same[0].toUpperCase()}${same.slice(1)} on all ${st.length}` : st.map((t) => `${t.ma}d ${t.state}`).join(" · ") || "—";
  const trendHover = T.trend.map((t) => `${t.ma}-day ${fmt$(t.value)}: close ${fmtPct(t.close_vs_ma)}, slope ${fmtPct(t.slope)} over ${t.slope_sessions} sessions, ${t.state || "not enough data"}`).join("\n");
  const zr = T.zone_reach;
  const zoneVal = !isNum(top) ? "—" : Z.expired ? "Expired" : lastClose <= top ? "Inside" : `${fmtPct(top / lastClose - 1)} away`;
  const zoneHover = [...Z.entries.map((e) => `${e.label}: ${fmt$(e.price)}`), ...Z.tranches.map((t) => `Tranche ${t.id} price gate: ${fmt$(t.price)}`),
    Z.expired ? `Expired: an earnings release was filed ${Z.expired}, after the scenarios' as-of ${Z.as_of}.` : Z.as_of ? `From scenarios.yaml as of ${Z.as_of}; expires at the next earnings release.` : "No zone: needs a base case in scenarios.yaml."].join("\n");
  const zoneTerm = basis ? term("Buy zone", "buy_zone_basis", `Base case: ${basis.per_share} × exit ${basis.multiple}.`) : term("Buy zone", "buy_zone");
  root.append(h("div", { class: "tiles" },
    stat(term("Trend", "trend"), trendVal, T.cross_50_200 ? `50/200-day ${T.cross_50_200.kind} cross ${T.cross_50_200.date}` : "", same === "up" ? "up" : same === "down" ? "down" : "", trendHover),
    stat(term("Momentum", "momentum"), `RSI ${fmtN(T.rsi, 1)}`, `MACD ${T.macd.hist >= 0 ? "above" : "below"} signal`, "",
      `RSI(${T.config.rsi}): below 30 oversold, above 70 overbought.\nMACD ${fmtN(T.macd.line, 2)} vs signal ${fmtN(T.macd.signal, 2)}: above = momentum turning up.`),
    stat(zoneTerm, zoneVal, isNum(top) ? `top ${fmt$(top)}${zr ? ` · reached ${zr.hits} of ${zr.sessions} days` : ""}` : "", Z.expired ? "down" : isNum(top) && lastClose <= top ? "up" : "", zoneHover),
    stat(term("Daily move (ATR)", "atr"), fmt$(T.atr), `${fmtPct(T.atr_pct, 1, false)} of price`, "",
      `Average true range over ${T.config.atr} sessions: a normal day's swing. Under 1 ATR is noise; 2-3 ATR or more means news.`)));

  // 2. The price chart: candles (a line for 3Y and 5Y), averages, zone band, levels, volume, volume profile.
  const grid = h("div", { class: "grid", style: "margin-top:16px" }); root.append(grid);
  grid.append(chartCard({
    id: "tech:price", ranges: TECH_RANGES, range: techRange, style: "grid-column:1/-1", height: "560px",
    title: (r) => { const { R } = techWindow(T, r); return `Price, ${r}: ${fmtPct(R.change)} · range ${fmt$(R.low)} to ${fmt$(R.high)}`; },
    sub: `Green band: buy zone${basis ? ` (${basis.multiple})` : ""} · green / red lines: support / resistance (thicker = more touches) · right: volume by price`,
    draw: drawTechPrice,
  }));

  // 3. Indicators, one row. Short dates: four "Jan 2026" labels ran together at ~290 px.
  const smallX = () => ({ gridcolor: css("line"), linecolor: css("line"), tickformat: "%b '%y", nticks: 4 });
  const row = h("div", { class: "grid", style: "grid-column:1/-1;grid-template-columns:repeat(auto-fit, minmax(300px, 1fr))" });
  grid.append(row);
  row.append(chartCard({
    id: "tech:rsi", title: `RSI (${T.config.rsi})`, term: "rsi", ranges: TECH_RANGES, range: techRange, sub: "Below 30 oversold · above 70 overbought",
    draw: (el, r) => { const { x, col } = techWindow(T, r);
      plot(el, [{ type: "scatter", mode: "lines", x, y: col("rsi"), line: { color: css("accent") }, hovertemplate: "RSI %{y:.1f}<extra></extra>" }],
        { xaxis: smallX(), yaxis: { range: [0, 100], gridcolor: css("line") }, shapes: [band(70, "red"), band(30, "green")] }); },
  }));
  row.append(chartCard({
    id: "tech:macd", title: `MACD (${T.config.macd.join(", ")})`, term: "macd", ranges: TECH_RANGES, range: techRange, sub: "Bars above 0: momentum turning up",
    draw: (el, r) => { const { x, col } = techWindow(T, r);
      plot(el, [
        { type: "bar", name: "Histogram", x, y: col("hist"), marker: { color: col("hist").map((v) => css(v >= 0 ? "green" : "red")) }, hovertemplate: "%{y:.2f}<extra>hist</extra>" },
        { type: "scatter", mode: "lines", name: "MACD", x, y: col("macd"), line: { color: css("accent") }, hovertemplate: "%{y:.2f}<extra>MACD</extra>" },
        { type: "scatter", mode: "lines", name: "Signal", x, y: col("signal"), line: { color: css("orange") }, hovertemplate: "%{y:.2f}<extra>signal</extra>" }],
      { showlegend: true, xaxis: smallX(), yaxis: { gridcolor: css("line") } }); },
  }));
  row.append(chartCard({
    id: "tech:atr", title: `ATR (${T.config.atr})`, term: "atr", ranges: TECH_RANGES, range: techRange, sub: "A normal day's swing, in dollars",
    draw: (el, r) => { const { x, col } = techWindow(T, r);
      plot(el, [{ type: "scatter", mode: "lines", x, y: col("atr"), line: { color: css("grey") }, hovertemplate: "$%{y:.2f}<extra></extra>" }], { xaxis: smallX(), yaxis: { tickprefix: "$", gridcolor: css("line") } }); },
  }));

  // 4. Reference, closed: levels (drawn on the chart), earnings reactions, drawdowns.
  const er = T.earnings, ab = er.length ? er.reduce((a, e) => a + Math.abs(e.move), 0) / er.length : null;
  root.append(h("details", { class: "details", style: "margin-top:16px" }, h("summary", {}, "Reference: levels, earnings reactions, largest drawdowns"),
    h("div", { class: "grid", style: "margin-top:12px" },
      h("div", { class: "card", style: "grid-column:1/-1" }, h("h3", {}, `Levels, ${rng}`),
        R.levels.length ? table(["Level", "Kind", "Touches", "vs last close", "In buy zone", "Evidence"], R.levels.map((l) => [h("b", {}, fmt$(l.price)), l.kind, l.touches, fmtPct(l.price / lastClose - 1), l.in_zone ? pill("pass") : "no", l.evidence]), [0, 2, 3])
          : h("div", { class: "empty" }, "No confirmed swing points in this range.")),
      h("div", { class: "card" }, h("h3", {}, "Earnings reactions"),
        h("p", { class: "sub" }, `Average move ${fmtPct(ab, 1, false)} over ${er.length} releases`),
        h("div", { class: "scroll" }, table(["Release", "Move", `Next ${T.config.earnings_follow_sessions} sessions`, "Drop recovered"], er.slice().reverse().map((e) => [e.release, h("span", { class: cls(e.move) }, fmtPct(e.move)), fmtPct(e.follow),
          e.move < 0 ? (e.recovered ? `yes, ${e.recovered}` : `not within ${T.config.earnings_recovery_sessions} sessions`) : ""]), [1, 2]))),
      h("div", { class: "card" }, h("h3", {}, "Largest drawdowns (closes)"),
        table(["Peak", "Trough", "Depth", "Recovered"], T.drawdowns.map((d) => [`${d.peak} ($${fmtN(d.peak_close)})`, `${d.trough} ($${fmtN(d.trough_close)})`, h("span", { class: "down" }, fmtPct(d.depth)), d.recovered || "not yet"]), [2])))));
}

// ---- company (Phase 5): profile, estimates, insiders, news --------------------------------
// An insider amount: the short money format, "—" for none (a seller's Bought column is 0).
const insiderUsd = (v) => (v ? fmtMoney(v, true) : "—");
// An ordinary-share line put on the ADR basis (form4.trades), and the ratio when any plotted
// line was (TSM: 5). form4 converts with one ratio per company, so the first one is it.
const perAdr = (t) => isNum(t.per_adr) && t.per_adr !== 1;
const adrRatioOf = (trades) => trades.find(perAdr)?.per_adr ?? null;

// The insider card's subtitle: the window's open-market totals, then what the chart holds.
function insiderSub(I, om, hasPrices) {
  if (!I.trades.length && I.reason) return `No Form 4 lines: ${I.reason}.`;
  const S = I.summary, ratio = adrRatioOf(om);
  const sold = [S.sells.value_usd ? insiderUsd(S.sells.value_usd) : "",
    isNum(S.sells.plan_10b5_1_share) ? `${fmtPct(S.sells.plan_10b5_1_share, 0, false)} under 10b5-1 plans` : ""].filter(Boolean);
  return `Last ${S.window_days} days, open market: ${S.buys.transactions} buys${S.buys.value_usd ? ` (${insiderUsd(S.buys.value_usd)})` : ""}, `
    + `${S.sells.transactions} sales by ${S.sells.insiders} insiders${sold.length ? ` (${sold.join(", ")})` : ""}.`
    + (S.plan_purchases?.transactions ? ` ${S.plan_purchases.transactions} employee stock purchase plan buys (${insiderUsd(S.plan_purchases.value_usd)}) not counted as buys.` : "")
    + ` Plus ${S.other_lines - (S.plan_purchases?.transactions || 0)} award, exercise, tax and gift lines.`
    + (hasPrices ? "" : " No prices in this export, so trades are shown without the price line.")
    + (ratio ? ` Trades in the ordinary shares are drawn at that day's ADR close (${+ratio.toFixed(4)} shares per ADR); the hover gives the price paid in the home market, which sits below the ADR by its premium.` : "");
}

// The close on or before an ISO date (a weekend trade takes Friday's), by binary search over
// the price points ([Date, close], sorted as exported); null before the first close.
function closeOnOrBefore(pts, date) {
  const t = parseD(date).getTime();
  let lo = 0, hi = pts.length;
  while (lo < hi) { const m = (lo + hi) >> 1; if (pts[m][0].getTime() <= t) lo = m + 1; else hi = m; }
  return lo && isNum(pts[lo - 1][1]) ? pts[lo - 1][1] : null;
}

// Where an insider trade is drawn, and its hover. A converted line goes on the ADR close: the
// price paid, even per ADR, lacks the ADR premium and would sit below the line. The paid price
// and value stay in the hover; "worth" is derived, for display only.
function insiderPoint(t, pts) {
  const who = `${t.insider} (${t.role})<br>`, plan = t.plan_10b5_1 ? "<br>10b5-1 plan" : "";
  if (!perAdr(t)) return { y: t.price_adj, text: `${who}${fmtN(t.shares_adj, 0)} sh @ $${fmtN(t.price_adj)} = ${insiderUsd(t.value)}${plan}` };
  const close = closeOnOrBefore(pts, t.date);
  const at = isNum(close) ? `ADR close $${fmtN(close)}; worth ${insiderUsd(t.shares_adj * close)} at the ADR close`
    : "No ADR close on or before this date, so drawn at the price paid";
  return { y: isNum(close) ? close : t.price_adj,
    text: `${who}${fmtN(t.shares_adj, 0)} ADR-equiv. sh @ $${fmtN(t.price_adj)} paid (home market, per ADR equivalent)<br>${at}<br>Paid ${insiderUsd(t.value)}${plan}` };
}

function renderCompany() {
  const root = $("#tab-company"), C = D.company; root.replaceChildren();
  if (!C) { root.append(h("div", { class: "empty" }, "Re-export with this version to see the company tab.")); return; }
  const P = C.profile, grid = h("div", { class: "grid" }); root.append(grid);
  const man = P.manual || {}, hc = P.headcount, b = P.beta, pio = P.piotroski;
  const kv = (k, v, src) => h("tr", {}, h("th", {}, k), h("td", {}, v ?? "—", src ? h("span", { class: "note" }, "  ", src) : ""));
  // A value the filings left blank and company.yaml filled carries its [L] citation, linked;
  // a filed value keeps its usual note.
  const cite = (k, filed) => { const s = (P.sources || {})[k]; return s ? h("a", { href: s.url, target: "_blank", rel: "noopener" }, s.label) : filed; };
  grid.append(h("div", { class: "card" }, h("h3", {}, "Profile"),
    h("table", {}, h("tbody", {},
      kv("CEO", P.ceo.length ? P.ceo.map((c) => `${c.insider} (${c.role})`).join("; ") : null, cite("ceo", "Form 4 titles")),
      kv("Industry", P.industry ? `${P.industry}${P.sic ? ` (SIC ${P.sic})` : ""}` : null, cite("industry", "EDGAR")),
      kv("Exchange", (P.exchanges || []).join(", ") || null, cite("exchanges")),
      // "more than" is kept (AXON states a floor); "approximately" is the norm and left out.
      kv("Headcount", hc ? `${hc.qualifier === "more than" ? "more than " : ""}${fmtN(hc.value, 0)} (${hc.as_of || `10-K filed ${hc.filed}`})` : `— (${P.headcount_reason || "run terminal filings"})`, hc ? cite("headcount", hc.source) : null),
      kv(term("Beta", "beta"), isNum(b.value) ? `${b.value.toFixed(2)} vs ${b.benchmark}, ${b.months} months` : `— (${b.reason})`),
      kv(term("Piotroski", "piotroski"), pio.summary || `— (${pio.reason || "no data"})`), // "6 / 9 (FY2025)" or "8 of 8 tests (…)", built in Python
      kv("Website", man.website ? h("a", { href: man.website, target: "_blank", rel: "noopener" }, man.website) : null, man.website ? "[L]" : "company.yaml profile"),
      kv("HQ", P.address || null, cite("address")), kv("Incorporated", P.state_of_incorporation || null, cite("state_of_incorporation")),
      kv("Filer", P.filer_category || (P.cik ? null : "not an SEC filer")))),
    ...(man.description ? [h("p", { class: "sub" }, man.description)] : [])));
  grid.append(h("div", { class: "card" }, h("h3", {}, term(`Piotroski F-score${pio.year ? `, FY${pio.year}` : ""}`, "piotroski")),
    h("p", { class: "sub" }, "Nine tests on the last two fiscal years (Piotroski 2000); reported basis."
      + (isNum(pio.partial_score) ? ` Scored on the ${pio.tested} tests the filings support: ${pio.partial_score} of ${pio.tested} passed.` : "")),
    // No tests run (CNSWF: too few year-end balance sheets): the reason, not an empty table.
    (pio.tests || []).length ? table(["", "Test", "Detail"], pio.tests.map((t) => [pill(t.pass === null ? "n/a" : t.pass ? "pass" : "fail"), t.test, t.detail]))
      : h("div", { class: "empty" }, `Not computed: ${pio.reason || "no data"}.`)));

  // insiders over price
  const I = C.insiders, S = I.summary;
  const om = I.trades.filter((t) => t.code === "P" || t.code === "S");
  const pts = prices(), sz = (v) => Math.max(6, Math.min(28, Math.sqrt(Math.abs(v || 0) / 1e5)));
  grid.append(chartCard({
    id: "co:insider", title: "Insider trades (Form 4)", term: "insiders", def: "1Y", ranges: ["1Y", "2Y", "3Y", "5Y", "10Y", "All"],
    style: "grid-column:1/-1",
    sub: insiderSub(I, om, pts.length > 0),
    note: "Prices and shares are on today's share basis (split-adjusted); a foreign issuer's ordinary-share lines are in ADR equivalents, drawn at the ADR close; the hover gives the price paid. Marker size scales with dollar value. Range is at least 1Y.",
    draw: (el, rng) => {
      const win = windowPts(pts.map((p) => [p[0], p[1]]), ["1D", "1W", "1M"].includes(rng) ? "1Y" : rng);
      const from = win.length ? win[0][0] : null;
      const shown = om.filter((t) => !from || parseD(t.date) >= from);
      const mk = (code, name, color) => {
        const xs = shown.filter((t) => t.code === code), at = xs.map((t) => insiderPoint(t, pts));
        return { type: "scatter", mode: "markers", name, x: xs.map((t) => t.date), y: at.map((p) => p.y),
          marker: { color: css(color), size: xs.map((t) => sz(t.value)), opacity: 0.75, line: { width: 0 } },
          text: at.map((p) => p.text),
          hovertemplate: "%{x}<br>%{text}<extra></extra>" };
      };
      const traces = [];
      if (win.length) traces.push({ type: "scatter", mode: "lines", name: "Close", x: win.map((p) => iso(p[0])), y: win.map((p) => p[1]), line: { color: css("grey"), width: 1.5 }, hoverinfo: "skip" });
      traces.push(mk("S", "Sales", "red"), mk("P", "Buys", "green"));
      plot(el, traces, { showlegend: true, hovermode: "closest", yaxis: { tickprefix: "$", gridcolor: css("line") } });
    },
    after: h("div", { class: "scroll" }, table(["Insider", "Role", "Sold", "Bought", "Last"],
      S.by_insider.map((b) => [b.insider, b.role, insiderUsd(b.sold_usd), insiderUsd(b.bought_usd), b.last]), [2, 3])),
  }));

  // news
  grid.append(h("div", { class: "card", style: "grid-column:1/-1" }, h("h3", {}, "News"),
    h("p", { class: "sub" }, `The company's own 8-Ks (by item; a foreign issuer's 6-Ks and 20-F / 40-F by form) and anything you add to companies/${D.ticker}/news.yaml. Headlines and links only.`),
    C.news.length ? h("div", { class: "scroll" }, table(["Date", "Publisher", "Headline"], C.news.map((n) => [n.date, n.publisher,
      n.url ? h("a", { href: n.url, target: "_blank", rel: "noopener" }, n.title) : n.title])))
      : h("div", { class: "empty" }, `No news: ${C.news_reason || "none filed"}.`)));
}

// ---- operations: the company's own operating metrics (companies/<T>/kpis.yaml charts) -----
// Every number arrives computed (metrics/operations.py); this windows by range and draws.
// Ranges count years back from the chart's latest quarter end.
function opWindow(points, last, rng) {
  const yrs = RANGE_YEARS[rng];
  if (!yrs || !last) return points;
  const from = new Date(Date.UTC(last.getUTCFullYear() - yrs, last.getUTCMonth(), last.getUTCDate()));
  return points.filter((p) => parseD(p.end) > from);
}
// Axis format from the chart spec: values divided by `div`, then prefix, decimals, suffix.
const opFmt = (ax = {}) => ({ div: ax.div || 1, pre: ax.prefix || "", suf: ax.suffix || "", d: ax.decimals ?? 2 });
// Hovers stay value-only (decision 80) but mark management figures, and growth across a
// restatement or acquisition (decision 243).
const SRC_TAG = { mgmt: " [mgmt]", derived: "", filed: "", across: "*" };
// Every quarter (or half) from the first label to the last, so a quarter no trace reports
// stays on the axis as a gap: META's text growth rates have no fourth quarters before 2022,
// and with only the reported quarters as categories the line joined Q3 to the next Q1.
// Labels that are not all one "2025Q3" / "2025H1" form come back sorted, as they are.
const OP_PERIOD = /^(\d{4})([QH])(\d)$/;
function opPeriods(labels) {
  const ps = [...new Set(labels)].sort(), m = ps.map((p) => OP_PERIOD.exec(p));
  const per = m[0]?.[2] === "H" ? 2 : 4;
  if (!m.length || m.some((x) => !x || x[2] !== m[0][2] || +x[3] < 1 || +x[3] > per)) return ps;
  const idx = (x) => +x[1] * per + +x[3] - 1, out = [];
  for (let i = idx(m[0]); i <= idx(m.at(-1)); i++) out.push(`${Math.floor(i / per)}${m[0][2]}${(i % per) + 1}`);
  return out;
}
// The chart's latest quarter end and each trace's points inside the range.
function opShown(c, rng) {
  const ends = c.traces.flatMap((t) => t.points.map((p) => parseD(p.end))), last = ends.length ? new Date(Math.max(...ends)) : null;
  return { last, shown: c.traces.map((t) => opWindow(t.points, last, rng)) };
}
// Money axes (a currency prefix and a K/M/B/T suffix) tick at one scale chosen from the values
// shown, as on Financials (decision 260): GFL's C$ millions read C$5B, not C$5,000M. kpis.yaml's
// div and suffix still say what unit the values are in; hovers and bands keep that format.
const OP_SCALE = { K: 1e3, M: 1e6, B: 1e9, T: 1e12 };
function opScaleAxis(ax, values) {
  const f = opFmt(ax), unit = OP_SCALE[f.suf];
  if (!ax || !f.pre || !unit) return ax;
  const per = unit / f.div; // currency units in one stored value
  const peak = Math.max(0, ...values.filter(isNum).map((v) => Math.abs(v * per)));
  const [suffix, scale] = peak >= 1e12 ? ["T", 1e12] : peak >= 1e9 ? ["B", 1e9] : ["M", 1e6];
  const { decimals, ...rest } = ax; // Plotly's own ticks, as Financials ($10B, not $10.0B)
  return { ...rest, div: scale / per, suffix };
}
// Each axis scaled on what it draws; a stack on its tallest column (parts above and below zero).
function opScaledAxes(c, rng) {
  const { shown } = opShown(c, rng), on = (t, axis) => (t.axis === "y2" ? "y2" : "y") === axis;
  const values = (axis) => {
    const vs = c.traces.flatMap((t, i) => (on(t, axis) ? shown[i].map((p) => p.v) : []));
    if (!c.stack) return vs;
    const col = {};
    c.traces.forEach((t, i) => { if (t.kind === "bar" && on(t, axis)) for (const p of shown[i]) if (isNum(p.v)) {
      const s = (col[p.p] ||= [0, 0]); s[p.v < 0 ? 1 : 0] += p.v;
    } });
    return [...vs, ...Object.values(col).flat()];
  };
  return { y: c.y && opScaleAxis(c.y, values("y")), y2: c.y2 && opScaleAxis(c.y2, values("y2")) };
}
function opTraces(c, rng, ops = [], axes = opScaledAxes(c, rng)) {
  const { last, shown } = opShown(c, rng);
  // Quarters a figure stopped being given in: a grey cross on the zero line.
  const gaps = c.traces.flatMap((t) => opWindow(t.gaps || [], last, rng).map((g) => ({ ...g, name: t.name })));
  const gapTrace = gaps.length ? [{ type: "scatter", mode: "markers", name: "not disclosed", x: gaps.map((g) => g.p), y: gaps.map(() => 0),
    marker: { symbol: "x", size: 11, color: css("grey") }, hoverinfo: "none" }] : [];
  // Every trace spans the chart's periods with null where it has no value: Plotly breaks a
  // line at a null (connectgaps is off by default) but joins neighbouring array entries.
  const periodsWithData = new Set([...shown.flat().filter((p) => isNum(p.v)), ...gaps].map((p) => p.p));
  const cats = trimLeadingEmpty(opPeriods([...shown.flat(), ...gaps].map((p) => p.p)), (p) => periodsWithData.has(p));
  const scaled = (t, v) => (isNum(v) ? v / opFmt(t.axis === "y2" ? axes.y2 : axes.y).div : null); // an explicit null stays null, not 0
  const bridges = c.traces.flatMap((t, i) => {
    const b = opBridge(t, shown[i]);
    return b ? [{ type: "scatter", mode: "lines", name: `${t.name} (inferred trend)`, x: b.x, y: b.y.map((v) => scaled(t, v)),
      yaxis: t.axis === "y2" ? "y2" : "y", line: { color: css(t.color || "accent"), dash: "dash", width: 1.5 },
      meta: { bridgeOf: i }, hoverinfo: "skip", showlegend: false }] : []; // no hover, no number: a trend only
  });
  const traces = [...c.traces.map((t, i) => {
    const byP = new Map(shown[i].map((p) => [p.p, scaled(t, p.v)]));
    const base = { name: t.name, x: cats, y: cats.map((p) => byP.get(p) ?? null), yaxis: t.axis === "y2" ? "y2" : "y",
      hoverinfo: "none" }; // the hover card (opWireHover) replaces Plotly's labels
    if (t.kind === "bar") return { ...base, type: "bar", marker: { color: css(t.color || "accent") } };
    return { ...base, type: "scatter", mode: t.kind === "dots" ? "markers" : "lines+markers",
      line: { color: css(t.color || "accent"), dash: t.dash || "solid" }, marker: { size: t.kind === "dots" ? 9 : 5 },
      ...(t.fill && { fill: "tonexty", fillcolor: alpha(css(t.color || "accent"), 0.15) }) };
  }), ...bridges, ...gapTrace]; // bridges after every series, so a `fill: tonexty` still fills to its own neighbour
  return opDataOpacity(traces, ops).map((o, k) => ({ ...traces[k], opacity: o }));
}
// kpis.yaml `bridge: q4`, opted into per trace (GOOGL's paid clicks, cost per click,
// impressions and cost per impression, whose fourth quarters Alphabet never states): a
// dashed connector from each reported Q3 to the next reported Q1, only where that one Q4 is
// absent or null. It adds no point, marker, hover or number; Q4 stays empty. Pairs whose
// ends are not both in the range shown are not drawn. Returns { x, y } or null.
const OP_BRIDGE_ALPHA = 0.5; // fainter than the series it belongs to, at any focus
function opBridge(t, pts) {
  if (t.bridge !== "q4") return null;
  const v = new Map(pts.filter((p) => isNum(p.v)).map((p) => [p.p, p.v])), x = [], y = [];
  for (const [p, a] of v) {
    const m = /^(\d{4})Q3$/.exec(p), q1 = m && `${+m[1] + 1}Q1`;
    if (!m || v.has(`${m[1]}Q4`) || !v.has(q1)) continue;
    x.push(p, q1, q1); y.push(a, v.get(q1), null); // the null ends this pair's segment
  }
  return x.length ? { x, y } : null;
}
// Opacity per drawn trace: a series its focus opacity, its bridge a fraction of that, the
// not-disclosed crosses full. `ops` holds one entry per kpis.yaml trace.
const opDataOpacity = (data, ops) => data.map((t, k) => {
  const own = (i) => (isNum(ops[i]) ? ops[i] : 1);
  return isNum(t.meta?.bridgeOf) ? OP_BRIDGE_ALPHA * own(t.meta.bridgeOf) : k < ops.length ? own(k) : 1;
});
// Threshold lines from the spec (e.g. a tripwire level), drawn across the plot on their axis.
const opRefs = (c, axes = c) => (c.refs || []).map((r) => ({ type: "line", xref: "paper", x0: 0, x1: 1, yref: r.axis === "y2" ? "y2" : "y",
  y0: r.y / opFmt(r.axis === "y2" ? axes.y2 : axes.y).div, y1: r.y / opFmt(r.axis === "y2" ? axes.y2 : axes.y).div, line: { color: css(r.color || "red"), dash: "dot", width: 1.5 } }));
// Percent and multiple axes tick at the axis's own decimals (a single point otherwise gets
// ticks like 45.681%); dollar axes keep Plotly's ticks ($10B, not $10.0B). `range` (in the
// axis's units) fixes the axis, e.g. 0-100 for a share.
// No SI shortening: the unit is in the suffix, so 11,400 on a C$ M axis must not read "C$11.4kM"
// (GFL's net debt); automargin keeps long prefixed labels from being cut at the edge.
const opAxis = (ax = {}) => {
  const f = opFmt(ax);
  return { tickprefix: f.pre, ticksuffix: f.suf, gridcolor: css("line"), exponentformat: "none", separatethousands: true, automargin: true,
    // The axis's own decimals when kpis.yaml gives them (ISRG's Ion systems read "1,118.7").
    ...((["%", "x"].includes(f.suf) || ax.decimals != null) && { tickformat: `,.${f.d}f` }),
    ...(Array.isArray(ax.range) && { range: ax.range.map((v) => v / f.div) }) };
};
function opSetFocus(el, c, chips, key, next, wrap, row) {
  opFocus[key] = next;
  row.querySelectorAll(".fchip").forEach((btn, i) => btn.setAttribute("aria-pressed", String(chips[i].key === next)));
  // Opacity only: restyle keeps the plot (and any zoom) without a redraw.
  const all = opDataOpacity(el.data, opOpacity(c, chips, next)); // el.data: the traces as drawn (public)
  Plotly.restyle(el, { opacity: all }, all.map((_, i) => i)).catch((e) => console.error("Focus update failed", e));
  const chip = chips.find((ch) => ch.key === next), old = wrap.nextElementSibling, nb = opBand(c, chip);
  if (old && old.classList.contains("cagr")) { if (nb) old.replaceWith(nb); else old.remove(); }
  else if (nb) wrap.after(nb);
  setNotes(el, "band", opBandNotes(c, chip));
}
function opDraw(c) {
  return (el, rng) => {
    const chips = opChips(c), key = `${D.ticker}:${c.id}`;
    const stored = opFocus[key];
    let focus = chips.some((ch) => ch.key === stored) ? stored : opDefaultFocus(c, chips);
    const axes = opScaledAxes(c, rng), traces = opTraces(c, rng, opOpacity(c, chips, focus), axes);
    opHideHover(); // a redraw replaces the chart under any open card
    // Traces cover different quarters; sort the axis so a short series listed first cannot reorder it.
    const lay = { showlegend: false, xaxis: { ...CAT(), categoryorder: "category ascending" }, barmode: c.stack ? "relative" : "group", // relative: losses stack below zero (INTC Foundry)
      yaxis: opAxis(axes.y), shapes: opRefs(c, axes) };
    if (c.y2) lay.yaxis2 = { ...opAxis(axes.y2), overlaying: "y", side: "right", showgrid: false };
    const nCats = new Set(traces.flatMap((t) => t.x)).size;
    plot(el, traces, lay, (g) => opWireHover(g, c, chips, () => focus, nCats));
    const wrap = el.closest(".plotwrap"); // plot() has wrapped el by now
    if (!wrap) return;
    const chip = chips.find((ch) => ch.key === focus), bandEl = opBand(c, chip);
    if (bandEl) wrap.after(bandEl);
    setNotes(el, "band", opBandNotes(c, chip));
    setNotes(el, "bridge", [traces.some((t) => t.meta?.bridgeOf != null) && "Dashed lines show inferred trends, not reported Q4 values."]);
    const row = opChipRow(chips, focus, (next) => { if (next !== focus) { focus = next; opSetFocus(el, c, chips, key, next, wrap, row); } });
    if (row) wrap.before(row);
  };
}
// Too little history for a chart (kpis.yaml `tiles_until`): the latest numbers as tiles,
// all computed in metrics/operations.py.
function opTiles(c) {
  const hd = opHeading(c);
  return h("div", { class: "card" }, h("h3", {}, typeof hd.title === "function" ? hd.title() : hd.title),
    hd.sub ? h("p", { class: "sub" }, hd.sub) : "",
    h("div", { class: "tiles" }, c.tiles.map((t) => h("div", { class: "tile", title: `${t.period}, ${t.as_of}` },
      h("div", { class: "tlab" }, t.label), h("div", { class: `tval ${t.status}` }, t.value), t.sub ? h("div", { class: "tsub" }, t.sub) : "",
      // The last quarters, oldest first: the direction of a developing theme, not only its level.
      (t.trend || []).length > 1 ? h("div", { class: "tsub trend" }, t.trend.map((x) => `${x.when} ${x.value}`).join(" → ")) : ""))));
}
// A mouse preview gives way to the usual click-to-pin behaviour on press.
function opTitle(label, key, caption) {
  const btn = term(label, key, caption), pop = $("#termpop");
  let preview = false;
  btn.addEventListener("pointerenter", (e) => {
    if (e.pointerType === "mouse" && !pop.matches(":popover-open")) {
      showTerm(btn, key, caption);
      preview = true;
    }
  });
  const endPreview = () => {
    if (preview && termShown(key)) pop.hidePopover();
    preview = false;
  };
  btn.addEventListener("pointerleave", endPreview);
  btn.addEventListener("pointerdown", endPreview, true);
  return btn;
}
// Every company, with or without research (decision 240): the caption moves into the
// title's box. Keep it under the title if there is no definition to carry it. `title` is a
// factory because the card and the expanded dialog each need their own button.
function opHeading(c) {
  const key = `op:${c.id}`;
  if (c.term && glossaryEntry(key)) return { title: () => opTitle(c.title, key, c.sub) };
  return { title: c.title, sub: c.sub };
}
function opSpec(c) {
  return { id: `op:${c.id}`, ...opHeading(c), draw: opDraw(c) };
}
function renderOperations() {
  const root = $("#tab-operations"); root.replaceChildren();
  const ops = D.operations || [];
  if (!ops.length) { root.append(h("div", { class: "empty" }, `No operating metrics for ${D.ticker} yet: they are listed in companies/${D.ticker}/kpis.yaml.`)); return; }
  // One currency per company (decision 260): a foreign filer's charts are as reported, not in US$.
  if (D.currency && D.currency !== "USD") root.append(h("p", { class: "sub" }, `Operations in reported currency: ${D.currency}. Financials are translated to US$.`));
  const grid = h("div", { class: "grid", style: "margin-top:12px" }); root.append(grid);
  for (const c of ops) grid.append(c.tiles ? opTiles(c) : chartCard(opSpec(c)));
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

// ---- home: companies as tiles (the address names no company) -----------------------
// Reads only data/summary.js (TERMINAL_SUMMARY), one row per company written from the same
// payload as data/<T>.js; never the full company files. Returns are at the latest close only.
const HURDLE = 0.15; // Lue's required return: target_return in every scenarios.yaml
const STALE_DAYS = 60; // research older than this, against the latest close, gets a badge
const HOME_KEY = `Annual return at the latest close · bars run from Bear to Bull · red below 0%, green above ${HURDLE * 100}%`;
// One theme colour per group, by group number (the dot before each heading).
const GROUP_COLORS = ["accent", "orange", "green", "violet", "teal", "red"];
const HOME_CASES = ["bear", "base", "bull"];

const atHome = (hash = location.hash) => !new URLSearchParams(hash.replace(/^#/, "")).get("t");
// `expected` is the latest-close Base total, or null.
const erClass = (v) => (!isNum(v) ? "muted" : v >= HURDLE ? "clear" : v >= 0 ? "below" : "neg");
const fmtEr = (v) => fmtPct(v, 1, false);
// Numeric returns first, best to worst; negative returns still before null, then by ticker.
function byReturn(a, b) {
  const an = isNum(a.expected), bn = isNum(b.expected);
  if (an !== bn) return an ? -1 : 1;
  return (an ? b.expected - a.expected : 0) || a.ticker.localeCompare(b.ticker);
}
// Sections in group-number order, best return first inside each; a company with no group last.
function homeGroups(rows) {
  const groups = new Map();
  for (const r of rows) {
    const n = r.group ? r.group.n : Infinity;
    if (!groups.has(n)) groups.set(n, { n, name: r.group ? r.group.name : "Ungrouped", rows: [] });
    groups.get(n).rows.push(r);
  }
  return [...groups.values()].sort((a, b) => a.n - b.n).map((g) => ({ ...g, rows: g.rows.sort(byReturn) }));
}
const clearing = (rows) => rows.filter((r) => erClass(r.expected) === "clear").sort(byReturn);
// Only what applies: inside the buy zone, or research older than STALE_DAYS.
function homeBadges(r) {
  const out = [];
  if (r.zone?.in_zone) out.push(["zone", "In buy zone"]);
  if (r.research_age_days > STALE_DAYS) out.push(["stale", `Research ${r.research_age_days}d old`]);
  return out;
}
function caseLine(r, id) {
  const c = r.cases[id], name = id[0].toUpperCase() + id.slice(1);
  if (!c) return `${name}: — (not in research)`;
  const reason = c.no_exit ? "no exit multiple" : "no return at the latest close";
  return `${name}${c.label !== name ? ` (${c.label})` : ""}: ${isNum(c.today) ? fmtEr(c.today) : `— (${reason})`}`;
}
function zoneLine(z) {
  if (!z) return "— (needs a base case)";
  if (z.expired) return `expired (earnings filed ${z.expired})`;
  return `${z.in_zone ? "inside" : `${fmtPct(z.distance)} away`} (top $${fmtN(z.top)})`;
}
// The tile's tooltip: every detail the tile itself does not print, one per line.
function tileTitle(r) {
  const np = r.next_print, days = r.research_age_days;
  // A new research date can be later than the last locally cached close.
  const age = isNum(days) ? ` (${Math.abs(days)} days ${days < 0 ? "after" : "before"} the latest close)` : "";
  return [
    `${r.ticker} · ${r.name}`,
    r.close ? `Close $${fmtN(r.close.close)} on ${r.close.date} (${fmtPct(r.change_1d)})` : "Close: no prices",
    "Annual returns at the latest close:",
    ...HOME_CASES.map((id) => caseLine(r, id)),
    `Status at today's close: ${r.status || "—"}`,
    `Research: ${r.as_of || "—"}${age}`,
    `Buy zone: ${zoneLine(r.zone)}`,
    `Gate: ${r.gate ? (r.gate === "pass" ? "pass (a veto only: a pass authorizes nothing)" : r.gate) : "—"}`,
    `Next earnings: ${np ? `${np.date}${np.status === "est" ? " (est)" : ""}` : "— (no estimate)"}`,
    `Tier: ${r.tier ?? "—"}`,
  ].join("\n");
}
// Bear-to-Bull bar on a fixed -30%..+30% scale. The colour changes at 0% and at the hurdle, so
// the distance to both shows without extra marks: the full scale is drawn faint, the company's
// own range solid. A value off the scale sits at its edge; the number under the bar is exact.
const BAR_LO = -0.3, BAR_HI = 0.3;
const barPct = (v) => +(((Math.max(BAR_LO, Math.min(BAR_HI, v)) - BAR_LO) / (BAR_HI - BAR_LO)) * 100).toFixed(2);
function caseBar(r) {
  const [bear, base, bull] = HOME_CASES.map((id) => r.cases[id]?.today);
  // With Bear or Bull missing (CEG has no Bull), the range covers the cases there are.
  const known = [bear, base, bull].filter(isNum).map(barPct);
  const clip = `clip-path:inset(0 ${+(100 - Math.max(...known)).toFixed(2)}% 0 ${Math.min(...known)}% round 4px)`;
  return h("div", { class: "cbar" },
    h("div", { class: "scale", "aria-hidden": "true", style: `--zero:${barPct(0)}%;--hurdle:${barPct(HURDLE)}%` },
      h("span", { class: "track" }),
      known.length ? h("span", { class: "range", style: clip }) : null,
      isNum(base) ? h("span", { class: "base", style: `left:${barPct(base)}%` }) : null),
    h("div", { class: "ends num" }, h("span", {}, fmtEr(bear)), h("span", {}, fmtEr(bull))));
}
const STATUS_CLASS = { hold: "hold", trim: "trim", "sell most": "sell", buy: "buy" };
const statusChip = (s) => (s ? h("span", { class: `pill st-${STATUS_CLASS[s] || "other"}`, title: "Status at today's close" }, s) : h("span", { class: "muted" }, "—"));
const companyHref = (t) => `#t=${encodeURIComponent(t)}&tab=overview`;
function homeTile(r) {
  const er = r.expected, badges = homeBadges(r);
  return h("a", { class: `ctile${erClass(er) === "clear" ? " clear" : ""}`, href: companyHref(r.ticker), title: tileTitle(r) },
    h("div", { class: "r1" }, h("span", { class: "tk" }, r.ticker), h("span", { class: "nm" }, r.name)),
    h("div", { class: "px num" }, r.close ? h("b", {}, `$${fmtN(r.close.close)}`) : "no prices", " ", h("span", { class: cls(r.change_1d) }, fmtPct(r.change_1d))),
    h("div", { class: "r3" },
      h("span", {}, h("span", { class: `er ${erClass(er)}` }, fmtEr(er)), h("span", { class: "case" }, "Base")),
      statusChip(r.status)),
    caseBar(r),
    badges.length ? h("div", { class: "badges" }, badges.map(([c, text]) => h("span", { class: `badge ${c}` }, text))) : null);
}
function homeBanner(rows) {
  const c = clearing(rows), pct = fmtPct(HURDLE, 0, false);
  if (!c.length) return h("div", { class: "banner" }, h("span", { class: "bt" }, `No Base case clears ${pct} at the latest close`));
  return h("div", { class: "banner ok" }, h("span", { class: "bt" }, `Clear ${pct}:`),
    c.map((r) => h("a", { href: companyHref(r.ticker) }, `${r.ticker} `, h("span", { class: "er clear" }, fmtEr(r.expected)))));
}
function renderHome() {
  const S = window.TERMINAL_SUMMARY;
  $("#ticker").value = ""; // the dropdown's Home entry
  $("#quote").replaceChildren(...[h("span", { class: "name" }, "All companies"),
    S?.latest_close ? h("span", { class: "asof" }, `latest close ${CLOSE_DAY.format(parseD(S.latest_close))}`) : null,
    builtLine(window.TERMINAL_MANIFEST)].filter(Boolean));
  $("#footer").textContent = "Returns and status from each company's scenarios.yaml (Phase 4); hover a tile for its details.";
  if (!S) { $("#home-view").replaceChildren(h("div", { class: "empty" }, "No home summary (data/summary.js). Run: uv run terminal site")); return; }
  $("#home-view").replaceChildren(
    h("div", { class: "pagehead" }, h("div", {}, h("h1", {}, "Companies"), h("p", { class: "sub" }, HOME_KEY))),
    homeBanner(S.companies),
    ...homeGroups(S.companies).map((g) => h("section", { class: "group" },
      h("h2", {}, h("span", { class: "gdot", style: `background:var(--${GROUP_COLORS[g.n - 1] || "grey"})` }), g.name, h("span", { class: "n" }, g.rows.length)),
      h("div", { class: "tgrid" }, g.rows.map(homeTile)))));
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
// The address the page shows; hashchange skips a render it would repeat (after save()).
let renderedHash = null;
async function render() {
  renderedHash = location.hash;
  const home = atHome();
  document.body.classList.toggle("at-home", home);
  if (home) return renderHome();
  if (!D || D.ticker !== state.t) { D = await loadCompany(state.t); opFocus = {}; }
  if (!TABS[state.tab]) state.tab = "overview"; // e.g. an old link to a removed tab
  renderControls(); renderHeader();
  ({ overview: renderOverview, financials: renderFinancials, valuation: renderValuation, scenarios: renderScenarios, framework: renderFramework, technicals: renderTechnicals, company: renderCompany, operations: renderOperations, position: renderPosition })[state.tab]();
  renderResearch(state.tab, D.research);
  $("#footer").textContent = `Filings: ${D.sec_filer ? "SEC XBRL" : "non-SEC company reports"}. Treasury: FRED DGS10.`
    + (D.price_source ? ` Prices: ${D.price_source.split(" (")[0]}` : " Prices: none");
}
function boot() {
  const M = window.TERMINAL_MANIFEST;
  if (!M || !M.tickers.length) { document.body.replaceChildren(h("div", { class: "empty", style: "margin:40px" }, "No exported data. Run: uv run terminal site")); return; }
  restore();
  restoreDensity();
  restoreRanges();
  if (!M.tickers.includes(state.t)) state.t = M.tickers[0];
  if (!TABS[state.tab]) state.tab = "overview";
  if (!TECH_RANGES.includes(state.tr)) state.tr = "1Y";
  const sel = $("#ticker");
  // "Home" (value "") is the dropdown's state on the home page, and choosing it goes there.
  sel.replaceChildren(h("option", { value: "" }, "Home"), ...M.tickers.map((t) => h("option", { value: t }, t)));
  sel.onchange = () => {
    if (!sel.value) { location.hash = "home"; return; } // hashchange renders it
    state.t = sel.value; save(); refresh();
  };
  try { const th = localStorage.getItem("terminal.theme"); if (th) document.documentElement.dataset.theme = th; } catch (e) { /* ignore */ }
  $("#theme").onclick = () => {
    const dark = matchMedia("(prefers-color-scheme: dark)").matches;
    const cur = document.documentElement.dataset.theme || (dark ? "dark" : "light");
    document.documentElement.dataset.theme = cur === "dark" ? "light" : "dark";
    try { localStorage.setItem("terminal.theme", document.documentElement.dataset.theme); } catch (e) { /* ignore */ }
    refresh();
  };
  // The term box is placed once, at the term; close it rather than leave it behind on a scroll.
  window.addEventListener("scroll", () => { const p = $("#termpop"); if (p.matches(":popover-open")) p.hidePopover(); opHideHover(); }, { passive: true });
  // The box sits under its term, over the next rows (P/E's box covers P/S). A click on it acts
  // as if it were not there: it closes, and a term under that point opens.
  $("#termpop").addEventListener("click", (e) => {
    e.currentTarget.hidePopover();
    document.elementFromPoint(e.clientX, e.clientY)?.closest(".term")?.click();
  });
  // Links, Back / Forward and typed addresses all arrive here; the dropdown follows in render.
  window.addEventListener("hashchange", () => { restore(); if (location.hash !== renderedHash) refresh(); });
  // A focus picked in the expanded dialog is stored per chart; re-render so the card shows it too.
  $("#expand").addEventListener("close", () => {
    const pop = $("#termpop");
    if (pop.matches(":popover-open")) pop.hidePopover();
    document.body.append(pop);
    opHideHover();
    refresh();
  });
  document.addEventListener("pointerdown", (e) => { if (!e.target.closest?.(".js-plotly-plot")) opHideHover(); }); // tap elsewhere closes a tapped card
  render().catch((e) => document.body.append(h("div", { class: "empty" }, String(e))));
}
boot();
