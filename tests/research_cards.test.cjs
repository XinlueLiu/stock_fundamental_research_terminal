// Run with node --test tests/research_cards.test.cjs. Only text is needed for these cards.
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const vm = require("node:vm");

const app = readFileSync(join(__dirname, "../src/terminal/site/static/app.js"), "utf8");
function card(tab, currency, end, scenarios) {
  const document = {
    body: { replaceChildren() {} },
    createElement() {
      return {
        nodeType: 1, text: "", setAttribute() {},
        append(...items) { this.text += items.map(item => item.text ?? item).join(" ") + " "; },
      };
    },
  };
  const review = {
    quarter: end === "2026-12-31" ? "2026Q4" : "2026Q3", end, reviewed: "2027-01-31",
    sources: {}, scenario_warning: "Review",
    quarterly: { operating_cash_flow: 85e6, eps_diluted: 2.25 }, ttm: { owner_eps_full: 9.75 },
  };
  // No manifest: boot takes the empty-site path. Exercise the shipped card renderer.
  return vm.runInNewContext(`${app}\nD = company; researchCard(review, tab).text`, {
    window: {}, document, tab, review, company: { currency, scenarios },
  }).replace(/\s+/g, " ").trim();
}

for (const currency of ["USD", "EUR", "TWD"]) {
  test(`${currency} filings: core rows are already USD`, () => {
    assert.match(card("operations", currency), /USD millions Operating cash flow 85 Cash PP&E additions —/);
    assert.match(card("financials", currency), /EPS \(USD\) Quarter TTM GAAP diluted 2[.,]250000 —/);
  });
}

for (const end of ["2026-09-27", "2026-12-31"]) {
  test(`TTM ending ${end} and December fiscal base have independent labels`, () => {
    const text = card("scenarios", "EUR", end, { base_year: 2026, eps0: 10.25 });
    assert.ok(text.includes(`TTM ended ${end}`));
    assert.match(text, /9[.,]750000 · Frozen FY2026 base EPS: 10[.,]25/);
    assert.doesNotMatch(text, /same period/i);
  });
}

test("missing end and scenario do not imply a period", () => {
  const text = card("framework", "USD");
  assert.match(text, /Full owner EPS \(TTM\).*Frozen base EPS: —/);
  assert.doesNotMatch(text, /undefined|null|same period|ended/);
});
