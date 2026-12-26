// Run with node --test tests/*.test.cjs. A value that rounds to zero is written without a sign
// (META's Base grows -0.03% a year and read "-0.0%"); every other value keeps its text.
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const vm = require("node:vm");

const app = readFileSync(join(__dirname, "../src/terminal/site/static/app.js"), "utf8");
const context = {
  window: {}, console,
  document: { documentElement: {}, body: { replaceChildren() {} }, createElement: () => ({ append() {}, setAttribute() {}, addEventListener() {} }) },
  getComputedStyle: () => ({ getPropertyValue: () => "" }),
};
vm.runInNewContext(app, context);
const run = (code) => vm.runInNewContext(code, context);

test("a percentage that rounds to zero has no sign", () => {
  for (const v of ["-0.0003", "0.0003", "0", "-0"]) {
    assert.equal(run(`fmtPct(${v})`), "0.0%", v);
    assert.equal(run(`fmtPct(${v}, 1, false)`), "0.0%", v);
  }
  assert.equal(run("fmtPct(-0.0003, 2)"), "-0.03%");
  assert.equal(run("fmtPts(-0.04, 1, false)"), "0.0%"); // the return grids, in points
});

test("the Operations figures and changes follow the same rule", () => {
  assert.equal(run(`opAxisVal(-0.04, { suffix: "%", decimals: 1 })`), "0.0%");
  assert.equal(run(`opAxisVal(0.04, { suffix: "%", decimals: 1 }, true)`), "0.0%");
  assert.equal(run(`opAxisVal(-2.6, { prefix: "$", decimals: 1 }, true)`), "-$2.6");
  assert.equal(run(`opChangeFmts({ measure: "pct", axis: { decimals: 1 } })[1](-0.04)`), "0.0 pts");
  assert.equal(run(`opChangeFmts({ measure: "multiple", axis: { decimals: 1 } })[1](1.26)`), "+1.3x");
});

test("every other percentage reads as before", () => {
  const old = (v, d, sign) => `${sign && v > 0 ? "+" : ""}${(v * 100).toFixed(d)}%`;
  for (let i = -5000; i <= 5000; i += 1) {
    const v = i / 7919;
    for (const d of [0, 1, 2]) {
      if (+(v * 100).toFixed(d) === 0) continue;
      for (const sign of [true, false]) assert.equal(run(`fmtPct(${v}, ${d}, ${sign})`), old(v, d, sign));
    }
  }
  assert.equal(run("fmtPct(null)"), "—");
});
