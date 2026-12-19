// Run with node --test tests/*.test.cjs. Only text is needed for these cards.
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const vm = require("node:vm");

const app = readFileSync(join(__dirname, "../src/terminal/site/static/app.js"), "utf8");

function fakeDocument() {
  const hosts = new Map();
  return {
    body: { replaceChildren() {} },
    querySelector(selector) {
      if (!hosts.has(selector)) hosts.set(selector, {
        children: [], replaceChildren(...items) { this.children = items; },
        prepend(item) { this.children.unshift(item); },
      });
      return hosts.get(selector);
    },
    createElement(tag) {
      return {
        nodeType: 1, tag, className: "", attrs: {}, children: [], text: "",
        setAttribute(k, v) { this.attrs[k] = v; },
        addEventListener() {},
        append(...items) {
          const kept = items.filter((item) => item !== null && item !== undefined && item !== false);
          for (const item of kept) this.children.push(item);
          this.text += kept.map((item) => item.text ?? item).join(" ") + " ";
        },
      };
    },
  };
}
function reviewFor(end, extra = {}) {
  return {
    quarter: end === "2026-12-31" ? "2026Q4" : "2026Q3", end, reviewed: "2027-01-31",
    sources: {}, scenario_warning: "Review",
    quarterly: { operating_cash_flow: 85e6, eps_diluted: 2.25 }, ttm: { owner_eps_full: 9.75 },
    ...extra,
  };
}
function renderCard(tab, currency, end, scenarios, extra) {
  const document = fakeDocument();
  return vm.runInNewContext(`${app}\nD = company; researchCard(review, tab);`, {
    window: {}, document, tab, review: reviewFor(end, extra), company: { currency, scenarios },
  });
}
function card(tab, currency, end, scenarios, extra) {
  return renderCard(tab, currency, end, scenarios, extra).text.replace(/\s+/g, " ").trim();
}
function nodes(node, out = []) {
  if (node && node.nodeType) {
    out.push(node);
    for (const child of node.children) nodes(child, out);
  }
  return out;
}
const find = (node, pred) => nodes(node).find(pred);
const text = (node) => node.text.replace(/\s+/g, " ").trim();

for (const currency of ["USD", "EUR", "TWD"]) {
  test(`${currency} filings: core rows are already USD`, () => {
    assert.match(card("operations", currency), /USD millions Operating cash flow 85 Cash PP&E additions —/);
    assert.match(card("financials", currency), /EPS \(USD\) Quarter TTM GAAP diluted 2[.,]250000 —/);
  });
}

for (const end of ["2026-09-27", "2026-12-31"]) {
  test(`TTM ending ${end} and December fiscal base have independent labels`, () => {
    const body = card("scenarios", "EUR", end, { base_year: 2026, eps0: 10.25 });
    assert.ok(body.includes(`TTM ended ${end}`));
    assert.match(body, /9[.,]750000 · Frozen FY2026 base EPS: 10[.,]25/);
    assert.doesNotMatch(body, /same period/i);
  });
}

test("missing end and scenario do not imply a period", () => {
  const body = card("framework", "USD");
  assert.match(body, /Full owner EPS \(TTM\).*Frozen base EPS: —/);
  assert.doesNotMatch(body, /undefined|null|same period|ended/);
});

test("financials card summary shows key facts; disclosure keeps the full bridge and notes", () => {
  const el = renderCard("financials", "EUR", "2026-09-27", { base_year: 2026, eps0: 10.25 }, {
    clean_label: "Clean EPS excluding equity investment gain",
    sources: { "Q3 release": "https://www.sec.gov/q3" },
    quarterly: { eps_diluted: 2.25, owner_eps: 1.75, owner_eps_full: null },
    ttm: { eps_diluted: 10.5, owner_eps: 8.2, owner_eps_full: 9.75 },
  });
  assert.equal(el.tag, "section");
  const details = find(el, (n) => n.tag === "details");
  const summary = find(details, (n) => n.tag === "summary");
  const body = find(details, (n) => n.className === "rbody");
  assert.ok(details && summary && body);
  assert.equal(details.attrs.open, undefined); // collapsed until opened
  const s = text(summary);
  assert.match(s, /Owner EPS bridge \(USD\)/);
  assert.match(s, /FY26 Q3 ended 2026-09-27 · Reviewed 2027-01-31/);
  assert.match(s, /GAAP diluted Quarter 2\.250000 · TTM 10\.500000/);
  assert.match(s, /Clean EPS Quarter 1\.750000 · TTM 8\.200000/);
  assert.match(s, /Full owner EPS Quarter — · TTM 9\.750000/);
  assert.match(s, /Details & SEC sources/);
  // The summary is concise: the table and the long definition stay in the disclosure.
  assert.doesNotMatch(s, /After-tax acquired-intangible amortization/);
  const b = text(body);
  assert.match(b, /EPS \(USD\) Quarter TTM GAAP diluted 2\.250000 10\.500000/);
  assert.match(b, /Clean EPS excluding equity investment gain 1\.750000 8\.200000/);
  assert.match(b, /Full owner EPS — 9\.750000/);
  assert.match(b, /GAAP already expenses SBC\. Full owner EPS adds back after-tax amortization/);
});

