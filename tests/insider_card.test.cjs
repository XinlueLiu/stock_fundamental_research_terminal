// Run with node --test tests/*.test.cjs. The insider card: amounts in one short money format
// ("—" for none), and the ADR note only when a plotted line was converted from ordinary shares
// (TSM, 5 per ADR; ASML's lines are in its New York shares, so none).
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const vm = require("node:vm");

const app = readFileSync(join(__dirname, "../src/terminal/site/static/app.js"), "utf8");
// app.js boots on load and builds a few elements: enough of a node for that
const node = () => ({ nodeType: 1, style: {}, setAttribute() {}, addEventListener() {}, append() {}, replaceChildren() {} });
const context = {
  window: {}, console, innerWidth: 1500, innerHeight: 1000,
  document: { documentElement: {}, body: node(), createElement: node, querySelector: () => null, addEventListener() {} },
  getComputedStyle: () => ({ getPropertyValue: (name) => `var(${name})` }),
};
vm.runInNewContext(app, context);
const run = (code, vars = {}) => { Object.assign(context, vars); return vm.runInNewContext(code, context); };

test("insider amounts share one short format, with a dash for none", () => {
  // Spread: an array made in the VM has the VM's Array prototype, which deepEqual rejects.
  const got = [...run("[13966000, 3486820.4, 822089.4, 3761, 3730, 640.2, 0, null, 999600, 9960, 9960000].map(insiderUsd)")];
  assert.deepEqual(got, ["$14M", "$3.5M", "$822K", "$3.8K", "$3.7K", "$640", "—", "—", "$1M", "$10K", "$10M"]);
  // Off by default: lots and tax keep their cents.
  assert.equal(run("fmtMoney(822089.4)"), "$822,089.40");
});

const summary = (buys, sells) => ({
  window_days: 365, other_lines: 3, plan_purchases: { transactions: 0, value_usd: 0 }, by_insider: [],
  buys: { transactions: buys ? 1 : 0, insiders: buys ? 1 : 0, value_usd: buys },
  sells: { transactions: sells ? 2 : 0, insiders: sells ? 2 : 0, value_usd: sells, plan_10b5_1_share: sells ? 0 : null },
});
const NOTE = "Trades in the ordinary shares are drawn at that day's ADR close (5 shares per ADR)";

test("the ADR note follows a converted line, with the ratio from the data", () => {
  const om = [{ code: "S", per_adr: 5 }, { code: "P", per_adr: 1 }];
  const sub = run("insiderSub(I, om, true)", { I: { trades: om, summary: summary(3730, 13966000) }, om });
  assert.ok(sub.includes(`${NOTE}; the hover gives the price paid in the home market`), sub);
  assert.ok(sub.startsWith("Last 365 days, open market: 1 buys ($3.7K), 2 sales by 2 insiders ($14M, 0% under 10b5-1 plans)."), sub);
});

test("no converted line, no note; no amount, no empty parentheses", () => {
  const om = [{ code: "S", per_adr: 1 }];
  const sub = run("insiderSub(I, om, true)", { I: { trades: om, summary: summary(0, 0) }, om });
  assert.ok(!sub.includes("per ADR"), sub);
  assert.ok(sub.startsWith("Last 365 days, open market: 0 buys, 0 sales by 0 insiders. Plus 3"), sub);
  // An export from before per_adr existed reads as not converted.
  assert.equal(run("adrRatioOf([{ code: 'S' }])"), null);
});

test("a converted trade is drawn at the ADR close on or before its date; others at the price paid", () => {
  // Fri 2026-05-15 and Tue 2026-05-19 closes, as prices() gives them.
  const pts = run("[['2026-05-15', 400], ['2026-05-19', 420]].map((p) => [parseD(p[0]), p[1]])");
  const trade = (date, per_adr) => ({ date, per_adr, insider: "A", role: "VP", shares_adj: 40000, price_adj: 349.15, value: 13966000 });
  const at = (t) => run("insiderPoint(t, pts)", { t, pts });
  const day = at(trade("2026-05-19", 5));
  assert.equal(day.y, 420);
  assert.ok(day.text.includes("ADR close $420.00; worth $17M at the ADR close<br>Paid $14M"), day.text);
  assert.equal(at(trade("2026-05-17", 5)).y, 400); // Sunday: Friday's close
  const early = at(trade("2026-05-01", 5)); // before the first close: the price paid, said so
  assert.equal(early.y, 349.15);
  assert.ok(early.text.includes("No ADR close on or before this date"), early.text);
  const plain = at(trade("2026-05-19", 1));
  assert.equal(plain.y, 349.15);
  assert.ok(!plain.text.includes("ADR"), plain.text);
});
