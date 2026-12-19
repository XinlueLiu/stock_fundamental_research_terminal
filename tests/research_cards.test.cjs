// Run with node --test tests/*.test.cjs. Only text is needed for these cards.
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const vm = require("node:vm");

const app = readFileSync(join(__dirname, "../src/terminal/site/static/app.js"), "utf8");

function fakeDocument() {
  return {
    body: { replaceChildren() {} },
    createElement(tag) {
      return {
        nodeType: 1, tag, className: "", attrs: {}, children: [], text: "",
        setAttribute(k, v) { this.attrs[k] = v; },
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