test("collapsed summaries state USD for EPS and quarterly for cash", () => {
  for (const currency of ["EUR", "TWD"]) {
    const summary = text(find(renderCard("financials", currency, "2026-09-27"), (n) => n.tag === "summary"));
    assert.match(summary, /Owner EPS bridge \(USD\)/);
  }
  const el = renderCard("operations", "EUR", "2026-09-27", undefined, {
    quarterly: { fcf: 75e6, fcf_ex_sbc: 55e6 },
  });
  const summary = text(find(el, (n) => n.tag === "summary"));
  assert.match(summary, /Quarterly cash investment/);
  assert.match(summary, /Free cash flow USD 75M/);
  assert.match(summary, /FCF less SBC USD 55M/);
});

test("SEC links stay accessible inside the disclosure, with no duplicate hidden copy", () => {
  const el = renderCard("operations", "EUR", "2026-09-27", undefined, {
    sources: { "Q3 2026 release": "https://www.sec.gov/q3", "FY2025 20-F": "https://www.sec.gov/20f" },
  });
  const links = nodes(el).filter((n) => n.tag === "a");
  assert.deepEqual(links.map((a) => a.attrs.href), ["https://www.sec.gov/q3", "https://www.sec.gov/20f"]);
  for (const a of links) {
    assert.equal(a.attrs.target, "_blank");
    assert.equal(a.attrs.rel, "noopener noreferrer");
  }
  const summary = text(find(el, (n) => n.tag === "summary"));
  assert.match(summary, /Details & SEC sources/);
  const body = text(find(el, (n) => n.className === "rbody"));
  assert.match(body, /SEC sources: Q3 2026 release FY2025 20-F/);
});

test("warning and stale notice remain visible in the summary; warning text stays in the body", () => {
  const el = renderCard("scenarios", "EUR", "2026-09-27", { base_year: 2026, eps0: 10.25 }, {
    stale: true, scenario_warning: "Basis warning text.",
    sources: { "Q3 release": "https://www.sec.gov/q3" },
  });
  const summary = text(find(el, (n) => n.tag === "summary"));
  assert.match(summary, /Scenario basis pending restatement/);
  assert.match(summary, /Stale snapshot: a newer quarter is available\./);
  assert.match(summary, /Full owner EPS \(TTM ended 2026-09-27\): 9\.750000 · Frozen FY2026 base EPS: 10\.25/);
  const body = text(find(el, (n) => n.className === "rbody"));
  assert.match(body, /Basis warning text\./);
  assert.match(body, /SEC sources: Q3 release/);
});

test("business review summary names the first filing fact; full review is in the disclosure", () => {
  const el = renderCard("company", "USD", undefined, undefined, {
    business: {
      drivers: "First filing fact. A second sentence with more detail.",
      peer_scope: "Peer scope text.", moat: "Moat text.", questions: ["Question one?", "Question two?"],
    },
  });
  const summary = text(find(el, (n) => n.tag === "summary"));
  assert.match(summary, /Business review/);
  assert.match(summary, /Filing facts First filing fact\./);
  assert.match(summary, /Open questions 2/);
  assert.doesNotMatch(summary, /A second sentence/);
  const body = text(find(el, (n) => n.className === "rbody"));
  assert.match(body, /Filing facts: First filing fact\. A second sentence with more detail\./);
  assert.match(body, /Peer comparison: Peer scope text\./);
  assert.match(body, /Moat hypotheses: Moat text\./);
  assert.match(body, /Question two\?/);
});

