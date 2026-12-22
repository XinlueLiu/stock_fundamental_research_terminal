// Run with node --test tests/*.test.cjs. Checks the hybrid layout's density persistence,
// responsive CSS fallbacks, always-available Reset, and distinct dark chart series colours.
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const vm = require("node:vm");

const root = join(__dirname, "..", "src/terminal/site/static");
const app = readFileSync(join(root, "app.js"), "utf8");
const css = readFileSync(join(root, "styles.css"), "utf8");
const html = readFileSync(join(root, "index.html"), "utf8");

function browser(saved = {}) {
  const store = new Map(Object.entries(saved));
  const documentElement = { dataset: {} };
  const document = {
    documentElement,
    body: { replaceChildren() {} },
    createElement() {
      return { nodeType: 1, className: "", text: "", setAttribute() {}, append() {}, addEventListener() {} };
    },
  };
  const localStorage = {
    getItem: (key) => (store.has(key) ? store.get(key) : null),
    setItem: (key, val) => { store.set(key, String(val)); },
  };
  const context = { window: {}, document, localStorage, console };
  vm.runInNewContext(app, context); // boot exits early: no manifest in this test
  return { context, documentElement, store };
}

test("density choice defaults to compact, persists locally, and restores and validates", () => {
  const a = browser();
  assert.equal(a.documentElement.dataset.density, undefined); // only set when restored or chosen
  vm.runInNewContext("restoreDensity()", a.context);
  assert.equal(a.documentElement.dataset.density, "compact");
  assert.equal(a.store.has("terminal.density"), false); // restoring does not write
  assert.equal(vm.runInNewContext("densityColumns(density)", a.context), 3);

  vm.runInNewContext('applyDensity("comfortable")', a.context);
  assert.equal(a.documentElement.dataset.density, "comfortable");
  assert.equal(a.store.get("terminal.density"), "comfortable");
  assert.equal(vm.runInNewContext("densityColumns(density)", a.context), 2);

  const b = browser({ "terminal.density": "comfortable" });
  vm.runInNewContext("restoreDensity()", b.context);
  assert.equal(b.documentElement.dataset.density, "comfortable");

  const c = browser({ "terminal.density": "huge" });
  vm.runInNewContext("restoreDensity()", c.context);
  assert.equal(c.documentElement.dataset.density, "compact");

  vm.runInNewContext('applyDensity("nonsense")', a.context);
  assert.equal(a.documentElement.dataset.density, "compact");
  assert.equal(a.store.get("terminal.density"), "compact");
});

test("header offers the accessible Comfortable (2) / Compact (3) toggle", () => {
  assert.match(html, /<div class="seg small" id="density" role="group" aria-label="Layout density"><\/div>/);
  assert.match(app, /comfortable: "Comfortable \(2\)", compact: "Compact \(3\)"/);
  assert.match(app, /"aria-pressed": density === val \? "true" : "false"/);
  assert.match(app, /localStorage\.setItem\("terminal\.density", density\)/);
});

test("CSS: 3 columns by default, 2 in Comfortable, and automatic narrow fallbacks", () => {
  assert.match(css, /:root\s*\{[^}]*--cols:\s*3;/s);
  assert.match(css, /:root\[data-density="comfortable"\]\s*\{[^}]*--cols:\s*2;/s);
  assert.match(css, /@media \(max-width: 1180px\)\s*\{\s*:root, :root\[data-density="comfortable"\]\s*\{\s*--cols:\s*2;/s);
  assert.match(css, /@media \(max-width: 760px\)\s*\{\s*:root, :root\[data-density="comfortable"\]\s*\{\s*--cols:\s*1;/s);
  assert.match(css, /\.grid\s*\{[^}]*grid-template-columns:\s*repeat\(var\(--cols\), minmax\(0, 1fr\)\)/s);
});

test("Reset zoom stays displayed in every card and only dims until zoomed", () => {
  const rules = [...css.matchAll(/\.zoomback\s*\{[^}]*\}/gs)].map((m) => m[0]);
  const dimmed = rules.find((r) => r.includes("opacity"));
  assert.ok(dimmed && /opacity:\s*\.45/.test(dimmed));
  assert.ok(rules.every((r) => !/display:\s*none/.test(r)));
  assert.doesNotMatch(css, /\.zoomback[^{}]*\{[^}]*display:\s*none/);
  assert.match(css, /\.zoomback:hover, \.zoomback\.zoomed\s*\{[^}]*opacity:\s*1;/s);
  // The mockup hid Reset until zoomed; the live rule must not reintroduce that.
  assert.doesNotMatch(css, /\.zoomback\s*\{[^}]*display:\s*none/);
});

test("research card keeps a bottom gap and dropdown options set readable colours", () => {
  const researchRule = (css.match(/\.research\s*\{[^}]*\}/s) || [""])[0];
  assert.match(researchRule, /margin-bottom:\s*12px/);
  assert.match(css, /select option\s*\{[^}]*background:\s*var\(--panel\);\s*color:\s*var\(--ink\);/s);
});

test("dark palette keeps accent, teal, green and violet series visually distinct", () => {
  const dark = (css.match(/:root\[data-theme="dark"\]\s*\{([^}]*)\}/s) || [])[1] || "";
  const hex = (name) => (dark.match(new RegExp(`--${name}:\\s*(#[0-9a-fA-F]{6})`)) || [])[1];
  const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  const dist = (a, b) => Math.hypot(...rgb(a).map((v, i) => v - rgb(b)[i]));
  const colors = ["accent", "teal", "green", "violet"].map(hex);
  assert.ok(colors.every(Boolean), `dark palette missing a series colour: ${colors}`);
  for (let i = 0; i < colors.length; i++) for (let j = i + 1; j < colors.length; j++) {
    assert.ok(dist(colors[i], colors[j]) > 85, `${colors[i]} too close to ${colors[j]} (${dist(colors[i], colors[j]).toFixed(1)})`);
  }
  // The prefers-color-scheme block uses the same dark palette.
  const media = (css.match(/@media \(prefers-color-scheme: dark\)\s*\{([\s\S]*?)\n\}/) || [])[1] || "";
  for (const c of colors) assert.ok(media.includes(c), `prefers-color-scheme dark block missing ${c}`);
});

test("the ticker dropdown follows state on every render, including hash-only navigation", () => {
  const { context } = browser();
  const nodes = {};
  // Each selector gets one stub node; renderControls only sets properties on them here.
  context.document.querySelector = (s) => (nodes[s] ||= { value: "", replaceChildren() {}, append() {} });
  context.document.querySelectorAll = () => [];
  vm.runInNewContext("seg = () => {}; renderDensity = () => {}; D = { cadence: 'Q' };", context);
  nodes["#ticker"] = { value: "BN" }; // as left by the last dropdown change
  vm.runInNewContext('state.t = "TSM"; renderControls()', context); // what a hashchange to t=TSM renders
  assert.equal(nodes["#ticker"].value, "TSM");
});
