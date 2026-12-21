# Code guidelines

Rules for anyone (person or model, whatever the tool) changing code here. Most of the code
was written to this bar; match it. The rules come from real reviews, and the "Seen" example
after a rule is what went wrong. The examples are from the first Reset zoom version
(bd016f8, 67c53fd), all fixed since; `plot()` in `app.js` is now the worked example. Read
this before touching `src/`.

## Before you write code

1. **Read the code you are changing, and its callers.** Find the one place a change
   belongs (for the site, usually a shared helper such as `plot()`, `series()` or
   `adjPanel()`), not every call site.
2. **Check the library version and its documented API before using it.** The site ships
   Plotly 4.1.1 (`data/site/plotly.min.js`, version in its header). Look the call up in
   the docs for that version; do not guess and patch until it works.
   *Seen:* `el.on(...)` was called before the first `Plotly.react`, threw on all 38
   charts, then an `addEventListener` fallback was guessed. Plotly documents that
   `gd.on` exists only after the plot is created.
3. **Look for the built-in option first.** Plotly, pandas, SQLite and pytest usually have
   a setting for it (`config.showTips`, `config.doubleClick`, `layout.uirevision`,
   `modebar`). Write your own code only when no setting does the job.

## Writing it

4. **Public API only. Never read a library's private state.** In Plotly, anything with a
   leading underscore (`_fullLayout`, `_context`, `_ev`) is internal and can change in any
   release. Use what you passed in (`layout`, `traces`), the public `gd.layout` /
   `gd.data`, or event payloads.
   *Seen:* the Reset zoom button saves `el._fullLayout[axis].range` to know where to reset
   to. The layout we passed already says which axes have a fixed range; all the others are
   autorange.
5. **Don't add your own properties to DOM nodes or library objects.** Plotly already uses
   the `el._x` namespace on chart divs, so `el._plotwrap`, `el._hooked` and `el._baseAxes`
   can collide with it. Keep per-element state in a module-level `WeakMap`, or in a
   closure created when the element is.
6. **State should follow from data, not from the order events arrive in.** If a flag is
   set by one handler and cleared by a promise somewhere else, it is only right by luck.
   Compute it from current state each time (for zoom: "zoomed" = current range differs
   from the base range).
   *Seen:* resetting a clipped axis fires `plotly_relayout` with `yaxis.range` (sets
   "zoomed"), then the `.then()` clears it. The result is correct only because the
   promise runs after the event.
7. **A feature must not hide data or fight existing UI.** Check what is already on the
   chart: annotations, legends, line peaks. Make room (margin, card header, a toolbar row)
   rather than drawing on top of the plot.
   *Seen:* the Reset zoom pill sits inside the plot area (top margin is 8 px). It covers
   line peaks (the 10Y Treasury chart on Overview) and would sit on top of the Valuation
   "axis clipped; peak …x" note, which is anchored to the same corner.
8. **Keep each path to the same result consistent.** If a button resets to the clipped
   view, double-click should too, or be turned off (`config.doubleClick`). Otherwise two
   ways to "zoom out" give two different charts.
9. **Handle failures you create.** Every promise gets a `.catch` or is awaited where an
   error can surface; no silent `return` that disables a feature without a trace.
10. **No duplicated or "just in case" calls.** Calling `hookChart(el)` before and again
    after `Plotly.react` hides the real question (is the element attached yet?). Decide
    the precondition, state it in one comment, and enforce it once.
11. **Match the file's style, but keep it readable.** `app.js` uses compact one-liners;
    new code may too, but a function longer than about 15 lines or with more than one job
    gets split, and every non-obvious choice gets a one-line *why* comment (not a *what*).
12. **Small surface.** Prefer one helper that every caller already goes through. No new
    dependency without asking Lue (AGENTS.md rule 3).

## Checking it

13. **Prove it before you commit, then commit what you proved.** For site changes: rebuild
    (`uv run terminal site`), reload, read the console for errors on *every* tab, and test
    the edge cases, not only the happy path. For zoom that means: unzoomed click,
    zoom → reset, reset on a clipped axis, double-click, chart click still opens the
    expanded dialog, a zoom near each end of the data, a re-render while zoomed.
14. **Look at a screenshot**, light and dark theme, for anything visual. Overlaps and
    clipped text show up there, not in `evaluate` results.
15. **Python changes need a test**; logic that can be tested in Python belongs in Python,
    not in `app.js`. `uv run pytest -q` and `uv run ruff check .` must pass (AGENTS.md
    rule 4).
16. **Report honestly.** Say what was verified and how, what was not, and any known
    limitation. Don't call it "no side effects" unless you looked for them.

## Review checklist (paste into your final message)

- [ ] Used the library's documented API for the shipped version; no `_private` fields
- [ ] No expando properties on DOM nodes or library objects
- [ ] State derived from data, not event order; all paths to the same action agree
- [ ] Nothing covers data, annotations or legends (screenshot checked)
- [ ] Promises handled; no silent early returns
- [ ] One change point; no duplicate defensive calls; *why* comments on the non-obvious
- [ ] Edge cases tried in the browser; console clean on every tab
- [ ] Tests and ruff pass; docs/project updated; committed on the dev branch