// ---- charts first (decision 240): every company, with or without research -----------------
function opHeadings(company, chart) {
  const document = fakeDocument();
  return vm.runInNewContext(`${app}\nD = company; ({ spec: opSpec(chart), tiles: opTiles(chart) });`, {
    window: {}, document, company, chart: { tiles: [], ...chart }, innerWidth: 375, innerHeight: 700,
  });
}
test("Operations titles carry the definition on every company; the caption moves into the box", () => {
  const chart = Object.freeze({ id: "segments", title: "Segments", term: true, sub: "Bars: revenue ($B)." });
  const glossary = { "op:segments": { term: chart.title, text: "Three segments.", how: ["Revenue as filed."] } };
  for (const company of [{ glossary }, { glossary, research: { presentation: "cards" } }]) {
    const { spec, tiles } = opHeadings(company, chart);
    assert.equal(spec.sub, undefined);
    assert.equal(spec.term, undefined);
    const card = spec.title(), expanded = spec.title();
    assert.notEqual(card, expanded);
    for (const title of [card, expanded]) {
      assert.equal(title.className, "term");
      assert.equal(text(title), chart.title);
    }
    assert.doesNotMatch(text(tiles), /Bars: revenue/);
    assert.equal(find(tiles, (n) => n.tag === "button").className, "term");
  }
});

test("the title box shows the caption once, before the definition", () => {
  const document = fakeDocument();
  const pop = document.querySelector("#termpop");
  Object.assign(pop, { style: {}, offsetWidth: 300, offsetHeight: 200, showPopover() {}, matches: () => true });
  vm.runInNewContext(`${app}
    D = { glossary: { "op:azure": { term: "Azure", text: "Growth.", how: "As filed." } } };
    showTerm({ getBoundingClientRect: () => ({ left: 360, bottom: 40, top: 20 }) }, "op:azure", "Reference line at 35%.");`,
  { window: {}, document, innerWidth: 375, innerHeight: 700 });
  assert.deepEqual(pop.children.map((n) => [n.tag, n.className, String(n.text).trim()]), [
    ["b", "", "Azure"], ["p", "cap", "Reference line at 35%."], ["p", "", "Growth."], ["p", "how", "As filed."]]);
  assert.equal(pop.style.left, "67px"); // kept inside a 375px screen
});

test("a chart without a definition keeps its caption under the title", () => {
  const chart = { id: "x", title: "Backlog", term: false, sub: "Contracted revenue ($B)." };
  for (const company of [{}, { glossary: {} }]) {
    const { spec, tiles } = opHeadings(company, chart);
    assert.equal(spec.title, "Backlog");
    assert.equal(spec.sub, chart.sub);
    assert.match(text(tiles), /Contracted revenue/);
  }
  const { spec } = opHeadings({}, { ...chart, term: true });
  assert.equal(spec.sub, chart.sub);
});

function compact(tab, extra = {}, what = null) {
  const document = fakeDocument();
  return vm.runInNewContext(`${app}
    D = { ticker: "GOOGL", research: review };
    renderResearch(tab, review);
    ({ tools: $("#research-tools").children, cards: $("#tab-" + tab).children,
      panel: what && researchPanelNode(what, review, () => {}) });`, {
    window: {}, document, tab, what,
    review: reviewFor("2026-09-30", { presentation: "compact",
      sources: { "Q3 2026 10-Q": "https://www.sec.gov/q3" }, ...extra }),
  });
}
const labels = (tools) => Array.from(tools, (b) => String(b.text).trim());

test("compact controls sit on their own tabs and leave the main view empty", () => {
  for (const tab of ["overview", "financials", "operations", "scenarios", "framework", "company"])
    assert.equal(compact(tab).cards.length, 0);
  assert.deepEqual(labels(compact("financials").tools), ["EPS bridge", "Sources"]);
  assert.deepEqual(labels(compact("operations").tools), ["Cash flow", "Sources"]);
  assert.deepEqual(labels(compact("scenarios").tools), ["⚠ Forecast basis", "Sources"]);
  assert.deepEqual(labels(compact("framework").tools), ["⚠ Forecast basis", "Sources"]);
  assert.deepEqual(labels(compact("overview").tools), ["Sources"]);
  assert.deepEqual(labels(compact("company").tools), ["Sources"]);
  for (const tab of ["valuation", "technicals", "position"]) assert.deepEqual(labels(compact(tab).tools), []);
});

test("stale makes the forecast basis indicator say so", () => {
  const [basis] = compact("scenarios", { stale: true }).tools;
  assert.match(basis.text, /⚠ Forecast basis · stale/);
  assert.equal(basis.attrs["aria-expanded"], "false");
});

test("EPS bridge panel is the numeric USD table; its note is behind Info", () => {
  const { panel } = compact("financials", {
    clean_label: "Clean EPS excluding equity marks",
    quarterly: { eps_diluted: 2.25, owner_eps: 1.75, owner_eps_full: null },
    ttm: { eps_diluted: 10.5, owner_eps: 8.2, owner_eps_full: 9.75 },
  }, "eps");
  assert.match(text(panel), /EPS bridge \(USD\)/);
  assert.match(text(panel), /EPS \(USD\) Quarter TTM GAAP diluted 2\.250000 10\.500000/);
  assert.match(text(panel), /Clean EPS excluding equity marks 1\.750000 8\.200000/);
  assert.match(text(panel), /Full owner EPS — 9\.750000/);
  const info = find(panel, (n) => n.tag === "details");
  assert.ok(info && !info.attrs.open);
  assert.match(text(info), /Info GAAP already expenses SBC\./);
});

test("Cash flow panel keeps the five quarter rows; definitions are behind Info", () => {
  const { panel } = compact("operations", {
    definitions: "Q3 cash flows equal nine months less six months.",
    quarterly: { operating_cash_flow: 85e6, capex: 51e6, fcf: 34e6, sbc: 8e6, fcf_ex_sbc: 26e6 },
  }, "cash");
  const body = text(panel);
  for (const row of ["Operating cash flow 85", "Cash PP&E additions 51", "Free cash flow 34",
    "Stock-based compensation 8", "FCF less SBC 26"]) assert.match(body, new RegExp(row));
  const info = find(panel, (n) => n.tag === "details");
  assert.match(text(info), /Info Q3 cash flows equal nine months less six months\./);
});

test("Sources panel lists one SEC link per line with the review date", () => {
  const { panel } = compact("overview", {
    reviewed: "2026-12-16",
    status: "Filings reviewed.",
    question: "Can Search keep growing?",
    sources: { "Q3 2026 10-Q": "https://www.sec.gov/q3", "FY2025 10-K": "https://www.sec.gov/10k" },
  }, "sources");
  const links = nodes(panel).filter((n) => n.tag === "a");
  assert.deepEqual(links.map((a) => a.attrs.href), ["https://www.sec.gov/q3", "https://www.sec.gov/10k"]);
  for (const a of links) {
    assert.equal(a.attrs.target, "_blank");
    assert.equal(a.attrs.rel, "noopener noreferrer");
  }
  assert.equal(nodes(panel).filter((n) => n.tag === "li").length, 2);
  assert.match(text(panel), /Reviewed 2026-12-16/);
  assert.doesNotMatch(text(panel), /Filings reviewed\.|Can Search keep growing\?/);
});

test("forecast basis panel shows the full basis, warning and stale notice", () => {
  const { panel } = compact("framework", {
    stale: true, scenario_warning: "Basis warning text.",
    sources: { "Q3 release": "https://www.sec.gov/q3" },
  }, "basis");
  const body = text(panel);
  assert.match(body, /Full owner EPS \(TTM ended 2026-09-30\): 9\.750000/);
  assert.match(body, /Basis warning text\./);
  assert.match(body, /Stale snapshot: a newer quarter is available\./);
  assert.doesNotMatch(body, /SEC sources/);
});

test("stale reviews warn on every reviewed tab even without a forecast warning", () => {
  for (const tab of ["overview", "financials", "operations", "scenarios", "framework", "company"]) {
    const { tools, panel } = compact(tab, { stale: true, scenario_warning: null }, "stale");
    assert.ok(labels(tools).includes("⚠ Stale snapshot"));
    assert.match(text(panel), /Stale snapshot: a newer quarter is available/);
  }
});

function rendered(review) {
  return vm.runInNewContext(`${app}
    D = { ticker: "MSFT", research: review };
    renderResearch("financials", review);
    ({ cards: $("#tab-financials").children, tools: $("#research-tools").children });`,
  { window: {}, document: fakeDocument(), review });
}
test("research without a presentation is compact; explicit cards keep the card", () => {
  const omitted = rendered(reviewFor("2026-09-30"));
  assert.equal(omitted.cards.length, 0);
  assert.deepEqual(labels(omitted.tools), ["EPS bridge"]);
  const cards = rendered(reviewFor("2026-09-30", { presentation: "cards" }));
  assert.match(text(cards.cards[0]), /Owner EPS bridge/);
  assert.equal(cards.tools.length, 0);
});

test("a company without research gets no controls and keeps nothing from the last one", () => {
  const out = vm.runInNewContext(`${app}
    D = { ticker: "GOOGL", research: review };
    renderResearch("financials", review);
    $("#research-panel").replaceChildren("open panel");
    D = { ticker: "AAPL" };
    renderResearch("financials", undefined);
    ({ cards: $("#tab-financials").children, tools: $("#research-tools").children,
      panel: $("#research-panel").children });`,
  { window: {}, document: fakeDocument(), review: reviewFor("2026-09-30") });
  assert.deepEqual([out.cards.length, out.tools.length, out.panel.length], [0, 0, 0]);
});
